"""
Pruebas de la API (una o más por cada regla del enunciado).
Ejecutar:  python manage.py test
"""
from datetime import datetime, time
from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.utils import timezone
from rest_framework.test import APITestCase

from catalogo.models import Categoria, Producto
from pedidos.models import Pedido


def a_las(h, m=0):
    """Simula que 'ahora' son las h:m de hoy."""
    return timezone.make_aware(datetime.combine(timezone.localdate(), time(h, m)))


class Base(APITestCase):
    def setUp(self):
        grupo = Group.objects.create(name="encargado")
        self.encargado = User.objects.create_user("encargado", password="Encargado123!")
        self.encargado.groups.add(grupo)
        self.c1 = User.objects.create_user("cliente1", password="Cliente123!")
        self.c2 = User.objects.create_user("cliente2", password="Cliente123!")
        self.cafes = Categoria.objects.create(nombre="Cafés")
        self.vacia = Categoria.objects.create(nombre="Vacía")
        self.espresso = Producto.objects.create(codigo="CAF-001", nombre="Espresso", precio=1500, stock=20, categoria=self.cafes)
        self.latte = Producto.objects.create(codigo="CAF-002", nombre="Latte", precio=2500, stock=3, categoria=self.cafes)
        self.agotado = Producto.objects.create(codigo="CAF-003", nombre="Mocca", precio=2000, stock=0, categoria=self.cafes)
        self.no_disp = Producto.objects.create(codigo="CAF-004", nombre="Chai", precio=2000, stock=5, disponible=False, categoria=self.cafes)
        # Por defecto "ahora" son las 10:00
        p = patch("pedidos.reglas.ahora", return_value=a_las(10))
        p.start()
        self.addCleanup(p.stop)

    def entrar(self, usuario, clave):
        r = self.client.post("/api/auth/login/", {"username": usuario, "password": clave})
        self.assertEqual(r.status_code, 200, r.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {r.data['access']}")
        return r.data

    def como_encargado(self):
        return self.entrar("encargado", "Encargado123!")

    def como_cliente(self, n=1):
        return self.entrar(f"cliente{n}", "Cliente123!")

    def pedir(self, items, hora="11:00", **extra):
        return self.client.post("/api/pedidos/", {"hora_retiro": hora, "items": items, **extra}, format="json")


# ---------------- RF-02 Autenticación ----------------
class AutenticacionTests(Base):
    def test_login_incorrecto(self):
        r = self.client.post("/api/auth/login/", {"username": "cliente1", "password": "mala"})
        self.assertEqual(r.status_code, 401)

    def test_sin_token_responde_401(self):
        for url in ["/api/me/", "/api/productos/", "/api/categorias/", "/api/pedidos/"]:
            self.assertEqual(self.client.get(url).status_code, 401, url)

    def test_access_dura_30_minutos(self):
        from rest_framework_simplejwt.tokens import AccessToken
        token = AccessToken(self.como_cliente()["access"])
        self.assertEqual(token["exp"] - token["iat"], 30 * 60)

    def test_refresh_entrega_nuevo_access(self):
        tokens = self.como_cliente()
        self.client.credentials()
        r = self.client.post("/api/auth/refresh/", {"refresh": tokens["refresh"]})
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)

    def test_me_devuelve_rol(self):
        self.como_cliente()
        self.assertEqual(self.client.get("/api/me/").data["rol"], "cliente")
        self.como_encargado()
        self.assertEqual(self.client.get("/api/me/").data["rol"], "encargado")


# ---------------- RF-01 / RF-03 Catálogo ----------------
class CatalogoTests(Base):
    def test_paginacion_de_10(self):
        for i in range(5, 20):
            Producto.objects.create(codigo=f"CAF-{i:03d}", nombre=f"P{i}", precio=1000, stock=1, categoria=self.cafes)
        self.como_cliente()
        r = self.client.get("/api/productos/")
        self.assertEqual(len(r.data["results"]), 10)
        self.assertEqual(r.data["count"], 19)

    def test_buscar_por_nombre_o_codigo_y_filtros(self):
        self.como_cliente()
        self.assertEqual(self.client.get("/api/productos/?buscar=latte").data["count"], 1)
        self.assertEqual(self.client.get("/api/productos/?buscar=CAF-00").data["count"], 4)
        self.assertEqual(self.client.get(f"/api/productos/?categoria={self.vacia.id}").data["count"], 0)
        self.assertEqual(self.client.get("/api/productos/?disponible=false").data["count"], 1)

    def test_crud_encargado_con_codigos_http(self):
        self.como_encargado()
        r = self.client.post("/api/productos/", {"codigo": "CAF-100", "nombre": "Ristretto", "precio": 1400, "stock": 5, "categoria": self.cafes.id})
        self.assertEqual(r.status_code, 201)
        pid = r.data["id"]
        self.assertEqual(self.client.get(f"/api/productos/{pid}/").status_code, 200)
        self.assertEqual(self.client.patch(f"/api/productos/{pid}/", {"precio": 1600}).status_code, 200)
        self.assertEqual(self.client.delete(f"/api/productos/{pid}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/productos/{pid}/").status_code, 404)

    def test_validaciones_con_error_por_campo(self):
        self.como_encargado()
        r = self.client.post("/api/productos/", {"codigo": "CF-1", "nombre": "X", "precio": 50, "stock": -1, "categoria": self.cafes.id})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.data), {"codigo", "precio", "stock"})
        r = self.client.post("/api/productos/", {"codigo": "CAF-200", "nombre": "X", "precio": 20001, "categoria": self.cafes.id})
        self.assertIn("precio", r.data)
        r = self.client.post("/api/productos/", {"codigo": "CAF-001", "nombre": "X", "precio": 100, "categoria": self.cafes.id})
        self.assertIn("codigo", r.data)  # código repetido

    def test_limites_de_precio_validos(self):
        self.como_encargado()
        for i, precio in enumerate([100, 20000]):
            r = self.client.post("/api/productos/", {"codigo": f"CAF-30{i}", "nombre": "X", "precio": precio, "categoria": self.cafes.id})
            self.assertEqual(r.status_code, 201, r.data)

    def test_cliente_no_puede_modificar_403(self):
        self.como_cliente()
        self.assertEqual(self.client.post("/api/categorias/", {"nombre": "Nueva"}).status_code, 403)
        self.assertEqual(self.client.patch(f"/api/productos/{self.espresso.id}/", {"precio": 1}).status_code, 403)
        self.assertEqual(self.client.delete(f"/api/productos/{self.espresso.id}/").status_code, 403)

    def test_eliminar_protegidos_responde_409(self):
        self.como_encargado()
        r = self.client.delete(f"/api/categorias/{self.cafes.id}/")
        self.assertEqual(r.status_code, 409)
        self.assertIn("detail", r.data)
        self.assertEqual(self.client.delete(f"/api/categorias/{self.vacia.id}/").status_code, 204)
        self.como_cliente()
        self.pedir([{"producto": self.espresso.id, "cantidad": 1}])
        self.como_encargado()
        self.assertEqual(self.client.delete(f"/api/productos/{self.espresso.id}/").status_code, 409)


# ---------------- RF-04 Pedidos ----------------
class PedidoTests(Base):
    def test_crear_pedido_calcula_total_y_descuenta_stock(self):
        self.como_cliente()
        r = self.pedir([{"producto": self.espresso.id, "cantidad": 2}, {"producto": self.latte.id, "cantidad": 1}], observacion="sin azúcar")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["total"], 2 * 1500 + 2500)
        self.assertEqual(r.data["estado"], "pendiente")
        self.espresso.refresh_from_db()
        self.assertEqual(self.espresso.stock, 18)

    def test_usa_precio_vigente(self):
        self.espresso.precio = 1700
        self.espresso.save()
        self.como_cliente()
        r = self.pedir([{"producto": self.espresso.id, "cantidad": 1}])
        self.assertEqual(r.data["detalles"][0]["precio_unitario"], 1700)

    def test_maximo_10_unidades(self):
        self.como_cliente()
        r = self.pedir([{"producto": self.espresso.id, "cantidad": 9}, {"producto": self.latte.id, "cantidad": 2}])
        self.assertEqual(r.status_code, 400)
        self.assertIn("items", r.data)
        self.assertEqual(self.pedir([{"producto": self.espresso.id, "cantidad": 10}]).status_code, 201)

    def test_hora_fuera_de_horario(self):
        self.como_cliente()
        for hora in ["07:59", "18:01"]:
            r = self.pedir([{"producto": self.espresso.id, "cantidad": 1}], hora=hora)
            self.assertEqual(r.status_code, 400, hora)
            self.assertIn("hora_retiro", r.data)

    def test_anticipacion_de_20_minutos(self):
        self.como_cliente()  # ahora = 10:00
        self.assertEqual(self.pedir([{"producto": self.espresso.id, "cantidad": 1}], hora="10:19").status_code, 400)
        self.assertEqual(self.pedir([{"producto": self.espresso.id, "cantidad": 1}], hora="10:20").status_code, 201)

    def test_todo_o_nada(self):
        self.como_cliente()
        # el espresso tiene stock, pero el latte no alcanza -> no se crea nada ni se descuenta
        r = self.pedir([{"producto": self.espresso.id, "cantidad": 2}, {"producto": self.latte.id, "cantidad": 5}])
        self.assertEqual(r.status_code, 400)
        self.espresso.refresh_from_db()
        self.assertEqual(self.espresso.stock, 20)
        self.assertEqual(Pedido.objects.count(), 0)

    def test_agotado_y_no_disponible_se_rechazan(self):
        self.como_cliente()
        self.assertEqual(self.pedir([{"producto": self.agotado.id, "cantidad": 1}]).status_code, 400)
        self.assertEqual(self.pedir([{"producto": self.no_disp.id, "cantidad": 1}]).status_code, 400)

    def test_encargado_no_crea_pedidos(self):
        self.como_encargado()
        self.assertEqual(self.pedir([{"producto": self.espresso.id, "cantidad": 1}]).status_code, 403)

    def test_pedido_ajeno_responde_404(self):
        self.como_cliente(1)
        pid = self.pedir([{"producto": self.espresso.id, "cantidad": 1}]).data["id"]
        self.como_cliente(2)
        self.assertEqual(self.client.get(f"/api/pedidos/{pid}/").status_code, 404)
        self.assertEqual(self.client.post(f"/api/pedidos/{pid}/cancelar/").status_code, 404)
        self.assertEqual(self.client.get("/api/pedidos/").data["count"], 0)

    def test_cancelar_pendiente_repone_stock(self):
        self.como_cliente()
        pid = self.pedir([{"producto": self.latte.id, "cantidad": 3}]).data["id"]
        r = self.client.post(f"/api/pedidos/{pid}/cancelar/")
        self.assertEqual(r.data["estado"], "cancelado")
        self.latte.refresh_from_db()
        self.assertEqual(self.latte.stock, 3)
        # no se puede cancelar dos veces
        self.assertEqual(self.client.post(f"/api/pedidos/{pid}/cancelar/").status_code, 400)

    def test_no_se_cancela_si_ya_avanzo(self):
        self.como_cliente()
        pid = self.pedir([{"producto": self.espresso.id, "cantidad": 1}]).data["id"]
        self.como_encargado()
        self.client.post(f"/api/pedidos/{pid}/avanzar/")
        self.como_cliente()
        self.assertEqual(self.client.post(f"/api/pedidos/{pid}/cancelar/").status_code, 400)

    def test_encargado_avanza_en_orden(self):
        self.como_cliente()
        pid = self.pedir([{"producto": self.espresso.id, "cantidad": 1}]).data["id"]
        self.assertEqual(self.client.post(f"/api/pedidos/{pid}/avanzar/").status_code, 403)  # cliente no puede
        self.como_encargado()
        estados = [self.client.post(f"/api/pedidos/{pid}/avanzar/").data["estado"] for _ in range(3)]
        self.assertEqual(estados, ["en_preparacion", "listo", "entregado"])
        self.assertEqual(self.client.post(f"/api/pedidos/{pid}/avanzar/").status_code, 400)  # no hay siguiente

    def test_encargado_ve_pedidos_del_dia_filtrados(self):
        self.como_cliente(1)
        self.pedir([{"producto": self.espresso.id, "cantidad": 1}])
        self.como_cliente(2)
        pid = self.pedir([{"producto": self.espresso.id, "cantidad": 1}]).data["id"]
        Pedido.objects.create(cliente=self.c1, hora_retiro=time(9), fecha=timezone.localdate().replace(year=2020))
        self.como_encargado()
        self.client.post(f"/api/pedidos/{pid}/avanzar/")
        self.assertEqual(self.client.get("/api/pedidos/").data["count"], 2)  # el de 2020 no aparece
        self.assertEqual(self.client.get("/api/pedidos/?estado=pendiente").data["count"], 1)
