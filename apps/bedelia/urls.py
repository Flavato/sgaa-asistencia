from django.urls import path

from . import views

app_name = "bedelia"

urlpatterns = [
    path("", views.dashboard_bedelia, name="dashboard"),

    path("institucion/", views.wizard_institucion, name="wizard_institucion"),
    path("institucion/<int:institucion_id>/editar/", views.wizard_institucion, name="editar_institucion"),
    path("institucion/<int:institucion_id>/eliminar/", views.eliminar_institucion, name="eliminar_institucion"),
    path("carreras/", views.wizard_carrera, name="wizard_carrera"),
    path("carreras/<int:carrera_id>/editar/", views.wizard_carrera, name="editar_carrera"),
    path("carreras/<int:carrera_id>/eliminar/", views.eliminar_carrera, name="eliminar_carrera"),
    path("resoluciones/", views.wizard_resolucion, name="wizard_resolucion"),
    path("resoluciones/<int:resolucion_id>/editar/", views.wizard_resolucion, name="editar_resolucion"),
    path("resoluciones/<int:resolucion_id>/eliminar/", views.eliminar_resolucion, name="eliminar_resolucion"),
    path("materias/", views.wizard_materias, name="wizard_materias"),
    path("materias/<int:materia_id>/editar/", views.wizard_materias, name="editar_materia"),
    path("materias/<int:materia_id>/eliminar/", views.eliminar_materia, name="eliminar_materia"),
    path("ciclos/", views.wizard_ciclo, name="wizard_ciclo"),
    path("ciclos/<int:ciclo_id>/editar/", views.wizard_ciclo, name="editar_ciclo"),
    path("ciclos/<int:ciclo_id>/eliminar/", views.eliminar_ciclo, name="eliminar_ciclo"),
    path("comisiones/", views.wizard_comision, name="wizard_comision"),
    path("comisiones/<int:comision_id>/editar/", views.wizard_comision, name="editar_comision"),
    path("comisiones/<int:comision_id>/eliminar/", views.eliminar_comision, name="eliminar_comision"),
    path("cursos/", views.wizard_curso, name="wizard_curso"),
    path("cursos/<int:curso_id>/editar/", views.wizard_curso, name="editar_curso"),
    path("cursos/<int:curso_id>/eliminar/", views.eliminar_curso, name="eliminar_curso"),
    path("personas/", views.wizard_persona, name="wizard_persona"),
    path("personas/<int:persona_id>/editar/", views.wizard_persona, name="editar_persona"),
    path("personas/<int:persona_id>/eliminar/", views.eliminar_persona, name="eliminar_persona"),
    path("inscripciones/", views.wizard_inscripcion, name="wizard_inscripcion"),
    path("inscripciones/<int:inscripcion_id>/editar/", views.wizard_inscripcion, name="editar_inscripcion"),
    path("inscripciones/<int:inscripcion_id>/eliminar/", views.eliminar_inscripcion, name="eliminar_inscripcion"),

    path("clases/", views.clases_docentes, name="clases_docentes"),
    path("clase/<int:clase_id>/revisar/", views.revisar_clase, name="revisar_clase"),
]
