"""
python manage.py cargar_datos

Carga los datos de prueba (RF-01). Se puede ejecutar varias veces sin duplicar nada.
  - 5 categorías y 22 productos (CAF-004 y CAF-015 sin stock; CAF-010 y CAF-020 no disponibles)
  - Usuarios: encargado / Encargado123!   cliente1 / Cliente123!   cliente2 / Cliente123!
"""
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from catalogo.models import Categoria, Producto

CATEGORIAS = {
    "Cafés": "Preparaciones con café de grano",
    "Té e infusiones": "Tés, hierbas y bebidas calientes",
    "Pastelería": "Dulces del día",
    "Sándwiches": "Opciones saladas",
    "Bebidas frías": "Jugos, bebidas y frappés",
}

# (código, nombre, categoría, precio, stock, disponible)
PRODUCTOS = [
    ("CAF-001", "Espresso", "Cafés", 1500, 50, True),
    ("CAF-002", "Americano", "Cafés", 1800, 50, True),
    ("CAF-003", "Cappuccino", "Cafés", 2500, 40, True),
    ("CAF-004", "Latte vainilla", "Cafés", 2800, 0, True),          # sin stock
    ("CAF-005", "Mocaccino", "Cafés", 2900, 25, True),
    ("CAF-006", "Té negro", "Té e infusiones", 1200, 30, True),
    ("CAF-007", "Té verde", "Té e infusiones", 1200, 30, True),
    ("CAF-008", "Infusión de menta", "Té e infusiones", 1100, 20, True),
    ("CAF-009", "Chocolate caliente", "Té e infusiones", 2200, 15, True),
    ("CAF-010", "Chai latte", "Té e infusiones", 2600, 10, False),  # no disponible
    ("CAF-011", "Medialuna", "Pastelería", 900, 60, True),
    ("CAF-012", "Brownie", "Pastelería", 1500, 20, True),
    ("CAF-013", "Cheesecake frutos rojos", "Pastelería", 2800, 8, True),
    ("CAF-014", "Muffin de arándanos", "Pastelería", 1700, 12, True),
    ("CAF-015", "Kuchen de manzana", "Pastelería", 2300, 0, True),  # sin stock
    ("CAF-016", "Barros Luco", "Sándwiches", 4500, 10, True),
    ("CAF-017", "Ave palta", "Sándwiches", 3900, 12, True),
    ("CAF-018", "Vegetariano", "Sándwiches", 3700, 8, True),
    ("CAF-019", "Jugo natural de naranja", "Bebidas frías", 2000, 20, True),
    ("CAF-020", "Frappé de caramelo", "Bebidas frías", 3200, 10, False),  # no disponible
    ("CAF-021", "Agua mineral", "Bebidas frías", 800, 40, True),
    ("CAF-022", "Limonada menta jengibre", "Bebidas frías", 2400, 15, True),
]

USUARIOS = [
    # (usuario, contraseña, nombre, apellido, grupo o None si es cliente)
    ("encargado", "Encargado123!", "Elena", "Fiores", "encargado"),
    ("barista", "Barista123!", "Bruno", "Pérez", "barista"),
    ("cliente1", "Cliente123!", "Camila", "Rojas", None),
    ("cliente2", "Cliente123!", "Diego", "Muñoz", None),
]

class Command(BaseCommand):
    help = "Carga categorías, productos y usuarios de prueba."

    def handle(self, *args, **opciones):
        categorias = {}
        for nombre, desc in CATEGORIAS.items():
            categorias[nombre], _ = Categoria.objects.get_or_create(nombre=nombre, defaults={"descripcion": desc})

        for codigo, nombre, cat, precio, stock, disponible in PRODUCTOS:
            Producto.objects.update_or_create(
                codigo=codigo,
                defaults={"nombre": nombre, "categoria": categorias[cat], "precio": precio,
                          "stock": stock, "disponible": disponible},
            )


        for username, clave, nombre, apellido, nombre_grupo in USUARIOS:
            user, creado = User.objects.get_or_create(
                username=username, defaults={"first_name": nombre, "last_name": apellido}
            )
            if creado:
                user.set_password(clave)
                user.save()
            if nombre_grupo:
                grupo, _ = Group.objects.get_or_create(name=nombre_grupo)
                user.groups.add(grupo)

        self.stdout.write(self.style.SUCCESS(
            f"Datos cargados: {Categoria.objects.count()} categorías, {Producto.objects.count()} productos, "
            f"{User.objects.count()} usuarios."
        ))
