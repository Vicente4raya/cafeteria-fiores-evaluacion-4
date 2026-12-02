from django.db import transaction
from rest_framework import serializers

from catalogo.models import Producto

from .models import DetallePedido, Pedido
from .reglas import MAX_UNIDADES, error_hora_retiro


class DetalleSerializer(serializers.ModelSerializer):
    producto_codigo = serializers.CharField(source="producto.codigo", read_only=True)
    producto_nombre = serializers.CharField(source="producto.nombre", read_only=True)
    subtotal = serializers.IntegerField(read_only=True)

    class Meta:
        model = DetallePedido
        fields = ["id", "producto", "producto_codigo", "producto_nombre", "cantidad", "precio_unitario", "subtotal"]


class PedidoSerializer(serializers.ModelSerializer):
    """Lectura de un pedido."""

    cliente = serializers.CharField(source="cliente.username", read_only=True)
    estado_nombre = serializers.CharField(source="get_estado_display", read_only=True)
    siguiente_estado = serializers.CharField(read_only=True, allow_null=True)
    detalles = DetalleSerializer(many=True, read_only=True)

    class Meta:
        model = Pedido
        fields = [
            "id", "cliente", "fecha", "hora_retiro", "observacion", "estado", "estado_nombre",
            "siguiente_estado", "total", "detalles", "creado",
        ]


class ItemSerializer(serializers.Serializer):
    producto = serializers.PrimaryKeyRelatedField(
        queryset=Producto.objects.all(),
        error_messages={"does_not_exist": "El producto {pk_value} no existe."},
    )
    cantidad = serializers.IntegerField(min_value=1, error_messages={"min_value": "La cantidad mínima es 1."})


class CrearPedidoSerializer(serializers.Serializer):
    """
    POST /api/pedidos/
    {"hora_retiro": "10:30", "observacion": "sin azúcar", "items": [{"producto": 1, "cantidad": 2}]}
    """

    hora_retiro = serializers.TimeField(error_messages={"invalid": "Hora inválida. Usa el formato HH:MM."})
    observacion = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")
    items = ItemSerializer(many=True)

    def validate_hora_retiro(self, hora):
        if error := error_hora_retiro(hora):
            raise serializers.ValidationError(error)
        return hora

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("El pedido debe tener al menos un producto.")
        ids = [i["producto"].id for i in items]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError("Hay productos repetidos; junta las cantidades en un solo ítem.")
        unidades = sum(i["cantidad"] for i in items)
        if unidades > MAX_UNIDADES:
            raise serializers.ValidationError(
                f"El pedido puede tener máximo {MAX_UNIDADES} unidades en total (tiene {unidades})."
            )
        return items

    @transaction.atomic  # todo o nada: si algo falla, no se guarda nada ni se descuenta stock
    def create(self, datos):
        ids = [i["producto"].id for i in datos["items"]]
        # Se bloquean las filas para que dos pedidos simultáneos no usen el mismo stock
        productos = {p.id: p for p in Producto.objects.select_for_update().filter(id__in=ids)}

        errores = []
        for item in datos["items"]:
            p = productos[item["producto"].id]
            if not p.disponible:
                errores.append(f"{p.nombre} no está disponible.")
            elif p.stock < item["cantidad"]:
                errores.append(f"Stock insuficiente de {p.nombre} (quedan {p.stock}).")
        if errores:
            raise serializers.ValidationError({"items": errores})

        pedido = Pedido.objects.create(
            cliente=self.context["request"].user,
            hora_retiro=datos["hora_retiro"],
            observacion=datos.get("observacion", ""),
        )
        total = 0
        for item in datos["items"]:
            p = productos[item["producto"].id]
            DetallePedido.objects.create(
                pedido=pedido, producto=p, cantidad=item["cantidad"], precio_unitario=p.precio  # precio vigente
            )
            p.stock -= item["cantidad"]
            p.save(update_fields=["stock"])
            total += p.precio * item["cantidad"]
        pedido.total = total
        pedido.save(update_fields=["total"])
        return pedido

    def to_representation(self, pedido):
        return PedidoSerializer(pedido).data
