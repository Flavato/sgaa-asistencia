from django.conf import settings
from django.db import models
from django.utils import timezone


class Evaluacion(models.Model):
    class Tipo(models.TextChoices):
        CLASE = "CLASE", "Clase"
        PARCIAL = "PARCIAL", "Parcial"
        RECUPERATORIO = "RECUPERATORIO", "Recuperatorio"
        INTEGRADOR = "INTEGRADOR", "Integrador"
        TRABAJO_PRACTICO = "TRABAJO_PRACTICO", "Trabajo practico"
        OTRO = "OTRO", "Otro"

    curso = models.ForeignKey(
        "academico.Curso",
        on_delete=models.CASCADE,
        related_name="evaluaciones",
    )
    descripcion = models.CharField(max_length=200)
    tipo = models.CharField(max_length=30, choices=Tipo.choices)
    fecha = models.DateField()
    obligatoria = models.BooleanField(default=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Evaluacion"
        verbose_name_plural = "Evaluaciones"
        ordering = ["fecha", "descripcion"]

    def __str__(self):
        return f"{self.descripcion} - {self.curso}"


class Nota(models.Model):
    class Estado(models.TextChoices):
        NUMERICA = "NUMERICA", "Numerica"
        PENDIENTE = "PENDIENTE", "Pendiente"
        PRESENTADO = "PRESENTADO", "Presentado"
        REHACER = "REHACER", "Rehacer"
        APROBADO = "APROBADO", "Aprobado"
        DESAPROBADO = "DESAPROBADO", "Desaprobado"
        APROBADO_OBSERVADO = "APROBADO_OBSERVADO", "Aprobado con observaciones"

    evaluacion = models.ForeignKey(
        Evaluacion,
        on_delete=models.CASCADE,
        related_name="notas",
    )
    alumno = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notas",
    )
    estado = models.CharField(
        max_length=30,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    calificacion = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
    )
    observaciones = models.TextField(blank=True)
    cargado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="notas_cargadas",
    )
    fecha_carga = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Nota"
        verbose_name_plural = "Notas"
        constraints = [
            models.UniqueConstraint(
                fields=["evaluacion", "alumno"],
                name="unique_nota_evaluacion_alumno",
            )
        ]

    def __str__(self):
        return f"{self.alumno} - {self.evaluacion} - {self.estado}"


class CondicionFinal(models.Model):
    class Condicion(models.TextChoices):
        CURSANDO = "CURSANDO", "Cursando"
        REGULAR = "REGULAR", "Regular"
        NO_REGULAR = "NO_REGULAR", "No regular"
        LIBRE = "LIBRE", "Estudiante libre"
        ACREDITADO = "ACREDITADO", "Acreditado"
        RECURSA = "RECURSA", "Recursa"

    alumno = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="condiciones_finales",
    )
    curso = models.ForeignKey(
        "academico.Curso",
        on_delete=models.CASCADE,
        related_name="condiciones_finales",
    )
    condicion = models.CharField(
        max_length=20,
        choices=Condicion.choices,
        default=Condicion.CURSANDO,
    )
    porcentaje_asistencia = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )
    observaciones = models.TextField(blank=True)
    actualizado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="condiciones_actualizadas",
    )
    fecha_actualizacion = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Condicion final"
        verbose_name_plural = "Condiciones finales"
        constraints = [
            models.UniqueConstraint(
                fields=["alumno", "curso"],
                name="unique_condicion_alumno_curso",
            )
        ]

    def __str__(self):
        return f"{self.alumno} - {self.curso} - {self.condicion}"