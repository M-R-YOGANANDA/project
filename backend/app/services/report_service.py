from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def simple_pdf(title, headers, rows):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, title)
    y -= 30
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(40, y, " | ".join(headers))
    pdf.setFont("Helvetica", 9)
    for row in rows:
        y -= 18
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 9)
        pdf.drawString(40, y, " | ".join(str(value) for value in row))
    pdf.save()
    buffer.seek(0)
    return buffer
