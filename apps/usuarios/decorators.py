from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def role_required(*roles):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            if any(request.user.tiene_rol(rol) for rol in roles):
                return view_func(request, *args, **kwargs)

            messages.error(request, "No tenes permiso para acceder a esta seccion.")
            return redirect("usuarios:login")

        return wrapper

    return decorator


admin_required = role_required("ADMIN")
bedelia_required = role_required("BEDELIA")
docente_required = role_required("DOCENTE")
alumno_required = role_required("ALUMNO")
