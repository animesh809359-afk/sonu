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


# =============================================================== slide 39: flowchart (pre-symptomatic detection)
clear_flow(s39)
title39 = [sp for sp in s39.shapes if sp.is_placeholder and sp.placeholder_format.type != 13][0]
set_runs(title39, [("Objective 3 – flowchart (pre-symptomatic detection)", True, "1F3864")])
X = [411480, 3321558, 6231636, 9141714]
W, H = 2635758, int(1.75 * IN)
Y1, Y2 = int(1.15 * IN), int(3.3 * IN)
row1 = [(PURPLE, "Labels", ["healthy vs infected subplots in the latent period (2, 5, 8 DAI)",
                            "infection confirmed by microscopy or PCR"], "Zhu et al., 2017; Tian et al., 2021"),
        (GOLD, "Baseline corrections", ["healthy baseline; own baseline", "z-score once per version"],
         "Stewart-Oaten et al., 1986; Lv et al., 2023"),
        (GREEN, "Selection", ["per camera, binary label, training plots: |r| > 0.9, ReliefF"],
         "Lin et al., 2024; Kira and Rendell, 1992"),
        (GREEN, "Fusion", ["15 sensor sets; VIF < 10; SFFS ≤ 10"], "Lv et al., 2023; Pudil et al., 1994")]
row2 = [(BLUE, "Machine learning only", ["SVM, random forest, k-NN, PLS-DA; GroupKFold(3) by plot"],
         "Tian et al., 2021; Roberts et al., 2017"),
        (RED, "Test per date", ["2, 5, 8 DAI: sensitivity, specificity, AUC (95% CI)"], "Mahlein et al., 2019"),
        (PURPLE, "Earliest day", ["first DAI where the predicted probability differs: healthy vs latent infected (t-test, p < 0.05)"],
         "Gold et al., 2020"),
        (GREEN, "Detection maps", ["probability of latent infection per subplot: where to manage before symptoms"],
         "Zarco-Tejada et al., 2018")]
for row, y in ((row1, Y1), (row2, Y2)):
    for i, (col, head, body, ref) in enumerate(row):
        card(s39, X[i], y, W, H, col, head, body, 15, 13.5, name=f"step {head}", ref=ref)
        if i < 3:
            arrow(s39, X[i] + W + 18288, y + H // 2, X[i + 1] - 18288, y + H // 2)
xr, xl, ym = X[3] + W // 2, X[0] + W // 2, (Y1 + H + Y2) // 2
arrow(s39, xr, Y1 + H, xr, ym, head=False)
arrow(s39, xr, ym, xl, ym, head=False)
arrow(s39, xl, ym, xl, Y2 - 9144)
place(s39, "Shape 2", int(5.4 * IN), int(0.6 * IN))
out39 = by_text(s39, "Output")
set_runs(out39, [("Output: ", True, "2E7D32"),
                 ("earliest day on which infected subplots are detected during the latent period, before symptoms, "
                  "and detection maps for 1, 4 and 7 January to guide early management.", False, INK)])
out39.top = Emu(int(5.4 * IN)); out39.height = Emu(int(0.6 * IN))
ref39 = by_text(s39, "References")
ref39._element.getparent().remove(ref39._element)
s39.notes_slide.notes_text_frame.text = "\n".join([
    "OBJECTIVE 3 – PRE-SYMPTOMATIC DETECTION (FLOWCHART)",
    "Aim: detect white rust in subplots that are already infected but still in the latent period, i.e. infection is confirmed "
    "by microscopy or PCR, but no pustules are visible yet. Symptoms appear only after the latent period, and by then the "
    "pathogen is established and management is difficult. Detection during the latent period gives a window for early, "
    "targeted management. This is detection of an existing infection, not prediction of a future one.",
    "Data: 48 plots x 4 subplots; flights on DAI -1 (29 Dec, before inoculation, the baseline) and on 2, 5 and 8 DAI "
    "(1, 4 and 7 Jan), when infected plants are still symptomless. 33 training plots (8 healthy, 25 inoculated) and 15 test plots "
    "(4 healthy, 11 inoculated), fixed before the season; all 4 subplots of a plot stay on the same side.",
    "1. Labels: healthy = subplot of a healthy plot (1-12), no pustules on any date and negative confirmation leaves. "
    "Infected (latent) = inoculated subplot whose infection is confirmed by microscopy or PCR on the confirmation leaves "
    "on 2, 5 and 8 DAI, while no pustules are visible on that date. Only confirmed subplots enter the pre-symptomatic data set; "
    "subplots that fit neither group are not used.",
    "2. Baseline corrections: before symptoms the infection signal is much smaller than the differences between dates "
    "(sun, calibration, growth) and between subplots (variety, sowing date, density). Two corrections use the DAI -1 flight: "
    "healthy baseline and own baseline (next slide). Each version is z-scored once with training constants.",
    "3. Selection: for each camera separately, with the binary label (healthy 0, infected 1), on the training plots only. "
    "|r| > 0.9 filter removes the less relevant feature of every highly correlated pair (Lin et al., 2024); ReliefF ranks "
    "the rest by how well they separate near neighbours of the two classes (Kira and Rendell, 1992). Result: a pre-symptomatic "
    "feature set per camera.",
    "4. Fusion: camera feature sets joined in the 15 sensor sets (single cameras and combinations). VIF < 10 removes "
    "repeated information (Lv et al., 2023); SFFS keeps the best combination of at most 10 features (Pudil et al., 1994). "
    "Kept small because there are only about 32 healthy training subplots per date.",
    "5. Machine learning only: SVM, random forest, k-NN and PLS-DA; no deep networks (data set too small). Tuning by "
    "GroupKFold(3) by plot, so the 4 subplots of a plot are never split between fitting and scoring (Roberts et al., 2017).",
    "6. Test per date: the final model is applied once to the 15 test plots, separately on 2, 5 and 8 DAI. Sensitivity = share "
    "of infected subplots detected; specificity = share of healthy subplots called healthy; AUC = ranking quality "
    "(0.5 chance, 1 perfect). 95% CI from plot bootstraps, because there are only 4 healthy test plots.",
    "7. Earliest day: the model gives each test subplot a probability of being infected. On each date the probabilities of "
    "healthy and infected subplots are compared by a two-sample (Welch) t-test on plot means. The first date with p < 0.05 "
    "is the earliest detection day, e.g. significant at 5 DAI but not at 2 DAI means detection 5 days after inoculation, "
    "before pustules appear (Gold et al., 2020).",
    "8. Detection maps: the probability of latent infection of every subplot drawn on the field layout for 1, 4 and 7 Jan; "
    "shows where infection is present before symptoms, i.e. where to act early (Zarco-Tejada et al., 2018).",
    "Output: earliest day of detection during the latent period, and detection maps for early management.",
    "References:",
    REF["Gold"], REF["Kira"], REF["Lin"], REF["Lv"], REF["Mahlein"], REF["Pudil"], REF["Roberts"], REF["Stewart"],
    REF["Tian"], REF["Zarco"], REF["Zhu"]])

# =============================================================== slide 40: baseline corrections
clear_flow(s40)
card(s40, 411480, int(2.2 * IN), int(2.2 * IN), int(1.4 * IN), GREYB, "Inputs",
     ["features on DAI −1 and 2, 5, 8 DAI"], 15, 14, "inputs")
VX, VW, VH = int(3.05 * IN), int(4.3 * IN), int(1.5 * IN)
VY = [int(1.2 * IN), int(3.35 * IN)]
vers = [(BLUE, "Version 1 – healthy baseline",
         ["R* = R × (healthy mean on DAI −1 / healthy mean of the date), per variety (healthy training plots)"], "Lv et al., 2023"),
        (PURPLE, "Version 2 – own baseline", ["Δx = x(date) − x(same subplot, DAI −1)"], "Stewart-Oaten et al., 1986")]
ZX, ZW = int(7.85 * IN), int(2.3 * IN)
ic = int(2.9 * IN)
for (col, head, body, ref), y in zip(vers, VY):
    card(s40, VX, y, VW, VH, col, head, body, 15, 13.5, name=head, ref=ref)
    arrow(s40, 411480 + int(2.2 * IN) + 18288, ic, VX - 18288, y + VH // 2)
    arrow(s40, VX + VW + 18288, y + VH // 2, ZX - 18288, y + VH // 2)
    card(s40, ZX, y + int(0.12 * IN), ZW, VH - int(0.24 * IN), GOLD, "z-score once",
         ["pre-symptomatic training constants"], 15, 13.5, "zscore", ref="Bijlwan et al., 2025")
MX, MW = int(10.6 * IN), int(1.9 * IN)
card(s40, MX, int(2.0 * IN), MW, int(1.8 * IN), GREEN, "ML models",
     ["each version analysed separately; better version kept"], 15, 13.5, "ml")
for y in VY:
    arrow(s40, ZX + ZW + 18288, y + VH // 2, MX - 18288, ic)
out40 = by_text(s40, "Output")
set_runs(out40, [("Output: ", True, "2E7D32"),
                 ("two corrected versions of the pre-symptomatic features, analysed separately; "
                  "the better version on the training folds is tested.", False, INK)])
place(s40, "Shape 2", int(5.4 * IN), int(0.6 * IN))
out40.top = Emu(int(5.4 * IN)); out40.height = Emu(int(0.6 * IN))
ref40 = by_text(s40, "References")
ref40._element.getparent().remove(ref40._element)
s40.notes_slide.notes_text_frame.text = "\n".join([
    "OBJECTIVE 3 – BASELINE CORRECTIONS AND THEIR SINGLE Z-SCORE",
    "Why: during the latent period the change in reflectance or temperature caused by infection is very small. Differences "
    "between dates (sun angle, panel calibration, crop growth in 3 days) and between subplots (variety, sowing date, plant "
    "density, soil) are much larger. Without correction the model learns these instead of the infection. Both corrections use "
    "the DAI -1 flight (29 Dec, before inoculation) as the reference.",
    "Inputs: unscaled features of every subplot on DAI -1 and on 2, 5 and 8 DAI.",
    "Version 1 – healthy baseline: R* = R x (healthy mean on DAI -1 / healthy mean of the date), per variety, from the healthy "
    "training plots only. Healthy plots are not infected, so any change in them between DAI -1 and a later date is caused by "
    "the date (light, calibration, growth). The ratio removes that change from every subplot of the same variety. "
    "Example at 800 nm, variety V1: healthy mean 0.50 on DAI -1 and 0.45 on 4 Jan, ratio 1.11; a subplot with R = 0.43 on "
    "4 Jan becomes R* = 0.478. Indices are recomputed from R*. A healthy plot is left out of its own reference, and test "
    "plots are never used to build it (Lv et al., 2023).",
    "Version 2 – own baseline: dx = x(date) - x(same subplot, DAI -1). Each subplot is compared with itself before "
    "inoculation (before-after logic, Stewart-Oaten et al., 1986), so fixed differences between subplots cancel. Example: "
    "NDVI 0.80 on DAI -1 and 0.77 on 4 Jan gives -0.03; a denser subplot going from 0.85 to 0.82 also gives -0.03.",
    "z-score once: z = (x - training mean) / training SD, separately for each version, with the mean and SD of the training "
    "subplots (2, 5, 8 DAI pooled). The same stored constants are applied to the test subplots and the maps. Done only once, "
    "so the test data never influence the scaling (Bijlwan et al., 2025).",
    "ML models: the two versions are analysed separately, not combined (combining would give every feature twice, strongly "
    "correlated, with a small sample). For each version: selection per camera, fusion of the 15 sensor sets, SVM, RF, k-NN and "
    "PLS-DA with GroupKFold(3). The version with the higher inner-fold AUC on the training plots is kept (per sensor set if "
    "the cameras differ) and only that version is tested once on the 15 test plots. The test plots are never used to choose.",
    "Output: two corrected versions of the pre-symptomatic features; the better one on the training folds goes to testing.",
    "References:",
    REF["Bijlwan"], REF["Lv"], REF["Stewart"]])

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
