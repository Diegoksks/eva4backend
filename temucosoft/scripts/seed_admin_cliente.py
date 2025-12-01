# Semilla para admin_cliente (Tienda Los Andes) con sucursales, proveedor,
# productos, inventario y usuarios gerente/vendedor.
# Ejecutar con:
#   python manage.py shell -c "exec(open('scripts/seed_admin_cliente.py', encoding='utf-8').read())"

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "temucosoft.settings")
django.setup()

from django.contrib.auth import get_user_model  # noqa: E402
from backend.models import Company, Branch, Supplier, Product, Inventory, calculate_dv  # noqa: E402


def rut(body: str) -> str:
    return f"{body}-{calculate_dv(body)}"


def main():
    empresa, _ = Company.objects.update_or_create(
        name="Tienda Los Andes",
        defaults={
            "rut": rut("76234124"),
            "phone": "+56920000001",
            "email": "info@losandes.cl",
            "is_provider": False,
            "is_active": True,
            "address": "Av. Los Andes 123, Temuco",
        },
    )

    matriz, _ = Branch.objects.update_or_create(
        name="Casa Central",
        company=empresa,
        defaults={"phone": "+56921111111", "address": "Centro 123"},
    )
    centro, _ = Branch.objects.update_or_create(
        name="Sucursal Centro",
        company=empresa,
        defaults={"phone": "+56922222222", "address": "Plaza 456"},
    )

    prov, _ = Supplier.objects.update_or_create(
        rut=rut("76888888"),
        defaults={
            "name": "Proveedor Andes",
            "contact_name": "Contacto Andes",
            "email": "ventas@andes.cl",
            "phone": "+56923333333",
            "address": "Bodega Norte",
        },
    )

    prod_specs = [
        ("AND-001", "Cafe Andes 1kg", "Alimentos", 11990, 8000),
        ("AND-002", "Te de la Cordillera", "Alimentos", 6990, 4500),
        ("AND-003", "Azucar Premium 1kg", "Alimentos", 1590, 900),
    ]
    products = []
    for sku, name, category, price, cost in prod_specs:
        p, _ = Product.objects.update_or_create(
            sku=sku,
            defaults={
                "name": name,
                "category": category,
                "price": price,
                "cost": cost,
                "supplier": prov,
            },
        )
        products.append(p)

    Inventory.objects.update_or_create(branch=matriz, product=products[0], defaults={"stock": 40, "reorder_point": 10})
    Inventory.objects.update_or_create(branch=matriz, product=products[1], defaults={"stock": 25, "reorder_point": 8})
    Inventory.objects.update_or_create(branch=centro, product=products[0], defaults={"stock": 15, "reorder_point": 5})
    Inventory.objects.update_or_create(branch=centro, product=products[2], defaults={"stock": 30, "reorder_point": 10})

    U = get_user_model()
    # admin_cliente principal
    admin, _ = U.objects.update_or_create(
        username="admin_losandes",
        defaults={
            "email": "admin@losandes.cl",
            "role": "admin_cliente",
            "rut": rut("13456789"),
            "company": empresa,
            "is_active": True,
        },
    )
    admin.set_password("AdminCliente123!")
    admin.save()
    # gerente
    ger, _ = U.objects.update_or_create(
        username="gerente_losandes",
        defaults={
            "email": "gerente@losandes.cl",
            "role": "gerente",
            "rut": rut("14567890"),
            "company": empresa,
            "is_active": True,
        },
    )
    ger.set_password("Gerente123!")
    ger.save()
    # vendedor
    ven, _ = U.objects.update_or_create(
        username="vendedor_losandes",
        defaults={
            "email": "vendedor@losandes.cl",
            "role": "vendedor",
            "rut": rut("15678901"),
            "company": empresa,
            "is_active": True,
        },
    )
    ven.set_password("Vendedor123!")
    ven.save()

    print("Empresa:", empresa.name)
    print("Sucursales:", list(empresa.branches.values_list("name", flat=True)))
    print("Productos:", list(Product.objects.filter(supplier=prov).values_list("sku", "name")))
    print("Usuarios:", list(U.objects.filter(company=empresa).values_list("username", "role")))


if __name__ == "__main__":
    main()
