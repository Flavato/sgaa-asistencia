from django.contrib import admin

from .models import CondicionFinal, Evaluacion, Nota


class NotaInline(admin.TabularInline):
    model = Nota
    extra = 0


@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    list_display = ("descripcion", "curso", "tipo", "fecha", "obligatoria", "activa")
    list_filter = ("tipo", "obligatoria", "activa", "curso__ciclo")
    search_fields = ("descripcion", "curso__espacio__nombre")
    date_hierarchy = "fecha"
    inlines = [NotaInline]


@admin.register(Nota)
class NotaAdmin(admin.ModelAdmin):
    list_display = ("alumno", "evaluacion", "estado", "calificacion", "cargado_por", "fecha_carga")
    list_filter = ("estado", "evaluacion__tipo", "evaluacion__curso__ciclo")
    search_fields = (
        "alumno__email",
        "alumno__apellido",
        "alumno__nombre",
        "evaluacion__descripcion",
        "evaluacion__curso__espacio__nombre",
    )


@admin.register(CondicionFinal)
class CondicionFinalAdmin(admin.ModelAdmin):
    list_display = (
        "alumno",
        "curso",
        "condicion",
        "porcentaje_asistencia",
        "actualizado_por",
        "fecha_actualizacion",
    )
    list_filter = ("condicion", "curso__ciclo")
    search_fields = (
        "alumno__email",
        "alumno__apellido",
        "alumno__nombre",
        "curso__espacio__nombre",
    )