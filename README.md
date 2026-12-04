# Cafetería Fiores — API RESTful (Django REST Framework) + cliente React

Sistema de pedidos de la Cafetería Fiores: los **clientes** ven el catálogo, arman un carrito y piden con hora de retiro, y el **encargado** administra los productos y avanza los pedidos del día.
Back end con Django REST Framework y JWT (SimpleJWT); front end en React (Vite).

## URLs publicadas

| Parte | URL |
|---|---|
| Front end (Netlify) | https://cafeteria-fiores-ev4.netlify.app |
| API (Render) | https://fiores-api.onrender.com/api/ |

> En el plan gratuito de Render la API se suspende tras ~15 minutos sin uso: la primera petición puede tardar cerca de un minuto en responder.

## Usuarios de prueba

| Usuario | Contraseña | Rol |
|---|---|---|
| `encargado` | `Encargado123!` | encargado |
| `cliente1` | `Cliente123!` | cliente |
| `cliente2` | `Cliente123!` | cliente |

## Estructura

```
backend/
  config/      settings (variables de entorno), urls, paginación
  usuarios/    login JWT, /api/me/, roles (roles.py)
  catalogo/    Categoria, Producto, comando cargar_datos
  pedidos/     Pedido, DetallePedido, reglas.py (reglas de la Evaluación N°3)
  tests/       25 pruebas automáticas
  requirements.txt · build.sh · .env.example
frontend/
  src/api/cliente.js          axios + token automático + renovación
  src/context/                AuthContext (sesión) · CarritoContext
  src/components/             Menu, RutaProtegida, Estado (cargando/éxito/error), Paginacion
  src/pages/cliente/          Catálogo, Carrito, Mis pedidos
  src/pages/encargado/        Productos, Pedidos del día
  netlify.toml · public/_redirects · vercel.json   (recarga de rutas)
render.yaml · BITACORA_IA.md
```

## Ejecutar localmente

Requisitos: Python 3.12 o superior y Node.js 20 o superior.

**Back end**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # Mac/Linux: cp .env.example .env   -> poner DJANGO_DEBUG=True
python manage.py migrate
python manage.py cargar_datos     # categorías, productos y usuarios de prueba
python manage.py runserver        # http://localhost:8000/api/
python manage.py test             # 25 pruebas
```

**Front end** (en otra terminal)
```bash
cd frontend
npm install
copy .env.example .env            # VITE_API_URL=http://localhost:8000/api
npm run dev                       # http://localhost:5173
```

## Variables de entorno

**backend/.env** (no se sube al repositorio)

| Variable | Para qué sirve |
|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django. Obligatoria con DEBUG desactivado. |
| `DJANGO_DEBUG` | `True` en desarrollo, `False` en producción |
| `DJANGO_ALLOWED_HOSTS` | Dominios desde los que se puede acceder a la API, separados por coma |
| `CORS_ALLOWED_ORIGINS` | URL del front end autorizado a llamar a la API |
| `CSRF_TRUSTED_ORIGINS` | URL de la API (para el panel /admin en producción) |
| `DATABASE_URL` | Conexión a PostgreSQL. Si está vacía se usa SQLite |
| `JWT_ACCESS_MINUTES` | Duración del token de acceso (30) |
| `JWT_REFRESH_DAYS` | Duración del token de refresco (1) |

**frontend/.env**

| Variable | Para qué sirve |
|---|---|
| `VITE_API_URL` | URL de la API terminada en `/api` |

## Endpoints de la API

Todos exigen `Authorization: Bearer <access>` (sin token responden **401**), salvo login y refresh.
Las listas vienen paginadas de 10 en 10: `{count, next, previous, results}`.

| Método | Endpoint | Quién | Descripción | Respuestas |
|---|---|---|---|---|
| POST | `/api/auth/login/` | público | `{username, password}` → `{access, refresh}` | 200, 401 |
| POST | `/api/auth/refresh/` | público | `{refresh}` → nuevo `access` (y nuevo `refresh`) | 200, 401 |
| POST | `/api/auth/logout/` | con sesión | Invalida el refresh | 205, 400 |
| GET | `/api/me/` | con sesión | Usuario conectado y su `rol` (`cliente` / `encargado`) | 200 |
| GET | `/api/categorias/` | con sesión | Lista de categorías | 200 |
| POST | `/api/categorias/` | encargado | Crear categoría | 201, 400, 403 |
| GET | `/api/categorias/{id}/` | con sesión | Detalle | 200, 404 |
| PUT/PATCH | `/api/categorias/{id}/` | encargado | Editar | 200, 400, 403, 404 |
| DELETE | `/api/categorias/{id}/` | encargado | Eliminar (409 si tiene productos) | 204, 403, 404, 409 |
| GET | `/api/productos/` | con sesión | Lista. Filtros: `?buscar=` (nombre o código), `?categoria=<id>`, `?disponible=true\|false`, `?page=` | 200 |
| POST | `/api/productos/` | encargado | Crear producto | 201, 400, 403 |
| GET | `/api/productos/{id}/` | con sesión | Detalle | 200, 404 |
| PUT/PATCH | `/api/productos/{id}/` | encargado | Editar | 200, 400, 403, 404 |
| DELETE | `/api/productos/{id}/` | encargado | Eliminar (409 si figura en un pedido) | 204, 403, 404, 409 |
| GET | `/api/pedidos/` | con sesión | Cliente: sus pedidos. Encargado: pedidos del día. Filtro `?estado=` | 200 |
| POST | `/api/pedidos/` | cliente | `{hora_retiro, observacion?, items:[{producto, cantidad}]}` | 201, 400, 403 |
| GET | `/api/pedidos/{id}/` | con sesión | Detalle (un pedido ajeno → 404) | 200, 404 |
| POST | `/api/pedidos/{id}/cancelar/` | cliente | Cancela un pedido Pendiente y repone el stock | 200, 400, 403, 404 |
| POST | `/api/pedidos/{id}/avanzar/` | encargado | Pendiente → En preparación → Listo → Entregado | 200, 400, 403, 404 |

### Validaciones y reglas (todas en la API)
- **Producto:** código con formato `CAF-000` y único; precio entre $100 y $20.000; stock no negativo. Los errores vienen por campo: `{"precio": ["El precio debe estar entre $100 y $20.000."]}`.
- **Pedido:**
  - Máximo 10 unidades en total.
  - Hora de retiro entre 08:00 y 18:00, con al menos 20 minutos de anticipación.
  - Productos disponibles y con stock.
  - Sin productos repetidos.
  - Se confirma **todo o nada** (transacción) con el precio vigente; la API calcula el total y descuenta el stock.
- **Acceso:**
  - El cliente solo lee el catálogo; si intenta modificarlo, recibe 403.
  - Solo ve sus propios pedidos: uno ajeno responde 404.
  - El encargado no crea pedidos.

### Ejemplo
```bash
curl -X POST https://<api>/api/auth/login/ -H "Content-Type: application/json" \
     -d '{"username":"cliente1","password":"Cliente123!"}'
curl https://<api>/api/me/ -H "Authorization: Bearer <access>"
```

## Despliegue

**API en Render**
1. Sube el repositorio a GitHub.
2. En Render: **New → Blueprint** y elige el repositorio. `render.yaml` crea la base PostgreSQL y el servicio web; `build.sh` instala, migra y carga los datos de prueba.
3. Cuando tengas la URL de Netlify, completa en Render `CORS_ALLOWED_ORIGINS=https://<tu-sitio>.netlify.app` y `CSRF_TRUSTED_ORIGINS=https://<tu-api>.onrender.com`.

**Front end en Netlify**
Opción A (la usada en este despliegue): compilar con la URL de la API y subir el resultado.
```bash
cd frontend
# Windows PowerShell: $env:VITE_API_URL="https://fiores-api.onrender.com/api"; npm run build
VITE_API_URL=https://fiores-api.onrender.com/api npm run build
```
Luego, en Netlify, arrastrar la carpeta `frontend/dist` (o un .zip de su contenido) en **Add new project → Deploy manually**.

Opción B: **Import from GitHub**, con *Base directory* `frontend` (lee `netlify.toml`) y la variable de entorno `VITE_API_URL=https://<tu-api>.onrender.com/api`.
3. `netlify.toml` y `public/_redirects` hacen que recargar cualquier ruta (por ejemplo `/mis-pedidos`) cargue bien. Para Vercel está `vercel.json`.

## Convención de commits
Cada funcionalidad tiene su propio commit, con la etiqueta `[IA]` si se hizo con apoyo de IA o `[SIN-IA]` si se hizo a mano.
