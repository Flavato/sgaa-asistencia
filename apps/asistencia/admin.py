from django.contrib import admin

from .models import Clase, Justificacion, RegistroAsistencia, SesionAsistencia


class RegistroAsistenciaInline(admin.TabularInline):
    model = RegistroAsistencia
    extra = 0
    fields = (
        "alumno",
        "estado",
        "fecha_hora_registro",
        "observaciones",
        "modificado_por",
        "fecha_modificacion",
    )
    readonly_fields = ("fecha_modificacion",)


@admin.register(Clase)
class ClaseAdmin(admin.ModelAdmin):
    list_display = (
        "curso",
        "docente",
        "fecha",
        "hora_inicio",
        "hora_fin",
        "estado",
    )
    list_filter = ("estado", "fecha", "curso__ciclo")
    search_fields = (
        "tema",
        "docente__email",
        "docente__apellido",
        "docente__nombre",
        "curso__espacio__nombre",
    )
    date_hierarchy = "fecha"


@admin.register(SesionAsistencia)
class SesionAsistenciaAdmin(admin.ModelAdmin):
    list_display = ("clase", "token", "fecha_generacion", "fecha_expiracion", "activo")
    list_filter = ("activo", "fecha_generacion")
    search_fields = ("token", "clase__tema")


@admin.register(RegistroAsistencia)
class RegistroAsistenciaAdmin(admin.ModelAdmin):
    list_display = ("alumno", "sesion", "estado", "fecha_hora_registro", "modificado_por")
    list_filter = ("estado", "sesion__clase__curso__ciclo")
    search_fields = (
        "alumno__email",
        "alumno__apellido",
        "alumno__nombre",
        "sesion__clase__tema",
    )


@admin.register(Justificacion)
class JustificacionAdmin(admin.ModelAdmin):
    list_display = ("alumno", "registro", "estado", "fecha_solicitud", "revisado_por")
    list_filter = ("estado", "fecha_solicitud")
    search_fields = ("alumno__email", "alumno__apellido", "alumno__nombre", "motivo")