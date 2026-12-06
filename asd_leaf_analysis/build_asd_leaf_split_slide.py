# Rebuilds the "ASD leaf analysis (leaf level, in short)" slide of the 2026-27 advisory-committee deck with two
# separate analyses: post-symptomatic leaves (12-75 DAI) and pre-symptomatic leaves (2, 5, 8 DAI, with the DAI -1
# baseline), and the division of the leaves into training and test plots for each.
# The output file holds this one slide only (its slide number shows 1 until it is pasted into the deck).
# Usage: python build_asd_leaf_split_slide.py <advisory_deck.pptx> <output.pptx>
import sys, copy
from pptx import Presentation
from pptx.util import Emu, Pt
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


def i(v):
    return int(v * IN)


X0, RIGHT = i(0.45), i(12.88)
WALL = RIGHT - X0

# ------------------------------------------------------------------ keep only the ASD leaf slide
prs = Presentation(SRC)
def title_text(s):
    return next((sh.text_frame.text for sh in s.shapes
                 if sh.is_placeholder and sh.placeholder_format.type in (1, 3)), "")


slide = next(s for s in prs.slides if title_text(s).startswith("ASD leaf analysis"))
notes_src = next((s for s in prs.slides if s.has_notes_slide and s.notes_slide.notes_placeholder is not None), None)
notes_body = copy.deepcopy(notes_src.notes_slide.notes_placeholder._element) if notes_src else None
keep_rid = next(r.rId for r in prs.part.rels.values() if r.reltype.endswith("/slide") and r.target_part is slide.part)
lst = prs.slides._sldIdLst
for sid in list(lst):
    if sid.get(qn("r:id")) != keep_rid:
        prs.part.drop_rel(sid.get(qn("r:id")))
        lst.remove(sid)
for sh in list(slide.shapes):          # keep the title, the slide number and the references line; redraw the rest
    keep = (sh.is_placeholder and sh.placeholder_format.type in (1, 3, 13)) or \
           (sh.has_text_frame and sh.text_frame.text.startswith("References:"))
    if not keep:
        sh._element.getparent().remove(sh._element)


def rgb(h):
    return RGBColor.from_string(h)


def runs(p, parts):
    for t, size, bold, italic, color in parts:
        r = p.add_run(); r.text = t
        r.font.name, r.font.size, r.font.bold, r.font.italic = FONT, Pt(size), bold, italic
        r.font.color.rgb = rgb(color)


def box(x, y, w, h, fill, line, head, body, head_pt=13.5, body_pt=11.5, head_col=None, body_col=INK, name="card"):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    sh.name = name; sh.adjustments[0] = 0.05
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(line); sh.line.width = Emu(15875); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Emu(64008); tf.margin_top = tf.margin_bottom = Emu(36576)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    runs(p, [(head, head_pt, True, False, head_col or line)])
    for t in body:
        q = tf.add_paragraph(); q.alignment = PP_ALIGN.CENTER; q.space_before = Pt(2)
        runs(q, [(t, body_pt, False, False, body_col)])
    return sh


def card(x, y, w, h, colors, head, body, **kw):
    return box(x, y, w, h, colors[0], colors[1], head, body, **kw)


def lane_label(x, y, w, h, color, head, body):
    return box(x, y, w, h, color, color, head, body, head_pt=14.5, body_pt=11.5, head_col="FFFFFF",
               body_col="FFFFFF", name="lane label")


def connector(x1, y1, x2, y2, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(x1), Emu(y1), Emu(x2), Emu(y2))
    c.line.color.rgb = rgb(LINE); c.line.width = Emu(19050)
    if head:
        etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"), type="triangle", w="med", len="med")
    return c


def strip(y, h, colors, label, text, pt=13):
    fill, ln = colors
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(i(0.4)), Emu(y), Emu(i(12.53)), Emu(h))
    sh.name = "strip"; sh.adjustments[0] = 0.12
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(ln); sh.line.width = Emu(9525); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Emu(137160); tf.margin_top = tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]
    runs(p, [(label, pt, True, False, ln), (text, pt, False, False, INK)])


# ------------------------------------------------------------------ shared steps (all leaves)
y0, h0, g0 = i(1.0), i(0.8), i(0.3)
w0 = (WALL - 3 * g0) // 4
shared = [(PURPLE, "Leaf table", ["2 readings per leaf; checks; splice step"]),
          (PURPLE, "Pre-processing", ["SG (11, 2); 400–2400 nm; first derivative"]),
          (GOLD, "Features", ["indices, red edge, continuum removal (on reflectance)"]),
          (GREYB, "Split by plot (as UAV)", ["33 training / 15 test plots: 396 / 180 leaves per date"])]
for k, (col, head, body) in enumerate(shared):
    x = X0 + k * (w0 + g0)
    card(x, y0, w0, h0, col, head, body)
    if k < 3:
        connector(x + w0 + 18288, y0 + h0 // 2, x + w0 + g0 - 18288, y0 + h0 // 2)

# ------------------------------------------------------------------ two lanes
gut = X0 + i(0.11)                        # vertical line in the left gutter feeds both lanes
lx, lw = X0 + i(0.25), i(1.85)
sg = i(0.2)
xs = lx + lw + i(0.22)
sw = (RIGHT - xs - 4 * sg) // 5
lh = i(1.28)
ly = [i(2.12), i(3.55)]
lanes = [
    (GREEN[1], "Post-symptomatic", ["12–75 DAI · 10 dates", "5760 leaves", "3960 training · 1800 test"],
     [(GREEN, "Labels", ["each leaf's own grade", "A: 0 vs > 0 · B: grade · C: grade as number"]),
      (GOLD, "z-score once", ["mean and SD of the 3960 training leaves"]),
      (GREEN, "Objective 1", ["OW, WRI, VI, VIF → leaf DSF"]),
      (BLUE, "Leaf models", ["ML, DNN-F1, networks", "GroupKFold(3) by plot"]),
      (RED, "Test once", ["1800 test leaves", "by leaf position, stage, date"])]),
    (PURPLE[1], "Pre-symptomatic", ["2, 5, 8 DAI · 3 dates", "up to 1728 leaves", "1188 training · 540 test",
                                    "+ 576 baseline leaves"],
     [(PURPLE, "Labels", ["healthy-plot leaves vs latent infected leaves",
                          "confirmed (microscopy / PCR), no pustules"]),
      (GOLD, "Baseline (DAI −1)", ["healthy and own baseline", "each z-scored once, analysed separately"]),
      (PURPLE, "Selection", ["binary label", "|r| > 0.9 → ReliefF → pre-symptomatic leaf set"]),
      (BLUE, "ML only", ["SVM, RF, k-NN, PLS-DA", "balanced weights; GroupKFold(3)"]),
      (RED, "Test per date", ["sensitivity, specificity, AUC", "earliest day (Welch t, p < 0.05)"])])]
for (lcol, lhead, lbody, steps), y in zip(lanes, ly):
    lane_label(lx, y, lw, lh, lcol, lhead, lbody)
    connector(gut, y + lh // 2, lx - 18288, y + lh // 2)
    connector(lx + lw + 18288, y + lh // 2, xs - 18288, y + lh // 2)
    for k, (col, head, body) in enumerate(steps):
        x = xs + k * (sw + sg)
        card(x, y, sw, lh, col, head, body, body_pt=11)
        if k < 4:
            connector(x + sw + 18288, y + lh // 2, x + sw + sg - 18288, y + lh // 2)
# bus from the split box to the gutter, then down to the second lane
bus_y = i(1.98)
x_split = X0 + 3 * (w0 + g0) + w0 // 2
connector(x_split, y0 + h0, x_split, bus_y, head=False)
connector(x_split, bus_y, gut, bus_y, head=False)
connector(gut, bus_y, gut, ly[1] + lh // 2, head=False)

# ------------------------------------------------------------------ leaf-canopy link, output
strip(i(4.97), i(0.55), BLUE, "Leaf–canopy link (both analyses): ",
      "leaf spectra resampled to camera bands · overlap with the UAV DSF · frozen leaf model on UAV spectra · "
      "earliest day, leaf vs canopy", pt=12)
strip(i(5.6), i(0.55), GREEN, "Output: ",
      "two separate leaf analyses on the same 33 / 15 plots as the UAV – grades after symptoms (5760 leaves) and "
      "latent infection before symptoms (up to 1728 leaves + 576 baseline) – never pooled.", pt=13)

# ------------------------------------------------------------------ speaker notes
REF = [
    "Chen, H., Han, Y., Liu, Y., Liu, D., Jiang, L., Huang, K., Wang, H., Guo, L., Wang, X., Wang, J., Xue, W. (2023). "
    "Classification models for Tobacco Mosaic Virus and Potato Virus Y using hyperspectral and machine learning "
    "techniques. Frontiers in Plant Science 14, 1211617. https://doi.org/10.3389/fpls.2023.1211617",
    "Lv, Z., Meng, R., Chen, G., Zhao, F., Xu, B., Zhao, Y., Huang, Z., Zhou, L., Zeng, L., Yan, J. (2023). Combining "
    "multiple spectral enhancement features for improving spectroscopic asymptomatic detection and symptomatic "
    "severity classification of southern corn leaf blight. Precision Agriculture 24, 1593–1618. "
    "https://doi.org/10.1007/s11119-023-10010-2",
    "Mandal, N., Adak, S., Das, D.K., Sahoo, R.N., Mukherjee, J., Kumar, A., Chinnusamy, V., Das, B., Mukhopadhyay, A., "
    "Rajashekara, H., Gakhar, S. (2023). Spectral characterization and severity assessment of rice blast disease using "
    "univariate and multivariate models. Frontiers in Plant Science 14, 1067189. https://doi.org/10.3389/fpls.2023.1067189",
    "Shukla, K.K., Birah, A., Nigam, R., Kanojia, A.K., Khokhar, M.K., Bhattacharya, B.K., Chander, S. (2023). Selection "
    "of sensitive bands for assessing Alternaria blight disease severity grades in mustard crops using hyperspectral "
    "reflectance. Journal of Agrometeorology 25(2), 274–279. https://doi.org/10.54386/jam.v25i2.2057",
    "Tian, L., Xue, B., Wang, Z., Li, D., Yao, X., Cao, Q., Zhu, Y., Cao, W., Cheng, T. (2021). Spectroscopic detection "
    "of rice leaf blast infection from asymptomatic to mild stages with integrated machine learning and feature "
    "selection. Remote Sensing of Environment 257, 112350. https://doi.org/10.1016/j.rse.2021.112350",
]
notes = "\n".join([
    "ASD LEAF ANALYSIS (LEAF LEVEL): TWO SEPARATE ANALYSES – POST-SYMPTOMATIC AND PRE-SYMPTOMATIC",
    "Leaves: the 3 graded leaves (L3, L5 and the lowest green leaf) of the centre plant of every subplot, 2 readings per "
    "leaf with the leaf clip, averaged per leaf. 192 subplots x 3 leaves = 576 leaves per date. The split is the UAV "
    "split by whole plots: 33 training plots (132 subplots) = 396 leaves per date, 15 test plots (60 subplots) = 180 "
    "leaves per date. A leaf of a test plot is never used for selection, scaling or tuning.",
    "TOP ROW (common to both analyses). Leaf table with the quality checks and the splice step; Savitzky-Golay (11, 2), "
    "400-2400 nm, first derivative; indices, red-edge and continuum-removal parameters computed on reflectance. The "
    "z-score is NOT done here any more: each analysis has its own z-score from its own training leaves.",
    "DIVISION OF THE LEAVES. Baseline, DAI -1 (1 date): 576 leaves (396 training / 180 test) - used only as the "
    "baseline of the pre-symptomatic corrections. Pre-symptomatic, 2, 5, 8 DAI (3 dates): up to 1728 leaves (1188 / "
    "540) = healthy-plot leaves 432 (288 / 144; 12 healthy plots x 4 subplots x 3 leaves x 3 dates) + inoculated-plot "
    "leaves 1296 (900 / 396). An inoculated leaf is used only if its subplot's infection is confirmed by microscopy or "
    "PCR and the leaf has no pustules on that date; the rest are left out, so the inoculated number is a maximum. "
    "Post-symptomatic, 12-75 DAI (10 dates): 5760 leaves (3960 / 1800). All 14 dates: 8064 leaves (5544 / 2520). The "
    "earlier figure of 7488 (5148 / 2340) was the pre- plus post-symptomatic leaves pooled.",
    "WHY TWO SEPARATE ANALYSES. (1) Different questions and labels: after symptoms each leaf has its own grade (Tasks "
    "A, B, C); before symptoms the label is healthy vs latent infected (infected, but no pustules yet). (2) Different "
    "size of the signal: before symptoms the spectral change is very small and needs the DAI -1 baseline correction; "
    "after symptoms the changes are large. Pooled, the post-symptomatic leaves (5760) would dominate the z-score "
    "constants, the feature selection and the models, and the small latent signal would be lost. (3) The two sets come "
    "from different dates, so they never share a leaf reading, and both use the same 33 / 15 plots. This mirrors the "
    "UAV analysis (Objective 2 for symptomatic grades, Objective 3 for latent infection). Tian et al. (2021) analysed "
    "rice blast leaves from the asymptomatic to the mild stage with ASD leaf-clip spectra and selected features "
    "separately for each stage; Lv et al. (2023) did asymptomatic detection and symptomatic severity classification of "
    "southern corn leaf blight as two separate tasks and corrected the asymptomatic spectra with a healthy baseline.",
    "POST-SYMPTOMATIC LANE (12-75 DAI). Labels: each leaf's own grade, both surfaces (0-9) - Task A grade 0 vs > 0, "
    "Task B grade class, Task C grade as a number. z-score once with the mean and SD of the 3960 training leaves, stored "
    "and applied unchanged to the 1800 test leaves. Objective 1 at leaf level: optimal wavelengths (OW), White Rust "
    "Index, five indices (VI), VIF < 10 -> leaf DSF for each task. Leaf models: ML with SFFS, DNN-F1 and the networks, "
    "tuned with GroupKFold(3) by plot. Test once on the 1800 test leaves; metrics by leaf position (L3, L5, LL), growth "
    "stage and date. Mandal et al. (2023) and Shukla et al. (2023) related full-range leaf spectra to disease grades.",
    "PRE-SYMPTOMATIC LANE (2, 5, 8 DAI). Labels: leaves of the healthy plots (no pustules on any date, confirmation "
    "negative) vs leaves of inoculated subplots whose infection is confirmed by microscopy or PCR but which have no "
    "pustules yet (latent period). Baseline corrections with the DAI -1 leaf spectra, as in UAV Objective 3: Version 1 "
    "healthy baseline (ratio of the healthy training means at DAI -1 and on the date, per variety); Version 2 own "
    "baseline (change from the same subplot's leaf of the same position at DAI -1). Each version is z-scored once with "
    "its own training constants and analysed separately; the better one on the training folds is kept. Selection with "
    "the binary label on the training leaves: |r| > 0.9 filter -> ReliefF -> pre-symptomatic leaf feature set. "
    "Machine learning only (SVM, random forest, k-NN, PLS-DA) with balanced class weights, because healthy leaves "
    "(288 training) are fewer than latent infected leaves (up to 900), and GroupKFold(3) by plot. Test on each date "
    "(2, 5, 8 DAI): sensitivity, specificity, AUC; earliest day = first DAI on which the predicted probability differs "
    "between latent infected and healthy test leaves (Welch t-test on plot means, p < 0.05). Chen et al. (2023) "
    "detected virus-infected tobacco leaves from hyperspectral data with machine learning before clear symptoms.",
    "LEAF-CANOPY LINK. Leaf spectra resampled to the bands of the UAV cameras; overlap of the leaf and canopy selected "
    "features; the frozen post-symptomatic leaf model applied to UAV spectra; earliest pre-symptomatic day at leaf level "
    "compared with the canopy.",
    "How to present: 'The leaves are split into the same 33 training and 15 test plots as the UAV data and analysed "
    "twice, never pooled: after symptoms for grades, before symptoms for latent infection with a baseline correction.'",
    "\nREFERENCES (full)", *REF])
ns = slide.notes_slide
if ns.notes_placeholder is None and notes_body is not None:
    ns.shapes._spTree.append(copy.deepcopy(notes_body))
ns.notes_text_frame.text = notes

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slide")
