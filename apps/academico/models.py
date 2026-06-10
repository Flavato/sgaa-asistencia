from django.conf import settings
from django.db import models
from django.utils import timezone


class Institucion(models.Model):
    class Nivel(models.TextChoices):
        INICIAL = "INICIAL", "Nivel Inicial"
        PRIMARIO = "PRIMARIO", "Nivel Primario"
        SECUNDARIO = "SECUNDARIO", "Nivel Secundario"
        SUPERIOR = "SUPERIOR", "Nivel Superior"

    nombre = models.CharField(max_length=200)
    cue = models.CharField(max_length=20, unique=True)
    nivel = models.CharField(max_length=20, choices=Nivel.choices)
    direccion = models.CharField(max_length=300, blank=True)
    director = models.CharField(max_length=200, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Institución"
        verbose_name_plural = "Instituciones"

    def __str__(self):
        return f"{self.nombre} ({self.cue})"


class Carrera(models.Model):
    institucion = models.ForeignKey(
        Institucion,
        on_delete=models.CASCADE,
        related_name="carreras",
    )
    nombre = models.CharField(max_length=200)
    titulo = models.CharField(max_length=200)
    duracion_anios = models.PositiveSmallIntegerField()
    vigente = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Carrera"
        verbose_name_plural = "Carreras"

    def __str__(self):
        return self.nombre


class Resolucion(models.Model):
    carrera = models.ForeignKey(
        Carrera,
        on_delete=models.CASCADE,
        related_name="resoluciones",
    )
    numero = models.CharField(max_length=100)
    fecha = models.DateField()
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Resolución"
        verbose_name_plural = "Resoluciones"

    def __str__(self):
        return f"Res. {self.numero} - {self.carrera}"


class EspacioCurricular(models.Model):
    class Tipo(models.TextChoices):
        ASIGNATURA = "ASIGNATURA", "Asignatura"
        MODULO = "MODULO", "Modulo"
        TALLER = "TALLER", "Taller"
        SEMINARIO = "SEMINARIO", "Seminario"
        PRACTICA = "PRACTICA", "Practica"

    resolucion = models.ForeignKey(
        Resolucion,
        on_delete=models.CASCADE,
        related_name="espacios_curriculares",
    )
    nombre = models.CharField(max_length=200)
    tipo = models.CharField(
        max_length=20,
        choices=Tipo.choices,
        default=Tipo.ASIGNATURA,
    )
    anio = models.PositiveSmallIntegerField()
    orden = models.PositiveSmallIntegerField()
    horas_catedra = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Espacio curricular"
        verbose_name_plural = "Espacios curriculares"
        ordering = ["anio", "orden"]

    def __str__(self):
        return f"{self.anio} - {self.nombre}"


class Comision(models.Model):
    class Turno(models.TextChoices):
        MANIANA = "MANIANA", "Mañana"
        TARDE = "TARDE", "Tarde"
        NOCHE = "NOCHE", "Noche"

    nombre = models.CharField(max_length=50)
    turno = models.CharField(max_length=20, choices=Turno.choices)
    aula = models.CharField(max_length=50, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Comisión"
        verbose_name_plural = "Comisiones"

    def __str__(self):
        return f"{self.nombre} - {self.get_turno_display()}"


class CicloLectivo(models.Model):
    anio = models.PositiveIntegerField(unique=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Ciclo lectivo"
        verbose_name_plural = "Ciclos lectivos"

    def __str__(self):
        return f"Ciclo {self.anio}"


class Curso(models.Model):
    espacio = models.ForeignKey(
        EspacioCurricular,
        on_delete=models.PROTECT,
        related_name="cursos",
    )
    comision = models.ForeignKey(
        Comision,
        on_delete=models.PROTECT,
        related_name="cursos",
    )
    ciclo = models.ForeignKey(
        CicloLectivo,
        on_delete=models.PROTECT,
        related_name="cursos",
    )
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        constraints = [
            models.UniqueConstraint(
                fields=["espacio", "comision", "ciclo"],
                name="unique_curso_espacio_comision_ciclo",
            )
        ]

    def __str__(self):
        return f"{self.espacio.nombre} - {self.comision.nombre} ({self.ciclo.anio})"


class CursoDocente(models.Model):
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name="docentes_asignados",
    )
    docente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cursos_dictados",
    )
    fecha_asignacion = models.DateField(default=timezone.now)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Curso - Docente"
        verbose_name_plural = "Cursos - Docentes"
        constraints = [
            models.UniqueConstraint(
                fields=["curso", "docente"],
                name="unique_curso_docente",
            )
        ]

    def __str__(self):
        return f"{self.docente} - {self.curso}"


class Inscripcion(models.Model):
    class Estado(models.TextChoices):
        REGULAR = "REGULAR", "Regular"
        BAJA = "BAJA", "Baja"
        FINALIZADA = "FINALIZADA", "Finalizada"

    alumno = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="inscripciones",
    )
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name="inscripciones",
    )
    fecha = models.DateField(default=timezone.now)
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.REGULAR,
    )

    class Meta:
        verbose_name = "Inscripcion"
        verbose_name_plural = "Inscripciones"
        constraints = [
            models.UniqueConstraint(
                fields=["alumno", "curso"],
                name="unique_alumno_curso",
            )
        ]

    def __str__(self):
        return f"{self.alumno} - {self.curso}"
