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


def card(slide, x, y, w, h, colors, head, body, head_pt=14, body_pt=12, name="card"):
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


def place(slide, name, y, h=None):
    for sp in slide.shapes:
        if sp.name == name:
            sp.top = Emu(y)
            if h:
                sp.height = Emu(h)


def by_text(slide, start):
    return [sp for sp in slide.shapes if sp.has_text_frame and sp.text_frame.text.startswith(start)][0]


# =============================================================== slide 39: flowchart
clear_flow(s39)
X = [411480, 3321558, 6231636, 9141714]
W, H = 2635758, int(1.62 * IN)
Y1, Y2 = int(1.15 * IN), int(3.22 * IN)
row1 = [(PURPLE, "Labels (3.1)", ["healthy subplots: no pustules, confirmation leaves negative",
                                  "later-infected: no pustules on 2–8 DAI, pustules later; latent infection confirmed on R1 leaves"]),
        (GOLD, "Baseline corrections (3.2)", ["V1 healthy baseline (own plot left out)", "V2 own DAI −1 baseline",
                                              "V3 x(date) + x(DAI −1) as inputs", "z-score once per version"]),
        (GREEN, "Selection (1.8.2)", ["per camera and version, binary label, 33 training plots only:",
                                      "|r| > 0.9 → ReliefF → pre-symptomatic DSF"]),
        (GREEN, "Fusion (3.3)", ["15 sensor sets: DSFs joined", "VIF < 10; SFFS ≤ 10 features"])]
row2 = [(BLUE, "Machine learning only (3.4)", ["SVM, random forest, k-NN, PLS-DA", "balanced class weights",
                                               "GroupKFold(3) by plot; best version kept on the training folds"]),
        (RED, "Test per date (3.5)", ["2, 5, 8 DAI, 15 test plots, once:", "sensitivity, specificity, AUC with 95% plot-bootstrap CI",
                                      "secondary: nested grouped CV, 48 plots"]),
        (PURPLE, "Earliest day (3.5)", ["first DAI with AUC CI > 0.5 and t-test of predicted scores p < 0.05",
                                        "checks: DAI −1 placebo (AUC ≈ 0.5); never-infected inoculated subplots"]),
        (GREEN, "Risk maps (3.6)", ["probability of later infection per subplot, 1, 4, 7 Jan",
                                    "farmers' fields only if flown before symptoms"])]
for row, y in ((row1, Y1), (row2, Y2)):
    for i, (col, head, body) in enumerate(row):
        card(s39, X[i], y, W, H, col, head, body, 14, 11.5, name=f"step {head}")
        if i < 3:
            arrow(s39, X[i] + W + 18288, y + H // 2, X[i + 1] - 18288, y + H // 2)
# connector from Fusion down to Machine learning
xr, xl, ym = X[3] + W // 2, X[0] + W // 2, (Y1 + H + Y2) // 2
arrow(s39, xr, Y1 + H, xr, ym, head=False)
arrow(s39, xr, ym, xl, ym, head=False)
arrow(s39, xl, ym, xl, Y2 - 9144)
place(s39, "Shape 2", int(5.1 * IN), int(0.55 * IN))
out39 = by_text(s39, "Output")
set_runs(out39, [("Output: ", True, "2E7D32"),
                 ("earliest day (with 95% CI) on which later-infected subplots are separated from healthy ones, for each camera "
                  "and fused set, the better baseline version, and risk maps for 1, 4 and 7 January.", False, INK)])
out39.top = Emu(int(5.1 * IN)); out39.height = Emu(int(0.55 * IN))
ref39 = by_text(s39, "References")
set_runs(ref39, [("References: ", True, "1F3864"),
                 ("Tian et al. (2021); Lv et al. (2023); Gold et al. (2020); Zarco-Tejada et al. (2018); "
                  "Vickers and Altman (2001); Zhang X. et al. (2024)", False, "404040")])
ref39.top = Emu(int(5.9 * IN))
s39.notes_slide.notes_text_frame.text = (
    "Updated for the complete 2026-27 methodology. Unit = subplot (4 per plot), always grouped by plot. "
    "Later-infected needs latent infection confirmed on R1 confirmation leaves at 2, 5, 8 DAI (not only healthy-plot leaves). "
    "Inoculated subplots that never show pustules are not training samples; the model's scores on them are a negative-control check. "
    "DAI -1 placebo: the same pipeline trained on the baseline flight alone should give AUC about 0.5, which tests the healthy-block location confound. "
    "Only 4 healthy test plots (16 subplots), so specificity and AUC are reported with 2000 plot-bootstrap CIs and a secondary nested grouped CV over all 48 plots.")

# =============================================================== slide 40: baseline corrections
clear_flow(s40)
inp = card(s40, 411480, int(2.14 * IN), int(2.1 * IN), int(1.55 * IN), GREYB, "Inputs",
           ["unscaled features of every subplot on DAI −1 and on 2, 5, 8 DAI", "labels of Step 3.1"], 14, 12, "inputs")
VX, VW, VH = int(2.95 * IN), int(4.45 * IN), int(1.12 * IN)
VY = [int(1.12 * IN), int(2.36 * IN), int(3.6 * IN)]
vers = [(BLUE, "Version 1 – healthy baseline",
         ["k = healthy mean (DAI −1) / healthy mean (date), per variety; 8 healthy training plots, own plot left out",
          "R* = R × k → indices, FD, CR recomputed; thermal, texture by difference"]),
        (PURPLE, "Version 2 – own baseline", ["Δx = x(date) − x(same subplot, DAI −1)"]),
        (GREEN, "Version 3 – baseline as covariate", ["x(date) and x(DAI −1) side by side as model inputs (ANCOVA logic)"])]
ZX, ZW = int(7.78 * IN), int(2.15 * IN)
for (col, head, body), y in zip(vers, VY):
    card(s40, VX, y, VW, VH, col, head, body, 13, 11, name=head)
    arrow(s40, 411480 + int(2.1 * IN) + 18288, int(2.915 * IN), VX - 18288, y + VH // 2)
    arrow(s40, VX + VW + 18288, y + VH // 2, ZX - 18288, y + VH // 2)
z = card(s40, ZX, VY[0], ZW, VY[2] + VH - VY[0], GOLD, "z-score once, per version",
         ["mean and SD of the training subplots (2, 5, 8 DAI pooled)", "stored; applied unchanged to test subplots and risk maps"],
         13, 11.5, "zscore")
MX, MW = int(10.33 * IN), int(2.0 * IN)
card(s40, MX, int(2.04 * IN), MW, int(1.75 * IN), GREEN, "ML models",
     ["selection, fusion, models on each version", "best inner-fold AUC kept; test once"], 14, 11.5, "ml")
arrow(s40, ZX + ZW + 18288, int(2.915 * IN), MX - 18288, int(2.915 * IN))
strip(s40, int(4.9 * IN), int(0.55 * IN), BLUE, "Checks: ",
      "ANCOVA per feature, x(date) = β0 + β1·group + β2·x(DAI −1) + variety + sowing date + ε (Step 1.8.0, inference only); "
      "placebo: the pipeline on DAI −1 features alone must give AUC ≈ 0.5.", "checks", pt=12)
out40 = by_text(s40, "Output")
set_runs(out40, [("Output: ", True, "2E7D32"),
                 ("three corrected versions of the pre-symptomatic features and their z-score constants; "
                  "the version with the best inner-fold AUC goes to testing.", False, INK)])
for nm in ("Shape 2",):
    place(s40, nm, int(5.58 * IN), int(0.55 * IN))
out40.top = Emu(int(5.58 * IN)); out40.height = Emu(int(0.55 * IN))
ref40 = by_text(s40, "References")
ref40.top = Emu(int(6.25 * IN))
s40.notes_slide.notes_text_frame.text = (
    "Version 1: the healthy reference comes from the healthy training plots only, and a healthy plot is left out of its own "
    "reference (otherwise its corrected value is pulled towards the reference, which uses the label). "
    "Version 3 follows Vickers and Altman (2001): the baseline enters as a covariate instead of being subtracted. "
    "Each version is z-scored once with its own training constants; nothing is re-scaled after this step. "
    "The ANCOVA is the inferential test of Objective 1 (Step 1.8.0); the placebo checks that the healthy block cannot be "
    "told apart from the inoculated block before inoculation.")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
