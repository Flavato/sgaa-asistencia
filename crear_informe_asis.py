from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Informe_Proyecto_ASIS_Gestion_de_Proyecto.docx"

BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "0B2545"
GRAY = "666666"
LIGHT_GRAY = "F2F4F7"
PALE_BLUE = "E8EEF5"
WHITE = "FFFFFF"
GREEN = "2E6B45"
AMBER = "8A5A00"
RED = "9B1C1C"


def set_run_font(run, name="Calibri", size=11, bold=None, italic=None, color="000000"):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="D6DCE4", size="4"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), size)
        tag.set(qn("w:space"), "0")
        tag.set(qn("w:color"), color)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_table_geometry(table, widths_dxa, indent=120):
    total = sum(widths_dxa)
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(indent))
    tbl_ind.set(qn("w:type"), "dxa")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
        for idx, (cell, width) in enumerate(zip(row.cells, widths_dxa)):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_keep_with_next(paragraph, keep=True):
    paragraph.paragraph_format.keep_with_next = keep


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Pagina ")
    set_run_font(run, size=9, color=GRAY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.167
    p.paragraph_format.left_indent = Inches(0.5 if level == 0 else 0.75)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    run = p.add_run(text)
    set_run_font(run)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.167
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    run = p.add_run(text)
    set_run_font(run)
    return p


def add_body(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.10
    if bold_lead and text.startswith(bold_lead):
        first = p.add_run(bold_lead)
        set_run_font(first, bold=True)
        rest = p.add_run(text[len(bold_lead):])
        set_run_font(rest)
    else:
        run = p.add_run(text)
        set_run_font(run)
    return p


def add_callout(doc, label, text, fill=PALE_BLUE, accent=BLUE):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_geometry(table, [9360])
    set_table_borders(table, color=accent, size="8")
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.10
    r1 = p.add_run(f"{label}: ")
    set_run_font(r1, bold=True, color=INK)
    r2 = p.add_run(text)
    set_run_font(r2, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def add_table(doc, headers, rows, widths, status_colors=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_geometry(table, widths)
    set_table_borders(table)
    header = table.rows[0]
    set_repeat_table_header(header)
    for idx, title in enumerate(headers):
        cell = header.cells[idx]
        set_cell_shading(cell, LIGHT_GRAY)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(title)
        set_run_font(run, size=9.5, bold=True, color=INK)
    for values in rows:
        row = table.add_row()
        for idx, value in enumerate(values):
            cell = row.cells[idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            color = "000000"
            bold = False
            if status_colors and idx == status_colors.get("column"):
                color = status_colors.get(str(value), "000000")
                bold = True
            run = p.add_run(str(value))
            set_run_font(run, size=9, bold=bold, color=color)
    set_table_geometry(table, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def heading(doc, text, level=1):
    p = doc.add_paragraph(text, style=f"Heading {level}")
    set_keep_with_next(p)
    return p


def apply_spanish_accents(doc):
    replacements = {
        "Gestion": "Gestión", "gestion": "gestión", "academica": "académica",
        "academico": "académico", "aplicacion": "aplicación", "Aplicacion": "Aplicación",
        "autenticacion": "autenticación", "automatizacion": "automatización",
        "configuracion": "configuración", "coordinacion": "coordinación",
        "contrasena": "contraseña", "codigo": "código", "Codigo": "Código",
        "comision": "comisión", "Comision": "Comisión", "decision": "decisión",
        "descomposicion": "descomposición", "diseno": "diseño", "Diseno": "Diseño",
        "documentacion": "documentación", "Documentacion": "Documentación",
        "evaluacion": "evaluación", "Evaluacion": "Evaluación", "expiracion": "expiración",
        "generacion": "generación", "integracion": "integración", "Integracion": "Integración",
        "institucion": "institución", "Institucion": "Institución",
        "implementacion": "implementación", "informacion": "información",
        "notificacion": "notificación", "notificaciones": "notificaciones",
        "organizacion": "organización", "Organizacion": "Organización",
        "planificacion": "planificación", "presentacion": "presentación",
        "produccion": "producción", "proximos": "próximos", "Proximos": "Próximos",
        "resolucion": "resolución", "Resolucion": "Resolución", "sesion": "sesión",
        "situacion": "situación", "tecnica": "técnica", "tecnico": "técnico",
        "validacion": "validación", "vision": "visión", "unico": "único",
        "util": "útil", "numero": "número", "modulos": "módulos", "Modulo": "Módulo",
        "analisis": "análisis", "Analisis": "Análisis", "pagina": "página",
        "minima": "mínima", "dinamico": "dinámico", "Dinamico": "Dinámico",
        "metodologia": "metodología", "logica": "lógica", "periodo": "período",
        "multiples": "múltiples", "simultaneas": "simultáneas", "linea": "línea",
        "mas": "más", "rapidez": "rapidez", "practica": "práctica",
        "basica": "básica", "estadisticas": "estadísticas", "optimos": "óptimos",
        "moviles": "móviles", "navegacion": "navegación", "criticos": "críticos",
        "automatica": "automática", "automaticos": "automáticos", "asignacion": "asignación",
        "definicion": "definición", "demostracion": "demostración", "comunicacion": "comunicación",
        "capacitacion": "capacitación", "estimacion": "estimación", "evolucion": "evolución",
        "revision": "revisión", "Revision": "Revisión", "descripcion": "descripción",
        "segun": "según", "tambien": "también", "todavia": "todavía", "aun": "aún",
        "despues": "después", "que": "que", "como": "como", "por que": "por qué",
        "Gaston": "Gastón", "Guinazu": "Guiñazú",
    }

    def iter_paragraphs(parent):
        for paragraph in parent.paragraphs:
            yield paragraph
        for table in parent.tables:
            for row in table.rows:
                for cell in row.cells:
                    yield from iter_paragraphs(cell)

    containers = [doc]
    for section in doc.sections:
        containers.extend([section.header, section.footer])
    for container in containers:
        for paragraph in iter_paragraphs(container):
            for run in paragraph.runs:
                value = run.text
                for source, target in replacements.items():
                    value = re.sub(rf"\b{re.escape(source)}\b", target, value)
                run.text = value


def configure_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    specs = {
        "Heading 1": (16, BLUE, 16, 8),
        "Heading 2": (13, BLUE, 12, 6),
        "Heading 3": (12, DARK_BLUE, 8, 4),
    }
    for name, (size, color, before, after) in specs.items():
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    for style_name in ("List Bullet", "List Bullet 2", "List Number"):
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(11)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.167


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("ASIS | Gestion de Proyecto de Software")
    set_run_font(hr, size=8.5, bold=True, color=GRAY)

    footer = section.footer
    add_page_number(footer.paragraphs[0])


def add_cover(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(90)
    p.paragraph_format.space_after = Pt(12)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("INFORME DE PROYECTO")
    set_run_font(r, size=12, bold=True, color=BLUE)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("ASIS")
    set_run_font(r, size=32, bold=True, color=INK)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(36)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Sistema de gestion de asistencia academica")
    set_run_font(r, size=16, color=DARK_BLUE)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Espacio curricular: Gestion de Proyecto de Software")
    set_run_font(r, size=11, bold=True)

    members = [
        "Araceli Mancilla",
        "Isabella Bermejo",
        "Enzo Cortez",
        "Flavia Torres",
        "Gaston Guiñazu",
    ]
    for member in members:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(1)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(member)
        set_run_font(r, size=10.5, color=GRAY)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(34)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Agosto de 2026")
    set_run_font(r, size=10, color=GRAY)
    doc.add_page_break()


def build_document():
    doc = Document()
    configure_styles(doc)
    configure_document(doc)
    add_cover(doc)

    heading(doc, "Resumen ejecutivo", 1)
    add_body(doc, "ASIS es un sistema web desarrollado con Django para organizar y automatizar la asistencia academica en instituciones educativas. La solucion centraliza personas, roles, carreras, materias, cursos, clases, inscripciones, asistencias, justificaciones y reportes. Cada usuario accede a funciones diferentes segun su rol: administracion o bedelia, docente y alumno.")
    add_body(doc, "El proyecto adopta un enfoque incremental: primero se definio el problema y el modelo de datos; luego se incorporaron autenticacion, estructura academica, gestion de clases, token de asistencia, justificaciones y reportes. El analisis del codigo actual muestra una base funcional amplia, aunque aun se requieren pruebas automatizadas, validacion con multiples usuarios, cierre de la experiencia QR, notificaciones, despliegue y algunas reglas automaticas.")
    add_callout(doc, "Estado general", "Prototipo funcional avanzado. Los circuitos principales existen, pero el proyecto todavia no debe considerarse listo para produccion porque faltan pruebas, seguridad de despliegue y validacion integral.")

    heading(doc, "1. Presentacion del proyecto", 1)
    heading(doc, "1.1 Problema identificado", 2)
    add_body(doc, "El control de asistencia realizado en papel o mediante registros dispersos consume tiempo de clase, dificulta el seguimiento individual y favorece errores, duplicaciones o perdida de informacion. Tambien limita la capacidad de bedelia y docentes para consultar indicadores actualizados y verificar el cumplimiento de la asistencia minima.")
    heading(doc, "1.2 Objetivo general", 2)
    add_body(doc, "Desarrollar un sistema de gestion de asistencia academica que permita registrar, consultar, justificar, revisar y reportar asistencias de manera segura, ordenada y accesible para los distintos actores institucionales.")
    heading(doc, "1.3 Objetivos especificos", 2)
    for item in [
        "Centralizar la informacion de personas, roles y estructura academica.",
        "Reducir el tiempo necesario para tomar asistencia durante una clase.",
        "Ofrecer un registro mediante token dinamico y una interfaz preparada para QR.",
        "Permitir que el alumno consulte su situacion y presente justificativos.",
        "Brindar a docentes y bedelia planillas, historiales y reportes exportables.",
        "Mantener trazabilidad sobre clases, registros y revisiones administrativas.",
    ]:
        add_bullet(doc, item)

    heading(doc, "1.4 Alcance actual", 2)
    add_body(doc, "El alcance actual corresponde a una aplicacion web institucional. Incluye autenticacion, gestion academica, clases y asistencia, justificaciones, revision por bedelia y reportes. No incluye todavia una aplicacion movil nativa, integraciones con sistemas externos, notificaciones automaticas ni un despliegue productivo formal.")

    heading(doc, "2. Equipo y organizacion", 1)
    add_table(
        doc,
        ["Integrante", "Rol principal", "Responsabilidad"],
        [
            ("Araceli Mancilla", "Project Manager", "Coordinacion, prioridades y seguimiento del proyecto."),
            ("Isabella Bermejo", "Frontend Developer", "Interfaces y experiencia de usuario."),
            ("Enzo Cortez", "Backend Developer", "Logica, datos y estructura de la aplicacion."),
            ("Flavia Torres", "UI/UX Designer", "Diseno visual, prototipos y experiencia de uso."),
            ("Gaston Guinazu", "Documentacion y soporte", "Gestion documental y apoyo al equipo."),
        ],
        [1800, 2100, 5460],
    )
    add_body(doc, "La distribucion de roles permite identificar responsables, pero el trabajo debe mantenerse colaborativo. Las decisiones de requerimientos, pruebas y cierre de cada incremento necesitan revision conjunta para evitar que el conocimiento quede concentrado en una sola persona.")
    add_callout(doc, "Herramientas de coordinacion", "El documento del grupo menciona Trello y Google Docs. Para el seguimiento conviene conservar un unico tablero con Backlog, Por hacer, En proceso, En revision y Terminado, y asociar cada tarea con responsable, prioridad y criterio de aceptacion.")

    heading(doc, "3. Actores y necesidades", 1)
    add_table(
        doc,
        ["Actor", "Necesidad principal", "Respuesta del sistema"],
        [
            ("Alumno", "Registrar y consultar su asistencia.", "Dashboard, ingreso de token, historial y justificacion."),
            ("Docente", "Iniciar clases y controlar la asistencia.", "Cursos asignados, sesion, token dinamico, planilla e historial."),
            ("Bedelia", "Administrar la estructura y supervisar clases.", "Panel academico, personas, roles, inscripciones y revisiones."),
            ("Administrador", "Mantener configuracion y permisos globales.", "Administracion de Django y permisos de superusuario."),
        ],
        [1500, 3300, 4560],
    )

    heading(doc, "4. Requerimientos", 1)
    heading(doc, "4.1 Requerimientos funcionales", 2)
    functional_rows = [
        ("RF-01", "Iniciar sesion con correo y contrasena.", "Implementado"),
        ("RF-02", "Redirigir y limitar funciones segun el rol.", "Implementado"),
        ("RF-03", "Gestionar institucion, carreras, resoluciones, materias, comisiones, ciclos y cursos.", "Implementado"),
        ("RF-04", "Gestionar personas, roles e inscripciones.", "Implementado"),
        ("RF-05", "Iniciar una clase y habilitar una sesion de asistencia.", "Implementado"),
        ("RF-06", "Generar y validar un token dinamico de asistencia.", "Implementado"),
        ("RF-07", "Registrar y modificar asistencia desde una planilla docente.", "Implementado"),
        ("RF-08", "Permitir al alumno presentar y eliminar un justificativo.", "Implementado"),
        ("RF-09", "Revisar clases y observaciones desde bedelia.", "Implementado"),
        ("RF-10", "Generar resumenes y exportar planillas a Excel.", "Implementado"),
        ("RF-11", "Registrar asistencia mediante una experiencia QR completa.", "Parcial"),
        ("RF-12", "Marcar ausente automaticamente al finalizar la clase.", "Pendiente"),
        ("RF-13", "Enviar notificaciones y recordatorios.", "Pendiente"),
        ("RF-14", "Integrarse con plataformas academicas externas.", "Pendiente"),
    ]
    add_table(doc, ["ID", "Requerimiento", "Estado"], functional_rows, [900, 6760, 1700], {"column": 2, "Implementado": GREEN, "Parcial": AMBER, "Pendiente": RED})

    heading(doc, "4.2 Requerimientos no funcionales", 2)
    nonfunctional_rows = [
        ("RNF-01", "Seguridad", "Autenticacion, permisos por rol y proteccion de datos sensibles.", "Parcial"),
        ("RNF-02", "Usabilidad", "Interfaz clara y adaptable a dispositivos moviles.", "En validacion"),
        ("RNF-03", "Rendimiento", "Respuesta fluida con multiples cursos y usuarios.", "No medido"),
        ("RNF-04", "Disponibilidad", "Acceso estable durante el horario institucional.", "Pendiente de despliegue"),
        ("RNF-05", "Mantenibilidad", "Codigo modular por aplicaciones Django.", "Implementado"),
        ("RNF-06", "Privacidad", "Acceso minimo necesario y cuidado de justificativos.", "Parcial"),
        ("RNF-07", "Compatibilidad", "Uso desde navegadores actuales en PC y celular.", "En validacion"),
        ("RNF-08", "Calidad", "Pruebas unitarias, integracion y aceptacion.", "Pendiente"),
    ]
    add_table(doc, ["ID", "Atributo", "Criterio esperado", "Estado"], nonfunctional_rows, [900, 1600, 4960, 1900])

    heading(doc, "4.3 Dependencias entre requerimientos", 2)
    add_body(doc, "Los requerimientos no se implementan de forma aislada. El registro de asistencia depende de que existan previamente una persona autenticada, un rol, una inscripcion, un curso, una clase y una sesion valida. De manera similar, los reportes dependen de que existan clases y registros consistentes. Identificar estas dependencias ayuda a ordenar el backlog y evita comenzar funciones que aun no tienen datos de apoyo.")

    heading(doc, "5. Estructura tecnica y entidades", 1)
    heading(doc, "5.1 Modulos de la aplicacion", 2)
    add_table(
        doc,
        ["Modulo", "Responsabilidad principal", "Estado"],
        [
            ("usuarios", "Personas, roles, autenticacion y acceso por perfil.", "Funcional"),
            ("academico", "Institucion, carreras, resoluciones, materias, cursos e inscripciones.", "Funcional"),
            ("asistencia", "Clases, sesiones, tokens, registros y justificaciones.", "Funcional"),
            ("bedelia", "Gestion institucional, revision de clases y observaciones.", "Funcional"),
            ("reportes", "Calculo de porcentajes y exportacion de planillas.", "Funcional"),
            ("evaluaciones", "Evaluaciones, notas y condicion final.", "Modelo y administracion; sin flujo completo de usuario"),
        ],
        [1700, 5200, 2460],
    )

    heading(doc, "5.2 Entidades principales", 2)
    for group, entities in [
        ("Usuarios y seguridad", "Persona, Rol y PersonaRol."),
        ("Estructura academica", "Institucion, Carrera, Resolucion, EspacioCurricular, Comision, CicloLectivo, Curso, CursoDocente e Inscripcion."),
        ("Asistencia", "Clase, SesionAsistencia, RegistroAsistencia y Justificacion."),
        ("Supervision", "RevisionClase y ObservacionDocente."),
        ("Evaluacion", "Evaluacion, Nota y CondicionFinal."),
    ]:
        add_body(doc, f"{group}: {entities}", bold_lead=f"{group}:")

    heading(doc, "5.3 Relaciones centrales del modelo", 2)
    for item in [
        "Una Persona puede tener uno o varios roles mediante PersonaRol.",
        "Una Carrera contiene espacios curriculares y se vincula con resoluciones.",
        "Un Curso combina materia, comision y ciclo lectivo; se relaciona con docentes e inscripciones.",
        "Una Clase pertenece a un curso y a un docente; puede abrir una SesionAsistencia.",
        "Un RegistroAsistencia vincula clase y alumno, y puede contener una Justificacion.",
        "Los reportes agregan clases y registros para calcular el porcentaje por alumno y curso.",
    ]:
        add_bullet(doc, item)

    heading(doc, "6. Diagramas UML recomendados", 1)
    heading(doc, "6.1 Diagrama de casos de uso", 2)
    add_body(doc, "Debe mostrar a los actores Alumno, Docente, Bedelia y Administrador alrededor del sistema ASIS. Los casos principales son iniciar sesion, registrar asistencia, consultar historial, justificar inasistencia, iniciar clase, gestionar planilla, administrar estructura academica, revisar clases y generar reportes.")
    heading(doc, "6.2 Diagrama de clases o dominio", 2)
    add_body(doc, "Debe representar las entidades del punto anterior y sus relaciones. Para una exposicion breve conviene priorizar Persona, Rol, Curso, Inscripcion, Clase, SesionAsistencia, RegistroAsistencia y Justificacion, y dejar el resto como contexto academico.")
    heading(doc, "6.3 Diagrama de secuencia: registro de asistencia", 2)
    for step in [
        "El docente inicia una clase.",
        "El sistema crea una sesion y genera un token dinamico.",
        "El alumno autenticado ingresa o escanea el token.",
        "El sistema comprueba rol, inscripcion, vigencia del token y ausencia de duplicados.",
        "El sistema crea o actualiza el registro y devuelve una confirmacion.",
        "La planilla del docente y los reportes reflejan el nuevo estado.",
    ]:
        add_number(doc, step)
    heading(doc, "6.4 Diagrama de actividad", 2)
    add_body(doc, "Puede resumir el flujo completo de una clase: preparacion, inicio, habilitacion de sesion, registro de alumnos, correccion manual, cierre, justificaciones, revision de bedelia y generacion de reportes.")

    heading(doc, "7. Aplicacion de los contenidos de la materia", 1)
    heading(doc, "7.1 Unidad 1: proceso, requerimientos, reutilizacion y Kanban", 2)
    add_body(doc, "ASIS refleja un proceso de desarrollo compuesto por unidades interrelacionadas. Los modulos Django funcionan como unidades que luego se integran para formar el sistema. El proyecto no siguio una cascada pura: los requerimientos y el modelo de datos fueron ajustados al aparecer nuevas necesidades, por ejemplo la unificacion de alumnos, docentes y administracion en Persona y la incorporacion de Resolucion.")
    add_body(doc, "La reutilizacion aparece en el uso de Django para autenticacion, modelos, formularios, panel administrativo y seguridad basica, y de openpyxl para exportar planillas. Estas decisiones reducen tiempo y riesgo, aunque obligan a controlar versiones y adaptar los requerimientos a las capacidades de los componentes.")
    add_body(doc, "El relevamiento distingue necesidades expresadas por alumnos, docentes y administracion, y las traduce a requerimientos del sistema. Kanban permite visualizar el trabajo, limitar tareas simultaneas y detectar bloqueos entre Backlog, Por hacer, En proceso, En revision y Terminado.")

    heading(doc, "7.2 Unidad 2: herramientas de control", 2)
    add_body(doc, "El tablero Kanban debe complementarse con un Burndown Chart. El grafico compara el esfuerzo pendiente con el tiempo disponible del sprint. Si la linea real queda por encima de la ideal, el equipo esta avanzando mas lento de lo previsto; si queda por debajo, avanza con mayor rapidez. Para que el dato sea util, cada tarea debe tener una estimacion y un criterio claro de terminado.")
    add_callout(doc, "Indicadores sugeridos", "Tareas terminadas por sprint, trabajo pendiente, cantidad de bloqueos, defectos encontrados, cobertura de pruebas y porcentaje de casos de uso validados.")

    heading(doc, "7.3 Unidad 3: desarrollo incremental, WBS, pruebas y recursos", 2)
    add_body(doc, "El desarrollo incremental permite entregar partes utilizables y aprender de cada validacion. En ASIS, los incrementos pueden organizarse como: base academica; autenticacion y roles; clases y token; justificaciones y supervision; reportes; pruebas y despliegue.")
    add_body(doc, "La WBS o estructura de descomposicion del trabajo divide el proyecto en entregables mas pequenos. Tambien ayuda a asignar responsables sin caer en la idea de que agregar personas siempre acelera un proyecto atrasado. Como plantea la ley de Brooks, sumar integrantes exige comunicacion y capacitacion, por lo que puede aumentar temporalmente el retraso.")

    heading(doc, "8. Avance por incrementos", 1)
    sprint_rows = [
        ("Sprint 1", "Analisis y diseno", "Requerimientos, actores, entidades y primeros UML.", "Avanzado"),
        ("Sprint 2", "Infraestructura", "Base de datos, modelos, autenticacion y roles.", "Implementado"),
        ("Sprint 3", "Asistencia", "Clases, sesion, token, planilla e historial.", "Implementado con validaciones pendientes"),
        ("Sprint 4", "Seguimiento", "Justificaciones, revision y reportes.", "Implementado parcialmente"),
        ("Sprint 5", "Entrega", "Pruebas, seguridad, despliegue y documentacion final.", "Pendiente"),
    ]
    add_table(doc, ["Incremento", "Objetivo", "Evidencia", "Estado"], sprint_rows, [1200, 1900, 4100, 2160])

    heading(doc, "9. Dificultades, riesgos y pendientes", 1)
    risk_rows = [
        ("Pruebas vacias", "Alto", "Los archivos de pruebas no contienen casos reales.", "Crear pruebas de modelos, permisos y flujo de asistencia."),
        ("Cierre de clase", "Alto", "No esta automatizada la asignacion de ausentes.", "Definir regla, horario, tarea programada e idempotencia."),
        ("Seguridad productiva", "Alto", "La configuracion local usa valores de desarrollo.", "Separar variables de entorno, desactivar DEBUG y ajustar hosts."),
        ("QR y concurrencia", "Medio", "Debe validarse con muchos alumnos al mismo tiempo.", "Pruebas simultaneas, expiracion, duplicados y feedback docente."),
        ("Notificaciones", "Medio", "Estan en los requerimientos, no en el flujo actual.", "Definir canal, eventos y consentimiento."),
        ("Integraciones externas", "Bajo en prototipo", "No existe contrato con otras plataformas.", "Dejar fuera del MVP o definir API y responsables."),
        ("Aplicacion Kotlin", "Bajo en etapa actual", "Puede ampliar alcance sin resolver el cierre web.", "Investigar despues de estabilizar el MVP web."),
    ]
    add_table(doc, ["Riesgo", "Prioridad", "Situacion", "Accion propuesta"], risk_rows, [1700, 1200, 3100, 3360])

    heading(doc, "10. WBS propuesta para completar el proyecto", 1)
    wbs_rows = [
        ("1. Calidad", "1.1 Pruebas de modelos; 1.2 permisos; 1.3 token; 1.4 reportes; 1.5 aceptacion.", "Equipo tecnico"),
        ("2. Asistencia", "2.1 Cierre de sesion; 2.2 ausentes automaticos; 2.3 control de duplicados; 2.4 feedback.", "Backend + frontend"),
        ("3. Seguridad", "3.1 Variables de entorno; 3.2 archivos; 3.3 permisos; 3.4 auditoria.", "Backend"),
        ("4. Experiencia", "4.1 QR; 4.2 mensajes; 4.3 responsive; 4.4 accesibilidad.", "Frontend + UI/UX"),
        ("5. Entrega", "5.1 Datos de prueba; 5.2 despliegue; 5.3 manual; 5.4 presentacion.", "Todo el equipo"),
    ]
    add_table(doc, ["Paquete", "Subtareas", "Responsables sugeridos"], wbs_rows, [1500, 5660, 2200])

    heading(doc, "11. Estrategia de pruebas", 1)
    for item in [
        "Pruebas unitarias: reglas de modelos, token dinamico, porcentajes y nombres de archivo.",
        "Pruebas de permisos: impedir que un alumno acceda a funciones docentes o de bedelia.",
        "Pruebas de integracion: crear curso, inscribir alumno, iniciar clase y registrar asistencia.",
        "Pruebas de concurrencia: varios alumnos registrando el mismo token sin duplicados.",
        "Pruebas de aceptacion: recorridos completos con alumno, docente y bedelia.",
        "Pruebas de interfaz: celular y escritorio, mensajes claros, formularios y archivos adjuntos.",
        "Pruebas de seguridad: configuracion productiva, acceso a justificativos y manejo de sesiones.",
    ]:
        add_bullet(doc, item)
    add_body(doc, "Criterio de salida propuesto: todos los recorridos criticos aprobados, sin defectos bloqueantes, permisos verificados y respaldo de la base antes de una demostracion institucional.")

    heading(doc, "12. Propuesta de presentacion oral", 1)
    add_body(doc, "Para una presentacion breve de 8 a 10 minutos, conviene utilizar entre 9 y 10 diapositivas y evitar leer el informe completo. Cada integrante puede explicar una parte concreta y enlazarla con la siguiente.")
    oral_rows = [
        ("1", "Portada y problema", "Que es ASIS y por que se necesita.", "Araceli"),
        ("2", "Objetivos y alcance", "Que resuelve hoy y que queda fuera.", "Araceli"),
        ("3", "Usuarios y requerimientos", "Alumno, docente, bedelia y administrador.", "Gaston"),
        ("4", "Diseno y experiencia", "Interfaces, recorrido y prototipos.", "Isabella / Flavia"),
        ("5", "Entidades y UML", "Modelo de datos y flujo de asistencia.", "Enzo"),
        ("6", "Unidades de la materia", "Ciclo de vida, Kanban, Burndown, incremental y WBS.", "Gaston"),
        ("7", "Demostracion", "Inicio de clase, token, registro y reporte.", "Enzo / Isabella"),
        ("8", "Avances y bloqueos", "Estado real, riesgos y pruebas pendientes.", "Flavia"),
        ("9", "Proximos pasos", "Plan para cerrar el MVP.", "Araceli"),
        ("10", "Cierre", "Valor para la institucion y aprendizaje del equipo.", "Todo el grupo"),
    ]
    add_table(doc, ["Diap.", "Tema", "Idea central", "Expositor sugerido"], oral_rows, [800, 2300, 4360, 1900])
    add_callout(doc, "Frase de cierre", "ASIS transforma un registro aislado de asistencia en informacion util para alumnos, docentes y gestion institucional. El mayor avance es contar con un flujo funcional; el siguiente desafio es validarlo, probarlo y prepararlo para un uso real.")

    heading(doc, "13. Conclusion", 1)
    add_body(doc, "El proyecto ASIS evidencia la aplicacion practica de los contenidos de Gestion de Proyecto de Software. Parte de un problema concreto, releva requerimientos de distintos usuarios, organiza el producto en modulos, reutiliza componentes, trabaja por incrementos y necesita herramientas de control para sostener el avance.")
    add_body(doc, "La revision del codigo permite afirmar que el equipo supero la etapa de idea y dispone de un prototipo funcional avanzado. A la vez, una presentacion responsable debe reconocer los pendientes: automatizacion de ausentes, validacion QR, pruebas, seguridad productiva, despliegue y funciones futuras. Mostrar con claridad esta diferencia fortalece el informe porque demuestra capacidad de seguimiento, estimacion y toma de decisiones.")

    heading(doc, "Fuentes consultadas", 1)
    for source in [
        "Documento del equipo: PROYECTO ASIST.",
        "Materiales de las Unidades 1, 2 y 3 del espacio Gestion de Proyecto de Software.",
        "Sommerville, I. Ingenieria de Software. Pearson.",
        "Pressman, R. S. y Maxim, B. Ingenieria de Software: un enfoque practico. McGraw-Hill.",
        "Brooks, F. P. The Mythical Man-Month. Addison-Wesley.",
        "Codigo fuente del proyecto ASIS: modulos usuarios, academico, asistencia, bedelia, evaluaciones y reportes.",
    ]:
        add_bullet(doc, source)

    apply_spanish_accents(doc)
    doc.core_properties.title = "Informe del Proyecto ASIS"
    doc.core_properties.subject = "Gestion de Proyecto de Software"
    doc.core_properties.author = "Equipo ASIS"
    doc.core_properties.keywords = "ASIS, Django, asistencia, gestion de proyectos, requerimientos"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_document()
