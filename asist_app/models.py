from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from datetime import timedelta
import secrets


# ============================================
# MANAGER
# ============================================
class PersonaManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('El email es obligatorio')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('rol', 'ADMIN')
        return self.create_user(email, password, **extra_fields)


# ============================================
# 1. INSTITUCION
# ============================================
class Institucion(models.Model):
    NIVELES = [
        ('INICIAL', 'Nivel Inicial'),
        ('PRIMARIO', 'Nivel Primario'),
        ('SECUNDARIO', 'Nivel Secundario'),
        ('SUPERIOR', 'Nivel Superior'),
    ]

    nombre = models.CharField(max_length=200, verbose_name='Nombre oficial')
    cue = models.CharField(max_length=20, unique=True, verbose_name='Código/CUE')
    nivel = models.CharField(max_length=20, choices=NIVELES, verbose_name='Nivel educativo')
    direccion = models.CharField(max_length=300, blank=True, verbose_name='Dirección')
    director = models.CharField(max_length=200, blank=True, verbose_name='Director/a')
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Institución'
        verbose_name_plural = 'Instituciones'

    def __str__(self):
        return f'{self.nombre} ({self.cue})'


# ============================================
# 2. CARRERA
# ============================================
class Carrera(models.Model):
    institucion = models.ForeignKey(Institucion, on_delete=models.CASCADE, related_name='carreras')
    nombre = models.CharField(max_length=200, verbose_name='Nombre de la carrera')
    titulo = models.CharField(max_length=200, verbose_name='Título que otorga')
    duracion = models.IntegerField(verbose_name='Duración en años')
    vigente = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Carrera'
        verbose_name_plural = 'Carreras'

    def __str__(self):
        return f'{self.nombre} ({self.institucion.nombre})'


# ============================================
# 3. RESOLUCION
# ============================================
class Resolucion(models.Model):
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='resoluciones')
    numero = models.CharField(max_length=100, verbose_name='Número de resolución')
    fecha = models.DateField(verbose_name='Fecha de aprobación')
    activa = models.BooleanField(default=True, verbose_name='Vigente')

    class Meta:
        verbose_name = 'Resolución'
        verbose_name_plural = 'Resoluciones'

    def __str__(self):
        return f'Res. {self.numero} - {self.carrera.nombre}'


# ============================================
# 4. ESPACIO CURRICULAR (MATERIA)
# ============================================
class EspacioCurricular(models.Model):
    TIPOS = [
        ('ASIGNATURA', 'Asignatura'),
        ('MODULO', 'Módulo'),
        ('TALLER', 'Taller'),
        ('SEMINARIO', 'Seminario'),
        ('PRACTICA', 'Práctica'),
    ]

    resolucion = models.ForeignKey(Resolucion, on_delete=models.CASCADE, related_name='materias')
    nombre = models.CharField(max_length=200, verbose_name='Nombre de la materia')
    tipo = models.CharField(max_length=20, choices=TIPOS, default='ASIGNATURA')
    anio = models.IntegerField(verbose_name='Año de cursado')
    orden = models.IntegerField(verbose_name='Orden en el plan')
    horas = models.IntegerField(verbose_name='Horas cátedra totales')

    class Meta:
        verbose_name = 'Espacio Curricular'
        verbose_name_plural = 'Espacios Curriculares'
        ordering = ['anio', 'orden']

    def __str__(self):
        return f'{self.anio}° - {self.nombre}'


# ============================================
# 5. COMISION
# ============================================
class Comision(models.Model):
    TURNOS = [
        ('MAÑANA', 'Mañana'),
        ('TARDE', 'Tarde'),
        ('NOCHE', 'Noche'),
    ]

    nombre = models.CharField(max_length=50, verbose_name='Nombre', help_text='Ej: 1° A')
    turno = models.CharField(max_length=10, choices=TURNOS)
    aula = models.CharField(max_length=50, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Comisión'
        verbose_name_plural = 'Comisiones'

    def __str__(self):
        return f'{self.nombre} ({self.get_turno_display()})'


# ============================================
# 6. CICLO LECTIVO
# ============================================
class CicloLectivo(models.Model):
    anio = models.IntegerField(unique=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Ciclo Lectivo'
        verbose_name_plural = 'Ciclos Lectivos'

    def __str__(self):
        return f'Ciclo {self.anio}'


# ============================================
# 7. CURSO (nexo principal)
# ============================================
class Curso(models.Model):
    espacio = models.ForeignKey(EspacioCurricular, on_delete=models.PROTECT, related_name='cursos')
    comision = models.ForeignKey(Comision, on_delete=models.PROTECT, related_name='cursos')
    ciclo = models.ForeignKey(CicloLectivo, on_delete=models.PROTECT, related_name='cursos')
    docente = models.ForeignKey('Persona', on_delete=models.PROTECT, related_name='cursos_dictados', limit_choices_to={'rol': 'DOCENTE'})
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Curso'
        verbose_name_plural = 'Cursos'
        unique_together = ['espacio', 'comision', 'ciclo']

    def __str__(self):
        return f'{self.espacio.nombre} - {self.comision.nombre} ({self.ciclo.anio})'


# ============================================
# 8. PERSONA
# ============================================
class Persona(AbstractBaseUser, PermissionsMixin):
    ROLES = [
        ('ADMIN', 'Administrador'),
        ('DOCENTE', 'Docente'),
        ('ALUMNO', 'Alumno'),
    ]

    email = models.EmailField(unique=True, max_length=150)
    password = models.CharField(max_length=128)
    last_login = models.DateTimeField(null=True, blank=True)
    dni = models.CharField(max_length=20, unique=True)
    apellido = models.CharField(max_length=100)
    nombre = models.CharField(max_length=100)
    rol = models.CharField(max_length=20, choices=ROLES)
    institucion = models.ForeignKey(Institucion, on_delete=models.PROTECT, null=True, blank=True, related_name='personas')
    legajo = models.CharField(max_length=50, unique=True, null=True, blank=True, verbose_name='Legajo/Matrícula')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    objects = PersonaManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['dni', 'apellido', 'nombre', 'rol']

    class Meta:
        verbose_name = 'Persona'
        verbose_name_plural = 'Personas'
        ordering = ['apellido', 'nombre']

    def __str__(self):
        return f'{self.apellido}, {self.nombre}'

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser


# ============================================
# 9. INSCRIPCION
# ============================================
class Inscripcion(models.Model):
    alumno = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name='inscripciones', limit_choices_to={'rol': 'ALUMNO'})
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='inscripciones')
    fecha = models.DateField(default=timezone.now)
    estado = models.CharField(max_length=20, default='REGULAR')

    class Meta:
        verbose_name = 'Inscripción'
        verbose_name_plural = 'Inscripciones'
        unique_together = ['alumno', 'curso']

    def __str__(self):
        return f'{self.alumno} en {self.curso}'


# ============================================
# 10. CLASE
# ============================================
class Clase(models.Model):
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='clases')
    docente = models.ForeignKey(Persona, on_delete=models.PROTECT, related_name='clases_dictadas')
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    tema = models.CharField(max_length=500)
    asistencia_registrada = models.BooleanField(default=False)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Clase'
        verbose_name_plural = 'Clases'
        ordering = ['-fecha', '-hora_inicio']
        unique_together = ['curso', 'fecha']

    def __str__(self):
        return f'{self.curso} - {self.fecha}'


# ============================================
# 11. SESION DE ASISTENCIA (QR)
# ============================================
class SesionAsistencia(models.Model):
    clase = models.OneToOneField(Clase, on_delete=models.CASCADE, related_name='sesion')
    token = models.CharField(max_length=8, unique=True)
    qr_imagen = models.FileField(upload_to='qr_codigos/', null=True, blank=True)
    fecha_generacion = models.DateTimeField(auto_now_add=True)
    fecha_expiracion = models.DateTimeField()
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Sesión de Asistencia'
        verbose_name_plural = 'Sesiones de Asistencia'

    def __str__(self):
        return f'Token: {self.token}'

    def save(self, *args, **kwargs):
        if not self.token:
            caracteres = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
            self.token = ''.join(secrets.choice(caracteres) for _ in range(8))
        if not self.fecha_expiracion:
            from datetime import datetime
            inicio = datetime.combine(self.clase.fecha, self.clase.hora_inicio)
            self.fecha_expiracion = inicio + timedelta(minutes=30)
        super().save(*args, **kwargs)


# ============================================
# 12. REGISTRO DE ASISTENCIA
# ============================================
class RegistroAsistencia(models.Model):
    ESTADOS = [
        ('P', 'Presente'),
        ('A', 'Ausente'),
        ('T', 'Tardanza'),
        ('RA', 'Retiro Anticipado'),
        ('AJ', 'Ausencia Justificada'),
    ]

    sesion = models.ForeignKey(SesionAsistencia, on_delete=models.CASCADE, related_name='registros')
    alumno = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name='registros_asistencia', limit_choices_to={'rol': 'ALUMNO'})
    estado = models.CharField(max_length=2, choices=ESTADOS, default='A')
    dispositivo_id = models.CharField(max_length=255, null=True, blank=True)
    fecha_hora_registro = models.DateTimeField(null=True, blank=True)
    observaciones = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Registro de Asistencia'
        verbose_name_plural = 'Registros de Asistencia'
        unique_together = ['sesion', 'alumno']

    def __str__(self):
        return f'{self.alumno} - {self.get_estado_display()}'


# ============================================
# 13. JUSTIFICACION
# ============================================
class Justificacion(models.Model):
    registro = models.OneToOneField(RegistroAsistencia, on_delete=models.CASCADE, related_name='justificacion')
    alumno = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name='justificaciones')
    motivo = models.TextField()
    archivo = models.FileField(upload_to='justificaciones/', null=True, blank=True)
    estado = models.CharField(max_length=20, default='PENDIENTE')
    fecha_solicitud = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Justificación'
        verbose_name_plural = 'Justificaciones'

    def __str__(self):
        return f'Justificación {self.registro}'


# ============================================
# 14. EVALUACION
# ============================================
class Evaluacion(models.Model):
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='evaluaciones')
    descripcion = models.CharField(max_length=200)
    fecha = models.DateField()
    tipo = models.CharField(max_length=20, default='PARCIAL')

    class Meta:
        verbose_name = 'Evaluación'
        verbose_name_plural = 'Evaluaciones'

    def __str__(self):
        return f'{self.descripcion} - {self.curso}'


# ============================================
# 15. NOTA
# ============================================
class Nota(models.Model):
    evaluacion = models.ForeignKey(Evaluacion, on_delete=models.CASCADE, related_name='notas')
    alumno = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name='notas')
    calificacion = models.DecimalField(max_digits=4, decimal_places=2)
    docente = models.ForeignKey(Persona, on_delete=models.PROTECT, related_name='notas_cargadas')
    fecha_carga = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Nota'
        verbose_name_plural = 'Notas'
        unique_together = ['evaluacion', 'alumno']

    def __str__(self):
        return f'{self.alumno} - {self.calificacion}'