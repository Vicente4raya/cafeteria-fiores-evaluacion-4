from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

PRECIO_MIN = 100
PRECIO_MAX = 20000

validar_codigo = RegexValidator(
    regex=r"^CAF-\d{3}$",
    message="El código debe tener el formato CAF-000 (CAF- y tres dígitos).",
)


class Categoria(models.Model):
    nombre = models.CharField(max_length=60, unique=True)
    descripcion = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "categoría"
        verbose_name_plural = "categorías"

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    codigo = models.CharField(max_length=7, unique=True, validators=[validar_codigo])
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=250, blank=True)
    precio = models.PositiveIntegerField(
        validators=[MinValueValidator(PRECIO_MIN), MaxValueValidator(PRECIO_MAX)]
    )
    stock = models.PositiveIntegerField(default=0)
    disponible = models.BooleanField(default=True)
    # PROTECT: no se puede borrar una categoría que tenga productos (la API responde 409)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="productos")

    class Meta:
        ordering = ["codigo"]

    def __str__(self):
        return f"{self.codigo} {self.nombre}"

    @property
    def agotado(self):
        return self.stock == 0
