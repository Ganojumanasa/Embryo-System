from io import BytesIO
from reportlab.pdfgen import canvas
from django.http import HttpResponse

def generate_pdf_report():
    buffer = BytesIO()
    p = canvas.Canvas(buffer)
    p.drawString(100, 750, "Hello, this is your PDF report!")
    p.showPage()
    p.save()

    buffer.seek(0)
    return HttpResponse(buffer, content_type='application/pdf')
