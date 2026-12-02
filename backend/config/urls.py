from django.contrib import admin
from django.urls import include, path

from usuarios.views import MeView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("usuarios.urls")),
    path("api/me/", MeView.as_view(), name="me"),
    path("api/", include("catalogo.urls")),
    path("api/", include("pedidos.urls")),
]
