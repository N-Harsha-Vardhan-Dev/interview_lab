from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def generate_pdf(report, filename="report.pdf"):

    doc = SimpleDocTemplate(filename)
    styles = getSampleStyleSheet()

    content = []

    # Title
    content.append(Paragraph("Interview Report", styles["Title"]))
    content.append(Spacer(1, 10))

    # Score
    content.append(Paragraph(f"Overall Score: {report['overall_score']}/10", styles["Heading2"]))
    content.append(Spacer(1, 10))

    # Strengths
    content.append(Paragraph("Strengths:", styles["Heading2"]))
    for s in report["strengths"]:
        content.append(Paragraph(f"- {s}", styles["Normal"]))
    content.append(Spacer(1, 10))

    # Weaknesses
    content.append(Paragraph("Weaknesses:", styles["Heading2"]))
    for w in report["weaknesses"]:
        content.append(Paragraph(f"- {w}", styles["Normal"]))
    content.append(Spacer(1, 10))

    # Suggestions
    content.append(Paragraph("Suggestions:", styles["Heading2"]))
    for s in report["suggestions"]:
        content.append(Paragraph(f"- {s}", styles["Normal"]))

    doc.build(content)

    return filename