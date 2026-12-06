# Rebuilds slides 39-40 (Objective 3) of the 2026-27 advisory-committee deck and saves them as a 2-slide file.
# Usage: python update_objective3_slides.py <advisory_deck.pptx> <output.pptx>
import sys
from pptx import Presentation
from pptx.util import Emu, Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

SRC, OUT = sys.argv[1:3]
FONT, INK, LINE = "Times New Roman", "1A1A1A", "595959"
PURPLE = ("EFE7F6", "5B2C83"); GOLD = ("FFF4D9", "8A6100"); GREEN = ("E8F3E9", "2E7D32")
BLUE = ("E3EDF7", "1F4E79"); RED = ("F9E7E7", "B03A2E"); GREYB = ("F5F7FB", "1F3864")
IN = 914400

prs = Presentation(SRC)
keep = (38, 39)                                          # slides 39 and 40
lst = prs.slides._sldIdLst
for i, sid in reversed(list(enumerate(list(lst)))):
    if i not in keep:
        prs.part.drop_rel(sid.get(qn("r:id")))
        lst.remove(sid)
s39, s40 = prs.slides[0], prs.slides[1]


def rgb(h):
    return RGBColor.from_string(h)


def clear_flow(slide, keep_names=("Text 3", "Text 1", "Shape 2", "Slide Number Placeholder 0")):
    """remove the old flowchart; keep title, references, output box and its text, slide number"""
    for sp in list(slide.shapes):
        if sp.name in keep_names:
            continue
        sp._element.getparent().remove(sp._element)


def set_runs(shape, runs):
    """runs: list of (text, bold, color) in the shape's first paragraph, size from the existing run"""
    p = shape.text_frame.paragraphs[0]
    size = p.runs[0].font.size
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    for text, bold, color in runs:
        r = p.add_run(); r.text = text
        r.font.name, r.font.size, r.font.bold = FONT, size, bold
        r.font.color.rgb = rgb(color)


def card(slide, x, y, w, h, colors, head, body, head_pt=14, body_pt=12, name="card", ref=None):
    fill, line = colors
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    sh.name = name; sh.adjustments[0] = 0.06
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(line); sh.line.width = Emu(15875); sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Emu(73152); tf.margin_top = tf.margin_bottom = Emu(36576)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = head
    r.font.name, r.font.size, r.font.bold = FONT, Pt(head_pt), True; r.font.color.rgb = rgb(line)
    for line_text in body if isinstance(body, list) else [body]:
        q = tf.add_paragraph(); q.alignment = PP_ALIGN.CENTER
        q.space_before = Pt(2)
        r = q.add_run(); r.text = line_text
        r.font.name, r.font.size = FONT, Pt(body_pt); r.font.color.rgb = rgb(INK)
    if ref:
        q = tf.add_paragraph(); q.alignment = PP_ALIGN.CENTER; q.space_before = Pt(3)
        r = q.add_run(); r.text = f"({ref})"
        r.font.name, r.font.size, r.font.italic = FONT, Pt(11), True; r.font.color.rgb = rgb("2F5D8A")
    return sh


def arrow(slide, x1, y1, x2, y2, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(x1), Emu(y1), Emu(x2), Emu(y2))
    c.line.color.rgb = rgb(LINE); c.line.width = Emu(19050)
    if head:
        ln = c.line._get_or_add_ln()
        etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    return c


def strip(slide, y, h, colors, label, text, name, pt=13):
    fill, line = colors
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(365760), Emu(y), Emu(11457432), Emu(h))
    sh.name = name; sh.adjustments[0] = 0.12
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(line); sh.line.width = Emu(9525); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Emu(137160)
    p = tf.paragraphs[0]
    for t, b, c in ((label, True, line), (text, False, INK)):
        r = p.add_run(); r.text = t
        r.font.name, r.font.size, r.font.bold = FONT, Pt(pt), b; r.font.color.rgb = rgb(c)
    return sh


def set_refs(shape, refs, pt=8):
    """'References' heading, then one full reference per paragraph"""
    tf = shape.text_frame
    tf.word_wrap = True
    for p in list(tf.paragraphs)[1:]:
        p._p.getparent().remove(p._p)
    p = tf.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    r = p.add_run(); r.text = "References"
    r.font.name, r.font.size, r.font.bold = FONT, Pt(pt + 2), True; r.font.color.rgb = rgb("1F3864")
    for ref in refs:
        q = tf.add_paragraph()
        r = q.add_run(); r.text = ref
        r.font.name, r.font.size, r.font.bold = FONT, Pt(pt), False; r.font.color.rgb = rgb("404040")


REF = {
    "Gold": "Gold, K.M., et al. (2020). Hyperspectral measurements enable pre-symptomatic detection and differentiation of contrasting physiological effects of late blight and early blight in potato. Remote Sensing 12(2), 286.",
    "Kira": "Kira, K., Rendell, L.A. (1992). A practical approach to feature selection. Proceedings of the Ninth International Workshop on Machine Learning, 249–256.",
    "Lin": "Lin, F., et al. (2024). Early detection of rice sheath blight using hyperspectral remote sensing. Remote Sensing 16, 2047.",
    "Lv": "Lv, Z., et al. (2023). Combining multiple spectral enhancement features for improving spectroscopic asymptomatic detection and symptomatic severity classification of southern corn leaf blight. Precision Agriculture 24, 1593–1618.",
    "Mahlein": "Mahlein, A.-K., et al. (2019). Comparison and combination of thermal, fluorescence, and hyperspectral imaging for monitoring fusarium head blight of wheat on spikelet scale. Sensors 19(10), 2281.",
    "Pudil": "Pudil, P., Novovičová, J., Kittler, J. (1994). Floating search methods in feature selection. Pattern Recognition Letters 15(11), 1119–1125.",
    "Roberts": "Roberts, D.R., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography 40(8), 913–929.",
    "Stewart": "Stewart-Oaten, A., Murdoch, W.W., Parker, K.R. (1986). Environmental impact assessment: \u201cpseudoreplication\u201d in time? Ecology 67(4), 929–940.",
    "Tian": "Tian, L., et al. (2021). Spectroscopic detection of rice leaf blast infection from asymptomatic to mild stages with integrated machine learning and feature selection. Remote Sensing of Environment 257, 112350.",
    "Zarco": "Zarco-Tejada, P.J., et al. (2018). Previsual symptoms of Xylella fastidiosa infection revealed in spectral plant-trait alterations. Nature Plants 4, 432–439.",
    "Zhu": "Zhu, H., et al. (2017). Hyperspectral imaging for presymptomatic detection of tobacco disease with successive projections algorithm and machine-learning classifiers. Scientific Reports 7, 4125.",
    "Bijlwan": "Bijlwan, A., et al. (2025). Predicting crop disease severity using real time weather variability through machine learning algorithms. Scientific Reports 15, 34767.",
}


def place(slide, name, y, h=None):
    for sp in slide.shapes:
        if sp.name == name:
            sp.top = Emu(y)
            if h:
                sp.height = Emu(h)


def by_text(slide, start):
    return [sp for sp in slide.shapes if sp.has_text_frame and sp.text_frame.text.startswith(start)][0]


# =============================================================== slide 39: flowchart (simple)
clear_flow(s39)
X = [411480, 3321558, 6231636, 9141714]
W, H = 2635758, int(1.52 * IN)
Y1, Y2 = int(1.1 * IN), int(2.92 * IN)
row1 = [(PURPLE, "Labels", ["healthy vs later-symptomatic subplots (2, 5, 8 DAI)", "only microscopy- or PCR-confirmed infections used"], "Zhu et al., 2017; Tian et al., 2021"),
        (GOLD, "Baseline corrections", ["healthy baseline; own baseline; z-score once"], "Stewart-Oaten et al., 1986; Lv et al., 2023"),
        (GREEN, "Selection", ["per camera, binary label, training plots: |r| > 0.9, ReliefF"], "Lin et al., 2024; Kira and Rendell, 1992"),
        (GREEN, "Fusion", ["15 sensor sets; VIF < 10; SFFS ≤ 10"], "Lv et al., 2023; Pudil et al., 1994")]
row2 = [(BLUE, "Machine learning only", ["SVM, random forest, k-NN, PLS-DA; GroupKFold(3) by plot"], "Tian et al., 2021; Roberts et al., 2017"),
        (RED, "Test per date", ["2, 5, 8 DAI: sensitivity, specificity, AUC (95% CI)"], "Mahlein et al., 2019"),
        (PURPLE, "Earliest day", ["first DAI where the predicted probability differs: healthy vs later-symptomatic (t-test, p < 0.05)"], "Gold et al., 2020"),
        (GREEN, "Risk maps", ["probability of later symptoms per subplot"], "Zarco-Tejada et al., 2018")]
for row, y in ((row1, Y1), (row2, Y2)):
    for i, (col, head, body, ref) in enumerate(row):
        card(s39, X[i], y, W, H, col, head, body, 15, 13, name=f"step {head}", ref=ref)
        if i < 3:
            arrow(s39, X[i] + W + 18288, y + H // 2, X[i + 1] - 18288, y + H // 2)
xr, xl, ym = X[3] + W // 2, X[0] + W // 2, (Y1 + H + Y2) // 2
arrow(s39, xr, Y1 + H, xr, ym, head=False)
arrow(s39, xr, ym, xl, ym, head=False)
arrow(s39, xl, ym, xl, Y2 - 9144)
place(s39, "Shape 2", int(4.58 * IN), int(0.46 * IN))
out39 = by_text(s39, "Output")
set_runs(out39, [("Output: ", True, "2E7D32"),
                 ("earliest day on which later-symptomatic subplots can be separated from healthy ones, "
                  "and risk maps for 1, 4 and 7 January.", False, INK)])
out39.top = Emu(int(4.58 * IN)); out39.height = Emu(int(0.46 * IN))
ref39 = by_text(s39, "References")
set_refs(ref39, [REF[k] for k in ("Gold", "Kira", "Lin", "Lv", "Mahlein", "Pudil", "Roberts", "Stewart", "Tian", "Zarco", "Zhu")], 7.5)
ref39.top = Emu(int(5.1 * IN)); ref39.height = Emu(int(1.75 * IN))
s39.notes_slide.notes_text_frame.text = (
    "Healthy = subplot of a healthy plot, no pustules, confirmation leaves negative. Later-symptomatic = inoculated subplot with "
    "no pustules on 2, 5, 8 DAI and pustules later; infection on 2, 5, 8 DAI confirmed on confirmation leaves by microscopy or PCR; only confirmed subplots enter the pre-symptomatic data set. Selection and models use the training plots only; the 15 test plots are "
    "used once. Earliest day: the model gives every test subplot a predicted probability of later symptoms; on each date the probabilities of healthy and later-symptomatic subplots are compared with a two-sample (Welch) t-test on plot means; the first date with p < 0.05 is the earliest detection day. 95% CI from plot bootstraps (only 4 healthy test plots).")

# =============================================================== slide 40: baseline corrections (simple)
clear_flow(s40)
card(s40, 411480, int(2.2 * IN), int(2.2 * IN), int(1.4 * IN), GREYB, "Inputs",
     ["features on DAI −1 and 2, 5, 8 DAI"], 15, 14, "inputs")
VX, VW, VH = int(3.05 * IN), int(4.3 * IN), int(1.45 * IN)
VY = [int(1.25 * IN), int(3.35 * IN)]
vers = [(BLUE, "Version 1 – healthy baseline",
         ["R* = R × (healthy mean on DAI −1 / healthy mean of the date), per variety (healthy training plots)"], "Lv et al., 2023"),
        (PURPLE, "Version 2 – own baseline", ["Δx = x(date) − x(same subplot, DAI −1)"], "Stewart-Oaten et al., 1986")]
ZX, ZW = int(7.85 * IN), int(2.3 * IN)
ic = int(2.9 * IN)
for (col, head, body, ref), y in zip(vers, VY):
    card(s40, VX, y, VW, VH, col, head, body, 15, 13.5, name=head, ref=ref)
    arrow(s40, 411480 + int(2.2 * IN) + 18288, ic, VX - 18288, y + VH // 2)
    arrow(s40, VX + VW + 18288, y + VH // 2, ZX - 18288, y + VH // 2)
    card(s40, ZX, y + int(0.15 * IN), ZW, VH - int(0.3 * IN), GOLD, "z-score once",
         ["pre-symptomatic training constants"], 15, 13.5, "zscore", ref="Bijlwan et al., 2025")
MX, MW = int(10.6 * IN), int(1.9 * IN)
card(s40, MX, int(2.05 * IN), MW, int(1.7 * IN), GREEN, "ML models", ["better version kept"], 15, 14, "ml")
for y in VY:
    arrow(s40, ZX + ZW + 18288, y + VH // 2, MX - 18288, ic)
out40 = by_text(s40, "Output")
set_runs(out40, [("Output: ", True, "2E7D32"),
                 ("two corrected versions of the pre-symptomatic features; the better version on the training folds is kept.",
                  False, INK)])
place(s40, "Shape 2", int(5.2 * IN), int(0.55 * IN))
out40.top = Emu(int(5.2 * IN)); out40.height = Emu(int(0.55 * IN))
ref40 = by_text(s40, "References")
set_refs(ref40, [REF[k] for k in ("Bijlwan", "Lv", "Stewart")], 9)
ref40.top = Emu(int(5.9 * IN)); ref40.height = Emu(int(0.8 * IN))
s40.notes_slide.notes_text_frame.text = (
    "Version 1 uses the healthy training plots only; a healthy plot is left out of its own reference. "
    "Each version is z-scored once with the mean and SD of the training subplots, and the same constants are applied to the test subplots.")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
