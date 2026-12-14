"""Build a one-slide overall methodology flow chart on the ASD deck's own layout.

Input : base.pptx (the uploaded deck reduced to its slide 4, CONTENT layout)
Output: path given as argv[1]
"""
import sys
from copy import deepcopy
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

OUT = sys.argv[1]

# colours taken from the deck (theme + slide 4)
NAVY = RGBColor(0x1F, 0x38, 0x64)
TEXT = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x59, 0x59, 0x59)
BORDER = RGBColor(0x7F, 0x7F, 0x7F)
ARROW = RGBColor(0x40, 0x40, 0x40)
BLUE = RGBColor(0xE8, 0xF1, 0xFA)
GREEN = RGBColor(0xEA, 0xF5, 0xE4)
PINK = RGBColor(0xF6, 0xE6, 0xF0)
LIGHT = RGBColor(0xF3, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation("base.pptx")
slide = prs.slides[0]

# keep only the title placeholder and the slide-number placeholder
for shp in list(slide.shapes):
    if shp.name.startswith("Slide Number") or (shp.is_placeholder and shp.name == "Text 3"):
        continue
    shp._element.getparent().remove(shp._element)

title = [s for s in slide.shapes if s.name == "Text 3"][0]
title.name = "Title"
title.text_frame.paragraphs[0].runs[0].text = "Overall methodology – flow chart"

S_TITLE, S_BODY, S_REF = 10, 9, 8


def para(tf, runs, first, align=PP_ALIGN.LEFT, space_after=2):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    for text, st in runs:
        r = p.add_run()
        r.text = text
        f = r.font
        f.size = Pt(st.get("size", S_BODY))
        f.bold = st.get("bold", False)
        f.italic = st.get("italic", False)
        f.color.rgb = st.get("color", TEXT)
    return p


def box(name, x, y, w, h, fill, paras, line=BORDER, dash=False, lw=0.75,
        anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    shp.name = name
    shp.adjustments[0] = min(0.5, 0.07 / min(w, h))
    shp.shadow.inherit = False
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = line
    shp.line.width = Pt(lw)
    if dash:
        ln = shp.line._get_or_add_ln()
        d = etree.SubElement(ln, qn("a:prstDash"))
        d.set("val", "dash")
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.04)
    tf.vertical_anchor = anchor
    for i, runs in enumerate(paras):
        para(tf, runs, i == 0, align=align)
    return shp


def T(text):  # box title
    return [(text, {"bold": True, "color": NAVY, "size": S_TITLE})]


def B(*parts):  # body; a part in a tuple ("Label: ", True) is bold
    out = []
    for part in parts:
        if isinstance(part, tuple):
            out.append((part[0], {"bold": True}))
        else:
            out.append((part, {}))
    return out


def R(text):  # reference line
    return [(text, {"italic": True, "color": GREY, "size": S_REF})]


def arrow(name, x1, y1, x2, y2, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                   Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.name = name
    c.line.color.rgb = ARROW
    c.line.width = Pt(1.5)
    if head:
        ln = c.line._get_or_add_ln()
        te = etree.SubElement(ln, qn("a:tailEnd"))
        te.set("type", "triangle")
        te.set("w", "med")
        te.set("len", "med")
    return c


def label(name, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    para(tf, runs, True, align=align, space_after=0)
    return tb


# ---------------------------------------------------------------- column 1
X1, W1 = 0.42, 2.45
box("Input field experiment", X1, 1.10, W1, 1.75, LIGHT, [
    T("Field experiment and leaf data"),
    B("48 plots, ICAR-IARI: block C fungicide-protected (1–12, healthy); "
      "3 unsprayed replications (13–48, natural infection)"),
    B("3 varieties × 4 sowing dates"),
    B("ASD FieldSpec leaf clip, 350–2500 nm; leaves L3, L5, LL; 4 dates, 11 Feb – 13 Mar 2026"),
    B("Grades 0, 1, 3, 5, 7, 9 → ", ("Task A", True), " healthy vs diseased; ",
      ("Task B", True), " six grades"),
    R("(Lv et al., 2023; Bisht et al., 2015)"),
], line=NAVY, lw=1.0)

box("Step 1 leaf table", X1, 2.98, W1, 0.75, BLUE, [
    T("Step 1 · Leaf table and checks"),
    B("2339 spectra → 2255 leaves: 9 off-protocol and 75 duplicate spectra removed; "
      "splice correction at 1000 and 1800 nm"),
])

box("Step 2 split by plot", X1, 3.91, W1, 1.30, BLUE, [
    T("Step 2 · Split by whole plot"),
    B(("Training: ", True), "33 plots, 1571 leaves (networks: 1045 fitting + 526 validation)"),
    B(("Test: ", True), "15 plots (4 healthy + 11 unsprayed), 684 leaves"),
    B("Inner validation: GroupKFold(3) by plot"),
    R("(Roberts et al., 2017; Ma et al., 2026)"),
])

box("Step 3 pre-processing", X1, 5.39, W1, 0.95, BLUE, [
    T("Step 3 · Pre-processing"),
    B("Savitzky–Golay (11 bands, order 2) and first derivative; 400–2400 nm; "
      "5-nm bands (401 + 401)"),
    R("(Savitzky and Golay, 1964; Liu et al., 2026b)"),
])

cx1 = X1 + W1 / 2
arrow("arrow input-S1", cx1, 2.85, cx1, 2.98)
arrow("arrow S1-S2", cx1, 3.73, cx1, 3.91)
arrow("arrow S2-S3", cx1, 5.21, cx1, 5.39)

# bus from step 3 to the feature branches
BUS = 3.08
Y_G1, Y_G3, Y_G4 = 1.625, 4.20, 5.475
arrow("bus S3 out", X1 + W1, 5.865, BUS, 5.865, head=False)
arrow("bus vertical", BUS, Y_G1, BUS, 5.865, head=False)
arrow("bus to S4", BUS, Y_G1, 3.30, Y_G1)
arrow("bus to S5.2", BUS, Y_G3, 3.30, Y_G3)
arrow("bus to descriptive", BUS, Y_G4, 3.30, Y_G4)

# ---------------------------------------------------------------- feature branches
XG, WG = 3.30, 4.54
WS = 1.38
xs = [XG, XG + WS + 0.20, XG + 2 * (WS + 0.20)]
box("Step 4 indices", xs[0], 1.10, WS, 1.05, BLUE, [
    T("Step 4 · Indices"),
    B("48 published indices + REP, Dr, SDr"),
    R("(Apan et al., 2004; Horler et al., 1983)"),
])
box("Step 4.1 continuum removal", xs[1], 1.10, WS, 1.05, BLUE, [
    T("Step 4.1 · Continuum removal"),
    B("21 band-depth parameters, 7 regions"),
    R("(Kokaly and Clark, 1999; Shukla et al., 2023)"),
])
box("Step 5.3 leaf indices", xs[2], 1.10, WS, 1.05, GREEN, [
    T("Step 5.3 · Leaf indices"),
    B("Best NDSI, RSI; WRI = NDSI(780, 830)"),
    R("(Thenkabail et al., 2004; Mahlein et al., 2013)"),
])
for i, xp in enumerate([xs[0] + WS, xs[1] + WS]):
    label(f"plus {i + 1}", xp, 1.10, 0.20, 1.05,
          [("+", {"bold": True, "color": NAVY, "size": 16})], align=PP_ALIGN.CENTER)

arrow("arrow pool-S5.4", XG + WG / 2, 2.15, XG + WG / 2, 2.40)

box("Step 5.4 filter ReliefF", XG, 2.40, WG, 1.00, GREEN, [
    T("Step 5.4 · Redundancy filter + ReliefF → leaf VI"),
    B("Pool of 75 features → |r| or |ρ| > 0.9 filter (relevance: JM for A, |r| for B) → "
      "29 (A) / 31 (B) → ReliefF (k = 10), top 10% → ", ("VI: 3 features per task", True)),
    R("(Lin et al., 2024; Robnik-Šikonja and Kononenko, 2003; Lv et al., 2023)"),
])

box("Step 5.2 optimal wavelengths", XG, 3.65, WG, 1.10, GREEN, [
    T("Step 5.2 · Optimal wavelengths"),
    B("NDSI and RSI R² maps (top 5%) → 6 ranges, 474 reflectance + derivative bands → "
      "SHAP (random forest) top 40% → 190 → CARS–PLS, GroupKFold(3) RMSE → ",
      ("38 optimal wavelengths", True), " (all first derivative)"),
    R("(Ma et al., 2026; Lundberg and Lee, 2017; Li et al., 2009)"),
])

box("Steps 5.1 and 5.7 descriptive", XG, 5.00, WG, 0.95, WHITE, [
    T("Steps 5.1 and 5.7 · Descriptive: all 2255 leaves, nothing selected"),
    B(("5.1 ", True), "mean curves, difference from grade 0 and r with the grade in 13 panels · ",
      ("5.7 ", True), "PCA, t-SNE, UMAP, cosine similarity and SAM"),
    R("(Mahlein et al., 2010; Shukla et al., 2023; Selvaprakash et al., 2026)"),
], dash=True)

# ---------------------------------------------------------------- merge column
XM, WM = 8.12, 1.73
# colour key
key = [
    (BLUE, False, "Data preparation, each leaf on its own"),
    (GREEN, False, "Feature selection, 1571 training leaves"),
    (PINK, False, "Separability, models and test"),
    (WHITE, True, "Descriptive, all leaves"),
]
for i, (fc, dsh, txt) in enumerate(key):
    yy = 1.10 + i * 0.30
    box(f"key swatch {i + 1}", XM, yy + 0.055, 0.26, 0.17, fc, [[("", {})]], dash=dsh)
    label(f"key text {i + 1}", XM + 0.33, yy, WM - 0.33, 0.28,
          [(txt, {"color": TEXT, "size": S_REF})])

box("Step 5.5 DSF", XM, 2.40, WM, 2.35, GREEN, [
    T("Step 5.5 · Disease-specific feature set"),
    B("38 optimal wavelengths + 3 VI = 41 features"),
    B("VIF < 10: highest VIF removed, one at a time"),
    [("DSF: 16 (A) / 15 (B)", {"bold": True, "color": NAVY, "size": 11})],
    B("Raw values joined side by side; z-scored inside each model"),
    R("(Lv et al., 2023; Shafiee et al., 2021)"),
])
arrow("arrow S5.4-S5.5", XG + WG, 2.90, XM, 2.90)
arrow("arrow S5.2-S5.5", XG + WG, Y_G3, XM, Y_G3)

box("Step 5.6 JM", XM, 5.00, WM, 0.95, PINK, [
    T("Step 5.6 · JM distance"),
    B("On the DSF: 6 pairs (A), 15 grade pairs (B)"),
    R("(Mandal et al., 2023)"),
])
arrow("arrow S5.5-S5.6", XM + WM / 2, 4.75, XM + WM / 2, 5.00)

# ---------------------------------------------------------------- models and test
XP, WP = 10.15, 2.77
box("Step 6 models", XP, 1.10, WP, 2.45, PINK, [
    T("Step 6 · Class-balanced leaf models"),
    B(("Machine learning: ", True), "SVM, RF, k-NN, PLS-DA; SFFS, then grid search, "
      "scored by pooled out-of-fold macro-F1 of GroupKFold(3) by plot"),
    B(("Networks: ", True), "DNN-F1; DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto "
      "on 4 × 4 pseudo-images; best validation macro-F1"),
    B(("Imbalance: ", True), "class weights (SVM, RF); oversampling of the training part "
      "(k-NN, PLS-DA); class-weighted loss (networks)"),
    B(("Choice: ", True), "highest inner score, fixed before the test"),
    R("(Pudil et al., 1994; Tian et al., 2021; Ma et al., 2026; Cawley and Talbot, 2010)"),
])
arrow("arrow S5.5-S6", XM + WM, 3.00, XP, 3.00)

box("Step 7 test", XP, 3.80, WP, 1.45, PINK, [
    T("Step 7 · One test on held-out plots"),
    B("684 leaves of 15 plots, predicted once with training constants"),
    B("Macro-F1 (main), BA, MCC; AUC (A); within one grade, QWK, AMAE (B)"),
    B("95% CI from 2000 resamples of whole test plots"),
    R("(Brodersen et al., 2010; Baccianella et al., 2009; Efron and Tibshirani, 1993)"),
])
arrow("arrow S6-S7", XP + WP / 2, 3.55, XP + WP / 2, 3.80)

box("Output chosen models", XP, 5.50, WP, 1.20, NAVY, [
    [("Chosen model of each task (test)", {"bold": True, "color": WHITE, "size": S_TITLE})],
    [("Task A · DNN-F1: ", {"bold": True, "color": WHITE}),
     ("macro-F1 0.830 (0.726–0.888), BA 0.866, AUC 0.938", {"color": WHITE})],
    [("Task B · ResNet18: ", {"bold": True, "color": WHITE}),
     ("macro-F1 0.334 (0.277–0.382), within one grade 0.747, QWK 0.609", {"color": WHITE})],
], line=NAVY)
arrow("arrow S7-output", XP + WP / 2, 5.25, XP + WP / 2, 5.50)

# ---------------------------------------------------------------- rules strip
label("rules", X1, 6.47, 9.43, 0.48, [
    ("Leakage control: ", {"bold": True, "color": NAVY, "size": S_BODY}),
    ("whole plots are split (step 2) before any step that pools leaves, so no test leaf enters "
     "selection, settings or scaling (Roberts et al., 2017). Z-score only inside scale-sensitive "
     "steps, with training-leaf constants. Regression only ranks bands; the final models classify.",
     {"color": GREY, "size": S_BODY}),
], anchor=MSO_ANCHOR.TOP)

# ---------------------------------------------------------------- notes
notes = (
    "PURPOSE – The whole leaf-level methodology on one slide, from the field data to the chosen "
    "model of each task.\n\n"
    "FLOW – Field experiment and leaf data (48 plots; 3 varieties × 4 sowing dates; ASD leaf clip; "
    "grades 0–9) → step 1 leaf table and checks (2339 → 2255 leaves) → step 2 split by whole plot "
    "(33 training plots, 1571 leaves; 15 test plots, 684 leaves) → step 3 pre-processing. From the "
    "pre-processed spectra two branches lead to the feature set: the index branch (step 4 indices "
    "and red edge + step 4.1 continuum removal + step 5.3 leaf indices = 75 features → step 5.4 "
    "redundancy filter and ReliefF → VI, three features per task) and the band branch (step 5.2: "
    "R² maps → SHAP → CARS–PLS → 38 optimal wavelengths). Step 5.5 joins them and removes "
    "collinear features (VIF < 10) → disease-specific feature set (16 features A, 15 B), checked "
    "by the JM distance (step 5.6) → step 6 class-balanced models → step 7 one test on the "
    "684 held-out leaves → chosen model of each task.\n\n"
    "COLOURS – Blue = data preparation (each leaf on its own); green = feature selection on the "
    "1571 training leaves; pink = separability, models and test; dashed = descriptive steps on "
    "all 2255 leaves (step 5.1 response, step 5.7 PCA, t-SNE, UMAP, cosine, SAM), from which "
    "nothing is selected.\n\n"
    "RESULT – Task A: DNN-F1, macro-F1 0.830 (0.726–0.888), BA 0.866, AUC 0.938. Task B: "
    "ResNet18, macro-F1 0.334 (0.277–0.382), within one grade 0.747, QWK 0.609. Intervals from "
    "2000 resamples of whole test plots.\n\n"
    "DETAILS – Each step, its settings and its references are on the step slides of the deck "
    "(slides 3–49)."
)
slide.notes_slide.notes_text_frame.text = notes

prs.save(OUT)
print("saved", OUT)
