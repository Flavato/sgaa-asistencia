from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from apps.academico.models import Curso, CursoDocente
from apps.asistencia.models import Clase
from .exports import generar_planilla_curso, nombre_archivo_planilla
from .services import calcular_resumen_curso


@login_required
def lista_cursos(request):
    cursos = Curso.objects.filter(activo=True)
    if request.user.tiene_rol("DOCENTE") and not (
        request.user.is_superuser or request.user.tiene_rol("ADMIN") or request.user.tiene_rol("BEDELIA")
    ):
        cursos = cursos.filter(docentes_asignados__docente=request.user, docentes_asignados__activo=True)
    cursos = cursos.select_related("espacio", "comision", "ciclo").order_by("ciclo__anio", "espacio__nombre", "comision__nombre")

    return render(
        request,
        "reportes/lista_cursos.html",
        {
            "cursos": cursos,
            "base_template": _base_template_para_usuario(request.user),
            "dashboard_url": _dashboard_url_para_usuario(request.user),
        },
    )


@login_required
def resumen_curso(request, curso_id):
    curso = get_object_or_404(Curso, id=curso_id)
    puede_controlar = _puede_controlar(request.user)
    es_docente = CursoDocente.objects.filter(curso=curso, docente=request.user, activo=True).exists()
    if not puede_controlar and not es_docente:
        return HttpResponseForbidden("No tenés permiso para ver este resumen.")

    resumen = calcular_resumen_curso(curso)
    clases = (
        Clase.objects
        .filter(curso=curso)
        .select_related("docente")
        .order_by("-fecha", "-hora_inicio")
    )

    return render(
        request,
        "reportes/resumen_curso.html",
        {
            "resumen": resumen,
            "clases": clases,
            "puede_controlar": puede_controlar,
            "puede_editar_asistencia": es_docente,
            "base_template": _base_template_para_usuario(request.user),
            "dashboard_url": _dashboard_url_para_usuario(request.user),
        },
    )


@login_required
def exportar_planilla_curso(request, curso_id):
    curso = get_object_or_404(Curso, id=curso_id)
    puede_controlar = _puede_controlar(request.user)
    es_docente = CursoDocente.objects.filter(curso=curso, docente=request.user, activo=True).exists()
    if not puede_controlar and not es_docente:
        return HttpResponseForbidden("No tenés permiso para descargar esta planilla.")

    try:
        archivo = generar_planilla_curso(curso)
    except ModuleNotFoundError as exc:
        if exc.name != "openpyxl":
            raise
        messages.error(request, "Falta instalar openpyxl para generar planillas Excel.")
        return redirect("reportes:resumen_curso", curso_id=curso.id)

    response = HttpResponse(
        archivo.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="{nombre_archivo_planilla(curso)}"'
    return response


def _base_template_para_usuario(user):
    if user.tiene_rol("DOCENTE") and not (user.tiene_rol("ADMIN") or user.tiene_rol("BEDELIA")):
        return "docente/base_docente.html"
    return "bedelia/base_bedelia.html"


def _dashboard_url_para_usuario(user):
    if user.tiene_rol("DOCENTE") and not _puede_controlar(user):
        return "asistencia:dashboard_docente"
    return "bedelia:dashboard"


def _puede_controlar(user):
    return user.is_superuser or user.tiene_rol("ADMIN") or user.tiene_rol("BEDELIA")
