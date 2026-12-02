from django.contrib import admin

from .models import DetallePedido, Pedido


class DetalleInline(admin.TabularInline):
    model = DetallePedido
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ["id", "cliente", "fecha", "hora_retiro", "estado", "total"]
    list_filter = ["estado", "fecha"]
    inlines = [DetalleInline]
