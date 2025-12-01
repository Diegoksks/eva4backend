# Script de carga inicial completo según requerimientos mínimos.
# Ejecutar con:
#   python manage.py shell -c "exec(open('scripts/seed_sample_data.py', encoding='utf-8').read())"

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "temucosoft.settings")
django.setup()

from backend.models import (  # noqa: E402
    Company,
    Branch,
    Supplier,
    Product,
    Inventory,
    Sale,
    SaleItem,
    Order,
    OrderItem,
    CustomUser,
    calculate_dv,
)


def rut_from_number(number: int) -> str:
    """Genera RUT válido en formato cuerpo-dv (sin puntos)."""
    body = str(number)
    dv = calculate_dv(body)
    return f"{body}-{dv}"


def main():
    # === Empresas / tenants ===
    temuco_soft, _ = Company.objects.get_or_create(
        rut="76111111-" + calculate_dv("76111111"),
        defaults={
            "name": "TemucoSoft",
            "phone": "+56910000000",
            "is_provider": True,
            "is_active": True,
            "email": "admin@temucosoft.cl",
            "address": "Av. Caupolican 2050, Temuco",
        },
    )

    tienda_sur, _ = Company.objects.get_or_create(
        rut="76222222-" + calculate_dv("76222222"),
        defaults={
            "name": "Tienda Sur",
            "phone": "+56920000000",
            "is_provider": False,
            "is_active": True,
            "email": "contacto@tiendasur.cl",
            "address": "Av. Alemania 123, Temuco",
        },
    )

    # === Sucursales ===
    matriz, _ = Branch.objects.get_or_create(
        name="Casa Matriz",
        company=tienda_sur,
        defaults={"phone": "+56921000000", "address": "Av. Alemania 123"},
    )
    centro, _ = Branch.objects.get_or_create(
        name="Sucursal Centro",
        company=tienda_sur,
        defaults={"phone": "+56922000000", "address": "Prat 45"},
    )

    # === Usuarios (roles requeridos) ===
    users_spec = [
        ("super_admin", "super_admin@temucosoft.cl", "super_admin", rut_from_number(12121212), temuco_soft, "SuperAdmin123!"),
        ("admin_sur", "admin@tiendasur.cl", "admin_cliente", rut_from_number(13131313), tienda_sur, "AdminSur123!"),
        ("gerente_sur", "gerente@tiendasur.cl", "gerente", rut_from_number(14141414), tienda_sur, "Gerente123!"),
        ("vendedor_sur", "venta@tiendasur.cl", "vendedor", rut_from_number(15151515), tienda_sur, "Vendedor123!"),
    ]

    created = []
    for username, email, role, rut, company, password in users_spec:
        user, is_created = CustomUser.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "role": role,
                "rut": rut,
                "company": company,
                "is_active": True,
                "is_staff": role == "super_admin",
                "is_superuser": role == "super_admin",
            },
        )
        if is_created or not user.check_password(password):
            user.set_password(password)
            user.save()
        created.append((username, password, role, company.name))

    # === Proveedores ===
    supplier, _ = Supplier.objects.get_or_create(
        rut=rut_from_number(76543210),
        defaults={
            "name": "Proveedor Sur",
            "contact_name": "Contacto Sur",
            "email": "proveedor@sur.cl",
            "phone": "+56923000000",
            "address": "Bodega 456, Temuco",
        },
    )

    # === Productos ===
    productos_spec = [
        ("SKU-CAF-001", "Café Grano 1kg", "Alimentos", 12000, 8000),
        ("SKU-TE-002", "Té Verde 500g", "Alimentos", 8000, 5000),
        ("SKU-AZU-003", "Azúcar 1kg", "Alimentos", 1500, 900),
        ("SKU-MER-004", "Mermelada Frutos 400g", "Alimentos", 3200, 2000),
    ]
    products = []
    for sku, name, category, price, cost in productos_spec:
        prod, _ = Product.objects.get_or_create(
            sku=sku,
            defaults={
                "name": name,
                "category": category,
                "price": price,
                "cost": cost,
                "supplier": supplier,
            },
        )
        products.append(prod)

    # === Inventario por sucursal ===
    stock_map = {
        matriz: [(products[0], 50, 10), (products[1], 30, 8), (products[2], 80, 15)],
        centro: [(products[0], 20, 5), (products[1], 15, 5), (products[3], 25, 6)],
    }
    for branch, items in stock_map.items():
        for product, stock, reorder_point in items:
            Inventory.objects.get_or_create(
                branch=branch,
                product=product,
                defaults={"stock": stock, "reorder_point": reorder_point},
            )

    # === Venta POS de ejemplo ===
    vendedor = CustomUser.objects.filter(role="vendedor", company=tienda_sur).first()
    if vendedor:
        sale = Sale.objects.create(
            branch=matriz,
            user=vendedor,
            total=products[0].price,
            payment_method="efectivo",
            notes="Venta demo",
        )
        SaleItem.objects.create(sale=sale, product=products[0], quantity=1, price=products[0].price)

    # === Orden ecommerce de ejemplo ===
    order = Order.objects.create(
        customer_name="Cliente Demo",
        customer_email="cliente@demo.cl",
        customer_phone="+56924000000",
        total=products[1].price + products[3].price,
        status="pending",
        shipping_address="Direccion cliente demo, Temuco",
        notes="Orden demo",
    )
    OrderItem.objects.create(order=order, product=products[1], quantity=1, price=products[1].price)
    OrderItem.objects.create(order=order, product=products[3], quantity=1, price=products[3].price)

    # === Resumen por consola ===
    print("\nUsuarios:")
    for username, password, role, company in created:
        print(f" - {username} ({role}) @ {company} / pwd: {password}")
    print("\nEmpresas y sucursales creadas/actualizadas.")
    print("Productos, inventario, venta y orden demo creados.")


if __name__ == "__main__":
    main()
