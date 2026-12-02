from django.contrib import admin

from .models import Categoria, Producto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nombre", "descripcion"]


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ["codigo", "nombre", "categoria", "precio", "stock", "disponible"]
    list_filter = ["categoria", "disponible"]
    search_fields = ["codigo", "nombre"]
