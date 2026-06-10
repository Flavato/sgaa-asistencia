from django.conf import settings
from django.db import models
from django.utils import timezone


class RevisionClase(models.Model):
    class Estado(models.TextChoices):
        APROBADA = "APROBADA", "Aprobada"
        OBSERVADA = "OBSERVADA", "Observada"
        RECHAZADA = "RECHAZADA", "Rechazada"

    clase = models.OneToOneField(
        "asistencia.Clase",
        on_delete=models.CASCADE,
        related_name="revision_bedelia",
    )
    revisado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="revisiones_clase",
    )
    estado = models.CharField(max_length=20, choices=Estado.choices)
    observacion = models.TextField(blank=True)
    fecha_revision = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Revision de clase"
        verbose_name_plural = "Revisiones de clases"
        ordering = ["-fecha_revision"]

    def __str__(self):
        return f"{self.clase} - {self.estado}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        clase = self.clase
        if self.estado == self.Estado.APROBADA:
            clase.estado = clase.Estado.VALIDADA
        elif self.estado == self.Estado.OBSERVADA:
            clase.estado = clase.Estado.OBSERVADA
        elif self.estado == self.Estado.RECHAZADA:
            clase.estado = clase.Estado.OBSERVADA

        clase.save(update_fields=["estado", "fecha_actualizacion"])


class ObservacionDocente(models.Model):
    clase = models.ForeignKey(
        "asistencia.Clase",
        on_delete=models.CASCADE,
        related_name="observaciones_bedelia",
    )
    creada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="observaciones_realizadas",
    )
    texto = models.TextField()
    resuelta = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Observacion al docente"
        verbose_name_plural = "Observaciones al docente"
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"Observacion - {self.clase}"