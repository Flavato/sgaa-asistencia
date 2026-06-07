from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import (
    Persona, Institucion, Carrera, Resolucion,
    EspacioCurricular, CicloLectivo, Comision, Curso,
    Inscripcion, Clase, SesionAsistencia, RegistroAsistencia
)


# ============================================
# AUTENTICACIÓN
# ============================================
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'¡Bienvenido/a {user.nombre}!')

            if user.rol == 'ADMIN':
                return redirect('dashboard_admin')
            elif user.rol == 'DOCENTE':
                return redirect('dashboard_docente')
            elif user.rol == 'ALUMNO':
                return redirect('dashboard_alumno')
        else:
            messages.error(request, 'Email o contraseña incorrectos')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'Sesión cerrada')
    return redirect('login')


# ============================================
# DASHBOARDS
# ============================================
@login_required
def dashboard_admin(request):
    total_instituciones = Institucion.objects.filter(activa=True).count()
    total_carreras = Carrera.objects.filter(vigente=True).count()
    total_resoluciones = Resolucion.objects.filter(activa=True).count()
    total_materias = EspacioCurricular.objects.all().count()
    total_ciclos = CicloLectivo.objects.filter(activo=True).count()
    total_comisiones = Comision.objects.filter(activa=True).count()
    total_cursos = Curso.objects.filter(activo=True).count()
    total_docentes = Persona.objects.filter(rol='DOCENTE', is_active=True).count()
    total_alumnos = Persona.objects.filter(rol='ALUMNO', is_active=True).count()

    hoy = timezone.now().date()
    clases_hoy = Clase.objects.filter(fecha=hoy).count()
    presentes_hoy = RegistroAsistencia.objects.filter(
        sesion__clase__fecha=hoy, estado='P'
    ).count()
    ausentes_hoy = RegistroAsistencia.objects.filter(
        sesion__clase__fecha=hoy, estado='A'
    ).count()
    tardanzas_hoy = RegistroAsistencia.objects.filter(
        sesion__clase__fecha=hoy, estado='T'
    ).count()

    context = {
        'total_instituciones': total_instituciones,
        'total_carreras': total_carreras,
        'total_resoluciones': total_resoluciones,
        'total_materias': total_materias,
        'total_ciclos': total_ciclos,
        'total_comisiones': total_comisiones,
        'total_cursos': total_cursos,
        'total_docentes': total_docentes,
        'total_alumnos': total_alumnos,
        'clases_hoy': clases_hoy,
        'presentes_hoy': presentes_hoy,
        'ausentes_hoy': ausentes_hoy,
        'tardanzas_hoy': tardanzas_hoy,
    }
    return render(request, 'administrador/dashboard_admin.html', context)


@login_required
def dashboard_docente(request):
    cursos = Curso.objects.filter(docente=request.user, activo=True)
    context = {'cursos': cursos}
    return render(request, 'docente/dashboard_docente.html', context)


@login_required
def dashboard_alumno(request):
    inscripciones = Inscripcion.objects.filter(alumno=request.user)
    asistencias = RegistroAsistencia.objects.filter(alumno=request.user).order_by('-fecha_hora_registro')[:10]
    context = {'inscripciones': inscripciones, 'asistencias': asistencias}
    return render(request, 'alumno/dashboard_alumno.html', context)


# ============================================
# WIZARD - INSTITUCIÓN
# ============================================
@login_required
def wizard_institucion(request):
    institucion = Institucion.objects.first()
    instituciones = Institucion.objects.all()
    
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        cue = request.POST.get('cue')
        nivel = request.POST.get('nivel')
        direccion = request.POST.get('direccion', '')
        director = request.POST.get('director', '')

        if institucion:
            institucion.nombre = nombre
            institucion.cue = cue
            institucion.nivel = nivel
            institucion.direccion = direccion
            institucion.director = director
            institucion.save()
            messages.success(request, 'Institución actualizada')
        else:
            Institucion.objects.create(
                nombre=nombre, cue=cue, nivel=nivel,
                direccion=direccion, director=director
            )
            messages.success(request, 'Institución creada')
        return redirect('wizard_institucion')

    return render(request, 'administrador/wizard_institucion.html', {
        'institucion': institucion,
        'instituciones': instituciones
    })


# ============================================
# WIZARD - CARRERA
# ============================================
@login_required
def wizard_carrera(request):
    institucion = Institucion.objects.first()
    if not institucion:
        messages.warning(request, 'Primero creá la institución')
        return redirect('wizard_institucion')

    if request.method == 'POST':
        Carrera.objects.create(
            institucion=institucion,
            nombre=request.POST.get('nombre'),
            titulo=request.POST.get('titulo', ''),
            duracion=request.POST.get('duracion', 3)
        )
        messages.success(request, 'Carrera creada')
        return redirect('wizard_carrera')

    carreras = Carrera.objects.all()
    return render(request, 'administrador/wizard_carrera.html', {'carreras': carreras})


# ============================================
# WIZARD - RESOLUCIÓN
# ============================================
@login_required
def wizard_resolucion(request):
    carreras = Carrera.objects.filter(vigente=True)
    resoluciones = Resolucion.objects.all()
    
    if not carreras.exists():
        messages.warning(request, 'Primero creá una carrera')
        return redirect('wizard_carrera')

    if request.method == 'POST':
        carrera = Carrera.objects.get(id=request.POST.get('carrera'))
        Resolucion.objects.create(
            carrera=carrera,
            numero=request.POST.get('numero'),
            fecha=request.POST.get('fecha')
        )
        messages.success(request, 'Resolución creada')
        return redirect('wizard_resolucion')

    return render(request, 'administrador/wizard_resolucion.html', {
        'carreras': carreras,
        'resoluciones': resoluciones
    })


# ============================================
# WIZARD - MATERIAS
# ============================================
@login_required
def wizard_materias(request):
    resoluciones = Resolucion.objects.filter(activa=True)
    materias = EspacioCurricular.objects.all().order_by('anio', 'orden')
    
    if not resoluciones.exists():
        messages.warning(request, 'Primero creá una resolución')
        return redirect('wizard_resolucion')

    if request.method == 'POST':
        resolucion = Resolucion.objects.get(id=request.POST.get('resolucion'))
        EspacioCurricular.objects.create(
            resolucion=resolucion,
            nombre=request.POST.get('nombre'),
            tipo=request.POST.get('tipo', 'ASIGNATURA'),
            anio=request.POST.get('anio', 1),
            orden=request.POST.get('orden', 1),
            horas=request.POST.get('horas', 64)
        )
        messages.success(request, 'Materia creada')
        return redirect('wizard_materias')

    return render(request, 'administrador/wizard_materias.html', {
        'resoluciones': resoluciones,
        'materias': materias
    })


# ============================================
# WIZARD - CICLO LECTIVO
# ============================================
@login_required
def wizard_ciclo(request):
    if request.method == 'POST':
        CicloLectivo.objects.create(
            anio=request.POST.get('anio'),
            fecha_inicio=request.POST.get('fecha_inicio'),
            fecha_fin=request.POST.get('fecha_fin')
        )
        messages.success(request, 'Ciclo lectivo creado')
        return redirect('wizard_ciclo')

    ciclos = CicloLectivo.objects.all()
    return render(request, 'administrador/wizard_ciclo.html', {'ciclos': ciclos})


# ============================================
# WIZARD - COMISIÓN
# ============================================
@login_required
def wizard_comision(request):
    if request.method == 'POST':
        Comision.objects.create(
            nombre=request.POST.get('nombre'),
            turno=request.POST.get('turno', 'MAÑANA'),
            aula=request.POST.get('aula', '')
        )
        messages.success(request, 'Comisión creada')
        return redirect('wizard_comision')

    comisiones = Comision.objects.all()
    return render(request, 'administrador/wizard_comision.html', {'comisiones': comisiones})


# ============================================
# WIZARD - CURSO
# ============================================
@login_required
def wizard_curso(request):
    espacios = EspacioCurricular.objects.all()
    comisiones = Comision.objects.filter(activa=True)
    ciclos = CicloLectivo.objects.filter(activo=True)
    docentes = Persona.objects.filter(rol='DOCENTE', is_active=True)

    if request.method == 'POST':
        Curso.objects.create(
            espacio_id=request.POST.get('espacio'),
            comision_id=request.POST.get('comision'),
            ciclo_id=request.POST.get('ciclo'),
            docente_id=request.POST.get('docente')
        )
        messages.success(request, 'Curso creado')
        return redirect('wizard_curso')

    cursos = Curso.objects.all()
    return render(request, 'administrador/wizard_curso.html', {
        'espacios': espacios,
        'comisiones': comisiones,
        'ciclos': ciclos,
        'docentes': docentes,
        'cursos': cursos
    })


# ============================================
# WIZARD - PERSONA
# ============================================
@login_required
def wizard_persona(request):
    if request.method == 'POST':
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, 'Las contraseñas no coinciden')
            return redirect('wizard_persona')

        Persona.objects.create_user(
            email=request.POST.get('email'),
            password=password1,
            dni=request.POST.get('dni'),
            apellido=request.POST.get('apellido'),
            nombre=request.POST.get('nombre'),
            rol=request.POST.get('rol'),
            legajo=request.POST.get('legajo', ''),
            institucion=Institucion.objects.first()
        )
        messages.success(request, 'Persona creada correctamente')
        return redirect('wizard_persona')

    docentes = Persona.objects.filter(rol='DOCENTE')
    alumnos = Persona.objects.filter(rol='ALUMNO')
    return render(request, 'administrador/wizard_persona.html', {
        'docentes': docentes,
        'alumnos': alumnos
    })