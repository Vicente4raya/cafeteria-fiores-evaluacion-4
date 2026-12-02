import re

from rest_framework import serializers

from .models import PRECIO_MAX, PRECIO_MIN, Categoria, Producto


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion"]

    def validate_nombre(self, valor):
        valor = valor.strip()
        repetida = Categoria.objects.filter(nombre__iexact=valor)
        if self.instance:
            repetida = repetida.exclude(pk=self.instance.pk)
        if repetida.exists():
            raise serializers.ValidationError("Ya existe una categoría con ese nombre.")
        return valor


class ProductoSerializer(serializers.ModelSerializer):
    # Se declaran a mano para que los mensajes de error sean siempre los nuestros, en español
    codigo = serializers.CharField(max_length=7, error_messages={"blank": "El código es obligatorio."})
    precio = serializers.IntegerField(error_messages={"invalid": "El precio debe ser un número entero."})
    stock = serializers.IntegerField(default=0, error_messages={"invalid": "El stock debe ser un número entero."})

    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)
    agotado = serializers.BooleanField(read_only=True)

    class Meta:
        model = Producto
        fields = [
            "id", "codigo", "nombre", "descripcion", "precio", "stock",
            "disponible", "agotado", "categoria", "categoria_nombre",
        ]
        mensaje_categoria = "Selecciona una categoría."
        extra_kwargs = {
            "categoria": {"error_messages": {
                "null": mensaje_categoria, "required": mensaje_categoria,
                "does_not_exist": "La categoría no existe.", "incorrect_type": mensaje_categoria,
            }},
        }

    # --- Validaciones por campo (RF-03). Si fallan, la API responde 400 con {"campo": ["mensaje"]} ---

    def validate_codigo(self, valor):
        valor = valor.strip().upper()
        if not re.fullmatch(r"CAF-\d{3}", valor):
            raise serializers.ValidationError("El código debe tener el formato CAF-000 (CAF- y tres dígitos).")
        repetido = Producto.objects.filter(codigo=valor)
        if self.instance:  # al editar, no compararse consigo mismo
            repetido = repetido.exclude(pk=self.instance.pk)
        if repetido.exists():
            raise serializers.ValidationError("Ya existe un producto con ese código.")
        return valor

    def validate_precio(self, valor):
        if not PRECIO_MIN <= valor <= PRECIO_MAX:
            raise serializers.ValidationError("El precio debe estar entre $100 y $20.000.")
        return valor

    def validate_stock(self, valor):
        if valor < 0:
            raise serializers.ValidationError("El stock no puede ser negativo.")
        return valor
