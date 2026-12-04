// Full methodology deck: Objectives 1 and 2 on the 4 UAV hyperspectral images of 2025-26 (methodology v3)
const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "White rust: Objectives 1 and 2 on the four UAV hyperspectral images (2025-26), methodology v3";

const THEME = {
  name: "White rust UAV",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A37", lt1: "FFFFFF", dk2: "1F3A5F", lt2: "F2F5F9",
    accent1: "2B5C8A", accent2: "D9822B", accent3: "2E7D4F", accent4: "8B6200",
    accent5: "B23B3B", accent6: "6B7A8F", hlink: "2B5C8A", folHlink: "6B7A8F",
  },
};
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const H = THEME.colors;
const TRAIN_FILL = "D6E4F2", TEST_FILL = "F6D7B5", GREEN_TXT = "2E7D4F";
const BLUE = ["EAF1F8", "8FAFD0", H.accent1], ORANGE = ["FDEBD8", H.accent2, "9A4A00"], RED = ["F8E3E3", H.accent5, H.accent5],
  GREEN = ["E3F1E8", H.accent3, H.accent3], GOLD = ["FFF4D6", H.accent4, H.accent4], GREY = ["F2F2F2", "A0A7B1", "44505F"];

pres.defineSlideMaster({
  title: "TITLE", background: { color: H.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.9, w: 11.7, h: 1.9, fontSize: 36, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 11.7, h: 2.0, fontSize: 18, color: "CADCF0", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SECTION", background: { color: H.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.4, w: 11.7, h: 1.3, fontSize: 34, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 11.7, h: 2.2, fontSize: 17, color: "CADCF0", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  objects: [
    { rect: { x: 0, y: 0, w: 13.33, h: 1.0, fill: { color: H.lt2 } } },
    { line: { x: 0.5, y: 1.0, w: 12.33, h: 0, line: { color: H.dk2, width: 1.25 } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.12, w: 12.33, h: 0.78, fontSize: 26, bold: true, color: C.text2, fontFace: THEME.headFontFace, align: "center", valign: "middle" }, text: "" } },
    { text: { text: "White rust of Indian mustard · UAV hyperspectral camera · 48 plots × 4 dates (2025-26) · machine learning · methodology v3", options: { x: 0.5, y: 7.07, w: 10, h: 0.3, fontSize: 10, color: "8A94A3" } } },
  ],
  slideNumber: { x: 12.4, y: 7.07, w: 0.5, h: 0.3, fontSize: 10, color: "8A94A3" },
});

// ---------- helpers
const tb = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: C.text1, valign: "top", margin: 0.08 }, o));
const card = (s, x, y, w, h, head, body, col, bodySize = 12.5, align = "center") => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: col[0] }, line: { color: col[1], width: 1.25 }, rectRadius: 0.08, objectName: head });
  tb(s, [{ text: head, options: { bold: true, color: col[2], fontSize: Math.max(bodySize + 1.5, 13), breakLine: true } }, { text: body, options: { fontSize: bodySize, color: "1F2A37" } }],
    { x: x + 0.06, y: y + 0.05, w: w - 0.12, h: h - 0.1, align, valign: "middle" });
};
const arrowR = (s, x, y) => s.addShape(pres.shapes.RIGHT_ARROW, { x, y, w: 0.26, h: 0.28, fill: { color: "6B7A8F" }, line: { color: "6B7A8F" } });
const arrowD = (s, x, y, h = 0.35) => s.addShape(pres.shapes.DOWN_ARROW, { x, y, w: 0.3, h, fill: { color: "6B7A8F" }, line: { color: "6B7A8F" } });
const flow = (s, items, y, h, bodySize = 12) => { // items: [head, body, col]
  const n = items.length, gap = 0.3, w = (12.33 - gap * (n - 1)) / n;
  items.forEach((it, i) => { const x = 0.5 + i * (w + gap); card(s, x, y, w, h, it[0], it[1], it[2], bodySize); if (i < n - 1) arrowR(s, x + w + 0.02, y + h / 2 - 0.14); });
};
const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: H.accent1 }, align: "center", valign: "middle" } });
const cell = (t, o = {}) => ({ text: String(t), options: Object.assign({ align: "center", valign: "middle" }, o) });
const L = (t, o = {}) => cell(t, Object.assign({ align: "left" }, o));
const table = (s, rows, o) => s.addTable(rows, Object.assign({ fontSize: 12, border: { type: "solid", color: "C5D3E3", pt: 0.6 }, margin: 0.05 }, o));
const bullets = (items, o = {}) => items.map((t, i) => (typeof t === "string"
  ? { text: t, options: Object.assign({ bullet: true, breakLine: i < items.length - 1 }, o) }
  : { text: t[1], options: Object.assign({ bullet: true, breakLine: i < items.length - 1 }, o) }));
const richBullets = (items) => { const out = []; items.forEach((it, i) => { out.push({ text: it[0] + " ", options: { bold: true, color: H.dk2, bullet: true } }); out.push({ text: it[1], options: { breakLine: i < items.length - 1 } }); }); return out; };
const stepTag = (s, t, x = 0.5, y = 1.15, w = 3.2) => { s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.38, fill: { color: H.accent1 }, line: { color: H.accent1 }, rectRadius: 0.06 }); tb(s, t, { x, y, w, h: 0.38, fontSize: 12.5, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 }); };
const note = (s, t, y = 6.55, color = "6B7A8F") => tb(s, t, { x: 0.5, y, w: 12.33, h: 0.45, fontSize: 12, italic: true, color });
let s;
const content = (sec, title) => { s = pres.addSlide({ masterName: "CONTENT", sectionTitle: sec }); s.addText(title, { placeholder: "title" }); return s; };
const section = (sec, title, body) => { pres.addSection({ title: sec }); s = pres.addSlide({ masterName: "SECTION", sectionTitle: sec }); s.addText(title, { placeholder: "title" }); s.addText(body, { placeholder: "body" }); return s; };

// =====================================================================================  OVERVIEW
pres.addSection({ title: "Overview" });
s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Overview" });
s.addText("Objectives 1 and 2 on the four UAV hyperspectral images of 2025-26", { placeholder: "title" });
s.addText("White rust (Albugo candida) of Indian mustard · Headwall Co-Aligned HP, 483 bands · 48 plots × 4 dates\nThe 2026-27 methodology (v3), adapted to the previous season: hyperspectral camera only, machine-learning models only", { placeholder: "body" });
s.addNotes("Complete analysis plan for the four hyperspectral images of 2025-26 (11 Feb, 24 Feb, 3 Mar, 13 Mar 2026), following methodology v3: Parts B–D, Objective 1 (characterisation and feature selection) and Objective 2 (detection and severity).");

content("Overview", "What this deck covers");
const parts = [
  ["Preparation", "Data, labels, the 7:3 split by whole plots, the single z-score", BLUE],
  ["Parts B–C", "Image processing and about 1055 hyperspectral features per plot and date", GREY],
  ["Objective 1", "How white rust changes the canopy spectrum, which wavelengths, indices and textures carry it, and the disease-specific feature set (DSF-HS)", GREEN],
  ["Objective 2", "Detection (Task A) and severity (Tasks B, C) with four machine-learning models (SVM/SVR, RF, k-NN, PLS) on the hyperspectral feature groups", GOLD],
  ["Reporting", "Test once, metrics with intervals, calendar baseline, results by date and stage, maps", ORANGE],
];
parts.forEach((p, i) => { const y = 1.3 + i * 1.08; card(s, 0.5, y, 2.6, 0.92, p[0], "", p[2], 12); tb(s, p[1], { x: 3.3, y, w: 9.5, h: 0.92, fontSize: 15, valign: "middle" }); });
note(s, "Adapted from v3 for the previous season: one camera (hyperspectral), plot ROIs instead of subplots, 4 post-symptomatic dates, no pre-symptomatic flights.", 6.75);

content("Overview", "Data of the previous season (2025-26)");
const stats = [["48", "plots (5 × 3.5 m)"], ["4", "image dates"], ["192", "plot-date samples"], ["≈ 1055", "HS features per sample"]];
stats.forEach((t, i) => { const x = 0.5 + i * 3.13; s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.25, w: 2.9, h: 1.25, fill: { color: H.lt2 }, line: { color: "C5D3E3" }, rectRadius: 0.08 });
  tb(s, [{ text: t[0], options: { fontSize: 34, bold: true, color: H.accent1, breakLine: true } }, { text: t[1], options: { fontSize: 14, color: "44505F" } }], { x, y: 1.25, w: 2.9, h: 1.25, align: "center", valign: "middle" }); });
tb(s, richBullets([
  ["Design:", "4 sowing dates (D1–D4) × 3 varieties (V1–V3) = 12 treatments; inoculated R1–R3 (plots 13–48) and a healthy block C (plots 1–12)."],
  ["Camera:", "Headwall Co-Aligned HP (VNIR–SWIR), 483 bands 399–2398 nm, pixel about 2.2 cm; reflectance, Savitzky–Golay smoothed, soil and grasses masked (0) in ENVI."],
  ["Plots:", "48 polygons in an ENVI ROI XML (ROI #k = plot k); one sample = one plot on one date."],
  ["Labels:", "plot disease index (DI, %) on each image date (Liu et al., 2024)."],
]), { x: 0.5, y: 2.75, w: 6.3, h: 4.1, fontSize: 13.5, paraSpaceAfter: 6 });
const stF = { V: "E3F0E3", F: "FFF1C9", P: "F3DDD0" };
const sc = (t) => cell(t, { fill: { color: stF[t[0]] || "FFFFFF" } });
table(s, [[hdr("Sowing"), hdr("11 Feb"), hdr("24 Feb"), hdr("3 Mar"), hdr("13 Mar")],
  [cell("D1", { bold: true }), sc("64 · F/V"), sc("77 · F"), sc("84 · P/F"), sc("94 · P")],
  [cell("D2", { bold: true }), sc("55 · V"), sc("68 · F"), sc("75 · F"), sc("85 · P")],
  [cell("D3", { bold: true }), sc("46 · V"), sc("59 · F/V"), sc("66 · F"), sc("76 · P")],
  [cell("D4", { bold: true }), sc("33 · V"), sc("46 · V"), sc("53 · F"), sc("63 · F")]],
  { x: 7.1, y: 2.8, w: 5.7, colW: [1.1, 1.15, 1.15, 1.15, 1.15], rowH: 0.42, fontSize: 12.5 });
tb(s, "Days after sowing · growth stage (V vegetative, F flowering, P pod). Mixed cells: V1 differs from V2–V3 (D1 on 11 Feb: V1 F; D1 on 3 Mar: V1 P; D3 on 24 Feb: V1 F).", { x: 7.1, y: 5.0, w: 5.7, h: 1.2, fontSize: 12, color: "44505F" });
tb(s, "All 4 dates are post-symptomatic: Objectives 1 and 2 only; pre-symptomatic analysis (1.8, Objective 3) is not possible with these images.", { x: 7.1, y: 6.1, w: 5.7, h: 0.9, fontSize: 12.5, bold: true, color: H.accent5 });

content("Overview", "Adapting the 2026-27 methodology to this data set");
table(s, [[hdr("Item"), hdr("Methodology v3 (2026-27)"), hdr("This analysis (2025-26 images)")],
  [L("Cameras", { bold: true }), L("hyperspectral, multispectral, RGB, thermal; 15 sensor sets"), L("hyperspectral only; 7 sets of hyperspectral feature groups (Ma et al., 2026 configurations)")],
  [L("Sample unit", { bold: true }), L("subplot on one date (4 subplots per plot)"), L("plot on one date (48 plot ROIs; DI is a plot value)")],
  [L("Dates", { bold: true }), L("baseline + 3 pre-symptomatic + 10 post-symptomatic"), L("4 post-symptomatic dates (11 Feb – 13 Mar)")],
  [L("Samples", { bold: true }), L("1920 subplot-dates: TRAIN 1320, TEST 600"), L("192 plot-dates: TRAIN 132, TEST 60")],
  [L("Split", { bold: true }), L("33 / 15 plots, Step D1"), L("same rule and the same plot numbers (they satisfy it in the 2025-26 layout)")],
  [L("Calendar covariates", { bold: true }), L("DAI, variety, sowing date, stage"), L("DAS, variety, sowing date, stage")],
  [L("Fusion", { bold: true }), L("between cameras (feature, intermediate, decision level)"), L("between feature groups of one camera (bands, indices, texture): feature and decision level")],
  [L("Models", { bold: true }), L("machine learning + fusion networks (DNN-F1/F2) + DT-EDNet and comparison networks"), L("machine learning only: SVM/SVR, random forest, k-NN, PLS-DA/PLSR")],
  [L("Not done", { bold: true }), L("1.3.3, 1.6.2–1.6.4, 1.6.7, 1.7, 1.8, 2.5 networks, 2.6, Objective 3, Part L, Part N, 2.11"), L("other cameras, physiology, pre-symptomatic, leaves, pot study, farmers' fields; deep networks (too few samples)")]],
  { x: 0.5, y: 1.25, w: 12.33, colW: [2.1, 4.6, 5.63], rowH: 0.5, fontSize: 12 });
note(s, "Everything else – processing, features, selection chain, machine-learning grids, metrics, leakage rules – follows v3 unchanged.", 6.6, H.dk2);

// =====================================================================================  PREPARATION
section("Preparation", "Preparation: labels, split and scaling", "Steps A5, D1–D5 of the methodology");

content("Preparation", "Labels: plot disease index and the three tasks (Step A5)");
tb(s, [
  { text: "DI survey (Liu et al., 2024)", options: { bold: true, color: H.dk2, fontSize: 16, breakLine: true } },
  { text: "Centre and four corners of each plot; 20 uniform plants per point; every fully expanded leaf scored 0, 1, 3, 5, 7, 9 (Bisht et al., 2015).", options: { breakLine: true } },
  { text: "DI = Σ(x × f) / (n × Σf) × 100", options: { bold: true, fontSize: 18, color: H.accent1, breakLine: true } },
  { text: "x = leaf rating, f = number of leaves with that rating, n = 9.", options: { fontSize: 12.5, color: "44505F" } },
], { x: 0.5, y: 1.2, w: 6.2, h: 2.3, fontSize: 13.5, paraSpaceAfter: 4 });
table(s, [[hdr("Plot DI (%)"), hdr("Severity level")], [cell("0"), cell("Healthy")], [cell("1–5"), cell("Very low")], [cell("6–10"), cell("Low")], [cell("11–25"), cell("Moderate")], [cell("26–50"), cell("High")], [cell("> 50"), cell("Very high")]],
  { x: 0.5, y: 3.65, w: 4.2, colW: [1.7, 2.5], rowH: 0.38, fontSize: 12.5 });
card(s, 7.0, 1.25, 5.8, 1.45, "Task A – detection", "healthy (DI = 0) or diseased (DI > 0), from the survey, not from the treatment", BLUE, 13);
card(s, 7.0, 2.85, 5.8, 1.45, "Task B – severity class", "DI severity level; a class with < 5% of the samples is merged with its neighbour and noted", BLUE, 13);
card(s, 7.0, 4.45, 5.8, 1.45, "Task C – severity value", "DI (%) as a number (regression)", BLUE, 13);
tb(s, "Before modelling: table of class counts of Tasks A and B on the training and test plots (Step 2.1).", { x: 4.9, y: 6.15, w: 7.9, h: 0.6, fontSize: 12.5, italic: true, color: "6B7A8F" });

// split map
content("Preparation", "The 7:3 split by whole plots: 33 training and 15 test plots (Step D1)");
const layout = [
  ["D3V3 48", "D1V1 41", "D2V3 40", "D4V3 33", "D3V2 32", "D1V3 25", "D1V1 24", "D3V2 17", "D2V3 16", "D2V1 9", "D2V3 8", "D4V2 1"],
  ["D4V1 47", "D1V2 42", "D2V2 39", "D1V1 34", "D2V1 31", "D4V2 26", "D1V3 23", "D4V2 18", "D3V1 15", "D3V3 10", "D1V1 7", "D2V2 2"],
  ["D4V3 46", "D2V1 43", "D1V3 38", "D2V2 35", "D1V2 30", "D2V3 27", "D2V1 22", "D2V2 19", "D4V1 14", "D3V2 11", "D4V3 6", "D1V3 3"],
  ["D4V2 45", "D3V2 44", "D3V1 37", "D3V1 36", "D3V3 29", "D4V1 28", "D3V3 21", "D4V3 20", "D1V2 13", "D4V1 12", "D1V2 5", "D3V1 4"],
];
const TEST = new Set([1, 4, 5, 8, 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48]);
const gx = 0.7, gw = 0.95, gh = 0.76, rowY = [1.3, 2.36, 3.12, 4.18];
const colX = (c) => gx + c * gw + (c >= 9 ? 0.15 : 0) + (c >= 6 ? 0.1 : 0) + (c >= 3 ? 0.1 : 0);
layout.forEach((row, r) => row.forEach((lab, c) => {
  const [trt, num] = lab.split(" "); const p = +num; const t = TEST.has(p); const x = colX(c);
  s.addShape(pres.shapes.RECTANGLE, { x, y: rowY[r], w: gw, h: gh, fill: { color: t ? TEST_FILL : TRAIN_FILL }, line: { color: t ? H.accent2 : "8FAFD0", width: t ? 2 : 0.75 }, objectName: "plot " + p });
  tb(s, [{ text: trt, options: { fontSize: 12, bold: true, color: p <= 12 ? GREEN_TXT : "1F2A37", breakLine: true } }, { text: "(" + p + ")" + (t ? " TEST" : ""), options: { fontSize: 11, bold: t, color: t ? "9A4A00" : "44505F" } }], { x, y: rowY[r], w: gw, h: gh, align: "center", valign: "middle", margin: 0.02 });
}));
[2.07, 3.89].forEach((y) => tb(s, "CHANNEL", { x: gx, y, w: colX(11) + gw - gx, h: 0.28, fontSize: 10.5, bold: true, align: "center", color: "6B7A8F", margin: 0 }));
[["R1", 0], ["R2", 3], ["R3", 6], ["HEALTHY (C)", 9]].forEach(([t, c]) => { const x = colX(c); s.addShape(pres.shapes.RECTANGLE, { x, y: 5.02, w: 3 * gw, h: 0.34, fill: { color: c === 9 ? H.accent3 : H.accent1 }, line: { color: "FFFFFF" } }); tb(s, t, { x, y: 5.02, w: 3 * gw, h: 0.34, fontSize: 12.5, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 }); });
table(s, [[hdr(""), hdr("Healthy"), hdr("Inoculated"), hdr("Plots"), hdr("Plot-dates")],
  [cell("TRAIN", { bold: true, fill: { color: TRAIN_FILL } }), cell("8"), cell("25"), cell("33", { bold: true }), cell("132", { bold: true })],
  [cell("TEST", { bold: true, fill: { color: TEST_FILL } }), cell("4"), cell("11"), cell("15", { bold: true }), cell("60", { bold: true })]],
  { x: 0.7, y: 5.55, w: 5.6, colW: [1.1, 1.05, 1.25, 1.0, 1.2], rowH: 0.36, fontSize: 12.5 });
tb(s, "Rule: 30% of each block type is test (4 of 12 healthy, 11 of 36 inoculated); TEST holds all 4 sowing dates, 3 varieties and R1–R3; fixed from the design only, before any result. All 4 dates of a plot stay on its side.", { x: 6.6, y: 5.5, w: 6.2, h: 1.3, fontSize: 12.5, color: "44505F" });

content("Preparation", "Validation inside the training plots and the leakage rules (Steps D2, D4, D5)");
["Round 1", "Round 2", "Round 3"].forEach((f, r) => {
  const y = 1.35 + r * 0.72; tb(s, f, { x: 0.5, y, w: 1.1, h: 0.55, fontSize: 13, bold: true, valign: "middle" });
  for (let k = 0; k < 3; k++) { const v = k === r; s.addShape(pres.shapes.RECTANGLE, { x: 1.6 + k * 1.85, y, w: 1.78, h: 0.55, fill: { color: v ? "C9E3D2" : TRAIN_FILL }, line: { color: "FFFFFF", width: 2 } });
    tb(s, v ? "11 plots: score" : "11 plots: fit", { x: 1.6 + k * 1.85, y, w: 1.78, h: 0.55, fontSize: 12.5, bold: v, align: "center", valign: "middle", margin: 0 }); }
});
tb(s, "Machine learning: GroupKFold(3) by plot – 22 plots (88 plot-dates) fit, 11 plots (44) score; settings, SFFS subsets and CARS are chosen by the mean of the 3 rounds.", { x: 0.5, y: 3.55, w: 7.1, h: 0.9, fontSize: 13, color: "44505F" });
tb(s, "Class balance (D4): class_weight = balanced for SVM and RF; models are chosen by macro-F1, so small classes count as much as large ones.", { x: 0.5, y: 4.5, w: 7.1, h: 0.8, fontSize: 13, color: "44505F" });
card(s, 7.9, 1.35, 4.9, 1.6, "1  Whole plots", "a plot (all its dates) is never on both sides of any division", BLUE, 13);
card(s, 7.9, 3.1, 4.9, 1.6, "2  Learned on TRAIN only", "selected features, z-score constants, index wavelengths, TTFI formula, fitted models", BLUE, 13);
card(s, 7.9, 4.85, 4.9, 1.6, "3  Test used once", "all models frozen before the 15 test plots are predicted", ORANGE, 13);

content("Preparation", "Normalisation: physical, formulas, then one z-score (Step D3)");
flow(s, [["1 Physical", "reflectance (white reference, ENVI); SG smoothing", GREY],
  ["2 Formulas", "first derivative, red edge, continuum removal, indices, NDSI/RSI, WRI, texture, TTFI – on unscaled reflectance", GREY],
  ["3 Split", "33 TRAIN / 15 TEST plots", ORANGE],
  ["4 One z-score", "z = (x − mean_TRAIN) / SD_TRAIN for every feature; constants stored", BLUE],
  ["5 Use", "all selection, fusion and models read these z-scores; nothing is scaled again", GREEN]], 1.35, 2.1, 12);
table(s, [[hdr("Step"), hdr("Input"), hdr("Scaling inside the step")],
  [L("R² maps, best NDSI/RSI, WRI, indices, CR, TTFI search"), L("unscaled reflectance / texture values"), L("none (indices are defined on physical units)")],
  [L("SHAP-CARS, |r| filter, ReliefF, mRMR, VIF"), L("z-scores of TRAIN"), L("none (PLS in CARS with scale = False)")],
  [L("SFFS, SVM/SVR, k-NN, PLS-DA/PLSR, RF, stacking"), L("z-scores; TEST with the stored TRAIN constants"), L("no scaler inside the model pipeline")]],
  { x: 0.5, y: 3.8, w: 12.33, colW: [4.6, 3.9, 3.83], rowH: 0.55, fontSize: 12.5 });
note(s, "A ratio of z-scores has no physical meaning, so indices are always computed before the z-score (Feng et al., 2020; Hastie et al., 2009).", 6.2);

// =====================================================================================  PARTS B–C
section("Parts B–C", "Parts B–C: image processing and features", "Steps B3–B13 and C1–C3 of the methodology, for the hyperspectral camera");

content("Parts B–C", "Image processing of each date (Steps B3–B13)");
table(s, [[hdr("Step"), hdr("What"), hdr("Status for the 2025-26 images")],
  [cell("B3"), L("band subset 613 → 483 (399–2398 nm; 900–915, 1335–1460, 1785–1965, 2400–2500 nm removed)"), L("done in ENVI (483-band subset)", { color: GREEN_TXT, bold: true })],
  [cell("B4"), L("Savitzky–Golay smoothing, width 5, order 2"), L("done in ENVI (_rd_smt)", { color: GREEN_TXT, bold: true })],
  [cell("B5–B6"), L("projection / clipping; co-registration of the dates"), L("geographic WGS-84 subsets; ROIs in the same system", { color: GREEN_TXT, bold: true })],
  [cell("B7"), L("plot boundaries"), L("48 plot polygons, ENVI ROI XML", { color: GREEN_TXT, bold: true })],
  [cell("B8–B11"), L("crop mask: NDVI(R898, R684) > 0.6 × SAM mustard, eroded 1 px"), L("soil and grasses masked to 0 in ENVI; zero pixels excluded", { color: GREEN_TXT, bold: true })],
  [cell("B12"), L("SMACC endmember check"), L("optional, description only")],
  [cell("B13"), L("mean spectrum of the crop pixels of each plot (flowers kept)"), L("in the feature code (Part C)", { color: H.accent1, bold: true })]],
  { x: 0.5, y: 1.25, w: 12.33, colW: [1.2, 6.3, 4.83], rowH: 0.56, fontSize: 12.5 });
note(s, "Same steps and settings on all 4 dates, so that features are comparable between dates.", 6.0);

content("Parts B–C", "Hyperspectral features of every plot and date: about 1055 (Steps C1–C3)");
table(s, [[hdr("Group"), hdr("Step"), hdr("Count"), hdr("Definition")],
  [L("Reflectance", { bold: true }), cell("C1"), cell("483"), L("mean of the crop pixels; native bands (no binning)")],
  [L("First derivative", { bold: true }), cell("C1"), cell("483"), L("[R(λi+1) − R(λi−1)] / (λi+1 − λi−1) within each segment; none within 10 nm of a removed region")],
  [L("Red-edge parameters", { bold: true }), cell("C1"), cell("3"), L("REP (λ of max FD, 680–760 nm), Dr (max FD), SDr (sum of FD)")],
  [L("Continuum removal", { bold: true }), cell("C1.1"), cell("12"), L("400–560, 561–750, 930–1100, 1110–1330 nm × (max band depth, its λ, area); CR spectrum kept for 1.1.4")],
  [L("Published indices", { bold: true }), cell("C2"), cell("48"), L("39 base (greenness, pigments, stress, water) + 9 SWIR disease indices (DWSI, NDWI, MSI, NDII, RBI …)")],
  [L("Texture", { bold: true }), cell("C3"), cell("24"), L("GLCM of PC1–PC3: 3 × 3, d = 1, 4 directions, 64 levels; 8 measures (Ma et al., 2026)")],
  [L("Data-driven (Obj. 1)", { bold: true }), cell("1.3, 1.5"), cell("+4"), L("best NDSI, best RSI, WRI, TTFI – defined on the training plots")]],
  { x: 0.5, y: 1.25, w: 12.33, colW: [2.4, 0.9, 0.9, 8.13], rowH: 0.56, fontSize: 12.5 });
note(s, "Output: one table, 192 rows (plot × date) × about 1055 feature columns + plot, date, DAS, stage, variety, sowing date, block, DI, split.", 5.95, H.dk2);

content("Parts B–C", "Texture of each plot (Step C3; Ma et al., 2026) – already coded");
flow(s, [["Plot pixels", "non-zero pixels inside the polygon (soil and grasses already 0)", GREY],
  ["PCA", "PC1–PC3; one set of loadings for all 4 dates", GREY],
  ["64 grey levels", "one fixed range (0.1–99.9 percentile) for all dates", GREY],
  ["GLCM", "3 × 3, d = 1, 0/45/90/135°, symmetric; crop–crop pairs of one plot", BLUE],
  ["24 features", "8 measures × PC1–PC3, averaged over the plot", BLUE]], 1.35, 1.75, 12);
table(s, [[hdr("Measure"), hdr("Formula"), hdr("Measure"), hdr("Formula")],
  [L("Mean"), cell("Σ i P(i,j)"), L("Dissimilarity"), cell("Σ |i − j| P")], [L("Variance"), cell("Σ (i − μ)² P"), L("Entropy"), cell("− Σ P ln P")],
  [L("Homogeneity"), cell("Σ P / (1 + (i − j)²)"), L("Second moment"), cell("Σ P²")], [L("Contrast"), cell("Σ (i − j)² P"), L("Correlation"), cell("Σ (i − μ)(j − μ) P / σ²")]],
  { x: 0.5, y: 3.4, w: 8.0, colW: [1.8, 2.2, 1.8, 2.2], rowH: 0.45, fontSize: 12.5 });
card(s, 8.8, 3.4, 4.0, 2.25, "Code", "Cells 1–8 → texture_features_per_plot_<date>.csv and pca_model.npz (reused for the other three dates)", GREEN, 12.5);
note(s, "Why PCA first: GLCM of 483 bands would give 3864 near-identical features; 3 PC images keep most of the variance (Ma et al., 2026; Guo et al., 2021).", 5.95);

// =====================================================================================  OBJECTIVE 1
section("Objective 1", "Objective 1 – Characterise white rust with the hyperspectral camera", "How does the canopy spectrum respond, and which wavelengths, indices and textures carry the disease signal?\nActivities 1.1–1.6 and 1.9.1 · selection on the 33 training plots only");

content("Objective 1", "Objective 1 at a glance");
const o1 = [["1.1 Response", "class curves, r with DI, response by stage, continuum removal", GREY, "all plots (descriptive)"],
  ["1.2 Wavelengths", "NDSI/RSI R² maps → effective ranges → SHAP-CARS → OW", GREEN, "TRAIN"],
  ["1.3 New indices", "best NDSI, best RSI, White Rust Index (WRI)", GREEN, "TRAIN"],
  ["1.4 Index selection", "66 indices → |r| > 0.9 filter → ReliefF top 5 = VI", GREEN, "TRAIN"],
  ["1.5 Texture", "24 → |r| > 0.9 → mRMR TF1–TF6 → TTFI", GREEN, "TRAIN"],
  ["1.6 DSF-HS", "OW + VI + TF + TTFI → VIF < 10; stability by stage", GOLD, "TRAIN"]];
o1.forEach((b, i) => { const col = i % 3, row = Math.floor(i / 3); const x = 0.5 + col * 4.2, y = 1.3 + row * 2.45;
  card(s, x, y, 3.95, 1.75, b[0], b[1], b[2], 13); tb(s, "uses: " + b[3], { x, y: y + 1.78, w: 3.95, h: 0.35, fontSize: 11.5, italic: true, align: "center", color: b[3] === "TRAIN" ? H.accent1 : "6B7A8F" }); });
note(s, "Plus 1.9.1 disease progress over the 4 dates (and 1.9.2 weather if station data exist). Outputs: OW, VI, TF1–TF6, TTFI and the DSF-HS of each task (A, B, C).", 6.25, H.dk2);

content("Objective 1", "Activity 1.1 – How white rust changes the canopy spectrum (descriptive)");
card(s, 0.5, 1.25, 6.05, 1.65, "1.1.1 Class curves", "mean ± SD reflectance and first derivative of each DI class; % difference from class 0", BLUE, 12.5);
card(s, 6.78, 1.25, 6.05, 1.65, "1.1.2 Correlation with DI", "Pearson r of every band, derivative band and feature with DI; r–wavelength curves; 10 strongest", BLUE, 12.5);
card(s, 0.5, 3.05, 6.05, 1.65, "1.1.3 Response by stratum", "mean DI by variety × sowing date × date; class curves within V, F and P stages", BLUE, 12.5);
card(s, 6.78, 3.05, 6.05, 1.65, "1.1.4 Continuum removal", "CR spectra by DI class; sensitive regions = consecutive bands with |r| > 0.65, p < 0.01; compared with R and FD", BLUE, 12.5);
tb(s, richBullets([["Samples:", "all 192 plot-dates; descriptive only – nothing here decides a model input."],
  ["Expected:", "lower green and NIR, higher red, blue shift of the red edge and deeper water features with DI; white pustules and stagheads raise visible reflectance (Shukla et al., 2023)."],
  ["Flowering:", "yellow flowers change 500–650 nm; curves are drawn within each stage so flowers are not read as disease."]]),
  { x: 0.5, y: 4.9, w: 12.33, h: 1.9, fontSize: 13, paraSpaceAfter: 5 });

content("Objective 1", "Activity 1.2 – Effective ranges and optimal wavelengths (Steps 1.2.1–1.2.2)");
flow(s, [["NDSI and RSI maps", "every pair of 242 bands (every 2nd): about 29 000 pairs per index; R² with DI", GREEN],
  ["Effective ranges", "bands in pairs with R² > 0.5 in both maps (else top 5% of each map)", GREEN],
  ["SHAP", "RF (500 trees) on the R and FD bands of the ranges; keep the top 40% by mean |SHAP|", GREEN],
  ["CARS", "PLS (MCCV 50 divisions by plot chooses 1–15 components); 50 iterations; lowest GroupKFold RMSE", GREEN],
  ["OW", "10–15 optimal wavelengths, labelled Rλ or FDλ", GOLD]], 1.35, 2.25, 12);
tb(s, richBullets([["Data:", "132 training plot-dates; maps on unscaled reflectance, SHAP-CARS on the TRAIN z-scores (R and FD differ by about 100 times)."],
  ["Seeds:", "random forest and CARS with seed 42; CARS folds = the GroupKFold(3) folds of Step D2."],
  ["Figures:", "the two R² maps with the effective ranges; SHAP bar chart; CARS RMSE curve; OW marked on the mean spectra."]]),
  { x: 0.5, y: 3.9, w: 12.33, h: 2.4, fontSize: 13.5, paraSpaceAfter: 6 });
note(s, "Ma et al. (2026) found effective ranges 455–503, 520–661 and 702–1000 nm and 12 SHAP-CARS bands for rice blast – a comparison, not a target.", 6.4);

content("Objective 1", "Activity 1.3 – Data-driven indices: best NDSI, best RSI and the White Rust Index");
card(s, 0.5, 1.3, 6.05, 2.1, "1.3.1 Best NDSI and RSI", "highest-R² pairs of the TRAIN maps (bands ≥ 10 nm apart); fixed, then computed at full resolution for all plots", GREEN, 13);
card(s, 6.78, 1.3, 6.05, 2.1, "1.3.2 White Rust Index", "WRI = NDSI(λ1, λ2) + w × Rλ3; λ at 6-nm steps inside the effective ranges; λ1, λ2 ≥ 50 nm apart; w ∈ {−1, −0.5, 0, 0.5, 1}", GOLD, 13);
tb(s, richBullets([["Score of a WRI candidate:", "|r| with DI and the balanced accuracy of healthy vs diseased with one threshold, on TRAIN."],
  ["Second search:", "repeat with SWIR bands for λ3 and keep the better formula."],
  ["Test plots:", "receive the fixed bands and weight only; their r is reported, never used to choose."],
  ["Output:", "NDSI_best, RSI_best and WRI join the index group of Activity 1.4."]]),
  { x: 0.5, y: 3.65, w: 12.33, h: 2.8, fontSize: 13.5, paraSpaceAfter: 6 });

content("Objective 1", "Activity 1.4 – Index selection: |r| > 0.9 filter and ReliefF (Steps 1.4.1–1.4.2)");
flow(s, [["Index pool (66)", "48 published + 3 red-edge + 12 continuum-removal + NDSI_best, RSI_best, WRI", GREY],
  ["Relevance", "|r| with DI (Tasks B, C); Jeffries–Matusita distance healthy vs diseased (Task A)", BLUE],
  ["|r| > 0.9 filter", "greedy: keep the most relevant, drop indices with Pearson or Spearman |r| > 0.9 to it; repeat", RED],
  ["ReliefF / RReliefF", "k = 10 neighbours; classes (A, B) or DI (C)", GREEN],
  ["VI", "top 5 indices per task", GOLD]], 1.35, 2.2, 12);
tb(s, richBullets([["Data:", "TRAIN plot-dates with all 4 dates pooled; ReliefF reads the TRAIN z-scores and divides by the feature range itself."],
  ["Per task:", "the filter and ranking are repeated for Tasks A, B and C, so each task has its own VI."],
  ["Record:", "the kept/removed table (which index removed which) – it explains the choice to the committee."]]),
  { x: 0.5, y: 3.85, w: 12.33, h: 2.3, fontSize: 13.5, paraSpaceAfter: 6 });
note(s, "References: Nitu et al. (2025) for |r| > 0.9; Lin et al. (2024) for the greedy order; Kononenko (1994) and Robnik-Šikonja and Kononenko (2003) for ReliefF.", 6.3);

content("Objective 1", "Activity 1.5 – Texture: mRMR and the Tri-band Texture Fusion Index");
flow(s, [["24 texture features", "GLCM of PC1–PC3 (Step C3)", GREY],
  ["|r| > 0.9 filter", "greedy by |r| with DI", RED],
  ["mRMR", "MI with DI minus mean MI with those kept → TF1–TF6", GREEN],
  ["TTFI search", "120 ordered triplets × 3 formulas = 360; highest TRAIN |r| with DI", GOLD]], 1.35, 1.75, 12.5);
[["TTFI1", "(TFa + TFb) / TFc"], ["TTFI2", "TFa × TFb / TFc"], ["TTFI3", "TFa × (TFa + TFb) / (TFb + TFc)"]].forEach(([n, f], i) => {
  const x = 0.5 + i * 4.18; s.addShape(pres.shapes.RECTANGLE, { x, y: 3.35, w: 3.97, h: 0.42, fill: { color: H.accent4 }, line: { color: H.accent4 } });
  tb(s, n, { x, y: 3.35, w: 3.97, h: 0.42, fontSize: 15, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  s.addShape(pres.shapes.RECTANGLE, { x, y: 3.77, w: 3.97, h: 0.55, fill: { color: "FFF4D6" }, line: { color: H.accent4 } });
  tb(s, f, { x, y: 3.77, w: 3.97, h: 0.55, fontSize: 15, align: "center", valign: "middle", margin: 0 }); });
tb(s, richBullets([["Values:", "the TTFI is computed from the unscaled texture values; then z-scored with the TRAIN constants like every feature."],
  ["Code:", "Cells 9–16 (split, z-score, filter, mRMR, TTFI) – run once on all 4 dates together (132 TRAIN plot-dates)."],
  ["Ma et al. (2026):", "mRMR kept PC2/PC3 mean, dissimilarity, contrast, variance, homogeneity; TTFI3 had |r| = 0.75."]]),
  { x: 0.5, y: 4.55, w: 12.33, h: 2.3, fontSize: 13.5, paraSpaceAfter: 6 });

content("Objective 1", "Activity 1.6 – The disease-specific feature set of the hyperspectral camera");
flow(s, [["OW", "10–15 bands (1.2)", GREEN], ["VI", "5 indices (1.4)", GREEN], ["TF + TTFI", "6 textures + 1 index (1.5)", GREEN],
  ["Pool ≈ 27", "per task A, B, C", GREY], ["VIF < 10", "drop the largest VIF one at a time", BLUE], ["DSF-HS", "per task", GOLD]], 1.35, 1.5, 12.5);
card(s, 0.5, 3.15, 6.05, 2.0, "1.6.5 VIF", "VIFj = 1 / (1 − Rj²) from regressing feature j on the other candidates (TRAIN); repeat until all VIF < 10; record the group of every survivor", BLUE, 13);
card(s, 6.78, 3.15, 6.05, 2.0, "1.6.6 Stability by stage", "within V, F and P: t-test healthy vs diseased and r with DI for each DSF feature; stable = significant with the same sign in all stages", BLUE, 13);
note(s, "Output: DSF-HS(A), DSF-HS(B), DSF-HS(C) – fixed here and used unchanged as model inputs in Objective 2. Steps 1.6.2–1.6.4 and 1.6.7 (other cameras) are not applicable.", 5.45, H.dk2);

content("Objective 1", "Activity 1.9.1 – Disease progress over the four dates");
table(s, [[hdr("Variable"), hdr("Definition (per plot and per treatment group)")],
  [L("First appearance", { bold: true }), L("crop age (DAS) at the first date with DI > 0")],
  [L("Highest DI", { bold: true }), L("highest DI of the 4 dates and the crop age at which it occurred")],
  [L("AUDPC", { bold: true }), L("Σ [(DIi + DIi+1) / 2] × (ti+1 − ti) over the 4 dates (trapezoid rule; 11 Feb → 13 Mar)")],
  [L("Apparent infection rate", { bold: true }), L("r = [ln(x2/(1 − x2)) − ln(x1/(1 − x1))] / (t2 − t1), x = DI/100 (x = 0 → 0.001); 3 intervals")],
  [L("Increase", { bold: true }), L("ΔDI = DI(t2) − DI(t1)")]],
  { x: 0.5, y: 1.3, w: 12.33, colW: [3.0, 9.33], rowH: 0.55, fontSize: 13 });
tb(s, richBullets([["Use:", "describe the epidemic by variety and sowing date (descriptive, all plots); explains why severity differs between sowings."],
  ["Weather (1.9.2, optional):", "if station data of Feb–Mar 2026 exist, relate the rate of each interval to the 7-day and 10–16-day windows – descriptive, one season, 3 intervals only."]]),
  { x: 0.5, y: 4.85, w: 12.33, h: 1.8, fontSize: 13.5, paraSpaceAfter: 6 });

// =====================================================================================  OBJECTIVE 2
section("Objective 2", "Objective 2 – Detect white rust and grade its severity", "Which hyperspectral feature groups and machine-learning models detect white rust (Task A) and grade it (Tasks B, C) best on new plots?\nSteps 2.1–2.4, 2.5.1, 2.7–2.10 · machine learning only · fitted on 33 training plots, tested once on 15 test plots");

content("Objective 2", "Objective 2 at a glance");
flow(s, [["Inputs", "DSF-HS and the feature groups of Objective 1 (z-scores)", GREY],
  ["Feature sets", "7 sets of HS feature groups (2.1)", BLUE],
  ["SFFS", "≤ 15 features, GroupKFold(3) (2.3)", BLUE],
  ["Models", "SVM/SVR, RF, k-NN, PLS-DA/PLSR; tuned and refitted (2.4)", BLUE],
  ["Fusion", "feature level (2.2) and decision level: voting, stacking (2.5.1)", GOLD]], 1.35, 1.9, 12.5);
arrowD(s, 6.5, 3.35);
flow(s, [["Test once", "15 test plots, 60 plot-dates (2.7)", ORANGE],
  ["Compare", "sets, models, fusion gain, ablation, SHAP (2.8)", GREY],
  ["Calendar baseline", "M0 calendar vs M1 sensor vs M2 both (2.9)", GREY],
  ["Strata and maps", "by date, stage, variety, sowing; plot maps (2.10)", GREY]], 3.85, 1.75, 12.5);
note(s, "Three tasks: A healthy vs diseased · B DI severity class · C DI (%). Every choice is made on the training plots; the test plots are predicted once, after all models are frozen.", 5.9, H.dk2);

content("Objective 2", "Step 2.1 – Seven feature sets of the hyperspectral camera (in place of the 15 sensor sets)");
table(s, [[hdr("Set"), hdr("Features"), hdr("Type"), hdr("Source")],
  [cell("H1", { bold: true }), L("OW – optimal wavelengths (R and FD bands)"), cell("single group"), L("1.2.2")],
  [cell("H2", { bold: true }), L("VI – selected indices (published, red edge, CR, NDSI, RSI, WRI)"), cell("single group"), L("1.4.2")],
  [cell("H3", { bold: true }), L("TF1–TF6 + TTFI – texture"), cell("single group"), L("1.5")],
  [cell("H4", { bold: true }), L("OW + VI"), cell("fused"), L("Ma et al. (2026)")],
  [cell("H5", { bold: true }), L("OW + TTFI"), cell("fused"), L("Ma et al. (2026)")],
  [cell("H6", { bold: true }), L("OW + VI + TTFI"), cell("fused"), L("Ma et al. (2026)")],
  [cell("H7", { bold: true }), L("DSF-HS – all groups after VIF < 10"), cell("fused"), L("1.6.5")]],
  { x: 0.5, y: 1.3, w: 8.3, colW: [0.8, 4.6, 1.4, 1.5], rowH: 0.52, fontSize: 12.5 });
card(s, 9.1, 1.3, 3.73, 1.9, "Why groups", "with one camera, fusion means joining spectral bands, indices and texture – the configurations of Ma et al. (2026)", BLUE, 12.5);
card(s, 9.1, 3.4, 3.73, 1.9, "Fusion gain", "metric of a fused set (H4–H7) − metric of the best single group it contains (H1–H3)", GOLD, 12.5);
note(s, "Each set × task × model is run with the same folds, grids and test plots; class counts of Tasks A and B are tabulated for TRAIN and TEST first.", 5.65);

content("Objective 2", "Steps 2.2–2.4 – Feature-level fusion, SFFS and the machine-learning models");
flow(s, [["2.2 Join", "z-score columns of the groups of a set; VIF < 10 again on TRAIN", BLUE],
  ["2.3 SFFS", "add the best feature, try to drop one; ≤ 15 features; macro-F1 (A, B) or −RMSE (C)", BLUE],
  ["2.4 Grid search", "same GroupKFold(3) folds", BLUE],
  ["Refit", "all 33 TRAIN plots (132)", BLUE], ["Freeze", "model, subset, constants", ORANGE]], 1.35, 1.75, 12);
table(s, [[hdr("Model"), hdr("Tasks A / B"), hdr("Task C"), hdr("Grid")],
  [L("Support vector machine", { bold: true }), cell("SVM (RBF)"), cell("SVR (RBF)"), L("C ∈ {0.1, 1, 10, 100}; γ ∈ {0.001, 0.01, 0.1, scale}; ε ∈ {0.1, 0.5}")],
  [L("Random forest", { bold: true }), cell("classifier"), cell("regressor"), L("500 trees; max_features ∈ {sqrt, 0.3}; min_samples_leaf ∈ {1, 3, 5}")],
  [L("k-nearest neighbours", { bold: true }), cell("k-NN"), cell("k-NN"), L("k ∈ {3, 5, 7, 9, 11}; uniform or distance weights")],
  [L("Partial least squares", { bold: true }), cell("PLS-DA"), cell("PLSR"), L("1–15 components; scale = False")]],
  { x: 0.5, y: 3.35, w: 12.33, colW: [2.6, 1.5, 1.5, 6.73], rowH: 0.5, fontSize: 12.5 });
note(s, "SFFS stability (best model of each task): repeat over 100 random GroupKFold(3) divisions of the training plots and report how often each feature is chosen.", 6.0);

content("Objective 2", "Step 2.5.1 – Decision-level fusion of the machine-learning models");
card(s, 0.5, 1.3, 4.0, 2.4, "Level 1: one model per group", "best tuned model of Step 2.4 on H1 (OW), H2 (VI) and H3 (texture) separately", BLUE, 12.5);
card(s, 4.67, 1.3, 4.0, 2.4, "Voting (Tasks A, B)", "majority vote of the 3 predicted classes, or soft vote = mean of the class probabilities (SVM with probability = True)", GOLD, 12.5);
card(s, 8.83, 1.3, 4.0, 2.4, "Stacking (A, B, C)", "level 2 = logistic regression (A, B) or ridge regression (C) on the out-of-fold predictions of the 3 group models", GOLD, 12.5);
tb(s, richBullets([["Out-of-fold:", "level-2 inputs come from the GroupKFold(3) rounds, so each training plot is predicted by a model that did not see it; Task C uses the mean or stacking of the 3 DI predictions."],
  ["Refit:", "group models refitted on all 33 training plots; level-2 weights fixed; then the test plots once."],
  ["Compare:", "feature-level fusion (H4–H7 in one model, Step 2.4) against decision-level fusion on the same test plots; fusion gain against the best single group."],
  ["Not used:", "fusion networks (DNN-F1, DNN-F2) and pseudo-image networks (DT-EDNet, Step 2.6) – 132 training plot-dates are too few; machine learning only."]]),
  { x: 0.5, y: 3.95, w: 12.33, h: 2.8, fontSize: 13.5, paraSpaceAfter: 6 });

content("Objective 2", "Step 2.7 – Test metrics (15 test plots, 60 plot-dates, used once)");
card(s, 0.5, 1.3, 4.0, 2.9, "Tasks A and B", "confusion matrix, OA, Cohen's κ, precision, recall, F1 per class, macro recall and F1, balanced accuracy; Task A also sensitivity, specificity, AUC", BLUE, 12.5);
card(s, 4.67, 1.3, 4.0, 2.9, "Task B extra", "accuracy within one class and quadratic weighted kappa, wij = (i − j)² / (K − 1)², because neighbouring DI classes overlap", BLUE, 12.5);
card(s, 8.83, 1.3, 4.0, 2.9, "Task C", "R², RMSE and RPD = SD / RMSE of DI (%)", BLUE, 13);
tb(s, richBullets([["Uncertainty:", "95% intervals of every test metric from 2000 bootstrap resamples of whole test plots (Efron and Tibshirani, 1993)."],
  ["Beside each test score:", "the GroupKFold score of the training plots – a large gap shows over-fitting."],
  ["Saved:", "predictions of every test plot-date with model, feature set and task, for the maps of Step 2.10."]]),
  { x: 0.5, y: 4.45, w: 12.33, h: 2.2, fontSize: 13.5, paraSpaceAfter: 6 });

content("Objective 2", "Step 2.8 – Comparison, fusion gain, ablation and SHAP");
table(s, [[hdr("Analysis"), hdr("How")],
  [L("Ranking", { bold: true }), L("all feature set × model results per task, by macro-F1 (A, B) or R² (C), with intervals")],
  [L("Fusion gain", { bold: true }), L("metric(H4–H7) − metric(best of the single groups it contains); interval by plot bootstrap")],
  [L("Drop-one-group ablation", { bold: true }), L("for H7 (DSF-HS): remove OW, VI or texture in turn and record the loss of the best model")],
  [L("Model comparison", { bold: true }), L("SVM/SVR vs RF vs k-NN vs PLS on the same feature set; paired difference with a plot-bootstrap interval")],
  [L("SHAP", { bold: true }), L("SHAP values of the best ML model of each task: which wavelengths, indices and textures drive the prediction")]],
  { x: 0.5, y: 1.3, w: 12.33, colW: [3.2, 9.13], rowH: 0.62, fontSize: 13 });
note(s, "Expected from the literature: texture adds most at higher severity and later dates; indices and red edge carry the early, low-severity signal (Guo et al., 2021; Ma et al., 2026).", 5.4);

content("Objective 2", "Step 2.9 – What the camera adds to the calendar and the crop");
flow(s, [["M0 calendar", "random forest on DAS, growth stage, variety, sowing date (one-hot) – no sensor", GREY],
  ["M1 sensor", "best HS model of the task (Step 2.8), refitted on the inoculated TRAIN plots", BLUE],
  ["M2 both", "M1 model type on HS features + covariates; SFFS and grid repeated", GOLD]], 1.35, 1.85, 13);
table(s, [[hdr("Result"), hdr("Meaning")],
  [L("ΔS = M1 − M0", { bold: true }), L("what the hyperspectral camera adds to the calendar and crop (95% interval by plot bootstrap)")],
  [L("ΔC = M2 − M1", { bold: true }), L("what the calendar and crop add to the camera")],
  [L("Within-date metrics", { bold: true }), L("M1 within each of the 4 dates – DAS and stage are fixed within a date, so M0 cannot rank plots there")],
  [L("Leave-one-date-out", { bold: true }), L("refit M0 and M1 without one date, predict that date on the test plots; for all 4 dates")]],
  { x: 0.5, y: 3.5, w: 12.33, colW: [3.0, 9.33], rowH: 0.52, fontSize: 13 });
note(s, "Samples: inoculated plots only (25 TRAIN, 11 TEST). The camera adds information if ΔS > 0 with its interval above 0 and the within-date metrics are above chance.", 6.2, H.dk2);

content("Objective 2", "Step 2.10 – Results by stratum and severity maps");
card(s, 0.5, 1.3, 6.05, 2.4, "By stratum", "macro-F1 and R² of the best models on the test plots by date (11 Feb, 24 Feb, 3 Mar, 13 Mar), growth stage (V, F, P), variety and sowing date", BLUE, 13);
card(s, 6.78, 1.3, 6.05, 2.4, "Maps", "predicted DI class and DI of every plot on the field layout for each date; error maps of the test plots", BLUE, 13);
tb(s, richBullets([["Why by stage:", "flowering and pod formation change texture and visible reflectance; a model that works only at one stage is reported as such."],
  ["Why by date:", "shows whether detection holds at the lowest severities (first date) and how errors change as the epidemic grows."],
  ["Small strata:", "15 test plots split into strata are few – give counts with every stratum metric."]]),
  { x: 0.5, y: 4.0, w: 12.33, h: 2.4, fontSize: 13.5, paraSpaceAfter: 6 });

// =====================================================================================  WRAP-UP
section("Plan", "Sample sizes, caveats and the work plan", "What can and cannot be concluded from one season of four images");

content("Plan", "Sample sizes and caveats");
table(s, [[hdr("Division"), hdr("Plots"), hdr("Plot-dates"), hdr("Used for")],
  [L("TRAIN"), cell("33"), cell("132"), L("all selection, tuning, fitting")],
  [L("  GroupKFold round: fit / score"), cell("22 / 11"), cell("88 / 44"), L("SFFS, grids, CARS")],
  [L("TEST"), cell("15"), cell("60"), L("final metrics, once")],
  [L("Calendar baseline (inoculated only)"), cell("25 / 11"), cell("100 / 44"), L("M0, M1, M2")]],
  { x: 0.5, y: 1.3, w: 7.6, colW: [3.3, 1.2, 1.4, 1.7], rowH: 0.5, fontSize: 12.5 });
tb(s, richBullets([["One season:", "the result shows what works on new plots of the same field and year; the 2026-27 season is the real test."],
  ["Few samples:", "132 training plot-dates for ≈ 1055 features – hence the strict selection chain, SFFS ≤ 15 and machine-learning models only (no deep networks)."],
  ["Plot level:", "DI is one value per plot; subplot ROIs would give more samples only if DI was recorded per sampling point."],
  ["Healthy plots:", "Task A uses the survey DI; healthy-block plots with natural infection are diseased."],
  ["Confounding:", "sowing date, stage and DI change together – hence Step 2.9 and results by stage."]]),
  { x: 8.35, y: 1.3, w: 4.48, h: 5.6, fontSize: 12.5, paraSpaceAfter: 5 });

content("Plan", "Work plan and code");
table(s, [[hdr("#"), hdr("Work"), hdr("Code / status")],
  [cell("1"), L("Texture of the 4 images (one PCA for all dates)"), L("Cells 1–8 – ready", { color: GREEN_TXT, bold: true })],
  [cell("2"), L("Spectral features: mean spectrum, FD, red edge, CR, 48 indices of each plot and date"), L("extract_hs_features.py – needs the ROI XML reader of the texture cells", { color: H.accent1 })],
  [cell("3"), L("DI of 48 plots × 4 dates; treatment table; split"), L("DI_plot.xlsx; Cells 9–10 – ready", { color: GREEN_TXT, bold: true })],
  [cell("4"), L("Activity 1.1 and 1.9.1 descriptive figures"), L("to write")],
  [cell("5"), L("Activities 1.2–1.4: R² maps, SHAP-CARS, NDSI/RSI/WRI, |r| filter, ReliefF"), L("to write")],
  [cell("6"), L("Activity 1.5: texture mRMR and TTFI"), L("Cells 11–16 – ready", { color: GREEN_TXT, bold: true })],
  [cell("7"), L("Activity 1.6: pool, VIF, DSF-HS per task; stability by stage"), L("to write")],
  [cell("8"), L("Objective 2: SFFS, SVM/SVR, RF, k-NN, PLS, voting/stacking, test, SHAP, M0–M2, maps"), L("to write")]],
  { x: 0.5, y: 1.3, w: 12.33, colW: [0.6, 7.0, 4.73], rowH: 0.52, fontSize: 12.5 });
note(s, "Next: run Cells 1–8 on the other three images, enter DI for all 4 dates, then extend the spectral feature code to the ROI XML.", 6.1, H.dk2);

content("Plan", "Outputs for the thesis");
card(s, 0.5, 1.3, 6.05, 2.6, "Objective 1 – tables and figures", "class curves and % difference; r–wavelength and CR curves with sensitive regions; NDSI/RSI R² maps; SHAP and CARS plots; OW, VI, TF, TTFI, WRI tables; VIF record; DSF-HS per task; stability by stage; disease progress (AUDPC)", GREEN, 12.5, "left");
card(s, 6.78, 1.3, 6.05, 2.6, "Objective 2 – tables and figures", "class counts; test metrics of every feature set × model × task with 95% intervals; fusion gain; ablation; model comparison; SHAP; ΔS and ΔC; results by date and stage; plot maps", GOLD, 12.5, "left");
tb(s, richBullets([["Files:", "every table is a CSV with the split column; the z-score constants, selected features and models are stored so that the 2026-27 data can be processed with the same frozen steps."],
  ["Reproducibility:", "seed 42; the split, folds and validation plots stored as files and reused for every model."]]),
  { x: 0.5, y: 4.2, w: 12.33, h: 2.0, fontSize: 13.5, paraSpaceAfter: 6 });

(async () => {
  const out = process.argv[2] || "deck2.pptx";
  await pres.writeFile({ fileName: out });
  const { applyTheme } = require("/root/.claude/skills/synced/4f45d97b-0a27-4cd4-81ca-4f53ae4b645e_3447a982-a016-432c-b6ed-4390ec73d1e4/pptx/scripts/apply_theme.js");
  await applyTheme(out, THEME);
  console.log("written", out);
})();
