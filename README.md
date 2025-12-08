# TemucoSoft Backend (Django REST)

Backend multi-tenant para gestion de empresas, sucursales, inventario, ventas POS, ecommerce y suscripciones, con autenticacion JWT y control de roles.

## Caracteristicas
- Roles y permisos: super_admin, admin_cliente, gerente, vendedor.
- Multi-tenant: scoping por empresa en inventario, ventas y usuarios.
- Modulos: productos, proveedores, compras (ingreso de stock), inventario, ventas POS, pedidos ecommerce con carrito, suscripciones y reportes.
- Autenticacion: JWT (SimpleJWT) y Session Auth para admin de Django.
- Datos de ejemplo: fixture `dump_sqlite_clean.json` con empresas, usuarios y catalogo.

## Stack y requisitos
- Python 3.11+ (recomendado)
- PostgreSQL 13+ (por defecto en `settings.py`)
- Pip + venv

## Instalacion rapida (PowerShell)
```pwsh
python -m venv venv
.\venv\Scripts\Activate.ps1   # o venv\Scripts\activate.bat en cmd
pip install -r requeriments.txt
```
> Si PowerShell bloquea el script, ejecuta: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

### Variables de entorno (.env)
Usa `.env.example` como base y crea tu `.env` en la raiz:
```
SECRET_KEY=tu_clave_segura
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=temucosoft
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:8000
```
Tip: para probar rapido con SQLite, cambia `DATABASES` en `temucosoft/settings.py` a `django.db.backends.sqlite3` y `NAME: BASE_DIR / "db.sqlite3"`.

## Migraciones y datos de ejemplo
```pwsh
python manage.py migrate
python manage.py loaddata dump_sqlite_clean.json   # crea empresas/usuarios/productos de demo
```

### Usuarios de prueba (fixture)
- `super_admin` (empresa proveedora TemucoSoft) — define clave con `python manage.py changepassword super_admin`
- Otros: `gerente_centro`, `vendedor_centro_1`, `admin_losandes`, `gerente_losandes`, `vendedor_losandes` — asigna clave con `changepassword` si usas login web.

## Ejecutar el servidor
```pwsh
python manage.py runserver
```
Frontend basico en `templates/` (rutas `/`, `/login`, `/dashboard`, etc.). API bajo `/api/`.

## Endpoints principales
- Auth JWT: `POST /api/token/`, `POST /api/token/refresh/`
- CRUD: `/api/products`, `/api/inventory`, `/api/suppliers`, `/api/branches`, `/api/users`
- Ventas POS: `/api/sales`
- Ecommerce y carrito: `/api/orders`, `/api/cart`, `/api/cart/add/`, `/api/cart/checkout/`
- Suscripciones: `/api/subscriptions`, `/api/subscriptions/me/`
- Compras (ingreso de stock): `/api/purchases`
- Reportes: `/api/reports/stock`, `/api/reports/sales`

Coleccion Postman: `docs/postman_collection.json`

## Pruebas
```pwsh
python manage.py test
```

## Notas de seguridad/despliegue
- No subas `.env`; usa `.env.example` en el repo.
- En produccion: `DEBUG=False`, ajusta `ALLOWED_HOSTS` y `CORS_ALLOWED_ORIGINS`, rota `SECRET_KEY`.
- El directorio `logs/` se crea al iniciar; aseguralo con permisos o ajusta la ruta en `settings.py`.
- Para despliegue real: Postgres configurado, Gunicorn/uWSGI detras de Nginx/Apache, HTTPS habilitado.
