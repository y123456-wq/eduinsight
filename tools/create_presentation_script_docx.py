from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "EduInsight_课堂展示汇报稿.md"
OUT = ROOT / "docs" / "EduInsight_课堂展示汇报稿_最终版.docx"


def set_run_font(run, size=12, bold=False):
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(size)
    run.font.bold = bold


def set_paragraph_font(paragraph, size=12, bold=False):
    for run in paragraph.runs:
        set_run_font(run, size=size, bold=bold)


def set_cell_text(cell, text):
    cell.text = text
    for paragraph in cell.paragraphs:
        set_paragraph_font(paragraph, 11)


def add_horizontal_line(paragraph):
    p = paragraph._p
    p_pr = p.get_or_add_pPr()
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "AAB7C2")
    border.append(bottom)
    p_pr.append(border)


def add_markdown_paragraph(doc, line):
    if line.startswith("# "):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(line[2:].strip())
        set_run_font(run, 20, True)
        return

    if line.startswith("## "):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(line[3:].strip())
        set_run_font(run, 15, True)
        add_horizontal_line(p)
        return

    if line.startswith("- "):
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(line[2:].strip())
        set_run_font(run, 11)
        return

    if line.strip():
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0.74)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(4)
        add_inline_markdown(p, line.strip(), 11.5)
    else:
        doc.add_paragraph()


def add_inline_markdown(paragraph, text, size):
    parts = text.split("**")
    for index, part in enumerate(parts):
        if not part:
            continue
        run = paragraph.add_run(part.replace("`", ""))
        set_run_font(run, size, bold=(index % 2 == 1))


def main():
    text = SRC.read_text(encoding="utf-8")
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    styles = doc.styles
    styles["Normal"].font.name = "Microsoft YaHei"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    styles["Normal"].font.size = Pt(11.5)

    for line in text.splitlines():
        add_markdown_paragraph(doc, line)

    doc.core_properties.title = "EduInsight 学情诊断工作台课堂展示汇报稿"
    doc.core_properties.subject = "程序设计实践课程项目展示"
    doc.core_properties.author = "EduInsight Project"
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
