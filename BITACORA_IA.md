# Bitácora de uso de IA — Evaluación N°4

**Herramienta usada:** Claude (asistente de IA con agente que escribe y ejecuta código), por chat y por voz.
**Cómo la usé:** le pedí que construyera el proyecto completo y fui revisando el resultado contra el enunciado, las pruebas automáticas y la aplicación funcionando en el navegador.

## 1. Registro de solicitudes

| # | Qué solicité | Qué obtuve | Qué hice con eso |
|---|---|---|---|
| 1 | Calcular qué puntaje necesito para un 6,7 según la rúbrica | Necesito 96 de 100 puntos y qué criterios conviene asegurar | **Aceptado** |
| 2 | Construir el proyecto (sin haberle pasado todavía el enunciado) | Una tienda de tecnología genérica con Django + React | **Descartado**: no correspondía a la Cafetería Fiores (ver error 1) |
| 3 | Rehacer el proyecto con el PDF del enunciado | API con DRF y JWT, catálogo, pedidos con reglas, front React con roles | **Aceptado con correcciones** (errores 4 a 8); los errores 2 y 3 venían de la primera versión y los revisé para que no se repitieran |
| 4 | Datos de prueba | Comando `cargar_datos`: 5 categorías, 22 productos (2 sin stock y 2 no disponibles), 1 encargado y 2 clientes | **Aceptado** |
| 5 | Pruebas automáticas de cada regla | 25 pruebas con Django `APITestCase`, simulando la hora actual | **Aceptado** |
| 6 | Prueba de punta a punta en el navegador | Script con 24 comprobaciones (login, carrito, pedido, roles, renovación de token, 409…) | **Aceptado**; reveló los errores 5 y 7 |
| 7 | Configuración de despliegue | `render.yaml`, `build.sh`, `netlify.toml`, `_redirects` | **Aceptado**; el despliegue real lo hago yo con mis cuentas |
| 8 | Un proyecto B con un cambio de práctica para la defensa | Copia del proyecto con un campo nuevo y su validación, explicada paso a paso | **Aceptado** (fuera de este repositorio) |

## 2. Errores de la IA que detecté y cómo los resolví

### Error 1 — Construyó un proyecto que no era el pedido
- **Qué pasó:** sin el enunciado, la IA supuso una "tienda de tecnología" y tomó decisiones que contradicen los requerimientos:
  - catálogo público sin token (RF-02 exige token en todo salvo el login);
  - páginas de 12 elementos en vez de 10;
  - token de acceso de 5 minutos en vez de 30;
  - roles admin/cliente en vez de encargado/cliente;
  - sin hora de retiro, sin códigos `CAF-000` y con estados de pedido distintos.
- **Cómo lo detecté:** al comparar el resultado con el PDF del enunciado.
- **Cómo lo resolví:** le entregué el PDF y rehízo el proyecto requerimiento por requerimiento. Cada regla tiene una prueba automática que la comprueba (por ejemplo, `test_sin_token_responde_401`, `test_paginacion_de_10` y `test_access_dura_30_minutos`).

### Error 2 — Clave secreta escrita en el código
- **Qué pasó:** en la primera versión, `settings.py` traía una `SECRET_KEY` de respaldo escrita en el código. El enunciado prohíbe que haya claves en el repositorio.
- **Cómo lo resolví:**
  - Sin `DJANGO_SECRET_KEY`, la API ahora se niega a arrancar en producción (`ImproperlyConfigured`).
  - En desarrollo genera una clave temporal al azar.
  - En Render la clave la genera la plataforma (`generateValue: true`).
  - Lo comprobé ejecutando `manage.py check` con `DEBUG=False` y sin la variable: falla con el mensaje esperado.

### Error 3 — `requirements.txt` incompleto
- **Qué pasó:** la IA armó `requirements.txt` filtrando `pip freeze`, pero dejó fuera `djangorestframework-simplejwt`. Ese paquete aparece con guion bajo y no calzó con el filtro. En Render, el build habría fallado al importar SimpleJWT.
- **Cómo lo detecté:** revisando el archivo línea por línea.
- **Cómo lo resolví:** lo agregué. Además probé una instalación limpia desde un clon del repositorio.

### Error 4 — Código innecesariamente complicado en el serializer
- **Qué pasó:** para que los mensajes de error salieran en español, la IA sobrescribió `get_fields()` en `ProductoSerializer` y reemplazó los validadores en tiempo de ejecución. Funcionaba, pero era difícil de entender y de explicar en la defensa.
- **Cómo lo resolví:** le pedí una versión más simple. Ahora `codigo`, `precio` y `stock` se declaran como campos explícitos y cada regla va en su `validate_<campo>()`.

### Error 5 — La cancelación no se reflejaba en pantalla
- **Qué pasó:** al cancelar un pedido aparecía "Pedido cancelado", pero la tarjeta seguía diciendo "Pendiente" un momento. El mensaje se mostraba antes de recargar la lista.
- **Cómo lo detecté:** en la prueba del navegador y en la captura de pantalla.
- **Cómo lo resolví:** la pantalla ahora reemplaza el pedido con la respuesta de la API apenas llega.

### Error 6 — Componente con el nombre de algo de JavaScript
- **Qué pasó:** la IA creó un componente React llamado `Error`, que tapa la clase `Error` nativa de JavaScript y puede causar fallas confusas.
- **Cómo lo resolví:** lo renombré a `MensajeError` (y su par, `MensajeExito`).

### Error 7 — Mensaje de error poco claro
- **Qué pasó:** al crear un producto sin categoría, bajo el campo salía el mensaje por defecto de DRF, "Este campo no puede ser nulo.", que no le dice al encargado qué hacer.
- **Cómo lo resolví:** configuré `error_messages` para que diga "Selecciona una categoría.".

### Error 8 — El proyecto no arrancaba siguiendo el README
- **Qué pasó:** al hacer una instalación limpia (clonar el repositorio, copiar `.env.example` a `.env` y ejecutar `migrate`), Django falló con *"settings.DATABASES is improperly configured"*. El `.env.example` trae `DATABASE_URL=` vacío, y la configuración trataba ese texto vacío como una URL válida en vez de usar SQLite.
- **Cómo lo detecté:** probando el proyecto desde cero en un entorno nuevo, como lo haría el docente.
- **Cómo lo resolví:** ahora `settings.py` usa SQLite cuando `DATABASE_URL` no existe **o está vacía**. Repetí la instalación limpia: migraciones, datos de prueba y las 25 pruebas pasan.

## 3. Análisis crítico
- **La IA no conoce el contexto si no se lo doy.** El error más caro (el 1) vino de pedir sin entregar el enunciado. Desde entonces le pasé siempre el requerimiento exacto.
- **"Funciona" no basta: tiene que poder explicarse.** El error 4 no era un bug, pero en la defensa tengo que explicar y modificar el código, así que preferí la versión simple.
- **Las pruebas atrapan lo que la revisión a ojo no ve.** Los errores 5 y 7 aparecieron recién al usar la aplicación en un navegador, y el 8 al instalar el proyecto desde cero. Las 25 pruebas de la API me dan confianza para hacer cambios sin romper reglas.
- **La seguridad va en la API.** Comprobé que el cliente no puede ver pedidos ajenos (404) ni modificar el catálogo (403), aunque el front esconda esos botones.
- **Lo que hice yo:** revisar contra el enunciado, decidir qué aceptar o descartar, desplegar con mis cuentas y preparar la defensa con el proyecto B.
