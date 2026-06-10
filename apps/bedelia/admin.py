from django.contrib import admin

from .models import ObservacionDocente, RevisionClase


@admin.register(RevisionClase)
class RevisionClaseAdmin(admin.ModelAdmin):
    list_display = ("clase", "estado", "revisado_por", "fecha_revision")
    list_filter = ("estado", "fecha_revision")
    search_fields = (
        "clase__tema",
        "clase__curso__espacio__nombre",
        "revisado_por__email",
        "revisado_por__apellido",
        "revisado_por__nombre",
    )
    date_hierarchy = "fecha_revision"


@admin.register(ObservacionDocente)
class ObservacionDocenteAdmin(admin.ModelAdmin):
    list_display = ("clase", "creada_por", "resuelta", "fecha_creacion", "fecha_resolucion")
    list_filter = ("resuelta", "fecha_creacion")
    search_fields = (
        "texto",
        "clase__tema",
        "clase__curso__espacio__nombre",
        "creada_por__email",
        "creada_por__apellido",
        "creada_por__nombre",
    )
    date_hierarchy = "fecha_creacion"