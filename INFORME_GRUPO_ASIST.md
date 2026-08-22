# Informe para el grupo - Proyecto ASIST

## Estado actual

El proyecto ASIST es un prototipo funcional desarrollado con Django para gestionar asistencia academica. No es todavia una version final de produccion, pero ya permite mostrar el flujo principal del sistema:

- ingreso con usuario y contrasena;
- redireccion segun rol;
- gestion academica desde bedelia;
- asignacion de docentes y alumnos a cursos;
- inicio de clases por parte del docente;
- generacion de token/QR de asistencia;
- registro de asistencia desde el panel del alumno;
- carga manual de planilla por el docente;
- revision de clases por bedelia;
- reportes y exportacion a Excel.

## Roles implementados

El sistema trabaja con cuatro roles:

- `ADMIN`: usuario tecnico o administrador general.
- `BEDELIA`: gestiona datos academicos y controla clases dictadas.
- `DOCENTE`: inicia clases, genera QR/token y carga asistencias.
- `ALUMNO`: registra asistencia y puede justificar inasistencias.

## Estructura del proyecto

El proyecto fue separado en aplicaciones para mantener orden y escalabilidad:

- `apps/usuarios/`: usuarios, login, logout, roles y permisos.
- `apps/academico/`: institucion, carreras, resoluciones, materias, cursos e inscripciones.
- `apps/asistencia/`: clases, sesiones, QR/token, registros y justificaciones.
- `apps/bedelia/`: panel de gestion y control de clases.
- `apps/evaluaciones/`: evaluaciones, notas y condicion final.
- `apps/reportes/`: resumenes de asistencia y exportacion a planillas.
- `templates/`: pantallas HTML organizadas por rol.
- `static/`: archivos CSS y JavaScript.

## Flujo principal de asistencia

1. Bedelia carga la estructura academica: institucion, carrera, materias, comisiones y cursos.
2. Bedelia crea usuarios y asigna roles.
3. Bedelia inscribe alumnos en cursos y asigna docentes.
4. El docente inicia una clase.
5. Django crea una `Clase` y una `SesionAsistencia`.
6. El sistema genera un token dinamico.
7. El QR muestra ese token.
8. El alumno entra con su usuario y registra asistencia escaneando el QR o escribiendo el token.
9. Django valida que el alumno este logueado, inscripto y que el token sea valido.
10. Se guarda un `RegistroAsistencia` con alumno, clase, estado, hora e IP.
11. El docente puede revisar la planilla.
12. Bedelia puede validar u observar la clase.
13. Se generan reportes y planillas Excel.

## Seguridad implementada

El sistema ya cuenta con:

- autenticacion de usuarios;
- roles separados;
- permisos por decoradores;
- proteccion CSRF en formularios;
- token QR dinamico;
- vencimiento de sesion de asistencia;
- validacion de alumno inscripto;
- una sola asistencia por alumno y sesion;
- control para que el docente solo vea sus cursos;
- no-cache en pantallas sensibles;
- restricciones de base de datos para evitar duplicados.

## Puntos pendientes antes de produccion

Para una version real de produccion todavia falta:

- configurar `DEBUG=False`;
- sacar `SECRET_KEY` del codigo y usar variables de entorno;
- definir `ALLOWED_HOSTS` con dominio real;
- usar PostgreSQL en vez de SQLite;
- activar validadores de contrasena;
- publicar con HTTPS;
- validar archivos de justificativos por extension y tamano;
- agregar pruebas automaticas;
- mejorar auditoria de cambios;
- considerar control por dispositivo, red o ubicacion para reforzar el QR.

## Camara y QR en celulares

El token manual funciona en desarrollo. La camara del celular puede no funcionar si se accede por HTTP, por ejemplo:

```text
http://192.168.18.65:8000/
```

Esto ocurre porque Android/Chrome exige HTTPS para permitir camara. En produccion se resuelve publicando el sistema con dominio y certificado SSL:

```text
https://asist.institucion.edu.ar
```

Para una demo se puede usar un tunel HTTPS como ngrok o Cloudflare Tunnel.

## Como ejecutar el proyecto

Desde la carpeta del proyecto:

```powershell
cd C:\Users\HP\ProgramacionIII\Django\asist
```

Activar entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```powershell
pip install -r requirements.txt
```

Aplicar migraciones:

```powershell
python manage.py migrate
```

Crear superusuario si hace falta:

```powershell
python manage.py createsuperuser
```

Levantar servidor:

```powershell
python manage.py runserver
```

Abrir en el navegador:

```text
http://127.0.0.1:8000/
```

Para probar desde un celular en la misma red Wi-Fi:

```powershell
python manage.py runserver 0.0.0.0:8000
```

Luego abrir en el celular:

```text
http://IP-DE-LA-PC:8000/
```

Ejemplo:

```text
http://192.168.18.65:8000/
```

## Recomendacion para Git

Si, conviene subirlo a Git como avance del proyecto, aclarando que es un prototipo funcional. Antes de subir se recomienda:

- no subir `.venv/`;
- no subir `db.sqlite3` si contiene datos personales reales;
- no subir archivos temporales;
- mantener `requirements.txt`;
- subir `README.md`;
- subir capturas de pantalla en una carpeta como `docs/capturas/`;
- agregar una descripcion clara de lo que funciona y lo que falta.

## Capturas recomendadas

Conviene agregar capturas de:

- login;
- panel de bedelia;
- carga de personas y roles;
- carga de cursos;
- panel docente;
- inicio de clase;
- pantalla del QR/token;
- panel alumno;
- registro de asistencia con token;
- planilla del docente;
- reporte por curso;
- exportacion Excel.

## Evidencias cargadas

Se agregaron capturas reales del funcionamiento actual en la carpeta `docs/capturas/`:

- `01-login-pc.png`: pantalla de login en computadora.
- `02-docente-qr-token.png`: panel docente mostrando QR y token dinamico.
- `03-docente-historial.png`: historial de clases del docente.
- `04-bedelia-panel.png`: panel de bedelia con estructura academica cargada.
- `05-alumno-panel-android.jpeg`: panel alumno desde telefono Android, con curso e historial.
- `06-login-android.jpeg`: pantalla de login desde telefono Android.

Estas capturas muestran que el sistema ya funciona en navegador de PC y tambien desde celular en red local. La camara del celular no queda garantizada por HTTP local; para lectura QR real en Android se necesita HTTPS, o usar token manual durante la demo.

## Conclusion

El proyecto ya demuestra la idea central: un sistema web de asistencia academica con roles, control docente, validacion de alumno, QR/token dinamico y reportes. Todavia necesita ajustes para produccion segura, pero es adecuado para presentar al grupo y continuar el desarrollo de manera colaborativa.
