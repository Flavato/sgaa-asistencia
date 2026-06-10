from django.contrib import admin

from .models import (
    Carrera,
    CicloLectivo,
    Comision,
    Curso,
    CursoDocente,
    EspacioCurricular,
    Inscripcion,
    Institucion,
    Resolucion,
)


@admin.register(Institucion)
class InstitucionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "cue", "nivel", "director", "activa")
    list_filter = ("nivel", "activa")
    search_fields = ("nombre", "cue", "director")


@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ("nombre", "institucion", "titulo", "duracion_anios", "vigente")
    list_filter = ("institucion", "vigente")
    search_fields = ("nombre", "titulo")


@admin.register(Resolucion)
class ResolucionAdmin(admin.ModelAdmin):
    list_display = ("numero", "carrera", "fecha", "activa")
    list_filter = ("activa", "carrera")
    search_fields = ("numero", "carrera__nombre")


@admin.register(EspacioCurricular)
class EspacioCurricularAdmin(admin.ModelAdmin):
    list_display = ("nombre", "resolucion", "tipo", "anio", "orden", "horas_catedra")
    list_filter = ("tipo", "anio", "resolucion")
    search_fields = ("nombre",)


@admin.register(Comision)
class ComisionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "turno", "aula", "activa")
    list_filter = ("turno", "activa")
    search_fields = ("nombre", "aula")


@admin.register(CicloLectivo)
class CicloLectivoAdmin(admin.ModelAdmin):
    list_display = ("anio", "fecha_inicio", "fecha_fin", "activo")
    list_filter = ("activo",)
    search_fields = ("anio",)


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("espacio", "comision", "ciclo", "activo")
    list_filter = ("ciclo", "comision", "activo")
    search_fields = ("espacio__nombre", "comision__nombre")


@admin.register(CursoDocente)
class CursoDocenteAdmin(admin.ModelAdmin):
    list_display = ("curso", "docente", "fecha_asignacion", "activo")
    list_filter = ("activo", "curso__ciclo")
    search_fields = ("docente__email", "docente__apellido", "docente__nombre", "curso__espacio__nombre")


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ("alumno", "curso", "fecha", "estado")
    list_filter = ("estado", "curso__ciclo")
    search_fields = ("alumno__email", "alumno__apellido", "alumno__nombre", "curso__espacio__nombre")