# Tienda de juegos de mesa

Taller final de TI3041 Programación Back End. Aplicación Django con cuentas de usuario, pedidos, API REST pública, API privada protegida con JWT y despliegue en internet.

URL pública: https://layvnn.pythonanywhere.com

## Integrantes

- Lyanth Nuñez

## Funcionalidades

- Catálogo y detalle de juegos visibles sin iniciar sesión, con búsqueda por nombre y filtro por categoría.
- Registro de cuentas con correo obligatorio y único, inicio y cierre de sesión, y menú según la sesión.
- Pedidos con cuenta: el nombre y el correo salen de la cuenta, y el formulario solo pide teléfono y cantidad.
- Control de stock: cantidad entre 1 y 5, sin superar el stock, descuento automático y juegos agotados bloqueados.
- Página Mis pedidos con los pedidos de la cuenta, del más reciente al más antiguo.
- Comprobantes protegidos: un comprobante de otra cuenta responde 404.
- Panel de administración con la cuenta que hizo cada pedido.
- API pública de lectura y API privada con JWT.

## Ejecutar en local

Requiere Python 3.12 o superior y Git.

```bash
git clone https://github.com/lyanthnunez-oss/prueba3.git
cd prueba3
python -m venv .venv
```

Activar el entorno virtual:

- Windows (PowerShell): `.venv\Scripts\activate`
- Linux o Mac: `source .venv/bin/activate`

Instalar y ejecutar:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

El sitio queda en http://127.0.0.1:8000/. La base de datos de desarrollo y las imágenes ya vienen en el repositorio. Para recrear los datos de prueba se puede ejecutar `python manage.py cargar_datos`, que no duplica registros.

Si PowerShell bloquea la activación del entorno, ejecutar antes `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

### Variables de entorno

| Variable | Para qué sirve | Valor por defecto |
|---|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta del proyecto | Clave de desarrollo local |
| `DJANGO_DEBUG` | Modo depuración (`True` o `False`) | `True` |
| `DOMINIO_PUBLICO` | Dominio publicado, que se agrega a los hosts permitidos y a los orígenes CSRF de confianza | Sin definir |

En el servidor, la clave secreta y el modo depuración se configuran como variables de entorno y la clave no está en el repositorio.

## Usuarios de prueba

| Usuario | Contraseña | Grupo | Staff | Superusuario |
|---|---|---|---|---|
| admin | Inacap.2026 | Ninguno | Sí | Sí |
| bodega | Inacap.2026 | Bodega | Sí | No |
| cliente1 | Inacap.2026 | Ninguno | No | No |
| cliente2 | Inacap.2026 | Ninguno | No | No |

`cliente1` y `cliente2` tienen al menos 2 pedidos cada uno.

## Rutas del sitio

| Ruta | Descripción | Requiere sesión |
|---|---|---|
| `/` | Catálogo con búsqueda y filtro | No |
| `/juego/<id>/` | Detalle del juego y formulario de pedido | Para pedir |
| `/registro/` | Crear cuenta | No |
| `/login/` | Iniciar sesión | No |
| `/logout/` | Cerrar sesión | Sí |
| `/mis-pedidos/` | Pedidos de la cuenta | Sí |
| `/comprobante/<codigo>/` | Comprobante de un pedido propio | Sí |
| `/admin/` | Panel de administración | Staff |

## API

Base: `https://layvnn.pythonanywhere.com/api/`

| Método | Ruta | Token | Qué hace |
|---|---|---|---|
| POST | `/api/token/` | No | Entrega el token de acceso (30 minutos) y el de renovación (1 día) |
| POST | `/api/token/refresh/` | No | Renueva el token de acceso |
| GET | `/api/categorias/` | No | Lista las categorías |
| GET | `/api/categorias/<id>/` | No | Detalle de una categoría |
| GET | `/api/juegos/` | No | Lista los juegos disponibles; admite `?categoria=2&buscar=catan` |
| GET | `/api/juegos/<id>/` | No | Detalle de un juego disponible (404 si no existe o no está disponible) |
| PATCH | `/api/juegos/<id>/` | Sí, solo staff | Modifica precio, stock o disponibilidad (403 si no es staff) |
| GET | `/api/pedidos/` | Sí | Lista solo los pedidos de la cuenta |
| GET | `/api/pedidos/<id>/` | Sí | Detalle de un pedido propio (404 si es ajeno) |
| POST | `/api/pedidos/` | Sí | Crea un pedido a nombre de la cuenta del token |

### Códigos de respuesta

| Código | Cuándo ocurre |
|---|---|
| 400 | Datos inválidos: cantidad fuera de 1 a 5, stock insuficiente, juego agotado o no disponible |
| 401 | Falta el token o está vencido |
| 403 | Una cuenta sin permiso de staff intenta modificar un juego |
| 404 | Recurso inexistente, juego no disponible para el público o pedido de otra cuenta |
| 405 | Método no permitido, por ejemplo eliminar registros o modificar pedidos |

El staff con token también ve y modifica los juegos no disponibles. El público solo ve los disponibles.

### Ejemplos con curl

Obtener los tokens:

```bash
curl -X POST https://layvnn.pythonanywhere.com/api/token/ -H "Content-Type: application/json" -d '{"username":"cliente1","password":"Inacap.2026"}'
```

Renovar el token de acceso:

```bash
curl -X POST https://layvnn.pythonanywhere.com/api/token/refresh/ -H "Content-Type: application/json" -d '{"refresh":"TOKEN_DE_RENOVACION"}'
```

Listar categorías:

```bash
curl https://layvnn.pythonanywhere.com/api/categorias/
```

Listar juegos con filtro y búsqueda:

```bash
curl "https://layvnn.pythonanywhere.com/api/juegos/?categoria=1&buscar=age"
```

Detalle de un juego:

```bash
curl https://layvnn.pythonanywhere.com/api/juegos/1/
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

### Ejemplo en PowerShell

```powershell
$t = Invoke-RestMethod -Method Post -Uri https://layvnn.pythonanywhere.com/api/token/ -ContentType "application/json" -Body '{"username":"cliente1","password":"Inacap.2026"}'
$h = @{Authorization = "Bearer $($t.access)"}
Invoke-RestMethod -Uri https://layvnn.pythonanywhere.com/api/pedidos/ -Headers $h
```

## Despliegue

La aplicación está publicada en PythonAnywhere con HTTPS. El servidor usa el modo depuración desactivado, WhiteNoise y `collectstatic` para los estilos del panel, y sirve las imágenes desde `/media/`. Los hosts permitidos y los orígenes CSRF de confianza se configuran con la variable `DOMINIO_PUBLICO`.

Para actualizar el servidor:

```bash
cd ~/prueba3
source ~/.venv/bin/activate
git pull
python manage.py migrate
python manage.py collectstatic --noinput
```

Después se pulsa Reload en la pestaña Web de PythonAnywhere.

## Uso de IA

El detalle del uso de herramientas de IA está en `USO_IA.md`.
