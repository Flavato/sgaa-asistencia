from django.urls import path
from . import views

urlpatterns = [
    # Autenticación
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboards
    path('panel-admin/', views.dashboard_admin, name='dashboard_admin'),
    path('panel-docente/', views.dashboard_docente, name='dashboard_docente'),
    path('panel-alumno/', views.dashboard_alumno, name='dashboard_alumno'),
    
    # Wizard (sin admin/)
    path('wizard/institucion/', views.wizard_institucion, name='wizard_institucion'),
    path('wizard/carrera/', views.wizard_carrera, name='wizard_carrera'),
    path('wizard/resolucion/', views.wizard_resolucion, name='wizard_resolucion'),
    path('wizard/materias/', views.wizard_materias, name='wizard_materias'),
    path('wizard/ciclo/', views.wizard_ciclo, name='wizard_ciclo'),
    path('wizard/comision/', views.wizard_comision, name='wizard_comision'),
    path('wizard/curso/', views.wizard_curso, name='wizard_curso'),
    path('wizard/persona/', views.wizard_persona, name='wizard_persona'),
]