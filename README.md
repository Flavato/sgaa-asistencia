# Sistema de Asistencia Academica

Proyecto Django para gestionar asistencia academica con cuatro roles:

- Administrador: acceso tecnico al panel de Django.
- Bedelia: carga institucion, carreras, materias, cursos, personas e inscripciones.
- Docente: dicta clases, genera token/QR y carga asistencia.
- Alumno: consulta su panel y justifica inasistencias.

## Estructura principal

- `asist/`: configuracion general del proyecto.
- `apps/usuarios/`: usuarios, roles, login y logout.
- `apps/academico/`: institucion, carreras, materias, cursos e inscripciones.
- `apps/asistencia/`: clases, sesiones, registros y justificaciones.
- `apps/bedelia/`: vistas HTML para gestion academica y control docente.
- `apps/evaluaciones/`: evaluaciones y notas.
- `apps/reportes/`: reportes de asistencia por curso.
- `templates/`: pantallas HTML por rol.

## Comandos utiles

```powershell
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```
