import hmac
import secrets
from hashlib import sha256
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Clase(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = "BORRADOR", "Borrador"
        DICTADA = "DICTADA", "Dictada"
        ASISTENCIA_CARGADA = "ASISTENCIA_CARGADA", "Asistencia cargada"
        EN_REVISION = "EN_REVISION", "En revision"
        OBSERVADA = "OBSERVADA", "Observada"
        VALIDADA = "VALIDADA", "Validada por bedelia"
        CERRADA = "CERRADA", "Cerrada"

    curso = models.ForeignKey(
        "academico.Curso",
        on_delete=models.CASCADE,
        related_name="clases",
    )
    docente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="clases_dictadas",
    )
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    tema = models.CharField(max_length=500)
    observaciones_docente = models.TextField(blank=True)
    estado = models.CharField(
        max_length=30,
        choices=Estado.choices,
        default=Estado.BORRADOR,
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Clase"
        verbose_name_plural = "Clases"
        ordering = ["-fecha", "-hora_inicio"]
        constraints = [
            models.UniqueConstraint(
                fields=["curso", "fecha", "hora_inicio"],
                name="unique_clase_curso_fecha_hora",
            )
        ]

    def __str__(self):
        return f"{self.curso} - {self.fecha} - {self.hora_inicio}"

    @property
    def puede_editar_docente(self):
        return self.estado in [
            self.Estado.BORRADOR,
            self.Estado.DICTADA,
            self.Estado.OBSERVADA,
        ]


class SesionAsistencia(models.Model):
    TOKEN_INTERVAL_SECONDS = 30
    TOKEN_TOLERANCE_WINDOWS = 1

    clase = models.OneToOneField(
        Clase,
        on_delete=models.CASCADE,
        related_name="sesion_asistencia",
    )
    token = models.CharField(max_length=8, unique=True, blank=True)
    fecha_generacion = models.DateTimeField(auto_now_add=True)
    fecha_expiracion = models.DateTimeField()
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Sesion de asistencia"
        verbose_name_plural = "Sesiones de asistencia"

    def __str__(self):
        return f"{self.clase} - {self.token}"

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = self.generar_token()

        if not self.fecha_expiracion:
            self.fecha_expiracion = timezone.now() + timedelta(minutes=30)

        super().save(*args, **kwargs)

    @staticmethod
    def generar_token():
        caracteres = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
        return "".join(secrets.choice(caracteres) for _ in range(8))

    def es_valida(self):
        return self.activo and self.fecha_expiracion > timezone.now()

    def token_dinamico(self, momento=None):
        momento = momento or timezone.now()
        ventana = int(momento.timestamp()) // self.TOKEN_INTERVAL_SECONDS
        return self._token_para_ventana(ventana)

    def segundos_para_renovar_token(self, momento=None):
        momento = momento or timezone.now()
        return self.TOKEN_INTERVAL_SECONDS - (int(momento.timestamp()) % self.TOKEN_INTERVAL_SECONDS)

    def token_dinamico_es_valido(self, token, momento=None):
        if not token or not self.es_valida():
            return False

        momento = momento or timezone.now()
        ventana_actual = int(momento.timestamp()) // self.TOKEN_INTERVAL_SECONDS
        token_normalizado = token.strip().upper()
        for diferencia in range(self.TOKEN_TOLERANCE_WINDOWS + 1):
            if hmac.compare_digest(token_normalizado, self._token_para_ventana(ventana_actual - diferencia)):
                return True
        return False

    def _token_para_ventana(self, ventana):
        caracteres = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
        mensaje = f"{self.pk}:{ventana}".encode()
        clave = settings.SECRET_KEY.encode()
        digest = hmac.new(clave, mensaje, sha256).digest()
        numero = int.from_bytes(digest[:8], "big")
        codigo = []
        for _ in range(8):
            numero, indice = divmod(numero, len(caracteres))
            codigo.append(caracteres[indice])
        return "".join(codigo)


class RegistroAsistencia(models.Model):
    class Estado(models.TextChoices):
        PRESENTE = "P", "Presente"
        PRESENTE_TARDANZA = "PT", "Presente con tardanza"
        RETIRO_ANTICIPADO = "RA", "Retiro anticipado"
        AUSENTE_JUSTIFICADO = "AJ", "Ausente justificado"
        AUSENTE = "A", "Ausente"

    sesion = models.ForeignKey(
        SesionAsistencia,
        on_delete=models.CASCADE,
        related_name="registros",
    )
    alumno = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="registros_asistencia",
    )
    estado = models.CharField(
        max_length=2,
        choices=Estado.choices,
        default=Estado.AUSENTE,
    )
    fecha_hora_registro = models.DateTimeField(null=True, blank=True)
    dispositivo_id = models.CharField(max_length=255, null=True, blank=True)
    ip_dispositivo = models.GenericIPAddressField(null=True, blank=True)
    observaciones = models.TextField(blank=True)
    modificado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="asistencias_modificadas",
    )
    fecha_modificacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Registro de asistencia"
        verbose_name_plural = "Registros de asistencia"
        constraints = [
            models.UniqueConstraint(
                fields=["sesion", "alumno"],
                name="unique_asistencia_sesion_alumno",
            )
        ]

    def __str__(self):
        return f"{self.alumno} - {self.sesion.clase} - {self.get_estado_display()}"

    @property
    def valor_asistencia(self):
        valores = {
            self.Estado.PRESENTE: 1,
            self.Estado.PRESENTE_TARDANZA: 0.5,
            self.Estado.RETIRO_ANTICIPADO: 0.5,
            self.Estado.AUSENTE_JUSTIFICADO: 1,
            self.Estado.AUSENTE: 0,
        }
        return valores.get(self.estado, 0)


class Justificacion(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        APROBADA = "APROBADA", "Aprobada"
        RECHAZADA = "RECHAZADA", "Rechazada"

    registro = models.OneToOneField(
        RegistroAsistencia,
        on_delete=models.CASCADE,
        related_name="justificacion",
    )
    alumno = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="justificaciones",
    )
    motivo = models.TextField()
    archivo = models.FileField(upload_to="justificaciones/", null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    observacion_bedelia = models.TextField(blank=True)
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    revisado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="justificaciones_revisadas",
    )
    fecha_revision = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Justificacion"
        verbose_name_plural = "Justificaciones"

    def __str__(self):
        return f"Justificacion - {self.alumno} - {self.estado}"
