"""
build_docx.py
Convert manuscript_revised.md into a publication-ready Word document:
  c:\\Users\\swast\\Desktop\\cancer\\manuscript_revised.docx

Handles:
  - Title, headings (H1-H3), paragraphs with bold / italic / inline code / inline math
  - Display equation blocks ($$ ... $$) with clean Unicode math rendering
  - Markdown tables with styled headers, alternating rows, borders, and repeating headers
  - Embedded 300 DPI PNG figures scaled cleanly to page width
  - Numbered lists, bullet lists, horizontal rules, and page-numbered footers
"""

import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls


NAVY = RGBColor(0x1B, 0x36, 0x5D)
SLATE = RGBColor(0x2C, 0x3E, 0x50)
DARK_TEXT = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x56, 0x65, 0x73)
CODE_COLOR = RGBColor(0x1F, 0x4E, 0x79)


# ---------------------------------------------------------------------------
# LaTeX -> readable Unicode math converter
# ---------------------------------------------------------------------------

LATEX_SYMBOLS = [
    (r"\\text\{([^}]*)\}", r"\1"),
    (r"\\mathrm\{([^}]*)\}", r"\1"),
    (r"\\mathcal\{T\}", "𝒯"),
    (r"\\mathbb\{I\}", "𝕀"),
    (r"\\equiv", "≡"),
    (r"\\approx", "≈"),
    (r"\\lesssim", "≲"),
    (r"\\sim", "~"),
    (r"\\implies", "⇒"),
    (r"\\Rightarrow", "⇒"),
    (r"\\wedge", "∧"),
    (r"\\vee", "∨"),
    (r"\\neg", "¬"),
    (r"\\to", "→"),
    (r"\\in", "∈"),
    (r"\\le(?![a-zA-Z])", "≤"),
    (r"\\leq(?![a-zA-Z])", "≤"),
    (r"\\ge(?![a-zA-Z])", "≥"),
    (r"\\geq(?![a-zA-Z])", "≥"),
    (r"\\pm", "±"),
    (r"\\times", "×"),
    (r"\\cdot", "·"),
    (r"\\gg", "≫"),
    (r"\\ll", "≪"),
    (r"\\mathbf\{([^}]*)\}", r"\1"),
    (r"\^\\circ", "°"),
    (r"\\circ", "°"),
    (r"\\%", "%"),
    (r"\\ln", "ln"),
    (r"\\log", "log"),
    (r"\\min", "min"),
    (r"\\max", "max"),
    (r"\\epsilon", "ε"),
    (r"\\varepsilon", "ε"),
    (r"\\Delta", "Δ"),
    (r"\\mu", "μ"),
    (r"\\delta", "δ"),
    (r"\\gamma", "γ"),
    (r"\\lambda", "λ"),
    (r"\\tau", "τ"),
    (r"\\beta", "β"),
    (r"\\sigma", "σ"),
    (r"\\rho", "ρ"),
    (r"\\Theta", "Θ"),
    (r"\\phi", "φ"),
    (r"\\bar\{M\}", "M\u0304"),
    (r"\\bar\{Z\}", "Z\u0304"),
    (r"\\bar\{S\}", "S\u0304"),
    (r"\\bar\{X\}", "X\u0304"),
    (r"\\bar\{([^}]+)\}", r"\1" + "\u0304"),
    (r"\\quad", "    "),
    (r"\\qquad", "      "),
    (r"\\,", " "),
    (r"\\;", " "),
    (r"\\!", ""),
    (r"\\dots", "…"),
    (r"\\big\[", "["),
    (r"\\big\]", "]"),
    (r"\\big\(", "("),
    (r"\\big\)", ")"),
    (r"\\Big\(", "("),
    (r"\\Big\)", ")"),
    (r"\\left", ""),
    (r"\\right", ""),
    (r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1)/(\2)"),
    (r"\\\{", "{"),
    (r"\\\}", "}"),
]

SUB_MAP = str.maketrans("0123456789+-=()aeijklmnoprstuvx,", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ,")
SUP_MAP = str.maketrans("0123456789+-=()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾")


def replace_nested_frac(s: str) -> str:
    """Replace \\frac{num}{den} with (num)/(den), supporting nested braces."""
    while r"\frac{" in s:
        idx = s.find(r"\frac{")
        # Parse numerator balanced braces
        i = idx + 6
        depth = 1
        while i < len(s) and depth > 0:
            if s[i] == "{":
                depth += 1
            elif s[i] == "}":
                depth -= 1
            i += 1
        num = s[idx + 6 : i - 1]
        # Skip whitespace before denominator
        j = i
        while j < len(s) and s[j] == " ":
            j += 1
        if j >= len(s) or s[j] != "{":
            break
        k = j + 1
        depth = 1
        while k < len(s) and depth > 0:
            if s[k] == "{":
                depth += 1
            elif s[k] == "}":
                depth -= 1
            k += 1
        den = s[j + 1 : k - 1]
        s = s[:idx] + f"({num})/({den})" + s[k:]
    return s


def latex_to_unicode(expr: str) -> str:
    """Convert inline or display LaTeX math into clean, readable Unicode text."""
    s = expr.strip()
    s = replace_nested_frac(s)
    # Iteratively apply symbol substitutions (for nested \text etc.)
    for _ in range(3):
        for pat, rep in LATEX_SYMBOLS:
            s = re.sub(pat, rep, s)
    s = replace_nested_frac(s)

    # Convert _{...} and _x to Unicode subscripts when simple, else keep compact
    def rep_sub(m):
        inner = m.group(1)
        if all(ch in "0123456789+-=()aeijklmnoprstuvx," for ch in inner):
            return inner.translate(SUB_MAP)
        return "_" + inner

    def rep_sup(m):
        inner = m.group(1)
        if all(ch in "0123456789+-=()" for ch in inner):
            return inner.translate(SUP_MAP)
        return "^" + inner

    s = re.sub(r"_\{([^}]*)\}", rep_sub, s)
    s = re.sub(r"\^\{([^}]*)\}", rep_sup, s)
    s = re.sub(r"_([0-9a-zA-Z])(?![a-zA-Z0-9])", lambda m: m.group(1).translate(SUB_MAP) if m.group(1) in "0123456789aeijklmnoprstuvx" else "_" + m.group(1), s)
    s = re.sub(r"\^([0-9+\-]+)", lambda m: m.group(1).translate(SUP_MAP), s)
    s = s.replace("^°", "°").replace("^\\circ", "°").replace("\\%", "%")
    s = s.replace("^*", "∗")
    # Clean leftover braces like {,} in 24{,}000
    s = s.replace("{,}", ",").replace("{", "").replace("}", "")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


# ---------------------------------------------------------------------------
# XML helpers
# ---------------------------------------------------------------------------

def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=70, bottom=70, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, border_color="BDC3C7"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("Safety-Interlocked Bacterial Therapy Specification  |  Page ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = MUTED

    fld = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>'
    )
    p._p.append(fld)


def add_bottom_border(paragraph, color="1B365D", sz="8"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)


def set_paragraph_shading(paragraph, fill_hex="F4F6F9", border_left="1B365D"):
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    pPr.append(shd)
    if border_left:
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'  <w:left w:val="single" w:sz="16" w:space="8" w:color="{border_left}"/>'
            f'  <w:top w:val="single" w:sz="2" w:space="4" w:color="E5E8EC"/>'
            f'  <w:bottom w:val="single" w:sz="2" w:space="4" w:color="E5E8EC"/>'
            f'</w:pBdr>'
        )
        pPr.append(pBdr)


# ---------------------------------------------------------------------------
# Inline Markdown renderer
# ---------------------------------------------------------------------------

INLINE_TOKEN_RE = re.compile(
    r"(\*\*.*?\*\*|`[^`]+`|\$[^$]+\$|\*[^*\n]+\*)"
)


def append_inline(paragraph, text: str, base_size=10.5, base_color=DARK_TEXT,
                  base_bold=False, base_italic=False, font_name="Calibri"):
    """Parse inline **bold**, *italic*, `code`, and $math$ tokens into Word runs."""
    # Pre-clean backslash escapes for plain punctuation
    parts = INLINE_TOKEN_RE.split(text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            inner = part[2:-2]
            append_inline(paragraph, inner, base_size=base_size, base_color=base_color,
                          base_bold=True, base_italic=base_italic, font_name=font_name)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            inner = part[1:-1]
            append_inline(paragraph, inner, base_size=base_size, base_color=base_color,
                          base_bold=base_bold, base_italic=True, font_name=font_name)
        elif part.startswith("`") and part.endswith("`") and len(part) >= 2:
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(max(base_size - 1.0, 7.5))
            run.font.color.rgb = CODE_COLOR
            run.bold = base_bold
            run.italic = base_italic
        elif part.startswith("$") and part.endswith("$") and len(part) >= 2:
            math_txt = latex_to_unicode(part[1:-1])
            run = paragraph.add_run(math_txt)
            run.font.name = "Cambria Math"
            run.font.size = Pt(base_size)
            run.font.color.rgb = base_color
            run.bold = base_bold
            run.italic = False
        else:
            run = paragraph.add_run(part)
            run.font.name = font_name
            run.font.size = Pt(base_size)
            run.font.color.rgb = base_color
            run.bold = base_bold
            run.italic = base_italic


# ---------------------------------------------------------------------------
# Table builder
# ---------------------------------------------------------------------------

def is_table_separator(line: str) -> bool:
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return False
    cells = [c.strip() for c in stripped.strip("|").split("|")]
    return all(re.match(r"^:?-{2,}:?$", c) for c in cells)


def parse_table_row(line: str):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def add_markdown_table(doc, table_lines):
    header = parse_table_row(table_lines[0])
    align_line = parse_table_row(table_lines[1])
    aligns = []
    for a in align_line:
        if a.startswith(":") and a.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
        elif a.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
        else:
            aligns.append(WD_ALIGN_PARAGRAPH.LEFT)

    data_rows = [parse_table_row(ln) for ln in table_lines[2:]]
    ncols = len(header)
    table = doc.add_table(rows=1 + len(data_rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    set_table_borders(table)

    # Header row
    hdr_row = table.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    font_sz = 8.2 if ncols >= 6 else 8.8
    for j, text in enumerate(header):
        cell = hdr_row.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1B365D")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = aligns[j] if j < len(aligns) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        append_inline(p, text, base_size=font_sz, base_color=RGBColor(0xFF, 0xFF, 0xFF), base_bold=True)

    # Data rows
    for i, rdata in enumerate(data_rows):
        row = table.rows[i + 1]
        set_row_cant_split(row)
        bg = "F4F6F9" if (i % 2 == 1) else "FFFFFF"
        for j in range(ncols):
            text = rdata[j] if j < len(rdata) else ""
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = aligns[j] if j < len(aligns) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            append_inline(p, text, base_size=font_sz - 0.3, base_color=DARK_TEXT)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(6)


# ---------------------------------------------------------------------------
# Main Markdown -> DOCX conversion
# ---------------------------------------------------------------------------

def convert_md_to_docx(md_path: str, docx_path: str):
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()

    # Page setup
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.80)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.80)
    section.right_margin = Inches(0.80)
    add_page_number_footer(section)

    # Normal style defaults
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.0)
    normal.font.color.rgb = DARK_TEXT

    base_dir = os.path.dirname(os.path.abspath(md_path))
    i = 0
    n = len(lines)
    in_references = False

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Skip blank lines and markdown horizontal rules
        if not stripped or stripped == "---":
            i += 1
            continue

        # Fenced code block (``` ... ```) — emit one paragraph per line to guarantee real line breaks across Word/PDF extractors
        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            n_clines = len(code_lines)
            for idx_c, cline in enumerate(code_lines):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(4 if idx_c == 0 else 0)
                p.paragraph_format.space_after = Pt(6 if idx_c == n_clines - 1 else 0)
                p.paragraph_format.left_indent = Inches(0.20)
                p.paragraph_format.right_indent = Inches(0.20)
                p.paragraph_format.line_spacing = 1.08
                p.paragraph_format.keep_with_next = (idx_c < n_clines - 1)
                set_paragraph_shading(p, fill_hex="F4F6F9", border_left="2C3E50")
                run = p.add_run(cline if cline else " ")
                run.font.name = "Consolas"
                run.font.size = Pt(7.8)
                run.font.color.rgb = RGBColor(0x1A, 0x25, 0x2F)
            continue

        # Display equation block ($$ ... $$)
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                eq_raw = stripped[2:-2].strip()
                i += 1
            else:
                eq_parts = [stripped[2:]]
                i += 1
                while i < n and "$$" not in lines[i]:
                    eq_parts.append(lines[i].strip())
                    i += 1
                if i < n:
                    eq_parts.append(lines[i].replace("$$", "").strip())
                    i += 1
                eq_raw = " ".join(p for p in eq_parts if p)
            eq_txt = latex_to_unicode(eq_raw)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(5)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.right_indent = Inches(0.35)
            set_paragraph_shading(p, fill_hex="F6F8FA", border_left="1B365D")
            run = p.add_run(eq_txt)
            run.font.name = "Cambria Math"
            run.font.size = Pt(9.8)
            run.font.color.rgb = RGBColor(0x16, 0x2B, 0x45)
            continue

        # Headings
        if stripped.startswith("# "):
            title_txt = stripped[2:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.line_spacing = 1.15
            add_bottom_border(p, color="1B365D", sz="12")
            r = p.add_run(title_txt)
            r.font.name = "Calibri"
            r.font.size = Pt(17.5)
            r.font.bold = True
            r.font.color.rgb = NAVY
            i += 1
            continue

        if stripped.startswith("## "):
            h_txt = stripped[3:].strip()
            in_references = (h_txt.lower() == "references")
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(13)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            add_bottom_border(p, color="D0D7DE", sz="6")
            r = p.add_run(h_txt)
            r.font.name = "Calibri"
            r.font.size = Pt(13.0)
            r.font.bold = True
            r.font.color.rgb = NAVY
            i += 1
            continue

        if stripped.startswith("### "):
            h_txt = stripped[4:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            append_inline(p, h_txt, base_size=11.0, base_color=SLATE, base_bold=True)
            i += 1
            continue

        # Markdown table block
        if stripped.startswith("|") and (i + 1 < n) and is_table_separator(lines[i + 1]):
            table_lines = [line]
            i += 1
            while i < n and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            add_markdown_table(doc, table_lines)
            continue

        # Image embed: ![alt](path)
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if img_match:
            img_file = img_match.group(2).strip()
            img_full = os.path.join(base_dir, img_file)
            if os.path.exists(img_full):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.keep_with_next = True
                run = p.add_run()
                run.add_picture(img_full, width=Inches(6.65))
            else:
                p = doc.add_paragraph(f"[Missing image: {img_file}]")
            i += 1
            continue

        # Numbered list item (e.g., "1. ...")
        num_match = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if num_match:
            num, content = num_match.group(1), num_match.group(2)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.28)
            p.paragraph_format.first_line_indent = Inches(-0.22)
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(2.5 if not in_references else 3.0)
            p.paragraph_format.line_spacing = 1.12
            if in_references:
                rnum = p.add_run(f"{num}. ")
                rnum.font.name = "Calibri"
                rnum.font.size = Pt(8.6)
                rnum.font.color.rgb = MUTED
                append_inline(p, content, base_size=8.6, base_color=DARK_TEXT)
            else:
                rnum = p.add_run(f"{num}. ")
                rnum.font.name = "Calibri"
                rnum.font.size = Pt(10.0)
                rnum.font.bold = True
                rnum.font.color.rgb = NAVY
                append_inline(p, content, base_size=10.0, base_color=DARK_TEXT)
            i += 1
            continue

        # Bullet list item ("- ...")
        if stripped.startswith("- "):
            content = stripped[2:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.28)
            p.paragraph_format.first_line_indent = Inches(-0.16)
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(2.5)
            p.paragraph_format.line_spacing = 1.12
            rb = p.add_run("•  ")
            rb.font.name = "Calibri"
            rb.font.size = Pt(10.0)
            rb.font.bold = True
            rb.font.color.rgb = NAVY
            append_inline(p, content, base_size=10.0, base_color=DARK_TEXT)
            i += 1
            continue

        # Table or Figure captions
        if re.match(r"^\*\*(Table|Figure)\s+\d+[a-z]?\.", stripped):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4 if stripped.startswith("**Figure") else 8)
            p.paragraph_format.space_after = Pt(6 if stripped.startswith("**Figure") else 3)
            p.paragraph_format.line_spacing = 1.10
            if stripped.startswith("**Table"):
                p.paragraph_format.keep_with_next = True
            append_inline(p, stripped, base_size=9.0, base_color=SLATE)
            i += 1
            continue

        # Standard paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5.5)
        p.paragraph_format.line_spacing = 1.15
        append_inline(p, stripped, base_size=10.0, base_color=DARK_TEXT)
        i += 1

    doc.save(docx_path)
    print(f"Saved Word document: {docx_path}")


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    convert_md_to_docx(
        os.path.join(here, "manuscript_revised.md"),
        os.path.join(here, "manuscript_revised_v3.docx"),
    )
