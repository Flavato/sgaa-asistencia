from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.urls import include, path


@login_required
def home(request):
    user = request.user

    if user.tiene_rol("BEDELIA") or user.tiene_rol("ADMIN"):
        return redirect("bedelia:dashboard")
    if user.tiene_rol("DOCENTE"):
        return redirect("asistencia:dashboard_docente")
    if user.tiene_rol("ALUMNO"):
        return redirect("asistencia:dashboard_alumno")

    return redirect("usuarios:login")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("", include("apps.usuarios.urls")),
    path("bedelia/", include("apps.bedelia.urls")),
    path("asistencia/", include("apps.asistencia.urls")),
    path("reportes/", include("apps.reportes.urls")),
]
