from django.db.models import ProtectedError, Q
from rest_framework import status, viewsets
from rest_framework.response import Response

from usuarios.roles import LecturaOEncargado

from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer


class EliminarConConflictoMixin:
    """Si el registro está protegido (tiene datos relacionados) responde 409 en vez de fallar con 500."""

    mensaje_conflicto = "No se puede eliminar porque tiene datos relacionados."

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)  # 204 si se borra
        except ProtectedError:
            return Response({"detail": self.mensaje_conflicto}, status=status.HTTP_409_CONFLICT)


class CategoriaViewSet(EliminarConConflictoMixin, viewsets.ModelViewSet):
    """
    /api/categorias/       GET lista · POST crear (encargado)
    /api/categorias/<id>/  GET · PUT · PATCH · DELETE (encargado)
    """

    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [LecturaOEncargado]
    mensaje_conflicto = "No se puede eliminar la categoría porque tiene productos asociados."


class ProductoViewSet(EliminarConConflictoMixin, viewsets.ModelViewSet):
    """
    /api/productos/       GET lista · POST crear (encargado)
    /api/productos/<id>/  GET · PUT · PATCH · DELETE (encargado)

    Parámetros de consulta:
      ?buscar=texto        busca en nombre o código
      ?categoria=<id>      filtra por categoría
      ?disponible=true|false
      ?page=N              página (10 por página)
    """

    serializer_class = ProductoSerializer
    permission_classes = [LecturaOEncargado]
    mensaje_conflicto = "No se puede eliminar el producto porque figura en uno o más pedidos."

    def get_queryset(self):
        qs = Producto.objects.select_related("categoria")
        p = self.request.query_params

        if buscar := p.get("buscar", "").strip():
            qs = qs.filter(Q(nombre__icontains=buscar) | Q(codigo__icontains=buscar))
        if categoria := p.get("categoria"):
            if categoria.isdigit():
                qs = qs.filter(categoria_id=categoria)
            else:
                qs = qs.none()
        disponible = p.get("disponible", "").lower()
        if disponible in ("true", "1"):
            qs = qs.filter(disponible=True)
        elif disponible in ("false", "0"):
            qs = qs.filter(disponible=False)
        return qs
