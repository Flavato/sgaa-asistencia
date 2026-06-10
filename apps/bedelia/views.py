from django.contrib import messages
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.academico.models import (
    Carrera,
    CicloLectivo,
    Comision,
    Curso,
    CursoDocente,
    EspacioCurricular,
    Inscripcion,
    Institucion,
    Resolucion,
)
from apps.asistencia.models import Clase, RegistroAsistencia
from apps.usuarios.decorators import bedelia_required, role_required
from apps.usuarios.models import Persona, PersonaRol, Rol, RolNombre

from .models import RevisionClase


gestion_required = role_required("ADMIN", "BEDELIA")


def _delete_or_deactivate(request, obj, flag_name=None, success_label="Registro"):
    if request.method != "POST":
        return redirect("bedelia:dashboard")

    try:
        if flag_name:
            setattr(obj, flag_name, False)
            obj.save(update_fields=[flag_name])
            messages.success(request, f"{success_label} desactivado.")
        else:
            obj.delete()
            messages.success(request, f"{success_label} eliminado.")
    except ProtectedError:
        messages.error(request, f"No se puede eliminar {success_label.lower()} porque tiene datos relacionados.")
    return None


@gestion_required
def dashboard_bedelia(request):
    hoy = timezone.localdate()
    context = {
        "total_instituciones": Institucion.objects.filter(activa=True).count(),
        "total_carreras": Carrera.objects.filter(vigente=True).count(),
        "total_resoluciones": Resolucion.objects.filter(activa=True).count(),
        "total_materias": EspacioCurricular.objects.count(),
        "total_ciclos": CicloLectivo.objects.filter(activo=True).count(),
        "total_comisiones": Comision.objects.filter(activa=True).count(),
        "total_cursos": Curso.objects.filter(activo=True).count(),
        "total_docentes": PersonaRol.objects.filter(rol__nombre=RolNombre.DOCENTE, activo=True).count(),
        "total_alumnos": PersonaRol.objects.filter(rol__nombre=RolNombre.ALUMNO, activo=True).count(),
        "total_inscripciones": Inscripcion.objects.count(),
        "clases_hoy": Clase.objects.filter(fecha=hoy).count(),
        "presentes_hoy": RegistroAsistencia.objects.filter(
            sesion__clase__fecha=hoy,
            estado=RegistroAsistencia.Estado.PRESENTE,
        ).count(),
        "ausentes_hoy": RegistroAsistencia.objects.filter(
            sesion__clase__fecha=hoy,
            estado=RegistroAsistencia.Estado.AUSENTE,
        ).count(),
        "tardanzas_hoy": RegistroAsistencia.objects.filter(
            sesion__clase__fecha=hoy,
            estado=RegistroAsistencia.Estado.PRESENTE_TARDANZA,
        ).count(),
        "clases_pendientes": Clase.objects.filter(
            estado__in=[Clase.Estado.EN_REVISION, Clase.Estado.OBSERVADA]
        ).select_related("curso__espacio", "docente").order_by("-fecha")[:10],
    }
    return render(request, "bedelia/dashboard.html", context)


@gestion_required
def wizard_institucion(request, institucion_id=None):
    institucion = get_object_or_404(Institucion, id=institucion_id) if institucion_id else Institucion.objects.first()
    if request.method == "POST":
        data = {
            "nombre": request.POST.get("nombre", "").strip(),
            "cue": request.POST.get("cue", "").strip(),
            "nivel": request.POST.get("nivel", Institucion.Nivel.SUPERIOR),
            "direccion": request.POST.get("direccion", "").strip(),
            "director": request.POST.get("director", "").strip(),
        }
        if institucion:
            for field, value in data.items():
                setattr(institucion, field, value)
            try:
                institucion.save()
                messages.success(request, "Institucion actualizada.")
            except IntegrityError:
                messages.error(request, "Ya existe una institucion con ese CUE.")
        else:
            try:
                Institucion.objects.create(**data)
                messages.success(request, "Institucion creada.")
            except IntegrityError:
                messages.error(request, "Ya existe una institucion con ese CUE.")
        return redirect("bedelia:wizard_institucion")

    return render(
        request,
        "bedelia/wizard_institucion.html",
        {"institucion": institucion, "instituciones": Institucion.objects.all()},
    )


@gestion_required
def eliminar_institucion(request, institucion_id):
    institucion = get_object_or_404(Institucion, id=institucion_id)
    response = _delete_or_deactivate(request, institucion, "activa", "Institucion")
    return response or redirect("bedelia:wizard_institucion")


@gestion_required
def wizard_carrera(request, carrera_id=None):
    carrera = get_object_or_404(Carrera, id=carrera_id) if carrera_id else None
    instituciones = Institucion.objects.filter(activa=True)
    if request.method == "POST":
        data = {
            "institucion_id": request.POST.get("institucion"),
            "nombre": request.POST.get("nombre", "").strip(),
            "titulo": request.POST.get("titulo", "").strip(),
            "duracion_anios": request.POST.get("duracion_anios") or 3,
        }
        if carrera:
            for field, value in data.items():
                setattr(carrera, field, value)
            carrera.save()
            messages.success(request, "Carrera actualizada.")
        else:
            Carrera.objects.create(**data)
            messages.success(request, "Carrera creada.")
        return redirect("bedelia:wizard_carrera")

    return render(
        request,
        "bedelia/wizard_carrera.html",
        {
            "instituciones": instituciones,
            "carrera": carrera,
            "carreras": Carrera.objects.select_related("institucion"),
        },
    )


@gestion_required
def eliminar_carrera(request, carrera_id):
    carrera = get_object_or_404(Carrera, id=carrera_id)
    response = _delete_or_deactivate(request, carrera, "vigente", "Carrera")
    return response or redirect("bedelia:wizard_carrera")


@gestion_required
def wizard_resolucion(request, resolucion_id=None):
    resolucion = get_object_or_404(Resolucion, id=resolucion_id) if resolucion_id else None
    carreras = Carrera.objects.filter(vigente=True)
    if request.method == "POST":
        data = {
            "carrera_id": request.POST.get("carrera"),
            "numero": request.POST.get("numero", "").strip(),
            "fecha": request.POST.get("fecha"),
        }
        if resolucion:
            for field, value in data.items():
                setattr(resolucion, field, value)
            resolucion.save()
            messages.success(request, "Resolucion actualizada.")
        else:
            Resolucion.objects.create(**data)
            messages.success(request, "Resolucion creada.")
        return redirect("bedelia:wizard_resolucion")

    return render(
        request,
        "bedelia/wizard_resolucion.html",
        {
            "carreras": carreras,
            "resolucion": resolucion,
            "resoluciones": Resolucion.objects.select_related("carrera"),
        },
    )


@gestion_required
def eliminar_resolucion(request, resolucion_id):
    resolucion = get_object_or_404(Resolucion, id=resolucion_id)
    response = _delete_or_deactivate(request, resolucion, "activa", "Resolucion")
    return response or redirect("bedelia:wizard_resolucion")


@gestion_required
def wizard_materias(request, materia_id=None):
    materia = get_object_or_404(EspacioCurricular, id=materia_id) if materia_id else None
    resoluciones = Resolucion.objects.filter(activa=True)
    if request.method == "POST":
        data = {
            "resolucion_id": request.POST.get("resolucion"),
            "nombre": request.POST.get("nombre", "").strip(),
            "tipo": request.POST.get("tipo", EspacioCurricular.Tipo.ASIGNATURA),
            "anio": request.POST.get("anio") or 1,
            "orden": request.POST.get("orden") or 1,
            "horas_catedra": request.POST.get("horas_catedra") or 0,
        }
        if materia:
            for field, value in data.items():
                setattr(materia, field, value)
            materia.save()
            messages.success(request, "Materia actualizada.")
        else:
            EspacioCurricular.objects.create(**data)
            messages.success(request, "Materia creada.")
        return redirect("bedelia:wizard_materias")

    return render(
        request,
        "bedelia/wizard_materias.html",
        {
            "resoluciones": resoluciones,
            "materia": materia,
            "materias": EspacioCurricular.objects.select_related("resolucion", "resolucion__carrera"),
        },
    )


@gestion_required
def eliminar_materia(request, materia_id):
    materia = get_object_or_404(EspacioCurricular, id=materia_id)
    response = _delete_or_deactivate(request, materia, None, "Materia")
    return response or redirect("bedelia:wizard_materias")


@gestion_required
def wizard_ciclo(request, ciclo_id=None):
    ciclo = get_object_or_404(CicloLectivo, id=ciclo_id) if ciclo_id else None
    if request.method == "POST":
        data = {
            "anio": request.POST.get("anio"),
            "fecha_inicio": request.POST.get("fecha_inicio"),
            "fecha_fin": request.POST.get("fecha_fin"),
            "activo": request.POST.get("activo") == "on",
        }
        try:
            if ciclo:
                for field, value in data.items():
                    setattr(ciclo, field, value)
                ciclo.save()
                messages.success(request, "Ciclo lectivo actualizado.")
            else:
                CicloLectivo.objects.create(**data)
                messages.success(request, "Ciclo lectivo creado.")
        except IntegrityError:
            messages.error(request, "Ya existe un ciclo lectivo con ese anio.")
        return redirect("bedelia:wizard_ciclo")

    return render(request, "bedelia/wizard_ciclo.html", {"ciclo": ciclo, "ciclos": CicloLectivo.objects.all()})


@gestion_required
def eliminar_ciclo(request, ciclo_id):
    ciclo = get_object_or_404(CicloLectivo, id=ciclo_id)
    response = _delete_or_deactivate(request, ciclo, "activo", "Ciclo lectivo")
    return response or redirect("bedelia:wizard_ciclo")


@gestion_required
def wizard_comision(request, comision_id=None):
    comision = get_object_or_404(Comision, id=comision_id) if comision_id else None
    if request.method == "POST":
        data = {
            "nombre": request.POST.get("nombre", "").strip(),
            "turno": request.POST.get("turno", Comision.Turno.NOCHE),
            "aula": request.POST.get("aula", "").strip(),
        }
        if comision:
            for field, value in data.items():
                setattr(comision, field, value)
            comision.save()
            messages.success(request, "Comision actualizada.")
        else:
            Comision.objects.create(**data)
            messages.success(request, "Comision creada.")
        return redirect("bedelia:wizard_comision")

    return render(request, "bedelia/wizard_comision.html", {"comision": comision, "comisiones": Comision.objects.all()})


@gestion_required
def eliminar_comision(request, comision_id):
    comision = get_object_or_404(Comision, id=comision_id)
    response = _delete_or_deactivate(request, comision, "activa", "Comision")
    return response or redirect("bedelia:wizard_comision")


@gestion_required
def wizard_curso(request, curso_id=None):
    curso_edicion = get_object_or_404(Curso, id=curso_id) if curso_id else None
    if request.method == "POST":
        data = {
            "espacio_id": request.POST.get("espacio"),
            "comision_id": request.POST.get("comision"),
            "ciclo_id": request.POST.get("ciclo"),
        }
        try:
            if curso_edicion:
                for field, value in data.items():
                    setattr(curso_edicion, field, value)
                curso_edicion.save()
                curso = curso_edicion
                created = False
                messages.success(request, "Curso actualizado.")
            else:
                curso, created = Curso.objects.get_or_create(**data)
                messages.success(request, "Curso creado." if created else "El curso ya existia; se actualizo la asignacion.")
        except IntegrityError:
            messages.error(request, "Ya existe un curso con esa materia, comision y ciclo.")
            return redirect("bedelia:wizard_curso")

        docente_id = request.POST.get("docente")
        if docente_id:
            CursoDocente.objects.get_or_create(curso=curso, docente_id=docente_id)
        return redirect("bedelia:wizard_curso")

    docentes = Persona.objects.filter(
        persona_roles__rol__nombre=RolNombre.DOCENTE,
        persona_roles__activo=True,
        is_active=True,
    ).distinct()
    return render(
        request,
        "bedelia/wizard_curso.html",
        {
            "espacios": EspacioCurricular.objects.all(),
            "comisiones": Comision.objects.filter(activa=True),
            "ciclos": CicloLectivo.objects.filter(activo=True),
            "docentes": docentes,
            "curso_edicion": curso_edicion,
            "cursos": Curso.objects.select_related("espacio", "comision", "ciclo"),
        },
    )


@gestion_required
def eliminar_curso(request, curso_id):
    curso = get_object_or_404(Curso, id=curso_id)
    response = _delete_or_deactivate(request, curso, "activo", "Curso")
    return response or redirect("bedelia:wizard_curso")


@gestion_required
def wizard_persona(request, persona_id=None):
    persona_edicion = get_object_or_404(Persona, id=persona_id) if persona_id else None
    if request.method == "POST":
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")
        if password1 != password2:
            messages.error(request, "Las contrasenas no coinciden.")
            return redirect("bedelia:wizard_persona")

        try:
            if persona_edicion:
                persona = persona_edicion
                persona.email = request.POST.get("email", "").strip()
                persona.dni = request.POST.get("dni", "").strip()
                persona.apellido = request.POST.get("apellido", "").strip()
                persona.nombre = request.POST.get("nombre", "").strip()
                persona.legajo = request.POST.get("legajo") or None
                if password1:
                    persona.set_password(password1)
                persona.save()
                persona.persona_roles.update(activo=False)
            else:
                if not password1:
                    messages.error(request, "La contrasena es obligatoria.")
                    return redirect("bedelia:wizard_persona")
                persona = Persona.objects.create_user(
                    email=request.POST.get("email", "").strip(),
                    password=password1,
                    dni=request.POST.get("dni", "").strip(),
                    apellido=request.POST.get("apellido", "").strip(),
                    nombre=request.POST.get("nombre", "").strip(),
                    legajo=request.POST.get("legajo") or None,
                )
        except IntegrityError:
            messages.error(request, "Ya existe una persona con ese DNI, email o legajo.")
            return redirect("bedelia:wizard_persona")
        for rol_nombre in request.POST.getlist("roles"):
            rol, _ = Rol.objects.get_or_create(nombre=rol_nombre)
            persona_rol, _ = PersonaRol.objects.get_or_create(persona=persona, rol=rol)
            if not persona_rol.activo:
                persona_rol.activo = True
                persona_rol.save(update_fields=["activo"])
        messages.success(request, "Persona actualizada." if persona_edicion else "Persona creada.")
        return redirect("bedelia:wizard_persona")

    return render(
        request,
        "bedelia/wizard_persona.html",
        {
            "persona_edicion": persona_edicion,
            "roles_edicion": persona_edicion.get_roles() if persona_edicion else [],
            "roles_disponibles": Rol.objects.all(),
            "personas": Persona.objects.prefetch_related("persona_roles__rol").all(),
        },
    )


@gestion_required
def eliminar_persona(request, persona_id):
    persona = get_object_or_404(Persona, id=persona_id)
    response = _delete_or_deactivate(request, persona, "is_active", "Persona")
    return response or redirect("bedelia:wizard_persona")


@gestion_required
def wizard_inscripcion(request, inscripcion_id=None):
    inscripcion_edicion = get_object_or_404(Inscripcion, id=inscripcion_id) if inscripcion_id else None
    if request.method == "POST":
        alumno_id = request.POST.get("alumno")
        estado = request.POST.get("estado", Inscripcion.Estado.REGULAR)
        if inscripcion_edicion:
            inscripcion_edicion.alumno_id = alumno_id
            inscripcion_edicion.curso_id = request.POST.get("curso")
            inscripcion_edicion.estado = estado
            try:
                inscripcion_edicion.save()
                messages.success(request, "Inscripcion actualizada.")
            except IntegrityError:
                messages.error(request, "Ese alumno ya esta inscripto en ese curso.")
        else:
            for curso_id in request.POST.getlist("cursos"):
                inscripcion, _ = Inscripcion.objects.get_or_create(alumno_id=alumno_id, curso_id=curso_id)
                inscripcion.estado = estado
                inscripcion.save(update_fields=["estado"])
            messages.success(request, "Inscripcion registrada.")
        return redirect("bedelia:wizard_inscripcion")

    alumnos = Persona.objects.filter(
        persona_roles__rol__nombre=RolNombre.ALUMNO,
        persona_roles__activo=True,
        is_active=True,
    ).distinct()
    return render(
        request,
        "bedelia/wizard_inscripcion.html",
        {
            "cursos": Curso.objects.filter(activo=True).select_related("espacio", "comision", "ciclo"),
            "alumnos": alumnos,
            "inscripcion_edicion": inscripcion_edicion,
            "inscripciones": Inscripcion.objects.select_related("alumno", "curso").order_by("-fecha"),
        },
    )


@gestion_required
def eliminar_inscripcion(request, inscripcion_id):
    inscripcion = get_object_or_404(Inscripcion, id=inscripcion_id)
    response = _delete_or_deactivate(request, inscripcion, None, "Inscripcion")
    return response or redirect("bedelia:wizard_inscripcion")


@gestion_required
def clases_docentes(request):
    clases = Clase.objects.select_related("curso__espacio", "curso__comision", "docente").order_by("-fecha", "-hora_inicio")
    return render(request, "bedelia/clases_docentes.html", {"clases": clases})


@gestion_required
def revisar_clase(request, clase_id):
    clase = get_object_or_404(Clase, id=clase_id)
    if request.method == "POST":
        nuevo_estado = request.POST.get("estado")
        observacion = request.POST.get("observacion", "")
        RevisionClase.objects.update_or_create(
            clase=clase,
            defaults={
                "revisado_por": request.user,
                "estado": nuevo_estado,
                "observacion": observacion,
            },
        )
        messages.success(request, f"Clase procesada como {nuevo_estado}.")
        return redirect("bedelia:clases_docentes")

    return render(request, "bedelia/revisar_clase.html", {"clase": clase})
