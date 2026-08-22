from datetime import datetime, timedelta

from django.contrib import messages
from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from apps.academico.models import Curso, CursoDocente, Inscripcion
from apps.usuarios.decorators import alumno_required, docente_required

from .models import Clase, Justificacion, RegistroAsistencia, SesionAsistencia


@docente_required
def dashboard_docente(request):
    cursos = (
        CursoDocente.objects
        .filter(docente=request.user, activo=True, curso__activo=True)
        .select_related("curso__espacio", "curso__comision", "curso__ciclo")
    )
    return render(request, "docente/dashboard.html", {"cursos": cursos})


@docente_required
@never_cache
def iniciar_clase(request, curso_id):
    curso = get_object_or_404(Curso, id=curso_id)
    if not CursoDocente.objects.filter(curso=curso, docente=request.user, activo=True).exists():
        messages.error(request, "No tenes permiso para este curso.")
        return redirect("asistencia:dashboard_docente")

    hoy = timezone.localdate()
    if request.method == "POST":
        try:
            clase = Clase.objects.create(
                curso=curso,
                docente=request.user,
                fecha=request.POST.get("fecha") or hoy,
                hora_inicio=request.POST.get("hora_inicio"),
                hora_fin=request.POST.get("hora_fin"),
                tema=request.POST.get("tema", "").strip(),
                observaciones_docente=request.POST.get("observaciones_docente", "").strip(),
                estado=Clase.Estado.DICTADA,
            )
        except IntegrityError:
            messages.error(request, "Ya existe una clase para ese curso en esa fecha y hora.")
            return redirect("asistencia:iniciar_clase", curso_id=curso.id)
        sesion = SesionAsistencia.objects.create(clase=clase)
        for inscripcion in Inscripcion.objects.filter(curso=curso, estado=Inscripcion.Estado.REGULAR):
            RegistroAsistencia.objects.get_or_create(sesion=sesion, alumno=inscripcion.alumno)
        messages.success(request, "Clase iniciada. El token dinamico ya esta disponible.")
        if request.POST.get("modo") == "manual":
            return redirect("asistencia:planilla_asistencia", clase_id=clase.id)
        return redirect("asistencia:mostrar_qr", sesion_id=sesion.id)

    clases = Clase.objects.filter(curso=curso).order_by("-fecha", "-hora_inicio")
    return render(request, "docente/iniciar_clase.html", {"curso": curso, "hoy": hoy, "clases": clases})


@docente_required
def mostrar_qr(request, sesion_id):
    sesion = get_object_or_404(SesionAsistencia, id=sesion_id, clase__docente=request.user)
    presentes = sesion.registros.filter(
        estado__in=[RegistroAsistencia.Estado.PRESENTE, RegistroAsistencia.Estado.PRESENTE_TARDANZA]
    ).count()
    total = sesion.registros.count()
    return render(
        request,
        "docente/mostrar_qr.html",
        {
            "sesion": sesion,
            "token_actual": sesion.token_dinamico(),
            "segundos_renovacion": sesion.segundos_para_renovar_token(),
            "presentes": presentes,
            "total": total,
        },
    )


@docente_required
def token_sesion(request, sesion_id):
    sesion = get_object_or_404(SesionAsistencia, id=sesion_id, clase__docente=request.user)
    presentes = sesion.registros.filter(
        estado__in=[RegistroAsistencia.Estado.PRESENTE, RegistroAsistencia.Estado.PRESENTE_TARDANZA]
    ).count()
    total = sesion.registros.count()
    return JsonResponse(
        {
            "token": sesion.token_dinamico(),
            "seconds_to_refresh": sesion.segundos_para_renovar_token(),
            "presentes": presentes,
            "total": total,
            "activa": sesion.es_valida(),
        }
    )


@docente_required
@never_cache
def planilla_asistencia(request, clase_id):
    clase = get_object_or_404(Clase, id=clase_id, docente=request.user)
    sesion, _ = SesionAsistencia.objects.get_or_create(clase=clase)
    for inscripcion in Inscripcion.objects.filter(curso=clase.curso, estado=Inscripcion.Estado.REGULAR):
        RegistroAsistencia.objects.get_or_create(sesion=sesion, alumno=inscripcion.alumno)

    registros = (
        sesion.registros
        .select_related("alumno", "justificacion")
        .order_by("alumno__apellido", "alumno__nombre")
    )

    if request.method == "POST":
        for registro in registros:
            nuevo_estado = request.POST.get(f"estado_{registro.id}")
            if nuevo_estado in RegistroAsistencia.Estado.values:
                registro.estado = nuevo_estado
                registro.observaciones = request.POST.get(f"observaciones_{registro.id}", "").strip()
                registro.modificado_por = request.user
                registro.fecha_modificacion = timezone.now()
                registro.save()
        clase.estado = Clase.Estado.EN_REVISION
        clase.save(update_fields=["estado", "fecha_actualizacion"])
        messages.success(request, "Asistencia guardada y enviada a revision.")
        return redirect("asistencia:dashboard_docente")

    return render(request, "docente/planilla.html", {"clase": clase, "registros": registros})


@docente_required
def ver_alumnos(request, curso_id):
    curso = get_object_or_404(Curso, id=curso_id)
    if not CursoDocente.objects.filter(curso=curso, docente=request.user, activo=True).exists():
        messages.error(request, "No tenes permiso para este curso.")
        return redirect("asistencia:dashboard_docente")
    inscripciones = Inscripcion.objects.filter(curso=curso, estado=Inscripcion.Estado.REGULAR).select_related("alumno")
    return render(request, "docente/ver_alumnos.html", {"curso": curso, "inscripciones": inscripciones})


@docente_required
def historial_clases(request):
    clases = Clase.objects.filter(docente=request.user).select_related("curso").order_by("-fecha", "-hora_inicio")
    return render(request, "docente/historial.html", {"clases": clases})


@docente_required
@never_cache
def editar_clase(request, clase_id):
    clase = get_object_or_404(Clase, id=clase_id, docente=request.user)
    if not clase.puede_editar_docente:
        messages.error(request, "Esta clase ya no se puede modificar.")
        return redirect("asistencia:historial_clases")

    if request.method == "POST":
        clase.fecha = request.POST.get("fecha")
        clase.hora_inicio = request.POST.get("hora_inicio")
        clase.hora_fin = request.POST.get("hora_fin")
        clase.tema = request.POST.get("tema", "").strip()
        clase.observaciones_docente = request.POST.get("observaciones_docente", "").strip()
        try:
            clase.save()
            messages.success(request, "Clase actualizada.")
        except IntegrityError:
            messages.error(request, "Ya existe una clase para ese curso en esa fecha y hora.")
        return redirect("asistencia:historial_clases")
    return render(request, "docente/editar_clase.html", {"clase": clase})


@docente_required
@never_cache
def eliminar_clase(request, clase_id):
    clase = get_object_or_404(Clase, id=clase_id, docente=request.user)
    if not clase.puede_editar_docente:
        messages.error(request, "Esta clase ya no se puede eliminar.")
        return redirect("asistencia:historial_clases")

    if request.method == "POST":
        clase.delete()
        messages.success(request, "Clase eliminada.")
        return redirect("asistencia:historial_clases")
    return render(request, "docente/eliminar_clase.html", {"clase": clase})


@alumno_required
@never_cache
def dashboard_alumno(request):
    inscripciones = Inscripcion.objects.filter(alumno=request.user).select_related("curso__espacio", "curso__comision")
    asistencias = (
        RegistroAsistencia.objects
        .filter(alumno=request.user)
        .select_related("sesion__clase__curso__espacio", "justificacion")
        .order_by("-fecha_hora_registro")[:10]
    )
    return render(request, "alumno/dashboard.html", {"inscripciones": inscripciones, "asistencias": asistencias})


@alumno_required
def registrar_asistencia(request):
    if request.method != "POST":
        return redirect("asistencia:dashboard_alumno")

    token = request.POST.get("token", "").strip().upper()
    sesion = _buscar_sesion_por_token(token)
    if not sesion:
        messages.error(request, "Token invalido o expirado.")
        return redirect("asistencia:dashboard_alumno")

    if not Inscripcion.objects.filter(alumno=request.user, curso=sesion.clase.curso, estado=Inscripcion.Estado.REGULAR).exists():
        messages.error(request, "No estas inscripto en este curso.")
        return redirect("asistencia:dashboard_alumno")

    ahora = timezone.now()
    inicio = timezone.make_aware(datetime.combine(sesion.clase.fecha, sesion.clase.hora_inicio))
    estado = RegistroAsistencia.Estado.PRESENTE
    if ahora > inicio + timedelta(minutes=10):
        estado = RegistroAsistencia.Estado.PRESENTE_TARDANZA

    registro, created = RegistroAsistencia.objects.get_or_create(
        sesion=sesion,
        alumno=request.user,
        defaults={
            "estado": estado,
            "fecha_hora_registro": ahora,
            "ip_dispositivo": request.META.get("REMOTE_ADDR"),
        },
    )
    if created:
        messages.success(request, f"Asistencia registrada: {registro.get_estado_display()}.")
    elif registro.estado == RegistroAsistencia.Estado.AUSENTE:
        registro.estado = estado
        registro.fecha_hora_registro = ahora
        registro.ip_dispositivo = request.META.get("REMOTE_ADDR")
        registro.save(update_fields=["estado", "fecha_hora_registro", "ip_dispositivo"])
        messages.success(request, f"Asistencia registrada: {registro.get_estado_display()}.")
    else:
        messages.warning(request, "Ya registraste tu asistencia.")
    return redirect("asistencia:dashboard_alumno")


def _buscar_sesion_por_token(token):
    if not token:
        return None

    ahora = timezone.now()
    sesiones = (
        SesionAsistencia.objects.filter(activo=True, fecha_expiracion__gt=ahora)
        .select_related("clase__curso")
        .order_by("-fecha_generacion")
    )
    for sesion in sesiones:
        if sesion.token_dinamico_es_valido(token, ahora):
            return sesion
    return None


@alumno_required
@never_cache
def justificar_asistencia(request, registro_id):
    registro = get_object_or_404(RegistroAsistencia, id=registro_id, alumno=request.user)
    justificacion = getattr(registro, "justificacion", None)
    if request.method == "POST":
        archivo = request.FILES.get("archivo")
        defaults = {
            "alumno": request.user,
            "motivo": request.POST.get("motivo", "").strip(),
            "estado": Justificacion.Estado.PENDIENTE,
        }
        if archivo:
            defaults["archivo"] = archivo
        Justificacion.objects.update_or_create(registro=registro, defaults=defaults)
        registro.estado = RegistroAsistencia.Estado.AUSENTE_JUSTIFICADO
        registro.save(update_fields=["estado"])
        messages.success(request, "Justificacion enviada.")
        return redirect("asistencia:dashboard_alumno")
    return render(request, "alumno/justificar.html", {"registro": registro, "justificacion": justificacion})


@alumno_required
def eliminar_justificacion(request, registro_id):
    registro = get_object_or_404(RegistroAsistencia, id=registro_id, alumno=request.user)
    justificacion = get_object_or_404(Justificacion, registro=registro, alumno=request.user)
    if request.method == "POST":
        justificacion.delete()
        registro.estado = RegistroAsistencia.Estado.AUSENTE
        registro.save(update_fields=["estado"])
        messages.success(request, "Justificacion eliminada.")
    return redirect("asistencia:dashboard_alumno")
