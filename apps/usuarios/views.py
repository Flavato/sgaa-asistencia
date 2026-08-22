from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache

from .forms import EmailAuthenticationForm


@method_decorator(never_cache, name="dispatch")
class UsuarioLoginView(LoginView):
    template_name = "usuarios/login.html"
    authentication_form = EmailAuthenticationForm
    redirect_authenticated_user = False

    def get_success_url(self):
        redirect_to = self.get_redirect_url()
        if redirect_to:
            return redirect_to

        user = self.request.user
        if user.tiene_rol("BEDELIA") or user.tiene_rol("ADMIN"):
            return reverse("bedelia:dashboard")
        if user.tiene_rol("DOCENTE"):
            return reverse("asistencia:dashboard_docente")
        if user.tiene_rol("ALUMNO"):
            return reverse("asistencia:dashboard_alumno")

        return reverse("usuarios:login")


def usuario_logout_view(request):
    logout(request)
    return redirect("usuarios:login")
