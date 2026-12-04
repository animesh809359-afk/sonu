// 10-slide results deck: texture features (TF1-TF6, TTFI) of the 24 Feb 2026 UAV hyperspectral image
const pptxgen = require("pptxgenjs");
const D = require("./texture_24Feb2026_results_chartdata.json");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "Texture features of the 24 Feb 2026 hyperspectral image: results";

const THEME = {
  name: "White rust UAV", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1F2A37", lt1: "FFFFFF", dk2: "1F3A5F", lt2: "F2F5F9", accent1: "2B5C8A", accent2: "D9822B",
    accent3: "2E7D4F", accent4: "8B6200", accent5: "B23B3B", accent6: "6B7A8F", hlink: "2B5C8A", folHlink: "6B7A8F" },
};
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor, H = THEME.colors;
const BLUE = ["EAF1F8", "8FAFD0", H.accent1], ORANGE = ["FDEBD8", H.accent2, "9A4A00"], RED = ["F8E3E3", H.accent5, H.accent5],
  GREEN = ["E3F1E8", H.accent3, H.accent3], GOLD = ["FFF4D6", H.accent4, H.accent4], GREY = ["F2F2F2", "A0A7B1", "44505F"];

pres.defineSlideMaster({ title: "TITLE", background: { color: H.dk2 }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.9, w: 11.7, h: 1.9, fontSize: 36, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom" }, text: "" } },
  { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 11.7, h: 2.0, fontSize: 18, color: "CADCF0", valign: "top" }, text: "" } }] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: "FFFFFF" }, objects: [
  { rect: { x: 0, y: 0, w: 13.33, h: 1.0, fill: { color: H.lt2 } } },
  { line: { x: 0.5, y: 1.0, w: 12.33, h: 0, line: { color: H.dk2, width: 1.25 } } },
  { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.12, w: 12.33, h: 0.78, fontSize: 25, bold: true, color: C.text2, fontFace: THEME.headFontFace, align: "center", valign: "middle" }, text: "" } },
  { text: { text: "White rust of Indian mustard · UAV hyperspectral image 24 Feb 2026 · texture (Ma et al., 2026) · selection on 33 training plots", options: { x: 0.5, y: 7.07, w: 10.5, h: 0.3, fontSize: 10, color: "8A94A3" } } }],
  slideNumber: { x: 12.4, y: 7.07, w: 0.5, h: 0.3, fontSize: 10, color: "8A94A3" } });

const tb = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: C.text1, valign: "top", margin: 0.08 }, o));
const card = (s, x, y, w, h, head, body, col, bs = 12.5, align = "center") => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: col[0] }, line: { color: col[1], width: 1.25 }, rectRadius: 0.08, objectName: head });
  tb(s, [{ text: head, options: { bold: true, color: col[2], fontSize: Math.max(bs + 1.5, 13), breakLine: !!body } }].concat(body ? [{ text: body, options: { fontSize: bs, color: "1F2A37" } }] : []),
    { x: x + 0.06, y: y + 0.05, w: w - 0.12, h: h - 0.1, align, valign: "middle" });
};
const arrowR = (s, x, y) => s.addShape(pres.shapes.RIGHT_ARROW, { x, y, w: 0.24, h: 0.26, fill: { color: "6B7A8F" }, line: { color: "6B7A8F" } });
const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: H.accent1 }, align: "center", valign: "middle" } });
const cell = (t, o = {}) => ({ text: String(t), options: Object.assign({ align: "center", valign: "middle" }, o) });
const L = (t, o = {}) => cell(t, Object.assign({ align: "left" }, o));
const table = (s, rows, o) => s.addTable(rows, Object.assign({ fontSize: 12, border: { type: "solid", color: "C5D3E3", pt: 0.6 }, margin: 0.05 }, o));
const rb = (items) => { const out = []; items.forEach((it, i) => { out.push({ text: it[0] + " ", options: { bold: true, color: H.dk2, bullet: true } }); out.push({ text: it[1], options: { breakLine: i < items.length - 1 } }); }); return out; };
const note = (s, t, y, color = "6B7A8F") => tb(s, t, { x: 0.5, y, w: 12.33, h: 0.45, fontSize: 12, italic: true, color });
const axis = { catAxisLabelColor: "44505F", valAxisLabelColor: "44505F", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt" };
let s;
const content = (title) => { s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" }); s.addText(title, { placeholder: "title" }); return s; };

// 1 ------------------------------------------------------------------ title
pres.addSection({ title: "Results" });
s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Results" });
s.addText("Texture features of the 24 February 2026 hyperspectral image", { placeholder: "title" });
s.addText("48 plots · GLCM texture of PC1–PC3 (Ma et al., 2026) · 6 texture features (TF1–TF6) and one Tri-band Texture Fusion Index (TTFI)\nEvery choice made on the 33 training plots; 15 test plots only receive the fixed steps", { placeholder: "body" });

// 2 ------------------------------------------------------------------ data
content("The data: 48 plots, 33 training and 15 test, one DI per plot");
[["48", "plots with texture"], ["33 / 15", "training / test plots"], ["24", "GLCM texture features"], ["6 + 1", "TF1–TF6 and TTFI kept"]].forEach((t, i) => {
  const x = 0.5 + i * 3.13; s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.25, w: 2.9, h: 1.25, fill: { color: H.lt2 }, line: { color: "C5D3E3" }, rectRadius: 0.08 });
  tb(s, [{ text: t[0], options: { fontSize: 32, bold: true, color: H.accent1, breakLine: true } }, { text: t[1], options: { fontSize: 14, color: "44505F" } }], { x, y: 1.25, w: 2.9, h: 1.25, align: "center", valign: "middle" }); });
table(s, [[hdr("Severity level"), hdr("Plots"), hdr("Plot DI (%)"), hdr("Train / test")],
  [L("Healthy"), cell("12"), cell("0"), cell("8 / 4")],
  [L("Very low, low, moderate (1–25)"), cell("0", { bold: true, color: H.accent5 }), cell("–"), cell("–")],
  [L("High (26–50)"), cell("25"), cell("26.7–46.7"), cell("17 / 8")],
  [L("Very high (> 50)"), cell("11"), cell("51.1–67.4"), cell("8 / 3")]],
  { x: 0.5, y: 2.85, w: 7.2, colW: [2.9, 1.0, 1.6, 1.7], rowH: 0.45, fontSize: 13 });
tb(s, rb([["DI survey:", "PLOT_DISEASE_SEVERITY.csv, leaf scale 0–9, DI = Σ(x·f)/(9·Σf) × 100."],
  ["Gap:", "no plot between 1 and 25% – every inoculated plot is High or Very high."],
  ["So:", "on this date a correlation with DI is mostly healthy vs diseased, plus the 27–67% spread among diseased plots."]]),
  { x: 8.0, y: 2.85, w: 4.83, h: 3.5, fontSize: 13.5, paraSpaceAfter: 8 });
note(s, "Split by whole plots (methodology Step D1): test = 4 of 12 healthy and 11 of 36 inoculated plots, all sowing dates and varieties.", 6.45);

// 3 ------------------------------------------------------------------ workflow
content("Eleven steps, each with its own output file");
const st = [["1 Split", "01_plot_split", GREY], ["2 Plot pixels", "02_plot_pixel_counts", GREY], ["3 PCA (TRAIN)", "03_pca_*", BLUE], ["4 GLCM 24", "04_texture_24_…", BLUE], ["5 + DI", "05_texture_24_…_DI", GREY],
  ["6 z-score (TRAIN)", "06_zscore_*", BLUE], ["7 |r| > 0.9", "07_r09_filter_train", RED], ["8 mRMR", "08_mrmr_TF1_TF6", GREEN], ["9 TTFI search", "09_ttfi_candidates", GOLD], ["10–11 Final", "10_TF1_TF6_TTFI_per_plot", ORANGE]];
st.forEach((b, i) => { const r = Math.floor(i / 5), c = i % 5, w = 2.2, x = 0.5 + c * 2.53, y = 1.35 + r * 1.9;
  card(s, x, y, w, 1.45, b[0], b[1], b[2], 11.5); if (c < 4) arrowR(s, x + w + 0.045, y + 0.6); });
tb(s, rb([["GLCM:", "3 × 3 window, distance 1, 0/45/90/135°, 64 grey levels, only crop–crop pixel pairs; 8 measures × PC1–PC3 = 24 features."],
  ["Learned on TRAIN only:", "PCA loadings, grey-level range, z-score mean and SD, |r| filter, mRMR, TTFI formula."],
  ["Final file:", "10_TF1_TF6_TTFI_per_plot.csv (values) and …_zscore.csv (model input), 48 plots, no missing values."]]),
  { x: 0.5, y: 5.2, w: 12.33, h: 1.75, fontSize: 13.5, paraSpaceAfter: 5 });

// 4 ------------------------------------------------------------------ crop pixels
content("Crop pixels per plot: the third sowing date has much less canopy");
s.addChart(pres.charts.BAR, [{ name: "Crop share of plot (%)", labels: ["D1", "D2", "D3", "D4"], values: ["D1", "D2", "D3", "D4"].map((k) => +(D.frac[k] * 100).toFixed(0)) }],
  Object.assign({ x: 0.5, y: 1.25, w: 6.3, h: 5.2, barDir: "col", chartColors: [H.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0\"%\"",
    showTitle: true, title: "Mean share of crop pixels in the plot polygon, by sowing date", titleFontSize: 13, titleColor: "1F2A37", showLegend: false,
    valAxisMinVal: 0, valAxisMaxVal: 80, valGridLine: { color: "E3E8EF", size: 0.75 }, catGridLine: { style: "none" }, catAxisLabelFontSize: 13, valAxisLabelFontSize: 11, dataLabelFontSize: 13 }, axis));
tb(s, rb([["Range:", `${(D.fracmin * 100).toFixed(0)}–${(D.fracmax * 100).toFixed(0)}% of the polygon is crop; soil and grasses were masked to 0 in ENVI.`],
  ["Fewest crop pixels:", "plots 4 (3 599 px), 37 (5 082), 17 (5 801), 48 (6 839) – still thousands of pixels for the GLCM."],
  ["D3 plots:", "only 26% crop on average; texture is computed on crop pixels only, but a sparse canopy has more edges, which raises contrast and entropy."],
  ["Check:", "open D3 plots in ENVI to confirm the mask did not remove crop."]]),
  { x: 7.1, y: 1.35, w: 5.73, h: 5.3, fontSize: 13.5, paraSpaceAfter: 8 });

// 5 ------------------------------------------------------------------ PCA
content("PCA of training-plot crop pixels: PC1–PC3 keep 96% of the variance");
const step = 2, idx = D.wl.map((_, i) => i).filter((i) => i % step === 0);
s.addChart(pres.charts.LINE, ["PC1", "PC2", "PC3"].map((n, k) => ({ name: `${n} (${[59.6, 32.4, 4.0][k]}%)`, labels: idx.map((i) => String(Math.round(D.wl[i]))), values: idx.map((i) => D.pc[k][i]) })),
  Object.assign({ x: 0.5, y: 1.2, w: 7.9, h: 5.4, chartColors: [H.accent1, H.accent2, H.accent3], lineSize: 2, lineDataSymbol: "none",
    showTitle: true, title: "Loadings of PC1–PC3 by wavelength (nm)", titleFontSize: 13, titleColor: "1F2A37", showLegend: true, legendPos: "b", legendFontSize: 12,
    valGridLine: { color: "E3E8EF", size: 0.75 }, catGridLine: { style: "none" }, catAxisLabelFrequency: 25, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10 }, axis));
card(s, 8.7, 1.3, 4.13, 1.25, "PC1 · 59.6%", "brightness: high loadings 700–1300 nm (NIR plateau)", BLUE, 12);
card(s, 8.7, 2.7, 4.13, 1.45, "PC2 · 32.4%", "400–900 nm (−) against 920–1330 nm (+); sign changes at the 898 → 916 nm join", ORANGE, 12);
card(s, 8.7, 4.3, 4.13, 1.25, "PC3 · 4.0%", "SWIR 1460–2400 nm and red edge 700–720 nm", GREEN, 12);
tb(s, "Check: 898–916 nm is where the VNIR and SWIR detectors of the Co-Aligned camera meet. A sign change exactly there may mean PC2 partly measures a small offset between the two detectors rather than the canopy.",
  { x: 8.7, y: 5.65, w: 4.13, h: 1.35, fontSize: 11.5, italic: true, color: H.accent5 });

// 6 ------------------------------------------------------------------ |r| filter
content("Step 7: |r| > 0.9 filter keeps 9 of the 24 texture features");
const lab = D.rfeat.map((f) => f.replace("_", " "));
s.addChart(pres.charts.BAR, [
  { name: "kept", labels: lab, values: D.rval.map((v, i) => (D.rkept[i] ? v : 0)) },
  { name: "removed (near copy)", labels: lab, values: D.rval.map((v, i) => (D.rkept[i] ? 0 : v)) }],
  Object.assign({ x: 0.5, y: 1.15, w: 8.2, h: 5.85, barDir: "bar", barGrouping: "stacked", chartColors: [H.accent1, "C5CCD6"], catAxisOrientation: "maxMin",
    showTitle: true, title: "|r| with DI on the 33 training plots", titleFontSize: 13, titleColor: "1F2A37", showLegend: true, legendPos: "b", legendFontSize: 11,
    valAxisMinVal: 0, valAxisMaxVal: 0.4, valGridLine: { color: "E3E8EF", size: 0.75 }, catGridLine: { style: "none" }, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10 }, axis));
tb(s, rb([["Strongest:", "PC3 correlation |r| = 0.35, PC1 variance 0.32, PC1 correlation 0.30 – all weak."],
  ["Removed:", "contrast, dissimilarity and homogeneity were near copies of variance (|r| > 0.9 between them); ASM of entropy."],
  ["Kept (9):", "PC3 correlation, PC1 variance, PC1 correlation, PC2 variance, PC1 mean, PC1 entropy, PC3 homogeneity, PC2 mean, PC3 mean."]]),
  { x: 8.95, y: 1.35, w: 3.88, h: 5.5, fontSize: 13, paraSpaceAfter: 8 });

// 7 ------------------------------------------------------------------ mRMR
content("Step 8: mRMR selects TF1–TF6");
table(s, [[hdr("TF"), hdr("Texture feature"), hdr("|r| with DI (train)"), hdr("MI with DI"), hdr("AUC healthy vs diseased"), hdr("|r| with crop age (DAS)")],
  [cell("TF1", { bold: true }), L("PC3 homogeneity"), cell("0.18"), cell("0.096"), cell("0.55"), cell("0.65", { bold: true, color: H.accent5 })],
  [cell("TF2", { bold: true }), L("PC2 mean"), cell("0.15"), cell("0.000"), cell("0.61"), cell("0.06")],
  [cell("TF3", { bold: true }), L("PC1 mean"), cell("0.29"), cell("0.012"), cell("0.79", { bold: true, color: H.accent3 }), cell("0.46")],
  [cell("TF4", { bold: true }), L("PC1 entropy"), cell("0.26"), cell("0.000"), cell("0.71"), cell("0.03")],
  [cell("TF5", { bold: true }), L("PC3 mean"), cell("0.13"), cell("0.054"), cell("0.54"), cell("0.69", { bold: true, color: H.accent5 })],
  [cell("TF6", { bold: true }), L("PC2 variance"), cell("0.29"), cell("0.000"), cell("0.63"), cell("0.67", { bold: true, color: H.accent5 })]],
  { x: 0.5, y: 1.3, w: 12.33, colW: [0.8, 2.6, 2.1, 1.7, 2.6, 2.53], rowH: 0.48, fontSize: 13 });
card(s, 0.5, 4.95, 4.0, 1.85, "Mutual information ≈ 0", "for 3 of the 6; with 33 plots the MI estimate is noisy, so mRMR passed over PC3 and PC1 correlation (highest |r|)", RED, 12);
card(s, 4.67, 4.95, 4.0, 1.85, "Crop age, not disease", "TF1, TF5 and TF6 follow DAS (|r| 0.65–0.69): they change with sowing date and growth stage", RED, 12);
card(s, 8.83, 4.95, 4.0, 1.85, "Best single TF", "TF3 PC1 mean: AUC 0.79 between healthy and diseased training plots", GREEN, 12);

// 8 ------------------------------------------------------------------ TTFI
content("Step 9: TTFI = (PC1 mean + PC1 entropy) / PC3 homogeneity");
const xs = D.tr.map((p) => p[0]).concat(D.te.map((p) => p[0]));
s.addChart(pres.charts.SCATTER, [{ name: "DI", values: xs },
  { name: "training plots (33)", values: D.tr.map((p) => p[1]).concat(D.te.map(() => null)) },
  { name: "test plots (15)", values: D.tr.map(() => null).concat(D.te.map((p) => p[1])) }],
  Object.assign({ x: 0.5, y: 1.15, w: 7.4, h: 5.85, chartColors: [H.accent1, H.accent2], lineSize: 0, lineDataSymbol: "circle", lineDataSymbolSize: 8,
    showTitle: true, title: "TTFI against plot DI (%)", titleFontSize: 13, titleColor: "1F2A37", showLegend: true, legendPos: "b", legendFontSize: 12,
    valAxisMinVal: 100, valAxisMaxVal: 190, catAxisMinVal: 0, catAxisMaxVal: 70, showValAxisTitle: true, valAxisTitle: "TTFI", showCatAxisTitle: true, catAxisTitle: "plot DI (%)",
    valAxisTitleFontSize: 12, catAxisTitleFontSize: 12, valGridLine: { color: "E3E8EF", size: 0.75 }, catGridLine: { style: "none" }, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11 }, axis));
table(s, [[hdr("Measure"), hdr("Value")],
  [L("r with DI, training plots"), cell("−0.46")], [L("r with DI, test plots (report only)"), cell("−0.63")],
  [L("AUC healthy vs diseased (train)"), cell("0.82", { bold: true, color: H.accent3 })], [L("r within diseased plots only"), cell("0.04", { bold: true, color: H.accent5 })],
  [L("|r| with crop age (DAS)"), cell("0.02")]],
  { x: 8.2, y: 1.3, w: 4.63, colW: [3.13, 1.5], rowH: 0.45, fontSize: 12.5 });
tb(s, "TTFI1 won among 360 candidates (all 360 had a stable denominator). PC1 entropy (≈ 2) adds little to PC1 mean (≈ 31), so TTFI ≈ PC1 mean / PC3 homogeneity.",
  { x: 8.2, y: 4.2, w: 4.63, h: 1.5, fontSize: 12.5, color: "44505F" });
tb(s, "Diseased plots have lower TTFI; it does not rank them by severity.", { x: 8.2, y: 5.75, w: 4.63, h: 0.9, fontSize: 13, bold: true, color: H.dk2 });

// 9 ------------------------------------------------------------------ meaning
content("What the 24 February result means");
card(s, 0.5, 1.3, 6.05, 1.65, "Texture detects disease", "TTFI and PC1 mean separate healthy from diseased training plots (AUC 0.82 and 0.79)", GREEN, 13);
card(s, 6.78, 1.3, 6.05, 1.65, "Texture does not grade severity", "within the 36 diseased plots TTFI has r = 0.04 with DI; there are no 1–25% plots to learn the low end", RED, 13);
card(s, 0.5, 3.15, 6.05, 1.65, "Crop age mixes in", "TF1, TF5, TF6 track sowing date (|r| 0.65–0.69); DI also rises with crop age in diseased plots (r = 0.38)", GOLD, 13);
card(s, 6.78, 3.15, 6.05, 1.65, "Few plots for selection", "33 training plots: weak |r| (≤ 0.35) and MI ≈ 0 make TF1–TF6 unstable – another sample could pick other features", GOLD, 13);
tb(s, rb([["Use TF1–TF6 and TTFI as:", "candidate texture inputs for Objective 2, together with spectral features; the model decides their weight."],
  ["Report:", "the |r| values, AUC and the crop-age link alongside the features, as on these slides."]]),
  { x: 0.5, y: 5.05, w: 12.33, h: 1.6, fontSize: 14, paraSpaceAfter: 6 });

// 10 ----------------------------------------------------------------- next steps
content("Next steps");
const nx = [["1", "Run the same code on 11 Feb, 3 Mar and 13 Mar", "change HDR_FILE, DI_FILE, OUT_DIR, DAS and stage in Step 0"],
  ["2", "Select on all 4 dates together", "132 training plot-dates instead of 33 – mRMR and TTFI become far more stable; one fixed TF1–TF6 and TTFI for all dates"],
  ["3", "Check the detector join", "compare PCA on 400–898 nm only (as in Ma et al., who used a VNIR camera) with the full range"],
  ["4", "Check the D3 mask", "confirm in ENVI that the low crop share of D3 plots is real canopy"],
  ["5", "Spectral features and Objective 2", "bands, indices, red edge, CR; then SVM/SVR, RF, k-NN, PLS on the training plots"]];
nx.forEach((r, i) => { const y = 1.3 + i * 1.08;
  s.addShape(pres.shapes.OVAL, { x: 0.6, y: y + 0.12, w: 0.62, h: 0.62, fill: { color: i < 2 ? H.accent2 : H.accent1 }, line: { color: "FFFFFF" } });
  tb(s, r[0], { x: 0.6, y: y + 0.12, w: 0.62, h: 0.62, fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  tb(s, [{ text: r[1], options: { bold: true, color: H.dk2, fontSize: 16, breakLine: true } }, { text: r[2], options: { fontSize: 13, color: "44505F" } }], { x: 1.45, y, w: 11.3, h: 0.95, valign: "middle" }); });

(async () => {
  const out = process.argv[2] || "deck3.pptx";
  await pres.writeFile({ fileName: out });
  const { applyTheme } = require("/root/.claude/skills/synced/4f45d97b-0a27-4cd4-81ca-4f53ae4b645e_3447a982-a016-432c-b6ed-4390ec73d1e4/pptx/scripts/apply_theme.js");
  await applyTheme(out, THEME);
  console.log("written", out);
})();
