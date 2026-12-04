const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.title = "UAV hyperspectral texture analysis of white rust: plot split, feature selection and modelling";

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
const HEX = THEME.colors;
const TRAIN_FILL = "D6E4F2", TEST_FILL = "F6D7B5", HEALTHY_TXT = "2E7D4F";

// ---------- layouts
pres.defineSlideMaster({
  title: "TITLE",
  background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.6, fontSize: 38, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 11.7, h: 1.6, fontSize: 18, color: "CADCF0", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: "FFFFFF" },
  margin: [0.4, 0.5, 0.5, 0.5],
  objects: [
    { rect: { x: 0, y: 0, w: 13.33, h: 1.05, fill: { color: HEX.lt2 } } },
    { line: { x: 0.5, y: 1.05, w: 12.33, h: 0, line: { color: HEX.dk2, width: 1.25 } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.15, w: 12.33, h: 0.8, fontSize: 28, bold: true, color: C.text2, fontFace: THEME.headFontFace, align: "center", valign: "middle" }, text: "" } },
    { text: { text: "White rust of Indian mustard · UAV hyperspectral texture · previous-season data (2025-26), methodology v3", options: { x: 0.5, y: 7.05, w: 10, h: 0.3, fontSize: 10, color: "8A94A3" } } },
  ],
  slideNumber: { x: 12.4, y: 7.05, w: 0.5, h: 0.3, fontSize: 10, color: "8A94A3" },
});

const tb = (slide, text, o) => slide.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: C.text1, valign: "top", margin: 0.08 }, o));
const box = (slide, x, y, w, h, fill, line, name) =>
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.25 }, rectRadius: 0.08, objectName: name });
const card = (slide, x, y, w, h, head, body, fill, line, headColor, bodySize = 13) => {
  box(slide, x, y, w, h, fill, line, head);
  tb(slide, [
    { text: head, options: { bold: true, color: headColor, fontSize: 15, breakLine: true } },
    { text: body, options: { fontSize: bodySize, color: "1F2A37" } },
  ], { x: x + 0.05, y: y + 0.05, w: w - 0.1, h: h - 0.1, align: "center", valign: "middle" });
};
const arrow = (slide, x, y, w) => slide.addShape(pres.shapes.RIGHT_ARROW, { x, y, w, h: 0.28, fill: { color: "6B7A8F" }, line: { color: "6B7A8F" } });
const down = (slide, x, y, h) => slide.addShape(pres.shapes.DOWN_ARROW, { x, y, w: 0.3, h, fill: { color: "6B7A8F" }, line: { color: "6B7A8F" } });

// ================= 1. Title
pres.addSection({ title: "Overview" });
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Overview" });
s.addText("UAV hyperspectral texture of white rust: plot split, feature selection and modelling", { placeholder: "title" });
s.addText("Previous-season experiment (2025-26) · 48 plots × 4 image dates · Headwall Co-Aligned HP (483 bands)\nFollowing the 2026-27 methodology (v3) and Ma et al. (2026)", { placeholder: "body" });
s.addNotes("Pipeline for the previous-season UAV hyperspectral images: plot texture features, the 7:3 split by whole plots, feature selection on the training plots only, model training and a single test.");

// ================= 2. Data
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Overview" });
s.addText("Data: 48 plots imaged on 4 dates = 192 plot-date samples", { placeholder: "title" });
// stat callouts
const stats = [["48", "plots (5 × 3.5 m)"], ["4", "image dates"], ["192", "plot-date samples"], ["24", "texture features per sample"]];
stats.forEach((t, i) => {
  const x = 0.6 + i * 3.1;
  box(s, x, 1.35, 2.85, 1.35, HEX.lt2, "C5D3E3", "stat" + i);
  tb(s, [{ text: t[0], options: { fontSize: 36, bold: true, color: HEX.accent1, breakLine: true } }, { text: t[1], options: { fontSize: 14, color: "44505F" } }], { x, y: 1.38, w: 2.85, h: 1.3, align: "center", valign: "middle" });
});
tb(s, [
  { text: "Design", options: { bold: true, fontSize: 16, color: HEX.dk2, breakLine: true } },
  { text: "4 sowing dates (D1–D4) × 3 varieties (V1–V3) = 12 treatments", options: { bullet: true, breakLine: true } },
  { text: "Inoculated: 3 replications R1–R3 = 36 plots (13–48)", options: { bullet: true, breakLine: true } },
  { text: "Healthy control block C = 12 plots (1–12)", options: { bullet: true, breakLine: true } },
  { text: "Image: ENVI cube, 483 bands (399–2398 nm), about 2.2 cm pixels; soil and grasses masked to 0 in ENVI", options: { bullet: true, breakLine: true } },
  { text: "ROI XML: 48 plot polygons, ROI #k = plot k", options: { bullet: true } },
], { x: 0.6, y: 3.0, w: 5.6, h: 3.8, fontSize: 14, paraSpaceAfter: 6 });
const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.accent1 }, align: "center" } });
const cell = (t, o = {}) => ({ text: String(t), options: Object.assign({ align: "center" }, o) });
const stageFill = { V: "E3F0E3", F: "FFF1C9", P: "F3DDD0" };
const st = (t) => cell(t, { fill: { color: stageFill[t] } });
const rowsDas = [
  [hdr("Sowing"), hdr("11 Feb"), hdr("24 Feb"), hdr("3 Mar"), hdr("13 Mar")],
  [cell("D1", { bold: true }), cell("64 DAS"), cell("77 DAS"), cell("84 DAS"), cell("94 DAS")],
  [cell("D2", { bold: true }), cell("55"), cell("68"), cell("75"), cell("85")],
  [cell("D3", { bold: true }), cell("46"), cell("59"), cell("66"), cell("76")],
  [cell("D4", { bold: true }), cell("33"), cell("46"), cell("53"), cell("63")],
];
s.addTable(rowsDas, { x: 6.6, y: 3.05, w: 6.1, colW: [1.3, 1.2, 1.2, 1.2, 1.2], fontSize: 13, border: { type: "solid", color: "C5D3E3", pt: 0.75 }, rowH: 0.36 });
const rowsSt = [
  [hdr("Stage"), hdr("11 Feb"), hdr("24 Feb"), hdr("3 Mar"), hdr("13 Mar")],
  [cell("D1", { bold: true }), st("F"), st("F"), st("P"), st("P")],
  [cell("", {}), cell("V1 F; V2, V3 V", { fontSize: 11 }), st("F"), cell("V1 P; V2, V3 F", { fontSize: 11 }), st("P")],
];
tb(s, "Growth stage (V vegetative, F flowering, P pod): D1 V1 flowers first; on 24 Feb D1, D2 and D3V1 flower, D3V2–V3 and D4 are vegetative; on 13 Mar all are at pod except D4 (flowering).", { x: 6.6, y: 5.0, w: 6.1, h: 1.0, fontSize: 13, color: "44505F" });
tb(s, "All 4 dates of a plot stay on the same side of the split.", { x: 6.6, y: 6.1, w: 6.1, h: 0.5, fontSize: 14, bold: true, color: HEX.accent5 });
s.addNotes("Four flight dates of the same 48 plots. DAS and stage from the field record; stage is stored with every sample so that results can be reported by stage.");

// ================= 3. Split map
pres.addSection({ title: "Split" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Split" });
s.addText("Split of plots: 33 training and 15 test plots (Step D1)", { placeholder: "title" });
const layout = [
  ["D3V3 48", "D1V1 41", "D2V3 40", "D4V3 33", "D3V2 32", "D1V3 25", "D1V1 24", "D3V2 17", "D2V3 16", "D2V1 9", "D2V3 8", "D4V2 1"],
  ["D4V1 47", "D1V2 42", "D2V2 39", "D1V1 34", "D2V1 31", "D4V2 26", "D1V3 23", "D4V2 18", "D3V1 15", "D3V3 10", "D1V1 7", "D2V2 2"],
  ["D4V3 46", "D2V1 43", "D1V3 38", "D2V2 35", "D1V2 30", "D2V3 27", "D2V1 22", "D2V2 19", "D4V1 14", "D3V2 11", "D4V3 6", "D1V3 3"],
  ["D4V2 45", "D3V2 44", "D3V1 37", "D3V1 36", "D3V3 29", "D4V1 28", "D3V3 21", "D4V3 20", "D1V2 13", "D4V1 12", "D1V2 5", "D3V1 4"],
];
const TEST = new Set([1, 4, 5, 8, 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48]);
const gx = 0.75, gw = 0.95, gh = 0.78;
const rowY = [1.45, 2.53, 3.31, 4.39]; // channel gaps after rows 1 and 3
layout.forEach((row, r) => row.forEach((lab, c) => {
  const [trt, num] = lab.split(" ");
  const p = parseInt(num, 10);
  const isTest = TEST.has(p);
  const x = gx + c * gw + (c >= 9 ? 0.15 : 0) + (c >= 6 ? 0.1 : 0) + (c >= 3 ? 0.1 : 0);
  s.addShape(pres.shapes.RECTANGLE, { x, y: rowY[r], w: gw, h: gh, fill: { color: isTest ? TEST_FILL : TRAIN_FILL }, line: { color: isTest ? HEX.accent2 : "8FAFD0", width: isTest ? 2 : 0.75 }, objectName: "plot" + p });
  tb(s, [{ text: trt, options: { fontSize: 12, bold: true, color: p <= 12 ? HEALTHY_TXT : "1F2A37", breakLine: true } }, { text: "(" + p + ")" + (isTest ? " TEST" : ""), options: { fontSize: 11, color: isTest ? "9A4A00" : "44505F", bold: isTest } }], { x, y: rowY[r], w: gw, h: gh, align: "center", valign: "middle", margin: 0.02 });
}));
[[2.23, "CHANNEL"], [4.09, "CHANNEL"]].forEach(([y, t]) => tb(s, t, { x: gx, y, w: 12 * gw + 0.35, h: 0.3, fontSize: 11, bold: true, align: "center", color: "6B7A8F", margin: 0 }));
[["R1", 0], ["R2", 3], ["R3", 6], ["HEALTHY (C)", 9]].forEach(([t, c]) => {
  const x = gx + c * gw + (c >= 9 ? 0.15 : 0) + (c >= 6 ? 0.1 : 0) + (c >= 3 ? 0.1 : 0);
  s.addShape(pres.shapes.RECTANGLE, { x, y: 5.27, w: 3 * gw, h: 0.36, fill: { color: c === 9 ? HEX.accent3 : HEX.accent1 }, line: { color: "FFFFFF" } });
  tb(s, t, { x, y: 5.27, w: 3 * gw, h: 0.36, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
});
// legend + rule
s.addShape(pres.shapes.RECTANGLE, { x: 0.75, y: 5.85, w: 0.4, h: 0.3, fill: { color: TRAIN_FILL }, line: { color: "8FAFD0" } });
tb(s, "TRAIN – 33 plots (8 healthy + 25 inoculated)", { x: 1.2, y: 5.8, w: 4.6, h: 0.4, fontSize: 13 });
s.addShape(pres.shapes.RECTANGLE, { x: 0.75, y: 6.3, w: 0.4, h: 0.3, fill: { color: TEST_FILL }, line: { color: HEX.accent2, width: 2 } });
tb(s, "TEST – 15 plots (4 healthy + 11 inoculated)", { x: 1.2, y: 6.25, w: 4.6, h: 0.4, fontSize: 13 });
tb(s, "Rule (methodology v3, Step D1): 30% of each block type is test – 4 of 12 healthy, 11 of 36 inoculated; the test plots cover all 4 sowing dates, all 3 varieties and R1–R3. Fixed from the design (plot, block, variety, sowing date) before any result is seen; the same plot numbers as in 2026-27 satisfy the rule for the 2025-26 layout.", { x: 6.0, y: 5.8, w: 6.9, h: 1.15, fontSize: 12.5, color: "44505F" });
s.addNotes("Field layout of 2025-26 (healthy plots in green text). Orange plots are test plots: healthy 1, 4, 5, 8; inoculated 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48.");

// ================= 4. Split numbers
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Split" });
s.addText("Samples on each side and the leakage rules", { placeholder: "title" });
const rowsSplit = [
  [hdr(""), hdr("Healthy plots"), hdr("Inoculated plots"), hdr("All plots"), hdr("Plot-dates (× 4 images)")],
  [cell("TRAIN", { bold: true, fill: { color: TRAIN_FILL } }), cell("8"), cell("25"), cell("33", { bold: true }), cell("132", { bold: true })],
  [cell("TEST", { bold: true, fill: { color: TEST_FILL } }), cell("4"), cell("11"), cell("15", { bold: true }), cell("60", { bold: true })],
  [cell("Total", { bold: true }), cell("12"), cell("36"), cell("48"), cell("192")],
];
s.addTable(rowsSplit, { x: 0.6, y: 1.35, w: 7.2, colW: [1.2, 1.4, 1.6, 1.3, 1.7], fontSize: 15, rowH: 0.5, border: { type: "solid", color: "C5D3E3", pt: 0.75 } });
const rowsTest = [
  [hdr("Test plot"), hdr("Block"), hdr("Treatment")],
  ...[[1, "C", "D4V2"], [4, "C", "D3V1"], [5, "C", "D1V2"], [8, "C", "D2V3"], [13, "R3", "D1V2"], [14, "R3", "D4V1"], [18, "R3", "D4V2"], [25, "R2", "D1V3"],
    [27, "R2", "D2V3"], [31, "R2", "D2V1"], [35, "R2", "D2V2"], [37, "R1", "D3V1"], [44, "R1", "D3V2"], [46, "R1", "D4V3"], [48, "R1", "D3V3"]]
    .map(([p, b, t]) => [cell(p), cell(b, { color: b === "C" ? HEALTHY_TXT : "1F2A37", bold: b === "C" }), cell(t)]),
];
s.addTable(rowsTest, { x: 8.5, y: 1.35, w: 4.2, colW: [1.3, 1.2, 1.7], fontSize: 11.5, rowH: 0.33, border: { type: "solid", color: "C5D3E3", pt: 0.5 } });
card(s, 0.6, 3.55, 3.5, 2.45, "1  Whole plots", "All 4 dates of a plot go to the same side; no plot is ever on both sides of any division.", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
card(s, 4.3, 3.55, 3.5, 2.45, "2  Learn on TRAIN only", "z-score constants, |r| filter, mRMR, TTFI search, VIF, SFFS, tuning and model weights use the 33 training plots only.", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
tb(s, [{ text: "3  Test used once: ", options: { bold: true, color: HEX.accent5 } }, { text: "models are frozen before the 15 test plots are predicted; test results never change a choice." }], { x: 0.6, y: 6.15, w: 7.2, h: 0.7, fontSize: 13.5, margin: 0 });
s.addNotes("Leakage rules of Step D5. Every fitted quantity comes from training plots only; test plots receive the frozen formulas and constants.");

// ================= 5. Workflow
pres.addSection({ title: "Workflow" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Workflow" });
s.addText("Workflow: from the four images to the tested model", { placeholder: "title" });
const row1 = [["ENVI cube", "483 bands, soil and grass masked (0); 4 dates", "F2F2F2", "A0A7B1", "44505F"],
  ["Plot ROIs", "48 polygons (ROI XML); non-zero pixels of each plot", "F2F2F2", "A0A7B1", "44505F"],
  ["PCA", "PC1–PC3 of plot pixels; one set for all dates", "F2F2F2", "A0A7B1", "44505F"],
  ["GLCM", "3 × 3, d = 1, 4 directions, 64 levels, 8 measures", "E1ECF7", HEX.accent1, HEX.accent1],
  ["24 features", "per plot and date (192 rows)", "E1ECF7", HEX.accent1, HEX.accent1]];
const bw = 2.25, bh = 1.45, y1 = 1.4;
row1.forEach((b, i) => { const x = 0.45 + i * 2.55; card(s, x, y1, bw, bh, b[0], b[1], b[2], b[3], b[4], 12.5); if (i < 4) arrow(s, x + bw + 0.02, y1 + bh / 2 - 0.14, 0.26); });
tb(s, "label-free: all plots and dates", { x: 0.45, y: 2.9, w: 12.4, h: 0.3, fontSize: 12, italic: true, color: "6B7A8F", align: "center" });
down(s, 11.4, 3.2, 0.4);
const row2 = [["Split", "33 TRAIN / 15 TEST plots (Step D1)", "FDEBD8", HEX.accent2, "9A4A00"],
  ["z-score", "training mean and SD (Step D3)", "EAF1F8", "8FAFD0", HEX.accent1],
  ["|r| > 0.9 filter", "near-copies removed, by |r| with DI", "F8E3E3", HEX.accent5, HEX.accent5],
  ["mRMR", "top 6 = TF1–TF6", "E3F1E8", HEX.accent3, HEX.accent3],
  ["TTFI", "360 candidates; best |r| with DI", "FFF4D6", HEX.accent4, HEX.accent4]];
const y2 = 3.7;
row2.slice().reverse().forEach((b, j) => { const i = 4 - j; const x = 0.45 + i * 2.55; card(s, x, y2, bw, bh, b[0], b[1], b[2], b[3], b[4], 12.5); });
for (let i = 4; i > 0; i--) { const x = 0.45 + i * 2.55; s.addShape(pres.shapes.LEFT_ARROW, { x: x - 0.29, y: y2 + bh / 2 - 0.14, w: 0.26, h: 0.28, fill: { color: "6B7A8F" }, line: { color: "6B7A8F" } }); }
down(s, 1.4, 5.2, 0.35);
const row3 = [["VIF < 10", "TF + TTFI (+ other HS groups) → DSF", "EAF1F8", "8FAFD0", HEX.accent1],
  ["SFFS + tuning", "GroupKFold(3) by plot inside TRAIN", "EAF1F8", "8FAFD0", HEX.accent1],
  ["Final fit", "SVM/SVR, RF, k-NN, PLS on all 33 TRAIN plots", "EAF1F8", "8FAFD0", HEX.accent1],
  ["Test once", "15 TEST plots (60 plot-dates)", "FDEBD8", HEX.accent2, "9A4A00"],
  ["Report", "metrics, 95% CI, by date and stage", "F2F2F2", "A0A7B1", "44505F"]];
const y3 = 5.6, bh3 = 1.3;
row3.forEach((b, i) => { const x = 0.45 + i * 2.55; card(s, x, y3, bw, bh3, b[0], b[1], b[2], b[3], b[4], 12); if (i < 4) arrow(s, x + bw + 0.02, y3 + bh3 / 2 - 0.14, 0.26); });
s.addNotes("Top row: label-free feature extraction (Cells 1–8). Middle row: split and selection on training plots (Cells 9–16). Bottom row: modelling and the single test.");

// ================= 6. Texture extraction
pres.addSection({ title: "Texture" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Texture" });
s.addText("Texture features of each plot (Step C3; Ma et al., 2026)", { placeholder: "title" });
const steps6 = [
  ["1", "Pixels", "Every non-zero pixel inside the plot polygon (soil and grasses already 0); ROI #1 and #48 use only their part inside the image."],
  ["2", "PCA", "PC1–PC3 of the plot pixels; one set of loadings and one grey-level range for all 4 dates (pca_model.npz)."],
  ["3", "Grey levels", "Each PC image scaled to 64 levels between the 0.1 and 99.9 percentiles of the PC scores."],
  ["4", "GLCM", "3 × 3 moving window, distance 1, mean of 0°, 45°, 90°, 135°, symmetric; only pairs of two crop pixels of the same plot."],
  ["5", "Plot value", "Each measure averaged over the crop pixels of the plot → 8 measures × 3 PCs = 24 features."],
];
steps6.forEach((t, i) => {
  const y = 1.35 + i * 1.08;
  s.addShape(pres.shapes.OVAL, { x: 0.6, y: y + 0.12, w: 0.55, h: 0.55, fill: { color: HEX.accent1 }, line: { color: HEX.accent1 } });
  tb(s, t[0], { x: 0.6, y: y + 0.12, w: 0.55, h: 0.55, fontSize: 16, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  tb(s, [{ text: t[1] + "  ", options: { bold: true, color: HEX.dk2 } }, { text: t[2] }], { x: 1.3, y, w: 5.5, h: 0.95, fontSize: 13.5, valign: "middle" });
});
const measures = [["Mean", "Σ i P(i,j)"], ["Variance", "Σ (i − μ)² P"], ["Homogeneity", "Σ P / (1 + (i − j)²)"], ["Contrast", "Σ (i − j)² P"],
  ["Dissimilarity", "Σ |i − j| P"], ["Entropy", "− Σ P ln P"], ["Second moment (ASM)", "Σ P²"], ["Correlation", "Σ (i − μ)(j − μ) P / σ²"]];
s.addTable([[hdr("GLCM measure"), hdr("Formula"), hdr("Columns")], ...measures.map(([m, f]) => [cell(m, { align: "left" }), cell(f), cell("PC1_ · PC2_ · PC3_", { fontSize: 11, color: "44505F" })])],
  { x: 7.2, y: 1.35, w: 5.6, colW: [2.0, 2.0, 1.6], fontSize: 12.5, rowH: 0.42, border: { type: "solid", color: "C5D3E3", pt: 0.5 } });
tb(s, "Why PCA first: GLCM of all 483 bands would give 3864 near-identical features; 3 PC images keep most of the variance (Ma et al., 2026; Guo et al., 2021). P(i, j) = normalised frequency of grey levels i and j in neighbouring pixels (Haralick et al., 1973).", { x: 7.2, y: 5.3, w: 5.6, h: 1.4, fontSize: 12, color: "44505F" });
s.addNotes("Output of Cells 1–8: texture_features_per_plot_<date>.csv with 48 rows and 24 texture columns per date.");

// ================= 7. Labels
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Texture" });
s.addText("Labels: plot disease index (DI) and the three tasks", { placeholder: "title" });
tb(s, [
  { text: "DI survey (Liu et al., 2024)", options: { bold: true, color: HEX.dk2, fontSize: 16, breakLine: true } },
  { text: "Centre and four corners of each plot; 20 uniform plants per point; all fully expanded leaves scored 0, 1, 3, 5, 7, 9 (Bisht et al., 2015).", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 6 } },
  { text: "DI = Σ(x × f) / (n × Σf) × 100", options: { bold: true, fontSize: 18, color: HEX.accent1, breakLine: true } },
  { text: "x = leaf rating, f = number of leaves with that rating, n = 9 (highest rating).", options: { fontSize: 13, color: "44505F" } },
], { x: 0.6, y: 1.35, w: 6.2, h: 2.6, fontSize: 14 });
const diRows = [[hdr("Plot DI (%)"), hdr("Severity level")], [cell("0"), cell("Healthy")], [cell("1–5"), cell("Very low")], [cell("6–10"), cell("Low")], [cell("11–25"), cell("Moderate")], [cell("26–50"), cell("High")], [cell("> 50"), cell("Very high")]];
s.addTable(diRows, { x: 0.6, y: 3.7, w: 4.4, colW: [1.8, 2.6], fontSize: 13, rowH: 0.38, border: { type: "solid", color: "C5D3E3", pt: 0.5 } });
card(s, 7.2, 1.35, 5.6, 1.6, "Task A – detection", "Healthy (DI = 0) or diseased (DI > 0), from the survey, not from the treatment", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
card(s, 7.2, 3.15, 5.6, 1.6, "Task B – severity class", "DI severity level (table); a class with < 5% of samples is merged with its neighbour", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
card(s, 7.2, 4.95, 5.6, 1.6, "Task C – severity value", "DI (%) as a number (regression)", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
tb(s, "Feature selection (|r|, mRMR, TTFI) uses DI (%); each task then gets its own SFFS and model.", { x: 5.2, y: 6.6, w: 7.6, h: 0.4, fontSize: 12, italic: true, color: "6B7A8F" });
s.addNotes("DI per plot and date is joined to the texture table by date and plot (DI_plot.xlsx).");

// ================= 8. Feature selection
pres.addSection({ title: "Feature selection" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Feature selection" });
s.addText("Feature selection on the 33 training plots only", { placeholder: "title" });
const fs = [["z-score", "training mean and SD of each feature (Step D3); constants stored for the test plots", "EAF1F8", "8FAFD0", HEX.accent1],
  ["|r| > 0.9 filter", "rank by |r| with DI; drop any feature with |r| > 0.9 to one already kept", "F8E3E3", HEX.accent5, HEX.accent5],
  ["mRMR", "mutual information with DI minus mean MI with those kept; top 6 = TF1–TF6", "E3F1E8", HEX.accent3, HEX.accent3],
  ["TTFI search", "120 ordered triplets × 3 formulas = 360; keep the highest training |r| with DI", "FFF4D6", HEX.accent4, HEX.accent4],
  ["VIF < 10", "TF1–TF6 + TTFI pooled with the other HS groups → DSF-HS", "F2F2F2", "A0A7B1", "44505F"]];
fs.forEach((b, i) => { const x = 0.45 + i * 2.55; card(s, x, 1.4, bw, 1.9, b[0], b[1], b[2], b[3], b[4], 12.5); if (i < 4) arrow(s, x + bw + 0.02, 1.4 + 0.95 - 0.14, 0.26); });
[["TTFI1", "(TFa + TFb) / TFc"], ["TTFI2", "TFa × TFb / TFc"], ["TTFI3", "TFa × (TFa + TFb) / (TFb + TFc)"]].forEach(([n, f], i) => {
  const x = 0.6 + i * 4.15;
  s.addShape(pres.shapes.RECTANGLE, { x, y: 3.65, w: 3.95, h: 0.45, fill: { color: HEX.accent4 }, line: { color: HEX.accent4 } });
  tb(s, n, { x, y: 3.65, w: 3.95, h: 0.45, fontSize: 16, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  s.addShape(pres.shapes.RECTANGLE, { x, y: 4.1, w: 3.95, h: 0.6, fill: { color: "FFF4D6" }, line: { color: HEX.accent4 } });
  tb(s, f, { x, y: 4.1, w: 3.95, h: 0.6, fontSize: 16, align: "center", valign: "middle", margin: 0 });
});
tb(s, "TFa, TFb, TFc = any three different features of TF1–TF6 in order (6 × 5 × 4 = 120); computed on the unscaled texture values.", { x: 0.6, y: 4.8, w: 12.1, h: 0.4, fontSize: 12.5, italic: true, color: "6B7A8F", align: "center" });
tb(s, [
  { text: "Training samples: ", options: { bold: true } }, { text: "132 plot-dates (33 plots × 4 dates). With one date only, 33 samples – mRMR and TTFI choices are then unstable; use all four dates together.", options: { breakLine: true } },
  { text: "Test plots: ", options: { bold: true } }, { text: "receive the fixed TF1–TF6, the TTFI formula and the training z-score constants; their r is reported, never used to choose.", options: { breakLine: true } },
  { text: "Code: ", options: { bold: true } }, { text: "Cells 9–16 → plot_split.csv, r09_filter_train.csv, mrmr_TF1_TF6_train.csv, ttfi_candidates_train.csv, texture_TF_TTFI_all_plots_*.csv" },
], { x: 0.6, y: 5.3, w: 12.1, h: 1.6, fontSize: 13, paraSpaceAfter: 4 });
s.addNotes("Selection order as in slide 29 of the advisory deck: |r| > 0.9 filter, mRMR, TTFI; then VIF with the other hyperspectral groups.");

// ================= 9. Inner validation
pres.addSection({ title: "Modelling" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Modelling" });
s.addText("Model choice inside the training plots: GroupKFold(3) by plot", { placeholder: "title" });
const folds = ["Round 1", "Round 2", "Round 3"];
folds.forEach((f, r) => {
  const y = 1.5 + r * 0.85;
  tb(s, f, { x: 0.6, y, w: 1.2, h: 0.6, fontSize: 14, bold: true, valign: "middle" });
  for (let k = 0; k < 3; k++) {
    const val = k === r;
    s.addShape(pres.shapes.RECTANGLE, { x: 1.9 + k * 2.0, y, w: 1.9, h: 0.6, fill: { color: val ? "C9E3D2" : TRAIN_FILL }, line: { color: "FFFFFF", width: 2 } });
    tb(s, val ? "11 plots: score" : "11 plots: fit", { x: 1.9 + k * 2.0, y, w: 1.9, h: 0.6, fontSize: 13, align: "center", valign: "middle", bold: val, margin: 0 });
  }
  s.addShape(pres.shapes.RECTANGLE, { x: 8.1, y, w: 1.9, h: 0.6, fill: { color: "EEEEEE" }, line: { color: "FFFFFF", width: 2 } });
  tb(s, "TEST: unused", { x: 8.1, y, w: 1.9, h: 0.6, fontSize: 12, align: "center", valign: "middle", color: "8A94A3", margin: 0 });
});
tb(s, "33 training plots (132 plot-dates) in 3 groups of 11 plots; all dates of a plot stay in one group. Each round fits on 22 plots and scores the other 11; the mean of the 3 rounds chooses features and settings.", { x: 0.6, y: 4.15, w: 9.4, h: 0.9, fontSize: 13.5, color: "44505F" });
card(s, 10.3, 1.5, 2.5, 2.4, "Criterion", "Tasks A, B: macro-F1\nTask C: −RMSE", "EAF1F8", "8FAFD0", HEX.accent1, 14);
tb(s, [
  { text: "SFFS (Step 2.3): ", options: { bold: true, color: HEX.dk2 } }, { text: "adds the feature that best improves the GroupKFold score, then tries to drop one; best subset of at most 15 features from the DSF.", options: { breakLine: true } },
  { text: "Grid search (Step 2.4): ", options: { bold: true, color: HEX.dk2 } }, { text: "same folds; then refit the best setting on all 33 training plots.", options: { breakLine: true } },
  { text: "Class balance (Step D4): ", options: { bold: true, color: HEX.dk2 } }, { text: "class_weight = balanced for SVM and random forest." },
], { x: 0.6, y: 5.1, w: 12.2, h: 1.8, fontSize: 13.5, paraSpaceAfter: 5 });
s.addNotes("Inner validation of Step D2. Inputs are the stored z-scores; no scaler inside the folds; PLS with scale = False.");

// ================= 10. Models
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Modelling" });
s.addText("Models and tuning grids (Step 2.4)", { placeholder: "title" });
const mrows = [[hdr("Model"), hdr("Task A / B"), hdr("Task C"), hdr("Grid (GroupKFold(3))")],
  [cell("Support vector machine", { align: "left", bold: true }), cell("SVM (RBF)"), cell("SVR (RBF)"), cell("C ∈ {0.1, 1, 10, 100}; γ ∈ {0.001, 0.01, 0.1, scale}; ε ∈ {0.1, 0.5}", { align: "left" })],
  [cell("Random forest", { align: "left", bold: true }), cell("RF classifier"), cell("RF regressor"), cell("500 trees; max_features ∈ {sqrt, 0.3}; min_samples_leaf ∈ {1, 3, 5}", { align: "left" })],
  [cell("k-nearest neighbours", { align: "left", bold: true }), cell("k-NN"), cell("k-NN"), cell("k ∈ {3, 5, 7, 9, 11}; uniform or distance weights", { align: "left" })],
  [cell("Partial least squares", { align: "left", bold: true }), cell("PLS-DA"), cell("PLSR"), cell("1–15 components; scale = False", { align: "left" })]];
s.addTable(mrows, { x: 0.6, y: 1.4, w: 12.1, colW: [2.8, 1.8, 1.8, 5.7], fontSize: 13.5, rowH: 0.6, border: { type: "solid", color: "C5D3E3", pt: 0.5 } });
card(s, 0.6, 4.75, 3.85, 1.95, "Inputs", "z-scored SFFS subset of the DSF; random seed 42", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
card(s, 4.72, 4.75, 3.85, 1.95, "Fit", "best setting refitted on all 33 training plots (132 plot-dates)", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
card(s, 8.85, 4.75, 3.85, 1.95, "Freeze", "save model, feature subset and z-score constants before the test plots are predicted", "FDEBD8", HEX.accent2, "9A4A00", 13.5);
s.addNotes("Grids as in the methodology table of Step 2.4.");

// ================= 11. Test and report
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Modelling" });
s.addText("Single test on the 15 test plots and reporting", { placeholder: "title" });
card(s, 0.6, 1.4, 3.9, 2.6, "Tasks A and B", "confusion matrix, OA, Cohen's κ, precision, recall and F1 per class, macro recall and F1; Task A also sensitivity, specificity and AUC", "EAF1F8", "8FAFD0", HEX.accent1, 13);
card(s, 4.72, 1.4, 3.9, 2.6, "Task C", "R², RMSE and MAE of DI (%) on the 60 test plot-dates", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
card(s, 8.85, 1.4, 3.9, 2.6, "Uncertainty", "bootstrap of whole test plots (2000 resamples) → 95% intervals of every test metric", "EAF1F8", "8FAFD0", HEX.accent1, 13.5);
tb(s, [
  { text: "Report also", options: { bold: true, color: HEX.dk2, fontSize: 16, breakLine: true } },
  { text: "Results by image date (11 Feb, 24 Feb, 3 Mar, 13 Mar) and by growth stage (V, F, P), so that texture effects of flowering are not read as disease.", options: { bullet: true, breakLine: true } },
  { text: "Training (GroupKFold) score next to the test score: a large gap means over-fitting to the training plots.", options: { bullet: true, breakLine: true } },
  { text: "Texture alone vs. texture + spectral features of the same camera (DSF-HS).", options: { bullet: true, breakLine: true } },
  { text: "Small test set: 15 plots – state the intervals, not only the point values.", options: { bullet: true } },
], { x: 0.6, y: 4.3, w: 12.1, h: 2.6, fontSize: 14, paraSpaceAfter: 6 });
s.addNotes("Test metrics of Step 2.7 and the bootstrap of Step 2.7/2.9.");

// ================= 12. Outputs
pres.addSection({ title: "Outputs" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Outputs" });
s.addText("Code cells, files and next steps", { placeholder: "title" });
const orows = [[hdr("Cells"), hdr("Step"), hdr("Output file(s)")],
  [cell("1–8", { bold: true }), cell("Texture of each plot (per image date)", { align: "left" }), cell("texture_features_per_plot_<date>.csv, pca_model.npz", { align: "left" })],
  [cell("9–10", { bold: true }), cell("Plot table and 7:3 split (Step D1)", { align: "left" }), cell("plot_split.csv", { align: "left" })],
  [cell("11–12", { bold: true }), cell("Join DI, DAS, stage; z-score with training constants", { align: "left" }), cell("texture_zscore_constants_train.csv", { align: "left" })],
  [cell("13", { bold: true }), cell("|r| > 0.9 filter (TRAIN)", { align: "left" }), cell("r09_filter_train.csv", { align: "left" })],
  [cell("14", { bold: true }), cell("mRMR → TF1–TF6 (TRAIN)", { align: "left" }), cell("mrmr_TF1_TF6_train.csv", { align: "left" })],
  [cell("15–16", { bold: true }), cell("TTFI search (TRAIN); apply to all plots", { align: "left" }), cell("ttfi_candidates_train.csv, texture_TF_TTFI_all_plots_raw / _zscore.csv", { align: "left" })]];
s.addTable(orows, { x: 0.6, y: 1.4, w: 12.1, colW: [1.2, 4.9, 6.0], fontSize: 13, rowH: 0.5, border: { type: "solid", color: "C5D3E3", pt: 0.5 } });
tb(s, [
  { text: "Next steps", options: { bold: true, color: HEX.dk2, fontSize: 16, breakLine: true } },
  { text: "Run Cells 1–8 on the other three images (11 Feb, 3 Mar, 13 Mar) with the same pca_model.npz.", options: { bullet: { type: "number" }, breakLine: true } },
  { text: "Enter DI of all 48 plots × 4 dates in DI_plot.xlsx; run Cells 9–16 once on all four dates.", options: { bullet: { type: "number" }, breakLine: true } },
  { text: "Add the other hyperspectral groups (bands, indices, continuum removal), VIF → DSF-HS; then SFFS, models and the single test.", options: { bullet: { type: "number" } } },
], { x: 0.6, y: 5.15, w: 12.1, h: 1.8, fontSize: 14, paraSpaceAfter: 5 });
s.addNotes("All code is in hs_feature_extraction/ on the branch: texture_cells_1_extract.py and texture_cells_2_split_mrmr_ttfi.py.");

(async () => {
  const out = process.argv[2] || "deck.pptx";
  await pres.writeFile({ fileName: out });
  const { applyTheme } = require("/root/.claude/skills/synced/4f45d97b-0a27-4cd4-81ca-4f53ae4b645e_3447a982-a016-432c-b6ed-4390ec73d1e4/pptx/scripts/apply_theme.js");
  await applyTheme(out, THEME);
  console.log("written", out);
})();
