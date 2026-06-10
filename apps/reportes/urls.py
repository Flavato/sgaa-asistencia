from django.urls import path

from . import views


app_name = "reportes"

urlpatterns = [
    path("", views.lista_cursos, name="lista_cursos"),
    path("curso/<int:curso_id>/", views.resumen_curso, name="resumen_curso"),
    path("curso/<int:curso_id>/planilla/", views.exportar_planilla_curso, name="exportar_planilla_curso"),
]
