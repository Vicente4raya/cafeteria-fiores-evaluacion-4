"""
Roles del sistema.

Un usuario es "encargado" si pertenece al grupo de Django llamado "encargado".
Cualquier otro usuario es "cliente".
"""
from rest_framework.permissions import SAFE_METHODS, BasePermission


GRUPO_ENCARGADO = "encargado"
GRUPO_BARISTA = "barista"
BARISTA = "barista"
ENCARGADO = "encargado"
CLIENTE = "cliente"


def es_encargado(user):
    return bool(user and user.is_authenticated and user.groups.filter(name=GRUPO_ENCARGADO).exists())


def es_barista(user):
    return bool(user and user.is_authenticated and user.groups.filter(name=GRUPO_BARISTA).exists())


def gestiona_pedidos(user):
    return es_encargado(user) or es_barista(user)


def rol_de(user):
    if es_encargado(user):
        return ENCARGADO 
    if es_barista(user):
        return BARISTA
    return CLIENTE


class EsEncargado(BasePermission):
    message = "Solo el encargado puede realizar esta acción."

    def has_permission(self, request, view):
        return es_encargado(request.user)


class GestionaPedidos(BasePermission):
    message = "Solo el encargado o el barista pueden realizar esta acción."

    def has_permission(self, request, view):
        return gestiona_pedidos(request.user)
    
class EsCliente(BasePermission):
    message = "Solo un cliente puede realizar esta acción."

    def has_permission(self, request, view):
        return request.user.is_authenticated and not es_encargado(request.user)


class LecturaOEncargado(BasePermission):
    """RF-04: cualquier usuario con sesión lee; solo el encargado crea, edita o elimina (si no, 403)."""

    message = "Solo el encargado puede crear, editar o eliminar."

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False  # DRF responde 401
        return request.method in SAFE_METHODS or es_encargado(request.user)
