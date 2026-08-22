from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "RELATORIO_TECNICO.md"
OUTPUT = ROOT / "dist" / "Relatorio_Tecnico_Clima_Seguro.pdf"


def footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setFillColor(colors.HexColor("#667085"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(20 * mm, 12 * mm, "Clima Seguro — Desafio 5")
    canvas.drawRightString(190 * mm, 12 * mm, f"Página {document.page}")
    canvas.restoreState()


def build_story(markdown: str):
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Cover", parent=styles["Title"], fontSize=28, leading=34, textColor=colors.HexColor("#155EEF"), alignment=TA_CENTER, spaceAfter=16))
    styles.add(ParagraphStyle(name="Subtitle", parent=styles["Normal"], fontSize=13, leading=18, textColor=colors.HexColor("#475467"), alignment=TA_CENTER))
    styles["Heading1"].textColor = colors.HexColor("#155EEF")
    styles["Heading1"].spaceBefore = 14
    styles["Heading2"].textColor = colors.HexColor("#1849A9")
    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 15

    story = [Spacer(1, 40 * mm), Paragraph("Clima Seguro", styles["Cover"]), Paragraph("Relatório Técnico — Desafio 5", styles["Subtitle"]), Spacer(1, 70 * mm), Paragraph("Ferramenta Inteligente para Comunicação Proativa com o Segurado", styles["Subtitle"]), PageBreak()]
    in_code = False
    code_lines: list[str] = []

    for raw_line in markdown.splitlines()[1:]:
        line = raw_line.strip()
        if line.startswith("```"):
            if in_code:
                story.append(Preformatted("\n".join(code_lines), styles["Code"]))
                code_lines = []
            in_code = not in_code
            continue
        if in_code:
            code_lines.append(raw_line)
        elif not line:
            story.append(Spacer(1, 2.5 * mm))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["Heading1"]))
        elif line.startswith("### "):
            story.append(Paragraph(line[4:], styles["Heading2"]))
        elif line.startswith("- "):
            story.append(Paragraph("• " + line[2:], styles["BodyText"]))
        elif line.startswith("> "):
            story.append(Paragraph(line[2:], styles["Italic"]))
        elif line[0:2].isdigit() and ". " in line[:4]:
            story.append(Paragraph(line, styles["BodyText"]))
        else:
            story.append(Paragraph(line.replace("`", "<font name='Courier'>", 1).replace("`", "</font>", 1), styles["BodyText"]))
    return story


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title="Relatório Técnico — Clima Seguro",
        author="Equipe Clima Seguro",
    )
    document.build(build_story(SOURCE.read_text(encoding="utf-8")), onFirstPage=footer, onLaterPages=footer)
    print(OUTPUT)


if __name__ == "__main__":
    main()
