from django.urls import path

from . import views

app_name = "asistencia"

urlpatterns = [
    path("docente/", views.dashboard_docente, name="dashboard_docente"),
    path("docente/curso/<int:curso_id>/iniciar-clase/", views.iniciar_clase, name="iniciar_clase"),
    path("docente/sesion/<int:sesion_id>/qr/", views.mostrar_qr, name="mostrar_qr"),
    path("docente/sesion/<int:sesion_id>/token/", views.token_sesion, name="token_sesion"),
    path("docente/clase/<int:clase_id>/planilla/", views.planilla_asistencia, name="planilla_asistencia"),
    path("docente/curso/<int:curso_id>/alumnos/", views.ver_alumnos, name="ver_alumnos"),
    path("docente/historial/", views.historial_clases, name="historial_clases"),
    path("docente/clase/<int:clase_id>/editar/", views.editar_clase, name="editar_clase"),
    path("docente/clase/<int:clase_id>/eliminar/", views.eliminar_clase, name="eliminar_clase"),

    path("alumno/", views.dashboard_alumno, name="dashboard_alumno"),
    path("alumno/registrar-asistencia/", views.registrar_asistencia, name="registrar_asistencia"),
    path("alumno/justificar/<int:registro_id>/", views.justificar_asistencia, name="justificar_asistencia"),
    path("alumno/justificar/<int:registro_id>/eliminar/", views.eliminar_justificacion, name="eliminar_justificacion"),
]
