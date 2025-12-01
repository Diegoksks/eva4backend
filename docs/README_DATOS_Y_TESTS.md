# Guía rápida: datos de prueba y pruebas de endpoints

## 1) Requisitos y arranque
- Python 3.11+, pip, virtualenv.
- Instala dependencias: `pip install -r requeriments.txt`
- Migraciones (hay nuevo modelo Purchase): `python manage.py migrate`
- Superusuario opcional: `python manage.py createsuperuser`
- Ejecuta el server: `python manage.py runserver 0.0.0.0:8000`

## 2) Variables de entorno (ejemplo)
```
DEBUG=True
SECRET_KEY=dev-secret
ALLOWED_HOSTS=127.0.0.1,localhost

```
El proyecto ya trae `.env`; ajusta si es necesario.

## 3) Scripts de carga de datos (se ejecutan con shell de Django)
- **Carga completa demo** (empresas, sucursales, productos, inventario, venta y orden):
  ```
  python manage.py shell -c "exec(open('scripts/seed_sample_data.py', encoding='utf-8').read())"
  ```
- **Empresa cliente + admin/gerente/vendedor + datos mínimos**:
  ```
  python manage.py shell -c "exec(open('scripts/seed_admin_cliente.py', encoding='utf-8').read())"
  ```
- **Empresas base y usuarios**:
  ```
  python manage.py shell -c "exec(open('scripts/create_users.py', encoding='utf-8').read())"
  ```

Usuarios que crean los seeds (por defecto):
- `super_admin` / `SuperAdmin123!`
- `admin_losandes` / `AdminCliente123!`
- `gerente_losandes` / `1234`
- `vendedor_losandes` / `Vendedor123!`
(revisa la salida de cada script para contraseñas exactas).

## 4) Pruebas rápidas con curl
Define base y token (Linux/macOS):
```
API="http://127.0.0.1:8000/api"
TOKEN=$(curl -s -X POST "$API/token/" -H "Content-Type: application/json" \
  -d '{"username":"admin_cliente","password":"AdminCliente123!"}' | jq -r .access)
```
En PowerShell:
```
$API = "http://127.0.0.1:8000/api"
$resp = Invoke-RestMethod -Method Post -Uri "$API/token/" -ContentType "application/json" -Body '{"username":"admin_cliente","password":"AdminCliente123!"}'
$TOKEN = $resp.access
```

### Autenticación
- Token: `POST $API/token/` body `{"username": "...", "password": "..."}`.
- Perfil: `GET $API/profile/` con header `Authorization: Bearer $TOKEN`.

### Empresas y sucursales
- Listar sucursales: `curl -H "Authorization: Bearer $TOKEN" "$API/branches/"`
- Crear sucursal:
  ```
  curl -X POST "$API/branches/" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d '{"name":"Sucursal Centro","phone":"+56912345678","address":"Av. Principal 123"}'
  ```

### Productos e inventario
- Listar productos: `curl -H "Authorization: Bearer $TOKEN" "$API/products/"`
- Crear/actualizar inventario (par sucursal-producto único):
  ```
  curl -X POST "$API/inventory/" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d '{"branch":1,"product":1,"stock":50,"reorder_point":10}'
  ```
  Actualizar: `PATCH $API/inventory/<id>/` con los mismos campos.
- Registrar compra a proveedor (incrementa stock):
  ```
  curl -X POST "$API/purchases/" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d '{"branch":1,"supplier":1,"product":1,"quantity":5,"cost":"4500","date":"2025-12-01","notes":"reposicion"}'
  ```

### Usuarios
- Listar usuarios: `curl -H "Authorization: Bearer $TOKEN" "$API/users/"`
- Crear usuario:
  ```
  curl -X POST "$API/users/" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d '{"username":"nuevo","email":"nuevo@demo.cl","password":"Pass123!","password_confirm":"Pass123!","role":"vendedor","rut":"12345678-5","company":1}'
  ```

### POS / Ventas y Órdenes
- Listar ventas: `curl -H "Authorization: Bearer $TOKEN" "$API/sales/"`
- Crear venta:
  ```
  curl -X POST "$API/sales/" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d '{"branch":1,"user":1,"total":"19990","payment_method":"efectivo","notes":"venta demo"}'
  ```
- Listar órdenes: `curl -H "Authorization: Bearer $TOKEN" "$API/orders/"`
- Crear orden ecommerce:
  ```
  curl -X POST "$API/orders/" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d '{"customer_name":"Cliente X","customer_email":"c@x.cl","customer_phone":"+56911112222","total":"29990","status":"pending","shipping_address":"Dir 123","notes":"pedido web"}'
  ```

### Carrito (checkout)
```
curl -X POST "$API/cart/add/" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"product":1,"quantity":2}'
curl -H "Authorization: Bearer $TOKEN" "$API/cart/"
curl -X POST "$API/cart/checkout/" -H "Authorization: Bearer $TOKEN"
```

### Suscripción y reportes
- Mi suscripción: `curl -H "Authorization: Bearer $TOKEN" "$API/subscriptions/me/"`
- Reporte stock: `curl -H "Authorization: Bearer $TOKEN" "$API/reports/stock/"`
- Reporte ventas: `curl -H "Authorization: Bearer $TOKEN" "$API/reports/sales/"`

## 6) Validaciones relevantes
- Subscription: `end_date` debe ser mayor que `start_date`.
- Purchase: `date` no puede ser futura; `quantity >= 1`, `cost >= 0`.
- Inventario/stock no negativo; precios no negativos (validadores de modelos).

## 5) Postman
Importa `docs/postman_collection.json` y define la variable `baseUrl` (ej: `http://127.0.0.1:8000/api`) y `token` (Bearer).
