from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone


class RolNombre(models.TextChoices):
    ADMIN = "ADMIN", "Administrador"
    BEDELIA = "BEDELIA", "Bedelia"
    DOCENTE = "DOCENTE", "Docente"
    ALUMNO = "ALUMNO", "Alumno"


class PersonaManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("El email es obligatorio")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        user = self.create_user(email, password, **extra_fields)

        rol_admin, _ = Rol.objects.get_or_create(
            nombre=RolNombre.ADMIN,
            defaults={"descripcion": "Administrador del sistema"},
        )
        PersonaRol.objects.get_or_create(persona=user, rol=rol_admin)

        return user


class Rol(models.Model):
    nombre = models.CharField(
        max_length=20,
        choices=RolNombre.choices,
        unique=True,
        verbose_name="Nombre del rol",
    )
    descripcion = models.TextField(blank=True)

    class Meta:
        verbose_name = "Rol"
        verbose_name_plural = "Roles"

    def __str__(self):
        return self.get_nombre_display()


class Persona(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, max_length=150)
    dni = models.CharField(max_length=20, unique=True)
    apellido = models.CharField(max_length=100)
    nombre = models.CharField(max_length=100)
    legajo = models.CharField(max_length=50, unique=True, null=True, blank=True)
    dispositivo_id = models.CharField(max_length=255, null=True, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    objects = PersonaManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["dni", "apellido", "nombre"]

    class Meta:
        verbose_name = "Persona"
        verbose_name_plural = "Personas"
        ordering = ["apellido", "nombre"]

    def __str__(self):
        return f"{self.apellido}, {self.nombre}"

    def tiene_rol(self, rol_nombre):
        return self.persona_roles.filter(
            rol__nombre=rol_nombre,
            activo=True,
        ).exists()

    def get_roles(self):
        return list(
            self.persona_roles.filter(activo=True)
            .values_list("rol__nombre", flat=True)
        )

    def get_rol_display(self):
        roles = self.persona_roles.filter(activo=True).select_related("rol")
        return ", ".join(pr.rol.get_nombre_display() for pr in roles) or "Sin rol"

    @property
    def es_docente(self):
        return self.tiene_rol(RolNombre.DOCENTE)

    @property
    def es_alumno(self):
        return self.tiene_rol(RolNombre.ALUMNO)

    @property
    def identificador_label(self):
        if self.es_docente:
            return "Legajo docente"
        if self.es_alumno:
            return "Matrícula"
        return "Legajo interno"


class PersonaRol(models.Model):
    persona = models.ForeignKey(
        Persona,
        on_delete=models.CASCADE,
        related_name="persona_roles",
    )
    rol = models.ForeignKey(
        Rol,
        on_delete=models.CASCADE,
        related_name="persona_roles",
    )
    fecha_asignacion = models.DateField(default=timezone.now)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Persona - Rol"
        verbose_name_plural = "Personas - Roles"
        constraints = [
            models.UniqueConstraint(
                fields=["persona", "rol"],
                name="unique_persona_rol",
            )
        ]

    def __str__(self):
        return f"{self.persona} - {self.rol}"
