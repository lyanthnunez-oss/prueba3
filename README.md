# Tienda de juegos de mesa

Taller final de TI3041 Programación Back End.

URL pública: https://layvnn.pythonanywhere.com

## Integrantes

- Lyanth Nuñez

## Ejecutar en local

```bash
git clone https://github.com/lyanthnunez-oss/prueba3.git
cd prueba3
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos
python manage.py runserver
```

En Windows se activa con `.venv\Scripts\activate`. El sitio queda en http://127.0.0.1:8000/.

Variables de entorno opcionales: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` (por defecto `True` en local) y `DOMINIO_PUBLICO`.

## Usuarios de prueba

| Usuario | Contraseña | Grupo | Staff | Superusuario |
|---|---|---|---|---|
| admin | Inacap.2026 | Ninguno | Sí | Sí |
| bodega | Inacap.2026 | Bodega | Sí | No |
| cliente1 | Inacap.2026 | Ninguno | No | No |
| cliente2 | Inacap.2026 | Ninguno | No | No |

## API

Base: `https://layvnn.pythonanywhere.com/api/`

| Método | Ruta | Token | Qué hace |
|---|---|---|---|
| POST | `/api/token/` | No | Entrega token de acceso (30 minutos) y de renovación (1 día) |
| POST | `/api/token/refresh/` | No | Renueva el token de acceso |
| GET | `/api/categorias/` | No | Lista las categorías |
| GET | `/api/categorias/<id>/` | No | Detalle de una categoría |
| GET | `/api/juegos/` | No | Lista los juegos disponibles; filtros `?categoria=2&buscar=catan` |
| GET | `/api/juegos/<id>/` | No | Detalle de un juego disponible (404 si no existe o no está disponible) |
| PATCH | `/api/juegos/<id>/` | Sí, solo staff | Modifica precio, stock o disponibilidad (403 si no es staff) |
| GET | `/api/pedidos/` | Sí | Lista solo los pedidos de la cuenta |
| GET | `/api/pedidos/<id>/` | Sí | Detalle de un pedido propio (404 si es ajeno) |
| POST | `/api/pedidos/` | Sí | Crea un pedido a nombre de la cuenta del token |

Las rutas privadas sin token o con token vencido responden 401. Eliminar registros responde 405, y los pedidos no se modifican por la API.

### Ejemplos con curl

Obtener tokens:

```bash
curl -X POST https://layvnn.pythonanywhere.com/api/token/ -H "Content-Type: application/json" -d '{"username":"cliente1","password":"Inacap.2026"}'
```

Renovar el token de acceso:

```bash
curl -X POST https://layvnn.pythonanywhere.com/api/token/refresh/ -H "Content-Type: application/json" -d '{"refresh":"TOKEN_DE_RENOVACION"}'
```

Listar juegos con filtro y búsqueda:

```bash
curl "https://layvnn.pythonanywhere.com/api/juegos/?categoria=1&buscar=age"
```

Listar mis pedidos:

```bash
curl https://layvnn.pythonanywhere.com/api/pedidos/ -H "Authorization: Bearer TOKEN_DE_ACCESO"
```

Crear un pedido:

```bash
curl -X POST https://layvnn.pythonanywhere.com/api/pedidos/ -H "Authorization: Bearer TOKEN_DE_ACCESO" -H "Content-Type: application/json" -d '{"juego":1,"telefono":"+56911112222","cantidad":2}'
```

Reponer stock (solo staff):

```bash
curl -X PATCH https://layvnn.pythonanywhere.com/api/juegos/1/ -H "Authorization: Bearer TOKEN_DE_ACCESO_STAFF" -H "Content-Type: application/json" -d '{"stock":20}'
```

En PowerShell conviene usar `curl.exe` con un archivo JSON, o `Invoke-RestMethod`.