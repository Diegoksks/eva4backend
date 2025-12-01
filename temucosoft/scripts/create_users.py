# Guardar este archivo en: temucosoft/scripts/create_users.py
# Ejecutar con: python manage.py shell < scripts/create_users.py
"""Script de carga inicial: empresas base y usuarios con roles."""

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "temucosoft.settings")
django.setup()

from backend.models import CustomUser, Company  # noqa: E402


def main():
    print("Creando empresas...")

    empresa_temuco, _ = Company.objects.get_or_create(
        rut="76.234.123-5",
        defaults={
            "name": "TemucoSoft",
            "address": "Av. Caupolican 2050, Temuco",
            "phone": "+56912345678",
            "email": "admin@temucosoft.cl",
            "is_provider": True,
            "is_active": True,
        },
    )

    empresa_cliente1, _ = Company.objects.get_or_create(
        rut="76.234.124-6",
        defaults={
            "name": "Tienda Los Andes",
            "address": "Calle 1, Pucon",
            "phone": "+56912345679",
            "email": "info@losandes.cl",
            "is_provider": False,
            "is_active": True,
        },
    )

    print("Empresas creadas")
    print("Creando usuarios...")

    usuarios = [
        # username, email, role, rut, company, password
        ("super_admin", "super@temucosoft.cl", "super_admin", "12.345.678-9", empresa_temuco, "SuperAdmin123!"),
        ("admin_losandes", "admin@losandes.cl", "admin_cliente", "13.456.789-0", empresa_cliente1, "AdminCliente123!"),
        ("gerente_losandes", "gerente@losandes.cl", "gerente", "14.567.890-1", empresa_cliente1, "Gerente123!"),
        ("vendedor_losandes", "vendedor@losandes.cl", "vendedor", "15.678.901-2", empresa_cliente1, "Vendedor123!"),
    ]

    created_users = []
    for username, email, role, rut, company, password in usuarios:
        user, created = CustomUser.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "role": role,
                "rut": rut,
                "company": company,
                "is_active": True,
            },
        )
        if created:
            user.set_password(password)
            user.save()
        created_users.append((user.username, email, password, role, company.name if company else "N/A"))

    print("Usuarios creados o actualizados")
    print("\n" + "=" * 50)
    print("CREDENCIALES DE PRUEBA")
    print("=" * 50)

    for username, email, password, role, company_name in created_users:
        print(f"\nUsuario: {username}")
        print(f"Email: {email}")
        print(f"Contrasena: {password}")
        print(f"Rol: {role}")
        print(f"Empresa: {company_name}")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()
