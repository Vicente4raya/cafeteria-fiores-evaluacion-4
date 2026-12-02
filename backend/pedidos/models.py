from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from catalogo.models import Producto


def hoy():
    return timezone.localdate()


class Pedido(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        EN_PREPARACION = "en_preparacion", "En preparación"
        LISTO = "listo", "Listo"
        ENTREGADO = "entregado", "Entregado"
        CANCELADO = "cancelado", "Cancelado"

    # RF-04: el encargado avanza en orden, sin retroceder ni saltarse estados
    SIGUIENTE_ESTADO = {
        Estado.PENDIENTE: Estado.EN_PREPARACION,
        Estado.EN_PREPARACION: Estado.LISTO,
        Estado.LISTO: Estado.ENTREGADO,
    }

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pedidos")
    fecha = models.DateField(default=hoy)
    hora_retiro = models.TimeField()
    observacion = models.CharField(max_length=200, blank=True)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)
    total = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado"]

    def __str__(self):
        return f"Pedido #{self.pk} de {self.cliente} ({self.get_estado_display()})"

    @property
    def siguiente_estado(self):
        return self.SIGUIENTE_ESTADO.get(self.estado)


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="detalles")
    # PROTECT: un producto que está en un pedido no se puede borrar (la API responde 409)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="detalles")
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.PositiveIntegerField()  # precio vigente al momento de pedir

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre}"
