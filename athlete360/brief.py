from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4


def pdf(title, subtitle, lines):
    stream = BytesIO()
    c = Canvas(stream, pagesize=A4)
    c.setTitle(title)
    c.setFillColor("#102D36")
    c.rect(0, 708, 596, 134, fill=1, stroke=0)
    c.setFillColor("#79E6C3")
    c.setFont("Helvetica-Bold", 12)
    c.drawString(38, 808, "ATHLETE360    /    FIELD NOTES")
    c.setFillColor("white")
    c.setFont("Helvetica-Bold", 24)
    c.drawString(38, 762, title)
    c.setFont("Helvetica", 11)
    c.drawString(38, 731, subtitle)
    for i, line in enumerate(lines):
        if i % 2 == 0:
            c.setFillColor("#ECF5F2")
            c.rect(32, 663 - i * 19, 530, 19, fill=1, stroke=0)
        c.setFillColor("#15363C")
        c.setFont("Courier", 9)
        c.drawString(39, 669 - i * 19, line)
    c.setFont("Helvetica", 9)
    c.drawString(
        38,
        32,
        "SoccerMon  /  Midoglu et al.  /  CC BY 4.0  /  Historical observations for research only",
    )
    c.save()
    return stream.getvalue()
