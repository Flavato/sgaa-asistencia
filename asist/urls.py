from django.contrib import admin
from django.urls import include, path

from apps.usuarios.views import UsuarioLoginView


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", UsuarioLoginView.as_view(), name="home"),
    path("", include("apps.usuarios.urls")),
    path("bedelia/", include("apps.bedelia.urls")),
    path("asistencia/", include("apps.asistencia.urls")),
    path("reportes/", include("apps.reportes.urls")),
]
