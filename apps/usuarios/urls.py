from django.urls import path

from .views import UsuarioLoginView, usuario_logout_view

app_name = "usuarios"

urlpatterns = [
    path("login/", UsuarioLoginView.as_view(), name="login"),
    path("logout/", usuario_logout_view, name="logout"),
]