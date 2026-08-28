from __future__ import annotations

from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Preformatted, Spacer
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "RELATORIO_TECNICO.md"
OUTPUT = ROOT / "dist" / "Relatorio_Tecnico_Clima_Seguro.pdf"


def inline_markup(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", text)


def footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setFillColor(colors.HexColor("#667085"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(20 * mm, 12 * mm, "Clima Seguro — Desafio 5")
    canvas.drawRightString(190 * mm, 12 * mm, f"Página {document.page}")
    canvas.restoreState()


class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str, **kwargs) -> None:
        super().__init__(filename, **kwargs)
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="content",
        )
        self.addPageTemplates(PageTemplate(id="report", frames=frame, onPage=footer))
        self._heading_sequence = 0

    def beforeDocument(self) -> None:
        self._heading_sequence = 0

    def afterFlowable(self, flowable) -> None:
        if not isinstance(flowable, Paragraph):
            return
        style_name = flowable.style.name
        if style_name not in {"Heading1", "Heading2"}:
            return
        level = 0 if style_name == "Heading1" else 1
        text = flowable.getPlainText()
        key = f"heading-{self._heading_sequence}"
        self._heading_sequence += 1
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(text, key, level=level, closed=False)
        self.notify("TOCEntry", (level, text, self.page, key))


def build_story(markdown: str):
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Cover", parent=styles["Title"], fontSize=28, leading=34, textColor=colors.HexColor("#155EEF"), alignment=TA_CENTER, spaceAfter=16))
    styles.add(ParagraphStyle(name="Subtitle", parent=styles["Normal"], fontSize=13, leading=18, textColor=colors.HexColor("#475467"), alignment=TA_CENTER))
    styles.add(ParagraphStyle(name="CoverMeta", parent=styles["Normal"], fontSize=10, leading=16, textColor=colors.HexColor("#475467"), alignment=TA_CENTER))
    styles.add(ParagraphStyle(name="BulletText", parent=styles["BodyText"], fontSize=10, leading=15, leftIndent=12, firstLineIndent=-8, bulletIndent=2))
    styles.add(ParagraphStyle(name="TOCTitle", parent=styles["Heading1"], fontSize=18, leading=22, textColor=colors.HexColor("#155EEF"), spaceAfter=10))
    styles.add(ParagraphStyle(name="TOCLevel1", parent=styles["BodyText"], fontSize=9, leading=12, leftIndent=0, rightIndent=12, firstLineIndent=0, spaceBefore=0, spaceAfter=0, textColor=colors.HexColor("#101828")))
    styles.add(ParagraphStyle(name="TOCLevel2", parent=styles["BodyText"], fontSize=8.5, leading=11, leftIndent=12, rightIndent=12, firstLineIndent=0, spaceBefore=0, spaceAfter=0, textColor=colors.HexColor("#475467")))
    styles["Heading1"].textColor = colors.HexColor("#155EEF")
    styles["Heading1"].spaceBefore = 14
    styles["Heading1"].keepWithNext = True
    styles["Heading2"].textColor = colors.HexColor("#1849A9")
    styles["Heading2"].keepWithNext = True
    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 15

    story = [
        Spacer(1, 30 * mm),
        Paragraph("Clima Seguro", styles["Cover"]),
        Paragraph("Relatório Técnico — Desafio 5", styles["Subtitle"]),
        Spacer(1, 45 * mm),
        Paragraph("Ferramenta Inteligente para Comunicação Proativa com o Segurado", styles["Subtitle"]),
        Spacer(1, 18 * mm),
        Paragraph(
            "<b>Grupo:</b> InsurMinds Seguros<br/>"
            "<b>Integrantes:</b> Victor Hugo Araujo, João Carlos Mendonça, Adriéli Zacharias e Bruno Veiga<br/>"
            "agosto de 2026",
            styles["CoverMeta"],
        ),
        PageBreak(),
        Paragraph("Sumário", styles["TOCTitle"]),
    ]
    toc = TableOfContents()
    toc.levelStyles = [styles["TOCLevel1"], styles["TOCLevel2"]]
    story.extend([
        toc,
        PageBreak(),
    ])
    in_code = False
    content_started = False
    code_lines: list[str] = []

    for raw_line in markdown.splitlines()[1:]:
        line = raw_line.strip()
        if not content_started:
            if not line.startswith("## "):
                continue
            content_started = True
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
            story.append(Paragraph(line[2:], styles["BulletText"], bulletText="•"))
        elif line == ">":
            continue
        elif line.startswith("> "):
            story.append(Paragraph(inline_markup(line[2:]), styles["Italic"]))
        elif line[0:2].isdigit() and ". " in line[:4]:
            story.append(Paragraph(inline_markup(line), styles["BodyText"]))
        else:
            story.append(Paragraph(inline_markup(line), styles["BodyText"]))
    return story


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = ReportDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title="Relatório Técnico — Clima Seguro",
        author="InsurMinds Seguros",
    )
    document.multiBuild(build_story(SOURCE.read_text(encoding="utf-8")))
    print(OUTPUT)


if __name__ == "__main__":
    main()
