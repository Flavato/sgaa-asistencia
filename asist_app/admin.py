from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Persona, Institucion, Carrera, Resolucion,
    EspacioCurricular, CicloLectivo, Comision, Curso,
    Inscripcion, Clase, SesionAsistencia,
    RegistroAsistencia, Justificacion, Evaluacion, Nota
)


@admin.register(Persona)
class PersonaAdmin(UserAdmin):
    list_display = ('email', 'dni', 'apellido', 'nombre', 'rol', 'institucion', 'is_active')
    list_filter = ('rol', 'institucion', 'is_active')
    search_fields = ('email', 'dni', 'apellido', 'nombre')
    ordering = ('apellido', 'nombre')

    fieldsets = (
        ('Datos de acceso', {'fields': ('email', 'password')}),
        ('Datos personales', {'fields': ('dni', 'apellido', 'nombre')}),
        ('Rol e Institución', {'fields': ('rol', 'institucion')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
        ('Identificador', {'fields': ('legajo',)}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'dni', 'apellido', 'nombre', 'rol', 'institucion', 'password1', 'password2'),
        }),
    )


@admin.register(Institucion)
class InstitucionAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'cue', 'nivel', 'director', 'activa')
    list_filter = ('nivel', 'activa')
    search_fields = ('nombre', 'cue')


@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'institucion', 'titulo', 'duracion', 'vigente')
    list_filter = ('institucion', 'vigente')
    search_fields = ('nombre',)


@admin.register(Resolucion)
class ResolucionAdmin(admin.ModelAdmin):
    list_display = ('numero', 'fecha', 'carrera', 'activa')
    list_filter = ('activa', 'carrera__institucion')
    search_fields = ('numero', 'carrera__nombre')


@admin.register(EspacioCurricular)
class EspacioCurricularAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'resolucion', 'tipo', 'anio', 'orden', 'horas')
    list_filter = ('tipo', 'anio', 'resolucion__carrera__institucion')
    search_fields = ('nombre',)


@admin.register(CicloLectivo)
class CicloLectivoAdmin(admin.ModelAdmin):
    list_display = ('anio', 'fecha_inicio', 'fecha_fin', 'activo')
    list_filter = ('activo',)


@admin.register(Comision)
class ComisionAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'turno', 'aula', 'activa')
    list_filter = ('turno', 'activa')


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('espacio', 'comision', 'ciclo', 'docente', 'activo')
    list_filter = ('ciclo', 'activo')
    search_fields = ('espacio__nombre', 'docente__apellido')


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ('alumno', 'curso', 'fecha', 'estado')
    list_filter = ('estado', 'curso__ciclo')
    search_fields = ('alumno__apellido', 'alumno__nombre')


@admin.register(Clase)
class ClaseAdmin(admin.ModelAdmin):
    list_display = ('curso', 'fecha', 'hora_inicio', 'hora_fin', 'tema', 'docente', 'asistencia_registrada')
    list_filter = ('fecha', 'asistencia_registrada')


@admin.register(SesionAsistencia)
class SesionAsistenciaAdmin(admin.ModelAdmin):
    list_display = ('token', 'clase', 'fecha_expiracion', 'activo')
    readonly_fields = ('token',)


@admin.register(RegistroAsistencia)
class RegistroAsistenciaAdmin(admin.ModelAdmin):
    list_display = ('alumno', 'sesion', 'estado', 'fecha_hora_registro')
    list_filter = ('estado',)


@admin.register(Justificacion)
class JustificacionAdmin(admin.ModelAdmin):
    list_display = ('registro', 'alumno', 'estado', 'fecha_solicitud')
    list_filter = ('estado',)


@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    list_display = ('descripcion', 'curso', 'fecha', 'tipo')


@admin.register(Nota)
class NotaAdmin(admin.ModelAdmin):
    list_display = ('alumno', 'evaluacion', 'calificacion', 'docente')