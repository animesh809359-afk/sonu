"""Build the 2026-27 advisory-committee deck from the uploaded 48-slide version.

python build_deck.py <in.pptx> <out.pptx>

1. Text fixes (net house, latent infected, detection, counts, dates ...).
2. Bottom "References:" lines removed; each citation is put against its own step or box as
   "(Author et al., year)" in small blue italics.
3. Speaker notes for every slide: methodology of the slide, the studies followed (what each
   study did and why it is followed; a study is described in full only the first time),
   and the full references with DOI links. Slides 39, 40 and 42-46 keep their notes and get a
   rebuilt reference list with DOIs. The user's own notes on slides 27 and 28 are kept on top.
"""
import copy
import json
import os
import re
import sys

from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import notes_text as NT  # noqa: E402

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"


def q(tag, ns=A):
    return "{%s}%s" % (ns, tag)


REFS = json.load(open(os.path.join(HERE, "references_verified.json"), encoding="utf8"))
METH = json.load(open(os.path.join(HERE, "meth_steps.json"), encoding="utf8"))
STEPS, ORDER = METH["steps"], METH["order"]
CITE_COLOUR = "2F5D8A"
NBSP = "\u00a0"
MARK, MARK2 = "\ue000", "\ue001"  # private-use characters used as split markers

# ----------------------------------------------------------------------------- names
SPECIAL_SHORT = {"Zhang 2019a": ("Zhang L. et al.", "2019"), "Zhang 2024": ("Zhang X. et al.", "2024")}


def surnames(key):
    full = REFS[key]["full"]
    authors = full[: full.index(" (")]
    toks = [t.strip() for t in authors.split(", ")]
    return [t for t in toks if t and not re.fullmatch(r"(?:[A-Z][a-z]?\.-?\s?)+", t)]


def short(key):
    """('Ma et al.', '2026')"""
    if key in SPECIAL_SHORT:
        return SPECIAL_SHORT[key]
    year = re.search(r"\((\d{4})[a-z]?\)", REFS[key]["full"]).group(1)
    s = surnames(key)
    if len(s) == 1:
        name = s[0]
    elif len(s) == 2:
        name = f"{s[0]} and {s[1]}"
    else:
        name = f"{s[0]} et al."
    return name, year


def paren(keys):
    return "(" + "; ".join(f"{n}, {y}" for n, y in map(short, keys)) + ")"


def narrative(key):
    n, y = short(key)
    return f"{n} ({y})"


# ----------------------------------------------------------------------------- shapes
def iter_shapes(shapes):
    for s in shapes:
        if s.shape_type == 6:
            yield from iter_shapes(s.shapes)
        else:
            yield s


def shape(slide, sid):
    for s in iter_shapes(slide.shapes):
        if s.shape_id == sid:
            return s
    raise KeyError(f"shape id {sid} not found")


def paragraphs(sh):
    if sh.has_text_frame:
        yield from sh.text_frame.paragraphs
    elif getattr(sh, "has_table", False) and sh.has_table:
        for row in sh.table.rows:
            for c in row.cells:
                yield from c.text_frame.paragraphs


def ptext(p):
    return "".join(r.text for r in p.runs)


def replace_para(p, old, new):
    runs = list(p.runs)
    txt = "".join(r.text for r in runs)
    i = txt.find(old)
    if i < 0:
        return False
    j, pos, first = i + len(old), 0, True
    for r in runs:
        a, b = pos, pos + len(r.text)
        pos = b
        if b <= i or a >= j:
            continue
        s, e = max(i, a) - a, min(j, b) - a
        if first:
            r.text = r.text[:s] + new + r.text[e:]
            first = False
        else:
            r.text = r.text[:s] + r.text[e:]
    return True


def rep(slide, sid, old, new):
    sh = shape(slide, sid)
    for p in paragraphs(sh):
        if replace_para(p, old, new):
            return
    raise ValueError(f"'{old}' not found in shape {sid}")


def set_cell(cell, text, like):
    """Write text into a (possibly empty) cell with the run format of cell `like`."""
    src = like.text_frame.paragraphs[0]
    p = cell.text_frame.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    new_r = copy.deepcopy(src.runs[0]._r)
    new_r.find(q("t")).text = text
    ppr_src = src._p.find(q("pPr"))
    if ppr_src is not None and p._p.find(q("pPr")) is None:
        p._p.insert(0, copy.deepcopy(ppr_src))
    end = p._p.find(q("endParaRPr"))
    if end is not None:
        end.addprevious(new_r)
    else:
        p._p.append(new_r)


def italicise(slide, sid, phrase):
    sh = shape(slide, sid)
    for p in paragraphs(sh):
        for r in list(p.runs):
            if phrase in r.text:
                before, after = r.text.split(phrase, 1)
                r.text = before
                mid = copy.deepcopy(r._r)
                mid.find(q("t")).text = phrase
                mid.find(q("rPr")).set("i", "1")
                tail = copy.deepcopy(r._r)
                tail.find(q("t")).text = after
                r._r.addnext(mid)
                mid.addnext(tail)
                return
    raise ValueError(phrase)


def cite_run(text, size=1100):
    r = etree.SubElement(etree.Element(q("dummy")), q("r"))
    rpr = etree.SubElement(r, q("rPr"), lang="en-GB", sz=str(size), i="1", b="0", dirty="0")
    fill = etree.SubElement(rpr, q("solidFill"))
    etree.SubElement(fill, q("srgbClr"), val=CITE_COLOUR)
    etree.SubElement(rpr, q("latin"), typeface="Times New Roman")
    etree.SubElement(rpr, q("cs"), typeface="Times New Roman")
    etree.SubElement(r, q("t")).text = text
    return r


def target_paras(slide, target):
    if isinstance(target, tuple):  # ('cell', shape id, row, col)
        _, sid, ri, ci = target
        return list(shape(slide, sid).table.cell(ri, ci).text_frame.paragraphs)
    return [p for p in shape(slide, target).text_frame.paragraphs]


def add_cite(slide, target, keys, mode="para", anchor=None, size=1100):
    paras = target_paras(slide, target)
    text = paren(keys)
    if mode == "para":
        last = paras[-1]._p
        newp = etree.Element(q("p"))
        ppr = last.find(q("pPr"))
        ppr = copy.deepcopy(ppr) if ppr is not None else etree.Element(q("pPr"))
        for child in list(ppr):
            if child.tag in (q("spcBef"), q("spcAft"), q("buChar"), q("buAutoNum")):
                ppr.remove(child)
        sb = etree.Element(q("spcBef"))
        etree.SubElement(sb, q("spcPts"), val="200")
        # spcBef must come after lnSpc and before spcAft/bu*
        ln = ppr.find(q("lnSpc"))
        if ln is not None:
            ln.addnext(sb)
        else:
            ppr.insert(0, sb)
        newp.append(ppr)
        newp.append(cite_run(text, size))
        last.addnext(newp)
        return
    if anchor is None:
        p = [x for x in paras if ptext(x).strip()][-1]
    else:
        hits = [x for x in paras if anchor in ptext(x)]
        if not hits:
            raise ValueError(f"anchor '{anchor}' not found")
        p = hits[0]
    if mode == "end":
        run = cite_run(" " + text, size)
        end = p._p.find(q("endParaRPr"))
        if end is not None:
            end.addprevious(run)
        else:
            p._p.append(run)
    elif mode == "after":
        if not replace_para(p, anchor, anchor + MARK):
            raise ValueError(anchor)
        for r in p.runs:
            if MARK in r.text:
                before, after = r.text.split(MARK)
                r.text = before
                run = cite_run(" " + text, size)
                r._r.addnext(run)
                tail = copy.deepcopy(r._r)
                tail.find(q("t")).text = after
                run.addnext(tail)
                break
    else:
        raise ValueError(mode)


def restyle(slide, sid, phrase):
    """Give an inline citation already on the slide the citation style (blue italics)."""
    variants = [phrase, phrase.replace(" et al.", f" et{NBSP}al."), phrase.replace(" et al.", f"{NBSP}et{NBSP}al.")]
    for p in paragraphs(shape(slide, sid)):
        for ph in variants:
            if ph in ptext(p):
                replace_para(p, ph, MARK + ph + MARK2)
                for r in p.runs:
                    if MARK in r.text:
                        before, rest = r.text.split(MARK)
                        mid, after = rest.split(MARK2)
                        sz = r._r.find(q("rPr")).get("sz", "1400")
                        r.text = before
                        run = cite_run(mid, min(int(sz), 1100))
                        r._r.addnext(run)
                        tail = copy.deepcopy(r._r)
                        tail.find(q("t")).text = after
                        run.addnext(tail)
                        return
    raise ValueError(f"{phrase} not in shape {sid}")


def layout(slide, op, a, b=None, d=None):
    """grow: shapes with top in [a, b) and height >= 0.45 in get d inches taller, smaller shapes
    (arrows) in that band move d/2; move: shapes with top in [a, b) move down d inches;
    h: shape a gets b inches taller."""
    if op == "h":
        s = shape(slide, a)
        s.height = s.height + Inches(b)
        return
    for s in slide.shapes:
        if s.top is None or not (Inches(a) - 1000 <= s.top < Inches(b)):
            continue
        if op == "move":
            s.top = s.top + Inches(d)
        elif s.height >= Inches(0.45):
            s.height = s.height + Inches(d)
        else:
            s.top = s.top + Inches(d / 2)


def remove_shape(slide, sid):
    el = shape(slide, sid)._element
    el.getparent().remove(el)


def next_id(slide):
    return max(s.shape_id for s in iter_shapes(slide.shapes)) + 1


def add_caption(slide, keys, x, y, w, h, align="r"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]._p
    ppr = etree.SubElement(p, q("pPr"), algn=align)
    p.append(cite_run(paren(keys)))
    return tb


# ----------------------------------------------------------------------------- slide edits
FIXES = {
    2: [(26, "ASD, glasshouse", "ASD, net house"), (11, "Net-house", "net house"),
        (32, "a Net-house pot study", "a net-house pot study")],
    3: [(10, "plant (glasshouse images)", "plant (net-house images)")],
    12: [(16, "; key with area diagrams of Conn et al. (1990)", "")],
    4: [(21, "pustules, uneven canopy", "chlorotic patches, uneven canopy")],
    6: [(7, "RGB, multispectral, thermal, hyperspectral images + ASD leaves",
         "RGB, multispectral, thermal images + ASD leaf spectra (hyperspectral)"),
        (7, "Net house, 48 pots", "net house, 48 pots"), (7, "Field and Net house", "field and net house"),
        (7, "1-2 times", "2–3 dates"), (7, "Objectives 1-3", "Objectives 1–3")],
    13: [(7, "576 leaves per date (576-baseline, 1728- Pre symptomatic (3 dates), 5760-post symptomatic (10 dates)",
          "576 leaves per date: 576 baseline, 1728 pre-symptomatic (3 dates), 5760 post-symptomatic (10 dates)"),
         (13, "2, 5, 8 DAI; leaves from 12 healthy plots; microscope",
          "2, 5, 8 DAI; 6 leaves from each of the 48 plots (864 leaves); microscopy or PCR"),
         (14, "Dwivedi et al., 2018", "Premachandra et al., 1990")],
    14: [(18, "Later-infected", "Latent infected"),
         (18, "inoculated subplot without pustules on 2, 5, 8 DAI that shows pustules later (after the latent period)",
          "inoculated subplot, infection confirmed by microscopy or PCR on 2, 5, 8 DAI, no pustules yet (latent period)"),
         (37, "Geotagged those locations RTK GNSS", "patch locations geotagged with RTK GNSS")],
    15: [(5, "Place: Glasshouse,", "Place: Net house,"),
         (5, "Pots: 48 = 36 inoculated (12 treatments × 3 replications) + 12 healthy (one per treatment)",
          "Pots: 48 = 36 inoculated (12 × 3 replications) + 12 healthy"),
         (8, "D1-D4:", "D1–D4:"),
         (11, "Date of inoculation- 6/01/27", "Inoculation: 6 Jan 2027"),
         (11, "RH 80-90%, 19 °C,", "RH 80–90%, 19 °C"),
         (14, "Timing: 2, 5, 8, 12  DAI, then every 7 days interval",
          "Timing: DAI −1 (baseline); 2, 5, 8, 12 DAI, then every 7 days to 75 DAI"),
         (14, "(0-9 scale)", "(0–9 scale)")],
    16: [(14, "05 Jan", "5 Jan"), (14, "06 Jan", "6 Jan"), (14, "01 Feb", "1 Feb"), (14, "01 Mar", "1 Mar")],
    17: [(21, "14 dates (1 baseline+3 pre, 10-post symptomatic)", "14 dates (baseline + 3 pre- + 10 post-symptomatic)"),
         (21, "672 total", "672 plant-dates"), (21, "Similar percent split as UAV", "462 (33 pots)")],
    19: [(23, "pre-symptomatic prediction", "pre-symptomatic detection"),
         (31, "Glasshouse (plant level)", "Net house (plant level)"), (7, "· Net house", "· net house")],
    21: [(7, "Hyperspectral (≈ 1055)", "Hyperspectral (1056)"), (19, "Multispectral (67)", "Multispectral (58)")],
    23: [(10, "indices, derivative, continuum removal, CTD (on reflectance)",
          "indices, derivative, continuum removal on reflectance; CTD on °C")],
    24: [(3, "Objective 3 – pre-symptomatic prediction", "Objective 3 – pre-symptomatic detection")],
    28: [(66, "ReliefF does not remove near-copies:",
          "ReliefF does not remove near-copies: two almost identical indices get almost the same weight, so both would enter the top 5"),
         (51, "; Mahlein et al. (2013)", " (Mahlein et al., 2013)")],
    29: [(68, f"(Ma et{NBSP}al., 2026; Guo et{NBSP}al., 2021)", f"(Guo et{NBSP}al., 2021)")],
    31: [(70, "healthy vs later-infected subplots", "healthy vs latent infected subplots"),
         (84, "later-infected", "latent infected"),
         (89, "change of later-infected", "change of latent infected")],
    47: [(23, "Predict early", "Detect early"),
         (26, "pre-symptomatic detection, its earliest day and risk maps for timely preventive sprays",
          "pre-symptomatic detection during the latent period, its earliest day and detection maps for timely management"),
         (5, "early warning", "early detection"),
         (12, "in Net house (Plant level) and field (canopy level and leaf level)",
          "in the net house (plant level) and the field (canopy and leaf level)")],
}

# bottom (or top) reference text boxes to remove
REF_BOXES = {3: 3, 4: 3, 12: 3, 20: 3, 21: 3, 22: 3, 23: 3, 25: 3, 26: 3, 27: 3, 28: 71, 29: 75,
             30: 113, 31: 96, 32: 130, 33: 167, 34: 124, 35: 160, 36: 159, 37: 115, 38: 123,
             41: 3, 46: 3, 47: 3}

# citations against the steps: (target, keys, mode, anchor)
CITES = {
    3: [(6, ["Saharan 2014"], "end", "Pathogen:"), (6, ["Ram 2018"], "end", "Losses:"),
        (6, ["Chattopadhyay 2011"], "end", "Weather:"), (6, ["Mishra 2009"], "end", "Plant changes:"),
        (6, ["Bock 2010"], "end", "Present assessment:"), (8, ["Mahlein 2016"], "para", None)],
    4: [(19, ["Mahlein 2016"], "para", None), (27, ["Liu 2024"], "para", None),
        (35, ["Feng 2022"], "para", None), (43, ["Calderón 2013"], "para", None)],
    8: [(("cell", 9, 2, 1), ["Blasch 2023"], "end", None), (("cell", 9, 3, 1), ["Chattopadhyay 2011"], "end", None),
        (("cell", 9, 4, 1), ["Mishra 2009"], "end", None)],
    12: [(13, ["Liu 2024"], "para", None)],
    13: [(7, ["Tian 2021"], "end", None), (11, ["Chattopadhyay 2011"], "end", None),
         (13, ["Zhang 2024"], "end", None)],
    14: [(8, ["Chen 2023"], "end", "Task A"), (10, ["Mandal 2023"], "end", "Task B"),
         (18, ["Zhu 2017", "Lv 2023"], "para", None), (49, ["Yuan 2025"], "para", None)],
    15: [(11, ["Mishra 2009"], "end", "Inoculum")],
    20: [(7, ["Aasen 2018"], "para", None), (10, ["Guo 2021"], "para", None), (13, ["Ma 2026"], "para", None),
         (19, ["Leinonen 2004"], "para", None), (28, ["Kruse 1993"], "para", None),
         (34, ["Zhang 2019a"], "para", None), (37, ["Liu 2024"], "para", None)],
    21: [(9, ["Demetriades-Shah 1990"], "para", None), (13, ["Shukla 2023"], "para", None),
         (15, ["Ma 2026"], "para", None), (25, ["Liu 2024"], "para", None), (37, ["Feng 2022"], "para", None)],
    22: [(11, ["Ma 2026"], "para", None), (17, ["Hastie 2009"], "para", None),
         (19, ["Bijlwan 2025", "Roberts 2017"], "para", None)],
    23: [(16, ["Hastie 2009"], "para", None), (19, ["Bijlwan 2025"], "para", None),
         (27, ["Feng 2020", "Huang 2020"], "para", None), (30, ["Shafiee 2021"], "para", None),
         (36, ["Nguyen 2023"], "para", None)],
    25: [(11, ["Mustafa 2023"], "para", None), (20, ["Ma 2026"], "para", None),
         (29, ["Mishra 2009"], "para", None), (38, ["Tian 2021"], "para", None)],
    26: [(9, ["Mahlein 2013"], "para", None), (12, ["Shukla 2023"], "para", None),
         (15, ["Ma 2026"], "para", None), (18, ["Blasch 2023"], "para", None)],
    27: [(41, ["Mandal 2023"], "end", None), (43, ["Ma 2026", "Tian 2021"], "end", None),
         (47, ["Lundberg 2017"], "end", None), (49, ["Li 2009"], "end", None),
         (55, ["Demetriades-Shah 1990"], "end", None), (59, ["Meinshausen 2010"], "end", None)],
    28: [(53, ["Ma 2026"], "end", None), (62, ["Robnik-Šikonja 2003"], "end", None)],
    29: [(47, ["Lin 2024"], "end", None), (50, ["Peng 2005"], "end", None), (53, ["Ma 2026"], "end", None)],
    30: [(63, ["Ma 2026"], "end", None), (65, ["Robnik-Šikonja 2003"], "end", None),
         (70, ["Lv 2023"], "end", None), (77, ["Liu 2024"], "end", None), (89, ["Huang 2020"], "end", None),
         (103, ["Feng 2022"], "end", None), (110, ["Mustafa 2023", "Tian 2021"], "end", "Per camera")],
    31: [(63, ["Mishra 2009"], "end", "Effect of infection"), (66, ["Calderón 2013"], "end", "Link with DI"),
         (89, ["Stewart-Oaten 1986"], "end", None), (91, ["Vickers 2001"], "end", "ANCOVA on plot means"),
         (91, ["Benjamini 1995"], "end", "Benjamini"), (93, ["Zarco-Tejada 2018"], "end", None)],
    32: [(107, ["Mustafa 2023"], "end", None), (115, ["Tian 2021"], "para", None),
         (117, ["Maimaitijiang 2020"], "para", None), (119, ["Ma 2026"], "para", None),
         (121, ["Ouhami 2021"], "para", None), (127, ["Efron 1993"], "end", "Metrics:")],
    33: [(110, ["Mahlein 2019"], "end", None), (144, ["Samadzadegan 2025"], "end", None),
         (150, ["Feng 2020"], "end", None), (156, ["Maimaitijiang 2020"], "end", None),
         (162, ["Fei 2023"], "end", None)],
    34: [(104, ["Lv 2023", "Mustafa 2023"], "para", None), (107, ["Chen 2023"], "para", None),
         (("cell", 114, 2, 2), ["Abdulridha 2023", "Yuan 2025"], "end", None),
         (("cell", 114, 4, 2), ["Mandal 2023"], "end", None),
         (116, ["Tian 2021"], "end", None), (118, ["Roberts 2017"], "end", None)],
    35: [(110, ["Maimaitijiang 2020"], "end", "Dense 64"), (139, ["Deng 2024"], "end", "concatenation"),
         (147, ["Hu 2018"], "end", "Conv embedding"), (150, ["Woo 2018"], "end", "Dual transformer"),
         (155, ["Loshchilov 2019"], "after", "AdamW"), (157, ["Tan 2019", "He 2016", "Woo 2023"], "end", "EfficientNet")],
    36: [(125, ["Ouhami 2021"], "end", None), (128, ["Wolpert 1992"], "end", None),
         (131, ["Fei 2023"], "end", None), (148, ["Feng 2020"], "end", None),
         (156, ["Maimaitijiang 2020"], "after", "on the same test plots")],
    37: [(101, ["Ma 2026", "Mandal 2023"], "after", "early stopping"), (104, ["Brodersen 2010"], "end", None),
         (108, ["Cohen 1968", "Cross 2024"], "end", None), (110, ["Abdulridha 2023"], "end", None),
         (112, ["Efron 1993", "Roberts 2017"], "end", None)],
    38: [(103, ["Feng 2022"], "end", None), (109, ["Deng 2024"], "end", None),
         (115, ["Ma 2026"], "end", "network comparison"), (115, ["Lundberg 2017"], "end", "SHAP of the best"),
         (105, ["Blasch 2023"], "end", None), (111, ["Liu 2024"], "end", None), (117, ["Yuan 2025"], "end", None)],
    41: [(7, ["Ram 2018"], "para", None), (13, ["Moshou 2005", "Huang 2020"], "para", None),
         (25, ["Chattopadhyay 2011"], "para", None)],
    46: [(44, ["Mandal 2023", "Shukla 2023"], "end", None), (56, ["Tian 2021"], "end", None),
         (58, ["Lv 2023"], "end", None), (62, ["Chen 2023"], "end", None)],
    47: [(12, ["Ma 2026"], "end", None), (19, ["Feng 2022"], "end", None), (26, ["Zarco-Tejada 2018"], "end", None)],
}

# layout adjustments found in the render check (inches): slide -> list of layout() operations
LAYOUT = {
    13: [("grow", 4.9, 5.0, 0.22)],
    30: [("grow", 5.1, 5.2, 0.2), ("move", 5.7, 6.9, 0.2)],
    31: [("move", 3.74, 5.7, 0.14)],
    34: [("grow", 0.95, 1.95, 0.3), ("move", 1.95, 6.9, 0.3), ("move", 4.35, 6.9, 0.1)],
    35: [("grow", 4.1, 5.7, 0.25), ("move", 5.7, 6.9, 0.25)],
    37: [("grow", 4.3, 5.7, 0.15), ("move", 5.7, 6.9, 0.15)],
    38: [("grow", 0.95, 1.05, 0.2), ("move", 1.05, 6.9, 0.2), ("grow", 4.1, 4.2, 0.12), ("move", 4.2, 6.9, 0.12)],
    46: [("grow", 2.05, 3.45, 0.15), ("move", 3.45, 6.9, 0.15), ("grow", 3.65, 5.0, 0.15), ("move", 5.0, 6.9, 0.15),
         ("h", 67, 0.225)],
}

# inline citations that were already on the slides, given the same style
RESTYLE = {
    12: [(16, "(Mishra et al., 2009)")],
    28: [(51, "(Mahlein et al., 2013)"), (64, "(Nitu et al., 2025)"), (64, "(Lin et al., 2024)")],
    29: [(68, "(Guo et al., 2021)"), (70, "(Haralick et al., 1973)"), (72, "(Yue et al., 2019)")],
    35: [(157, "(Ma et al., 2026)")],
    36: [(156, "(Lu et al., 2025)")],
}


def edit_slides(prs):
    sl = prs.slides
    for n, fixes in FIXES.items():
        for sid, old, new in fixes:
            rep(sl[n - 1], sid, old, new)
    italicise(sl[2], 6, "Albugo candida")
    # slide 17: empty test cell of the net-house row
    t17 = shape(sl[16], 21).table
    if t17.cell(7, 3).is_merge_origin:
        t17.cell(7, 3).split()
    set_cell(t17.cell(7, 4), "210 (15 pots)", t17.cell(6, 4))
    for n, sid in REF_BOXES.items():
        remove_shape(sl[n - 1], sid)
    for n, items in CITES.items():
        for target, keys, mode, anchor in items:
            add_cite(sl[n - 1], target, keys, mode, anchor)
    # slide 12: grade scale and visual scoring, cited above the grade table
    add_caption(sl[11], ["Conn 1990", "Bock 2010"], 4.40, 1.30, 8.48, 0.26)
    # slide 15: slide number copied from slide 14
    num = copy.deepcopy(shape(sl[13], 25)._element)
    num.find(".//" + q("cNvPr", P)).set("id", str(next_id(sl[14])))
    for t in num.iter(q("t")):
        t.text = "15"
    sl[14].shapes._spTree.append(num)
    for n, items in RESTYLE.items():
        for sid, phrase in items:
            restyle(sl[n - 1], sid, phrase)
    for n, ops in LAYOUT.items():
        for op in ops:
            layout(sl[n - 1], *op)


# ----------------------------------------------------------------------------- notes
def bullet_for(key, step_codes, kind):
    """Text of the 'did' or 'follow' bullet of `key` in the given steps (methodology order)."""
    sur = re.escape(surnames(key)[0])
    year = re.escape(key.split()[-1])  # '2019a' keeps its letter
    pat = re.compile(rf"\b{sur}\b[^;:()]*\({year}\)")
    for code in step_codes:
        st = STEPS.get(code)
        if not st:
            continue
        for b in st[kind]:
            head, _, body = b.partition(":")
            if pat.search(head):
                return body.strip()
    return None


JOINED = {"decisionlevel": "decision-level", "firstorder": "first-order", "presymptomatic": "pre-symptomatic",
          "zscored": "z-scored", "crossvalidation": "cross-validation", "diseasesensitive": "disease-sensitive",
          "principalcomponent": "principal-component", "nearinfrared": "near-infrared", "× 105 ": "× 10⁵ ",
          "mL−1": "mL⁻¹", "Later-infected": "Latent infected", "later-infected": "latent infected"}


def clean_text(t):
    """Repair words joined at line breaks of the methodology PDF and old wording."""
    for a, b in JOINED.items():
        t = t.replace(a, b)
    return t


def clean_follow(t):
    t = re.sub(r"glass ?house", "net house", clean_text(t), flags=re.I)
    t = re.sub(r"\bMX\b(?!-)", "MS", t)
    return t


def slide_title(slide):
    for s in slide.shapes:
        if s.is_placeholder and s.placeholder_format.type in (1, 3) and s.has_text_frame:
            return s.text_frame.text.strip()
    return shape(slide, 2).text_frame.text.strip()


def ref_line(key):
    v = REFS[key]
    note = f" [{v['note']}]" if v.get("note") else ""
    if v.get("link"):
        return f"{v['full']} {v['link']}{note}"
    return f"{v['full']}{note or ' [no DOI]'}"


def build_notes(prs):
    described = {}  # key -> slide where the study was first described
    for n, slide in enumerate(prs.slides, 1):
        tf = slide.notes_slide.notes_text_frame
        old = tf.text
        if n in NT.SLIDES:
            d = NT.SLIDES[n]
            out = []
            if n in (27, 28):
                out += ["YOUR NOTE: " + old.strip(), ""]
            out.append(slide_title(slide).replace("\n", " ").upper())
            out.append(d["text"].strip())
            if d["cites"]:
                out += ["", "STUDIES FOLLOWED ON THIS SLIDE"]
                for c in d["cites"]:
                    c = (c,) if isinstance(c, str) else c
                    key, role = c[0], (c[1] if len(c) > 1 else None)
                    # an optional third item names the methodology step the citation belongs to
                    steps_here = ([c[2]] if len(c) > 2 else []) + d["steps"]
                    follow = role or bullet_for(key, steps_here, "follow") or NT.MANUAL_FOLLOW.get(key) \
                        or bullet_for(key, ORDER, "follow")
                    follow = clean_follow(follow or "")
                    if key not in described:
                        did = bullet_for(key, steps_here, "did") or NT.MANUAL_DID.get(key) \
                            or bullet_for(key, ORDER, "did")
                        if not did:
                            raise ValueError(f"no description for {key} (slide {n})")
                        did = clean_text(did)
                        out.append(f"• {narrative(key)} – What the study did: {did.rstrip('.')}. "
                                   f"Why I follow it here: {follow.rstrip('.')}.")
                        described[key] = n
                    else:
                        out.append(f"• {narrative(key)} (study described on slide {described[key]}) – "
                                   f"Used here for: {follow.rstrip('.')}.")
                out += ["", "REFERENCES (full, with DOI)"]
                seen = []
                for c in d["cites"]:
                    key = c if isinstance(c, str) else c[0]
                    if key not in seen:
                        seen.append(key)
                for key in sorted(seen, key=lambda k: (surnames(k)[0].lower(), short(k)[1])):
                    out.append(ref_line(key))
            tf.text = "\n".join(out)
        elif old.strip():
            tf.text = rebuild_refs(old, n)


def key_from_line(line):
    m = re.match(r"\s*([^,]+),.*?\((\d{4})[a-z]?\)", line)
    if not m:
        return None
    sur, year = m.group(1).strip(), m.group(2)
    if sur == "Zhang":
        return "Zhang 2019a" if year == "2019" else "Zhang 2024"
    k = f"{sur} {year}"
    return k if k in REFS else None


def rebuild_refs(text, n):
    m = re.search(r"\n(References:|REFERENCES \(full\)|REFERENCES \(full, with DOI\))\s*\n", text)
    if not m:
        return text
    body, refs = text[: m.start()], text[m.end():]
    keys, unknown = [], []
    for line in refs.split("\n"):
        if not line.strip():
            continue
        k = key_from_line(line)
        if k:
            if k not in keys:
                keys.append(k)
        else:
            unknown.append(line.strip())
    if unknown:
        print(f"slide {n}: reference lines not matched: {unknown}")
    keys.sort(key=lambda k: (surnames(k)[0].lower(), short(k)[1]))
    return body.rstrip() + "\n\nREFERENCES (full, with DOI)\n" + "\n".join(ref_line(k) for k in keys + []) + \
        ("\n" + "\n".join(unknown) if unknown else "")


def fix_content_types(path):
    """python-pptx writes jpg parts as overrides with the non-standard type image/jpg;
    declare the extension once as image/jpeg instead."""
    import shutil
    import zipfile
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                ct = data.decode("utf8")
                ct = re.sub(r'<Override PartName="[^"]+\.jpe?g" ContentType="image/jpe?g"/>', "", ct)
                if 'Extension="jpg"' not in ct:
                    ct = ct.replace("<Default ", '<Default Extension="jpg" ContentType="image/jpeg"/><Default ', 1)
                data = ct.encode("utf8")
            zout.writestr(item, data)
    shutil.move(tmp, path)


def main(src, dst):
    prs = Presentation(src)
    edit_slides(prs)
    build_notes(prs)
    prs.save(dst)
    fix_content_types(dst)
    print("saved", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
