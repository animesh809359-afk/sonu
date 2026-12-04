# Reading notes: plant spectral / thermal sensing papers

All numbers below come from the paper texts. Notes written while reading the full text of each paper.

---

## 1. Leinonen & Jones (2004). Combining thermal and visible imagery for estimating canopy temperature and identifying plant stress. *J. Exp. Bot.* 55(401):1423–1431. doi:10.1093/jxb/erh146

**Question.** How can leaf pixels be separated from background in thermal images in an automated, objective way, so that thermal stress indices and temperature distributions are computed only over leaves?

**Material.**
- Greenhouse: *Vicia faba* (broad bean) in pots. Control (watered daily), 1 day without water, and 2 days without water. 10 plants per treatment.
- Field: *Vitis vinifera* (cvs Moscatel and Castelão) at Pegões, Portugal (July 2001). Non-irrigated (NI) vs fully irrigated (FI, 100% ETc).

**Sensors.** Infrared Solutions SnapShot 225 thermal imager (8–12 µm, 120×120 px, 14-bit, emissivity 0.95, pixel SD < 0.35 °C). Dycam Agricultural Digital Camera (red/NIR) in the greenhouse; Canon Ixus RGB camera in the field. Stomatal conductance (gs) measured with an AP4 porometer (5 leaves per plant).

**Method.**
1. Drift correction: subtract an out-of-focus lens-cap reference image, then add back its mean.
2. Co-registration in ENVI: about 4 manually picked ground control points (leaf tips), first-order polynomial warp, nearest-neighbour resampling of the visible image onto the 120×120 thermal grid.
3. Supervised classification of the visible image.
   - Spectral Angle Mapper (SAM) in the greenhouse: needs one training class only and is insensitive to illumination.
   - Minimum Distance in the field: brightness is needed there to split sunlit from shaded leaves.
4. Apply the leaf mask to the thermal image and extract temperature statistics.
5. References: a Vaseline-covered branch as the dry reference (no transpiration) and a water-sprayed plant as the wet reference.
6. Indices:
   - CWSI = (Tplant − Twet)/(Tdry − Twet)
   - IG = (Tdry − Tplant)/(Tplant − Twet). IG is theoretically linear in conductance: IG = g_lw(r_aW + (s/γ)r_HR).
7. Comparison: the older threshold method of Jones et al. (2002), which keeps every pixel whose temperature lies between Twet and Tdry.

**Key results.**
- SAM maximum-angle trade-off (Table 1):
  - Angle 0.05: plant accuracy 36%, background accuracy 98%.
  - Angle 0.1: 57% / 98%.
  - Angle 0.2: 76% / 96%.
  - Angle 0.3: 90% / 95%.
  - Angle 0.4: 96% / 92%.
- A looser angle lets in more mixed edge pixels. These raise the estimated plant temperature (17.8 → 18.2 °C) and the wet-reference temperature (15.6 → 16.5 °C). The dry reference stays near 22.8 °C because its temperature is close to the background's.
- Recommendation: use a strict (small-angle) classification.
- Index vs gs: IG was linear and CWSI non-linear, as theory predicts. The threshold method gave a narrower index range, a steeper slope and a weaker correlation, because the background was close to Tdry and got counted as plant.
- Grapevine: temperature variance was higher in shaded than in sunlit leaves, and NI vines were hotter and more variable than FI vines. This is consistent with Fuchs (1990): temperature variance rises as stomata close.

**Contribution.** Early, foundational demonstration of thermal + visible co-registration with pixel classification. It is the conceptual ancestor of the RGB-mask approach in Zhang et al. (2019). It also proposes temperature variance as a stress index, which reappears later as CTSD/CTCV.

**Limitations.** Manual GCP selection. Small 120×120 thermal sensor, hence many mixed pixels. The visible spectrum cannot separate wet/dry reference leaves from the plant, so those regions had to be drawn by hand. Short-term greenhouse stress only. The gs relationship is shown in figures but no statistics are reported.

---

## 2. Zhang, Niu, Zhang, Han, Li, Tang & Peng (2019). Maize canopy temperature extracted from UAV thermal and RGB imagery and its application in water stress monitoring. *Front. Plant Sci.* 10:1270. doi:10.3389/fpls.2019.01270

**Question.** Can co-registered UAV RGB imagery remove soil and mixed pixels from UAV thermal imagery of maize before full canopy cover? And can indicators that need only Tc (no meteorological data) track water stress?

**Site and design.**
- 1.13 ha field in Ordos, Inner Mongolia. Maize cv. Junkai 918, 0.58 m rows, center-pivot irrigation.
- Late vegetative stage (V7–VT, DOY 184–206). Five treatments: FI (TRT 1), MDI (TRTs 2 and 4), SDI (TRTs 3 and 5).
- 3 plots × 3 sites per treatment, giving 45 samples per day.
- Flights on DOY 185 (not yet stressed) and DOY 193 (stressed), 11:00–13:00.
- Heavy rain (146 mm) fell after DOY 198.

**Sensors.**
- Thermal: FLIR Vue Pro R 640 (640×512 px, 7.5–13.5 µm, ±5 °C accuracy, 0.05 °C NETD) on a hexacopter. 60 m altitude, 7.8 cm GSD, 85% overlap.
- RGB: DJI Phantom 4 Pro at 50 m, 1.25 cm GSD, 90% overlap.
- Mosaicking in Pix4D, with 5 RTK ground control points.
- Ground truth: Raytek ST60+ handheld infrared thermometer (emissivity 0.97), AP4 porometer (gs), LAI-2200C (LAI), and gravimetric soil water content (SWC) at 6 depths down to 90 cm.

**Method: RGRI-Otsu.**
1. Compute the red–green ratio index, RGRI = R/G, on the RGB image.
2. Apply an Otsu threshold to get a binary fractional vegetation cover (FVC) mask.
3. Resample the mask from 1.25 to 7.8 cm by nearest neighbour, which creates no mixed pixels.
4. Multiply the mask with the thermal image.

**Temperature calibration.** Black and white boards plus water were imaged at 10–60 m altitude. Apparent temperature fell by 5.4–6.9 °C over that range. Regression slope was about 1.30, with an intercept that changes with altitude, so a separate calibration model is needed for each flight height.

**Indicators (Tc only).**
- Tc.
- DANS = Tc − 28 °C (degrees above non-stress; 28 °C is the ARS non-stress threshold for maize).
- CTSD = standard deviation of canopy pixel temperatures.
- CTCV = CTSD/Tc.

**Key results.**
- Extracted Tc vs ground truth (DOY 193): R² = 0.94, RMSE = 0.7 °C, n = 15. But slope = 0.71 and intercept = 9.53. Extraction under-estimates below 32.9 °C and over-estimates above it.
- Proposed explanation: unstressed maize has flat leaves, so the view includes more shaded soil and leaves (cooler). Stressed maize has curled leaves, exposing more sunlit soil (hotter). Mixed pixels remain.
- R² against gs (all p < 0.01): Tc and DANS 0.76; CTSD 0.62; CTCV 0.54.
- R² against LAI: Tc and DANS 0.77; CTSD 0.61; CTCV 0.46.
- Against SWC: significant only at 10–30 cm depth. Best at 20 cm: Tc and DANS 0.53, CTSD 0.47, CTCV 0.46.
- Mean Tc on DOY 193: FI 27.1 °C, MDI 33.2 °C, SDI 38.9 °C. Ground truth: 29.4 / 32.7 / 35.3 °C.
- Ground-truth gs on DOY 193: 0.60 / 0.24 / 0.17 mol m⁻² s⁻¹.

**Contribution.** A simple, reproducible RGB-mask pipeline for UAV thermal imagery. It shows that indicators needing no weather data (Tc, DANS) work about as well as is needed within a single day.

**Limitations.**
- Only 2 flight days and n = 15 for the validation regression.
- DANS is just Tc shifted by a constant, so its R² is identical to Tc's.
- Indicators were not normalised for weather, so transfer across days or seasons is untested.
- Residual mixed-pixel bias and unexplained TRT 4 anomaly (hottest plot).
- Handheld IRT is not a perfect ground truth (32 °C lower limit, ±1 °C).
- No comparison with CWSI.

---

## 3. Anderegg, Hund, Karisto & Mikaberidze (2019). In-field detection and quantification of Septoria tritici blotch in diverse wheat germplasm using spectral–temporal features. *Front. Plant Sci.* 10:1355. doi:10.3389/fpls.2019.01355

**Question.** Spectra taken at a single date confound disease with genotype (morphology, canopy structure), phenology (heading, senescence) and environment. Can plot-level *temporal changes* in canopy reflectance detect and quantify STB (*Zymoseptoria tritici*) robustly across diverse wheat?

**Hypotheses.**
- H1: relative change over time within a plot removes structural confounding.
- H2: STB-insensitive indices can serve as a phenology baseline to correct STB-sensitive indices.
- H3: the sequence of changes is specific to STB.

**Design.**
- ETH field phenotyping platform (FIP), Lindau-Eschikon, 2017–18 season.
- 18 genotypes (subset of the GABI panel), split-plot design: inoculated vs not inoculated (fungicide control), 2 replicates, 72 plots.
- Inoculation: mix of 4 strains, 10⁶ spores/ml, on 21 May 2018.
- Independent validation: 330 GABI varieties (~360 essentially disease-free plots).
- Separate-year validation: 2016 natural infection, 592 plots.

**Measurements.**
- ASD FieldSpec 4 (350–2500 nm, 25° FOV, ~0.4 m above canopy). 14 dates from heading to maturity, about one every 3 days.
- STB reference: visual incidence on 30 tillers × conditional severity (PLACL from flatbed leaf scans), measured at t1–t5. The response variable was severity at t3 (19 June).
- Season was dry: 52% of normal rainfall.

**Benchmark: single-date models.** Full spectrum, 6 nm bins.
- PLS-DA classification: internal accuracy (acc_int) ≥ 0.96 on all dates, already at 9 days after inoculation (pre-symptomatic).
- But accuracy on independent genotypes (acc_gen) was much lower except in late stay-green (10–22 June, acc_gen ≥ 0.88).
- Models transferred poorly to other dates.
- VIP shifted over time: NIR → SWIR, plus the red edge and ~535 nm.
- Best severity regression: Cubist on 19 June spectra, R² = 0.67, RMSE = 0.061, using only R748, R766, R892 and R1084. NIR is not disease-specific.

**Spectral–temporal method.**
1. Compute SVIs; 57 had a usable temporal trend.
2. Scale each SVI per plot to 0–10 and express time as thermal time after heading.
3. Fit a constrained Gompertz curve: S = 10·exp(−exp(−b(t − M))).
4. Extract key time points (M, t85) and change parameters (b, dur).
5. Classify each SVI as STB-insensitive (smallest treatment difference) or STB-sensitive.
6. Features = differences in key time points, or ratios of change parameters, between sensitive and insensitive SVIs. 278 features in total.
7. Select features by recursive feature elimination (RFE).

**Key results.**
- PLS-DA on spectral–temporal features: acc_int = 1.00, acc_gen = 0.86 (304/353 correct).
- Severity: PLS R² = 0.71, RMSE = 0.068 when trained on inoculated plots only. Cubist with control plots included was chosen as best overall, because it was less biased and showed no spatial artefacts on the panel.
- The single best feature was ΔM(MCARI2 − SIPI): green-LAI loss relative to senescence-driven pigment change. Adding more features gave little gain.
- That same feature correlated with PLACL in the 2016 contrasting environment: r = 0.53, p < 0.001, n = 592.
- STB-insensitive indices: FII (flowering intensity index, R475 vs R365), SIPI, PRInorm, R780/R740.
- STB-sensitive indices: water indices (WI, NDWI, DSWI), MCARI2, PSRI, NDVI, HI.

**Contribution.** A general idea: relying on *relative temporal dynamics* and normalising by a disease-insensitive phenology index lets one feature with a physiological meaning generalise across genotypes and years.

**Limitations.**
- Small calibration set (72 plots).
- Independent validation only tested specificity (healthy plots).
- Single dry season with one disease; H3 (disease specificity) not confirmed against other stresses.
- Non-imaging, hand-held sensor; scaling to UAVs is untested.
- Possible fungicide effects on the controls.

---

## 4. Nițu, Florea, Ivanovici & Racoviteanu (2025). NDVI and beyond: vegetation indices as features for crop recognition and segmentation in hyperspectral data. *Sensors* 25:3817. doi:10.3390/s25123817

**Question.** Are common vegetation indices redundant with NDVI? How discriminative are they as features for classifying crops?

**Indices (10).** NDVI, SAVI (L = 0.5), GNDVI, DVI, EVI, LAI (= 3.618·EVI − 0.118; the authors note this is not a VI and is a linear function of EVI), VARI, ARVI (γ = 1.7), GEMI, GARI.

**Unsupervised part.**
- PRISMA satellite hyperspectral, 30 m, 4 dates in 2024 over Brașov, Romania.
- Land cover drawn by hand: agriculture 1.25 M px, forest 1.0 M px, alpine pasture 130 k px, urban 124 k px.
- Each VI compared with NDVI using L2 distance, Pearson, Spearman and SSIM, plus a D'Agostino–Pearson normality test and a Wilcoxon signed-rank test.
- Findings:
  - SAVI is most correlated with NDVI, then GNDVI. Pearson NDVI–GNDVI > 0.95 in agriculture.
  - LAI is the most distant from NDVI.
  - Indices are most similar in urban areas and least similar in forest (this reverses their earlier conference result).
  - Wilcoxon p ≤ 10⁻²¹⁸ everywhere, i.e. "different". This is trivial with about a million pixels.
  - Authors' heuristic thresholds: correlation > 0.9 means redundant; 0.6–0.9 partly similar; < 0.6 discriminative.

**Supervised part.**
- UAV-HSI dataset: Pika L sensor, 385–1034 nm, 200 bands, 96×96 tiles (346 train / 87 test), 30 crop classes, imbalanced.
- Pixel-wise classification with RF, SVM, MLP and GBM, tuned by grid search.
- Accuracy with 10 VIs: 58.7–59.4% for all four classifiers.
- For comparison: RAW 187 bands 61–70% (RF 69.98%), PCA-10 39.9–69.4%, mRMR-10 43–62%.
- Importance:
  - Impurity-based (RF, GBM): NDVI dominates.
  - Permutation: RF ranks NDVI > GNDVI > GARI > VARI; GBM ranks LAI > EVI > SAVI > NDVI; MLP ranks NDVI > GNDVI > VARI; SVM ranks LAI > NDVI > ARVI.

**Contribution.** A broad, two-scale (satellite and UAV) comparison combining redundancy and discriminative analyses.

**Limitations (several are worth critiquing).**
- Only 4 bands (B, G, R, NIR) feed all 10 VIs, so the VIs are deterministic functions of the same 4 numbers. EVI and LAI are perfectly correlated.
- No spatial or temporal features.
- 0.6–0.9 correlation thresholds are ad hoc.
- Significance tests on millions of pixels are uninformative.
- Some labels inconsistent: "average accuracy" is said to be 55–58% in the text but 58.7–59.4% in Table 1. "NDBI" appears where NDVI is meant. Some claims in the conclusions contradict the tables (e.g. which VIs are most distinct).
- "Cross-sensor consistency" is asserted rather than tested.
- No SWIR or thermal indices, and authors acknowledge physics was set aside.

---

## 5. Falcioni, Demattê & Nanni (2026). VIS–NIR–SWIR proximal spectroradiometry coupled with machine learning and deep learning for ornamental plant identification and classification. *ACS Omega* 11:57197–57212. doi:10.1021/acsomega.6c05120

**Question.** Can contact reflectance spectra (400–2400 nm) classify ornamental phenotypes? Which wavelengths matter, and how much accuracy is lost with a compact band set?

**Data.**
- 900 spectra, one per plant (100 per class), balanced across 9 classes:
  - *Epipremnum aureum* (pothos): Green, Lime, Variegated, Green-Albino.
  - *Euphorbia pulcherrima* (poinsettia bracts): Albino, Green–Red, Red.
  - *Pelargonium zonale* (geranium) leaves.
  - *Hibiscus rosa-sinensis* leaves.
- ASD FieldSpec 3 with plant probe (contact), 1 nm, 2001 variables.
- Savitzky–Golay smoothing (window 11, order 2). SNV available but not used.
- Fixed stratified split 35/35/30 (315 train / 315 validation / 270 test).

**Analyses.** Class-mean spectra; PCA (PC1–3 = 97.11% of variance, loadings at 1377–1380, 1597–1602, 1922–1931 and 543–552 nm); one-vs-rest correlation; hierarchical clustering; ReliefF (k = 20) selecting 16 bands at 547–562 nm. ANOVA's strongest band was 1448 nm (η² = 0.633). Many classical classifiers and 10 1D deep-learning architectures (25 epochs maximum, shared training budget).

**Key results.**
- Full spectrum: best was a wide neural network, macro-F1 82.56%.
- Edge-trimmed (411–2389 nm): linear SVM, 81.99%. McNemar P = 0.5, so equivalent to the full spectrum.
- 16-band green window: best was LDA, 60.77%. Median penalty 26.8 points; lower in 23 of 24 models; P < 0.001.
- Deep learning: MLP_Deep 80.99% F1 (554 k parameters) > MLP_1D > MLP_Wide >> Transformer1D 62.8% > ResNet / BiLSTM / Inception / CNN, down to TCN 42.7%.
- Confusions concentrated among green-centred classes (Green, Variegated, Green-Albino, Geranium) and Green–Red. Hibiscus, Lime and Red were near-perfect.

**Takeaways.** Representation matters more than architecture. Selecting adjacent correlated bands with ReliefF collapses onto one narrow window. A reduced sensor should spread its bands across green, red edge, NIR and SWIR.

**Limitations.**
- Single campaign, single instrument, contact probe.
- Labels mix species, organ and colour, so the classifier may be exploiting any of these.
- Same-dataset hold-out, no external transfer.
- Deep models were barely trained (25 epochs) under one shared budget, which disadvantages sequence models.
- No pigment, water or anatomy measured to back up the mechanistic interpretation.
- ~82% is moderate for a contact lab task.
- Feature selection was done once, outside model tuning.

---

## 6. Eljanyani, Ouzemou, El Battay, Misbah & Chehbouni (2026). Comparative assessment of spectral preprocessing and predictive models for olive leaf nitrogen estimation from laboratory hyperspectral reflectance. *Agronomy* 16:2344. doi:10.3390/agronomy16222344

(Uploaded twice: `17.pdf` and `agronomy-16-02344.pdf` are byte-identical.)

**Question.** For intact olive leaves (sclerophyllous, waxy cuticle, trichomes), which preprocessing and which model family best predict leaf nitrogen content (LNC)?

**Data.**
- cv. 'Haouzia', 13 ha orchard, Haouz Plain, Morocco.
- 120 composite samples (4 trees, ~200 leaves each). July 2024: 40 samples; July 2025: 80 samples.
- Stratified design: 5 blocks × 4 canopy-vigour strata.
- Reference: Kjeldahl LNC. Range 0.46–1.76% DW, mean 1.33 ± 0.28. 74% of samples were below the 1.50% sufficiency threshold.
- ASD FieldSpec 4 Hi-Res with plant probe, 5 spectra per composite averaged.
- Removed bands: <400 nm, 990–1010, 1350–1420, 1800–1950 and >2300 nm, leaving 1658 bands.

**Preprocessing pipelines.**
- Raw.
- P1: SNV + Savitzky–Golay smoothing.
- P2: SG first derivative.
- P3: SNV + first derivative.
- P4: MSC + SG smoothing.
- P5: SNV + detrend + first derivative.

**Models.**
- 9 fixed literature VIs and 3 optimised VIs (best single band, best NDI pair, best DCNI-form triplet), all with selection done inside each fold.
- PLSR on the full spectrum.
- SVR (RBF kernel) on top-K VIP bands.
- 1D-CNN on bands with VIP ≥ 1.5.
- Nested CV (10 outer × 5 inner, stratified), bootstrap CIs, 10× repeated CV with a corrected resampled t-test and Holm adjustment, and leave-one-block-out CV.

**Key results.**
- PLSR R²_CV by pipeline: Raw 0.726, P1 0.745, P4 0.745, P2 0.758, P3 0.780, P5 0.792 (RMSEP 0.127% DW, RPD 2.20).
- No pairwise pipeline difference survives Holm adjustment. The largest gap (Raw vs P5) is 0.019% DW in RMSEP.
- Leave-one-block-out: 0.729–0.776.
- 1D-CNN (P5): 0.754. SVR (P5): 0.698.
- Best fixed VI: MCARI1510, R² 0.605. Best optimised VI: NDI(1646, 1725) under P5, R² 0.734 (RPD 1.95). Opt_1W at 725 nm: 0.682.
- Matched-input control: PLSR restricted to the same VIP bands gave 0.708 (SVR subset) and 0.712 (CNN subset). So most of the gap comes from restricting inputs, not from the architecture.
- VIP ≥ 1: dominated by visible and red edge (495–758 nm). A SWIR cluster at 1134–1146 nm appears only under P3 and P5.
- SWIR-only R² rises from 0.51 (Raw) to 0.77 (P5). Synergy of combining VIS–NIR and SWIR is about 0, i.e. no gain.

**Takeaways.** Scatter correction followed by a derivative helps somewhat. Full-spectrum PLSR is a strong baseline at n = 120. Compare models on matched inputs before concluding that one architecture is better.

**Limitations (stated very carefully by the authors).**
- One orchard, one cultivar, one phenological stage.
- Campaigns pooled, so cross-campaign transfer is untested.
- Lab contact probe only.
- RMSEP (0.127) is larger than the 0.10-point gap between deficiency and sufficiency thresholds, so the model is not yet usable for diagnosis at the threshold.
- Kjeldahl run once per sample.
- CNN fed non-contiguous VIP bands, which defeats the purpose of convolution.
- Bootstrap CIs ignore partition variance.

---

## 7. Roberts, Bahn, Ciuti, Boyce, Elith, Guillera-Arroita, Hauenstein, Lahoz-Monfort, Schröder, Thuiller, Warton, Wintle, Hartig & Dormann (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography* 40:913–929. doi:10.1111/ecog.02881
(file `1.pdf`; review + simulations + case studies; methodological, not crop-specific, but directly relevant to how every other paper here validates)

**Core argument.** When data have dependence structure (space, time, groups/individuals, phylogeny), random k-fold CV gives **over-optimistic error** for two reasons: (1) residual non-independence; (2) less obvious **structural overfitting**: correlated non-causal covariates absorb the structure (e.g., climate stands in for space), which can even hide residual autocorrelation. Parametric fixes (CAR/INLA/GWR, ARIMA, GLMM, PGLS) help estimation but still yield optimistic error, and ML methods (RF, NN) can't include them anyway. **Block CV** (split along the structure) fixes this — but blocks aligned with environmental gradients can force **extrapolation** in predictor space and make errors pessimistic. So the choice depends on the goal (Table 1): interpolation vs extrapolation × with/without new structure.

**Evidence.**
- Box 1 (spatial sim, 50×50 grid, 4 autocorrelated predictors, RF, 100 landscapes): resubstitution and random CV ≪ true RMSE; spatial blocks (10×10, 20×20, 25×50) and buffered LOO (r = 5/8/10) close to true, especially when non-analogue test points removed. **Blocks must be substantially larger than residual autocorrelation range** (~10 cells); buffered LOO needs buffer ≈ autocorrelation range.
- Box 2 (43 elk, GLMM RSF, random-intercept per individual): resubstitution and random-fix CV suggest outstanding performance (ρ near 1); blocking by individual drops performance and raises fold variance; spatially separated individuals → no further drop. **Random effects don't fix CV optimism.**
- Box 3 (phylogenetic sim, 50 spp, true quadratic): random CV/LM pick over-complex models (correct only 12–18%); GLS best for selection (60%); blocked/phylo-buffered LOO good for both selection and realistic error.
- Box 4 (Douglas-fir SDM, RF, AUC): spatial and environmental blocking both induce extrapolation; bigger blocks → lower AUC, and AUC keeps falling well beyond the ~220 km residual-autocorrelation range — attributed to changing underlying structure that the full-data model had overfit (so variograms on full-model residuals underestimate needed block size).

**Practical workflow.** (1) Assess dependence in the **raw** data (variograms, intercept-only mixed models); (2) define the prediction target (new places/times/groups/species and/or new predictor space); (3) block accordingly — blocks ≥ autocorrelation range, as small as otherwise possible; assign blocks to folds systematically or by "optimised random" to balance predictor space; consider anisotropy; (4) run CV; (5) final model = refit on all data (CV error is then conservative) or ensemble of fold models. Also: forecast horizons from varying block size; irregular blocks for clustered/unbalanced data.

**Why it matters for this reading list.** Many papers here (UAV/hyperspectral classification on pixels from the same fields, plots of the same genotype, two-campaign pooled CV in the olive paper, pixel-wise splits in UAV-HSI) are vulnerable to exactly this optimism. The olive paper's leave-one-block-out check and the STB paper's independent GABI-panel and other-year validation are partial applications of this logic.

---

## 8. Huang, Guan, Luo, Zhang, Zhao, Liang, Huang & Zhang (2014). New optimized spectral indices for identifying and monitoring winter wheat diseases. *IEEE JSTARS* 7(6):2516–2524. doi:10.1109/JSTARS.2013.2294961
(file `2.pdf`)

**Question.** Common VIs respond to generic stress (pigment, structure, water), so they can't tell *which* disease. Can disease-specific indices be built to separate healthy, powdery mildew, yellow rust and aphid-infested wheat?

**Data.** Beijing Xiaotangshan precision-agriculture base; susceptible cultivars inoculated in early April (yellow rust, powdery mildew; aphids also on cv. Jingdong 8). Leaf reflectance by ASD FieldSpec + Li-Cor 1800-12 **integrating sphere**, 5 spots/leaf, analysed 400–1000 nm (RELIEF-F search further limited to 400–800 nm because 750–1000 nm bands are highly inter-correlated). Leaf DI from photographed lesion ratio (10 classes). Canopy validation: ASD FieldSpec Pro at 1.3 m, clear sky 10:00–14:00; yellow-rust canopy DI from 20 plants/plot (9-level scale), 55 samples.

**Index form (NSI).** NSI = weighted single most-relevant band + normalized difference of two bands, where one band comes from the top-10% and one from the bottom-10% RELIEF-F-weighted wavelengths, ≥50 nm apart; weights searched (e.g., 0.5).
- HI (healthy) = f(R403, ND(402, 739))
- PMI (powdery mildew) = f(R738, ND(515, 698))
- YRI (yellow rust) = f(R736, ND(419, 730))
- AI (aphids) = f(R403, ND(400, 735))
Bands cluster at ~400 nm (blue), ~515–550 nm (carotenoid/green), and ~700–740 nm (red edge).

**Results.**
- Leaf-scale threshold classification accuracy: HI 86.5% (κ 0.73), PMI 85.2% (κ 0.57), YRI 91.6% (κ 0.83), AI 93.5% (κ 0.75). Beat MSR, NDVI, NRI, PRI, PhRI, SIPI, NPCI, ARI, RVSI, MCARI (e.g., best generic for healthy vs diseased: PRI 84.9%, NDVI 83.6%; rust/mildew with generic VIs ≈ 50%).
- PMI significantly positively correlated with leaf DI.
- Canopy (different sensor): PMI 82.4%, YRI 84.7%, AI 87.6% — **but thresholds had to be re-fitted per dataset**, and no healthy canopy samples existed for that date so HI wasn't tested.
- YRI → canopy yellow-rust DI: calibration/validation split; validation R² = 0.86.

**Contribution.** Early, widely cited template for **disease-specific spectral indices** using RELIEF-F feature ranking + band-combination search. Ancestor of later "spectral disease index" work (and of the ReliefF band-selection used in the 2026 ornamental paper).

**Limitations.** Small leaf sample (DI spectra on 43 leaves); single site/season; only middle-stage infections; per-dataset threshold re-optimisation (so "transferability" is partial); one-vs-rest thresholds rather than a true multi-class classifier; classification accuracy reported on the same data used to pick bands/thresholds (no independent test for the leaf indices); indices can't handle mixed infections; aphids are a pest not a disease; formula weights partly lost in PDF extraction — check the original equations (2)–(5) before reuse.

---

## 9. Apan, Held, Phinn & Markley (2004). Detecting sugarcane 'orange rust' disease using EO-1 Hyperion hyperspectral imagery. *Int. J. Remote Sens.* 25(2):489–498. doi:10.1080/01431160310001618031
(file `3.pdf`; short Letter)

**Question.** Can **satellite** hyperspectral imagery (EO-1 Hyperion, 30 m) discriminate sugarcane affected by orange rust (*Puccinia kuehnii*)? Which indices work, and can new ones be formulated?

**Data.** One Hyperion scene, 2 April 2002, Mackay, Queensland. Pre-processing: recalibration, band selection, de-streaking, bad-pixel repair → ACORN 4.10 atmospheric correction → MNF smoothing → EFFORT polishing. Diseased fields rated 4 on a 1–5 canopy scale by Mackay Sugar field officers. Polygons → 142 rust pixels + 159 healthy pixels, same variety (Q124) and age. Discriminant function analysis (SPSS); 30% hold-out of pixels for accuracy.

**Indices.** 40 SVIs targeting pigments, leaf structure and water — including 5 new **Disease–Water Stress Indices**: DSWI-1 = R800/R1660; DSWI-2 = R1660/R550; DSWI-3 = R1660/R680; DSWI-4 = R550/R680; DSWI-5 = (R800 + R550)/(R1660 + R680).

**Results.**
- Raw spectra: largest separability in NIR (750–880 nm, 1070 nm), then SWIR (1660, 2200 nm), green (550) and red (680). Rust → lower green and NIR, higher red and SWIR.
- Ranking by structure coefficient with the discriminant function: DSWI-1 (|0.839|), DSWI-2 (0.835), DSWI-5 (|0.811|), MSI (0.803), NDWI-Hyp, NDWI. Single-index hold-out accuracies ~93–95% for the top ones (e.g., DSWI-1 94.9%, NDWI-Hyp 94.9%).
- VNIR-only indices (SIPI, R800/R680, OSAVI, TCARI…) moderate; **red-edge inflection indices (REIP) were poor** (~48–59%).
- Final discriminant function (DSWI-2 + SR695/420 + NDWI-Hyp): **96.9%** hold-out accuracy.
- Interpretation: rust pustules rupture the leaf epidermis → water loss → SWIR (1660 nm) moisture signal is key.

**Contribution.** First (per the authors) hyperspectral mapping of sugarcane disease; origin of the **DSWI family**, which later appears as a disease-sensitive index in the STB temporal study (Anderegg et al. 2019).

**Limitations.** Single image/date; only severe infection (rating 4); pixel-level hold-out from the same polygons → spatially autocorrelated train/test (optimistic, cf. Roberts et al. 2017); healthy vs severely diseased only; authors acknowledge DSWIs would also flag plain water stress (non-specific); 30 m pixels mix canopy and other surfaces; Hyperion SNR limitations.

---

## 10. Ren, Guo, Qian, … & Huang W. (2026). [Wheat stripe rust monitoring by integrating RTM-inverted plant functional traits, vegetation indices and texture features from UAV hyperspectral + thermal imagery]. *Artificial Intelligence in Agriculture* 16:206–223. doi:10.1016/j.aiia.2025.10.006
(file `4.pdf`; exact title not in extracted text — check PDF title page)

**Question.** Are RTM-retrieved **plant functional traits (PTs)** better disease indicators than VIs and GLCM texture features (TFs), and does fusing all three improve stripe rust (*Puccinia striiformis*) severity estimation?

**Data.** Lueyang County, Shaanxi (Qinling southern slopes; overwintering inoculum zone). ~1250 m² field of susceptible cv. 'Mianyang 19', no fungicide, natural infection. **90 ESUs** (60×60 cm). DI from 10 destructively sampled plants/ESU, top 5 leaves, 8-level scale (GB/T 15795-2011); ESUs grouped mild (n=20), moderate (45), severe (25). Ground PTs: SunScan LAI, SPAD → LCC, Dualex Chl/Flav/NBI. **Single date**: thermal + ground on 26 Apr 2024, hyperspectral on 28 Apr (2-day gap justified by hot weather stalling the disease).
- Hyperspectral: Corning microHSI 410 SHARK push-broom, 400–1000 nm, 150 bands, 5 nm FWHM, 40 m → 3.01 cm GSD, on DJI M350 RTK.
- Thermal: Workswell WIRIS Pro Sc, 640×512, 7.5–13.5 µm, 30 mK, ε=0.95, 35 m → 4.45 cm; factory calibration only (DN·0.025 − 100).

**Features.**
- **VIs**: 48 from literature → keep |r| ≥ 0.40 with DI → iterative VIF < 10 → 6 retained: Macc01, TCARI, CRI550, PRIm1, WI, HI_2014 (note NDVI, |r| = 0.728, was dropped for collinearity).
- **TFs**: GLCM (8 stats, 4 directions) on PC1–PC3 (94.5% variance), windows 3×3 to 17×17; correlations rose with window size, **17×17 optimal**; after VIF, 9 TFs (Mea1, Sem1, Mea2, Var2, Con2, Sem2, Mea3, Var3, Con3).
- **PTs** via **hybrid inversion** (PROSPECT-PRO + 4SAIL → simulated LUT → GPR on 5 PCs, ARTMO): CCC, LAI, LCC fitted with **active learning** (Euclidean-diversity sampling) against field measurements (best R²: LCC 0.350, LAI 0.577, CCC 0.596 — CCC > LCC); non-measured Car, Anth, CBC (carbon-based constituents) from a 10,000-spectrum LUT; plus thermal **Tc**. (Water/protein not retrievable — sensor stops at 1000 nm.)

**Results.**
- Ground truth: LCC (R² 0.494), NBI (0.364), LAI (0.249) fall with DI; Tc rises (R² 0.487). Tc vs LAI R² 0.669.
- Inverted PTs trend monotonically mild → severe: CCC 0.752 → 0.533 → 0.402; Car 5.69 → 5.27 → 4.76; LAI 2.89 → 2.34 → 1.87; Tc 27.0 → 28.3 → 29.6 °C; CBC rises.
- 28 models (RF, AdaBoost, GBRT, LASSO × 7 feature sets), 6-fold CV (15 samples/fold, equal-width DI binning).
  - Single sources: PTs best for every algorithm (LASSO: PTs R² 0.593; VIs 0.541; TFs 0.529).
  - **Best: LASSO with PTs+TFs+VIs: R² = 0.628, RMSE = 8.03%, MAE = 6.57%.** Gains over single/paired sources are small (2–19% relative).
  - LASSO > AdaBoost ≈ GBRT > RF (tree ensembles worse at n = 90).
- SHAP by stage; bias: severe cases underestimated, mild/moderate overestimated (regression to the mean).

**Contribution.** Brings forest-disease ideas (Zarco-Tejada/Hornero: PT retrieval + thermal) to crop disease; shows physiological traits beat empirical VIs/textures and combine additively. Useful template for "physiological–spectral–morphological" fusion.

**Limitations.** Single field, single date, single susceptible cultivar, natural infection (DI confounded with spatial position — no spatial-block CV, cf. Roberts et al.); n = 90 with 21+ candidate features and two-step feature screening done on the full dataset before CV (selection leakage → optimistic); modest absolute R² (0.63); 2-day gap between thermal and hyperspectral; PT inversions for LCC weak (R² 0.35) and Car/Anth/CBC unvalidated; thermal uncalibrated beyond factory equation and no weather normalisation; Tc partly a proxy for LAI/soil exposure (as in Zhang et al. 2019).

## 11. Lin, F., Li, B., Zhou, R., Chen, H., Zhang, J. (2024). Early Detection of Rice Sheath Blight Using Hyperspectral Remote Sensing. *Remote Sensing* 16:2047. (file `5.pdf`)

**Question.** Can ground-based canopy hyperspectral reflectance detect rice sheath blight (ShB, *Rhizoctonia solani*) at very early severity (levels 1–3) and tell it apart from healthy canopies? Which wavelengths and indices carry the signal?

**Data.**
- Site: Zhenjiang, Jiangsu, China.
- 2022 (jointing stage, cv. Wuyunjing24): 21 plots (5 inoculated, 3 fungicide-protected, 13 natural); 70 samples.
- 2023 (tillering stage): three cultivars, Wuyunjing24, Huruan1212 and the hybrid Yongyou1245; 38 plots plus 3 naturally diseased fields; 84 samples.
- 154 samples in total, labelled healthy (level 0) or early ShB (levels 1–3) per NY/T 2720-2015.
- Extra check set: 10 leaf-blast and 15 mixed leaf-blast + ShB samples.
- Instrument: ASD FieldSpec 3 held 1 m above the canopy, 5–7 days after inoculation, 10:00–14:00.
- Ground truth: LAI-2200 for LAI; SPAD converted to Cab with Cab = 6.343·e^(0.04379·SPAD) − 6.106.

**Method.**
- Preprocessing:
  - Water-absorption regions removed; kept 400–1319, 1501–1769 and 2021–2337 nm.
  - Each spectrum divided by its mean reflectance.
  - 2023 spectra rescaled to 2022 with a ratio curve from healthy spectra, to remove the between-year offset.
- Stage 1, wavelength selection with three methods:
  - CARS with PLS-DA: 21 bands, best 10-fold CV accuracy 0.85; mostly blue–green, ~995 nm, ~1290 nm and ~2050/2300 nm.
  - SPA: 22 bands, mostly SWIR around 2020–2336 nm.
  - PCA loadings: 10 bands (671, 707, 741, 745, 1224, 1501, 1640, 1700, 2074, 2328 nm).
- Stage 2, refinement:
  - The 51 bands were pooled with 22 disease-related VIs.
  - RF-RFE kept 13 features; these were ranked by Jeffries–Matusita (JM) distance.
  - Correlation analysis then removed any feature with r > 0.9 to a higher-JM feature.
  - Result: **7 features: PSRI, NWI-2, PPR, ARI, R400, R1073, R1149.**
  - The conclusion text says "1049 nm", but the results section says 1149; this looks like a typo in the conclusion.
- Classifiers:
  - SVM: RBF kernel, C = 20, γ = 0.07.
  - RF: 30 trees, max depth 4.
  - LDA: run on the 7 features and on the first 4 PCs.
- Evaluation: precision, recall, F1 and specificity from 10-fold CV.

**Results.**
- ANOVA: ShB significantly lowered Cab (p = 0.037) and LAI (p = 0.001) even at early stages.
- Correlations with growth traits:
  - All 7 features correlated with LAI (p < 0.001); |r| > 0.5 for NWI-2, R1073, R1149 and ARI.
  - Only NWI-2 correlated significantly with Cab (|r| ≈ 0.5).
- Classifier comparison:

  | Model | Recall | F1 | Specificity | Overall accuracy |
  |---|---|---|---|---|
  | SVM | 0.85 | 0.88 | 0.78 | 87% |
  | RF | 0.80 | 0.84 | 0.74 | – |
  | LDA on PCs | 0.76 | 0.76 | 0.68 | – |

  - LDA on PCs did better than LDA on the 7 features.
- Specificity (correctly calling healthy samples healthy) was the weakest metric for every model.
- SVM by cultivar:

  | Cultivar | Recall | Specificity |
  |---|---|---|
  | Huruan1212 | 0.96 | 0.90 |
  | Wuyunjing24 | 0.83 | 0.82 |
  | Yongyou1245 (hybrid; taller, fewer tillers) | – | 0.50 |

- The model separated ShB from leaf blast. In the mixed-infection samples the spectral differences shrank, remaining visible mainly in 900–1300 nm when blast was mild.

**Contribution.**
- A transparent two-stage feature pipeline: supervised plus unsupervised band selection, then importance (RFE), then separability (JM), then redundancy (correlation).
- Physiological interpretation:
  - Early ShB acts through **canopy structure/LAI**: NIR plateau bands and NWI-2. This fits the disease starting on lower sheaths, below the visible top canopy.
  - It also acts through **carotenoid/anthocyanin pigments** (ARI, PSRI), more than through total chlorophyll.

**Limitations / critique.**
- Small sample (154). With 51 + 22 candidate features, CARS, SPA, RFE, JM and correlation filtering were all run on the full dataset, and the same 10-fold CV was then used to report accuracy. This is **selection leakage**: the 87% is optimistic.
- Not a nested CV. Folds are random rather than blocked by plot, field or year (cf. Roberts et al. 2017). No independent test year or site.
- The year-to-year "healthy ratio" adjustment needs labels to compute, so it would not be available in a real deployment.
- Cultivar dependence is strong (specificity 0.50 on the hybrid), so a single model does not generalize across genotypes.
- Severity levels 1–3 are pooled. There is no severity regression and no time-to-detection analysis; "early" means 5–7 days after inoculation rather than presymptomatic.
- Point spectrometer at 1 m: no imaging and no UAV scale-up demonstrated.
- The leaf-blast check used only 10 + 15 samples.

## 12. Zhang, J., Wang, C., Yang, C., Xie, T., Jiang, Z., Hu, T., Luo, Z., Zhou, G., Xie, J. (2020). Assessing the Effect of Real Spatial Resolution of In Situ UAV Multispectral Images on Seedling Rapeseed Growth Monitoring. *Remote Sensing* 12:1207. doi:10.3390/rs12081207 (file `7.pdf`)

**Question.** What ground sampling distance (GSD) is good enough for UAV multispectral monitoring of crop growth? Most earlier GSD studies degraded one image by resampling instead of actually flying higher; does that difference matter?

**Data.**
- Site: Huazhong Agricultural University, Wuhan.
- Three seedling-rapeseed experiments: straw incorporation × N timing; 2 cultivars × 3 sowing dates; 2 cultivars × 3 densities.
- 90 plots, 180 sampling points.
- Five flights on one day (13 Dec 2018, 8–10-leaf stage): DJI M600 + MicaSense RedEdge 3 at 22, 29, 44, 88 and 176 m, giving GSD 1.35, 1.69, 2.61, 5.73 and 11.61 cm.
- Ground references:
  - GreenSeeker NDVI (GS-NDVI; active sensor).
  - AccuPAR LP-80 LAI (0.41–6.15; CV 38%).
  - Ruler plant height (PH).
  - ASD HandHeld 2 spectra, convolved to the camera bands.
- 7 RTK GCPs; 3-panel empirical-line calibration.

**Method.**
- Nine VIs: NDVI, GNDVI, DVI, OSAVI, NDRE, ExG, ExR, ExG−ExR, NDI. Extracted as the mean in a 50 cm buffer.
- Simple linear and exponential regressions against GS-NDVI and LAI, reporting R² and RMSE.
- PH_DSM = DSM minus a constant bare-soil level (Otsu soil mask at 1.35 cm).
- VI×PH_DSM products used for LAI.
- Compared VI_true (flown at a height) with VI_res (1.35 cm image resampled by nearest neighbour).
- Semivariograms (Co/Sill ratio) to diagnose mixed pixels.
- Logged acquisition and processing time per flight.

**Results.**
- RGB-only indices were poor (R² < 0.4). NIR and red-edge indices were good.
- NDRE was best for LAI (R² 0.717 at 1.69 cm) and NDVI was best for GS-NDVI (0.826).
- VI performance was almost flat from 1.35 to 5.73 cm and dropped at 11.61 cm (NDRE–LAI R² 0.670; NDVI–GS-NDVI 0.664).
- Plant height from the DSM:

  | GSD (cm) | PH_DSM vs measured PH, R² |
  |---|---|
  | 1.35 | 0.87 |
  | 2.61 | 0.86 |
  | 5.73 | 0.80 |
  | 11.61 | 0.35 |

- NDRE×PH_DSM for LAI:
  - R² ≥ 0.75 at ≤ 2.61 cm (best 0.757).
  - 0.717 at 5.73 cm.
  - 0.412 at 11.61 cm, worse than NDRE alone.
- Flown versus resampled:
  - NDRE_res ≈ NDRE_true at 2.61–5.73 cm (R² > 0.956, nRMSE < 4.1%).
  - They diverge at 11.61 cm (R² 0.789, nRMSE 9%).
  - Semivariogram Co/Sill < 25% at ≤ 5.73 cm but > 75% at 11.61 cm, indicating mixed pixels and a compressed NDRE distribution.
- Efficiency: 1.35 cm took 7.5 min to fly and 100 min to process; 2.61 cm took 2 min and 35 min, about 3× faster overall.
- Recommendation: about 2.6 cm GSD with NDRE×PH. At coarse GSD, use NDRE alone.

**Contribution.**
- Uses truly flown resolutions instead of synthetic degradation, and shows that **resampling can be over-optimistic at coarse GSD**.
- Quantifies the accuracy–efficiency trade-off.
- Shows that structural (height) information depends on GSD more than spectral VIs do.

**Limitations.**
- One date, one site, one growth stage. Seedling canopy is sparse, so soil fraction drives the results.
- Simple univariate regressions with goodness of fit only; no independent validation set.
- GS-NDVI as a target partly mirrors the UAV NDVI itself (same bands), so it is not a true biophysical variable.
- Auto-exposure darkened the visible bands near bright field edges, which may have unfairly penalised the RGB indices.
- Different flight heights were flown at different times between 10:00 and 14:00, so illumination is confounded with GSD.
- Relevance to disease work: the GSD findings bear on detecting lesions or foci, but disease is not tested here.

## 13. Yue, J., Yang, G., Tian, Q., Feng, H., Xu, K., Zhou, C. (2019). Estimate of winter-wheat above-ground biomass based on UAV ultrahigh-ground-resolution image textures and vegetation indices. *ISPRS J. Photogramm. Remote Sens.* 150:226–244. doi:10.1016/j.isprsjprs.2019.02.022 (file `8.pdf`)

**Question.** Optical VIs saturate at high cover and miss vertically distributed biomass (stems, ears). Can GLCM texture from cheap UAV RGB images at very fine resolution fix the under-estimation of winter-wheat above-ground biomass (AGB) across growth stages?

**Data.**
- Site: Xiaotangshan, Beijing, 2014–15. Two cultivars × 3 irrigation × 4 N levels.
- Three dates: jointing, flag leaf (vegetative) and flowering (reproductive).
- Platform: DJI S1000 + Sony QX100 RGB at 50 m (1.1 cm, resampled to 1 cm), plus ASD FieldSpec 3 canopy spectra per plot.
- Destructive AGB from 20 plants. Calibration = plant groups 2 and 3 (96 samples); validation = group 1 (48 samples).

**Method.**
- 8 Haralick GLCM textures (VAR, EN, DR, HOM, SE, DIS, CON, COR) on R, G and B bands.
- Windows 3×3, 5×5 and 9×9. Images mean-aggregated to 1, 2, 5, 10, 15, 20, 25 and 30 cm.
- 18 VIs: RGB indices (r, g, b, ExR, VARI, GRVI) and hyperspectral indices (NDVI, LCI, EVI2, OSAVI, MCARI, single bands).
- Regressions: multiple stepwise (MSR), PLSR and RF.

**Results.**
- VIs alone:
  - Validation R² 0.59–0.78 (hyperspectral VIs) and 0.65–0.76 (RGB VIs); RMSE 1.2–1.6 t/ha.
  - High-AGB flowering samples were under-estimated: NDVI range was almost the same at flag leaf and flowering while AGB nearly doubled.
- Textures:
  - Resolution mattered much more than window size; the blue band was the best band.
  - Texture–AGB correlations **change sign between 10 and 15 cm**: positive at 1–5 cm (pure leaf/shadow/soil pixels), negative at 15–30 cm (mixed pixels).
  - 5–15 cm textures were weakly informative.
  - Textures alone: R² 0.69 at 1 cm, 0.67 at 30 cm, 0.71 with multiple resolutions combined.
- Best model:
  - Textures + VIs: DIS1, SE30, B460, B560, B670 and EVI2 with MSR gave R² 0.89, RMSE 0.82 t/ha, MAE 0.67 t/ha.
  - No under-estimation at high AGB.
  - nRMSE improved by about 22% versus VIs only and about 21% versus textures only.
  - A UAV-only combination (SE30, r, VARI) gave R² 0.84 and was used for the maps.

**Contribution.**
- Shows that spatial texture carries canopy-structure information complementary to spectra, which reduces VI saturation.
- Shows that the **meaning of texture depends on pixel size relative to row spacing and organ size**. This bears directly on transferring texture features between UAV and satellite scales.

**Limitations.**
- One season, one site, small plots. Validation is a different plant group from the same field, not an independent year or site.
- Stepwise regression over many candidate textures × resolutions × VIs means selection optimism; the validation set mitigates this only partly.
- The hyperspectral VIs come from a ground ASD, not the UAV, so the "combined" model mixes platforms.
- Coarser resolutions were simulated by aggregation, not flown (cf. Zhang et al. 2020, entry 12).
- RGB DN values were used for textures; radiometric consistency across dates is unclear.
- Not a disease paper, but its methods are reusable: texture for lesion patterns and canopy thinning, and the resolution caveat for disease texture features.

## 14. Veys, C., Chatziavgerinos, F., AlSuwaidi, A., Hibbert, J., Hansen, M., Bernotas, G., Smith, M., Yin, H., Rolfe, S., Grieve, B. (2019). Multispectral imaging for presymptomatic analysis of light leaf spot in oilseed rape. *Plant Methods* 15:4. doi:10.1186/s13007-019-0389-9 (file `9.pdf`)

**Question.** Can a low-cost *active* multispectral imager detect light leaf spot (LLS, *Pyrenopeziza brassicae*, hemibiotrophic) on oilseed rape (*Brassica napus*) before symptoms are visible? How much do leaf orientation and plant structure affect detection? (A Brassica disease, so close to mustard.)

**Data (controlled environment).**
- Canopy assay: cv. Charger; 18 inoculated + 5 mock plants; scans at 3–31 days after inoculation (DAI). Visible symptoms appeared at about 24 DAI.
- Detached-leaf assay: 4 cultivars of differing resistance (Bristol 2, Charger 4, Cracker 9, Temple 7); 6 inoculated + 6 mock each; 26–34 DAI. Visible symptoms at about 31 DAI.
- Imager:
  - 36 narrowband LEDs (365–960 nm, FWHM 10 nm) lit in sequence inside a BaSO₄-coated dome; broadband silicon camera.
  - 0.1–0.2 mm/pixel.
  - Photometric-stereo (PS) LEDs give leaf surface normals and 3D shape.

**Method.**
- Background removed with an OSAVI + Otsu mask.
- Infection regions of interest located by thresholding an index:
  - CTR1 = R700/R420 for whole plants, because it is less angle-sensitive.
  - New **LLSI = (R720 − R530 − R830)/(R720 + R530)** for flat leaves.
- Pixel spectra sampled within the ROIs: 690 for plants, 435 for leaves.
- Preprocessing: Savitzky–Golay (window 7, 5th order), then SNV.
- Correlation-based feature selection (CFS).
- Classifiers:
  - RBF-SVM: 50/50 train/test, 10-fold CV for tuning, averaged over 100 runs.
  - **One-class SVM novelty detection (ND-SVM)**: trained on controls only, calibrated with isotonic regression.

**Results.**
- Mean whole-plant spectra did not differ from controls, because early infection covers only about 15% of leaf area and inoculated leaves become occluded. ROI-targeted spectra did show differences.
- Selected wavelengths: 520, 540, 580, 610, 630, 650 and 770 nm (chlorophyll and carotenoid regions).
- Conventional SVM (cv. Charger, all dates pooled):
  - Plants / leaves: indices 37–60% / 55–75%; LLSI 59.5% / 75%.
  - Full spectra 60% / 72%; CFS-selected bands 62% / 75%.
- ND-SVM versus SVM over time on whole plants:

  | DAI | SVM | ND-SVM |
  |---|---|---|
  | 3 | 62% | 83% |
  | 9 | 67% | 88% |
  | **12** | 73% | **92%** |
  | 24 | 92% | 94.5% |

  - ND-SVM therefore reached 92% at 12 DAI, about 13 days before visible symptoms.
- Detached leaves with ND-SVM at 26 DAI: 81–83% for three cultivars, 51% for Charger.
- Flat, orthogonal leaves were classified about 15% better than leaves at their natural angles. Leaf inclination (10° versus 50°) changes spectral shape, not only brightness. Hence the photometric-stereo work.

**Contribution.**
- Presymptomatic detection of a stealthy Brassica pathogen.
- Shows that **targeting likely-infected pixels (index-based ROI) matters more than whole-plant averages**.
- Introduces novelty detection, needing only healthy training data, as a practical early-warning approach. Its caveat: it flags any deviation, so a second classifier is needed to attribute the cause.
- Shows that leaf orientation degrades early detection. This is the same structure problem that grows at canopy and UAV scale.

**Limitations.**
- Lab chamber with active illumination; not transferable to field light without redesign (the authors say so).
- Tiny replication: 5 mock plants versus 18 inoculated; cultivars too few to link to resistance ratings.
- Pixel-level samples come from a few plants and are split randomly, so pixels from the same plant appear in both training and test sets. This is pseudo-replication and inflates accuracy.
- Early ND-SVM "detection" at 3 DAI may partly reflect **inoculum residue** on leaves (the authors warn of this), not infection.
- No other stresses were present, so specificity is untested.
- The ROI index was tuned on the same data.

## 15. Lu, J., Huang, J., Han, X., Wang, W., Lan, Y., Tong, H. (2025). Fusion of Multisensor and Multitemporal Data for Early Diagnosis of Litchi Downy Blight Disease. *IEEE Sensors Journal* 25(13):25647–25660. doi:10.1109/JSEN.2025.3532312 (file `10.pdf`)

**Question.** Can fusing leaf hyperspectra, UAV multispectral canopy texture and IoT weather/soil data detect litchi downy blight (*Peronophythora litchii*) earlier and more reliably than any single source?

**Data.**
- Site: Conghua, Guangzhou. 12 trees in a low-lying, previously diseased area; 10 trees for training, 2 for validation; 10 tagged leaves per tree, so 120 leaves.
- Six dates, 7 March to 25 April 2024. Outcome: 46 leaves became diseased, 74 stayed healthy.
- Leaf spectra: ASD FieldSpec HandHeld 2 (325–1075 nm; 350–900 nm used); 10 readings per leaf.
- UAV: DJI Mavic 3M (G, R, RE, NIR) at 10 m above the crowns.
- IoT station: 10 variables (air temperature and humidity, light, soil temperature, moisture, EC and pH, wind, rainfall, daily rainfall). Linear interpolation to align the dates.

**Method.**
- Hyperspectral: Savitzky–Golay (21, 2) then SPA, giving 22 bands. Fourteen are in the 353–419 nm region, where the HandHeld 2 is noisy; the others are 565, 691, 699, 711, 725, 745 and 881 nm.
- Multispectral: GLCM texture of canopy ROIs.
- Environment: "Monte Carlo + Pearson" (bootstrap correlation CIs). Top 5 kept: air temperature, humidity, soil temperature, rainfall, daily rainfall; humidity r ≈ 0.7–0.8.
- CAMF-Net:
  - Three pairwise cross-attention Transformer blocks.
  - Adaptive weight fusion: softmax over each feature's average rate of change.
- Compared with LSTM, GRU, BERT, TCN, ResNet50, a Transformer and Bayesian decision-level fusion. 5-fold CV.

**Results.**
- Leaf spectra: no difference on 7 March. First separation 22 March; strongest 25 April. Early infection lowers NIR (700–950 nm) and raises red edge.
- Single sources:
  - SPA bands + SVM: 89% accuracy.
  - Selected environmental factors: 82%.
  - UAV multispectral pixel classification (SVM): 80%.
- Fusion (CAMF-Net), accuracy over time:

  | Collection | Accuracy | Note |
  |---|---|---|
  | 22 March (3rd) | 70% | first successful separation |
  | 29 March (4th) | 88.8% | before most symptoms |
  | 25 April (final) | 92.7% | F1 91.9% |

  - Date-4 data predicted final incidence with 88.6% accuracy.
- Feature-level fusion beat Bayesian decision fusion on 2023 and 2024 data (90.8% and 91.6%).
- Claim: predicts the disease 10–15 days in advance.

**Contribution.**
- A **three-tier fusion** design (leaf spectrum + canopy image + microclimate) for early warning, which is conceptually useful.
- A clear timeline of when spectral separability appears relative to symptoms.
- Uses a cross-attention fusion architecture.

**Limitations / critique.**
- Very small, nested sample: 120 leaves on 12 trees; validation on only 2 trees. 5-fold CV likely mixes leaves from the same tree and date across folds.
- **The environmental data are orchard-level**: every leaf on a given date has identical values. They cannot separate healthy from diseased leaves within a date; their apparent skill comes from encoding *time*, which is confounded with disease progression. This inflates the "environment" and fusion results.
- The mapping from UAV canopy texture to individual leaves is unclear. The multispectral image was histogram-equalised, which destroys radiometric meaning.
- Most SPA bands are in a region at the instrument's noise floor, suggesting overfitting to noise.
- A deep Transformer was trained on about 120 samples with no ablation of overfitting. The baselines (BERT, ResNet50) are mismatched to tabular data.
- Interpolating spectra between visits fabricates samples.
- "2023" data are mentioned without being described.
- Lesson for your own design: separate disease *risk* drivers (weather) from disease *presence* sensing, and validate on held-out trees, fields or seasons.

## 16. Xiao, J., Aggarwal, A.K., Rage, U.K., Katiyar, V., Avtar, R. (2023). Deep Learning-Based Spatiotemporal Fusion of Unmanned Aerial Vehicle and Satellite Reflectance Images for Crop Monitoring. *IEEE Access* 11:85600–85614. doi:10.1109/ACCESS.2023.3297513 (file `11.pdf`)

**Question.** UAV flights are sparse in time, and near-daily satellites are coarse. Can a deep spatiotemporal fusion (STF) model predict a centimetre-scale UAV image on a date with no flight, using a UAV + PlanetScope pair from an earlier date plus the PlanetScope image of the target date? The scale ratio is about 150× (2 cm versus 3 m), far beyond the usual satellite–satellite STF (< 16×).

**Data.**
- One maize field, Iwamizawa, Hokkaido, 2021 season.
- UAV: DJI P4 Multispectral and MicaSense RedEdge-MX, about 2 cm; B, G, R, NIR used.
- PlanetScope 3 m: B, G, R, NIR.
- 32 cross-paired image sets (each = UAV/Planet at t1 + Planet at t2 → UAV at t2).
- 30 sets for training (10% of patches for validation); 2 test sets (31 July and 7 August).

**Method.**
- UAV-Net encoder–decoder:
  - Modified ResNet encoder (max-pool removed, stride-2 first convolution; 18, 34 or 50 layers).
  - Feature Pyramid Network (no batch norm, which caused colour patches).
  - Transposed-convolution decoder.
- PlanetScope bilinearly upsampled to the UAV grid; 512×512 patches.
- Loss = SSIM + L1. Metrics: SSIM, CC, SAM, RMSE per band, plus NDVI error maps.
- Compared against EDCSTFN (deep learning STF) and HISTIF/IHISTIF (non-deep-learning sub-field STF).

**Results** (tables not recoverable from the text; qualitative):
- MResNet-50 was slightly better than 18 or 34 layers, with about 4 h more training time (18.5 h).
- FPN ablation: effects were mixed across the two test dates (noisy NDVI errors on one, a biased soil NDVI on the other).
- **The NIR band was consistently the worst reconstructed** (lower SSIM, higher RMSE). That matters because NIR drives NDVI and canopy-structure signals.
- UAV-Net beat EDCSTFN, which got relatively high SSIM in RGB but poor CC and SAM, i.e. weak capture of spectral change.
- HISTIF/IHISTIF essentially copied the reference UAV image instead of tracking change.
- UAV-Net has about 23.7 M parameters versus 0.45 M for EDCSTFN.

**Contribution.**
- First deep-learning STF at a UAV–satellite (~150×) scale gap. A route to dense cm-scale time series from occasional flights plus daily PlanetScope.

**Limitations.**
- One field, one season, one crop. Only 2 test dates, close to training dates (temporal interpolation, not extrapolation).
- Random patch-level validation within the same images is spatially autocorrelated (cf. Roberts 2017).
- No independent site and no benchmark dataset (the authors acknowledge both).
- Mosaic distortions in the UAV inputs propagate to the output.
- At 150×, fine detail at t2 must be largely *hallucinated* from t1 structure. New, sub-pixel events such as **disease foci appearing between flights cannot be reconstructed** unless they change the 3 m signal. This is a key caveat for disease monitoring.
- Red-edge bands were not fused.

## 17. Zhao, J., Zhou, C., Huang, L., Yang, X., Xu, B., Liang, D. (2018). Fusion of Unmanned Aerial Vehicle Panchromatic and Hyperspectral Images Combining Joint Skewness-Kurtosis Figures and a Non-Subsampled Contourlet Transform. *Sensors* 18:3467. doi:10.3390/s18103467 (file `12.pdf`)

**Question.** UAV snapshot hyperspectral cameras are coarse (the Cubert UHD-185 is about 1 Mpx). Can they be pan-sharpened with a simultaneous high-resolution RGB/PAN photo while keeping their spectral information?

**Data.**
- Site: Xiaotangshan, Beijing. 64 wheat plots (9 × 15 m); 2 varieties × N × water treatments.
- Platform: eight-rotor UAV with Cubert UHD-185 (450–950 nm, 125 bands, 8 nm) plus Sony QX100 (5472×3648) as the PAN source.
- Two stages: flag leaf (21 April 2015) and grain filling (22 May 2015). Low- and high-cover scenes give experiments A–D.

**Method (JSKF-NSCT).**
1. Band selection: **joint skewness–kurtosis figure** JSKF = S·K per band. The idea is that background is roughly Gaussian and informative targets deviate from it. Bands are split by the sign of JSKF and the 3 bands with the largest |JSKF| are picked to form a false-colour image.
2. IHS transform; take the intensity I.
3. Non-subsampled contourlet transform (shift-invariant, multi-directional) of I and PAN.
4. Fusion rules: low frequency weighted by regional energy; high frequency chosen by centre–neighbour correlation.
5. Inverse NSCT, then inverse IHS.
- Baselines: IHS, PCA, NMF, Gram–Schmidt.
- Evaluation:
  - Spatial: entropy, SD, average gradient, mean.
  - Spectral: CC, RMSE, ERGAS, bias.
  - Agronomic: linear fit of fused-image values to leaf chlorophyll and LAI.
  - RX anomaly detection (ROC) for band selection; k-means clustering accuracy.

**Results.**
- JSKF band selection gave a better anomaly-detection ROC than three other band-selection methods.
- JSKF-NSCT had the best spatial metrics in all four experiments. Example, experiment B: entropy 4.60 versus 3.70 for GS; average gradient 20.7 versus 17.7.
- Spectral fidelity (best of the five methods, though modest in absolute terms):

  | Method | CC | RMSE | ERGAS | Bias |
  |---|---|---|---|---|
  | JSKF-NSCT | 0.69 | 3.17 | 2.7 | 0.03 |
  | Gram–Schmidt | 0.67 | – | – | – |
  | IHS | 0.59 | – | – | – |

- Stage I agronomic fits: chlorophyll R² 0.865 (versus 0.78–0.83 for the others); LAI R² 0.885 (versus 0.84–0.86).
- Highest k-means clustering accuracy.

**Contribution.**
- A practical UAV-borne PAN + hyperspectral sharpening pipeline with an unsupervised, noise-robust band selection (JSKF).
- Shows the fused product still tracks agronomic variables.

**Limitations.**
- The output is a **3-band** false-colour image, not a full sharpened hyperspectral cube, so most of the spectral dimension is discarded. That limits its value for disease spectroscopy, which needs specific narrow bands such as the red edge or PRI.
- Spatial metrics (entropy, SD, gradient, mean) reward added contrast and artefacts, not fidelity. No Wald-protocol reduced-resolution test and no QNR (no-reference quality index), although the authors cite both.
- The agronomic R² values come from single-stage plot fits with no validation set.
- Using an RGB photo as the "PAN" image means its spectral response overlaps only part of the hyperspectral range (450–950 nm). This risks spectral distortion in the NIR.
- See Yokoya et al. 2017 (next entry) for a rigorous comparison framework.

## 18. Yokoya, N., Grohnfeldt, C., Chanussot, J. (2017). Hyperspectral and Multispectral Data Fusion: A comparative review of the recent literature. *IEEE Geoscience and Remote Sensing Magazine* 5(2):29–56. doi:10.1109/MGRS.2016.2637824 (file `13.pdf`)

**Type.** Review plus a controlled benchmark. It is the methodological reference for hyperspectral–multispectral (HS–MS) sharpening, including a satellite hyperspectral sensor (EnMAP/PRISMA, 30 m) with Sentinel-2 or another MS sensor.

**Scope.**
- Ten methods in four families:
  - Component substitution (CS): GSA.
  - Multiresolution analysis (MRA) adapted by "hypersharpening" (one high-resolution band synthesised per HS band by regression of the MS bands): SFIM-HS, GLP-HS.
  - **Unmixing**: CNMF, HySure, ECCV'14 (Akhtar), ICCV'15 (Lanaras).
  - **Bayesian**: MAP-SMM, FUSE, FUSE-S.
- The unmixing and Bayesian families are subspace methods.
- Eight datasets: AVIRIS Indian Pines, Cuprite and Moffett; HYDICE DC; Hyperspec Chikusei; ROSIS Pavia; CASI Houston; HyMap Rodalquilar, plus a simulated EnMAP + Sentinel-2 case.
- **Wald protocol**: the reference HS image is spatially degraded to make the input, MS is simulated with SRFs, and the fused output is compared with the original.
- Metrics: PSNR (spatial), SAM (spectral angle), ERGAS, Q2ⁿ, plus downstream classification accuracy.
- Robustness tests: noise, SRF overlap (VNIR versus VNIR–SWIR), GSD ratio (3, 6, 10), misregistration (0, 3, 6 px).
- Fairness: public code with each method tuned per dataset. Relative SRFs were estimated by non-negative least squares; the PSF was taken as a Gaussian with FWHM equal to the GSD.

**Key findings.**
- **HySure** was the most consistently good across visual, statistical and classification tests, followed by **CNMF**, then GLP-HS and SFIM-HS.
- Hypersharpened pan-sharpening methods are very competitive when the MS bands cover the HS range evenly (VNIR HS + VNIR MS).
- Unmixing methods win when spectral overlap is limited, e.g. a VNIR–SWIR HS sensor with a VNIR-only MS sensor. Reconstructing both inputs (not only the MS) is key.
- All methods degrade as the GSD ratio rises; CNMF and HySure degrade least.
- Subspace methods denoise implicitly, so post-denoising helps only the CS and MRA methods.
- Misregistration: pan-sharpening methods are more robust to global shifts than subspace methods. Subspace methods force consistency with the misregistered HS input.
- **Good statistical scores do not guarantee good classification.** Some methods with strong statistical scores did poorly in the downstream task, so evaluate fusion on the application.
- Open problems: realistic noise and registration models, clouds or partial coverage, seasonal differences between acquisitions, validation on real (not simulated) pairs, and hybrid MRA + unmixing methods.

**Relevance to your work.**
- Gives the right evaluation protocol (Wald + SAM/ERGAS/Q2ⁿ + task-based metrics) for any HS or UAV fusion step. This contrasts with weaker ad hoc metrics, e.g. Zhao et al. 2018 (entry 17).
- For disease work: fusion can introduce spectral distortion exactly in the narrow bands that carry subtle stress signals. Check SAM in the red edge and the bands used for disease indices, not just overall PSNR.

**Limitations.**
- All experiments are simulated (synthetic degradation, perfect co-registration and timing unless deliberately perturbed). Real cross-sensor or cross-date fusion is harder.
- Deep-learning fusion, which came later, is not covered.

## 19. Elamin, A., El-Rabbany, A. (2022). UAV-Based Multi-Sensor Data Fusion for Urban Land Cover Mapping Using a Deep Convolutional Neural Network. *Remote Sensing* 14:4298. doi:10.3390/rs14174298 (file `14.pdf`)

**Question.** Does fusing low-cost UAV LiDAR (DSM + intensity rasters) with RGB or multispectral orthomosaics, classified by a deep CNN, improve urban land-cover mapping over image-only data and classical classifiers?

**Data.**
- Dataset 1 (training): DJI M600 carrying a Velodyne VLP-16 mechanical LiDAR, a Sony a7R II RGB camera and a MicaSense RedEdge-M multispectral camera. Urban Toronto site with snow cover.
- Dataset 2 (validation): DJI Zenmuse L1 (solid-state LiDAR + RGB) at a second urban site in a different season.
- Six classes: building, road, vegetation, snow, cars, unclassified.

**Method.**
- Pix4D orthomosaics.
- LiDAR point cloud from an optimised LOAM SLAM, rasterised to DSM and intensity layers.
- Six image/LiDAR band-stack combinations (feature-level fusion by layer stacking).
- Classifiers: maximum likelihood (ML), SVM, and U-Net with a ResNet-101 backbone (about 52 M parameters). For the CNN, each orthomosaic was split into 25 tiles.
- Metrics: producer's/user's accuracy, OA and kappa for ML/SVM; OA, precision, recall and F for the CNN.

**Results.**
- ML and SVM performed alike. Example: RGB-only ML gave OA 63%, kappa 49%, with buildings and roads confused and snow-covered roofs read as snow.
- Adding LiDAR improved OA by about 20% and kappa by about 25% versus images alone. Height separates roofs from roads.
- The CNN beat ML/SVM by about 30% OA (RGB) and 15% (RGB + LiDAR).
- Within the CNN, fusion added 7% OA and 18% precision/recall/F.
- The model trained on dataset 1 transferred to dataset 2 (different sensor and season) with broadly similar results; fusion also reduced seasonal effects.

**Contribution (transferable lessons).**
- Structural data (height) resolves spectrally ambiguous classes; this is analogous to plant height or canopy structure in crop monitoring (cf. entries 12 and 13).
- Simple layer-stacking fusion with a CNN is a strong baseline.
- Shows a train-on-one-site, test-on-another protocol.

**Limitations.**
- Urban, not agricultural.
- Small number of training tiles (25 per combination) for a 52 M-parameter network; risk of tile-level spatial autocorrelation between training and test.
- The validation site used a different LiDAR and lacked a multispectral camera, so the multispectral fusion was not cross-validated.
- Accuracy figures are reported as relative gains; absolute per-class numbers are modest for some classes.
- Relevance is mostly methodological, as an example of multi-sensor UAV fusion design.

## 20. Pantazi, X.E., Moshou, D., Oberti, R., West, J., Mouazen, A.M., Bochtis, D. (2017). Detection of biotic and abiotic stresses in crops by using hierarchical self organizing classifiers. *Precision Agriculture* 18:383–393. doi:10.1007/s11119-017-9507-8 (file `15.pdf`)

**Question.** Can a few broad hyperspectral bands tell wheat yellow rust (biotic) apart from nitrogen deficiency (abiotic) and healthy canopy? Separating disease from nutrient stress is a central specificity problem.

**Data.**
- Rothamsted, UK, cv. Madrigal (rust-susceptible). Six plots of 10 × 9 m.
- 40 inoculated rust patches; N-stressed areas that missed the main N dressing (150 kg/ha applied elsewhere 5 days earlier); healthy controls.
- Specim V10 line spectrograph (400–1000 nm, 20 nm resolution) on a ground platform at spray-boom height.
- Measurement stage: flag leaves symptomless, underlying leaf with about 5% rust.
- 12,120 spectra: 9,058 training and 3,062 test.

**Method.**
- Light-intensity normalisation and spatial averaging over a window spanning one plant (300 pixels).
- Stepwise waveband selection (from Moshou et al. 2006) kept **725, 680 and 475 nm** (±10 nm), plus 750 and 630 nm for NDVI and soil masking.
- Three supervised self-organising map classifiers (30×30 grid): counter-propagation ANN (CP-ANN), supervised Kohonen network (SKN) and XY-fused network (XYF).
- 4-fold CV (75/25).

**Results.**
- Accuracy above 95% for every class and network:

  | Network | Healthy | N-stressed | Rust |
  |---|---|---|---|
  | XYF | 97.3% | 99.6% | 99.8% (best) |
  | SKN | 97.8% | 100% | 95.2% |
  | CP-ANN | 96.4% | 99.6% | 94.3% |

- Errors were almost all healthy ↔ rust. N stress was cleanly separated.
- Band behaviour:
  - Rust lowered 725 and 750 nm (red edge / NIR; cell collapse) and raised 630 nm (orange).
  - N stress behaved oppositely at 725 and 680 nm but overlapped rust at 475 nm.
- SOM component planes give interpretable maps of band–class relationships, including a sub-cluster within the diseased class.

**Contribution.**
- Shows that 5 broad bands, an affordable multispectral configuration, can separate disease from N stress at canopy level, with the red edge (725 nm) as the key discriminator.
- Uses interpretable SOM-based classifiers.

**Limitations.**
- Pixel/spectrum-level random CV across only 3 rust patches, 3 control plots and a few N plots. The 12,000 spectra are highly pseudo-replicated, so the >95% figures mostly measure within-patch similarity, not generalisation to new fields.
- One site, one date, one cultivar.
- N stress was mild and short (5 days without fertiliser), and only one abiotic stress was tested; drought, other diseases and senescence are absent.
- Band selection used the same dataset; no independent test.
- Ground platform with artificial normalisation; not tested at UAV or satellite scale.

## 21. Alexandridis, T.K., Tamouridou, A.A., Pantazi, X.E., Lagopodi, A.L., Kashefi, J., Ovakoglou, G., Polychronos, V., Moshou, D. (2017). Novelty Detection Classifiers in Weed Mapping: *Silybum marianum* Detection on UAV Multispectral Images. *Sensors* 17:2007. doi:10.3390/s17092007 (file `16.pdf`)

**Question.** Can one-class (novelty-detection) classifiers trained only on the target class map a weed (milk thistle) among other vegetation from cheap UAV multispectral imagery?

**Data.**
- A 10.1 ha abandoned cereal field near Thessaloniki, colonised by grasses and other weeds (*Avena sterilis*, *Bromus*, *Solanum elaeagnifolium*, …).
- senseFly eBee fixed-wing UAV with a Canon S110 NIR camera (G 560, R 625, NIR 850 nm; broad bands). 115 m altitude, 4 cm GSD **resampled to 0.5 m** (an earlier study found this optimal for patch mapping).
- Six RTK targets; Pix4D processing; 19 May 2015.
- Features: 3 bands + NIR local-variance texture (7×7 window).
- GPS-outlined weed patches.
- Balanced set of 2,868 pixels (1,434 per class): 70% training, 30% test (860 pixels).
- UniSpec-DC field spectra for the species' signatures.

**Method.**
- Four one-class classifiers:
  - OC-SVM (SVDD; RBF σ = 2.5; 5% outlier threshold).
  - OC-SOM (8×8; quantisation-error threshold).
  - Autoencoder (8 hidden units).
  - OC-PCA.
- Whole mosaic (782,838 pixels) classified into weed maps.

**Results.**

| Classifier | Overall accuracy | Note |
|---|---|---|
| OC-SVM | 96.05% | user's/producer's ≈ 94–98% |
| OC-SOM | 94.65% | 8.4% weed omission |
| Autoencoder | 94.3% | – |
| OC-PCA | 90.0% | 11.6% omission, 8.4% commission |

- For comparison, on the same dataset: maximum likelihood gave 87% (earlier study); supervised SOMs gave up to 98.9%.
- **Texture was decisive**: the thistle forms large, uneven rosettes, whereas the grass sward is smooth.
- Autoencoder and OC-PCA confused green *A. sterilis* with thistle. In late spring most vegetation had senesced, which made spectral separation date-dependent.

**Contribution.**
- Shows that the **one-class / novelty-detection framing** works for patchy targets with simple RGB + NIR cameras when spectra are combined with texture.
- The same idea underlies presymptomatic disease detection trained on healthy plants only (Veys 2019, entry 14).
- Local, boundary-based methods (SVDD, SOM) handle multimodal backgrounds better than global projections (PCA, autoencoder).

**Limitations.**
- One date, one field. The random pixel split within the same patches inflates accuracy (spatial autocorrelation).
- Despite the "one-class" label, the 50/50 balanced labelled test set is not representative of the real class prevalence in the field.
- The phenological contrast (thistle green while the rest senesced) may drive the separation, so transfer to other dates is unclear.
- No map-level validation against independent patches.

## 22. Das, P.K., Laxman, B., Kameswara Rao, S.V.C., Seshasai, M.V.R., Dadhwal, V.K. (2015). Monitoring of bacterial leaf blight in rice using ground-based hyperspectral and LISS IV satellite data in Kurnool, Andhra Pradesh, India. *International Journal of Pest Management* 61(4):359–368. doi:10.1080/09670874.2015.1072652 (file `79a08884-…pdf`; the earlier `95b52b67` upload was only the library catalog page)

**Why it matters for you.** An NRSC/ISRO study and the classic Indian **ground-hyperspectral → simulated-satellite-band → LISS-IV** upscaling template. It is cited in your leaf-to-satellite document (S6, Link 2).

**Question.** Which narrow bands and indices separate bacterial leaf blight (BLB, *Xanthomonas oryzae* pv. *oryzae*) from healthy rice? Can those indices be rebuilt from Resourcesat-2 LISS-IV broad bands to map BLB at village level?

**Data.**
- Kurnool district, Andhra Pradesh, kharif 2011.
- Five villages in three mandals; 6–7 fields per village (about 4 for calibration, the rest for validation); 3 replicate readings per site.
- Varieties: Sona Masuri (susceptible) and Improved Sona Masuri (BLB-resistant).
- ASD FieldSpec Pro (350–2500 nm) at 1 m, 25° FOV, BaSO₄ panel; 10 spectra averaged; resampled to 10 nm.
- Measured at **maturity / grain filling**, because the disease was reported late.
- Ancillary: CCM-200 chlorophyll content index (CCI) and plant moisture (fresh/dry weight).
- Satellite: LISS-IV scene of 9 November 2011 (5.8 m; G 520–590, R 620–680, NIR 770–860 nm).

**Method.**
- Stepwise discriminant analysis (SDA, Wilks' λ) on the bands, then on 12 narrow-band indices: SR, NDVI, ND705, PSSRa/b, PSNDa/b, ARI, REP (four-point linear interpolation), PSRI, MCARI, SumGreen.
- LISS-IV bands simulated from the ASD spectra by averaging (ENVI). Narrow-band indices re-computed with the simulated bands and correlated with the originals.
- The good-agreement indices were mapped on LISS-IV and checked visually against GPS-located validation fields.

**Results.**
- Healthy canopies had NIR around 0.40 versus < 0.30 for diseased; the red absorption well flattened in diseased fields; CCI and moisture were lower.
- SDA bands: **760, 990, 680 and 540 nm**.
- SDA indices: **PSRI, PSSRb and REP**.
- Simulated versus narrow-band index: PSRI r = 0.997; PSSRb r = 0.998. REP cannot be simulated from 3 broad bands.
- LISS-IV maps: PSRI had a wider working range than NDVI or PSSRb and separated severity levels in Manikantapuram (severe, dried leaves). It failed in Isukapalle (early, mild BLB: green leaves with brown stripes).
- Confounding: **diseased versus naturally maturing healthy rice could not be separated** at that date.

**Contribution.**
- A clear, reproducible pipeline: ground spectra → sensitive bands and indices → spectral-response simulation → satellite deployment.
- Shows that pigment-ratio indices (PSRI, PSSR) survive broad-band simulation, whereas red-edge-position metrics do not.

**Limitations / critique (useful in an interview).**
- **Sample size**: the SDA tables show about 18 observations (df2 = 16) against more than 100 candidate bands. SDA on that many bands overfits badly, and no cross-validated or independent accuracy is reported.
- **PSRI = (R680 − R500)/R750 needs a blue band at about 500 nm, but LISS-IV has none.** The "simulated PSRI" must substitute green, so it is a different index. Its r = 0.997 with the narrow-band PSRI is then a property of these particular spectra, not of the sensor.
- The high simulated-versus-actual r values measure **spectral transferability, not disease discrimination**. No confusion matrix or accuracy is reported for the satellite maps; validation is visual.
- **Phenology confounding**: late-season data mean senescence looks like disease. Early-season, multi-date imagery is needed (the authors say so).
- Mild or early BLB was not detected at 5.8 m and 3 bands, consistent with the signal dilution discussed elsewhere in these notes.
- No atmospheric correction is described for the LISS-IV data (DN or TOA versus surface reflectance is unclear), so absolute index thresholds cannot be transferred.
- Directions this suggests for the user: use Sentinel-2 (red edge + blue) or a UAV for the intermediate scale; multi-date phenology normalisation; quantitative validation with stratified field plots.

## 23. Shukla, K.K., Birah, A., Nigam, R., Kanojia, A.K., Khokhar, M.K., Bhattacharya, B.K., Chander, S. (2023). Selection of sensitive bands for assessing Alternaria blight disease severity grades in mustard crops using hyperspectral reflectance. *Journal of Agrometeorology* 25(2):274–279. doi:10.54386/jam.v25i2.2057 (file `mustard_alternaria.pdf`)

**Why it matters for you.** Directly on mustard. An ICAR-NCIPM + **SAC-ISRO** study (SUFALAM project, "hyperspectral signatures of major crop pests from field to landscape"), and the first report of hyperspectral bands for Alternaria blight (*Alternaria brassicae*) in *Brassica juncea*.

**Data.**
- Bharatpur, Rajasthan (the largest mustard district); 6 locations; rabi seasons 2016–17 and 2017–18.
- Disease severity grade (DSG) on a 0–5 scale of infected leaf area: 0 none; 1: ≤25%; 2: 25–50%; 3: 50–75%; 4: >75%. The analyses actually use 0–4.
- Scored at 45, 60 and 75 days after sowing.
- ASD FieldSpec 4 (350–2500 nm), held 0.5 m above the **leaf**, 25° FOV, 11:00–14:30.
- 20 samples per DSG × 4 replicates per site, giving 600 spectra.

**Method.**
- Removed 350–400, 1350–1450, 1790–1960 and 2360–2500 nm; Savitzky–Golay smoothing (5-point).
- Sensitivity analysis: Pearson r between DSG and reflectance, first derivative and second derivative at each wavelength. Regions with |r| > 0.65 kept.
- Continuum removal (Kokaly & Clark 1999) to find the absorption regions that change with DSG.
- Common bands from both methods treated as sensitive.

**Results.**
- As DSG rose: visible (especially red) reflectance rose as chlorophyll was destroyed; NIR and SWIR changed with loss of photosynthetic area and leaf water.
- Sensitive regions where reflectance and both derivatives agree:
  - **636–649, 676–684, 690–693, 717–728, 757–760 and 766–769 nm**.
  - Representative bands: about 648, 682, 692, 720, 757 and 767 nm, i.e. red trough, **red edge** and NIR shoulder.
- Reflectance (not derivatives) also correlated in 1140–1350 and 1440–1790 nm (SWIR, water and structure).
- Continuum removal: features in 400–560, 561–750, 750–760, 930–1100 and 1110–1350 nm; band centres at 424, 712 and 757 nm. The 400–560 nm region varied most between grades.
- Both methods gave nearly the same regions.

**Contribution.**
- Gives a candidate red / red-edge band set for mustard Alternaria, suited to multispectral cameras (e.g. a 717 nm red-edge band) and to Sentinel-2 B4/B5/B6.
- Shows that derivatives sharpen the red-edge signal.

**Limitations / critique.**
- **Band selection only, with no classification or regression model and no accuracy, CV or validation**. The paper calls itself a "methodology" but does not test whether the bands separate grades on new data.
- Leaf-level measurements at 0.5 m; canopy, UAV and satellite scaling is suggested but not done.
- The r > 0.65 threshold is described as "65% significance", which is statistically confused. Correlating an ordinal grade with each of about 1,900 bands, with no multiple-testing correction, inflates false regions.
- Spectra are pooled over sites, years and dates (45–75 DAS), so phenology and senescence are confounded with DSG. Lower-leaf senescence is itself part of the Alternaria symptom course.
- No co-occurring stresses (white rust, aphids, N or water) are tested, so specificity is unknown.
- The claim that the bands are unrelated to the pigment absorption bands at 660 nm is debatable: 636–684 nm lies on the chlorophyll red trough.
- **Research gap you could fill**: canopy and UAV validation of these bands, a severity model with grouped (site/season) CV, separation from white rust and senescence, and a link to Sentinel-2 red edge.

## 24. Singh, M., Savary, S., Nain, A.S. (2023). Effect of sowing dates and of intercropping on disease severity of white rust in mustard caused by *Albugo candida*. *Journal of Plant Pathology* 105:793–804. doi:10.1007/s42161-023-01363-8 (file `white_rust_intercropping.pdf`)

**Type.** Field epidemiology, not remote sensing. It is essential context for any spectral white-rust work.

**Design.**
- GBPUA&T Pantnagar (Uttarakhand), rabi 2020–21; mustard cv. Pant Rai 19 intercropped with wheat. Agromet observatory 50 m away.
- Treatments: 3 sowing dates (1, 11 and 21 November) × 4 row ratios (sole mustard; wheat:mustard 2:1, 5:1, 8:1), 3 replicates, 4 × 3 m plots.
- Extra east–west-oriented plots at the first sowing date (all other plots north–south).
- Weekly severity (%) on the 3rd leaf (top), 5th leaf (middle) and last living leaf (bottom) of 5 tagged plants per plot.
- Two-way ANOVA (Shapiro–Wilk and Levene checks); t-tests for row direction.

**Findings.**
- **Strong vertical gradient**: white rust is concentrated at the canopy bottom, less in the middle, and nearly absent at the top. Example, sole mustard, 1 Nov sowing: top 2%, middle 19%, bottom 29%.
- Epidemic onset 58–68 days after sowing. It coincided with the post-solstice period of cold (Tmax 15–20 °C, Tmin 5–10 °C), foggy, cloudy, high-humidity weather (afternoon RH > 75%, morning RH near saturation), which gives long dew and leaf-wetness duration.
- **Earlier sowing → more disease**: early-November crops spent longer in the conducive fog window and were at flowering when it began.
- Intercropping lowered severity, sole mustard ≫ 2:1 > 5:1 > 8:1. At the first sowing date all intercrops were similar to each other but well below sole mustard.
- Sowing date and row ratio were significant (P < 0.01) for the middle and bottom leaves; only row ratio mattered at the top.
- East–west rows had somewhat more disease than north–south rows: noon microclimate about 8% RH more humid and 0.9 °C cooler. Mostly not significant.
- Mustard yield per metre of row was highest at 5:1.

**Implications for remote sensing of white rust.**
- A **nadir sensor sees mainly the top of the canopy, where severity is lowest**. Early white rust is hidden in the lower canopy, exactly as with rice sheath blight (entry 11). Expect canopy and satellite signals to lag field severity. This argues for oblique views, structural or LAI proxies, or risk modelling.
- Weather-driven risk (fog, RH, leaf wetness after the winter solstice) can be combined with remote sensing for early warning; see Gleason et al. on leaf wetness, later in these notes.
- Sowing date and intercropping change both disease and canopy spectra (mixed wheat–mustard pixels), so they must be controlled or stratified in any satellite model.

**Limitations.**
- One season, one site, one variety. Small plots with 1 m paths allow spore exchange between treatments.
- Severity was visual. Row-direction plots existed only for the first sowing date, and most of those tests were not significant.
- Microclimate was inferred, with no in-canopy leaf-wetness sensors.

## 25. Zheng, Huang, Cui, Shi & Liu (2018). New spectral index for detecting wheat yellow rust using Sentinel-2 multispectral imagery. *Sensors* 18:868. doi:10.3390/s18030868 (file `df344efa-sensors-18-00868.pdf`)

**Question.** Can Sentinel-2's bands, especially its red-edge bands, separate healthy wheat from slight and severe yellow rust? Can a purpose-built broadband index carry from canopy to region?

**Data.**
- **Canopy:** CAAS Langfang, cv. Mingxian 169 (moderately susceptible), inoculated 13 Apr 2017. 39 inoculated and 12 pesticide-protected control plots.
- ASD FieldSpec at 1.3 m, 25° FOV, on 15, 18 and 25 May (grain filling only).
- 113 spectra: 29 healthy (DI = 0), 39 slight (0 < DI ≤ 20%), 45 severe (DI > 20%). DI follows GB/T 15795-1995 (9 incidence levels, 10 leaves per plot).
- **Region:** Chuzhou/Hefei, Anhui. Sentinel-2 L2A image of 12 May 2017 (Sen2Cor; all bands resampled to 10 m).
- 27 field plots of 10 × 10 m, five 1 m² subplots each, surveyed 9 May: 8 healthy, 19 infected.

**Method.**
1. Simulate Sentinel-2 bands from the ASD spectra by integrating over the sensor's relative spectral response (RSR).
2. t-tests (p < 0.001): B3, B4, B5, B6, B7, B8 and B8a are significant.
3. Nine standard indices kept (R² ≥ 0.5 with DI): NDVI, EVI, RGR, VARIgreen, NDVIre1, NREDI1–3, PSRI.
4. RF importance ranks B4 (red) > B7 (Re3, 783 nm) > B5 (Re1, 705 nm).
5. New index from the triangle area of those three points (TVI logic), divided by red to boost the slight class:
   **REDSI = [(705−665)(R_Re3 − R_Red) − (783−665)(R_Re1 − R_Red)] / (2·R_Red)**
6. Canopy: Fisher LDA with leave-one-out CV. Region: optimal threshold, scanning 50 cut-offs and keeping the one with the highest OA (threshold 59.7).

**Results.**
- **Canopy:** REDSI OA 84.1%, κ 0.76. Next best: NREDI1 81.4%, then VARIgreen and NREDI2 (79.6%). Recall: severe 97.8%, healthy 79.3%, slight only 71.8%. Errors fall as severity rises.
- **Region:** REDSI OA 85.2%, κ 0.67 (healthy 7/8, infected 16/19). NREDI1 81.5%; NDVI and EVI 66.7%.
- **Spectral signature:** red rises and NIR falls with severity; SWIR (2000–2400 nm) rises. The largest healthy/diseased ratio is at 640–680 nm, with secondary differences at 630–800, 1420–1490 and 2000–2100 nm.

**Contribution.** A widely cited template for the "simulate satellite bands from canopy spectra via the SRF → design index → apply to real imagery" chain. It is step 3→4 of your leaf-to-satellite pipeline. It also shows that Sentinel-2's Re1 and Re3 bands add information that NDVI/EVI lack.

**Limitations / critique.**
- **The regional accuracy is circular.** The threshold was chosen to maximise OA on the same 27 plots it is then validated on. With n = 27 (8 healthy), the 85.2% is an optimistic in-sample figure, and the 95% CI is roughly ±14 points. A held-out set, or at least LOOCV of the threshold, was needed.
- **Canopy LOOCV is at spectrum level.** The 113 spectra come from about 51 plots on 3 dates, so spectra from the same plot sit on both sides of a split (pseudo-replication, see Roberts 2017 in entry 7).
- **Canopy and region differ.** Different site, cultivar mix and date (Hebei, 15–25 May versus Anhui, 12 May image). The index is used without recalibration, but its threshold is re-fit, so "transferability" of the index is shown only in a ranking sense, not in absolute terms. The authors concede the threshold varies with cultivar, date and site.
- **Single phenostage (grain filling).** Red up and NIR down also describe senescence, N deficiency and drought. Without healthy-but-senescing controls, REDSI may partly track canopy senescence. Other diseases (powdery mildew, FHB) are flagged as untested.
- **Scale mismatch.** B5 and B7 are natively 20 m and were resampled to 10 m, so a 10 × 10 m plot is effectively a quarter of a 20 m red-edge pixel. Mixed pixels at field edges are not discussed. Atmospheric-correction error in Sen2Cor red (which REDSI divides by) is not propagated.
- **Weak slight class.** The 71.8% recall for slight infection is the operationally important number for early warning. Satellite REDSI reports only a binary map.

**Relevance to your mustard / LISS-IV work.**
- LISS-IV has green (520–590), red (620–680) and NIR (770–860 nm) but **no red-edge band**. REDSI cannot be computed from LISS-IV, and of the three it needs, only red is available.
- For a LISS-IV path, the analogue is limited to red/NIR/green indices (NDVI, GNDVI, RGR, VARIgreen), which this paper shows to be weaker (66.7–74.1% at regional scale).
- That argues for Sentinel-2 (or AWiFS/Resourcesat-3 successors) for the red edge, possibly fused with LISS-IV for spatial detail.
- The method transfers directly: simulate LISS-IV and Sentinel-2 bands from your mustard ASD spectra using the published SRFs.
- Avoid the circular-threshold trap: fix the threshold on canopy or UAV data, or on half the field plots, before scoring.

## 26. Verma, Negi, Annu, Kaur, Singh & Kumar (2023). Effect of weather variables on white rust disease of Indian mustard. *Int. J. Stat. Appl. Math.* SP-8(5):01–05 (file `31e858ce-Effect_of_weather_variables_on_white_rust…pdf`)

**Question.** How do weather and sowing date drive white rust (PDI, AUDPC, apparent infection rate r) and yield in Indian mustard?

**Data.**
- BUAT Banda (UP), rabi 2020–21, a single season.
- Four varieties (Ganga, Varuna, Giriraj, RH-0749) for the weather analysis.
- Sowing-date trial: Varuna and Ganga sown 27 Oct, 7 Nov, 17 Nov and 27 Nov; RBD, 3 replicates, 5×3 m plots.
- Weekly PDI (AICRP scale, McKinney formula). Weather from the on-farm observatory: Tmax, Tmin, RHmax, RHmin, rainfall.

**Method.** Pearson correlation; multiple linear regression of PDI on the 5 weather variables per variety; AUDPC (Wilcoxson); Vanderplank's r.

**Results.**
- **Onset:** first symptoms at the 2nd standard meteorological week (about 12 WAS), with mean Tmax 20.3 °C, Tmin 7.6 °C, RHmax 99.6%, RHmin 66.3% and 9.75 mm rain.
- **Spread:** exponential from 14 to 17 WAS at Tmax 21.7–29.5 °C, Tmin 9.4–14 °C and RHmax > 90%.
- **Correlations:** PDI is positively correlated with Tmax (r 0.88–0.93) and Tmin, and negatively with RHmax and RHmin (r −0.73 to −0.91). Rainfall is not significant.
- **Regression:** MLR R² 0.97–0.98.
- **Sowing date:** 27 Oct sowing gives the lowest mean PDI (8.6–8.8%) and AUDPC (528–533). 27 Nov sowing gives PDI 17.8–18.7%, AUDPC 1126–1190 and a peak PDI of about 35%. Yield 21.2 → 13.5 q/ha (Ganga). Disease appears at 9 WAS in late sowings versus 12 WAS in the first sowing.

**Limitations / critique.**
- **Overfitted regression.** Five predictors on about 7–10 weekly points from one season leaves only 2–5 residual df. An R² of 0.98 is expected by construction and says nothing about prediction. There is no validation on another year or site.
- **Weather is confounded with time.** Cumulative PDI rises monotonically while Tmax rises and RH falls through Jan–Mar. The "positive Tmax / negative RH" correlations largely encode calendar time, not biology. This is the same trap as the orchard-level weather in Lu 2025 (entry 15).
- **Multicollinearity.** RH is negatively correlated with PDI, yet its MLR coefficients are positive. Signs flip between univariate and multivariate fits, so individual coefficients cannot be interpreted.
- **Wrong modelling target.** Weekly PDI is cumulative and autocorrelated. The appropriate target is the weekly increment, or r, with lagged weather (cf. Chattopadhyay 2011, which used lags).

**Use for your work.**
- Sowing date is a strong, mappable risk factor: late-sown fields reach about 2× AUDPC. Sowing or emergence date can be retrieved from a Sentinel-2/LISS-IV NDVI time series (green-up date) and used as a covariate or prior in satellite disease maps.
- It gives the weather window (Tmax about 20–29 °C, Tmin > 9 °C, morning RH > 90%) for timing UAV and satellite acquisitions, about 13–17 WAS.
- Cite it as a risk driver, not as evidence that weather measures disease presence.

## 27. Ram & Awasthi (2018). Comparative assessment of white rust disease in improved varieties of Indian mustard. *Int. J. Curr. Microbiol. App. Sci.* 7(5):1431–1438. doi:10.20546/ijcmas.2018.705.170 (file `429e5749-Disease_index.pdf`)

**Question.** How do 9 improved *B. juncea* varieties differ in leaf PDI, staghead incidence and staghead severity under protected versus unprotected conditions?

**Data.**
- GBPUA&T Pantnagar, 2011–12 and 2012–13. Split-plot RBD with 3 replicates: varieties in main plots; protected (alternate Mancozeb 0.2% / Ridomil MZ 0.25% weekly) versus unprotected in sub-plots.
- Leaf PDI at 80, 90, 100 and 110 DAS from 15 random leaves per treatment, using the **0–6 scale** (Conn et al. 1990): 0 = none, 1 = 1–5%, 2 = 6–10%, 3 = 11–20%, 4 = 21–30%, 5 = 31–50%, 6 = > 50% of leaf area with pustules.
- PDI = Σratings × 100 / (n × 6), after Wheeler 1969.
- Staghead incidence (% of plants) and severity (% of racemes) recorded one week before maturity.

**Results.**
- Unprotected PDI at 110 DAS (2011–12): 54–83%. PR-2006-14 is the most susceptible; NDRE-4 is lowest on leaves (54%).
- PRB-2008-5, PRE-2009-12 and PRB-2004-3-4 are relatively tolerant in 2012–13 (about 50%).
- Staghead incidence 1–23%, with no staghead in protected plots. Leaf susceptibility and staghead susceptibility rank differently: NDRE-4 has high leaf PDI in 2012–13 but the lowest staghead severity.

**Limitations / critique.**
- **Coarse PDI.** With 15 leaves on a 7-class scale, PDI takes very few distinct values (8.33, 54.15, 62.48… recur across varieties), which limits resolution of varietal differences.
- **Data-integrity flags.**
  - 2012–13 staghead *incidence* values duplicate the 2011–12 *severity* values almost exactly (8.30, 13.11, 3.74, 15.05…).
  - In 2011–12 protected plots, PDI goes from 8.33 at 100 DAS to 0 at 110 DAS, which is implausible for a cumulative rating unless leaves were shed.
  - Treat the tables with caution.
- **Protection was incomplete in 2012–13.** Protected-plot PDI was 33–40% at 110 DAS, so "protected" is not "healthy".

**Use for your work.**
- The **protected/unprotected split-plot of the same variety** is the cleanest way to get paired healthy-versus-diseased canopies for spectral work. It removes the cultivar and phenology confounds that plague satellite studies (Zheng 2018, entry 25).
- Use the 0–6 Conn scale with % area classes for ground truth. Record more leaves, or use image-based % area, to get a continuous target.
- Leaf PDI and staghead are partly decoupled. A leaf-level spectral model will not predict staghead (inflorescence), which needs separate canopy-top or pod-stage sensing.

## 28. Dev, Daniel, Upadhyay & Tewari (2019). Pathogenicity diversity in *Albugo candida* isolates causing white rust disease in rapeseed-mustard. *Int. J. Curr. Microbiol. App. Sci.* 8(12):621–627. doi:10.20546/ijcmas.2019.812.081 (file `ab55ebe3-Devanshu_Dev_et_al_species_to_be_innoculated.pdf`)

**Question.** Do 44 Indian *A. candida* isolates (17 states, 10 hosts) differ in symptom type on a common susceptible cultivar?

**Method.**
- Glasshouse inoculation on *B. juncea* cv. Varuna. The protocol is directly reusable for controlled experiments:
  - Sporangial suspension 2.5×10⁵ zoosporangia/mL, chilled overnight at 10 °C to release zoospores.
  - 10 µL per cotyledon lobe at 7–8 DAS.
  - 72 h dark at > 90% RH and 18 ± 2 °C, then glasshouse at 18 ± 2 °C and > 80% RH.
  - Symptoms appear at 10–15 DAI.
- Scored: pustule pattern (5 classes), pustule diameter (10 leaves, DMRT) and colour.

**Results.**
- All isolates produced creamy-white pustules, 0.5–2.5 mm (mean 1.59 mm).
- Five pattern groups: separate circular (9), coalesced circular (16), scattered pin-head (12), restricted to veins (4), and veins plus separate/coalesced (3).
- Includes IARI New Delhi isolates (Ac-VND on Varuna, Ac-PbND on Pusa Bahar, Ac-BcND on *B. carinata*).

**Limitations / critique.**
- Symptomatology only. There is no differential host set, latent-period or aggressiveness measure, so "pathotypes" from pustule pattern alone are speculative.
- Inconsistencies: the text says 33 isolates were grouped, the table sums to 44, and Ac-VMP appears in two groups.
- Pustule sizes are recorded in 0.5 mm steps, so DMRT on them is crude.

**Use for your work.**
- Pustule pattern (scattered pin-head versus coalesced) changes the fraction of leaf area covered at the same pustule count. That alters the leaf spectral signal and the per-pixel abundance at UAV GSD.
- If you inoculate, use a local isolate (e.g. the IARI/Delhi ones) and report it. Spectral thresholds calibrated on one isolate type may shift elsewhere.
- Symptoms appear first on the **abaxial (lower) leaf surface**, which is another reason nadir sensors see white rust late (see entry 24).

## 29. Mehta (2019/2020). Development of prediction models for the management of rapeseed-mustard diseases – current scenario. *Plant Disease Research* 34(2):81–. doi:10.5958/2249-8788.2019.00018.0 (file `47d28d6a-Development-of-prediction-models…pdf`)

**Type.** Review / presidential address (CCS HAU Hisar). It covers disease-progress growth models and weather-based prediction models for the 5 major rapeseed-mustard diseases.

**Key content.**
- **Growth-curve models:** exponential, monomolecular, logistic, Gompertz and Weibull, with linearised forms and R snippets for fitting disease-progress curves.
- **Conducive weather:**
  - Alternaria blight: Tmax 20–25 °C, Tmin about 15 °C, RHmorning > 90%, RHevening > 50%. Another study: Tmax 18–27 °C, Tmin 8–12 °C, RHmor > 92% in the *preceding week*.
  - White rust: Tmean > 15 °C, RH > 65%, intermittent rain. Leaf severity is correlated with afternoon RH > 40%. Staghead is linked to Tmax 20–29 °C, 2–6 h/day sunshine and up to 161 mm rain at flowering.
  - Downy mildew: 15–20 °C; leaf wetness 4–6 h at 20 °C or 6–8 h at 15 °C.
  - Powdery mildew: 16–28 °C, RH < 60%, dry Feb–Mar.
  - Sclerotinia: RH > 80%, Tmax ≤ 25 °C, Tmin 5–12 °C.
- **Models:**
  - Autoregressive weekly models, e.g. ALT_next = f(ALT_current, ALT_previous, weather).
  - Gompertz-based prediction (2006).
  - Multi-location work (Chattopadhyay et al. 2005: 8 locations × 10 sowing dates on Varuna) predicting crop age at first appearance about 1 week ahead.
  - Variety- and location-specific regression (Mehta et al.).

**Critique.**
- The author concedes models fitted at one location often fail elsewhere, and calls for multi-year, multi-location validation and for including variety, pathotype and microclimate.
- Most reported R² values are in-sample fits on weekly series. The time-confounding issue of entry 26 applies.
- There is no remote-sensing component.

**Use for your work.**
- This is the epidemiological layer of your framework: weather-driven risk models give the *prior* (when and where disease is likely). Remote sensing gives the *observation* (where it actually is).
- A Bayesian or ensemble combination, with weather risk × spectral evidence, is a defensible novel step for ISRO and IARI work.
- Lagged (preceding-week) weather terms and autoregressive disease terms are the standard; any satellite-plus-weather model should use them, not same-week weather.

## 30. Guo, Huang, Dong, Ye, Ma, Liu, Wu, Ren, Ruan & Geng (2021). Wheat yellow rust detection using UAV-based hyperspectral technology. *Remote Sensing* 13:123. doi:10.3390/rs13010123 (file `5f89566d-remotesensing-13-00123_3.pdf`) — *prep-doc study*

**Question.** At field scale, do UAV hyperspectral vegetation indices (VIs), GLCM texture features (TFs) or both best estimate yellow rust DI across infection stages? What spatial resolution is optimal?

**Data.**
- Langfang (Hebei), cv. Mingxian 169 (susceptible).
- **Three plots of 220 m² each:** two inoculated (A, B; NY/T 1443.1 protocol) and one healthy (C). All plots had the same N and water.
- Cubert UHD 185 snapshot hyperspectral camera (450–950 nm, 4 nm) on a UAV at 30 m: **1.2 cm GSD**, pan-sharpened.
- Six flights (7, 16, 23, 30, 36 and 42 DPI), 24 samples per flight (8 healthy + 16 inoculated), giving 144 samples (57 healthy, 87 infected).
- DI from 40 plants per 1 m² sample. Sample ROI = 50×50 pixels.
- Images **resampled** to 3, 5, 7, 10, 15 and 20 cm.

**Method.**
- Candidate VIs: NDVI, SIPI, PRI, NPCI, PSRI, PhRI, RVSI, TCARI, ARI, MSR, MCARI, YRI, GI, TVI, NRI.
- TFs: 8 GLCM statistics × 3 bands.
- Correlation filter; the top 5 VIs (NDVI, SIPI, PRI, PSRI, MSR) and top TFs are kept.
- PLSR per stage (early = 7 and 16 DPI, mid = 23 and 30 DPI, late = 36 and 42 DPI; n = 48 each), validated by **LOOCV**.

**Results.**

| Model | Early | Mid | Late |
|---|---|---|---|
| VI | ≤ 0.5 | best R² 0.75 (15 cm; 0.69–0.75 at most GSDs) | ~0.6 |
| TF | weak (R² as low as 0.28) | 0.65 | 0.82 |
| VI + TF | 0.55 (10 cm) | 0.79 (15 cm; 0.76 at 10 cm) | **0.88** (10 cm) |

- **Effect of GSD:** VI accuracy is nearly insensitive to GSD, but TF accuracy depends strongly on it. The authors call **~10 cm** optimal for VI+TF.
- **Interpretation:** VIs capture internal pigment changes early and mid; texture captures visible pustule and stripe patterns only once symptoms show.

**Contribution.**
- The canonical "UAV hyperspectral VI + texture, stage-wise" yellow rust paper; the UAV level of your 4-level chain.
- It shows texture adds value late, and that the best GSD is not the finest one.

**Limitations / critique.**
- **Plot = class confound.** All healthy samples come from one plot (C) and all infected from two (A, B). Any plot-level difference (soil, edge, sowing, illumination across the swath) is perfectly aliased with disease. With n = 3 plots, the effective replication for health status is about 1 versus 2.
- **Pseudo-replication in LOOCV.** Leaving out one sample keeps its neighbours from the same plot and date (and the same sample location on the other date of the stage) in training. Grouped CV by plot or date was needed (Roberts 2017, entry 7).
- **Resampled, not flown, resolutions.** Pixel-aggregated images ignore real changes in sensor MTF, BRDF and mixing with altitude. Zhang 2020 (entry 12) showed flown and resampled GSD can differ. The authors list this as a limitation.
- **"Optimal 10 cm" is within noise.** Mid-stage accuracy is 0.79 at 15 cm versus 0.76 at 10 cm, and there is an unexplained dip at 7 cm (0.53 for VI). With n = 48 and LOOCV, differences of about 0.03–0.05 R² are not meaningful; no CIs or repeated CV are reported.
- **Selection leakage.** Feature screening by correlation with DI is done on all samples before LOOCV.
- **Narrow conditions.** One cultivar, one season, inoculated (high-pressure) plots; no confounding stresses.

**Use for your mustard pipeline.**
- Plan for ≥ 3 healthy and ≥ 3 diseased plots in a randomised layout (e.g. the protected/unprotected split-plot of entry 27) so that plot is not class.
- Fly at 2–3 real altitudes rather than resampling.
- Expect texture to help mainly for late or visible symptoms: Alternaria lesions are larger and more textured than white rust pustules. VIs (PRI, PSRI, SIPI) carry the early signal.
- At a UAV GSD of about 10 cm, an Alternaria lesion of a few mm is sub-pixel, so detection is spectral mixing, not object detection.

## 31. Chattopadhyay, Agrawal, Kumar, Meena, Faujdar, Chakravarthy, Kumar, Goyal, Meena & Shekhar (2011). Epidemiology and development of forecasting models for white rust of *Brassica juncea* in India. *Archives of Phytopathology and Plant Protection* 44(8):751–763. doi:10.1080/03235400903458571 (files `63b2f5d9-…` and `667ded8c-…_1.pdf`, identical)

**Question.** Can weather-based models forecast, a few weeks after sowing, (Y1) crop age at first white rust appearance, (Y2) crop age at peak severity and (Y3) peak leaf severity or staghead count?

**Data.** This is the most substantial white rust epidemiology dataset in India.
- NRCRM Bharatpur, IARI New Delhi and CSKHPKV Kangra; 9 rabi seasons (1999–2000 to 2007–08).
- cv. Varuna plus a local cultivar (Rohini, BIO-902, RCC-4).
- **10 weekly sowing dates** (1 Oct – 3 Dec); plots 1.5 × 5 m; natural infection only, with no disease control.
- PDS on leaves and pods, scored twice a week on 10 tagged plants using the Conn et al. 1990 scale.
- Weather: Tmax, Tmin, morning (07:00) and afternoon (14:00) RH, sunshine and wind; leaf wetness from an AWS at Bharatpur.

**Method.**
- IASRI composite weather indices: z_i = Σ_w r_iw·x_iw, i.e. weekly weather weighted by its correlation with Y, summed from the pre-sowing week up to the forecast week. Interaction indices z_ij are built the same way.
- Stepwise MLR per location × cultivar, fitted on years 1–8. Year 9 (2007–08) is used for "validation" (paired t-test).

**Results.**
- **Timing:** first leaf symptoms at 36–131 DAS (typically about 50–57 DAS); stagheads at 60–123 DAS. Never before 36 DAS.
- **Sowing date:** later sowing means more disease. Peak leaf severity in 2002–03 at Bharatpur (Varuna) rose from 0% for 1 Oct sowing to 34.7% for 3 Dec sowing.
- **Leaf severity is favoured by:** afternoon RH > 40%, morning RH > 97%, mean RH > 72%, mean T > 10 °C, Tmax 16–24 °C.
- **Staghead is favoured by:** Tmax 20–29 °C, Tmin > 12 °C, morning RH > 97%.
- **Leaf wetness:** more than 10 h of leaf wetness in the preceding 3 days favours both.
- **Models:** location- and cultivar-specific models have R² 0.67–0.99. Y1 can be predicted from about week 4–5 after sowing (≥ 1 week before onset).
- **Transferability failed:** a common Varuna model across locations had low R² and was dropped. Staghead-timing models also had low R².

**Contribution.**
- The reference forecasting framework for mustard white rust from ICAR (NRCRM, IASRI, IARI).
- It establishes the weather thresholds and the strong sowing-date effect. The weighted weather index method is widely reused in Indian forewarning systems.

**Limitations / critique.**
- **The validation is not independent.** The authors state that, out of the candidate models fitted in the initial years, *only those whose predictions matched the 2007–08 observations closely are presented*. Choosing models on the validation year turns it into a selection set, which explains near-perfect residuals of 0–2 days in Tables 5–6. A true hold-out year (or leave-one-year-out) was needed.
- **Circular weights.** The index weights r_iw are correlations computed on the same training data, and stepwise selection follows. Both inflate R², with roughly 8 seasons × 10 sowings per model and strongly autocorrelated sowings.
- **No spatial transfer.** The models are location- and cultivar-specific, and the common model failed. This argues against applying them at satellite scale without local recalibration.
- **Reporting inconsistency.** The text says models were built "using data of the initial 8 years" but later "each of the 4 initial years".

**Use for your work.**
- Sowing date gives a 0 → 35% gradient in peak severity: retrieve it from the satellite NDVI time series and use it as a risk covariate.
- The thresholds (morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C, > 10 h leaf wetness over 3 days) can define a daily infection-risk layer from IMD gridded or ERA5-Land data. This is the "weather prior" in a Bayesian satellite + weather fusion.
- Validate any such model with leave-one-year-out and leave-one-site-out CV, which are exactly the failures above.
- Timing: leaf symptoms appear from about 50 DAS, so schedule UAV and satellite acquisitions between about 50 and 110 DAS. Stagheads (60–123 DAS) need a pod or inflorescence-stage acquisition.

## 32. Bal & Kumar (2014). Studies on the epidemiology of white rust and Alternaria leaf blight and their effect on the yield of Indian mustard. *African J. Agric. Res.* 9(2):302–306. doi:10.5897/AJAR2013.7352 (file `a494842d-epidemology_of_white_rust.pdf`)

**Design.**
- PAU RRS Gurdaspur (Punjab), rabi 2011–12, one season, cv. RLM 619.
- 10 plots, sprayed versus unsprayed, for yield loss.
- PDI on a 0–5 scale (Wheeler formula); simple correlation with weekly weather.

**Results.**
- White rust appeared at **42 DAS** (late December) and Alternaria leaf blight at about 61 DAS.
- Progress was slow until about 11 WAS, then rapid, peaking around 16 WAS (mean Tmax about 23 °C, RH > 75%).
- Both diseases are favoured by mean T of about 11–18 °C with RH > 70%. PDI is positively correlated with Tmax and Tmin, and negatively with RH and rain.
- Yield loss from both diseases combined is **about 36%**.

**Critique.**
- One season, one site, simple correlations: the same time-confounding as entry 26.
- Yield loss mixes white rust and Alternaria and cannot be attributed to either.

**Use.**
- Adds timing for Punjab: white rust onset about 6 weeks after sowing, Alternaria about 3 weeks later.
- **The two diseases overlap in time.** A spectral classifier for mustard must handle co-infection, or at least treat "disease present" as a combined class, before attempting disease-specific discrimination.
- The about 36% combined loss is a useful headline figure for motivating the work.

## 33. Baranowski, Jedryczka, Mazurek, Babula-Skowronska, Siedliska & Kaczmarek (2015). Hyperspectral and thermal imaging of oilseed rape (*Brassica napus*) response to fungal species of the genus *Alternaria*. *PLoS ONE* 10(3):e0122913. doi:10.1371/journal.pone.0122913 (file `a4a5ae0e-Hyperspectral_and_Thermal_Imaging_of_Alternaria_Mustard.pdf`)

**Question.** Can thermal imaging (8–13 µm) and VNIR + SWIR hyperspectral imaging detect *Alternaria* infection early in *B. napus*? Can they tell the days after inoculation (DAI) and the *Alternaria* species apart?

**Data.**
- Glasshouse, cv. Monolit (tissue-culture-derived, so very uniform), 6-week plants at the 3rd-leaf stage. Four replicates × 14 pots.
- Spray-inoculated with 2 isolates each of:
  - *A. brassicae* (the main Alternaria blight pathogen of mustard; 1×10⁵ spores/mL),
  - *A. brassicicola* and *A. alternata* (5×10⁵ spores/mL),
  - non-host *A. dauci*,
  - plus water controls.
- 72 h at 85% RH. Disease severity on a 0–9 scale at 3, 7, 14 and 21 DAI.
- **Thermal:** FLIR SC620 (640×480, NETD 40 mK), 20 leaves per class × date, measured at 21 °C and 70% RH.
- **Hyperspectral:** SPECIM V10E (400–1000 nm, 6.8 nm) and N25E (1000–2500 nm, 10 nm) line scanners over **excised leaves** on a conveyor, under halogen diffuse light.
- 279 leaf-mean spectra resampled to 61 channels (430–2376 nm, about 32 nm steps). Savitzky–Golay 2nd derivative.

**Method.**
- Eight Weka classifiers: NB, simple logistic, SVM, LibLINEAR, BNN/MLP, functional trees, RF and J48.
- 251 spectra for training/testing (10× random CV) and 28 for validation.
- Temperature: pixel-distribution statistics per class.

**Results.**
- **Disease course:** no symptoms at 3 DAI. At 7 DAI about 25% of plants were symptomatic with host species (severity about 0.5). At 14 DAI 90–100%; at 21 DAI severity 5.6–5.9 with yellowing and wilting. *A. dauci* gave only traces.
- **Thermal:** at 7 DAI infected areas are **cooler** irregular patches with a wider temperature range and a lower median than at 3 DAI. Distributions are non-normal. *A. dauci* differed from the host species.
- **Spectral:**
  - Lesion versus healthy tissue differs most in VIS at **545–700 nm** (chlorophyll and red edge) and, most strongly, in **SWIR and the water bands (about 1470 and 1900 nm)**.
  - 740–1250 nm differs between treatments.
  - 1400–2400 nm separates the *A. dauci* (non-host) response.
- **Classification:**
  - DAI: BNN about 90.5% (training/testing), 93.3% on the validation set; RF lowest at about 75%.
  - Species (5 classes including control): BNN 80.5% (training/testing), with other classifiers much lower on validation (some about 53%). Per-class accuracy: control 84%, other species 72–86%.

**Contribution.**
- The only paper in the set imaging *A. brassicae* on a *Brassica* host across VNIR, SWIR and thermal.
- It gives leaf-level evidence for the chlorophyll/red-edge and SWIR/water signals of Alternaria lesions, plus a thermal response, which are the first two levels of your chain.

**Limitations / critique.**
- **Not early detection in the presymptomatic sense.** The claim of "early" detection rests mostly on 7 DAI, when symptoms were already visible on about 25% of plants. There is no presymptomatic test at 3 DAI against controls.
- **DAI classification is confounded with leaf age.** All plants age between measurement days, so separating "3 versus 7 versus 14 versus 21 DAI" may partly be separating leaf age, and severity at 14–21 DAI is obvious. This is not evidence of infection-stage sensing.
- **Pseudo-replication.**
  - Thermal statistics pool about 10⁶ pixels from 20 leaves, so significance tests are trivially passed. The unit should be the leaf or plant.
  - Spectral CV is random over leaves, so leaves from the same plant or pot can fall on both sides of a split.
  - The 28-spectrum validation set is too small: about ±10% CI.
- **Lab artefacts.** Excised leaves under halogen light. The **water bands that separate best (1450 and 1940 nm) are unusable in the field and from space** because of atmospheric water vapour. Excision also starts dehydration, which shifts the SWIR signal.
- **Thermal confounds.** Leaves were measured at constant 21 °C and 70% RH, with no leaf energy-balance normalisation (despite citing it) and no reference surfaces. Cooler lesions at 7 DAI (from membrane leakage or evaporation) can reverse to warmer once tissue is necrotic or stomata close. The sign is stage-dependent, so a single threshold is unsafe.

**Relevance to your mustard work.**
- The VIS signal (545–700 nm) matches the Alternaria bands from Shukla 2023 for mustard (entry 23: 636–693, 717–728 and 757–769 nm). The two are complementary: Shukla adds red-edge and NIR specifics; Baranowski adds SWIR.
- For satellite transfer, use the SWIR windows outside water absorption (about 1550–1750 and 2050–2350 nm; Sentinel-2 B11 and B12). LISS-IV has no SWIR, but AWiFS/LISS-III do (1.55–1.70 µm), at coarser resolution.
- Thermal is plausible at UAV level but needs CWSI-type normalisation (wet/dry references, air temperature, VPD; see Leinonen & Jones 2004, entry 1). A sign change with lesion stage is expected.
- **Design lesson:** a presymptomatic claim needs measurements at 1–4 DAI against same-age controls, with the plant as the CV group.

## 34. Liu L., Dong, Huang, Du & Ma (2020). Monitoring wheat Fusarium head blight using unmanned aerial vehicle hyperspectral imagery. *Remote Sensing* 12:3811. doi:10.3390/rs12223811 (file `64bfc9e6-remotesensing-12-03811-v2.pdf`) — *prep-doc study*

**Question.** Can UAV hyperspectral imagery separate slightly from severely FHB-infected wheat canopies at field scale?

**Data.**
- Lujiang County, Anhui; one 5000 m² field with uniform cultivar and management; natural infection.
- UAV hyperspectral camera (UHD-type snapshot, 125 bands) at 60 m: 4 cm GSD. Flown 3 and 8 May 2019 (grain filling).
- **50 plots of 1 m²** (60 × 60 cm canopy area), flagged.
- Ground truth: ratio of infected plants, from which plots are binarised as **slight (< 30%) versus severe (> 30%)**. There is **no healthy class**.

**Method.**
1. SVM land-cover mask (OA about 87%) to keep wheat-canopy pixels.
2. Plot mean of a 15 × 15 pixel window.
3. Features: original bands, VIs and texture (GLCM, LBP).
4. Univariate ROC/AUC per feature with optimal thresholds; backward feature selection with AIC.
5. BP neural network with simulated-annealing weight optimisation, compared against PLSR, FLDA, LR, RF and SVM.
6. Validation: 80/20 splits repeated 100×; a separate "test set" of **central pixels of the same plots**.

**Results.**
- Red-region bands are most informative.
- **MCARI alone gives AUC = 1.0 (SD 0.0)**; texture is moderate and most variable.
- Improved BPNN reaches OA **98%** on the test set (49/50 per class). FLDA, RF and SVM tie lower; PLSR 91%; LR is worst.

**Contribution.** The UAV hyperspectral FHB study cited in the prep doc. It points to chlorophyll-absorption indices (MCARI, red band) for head-blight severity at grain filling.

**Limitations / critique.** This is one of the weakest validations in the set.
- **The test set is not independent.** "Test" samples are central pixels of the very plots whose 15 × 15 means trained the model. The same canopy and label appear in both, so the 98% is essentially a resubstitution accuracy.
- **Perfect univariate separation** (MCARI AUC = 1.0) with n = 100 (50 plots × 2 dates, 5 days apart) from one field suggests the two classes differ in something systematic beyond FHB. Severe plots may cluster spatially, by earlier maturity or by senescence. No spatial map of plot classes is given.
- **No healthy class, binary threshold at 30%.** Separating slight from severe at grain filling is easier and less useful than detecting presence. Head blight also coincides with natural ear senescence and yellowing.
- **Incidence, not severity.** The label counts infected plants, not the bleached-spikelet fraction.
- The SA-BPNN "improvement" over RF/SVM (98% versus about 94–96%) is 1–2 samples out of 100, not significant.

**Use for your work.**
- Head and pod diseases (FHB here; mustard **staghead** from white rust, and Alternaria on siliquae) are visible from nadir in a way lower-leaf infections are not. A pod-stage UAV flight is worth planning.
- Do not reuse its validation design. Hold out whole plots, or better, spatial blocks.

## 35. Yu R., Luo, Zhou, Zhang, Wu & Ren (2021). Early detection of pine wilt disease using UAV-based hyperspectral imagery and ground-based spectra (Chinese pine, *Pinus tabulaeformis*). *Forest Ecosystems* 8:44. doi:10.1186/s40663-021-00328-6 (file `f03bb088-s40663-021-00328-6.pdf`) — *prep-doc study (ASD + UAV at the same site)*

**Question.** Can ground spectra and UAV hyperspectral data classify four pine wilt disease (PWD) stages at the tree level (healthy, early, middle, serious)? Which feature family works best?

**Data.**
- Liaoning, 3 plots, 218 trees: 76 healthy, 54 early, 47 middle, 41 serious. PWN confirmed by the Baermann funnel on a sample of discoloured trees.
- **Stage assigned visually** from needle colour (dark green → slightly yellow → yellow-brown → reddish-brown), resin flow and vigour, by majority vote of 4 people.
- Chlorophyll (CCM-300) and water content measured per tree.
- **Ground:** ASD FieldSpec 4 on representative branches, 12–17 Aug 2019.
- **UAV:** 281-band VNIR hyperspectral camera (400–1000 nm, 2.1 nm), 18 Aug 2019. Crowns segmented by object-based segmentation plus manual ROIs; shadowed and overlapping crowns discarded, leaving **121 of 218 trees**.

**Method.** RF with VIs, red-edge parameters (REP, SDR, etc.), moisture indices (ground only, since SWIR is needed) and combinations. Ground data used a split; UAV used 10-fold CV on all 121 trees. MDA importance.

**Results.**
- **Ground, 4 stages:** all features OA 80.2% (κ 0.73); REPs 79.3%; VIs 75.2%; MIs 74.4%.
- **Healthy versus early (ground):** REPs best, OA 80.3%, but κ only 0.58.
- **UAV, 4 stages:** combined features OA 74.4% (κ 0.66). Healthy versus early: REPs 71.7%, **κ 0.40**.
- **Top variables:** green-peak height (ground) and red-edge derivative sum (UAV). REPs > VIs > MIs.

**Contribution.**
- One of the few studies to compare **ground ASD and UAV hyperspectral data on the same trees and dates**, which is the leaf/canopy → UAV link in your chain.
- It quantifies the accuracy lost on scaling up (about 6 points OA; healthy-versus-early κ falls from 0.58 to 0.40) and confirms the red edge as the most transferable early signal.

**Limitations / critique.**
- **"Early" is not presymptomatic.** Early-stage trees are defined by *slightly yellowed needles*, so the classifier predicts a visually scored colour from spectra. That is partly circular, and it is not detection before visible change.
- **Selection bias in the UAV set.** 45% of trees were dropped (overlap and shadow), probably not at random: larger, isolated or dead crowns survive segmentation.
- **Weak healthy-versus-early agreement** (κ 0.40 from UAV) is the operationally relevant number, and the authors concede it needs improvement.
- **Spatial dependence.** Random CV over trees in 3 plots, where infected trees cluster (vector spread), means spatially autocorrelated samples. Plot-wise CV would be fairer.
- **No SWIR on the UAV**, so the water signal (a key PWD mechanism) was unavailable at the UAV level. The feature sets therefore differ between scales.
- Single date.

**Use for your work.**
- A good template for the canopy → UAV comparison: same plants, consecutive days, with accuracy loss reported per feature family. Do this for mustard, with paired ASD and UAV measurements on the same tagged plots.
- Expect κ for early versus healthy to fall noticeably from ground to UAV.
- Red-edge parameters (REP, SDR) are the most robust early features across scales, consistent with Zheng 2018 (entry 25) and Shukla 2023 (entry 23).

## 36. Juneja, Dhaliwal & Srivastava (2025). Healthy–Disease Mustard Leaf Set (HDMLS): a dataset for mustard disease detection. *J. Information Systems Engineering & Management* 10(18s) (file `d8d19828-mustard_disease_detection.pdf`)

**What it is.**
- An RGB field-photo dataset of *B. juncea* leaves (Haryana/NCR region; about 350 person-hours of smartphone and camera photography).
- 2889 images in 5 classes: **white rust early, middle and late stage; Alternaria blight; healthy**. Augmented to 5663.
- 80/20 split. ResNet-50, Xception and DenseNet trained for 20 epochs and compared on HDMLS and PlantDoc.

**Results.** ResNet-50 and Xception reach accuracy 0.88. ResNet-50 has mAP 0.70 and mIoU 0.52; DenseNet 0.84 accuracy, mIoU 0.35.

**Critique.**
- **Labelling expertise and protocol unstated.** There is no plant pathologist verification and no stage criteria for "early/middle/late" white rust (no link to the Conn 0–6 scale of entry 27).
- **Augmentation before the split?** The paper reports the augmented total (5663) and then an 80/20 split. If augmented copies of the same leaf land in both train and test, accuracy is inflated. Not clarified.
- **Probably image-level random split.** Multiple photos of the same plant or field on the same day leak across sets. No site or date hold-out.
- mAP and mIoU are reported without box or mask annotation details.
- Accuracy of 0.88 on 5 classes is modest, but not comparable to anything without a proper protocol.

**Use for your work.**
- **Directly relevant:** one of the few public mustard datasets with white rust stages and Alternaria. It could serve as a symptom-stage reference at leaf level (level 1 of your chain) or for an RGB smartphone ground-truth app.
- If you use it, re-split by acquisition session or field, and report the expert-validated subset.
- RGB leaf photos say nothing about canopy reflectance. Pair them with ASD and hyperspectral measurements to link visual stage to spectral stage.

## 37. Revill, Florence, MacArthur, Hoad, Rees & Williams (2020). Quantifying uncertainty and bridging the scaling gap in the retrieval of leaf area index by coupling Sentinel-2 and UAV observations. *Remote Sensing* 12:1843. doi:10.3390/rs12111843 (file `e72007ad-remotesensing-12-01843-v2.pdf`) — *prep-doc study (the UAV-as-bridge template)*

**Question.** Can UAV data, with bands matching Sentinel-2, act as an intermediate scale for calibrating Sentinel-2 LAI retrievals, compared with calibrating Sentinel-2 directly from ground plots?

**Data.**
- Two commercial winter-wheat farms in SE Scotland, 2017/18. 80 ground LAI points (SunScan, 3 replicates in a 2 m square, bias-corrected against destructive leaf-area-meter samples) over several growth stages.
- **MAIA multispectral camera with 9 band-pass filters matched to Sentinel-2 B1–B9**, about 4.7 cm GSD resampled to 5 cm, reflectance-panel calibration.
- Six cloud-free Sentinel-2 L2A images within **±5 days** of the UAV flights, used at native 20 m.

**Method.**
1. Compare CI_red-edge from UAV (aggregated to the 20 m grid) and from Sentinel-2, per growth stage.
2. GPR with only B5 (705 nm) and B8a (865 nm), chosen from earlier work.
3. **Single-stage:** ground LAI → Sentinel-2 20 m reflectance.
4. **Two-stage:** ground LAI → UAV GPR model (1 m window) → UAV LAI map aggregated to 20 m → train the Sentinel-2 GPR on those many 20 m UAV-LAI pixels.
5. Random 40/40 split of the 80 ground points for calibration and validation.

**Results.**
- **Platform agreement grows with canopy closure.** UAV versus Sentinel-2 CI_red-edge R² rises from 0.32 at stem elongation to 0.75 at milk development.
- **Systematic offset.** UAV CI_red-edge is always higher (mean NRMSE 27%), and UAV within-field CV (17%) exceeds Sentinel-2 (12%).
- **LAI retrieval:** single-stage Sentinel-2 calibration R² 0.29 (NRMSE 17%); **two-stage R² 0.88 (NRMSE 8%)**. Errors and biases fall by more than 50%. The two-stage model explains about 3× more variance among 20 m pixels.
- **Mechanism:** ground points sample 2–3 m heterogeneity non-randomly. The UAV supplies wall-to-wall, area-matched training targets for each 20 m pixel.

**Contribution.**
- The methodological backbone of your step "UAV → satellite": use UAV maps, calibrated on ground plots, to train satellite models at the satellite's own pixel support. This removes the point-versus-pixel scale mismatch.
- A sensor with spectrally matched bands removes band-definition differences, leaving only scale and illumination effects.

**Limitations / critique.**
- **LAI is a continuous, spatially smooth variable;** disease is patchy and low-prevalence. Aggregating a UAV disease map to 20 m (or LISS-IV 5.8 m) dilutes foci. Expect the two-stage gain to be smaller and threshold-dependent for disease.
- **Constant UAV–Sentinel-2 bias** (CI_red-edge 27% higher from UAV) means radiometric and BRDF differences remain. The UAV-to-satellite step needs cross-calibration, not just aggregation.
- **±5-day mismatch** between UAV and Sentinel-2 is tolerable for LAI but not for fast-moving epidemics, where severity can double in a week (e.g. white rust r ≈ 0.1–0.3/week; entry 26).
- **Validation is light.** n = 40 validation points; random split across farms and dates (no farm-wise or date-wise hold-out); one season. It is not fully clear whether the two-stage validation compares Sentinel-2 to ground LAI or to UAV-derived LAI at 20 m. If the latter, part of the gain is shared-model agreement. Check Section 2.4 before quoting R² 0.88.
- Early growth stages, when canopy cover is low and the soil background is high, give poor cross-scale agreement. That is exactly when early disease detection is wanted.

**Use for your mustard pipeline.**
- Fly a multispectral camera with LISS-IV-like and Sentinel-2-like bands (e.g. MicaSense RedEdge-MX or Parrot Sequoia, whose bands roughly match green/red/red-edge/NIR) close to the satellite overpass, ideally the same day.
- Use the UAV disease-index or severity map as the training target at the 5.8 m (LISS-IV) or 10–20 m (Sentinel-2) pixel level. Report the cross-platform bias.
- Expect better agreement after mustard canopy closure (flowering to pod), which coincides with the main white rust and Alternaria window.

## 38. Mishra, Kolte, Nashaat & Awasthi (2009). Pathological and biochemical changes in *Brassica juncea* (mustard) infected with *Albugo candida* (white rust). *Plant Pathology* 58:80–86. doi:10.1111/j.1365-3059.2008.01939.x (file `5e8adab2-Plant_Pathology_-_2009_-_Mishra…pdf`)

**Design.**
- GBPUA&T Pantnagar with Rothamsted. Controlled-environment inoculation of 6 *B. juncea* genotypes: susceptible Varuna and Kranti, plus resistant or moderate EC-399296, EC-399299, EC-399301 and EC-399313.
- Two stages: cotyledon and true leaf.
- Measured: incubation period, pustule type, sporulation, DI (0–100%), and leaf protein (Lowry), total phenols (Folin–Ciocalteu), and total, reducing and non-reducing sugars at several days after inoculation.

**Findings.**
- Protein content is **highest in the most susceptible genotypes** (Varuna at cotyledon stage, Kranti at true leaf) and lowest in resistant EC lines. Protein is generally higher in uninoculated than inoculated cotyledons.
- Phenols and sugars are generally **negatively** correlated with DI, but inconsistently when DI differences are small.
- Resistance shows as longer incubation, smaller or fewer pustules and lower sporulation.

**Critique.** Controlled environment only; few genotypes; correlations across 6 genotypes (tiny n); constitutive versus induced changes only partly separated.

**Relevance to remote sensing.**
- White rust alters leaf protein, phenolics and sugars as well as chlorophyll. That gives a biochemical basis for SWIR absorption features (protein and N at about 1510, 2054 and 2172 nm; phenolics in the visible/UV and SWIR) in leaf-level hyperspectral work.
- Genotype-dependent biochemistry means **spectral disease signatures may be cultivar-specific**. Include at least 2 cultivars (e.g. Varuna plus a tolerant line) when building indices.

## 39. Singh M., Savary, Nain, Setiya & Tewari (2023/2024). Multivariate analysis of the effects of weather variables on white rust epidemics and yield reduction of mustard over multiple growing seasons. *Plant Pathology* 73:791–809. doi:10.1111/ppa.13851 (file `b8fa2cf7-Plant_Pathology_-_2023_-_Singh…pdf`)

**Question.** Which modelling approach best predicts white rust epidemiological variables and yield from weather indices?
- Approaches: ANN, LASSO, Elastic Net, ridge and RF.
- Targets: P1 crop age at first appearance, P2 crop age at peak severity, P3 peak severity, P4 AUDPC, P5 yield.

**Data.**
- GBPUA&T Pantnagar. **14 seasons × 8 sowing dates = 112 epidemics**, with an agromet observatory within 100 m.
- Weekly weather indices (IASRI weighted-correlation type, as in entry 31): Tmax, Tmin, RH I and II, rainfall, sunshine and interactions.

**Method.**
- **One model per sowing date per response:** 5 methods × 5 responses × 8 sowing dates, giving about 200 models.
- Random split: 20% test, then the remaining 80% split 70:30 into training and validation.

**Results.**
- All methods fit well in calibration.
- At validation, ANN is reported with **R²val ≈ 1.00, nRMSE ≈ 0.00, MBE ≈ 0.00 in most cases**. RF and LASSO are acceptable for AUDPC and yield; ENET and ridge are unsatisfactory.
- PaD sensitivity analysis ranks the top weather predictors.

**Critique.** This needs to be quoted carefully.
- **n per model ≈ 14** (one value per season for a given sowing date). A 20% test set is about 3 points, and a 30% validation of the rest is about 3 more, leaving about 8 points to train an ANN on dozens of weather indices.
- R²val ≈ 1.00 with nRMSE ≈ 0 on 3 points is a red flag for overfitting, leakage (the correlation-weighted indices are computed on all years before splitting) or a reporting artefact. It is not evidence of a robust forecaster.
- A random split, not leave-one-season-out, ignores the temporal structure. Reporting no uncertainty across random splits worsens this.
- Positive: 14 seasons is the longest white rust record here. Linking disease variables to measured yield is valuable. The Savary co-authorship brings a solid epidemiological framing.

**Use for your work.**
- Cite it for the dataset scale and the weather → epidemic → yield chain. Do not cite the ANN accuracy as achievable.
- For any weather prior in your fusion model, use leave-one-season-out validation and pool across sowing dates, with sowing date as a covariate rather than a separate model.
- Pantnagar (GBPUA&T) is the source of several white rust datasets in this collection (entries 24, 27, 28, 38, 39). It is a possible field partner or ground-truth site for a remote-sensing campaign.

---
### Reading log: duplicate uploads (no separate entry)
- `40b19e7c-17.pdf` is the same file as `256ed962-agronomy-16-02344.pdf`.
- `21a539d2-Deep_Learning-Based_Spatiotemporal_Fusion…` is the same file as `711f5230-11.pdf`: Xiao 2023 (entry 16).
- `8a158547-Artificial_Intelligence_multi_class…` is the same file as `698e8dea-…Drone_multiclass…`: Albattah 2022.
- `667ded8c-Epidemiology…_1.pdf` is the same file as `63b2f5d9-…`: entry 31.
- `29ced19e-Ladhu_Ram_and_R.P._Awasthi_white_rust.pdf` is the same file as `429e5749-Disease_index.pdf`: entry 27.
- `8a8b96bb-` and `c4f6c6bc-powdery_mildew_by_hyper_spectral.pdf` are identical (Zhang J. 2012, COMPAG 85:13–23).
- `6d99ecc2-` and `789ea893-Lands-DSS…` are the same paper (different PDF bytes).
- Same paper as an existing entry, different PDF copy:
  - `cec97824-Fusion_of_Multisensor…Litchi…_1.pdf`: entry 15.
  - `00dc2562-Hyperspectral_and_Multispectral_Data_Fusion…`: entry 18.
  - `efb3a221-PAN_and_HS_fusion.pdf`: entry 17.
  - `09b8213d-light_leaf_spot…` and `cedddb82-s13007-019-0389-9.pdf`: entry 14.
  - `bf0f0bf2-rust_through_sentinel_2.pdf`: entry 25.
  - `b8a4cf11-RGBLIDAR.pdf`: entry 19.
  - `a0f6ab17-resolution.pdf`: entry 12.
  - `52c899cb-resolution2.pdf`: entry 13.
- `8234518b-weather_based_prediction_of_white_rust.pdf` is the same paper as entry 39.
- `136693f8-tomato_bacterial_leaf_spot.pdf` is identical to `05816038-s41598-024-78650-6_1.pdf`.
- `15f976c6-wheat_strip_rust.pdf` is identical to `bd87f64a-RUSTQNET.pdf`.
- `49c7d975-yield_prediction_using_sensor_fusion.pdf` is identical to `5af7ba5d-s11119-022-09938-8.pdf`.
- `2b072644-remotesensing-18-02800.pdf.crdownload` is a truncated download and cannot be read. Please re-upload.
---

## 40. Shrivastava, Tripathi, Tiwari, Singh, Tripathi, Tiwari, Parihar, Singh & Chauhan (2023). Screening of Indian mustard genotypes against white rust disease based on disease indexing. *Biological Forum* 15(4):268–272 (file `f4c552fe-Screening-of-Indian-Mustard-Genotypes…pdf`)

**Design.**
- RVSKVV Gwalior (MP), rabi 2021–22, one season. 75 genotypes in an RBD with 2 replicates under natural epiphytotic conditions.
- **0–9 leaf scale** with % leaf area classes: 0 immune; 1 < 5% (HR); 3 = 5–10% (R); 5 = 11–25% (MR); 7 = 26–50% (S); 9 > 50% (HS). PDI by the McKinney formula.

**Results.**
- No genotype was free of white rust. Only 3 were resistant; 26 moderately resistant (e.g. Vasundhara, Pusa Jagannath, Kiran, PM-27, several WRR lines, GSL-1, GSC-7 and other non-*juncea* types); most were susceptible (e.g. Pusa Bold, Rohini, RH-749, Vardan, NRC-DR-2).

**Critique.** One season, 2 replicates, a single assessment; no inoculum check or spreader rows reported. A breeding screen, not epidemiology.

**Use for your work.**
- It lists cultivar reaction classes you can use to pick contrasting cultivars for spectral experiments, e.g. susceptible Rohini or Pusa Bold versus moderately resistant Pusa Jagannath or Vasundhara.
- It gives the standard AICRP 0–9 scale. Note that **three white rust scales co-exist** in this collection: Conn 0–6 (entries 27 and 31), the AICRP 0–9 here, and 0–5 (entry 32). Fix one and report its % area class bounds, so PDI is comparable to the spectral data.

## 41. Mahlein, Rumpf, Welke, Dehne, Plümer, Steiner & Oerke (2013). Development of spectral indices for detecting and identifying plant diseases. *Remote Sensing of Environment* 128:21–30. doi:10.1016/j.rse.2012.09.019 (file `c80222bf-RELIEF.pdf`) — *method paper: spectral disease indices (SDIs)*

**Question.** Can disease-*specific* two-band indices be designed, rather than generic VIs, that both detect and identify individual diseases? Do they transfer to independent data?

**Data.**
- Glasshouse sugar beet (cv. Pauletta), 15 plants per class: healthy, *Cercospora* leaf spot (CLS), sugar beet rust (*Uromyces betae*) and powdery mildew (*Erysiphe betae*).
- ASD leaf-clip spectra daily to 21 DAI. Severity 1–30% used for index development.
- Constraints: 450–950 nm only, resampled to 6 nm, minimum band separation.
- **Independent tests:** (a) field ASD canopy spectra at 1 m over 50 geo-referenced points (Klein-Altendorf, Sept 2008); (b) laboratory hyperspectral imaging (ImSpector V10E).

**Method.**
1. RELIEF-F feature weighting of single bands and normalised band differences, one-versus-all per class.
2. Exhaustive search over the top 25% of features for an index of the form ND(λ1, λ2) ± a·R(λ3).
3. Stratified 8-fold CV. Comparison with NDVI, PRI, ARI, mCAI, PSSR and others.

**Resulting indices (known in the literature as Mahlein SDIs).**
- **CLSI** = (R698 − R570)/(R698 + R570) − R734
- **SBRI** = (R570 − R513)/(R570 + R513) + R704/2
- **PMI** = (R520 − R584)/(R520 + R584) + R724
- **Healthy index HI** = (R534 − R698)/(R534 + R698) − R704/2

**Results.**
- Balanced accuracy for healthy, CLS, rust and powdery mildew: **89%, 92%, 87%, 85%**.
- HI separates healthy from all diseased leaves at 89% (class precision 93.5%).
- SDIs outperform NDVI and pigment indices; mCAI, ARI and PRI come next for CLS (89.5%, 84%, …).
- Symptom-specific shapes:
  - CLS: blue shift of the red edge; reflectance up at 550–700 nm and down at 700–900 nm.
  - Powdery mildew: a near-parallel upward shift (white mycelium), so normalised differences work best.
  - Rust: opposing changes at different ranges.
- At 1–2% severity, classification is difficult.
- Indices ran on both the imaging and the field data (qualitatively successful).

**Contribution.** The reference method for building **disease-specific indices** (feature relevance → constrained band search → index → independent transfer test). This is exactly what a mustard Alternaria/white rust index would need.

**Limitations / critique.**
- Development is at leaf-clip level with its own illumination. Canopy, field and imaging transfer is shown largely qualitatively, and the field test has only 50 points.
- One host and one cultivar; diseases inoculated separately, so no mixed infections or abiotic stresses (N, drought, senescence) in the "all other" class.
- 6 nm narrow bands; not directly computable on broadband satellites (cf. Zheng 2018, entry 25, for a satellite-band equivalent).
- One-versus-all CV over leaves from 15 plants per class: leaves from the same plant probably appear in both folds.

**Use for your mustard pipeline.** A ready recipe for two indices:
- A **mustard white rust index (MWRI)**: white pustules give a powdery-mildew-like brightening, so expect normalised visible differences to work, as for PMI.
- A **mustard Alternaria index (MAI)**: necrotic and chlorotic lesions give CLS-like red-edge shifts. Start from Shukla 2023's bands (entry 23).
- Build them from leaf ASD data with RELIEF-F, then test transfer at canopy (ASD at 1 m), UAV hyperspectral, and simulated Sentinel-2/LISS-IV levels.
- Include abiotic stress and senescence in the negative class: this paper's main gap.

## 42. Sanjana Veni, Rao, Patil & Kulkarni (2024). Evaluation of efficacy of new fungicides and bio-agents for the management of white rust of mustard. *The Pharma Innovation Journal* 13(4):45–50 (file `8b940442-staghead.pdf`)

**Design.**
- UAS Dharwad (Karnataka), rabi 2022–23 (sown 2 Nov 2022).
- Lab: poisoned-food and dual-culture tests (*Trichoderma harzianum*, *Pseudomonas fluorescens*, *Bacillus subtilis*).
- Field: fungicide trial, with 2 sprays 7 days apart starting at **disease onset, 50 DAS**.

**Results.**
- Best: **azoxystrobin 18.2% + difenoconazole 11.4% SC at 0.1%**, and **metalaxyl 8% + mancozeb 64% at 0.2%**. Both had lowest PDI and staghead with the best yield and returns.
- Unsprayed control had **staghead incidence of about 61%**.

**Critique.** One season and one site; management only.

**Use for your work.**
- Onset at about 50 DAS in peninsular India agrees with northern data (entries 31 and 32: 42–57 DAS).
- The 61% staghead in unsprayed plots shows how large the inflorescence phase can be: canopy-top imaging at flowering and pod stage should capture it.
- Sprayed versus unsprayed plots (as here and in entry 27) are a ready-made source of contrasting canopies for spectral calibration.
- For a remote-sensing project, the decision being supported is when to make the first spray around onset. Detection must come *before* about 50 DAS to add value over calendar spraying.

## 43. Flowering in *Brassica* canopies: four UAV papers read as a cluster
Files:
- `d05fc7c6-` and `3b844891-Flowering_Index_for_Canola_Yield_Modelling.pdf` (identical): HrFI paper, U. Saskatchewan, 2022.
- `ebfd8df7-Flower_segmentation_using_NDYI_thresholding.pdf`: Zhang T. et al. 2021, *Front. Plant Sci.* 12:686332.
- `156d0d83-automatic_counting_of_rapeseed.pdf`: Li J. et al. 2023, *Front. Plant Sci.* 14:1101143.
- `a5aae299-semi-supervised_semantic_for_flower.pdf`: Li J. et al. 2025, *Plant Methods* 21:54 (DM_CorrMatch).

**What they show.**
- **Zhang 2021.** 56 *Brassica* genotypes (53 *B. napus*, 2 *B. carinata*, **1 *B. juncea***), Saskatchewan, 2016–18, multiple sites. UAV multispectral and RGB imagery through flowering.
  - **NDYI = (G − B)/(G + B)** tracks flower number and cover. Thresholded NDYI segments flowers.
  - Cumulative flowering (area under the NDYI curve) predicts seed yield.
  - Yellow petals strongly raise green and red reflectance and absorb blue (carotenoids, flavonoids).
- **HrFI paper.** 192 plots (6 row spacings × 8 seeding rates × 4 replicates); 0.15 cm GSD RGB (100 MP iXU 1000).
  - Compares NDYI, RBNI, MYI and a new **High-resolution Flowering Index (HrFI)** via LDA for flower-pixel segmentation.
  - HrFI and MYI handle within-canopy shadow better than NDYI and RBNI.
  - Flower area versus yield: R² 0.82 at peak flowering, 0.72 early; cumulative flower area explains 75% of yield. 70/30 split.
- **Li 2023.** Inflorescence counting recast as object detection (YOLO-type) on UAV RGB at OCRI-CAAS Wuhan; low-cost counting for yield estimation.
- **Li 2025.** Semi-supervised segmentation (CorrMatch + DDPM-generated samples + Mamba-DeepLabv3+) on 720 UAV images (RFSD dataset). Addresses scarce labels and irregular inflorescence shapes for flower-coverage estimation.

**Critique (shared).**
- Mostly single-region (Saskatchewan or Wuhan) *B. napus*. Only one *B. juncea* line in Zhang 2021, and Indian mustard has smaller, denser, longer-lasting flowering.
- Random plot splits within a year; yield models not transferred across seasons or sites.
- RGB-only work cannot separate flower from senescent or chlorotic yellow tissue.

**Why this matters for your mustard disease work. This is a major confounder that the disease papers ignore.**
1. **The flowering signal swamps the disease signal.** From about 45 to 90 DAS, yellow petals dominate nadir canopy reflectance, raising green and red and lowering NDVI. That window overlaps the white rust and Alternaria epidemic window (onset about 42–57 DAS, rapid increase at about 11–17 WAS; entries 26, 31, 32). Disease indices built on red increase or chlorophyll loss (PSRI, REDSI, MCARI, NDVI) will respond to flowering as if it were disease. Most published "disease" indices were calibrated on cereals with no such phase.
2. **Mitigations:**
   - Segment and mask flower pixels at UAV scale (NDYI, HrFI or MYI thresholds; DL segmentation).
   - Stratify models by phenostage (pre-flowering, flowering, pod).
   - Include flowering fraction as a covariate at satellite scale, where flowers cannot be masked. Sentinel-2 or LISS-IV NDYI-type green–blue contrasts are possible, but LISS-IV has no blue band.
3. **Disease effects on flowering are themselves a signal.** Staghead (systemic white rust; up to about 61% incidence in unsprayed plots, entry 42) deforms and sterilises inflorescences. That should *reduce or alter* yellow flower cover and its timing. Flower cover is also the best single yield proxy (R² 0.75–0.82). A "flowering deficit" relative to healthy or protected plots is a candidate disease-impact metric.
4. **Satellite timing:** in the Indo-Gangetic plain, mustard flowering is visible from space (the canola/mustard "yellow" signal is used for crop mapping). Plan acquisitions before flowering (about 35–45 DAS, for early leaf infection) and after petal fall (pod stage).

## 44. Jiang J. et al. (2023). Combining UAV and Sentinel-2 satellite multispectral images to diagnose crop growth and N status in winter wheat at the county scale (Xinghua, Jiangsu) (file `2e3f1814-Combining_UAV_and_Sentinel_2…pdf`; accepted-manuscript version) — *prep-doc study*

**Question.** Can UAV maps of plant dry matter (PDM) and N accumulation (PNA), aggregated to the Sentinel-2 grid, calibrate Sentinel-2 models that map wheat N status (NNI) across a whole county?

**Data.**
- 7 experiments at 4 farms, 2017–2021, with multiple cultivars (Yangmai 23, Yangmai 25, Nongmai 88) and N rates.
- eBee fixed-wing UAV with Parrot Sequoia at 100 m: **10 cm GSD**.
- Sentinel-2 L2A with 20 m bands downscaled to 10 m.
- Ground: 20 plants per 10 × 10 m sampling point (GPS) at jointing and booting. Local station weather.

**Method.**
1. Ground → UAV models give UAV-PDM and UAV-PNA maps.
2. **Pixel aggregation to 10 m.**
3. Sentinel-2 indices plus weather → upscaled PDM and PNA, using RF, elastic net (glmnet), ANN and PLS with 10-fold CV on experiments 1–6.
4. **Independent validation on experiment 7.**
5. NNI computed indirectly: predicted PNA / (predicted PDM × critical-N curve).

**Results.**
- RF is best: PDM R² 0.69–0.93, PNA 0.60–0.77. Indirect NNI R² **0.46–0.54** at jointing and booting.
- County-scale NNI maps produced.
- UAV and Sentinel-2 spectra correlate well after aggregation (see also Revill 2020, entry 37).

**Contribution.**
- An operational demonstration of the **UAV-bridged satellite calibration** (two-stage approach) at administrative (county) scale, with a held-out experiment. It is exactly the level-3 → level-4 step of your chain, in an Indian-style small-holder setting with fragmented fields (Jiangsu).

**Limitations / critique.**
- **Error propagation.** Three models in series (ground → UAV → Sentinel-2 → ratio for NNI) compound errors. NNI R² of about 0.5 is modest; uncertainty is not propagated to the map.
- **Weather predictors** come from one local station and are near-constant across space at a given date, so they mainly encode date or season (the same issue as entries 15 and 26).
- The county map is not validated beyond the experimental farms (no random field sampling across the county).
- **Fragmented fields.** 10 m pixels straddle field boundaries in small-holder landscapes, and the paper gives no field-boundary masking or mixed-pixel analysis. This matters even more for Indian mustard fields (often < 0.5 ha).

**Use for your work.**
- The design of holding out a whole experiment, farm or year for independent validation is the minimum for your satellite step.
- For mustard: fly the UAV over several IARI/ICAR plots and a few farmer fields, aggregate to the LISS-IV (5.8 m) and Sentinel-2 (10 m) grids, and keep one site or year completely out.
- Mask field edges; consider object (field)-level rather than pixel-level satellite predictions.

---

## 45. Ma et al. (2026). Early detection of rice blast using a dual-Transformer network (DT-EDNet) with UAV hyperspectral imaging and multi-feature fusion. *IAENG Int. J. Applied Mathematics* 56(11): 5380–5398. (`92d396a1`)

**Why it matters for you.** This is the paper your Objective 1–2 pipeline copies most closely: SHAP-CARS optimal wavelengths, NDSI/RSI maps, the TTFI texture index, GLCM on 3 PCs, and DT-EDNet compared with EfficientNet-B0, ResNet18 and ConvNeXt V2 (S27–S29, S35).

**Question.** Can fused spectral bands, vegetation indices and a 3-band texture index (TTFI), fed to a dual-Transformer network, grade rice blast severity early from UAV hyperspectral images?

**Data.**
- 2023: inoculation trial at Haicheng (Yanfeng 47 and a Mongolian variety). Spores sprayed at 4 pm on 24 June, then plants bagged overnight. Healthy fields protected with fungicide.
- 2024: naturally infected nursery at Dandong (Shennong 9903), used as an external test.
- Sensor: Gaisky-mini2-VN (400–1000 nm, 176 bands) on an M600 PRO at 100 m, GSD 1.26 cm, flown 11:00–13:30 h. 7 flight dates in 2023 and 4 in 2024.
- Labels: 5 canopy DI levels (0; 0–5; 5–10; 10–20; 20–30). Disease patches were GPS-flagged by colour, then **3 × 3-pixel ROIs were drawn by hand** in ENVI.
- Samples: 2,690 ROIs. Classes are balanced, with about 240 per class for training, 40 for validation and 135 for testing (2023), plus about 620 for testing (2024).

**Method.**
- Feature selection on 2023 data: RFE-SHAP, SAND (a learnable sigmoid input mask with a threshold of 0.524), and SHAP-CARS (SHAP pre-screen, then CARS).
- Indices: 17 published vegetation indices plus exhaustive NDSI/RSI over 400–1000 nm.
- Texture: GLCM (3 × 3 window, distance 1, 4 directions, 64 levels) on 176 bands gives 1,408 features. PCA to 3 PCs gives 24 texture features, from which TTFI1–3 are built.
- DT-EDNet: the feature vector is reshaped into a pseudo-2D image, followed by a 3 × 3 conv, SE block, kernel-transformer block (CBAM) and token-transformer blocks, then a class token.
- Training: AdamW, label smoothing. Compared against EfficientNet, ResNet18 and ConvNeXt V2, with ablations removing SE and the dual-transformer group.

**Results.**
- 2023 test: OWs + VIs + TTFI3 with DT-EDNet gave OA 95.25% and κ 93.75%. The comparison networks reached 92.9–94.3%, so DT-EDNet's margin is +0.96 to +2.39 OA points.
- Single feature groups: TTFI3 alone reached OA 90.7%, SHAP-CARS 88.6%, and VIs only 78.5%.
- Ablation: removing SE or DTG cost about 1–2 points.
- 2024 external test, full fusion: per-class F1 of about 93 / 87 / 96 / 100 for levels 1–4. Level 2 (DI 5–10) is the weakest, and VIs alone reached only 59% F1 on level 2.

**Critique.**
1. **"Early" means early visible, not pre-symptomatic.** Symptoms appeared 5 days after inoculation, and there is no latent-period class. This paper supports your Objective 2 (severity), **not** Objective 3 (pre-symptomatic).
2. **The sampling unit is a hand-drawn 3 × 3-pixel ROI** (about 4 × 4 cm) placed on flagged lesion areas. This is selective sampling, and the classes were balanced by construction. Many ROIs come from the same plot and date, and the 2023 train/val/test split appears to be by ROI, not by plot, so the 95% is likely optimistic. The 2024 Dandong set is the only honest test, and it reports per-class F1 without CIs.
3. **The network margins are about 1 OA point on a few hundred samples,** with no repeated runs or CIs. Your pasted ASD result (pseudo-image networks 0.82–0.84 vs SVM 0.845) fits this.
4. **A pseudo-image of a feature vector has no real spatial neighbourhood:** convolution over an arbitrary feature order is a design convenience. Your "group order" rule is the sensible fix; state it as such.
5. **The units are odd:** "9 mg/100 ml" spore suspension. Do not copy this style; use spores mL⁻¹.
6. **The DI levels top out at 30%,** a narrower severity range than your 0–9 scale.

**Use in your thesis.** Cite it for the pipeline design (SHAP-CARS, TTFI, the pseudo-image network) and as the source of your Task A/B-only use of image networks. Do not cite it as evidence of pre-symptomatic detection. Your grouped plot split and a farmers'-field test are stricter than its validation; say so in the discussion.

---

## 46. Mandal et al. (2022). Assessing rice blast disease severity through hyperspectral remote sensing. *J. Agrometeorology* 24(3): 241–248. (`6629da9b`)

**Your division's own work** (Agricultural Physics, IARI; Sahoo group). It is a likely reference point for your committee.

**Data and method.**
- Almora (VPKAS), upland and lowland rice, 10 genotypes per condition, 3 replications.
- Each genotype was given **one** IRRI 0–9 blast score at peak infection.
- Canopy ASD spectra (350–2500 nm), correlation with score, first and second derivatives, red-edge value (REV) and amplitude.

**Results.**
- Severe plants have higher visible and lower NIR reflectance. The sensitive ranges are 550–760 nm and 1140/1300 nm (|r| > 0.6).
- Red-edge amplitude fell from 0.0093 (score 0) to 0.0023 (score 9) under upland conditions. REV regressions gave R² of 0.81 and 0.91.

**Critique.**
- **The disease score is the genotype:** each of the 10 scores belongs to exactly one genotype. Any canopy difference between genotypes (height, LAI, leaf angle, phenology) is therefore inseparable from disease.
- n = 10 points per regression, with no validation.

**Lesson for you.** This is exactly why your design crosses 3 varieties with inoculated and healthy plots and reports results by variety (S26, S38). Mention it as the gap your design closes.

---

## 47. Mandal et al. (2023). Spectral characterization and severity assessment of rice blast disease using univariate and multivariate models. *Frontiers in Plant Science* 14: 1067189. (`704ee8e0`)

**Data.** The same Almora 2019 trial as entry 46: 2 conditions × 10 genotypes × 3 replications, inoculated with *M. oryzae* isolate 1637 at 10⁶ spores mL⁻¹. Canopy ASD spectra at 0.5 m, 25° FOV, 11:00–13:00 h. Scores 0–9.

**Method.**
- JM distance between score classes.
- Published VIs, plus new indices from exhaustive band-pair search over 350–2500 nm: RBI = R1148/R1301 and NDBI(1148, 1301).
- PLSR, RF, MARS, SVM and DNN for regression and classification.

**Results.**
- RBI and NDBI gave R² 0.85–0.86 (calibration = validation), with RPD about 2.5–2.6.
- **10-class classification overfits heavily:** calibration accuracy was RF 0.995 and MARS 0.991, but validation accuracy was 0.44–0.61 (κ 0.38–0.56).

**Critique.**
- As in entry 46, the score is confounded with genotype.
- The best bands (1148/1301 nm) are NIR/SWIR features of canopy structure and water. That fits a genotype or canopy effect better than a lesion-specific signal.
- The calibration–validation gap shows how optimistic in-sample results are.

**Use.** Your S27 and S37 cite this paper.
- Cite it for the band-pair (NDSI/RSI) search and the JM distance (your Task A index ranking).
- Treat its new indices as a warning: run your WRI search on training plots only (as planned), then check that the chosen bands hold **within each variety**.
- Add one line to S28: "WRI bands checked for stability across varieties."

---

## 48. Tian et al. (2021). Spectroscopic detection of rice leaf blast infection from asymptomatic to mild stages with integrated machine learning and feature selection. *Remote Sensing of Environment* 257: 112350. (`4e21a416`)

**Why it matters.** Together with Lv 2023, this is the main template for your Objective 3 and for the SFFS step of S34 and S39.

**Data.**
- Greenhouse pots, 2018 and 2019, Nanjing, 3 varieties. 36 pots (2018) and 24 pots (2019), 3 plants per pot.
- Inoculated at tillering with a mixture of blast isolates, at 26–32 °C, RH > 90% and a 14 h photoperiod.
- Leaf ASD spectra (350–2500 nm) on several DAIs, plus chlorophyll, carotenoids, anthocyanin and water content.
- **Labels:** leaves that *later* showed stable lesions were called "infected", even on asymptomatic dates. This is the same retrospective labelling as your "later-infected" subplots.

**Method.**
- Disease-specific spectral features (DSSFs) chosen by t-test or Wilcoxon consistency across both years: 2 bands, 14 SIs and 5 continuous-wavelet coefficients.
- ML-SFFS (LDA, k-NN, SVM) to find the optimal feature combination per DAI.
- 4-fold CV with 100 repetitions.

**Results.**
- Biochemistry: chlorophyll and carotenoids fell; anthocyanin rose. Chlorophyll was the most sensitive.
- 2–4 features were enough. OA was **about 65–66% at the asymptomatic stage**, over 80% at the early stage (1–2 watery lesions), and up to 95% at the mild stage.
- SVM-SFFS beat SVM with all DSSFs by up to 10 points in 2018, with only a marginal gain in 2019.
- Four NIR wavelet features were reported as new.

**Critique.**
- The CV is by leaf, and leaves of the same pot and plant can fall on both sides of a fold. The DSSFs were chosen on all data before the CV, so the OAs are somewhat optimistic.
- It is a greenhouse leaf study, not canopy level.

**Lessons for you.**
- (a) Expect **modest** pre-symptomatic accuracy, around 60–70%, even at leaf level. Frame Objective 3 as "earliest detectable day with CIs", not as a high-accuracy classifier. Your S39 already does this.
- (b) Your design improves on Tian: selection inside the training plots, plot-grouped folds, and the DAI −1 baseline.
- (c) The physiology parameters (chlorophyll, carotenoids, anthocyanin, RWC) match your S13 list, so cite Tian for that choice.

---

## 49. Lv et al. (2023). Combining multiple spectral enhancement features for asymptomatic detection and symptomatic severity classification of southern corn leaf blight. *Precision Agriculture* 24: 1593–1618. (`cd8df9f0`)

**Data.**
- Two greenhouse inoculation experiments on maize at the 4-leaf stage. *C. heterostrophus* at 2.5 × 10⁵ spores mL⁻¹, then a sealed shed for 24 h at ≥ 95% RH and 25–30 °C.
- Leaf-clip spectra (PSR+2500) on 2 marked leaves per plant, **from 1 day before inoculation** to DAI 6.
- 18 infected and 18 healthy leaves (experiment 1), 19 and 19 (experiment 2).
- **Labels:** inoculated leaves that finally showed stable lesions were called "infected"; control leaves had to stay clean on every date.
- Stages: asymptomatic (DAI 1; lesions appear at DAI 2), then light (< 5%), mid (5–20%) and severe (> 20%).

**Method.**
- **Spectral normalisation to a baseline.** Each date's spectra are multiplied by the ratio of the pre-inoculation healthy mean to that date's healthy mean. This is your S40 "Version 1 – healthy baseline".
- Features: spectral bands, SIs, continuous wavelet features and first-order derivatives (FSDs), selected with RELIEF-F then SFFS.
- SVM, 4-fold CV × 100.

**Results.**
- Asymptomatic detection OA about 87%; severity classification OA about 81%.
- Adding FSDs to bands, SIs and wavelets improved severity classification by about 7 points (OA and macro-F1), and detection by about 1–2 points.

**Critique.**
- Very small n (18–19 leaf pairs). CV is by leaf, and features were chosen on all data.
- The baseline ratio uses the healthy mean, which includes the healthy leaves being classified.
- The asymptomatic stage lasts about 1 day in this pathosystem; white rust's latent period is 9–12 days at 18–20 °C, longer in a cold January. Expect a slower, weaker signal.

**Use.** It is the direct source for your S40 Version 1 and the derivative features.
- Fix the small leak: compute the healthy reference from the healthy *training* plots only, leaving out the plot being corrected.
- Its own "future studies" section says canopy structure and background must be handled at canopy scale, which supports your crop mask, LAI and stage strata.

---

## 50. Mustafa et al. (2023). Fusarium head blight monitoring in wheat ears using machine learning and multimodal data from asymptomatic to symptomatic periods. *Frontiers in Plant Science* 13: 1102341. (`c6940a3f`)

**Data.**
- Greenhouse wheat spikes, 2 seasons (2019–20 and 2020–21). 25 and 85 spikes were measured for sensors; 40 spikes per year for biochemistry.
- Sensors: hyperspectral reflectance, chlorophyll-fluorescence imaging (CFI) and high-throughput phenotyping (HTP) traits. Physiology (Pn, chlorophyll) measured too.

**Method.** Boruta feature selection, then ML-SFFS (k-NN, SVM, RF and others) for the optimal combination. Univariate and multivariate DI regression.

**Results.**
- Reciprocal reflectance 1/R700 gave R² 0.81 for DI; multivariate k-NN gave R² 0.92 (RMSE 10.2).
- Asymptomatic detection averaged 87% with 2–3 feature types, rising to 95% at 20% severity.
- CFI quantum yield differed from 3 DAI. The conclusion is that chlorophyll-related traits fused across sensors work best.

**Critique.** It works on detached or close-range spikes, not canopies, with small sample sizes and CV only. "Multi-level fusion" here means combining feature types from different close-range sensors, not UAV cameras.

**Use.**
- Cite it for Boruta and ML-SFFS, and for the idea that feature types from different sensors are complementary (your S25, S30, S32–34).
- Do not cite it for canopy-level fusion gains.

---

## 51. Feng et al. (2022). Monitoring wheat powdery mildew based on hyperspectral, thermal infrared and RGB image data fusion. *Sensors* 22: 31. (`a6c83e3b`)

**Data.**
- Zhengzhou 2020–21. Experiment 1: two susceptible varieties, inoculated at jointing, with high N and water. Experiment 2: 8 varieties under natural infection on a low-lying site.
- **Ground-based sensors:** ASD canopy spectra, a hand-held FLIR T650sc thermal camera, and RGB.
- 77 + 37 = 114 survey points of 0.2 m², 20 plants each, NY/T 2738.2 grading.

**Method.**
- 10 VIs, thermal parameters (TP: canopy temperature statistics after K-means segmentation) and GLCM texture features (TF).
- PLSR, RFR and SVR on single sources and fused sets.

**Results.**
- Single sources rank VI > TP > TF.
- RFR was always best. The fused VI & TP & TF set with RFR gave R² 0.872 (calibration) and 0.862 (validation).

**Critique.**
- Ground sensors, not UAV. Two experiments with different varieties and infection modes were pooled.
- The calibration/validation split is not clearly by site or plot, and n is small.

**Use.** Cite it for the HS + thermal + RGB fusion idea and the thermal parameters (your S21, S30, S38). It is not evidence of UAV fusion gains.

---

## 52. Liu Y. et al. (2024). Exploring multi-features in UAV-based optical and thermal infrared images to estimate disease severity of wheat powdery mildew. *Computers and Electronics in Agriculture* 225: 109285. (`5b5c4d80`)

**Data.**
- Xinxiang 2022, cv. Aikang 58. **10 healthy and 50 inoculated plots** (7 × 12 m); severity levels 1–9 set by the number of spore-source pots shaken over each plot.
- **Healthy plots protected by seed coating plus fungicide at jointing and heading.**
- Altum MS + thermal camera on an M300, 5 dates (18 April to 23 May); 250 plot-dates.

**Method.**
- Spectra extracted as the plot mean (CS) or as **percentiles** of the brightest 20–50% of pixels (LS).
- VIs, three-band texture combination indices (TTCI, a forerunner of TTFI) and canopy temperature (CT).
- Pearson correlation plus RFE (10-fold CV × 500), then MLR.
- **Kennard–Stone 3:1 split of the 250 samples** (188 calibration, 62 validation).

**Results.**
- **UAV could not detect powdery mildew at the early stage,** only at mid to late stages. TTCI separated infection 9–30 days after inoculation, earlier than spectra or CT. CT differed only at the last date.
- LS + TTCI2 + CT was best: R² up 36% versus CS alone and up 3% versus LS + TTCI2.
- The authors suggest converting CT to CTD or normalised CT.

**Critique.**
- A Kennard–Stone split of plot-dates puts the same plot in both sets: optimistic.
- Fungicide only on the healthy plots confounds "healthy" with "sprayed", the same issue as your Ridomil schedule.

**Use.**
- Cite it for TTCI/TTFI, percentile-based spectra and the honest negative result on early detection by UAV.
- The percentile idea is a cheap alternative to the NDVI > 0.6 mask, and less sensitive to how many flower pixels a subplot has (see `review_of_final_ppt.md` A3).

---

## 53. Deng et al. (2024). RustQNet: multimodal deep learning for quantitative inversion of wheat stripe rust disease index. *Computers and Electronics in Agriculture* 225: 109245. (`bd87f64a`)

**Data.**
- Time-series UAV RGB and MS images across a whole stripe-rust epidemic.
- About 1,920 small plots (0.5 × 3.75 m) plus 560 plots (1.2 × 8 m).
- The **plot DI is assigned to every pixel** of the plot, giving "180 million annotated pixels".

**Method.**
- RustQNet: RGB, MS and VI branches with a mutual-information-minimisation (MIM) module that pushes the modalities towards complementary information. Pixel-wise regression of DI.
- Images were cut into tiles, then **tiles were divided into training, validation and test sets.**

**Results.**
- RGB + MS + VI gave R² 0.802 and RMSE 11.5, up 17.7–35.6% over single modalities. RGB + VI was the best pair (R² 0.786).
- **Models with the VI branch were best for early, low DI (≤ 10)**, where RMSE was 5.5. MIM added a little.

**Critique.**
- Splitting by tile puts tiles of the same plot and date on both sides: optimistic.
- Pixel labels are really plot labels.
- One region; the authors themselves list limited generalisation.

**Use.**
- Cite it for multimodal deep fusion and its main lesson: **hand-crafted VIs matter most at low severity.** That is your rationale for feeding DSFs, not raw images, into the networks (S32–S35), and for the low-severity check in S37.
- Your ORW should say "adapt", not "develop", RustQNet; the final deck no longer uses it as a model.

---

## 54. Abdulridha et al. (2023). Evaluation of stem rust disease in wheat fields by drone hyperspectral imaging. *Sensors* 23: 4154. (`5fa4d3fb`)

**Data.**
- Rosemount, Minnesota, 2020. 6 blocks × 150 genotypes (1 × 1 m plots; 960 plots used).
- **3 blocks inoculated** through spreader rows; **3 blocks protected by fungicide** (Tilt at stem elongation, Folicur at heading).
- UAV hyperspectral imaging; 4 classes: 0, 1–15, 16–34, and above 34% severity.

**Method.** QDA, RF, decision tree and SVM for wavelength and SVI selection, with k-fold CV.

**Results.**
- RF was best: 4-class OA 85%; SVIs alone 76% (GNDVI, PRI, RVSI and chlorophyll-green selected). Binary mild vs healthy: 88%.
- Best bands: 817, 612, 760, 725, 497 and 707 nm.

**Critique.**
- **Healthy = fungicide-treated blocks, and inoculated = separate blocks.** Class 0 is aliased with both the spray and block location. This is exactly your healthy-block issue (review §2.1–2.2), in a published paper.
- Strength: every genotype appears in both conditions, so genotype is balanced across classes. That matches your 3 varieties in both inoculated and healthy plots.
- Random k-fold CV.

**Use.** A good citation to show you know the problem. Write in your methods: "unlike Abdulridha et al. (2023), where healthy plots were also the fungicide-treated block, …" and then describe your no-spray window and DAI −1 baseline.

---

## 55. Zhang J. et al. (2014a). Integrating remotely sensed and meteorological observations to forecast wheat powdery mildew at a regional scale. *IEEE JSTARS* 7(11): 4328–4339. (`a2988b37`)

**Data.**
- Regional scale (Guanzhong, China), 2010–2012.
- HJ-1 CCD (30 m) and HJ-IRS (TIR, 150 m) imagery, plus station meteorology interpolated over the region. Field surveys of powdery mildew presence.

**Method.**
- Sensitivity analysis to select features. Four weather factors were kept (precipitation, temperature, radiation, humidity, from tillering to jointing), plus red reflectance and land-surface temperature (LST).
- Logistic regression for occurrence probability, calibrated on 60% of the 2010 samples and validated on the remaining 2010 samples and on 2011–2012.

**Results.**
- **Weather alone gave OA 69%; weather plus remote sensing gave 78%.** Commission error was 9–14% in the independent years.

**Use.**
- This is the paper behind the weather point in your committee notes. **Weather helped here because it varies across space and years** (many stations, a large region, 3 seasons).
- On your single field with one station, weather is identical for all plots on a date, so it cannot be a plot-level predictor. It becomes useful for multi-season or multi-site work, including explaining the Bharatpur transfer.

---

## 56. Maimaitijiang et al. (2020). Soybean yield prediction from UAV using multimodal data fusion and deep learning. *Remote Sensing of Environment* 237: 111599. (`be26100e`)

**Topic.** Yield, not disease. It is the source of your **DNN-F1 (input-level) and DNN-F2 (intermediate-level)** naming.

**Data.**
- One field in Columbia, Missouri; 3 genotypes (Dwight, Pana, AG3432); irrigated and rainfed treatments.
- Low-cost UAV RGB + MS + thermal; small yield plots.

**Method.**
- Canopy spectral, structural (height from RGB SfM), thermal and texture features.
- PLSR, SVR, RFR, DNN-F1 and DNN-F2.
- **70/30 random split** of plots. Spatial autocorrelation of residuals checked with **Global Moran's I**.

**Results.**
- Fusion beat single sensors in every model. DNN-F2 was best (R² 0.720, RMSE 15.9%).
- The DNNs were less prone to saturation and more consistent across genotypes, with less spatial dependence in their residuals.
- Adding everything gave little over multi-sensor texture alone, because of redundancy.

**Use.**
- Cite it for DNN-F1/F2 (S32, S35) and the levels of fusion.
- Borrow the **Moran's I check on test-plot residuals**: cheap, and it would show whether errors cluster spatially, for example in the healthy block.
- Its redundancy finding supports your VIF step.

---

## 57. Nguyen et al. (2023). Early detection of wheat yellow rust disease and its impact on terminal yield with multispectral UAV imagery. *Remote Sensing* 15: 3301. (`a0d24510`)

**Data.**
- Chacabuco, Argentina, 2021. Breeding plots under **natural** infection; multispectral UAV flown through the season.
- **Severity was assessed once** per plot (healthy, mild or severe) and used as the label for images from all dates. Genotype information was proprietary.

**Method.** Hand-crafted VIs plus GLCM texture; SVM, RF and MLP with grid search; a custom 3D-CNN; z-score standardisation; class-imbalance handling.

**Results.**
- Red edge (690–740 nm) and NIR separate healthy from severe. Raw bands could **not** separate healthy from mild.
- CRI2 and SAVI2 were the most useful VIs; GLCM contrast was best at d = 5 and 135°.
- Accuracy was **60% at 40 DAS** (tillering), 71–77% at booting and flowering, and 79% for the spectral-spatial-temporal fused model.

**Critique.**
- "Early" means early in crop growth, predicting a single later label, not an early infection stage.
- Small and imbalanced classes, unknown genotype effects, no longitudinal ground truth (the authors' own limitations).

**Use.** Cite it for the z-score step (your S23) and as a realistic benchmark: about 60–80% accuracy, with mild disease hardest to separate. This supports your low-severity check (S37).

---

## 58. Terentev et al. (2023). Hyperspectral remote sensing for early detection of wheat leaf rust caused by *Puccinia triticina*. *Agriculture* 13: 1186. (`ec1d8286`)

**Data.**
- Laboratory study: cv. Sudarynya seedlings in 152 pots (half control, half inoculated at 10⁴ urediniospores mL⁻¹). 10–12 h in a dark humid chamber at 100% RH, then a phytotron at 20–23 °C.
- **First leaves cut daily** and imaged with a hyperspectral camera from 4 DAI; pigments and metabolites measured (chromatography, spectrophotometry).

**Method.** Band importance ranking and SVM classification of control vs inoculated.

**Results.**
- Key bands: 502, 466, 598, 718, 534, 766, 694, 650, 866, 602 and 858 nm.
- **97–100% accuracy from 4 DAI**, before pustules appear (leaf rust latent period is about 7 days).

**Critique.**
- Detached leaves under lab light, one cultivar. Accuracy is very likely pixel- or leaf-level with leaves from the same pots on both sides.
- Not transferable to canopies as reported; the authors themselves call for field checks.

**Use.**
- Cite it only as proof of principle that rust infection changes leaf spectra before symptoms, and as support for doing pre-symptomatic checks in the net house (S43).
- Also cite it for 100% RH during inoculation, which your net-house protocol (RH 80–90%) should match.

---

## 59. Zhang X., Vinatzer & Li (2024). Hyperspectral imaging analysis for early detection of tomato bacterial leaf spot disease. *Scientific Reports* 14. (`05816038`)

**Data.**
- Two growth-chamber experiments. Tomato plants dip-inoculated with *X. perforans*.
- **Controls were mock-inoculated:** dipped in 10 mM MgSO₄ with 0.02% Silwet, the same handling without the pathogen.
- Nine dates: before inoculation, 2 h after, then daily to 7 DAI. Detached leaves imaged on a benchtop VNIR + SWIR system (Resonon PIKA-L and PIKA-IR).
- **Infection confirmed by in-planta bacterial population counts** on the same leaves.

**Method.** Leaf-level full spectra, leaf-level VIs and pixel-level spectra; ML classifiers at 4 disease stages; 10-fold or stratified 3-fold CV.

**Results.**
- Pre-symptomatic detection was possible. Using VIs as features improved accuracy by 26–37% over raw spectra.
- Pre-symptomatic separation relied on water (1400 nm) and defence-related responses (about 750 nm); pigment and structure bands (800–900 nm) mattered only once symptoms appeared.

**Critique.**
- Treatment units were clustered (units 1–2 and 5–6 vs 3–4 and 7–8; then 1–5 vs 6–10).
- The authors admit the CV performance was not high for unseen data. Detached leaves.

**Two design ideas for you.**
- **(1) Mock inoculation.** Spray the healthy plots and pots on 30 Dec evening with water plus the same surfactant, and cover them the same way. Then wetness and handling are equal, and the DAI −1 to 8 contrast measures infection, not the act of inoculating.
- **(2) Confirm infection with a pathogen measure,** not only symptoms. This strengthens your confirmation leaves (S13): microscopy or staining on inoculated leaves at 2, 5 and 8 DAI.

---

## 60. Yu H. et al. (2025). A dual-branch multimodal model for early detection of rice sheath blight: fusing spectral and physiological signatures. *Computers and Electronics in Agriculture* 231: 110031. (`9b11754a`)

**Data.**
- Climate chambers, 2022. 80 pots in 3 groups: control (CK, 20 pots), **simulated infection (SDG, 20 pots, mock inoculation)**, and real infection (IDG, 40 pots).
- **Each group was in its own chamber.**
- ASD HH2 leaf spectra, LI-6800 gas exchange and OS1P fluorescence through infection.

**Method.**
- Band selection by 12 interval and variable combinations; IVISSA-CARS was best.
- Physiology screened by Pearson correlation. The 1D spectra were turned into 2D Gramian angular field images.
- MMCG-MHA network: a GRU branch for 1D data and a CNN branch for 2D, fused by multi-head attention.
- Random 2/3 : 1/3 split and 10-fold CV.

**Results.**
- 94.2% accuracy with IVISSA-CARS bands plus 8 physiology parameters, 19 and 12 points above GRU and CNN alone.
- Key bands: 500–585 and 737–855 nm. Photosynthesis (A), Ci and ETR fell.

**Critique.**
- **Chamber = treatment** (one chamber per group), so chamber effects are aliased with infection.
- Random split of repeated measures. Physiology from gas exchange is used as a model input, which cannot scale to UAV.

**Use.**
- Another example of a mock-inoculation group: cite it with entry 59.
- Contrast it with your S31 rule that "physiology explains the features but is not a model input". That rule is right for a UAV method; say why.

---

## 61. Zhu H. et al. (2017). Hyperspectral imaging for presymptomatic detection of tobacco disease with successive projections algorithm and machine-learning classifiers. *Scientific Reports* 7: 4125. (`191c0999`)

**Data and method.**
- Detached tobacco leaves, healthy and TMV-infected at 2, 4 and 6 days post-infection. 180 hyperspectral images (380–1023 nm, pushbroom).
- Effective wavelengths by SPA. GLCM texture (contrast, correlation, entropy, homogeneity) at those wavelengths.
- PLS-DA, BPNN, ELM and LS-SVM, with LOO-CV for tuning.

**Results.** Spectra plus texture beat either alone. Accuracy was over 80% for calibration and prediction, and up to 95% with BPNN, ELM and LS-SVM. TMV was detected at 48 h, against 5 days for visible and 11 days for typical symptoms.

**Critique.** Lab, detached leaves, a virus (not a fungus). Split details are thin.

**Use.** A classic citation for SPA and for **spectral + texture fusion at leaf scale**, supporting your TF/TTFI step (S29). It is not evidence for canopy-scale pre-symptomatic detection.

---

## 62. Fei S. et al. (2023). UAV-based multi-sensor data fusion and machine learning for yield prediction in wheat. *Precision Agriculture* 24: 187–212. (`5af7ba5d`)

**Topic.** Yield, not disease.

**Data.** Xinxiang 2019–20. 30 cultivars × 3 irrigation levels × replicates = 180 plots. Low-cost UAV RGB + MS + TIR.

**Method.** Cubist, SVM, DNN, ridge and RF on single and fused sensor features, then an **ensemble (stacking) with outer and inner cross-validation.**

**Results.** Fused sensors beat single ones in every model (R² 0.53–0.67). The ensemble raised R² to 0.692 (RMSE 0.92 t ha⁻¹, RPD 1.77).

**Use.** Cite it for decision-level fusion by stacking (your S36). Its outer/inner CV is the same logic as your out-of-fold predictions within GroupKFold(3). Gains from stacking were small (about 0.02 R²), which is a realistic expectation.

---

## 63. Blasch et al. (2023). The potential of UAV and very high-resolution satellite imagery for yellow and stem rust detection and phenotyping in Ethiopia. *Scientific Reports* 13: 16768. (`aa6dea05`)

**Data.**
- Kulumsa, Ethiopia, 2020 main season, natural rust infection.
- **Randomised trial of 6 varieties with and without fungicide,** so fungicide is a randomised treatment, not a separate block.
- Multispectral UAV (5 cm), SkySat and pan-sharpened Pléiades (50 cm). 18 spectral features related to AUDPC and yield loss.

**Results.**
- At booting, visible bands (green, red) were most useful; at heading, VIS–NIR indices (NDVI, RVI).
- The red band and UAV RVI/NDVI were best. SkySat gave only one significant feature.
- The authors note that the number of plots barely meets the minimum for their tests.

**Use.**
- ~~Fungicide randomised plot by plot~~ **Wrong, see the full-text correction below:** the fungicide treatment was a separate side-by-side block, the same layout as your design.
- The **stage dependence of the best features** supports your stage strata (S26, S38).
- It also covers the UAV → satellite step for your satellite add-on.

---

## 64. Poblete et al. (2023). Detection of symptoms induced by vascular plant pathogens in tree crops using high-resolution satellite data, assessed with airborne hyperspectral imagery. *Remote Sensing of Environment* 295: 113698. (`22d2ffef`)

**Data.** *Xylella* and *Verticillium* in olive and almond orchards in Spain, Italy and Australia, 2011–2021. WorldView-2/3 multispectral images compared with airborne hyperspectral and thermal imagery (model-inverted plant traits, SIF, CWSI).

**Results.**
- WorldView detected disease incidence with OA 0.63–0.83 (κ 0.29–0.68), but **early stages were poorer**: the satellites lack the bands for blue NPQI, SIF, PRI and anthocyanin indices.
- Adding thermal CWSI improved accuracy by 10–15% (κ +0.2) on both platforms.

**Use.**
- Strong support for your satellite caution: **early detection needs hyperspectral bands that broad-band satellites (LISS-IV, partly Sentinel-2) lack.**
- Only intermediate and advanced white rust should be expected to transfer.
- Also supports keeping thermal (CWSI-like CTD) in the fusion.

---

## 65. Yuan L. et al. (2025). Integrating UAV and high-resolution satellite remote sensing for multi-scale rice disease monitoring. *Computers and Electronics in Agriculture* 234: 110287. (`edcc6fe2`)

**Data.** Rice bacterial blight. UAV multispectral at 4 cm (55 m altitude) and PlanetScope (3 m, daily revisit).

**Method.**
- Satellite bands corrected band by band to match the UAV (e.g. Planet Green I and II adjusted to UAV green); the satellite images were also upsampled.
- Only features consistent across scales were kept (5 bands, 16 VIs), then mRMR selection. RF, SVM and k-NN with 5-fold CV (4:1).

**Results.**
- UAV: RF with CIre + CIg + RedEdge gave 97.8%. Satellite: k-NN gave 93.3%.
- **The UAV model applied to corrected satellite data gave 87.8%.**

**Critique.** Random 5-fold CV at sample level; healthy, mild and severe classes only.

**Use.**
- A template for your satellite add-on: two-stage cross-scale calibration and "consistent feature" screening.
- Also cite it for mRMR (your texture step, S29).

---

## 66. Zhao H. et al. (2023). Evaluation of spatial resolution on crop disease detection based on multiscale images and category variance ratio. *Computers and Electronics in Agriculture* 207: 107743. (`261e7e69`)

**Data.** Cotton root rot near Edroy, Texas. Images from a UAV (RGB + NIR, 2.9 cm), a manned aircraft (0.2 m, same cameras) and Sentinel-2.

**Method.** A category variance ratio (CVR) separability index for healthy vs infested areas, applied to VIs. The UAV images were upscaled to many resolutions.

**Results.**
- The manned-aircraft image separated classes best. Upscaled UAV images were worse than native aircraft images at the same pixel size.
- **4 m was the optimal resolution** for root-rot patches, and the 4 m images classified better than the originals.

**Use.**
- Supports your aggregation test (5.8, 10, 20 m): the best resolution depends on how big the disease patches are.
- White rust is diffuse and plot-scale, not large patches, so you may find the opposite. Report it either way.
- Simulated (upscaled) data are not identical to a real sensor, so add SRF simulation and, if possible, one real satellite scene.

---

## 67. Luo P. et al. (2026). Identification of tobacco leaf diseases using hyperspectral imaging and machine learning with SHAP interpretability analysis. *Frontiers in Plant Science* 16: 1711972. (`cee49c05`)

**Data.** 95 field-collected leaves (Yibin, Sichuan, July 2025): brown spot 35, wildfire 33, PVY 14, TMV 8, healthy only 5. Benchtop hyperspectral imaging.

**Method.**
- **Pixels grouped by leaf ID, and the data split at leaf level to prevent pixel leakage.**
- SG smoothing, SPA wavelengths, ANN versus a full-spectrum Transformer, and SHAP on the selected wavelengths.

**Results.** Very high accuracy (CV about 98–99%) with few wavelengths. A compact ANN was as good as the Transformer at much lower cost.

**Critique.**
- Only 5 healthy leaves. SHAP from a single model, not averaged over folds (the authors note this).
- Multi-disease classification, not early detection.

**Use.**
- Cite it as a recent example of **grouping by the true sampling unit to stop leakage**: the same principle as your plot-grouped split, and your ASD leaves split by plot. **Caveat (full-text read below):** only the ML test split was leaf-grouped; the CV and the Transformer split were pixel-level.
- Also supports your plan to repeat SHAP across folds and seeds ("stability", S27).

---

# Synthesis: what the 67 papers mean for your thesis

## S1. What the literature does establish

| Claim | Evidence | Strength |
|---|---|---|
| **When and why white rust develops:** morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C and long leaf wetness drive leaf infection; Tmax 20–29 °C with Tmin > 12 °C favours stagheads; late sowing gives more disease; latent period 9–12 days | Chattopadhyay 2011 (31), Bal & Kumar 2014 (32), Verma 2023 (26), Singh 2023/24 (24, 39), Mehta (29) | Strong, multi-season Indian data |
| **What infection does to mustard leaves:** chlorophyll and carotenoids fall, oxidative stress (SOD, H₂O₂) rises; phenols rise in some studies but *fell* in susceptible Varuna (Chatterjee 2022, entry 74), so the direction depends on host reaction; varieties and isolates differ | Mishra 2009 (38), Dev 2019 (28), Ram & Awasthi 2018 (27), Shrivastava 2023 (40) | Strong (lab and field) |
| **Visible-symptom disease changes canopy reflectance,** mainly in green, red edge, NIR and water bands, plus temperature | Mahlein 2013 (41), Huang 2014 (8), Guo 2021 (30), Abdulridha 2023 (54), Nguyen 2023 (57), Liu 2024 (52), Baranowski 2015 (33) | Strong for rusts and mildews; **none for white rust at canopy level** |
| **Fusing sensors helps a little to moderately** (about +0.02 to +0.15 R² or a few OA points), with diminishing returns from redundancy | Maimaitijiang 2020 (56), Fei 2023 (62), Feng 2022 (51), Liu 2024 (52), Deng 2024 (53), Poblete 2023 (64) | Consistent, but most tests are optimistic (see S3) |
| **Hand-crafted VIs matter most at low severity;** networks help most when there are many features | Deng 2024 (53), Zhang X. 2024 (59), Maimaitijiang 2020 (56) | Moderate |
| **Pre-symptomatic changes exist at leaf level** under controlled inoculation, in water, red edge and pigment bands, before lesions | Tian 2021 (48), Lv 2023 (49), Mustafa 2023 (50), Terentev 2023 (58), Zhu 2017 (61), Zhang X. 2024 (59), Lin 2024 (11) | Moderate: leaf or lab level, small n, leaf-level CV |
| **Broad-band satellites detect intermediate to advanced disease, not early disease** | Poblete 2023 (64), Blasch 2023 (63), Zheng 2018 (25), Yuan 2025 (65), Revill 2020 (37), Jiang 2023 (44) | Strong and consistent |

## S2. What it does *not* establish: the gaps your thesis fills

1. **No UAV or canopy-level remote sensing of white rust (*Albugo candida*) in Indian mustard.** The mustard sensing papers are a leaf-image dataset (HDMLS, 36) and leaf-level work. Your S6 claim of novelty is fair; state it precisely: "first multi-sensor UAV study of white rust".
2. **No canopy-level pre-symptomatic detection of an oomycete in a *Brassica* canopy.** Every pre-symptomatic study read here is at leaf or lab level, with a short latent period (1–5 days) and leaf-level CV. A white rust latent period of 9–12 days or more, in cold January, at canopy scale, is untested. Objective 3 is genuinely new, and its likely accuracy is modest.
3. **Flowering.** The canola flowering cluster (43) shows yellow petals dominate canopy reflectance. No disease paper read here controls for flowering. Your stage strata and a flower-fraction covariate would be a contribution.
4. **Honest validation.** Very few papers group by plot or test on another site or year. Ma 2026 (45, the Dandong test) and Zhang 2014a (55, independent years) are the exceptions. Your plot-grouped split, a single z-score from training plots, and a frozen farmers'-field test put you ahead of most of this literature: say so in the discussion.

## S3. Recurring validation flaws, and where v3 stands

| Flaw | Seen in | Your v3 / deck |
|---|---|---|
| Random split of samples, ROIs, tiles or pixels from the same plot | Ma 2026, Liu 2024 (KS split), Deng 2024 (tiles), Maimaitijiang 2020, Yuan 2025, Yu 2025 | **Avoided:** 7:3 by whole plot, GroupKFold(3) by plot (S22) |
| Feature selection on all data before CV | Tian 2021, Lv 2023, Mandal 2023 | **Avoided:** selection only on 33 training plots (S27–S30) |
| Disease score confounded with genotype | Mandal 2022, 2023 (one genotype per score) | **Avoided:** 3 varieties × inoculated and healthy, results by variety. Add a WRI band check within variety |
| "Healthy" = fungicide-treated and/or a separate block | Abdulridha 2023, Liu 2024, Ma 2026, Yu 2025 (chamber) | **Still open:** separate healthy block, and no spray schedule in the deck (`review_of_final_ppt.md` A1–A2) |
| No mock inoculation of controls | most papers | **Open:** Zhang X. 2024 and Yu 2025 used one. Add a water + surfactant spray on the healthy plots and pots on 30 Dec |
| In-sample or calibration accuracy reported as performance | Mandal 2023 (RF 0.995 vs 0.61) | **Avoided:** test plots used once, with bootstrap CIs |
| "Early" meaning early visible stage or early crop stage | Ma 2026, Nguyen 2023 | **Watch the wording:** reserve "pre-symptomatic" for 2, 5 and 8 DAI, confirmed by microscopy |
| Baseline normalisation using the samples being classified | Lv 2023 | **Fix:** healthy reference from training plots, leaving the plot itself out (S30, S40) |

## S4. Realistic expectations by objective

- **Objective 2, severity, post-symptomatic.**
  - Literature: OA about 75–90% for 4–5 classes and R² about 0.7–0.86, usually from optimistic splits.
  - With a plot-grouped test, expect the lower end. Fusion gains will likely be a few points, and SVM or RF on good DSFs will be hard to beat (Ma 2026's network margins of about 1 point; your ASD result).
  - **Hardest class:** mild (DI 0–10), as in Ma 2026 level 2, Nguyen 2023 and Deng 2024.
- **Objective 3, pre-symptomatic.**
  - Leaf-level studies reach 65–87%. At canopy level, with 4 healthy test plots, expect wide CIs.
  - A useful thesis result is the **earliest day with a baseline-adjusted effect (ANCOVA/BACI)** and a CI, not a single accuracy figure.
- **Satellite add-on.** Expect transfer for moderate to severe disease only (Poblete 2023, Blasch 2023). LISS-IV lacks blue and red edge; Sentinel-2 red edge at 20 m is better but coarse for 5 × 3 m plots.

## S5. Design changes the papers suggest (ranked)

1. **Mock-inoculate the healthy plots and pots** on 30 Dec with water + surfactant, covered the same way (Zhang X. 2024; Yu 2025).
2. **No fungicide from DAI −1 to 8; state the protection plan in the deck** (Abdulridha 2023, Liu 2024 and Blasch 2023 all have a separate fungicide block and show the confound; see the Blasch full-text correction).
3. **Confirm latent infection in inoculated leaves** at 2, 5 and 8 DAI (microscopy or staining), not only absence in healthy leaves (Zhang X. 2024 used pathogen counts).
4. **Flowers:** use percentile spectra (Liu 2024) or an explicit flower class with a flower-fraction covariate, instead of NDVI > 0.6 alone.
5. **Leave-one-plot-out healthy reference** for Δ healthy and the Version 1 baseline (fixing Lv 2023's leak).
6. **WRI and optimal wavelengths checked within each variety** (lesson of Mandal 2022, 2023).
7. **Moran's I on test-plot residuals** (Maimaitijiang 2020) to show whether errors cluster, e.g. in the healthy block.
8. **Net-house humidity:** your 80–90% RH for 72 h follows Pandey 2013 (entry 73), a protocol that worked for *A. candida*. Cite it. Misting at cover-up for true-leaf inoculation is an optional safety margin (Terentev 100%, Lv ≥ 95%), not a correction.

## S6. Citation cautions

- **Ma 2026:** cite for the pipeline (SHAP-CARS, TTFI, DT-EDNet), not for pre-symptomatic detection.
- **Mandal 2022, 2023:** cite for band-pair search and JM distance; note the genotype confound if asked.
- **Terentev 2023, Zhu 2017, Zhang X. 2024:** proof of principle only (lab, detached leaves).
- **Mustafa 2023, Feng 2022:** close-range or ground sensors, not UAV fusion.
- **Maimaitijiang 2020, Fei 2023:** yield, not disease. Cite for fusion levels and stacking only.
- **RustQNet (Deng 2024):** "adapt", not "develop". Tile-level split.
- **Zhang 2014a:** weather helps when it varies across space and seasons, not within one field.

## S7. Still to read or re-check

- `remotesensing-18-02800` (`2b072644`): truncated `.crdownload`, please re-upload.
- The visual methodology deck (`a9e64b48`) has not been read; it is a version of your own methodology, not a paper.
- The final check found about 45 uploads without an entry. They are now covered: entries 68–87, the short-notes table, and the file mapping for entries 1–24 (all after this synthesis). Entries 6 and 22 already give their files in their own headers.

---

# Additional entries (uploads found without an entry during the final check)

## 68. Vickers & Altman (2001). Analysing controlled trials with baseline and follow-up measurements. *BMJ* 323: 1123–1124. (`8e480e29`)

**Content.**
- With a baseline (pre) and follow-up (post) measurement, there are three options: compare post scores; compare change scores (post − pre); or **ANCOVA**, follow-up = constant + a × baseline + b × group.
- ANCOVA has the most power and correctly adjusts for chance baseline imbalance. Change scores do *not* control for imbalance, because baseline is negatively correlated with change (regression to the mean).
- **The analysis must be fixed in advance.** Choosing whichever method gives the more significant result is incorrect.

**Use for you.**
- Your S31 ANCOVA, x(date) = β0 + β1·group + β2·x(DAI −1) + …, is exactly the recommended model. Cite this paper there (you already do).
- **S40, Objective 3 prediction:** keeping "the better of Version 1 and Version 2 on the training folds" is fine for a *predictive* model, because it is chosen inside training data. For the *inferential* S31 analysis, state ANCOVA as the pre-specified test.
- Consider a third predictive version that follows the ANCOVA logic: give the model both x(date) and x(DAI −1) as inputs, rather than only their difference.

---

## 69. Aasen, Honkavaara, Lucieer & Zarco-Tejada (2018). Quantitative remote sensing at ultra-high resolution with UAV spectroscopy: a review of sensor technology, measurement procedures and data correction workflows. *Remote Sensing* 10: 1091. (`fac9b00a`)

**Content.** A good-practice review of UAV spectral sensing:
- sensor types (point, pushbroom, snapshot and 2D imagers);
- geometric processing;
- radiometric calibration: the empirical line method (ELM) with one or more panels, radiometric block adjustment, irradiance tracking (on-board or stationary), and radiative transfer modelling;
- BRDF effects, illumination changes under cloud, and the importance of metadata.

**Use for you.** It is the citation for S20 step 1 ("calibration panels → reflectance"). Practices to adopt and write into the flight protocol:
- Use **at least two panels** (dark and bright) for the ELM, not a single white reference, and place them in every flight.
- Log **irradiance** (downwelling light sensor) and fly within a fixed window around solar noon, so that BRDF differences between dates are small.
- Keep a flight log of sky, wind, dew and air temperature/RH. This links to your weather point 5 and to explaining bad dates.

---

## 70. Mahlein et al. (2019). Comparison and combination of thermal, fluorescence and hyperspectral imaging for monitoring Fusarium head blight of wheat on spikelet scale. *Sensors* 19: 2281. (`c2fbee07`)

**Data and method.** Controlled conditions; wheat spikelets inoculated with *F. graminearum* or *F. culmorum*. Time series from 3 DAI: infrared thermography (IRT), chlorophyll-fluorescence imaging (CFI) and hyperspectral imaging (HSI). SVM classification on each sensor and on pairs.

**Results.**
- HSI pigment ratios (PSSRa/b) separated infected spikelets from **3 DAI**; IRT and CFI from 5 DAI.
- At 3 DAI, SVM accuracy was IRT 78%, CFI 56% and HSI 78%. IRT + HSI or CFI + HSI reached 89% (at 30 DAI).
- **All parameters correlated with disease severity except the maximum temperature difference (MTD).**

**Use.**
- Cite it for multi-sensor complementarity (S33, S38, S43).
- **Caution for your thermal set (S21):** MTD is in your thermal statistics, and here it was the one parameter unrelated to severity. Keep it if you like, but do not expect it to survive selection.

---

## 71. Moshou et al. (2005). Plant disease detection based on data fusion of hyper-spectral and multi-spectral fluorescence imaging using Kohonen maps. *Real-Time Imaging* 11: 75–83. (`cbc1c9ba`)

**Data and method.**
- Ground-based, field conditions, ambient light. Yellow rust in winter wheat.
- A hyperspectral imaging spectrograph (450–900 nm) plus multispectral fluorescence imaging (UV-blue excitation; 550/690 nm lesion index).
- QDA and self-organising maps (SOM) on fused features.

**Results.** A 3-waveband reflectance method had about 11% error; fluorescence about 16.5%. Fusion with QDA gave 94.5% accuracy, and fusion with SOM brought error down to about 1%.

**Critique.** The split and replication are not clear; the near-perfect SOM result is likely optimistic.

**Use.**
- A classic early sensor-fusion citation for S41.
- But it is about yellow rust *leaf* infection, not stagheads. Cite it in S41 for "fusion of sensors", not as evidence for staghead detection.

---

## 72. Ouhami, Hafiane, Es-Saady, El Hajji & Canals (2021). Computer vision, IoT and data fusion for crop disease detection using machine learning: a survey and ongoing research. *Remote Sensing* 13: 2486. (`d5e0ecfd`)

**Content.**
- A survey of ML and DL for disease detection by data source (IoT, ground images, UAV, satellite).
- **Data-fusion taxonomy:** data or pixel level, feature level, and decision level, plus intermediate fusion in networks.
- Current challenges: data scarcity, transfer across conditions, and fusing heterogeneous sources.

**Use.** Cite it for your three fusion levels (S33, S36). It is the standard citation for "pixel-level fusion not used", together with Maimaitijiang 2020.

---

## 73. Pandey, Tewari & Awasthi (2013). Morphological and pathogenic variability of *Albugo candida* isolates causing white rust in rapeseed-mustard. *The Bioscan* 8(3): 835–838. (`1dd066e3`)

**Data.** Six or more *A. candida* isolates (Pantnagar, Ludhiana, Hisar, **Bharatpur**, **Delhi**, Kangra and Jammu), inoculated on cotyledons 7 days after sowing. Plants were kept in a **propagator at 80–90% RH for 72 h**, then a glasshouse at 18–20 °C.

**Results.**
- Sporangia ranged from 16.25 µm (Pantnagar) to **22.5 µm (Ludhiana)**; Bharatpur was 19–20 µm (corrected after the full-text read); germination 74.6–90.0%.
- Incubation period 4–9 days; **latent period 9–12 days.**
- **The Delhi isolate gave small pustules (0.5–1.5 mm) and the lowest disease index (15.9%)**; Pantnagar gave the highest (22.3%) and large pustules (1–3 mm).

**Use.**
- This is the source of "latent period 9–12 days" (cited in your committee notes as Pandey 2013).
- **It is also the likely source of your net-house protocol (80–90% RH, 72 h, 18–20 °C).** Cite it there. My earlier remark that 80–90% RH is "below the favourable limits" applies to field epidemiology (Chattopadhyay 2011); this cotyledon protocol worked at 80–90%. Keeping some free water on the leaves (misting at cover-up) is still a reasonable safety margin for true-leaf inoculation, but it is optional, not a correction.
- **Two implications for the UAV work:**
  - (a) If your inoculum is a Delhi isolate, expect **small pustules**: harder to see from the air, so low-severity detection matters more.
  - (b) The **Bharatpur** farmers'-field test involves a different isolate (larger sporangia) as well as different weather and varieties. Report that domain shift when interpreting transfer.

---

## 74. Chatterjee et al. (2022). Biochemical aspects of pathogenic variability in white rust infected Indian mustard. *Mycologia* 114(4): 757–768. (`efa37942`)

**Data.** Isolates from Pantnagar, Hisar and Samastipur, inoculated on cv. Varuna at the cotyledon and true-leaf stages. Disease scored 0–9 at 14 and 21 DAI. Biochemistry over time: total protein, sugars, phenols, SOD and H₂O₂.

**Results.**
- **Incubation period 10–13 days** in cotyledons and true leaves.
- The isolates differed in aggressiveness. Proteins, sugars, phenols, SOD and H₂O₂ changed significantly during infection, more with the more aggressive isolates.

**Use.**
- Supports your S13 biochemistry (protein) and the expectation of a long latent phase.
- With Pandey 2013, cite it when you justify pre-symptomatic flights up to 8 DAI and the first post-symptomatic flight at 12 DAI.
- If January is cold, symptoms may start nearer 13–15 DAI. Keep the adaptive flight schedule from the review (§2.5).

---

## 75. Gleason et al. (2008). Obtaining weather data for input to crop disease-warning systems: leaf wetness duration as a case study. *Scientia Agricola* 65 (special issue): 76–87. (`dd24ec08`)

**Content.**
- How weather data for disease-warning systems are obtained: on-farm sensors vs station networks vs estimation.
- Leaf wetness duration (LWD) is especially hard to measure or estimate: sensor type, placement and canopy position all matter.
- No single best method.

**Use.**
- Your committee note on weather says leaf wetness > 10 h over 3 days favours infection, and that the forecast should be checked before inoculating.
- Your station has no LWD sensor ("station data only, no microclimate", S13). Cite Gleason for this limitation, and either (a) add one leaf-wetness sensor in the canopy for the season (cheap and very useful for the epidemiology section), or (b) estimate LWD from RH (hours with RH ≥ 90%) and say it is an estimate.

---

## 76. Meyer et al. (2018). Improving performance of spatio-temporal machine learning models using forward feature selection and target-oriented validation. *Environmental Modelling & Software* 101: 1–9. (`feb1162a`)

**Content.**
- Random k-fold CV vs leave-location-out (LLO), leave-time-out (LTO) and leave-location-and-time-out CV.
- Random CV gave R² of 0.90–0.92; LLO CV gave **0.24–0.49**, revealing spatial overfitting caused by misleading variables (such as coordinates or time).
- Forward feature selection done *with* target-oriented CV removed those variables and improved LLO R² to 0.47–0.55.

**Use.**
- Strong support for your plot-grouped folds (equivalent to LLO) and for selecting features inside them (SFFS with GroupKFold, S34).
- ~~Also supports leaving weather and date out of the models: they behave like Meyer's misleading variables.~~ **Wrong. See + Entry 76: Meyer's misleading variables were static, location-specific ones; weather and time were kept.**
- **Optional extra test:** a leave-time-out check, e.g. train on the first 6 post-symptomatic dates and test on the last 4, to show the model does not just learn the date. Cheap, and it answers the "weather encodes time" question.
- (Meyer 2018 was the citation removed from S32 with the calendar baseline. It is still the right citation for target-oriented CV.)

---

## 77. Zhang J. et al. (2012). Using in-situ hyperspectral data for detecting and discriminating yellow rust disease from nutrient stresses. *Field Crops Research* 134: 165–174. (`865f3e0d`)

**Data and method.**
- Ground-based canopy hyperspectral measurements of a yellow-rust inoculation treatment and nutrient-stress treatments (N, water), at 5 growth stages.
- Spectra were normalised for illumination, date, cultivar and soil differences. Independent t-tests for 38 spectral features against each stress.

**Results.**
- 36 features responded to water-related stresses, 28 to yellow rust and 18 to N stress.
- Four VIs responded to rust at 4 of 5 stages, but three of them also responded to nutrient stress. **Only PhRI was rust-specific at all stages.**

**Use.**
- **Specificity matters:** a feature that tracks DI in your trial may also respond to N deficiency, water stress (near the channels), frost, aphids or *Alternaria* blight.
- Two practical steps: (a) record co-occurring stresses (*Alternaria* severity, aphid score, frost days) in the field book; (b) in the discussion, test whether your WRI and DSF features also respond to *Alternaria* (Shukla 2023, entry 23) or to the healthy-plot gradient.
- PhRI and PRI are in the index list (Ma 2026, Table V), so you can report them.

---

## 78. Meng, Lv et al. (2020). Development of spectral disease indices for southern corn rust detection and severity classification. *Remote Sensing* 12: 3233. (`dbd6eae9`)

**Data and method.**
- In-situ leaf spectra (350–2500 nm) of healthy maize and three southern corn rust severity levels.
- RELIEF-F selected wavelengths and two-band normalised differences, giving spectral disease indices (SDIs): a health index (detection) and a severity index (classification). SVM, compared with 38 stress VIs.

**Results.**
- Detection bands: 572, 766 and 1445 nm. Severity bands: 575, 640 and 1670 nm (pigment and water).
- The SDIs beat the published VIs.

**Use.** The method behind Lv 2023 (entry 49), and the template for your WRI with ReliefF ranking (S28). Water bands (1445, 1670 nm) are outside the UAV hyperspectral range if your camera stops near 1000 nm; this is a point for the ASD leaf analysis (S42).

---

## 79. Das, Sahoo et al. (2018). Discrimination of rice genotypes using field spectroradiometry. *Geocarto International*. (`3869a13f`)

**Data and method.** Your own division (IARI Agricultural Physics). Canopy ASD spectra (350–2500 nm) of 14 rice genotypes; ANOVA plus CART selected 17 wavelengths; JM distance for all 91 genotype pairs; QDA.

**Results.** All 91 genotype pairs were spectrally separable. QDA gave 98% accuracy.

**Use.**
- **Direct evidence that genotype alone changes canopy spectra strongly.** This is why the one-genotype-per-score design of Mandal 2022 and 2023 is confounded, and why your results must be reported by variety, with features checked within variety.
- A good IARI citation for committee members who know this group's work.

---

## 80. Rana et al. (2017). Forecasting phenology of mustard crop in North-western Himalayas. *J. Applied and Natural Science* 9(1): 230–236. (`1999c976`)

**Data and method.** Field trials 2007–08 and 2008–09 in Himachal Pradesh. Mustard varieties RCC-4, Kranti and **Varuna**, sown from 10 October to 9 November. Growing degree days (GDD), heliothermal and photothermal units, and heat-use efficiency per stage.

**Results.**
- Early sowing needed the most GDD to each stage: flower initiation about 492, 50% flowering about 682, pod initiation about 742, maturity about 1394 °C day.
- Late sowing shortened the season (158 → 138 days).

**Use.**
- Supports expressing stage and timing as **degree days** (review §2.5). Your 4 sowings reach flowering at different calendar dates; GDD-based stage labels make the "growth stage" strata (S26, S38) objective.
- **Caution:** these are hill-region values. Compute your own GDD from the IARI station and record BBCH on each flight date.

---

## 81. Su J. et al. (2018). Wheat yellow rust monitoring by learning from multispectral UAV aerial imagery. *Computers and Electronics in Agriculture* 155: 157–166. (`4b91cbc4`)

**Data and method.** Wheat inoculated at different yellow-rust levels. MicaSense RedEdge camera at 16–24 m altitude (1–1.5 cm pixels), at several disease stages. Spectral bands and SVIs; random forest on labelled image regions.

**Results.**
- Average precision, recall and accuracy about 89%.
- Red edge and NIR, and indices from them (e.g. RVI, NDVI, OSAVI), were most discriminative; discrimination was best at later stages.

**Use.** An early, widely cited low-cost multispectral UAV disease paper. It supports your MS camera, and is a benchmark for the MS-only sensor set (S2).

---

## 82. Zhang X. et al. (2019). A deep learning-based approach for automated yellow rust disease detection from high-resolution hyperspectral UAV images. *Remote Sensing* 11: 1554. (`5a417f8d`)

**Data and method.** UAV hyperspectral images of wheat at 5 dates through the season. A deep CNN with Inception-ResNet layers using both spatial and spectral information, compared against RF on spectral features.

**Results.** The DCNN (about 85% accuracy) clearly beat RF (about 77%) when spatial and spectral information were used together.

**Critique.** Image patches from the same field and dates were split for training and testing, so spatial leakage is likely.

**Use.** Cite it for 3D spectral-spatial CNNs on UAV hyperspectral images. Your design deliberately uses features rather than raw cubes, because of the small number of plots; say so.

---

## 83. Kokaly & Clark (1999). Spectroscopic determination of leaf biochemistry using band-depth analysis of absorption features and stepwise multiple linear regression. *Remote Sensing of Environment* 67: 267–287. (`5004fdc6`)

**Content.**
- The **continuum-removal / band-depth** method: absorption features (1.73, 2.10, 2.30 µm) normalised by a continuum, then band depths related to N, lignin and cellulose by stepwise MLR. R² for N was 0.75–0.94, and the equations transferred across sites.
- Effects of water, noise, bandpass and soil background were examined.

**Use.**
- The citation for your **continuum-removal parameters** (S21, S26, S28), together with Kruse 1993.
- **Note:** the classic band-depth features are in the SWIR (dry-leaf biochemistry). For a VNIR UAV camera, apply continuum removal to the visible and red-edge absorption regions (chlorophyll at about 480 and 680 nm). State the regions you use (your "4 regions × 3 parameters").

---

## 84. Thenkabail, Enclona, Ashton & Van der Meer (2004). Accuracy assessments of hyperspectral waveband performance for vegetation analysis applications. *Remote Sensing of Environment* 91: 354–376. (`15a4f368`)

**Content.** Ground spectra of shrubs, grasses, weeds and crops (African savannas), aggregated to 10 nm (Hyperion-like), 168 usable bands. PCA, lambda–lambda R² maps, stepwise discriminant analysis and derivative indices gave **22 optimal bands**. Over 90% accuracy with 13–22 bands; little gain beyond 22.

**Use.**
- The classic citation for **lambda–lambda R² maps** (your NDSI/RSI band-pair maps, S27) and for the idea that about 10–20 well-chosen bands capture most information (your OW of about 10–15 bands).
- Also supports aggregating to coarser bands, relevant to the 483 vs 280-band (6 nm) question in your speaker notes. Aggregating to 6–10 nm loses little for vegetation, but it is a choice to state once and keep consistent.

---

## 85. Zarco-Tejada, González-Dugo & Berni (2012). Fluorescence, temperature and narrow-band indices acquired from a UAV platform for water stress detection using a micro-hyperspectral imager and a thermal camera. *Remote Sensing of Environment* 117: 322–337. (`9191d0aa`)

**Data and method.**
- A citrus orchard with a regulated-deficit irrigation gradient. Stomatal conductance and water potential measured through the season.
- UAV micro-hyperspectral imager (260 bands, 400–885 nm, 40 cm) and thermal camera. Fluorescence retrieved by the FLD3 method (FluorMOD), plus PRI and crown temperature.

**Results.** Canopy temperature, PRI and UAV-retrieved fluorescence all tracked water stress (gs, water potential). Pure-crown extraction was essential.

**Use.**
- Supports your thermal-and-PRI physiology link (S31: thermal ↔ stomatal conductance) and the need for **pure canopy pixels** (your crop mask).
- **Caution:** water stress and disease can give the same thermal signal. Pair with entry 77 on specificity, and keep irrigation uniform across plots.

---

## 86. Liu Y. et al. (2026; year corrected, see + Entry 86). A wheat powdery mildew index (WPMI) for detecting infection and tracking spatiotemporal dynamics from leaf to UAV scales. (`22773432`)

**Data.**
- Three years (2022–2024), greenhouse and field. Leaf and canopy ground spectra plus UAV imagery.
- WPMI_G = (R760 − R554)/(R661 + R554) and WPMI_R = (R760 − R661)/(R661 + R554), designed at leaf scale.

**Results.**
- Leaf-scale classification accuracy was 85–86% (greenhouse 2022) and 80–81% (field 2023, 2024).
- R² for DI improved over traditional VIs at ground and UAV scale (UAV R² up to about 0.88, but much lower in some years: 0.51–0.65).
- Hot-spot analysis of WPMI maps tracked infection and recovery.

**Use.**
- **The closest analogue to your WRI and to Part K (leaf → canopy):** a disease index built at leaf level, tested at UAV level, over multiple years.
- It shows the realistic outcome: the index transfers, but R² varies a lot from year to year. Report your WRI at leaf (ASD) and canopy (UAV) level side by side (S42 "leaf–canopy link").

---

## 87. Maimaitijiang et al. (2017). Unmanned aerial system-based phenotyping of soybean using multi-sensor data fusion and extreme learning machine. *ISPRS J. Photogrammetry and Remote Sensing* 134: 43–58. (`ea1bfefc`)

**Content.** Low-cost UAV RGB + MS + thermal for soybean chlorophyll, N concentration, LAI and biomass. Fusion with extreme-learning-machine regression (ELR) and other models.

**Results.** Multi-sensor fusion improved estimates of every trait over single sensors; thermal added information beyond spectra.

**Use.** Cited in your S43. Use it also to justify estimating **LAI and canopy cover from the UAV data** (see `review_of_final_ppt.md` C, on LAI being dropped from the physiology list).

---

## Short notes: peripheral uploads (abstract and key sections read; not central to the thesis)

| File | Paper | One-line relevance |
|---|---|---|
| `13602481` | Gao et al. 2022, *Remote Sens.* 14: 2551. Southern corn rust severity from leaf spectra under solar illumination | Leaf spectra under sunlight (not leaf clip) can grade rust; relevant only if you take ASD readings without the leaf clip |
| `175786e0` | Tang et al. 2024. Multimodal alignment and fusion: a survey (arXiv / TPAMI) | Computer-vision fusion taxonomy; general background only |
| `27ad21b9` | Albahli 2025. AgriFusionNet (RGB + MS drone + IoT sensors) | IoT weather as input helps when sensors vary between zones; not applicable to one station |
| `3af85c40` | Feng L. et al. 2020, *Front. Plant Sci.* 11: 577063. Fusion of multisource spectral data for rice leaf disease identification | Leaf-level fusion of spectral sources; supports fusion at leaf scale (S42) |
| `543b9f0b` | Zeng et al. 2017. Fusion of multispectral imagery and spectrometer data in UAV remote sensing | Spectral sharpening of MS images with point spectra; relevant only if you fuse HS and MS at pixel level (you do not) |
| `59b99203` | Rice-Fusion 2022 (*IEEE Access*): CNN on images plus weather sensor data | Same caveat as AgriFusionNet |
| `63e49706` | DFN-PSAN 2024 (*Comput. Electron. Agric.* 216: 108481): multi-level deep feature fusion for disease images | RGB-image deep learning; background only |
| `6a2ab7de` | Syeda et al. 2025 (*Plant Cell Environ.*): Xception for wheat rust detection and severity | RGB close-up images; not UAV |
| `6cb431b3` | Zhang G. et al. 2022 (*Sci. Rep.*): rice leaf blast severity from leaf hyperspectral STD features | The spectral standard deviation within a leaf as a feature; idea for ASD or HS pixel variance |
| `73527cc2` | Sara et al. 2021 (*Earth Sci. Inform.*): review of HS–MS image fusion | Pan-sharpening background, like Yokoya (18) |
| `772c9703` | Sterling & Di Rienzo 2022 (*Plants* 11: 329): SALB in rubber, leaf VIS/NIR plus ML, and photosynthesis prediction | Predicting photosynthesis from spectra; parallels S31 (physiology link) |
| `7c8733f8` | Xu & Wang 2025 (*Front. Plant Sci.*): wheat leaf pest and disease identification with environmental data fusion | Weather as input; same caveat as above |
| `7fa3f23f` | Liu X. et al. 2018 (*Plant Soil* 423): ground-penetrating radar for fine roots | **Off-topic** for the thesis |
| `885b73ab`, `e4bdc228` | Aldakheel et al. 2024 (YOLOv4); Wang et al. 2023 (YOLOv4 vs v7) | Object detection on leaf photos; not applicable to subplot spectra |
| `8b55d081` | Zhu, Xu, He et al. 2024 (*Front. Plant Sci.*): review | Hyperspectral and ML review; background |
| `a2333490` | Prateeksha et al. 2025 (*J. Crop Health*): rice blast detection, deep learning and remote-sensing fusion | Review-style; background |
| `a301c7a3` | Zandi et al. 2025 (*Front. Plant Sci.*): systematic review of multimode analytics for plant stress | Background for the multi-sensor introduction |
| `aff8d422` | 2024 (*Smart Agric. Technol.* 8: 100498): UAV texture features for rice BLB in West Java | Supports GLCM texture from UAV images (S29) |
| `c5f46cf5` | Li Y. et al. 2025 (*Agronomy* 15: 1199): stride attention and cross-modality fusion of MS + RGB for drought, pest and disease | Network-design background only |
| `cb4639c5` | Nguyen C. et al. 2021 (*Sensors*): early grapevine viral disease (GVCV) detection with plant-level HSI and deep learning | Asymptomatic detection at plant level; another proof-of-principle (with entries 58, 61) |
| `cb4d7aad` | Liu B. et al. 2026 (*Agriculture* 16: 2314): peach shot-hole severity grading with HSI | Leaf-level grading; background |
| `d48d33f5` | 2022 (*Comput. Electron. Agric.* 197: 106963): moldy peanuts by NIR HSI + CNN | Cited for the JM distance file name; use Richards (2013) or Mandal 2023 for JM instead |
| `e56e9f44` | 2024 (*Int. J. Remote Sens.*): critical review of multi-sensor, multi-platform fusion | Background for UAV–satellite fusion |
| `eb347ba0` | Rischbeck et al. 2016 (*Eur. J. Agron.* 78): fusion of spectral, thermal and canopy height for barley yield | Height/structure adds independent information; supports LAI or height as a covariate |
| `ee17403f` | Xie et al. 2015 (*Sci. Rep.*): tomato early and late blight with HSI + ELM | Leaf-level classic; background |
| `ab71b0df` | He, Li & Jin 2025 (*Front. Plant Sci.* 16: 1575796). Deep-learning time-series prediction for precision crop protection | Generic time-series forecasting network; background only, not for one season of plot data |
| `f16373a6` | Abdulridha, Batuman & Ampatzidis 2019 (*Remote Sens.*): citrus canker, lab HSI verified by UAV | A lab → UAV transfer example, parallel to your net house → field comparison |

## File mapping for entries 1–24 (written before file codes were recorded)

| Entry | File |
|---|---|
| 1 Leinonen & Jones 2004 | `f67c96c6` |
| 2 Zhang L. et al. 2019 (maize canopy temperature) | `65dc1187` |
| 3 Anderegg et al. 2019 | `ac91f64a`, `eb65cab6` (same paper) |
| 4 Nițu et al. 2025 | `5cb1a31f` |
| 5 Falcioni et al. 2026 | `c0c99214` |
| 6 Eljanyani et al. 2026 | `40b19e7c` (17.pdf; same as agronomy-16-02344) |
| 7 Roberts et al. 2017 | `ae07b8c9` |
| 8 Huang W. et al. 2014 | `5d98a943` |
| 9 Apan et al. 2004 | `d3a5c19f` |
| 10 Ren et al. 2026 (wheat stripe rust, plant traits) | `164442d4` |
| 11 Lin F. et al. 2024 | `76db3639` |
| 12 Zhang J. et al. 2020 (rapeseed seedlings, real resolution) | `12ab3f13` |
| 13 Yue et al. 2019 | `c3b1ccae` |
| 14 Veys et al. 2019 | `13f49ea4` |
| 15 Lu J. et al. 2025 (litchi downy blight) | `e01e9f3c` |
| 17 Zhao J. et al. 2018 | `847416f7` |
| 18 Yokoya et al. 2017 | `a8b30ba7` |
| 19 Elamin & El-Rabbany 2022 | `ae0646af` |
| 20 Pantazi et al. 2017 | `e88281f7` |
| 21 Alexandridis et al. 2017 | `25b8a270` |
| 23 Shukla et al. 2023 (*Alternaria* blight in mustard) | `3c754929` |
| 24 Singh, Savary & Nain 2023 (sowing date and intercropping, white rust) | `9253bcce` |

**Not papers:** your own documents, i.e. the ORW (`3e09ecac`), v3 methodology files (`19da3769`, `5880bb48`, `89113474`, `b56365cf`, `e995d609`), the visual methodology deck (`a9e64b48`), the committee deck (`0503a5e0`), the "Leaf to Satellite" ISRO notes (`3b22bc37`) and the UAV hyperspectral processing guide (`2a834202`).

---

# Full-text additions (second, complete reading of papers first read by abstract, methods and conclusions)

## + Entry 45, Ma et al. 2026 (DT-EDNet): full results and discussion read

**Split.** "Stratified 7:3 train/test, then 10% of training as validation", at sample (ROI) level. This confirms the random ROI split for 2023. The model was kept by **highest validation OA**, with early stopping (patience 60).

**Settings your S35 copies.**
- AdamW at 6 × 10⁻⁴, weight decay 10⁻⁵, cosine schedule to 10⁻⁶, 300 epochs, batch 32, label smoothing 0.01, gradient clipping 1.2, seed 42.
- Embedding 128; 4 heads; 1 kernel block + 4 token blocks.
- **The network's dropout is 0.03,** not 0.3. Your 0.3 belongs to your own DNN-F1/F2, which is fine, but do not attribute 0.3 to Ma.

**What Ma actually selected (useful as a comparison for your results).**
- **Effective ranges** (R² > 0.5 in both the NDSI and RSI maps): 455–503, 520–661 and 702–1000 nm.
- **SHAP-CARS bands (12):** 489, 496, 541, 551, 561, 571, 643, 890, 894, 925, 952, 966 nm. RFE-SHAP chose 10 bands and SAND 15.
- **Relief top-5 VIs:** RVI, PSSRb, CIre, CIgreen, SR. **mRMR top-6 texture features:** PC2-Mean, PC3-Mean, PC2-Dis, PC2-Con, PC2-Var, PC2-Hom.
- **TTFI3** = f(PC2-Dis, PC2-Con, PC2-Hom), |r| = 0.754. TTFI1 r = 0.720; TTFI2 r = −0.743.
- Note: although TTFI3 alone scored highest, the authors chose **SHAP-CARS as the "optimal feature subset"** for its balance of accuracy, size and interpretability.
- Texture behaviour: contrast, dissimilarity and entropy rise with severity; homogeneity and energy fall.

**2024 Dandong external test, read correctly.**
- **OA 95.5% and κ 94.4% for OWs + VIs + TTFI3**; 94.3% for OWs + VIs; 93.5% for OWs + TTFI3.
- **VIs alone: 76.8%;** SHAP-CARS bands alone: 89.7%; TTFI3 alone: 90.5%.
- So the external year was as good as the internal test. But the 2024 samples were collected the same way (flagged patches, hand-drawn 3 × 3-pixel ROIs, balanced classes). It tests a new site and year, not a new sampling scheme.

**Inconsistencies in the paper.**
- TTFI is described as texture from "three disease-sensitive spectral bands" but is implemented on GLCM features of **PCA components**. Your S29 follows the implementation (PCs); say so.
- The discussion and conclusion say the model "can detect subtle physiological changes before obvious symptoms appeared". The design has no pre-symptomatic class (level 1 already has lesions under 5%), so this claim is unsupported. Do not repeat it.
- SHAP-CARS uses a *regression* model on the 0–4 class codes.

## + Entry 47, Mandal et al. 2023: full methods, results and discussion read

**Correction to the entry above: the confound is total, not partial.** Table 4 gives each score class to exactly one genotype per condition (upland: VL 32475 = 0, VL 32473 = 1, BL-12 = 2 … BL-18 = 9; lowland: DH-94 = 0 … DH-79 = 9). So the 0–9 "severity" response is the genotype label. Any model that separates genotypes will "predict severity". There is no within-genotype severity variation at all.

**Sampling and split, from the full text.**
- 30 spectral scans were collected per severity level per condition: 10 × 2 × 30 = 600 spectra. Each scan was the average of 30 internal readings.
- Calibration used a random 2/3 of the 600 spectra and validation the other 1/3. Spectra from the same genotype, and the same plots, land in both sets.
- So the reported validation R² is an in-plot, in-genotype interpolation. It is the opposite of your plot-grouped design.

**Extra numbers not in the entry above.**
- **Pre-processing:** Savitzky–Golay smoothing. Water bands 1351–1439, 1801–1949 and 2351–2500 nm were removed, then spectra were averaged to 10 nm.
- **GA-PLS features:** 22 wavebands (380, 400, 470, 550, 600, 730, 740, 900, 1100, 1140, 1180, 1260, 1290, 1320, 1440, 1480, 1590, 1650, 1780, 1950, 2020 nm, plus 2130 nm in the Discussion list).
- **JM distance** (threshold 1.94, i.e. 97% of 2): every class pair is separable except scores 4 vs 5 (1.9285). 2 vs 3 (1.9494) only just passes.
- **Red edge:**
  - No red-edge shift with severity.
  - REV (the amplitude of the first-derivative peak) fell from 0.0094 to 0.0023 (upland) and from 0.0104 to 0.0019 (lowland). REV vs score R² was 0.81 (upland) and 0.91 (lowland).
  - The area of the first derivative over 670–780 nm also fell steadily.
- **Published VIs** (26 listed, r ≥ 0.8 kept for linear models):
  - Best were TVI (R²val 0.85, RPD 2.52), MTVI (0.85, 2.48), MCARI (0.84, 2.53) and PVI (0.83).
  - Worst were PSSRb (0.57), NDCI (0.48) and PSSRc (0.60).
  - Structural (canopy-greenness) indices beat pigment indices. This is again what a genotype or biomass contrast would produce.
- **Full-spectrum regression** (validation R²; RMSE; RPD):
  - PLSR: 0.92; 0.82; 3.49
  - RF: 0.93; 0.80
  - MARS: 0.92; 0.80
  - SVM: 0.94; 0.70; 4.10
  - PLSR needed **20 latent variables** for 600 samples, which is a strong overfitting signal.
- **10-class classification** (calibration Ta → validation Ta):
  - RF: 0.995 → 0.606
  - MARS: 0.991 → 0.567
  - PLS: 0.748 → 0.544
  - DNN: 0.622 → 0.535
  - SVM: 0.500 → 0.439
  - The authors put the poor classification down to "overlapping classes".

**Reporting problems to avoid citing uncritically.**
- **Table 3 has duplicates and errors:**
  - WBI, GVI and MCARI each appear twice, with different formulas.
  - PRI and "PRI2" share an identical formula.
  - "NDWI" is McFeeters' green–NIR water-body index, not a leaf-water index.
  - The "NDII" formula, (R780−R710)/(R780−R680), is not the standard NDII.
- The text says 22 bands but lists 23.
- RPD values in Table 7 are inconsistent: GVI has RPD 1.36 against 2.39 for the same equation.
- **No independent test.** There is no second year, no second site and no hold-out by genotype.

**What this means for you.**
1. If you cite Mandal 2023 for "regression beats 10-class classification", add that this holds only with a random spectrum split. Your 3-class (or 0–9 binned) Task B with plot-grouped CV is the stricter test.
2. **Red-edge amplitude (REV/drre) and the derivative area over 670–780 nm** are cheap features you can compute from the hyperspectral cube; they are already in the family of features your S27 calls "red-edge". Use them as named, physically interpretable features beside WRI. Mandal found no REP shift, so don't rely on REP alone.
3. **Use JM distance as a check, not a selector.** Report JM on training plots only, between the per-plot mean spectra of adjacent severity classes (0 vs 1, 1 vs 2 …). Do not report it per spectrum, because pseudo-replicated scans inflate JM.
4. **Strengthens your v3 design.** Your 4 varieties × 4 inoculation levels give within-variety severity variation, which this paper lacks entirely. Say so explicitly in the ORW gap statement.

## + Entry 48, Tian et al. 2021: full methods, results and discussion read

**Design details that change how to read the numbers.**
- **Inoculum:** 1 × 10⁵ conidia mL⁻¹ (mixed isolates). Plants were kept under a black light-tight cover for 48 h at 26–32 °C and RH ≥ 90%. Compare this with your 72 h humid period (Pandey protocol).
- **The "healthy" leaves are not separate controls.** They are leaves in the *same inoculated pots* that did not get lesions, matched by leaf order. Pots with no lesions were dropped (10/36 in 2018 and 9/24 in 2019).
  - So the comparison is paired within pot. That removes pot and variety effects, which is a strength.
  - But "healthy" means "escaped infection". Those leaves may carry latent infection or systemic responses, which biases the contrast towards zero.
- **2018 (longitudinal):** the same tagged leaves (3–5 per plant) were measured from DAI 1 to 21, and spectra were averaged per pot and class. That gives 26 infected and 26 healthy samples per day, so the sampling unit was effectively the pot.
- **2019 (cross-sectional):** independent leaves each day, 3 infected + 3 healthy per pot, from 15 pots, giving 45 pairs. Here leaves from one pot are pseudo-replicates.
- **Measurement days followed lesion expansion.** Dates differ between years (2018: DAI 5, 7, 12, 17, 21; 2019: DAI 8, 12, 16, 20, 27, 35).
- **Outcome-based filtering of days.** Sampling days with no significant biochemical difference were *discarded* before the spectral analysis. Results are therefore conditional on days already known to differ.
- **Spectra:** leaf clip on an ASD FieldSpec 4, three spots per leaf (1/3, 1/2, 2/3 of the length), midrib avoided.
- **Biochemistry:** chlorophyll from Dualex; carotenoids, anthocyanin and water *retrieved from the same spectra* by PROCWT (PROSPECT-D + CWT). The "physiological support" for the carotenoid, anthocyanin and water features is therefore partly circular. Only chlorophyll is independent.

**Feature pipeline, exactly as run.**
1. **Separability per feature:** a single-threshold classifier, with 100 candidate thresholds between the class means and the best accuracy kept. It was applied to each band, to 97 published SIs and to Mexican-hat CWT coefficients (scales 3–8).
2. **Top 5% per DAI,** then the intersection across DAIs and years. One representative feature was kept per region.
3. **VIF < 10,** then ML-SFFS (LDA, k-NN with k = 3, RBF-SVM with a C/γ grid). 4-fold CV × 100; OA averaged, and the most frequent feature set reported.

The 21 DSSFs:
- **Bands:** R673, R1945
- **Wavelet features:** WF608 (scale 5), WF850 (4), WF866 (5), WF936 (5), WF960 (6)
- **Spectral indices:** CCI, HI_2014, NDWI, WI, PRIm1, PSSRa, PSNDa, PRIm2, HI_2013, SRPI, PRI×CI, PRI, ARI, PSSRb
- Common to both years: CCI, PSSRa, PSNDa/c, PRIm2, SRPI, HI_2013.

**Numbers per stage** (mean OA of the best feature set: LDA / k-NN / SVM).
- **2018 asymptomatic:**
  - DAI 5: 60.6 / 58.8 / 67.7%
  - DAI 7: 60.3 / 61.7 / 69.6%
- **2018 early:** DAI 12–21: 75.8–81.9 / 68.3–72.1 / 80.1–83.3%
- **2019:**
  - Early (DAI 8–16): up to 95.8% (SVM)
  - Mild (DAI 20–35): 93–98.7%
- **Timing of biochemical change:**
  - Chlorophyll deficit was first significant at **DAI 5** and carotenoids at **DAI 7**, both before visible spots on most leaves.
  - Water and anthocyanin differences appeared only later.
  - Lesions stalled after a while and rarely killed the leaf.
- **Feature sets were different on every DAI,** so the authors themselves say no single combination can be claimed as best.

**Corrections and nuances for the entry above.**
- The "≈ 65–66% asymptomatic" figure is the conclusion's lower bound across classifiers. SVM reached 67.7–69.6%, LDA and k-NN about 60%.
- Most of the optimism comes from **feature selection on all samples before CV** and **filtering days on the outcome**, not from pot leakage. The 2018 samples are pot means.

**What to take into v3.**
1. **CWT features are cheap and fit your sensor.** All five wavelet features (608, 850, 866, 936, 960 nm) fall inside a 400–1000 nm UAV hyperspectral range. R1945 does not. Add "Mexican-hat CWT coefficients, scales 3–6" to the hyperspectral candidate pool in S27, alongside derivatives and red-edge parameters.
2. **Use the chlorophyll lead time as a falsifiable prediction.** Tian's chlorophyll fell about 5 days before spots. With a 9–12 day white rust latent period (Pandey 2013), that predicts the first detectable chlorophyll and red-edge signal around **DAI 5–8**. That is a testable hypothesis for Objective 3, stated with your own SPAD or chlorophyll measurement as an independent check.
3. **Measure physiology independently of the spectra.** Do not estimate carotenoids or anthocyanin by RTM inversion from the same spectra and then call it "validation". Use wet chemistry or a separate instrument (SPAD/Dualex, RWC by weighing).
4. **Never drop dates because a test said "no difference".** Pre-register the flight dates and analyse all of them; the null dates are part of your "earliest detectable day" result.
5. **Within-plot "healthy" leaves** (inoculated but symptomless) are not the same as mock-inoculated controls. Your v3 mock-inoculated plots are the cleaner contrast. If you also use symptomless leaves from inoculated plots, label them "inoculated-symptomless", a third class.

## + Entry 49, Lv et al. 2023: full methods, results and discussion read

**Design details missing from the entry above.**
- **Two experiments,** January and July 2021, at the HZAU greenhouse in Wuhan.
  - Experiment 1: cultivars JK968 and DH605.
  - Experiment 2: XY335 replaced JK968, whose leaves were too fragile.
  - 20 plants per cultivation box. **One box per cultivar was inoculated and one box was the control.**
  - So treatment is completely confounded with box: n = 1 box per treatment × cultivar. The plants are pseudo-replicates of that box.
  - Controls were not mock-sprayed, as far as the text says.
- **Selected leaves:** 2 marked leaves per plant, 6 spectra per leaf, averaged.
  - Only inoculated leaves that *finally* showed stable lesions were kept (18 and 19). Controls had to be clean on every date.
  - With 2 leaves per plant, leaves of one plant can sit in different CV folds.
- **The asymptomatic stage is a single date.** Lesions appear at DAI 2, so "asymptomatic detection" is DAI 1 vs control. It is 37 infected leaves in total, plus a pre-inoculation spectrum at DAI −1.
- **Severity stages:** light (< 5%) at DAI 2, mid (5–20%) at DAI 3–4, severe (> 20%) at DAI 5–6. The "severity classification" has **4 classes** (healthy, light, mid, severe), so the healthy class is included.

**The baseline normalisation, exactly as written, and a problem with it.**
- **Baseline:** the mean healthy spectrum *before inoculation* in **experiment 1 only**. Experiment 2 was normalised to experiment 1's baseline too, which harmonises across experiments.
- **The ratio as written:** "spectral ratio" = healthy mean (date) ÷ baseline, and "spectra are **multiplied** by the spectral ratio" (Eq. 1).
- **Read literally, this amplifies date-to-date drift instead of removing it.** The intended operation must be R × (baseline ÷ healthy-mean(date)), i.e. dividing by their ratio. This looks like a writing error. When you cite it for S40 Version 1, write the correction explicitly:
  `R*_{p,t}(λ) = R_{p,t}(λ) · R̄_{H,t0}(λ) / R̄_{H,t}(λ)`, where H = healthy *training* plots only.
- The healthy mean on each date includes the very healthy leaves that are then classified. That is the small leak already noted above.

**Feature pipeline.**
1. Savitzky–Golay smoothing.
2. Four feature groups:
   - Bands and about 100 published SIs (SB/SI)
   - First derivatives plus 11 derivative indices (FSD): Boochs, Boochs2, D1, D2, DPI, Datt3, EGFN, EGFR, REIP, Sum_Dr1 (626–795 nm), Sum_Dr2 (680–780 nm), Vogelmann3
   - Mexican-hat CWT coefficients, scales 3–6 (WF)
3. RELIEF-F top 10% per experiment, then the intersection across both experiments (overlap > 10 nm), then VIF < 10.
4. SFFS with SVM per group, then the groups combined.
5. RBF-SVM with a C/σ grid; 4-fold CV × 100; OA and macro-F1.

**Results (OA, SVM, 4-fold × 100).**

| Task | SB/SI | FSD | WF | All three |
|---|---|---|---|---|
| Asymptomatic (DAI 1) | 73.1 (R1912, SR7) | 77.4 (D475, D545, D831) | 84.7 (W1816_3, W1002_4, W945_5, W1015_6) | **87.1** |
| Symptomatic detection | 89.9 (R555, R710, Datt) | 90.1 | 91.8 | **93.1** |
| 4-class severity | 65.3 (mSR705, MTCI, LWVI1, R989) | 66.3 | 75.5 (W766_3, W863_3, W716_4, W871_4, W1028_4) | **81.8** |

- **Wavelet features beat bands, SIs and derivatives on every task.** Derivatives added the most for severity: SB/SI+WF scored 71.2, and all three scored 81.8.
- **Spectral response:** VIS reflectance did *not* change at the asymptomatic stage. NIR–SWIR reflectance fell from the asymptomatic stage on, so internal structure and water changed first; pigments changed once lesions appeared. This is the reverse of Tian's rice-blast order, where chlorophyll changed first. **The earliest signal depends on the pathosystem.**
- **WF945 at scale 5 was selected for all three tasks,** and Tian 2021 found WF936_5 and WF960_6. A wavelet feature near 940–960 nm at scale 5 recurs across two pathosystems. It sits inside your UAV hyperspectral range.
- The NIR plateau sloped downward because the plants were at the 4-leaf stage. This is a growth-stage effect, which the authors say must be controlled.

**Corrections to the entry above.**
- The normalisation direction: see the problem described above.
- The "asymptomatic OA about 87%" refers to **one day (DAI 1)** in a fast pathosystem. It is not a multi-day pre-symptomatic window.
- The severity task includes the healthy class.

**What to take into v3.**
1. **White rust is a biotroph that forms pustules,** which is closer to rust than to the necrotrophs here. Don't assume pigment-first or structure-first. Test both feature families per DAI, and report *which family becomes significant first*. That is a small, publishable mechanistic result for Objective 3.
2. **Add CWT (scales 3–6) and the derivative indices** (REIP, Sum_Dr1, Sum_Dr2, D1/D2, Datt3, Vogelmann3) to the hyperspectral candidate pool. Pre-specify WF940–960 at scale 5 as a **hypothesis feature** carried forward from Tian and Lv. That turns the selection step partly confirmatory, which reviewers like.
3. **Copy the cross-experiment intersection rule:** keep only features chosen in both the field and the net-house (or in two years). Your field + pot design allows this directly.
4. **Your box confound is the plot or block.** The same weakness exists if all inoculated pots sit together in one net-house compartment. Interleave inoculated, mock and healthy pots, or at least randomise positions, and record pot position as a covariate.

## + Entry 50, Mustafa et al. 2023: full methods, results and discussion read

**Design details that matter.**
- **Hyperspectral:** 2 varieties, Aikang-58 (susceptible) and Sumai-3 (resistant). 24 pots per season, 6 healthy + 6 inoculated pots per variety.
  - ASD contact probe at about 2.5 cm, **under sunlight** between 11:00 and 14:00.
  - 30 spectra per spike (5 at each of top, middle and bottom, front and back). 40 spikes per year.
- **The three "fused" sensors were measured on different plants, and the hyperspectral data at a different site.**
  - Chlorophyll-fluorescence imaging (FluorCam FC 800-O) used a parallel set of pots at another glasshouse: 25 and 85 spikes.
  - High-throughput phenotyping (PhenoVation CropReporter) used **7 cultivars**, 56 pots, 20 plants per variety.
  - The paper never says how features from different spikes were joined into one sample for SFFS. They can only have been matched by severity level or DAI, not per spike.
  - So the "multimodal fusion" is **not per-sample sensor fusion.** This is a stronger caveat than the one in the entry above.
- **Selection:** Boruta (RF shadow features) per year and pooled. Top-10 consistent features kept: 7 spectral (CAR, SRPI, RR, PSSRb, NDVI, PSNDa, RARSb) plus the top 5 fluorescence features. Then VIF ≤ 10, leaving 12 features.
  - The final feature set (F4 CHL.Index, F5 Fv/Fm, F6 SRPI, F8 NDVI, F9 RR, F12 CAR) went into ML-SFFS (mlxtend; k-NN, RF, SVM).
  - **The classification validation scheme is not stated.**
- **Regression:** calibrated on 2019–20 and validated on 2020–21, a **between-year** validation. That is the paper's best methodological feature.

**Results.**
- **Physiology:**
  - Spike chlorophyll and photosynthesis fell with infection, but **healthy spikes also declined** with ripening.
  - The difference became significant only at 3–4% disease (chlorophyll) and 5–6% (photosynthesis).
  - Fluorescence quantum yield differed from **DAI 3**. Fo was flat until DAI 5. NPQ rose only from DAI 6–10.
- **Spectra:**
  - The most sensitive regions were 420–480, 540–680 and 740–860 nm.
  - **The red edge shifted toward blue,** and its area and amplitude dropped.
  - NIR *rose* for the first two severity levels, then fell.
- **Classification by severity class** (best of RF / k-NN / SVM):
  - First row (asymptomatic / DS1): 84.9 / 87.1 / 89.1%
  - DS4: 92.8%
  - DS5–8: 100%
  - Fv/Fm (F5) appears in nearly every optimal feature set.
- **Univariate regression:**
  - Fv/Fm: RMSE 9.73, R² 0.86
  - NDVI: RMSE 13.8, R² 0.81
  - SRPI: R² 0.88 on calibration, but RMSE 17.1 on validation
  - **The paper contradicts itself on the best univariate feature:** the abstract says RR (1/R700), the conclusion says CHL.Index, and the results tables say Fv/Fm. Do not quote a single "best index" from this paper.
- **Multivariate regression:** k-NN R² 0.92 (RMSE 10.2), RF 0.91 (11.1), SVM 0.87 (12.9).

**Corrections to the entry above.**
- "1/R700 gave R² 0.81" is the abstract's claim. The results figure gives NDVI R² 0.81 and Fv/Fm the lowest RMSE. Note this inconsistency if you cite it.
- The 87% "asymptomatic" figure is the first row of Table 3, a severity-class row. The paper does not give a per-DAI pre-symptomatic test.

**What to take into v3.**
1. **"Healthy declines too."** Senescence lowers chlorophyll in controls as well. This is the clearest literature support for your time-matched healthy reference (S40) and for ANCOVA on the same-date healthy mean. A raw change from DAI −1 is not enough.
2. **Year-to-year validation** for regression is the minimum reviewers expect. You have one season, so be explicit that field → net-house transfer (or leave-date-out) is your substitute. Do not claim temporal generalisation.
3. **Fusion must be per sample.** In v3 every sensor is co-registered on the same plot, which is your real advantage over this paper. Say so in the gap statement: "most 'multimodal' disease studies fuse features from separate plant sets (e.g., Mustafa 2023); we fuse co-registered UAV sensors per plot."
4. Fluorescence (Fv/Fm) was the earliest and strongest signal here. You have no fluorescence sensor. If a PAM or FluorPen is available at IARI, a handheld Fv/Fm on tagged leaves at DAI 0, 3, 6 and 9 would make a cheap independent physiology reference for Objective 3. It is optional and should be listed under "if available".

## + Entry 51, Feng et al. 2022: full methods, results and discussion read

**Correction: the validation *is* across experiments.** I said above that the split was unclear. The full text says EXP.1 (77 points: 2 inoculated varieties, high N and water) is the **calibration** set and EXP.2 (37 points: 8 other varieties, natural infection, a low-lying site near a pig farm) is the **validation** set. That is a stricter test than a random split: new varieties, new infection mode, new micro-site. It is the paper's main strength. The critique should instead be:
- n = 37 for validation.
- Survey points sit inside plots (0.2 m², 20 plants), not whole plots.
- Variable selection (SPA) was probably done on the calibration set; the text does not say.
- Calibration R² for RFR (0.872) is close to validation (0.862). That suggests OOB or similar reporting rather than in-sample fit, but this is not stated.

**Measurement details.**
- **Spectra:** ASD FieldSpec HandHeld 2 (325–1075 nm), 1.0 m above the canopy, 25° FOV, 10:00–14:00. 10 scans averaged per point; 400–1000 nm kept, Savitzky–Golay smoothed.
- **Thermal and RGB:** FLIR T650sc (640 × 480 pixels) at 1.0 m, nadir, at the same time as the spectra. K-means separated soil from vegetation.
- **Disease index:** NY/T 2738.2 leaf-severity grades (1, 5, 10, 20, 40, 60, 80, 100%) by the grid method. DI = incidence × mean severity × 100.

**Thermal parameters, exactly as defined.**
- CTD = CTᵢ − AT
- CTR = CTᵢ / AT
- NRCT = (CTᵢ − CT_min) / (CT_max − CT_min), with min and max taken over **the whole field on that date**.

Raw CT vs DI gave r = 0.382. The air-temperature-normalised CTD and NRCT correlated better and were the two kept.

**Results.**
- **Spectral response:**
  - VIS rose steadily with DI.
  - NIR barely changed when disease was mild, rose with moderate disease, and at **DI ≈ 80 exceeded healthy** because of structural collapse.
  - Most sensitive regions: 600–700 nm (r ≈ 0.37–0.43) and 780–960 nm (r ≈ −0.29 to −0.36).
- **VIs:**
  - NSRI (R890/R780) was best, r = 0.743, then GI and NPCI.
  - **Every single VI had linear R² < 0.56.**
  - SPA kept 10: NSRI, NPCI, PSRI, PRI, ARI, SIPI, PMI, MSR, RVSI, GNDVI.
- **Texture:** all GLCM features correlated positively; entropy was best (r = 0.486). SPA kept mean, variance, homogeneity, entropy and second moment.
- **Validation R² (RFR):**
  - Single sources: VI 0.680, thermal 0.577, texture 0.537
  - Pairs: VI+texture 0.761, VI+thermal 0.794, thermal+texture 0.641
  - All three: **0.862** (RMSE 10.05, relative error 12.3%)
  - PLSR and SVR followed the same ranking.
  - **Thermal added more than texture.**
- **Saturation:** all models under-predicted at high DI. Fusion reduced this.
- **The authors' own limitations:**
  - Powdery mildew develops bottom-up, while canopy spectra see the top layer.
  - Post-anthesis senescence and drought confound "withered" leaves with disease.
  - Each source's contribution was not quantified.

**What to take into v3.**
1. **Thermal normalisation.** Use CTD (with air temperature from the on-site AWS at flight time) and NRCT (min/max computed per flight over the *whole trial*, including healthy plots). This fits your plan to use weather for CTD and CTR rather than as a model input. Define NRCT's min and max from the flight mosaic, not per plot, otherwise the scaling leaks plot identity.
2. **Bottom-up disease vs top-of-canopy view.** White rust pustules appear first on the lower and middle leaves of mustard as well. This is your strongest argument for (a) oblique or low-altitude RGB, and (b) not expecting nadir-canopy pre-symptomatic signals before upper leaves are involved. Add a line on it to your Objective 3 limitations.
3. **Copy the train-on-one, test-on-another design:** field = calibration, net-house = external validation, or the reverse for Task B. Feng's design is a direct published precedent for your field/pot transfer test.
4. **Single VIs had R² < 0.56 here.** This is a good citation for why you don't stop at a single WRI. WRI is an interpretable baseline, and the fused model is the main result.

## + Entry 52, Liu Y. et al. 2024: full methods, results and discussion read

**Corrections to the entry above.**
- **"LS" is not the mean of the brightest pixels.** It is the reflectance *value at* the 20th, 30th, 40th and 50th percentile of each plot's pixel distribution, computed **band by band**.
  - So a VI built from LS bands (e.g. NDVI20) mixes percentile values from different pixels in each band. It is a distribution statistic, not a spectrum of real pixels.
  - The 20th percentile sits toward the *darker* end, closer to shaded or diseased leaves for NIR. That is why P20 worked best.
- **Inoculation:** potted wheat seedlings carrying spores were shaken over the plot centre at jointing (5 April 2022, after 16:00). Levels 1–9 used 1 to 5 pots of spores. Healthy plots: seed coating plus fungicide at jointing and heading. Plots were 7 × 12 m with **only 1 m gaps**.
- **Flight dates by DAI:**

| Date | DAI | Growth stage (ZS) | DI range | Stage |
|---|---|---|---|---|
| 18 Apr | 13 | 59 | 1.8–15% | early |
| 23 Apr | 18 | 69 | 5.8–44% | mid |
| 2 May | 27 | 73 | 6.8–50% | mid |
| 18 May | 43 | 77 | 47–77% | late |
| 23 May | 48 | 85 | 56–85% | late |

**Further details.**
- **Flights:** 20 m altitude, 3 m/s, 80/85% overlap, 11:30–12:30, about 20 min per flight. Empirical-line calibration with three tarps; *no* atmospheric correction.
  - Imagery was resampled to 1 cm. Native thermal GSD at 20 m is about 13.5 cm (160 × 120 sensor), so the 1 cm thermal pixels are interpolated.
- **DI:** 5 points per plot (centre + 4 corners) × 20 plants, all expanded leaves, with grades 0/1/10/20/30/45/60/80/100%.
- **Tests:** Dunnett's two-tailed test of each infected level against healthy, per date.
- **Selection:** findCorrelation (|r| > 0.99), then RFE (10-fold × 500) on all 250 plot-dates. TTCI was searched band-triplet by band-triplet on all data. **All selection happened before the Kennard–Stone split.**
- **Results by stage:**
  - **DAI 13 (early): no feature of any kind differed,** whether mean spectrum, percentile, texture or CT.
  - Mid stage: only TCARI, NDRE, PSRI and MTCI differed consistently. OSAVI from LS differed **5 days earlier** than OSAVI from the plot mean.
  - CT differed only on the last date.
  - Best single VI: SAVI, |r| = 0.78 (mean spectrum) vs 0.82 (P20).
- **Best TTCI:** TTCI2 = TF1/(TF2·TF3) with (B-Dis, NIR-Dis, R-Mea), r = −0.92.
- **MLR results:**

| Inputs | R² | RMSE |
|---|---|---|
| Mean spectrum (6 variables) | 0.66 | 14.8% |
| LS (6 variables) | 0.71 | 13.6% |
| TTCI2 alone | 0.84 | — |
| LS + TTCI2 | 0.87 | — |
| LS + TTCI2 + CT (8 variables) | 0.90 | 8.28% |

**Problems the entry above missed.**
1. **Season confounds CT, and probably TTCI.** Plot CT rose from 16.9–19.6 °C (DAI 13) to 27.2–30.1 °C (DAI 48), and DI rose over the same dates. The reported CT–DI r = 0.88 is mostly seasonal warming, since within a date CT barely separated healthy from infected. With pooled plot-dates, any feature that tracks phenology will correlate with DI.
   - **For you:** with 10–14 dates, always add *date* (or DAS / GDD) as a covariate or stratum. Report within-date partial correlations, or ΔS against same-date healthy plots (S40). Never report a pooled r across dates as evidence of disease sensitivity.
2. **Inoculum spread between plots.** Plots with 3 and 5 spore pots had *higher* DI than plots with 7 at ZS73. DI also rose from the level-5 plots outward, and the southern plots were worse (wind). With 1 m gaps the planned severity levels mixed.
   - **For you:** your inoculated and healthy plots are adjacent in a 48-plot grid. Record a "distance to nearest inoculated plot" covariate for healthy plots, and inspect healthy plots for natural white rust on every scoring date. Consider guard rows of a resistant or non-host crop around the healthy block if the layout can still change.
3. **Only one season and one variety.** The authors admit the multispectral camera is the limit and recommend hyperspectral plus high-resolution RGB for early detection. That is your sensor set, so cite it as motivation.

**What to take into v3.**
- **Percentile features:** compute P20/P30/P50 for *each band and each VI* per subplot, in addition to the masked mean. It costs nothing, and it is a robustness check against the flower-pixel problem (see `review_of_final_ppt.md` A3).
- **TTCI/TTFI:** search the texture triplet on *training plots only*, inside the CV loop. The Ma 2026 and Liu 2024 TTFI/TTCI values were optimised on all data.
- **Set expectations:** a UAV nadir signal at DI < 15% was **absent** here even at 20 m and 1 cm GSD. For Objective 3, state "earliest detectable DAI" as a measured outcome and expect it to fall after the first visible pustules. Hyperspectral derivative and CWT features are your best chance of doing better.

## + Entry 53, Deng et al. 2024 (RustQNet): full methods, results and discussion read

**Design details.**
- **Site:** Kaifeng, Henan, 2021–22.
  - Region A: 1,920 plots of 0.5 × 3.5 m. Region B: 560 plots of 1.2 × 8 m.
  - **Many varieties with different resistance.** The DI gradient comes largely from variety resistance, the same genotype-driven gradient as Mandal, although here every plot was inoculated.
- **Inoculation, a technique worth noting:**
  - *Pst* urediniospores were multiplied on about 800 m² of wheat in Chongqing and vacuum-collected over winter (> 500 g).
  - The field was **sprinkler-irrigated, then sprayed with spore suspension by UAV** (4.5 m altitude, 5 m/s, 60 L/h, three passes), without a plastic cover.
  - Dew persisted until the next morning.
- **DI:** GB/T 15795-2011, 3 points per plot, 100–200 leaves per point, severity grades 1/5/10/20/40/60/80/100%. 6 survey dates.
- **Sensors:** M300 with a RedEdge-MX Dual (10 bands, 444–842 nm) at 50 m (3.5 cm GSD) and a DJI H20 RGB (zoom 0.7 cm, wide 1.6 cm). 7 flights, 23 April to 17 May, 11:00–13:00. CRP + DLS calibration.
  - Inputs used: RGB resampled to 1.8 cm, MS to 3.6 cm, and **13 VIs** (5 published + 8 of the authors' own, chosen by correlating *plot means* with DI using their 2023 method).
- **Labels:** soil = 0, wheat = DI scaled to 0.1–1. Every pixel of a plot gets the plot DI.
- **Split:** non-overlapping 512 × 512 tiles were divided into train, validation and test (the proportions are not stated), then re-cropped to 256 × 256 with 50% overlap, giving 16,137 pairs.
- **Network:** three HRNet-W48 encoders (no weight sharing), MIM loss at stages 3–4, concatenation fusion, OCRNet decoder. Loss = BCE + IoU (soil vs wheat) + MSE (DI) + MI.

**Results.**
- **Classification fails at fine grades.** OCRNet mIoU was 0.76 (3 classes) → 0.61 (4) → 0.49 (5) → **0.28 (9 classes)**. The authors argue that DI grades differ in *quantity, not quality*, so regression suits the task better than classification.
- **Results by modality (R²; RMSE at DI ≤ 10):**

| Inputs | R² | RMSE, DI ≤ 10 |
|---|---|---|
| RGB | 0.67 | 8.3 |
| MS | 0.59 | 8.1 |
| VI | 0.69 | 7.1 |
| RGB+MS | 0.75 | 7.0 |
| RGB+VI | 0.79 | 5.6 |
| MS+VI | 0.75 | 5.5 |
| All three | **0.80** | **5.5** (overall RMSE 11.5) |

- **The raw MS bands did worse than VIs computed from the same MS bands.** The network did not learn the band ratios by itself. This is the cleanest evidence that hand-crafted features help a deep network on this task.
- **MIM gain is small:** 0.79 → 0.80 with all three inputs, 0.71 → 0.75 for RGB+MS.
- **Other networks** (R²): DeepLabv3+ 0.58, U-Net 0.64, SegFormer 0.69, MGTNet 0.74, MCMINet 0.78, DCTNet 0.78, HRNet 0.75, OCRNet 0.79.
- **Early detection:** a DI threshold of 2 gave OA 79.4% for plots with 0.01 ≤ DI < 5 and 89.1% for 5 ≤ DI < 10. The economic threshold is DI ≈ 2–3.
- **The authors' own limitations:** one region; poorer than their own hyperspectral study (Deng 2023b); suggest adding hyperspectral, thermal and weather inputs.

**Validity problems, sharper than the entry above.**
1. **The plot-level scatter uses n = 14,559 plot averages.** That is close to *all* plot-dates (2,480 plots × 6 dates = 14,880). Most plots therefore have tiles in the test set *and* in training. Combined with 50%-overlap re-cropping inside each split, the "test" R² is essentially spatial interpolation within plots.
2. **The 8 custom VIs were chosen using all plots' DI** before the split. That is selection leakage into the VI input itself.
3. **Variety resistance creates the gradient.** The model may partly learn variety appearance.

**What to take into v3.**
1. **Task B (classes) vs Task C (regression).** Deng's 9-class collapse supports keeping Task B coarse (3 classes) and treating fine severity as regression (Task C). That matches your current split.
2. **Feed DSFs or VIs into the networks.** "MS < VI from the same MS" is the citation for giving DT-EDNet and the CNNs hand-crafted feature inputs (pseudo-images of DSFs), not raw bands only.
3. **The UAV inoculation method** (irrigate, then UAV-spray spores, no cover) is a scalable alternative if hand-spraying 36 plots is hard. For *A. candida* you would need a much larger zoospore or sporangial suspension. Note it as a fallback only.
4. **Report an early-detection operating point** the way Deng does. Fix a threshold on training plots, then report accuracy on test plots within low-severity bins (PDI < 5, 5–10). That converts Task C regression into a decision-relevant number.
5. **Do not compare your plot-grouped R² with RustQNet's 0.80** without saying their split is tile-level. Your number will be lower and more honest.

## + Entry 54, Abdulridha et al. 2023: full methods, results and discussion read

**Design details that change the critique.**
- **Blocks:** blocks 2, 3 and 6 were inoculated (*Pgt* race TPMKC, urediniospores in light mineral oil sprayed on **spreader rows** of Morocco and Baart). Blocks 1, 4 and 5 got fungicide (Tilt at stem elongation, Folicur at heading).
  - Inoculated and protected blocks alternate. Each block holds 150 genotypes (120 RILs from Linkert × Forefront plus MN cultivars) in four sub-blocks separated by spreader rows.
  - The spreader rows exist **only in inoculated blocks**, so canopy structure and neighbouring rows differ by treatment as well as the fungicide.
- **Classes use the coefficient of infection, not % severity.** CI = Cobb severity × infection-response value: class 1 = CI 1–15, class 2 = 16–34, class 3 = 35–70.
  - Ratings were made three times between watery-ripe and hard dough. The image date is **a single late-season flight**.
  - So "mild" means mild late in the season, not early infection.
- **Imaging:**
  - Resonon Pika II (400–900 nm, 240 bands, 2.1 nm) on an M600 Pro, gimbal-stabilised, at 20 m altitude and 4 m/s, giving 3 cm pixels with an 8 m swath.
  - **12 fibreboard reference panels,** with a panel captured at least every 90 s. Each image line was corrected by single-spectrum calibration to the nearest-in-time panel.
  - Georectified with GNSS/IMU and a 1 m DEM. 40 images stitched.
- **Sample unit:** a manually extracted "spectrum" of 30–35 pixels. **700 samples per class**, i.e. several samples per plot. Savitzky–Golay smoothing (window 11, order 2).
- **Validation:** a **70/30 random split of samples, repeated 10 times.** K-fold CV was used only inside band selection (chi-square, ANOVA-F, then RF importance).
  - With several samples per 1 m² plot, train and test share plots. This is pseudo-replication, which is worse than the "random k-fold" I wrote above.

**Results in more detail.**
- **Spectra:**
  - Visible reflectance did not differ between healthy and classes 1–2. Only class 3 rose in green, red and red edge (to 710 nm).
  - NIR was about 25% (healthy) against about 20% (class 3).
  - The disease ratio (diseased ÷ healthy) peaked at about 1.2 at 690–730 nm.
- **Classification (RFC best):**
  - Overall OA 85% for 4 classes.
  - **Mild class 1: 76% (RFC), 69% (DTC). Class 2: 97%.** Binary: 88%.
  - VIs alone: OA 76%.
- **Best bands per class (RF importance):**
  - Class 1: 811, 690, 764, 774, 740, 682 nm
  - Class 2: 762, 750, **405, 421, 409, 415** nm. The violet bands sit at the noisy sensor edge, which is suspicious.
  - Class 3: 861, 715, 776, 711, 760, 783 nm
  - Binary: 818, 612, 760, 725, 497, 707 nm
- **Best VIs:** GNDVI (top in every class), PRI, RARSc, Chl-green, RVSI, NPQI, SIPI.

**What to take into v3.**
1. **Your methods paragraph contrasting with Abdulridha** is now stronger. Say: (a) their healthy class = fungicide blocks *and* blocks without spreader rows; (b) one late-season date; (c) samples from the same plot in train and test. Your design answers all three: mock-inoculated and unsprayed controls in the same blocks, 10–14 dates, plot-grouped CV.
2. **Panel protocol.** Their 12 panels, one in frame every ≤ 90 s, with nearest-in-time correction, is a good published standard for pushbroom hyperspectral. Check your hyperspectral SOP: at least one panel visible per flight line, or a downwelling irradiance log. Cite this paper for it.
3. **Edge bands.** Their class-2 selection of 405–421 nm shows that RF importance can latch onto noisy sensor edges. Trim the first and last ~10 nm of your hyperspectral cube before SHAP-CARS or band search, and state the trimmed range.

## + Entry 55, Zhang J. et al. 2014a: full methods, results and discussion read

**Corrections to the entry above.**
- **Study area:** suburban Beijing (Tongzhou, Shunyi and Daxing counties, around 39.8 °N 116.7 °E), *not* Guanzhong.
- **Weather inputs:** 21 CMA stations. Temperature, humidity, precipitation and radiation were averaged in **10-day blocks from 1 April to 10 May** (S1–S4, tillering to jointing), then kriged (or IDW if non-normal) to a 30 m grid.
- **Imagery** was restricted to dates **no later than jointing**, because fungicide is applied at jointing. The model is a *forecast* made before the spray decision, not a detector.
- **Field data:**
  - 90 / 29 / 32 survey sites in 2010 / 2011 / 2012. Each site is a continuous wheat patch of radius ≥ 15 m, surveyed at grain filling.
  - 2010 was an outbreak year (34% of sites infected); 2011 slight and 2012 nearly absent (< 10%).
- **Selection:** a t-test between infected and healthy sites (p < 0.05), then removal of one of each pair with r > 0.8.
  - Six variables kept: red reflectance at jointing, LST at jointing, Precip_S2, Temp_S4, Rad_S4 and Hum_S4.
  - Temperature, radiation, humidity and LST had the largest standardised coefficients.

**Results in more detail.**
- Integrated model (weather + remote sensing): best OA **78% at a 20% probability cut-off**, with 17% commission and 6% omission (2010 hold-out).
- Weather-only model: best OA 69% at a 55% cut-off, with 14% commission and 17% omission.
- **In 2011–12 (low disease):** commission 9–14%, omission 0–3%. **The authors themselves say the remote-sensing benefit was "insignificant" in low-prevalence years.**
- The authors recommend adding **cultivar susceptibility and spore concentration** (spore traps or wireless sensor networks) as predictors.

**What to take into v3 (refines the entry above).**
1. The point in the entry above stands and is now precise. Weather helped because 21 stations × 3 years gave **spatial and between-year variation**. In your single trial it is constant across plots on any date. Keep it out of the plot-level models, which is already your decision.
2. **Cut-off selection.** Zhang shows a cut-off curve (OA, omission and commission against threshold) and picks the threshold on the calibration year. For your Task A/B binary outputs, report the same curve, with the threshold fixed on training plots. It is a reviewer-friendly addition for an "early warning" framing.
3. **Low-prevalence years.** The gain from remote sensing shrank when there was little disease. This is a citation for the honest caveat that accuracy depends on prevalence. Your field has 3/4 of plots inoculated; a farmer's field will not. Report balanced accuracy, macro-F1 and PR-AUC, not only OA.
4. **Cultivar susceptibility as a predictor.** Zhang recommends it, and you have the 4 varieties (V1–V3 plus healthy-check variety status). Entering variety as a fixed effect in the ANCOVA, and *not* as a model feature for detection, is the cleanest compromise. The confound note under Mandal 2022/2023 explains why it should not be a detection feature.

## + Entry 56, Maimaitijiang et al. 2020: full methods, results and discussion read

**Design and processing details worth copying.**
- **One flight:** 20 July 2017 at pod set (R3), 30 m altitude, 6 m/s, 90/85% overlap, 11:00–14:00.
  - 950 yield plots of 12–14 m² (two rows each), 3 genotypes × irrigated/rainfed. Irrigation had **no** yield effect.
- **Sensors on a custom S1000+:**
  - Parrot Sequoia MS (550/660/735/790 nm, with sunshine sensor)
  - **Two Mapir Survey2 RGB cameras, nadir and 45°,** for stereo SfM
  - A Mapir NDVI camera
  - FLIR Vue Pro R 640 thermal
  - 18 RTK-surveyed GCPs
- **Thermal calibration chain** (a good SOP for your thermal camera):
  1. Warm the camera up for 15–20 min, with automatic NUC on.
  2. Take one radiometric JPEG and one 14-bit TIFF of a blackbody (Everest Model 1000, ±0.3 °C).
  3. In FLIR Tools, enter air temperature and RH from the on-farm weather station, plus emissivity and distance. Fit a linear DN → °C model.
  4. Correct this with a second linear model against **ground targets** (8 wooden boards and 6 grey panels) measured with a handheld FLIR TG167, itself bias-checked against the blackbody.
- **Canopy height:** DSM (R3 flight) minus a bare-earth DEM from a **pre-emergence flight**, validated against 144 stick measurements.
- **Masks:** SVM soil/weed/crop mask (OA 97.4%, κ 0.96), applied to *every* layer before zonal means.
- **Features:**
  - 21 spectral (4 bands + 17 VIs)
  - 2 structural (CH, vegetation fraction)
  - 1 thermal (NRCT, with field-wide T_min and T_max)
  - 48 texture (8 GLCM metrics × G, R, RE, NIR, CH and NRCT)
- **Validation:** a single **70/30 random split of plots.** ANOVA on predictions by genotype. Global Moran's I on residuals with two spatial-weight definitions (inverse distance, contiguity edges + corners).

**Results in more detail (test R²).**

| Feature set | R² across models | Best |
|---|---|---|
| Spectral only | 0.46–0.52 | |
| Structure only | 0.40–0.42 | |
| Thermal only | 0.17–0.26 | |
| Spectral + structure | 0.52–0.57 | |
| Spectral + structure + thermal | 0.52–0.63 | |
| **Texture alone (48 features)** | 0.60–0.67 | |
| All 72 features | 0.65–0.72 | DNN-F2 0.720 (RMSE 15.9%) |

- **DNNs won only when there were more than ~21 input features.** With few features, SVR and RF were as good or better. Even with all features the DNN gain was small, which the authors attribute to n = 950 being small for deep learning.
- **DNN-F2 > DNN-F1** in every multi-modal case.
- **Saturation:** all models under-predicted yields above ~4,500 kg/ha (all from the tall, dense AG3432); the DNNs did so less.
- **Moran's I of residuals:**
  - Single-sensor models: about 0.3–0.5 (strong clustering).
  - Fusing everything: 0.03–0.15.
  - Only DNN-F2 with all features was non-significant under inverse-distance weights (I = 0.028, p = 0.39). Under contiguity weights it was still significant (0.045, p = 0.007).
  - **So even the best model left spatially clustered errors.** A random plot split in a spatially autocorrelated field gives optimistic test scores.
- **Odd result:** per-genotype R² (DNN-F2 0.82–0.85) was *higher* than the pooled R² (0.72). Within-genotype variance is smaller, so this is unexpected. It suggests per-genotype metrics were computed on a different set (perhaps including training plots). Don't quote it.

**What to take into v3.**
1. **Sample size for DNN-F1/F2.** You have 48 plots × about 10–14 dates (and subplots). Maimaitijiang's DNNs needed more than 21 features *and* 950 samples to edge past RF/SVR, and only by about 0.03–0.05 R². Present DNN-F1/F2 as **comparators**, with RF/SVR/PLSR as baselines, and expect parity. Pre-register that a DNN "win" smaller than the fold-to-fold SD is not a win.
2. **Moran's I done properly for your layout.** Use **queen contiguity** weights on the 48-plot grid. Compute I on the out-of-fold residuals of *all* plots from the GroupKFold CV, per date, not only on the 15 test plots (too few for power). Report I and the permutation p-value. A significant I means fold assignment should become spatial blocks; it is also a check on the healthy-block confound.
3. **Thermal SOP.** Copy the warm-up + NUC + blackbody + ground-target chain. If no blackbody is available, use at least 2–3 ground targets of different temperatures (wet soil, dry soil, a black panel) measured with a calibrated handheld IR thermometer during each flight, and the AWS air temperature and RH for the atmospheric correction. This matches your plan to use weather for the thermal CTD/CTR.
4. **The texture finding.** Multi-sensor texture alone (0.60–0.67) beat spectral + structure + thermal (0.52–0.63). That supports keeping GLCM texture from **every** sensor layer (RGB, MS bands, thermal, CHM) in your feature pool, not only from RGB.
5. **CHM needs a bare-soil flight.** If canopy height or volume is a feature (it was dropped with LAI in the final deck), you need a pre-emergence or post-sowing DEM flight. Otherwise, document that structure features are excluded.

## + Entry 57, Nguyen et al. 2023: full methods, results and discussion read

**Design details.**
- **Field:** 700 plots (35 × 20 grid, 1.2 × 5 m, 7 rows each) of spring wheat, sown 19 June 2021 and harvested 16 December.
  - Described as three cycle-length groups, but the plots are breeding genotypes whose identity is proprietary.
  - **No fungicide anywhere;** infection was natural.
- **UAV:** DJI P4 Multispectral (5 bands, irradiance sensor) at **20 m, giving 1.04 cm GSD**. Two missions were needed per date to cover the field.
  - Six dates: 30 Aug (40 DAS, tillering), 24 Sep (65), 5 Oct (77), 7 Oct (79), 26 Oct (98) and 17 Nov (121, flowering).
- **One annotation, on 15 November,** by visual plot scoring: 592 of 700 plots labelled as **106 healthy, 430 mild and 56 severe.** The yield of all 700 plots was harvested.
- **Features per date:**
  - 5 bands, 43 VIs, and **360 GLCM features** (6 metrics × 4 angles × 3 distances (1, 3, 5) × 5 bands).
  - Over 6 dates: 2,448 features, reduced by PCA to 10 components (91% of variance).
- **Pipeline:** scaler (standard or min-max) → PCA/kernel-PCA → SVM, RF or MLP. GridSearch with ≥ 5-fold inner CV and class weights. The 3D-CNN used 5 × 5 × 3 kernels, elastic net, dropout, and augmentation by random crops inside each plot (oversampling the healthy and severe classes).
- **Split:** random by plot, 60/20/20 for the CNN (the map shows 80/20: 473 train, 119 test).

**Results in more detail.**
- **3D-CNN OA by date:** 60% (40 DAS), 57/61/50% (65–80 DAS), 71% and 77% (100–120 DAS).
- **All dates fused:** SVM 65%, RF 71%, MLP 77%, 3D-CNN 79% (F1 0.79).
- **The "60% at 40 DAS" is below the majority-class baseline.** Mild is 430/592 = **72.6%**, so a model that predicts "mild" for every plot beats 60% OA. Only F1 (3D-CNN 0.55 in October → 0.77 in November) is meaningful here. The authors do not make this comparison.
- **Severe-plot detection (SVM, test set):** 4/11 at 40 DAS → 6/11 at 121 DAS. **Eleven test plots** in total.
- **Spectra:** raw bands could not separate healthy from mild on any date. Severe plots separated in red edge and NIR from 98 DAS.
- **Texture:** GLCM contrast at d = 5 px (≈ 5 cm, one plant at tillering) and 135° loaded most on the PCs at early dates. CRI2 and SAVI2 loaded most at later dates.
- **Yield:** healthy vs mild was **not** different (p = 0.28). Severe lost 564 kg/ha (95% CI 376–751).
- **The authors' own caveats:**
  - **Flowering confused greenness loss** (spike emergence vs disease), the same problem as mustard flowering.
  - New green leaves on top hid symptoms on lower leaves.
  - The two missions per date had **different resolutions**, which hurt texture and CNN features (e.g. 5 vs 7 October).

**Corrections to the entry above.**
- The pipeline used standard *or* min-max scaling inside a grid search. It does not specifically support a per-date z-score. Cite it only loosely for S23. The better citations for the per-date standardisation are the healthy-reference normalisation papers (Lv 2023, Zhang J. 2012).
- The claim "60–80% accuracy" should carry the majority-baseline caveat.

**What to take into v3.**
1. **Always report the majority-class baseline and balanced accuracy** next to OA for Tasks A/B. Your class sizes (12 healthy vs 36 inoculated plots, and severity classes that shift over dates) make OA misleading in the same way.
2. **Flowering.** Nguyen's own discussion makes the case for your flower handling: mask the flower pixels or use flower-robust indices, and analyse pre-flowering and flowering windows separately (A3 in the deck review). Cite it for that.
3. **One flight mission per date at one fixed altitude and GSD.** If your field needs two batteries, keep altitude, speed and overlap identical, and resample every date to one common GSD before computing texture.
4. **Repeated ground truth per date.** Nguyen's limitations ask for longitudinal ground truth. Your per-date PDI scoring is exactly that, so cite it as the improvement.

## + Entry 58, Terentev et al. 2023: full methods, results and discussion read

**Corrections to the entry above.**
1. **Validation is better than I assumed.** There were **two independent repetitions** (a week apart, identical conditions). Each SVM was trained and tested on one repetition and then **evaluated on the other**. That is a cross-experiment test, not a within-pot split.
2. **"97–100% from 4 DAI" is pooled over DAI 4–7.**
   - The sample unit is an *image of 10 detached first leaves* (12 images per class per day, DAI 4–7, so 960 leaves per repetition).
   - Table 2 reports one accuracy for all four days together. **No per-DAI accuracy is given,** and DAI 7 is at the end of the ~7-day latent period, when pustules start.
   - So the paper shows separability over DAI 4–7, not specifically at DAI 4.
3. **Controls may not have had the humid chamber.** The inoculated seedlings went into a dark chamber at 100% RH for 10–12 h. The text does not say that controls did. If they did not, treatment is confounded with that stress (exactly why your v3 mock inoculation exists).
4. **The RH remark in "Use" above is withdrawn.** Pandey et al. 2013 show that 80–90% RH for 72 h at 18–20 °C is a working *A. candida* protocol (corrected in S5 and in `review_of_final_ppt.md`). Terentev's 100% RH for 10–12 h is a *P. triticina* protocol and is not a target for white rust.

**Measurement and model details.**
- **Imaging:**
  - Cubert Ultris 20 snapshot camera, 450–850 nm, 100 channels at 4 nm, 410 × 410 pixels.
  - Two 500 W halogen lamps at 45°, camera 0.5 m above leaves on a white background.
  - Leaves cut at noon and imaged at once.
  - Plant pixels separated by threshold, then an NDVI shadow filter.
- **Feature sets and evaluation accuracy on the other repetition (OA / κ):**
  - Per-channel mean reflectance, linear SVM: **98% / 0.97** in both directions
  - Per-channel GLCM texture: 95–97%
  - VIs: 94% / 0.88
  - Mean + texture: 93–98%, no better than mean alone
- **Band selection:** linear-SVM weights from the two repetitions, combined by weighting each with its evaluation κ. 11 bands (502, 466, 598, 718, 534, 766, 694, 650, 866, 602, 858 nm) gave 97–100%; all 104 bands gave 95–99%.
- **Pigments:**
  - PSSR-type ratios from the images (Chl a = R800/R675, Chl b = R800/R650, carotenoids = R800/R500) followed the acetone-extract measurements: chlorophyll a and b and carotenoids fell from DAI 4.
  - **GC-MS metabolomics** showed big early changes (GABA and alanine up, carbohydrates down, phenolics up). Most of these compounds absorb in the UV or SWIR (1100–2500 nm), so they **cannot be seen in VIS-NIR.**
- **CNNs were not used:** pixel distributions did not differ visually before DAI 7, and the camera resolution was low.

**What to take into v3.**
1. **Copy the cross-repetition design for the net-house pots.** Grow two batches a week apart (or two benches as blocks), train on one and evaluate on the other. It is cheap and gives you an external test inside Objective 3.
2. **Report pre-symptomatic accuracy per DAI.** Pooling DAI 4–7 hides when the signal appears. Your S39 already says "earliest detectable DAI with CIs". Cite Terentev as the example of why pooling misleads.
3. **Pigment ratios as an independent check.** PSSR-Chl a/b and carotenoid ratios from the hyperspectral cube, compared with your SPAD/Dualex or extract values per DAI, form a physiological check analogous to Tian 2021's. Do it on the tagged leaves.
4. **SWIR limitation.** Your UAV hyperspectral likely covers about 400–1000 nm, so stress metabolites in SWIR are out of reach. Write that as a stated limitation in Objective 3.

## + Entry 59, Zhang X., Vinatzer & Li 2024: full methods, results and discussion read

**Corrections to the entry above.**
1. **The headline accuracies are close to chance.**
   - Leaf-level, full-spectrum binary (inoculated vs uninoculated, all dates): VISNIR accuracy **0.61 ± 0.05**, F1 0.47; SWIR 0.57 ± 0.10, F1 0.45.
   - Early stage (1–3 DAI), best model LDA: 0.55 VISNIR, 0.64 SWIR. The authors say the CV performance "was not high, which means the model was not able to generalize".
   - So "pre-symptomatic detection is possible" rests on **LDA score plots of all the data**, not on held-out accuracy.
2. **The LDA plots are not evidence.** Each stage has 36–92 leaf spectra against 298 VISNIR bands (p ≫ n). A supervised LDA fitted on all the data will separate almost any labelled groups.
   - The "separation 2 h after inoculation" and the "no difference before inoculation" both come from these plots.
   - Treat 2 hai as a plausible water-soaking hypothesis (1400 nm), not a demonstrated detection.
3. **The multi-class set-up dilutes accuracy.** Each stage dataset has treatment × day classes: 4 classes at the beginning, 6 early, 4 mid, 4 late. That is why the stage accuracies look low, and also why they are hard to interpret.
4. **The "26–37% gain from VIs" is in the supplement only** (Table S3), with no numbers in the main text. 14 VIs against ~100 samples is a better p/n ratio, which plausibly explains most of the gain.
5. **CV details:**
   - The text first says 10-fold CV with a 60:20:20 split. Leaf-level models were actually run with stratified 3-fold CV repeated 3×; pixel-level models with 10-fold.
   - Folds are random over leaves. There were 1–6 leaves per unit per day and only 4–5 units per treatment, laid out in contiguous blocks (units 1, 2, 5, 6 vs 3, 4, 7, 8; then 1–5 vs 6–10). Same-unit and same-image leaves therefore sit in train and test together.
6. **"Accuracy tracks bacterial load (r = 0.96, P = 0.04)" uses n = 4 stage means.** Both rise with time, so the correlation adds nothing.
7. **Pixel-level results (7 DAI, 9 classes, RF 0.63 VISNIR)** use 72 hand-picked pixels per class from 72 leaves, with pixels of one leaf in several folds. Bacterial spots vs abiotic spots separated well (only 22% confusion at the edge). That is a useful look-alike test, but only at 7 DAI.
8. **Detached-leaf models failed on whole living plants**: many healthy pixels were called bacterial spots. The authors blame leaf angle and distance.
9. **Background:** VISNIR spectra on a white tile vs black cloth separated clearly. Thin leaf edges let background light through and caused most pixel confusions. SWIR was unaffected.
10. **Both groups were sprayed with water and bagged** for 24 h before and 24 h after inoculation. With the MgSO₄ + Silwet mock dip, handling was fully balanced.

**What to take into v3.**
1. **Never use a supervised projection (LDA, PLS-DA) of the full data set as a detection figure.** Fit it on training folds and plot the held-out scores. Report balanced accuracy against chance with a CI for every DAI (your S39).
2. **Group CV by experimental unit** (plot or pot), never by leaf or pixel. Zhang's design is the counter-example: clustered treatment units and leaf-level folds.
3. **Do not correlate per-stage accuracy with per-stage pathogen load or severity.** Both are monotonic in time. If you want that link, model it per plot (accuracy or score vs scored severity at a fixed DAI).
4. **Train on the data type you deploy.** Their detached-leaf-to-plant transfer failed. For you, leaf-clip or benchtop spectra can explain mechanism, but the UAV model must be trained on UAV pixels and plots.
5. **Background under a mustard canopy matters.** Early on, soil shows between rows, and thin leaf margins transmit background. Use a vegetation mask with an NDVI threshold, check how sensitive results are to it, and report the threshold.
6. **Mechanism differs.** Their 1400 nm water-soaking signal is SWIR and specific to *Xanthomonas*. *A. candida* enters through stomata via zoospores and causes no water soaking, and your sensors stop at about 1000 nm. Do not cite this paper for an expected early band.
7. **Copy their pathogen-load validation** in spirit: for confirmation leaves, use a qPCR or microscopy score rather than only visual symptoms (S13).

## + Entry 60, Yu H. et al. 2025: full methods, results and discussion read

**Corrections and additions to the entry above.**
1. **The task is classifying days since inoculation, not detection.**
   - Classes are Heal (pre-inoculation plus all CK and SDG samples), DAI 1, 2, 3, 4, 5, and SIS (DAI 6–7).
   - Every DAI class comes from the infected chamber only, so the classes are fully aliased with *chamber × date*.
   - The paper reports "1080 spectra (Heal : DAI 1/2/3/4/5 : SIS = 240 : 120 : 240)", which sums to 600, so the class counts cannot be checked.
2. **The 94.2% comes from gas-exchange inputs, not from spectra.** From Table 1 (MMCG-MHA):
   - Full spectrum: < 50%
   - Best selected bands alone: ≈ 73–76%
   - Bands + 8 LI-6800/fluorometer parameters: 83–94%
   - With bands + physiology, GRU alone reached 76–83% and CNN alone 70–79%.
   - So the gain comes from contact physiology measured on the same leaf. A UAV cannot deliver that.
3. **Leakage at several steps.**
   - Outlier removal (MC-PLS, IQR) used the whole data set.
   - The 8 physiology inputs were chosen by Pearson correlation with ShB on the whole data set (Fig. 5).
   - Three of the 8 (Y(II), RHsfc, ETR) did *not* differ in ANOVA, yet they were kept.
   - Then a random 2/3–1/3 split plus 10-fold CV over repeated measurements of the same pots and leaves.
4. **Outcome-based exclusion.** Four plants whose lesions appeared "too early" (DAI 4) or "too late" (DAI 6) were dropped, so the DAI labels are cleaner than biology. Taking a dozen plants out of a ~40-plant infected group because of their symptom timing is selection on the outcome.
5. **GASF and GRU are applied to a vector of selected bands plus physiology values.** It is not a time series, so the claim that the GRU branch learns "temporal features" is wrong. The GRU is reading the feature order.
6. **The mock group is a real strength, but n = 1 chamber per group.** CK and SDG did not differ on any physiological variable (Tukey). Control and mock reflectance *rose* slightly over time while infected reflectance fell. That shows chamber and time drift exist, and with one chamber each they cannot be separated from treatment.
7. **Spectra and gas exchange were taken next to the inoculated agar block**: three points per leaf with the ASD leaf clip and the LI-6800 2 cm² chamber. That is a targeted lesion-site measurement, not a canopy measurement.
8. **Leaf–air temperature (Ti − Ta from the LI-6800) changed only slightly, and only late.** This is the one variable related to your thermal CTD. It moved after A, Ci and E did.
9. **Selected bands** (500–585 and 737–855 nm, with CARS picking 510–530 and 925–982 nm) are all VNIR and within reach of UAV sensors. Their stand-alone power was ~75% on a 7-class problem.

**What to take into v3.**
1. **Your S31 rule is right, and this paper is the evidence.** The "fusion gain" is contact physiology. The UAV analogue is thermal CTD/CTR plus MS/HS. Test the *increment* of thermal with the same grouped CV, the same folds and a paired comparison (S38). Do not quote 94% as a target.
2. **Use mock inoculation with replication.** Their CK vs SDG comparison is useful, but one chamber per group gives zero replication of the treatment. In your net-house, put pots of all three groups (healthy, mock, inoculated) on *each* bench, so that bench is a block.
3. **Never drop plants because symptoms came early or late.** Keep them and report the latent-period spread. That spread is information (early detection should be per plant, not per calendar DAI).
4. **Feature screening (correlation, band selection, outlier removal) goes inside the CV loop** (S36, S38).
5. **Do not frame Objective 3 as "classify DAI".** Inoculated vs healthy at each DAI, with grouped CV and CIs, answers the earliest-detection question. DAI-class confusion matrices confuse time with infection.

## + Entry 61, Zhu H. et al. 2017: full methods, results and discussion read

**Corrections to the entry above.**
1. **"Spectra plus texture beat either alone" is not what the tables show.**
   - Best prediction-set accuracy: **spectra only (8 SPA bands): 98.33%** (ELM), 96.67% (BPNN).
   - Texture only (32 GLCM variables): 93.33% (BPNN).
   - **Fusion: 96.67%** (LS-SVM), 95.00% (BPNN).
   - Fusion raised the *worst* models (PLS-DA 75% → 81.7%) but lowered the best. The authors admit this ("the highest classification rate was not improved but lowered").
   - So the paper does **not** support fusion as a gain for the best classifier.
2. **The prediction set is small and the accuracy steps are coarse.** There are 60 leaves (30 healthy, 10 each at 2, 4 and 6 DPI), so each infected class moves in 10% steps and 98.33% = 1 error.
   - The split is systematic: every third sample in sequence. There is one leaf per plant, so leaves are independent, which is good.
3. **Hyperparameters were probably tuned on the prediction set.** ELM nodes were searched 1–120, BPNN neurons 3–10, and RF trees 50–200, with the "optimal" value chosen by the reported success rate. Only LS-SVM states LOO on calibration.
4. **Controls were not mock-inoculated.** Inoculation was mechanical: leaves were rubbed with fine sand as an abrasive plus PBS with ground infected tissue. Controls had no rubbing and no buffer.
   - **The inoculated and control plants were in different growth chambers** (same 24 °C, 90% RH).
   - So the "48 h detection" is confounded with *wounding* and with *chamber*.
5. **ROIs were biased toward the target.** About 900 pixels were hand-drawn per leaf. For inoculated leaves "the ROIs were located in the symptom areas", i.e. on the rubbed patch, even at 2 DPI. For healthy leaves the ROI was in "corresponding areas".
6. **Healthy leaves are pooled across dates** (90 healthy vs 30 per DPI), so the healthy class mixes three sampling dates while each DPI class has one.
7. **Timeline:** visible symptoms on inoculated leaves at 5 DPI, systemic mosaic at 11 DPI. Selected bands: 460, 639, 697, 719, 750, 875, 938, 972 nm (red edge plus the water bands near 970 nm).
8. **Minor:** the methods call the samples "rape leaves" (a copy-paste error), and the abstract says "data fusion manifested better results", which Table 3 does not support for the best models.

**What to take into v3.**
1. **Cite Zhu 2017 for SPA plus leaf-scale GLCM texture, not for a fusion gain.** If you report TF/TTFI fusion (S29), test it against spectra-only with the same folds and a paired test, and expect that fusion may not help. That is a legitimate result.
2. **Wounding is a confound in mechanical inoculation.** Your *A. candida* zoospore spray does not wound, which is an advantage. Your mock still needs the same water + surfactant + cover (S13 and entry 59).
3. **No hand-placed ROIs on inoculated areas.** Use the whole-plot vegetation mask, or a pre-registered fixed sub-plot, chosen without seeing the treatment.
4. **Balance time in the healthy class.** Compare healthy and inoculated at the *same* DAI, not a pooled healthy class against date-specific infected classes.
5. **Tune hyperparameters only inside training folds** (nested CV, S38). Then a single test split cannot be "optimal" by construction.
6. **Leaf-scale texture is not UAV texture.** At 0.1–0.3 mm per pixel GLCM sees lesions; at 1–3 cm GSD it sees canopy structure. Say so when citing.

## + Entry 62, Fei S. et al. 2023: full methods, results and discussion read

**Corrections and additions to the entry above.**
1. **Design:** 30 cultivars × 3 irrigation levels × 2 replicates = 180 plots of 8 × 1.4 m. **One flight date** (grain filling, 11:00–13:00, 30 m altitude) with an M210 carrying a RedEdge-MX and a Zenmuse XT2 (RGB + TIR).
2. **The splits are random over plots, repeated 80 times** (4:1 train/test).
   - Inside training: 5-fold outer CV for out-of-fold predictions and 10-fold inner CV for hyperparameters. That is a correct nested stacking scheme, but it **ignores cultivar and irrigation block.**
   - Each cultivar has 6 plots, so the same cultivar sits in train and test.
3. **The yield signal is largely the irrigation treatment.** Irrigation strongly separated yield, canopy temperature and crop height (all P < 0.001). TIR alone reached R² ≈ 0.60, mostly by telling the irrigation levels apart.
   - This is the yield-side version of your "healthy = fungicide block" risk: a sensor that separates the *treatment blocks* looks predictive.
4. **Numbers (mean of 400 test results):**
   - Best single-sensor model: RGB 0.606 (DNN), TIR 0.599 (RF), MS 0.509 (RF)
   - RGB + TIR: 0.670 (RF)
   - All three sensors: 0.670 (DNN); stacked ridge (StRR) 0.692
   - **Stacking added only ≈ 0.02–0.03 R²; fusion added up to 31% relative.**
   - Leave-one-sensor-out (Table S1): dropping MS barely changed RF or StRR. The authors conclude **RGB + TIR is enough.**
5. **Two useful diagnostics.**
   - (a) The **same splits for every model and data source**, which makes the comparisons paired.
   - (b) **VIF of out-of-fold predictions:** between sensors VIF < 5 (they complement each other), between ML models VIF > 10 (they are redundant). That is why stacking models gained little and fusing sensors gained more.
6. **Preprocessing details.**
   - Plot edges were trimmed in the shapefile. Plot means were taken over *all* pixels with **no vegetation mask**; the authors themselves blame MS's weakness on mixed soil pixels.
   - RGB VIs come from uncalibrated DN.
   - Thermal was calibrated by a linear DN-to-temperature fit on a blackboard measured with a handheld thermometer. The paper states the XT2 has "5 °C thermal sensitivity", which is a typo for ≤ 50 mK NETD.
   - Crop height comes from a bare-soil DEM (October) subtracted from an April DSM, R² = 0.84 against field height.

**What to take into v3.**
1. **Keep using this paper for stacking**, but cite the realistic size of the gain: ≈ 0.02 R² from stacking vs much more from adding a sensor.
2. **Adopt two of its analyses:**
   - (i) Run every model and fusion level on **identical grouped folds**, so comparisons are paired (S38).
   - (ii) Do a **leave-one-sensor-out ablation** plus the **correlation or VIF of out-of-fold predictions between sensors.** That directly answers your committee's "does thermal add anything?"
3. **Check the treatment-block confound for thermal.** If inoculated and protected (fungicide) plots differ in CT for reasons other than disease (different spray days, leaf wetness, block position), a thermal model can learn block identity.
   - Report CTD between mock and inoculated *within* block.
   - Test CT on plot-level residuals after taking out block and genotype.
4. **Use a vegetation mask** before taking plot means. Unlike Fei, mustard rows at early growth stages leave soil exposed, and soil heats up in thermal images.
5. **Thermal calibration:** your SOP (warm-up, NUC, blackbody or temperature-measured ground targets with a contact probe) is stronger than a single-board linear fit. State the NETD correctly (≤ 50 mK).

## + Entry 63, Blasch et al. 2023: full methods, results and discussion read

**Corrections to the entry above.**
1. **Fungicide was NOT randomised plot by plot.**
   - The 36 plots were laid out as **two side-by-side blocks**: a fungicide-treated block and a non-treated block, separated by a 4 m unplanted strip. Within each block, 6 varieties × 3 replicates were randomised.
   - So fungicide = block, exactly the "healthy = fungicide block" structure of your design. I had this backwards. The synthesis checklist item is fixed above.
2. **Protection failed early.** Natural yellow rust arrived from earlier-sown farmers' fields before the first spray (DAS 47). At DAS 46 every variety in the treated block was infected (DI_norm 0.03–0.10; Digelu 0.29). Sprays at DAS 47 and 61 brought this down to ≤ 0.03 by DAS 64.
   - Stem rust was inoculated (ULV spray plus syringe) with spreader rows of susceptible bulks in every plot.
3. **All RS–disease analyses are within the non-treated block, across 6 varieties.**
   - 18 plots are averaged to **n = 6 variety means**. The authors say this "meets the absolute minimum" for their tests.
   - All the r ≈ 0.9–0.99 and R²adj 0.8–0.97 values use n = 6, with features first screened at |r| > 0.8 and then regressed on the same 6 points. That inflates every reported R²adj.
   - Each correlation is effectively a ranking of varieties by resistance. That is the genotype–score confound (as in Mandal, entry 47): AUDPC vs yield gave r = −0.99 because the varieties were chosen to span the resistance range.
4. **Only two UAV flights** (DAS 60 booting and DAS 80 heading), with Sequoia G/R/RE/NIR at 5 cm, and **three scorings** (DAS 46, 64, 80).
   - The "four sampling dates" in the DAS 60–80 window are **linearly interpolated** for scores, UAV and satellite. The DAS 60 disease scores are interpolated, not observed.
   - Three SkySat and three Pléiades scenes.
5. **DAS 60 "early detection" rests on one variety.** At booting, only Digelu was clearly diseased (DI_norm 0.48 against 0.04–0.14 for the rest), and the authors admit the DAS 60 fit "depends on the highly susceptible Digelu".
   - So "G and R best at booting, NIR VIs at heading" is confounded with the overall severity level, not just with growth stage.
6. **The DI weight was tuned on the outcome.** The stem-rust weight wc (0–0.9) was chosen because 0.7, 0.6 and 0.5 "yielded more often strongest correlations" with the spectral features. That is circular.
7. **Satellite details:** Pléiades top-of-atmosphere reflectance was treated as bottom-of-atmosphere ("clear sky"), with Gram–Schmidt pan-sharpening to 0.5 m. SkySat came as a surface-reflectance product. Plot means used a 1 m buffer.
   - For the satellites, **only one SkySat AUC feature** correlated with AUDPC; Pléiades VI-AUCs were all non-significant.

**What to take into v3.**
1. **Re-cite Blasch as a block-design example, not a randomised one.** Its two-block layout with failed early protection is what your no-spray window and mock inoculation guard against. The honest within-design analysis (correlations within the non-treated block only) is also what you should report for the severity models (S38).
2. **Don't let n = 6 (or your number of genotypes) be the unit of a correlation.** Use plots (with genotype as a random effect) and report CIs. A genotype-level r of 0.99 is a resistance ranking.
3. **Interpolated ground truth is not ground truth.** Score on flight days (±1 day); where you can't, say so and exclude those dates from accuracy, rather than interpolating DI.
4. **Separate stage from severity.** If you claim stage-specific features (S26), show them on plots with *matched* severity across stages, or include severity × stage in the model.
5. **Satellite add-on:** this is more evidence that VHRS sees only the severe end. Pan-sharpened 0.5 m pixels on 5 × 5 m plots gave 1 significant feature out of 18.

## + Entry 64, Poblete et al. 2023: full methods, results and discussion read

**Corrections and nuances.**
1. **"Early" means SEV = 1, a visibly symptomatic tree** (0–4 canopy-symptom scale), not pre-symptomatic.
   - The three tasks are SEV 0 vs 1 ("early"), 0 vs ≤ 2 ("middle"), and 0 vs ≥ 1 ("all").
   - None of their numbers measure detection before symptoms.
2. **The "thermal added on both platforms" CWSI is always airborne.** Even for the satellite models it is airborne crown CWSI at 0.44 m added to WorldView bands; no satellite thermal sensor can provide it.
   - Gains when it is added to WorldView: Vd-olive early OA 0.72 → 0.78 (κ 0.45 → 0.56); Xf-olive early 0.61 → 0.63 (κ 0.22 → 0.26); **Xf-almond early: no gain** (OA 0.74 → 0.74).
3. **Thermal matters more as disease advances.** For Vd-olive, CWSI was only the 6th most important trait for early detection (importance 0.08) but the top trait for "all stages" (≈ 0.19).
   - The authors' explanation: xylem blockage lowers transpiration only once enough of the canopy is affected.
   - The early-stage leaders were **PRIn** (Vd-olive, Xf-almond) and **NPQI** (Xf-olive), both narrow-band hyperspectral indices.
4. **Even the full hyperspectral + thermal benchmark is modest for early Xf-olive:** OA 0.65, κ 0.29. Early Vd-olive with hyperspectral reached OA 0.84, κ 0.68.
5. **Validation:**
   - Tree-level, with a balanced random 70/30 split repeated 50 times and 10-fold CV with Bayesian tuning inside.
   - Trees from the same orchard sit in both train and test (no spatial grouping).
   - Tree counts are large (1,878–7,296 per site), which is a strength.
6. **Satellite–airborne disagreement was explained by the share of early-stage trees** (Fig. 10). Orchards with many SEV = 1 trees disagreed most; orchards dominated by SEV = 4 agreed. The authors therefore argue that the stage mix, more than spatial resolution, drives satellite error.
7. **Processing worth copying:**
   - **Pure sunlit-crown pixels** via Niblack/Sauvola thresholds, removing soil and shadow.
   - **Thermal vicarious calibration** against measured soil temperature.
   - **WorldView empirical-line correction** using Sentinel-2 L2A bare-soil targets.
   - **PRO4SAIL look-up table** (100,000 simulations) with SVR inversion for pigments, LAI and LIDF.

**What to take into v3.**
1. **Thermal is a hypothesis for white rust, not a given.** The best evidence for early thermal gains comes from **vascular** pathogens that cut transpiration. *A. candida* is a local biotroph with pustules on the leaf underside. Expect CTD effects to be weak before pustules break the epidermis, and test the thermal increment **per DAI** (S38). A null at DAI 2–5 would be biologically sensible, not a failure.
2. **Be precise about "early".** Report three separate claims: pre-symptomatic (DAI before first pustule, mock-controlled), first-symptom (PDI ≤ 5%), and established disease. Poblete's "early" is your second category.
3. **For the satellite add-on, copy Fig. 10.** Regress satellite-vs-UAV disagreement on the plot's severity class. It turns "satellite fails early" into a measured relation.
4. **Narrow-band indices that drove early detection (PRI ≈ 531/570, NPQI ≈ 415/435) need hyperspectral bands.** Check whether your hyperspectral sensor has usable SNR below 450 nm before promising NPQI. PRI is feasible if 531 and 570 nm are resolved.
5. **Sunlit-pixel masking:** for mustard, use a vegetation mask plus a brightness (NIR) threshold to drop shadowed leaves, then test sensitivity to that threshold.

## + Entry 65, Yuan L. et al. 2025: full methods, results and discussion read

**Corrections and additions to the entry above.**
1. **Tiny, single-date data set.**
   - 90 ground points (30 healthy, 30 mild, 30 severe), each **1 m²**, in **six fields chosen because they were diseased**.
   - One UAV flight (6 Sept 2022, RedEdge-M at 4 cm) and one SuperDove scene (3 m surface reflectance).
   - The authors say it covers **mid-to-late disease only**, with no early-stage data.
2. **The "spectral correction" is moment matching to the concurrent UAV image:** R′ = (R − mean_P) × sd_U / sd_P + mean_U per band.
   - It forces the Planet band distribution to match the UAV's over the same area. Correlations are unchanged; slopes move from 0.1–0.3 to 0.8–1.3.
   - **Consequence:** the correction *needs UAV statistics for the area being mapped*, and it shifts with the healthy/diseased mix of that area. As published, it does not enable "satellite without UAV" over new regions.
3. **Scale mismatch.**
   - A 1 m² ground point is smaller than one 3 m Planet pixel (9 m²).
   - The satellite images were "upsampled" to 0.3 m, which adds no information.
   - Satellite reflectance contrasts were only 5–15%, against 20–60% at UAV scale.
4. **Validation is optimistic.**
   - Random 5-fold CV over the 90 points.
   - The "consistent features" (5 bands, 16 VIs) were chosen by checking severity trends on the same labelled points.
   - The number of mRMR features (2–7) was picked from the peak of the CV accuracy curve, with no nesting.
   - The 87.8% cross-scale accuracy was computed on a "sample test dataset" whose separation from the UAV training points is not stated.
5. **Map-level agreement is the more honest number, and it is modest.**
   - Pixel agreement between corrected-Planet + UAV model and the UAV map: **78%** (binary) and **59%** (3-class).
   - A Planet-native model against the UAV map: 81% and 61%.
   - **So the cross-scale model was no better than simply training on the satellite.** Disagreement sat at field edges and in mixed mild/severe areas.
6. Planet's Green II (547–583 nm) was kept because it matches the RedEdge green band. ARI and CARI behaved inconsistently across scales and were dropped.

**What to take into v3 (satellite add-on).**
1. **Scale arithmetic first.** Your plots are about 5 × 3 m. LISS-IV (5.8 m) and Sentinel-2 (10 m) pixels are larger than a plot, and even PlanetScope (3 m) has fewer than two pure pixels per plot after edge buffers.
   - Frame the satellite step as **field- or block-level** (or as farmer-field monitoring outside the trial), not plot-level validation.
2. **Cross-calibrate with something independent of disease.** Fit the UAV-to-satellite band mapping on **healthy (mock) plots or pseudo-invariant targets** (bare soil, roads), not on whole-scene statistics. Then disease prevalence does not leak into the correction.
3. **Hold out space for transfer.** Train the UAV model on some blocks or fields and test the satellite transfer on others. Report map agreement (κ) alongside point accuracy, as Yuan did.
4. **Concurrent acquisitions.** Plan UAV flights on (or within ±1 day of) satellite overpass dates during DAI 10–25, when severity is high enough for satellites to see it (entries 63–65 agree).
5. **Cite honestly:** "UAV-trained model transfer to corrected PlanetScope reached 88% on 90 points, but map agreement with the UAV map was 78% (binary), no better than a satellite-native model."

## + Entry 66, Zhao H. et al. 2023: full methods, results and discussion read

**Corrections and nuances.**
1. **All separability numbers come from two hand-drawn regions.** One root-rot ROI and one healthy ROI were delineated on the UAV image and overlaid on the others: 584k vs 2.81M UAV pixels, but only **9 vs 36 Sentinel-2 pixels**. The JM/TD values and the CVR curve describe those two contiguous blocks, not the field.
2. **Why CVR peaks at 4 m: row-soil texture is averaged out.**
   - At 2.9 cm, healthy-area within-class variance is dominated by bare soil between rows. DVI SD was 0.135 at 2.9 cm vs 0.020 at 4 m, so CVR rose from 1.5 to **60.6**.
   - Beyond 4 m, pixels start mixing the two ROIs' edges (CVR 16.3 at 5 m, 8.7 at 10 m).
   - So the optimum reflects **row spacing and ROI size as much as patch size**.
3. **Simulated aggregation ≠ a real sensor, even with identical cameras.**
   - UAV upscaled to 0.2 m: **CVR 1.9**. The real 0.2 m manned-aircraft image (same Nikon D810 pair, same day): **CVR 21.1**.
   - The histograms differed clearly. Likely causes: different radiometric calibration (small panels vs tarps), illumination, and the optics' point-spread function.
   - This is the strongest evidence in your corpus that resampling alone misrepresents what a coarser sensor sees.
4. **Classification (unsupervised ISODATA; 5 × 200 random points; reference from field survey *and the UAV image itself*):**

   | Image | OA (%) | κ |
   |---|---|---|
   | UAV native | 86.8 | 0.691 |
   | UAV resampled to 4 m | 91.7 | 0.746 |
   | Manned aircraft native | 96.9 | 0.921 |
   | Manned aircraft resampled to 4 m | 97.1 | 0.922 |
   | Sentinel-2 | 88.3 | 0.661 |

   **For the manned-aircraft image, aggregation made no difference.** For UAV it helped mainly by removing soil-between-rows errors (root-rot user's accuracy at native resolution was 67.6%).
5. **Root rot is an extreme case:** infected plants die within days and look like soil. One field (25 ha), one date (6 July 2019). The best VI was the simple DVI (NIR − R).

**What to take into v3.**
1. **Use a vegetation mask (or aggregation) before plot means at mm–cm GSD.** Mustard row spacing (30–45 cm) creates exactly the soil-texture variance that crippled native UAV classification here. Report results with and without the mask.
2. **For your aggregation test (5.8, 10, 20 m), compute separability over all plots (plots as units), not two ROIs.** Use something like Cohen's d or AUC of plot-mean features between healthy and inoculated plots at each simulated resolution, with plot-grouped CIs.
3. **Simulate realistically:** apply a sensor point-spread function (e.g. Gaussian with FWHM ≈ GSD), the spectral response function and noise before aggregation. Cite Zhao's UAV-upscaled vs real manned-aircraft gap (CVR 1.9 vs 21.1) as the reason. Validate with at least one real scene if the budget allows.
4. **Do not expect a 4 m optimum.** Diffuse white rust within 5 × 3 m plots has no patches larger than a plot, so the 'optimal resolution' will be set by mask quality and plot size, not by patch size.

## + Entry 67, Luo P. et al. 2026: full methods, results and discussion read

**Corrections and nuances.**
1. **The leaf-level split covers only part of the pipeline.**
   - The ML train/test split (70/30) was made by leaf before pixel sampling. That part is good.
   - But the reported **5-fold stratified CV (e.g. 99.43 ± 0.14%) ran over pixel samples inside the training set**, so pixels of one leaf sit in several folds.
   - The **X-Transformer** split its 25,001 samples into 17,500 / 7,501 "stratified to retain class proportions", i.e. a **pixel-level split**. Its 99.35% is therefore not comparable to the leaf-split ANN.
2. **The effective sample size is the number of leaves, and it is tiny.**
   - 5,000 spectra per class were drawn from **5 healthy leaves, 8 TMV, 14 PVY**, 33 wildfire and 35 brown-spot leaves.
   - A 70/30 split leaves about **1–2 healthy leaves and 2–3 TMV leaves in test**. So "all 1,510 healthy test pixels correct" means 1–2 leaves classified correctly.
   - The model can separate classes by leaf identity (illumination, leaf age, thickness) as easily as by disease.
3. **ROIs were hand-drawn and mixed tissue types.** They covered lesion centres, margins, transition zones *and nearby healthy tissue* on diseased leaves, all labelled with the leaf's disease. "Healthy" therefore means healthy *leaves*, not healthy *tissue*.
4. **Statistics on pixels:**
   - The Friedman tests (χ² = 12,541 and 9,347, p < 0.0001) treat thousands of pixel predictions as independent, so the p-values are meaningless.
   - The data used for band selection (SPA 20 bands, CARS 29, LARS 40) is not stated.
5. **SHAP** came from one ANN with KernelExplainer on the test pixels (no fold or seed averaging). The authors admit there were no physiological measurements to back up the band interpretations (567, 712, 871 nm).
6. **The genuinely independent test is the severity check:** 20 new leaves (10 brown spot, 10 wildfire) × 10 blocks = 200 blocks, with > 90% agreement with expert grades (mostly adjacent-grade errors).
   - The discussion also mentions **reduced performance on other cultivars** without giving numbers.
   - One cultivar, two fields, one date (July 2025), darkroom halogen imaging.

**What to take into v3.**
1. **Cite Luo carefully, as a mixed example.** It declares the right principle (split by leaf before pixel sampling) but breaks it in the CV and the deep-learning comparison. Your v3 should state that *every* stage (tuning CV, feature selection, DL training and early stopping, and SHAP) uses the same plot-grouped folds.
2. **Report the number of independent units per class** (plots, leaves) next to every accuracy. A pixel count is not a sample size.
3. **Run the model comparison (ANN or SVM vs a network) on identical grouped splits**, or the "DL vs ML" conclusion is about split leakage, not model capacity.
4. **Label tissue, not just the leaf, if you do pixel-level work on ASD or benchtop data:** healthy tissue on an inoculated leaf is not "diseased".

## + Entry 46, Mandal et al. 2022: full methods, results and discussion read

**Corrections and additions to the entry above.**
1. **The scores look like a ranking, not independent ratings.**
   - In *both* conditions, the 10 genotypes received **exactly one each of scores 0, 1, …, 9** (upland BL-18 = 9 … VL 32475 = 0; lowland DH-79 = 9 … DH-94 = 0; Table 1).
   - Independent IRRI 0–9 scoring of 10 genotypes would almost never fill every class exactly once, twice. The scores were probably assigned by ranking the genotypes.
   - That deepens the genotype–score confound already noted: the "severity gradient" *is* the genotype order.
2. **The regressions use one value per score.**
   - Table 3 gives a single REV and a single Σ dR(670–780) per score level, so the R² of 0.81 (upland) and 0.91 (lowland) are fits through **10 averaged points** with an ordinal score treated as linear.
   - Replicate-level spectra (3 replications in RBD) are not analysed. There is no error term, no CI and no validation.
   - REV is not strictly monotonic: upland scores 4 and 5 give 0.005954 vs 0.005993.
3. **No red-edge blue shift was observed.** The authors state this explicitly. Only the red-edge *amplitude* (REV) and Σ dR fell with severity: upland REV 0.0094 → 0.0023; lowland 0.0104 → 0.0019; Σ dR 0.45 → 0.14 and 0.49 → 0.10.
   - The abstract's "upland" label for both pairs is a typo; the second pair is lowland.
4. **Measurement:**
   - One date ("peak infection"), natural infection, ASD 25° FOV at 0.5 m above canopy, clear-sky 11:00–13:00, 30 scans averaged, panel re-referenced when light changed.
   - At 0.5 m a 25° FOV gives a footprint of only **≈ 22 cm diameter**. The number of footprints per plot is not given.
5. **The sensitive regions** (|r| > 0.6 with score): 690 nm, 700–1000 nm, 1475 nm and 1950–2100 nm upland (the SWIR-1 relation was weak in lowland). In first derivatives: 490–550 and 680–760 nm (positive), 550–680 nm (negative), plus 1100–1200 and 1250–1340 nm.
   - At score 9 the canopy spectrum approaches soil, because the plants are almost dead.

**What to take into v3.**
1. **This is your division's paper, so phrase the critique constructively.** For example: "Mandal et al. (2022) identified REV and red-edge amplitude as blast-sensitive across 10 genotypes; because each genotype carried one score, our design separates genotype from disease by crossing varieties with inoculated and healthy plots."
2. **Keep REV/amplitude and Σ dR(670–780) in the derivative feature set**, since your committee will expect them. **Do not expect a REP blue shift** as the main early signal: none appeared here even at severe blast.
3. **Analyse at replicate (plot) level, never on per-score means.** Treat the score as ordinal or use PDI (continuous). Report CIs.
4. **ASD footprint:** at 0.5 m with 25° FOV the spot is about 22 cm across, smaller than one mustard plant's canopy at later stages. In v3, take several spots per plot (e.g. 5–10 on a fixed pattern) and average them, or use a fore-optic and height that cover ≥ 0.5 m. Say which in the SOP.
5. **Score independently and blind.** Rate plots without the genotype list in hand, so scores are not a ranking. With two raters on a subset, report agreement (ICC or weighted κ).

## + Entry 68, Vickers & Altman 2001: full text read

**Additions.**
- **Power example:** with baseline–follow-up correlation r = 0.6, a trial needing **85 units** for a follow-up-score analysis needs **68** for change scores and **54** for ANCOVA.
- **The ANCOVA advantage over change scores is small when r > 0.8.** Change scores are then a "reasonable alternative", especially with restricted randomisation that balances baselines.
- The ANCOVA group coefficient b equals the difference in mean change between groups, adjusted for baseline. It comes with a CI and P value, and it is unbiased under chance baseline imbalance.
- Check assumptions (transform, e.g. log, if needed). Extra prognostic covariates can be added.

**What to take into v3.**
1. **Plot-level spectral features are probably highly correlated between DAI −1 and DAI 2–8** (same plots, days apart). So ANCOVA vs change score will give similar answers. Pre-specify ANCOVA anyway, report the observed baseline–follow-up r, and say why the choice hardly matters if r > 0.8.
2. **Add the blocking factor and variety as covariates** in the same model (x_DAI = β0 + β1·group + β2·x_DAI−1 + block + variety), as the note allows.
3. **Use the power numbers for your plot count.** With few plots per group, ANCOVA's efficiency gain is worth stating in the committee response.

## + Entry 73, Pandey, Tewari & Awasthi 2013: full text read

**Corrections and additions.**
1. **Largest sporangia: Ludhiana (20.5–22.5 µm), not Bharatpur (19–20 µm).** Fixed in the entry above.
2. **Protocol details:**
   - Zoospores released by holding the sporangial suspension at 18 °C for 4 h; inoculum **2.5 × 10⁵ zoospores mL⁻¹** sprayed with an atomiser on **cotyledons at 7 DAS**.
   - Then 72 h in a propagator at **80–90% RH**, followed by a glasshouse at 18–20 °C with soil moisture 80–85%.
   - Inoculum was multiplied on cv. Varuna. Sporangial germination was tested at 10 °C for 7 h.
3. **Definitions matter for your DAI windows.**
   - **Incubation period** = time to *first appearance of symptoms*: **mostly 6 days** (range 4–9).
   - **Latent period** = time to *complete pustule development*: 9–12 days.
   - So at cotyledon stage in an 18–20 °C glasshouse, **first symptoms usually appeared around DAI 6**, well before the 9–12-day latent period your notes quote.
4. Disease index at 13 DAI on a 0–6 leaf-area scale (Conn et al. 1990, an *Alternaria* key), pooled over 2010–11 and 2011–12 and over 13 Brassica genotypes, including immune ones that pull the means down.
   - GSL-1 (*B. napus*), PBC-9221 (*B. carinata*) and NRCDR-515 were not infected by any isolate.
   - So the isolate means (Delhi 15.9%, Pantnagar 22.3%) understate severity on susceptible *B. juncea* (up to 46–59% on single genotypes).

**What to take into v3.**
1. **Re-check the claim that DAI 8 is "pre-symptomatic".** Under Pandey's conditions first symptoms came at about DAI 6. Mishra et al. 2009 (entry 38) report incubation of 10 days (cotyledon) and 13 days (true leaf), and January field temperatures in Delhi are cooler, so DAI 8 may well be pre-symptomatic in your field. **Define "pre-symptomatic" per plot by daily scouting** of tagged leaves (first chlorotic flecks or pustule initials), not by a calendar DAI. Treat 2 and 5 as the safe pre-symptomatic dates and DAI 8 as "conditional on scouting".
2. **Distinguish incubation (first symptom) from latent period (sporulating pustule)** in the thesis text. They differ by 3–6 days and change what "early detection" means.
3. **Inoculum concentration:** report yours in zoospores mL⁻¹ with a haemocytometer count, as Pandey did, so it is comparable.
4. **Severity scale:** Pandey used a 0–6 leaf-area key built for *Alternaria*. For white rust on true leaves, say which key you use (e.g. a 0–9 white-rust scale or % leaf area), with its source, and keep it fixed across dates.

## + Entry 74, Chatterjee et al. 2022: full text read

**Corrections and additions.**
1. **Inoculation was a 20 µL drop, not a spray.** Two drops of 2.5 × 10⁴ sporangia mL⁻¹ were pipetted onto the adaxial surface of 7-day-old cotyledons or true leaves. Then 24 h dark, followed by 16:8 h light at 18 ± 2 °C and **95% humidity**.
   - **Controls received 20 µL of sterile water, a mock inoculation.** This is a white-rust-specific precedent for your mock spray.
2. **Timeline:** pustules (abaxial) began **≈ 10 DAI**, and the incubation period was 10–13 days on cv. Varuna. Disease was scored at 14 and 21 DAI. By 21 DAI there was severe chlorosis and pustules were declining.
   - Biochemistry sampling: 6 h, **7 DAI ("no symptoms")**, 14 DAI (symptom initiation) and 21 DAI.
3. **A pre-symptomatic biochemical difference exists.** Total soluble sugar differed significantly between control and inoculated tissue **from 7 DAI**. Protein, phenols, SOD and H₂O₂ diverged progressively after that.
4. **Phenols fell, they did not rise.** In this susceptible cultivar, inoculated tissue had *lower* total phenols than controls: −17 to −30% in true leaves and −32 to −40% in cotyledons at 21 DAI.
   - Protein fell 5–38% relative to controls; SOD rose (true leaves +15–41%); H₂O₂ rose 1.1–4.3-fold, all scaling with isolate virulence (Pantnagar > Samastipur > Hisar).
   - **The S1 synthesis row is corrected** to say the direction of the phenol change depends on host reaction.
5. **Severity (DI)** on true leaves at 21 DAI: Pantnagar 83%, Samastipur 50%, Hisar 44%.
   - The scales are a 0–9 cotyledon scale (Williams 1985) and a 0–5 % pustule-area true-leaf scale (Mishra 2009). Table 1 calls the latter 0–6 (Conn 1990), an internal inconsistency.
   - Design: 15 seedlings × 3 replicates per isolate and stage; two-way ANOVA with Bonferroni tests.
6. **Pustules form first and mostly on the abaxial (lower) leaf surface.** The upper surface shows flecks, chlorosis and only later pustules.

**What to take into v3.**
1. **Cite Chatterjee 2022 for the mock control** (sterile water on controls) alongside Zhang X. 2024 and Yu 2025. It shows the practice is standard in *A. candida* work.
2. **Biological basis for Objective 3:** a significant sugar change at 7 DAI, before symptoms, at leaf level. It supports looking for a canopy signal in DAI 5–8. Note that it was found with drop inoculation at high humidity, not with field spray.
3. **The nadir view problem is real.** Early pustules sit on the abaxial surface. A nadir UAV sees the adaxial surface, so the pre-symptomatic canopy signal must come from physiology (pigments, water, temperature), not from pustules. Consider one oblique flight or leaf-flip photos of tagged leaves as a check.
4. **Incubation of 10–13 days on Varuna** (vs ~6 days in Pandey 2013 on cotyledons at a higher zoospore dose) shows how much timing depends on inoculum, stage and humidity. That is one more reason to define symptom onset per plot by scouting (entry 73 addition).
5. **Optional cheap physiology on tagged leaves:** soluble sugars and H₂O₂ at DAI 2, 5, 8 and 12 in inoculated vs mock plots, as ground truth for the pre-symptomatic window.

## + Entry 80, Rana et al. 2017: full text read

**Corrections and additions.**
1. **Site and design:**
   - Palampur, HP (1,290 m). Varieties RCC-4, Kranti and Varuna; sown 10, 20 and 30 Oct and 9 Nov.
   - RBD with 3 replicates, two seasons pooled. Weather station 60 m from the plots.
   - **GDD base temperature 5 °C** (Nanda et al. 1996).
2. **GDD to a stage is not constant across sowing dates.** That matters for using GDD as a stage label.
   - Emergence → 50% flowering: ≈ 680 °C·d (10 Oct), 640 (20 Oct), 618 (30 Oct) and **≈ 607 (9 Nov)**.
   - Flower initiation: 493 → 395 °C·d. Maturity: 1,390 → 1,148 °C·d.
   - The authors attribute this to temperature *and* photoperiod. **Varieties did not differ** (Varuna ≈ RCC-4 ≈ Kranti within ~5 °C·d).
3. **Days from emergence:**
   - 50% flowering: 67.5 (10 Oct), 71.4 (20 Oct), 81.0 (30 Oct), **91.0 (9 Nov)**.
   - Pod initiation: 75.9 / 81.2 / 93.4 / 99.2.
   - Maturity (from sowing): 158 → 138 days.
   - Emergence took 7–11 days.
4. **Regression:** GDD, HTU and PTU explained 83–85% of dry-matter variation (n = 48 plot-seasons), "verified" on the same data (RMSE 88.5 kg ha⁻¹).

**What to take into v3.**
1. **Record BBCH on every flight date; don't rely on GDD alone.** Rana shows a ~70 °C·d spread in GDD-to-flowering across sowing dates. A GDD-based stage label is approximate by about a week.
2. **Check the flowering overlap with your DAI windows.** From these durations (hill site, cooler than Delhi), sowings in late October to November reach 50% flowering about 70–90 days after emergence.
   - Calculate, for each of your sowing dates, the expected stage at inoculation (30 Dec) and at DAI 2–25. If any sowing enters bolting or flowering inside the pre-symptomatic window, flowering will confound the canopy signal. Plan the flower covariate or percentile spectra for exactly those sowings (S5 item 4).
3. **Use base 5 °C and state it.** It is the common Brassica base, and this paper is a citable source for it. Compute GDD from the IARI observatory and include it as a covariate in the stage-stratified models (S26, S38).

---

## + Entry 75, Gleason et al. 2008: full text read

**Corrections and additions to the entry above.**
- The "leaf wetness > 10 h over 3 days" threshold comes from your committee note. It is **not** in Gleason. Gleason is a review of *how to obtain* the data, not of thresholds. Cite a white-rust epidemiology source for the threshold.
- **Sensor facts worth citing:**
  - Flat-plate resistance sensors coated in latex paint agree with one another far better than unpainted ones: six side-by-side sensors had an average CV of 9% painted vs 67% unpainted (Sentelhas 2004a, Fig. 1).
  - Height and angle change the reading: over turf, 30 cm and 30–45° gave the longest LWD (Fig. 2).
  - Recommended single-sensor position (Magarey 2005): **just below the top of the canopy, fully exposed to the night sky**. This gives the "worst case" (maximum) LWD.
- **LWD is the most spatially variable weather input.**
  - In apple, the date a warning-system threshold was reached varied by up to **one month** depending on where in the canopy the sensor sat (Batzer 2008).
  - Cumulative LWD differed by up to 44% even between lateral positions at the base of the canopy.
  - This heterogeneity is worse when wetness comes from **dew** rather than rain.
- **RH can do better than a wetness sensor.** In dew-dominated (continental) sites, cumulative hours of RH > 97% measured at the same spot predicted the action threshold with fewer early and late errors than the LWD sensor did (Duttweiler 2008). RH is more spatially uniform than LWD.
- **RH-threshold surrogate:** hours with RH > 90% stand in for LWD. Once the threshold is adjusted for the regional climate, it is as accurate as physical models (Sentelhas 2007b). So the RH ≥ 90% option in my earlier note is defensible, provided the threshold is stated, justified and ideally checked against a sensor.
- **Station-to-crop transfer:** LWD at 30 cm over turf matched LWD at the top of five crop canopies, and a Penman–Monteith estimate plus a crop coefficient was accurate to within about 1 h d⁻¹ (Sentelhas 2004b, 2006, Fig. 5; R² ≈ 0.95). This supports using the IARI station, with a stated correction, if no in-canopy sensor is added.
- **Data quality:** drifting RH calibration, sensors that are not levelled, and loggers with flat batteries are routine failures. A maintenance and error-check log is a must.

**What to take into v3.**
1. Rabi mustard in Delhi gets its wetness mostly from **dew** (cold nights, little rain). That is exactly the case where Gleason shows sensor placement matters most, and where RH hours can beat a single LWD sensor.
2. **Recommended setup:**
   - One painted flat-plate LWD sensor at about 45°, facing north, just below the canopy top in an inoculated plot.
   - An in-canopy RH/T logger next to it.
   - Report both LWD and hours with RH ≥ 90%, plus their agreement.
3. If no sensor is added, estimate LWD from station RH, state the threshold, and cite Sentelhas 2007b through Gleason.
4. This stays **descriptive epidemiology** (it explains infection success and DAI timing). It is not a model input, which matches the decision that weather is not a model input.
5. Keep a sensor-maintenance log covering cleaning, levelling and battery checks.

---

## + Entry 76, Meyer et al. 2018: full text read

**Corrections to the entry above (important).**
- **What the "misleading variables" were:** they were **temporally static, location-specific predictors**: elevation, aspect, slope and sky-view in Antarctica; TWI, NDRE mean/sd, bulk density, pH and Bt horizon at Cookfarm. In combination these form a unique "ID" for each logger, so the model learns each station's own time series.
  - My earlier note said "coordinates or time". **Time was not misleading:**
    - In Antarctica, forward feature selection (FFS) *kept* season, month, sensor, ice and LST.
    - At Cookfarm, FFS kept cumulative precipitation, day of year, max and min temperature, and crop, all **weather and time variables**.
  - Coordinates are mentioned only as an example from other studies.
- So the Use bullet "supports leaving weather and date out: they behave like Meyer's misleading variables" is **wrong as written**. ~~Also supports leaving weather and date out of the models.~~
  - The correct analogy is the reverse: under plot-grouped CV, the dangerous variables are **static plot attributes**. Genotype, block, plot position and soil act as a plot or genotype ID.
  - Weather is a different problem. It is identical for all plots on a given date, so it acts as a **date or DAI pointer** that tracks the severity trajectory. Keeping weather out is still correct, but cite this reasoning, not Meyer.
- **Numbers (Table 2):**
  - Tair: random 10-fold R² 0.90; leave-location-out (LLO) 0.24; leave-time-out (LTO) 0.89; leave-location-and-time-out (LLTO) 0.25; LLO after FFS 0.47 (after RFE 0.40).
  - Volumetric water content: random 0.92; LLO 0.49; LTO 0.79; LLTO 0.50; LLO after FFS 0.55 (after RFE 0.48). LLTO after FFS was **not** better (0.50 vs 0.50), but overfitting shrank.
  - Recursive feature elimination (RFE) ranks variables by *training-set* importance, so ID-like variables score high and are kept. Its apparent success on Tair was luck of the ranking.
- **Design details:**
  - The folds left out whole loggers: 32 stations in Antarctica and 42 loggers at Cookfarm, split into 10 folds.
  - Random 10-fold CV was stratified on the response.
  - FFS starts from all two-variable pairs and adds one variable at a time until the LLO error stops falling.
  - LLTO is less robust because fewer test points remain.
- **A caveat Meyer does not raise:** FFS picked the features using the *same* LLO folds that are then reported, so 0.47 and 0.55 are themselves somewhat optimistic. The selection is not nested.

**What to take into v3.**
1. The citation is still the right one for plot-grouped CV, which is LLO with "location" = plot. The random-vs-grouped gap (0.90 → 0.24) is a strong figure for the introduction or methods.
2. **Do not give the model genotype, block or plot identity** (or anything that encodes them) as features in Task C. These are Meyer's ID-like variables. Report the genotype-only baseline separately, as already planned for the genotype–score confound.
3. **Run SFFS inside each outer plot-grouped fold** (nested). Meyer's own FFS was not nested, so cite Meyer for the idea and Varma & Simon / Cawley & Talbot for the nesting.
4. A leave-time-out check (train on early dates, test on later ones) is still useful. Frame it as Meyer's LTO, not as a test of "misleading time variables".
5. Report MAE/sd and 1 − R² as in Meyer's Fig. 5 if you want a single scale-free comparison across tasks.

---

## + Entry 77, Zhang J. et al. 2012: full text read

**Corrections and additions to the entry above.**
- **The disease and nutrient-stress data come from two different experiments, in different years and with different cultivars.**
  - Nutrient stress: 2001–02, six water × N treatments (T1–T6) plus Normal, cultivars Jingdong8, Jing9428 and Zhongyou9507.
  - Yellow rust: 2002–03, three inoculum doses (D1–D3) plus Normal, cultivars Xuezao, 98–100 and Jing411.
  - To compare them, the authors (a) linearly interpolated the 2002 spectra to the 2003 dates, and (b) divided every 2002 spectrum by a per-date ratio curve (2002 Normal mean ÷ 2003 Normal mean). After this, the Normal groups of the two years are forced to look alike (t-test p ≈ 0.94, which is the point of the step).
  - So the "disease vs nutrient" specificity rests on a cross-year, cross-cultivar normalisation. It is **not** a within-season comparison. The paper does not discuss this as a limitation.
- **Normal (healthy) in the disease year was fungicide-treated.** This is the same healthy = fungicide confound as Abdulridha, Liu and Blasch (S5).
- **No true replication:**
  - Each treatment was one large area (0.3 ha nutrient, 1.2 ha disease) with three cultivars inside it.
  - Measurement was 3 repeats per cultivar, so 9 spectra per treatment per date (ASD, 25° FOV, 1.3 m height).
  - Treatment = area, so treatment effects are confounded with location in the field.
- **Many tests, no correction:** 38 features × 5 dates × several stress contrasts, all independent t-tests at p < 0.05, with no multiple-comparison correction. With 9 samples a group, some "significant" cells are expected by chance.
- **"PhRI rust-specific at all stages" overstates it.**
  - PhRI responded to rust at 4 of 5 dates.
  - It was insensitive to nutrient stress only from 225 to 233 DAS.
  - At 216 DAS it also responded to heavy water stress (W-2), but in the **opposite direction**. The useful property is the *sign*, not insensitivity.
  - PhRI = (R550 − R531)/(R550 + R531). PRI uses 570 instead of 550. Their behaviour differed (PRI responded to water stress), following Gamon 1992.
- **Disease timing:** no response at 207 DAS. Responses started at booting (216 DAS) and peaked at anthesis (225 DAS). Fewer features responded later, which the authors attribute to **ears whitening the canopy signal**.
- **Severity classes:** DI < 0.05 = normal, 0.05–0.3 = slight (YR-1), > 0.3 = severe (YR-2). There were no YR-2 samples at 216 DAS and no YR-1 at 233 DAS, so severity and date are aliased.
- N stress gave few responses; the authors suspect base soil fertility kept plants from real deficiency.

**What to take into v3.**
1. **Flowering masks the disease signal.** Zhang saw this with wheat ears. Mustard is worse: a yellow petal layer dominates green and red reflectance (and so PhRI, PRI and NDVI) from roughly 50% flowering. Combined with Rana (entry 80: 50% flowering at 607–680 GDD), this means:
   - flag every flight with a BBCH stage and a visual flower-cover score;
   - report results separately for pre-flowering and flowering flights;
   - consider petal-insensitive features (red edge, NIR structure, thermal) for flowering-stage flights.
2. **Do not claim specificity from cross-year normalisation.** If you want a specificity statement, use same-season, same-cultivar contrasts, for example *Alternaria*-only plants, an aphid patch, or an N-strip if you can add one. Otherwise say plainly that specificity was not tested.
3. **PhRI needs narrow bands at 531 and 550 nm.** Check the UAV hyperspectral camera's band centres and FWHM. A multispectral camera cannot compute it, so report PhRI only from the hyperspectral camera and the ASD.
4. Correct for multiple comparisons when screening many indices × dates (FDR/Benjamini–Hochberg), or screen inside CV folds.
5. Another fungicide-healthy design: keep your mock-inoculated, unsprayed healthy plots as planned.

---

## + Entry 78, Meng, Lv et al. 2020: full text read

**Corrections and additions to the entry above.**
- **Natural infection, one season, one field (Sanya, Hainan), about two weeks after pollination.** It is not an inoculation experiment, and there are no repeated dates. Plants had no pesticide and, by visual check, no other stress.
- **Sample size is tiny: 54 leaves** (18 healthy, 16 light < 5%, 11 medium 5–29%, 9 severe > 30% lesion area) from **8 cultivars**, 6–8 leaves each.
  - Only the last (bottom-most) leaf was sampled, to control leaf age.
  - Severity was a **visual** lesion-area class.
- **Instrument:** SVC HR-1024i with a **leaf clip and internal halogen light**. Six readings per leaf (upper, middle and lower parts, adaxial side) were averaged; 400–2450 nm kept; Savitzky–Golay smoothing.
- **Index formulas (not plain two-band NDs):**
  - HI = (R1445 − R572)/(R1445 + R572) + 0.2·R766
  - SI = (R575 − R1670)/(R575 + R1670) − R640
  - Form: (a − b)/(a + b) + c·d with d ∈ [−1, 1], found by exhaustive search.
- **Leakage:**
  - RELIEF-F weights and the exhaustive index search used **all 54 leaves**.
  - Then 10-fold *random* CV with SVM-RBF tuned by grid search was run on the same leaves.
  - So the 87% detection and 70% severity accuracies are optimistic. Leaves from the same plant or cultivar can also sit in both train and test.
- **Margins are small:**
  - Detection: HI 87.0% vs D730/D706 85.9% (sensitivity 0.833 vs 0.950).
  - Severity: SI 70% vs DWSI and PRI 61.7%.
  - Baselines: majority class is 18/54 healthy vs 36 infected, so 67% for infected-vs-healthy; for severity, 16/36 = 44% light.
  - With 54 leaves, the 1.1-point detection gap is about one leaf. Not a meaningful difference.
- The authors say the indices **cannot be applied directly to UAV canopy data** (structure, illumination, background, view geometry). Their own limitations section also admits no test against other stresses and no early (pre-symptomatic) test.

**What to take into v3.**
1. Meng is a **method citation** for the ReliefF → exhaustive-search index (your WRI), **not** evidence that such indices transfer to the canopy.
2. For the WRI, run ReliefF and the index search **inside each outer plot-grouped fold**. Report the WRI's accuracy against the single best published index on identical folds, and compare with a paired test (S5, Vickers).
3. The 1445/1670 nm bands are SWIR, so only the ASD leaf analysis (S42) can use them. A leaf-clip SWIR index is a leaf-scale result. Do not present it as UAV-transferable.
4. State the majority baseline next to every accuracy (Meng's 70% vs 44% is fine; 87% vs 67% is less impressive than it looks).

---

## + Entry 79, Das, Sahoo et al. 2018: full text read

**Corrections and additions to the entry above.**
- **Site and setup:**
  - IARI New Delhi, experimental farm of the **Division of Plant Physiology**, kharif 2013. The authors include Agricultural Physics people. The project was NASF phenomics (moisture deficit and low temperature in rice), and the first author's PhD.
  - 14 genotypes, RBD with 6 replications, 5 × 5 m plots.
  - ASD FieldSpec 3 Hi-Res, 25° FOV, nadir, 1 m above canopy (footprint ≈ 44 cm), 50 scans per reading.
  - Maximum tillering stage; **4 dates** (5, 10, 15 and 20 September).
  - 14 × 6 × 4 = **336 spectra**, pooled across dates.
- **Pipeline:**
  - Water bands removed (1350–1430, 1800–1950, 2350–2500 nm).
  - Per-band ANOVA + Tukey HSD: at any one band, at most 56 of 91 pairs differed (minimum 11).
  - CART picked **17 bands**: 350, 532, 553, 665, 717, 730, 823, 887, 910, 1432, 1440, 1960, 1973, 1979, 2009, 2296 and 2313 nm.
  - Jeffries–Matusita distance (JM) on those 17 bands: every pair ≥ 1.99, above their raised 1.94 threshold.
  - QDA with 10-fold CV: 98% accuracy (330/336).
- **Leakage and caveats:**
  - Band selection (ANOVA, CART) and JM used **all 336 spectra**. Only QDA was cross-validated.
  - The CV was **random over spectra**. Each plot contributes 4 dates, so its other dates are in the training set, and the model can learn the plot. With only 6 plots per genotype, **genotype accuracy here is partly plot identity**. This is the Meyer (entry 76) situation.
  - Several chosen bands are at noisy ends or next to water-absorption gaps (350, 1432/1440, 1960–2009 nm). CART on 1768 bands with 336 samples will pick some noise.
- **The key point still holds, but is overstated.** Genotypes do differ spectrally; ANOVA with 6 replicates shows this at most bands. "All 91 pairs separable at 98%" is an upper bound.

**What to take into v3.**
1. Still the right IARI citation for "genotype alone changes canopy spectra". Use it together with the warning: genotype must not be visible to the model, or must be balanced across disease levels (entry 76 point 2).
2. **Your design has the same structure** (several varieties × replicated plots × repeated dates). Das's random CV over plot-dates is exactly what plot-grouped CV avoids. If a committee member from this group asks why your accuracies are lower than 98%, this is the answer: leave-plot-out vs random over plot-dates.
3. **Optional check:** a "variety-ID" classifier on healthy plots only, using your plot-grouped folds. If it can identify varieties well, report it; it quantifies how much variety signal your disease models must ignore.

---

## + Entry 81, Su J. et al. 2018: full text read

**Corrections and additions to the entry above.**
- **Design:**
  - Yangling (NW A&F University). One variety (Xiaoyan 22), no fertiliser, inoculated 23 March 2018 with mixed Pst races.
  - **Six 2 × 2 m plots, one per inoculum level** (0, 0.33, 0.67, 1.00, 1.33 and 1.67 g), laid out **south to north in dose order**. There is **no replication**, and dose is aliased with position in the field.
  - Unsprayed. The healthy plot (L0) was simply not inoculated.
- **Flights:**
  - RedEdge (5 bands) at 16–24 m (1.07–1.42 cm pixels).
  - Dates: inoculation day, 1 April (incubation), **17 April (25 DAI)**, 2 May (lost to wind) and **7 May (45 DAI)**.
- **Key negative result (more useful than the 89%).** At 25 DAI, visible symptoms were present on ground-scored leaves and severity rose with dose (Fig. 5), yet the **UAV bands and all 18 SVIs showed essentially no difference** between plots (Figs. 6 and 7). The authors blame early-stage disease and limited spatial resolution, even at about 1.4 cm.
  - My earlier note said discrimination "was best at later stages". In fact **only the 45-DAI date was usable at all**.
- **Classification (45 DAI only):**
  - Six plots merged into three classes: Healthy (L0), Moderate and Severe. The text lists L4 in both Moderate and Severe, and L1 is not mentioned, so the mapping is unclear.
  - Every pixel in a plot got the plot's label.
  - **5% of pixels (16,636 of 332,751) were drawn at random for training and the other 95% used for testing**, so train and test pixels sit side by side in the same plots.
  - Random forest with Bayesian-optimised minLS and numPTS, using out-of-bag error.
  - Overall accuracy (OA) 89.3%; healthy precision 99.5%, recall 99.2%.
  - With one plot per class this is effectively **plot identification**. The result cannot be separated from position or soil differences.
- **Feature ranking:** mutual information on pixels. Top: RVI, NDVI, OSAVI, then NIR and Red bands; ARI and CVI poor. These are **vigour and biomass indices**, consistent with a late-stage canopy-loss signal rather than a disease-specific one.

**What to take into v3.**
1. Cite Su for the **ceiling of multispectral UAV sensing** of a leaf disease: no signal at 25 DAI with ground-visible symptoms. This sets realistic expectations for the MS-only sensor set and supports adding hyperspectral and thermal.
2. **Do not cite the 89%** as a benchmark accuracy without the caveat: pixel-random split, one plot per class.
3. Su's south-to-north dose layout shows why your randomised block layout (S17, balanced per block) matters. Say so in the methods.
4. Mustard white rust pustules are white and mostly abaxial (entry 73/74 notes), so expect an even weaker early MS signal than for yellow rust. Plan the per-DAI reporting to show when MS-only first beats the majority baseline.

---

## + Entry 82, Zhang X. et al. 2019: full text read

**Corrections and additions to the entry above.**
- **Only four plots** (about 220 m² each, Langfang, Hebei): **2 rust, 2 healthy**. Labels come from **plot membership** (rust plot vs healthy plot) plus NDVI > 0.3 for vegetation. They are **not** disease scores.
  - The paper does not say how the healthy plots were kept healthy.
  - With n = 2 plots per class, any between-plot difference (soil, sowing, management) is learnable as "rust".
- **Sensor:** Cubert UHD 185 snapshot camera, 450–950 nm, 125 bands at 4 nm (as reported), 30 m altitude.
  - The **native hyperspectral image is 50 × 50 px**, pan-sharpened to 1000 × 1000 px with a panchromatic image. The "~2 cm" resolution is panchromatic. The **true spectral pixel is roughly 20× coarser (~40 cm)**. Spatial texture in the fused cube comes mostly from the pan band.
- **Data and split:**
  - 15,000 sliding-window blocks of 64 × 64 × 125 from five dates (25 April – 18 May 2018: jointing, flowering, heading, grain filling).
  - **Random split**: 10,000 for training/validation (80/20) and 5,000 for test. The sliding-window stride is not reported; if blocks overlap, test blocks share pixels with training blocks. Even without overlap, they come from the same four plots.
  - The three classes include "other" (soil, road), which is trivially easy (F1 0.95–1.0) and inflates OA.
  - "For each configuration, we trained ten times and used the model showing the best accuracy": a best-of-10 choice, probably judged on held-out data.
- **Results:**
  - DCNN OA 0.85 vs RF 0.77, but **RF used only the centre pixel** of each block, so spatial context was given to one model only.
  - Per date: 0.79 at jointing (25 April) rising to ~0.85–0.90 at grain filling. Rust-class F1 ranged from 0.69 to 0.85.
  - On the healthy-plot map, RF marked 29% of the area as rust.

**What to take into v3.**
1. My earlier critique (spatial leakage) holds and is stronger than I wrote: 2 vs 2 plots, plot-membership labels, random block split. **Not a benchmark.**
2. **If your hyperspectral camera is a snapshot or pan-sharpened type** (Cubert-like), report the **native spectral GSD**, not the fused one. Extract plot-mean spectra at native resolution, and do not treat pan-sharpened texture as hyperspectral texture.
3. Supports your feature-based design over raw-cube CNNs for Task C. Keep pseudo-image networks for Tasks A/B only, as decided.
4. Use the "RF on centre pixel vs CNN on block" mismatch as an example of an **unfair comparison**. Your comparisons should give every model the same information, folds and tuning budget.

---

## + Entry 83, Kokaly & Clark 1999: full text read

**Corrections and additions to the entry above.**
- **All calibration and validation used dried, ground leaves**: 840 ACCP samples from 7 sites, measured on a laboratory NIRSystems 6250/6500 monochromator, 1.1–2.5 µm, 10 nm bandpass. The remote-sensing claims rest on **simulations** that add water (Hapke model), soil (linear mixing) and a 50 m atmosphere to dry-leaf spectra. No fresh leaf or canopy was analysed.
- **Method details:**
  - Fixed continuum endpoints (Table 2): 1.652–1.778 µm (centre 1.728), 2.030–2.218 µm (2.106) and 2.238–2.366 µm (2.304).
  - Band depth D = 1 − R′.
  - Two normalisations: D/D(centre), or D/area. **Area normalisation was better for N and lignin**; centre normalisation was slightly better for cellulose.
  - Stepwise MLR wavelengths were picked on **2 sites only**, then refitted at the other 5.
- **Transfer is good for N, not for lignin or cellulose.**
  - Calibration on 2/3 of the eastern forests, area normalised: N validation R² 0.85–0.94, RMSE 0.12–0.23% N, across slash pine, rice, Douglas-fir and LTER.
  - Lignin and cellulose **failed** for rice (R² ≈ 0.0–0.3, large bias) and for LTER.
  - My earlier "equations transferred across sites" is true **for nitrogen only**.
- **Leaf water is the dominant problem.**
  - Fresh leaves are 40–80% water.
  - Adding more than 20% water makes the lignin and cellulose errors explode. N stays stable up to about 20% and then degrades.
  - Water must be removed to within about **10%** before the dry-leaf equations apply.
  - The 1.73 and 2.10 µm features become **convex** at high water content, while the 2.30 µm feature stays more stable.
- **Robustness from normalisation:**
  - N tolerates up to about 40% soil cover (Table 9).
  - Path radiance is additive, so normalised depths are largely insensitive to it.
  - N held up with bandpass up to 30 nm (R² 0.94) and even 78 nm (0.91). Lignin degrades above 18 nm.
- **Noise:** S/N of about 700 is needed on dry leaves (about 5600 on a 5%-reflectance canopy) for ±0.5% N. Averaging pixels or channels helps.
- Under combined water, soil and atmosphere effects, the band-depth method had far lower errors than first- or second-derivative log(1/R) methods (Table 10).

**What to take into v3.**
1. Cite Kokaly for the **method** (fixed endpoints, band depth, normalisation by band area) and its robustness *in principle* to additive offsets and soil. Do **not** cite it as showing that continuum removal works on fresh canopies; it did not test that.
2. **Specify your continuum-removal setup:**
   - Use **fixed endpoints**, as in Kokaly Table 2, for each VNIR region (e.g. blue 400–550, red 550–750, and NIR features if used), rather than a per-spectrum convex hull.
   - State whether depths are normalised by centre or by area.
   - Keep the same endpoints across all dates and plots.
   This makes your "4 regions × 3 parameters" reproducible.
3. **For the ASD SWIR leaf analysis (S42) on fresh leaves:** the 2.1 and 2.3 µm features are masked by leaf water, so do not expect dry-matter or protein band depths to work without water compensation. A water index (e.g. 970 nm or 1200 nm depth) is a safer SWIR feature for disease.
4. Kokaly's practice of selecting wavelengths on some sites and testing on others is an early example of the external validation your plot-grouped CV approximates. One line in the discussion is enough.

---

## + Entry 84, Thenkabail et al. 2004: full text read

**Corrections and additions to the entry above.**
- **What a "lambda–lambda R² map" is in this paper.** It is the R² between **every pair of bands (band i vs band j)** across samples: a **redundancy map**. Low R² ("bull's eyes") marks pairs carrying unique information (Figs. 4 and 5, Table 4).
  - That is **not** the same as your S27 NDSI/RSI maps, which plot the R² between an index built from bands i and j and a **response** (DI).
  - The response-based "lambda-by-lambda" NDVI contour maps come from **Thenkabail, Smith & De Pauw 2000** (*Remote Sens. Environ.* 71: 158–182). Cite that for S27, and Thenkabail 2004 only for band redundancy and the optimal-band list. *(Check the 2000 reference before citing it; it is not among the uploads.)*
- **Data:**
  - ASD FieldSpec Pro FR, 18° FOV, nadir from **3 m** on a ladder. 10–15 spectra along a 30 m transect were averaged into one sample per location.
  - More than 1000 samples: African savanna shrubs, grasses, weeds, six crops and fallows.
  - Water bands removed (1.35–1.44, 1.79–1.99, 2.36–2.50 µm). 1680 good 1-nm bands were **averaged to 168 bands of 10 nm** (Hyperion-like).
- **Methods:** PCA, the inter-band R² maps, stepwise discriminant analysis (Wilks' lambda) and derivative greenness indices (DGVI), pooled into a band-frequency ranking that gave **22 optimal bands** (Table 6).
- **Only 9 of the 22 bands lie in 400–1000 nm:** 495, 555, 655, 675, 705, 735, 885, 915 and 985 nm. The rest are far-NIR (1085–1285) and SWIR.
  - Adding the far-NIR bands gave the **largest single accuracy jump (+15%)**, and SWIR another +8%.
  - So a VNIR UAV camera misses much of what Thenkabail found most useful.
- **Accuracy:**
  - Weeds: 56% with 3 bands → 72% with 7 → 90% with 13 → 97–98% with 22.
  - Crops: 90% with 13 bands, but **more than 50 bands for 98%**.
  - Six VNIR narrow bands slightly beat six simulated ETM+ broadbands (including SWIR).
- **Recommended bandwidth:** about **30 nm** is "likely to cover a diverse range of vegetation". The authors warn against making bands too narrow.
- **Caveats:**
  - The classes are **different species**, which are spectrally far apart. The "10–20 bands are enough" result is about species discrimination, not subtle within-crop disease differences.
  - Band selection (SDA) and accuracy assessment appear to use the same samples, so accuracies are optimistic.

**What to take into v3.**
1. Keep Thenkabail 2004 for (a) **redundancy-based band screening** (drop one band of any highly correlated pair before modelling) and (b) "a modest number of well-chosen bands captures most information". Cite **Thenkabail 2000** for the NDSI/RSI response maps (S27).
2. On the 483 vs 280-band question: Thenkabail's 1 nm → 10 nm averaging and the ~30 nm advice support aggregating to about 6–10 nm. Choose once (e.g. 6 nm), apply the same choice to ASD-convolved and UAV data, and state it.
3. **Be explicit that your UAV range is VNIR only.** Thenkabail's largest gains came from far-NIR and SWIR, which only the ASD covers. This is another reason the leaf-scale ASD analysis (S42) can show more than the canopy analysis.

---

## + Entry 85, Zarco-Tejada, González-Dugo & Berni 2012: full text read

**Corrections and additions to the entry above.**
- **Platform and altitude:** a 5 m fixed-wing UAV flying at **575 m AGL**, not a low multirotor.
  - Headwall Micro-Hyperspec: 260 bands, 400–885 nm, **6.4 nm FWHM, 1.85 nm sampling**, about 300:1 SNR, 40 cm pixels.
  - Miricle 307 thermal camera, 640 × 480, 40 cm.
  - Atmospheric correction with SMARTS (hyperspectral, using a sunphotometer for aerosol optical depth) and MODTRAN (thermal, using a local weather station).
- **Airborne data: one date (14 September 2010, 11:00).** The "through the season" tracking in my earlier note came from **fixed point sensors** (IRT and Skye PRI on 8 and 4 crowns, logged every 5 minutes), not from the UAV.
- **Design:** citrus (orange and mandarin), 4 irrigation treatments (farmer, 100% ET, RDI 37% and RDI 50%) × 4 replicates = 16 blocks of 12 trees. Gs was measured on 12 trees and Ψ on 40 trees on the flight day.
- **Airborne results vs Gs and Ψ (Table 3):**
  - Crown temperature: Gs r² 0.78 (p < 0.05, small n); Ψ r² 0.34.
  - **PRI570 not significant; PRI515 r² 0.59** (Gs) and 0.38 (Ψ). The 515 nm reference reduces canopy-structure effects.
  - BGI1 (R400/R550) had the highest significance: Gs 0.62, Ψ 0.49.
  - Structural indices RDVI, TVI and MTVI1 gave about 0.6 with Gs; **NDVI was not significant** with Gs.
  - SIF by FLD3 (747/762/780 nm): Gs 0.67, Ψ 0.66. Simple radiance differences and ratios failed.
- **SIF feasibility (FluorMOD simulation):** at 6 nm FWHM, FLD3 retrieval error was about 12% vs 4.6% at 1 nm. It works only with **fine sampling (~2 nm) across the O₂-A band at 760 nm** and adequate SNR. Sub-nanometre resolution is not required.
- **Timing:** in the point-sensor series, **Tc − Ta responded to re-watering before PRI did**. Tc − Ta reached up to 5 K in stressed trees vs < 2 K in well-watered ones. Thermal is the faster, transpiration-linked signal; PRI lags because it follows the xanthophyll cycle.

**What to take into v3.**
1. **Add PRI515 next to PRI570** in the index list, and report both. Zarco-Tejada shows PRI570 can fail at canopy scale while PRI515 holds.
2. **SIF:** only claim it if your hyperspectral camera covers 747–780 nm with ≤ 2 nm sampling and ≤ 6–7 nm FWHM. Otherwise leave SIF out and say why.
3. **Measure Gs at flight time** on a subset of plots, as they did. A thermal-vs-Gs link (S31) needs both measured within the same hour.
4. Pure-canopy extraction mattered here (crowns at 40 cm). For mustard at UAV height, your crop mask plays the same role. State the mask threshold and the fraction of pixels kept per plot.
5. The water-stress vs disease confusion warning in my earlier note still stands. Keep irrigation uniform, and log the irrigation dates against flight dates.

---

## + Entry 86, Liu Y. et al. (WPMI): full text read

**Corrections and additions to the entry above.**
- **Year:** the article is **Liu et al. 2026** (*Plant Phenomics / Remote Sensing* (SPJ), doi 10.34133/remotesensing.0955), not 2025. Fix the citation.
- **Data:**
  - Leaf: **Specim IQ** handheld hyperspectral camera (204 bands, 400–1000 nm). Greenhouse 2022 (780 leaves; potted, inoculated); field 2023 and 2024 (240 + 240 leaves).
  - Field: Xinxiang. In 2022, one susceptible variety (Aikang 58) in 84 m² plots, inoculated to a 1–9 severity gradient. In 2023–24, two varieties (Aikang 58 and the mildly susceptible Kelin 618), each with **36 inoculated plots**, separated from healthy plots by 5 m of oilseed rape.
  - **Few healthy plots:** each healthy plot of 2023 was split into 3 sub-plots to serve as the healthy plots for 2024.
  - **In 2022 all plots, including the healthy ones, became infected** (stated in the hot-spot results).
  - In 2023–24, inoculation was "less strict" because of a spore shortage: at least one pot of infected seedlings per plot.
- **Canopy data:** ASD FieldSpec HandHeld 2 at 1.2 m (5 positions × 3 spectra per plot); UAV Resonon Pika L (150 bands, 400–1000 nm) at **120 m, about 10 cm GSD**. DI from 20 plants × 5 frames per plot, 0–9 scale.
- **Index construction:**
  - Single-band LDA on leaf spectra picked **661 nm**, with only 63–69% accuracy alone.
  - G and NIR were then chosen by exhaustive search with LDA (554 and 760 nm). No held-out test is described, so the leaf-level OA (80–86%) is in-sample.
  - The canopy-scale test is the useful part: an index **built only from leaf spectra** was then regressed against plot DI. Linear R² was fitted per dataset, without CV.
- **Canopy results (WPMI_G):**
  - Ground R² 0.93 / 0.55 / 0.69 and UAV R² 0.90 / 0.51 / 0.65 for 2022 / 2023 / 2024.
  - **By variety, UAV R² ranged from 0.15 to 0.93.** For Kelin 618, DI stayed below 20%, so the low R² reflects a narrow range.
  - The traditional biomass index MSR reached R² 0.28–0.87 and lagged in time: no healthy–infected difference on the first 1–2 dates of each year.
- **"Specific" index is not specific.** The authors' own Fig. S14 shows WPMI_G also responds to **wheat stripe rust and corn northern leaf blight**. Only rice blast (a hemibiotroph) escaped it. WPMI_G = (R760 − R554)/(R661 + R554) is in practice a chlorophyll-plus-structure index.
- **Green brightening:** the authors link WPMI_G's edge over WPMI_R to **white mycelium on the upper leaf surface** raising green reflectance.
- **Hot-spot maps:** Getis–Ord Gi* with Jenks classes. Checked only visually against inoculation patterns, with no quantitative validation, though the paper calls their credibility "beyond question".

**What to take into v3.**
1. Still the best template for **Part K (leaf → canopy)**: design the WRI on ASD or leaf-camera spectra, then test the **fixed formula** at UAV scale against plot DI without refitting the band choice. Report R² **per year or season and per variety**, as Liu does. The spread (0.15–0.93) is the honest message.
2. **Do not call the WRI "specific"** unless you test it against another disease or stress. If you cannot, call it a white-rust *sensitive* index.
3. **The white-mycelium mechanism does not transfer directly.** Powdery mildew mycelium is on the adaxial surface. White rust pustules are mostly **abaxial** (entries 73/74), so a nadir camera sees less of the white signal. Expect the green-band boost to be weaker, or to appear only once staghead or adaxial chlorosis develops.
4. Run ReliefF and band search **inside folds** at leaf scale, and give the leaf-level OA with a held-out set. Liu's 80–86% is in-sample.
5. If you use hot-spot maps (Getis–Ord), validate them quantitatively against scored plots (e.g. agreement of hot or cold classes with DI terciles). Do not rely on visual agreement.

---

## + Entry 87, Maimaitijiang et al. 2017: full text read

**Corrections and additions to the entry above.**
- **Design:**
  - **One date** (4 August 2016, 70 days after planting), one field (Columbia, Missouri), 3 soybean cultivars.
  - The irrigation treatment **failed**: heavy rain removed any irrigated vs rainfed difference.
  - Ground truth at marked points:
    - LAI-2200C;
    - DUALEX Chl and NBI ("N" is the **DUALEX Nitrogen Balance Index**, not measured tissue N);
    - extracted Chl a and b;
    - height;
    - fresh and dry biomass from 1.52 m² cuts.
  - Flights and ground work ran from **10:30 to 15:00**, a 4.5 h window, which is long for a thermal comparison.
  - Sensors: Sony A7R RGB (4 cm), Parrot Sequoia MS (4 bands; irradiance-sensor calibration only, no panels mentioned) and ICI 8640 thermal, all at 30 m.
  - Plant height = SfM DSM minus a 1 m LiDAR DEM. Vegetation fraction from SVM classification of the RGB image.
- **Modelling:**
  - Features were **pre-screened by Pearson r on the full dataset**.
  - Then extreme-learning-machine regression (ELR), linear SVR or PLSR.
  - Results averaged over "ten different trials". The split is not described; ELR hyperparameters were "tuned empirically".
  - Expect optimism.
- **Fusion gains were small and inconsistent** (ELR, relative RMSE):
  - Chl a: MSI 10.1% → MSI+TR 9.9%. Chl a+b: MSI 12.4% → all three sensors 11.6%.
  - N(NBI): MSI 17.3% → MSI+TR 17.1%. The authors call this "not significant".
  - LAI: RGB 6.4% → RGB+TR 5.96%. Dry biomass: RGB 12.2%, MSI 16.3% → MSI+TR 10.2%.
  - **All three sensors together was best only for Chl a+b.** The authors attribute this to redundancy, especially RGB and MS overlapping in the visible.
  - Their conclusion: "data fusion does not always improve prediction accuracy dramatically".
- My earlier note ("fusion improved estimates of every trait over single sensors") **overstates this**. Correct statement: the best fusion usually beat the best single sensor, by small margins, and adding a third sensor often did not help.
- **Thermal complemented MS better than RGB did**, because the information overlap is smaller. That is the useful mechanistic point.
- Some Nash–Sutcliffe values in Table 6 (E = 1.000 for PLSR dry biomass) are not credible, which suggests reporting errors.

**What to take into v3.**
1. Cite Maimaitijiang for **(a)** estimating LAI and vegetation fraction from the UAV RGB data (height from SfM, VF from classification), and **(b)** thermal adding information that is less redundant with MS than RGB is.
2. **Do not cite it as showing that "fusion of all sensors is best"**; it shows the opposite. That supports your **leave-one-sensor-out ablation** with paired tests on identical folds (S5) as the way to claim each sensor's contribution.
3. **For SfM plant height in mustard,** fly a **bare-soil flight** after sowing or before emergence to make the DEM. There is no LiDAR DEM at IARI.
4. **Keep thermal flights short and fixed in clock time** (e.g. 11:30–12:30), with ground Gs in the same window. Maimaitijiang's 4.5 h window is what to avoid.

## + Entry 69. Aasen et al. 2018: full text read

**Corrections to entry 69**
- The "fly around solar noon to reduce BRDF differences" advice is **ours, not theirs**. The paper asks you to *record* capture time, sun position and sky condition. It does not prescribe a time window. The advice is still sound, but cite it as protocol, not as Aasen.
- The paper is not neutral on calibration methods. Its Table 4 rates them by condition:
  - **ELM alone is suitable only under a stable atmosphere and stable irradiance.**
  - Radiometric block adjustment and on-board or stationary irradiance tracking also cope with unstable irradiance.
  - In the cited comparisons under mixed sky (Honkavaara 2013, Hakala 2018, Miyoshi 2018), **radiometric block adjustment gave the most uniform mosaics**.

**Details from the full text that matter for the flight protocol**
- **Single-panel shortcut.** Holding the UAV above one white panel ("simplified ELM") shades much of the sky hemisphere over the panel. This produced a **wavelength-dependent bias of up to 15%**, worst under cloud (Aasen & Bolten 2018). The authors recommend not using it.
- **ELM panels:**
  - Use at least two panels spanning **0–50% reflectance for vegetation**.
  - More panels let you check sensor linearity, and you can hold some panels out purely for validation.
  - Each panel should be **more than 5× the GSD**, with only its centre used to avoid adjacency effects. Panels must be flat, level and close to Lambertian.
  - ELM held for flights **under 30 min under clear sky**, with panels measured at the start and end and interpolated (Miura & Huete).
- **Illumination changes** from fluctuating cloud altered UAV spectra by **more than 100%** (Hakala). That is far larger than any disease effect.
- **On-board irradiance (DLS-type) sensors:**
  - Cosine-response errors grow at low sun.
  - A 10° tilt toward vs away from the sun changed irradiance by about **20%** at SZA 56°.
  - In sunny conditions, platform tilt produced "manifold" errors. The sensor must be levelled, or its data treated with caution in sun.
- **The product is not "reflectance".**
  - Pixels give HCRF/HDRF.
  - Orthomosaics that blend many view angles drift toward albedo-like values.
  - The **blending choice in mosaicking materially changes the product** (Aasen & Bolten). Record the Pix4D/Metashape blending mode and keep it fixed across dates.
- **Sensor types:**
  - Filter-on-chip snapshot cameras measure each band once per 4×4 or 5×5 tile and rely on defocus or interpolation. Their radiometric quality is below that of pushbroom and point sensors. This supports reporting the *native* spectral GSD.
  - Multi-camera systems (RedEdge/Sequoia type) need band-to-band registration, typically about 2 px with 2D transforms. Rolling-shutter cameras are unsuitable on a moving UAV.
- **Geometry:**
  - Target absolute accuracy better than 10 cm; navigation-grade GNSS (5–10 m) is "inadequate".
  - Use 5–13 RTK-surveyed GCPs around the edge of the block, with at least one in the centre.
- **Mandatory metadata (Table 5):**
  - pixel SNR and radiometric resolution;
  - viewing geometry, capture position and capture time;
  - qualitative illumination condition;
  - sensor model and version, and band centres/FWHM (distinguish FWHM from sampling interval);
  - geometric-processing software, version and parameters;
  - the top-of-canopy reflectance method;
  - environmental conditions.
  
  Advised: the direct/diffuse ratio, from a shaded vs an unshaded panel, and the reflectance uncertainty.
- **Wind** is named as an unstudied source of spectral variation at ultra-high resolution. This matters for a tall, flexible mustard canopy at flowering and podding.

**What to take into v3**
1. Use a **multi-panel ELM** (at least 3 grey levels, for example about 5/20/45%; one held out for validation). Place panels in the field during each flight, not under the hovering drone. Measure them at take-off and landing.
2. Fly only under stable sky. Log cloud cover, and **drop or flag any flight with intermittent cloud**. Neither ELM nor a DLS fixes that reliably. If a flight must be kept, use radiometric block adjustment and report that you did.
3. Fix mosaicking software, version and blending mode for the whole season. Extract plot statistics from the orthomosaic, and note that the values are HCRF-like.
4. Add the Table 5 fields to the flight log, including wind speed. Put them in a supplementary table in the thesis.

---

## + Entry 70. Mahlein et al. 2019: full text read

**Corrections to entry 70**
- **The 3-DAI detection was not pre-symptomatic.** *F. graminearum* lesions covering about 1% of the glumes were already visible at 3 dai. Do not cite this paper for "pre-symptomatic" detection.
- **Timing by sensor:**
  - PSSRa/b (HSI) separated inoculated spikelets from 3 dai.
  - ΔT (IRT) from 5 dai.
  - **Chlorophyll fluorescence (Fv/Fm, Y[II]) only from 12 dai**, not 5 dai.
  - MTD from 7 dai, peaking at 12 dai and no longer significant by 21 dai.
  - PRI from 7 dai, not significant at 30 dai. NDVI from 12 dai. WI from 7 dai, still significant at 30 dai.
- **The "89% at 30 DAI for the pairs" figure is wrong.**
  - 89% was the **maximum for HSI alone** (7–21 dai).
  - IRT+HSI rose from 78% at 3 dai to 100% at 12–21 dai.
  - At 3 dai, IRT+HSI was **lower (67%)** than either sensor alone (78%).
  - **Means across dates:** IRT 82, CFI 79, HSI 89, IRT+HSI 90, CFI+HSI 86, all three sensors 87. **Three-sensor fusion was no better than the best pair.**
- **Accuracy figures are coarse.** The SVM was trained on half the samples (5-fold tuning) and tested on the other half, about 9 spikelets. Accuracy therefore moves in steps of about 11%. A change from 78 to 89 is one spikelet.
- **Accuracy fell at 30 dai** because the *controls* senesced. This is the same confound as yellow mustard petals and pod maturation in your late dates.
- **MTD's weak correlation with severity** (pooled Pearson, n = 126) reflects a transient, non-monotonic signal (rises, peaks at 12 dai, fades), not a useless feature.
- **Setting:** greenhouse; cv. Passat; spray inoculation at GS 61–65. Thermal imaging was done at 08:00–09:30 under low light with emissivity set to 1. The authors themselves list field-canopy testing as the next step.

**What to take into v3**
1. **Keep MTD and evaluate it per DAI** (or per growth stage), not pooled across the season. A pooled correlation will understate a transient signal.
2. Cite this paper for **sensor complementarity and timing**, and for the point that **adding a third sensor did not help**. That supports your leave-one-sensor-out ablation and your decision to report the best subset, not "all sensors".
3. Report accuracy with its test n, or a confidence interval. With fewer than about 30 test units per class, a 10-point difference is noise.
4. Expect senescence of controls to cut late-season accuracy. Analyse late dates separately, or model them with growth stage as a stratifier, not as an input.

---

## + Entry 71. Moshou et al. 2005: full text read

**Corrections to entry 71**
- **Setting:**
  - Six 10 × 9 m field plots at Rothamsted, inoculated by placing pots of infected plants at the plot centre.
  - A **buggy-mounted** Specim V9 spectrograph (**460–900 nm**, binned to 20 nm), with a 50% Spectralon reference in the image.
  - Multispectral **fluorescence imaging with xenon excitation**. This needed an opaque shield, and the example images were taken at night. It is not an ambient-light method.
- **Data and split:**
  - 9,800 healthy and 15,700 diseased spectra after a 20 cm moving-window average.
  - **75/25 random split over spectra.** Labels came from patch or plot, so neighbouring spectra from the same plot fall in both training and test sets. **This is pseudo-replication**: all the accuracies are optimistic.
  - Wavebands (680, 725, 750 nm) were chosen by a stepwise F-test **on all the data, before splitting**. That is a selection leak.
- **Results:**
  - QDA on reflectance: 90.2% healthy and 87.25% diseased correct.
  - Fluorescence lesion index (fG > 0.65): 71.4% / 95.65%.
  - Fusion with QDA: 97.8% / 91.1% (reported as 94.5% overall).
  - Fusion with SOM: 98.7% / 99.4%. The SOM was labelled using the training set, which adds optimism.
- The system ran **offline only**; nothing was classified in real time.

**What to take into v3**
- Cite Moshou for the **idea** of fusing reflectance with fluorescence (an early sensor-fusion example). Do **not** cite its accuracy as evidence that fusion works.
- It is also a clean teaching example for your methods chapter. Random splits over spectra or pixels, plus band selection on the full data, inflate accuracy. Your plot-grouped CV with nested selection is the fix.

---

## + Entry 72. Ouhami et al. 2021: full text read

**Corrections to entry 72**
- **The fusion taxonomy is different from what entry 72 says.** Ouhami lists:
  - **measurement (early) fusion**: concatenating sensor feature vectors, not pixel-level image fusion;
  - **feature fusion**: learned per-modality features merged;
  - **decision (late) fusion**: per-sensor decisions combined, simply or weighted;
  - **hybrid fusion**, such as a mixture of experts with a gating network;
  - **tensor fusion** (TFN, and the low-rank LMF);
  - plus multimodal fusion architecture search (MFAS).
  
  Separately, it groups classical fusion into probability-based, evidence-based and knowledge-based methods. Pixel-level (spatio-spectral, pan-sharpening) fusion appears only in the applications summary.
- **It is not a citation for "pixel-level fusion not used".** The survey does not argue against pixel fusion. For that choice, use Maimaitijiang 2020 (feature- vs input-level DNN fusion) and your own registration argument, and cite Ouhami only for the vocabulary (early / feature / decision / hybrid).
- **It is uncritical about validation.** It reports accuracies as found, for example IoT RF at 99.6% on tomato from soil moisture and temperature, AdaBoost at 100%, and ELM at 100%, without discussing splits. Do not borrow any accuracy from its tables.
- **Its disease-fusion examples rest on context variables:**
  - The multi-context network (MCFN, ref 111; 97.5%) fuses images with **season, location, temperature and humidity**.
  - In a plot trial, those act as ID or confound variables (Meyer). This supports your decision to **keep weather out of the model inputs**.
- **One useful negative result (its Table 7, sunflower lodging, not disease):** simply adding NIR bands to RGB **lowered** FCN accuracy (83.8 → 82.4) and SegNet accuracy (84.9 → 83.7) in field 1. Only after resolution fusion did accuracy rise. More bands are not automatically better.
- **Section 3.5:** "Data fusion is only worthwhile if it increases the quality of predictions". It also names misalignment, differing resolutions, missing values and imbalance as the main obstacles.
- The authors note that few IoT-only disease papers exist, and suggest weather data on their own may not predict crop health well.

**What to take into v3**
- Use Ouhami's terms in the fusion slide and chapter: early (concatenation of plot features), feature-level, decision-level and hybrid. Say which one each of your models is.
- Pair the Section 3.5 sentence with Mahlein 2019 (three sensors no better than two) to justify the leave-one-sensor-out ablation.
- For the weather decision, MCFN illustrates the risk: context variables like season and location can carry the label in small trials.

---

## + Short notes: full text read (corrections to the short-notes table)

### `13602481`: Gao et al. 2022, southern corn rust leaf spectra under sunlight
- **Design:**
  - Eight 8 × 3 m plots of one susceptible cultivar (ZD958). Plots 1–6 were spray-inoculated; plots 7–8 were sprayed with water.
  - ASD FieldSpec with a **bare fibre (25° FOV), no leaf clip and no contact probe**. Each leaf was laid flat on black cloth on a board and measured at **5 cm** height (about 2.2 cm spot). A 20 cm height was used for comparison.
  - Readings taken 11:00–13:00 on cloud-free days, with a white-panel reference every 5 min.
  - Severity by visual uredinia cover: healthy; moderate (10–30%); severe (> 30%). Leaf curvature (flat, convex, concave) was recorded as a nuisance factor.
- **Results:**
  - **Leaf curvature shifted reflectance as much as disease did.** Flat-healthy leaves did not differ from concave-moderate leaves at 705 nm. Raw reflectance was therefore judged unusable.
  - Of 10 indices, **PRI was the only one insensitive to curvature and to measuring height**.
  - Single-index RF on PRI gave about **81% OA** on mixed-condition datasets. **Adding further indices to PRI gave no significant gain.**
  - **SWIR indices (HI, SI, DWSI) failed under sunlight.** Solar radiance near 1600 nm is too weak for the bare-fibre setup. The authors conclude that artificial illumination (a contact probe) is "indispensable" for SWIR indices.
- **Weaknesses:**
  - The leaf is the unit. Healthy leaves probably came largely from the water-sprayed plots, which is a plot confound.
  - Indices were screened by ANOVA on the same data later used for RF, with a random 70/30 split repeated 50 times. That is selection leakage plus pseudo-replication.
  - The paper recommends PRI "for the incubation phase" but never measured incubation; only symptomatic leaves were sampled. That is an over-claim.
- **What to take into v3:**
  - For ASD readings in the field, use the **contact probe or leaf clip if you want any SWIR feature**.
  - If you do take bare-fibre readings in sunlight, prefer ratio or normalised indices (PRI, RENDVI, MTCI) and record leaf flatness. Mustard leaves, and white-rust-deformed tissue, are not flat.
  - This is one more paper in which a single well-chosen index matched a multi-index model.

### `f16373a6`: Abdulridha, Batuman & Ampatzidis 2019, citrus canker (lab HSI and UAV HSI)
- **Correction:** the short-notes table calls this "lab HSI verified by UAV". **It is not a transfer test.**
  - The lab and UAV data were analysed separately, with separate classifiers.
  - **The best indices differed:** WI and PRI were best in the lab, ARI and TCARI from the UAV.
  - No lab model was ever applied to UAV data. Cite it as "the same camera indoors and from the air", not as a successful lab → field transfer.
- **Design:**
  - Lab: Resonon Pika L benchtop. 40 leaves per class (healthy, asymptomatic, early, late), with 6 ROIs per leaf. Infected leaves came from 4 orchard trees, 10 per tree, PCR-confirmed.
  - **Healthy leaves came from greenhouse potted plants.** That confounds disease with growing environment, so even "healthy vs asymptomatic" at 94–96% is partly greenhouse vs orchard.
  - UAV: Pika L at 30 m, 10:00–14:00, single grey tarp panel. 20 ROIs per tree; the number of healthy trees is not stated.
- **Validation:** random 70/20/10 (RBF) or 70/30 (KNN) splits **over ROIs**. ROIs from the same leaf or tree sit in both training and test sets. UAV healthy vs infected reached **100%** (RBF), which is pseudo-replicated.
- **Asymptomatic green fruit:** 47%, i.e. chance. The authors report this honestly.
- **What to take into v3:** a clean cautionary example for your net house → field comparison.
  - (a) Healthy controls must be grown in the same environment as the diseased plants.
  - (b) Index rankings can change completely between lab and UAV scales.
  - (c) Transfer is only shown when a model trained at one scale is *applied* to the other.

### `eb347ba0`: Rischbeck et al. 2016, barley yield from spectral, thermal and height fusion
- **Setting:** a **ground vehicle (PhenoTrac4), not a UAV**.
  - Passive tec5 bidirectional spectrometer (352–1000 nm) with a simultaneous irradiance channel.
  - Two oblique infrared thermometers (CWSI, with baselines taken from the coldest and hottest plots in the trial).
  - Ultrasonic and laser distance sensors for height.
  - 12 measurement dates in rainfed, mild-drought and severe-drought trials over 2010–2013, with 9–16 cultivars (historical and modern).
- **Results:**
  - **Thermal added little.** CWSI was collinear with the water-band index R900/R970. It was mostly dropped by stepwise MLR and had loadings below 0.1 in single-date PLSR. The authors write: "the inclusion of thermal-based data and data fusion with spectral information is not recommended" (for single dates).
  - **Height added independent information** and loaded on the second PLS component.
  - Hyperspectral-only PLSR gave validation R² 0.32 on average; adding indices, height and CWSI raised it to **0.39**. The gain was modest, and the authors note that calibration gains "could not fully be confirmed by validation".
  - PLSR beat MLR in calibration but **not in cross-validation** (0.41 vs 0.40).
  - **Pooling years made prediction worse** (R² 0.47 vs 0.72 in single years).
  - Prediction was best under *mild* stress, failed under severe stress (R² 0.15 at CWSI 0.83), and improved at later growth stages.
- **Weaknesses:**
  - Indices were ranked by R² with yield on the full data before modelling (a selection leak).
  - Random 5-fold CV over plots.
  - The sign of the height–yield relationship flipped with the cultivar set (tall historical cultivars yield less). Genotype acts as a hidden variable.
- **What to take into v3:**
  - Supports height or LAI as a **covariate or structural feature**.
  - Also supports a *sceptical* view of thermal: test thermal by leave-one-sensor-out, and expect redundancy with water-band and red-edge indices.
  - Same lesson as Mahlein 2019: report fusion gains from validation only.

### `aff8d422`: Wijayanto et al. 2024, rice BLB from UAV texture, VIs and thermal (West Java)
- **Correction:** the table entry "supports GLCM texture from UAV images" needs a strong qualifier. **The accuracies in this paper cannot be used as evidence.**
- **Design:**
  - 109 field points (10 per plot along a diagonal, 1.5–3 m apart), scored 1/3/5/7 by pest observers. **There were no healthy (score 0) points.**
  - DJI P4M at 70 m (3.7 cm GSD). Altum-PT thermal on a separate VTOL at 100 m (28 cm GSD), flown at 10:00 and 14:00.
  - Values taken as means within a 0.5 m buffer around each point: about 570 MS pixels, but only **about 10 thermal pixels**.
- **Data inflation:**
  - **Most afternoon thermal images of one block were lost.** The authors filled the gap with **500 GAN-generated synthetic rows** (Gretel.ai) learned from the 109 real points.
  - They then applied **SMOTE to reach 1,296 rows** and ran **20-fold CV on the inflated set**.
  - Synthetic rows derived from test points sit in the training folds. The headline RF figures (CA 0.904, AUC 0.984 with all features) are therefore meaningless as generalisation estimates.
- **Selection leak:** the two Haralick features (red-band correlation, green-band cluster shade) and the NDTI built from them were selected by correlation with the BLB score on the full data.
- **What survives:**
  - Haralick features on a 5 × 5 px window (about 19 cm) at 3.7 cm GSD, computed in Orfeo Toolbox, are a usable *recipe*.
  - Texture alone gave RF CA about 0.78 even under these inflated conditions.
  - Afternoon canopy temperature carried the most information. That is consistent with your fixed early-afternoon thermal window.
- **What to take into v3:**
  - If you use texture, compute GLCM features on the native-GSD RGB or MS bands. Select texture features **inside** the CV folds.
  - Never oversample or generate synthetic data before splitting. If you need SMOTE, apply it to the training fold only.
  - Use this paper as a negative example in the methods chapter alongside Moshou 2005.

### `6cb431b3`: Zhang G. et al. 2022, rice leaf blast severity from within-leaf spectral STD (lab HSI)
- **Design:**
  - Leaves were excised from **12 diseased and 2 healthy clusters per date**, from one naturally infected field. Three dates (jointing, booting, heading).
  - Benchtop ImSpector V10E (400–1000 nm) with halogen light.
  - **Severity was computed from the same image** as the lesion-pixel fraction of the leaf (levels 0–4).
  - Feature: per-wavelength **standard deviation of reflectance across all pixels of the leaf**, compared with the mean leaf spectrum.
- **Results:** SVM on STD gave "average accuracy" 97.8 / 92.6 / 92.2% vs 88.9 / 85.3 / 87.3% on mean spectra. PNN showed a similar gain.
- **Problems:**
  - "Average accuracy" is the mean per-class accuracy, which counts true negatives and inflates the figure. The micro-F1 at jointing is 0.94 (raw 0.72).
  - **Test sets are tiny** (18, 38 and 41 leaves). At jointing, the **single level-4 leaf was put in both the training and test sets**.
  - Leaves from the same cluster were randomly split between the sets.
  - The label is lesion area fraction, and pixel STD rises mechanically with the fraction of bright or dark lesion pixels. The result is partly circular: STD measures the same thing as the label.
  - The "noise cancels in the STD" derivation is incorrect. Random pixel noise adds to the variance; it does not cancel.
- **What to take into v3:**
  - Within-plot pixel STD (or a coefficient of variation) is a cheap, legitimate *heterogeneity* feature. Patchy pustules and chlorosis should raise it.
  - At UAV scale, however, the STD of a plot also reflects soil, shadow and yellow flowers. Compute it on a vegetation-masked, flower-masked canopy.
  - Treat it as one feature, not the main feature, and do not cite this paper's accuracies.

### `cb4639c5`: Nguyen C. et al. 2021, grapevine vein-clearing virus (GVCV), plant-level HSI
- **Correction:** the table calls this "asymptomatic detection at plant level; another proof-of-principle". **Read in full, it is mainly a negative result, and a useful one.**
- **Design:**
  - One cultivar (Chardonel), 40 Specim IQ images: 10 per date (4 or 6 healthy, 4 or 6 inoculated) on 4 dates.
  - Handheld images at 1–2 m with a white panel in each scene.
  - Date 1 was imaged from nadir; **dates 2–4 from the side**, because the vines had outgrown the tripod. Imaging times differed by date (10:30 to 15:00).
  - **Split by image:** 24 images for training and 16 held out (3 + 3 and 2 + 2 per date).
- **Results:**
  - Pixel-wise PCA + RF: **5-fold CV on training pixels 85–95%**, but on the **held-out images 78 / 42 / 29 / 59%** for the four dates (74% pooled).
  - VI-based SVM: CV 82–97%, held-out test 66–68%.
  - Image-level 2D/3D-CNN features + RF: **50% on the test set, i.e. chance**.
  - Band-wise t-tests: significant only at 900–940 nm (date 1) and 449–461 nm (date 4). The pooled data needed p < 0.2 to show anything.
- **Why it matters for v3:**
  - The paper shows almost exactly the gap your plot-grouped CV is designed to expose. Pixel-level CV gave 90%+, while a group-held-out test gave near chance on two of four dates.
  - It also shows a **viewing-geometry change** (nadir to lateral) creating an apparent spectral sign flip in the NIR. Keep sensor geometry and flight time fixed across dates.
  - Cite it in the validation section, next to Meyer 2018, as an empirical example of the pixel-CV vs group-holdout gap. Do not cite it as proof that asymptomatic detection works.

### `772c9703`: Sterling & Di Rienzo 2022, rubber SALB severity and photosynthesis from leaf VIS/NIR spectra
- **Design:**
  - Climate room, **20 potted plants**: 2 cultivars (high and low susceptibility) × 5 inoculated + 5 non-inoculated.
  - Leaflets measured at 0, 4, 8, 12, 16 and 20 dai. The 120 "samples" are **the same 20 plants measured repeatedly**.
  - Apogee PS-100 spectroradiometer with a halogen lamp (400–900 nm used). Gas exchange by IRGA (A, E, gs, WUE). Chlorophyll fluorescence after 30 min dark adaptation (Fv/Fm, Fv'/Fm', NPQ, ETR, qP).
- **Results:**
  - Stepwise selection picked 20 wavelengths (19 in VIS: green, orange and red; 1 at 755 nm).
  - Severity classes 0–4: test accuracy 97–100%.
  - Gas exchange predicted with test R² 0.81–0.99. **Fluorescence traits were predicted poorly (R² 0.14–0.74).**
- **Problems:**
  - **Wavelengths were selected by stepwise regression on all 120 samples before the 70/30 split** (a selection leak).
  - The random split is over repeated measures of the same 20 plants (pseudo-replication).
  - **Class 4 exists only for the susceptible cultivar's older (C-stage) leaflets.** Severity is therefore confounded with cultivar and leaf stage; the authors themselves note class 4's anomalously high NIR.
  - The reported net assimilation values are negative for every class, including healthy, which is odd for illuminated leaves. The A predictions (R² 0.99) mostly reproduce the class and leaf-stage separation, not a continuous physiological signal.
- **What to take into v3 (S31, physiology link):**
  - It supports the idea that leaf spectra track gas-exchange changes under a foliar biotroph.
  - It also shows that **fluorescence-based traits are the hard ones to predict from reflectance**. Do not expect Fv/Fm or NPQ to be recoverable from UAV reflectance.
  - If you relate spectra to gs or A from your porometer/IRGA data, model it within date and genotype, or with them as random effects. Otherwise R² will mainly reflect group differences.

### 27ad21b9: Albahli 2025, AgriFusionNet (full text)
- **Data actually used:** PlantVillage lab leaf images (about 54k) were mixed with field drone RGB from a Phantom 4 Pro (2.5 cm GSD) and Sequoia+ multispectral imagery. IoT readings (temperature, humidity, soil moisture and others; about 1.2 M readings every 15 min) came from only **4 farms**. The paper never explains how a PlantVillage leaf image is paired with a sensor row or a drone tile.
- **Split:** random 70/20/10 with SMOTE, plus "stratified 10-fold" and a vaguely described "unseen-region" test (reported accuracy drop 2.1%). SMOTE is applied before or around the split, so synthetic samples can leak.
- **Results:** 94.3% overall. The ablation gives RGB-only 89.4% and RGB+MS 91.0%; the rest of the gain is credited to the IoT branch.
- **Internal inconsistency:** the sample sensor table is dated January–March, but the flights are reported for March–August.
- **Confound:** with 4 farms, the sensor values effectively encode *which farm*, and farm correlates with disease prevalence. The IoT gain is therefore not evidence that the weather helps diagnose a plot.
- **What to take into v3:** background only, and do not cite its accuracy. It supports our decision to keep weather out of the model inputs. If a reviewer asks "why not add microclimate like AgriFusionNet?", the answer is that with few sites or dates, microclimate becomes a site/date ID.

### 59b99203: Patil & Kumar 2022, Rice-Fusion (full text)
- **Data:** 3,200 samples (800 per class × 4 classes). Each is one field image paired with DHT22 temperature/RH, soil moisture and NPK readings taken at capture time. There are internal inconsistencies: 3,600 vs 3,200 samples in different places, and "blast" vs "sheath blight" in the class list.
- **Split:** random 70/20/10, with no grouping by field, date or plant.
- **Results:** sensor-only MLP 91.25%, image-only CNN 82.03%, fusion 95.31%.
- **Key reading:** air temperature, RH and soil NPK at the moment of capture cannot diagnose which disease is on a leaf. A 91% sensor-only score therefore means the classes were collected at different times or places, so the sensor row identifies the *sampling session*, not the disease. This is a textbook sampling confound.
- **What to take into v3:** cite it as a **negative example**. A "sensor-only beats image-only" result is a red flag for confounding. Our safeguards are already in the methodology: plot-grouped CV, no weather or context inputs, and a majority/calendar baseline. This paper is a concrete citation for why the leakage audit exists.

### 7c8733f8: Xu & Wang 2025, wheat pest/disease with environmental-data fusion (Front. Plant Sci., full text)
- **Data actually described:** 407 images from a public Kaggle "Wheat Leaf" dataset (3 classes: healthy, Septoria, stripe rust), augmented. The paper claims these images are combined with temperature, humidity, soil moisture and light readings, but **never says where the sensor data came from or how a sensor record is paired with a downloaded Kaggle image**.
- **Model:** a small CNN (32→64→128 filters) for the images and a Random Forest for the sensors. The text describes both feature-level concatenation and decision-level weighted voting, without saying which one produced the headline result. Split: random 70/15/15 plus "5-fold CV".
- **Results do not match the data:**
  - The confusion matrix reports **8 classes** (wheat rust, powdery mildew, leaf blight, aphid, armyworm, stem rust, FHB, BYDV), each with about 275 samples. That is far more than the 407 images in 3 classes.
  - Table 4 includes a "spectral-only" model (89.8%) although no spectral data are described.
  - The headline is 96.5% in the abstract and Table 5, but 96.7% in Table 4. Training time is 15.3 h in one place and 10.5 h in another.
  - NDVI and MAE are listed as "evaluation metrics".
  - The "feature importance" percentages sum well above 100%.
  - Figure 5 rates the data types by energy use, lifetime and recycling potential, which is irrelevant to the classification.
- **Copy-paste residue:** the text mentions "simulation sites in protein sequences", an "MCI subgroup", and "diabetes diagnosis on CT-scan images". The MCC formula is garbled.
- **What to take into v3:** **do not cite it for any number.** At most, it illustrates that the image+weather fusion literature in plant pathology is dominated by unverifiable or confounded results. That supports keeping weather out of the model and treating it only as context in the discussion.

### 3af85c40: Feng et al. 2020, rice disease detection by HSI + MIR + LIBS fusion (Front. Plant Sci., full text)
- **Material:** detached leaves of two cultivars (Zhefujing83, AD516), inoculated in vitro on Petri plates (blast, sheath blight, bacterial leaf blight, plus a healthy control) and harvested 4 days later with **visible symptoms**. One sample = 6 leaves. That gives 40–56 samples per class per cultivar.
  - The Table 1 footnotes label two different columns as "leaf blight", so the class labels are muddled.
  - MIR (KBr pellets) and LIBS need dried, ground leaf powder. Both are destructive lab methods.
- **HSI:** 400–1000 nm line-scan under halogen light, Teflon white reference. The analysis range is 448–945 nm, with wavelet denoising, and the 6-leaf ROI mean is one sample.
- **Split:** per class, 30 training and 5 validation samples drawn at random; the rest form the test set (52–64 samples). SVM and LR are tuned by 3-fold CV inside the training set. The CNN is trained "until training and validation accuracy reach thresholds", so validation is used for model selection and only the test figures are honest.
  - PCA (enough PCs for 99.99% of the variance) appears to be fitted before the split. This is not stated explicitly, but it would be a mild leak.
- **Results (test set):**
  - **HSI alone is already the best single sensor:** Full-HSI LR 98.1% / CNN 100% (Zhefujing83); LR and CNN 100% (AD516). MIR scores 77–97% and LIBS 67–87%.
  - **Low-level concatenation** (up to 29,894 variables) **did not improve on HSI** and often reduced accuracy. The paper says HSI "dominated", and the extra blocks added irrelevant variance.
  - **Mid-level fusion** (PCA-HSI + PCA-MIR) gave LR 98–100%, roughly equal to HSI alone.
  - **High-level majority voting** gives small gains over the weaker sensors and a robust outcome, because a weak sensor cannot drag the vote down.
  - **ANOVA on the test results:** non-fusion vs mid-level fusion **p = 0.063**, and mid vs high **p = 0.055**. Neither is significant at α = 0.05. The authors' own statistics therefore do not support a fusion benefit.
  - The cultivar changes the results; LIBS in particular differs by cultivar.
- **What to take into v3:**
  1. A clean, quotable example that **fusion did not significantly beat the best single sensor** once tested properly. This supports our rule of reporting fusion gains with paired tests over plot-grouped folds, against the best single-sensor model.
  2. Raw concatenation of blocks with very different dimensionality is dominated by one block. Fuse at feature level, after per-block extraction and scaling, as v3 already does.
  3. Decision-level voting is robust to a weak modality. It is a useful comparison for Task B.
  4. This was detached-leaf, visibly symptomatic, destructive lab work, so it says nothing about canopy-scale or pre-symptomatic detection.

### 543b9f0b: Zeng, King, Richardson & Shan 2017, UAV point spectrometer + multispectral camera fusion to estimate hyperspectral imagery (Remote Sens. 9:696, full text)
- **System:** a hexacopter carrying a Tetracam miniMCA (bands at 490, 550, 680, 720, 800 and 900 nm; 10 nm FWHM) and an Ocean Optics STS-VIS point spectrometer.
  - The spectrometer covers 350–800 nm, with a 1.5° FOV and 0.2 s integration. Its footprint is 0.78 m at 30 m altitude and 1.3 m at 50 m, about 48 camera pixels across.
  - A skyward spectrometer with a cosine corrector logged irradiance, and a Spectralon panel was measured before and after each flight.
  - There were two clear-sky flights in one day over tomato (30 m) and corn/soy (50 m).
- **Alignment:**
  - Spectrometer reflectance is convolved with each camera band's transmittance function.
  - The camera pixels inside the footprint are averaged.
  - The time shift (±10 s) and pixel offset (±100 px) are then searched for the maximum R² between the two.
  - **Result:** Δt = −0.2 s and Δx = 45 px at Site 1 (R² = 0.95). Δt = −1.2 s and Δx = 85 px at Site 2 (R² = 0.71). The 45 px offset equals **a whole footprint diameter, caused by only a 1.4° boresight misalignment** of a "visually aligned" mount.
  - A two-step search (time first, then space) found the same solution about 60× faster.
- **Fusion:** PCA-based imputation (trimmed scores regression) or Bayesian imputation predicts an 840-band spectrum for every camera pixel from 5 bands. Evaluation used 21 or 43 **randomly** held-out spectrometer samples from the *same flight*, so the test samples are spatially autocorrelated with the training samples.
  - Mean absolute error was about **17% of the observed reflectance** (ME ±3%, RMSE about 0.028).
  - Spline interpolation from the 5 bands failed (MAE above 110%).
  - **The largest residuals were at 680–700 nm, the red edge.**
  - At least about 50 paired samples were needed for a stable RMSE.
  - The mosaic georeferencing error was 1.99 m.
- **Demo:** a PRI map (531/570 nm) is computed from the *predicted* cube, although the camera has no band near 531 or 570 nm.
- **What to take into v3:**
  1. **Do not derive narrowband indices (PRI, red-edge ratios) from multispectral-predicted "hyperspectral" pixels.** The predicted spectrum is a linear function of the measured bands (via the PCA latent space), so it adds no independent information. Its error is largest exactly in the red edge, where the disease signal sits. Any narrowband index must come from a sensor that actually measures those bands.
  2. **Footprint co-registration matters for ground or point spectra.** When we compare spectroradiometer or ASD spectra with UAV pixels, compute the footprint from FOV × height, average the pixels inside it, and check the boresight or GPS offset. A degree or two of misalignment moves the footprint off the target plant.
  3. **For cross-sensor checks, convolve the field spectra with the camera's spectral response functions** before comparing them with the UAV multispectral reflectance. This is a cheap radiometric validation step to list in the methodology. It complements Aasen's checklist.
  4. Its random held-out validation within one flight is optimistic. This is the same pixel/ROI leakage issue we avoid with plot-grouped CV.

### 6a2ab7de: Syeda et al. 2025, wheat rust detection and severity with Xception + Lab thresholding (Plant Cell Environ. 48:4126, full text)
- **Data:** the public Yellow-Rust-19 dataset (Turkey). It has 15,000 proximal single-leaf images in 6 expert-scored severity classes (healthy, R, MR, MRMS, MS, S; 2,500 each). There are no field data of their own; the one outdoor canopy image is a qualitative illustration.
  - The abstract wrongly attributes stripe rust to *P. triticina*.
- **Classifier:** a binary (healthy vs diseased) Xception with transfer learning from ImageNet. The diseased training images were taken **mostly from the MS and S classes**, deliberately because their symptoms are clearer. Training uses about 2,000 images per class, validation 500 per class, and a separate 900-image test set split into three balanced 300-image scenarios.
- **Results by severity, which is the useful part:**
  - Healthy vs severe: 90.0% accuracy.
  - Healthy vs moderate: 83.4%.
  - **Healthy vs slight: 63.4%**, with 60 of 150 slightly diseased leaves called healthy. That is close to the 50% chance level on a balanced set.
  - The "86% overall" figure averages over the three scenarios.
- **Severity estimate:**
  - GrabCut foreground extraction needs **a manually drawn rectangle per image**, so it is not automated.
  - Otsu thresholding on the Lab **a*** channel then separates green from yellow, and the severity ratio is diseased pixels / leaf pixels. Classes come from arbitrary cut-offs: <0.3 slight, 0.3–0.6 moderate, 0.7–1 severe. The 0.6–0.7 range is left undefined.
  - **The severity ratio is never validated against the dataset's own expert severity classes.** Only the GrabCut mask quality is reported (mean IoU about 90.7% on 200 images).
- **What to take into v3:**
  1. **A clear, citable example of the early-stage generalisation gap.** A model trained on obvious (late) symptoms drops to near chance on slight infections. v3 should (a) include early and low-severity plots in training, not only peak-symptom dates, and (b) **report performance stratified by severity class or DAS stage**, not only pooled. This directly supports our per-stage reporting for Task C.
  2. **For mustard white rust, a*/b* thresholding is the wrong colour axis.** White rust pustules are white or cream: high L*, low chroma. They are not yellow or orange like rust. A Lab green–yellow split would miss them, and chlorotic halos would be confused with senescence. If we use proximal RGB leaf images for ground-truth severity, segment on L* and chroma (or train a small segmenter) and **validate the pixel ratio against visual PDI scores** before using it as a label.
  3. Colour-ratio severity is only a valid label after it has been checked against the reference scoring. This paper shows the failure mode: no validation at all.

### ee17403f: Xie, Shao, Li & He 2015, tomato early/late blight by leaf hyperspectral imaging (Sci. Rep. 5:16564, full text)
- **Material:** detached leaves of one cultivar (Zheza 809) inoculated with agar plugs. Mock-inoculated healthy controls were **kept in a separate growth chamber** (same 24 °C and 90% RH settings). Leaves were collected at about 48 h, **once small spots had appeared**: 120 healthy, 120 early blight and 70 late blight.
- **Imaging:** a 380–1023 nm line-scan (Specim V10E) under halogen light, Teflon white reference, analysed over 400–1000 nm.
  - Each sample is a **manually placed 20×20 px ROI on the lesion** (or the corresponding area for healthy leaves), averaged.
  - Split: every third consecutive sample goes to the test set (207 train / 103 test).
  - SPA picked 5 wavelengths: 442, 508, 573, **696 and 715 nm**.
- **Results:**
  - Full-spectrum ELM: 100% train and test.
  - SPA-5 ELM: 97.1% test. All 3 errors were late blight.
  - Single bands: 715 nm was best at 77.7%; the others 57–60%.
  - **GLCM texture** from the same 20×20 px ROI was weak: individual features 53–72%, and all 40 features combined only 60.2%.
  - Reflectance was lower in the NIR for diseased leaves, and the 970 nm water feature was weaker.
- **Reading:** the near-perfect spectral accuracy is for *visibly lesioned tissue vs healthy tissue*, from ROIs chosen by eye on the symptoms. It is symptom recognition, not early detection.
  - The controls came from a different chamber, which is the "same-environment controls" confound already in our list.
  - Leaves from one inoculation batch are pseudo-replicates, so a systematic every-third split does not test generalisation.
- **What to take into v3:**
  1. The red-edge picks (696/715 nm) agree with the other HSI papers. Cite them as supporting evidence for red-edge features, not for accuracy.
  2. **Texture computed on tiny lesion-centred ROIs carries little information.** In v3, texture or heterogeneity features are computed over the whole masked plot canopy (within-plot STD/GLCM), which is a different and more defensible use.
  3. A further citation for why healthy and diseased material must share the same environment. In our field design, healthy (protected) plots are interspersed in the same blocks.

### cb4d7aad: peach bacterial shot-hole severity grading by leaf HSI (Agriculture 2026, 16:2314, full text)
- **Material:** 163 detached leaves from one orchard (Beijing) in one season, imaged within 2 h of picking.
  - Imager: SOC710 (400–950 nm, 218 bands) in a dark box under halogen light.
  - Grades 0–4 follow the industry standard (lesion % of leaf area: 0, ≤5, 5–25, 25–50, >50). The lesion area was **delineated in ENVI and graded independently by two assessors, with disagreements re-examined**.
  - Each leaf gives 6–10 ROIs **on the chlorotic halo around the holes**, 1,270 ROI spectra in total.
- **Validation (the reason this paper is worth reading):**
  - The split is **leaf-disjoint**: 129/17/17 leaves stratified by grade. Every scaler, wavelength selection and hyperparameter is fitted on the training leaves only.
  - The authors measure the **within-leaf ROI-spectrum correlation at 0.998**, so the effective test n is **17 leaves, not 127 spectra**.
  - They report spectrum-level, leaf-vote and leaf-mean accuracy, plus a **cluster bootstrap over leaves** and **repeated grouped 5-fold CV over all 163 leaves**.
  - Pairwise model rankings are explicitly called descriptive. The best feature-subset pairings were picked on the test set, and the authors say so.
- **Results:**
  - Best full spectrum: SNV + Elman RNN at 77.2% spectrum-level, 100% leaf-vote and 94.1% leaf-mean. SNV + LR scored the same 77.2% / 94.1%.
  - **Linear models (LR, LDA) matched the deep nets.**
  - SG + first derivative clearly beat raw spectra for the SVM (+8.7 points).
  - Errors are almost all between **adjacent grades**. Grade 4 was the worst under the full spectrum, but with only 3 test leaves it is not interpretable.
  - **Reduction to 10 bands cost 10.2 points at spectrum level and 5.9 at leaf level.** The best subset was SISS at 66.9%; SPA and IRIV were weakest, at about 50–55%.
  - **With 10 bands, Grade 0 (healthy) became the hardest class** (mean 0.45 and sometimes 0.00), because band selection discarded the visible bands that separate healthy from mild.
  - The red edge around 731–736 nm was picked by 5 of the 8 selectors.
  - The authors note the "much lower than ROI-as-independent" numbers themselves.
- **What to take into v3:**
  1. **A model for our reporting section.** Use the grouping unit (our plot, their leaf) as the statistical unit. State the effective n. Use a cluster bootstrap over plots for the CIs and repeated grouped k-fold over all plots. Call model rankings within the CI "descriptive". Cite it alongside the LLO/plot-grouped CV references, because it shows in one dataset how ROI-as-independent inflates performance.
  2. **Ordinal structure:** severity grades get confused with their neighbours. For Task C (severity), report the adjacent-grade confusion, and consider ordinal or cost-sensitive loss or regression on PDI instead of nominal multi-class.
  3. **Band reduction has a measurable cost, and it lands first on healthy-vs-mild.** That is exactly our early-detection boundary. Do not assume a 5–10-band subset preserves early discrimination; test the reduced band set against the full set within the same plot-grouped folds.
  4. The reference grading (planimetric lesion % plus two independent assessors and reconciliation) is a good template for our leaf-level PDI ground-truth protocol.

### d48d33f5: Yuan et al. 2022, mouldy peanut detection by SWIR HSI with an embedded band-selection CNN, "PCNN-FS" (Comput. Electron. Agric. 197:106963, full text)
- **Material:**
  - Three market peanut varieties. "Mouldy" kernels were incubated at 37/28 °C and **90% RH** for 20 days (short-term) or 30 days (long-term). The **healthy controls were stored dry and ventilated**.
  - Imaging used a HySpex SWIR-320 (960–2568 nm, 288 bands).
  - Training images held 2,510 kernels; a **separately scanned mixed tray of 1,078 kernels** served as validation. This is a better split than most papers, because it uses different images.
  - Aflatoxin B1 test strips confirmed the labels: every healthy kernel was negative and every incubated kernel positive.
- **Method:** a patch-based CNN with a first depthwise layer whose per-band weights are L1-penalised, so band selection is learned jointly with the classifier. The penalty t trades accuracy against band count, and the authors track the stability of the selection over epochs with a "differential spectral angle".
  - At t = 10⁻² the selected bands were 988, 1321, 1933, 2234 and 2563 nm.
- **Results (pixel/patch-level, validation set):**
  - Short-term mouldy vs healthy: PCNN-FS on 5 bands 97.3%, full-band PCNN 98.0%, 1D-CNN 91.9%, SPA-SVM 83.2%.
  - Long-term mouldy vs healthy: 98.75% (PCNN-FS on 5 bands).
  - Adding GLCM texture to SPA/CARS bands gave about +4%.
- **Critique:**
  - The treatment differs from the control in **moisture history** (90% RH vs dry storage), and 2 of the 5 "key" bands are water bands (988 nm O–H, 1933 nm O–H). Part of the separation may therefore be kernel moisture, not mould.
  - Accuracy is per patch, not per kernel. The paper is off-topic for crop canopies (stored kernels, SWIR).
- **What to take into v3:**
  1. **Embedded (learned) band selection with an L1-penalised input layer** is a neat alternative to filter selectors (SPA/CARS). For our pseudo-image networks in Tasks A/B, a per-band gating layer gives built-in band importance. It must still be fitted inside each training fold.
  2. Another clear treatment-environment confound: healthy and diseased material kept under different humidity. Add it to the confound citations alongside Xie 2015.

### e4bdc228: Wang Xinming et al. 2023, YOLOv4 vs YOLOv7 for leaf disease (AgBioForum 25(1):58–67, full text)
- **Data:** PlantVillage only (lab images of single leaves on a plain background), using its own train/test lists. The class table is inconsistent: for example "Cedar apple rust" has 220 training and **5** test images.
  - The paper never describes how bounding boxes were annotated for an image-classification dataset.
  - Training: 224×224 input, LR 0.001, up to 3,000 epochs.
- **Results:** a single summary table. YOLOv4: precision 0.74, recall 0.62, F1 0.70, mAP 0.79. YOLOv7: 0.82, 0.78, 0.80, 0.82.
  - There are no per-class results, no IoU threshold for the mAP, no confidence intervals and no field test.
  - Most of the text is generic background and architecture description. The architecture comparison table is copied from the COCO benchmark.
- **What to take into v3:** essentially nothing quantitative. At most, cite it as an example that even on PlantVillage, detection-style mAP for lesion localisation is only about 0.8, much lower than the 99% classification accuracies usually quoted. Not needed in the thesis.

### a2333490: Prateeksha & Lepakshi 2025, rice blast "detection and assessment" with DL on remote sensing (J. Crop Health 77:171, full text)
- **Data actually described:** MODIS NDVI/EVI (500 m, 16-day) and LST (1 km, 8-day) over Raichur district, Karnataka, 2015–2021. CNNs (VGG16/19, ResNet152V2, InceptionV3, plus a "modified dense head") were trained on index images, but:
  - **There is no ground-truth disease survey.** The paper never says where blast incidence or "Grades 1–4" labels came from, or how many samples or fields there were. A 500 m pixel cannot resolve rice fields, let alone leaf blast.
  - A temperature-based "disease risk index" from LST is described but not validated.
  - The split is not described. The transfer models overfit badly (train about 95–98%, validation about 59–79%), and "our model" gets about 75–91% train and 66–87% validation.
- **Inconsistencies:**
  - The abstract and conclusion give "91.04% validation / 86.31% training", while Table 6 gives 91.30% training / 86.56% validation.
  - The conclusion talks about **rice yield forecasting with LAI regression** and **Sentinel-2**, neither of which appears in the methods.
  - The per-grade table (Grade 4 recall 0.69) has no stated sample counts.
- **What to take into v3:** **do not cite it for any result.** At most it is a negative example: coarse-resolution satellite VIs have no plot-level ground truth and cannot support disease grading claims. That supports our choice of cm-scale UAV data with plot-level visual PDI as the reference.

### c5f46cf5: Li, Wu, Wang et al. 2025, stride attention + RGB/MS cross-attention for UAV drought, pest and disease detection (Agronomy 15:1199, full text)
- **Data:**
  - A DJI M300 carrying a Zenmuse P1 (RGB, 4000×3000) and a MicaSense RedEdge-MX (5 bands), hardware-triggered. Flights at 50 m in Dalad Banner, Inner Mongolia (wheat, maize), June–September 2024. The text says 48 missions, but Table 2 lists 22 dates. A reflectance panel was imaged before and after each flight.
  - There are 6 classes: drought mild/moderate/severe (from TDR soil moisture at **5 plots** plus weather), pest (traps, larval density, leaf damage), "disease stress" (**the disease is never named** and its labelling is never described), and normal.
  - Experts drew polygons on the orthomosaics. **3,200 single-class patches** were cropped from the raw RGB and MS frames.
  - The paper states the data are partly "**from the Internet**".
- **Split:** random 7:2:1 over patches, with "5-fold CV during training". Patches from the same polygon, plot and flight therefore fall in both training and test sets. Drought classes are defined per plot, so plot identity effectively *is* the label. This is classic spatial leakage.
- **Results:**
  - Full model: accuracy 93.2%, F1 92.7%.
  - Ablation: **RGB only 76.8%, RGB+MS without cross-attention 84.6%, with cross-attention 93.2%**.
  - But when the same cross-attention module is added to VGG16, ResNet50, EfficientNet-B0 or ViT, it gains only **+1.6 to +2.1 points**. The +8.6 point gain inside their own model is therefore not consistent with the module's effect elsewhere.
  - The paper never explains how the RGB and MS patches (different resolutions and lenses) were co-registered for patch-level fusion.
- **What to take into v3:**
  1. A design reference for **RGB-as-query / MS-as-key-value cross-attention** if we try attention fusion in Tasks A/B. The +8 point gain should not be cited as evidence.
  2. **Using its own numbers:** a fusion module's benefit should be measured as the gain on a fixed backbone (+2 points here), not as the gain of a new architecture over a weaker baseline. That is our rule of comparing fusion against the best single-sensor model on the same pipeline under plot-grouped CV.
  3. The RGB-only → RGB+MS gain (76.8 → 84.6) fits the general pattern that spectral bands add to RGB for stress. Under a random patch split, though, part of that gain could come from plot or flight identity.
  4. Another example where weather and soil-moisture "labels" are defined per plot. Keep weather out of the inputs.

### 885b73ab: Aldakheel, Zakariah & Alabdalall 2024, YOLOv4 for leaf disease (Front. Plant Sci. 15:1355941, full text)
- **Data:** PlantVillage (lab leaves on plain backgrounds), split into "PlantVillage-A/B", plus mango and bean images "collected from the website". Split: random 90/10 (text elsewhere says train/validation/test). Augmentation: histogram equalisation and horizontal flip.
- **Results:** "99.99% accuracy". Every metric (accuracy, precision, recall, F1) is reported as about 0.99–1.0. The text is internally garbled (for example "F1 ... achieves an impressive 4."). There is no field test and no leaf-, plant- or source-level grouping.
- **What to take into v3:** nothing quantitative. It is the textbook case of PlantVillage saturation: near-100% accuracy on lab images says nothing about field or UAV performance. Cite it, if at all, only as an example of that gap.

### 63e49706: Dai et al. 2024, DFN-PSAN fine-grained field leaf disease recognition (Comput. Electron. Agric. 216:108481, full text)
- **Data:** the authors deliberately **avoid PlantVillage** and use three in-field image datasets:
  - Katra-Twelve (12 tree species, healthy/diseased leaves).
  - BARI-Sunflower (downy mildew, leaf scars, grey mould, fresh).
  - FGVC8 Plant Pathology 2021 (apple; scab, rust, frog-eye, powdery mildew and "complex" multi-disease).
- **Pre-processing:** denoising, brightness/contrast adjustment, and a second stage of **"weather augmentation"** (simulated rain, fog, snow and shadow).
- **Model:** a YOLOv5-backbone classifier with multi-scale pyramid split attention.
- **Split:** random 8:1:1 per dataset, plus a 4-fold check. The split is image-level, and the photos come from the same trees and orchards, so it is not grouped by tree or site.
- **Results:**
  - Average accuracy and F1 above 95.3% on all three datasets: Katra-Twelve about 98.4%, BARI-Sunflower about 94–97%, FGVC8 about 95%.
  - Weather augmentation added about +0.7 to +2 points, with the most help on FGVC8, the most complex set.
  - Fold-to-fold variation was largest on FGVC8.
  - The authors themselves note that classical CNNs were "not necessarily worse" than Transformers on field data.
- **What to take into v3:**
  1. A reasonable citation for "**field images are harder than PlantVillage**" and for testing on field-collected sets.
  2. **Synthetic weather/illumination augmentation** (fog, shadow, brightness) is a cheap robustness tool. For our RGB-based pseudo-image Tasks A/B, consider brightness or shadow augmentation **only on training folds**, as a check against date and illumination differences between flights. Do not apply it to the multispectral reflectance channels, where it would break the radiometry.
  3. Random image-level splits remain a limitation, so its accuracies are not field-transfer numbers.

### ab71b0df: He, Li & Jin 2025, SADF-Net + RAADA "time-series prediction for precision crop protection" (Front. Plant Sci. 16:1575796, full text)
- **Claim:** a CNN+RNN+attention network that fuses satellite, IoT and weather time series, plus a reinforcement-learning decision module for irrigation and pest control.
- **What is actually evaluated:** classification accuracy on **PlantVillage** (static lab leaf images, about 97%), "OpenAg" (about 94%), a "Soil Moisture" dataset (about 89%) and "GLAM".
  - None of these is a time series of the same fields with satellite+IoT+weather inputs. The data table lists PlantVillage as 256×256 RGB images.
  - The RL module is not evaluated against a real management outcome.
- **Template residue:** the ablation text describes "datasets with diverse **action categories**, such as OpenAg" (copied from action-recognition papers), and the roles of the "Spatial Feature" and "Temporal Dependency" modules are swapped in the text. The p-values come from paired t-tests with no stated unit.
- **What to take into v3:** **do not cite it.** The architecture description does not match the evaluation. If anything, it is another example that "multimodal + weather" claims in this literature are often not backed by the data actually used.

### 7fa3f23f: GPR estimation of fine-root traits in winter wheat and energy cane, four Texas sites (Plant Soil 2018, 423:517–531, full text; off-topic)
- **What it is:** a 1600 MHz ground-penetrating radar (GSSI SIR-4000) scanned along 3 m transects per plot. Radargram pixel-intensity indices were regressed against soil-core root biomass, length and surface area.
  - Sites and plots: Amarillo irrigated (59 plots, 10 wheat varieties) and dryland (20); Uvalde (12); Dilley (28 points); Weslaco energy cane (33 plots).
- **Findings:**
  - The GPR signal related to fine-root traits **only in moist soil**. Relations held in irrigated Amarillo and wet clay at Uvalde, but not in the dryland plots or the dry sandy Dilley and Weslaco soils.
  - Soil moisture itself strongly affects the GPR signal, and the authors could not separate soil texture from moisture.
  - Average pixel intensity was the most useful index.
- **What to take into v3:** **not relevant to white-rust sensing** (below-ground, not canopy). It only illustrates a general sensing lesson already covered: a background variable (here soil moisture) can dominate the sensor signal and must be measured or held constant. Keep it out of the thesis literature review unless root phenotyping is discussed.

### 73527cc2: Anitha Jude et al. 2021, review of hyperspectral–multispectral image fusion (Earth Sci. Inform. 14:1685–1705, full text)
- **Scope:** a methods catalogue for HS–MS **resolution-enhancement fusion**, combining a low-spatial-resolution HSI and a high-spatial-resolution MSI into a high-resolution HSI. It covers:
  - pan-sharpening extensions (G-GSA, G-LMMSE, RIBSR);
  - Bayesian and wavelet methods;
  - matrix/tensor factorisation and unmixing;
  - sparse/dictionary methods;
  - CNN and deep models.
- **Evaluation practice described:** almost every method is tested with **Wald's protocol on simulated data**. A reference HSI is blurred and down-sampled to make the "low-res HSI", and spectrally degraded with a known response function to make the "MSI". Methods are then scored with PSNR, RMSE, SAM, ERGAS, UIQI and SSIM on benchmark scenes.
  - Real cross-sensor issues (misregistration, unknown PSF/SRF, acquisition-time differences) are named as the main open problems but are rarely tested.
  - There is no agricultural or disease application with validation.
- **What to take into v3:**
  1. This is a different kind of "fusion" from our feature- and decision-level sensor fusion. If the thesis literature review uses the word "fusion", separate **resolution-enhancement (pixel-level) fusion** from **information fusion for classification**, so examiners do not conflate them.
  2. As with Zeng 2017, a fused or sharpened "hyperspectral" product inherits the errors of the model and the band response functions. Do not derive narrowband disease indices from it without independent validation.
  3. Low priority for the thesis. Cite it only for the terminology or the SAM/ERGAS quality metrics if needed.

### 175786e0: Tang et al. 2024, "Multimodal Alignment and Fusion: A Survey" (arXiv 2411.17040, full text)
- **Scope:** a general ML survey, dominated by vision–language work (CLIP-style contrastive pre-training, LLaVA-type adapters, LAION-5B/WIT/RS5M datasets). It is not about remote sensing or agriculture apart from a few remote-sensing VQA and segmentation citations.
- **Structure:**
  - **Alignment:** explicit (similarity matrices, dynamic time warping, canonical correlation, optimal transport) vs implicit (graphical models; neural networks with attention or a shared latent space).
  - **Fusion:**
    - by timing: early (feature level), late (decision level), hybrid;
    - by mechanism: kernel-based, graphical-model, encoder–decoder (data-, feature- or model-level), attention-based (cross-attention, adapters).
  - The authors note that modern methods mix levels, so a rigid early/late taxonomy breaks down.
  - Open challenges listed: alignment/misregistration, noisy or missing modalities, modality imbalance (one modality dominates training), data bias, and compute cost.
- **What to take into v3:**
  1. A citable general source for the **early / late / hybrid** terminology and for "**alignment before fusion**". For us, alignment means co-registering the RGB, multispectral and thermal orthomosaics to the same plot polygons and the same flight date before any feature- or decision-level fusion. Report the co-registration error.
  2. **Modality imbalance** (one strong modality dominating) is the deep-learning version of Feng 2020's "HSI dominated the concatenation". It supports our leave-one-sensor-out ablation and per-block scaling.
  3. Do not cite it for agricultural performance claims; it has none.

### 8b55d081: Zhu, Lin et al. 2024, "Intelligent agriculture: deep learning in UAV-based remote sensing imagery for crop diseases and pests detection" (Front. Plant Sci., review, full text)
- **Content:**
  - A bibliometric overview (keyword and author co-occurrence, 2018–2024; the hot spots are "UAV", "remote sensing" and "deep learning").
  - A tour of platforms and sensors: RGB for morphology, cover, height and lodging; multispectral VIs (NDVI, OSAVI, NDRE, GNDVI, LCI); hyperspectral (UHD185); thermal for canopy temperature.
  - A list of ML and DL algorithms (BPNN, ELM, SVM, RF; CNNs, U-Net, YOLO, transformers; a closing section on LLMs and foundation models).
  - Application vignettes: wheat yellow rust (DFUNet on MS), powdery mildew (RGB severity; HSI+thermal+RGB-texture fusion), citrus HLB, apple fire blight, corn tar spot, chestnut.
  - Typical reported accuracies (80–95%) are quoted from the original papers **without discussing their validation design**.
- **Limitations the review itself names:** a large gap between UAV and lab images (its Fig. 4); weak generalisation of DL models; small and costly annotated datasets; residual noise in UAV products; sensor cost.
- **What to take into v3:** useful as a **broad background citation** for "UAV RGB+MS+thermal is the dominant sensing setup for crop disease" and for listing the standard VIs. Its accuracy tables are not evidence of field performance, because no validation design is assessed. Our methodology's emphasis on plot-grouped CV and multi-date testing addresses exactly the "weak generalisation" problem the review flags. Cite it for the problem statement.

### a301c7a3: Zandi et al. 2025, systematic review of multi-mode analytics for plant stress evaluation (Front. Plant Sci. 16:1545025, full text)
- **Method:** PRISMA-framed. Web of Science (1,956 records) and PubMed (418), 2002–2024, giving 2,368 after de-duplication. The final included count and the quality/risk-of-bias assessment are not reported in a usable way. The synthesis is narrative, not a meta-analysis.
- **Content:**
  - Catalogue of modes: VIS-NIR and hyperspectral reflectance; chlorophyll fluorescence (Fv/Fm, NPQ, the 685/740 nm peaks; hyperspectral fluorescence imaging); thermal LWIR (canopy temperature, transpiration); Raman; image-based phenotyping.
  - A table of indices (REVI, CI-red-edge, PRI, xanthophyll index, fluorescence ratios) with physiological meaning.
  - **Low/mid/high-level fusion** (raw / feature / decision) with examples, plus "spectral-temporal fusion".
  - Stated gaps: hardware variability and **lack of standardisation** across devices, application-specific preprocessing, single-mode methods missing multiple stressors, and the need for integrated devices (including space agriculture).
- **What to take into v3:**
  1. A convenient **review citation for the physiological rationale of each modality**: reflectance for pigments and structure, fluorescence for photosynthetic function, thermal for transpiration. It also gives the low/mid/high fusion vocabulary, consistent with Feng 2020 and the alignment survey.
  2. Its standardisation point supports our radiometric protocol (Aasen-style metadata, panel ELM) and reporting the sensor and processing chain in full.
  3. Being narrative with no quality scoring, it should not be cited for "fusion improves accuracy by X%".

### e56e9f44: Samadzadegan, Toosi & Dadrass Javan 2025, critical review of multi-sensor and multi-platform RS data fusion (Int. J. Remote Sens. 46(3):1327–1402, full text)
- **Scope:**
  - Over 950 papers on fusing visible, MS/HS, SAR, LiDAR, thermal, spectrometer and geophysical data across satellite, manned-aircraft and UAV platforms.
  - **Feature-level fusion is the most used**, ahead of pixel- and decision-level. Satellite fusion is more common than UAV fusion. Precision agriculture was an early adopter.
  - Summary tables list UAV RGB + MS (Sequoia, RedEdge, Altum) + thermal (FLIR Vue Pro, Zenmuse XT2) setups for LAI, yield, stress and tree detection.
- **The seven fusion guidelines (worth quoting):**
  1. Acquire the data simultaneously, or as close in time as possible.
  2. Co-register the datasets to avoid pixel misalignment.
  3. Use true orthorectification.
  4. Keep the spatial resolutions within a comparable **interpretability range**, so that objects identifiable in one dataset are identifiable in the other (GRD/NIIRS argument).
  5. Use spectrally standard sensors for spectral applications.
  6. For resolution enhancement, the high-resolution bands must cover the low-resolution bands.
  7. **Normalise radiometric inconsistencies** before fusion (relative radiometric normalisation or sensor harmonisation).
  - It also notes that even after georeferencing, UAV–satellite registration errors persist and hurt fusion when the GSD ratio is large.
- **What to take into v3:**
  1. **Cite it for our sensor-fusion pre-conditions.** Our protocol already does most of this: RGB, MS and thermal are flown on the same date in a short window, all orthomosaics are co-registered to the same GCP set and plot polygons, and reflectance is calibrated with a panel ELM. Make the checklist explicit in the methodology and report the RMSE of co-registration between the RGB, MS and thermal mosaics.
  2. Point 4 matters for **thermal**: thermal GSD is several times coarser than RGB or MS. Fuse at the **plot level** (plot-mean features), not the pixel level, which is what v3 does. Note it as a deliberate choice that follows this guideline.
  3. Feature-level fusion being the dominant, well-supported choice justifies v3's main fusion route. Decision-level fusion is kept as a comparison.

## + Synthesis of the 28 short-notes papers after full-text reading
- **Usable as substantive citations:**
  - Feng 2020 (fusion not significantly better than the best single sensor; HSI dominated the concatenation).
  - Zeng 2017 (footprint co-registration; do not compute narrowband indices from MS-predicted spectra).
  - The peach shot-hole 2026 paper (a model for leaf- or plot-disjoint reporting, cluster bootstrap, effective n).
  - Syeda 2025 (accuracy collapses on slight infections; report results by severity).
  - Xie 2015 and Yuan 2022 (healthy vs treated kept in different environments, the confound).
  - Dai 2024 (field datasets, weather augmentation).
  - Samadzadegan 2025 (fusion guidelines).
  - Zandi 2025 and Tang 2024 (fusion terminology, physiological rationale).
  - Zhu 2024 (background on UAV disease sensing).
  - Plus the seven corrected earlier in this section.
- **Negative examples only** (cite only to illustrate pitfalls, never for numbers):
  - AgriFusionNet, Rice-Fusion, Xu & Wang 2025 (weather/IoT "fusion" confounded with site or time, or not traceable).
  - Prateeksha 2025 (MODIS with no ground truth).
  - Li 2025 cross-attention (random patch split; inconsistent gain).
  - Aldakheel 2024 and Wang 2023 (PlantVillage saturation).
- **Do not cite:**
  - He 2025 SADF-Net (the evaluation does not match the method).
  - The GPR roots paper (off-topic).
  - The HS–MS fusion review (Anitha Jude 2021), except for terminology.
- **Recurring lessons that strengthen v3:**
  1. Plot-grouped CV and the effective-n statement.
  2. Weather and context stay out of the inputs.
  3. Fusion gain is reported against the best single sensor on the same pipeline, with paired tests.
  4. Results are reported per severity or stage, especially healthy vs mild.
  5. Healthy controls come from the same environment.
  6. A co-registration and radiometric checklist comes before fusion.
