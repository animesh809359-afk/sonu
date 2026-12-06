# Adds 4 slides to the ASD 2025-26 leaf-analysis deck:
#   after slide 10 (Step L4): the 48 vegetation indices + 3 red-edge parameters considered (2 slides)
#   after slide 28 (L5.4 results): feature selection of the indices (funnel by family) and the redundancy groups
# Usage: python add_vi_selection_slides.py <input.pptx> <asd_data.json> <output.pptx>
import sys, json, copy
from pptx import Presentation
from pptx.util import Emu, Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

SRC, DATA, OUT = sys.argv[1:4]
NAVY, INK, BLUE, GREEN, GREY = "1F3864", "1A1A1A", "2F5D8A", "2E7D32", "595959"
BAND, LINE, PALE = "D9E2F3", "BFBFBF", "EAF1F8"
FONT = "Calibri"

prs = Presentation(SRC)
data = json.load(open(DATA, encoding="utf-8"))
slides = list(prs.slides)
layout = slides[9].slide_layout                      # same layout as slide 10
sldnum_xml = next(sp for sp in slides[9].shapes if sp.is_placeholder and sp.placeholder_format.type == 13)._element


def rgb(h):
    return RGBColor.from_string(h)


def run(p, text, size, color=INK, bold=False, italic=False):
    r = p.add_run()
    r.text = text
    f = r.font
    f.size, f.bold, f.italic, f.name = Pt(size), bold, italic, FONT
    f.color.rgb = rgb(color)
    return r


def textbox(slide, x, y, w, h, parts, size=12, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT, name=None):
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    first = True
    for para in parts:                      # para = list of (text, opts)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        for text, o in para:
            run(p, text, o.get("size", size), o.get("color", INK), o.get("bold", False), o.get("italic", False))
    return tb


def new_slide(title, number, notes):
    s = prs.slides.add_slide(layout)
    for ph in s.placeholders:
        if ph.placeholder_format.idx == 103:
            ph.text_frame.text = ""
            p = ph.text_frame.paragraphs[0]
            r = run(p, title, 24, NAVY, bold=True)
            r.font.name = "Cambria"
    num = copy.deepcopy(sldnum_xml)
    for t in num.iter(qn("a:t")):
        t.text = str(number)
    s.shapes._spTree.append(num)
    ns = s.notes_slide
    if ns.notes_placeholder is None:            # this deck's notes master has no body: copy one from slide 10
        body = next(sp for sp in slides[9].notes_slide.shapes if sp.is_placeholder and sp.placeholder_format.type == 2)
        ns.shapes._spTree.append(copy.deepcopy(body._element))
    ns.notes_text_frame.text = notes
    return s


def border(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = etree.SubElement(tcPr, qn(tag), w="6350", cap="flat", cmpd="sng", algn="ctr")
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr"), val=LINE)
        etree.SubElement(ln, qn("a:prstDash"), val="solid")
    # schema order: borders before the fill
    fill = tcPr.find(qn("a:solidFill"))
    if fill is not None:
        tcPr.remove(fill)
        tcPr.append(fill)


def set_cell(cell, text, size=10, color=INK, bold=False, italic=False, fill="FFFFFF", align=PP_ALIGN.LEFT):
    cell.text = ""
    tf = cell.text_frame
    tf.word_wrap = True
    parts = text if isinstance(text, list) else [(text, {})]
    p = tf.paragraphs[0]
    p.alignment = align
    for t, o in parts:
        run(p, t, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("italic", italic))
    cell.margin_left = cell.margin_right = Emu(54864)
    cell.margin_top = cell.margin_bottom = Emu(27432)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.fill.solid()
    cell.fill.fore_color.rgb = rgb(fill)
    border(cell)


def table(slide, x, y, widths, rows, row_h, name):
    """rows: list of dicts {cells:[...], kind:'head'|'band'|'body', bold_cols:set}"""
    gf = slide.shapes.add_table(len(rows), len(widths), Emu(x), Emu(y), Emu(sum(widths)), Emu(row_h * len(rows)))
    gf.name = name
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for a in ("firstRow", "bandRow"):
        tblPr.set(a, "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        tblPr.remove(sid)
    for i, w in enumerate(widths):
        tbl.columns[i].width = Emu(w)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Emu(row_h)
        kind = row.get("kind", "body")
        if kind == "band":
            c = tbl.cell(r, 0)
            c.merge(tbl.cell(r, len(widths) - 1))
            set_cell(c, row["cells"][0], 10, NAVY, bold=True, fill=BAND)
            continue
        for j, v in enumerate(row["cells"]):
            if kind == "head":
                set_cell(tbl.cell(r, j), v, 10.5, "FFFFFF", bold=True, fill=NAVY, align=PP_ALIGN.CENTER)
            else:
                al = row.get("align", {}).get(j, PP_ALIGN.LEFT)
                set_cell(tbl.cell(r, j), v, row.get("size", {}).get(j, 10), INK,
                         bold=j in row.get("bold_cols", set()), fill=row.get("fill", "FFFFFF"), align=al)
    return gf


def box(slide, x, y, w, h, fill, line, name, kind="conclusion", label="Conclusion: ", text=""):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    sh.name = name
    sh.adjustments[0] = 0.09
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(line); sh.line.width = Emu(9525)
    sh.shadow.inherit = False
    sh.text_frame.text = ""
    textbox(slide, x + 137160, y, w - 274320, h,
            [[(label, {"bold": True, "color": line, "size": 13.5}), (text, {"size": 13.5})]],
            anchor=MSO_ANCHOR.MIDDLE, name=name + " text")
    return sh


IN = 914400
X0, W_ALL = 365760, 11430000
# ------------------------------------------------------------------ index data
groups = {}
for g, name, formula, ref, r in data["indices"]:
    groups.setdefault(g, []).append((name, formula, ref.replace(" et al.", " et al.,").replace(",,", ","), float(r)))
best = {g: max(v, key=lambda t: abs(t[3]))[0] for g, v in groups.items()}
COLW = [int(0.95 * IN), int(2.95 * IN), int(1.75 * IN), int(0.55 * IN)]   # 6.2 in
HEAD = {"cells": ["Index", "Formula", "Reference", "r"], "kind": "head"}


def group_rows(gname, label=None):
    out = [{"cells": [label or f"{gname} ({len(groups[gname])})"], "kind": "band"}]
    for name, formula, ref, r in groups[gname]:
        b = {0, 3} if name == best[gname] else set()
        out.append({"cells": [name, formula, ref.replace(" et al.,", " et al."), f"{r:+.2f}"], "bold_cols": b,
                    "size": {1: 9, 2: 9}, "align": {3: PP_ALIGN.CENTER}})
    return out


CAPTION = ("r = Pearson r with the leaf grade (0–9) on all 2255 leaves; bold = strongest index of each group. "
           "All indices from the smoothed 1-nm reflectance; REP, Dr and SDr from the first derivative (680–760 nm).")

# ------------------------------------------------------------------ slide A: indices 1 of 2
A = new_slide("L4 – The vegetation indices considered (1 of 2)", 11,
              "All 48 published indices were computed for every leaf from the smoothed 1-nm spectrum. "
              "This slide: greenness/canopy structure (17), pigment ratios (12), photosynthesis and stress (4). "
              "r is the Pearson correlation with the leaf grade on all leaves (sheet L4, Table L4.1).")
YT, RH = 1005840, 246888
table(A, X0, YT, COLW, [HEAD] + group_rows("Greenness and canopy structure"), RH, "Indices greenness")
table(A, X0 + int(6.3 * IN) - 0, YT, [int(0.95 * IN), int(2.85 * IN), int(1.75 * IN), int(0.55 * IN)],
      [HEAD] + group_rows("Pigment ratios") + group_rows("Photosynthesis and stress"), RH, "Indices pigment stress")
textbox(A, X0, int(6.42 * IN), W_ALL, int(0.3 * IN), [[(CAPTION, {"italic": True, "color": GREY, "size": 10})]], name="caption")

# ------------------------------------------------------------------ slide B: indices 2 of 2 + rest of the pool
B = new_slide("L4 – The vegetation indices considered (2 of 2) and the selection pool", 12,
              "Water (3), SWIR disease–water (3) and SWIR disease indices (9), the three red-edge parameters, "
              "and the 24 other features that join the indices in the L5.4 selection: 21 continuum-removal "
              "parameters (L4.1) and NDSI_best, RSI_best and WRI (L5.3). Pool = 75 features.")
table(B, X0, YT, COLW,
      [HEAD] + group_rows("Water") + group_rows("SWIR disease–water") + group_rows("SWIR disease indices"),
      RH, "Indices water SWIR")
RX = X0 + int(6.3 * IN)
RW = [int(0.95 * IN), int(2.85 * IN), int(1.75 * IN), int(0.55 * IN)]
table(B, RX, YT, RW, [HEAD] + group_rows("Red-edge parameters"), RH, "Red-edge parameters")
POOL = [{"cells": ["Feature", "Definition", "Source step", "|r| max"], "kind": "head"},
        {"cells": ["Also in the selection pool (24)"], "kind": "band"},
        {"cells": ["CR (21)", "Max band depth, its wavelength and band area in 7 absorption regions (400–2400 nm)",
                   "L4.1 (Kokaly and Clark 1999)", "0.54"], "size": {1: 9, 2: 9}, "align": {3: PP_ALIGN.CENTER}},
        {"cells": ["NDSI_best", "NDSI(795, 805), R² = 0.355", "L5.3 (Thenkabail et al. 2004)", "0.60"],
         "size": {1: 9, 2: 9}, "align": {3: PP_ALIGN.CENTER}},
        {"cells": ["RSI_best", "RSI(795, 805), R² = 0.355", "L5.3", "0.60"], "size": {1: 9, 2: 9}, "align": {3: PP_ALIGN.CENTER}},
        {"cells": ["WRI", "NDSI(780, 830) + w·R(λ3), best w = 0", "L5.3 (Mahlein et al. 2013)", "0.59"],
         "size": {1: 9, 2: 9}, "align": {3: PP_ALIGN.CENTER}, "bold_cols": {0}}]
table(B, RX, YT + RH * 5 + int(0.2 * IN), RW, POOL, RH, "Other pool features")
# pool total callout
cy = YT + RH * 11 + int(0.55 * IN)
tile = B.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(RX), Emu(cy), Emu(sum(RW)), Emu(int(1.05 * IN)))
tile.name = "pool total"; tile.adjustments[0] = 0.08
tile.fill.solid(); tile.fill.fore_color.rgb = rgb(PALE); tile.line.color.rgb = rgb(NAVY); tile.line.width = Emu(9525)
tile.shadow.inherit = False
textbox(B, RX + 137160, cy, int(1.3 * IN), int(1.05 * IN), [[("75", {"bold": True, "color": NAVY, "size": 40})]],
        anchor=MSO_ANCHOR.MIDDLE, name="pool number")
textbox(B, RX + int(1.55 * IN), cy, sum(RW) - int(1.7 * IN), int(1.05 * IN),
        [[("features enter the feature selection (L5.4)", {"bold": True, "color": NAVY, "size": 13})],
         [("48 published indices + 3 red-edge parameters + 21 CR parameters + NDSI_best, RSI_best, WRI", {"size": 11})]],
        anchor=MSO_ANCHOR.MIDDLE, name="pool text")
textbox(B, X0, int(6.42 * IN), W_ALL, int(0.3 * IN),
        [[("r = Pearson r with the leaf grade on all 2255 leaves; |r| max = strongest member of the family. "
           "CR = continuum-removal parameters.", {"italic": True, "color": GREY, "size": 10})]], name="caption")

# ------------------------------------------------------------------ slide C: the selection funnel by family
C = new_slide("Feature selection of the indices: 75 features → five-feature VI → DSF", 31,
              "Selection on the 1571 training leaves only. Redundancy filter: features ordered by relevance "
              "(single-feature JM healthy vs diseased for Task A, |r| with the grade for Tasks B and C); a feature is "
              "removed when |Pearson r| or |Spearman rho| > 0.9 with a kept, more relevant feature. ReliefF (A, B) / "
              "RReliefF (C), k = 10, min–max scaled on training leaves; top five = VI. VI + 38 optimal wavelengths, "
              "VIF < 10 = DSF (L5.5). Counts from sheets L5.4 and L5.5.")
steps = [("75", "features in the pool", "48 indices, 3 red-edge, 21 CR, NDSI_best, RSI_best, WRI"),
         ("29 / 31 / 31", "kept by the |r| > 0.9 filter", "relevance: JM (A), |r| (B, C); Pearson or Spearman"),
         ("5 / 5 / 5", "ReliefF top five = VI", "ReliefF (A, B), RReliefF (C), k = 10"),
         ("17 / 16 / 16", "DSF after VIF < 10", "VI + 38 optimal wavelengths (L5.5)")]
gap, by, bh = int(0.32 * IN), int(1.05 * IN), int(1.25 * IN)
bw = (W_ALL - 3 * gap) // 4
for i, (big, lab, sub) in enumerate(steps):
    bx = X0 + i * (bw + gap)
    sh = C.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(bx), Emu(by), Emu(bw), Emu(bh))
    sh.name = f"step {i + 1}"; sh.adjustments[0] = 0.08
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(NAVY if i in (0, 3) else PALE)
    sh.line.color.rgb = rgb(NAVY); sh.line.width = Emu(9525); sh.shadow.inherit = False
    col = "FFFFFF" if i in (0, 3) else NAVY
    textbox(C, bx + 91440, by + 45720, bw - 182880, bh - 91440,
            [[(big, {"bold": True, "color": col, "size": 24})], [(lab, {"bold": True, "color": col, "size": 12})],
             [(sub, {"color": "FFFFFF" if i in (0, 3) else GREY, "size": 10})]],
            anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, name=f"step {i + 1} text")
    if i < 3:
        ar = C.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Emu(bx + bw + 45720), Emu(by + bh // 2 - 91440),
                                Emu(gap - 91440), Emu(182880))
        ar.name = f"arrow {i + 1}"; ar.fill.solid(); ar.fill.fore_color.rgb = rgb("D9822B"); ar.line.fill.background()
        ar.shadow.inherit = False
textbox(C, X0, by + bh + 45720, W_ALL, int(0.25 * IN),
        [[("Counts are Task A / Task B / Task C (A: healthy vs diseased, B: six grades, C: grade score).",
           {"italic": True, "color": GREY, "size": 10})]], align=PP_ALIGN.CENTER, name="tasks note")
FW = [int(3.05 * IN)] + [int(1.05 * IN)] * 9
fam = [{"cells": ["Feature family", "Pool", "Filter A", "Filter B, C", "VI A", "VI B", "VI C", "DSF A", "DSF B", "DSF C"],
        "kind": "head"},
       {"cells": ["Published vegetation indices", "48", "13", "16", "1 (HI)", "1 (RVSI)", "2 (ARI, GNDVI)", "0", "0", "0"]},
       {"cells": ["Red-edge parameters (REP, Dr, SDr)", "3", "3", "1", "0", "1 (REP)", "0", "0", "0", "0"]},
       {"cells": ["Continuum-removal parameters", "21", "12", "13", "3", "2", "2", "3", "2", "2"]},
       {"cells": ["Band-search indices (NDSI_best, RSI_best, WRI)", "3", "1", "1", "1 (WRI)", "1 (RSI_best)",
                  "1 (RSI_best)", "0", "0", "0"]},
       {"cells": ["Total", "75", "29", "31", "5", "5", "5", "3 + 14 FD", "2 + 14 FD", "2 + 14 FD"],
        "bold_cols": set(range(10)), "fill": "F2F2F2"}]
for row in fam[1:]:
    row["align"] = {j: PP_ALIGN.CENTER for j in range(1, 10)}
    row.setdefault("size", {j: 9.5 for j in range(4, 10)})
table(C, X0, int(2.75 * IN), FW, fam, int(0.42 * IN), "selection by family")
box(C, X0, int(5.55 * IN), W_ALL, int(0.78 * IN), PALE, NAVY, "conclusion",
    text="Of the 48 published indices, 13 (A) and 16 (B, C) pass the redundancy filter and 1–2 reach the VI "
         "(HI; RVSI; ARI and GNDVI). None is left after VIF < 10: the final DSF holds 14 first-derivative bands "
         "plus 2–3 continuum-removal wavelengths.")

# ------------------------------------------------------------------ slide D: redundancy groups
D = new_slide("L5.4 results: which indices the redundancy filter removed", 32,
              "Greedy filter per task (sheet L5.4, Table L5.4.2). Each row: a kept feature (in order of relevance) "
              "and the features it removed because |Pearson r| or |Spearman rho| > 0.9. Tasks B and C use the same "
              "relevance (|r| with the grade), so their filter result is identical. Bold = in the five-feature VI.")
VI = {"A": {"CR_lam_2100_2400", "CR_lam_1800_2100", "WRI", "HI", "CR_lam_930_1100"},
      "B": {"REP", "RSI_best", "CR_lam_1800_2100", "RVSI", "CR_lam_561_750"},
      "C": {"RSI_best", "ARI", "CR_lam_2100_2400", "GNDVI", "CR_lam_1800_2100"}}


def groups_rows(task, vi):
    rows = [{"cells": ["#", "Kept feature", "Removed as near copies (|r| or |ρ| > 0.9)"], "kind": "head"}]
    alone = []
    for t, rank, feat, rel, removed in data["filter"]:
        if t != task:
            continue
        if removed == "—":
            alone.append(feat)
            continue
        rem = removed.split()
        rows.append({"cells": [str(rank), feat, f"{', '.join(rem)} ({len(rem)})"],
                     "bold_cols": {1} if feat in vi else set(), "size": {2: 9}, "align": {0: PP_ALIGN.CENTER}})
    vi_alone = [f for f in alone if f in vi]
    rows.append({"cells": ["", f"Kept, no near copy ({len(alone)})", ", ".join(alone)], "fill": "F2F2F2",
                 "size": {2: 8.5}, "bold_cols": {1}})
    return rows


GW = [int(0.35 * IN), int(1.45 * IN), int(4.4 * IN)]
textbox(D, X0, int(0.98 * IN), int(6.1 * IN), int(0.28 * IN),
        [[("Task A – relevance = JM, healthy vs diseased", {"bold": True, "color": NAVY, "size": 12})]], name="label A")
table(D, X0, int(1.28 * IN), GW, groups_rows("A", VI["A"]), int(0.245 * IN), "groups task A")
textbox(D, X0 + int(6.3 * IN), int(0.98 * IN), int(6.1 * IN), int(0.28 * IN),
        [[("Tasks B and C – relevance = |r| with the grade (same result)", {"bold": True, "color": NAVY, "size": 12})]],
        name="label BC")
table(D, X0 + int(6.3 * IN), int(1.28 * IN), GW, groups_rows("B", VI["B"] | VI["C"]), int(0.245 * IN), "groups task B C")
box(D, X0, int(6.08 * IN), W_ALL, int(0.55 * IN), PALE, NAVY, "conclusion",
    text="The NDVI/SR/PSSR family collapses into one feature (WI/NDVI in A, PSSRb in B, C) and seven water/SWIR "
         "indices into NWI-2. Bold = kept feature that entered the VI (of B or C on the right).")

# ------------------------------------------------------------------ move the new slides into place
lst = prs.slides._sldIdLst
ids = list(lst)
new = ids[-4:]
for el in new:
    lst.remove(el)
ids = list(lst)
pos10 = ids[9]                               # slide 10
pos28 = ids[27]                              # slide 28
pos10.addnext(new[0]); new[0].addnext(new[1])
pos28.addnext(new[2]); new[2].addnext(new[3])
# refresh the cached slide numbers of every slide
for i, s in enumerate(prs.slides, start=1):
    for sp in s.shapes:
        if sp.is_placeholder and sp.placeholder_format.type == 13:
            for t in sp._element.iter(qn("a:t")):
                t.text = str(i)
prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
