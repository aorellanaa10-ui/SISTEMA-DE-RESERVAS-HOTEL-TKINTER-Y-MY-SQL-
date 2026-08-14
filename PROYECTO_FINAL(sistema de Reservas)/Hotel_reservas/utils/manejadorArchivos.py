# utils/manejadorArchivos.py
import os
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    PDF_DISPONIBLE = True
except ImportError:
    PDF_DISPONIBLE = False

CARPETA_REPORTES = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reportes")


class ManejadorArchivos:
    """Genera reportes en formato .txt y .pdf."""

    def __init__(self):
        os.makedirs(CARPETA_REPORTES, exist_ok=True)

    def _nombreArchivo(self, prefijo: str, extension: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(CARPETA_REPORTES, f"{prefijo}_{timestamp}.{extension}")

    def _encabezado(self) -> str:
        linea = "=" * 60
        fecha = datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
        return (
            f"{linea}\n"
            f"         HOTEL RESERVAS - REPORTE\n"
            f"         Fecha: {fecha}\n"
            f"{linea}\n"
        )

    def guardarReporteTxt(self, reservas: list) -> str:
        ruta = self._nombreArchivo("reporte_reservas", "txt")
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(self._encabezado())
                archivo.write(f"  Total de reservas: {len(reservas)}\n\n")
                for reserva in reservas:
                    archivo.write("-" * 60 + "\n")
                    campos = {
                        "ID Reserva":    reserva.get("id", ""),
                        "Cliente":       reserva.get("cliente", ""),
                        "Cédula":        reserva.get("cedula", ""),
                        "Habitación":    reserva.get("habitacion", ""),
                        "Tipo":          reserva.get("tipo", ""),
                        "Fecha entrada": str(reserva.get("fecha_entrada", "")),
                        "Fecha salida":  str(reserva.get("fecha_salida", "")),
                        "Noches":        reserva.get("noches", ""),
                        "Total":         f"${float(reserva.get('total', 0)):.2f}",
                        "Estado":        reserva.get("estado", ""),
                    }
                    for campo, valor in campos.items():
                        archivo.write(f"  {campo:<16}: {valor}\n")
                archivo.write("\n" + "=" * 60 + "\n")
                archivo.write("           FIN DEL REPORTE\n")
                archivo.write("=" * 60 + "\n")
            return ruta
        except Exception as e:
            raise IOError(f"Error al guardar .txt: {e}")

    def guardarComprobanteTxt(self, datos: dict) -> str:
        ruta = self._nombreArchivo(f"comprobante_{datos.get('id', 0)}", "txt")
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(self._encabezado())
                
                archivo.write("  " + "=" * 56 + "\n")
                archivo.write("           COMPROBANTE DE RESERVA\n")
                archivo.write("  " + "=" * 56 + "\n\n")
                
                # ── Información de la Reserva ──────────────────
                archivo.write("  INFORMACIÓN DE LA RESERVA\n")
                archivo.write("  " + "-" * 56 + "\n")
                archivo.write(f"  ID Reserva      : #{datos.get('id', 'N/A')}\n")
                archivo.write(f"  Estado          : {str(datos.get('estado', 'N/A')).upper()}\n\n")
                
                # ── Datos del Cliente ──────────────────────────
                archivo.write("  DATOS DEL CLIENTE\n")
                archivo.write("  " + "-" * 56 + "\n")
                archivo.write(f"  Cliente         : {datos.get('cliente', 'N/A')}\n")
                archivo.write(f"  Cédula          : {datos.get('cedula', 'N/A')}\n\n")
                
                # ── Detalles de la Habitación ──────────────────
                archivo.write("  DETALLES DE LA HABITACIÓN\n")
                archivo.write("  " + "-" * 56 + "\n")
                archivo.write(f"  Habitación      : {datos.get('habitacion', 'N/A')}\n")
                archivo.write(f"  Tipo            : {datos.get('tipo', 'N/A')}\n\n")
                
                # ── Fechas de Hospedaje ───────────────────────
                archivo.write("  FECHAS DE HOSPEDAJE\n")
                archivo.write("  " + "-" * 56 + "\n")
                archivo.write(f"  Entrada         : {str(datos.get('fecha_entrada', 'N/A'))}\n")
                archivo.write(f"  Salida          : {str(datos.get('fecha_salida', 'N/A'))}\n")
                archivo.write(f"  Noches          : {str(datos.get('noches', 0))}\n\n")
                
                # ── Total a Pagar ─────────────────────────────
                archivo.write("  " + "=" * 56 + "\n")
                total = float(datos.get('total', 0))
                archivo.write(f"  TOTAL A PAGAR   : ${total:>40.2f}\n")
                archivo.write("  " + "=" * 56 + "\n\n")
                
                # ── Observaciones si las hay ───────────────────
                if datos.get('observaciones'):
                    archivo.write("  OBSERVACIONES\n")
                    archivo.write("  " + "-" * 56 + "\n")
                    archivo.write(f"  {str(datos.get('observaciones', ''))}\n\n")
                
                # ── Pie de página ─────────────────────────────
                archivo.write("  " + "=" * 56 + "\n")
                archivo.write("  ✓ Comprobante digital válido\n")
                archivo.write("  ¡Gracias por elegir Hotel Reservas!\n")
                archivo.write("  Esperamos su llegada\n")
                archivo.write("  info@hotelreservas.com | Tel: +593 9 0000-0000\n")
                archivo.write("  " + "=" * 56 + "\n")
                
            return ruta
        except Exception as e:
            raise IOError(f"Error al guardar comprobante .txt: {e}")

    def guardarReportePdf(self, reservas: list) -> str:
        if not PDF_DISPONIBLE:
            raise ImportError("Instala reportlab: pip install reportlab")
        ruta   = self._nombreArchivo("reporte_reservas", "pdf")
        doc    = SimpleDocTemplate(ruta, pagesize=A4,
                                   leftMargin=2*cm, rightMargin=2*cm,
                                   topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        story  = []
        story.append(Paragraph("HOTEL RESERVAS — Reporte General", styles["Title"]))
        story.append(Paragraph(
            f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')} | "
            f"Total registros: {len(reservas)}", styles["Normal"]
        ))
        story.append(Spacer(1, 0.5*cm))
        encabezados = ["ID", "Cliente", "Hab.", "Entrada", "Salida", "Noches", "Total", "Estado"]
        filas = [encabezados]
        for r in reservas:
            filas.append([
                str(r.get("id", "")),
                r.get("cliente", "")[:20],
                r.get("habitacion", ""),
                str(r.get("fecha_entrada", "")),
                str(r.get("fecha_salida", "")),
                str(r.get("noches", "")),
                f"${float(r.get('total', 0)):.2f}",
                r.get("estado", ""),
            ])
        tabla = Table(filas, repeatRows=1)
        tabla.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
            ("TEXTCOLOR",     (0, 0), (-1, 0), colors.white),
            ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#ecf0f1")]),
            ("GRID",          (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE",      (0, 1), (-1, -1), 8),
        ]))
        story.append(tabla)
        doc.build(story)
        return ruta

    def guardarComprobantePdf(self, datos: dict) -> str:
        if not PDF_DISPONIBLE:
            raise ImportError("Instala reportlab: pip install reportlab")
        
        ruta = self._nombreArchivo(f"comprobante_{datos.get('id', 0)}", "pdf")
        doc = SimpleDocTemplate(ruta, pagesize=A4,
                                leftMargin=1.5*cm, rightMargin=1.5*cm,
                                topMargin=1.5*cm, bottomMargin=1.5*cm)
        styles = getSampleStyleSheet()
        story = []

        # ── Encabezado del hotel ──────────────────────────────────────
        story.append(Paragraph("🏨 HOTEL RESERVAS", 
                              styles["Title"]))
        story.append(Paragraph("Comprobante de Reserva Confirmado",
                              styles["Heading2"]))
        story.append(Paragraph(f"Fecha: {datetime.now().strftime('%d de %B de %Y')}",
                              styles["Normal"]))
        story.append(Spacer(1, 0.3*cm))

        # ── Línea separadora ──────────────────────────────────────────
        story.append(Paragraph("_" * 80, styles["Normal"]))
        story.append(Spacer(1, 0.3*cm))

        # ── SECCIÓN 1: INFORMACIÓN DE LA RESERVA ──────────────────────
        story.append(Paragraph("<b>INFORMACIÓN DE LA RESERVA</b>", 
                              styles["Heading3"]))
        
        datos_reserva = [
            ["ID Reserva:", f"#{datos.get('id', 'N/A')}"],
            ["Estado:", str(datos.get('estado', 'N/A')).upper()],
        ]
        tabla1 = Table(datos_reserva, colWidths=[4*cm, 10*cm])
        tabla1.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (0, 0), (0, -1), "RIGHT"),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(tabla1)
        story.append(Spacer(1, 0.4*cm))

        # ── SECCIÓN 2: DATOS DEL CLIENTE ─────────────────────────────
        story.append(Paragraph("<b>DATOS DEL CLIENTE</b>", 
                              styles["Heading3"]))
        
        datos_cliente = [
            ["Cliente:", datos.get('cliente', 'N/A')],
            ["Cédula:", datos.get('cedula', 'N/A')],
        ]
        tabla2 = Table(datos_cliente, colWidths=[4*cm, 10*cm])
        tabla2.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (0, 0), (0, -1), "RIGHT"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(tabla2)
        story.append(Spacer(1, 0.4*cm))

        # ── SECCIÓN 3: DETALLES DE LA HABITACIÓN ──────────────────────
        story.append(Paragraph("<b>DETALLES DE LA HABITACIÓN</b>", 
                              styles["Heading3"]))
        
        datos_hab = [
            ["Número de Habitación:", datos.get('habitacion', 'N/A')],
            ["Tipo:", datos.get('tipo', 'N/A')],
        ]
        tabla3 = Table(datos_hab, colWidths=[4*cm, 10*cm])
        tabla3.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (0, 0), (0, -1), "RIGHT"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(tabla3)
        story.append(Spacer(1, 0.4*cm))

        # ── SECCIÓN 4: FECHAS Y NOCHES ───────────────────────────────
        story.append(Paragraph("<b>FECHAS DE HOSPEDAJE</b>", 
                              styles["Heading3"]))
        
        datos_fechas = [
            ["Fecha de Entrada:", str(datos.get('fecha_entrada', 'N/A'))],
            ["Fecha de Salida:", str(datos.get('fecha_salida', 'N/A'))],
            ["Noches:", str(datos.get('noches', 0))],
        ]
        tabla4 = Table(datos_fechas, colWidths=[4*cm, 10*cm])
        tabla4.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (0, 0), (0, -1), "RIGHT"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(tabla4)
        story.append(Spacer(1, 0.5*cm))

        # ── Línea separadora gruesa ───────────────────────────────────
        story.append(Paragraph("_" * 80, styles["Normal"]))
        story.append(Spacer(1, 0.3*cm))

        # ── SECCIÓN 5: MONTO TOTAL (DESTACADO) ────────────────────────
        total = float(datos.get('total', 0))
        datos_total = [
            ["", ""],
            ["TOTAL A PAGAR:", f"${total:.2f}"],
            ["", ""],
        ]
        tabla5 = Table(datos_total, colWidths=[4*cm, 10*cm])
        tabla5.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 12),
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#3498db")),
            ("TEXTCOLOR", (0, 1), (-1, 1), colors.white),
            ("PADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(tabla5)
        story.append(Spacer(1, 0.5*cm))

        # ── Observaciones si las hay ──────────────────────────────────
        if datos.get('observaciones'):
            story.append(Paragraph("<b>OBSERVACIONES:</b>", 
                                  styles["Heading3"]))
            story.append(Paragraph(str(datos.get('observaciones', '')), 
                                  styles["Normal"]))
            story.append(Spacer(1, 0.4*cm))

        # ── Línea separadora ──────────────────────────────────────────
        story.append(Paragraph("_" * 80, styles["Normal"]))
        story.append(Spacer(1, 0.5*cm))

        # ── Pie de página ─────────────────────────────────────────────
        story.append(Paragraph(
            "<i>✓ Comprobante digital válido.<br/>"
            "¡Gracias por elegir Hotel Reservas! Esperamos su llegada.<br/>"
            "Para consultas: info@hotelreservas.com | Tel: +593 9 0000-0000</i>",
            styles["Normal"]))

        doc.build(story)
        return ruta