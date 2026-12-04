from django.db import transaction
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from catalogo.models import Producto
from usuarios.roles import EsCliente, GestionaPedidos, gestiona_pedidos

from .models import Pedido
from .serializers import CrearPedidoSerializer, PedidoSerializer


class PedidoViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                    mixins.CreateModelMixin, viewsets.GenericViewSet):
    """
    GET  /api/pedidos/                 cliente: sus pedidos · encargado: pedidos del día (?estado=pendiente)
    POST /api/pedidos/                 cliente crea un pedido
    GET  /api/pedidos/<id>/            detalle (un cliente que pide uno ajeno recibe 404)
    POST /api/pedidos/<id>/cancelar/   cliente cancela su pedido Pendiente (repone stock)
    POST /api/pedidos/<id>/avanzar/    encargado lo pasa al siguiente estado
    """

    def get_permissions(self):
        if self.action in ("create", "cancelar"):
            return [EsCliente()]
        if self.action == "avanzar":
            return [GestionaPedidos()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = Pedido.objects.select_related("cliente").prefetch_related("detalles__producto")
        usuario = self.request.user
        if gestiona_pedidos(usuario):
            qs = qs.filter(fecha=timezone.localdate())  # pedidos del día
        else:
            # Clave de la seguridad: el cliente solo "ve" sus pedidos. Uno ajeno no está
            # en este queryset, así que get_object() responde 404 (no revela que existe).
            qs = qs.filter(cliente=usuario)
        if estado := self.request.query_params.get("estado"):
            qs = qs.filter(estado=estado)
        return qs

    def get_serializer_class(self):
        return CrearPedidoSerializer if self.action == "create" else PedidoSerializer

    @action(detail=True, methods=["post"])
    def cancelar(self, request, pk=None):
        pedido = self.get_object()
        if pedido.estado != Pedido.Estado.PENDIENTE:
            return Response(
                {"detail": "Solo se puede cancelar un pedido Pendiente."}, status=status.HTTP_400_BAD_REQUEST
            )
        with transaction.atomic():
            for d in pedido.detalles.all():  # reponer stock
                producto = Producto.objects.select_for_update().get(pk=d.producto_id)
                producto.stock += d.cantidad
                producto.save(update_fields=["stock"])
            pedido.estado = Pedido.Estado.CANCELADO
            pedido.save(update_fields=["estado"])
        return Response(PedidoSerializer(pedido).data)

    @action(detail=True, methods=["post"])
    def avanzar(self, request, pk=None):
        pedido = self.get_object()
        siguiente = pedido.siguiente_estado
        if siguiente is None:
            return Response(
                {"detail": f"Un pedido {pedido.get_estado_display()} no puede avanzar."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        pedido.estado = siguiente
        pedido.save(update_fields=["estado"])
        return Response(PedidoSerializer(pedido).data)
