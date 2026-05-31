from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


BASE = Path(__file__).resolve().parent
MD_PATH = BASE / "高武_我能看见死亡故障率_番茄冷启动稿.md"
DOCX_PATH = BASE / "高武_我能看见死亡故障率_番茄冷启动稿.docx"


def set_east_asian_font(run, font_name: str) -> None:
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def style_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = Pt(5)

    for style_name, size, color in [
        ("Heading 1", 18, RGBColor(38, 38, 38)),
        ("Heading 2", 15, RGBColor(55, 71, 79)),
        ("Heading 3", 12.5, RGBColor(84, 84, 84)),
    ]:
        style = doc.styles[style_name]
        style.font.name = "黑体"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)


def add_code_paragraph(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(0.4)
    paragraph.paragraph_format.right_indent = Cm(0.2)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run(text)
    run.font.name = "Courier New"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "等线")
    run.font.size = Pt(9)


def add_markdown_table(doc: Document, rows: list[str]) -> None:
    parsed = []
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if all(set(cell) <= {"-", ":", " "} for cell in cells):
            continue
        parsed.append(cells)
    if not parsed:
        return
    width = max(len(row) for row in parsed)
    table = doc.add_table(rows=len(parsed), cols=width)
    table.style = "Table Grid"
    for r_idx, row in enumerate(parsed):
        for c_idx in range(width):
            cell = table.cell(r_idx, c_idx)
            cell.text = row[c_idx] if c_idx < len(row) else ""
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    set_east_asian_font(run, "宋体")
                    run.font.size = Pt(9)
                    if r_idx == 0:
                        run.bold = True
            if r_idx == 0:
                set_cell_shading(cell, "EDEFF2")
    doc.add_paragraph()


def build() -> None:
    text = MD_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()

    doc = Document()
    style_document(doc)

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(4)
    run = title.add_run("高武：我能看见死亡故障率")
    set_east_asian_font(run, "黑体")
    run.font.size = Pt(22)
    run.bold = True

    subtitle = doc.add_paragraph()
    run = subtitle.add_run("番茄都市高武 + 悬疑规则冷启动稿 v0.1")
    set_east_asian_font(run, "宋体")
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(90, 90, 90)

    in_code = False
    table_buffer: list[str] = []

    def flush_table() -> None:
        nonlocal table_buffer
        if table_buffer:
            add_markdown_table(doc, table_buffer)
            table_buffer = []

    for line in lines[1:]:
        raw = line.rstrip()

        if raw.startswith("```"):
            flush_table()
            in_code = not in_code
            continue

        if in_code:
            if raw:
                add_code_paragraph(doc, raw)
            continue

        if raw.startswith("|") and raw.endswith("|"):
            table_buffer.append(raw)
            continue
        flush_table()

        if not raw:
            continue

        if raw.startswith("# "):
            doc.add_page_break()
            paragraph = doc.add_heading(raw[2:].strip(), level=1)
        elif raw.startswith("## "):
            text_value = raw[3:].strip()
            if text_value.startswith("第一章") or text_value.startswith("第二章") or text_value.startswith("第三章"):
                paragraph = doc.add_paragraph()
                paragraph.add_run().add_break(WD_BREAK.PAGE)
                paragraph = doc.add_heading(text_value, level=1)
            else:
                paragraph = doc.add_heading(text_value, level=2)
        elif raw.startswith("### "):
            paragraph = doc.add_heading(raw[4:].strip(), level=3)
        elif raw.startswith("- "):
            paragraph = doc.add_paragraph(style="List Bullet")
            run = paragraph.add_run(raw[2:].strip())
            set_east_asian_font(run, "宋体")
        elif raw[:3].replace(".", "").isdigit() and ". " in raw[:5]:
            paragraph = doc.add_paragraph(style="List Number")
            run = paragraph.add_run(raw.split(". ", 1)[1].strip())
            set_east_asian_font(run, "宋体")
        else:
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.first_line_indent = Cm(0.7)
            run = paragraph.add_run(raw)
            set_east_asian_font(run, "宋体")

    flush_table()
    doc.save(DOCX_PATH)
    print(DOCX_PATH)


if __name__ == "__main__":
    build()
