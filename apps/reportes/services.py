from decimal import Decimal, ROUND_HALF_UP

from apps.academico.models import Inscripcion
from apps.asistencia.models import Clase, RegistroAsistencia


PORCENTAJE_MINIMO_ASISTENCIA = Decimal("75.00")


def calcular_porcentaje(valor_obtenido, total_clases):
    if total_clases == 0:
        return Decimal("0.00")

    porcentaje = (Decimal(str(valor_obtenido)) * Decimal("100")) / Decimal(str(total_clases))
    return porcentaje.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def valor_asistencia_por_estado(estado):
    valores = {
        RegistroAsistencia.Estado.PRESENTE: Decimal("1"),
        RegistroAsistencia.Estado.PRESENTE_TARDANZA: Decimal("0.5"),
        RegistroAsistencia.Estado.RETIRO_ANTICIPADO: Decimal("0.5"),
        RegistroAsistencia.Estado.AUSENTE_JUSTIFICADO: Decimal("1"),
        RegistroAsistencia.Estado.AUSENTE: Decimal("0"),
    }
    return valores.get(estado, Decimal("0"))


def calcular_asistencia_alumno(curso, alumno):
    clases = Clase.objects.filter(
        curso=curso,
        estado__in=[
            Clase.Estado.ASISTENCIA_CARGADA,
            Clase.Estado.EN_REVISION,
            Clase.Estado.OBSERVADA,
            Clase.Estado.VALIDADA,
            Clase.Estado.CERRADA,
        ],
    )

    total_clases = clases.count()

    registros = RegistroAsistencia.objects.filter(
        sesion__clase__curso=curso,
        alumno=alumno,
        sesion__clase__in=clases,
    )

    presentes = registros.filter(estado=RegistroAsistencia.Estado.PRESENTE).count()
    tardanzas = registros.filter(estado=RegistroAsistencia.Estado.PRESENTE_TARDANZA).count()
    retiros = registros.filter(estado=RegistroAsistencia.Estado.RETIRO_ANTICIPADO).count()
    justificadas = registros.filter(estado=RegistroAsistencia.Estado.AUSENTE_JUSTIFICADO).count()
    ausentes = registros.filter(estado=RegistroAsistencia.Estado.AUSENTE).count()

    valor_total = sum(valor_asistencia_por_estado(registro.estado) for registro in registros)
    porcentaje = calcular_porcentaje(valor_total, total_clases)

    condicion_sugerida = "REGULAR" if porcentaje >= PORCENTAJE_MINIMO_ASISTENCIA else "NO_REGULAR"

    return {
        "alumno": alumno,
        "total_clases": total_clases,
        "presentes": presentes,
        "tardanzas": tardanzas,
        "retiros": retiros,
        "justificadas": justificadas,
        "ausentes": ausentes,
        "valor_total": valor_total,
        "porcentaje": porcentaje,
        "condicion_sugerida": condicion_sugerida,
    }


def calcular_resumen_curso(curso):
    inscripciones = (
        Inscripcion.objects
        .filter(curso=curso, estado=Inscripcion.Estado.REGULAR)
        .select_related("alumno")
        .order_by("alumno__apellido", "alumno__nombre")
    )

    alumnos = [
        calcular_asistencia_alumno(curso, inscripcion.alumno)
        for inscripcion in inscripciones
    ]

    clases = Clase.objects.filter(curso=curso)
    clases_dictadas = clases.exclude(estado=Clase.Estado.BORRADOR).count()
    clases_validadas = clases.filter(
        estado__in=[Clase.Estado.VALIDADA, Clase.Estado.CERRADA]
    ).count()
    clases_observadas = clases.filter(estado=Clase.Estado.OBSERVADA).count()
    clases_pendientes_revision = clases.filter(estado=Clase.Estado.EN_REVISION).count()

    return {
        "curso": curso,
        "clases_dictadas": clases_dictadas,
        "clases_validadas": clases_validadas,
        "clases_observadas": clases_observadas,
        "clases_pendientes_revision": clases_pendientes_revision,
        "alumnos": alumnos,
    }