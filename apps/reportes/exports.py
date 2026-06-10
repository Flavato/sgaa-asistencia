from copy import copy
from io import BytesIO
from pathlib import Path

from django.utils.text import slugify

from apps.academico.models import Inscripcion
from apps.asistencia.models import Clase, RegistroAsistencia


TEMPLATE_PATH = Path(__file__).resolve().parent / "plantillas" / "planilla_asistencia_2026.xlsx"
FIRST_STUDENT_ROW = 11
LAST_STUDENT_ROW = 72
FIRST_CLASS_COLUMN = 5
LAST_CLASS_COLUMN = 73
SUMMARY_START_COLUMN = 74
CLASS_COLUMNS = list(range(5, 41)) + list(range(42, 74))


ATTENDANCE_CODES = {
    RegistroAsistencia.Estado.PRESENTE: "P",
    RegistroAsistencia.Estado.PRESENTE_TARDANZA: "Pt",
    RegistroAsistencia.Estado.RETIRO_ANTICIPADO: "Ra",
    RegistroAsistencia.Estado.AUSENTE_JUSTIFICADO: "Aj",
    RegistroAsistencia.Estado.AUSENTE: "A",
}


EXPORTABLE_CLASS_STATES = [
    Clase.Estado.DICTADA,
    Clase.Estado.ASISTENCIA_CARGADA,
    Clase.Estado.EN_REVISION,
    Clase.Estado.OBSERVADA,
    Clase.Estado.VALIDADA,
    Clase.Estado.CERRADA,
]


def _safe_sheet_title(title):
    invalid = ["\\", "/", "*", "[", "]", ":", "?"]
    cleaned = title[:31]
    for char in invalid:
        cleaned = cleaned.replace(char, "-")
    return cleaned or "Planilla"


def _find_template_sheet(workbook, curso):
    target = curso.espacio.nombre.strip().lower()
    for sheet in workbook.worksheets:
        if sheet.title.strip().lower() == target and sheet.max_row >= 100:
            return sheet
    for preferred in ("1", "Programación I"):
        if preferred in workbook.sheetnames and workbook[preferred].max_row >= 100:
            return workbook[preferred]
    return workbook.worksheets[0]


def _copy_cell_style(source, target):
    if source.has_style:
        target._style = copy(source._style)
    if source.number_format:
        target.number_format = source.number_format
    if source.alignment:
        target.alignment = copy(source.alignment)
    if source.border:
        target.border = copy(source.border)
    if source.fill:
        target.fill = copy(source.fill)
    if source.font:
        target.font = copy(source.font)


def _prepare_single_sheet(workbook, curso):
    sheet = _find_template_sheet(workbook, curso)
    for other in list(workbook.worksheets):
        if other != sheet:
            workbook.remove(other)
    sheet.title = _safe_sheet_title(curso.espacio.nombre)
    return sheet


def _write_header(sheet, curso, docentes, total_clases):
    carrera = curso.espacio.resolucion.carrera
    sheet["B1"] = carrera.nombre
    sheet["B2"] = curso.espacio.anio
    sheet["B3"] = f"{curso.espacio.orden} - {curso.espacio.nombre}"
    sheet["B4"] = f"Resolucion {curso.espacio.resolucion.numero}"
    sheet["B5"] = ", ".join(str(docente) for docente in docentes) or "Sin docente asignado"
    sheet["B6"] = f"{curso.comision.nombre} - {curso.comision.get_turno_display()}"
    sheet["CB3"] = total_clases


def _clear_planilla_area(sheet):
    from openpyxl.cell.cell import MergedCell
    from openpyxl.utils import get_column_letter

    for row in range(FIRST_STUDENT_ROW, LAST_STUDENT_ROW + 1):
        for col in range(1, LAST_CLASS_COLUMN + 1):
            cell = sheet.cell(row=row, column=col)
            if not isinstance(cell, MergedCell):
                cell.value = None
        for col in range(SUMMARY_START_COLUMN, SUMMARY_START_COLUMN + 7):
            source = sheet.cell(row=FIRST_STUDENT_ROW, column=col)
            target = sheet.cell(row=row, column=col)
            _copy_cell_style(source, target)
            if not isinstance(target, MergedCell):
                target.value = None

    for col in CLASS_COLUMNS:
        for header_row in (9, 10):
            cell = sheet.cell(row=header_row, column=col)
            if not isinstance(cell, MergedCell):
                cell.value = None
        for summary_row in range(74, 80):
            column_letter = get_column_letter(col)
            if summary_row == 74:
                sheet.cell(summary_row, col).value = f'=COUNTIF({column_letter}11:{column_letter}72,"P")'
            elif summary_row == 75:
                sheet.cell(summary_row, col).value = f'=COUNTIF({column_letter}11:{column_letter}72,"Pt")'
            elif summary_row == 76:
                sheet.cell(summary_row, col).value = f'=COUNTIF({column_letter}11:{column_letter}72,"Ra")'
            elif summary_row == 77:
                sheet.cell(summary_row, col).value = f'=COUNTIF({column_letter}11:{column_letter}72,"Aj")'
            elif summary_row == 78:
                sheet.cell(summary_row, col).value = f'=COUNTIF({column_letter}11:{column_letter}72,"A")'
            elif summary_row == 79:
                sheet.cell(summary_row, col).value = f"=SUM({column_letter}74:{column_letter}78)"


def _write_students(sheet, inscripciones):
    student_rows = {}
    for offset, inscripcion in enumerate(inscripciones[: LAST_STUDENT_ROW - FIRST_STUDENT_ROW + 1]):
        row = FIRST_STUDENT_ROW + offset
        alumno = inscripcion.alumno
        sheet.cell(row=row, column=1).value = alumno.apellido
        sheet.cell(row=row, column=2).value = alumno.nombre
        sheet.cell(row=row, column=3).value = alumno.dni
        sheet.cell(row=row, column=4).value = "1°/2°"
        student_rows[alumno.id] = row

        sheet.cell(row=row, column=74).value = f'=COUNTIF(E{row}:BU{row},"P")'
        sheet.cell(row=row, column=75).value = f'=COUNTIF(E{row}:BU{row},"Pt")'
        sheet.cell(row=row, column=76).value = f'=COUNTIF(E{row}:BU{row},"Ra")'
        sheet.cell(row=row, column=77).value = f'=COUNTIF(E{row}:BU{row},"Aj")'
        sheet.cell(row=row, column=78).value = f'=COUNTIF(E{row}:BU{row},"A")'
        sheet.cell(row=row, column=79).value = f"=BV{row}+(BW{row}/2)+(BX{row}/2)+BY{row}"
        sheet.cell(row=row, column=80).value = f'=IF($CB$3=0,"",CA{row}*100/$CB$3)'

    return student_rows


def _write_classes_and_attendance(sheet, clases, student_rows):
    registros = (
        RegistroAsistencia.objects.filter(sesion__clase__in=clases)
        .select_related("sesion__clase", "alumno")
    )
    registro_por_clase_alumno = {
        (registro.sesion.clase_id, registro.alumno_id): registro
        for registro in registros
    }

    for offset, clase in enumerate(clases[: len(CLASS_COLUMNS)]):
        col = CLASS_COLUMNS[offset]
        sheet.cell(row=9, column=col).value = clase.fecha.day
        sheet.cell(row=10, column=col).value = clase.tema

        for alumno_id, row in student_rows.items():
            registro = registro_por_clase_alumno.get((clase.id, alumno_id))
            if registro:
                sheet.cell(row=row, column=col).value = ATTENDANCE_CODES.get(registro.estado, "")


def generar_planilla_curso(curso):
    from openpyxl import load_workbook

    workbook = load_workbook(TEMPLATE_PATH)
    sheet = _prepare_single_sheet(workbook, curso)

    docentes = [
        asignacion.docente
        for asignacion in curso.docentes_asignados.filter(activo=True).select_related("docente")
    ]
    clases = list(
        Clase.objects.filter(curso=curso, estado__in=EXPORTABLE_CLASS_STATES)
        .select_related("curso")
        .order_by("fecha", "hora_inicio")
    )
    inscripciones = list(
        Inscripcion.objects.filter(curso=curso, estado=Inscripcion.Estado.REGULAR)
        .select_related("alumno")
        .order_by("alumno__apellido", "alumno__nombre")
    )

    _write_header(sheet, curso, docentes, len(clases[: len(CLASS_COLUMNS)]))
    _clear_planilla_area(sheet)
    student_rows = _write_students(sheet, inscripciones)
    _write_classes_and_attendance(sheet, clases, student_rows)

    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output


def nombre_archivo_planilla(curso):
    filename = slugify(
        f"planilla-{curso.espacio.nombre}-{curso.comision.nombre}-{curso.ciclo.anio}"
    )
    return f"{filename}.xlsx"
