from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Persona, PersonaRol, Rol


class PersonaRolInline(admin.TabularInline):
    model = PersonaRol
    extra = 1


@admin.register(Persona)
class PersonaAdmin(UserAdmin):
    model = Persona

    list_display = (
        "email",
        "dni",
        "apellido",
        "nombre",
        "get_rol_display",
        "is_active",
        "is_staff",
    )
    list_filter = ("is_active", "is_staff", "persona_roles__rol__nombre")
    search_fields = ("email", "dni", "apellido", "nombre", "legajo")
    ordering = ("apellido", "nombre")
    inlines = [PersonaRolInline]

    fieldsets = (
        ("Acceso", {"fields": ("email", "password")}),
        ("Datos personales", {"fields": ("dni", "apellido", "nombre", "legajo")}),
        ("Dispositivo", {"fields": ("dispositivo_id",)}),
        ("Estado", {"fields": ("is_active", "is_staff", "is_superuser")}),
        ("Permisos Django", {"fields": ("groups", "user_permissions")}),
        ("Fechas", {"fields": ("last_login", "fecha_creacion")}),
    )

    add_fieldsets = (
        (
            "Crear persona",
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "dni",
                    "apellido",
                    "nombre",
                    "legajo",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )

    readonly_fields = ("fecha_creacion", "last_login")


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(PersonaRol)
class PersonaRolAdmin(admin.ModelAdmin):
    list_display = ("persona", "rol", "fecha_asignacion", "activo")
    list_filter = ("rol", "activo")
    search_fields = ("persona__email", "persona__dni", "persona__apellido", "persona__nombre")