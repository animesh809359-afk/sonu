# Speaker notes for the 50-slide ASD 2025-26 leaf-analysis deck (Tasks A and B only).
# Each note: purpose, method, references (what the study did and why it is followed), output.
# A reference is described in full where it first appears; later notes only name it.

NOTES = {
1: """PURPOSE – Introduce the leaf-level analysis of the 2025-26 ASD spectra of Indian mustard leaves with white rust (Albugo candida).

WHAT WAS DONE – Every sampled leaf was measured with an ASD FieldSpec spectroradiometer fitted with a leaf clip (a contact probe with its own light source; 350–2500 nm at 1 nm) and graded visually on the 0–9 leaf scale. The spectra were analysed with the updated methodology in steps L1–L7: leaf table and checks (L1), split by plot (L2), pre-processing (L3), published indices and red-edge parameters (L4), continuum removal (L4.1), feature selection (L5.1–L5.7), models (L6) and one test (L7).

TASKS – Task A: healthy (grade 0) vs diseased (grade > 0). Task B: the six leaf grades 0, 1, 3, 5, 7, 9. The grade is not modelled as a number: the grades are ordered classes of unequal width, and Task B already credits near misses (within-one-grade accuracy, weighted kappa). Regression appears only as a ranking tool inside feature selection (R² maps, CARS–PLS, |r|, VIF).

OUTPUT – The answer to two questions: can a single leaf spectrum detect white rust and grade it, and which wavelengths carry the signal?""",

2: """PURPOSE – The analysis in four numbers and the best model of each task.

NUMBERS – 2255 leaves: 2339 spectra were read; 9 spectra of leaf position L4 (not in the protocol) and 75 exact duplicate spectra were removed (all on 13 Mar, plots 13, 34, 38, 41, 42); no spectrum lay outside 0–1 in 400–2400 nm (Step L1). 13 panels: the response and the test results are also examined within 3 leaf positions, 3 growth stages, 3 varieties and 4 dates. 1571 / 684: training and test leaves from 33 and 15 whole plots (L2). 2 tasks: A and B.

TABLE – Best model of each task on the 684 test leaves by macro-F1; in brackets the 95% confidence interval from 2000 bootstrap resamples of whole test plots.
Task A (SVM): macro-F1 0.845 (0.791–0.897); OA 0.876; kappa 0.692; sensitivity 0.877; specificity 0.871; AUC 0.941.
Task B (RF): macro-F1 0.375 (0.332–0.413); OA 0.427; kappa 0.292; within one grade 0.798; QWK 0.676.

NORMALISATION – The z-score is applied only inside the scale-sensitive selection steps and models, with training-leaf constants – never at the beginning (slide 5).

OUTPUT – Main message: a leaf spectrum detects white rust well; exact grading is limited because neighbouring grades overlap (43% exact, 80% within one grade). Metric definitions: slide 44.""",

3: """PURPOSE – Field design, data and the grading scale.

METHOD – 48 plots at ICAR-IARI. Block C (plots 1–12) was protected with fungicide and supplies healthy leaves at every date and stage; plots 13–48 form three unsprayed replications with natural infection. Each block contains the 12 combinations of 3 varieties (V1–V3) × 4 sowing dates (9 Dec, 18 Dec, 27 Dec 2025; 9 Jan 2026); the staggered sowing gives different crop stages on the same sampling day. Leaves L3, L5 and the lowest green leaf (LL) were measured on 11 Feb, 24 Feb, 3 Mar and 13 Mar 2026 with the ASD leaf clip and graded 0, 1, 3, 5, 7 or 9 from the share of leaf area affected (0; 1–5; 6–10; 11–25; 26–50; > 50%). The classes are narrow at low severity, so early infection is resolved finely.

CHART – Leaves of each grade on each date (columns = grades, colours = dates). 11 Feb is mostly grade 0–1 (232 and 147 leaves; no grade 7 or 9); by 13 Mar grade 5 dominates (208) and grade 7 has 139 leaves. Totals 552, 389, 409, 501, 278 and 126 leaves for grades 0–9. Because the grade rises with the date, the response is also checked within each date (L5.1, L7).

REFERENCES – Lv et al. (2023): southern corn leaf blight; leaf-clip spectra of asymptomatic and symptomatic leaves organised by growth stage and severity – their leaf-clip protocol was followed. Bisht et al. (2015): leaf disease scale shown on the slide (the methodology report names the Conn et al., 1990 key for the same 0–9 grades – use one citation consistently).

OUTPUT – Leaf table with date, plot, block, variety, sowing date, growth stage, leaf position, grade and spectrum → L1.""",

4: """PURPOSE – The order of the steps.

FLOW – Blue = data preparation: L1 leaf table (2339 → 2255 leaves), L2 split by plot, L3 pre-processing, L4 indices and red edge, L4.1 continuum removal. Green = feature selection on the 1571 training leaves only: L5.2 optimal bands, L5.3 leaf indices, L5.4 redundancy filter + ReliefF, L5.5 VIF → disease-specific feature set (DSF), L5.6 JM separability; L5.1 response curves and L5.7 PCA only describe the data and use all leaves. Pink = models (L6) and the single test (L7).

WHY THIS ORDER – The split by plot comes before any step that uses statistics across leaves, so no test leaf influences the choice of bands, features, settings or scaling constants. Pre-processing, indices and continuum removal treat each leaf on its own and cannot leak information.

NOT DRAWN – L1.1, the parabolic splice correction of the detector joins at 1000 and 1800 nm (applied to every spectrum before smoothing), and L8, the calendar-and-crop baseline, are described in the methodology report.

REFERENCE – Roberts et al. (2017): cross-validation for data with group, spatial or temporal structure – whole groups must be held out together, otherwise errors are underestimated.

OUTPUT – Roadmap of the talk.""",

5: """PURPOSE – Which normalisation is used in which step, why, and how the selected features are fused.

Z-SCORE – z = (x − mean)/SD per feature; the mean and SD always come from training leaves, except in the descriptive PCA.

NO SCALING – Pre-processing (each leaf alone). Indices, continuum-removal parameters, NDSI, RSI and WRI: ratios or normalised differences of reflectance – an index made of z-scores would have no physical meaning. R² maps, Pearson/Spearman redundancy filter and JM relevance: R², correlations and JM do not change when a variable is rescaled. SHAP's random forest and the random-forest models: tree splits depend only on the order of the values.

INTERNAL SCALING – ReliefF divides every feature difference by the feature range (min–max, 0–1). PLS-DA standardises X inside every fit.

Z-SCORE INSIDE THE STEP – CARS–PLS (PLS weights follow variance; 1571 training leaves). VIF (computed on z-scores – no effect on the value). JM on the DSF – Task A healthy vs diseased and Task B grade pairs (numerical stability only). PCA (correlation-matrix PCA on all 2255 leaves; descriptive). SVM and k-NN: StandardScaler inside the model pipeline, fitted on the training part of every inner fold during SFFS and the grid search and on all 1571 training leaves for the final model. Networks: mean and SD of the 1045 network-fitting leaves.

FUSION – The DSF (L5.5) joins side by side the raw values of first-derivative bands (about 10⁻⁴ nm⁻¹) and continuum-removal parameters (wavelengths about 2000 nm, depths 0–1, areas 2–130): feature-level fusion by concatenation. Because the z-score works column by column, z-scoring the joined table inside a model is the same as joining z-scores.

TEST LEAVES – Always transformed with the training constants of each fitted model; they never enter a mean or SD.

REFERENCES – Bijlwan et al. (2025): crop-disease severity models with inputs centred and scaled by training constants, variables z-scored before PCA. Shafiee et al. (2021); Hastie et al. (2009): scale-sensitive models (PLS, SVM, k-NN) need standardised inputs. Jolliffe and Cadima (2016): PCA on the correlation matrix when variables differ in scale. Robnik-Šikonja and Kononenko (2003): ReliefF normalises differences by the feature range. Roberts et al. (2017): test data must not enter any pre-processing constant.

OUTPUT – A scaling rule that keeps every index physically meaningful and every test honest.""",

6: """PURPOSE – How the grades are distributed over leaf positions, growth stages and varieties (Step L1 leaf table, all 2255 leaves).

CHARTS – Three grouped column charts: x = grade, y = number of leaves, colours = groups.
Leaf position: grades 7–9 are 11% of L3 leaves (95 of 844), 18% of L5 (150 of 817) and 27% of LL (159 of 594) – lower leaves are more diseased.
Growth stage: vegetative leaves are mostly healthy (238 of 555 = 43% grade 0; only 2 grade-9 leaves); flowering (1160 leaves) and pod formation (540) carry most severe grades.
Variety: V3 is slightly less severe (102 of 749 = 14% grades 7–9) than V1 (21%) and V2 (19%).

WHY IT MATTERS – The grade depends on leaf position, stage and date, so a spectral change seen in the pooled data could partly be a leaf-age or date effect. This is why the response (L5.1) and the test results (L7) are also shown within each of the 13 panels.

OUTPUT – Expected confounders → panels in L5.1 and L7.""",

7: """PURPOSE – How leaves are split into training and test data (Step L2).

METHOD – Whole plots, not single leaves, are assigned. The 15 test plots are those fixed in the 2026-27 plan: 4 healthy (1, 4, 5, 8) and 11 unsprayed (13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48) – 684 leaves, 30.3%. The other 33 plots (1571 leaves) are used for every selection and training step.
Inside the training plots: GroupKFold(3) – three folds of 11 whole plots; a model is fitted on two folds and scored on the third, in turn (SFFS, grid search, CARS). The networks need a fixed validation set for early stopping: 11 plots (6, 7, 11, 19, 24, 26, 28, 30, 36, 39, 41; 526 leaves) for validation and 22 plots (1045 leaves) for fitting. Random seed 42.

TABLE – Which leaves each step uses: all leaves for the per-leaf steps (L1–L4.1) and the descriptive L5.1 and L5.7; training leaves for selection (L5.2–L5.6) and models (L6); test leaves once, in L7.

WHY – Leaves of one plot share plants, micro-climate, inoculum and the grading session; a random leaf-level split would place near-copies on both sides and overstate accuracy.

REFERENCES – Ma et al. (2026): rice blast from hyperspectral data; data split into training and test (7:3) with part of the training set for validation; the model with the highest validation accuracy tested once. Roberts et al. (2017): hold whole groups out. Tian et al. (2021): rice leaf blast – cross-validation inside the training data for SFFS and the SVM. Lv et al. (2023): the same for southern corn leaf blight.

OUTPUT – 1571 training leaves (folds 545 / 519 / 507; network fitting 1045 + validation 526) and 684 test leaves.""",

8: """PURPOSE – Check that every part of the split contains all grades in similar proportions.

CHARTS – (1) Grade counts of training and test leaves; (2) network-fitting, network-validation and test leaves; (3) the three GroupKFold(3) folds.
Training 382 / 273 / 277 / 349 / 199 / 91 and test 170 / 116 / 132 / 152 / 79 / 35 leaves of grades 0–9: grade 0 is 24.3% of training and 24.9% of test leaves.
Network fitting 1045 and validation 526 leaves; validation holds relatively more grade 7–9 leaves (24% vs 16%).
Folds 545, 519 and 507 leaves; every grade occurs in every fold (fold 1 has more grade 5, fold 3 fewer grade 1) – whole plots cannot be balanced exactly.

WHY – A model can only learn and be tested on grades that are present; similar proportions make folds and test comparable.

OUTPUT – Confirmed split → all later steps.""",

9: """PURPOSE – Pre-processing of every leaf spectrum (Step L3).

METHOD – (1) Savitzky–Golay (SG) smoothing: at every 1-nm band a quadratic (order 2) is fitted by least squares to the 11 bands centred on it; the fitted value is the smoothed reflectance. (2) First derivative (FD), dR/dλ in nm⁻¹ = slope of the same fitted quadratic. (3) Trim to 400–2400 nm (2001 bands): the detector ends are noisy. The water bands (1450, 1940 nm) are kept because the leaf clip has its own lamp – there is no atmospheric water between sensor and leaf, so these bands measure leaf water. (4) 5-nm bands: mean of λ − 2 … λ + 2 nm → 401 bands (400, 405 … 2400 nm) for the band searches; neighbouring 1-nm values are almost identical (the instrument's resolution is a few nm) and 5-nm bands cut the band-pair search from about 2 million to 80,200 pairs. The 1-nm smoothed spectra are kept for the indices (L4) and continuum removal (L4.1). No z-score at this step (slide 5).
Residual SD between raw and smoothed spectra = 0.00017 reflectance: smoothing removed only noise.

REFERENCES – Savitzky and Golay (1964): a moving least-squares polynomial; the same convolution gives smoothed values and derivatives. Falcioni et al. (2026) and Eljanyani et al. (2026): ASD FieldSpec plant-probe (contact) spectra smoothed with SG window 11, order 2. Liu et al. (2026b): peach shot-hole leaf severity; SG window 11, order 2, derivatives with the same filter. Lv et al. (2023): derivative features for leaf disease. Meng et al. (2020): southern corn rust leaf-clip spectra trimmed at the noisy ends before building disease indices. Mandal et al. (2023): rice blast ASD spectra averaged to wider bands before band selection.

OUTPUT – 401 reflectance + 401 FD bands of 5 nm per leaf; 1-nm smoothed reflectance and FD.""",

10: """PURPOSE – Show what smoothing and the first derivative do, using one grade-0 and one grade-9 leaf.

CHART 1 – Reflectance (y) vs wavelength (x, 400–2400 nm) before and after smoothing. The curves overlap (e.g. 0.3063 → 0.3059 at 400 nm): smoothing does not distort the spectrum. 'Corrected' = after the splice correction of the detector joins (L1.1, report). The grade-9 leaf reflects more in the red (680 nm: 0.230 vs 0.091) and in the water bands (1450 nm: 0.301 vs 0.082; 1950 nm: 0.236 vs 0.055) and less in the NIR (800 nm: 0.589 vs 0.653).

CHART 2 – First derivative of the same leaves. The red-edge peak of the grade-0 leaf lies near 715 nm (about 0.0136 nm⁻¹); that of the grade-9 leaf is lower (about 0.0092) and earlier (700 nm).

INTERPRETATION – Chlorophyll loss narrows the red absorption, so the steep rise of the red edge starts earlier and is less steep – the signal measured by the red-edge parameters (L4).

OUTPUT – Visual check of L3 → L4.""",

11: """PURPOSE – Published spectral indices and red-edge parameters (Step L4).

METHOD – 48 published indices computed for every leaf from the 1-nm smoothed reflectance, in six groups: greenness and canopy structure (17), pigment ratios (12), photosynthesis and stress (4), water (3), SWIR disease–water (3), SWIR disease indices (9). Three red-edge parameters from the 1-nm first derivative in 680–760 nm: REP = wavelength of the maximum derivative (red-edge position); Dr = that maximum (red-edge amplitude); SDr = sum of the derivative over 680–760 nm × 1 nm (red-edge area, ≈ R760 − R680). No scaling.

TABLE – Number of indices per group and the strongest index with |r| (Pearson r with the grade on all 2255 leaves – descriptive; the selection in L5.4 uses training leaves only).

WHY – Published indices are physically interpretable and comparable with other studies and with canopy/UAV data; white rust removes chlorophyll and damages tissue, which these indices measure.

REFERENCES – Zhang et al. (2012): wheat powdery mildew leaf spectra; red-edge position, amplitude and area among the spectral features. Mahlein et al. (2013): sugar-beet diseases; disease indices including the Healthy Index (HI). Apan et al. (2004): sugarcane orange rust; Disease Water Stress Indices (DWSI). Mandal et al. (2022): rice blast ASD spectra (IARI); the red-edge derivative peak fell as severity rose. Selvaprakash et al. (2026): rice blast (IARI); leaf index RBI = (R1068 − R1560)/(R1068 + R1560). Horler et al. (1983): the red-edge position follows chlorophyll content. Filella and Peñuelas (1994): red-edge position, amplitude and area as indicators of chlorophyll, biomass and water status.

OUTPUT – 51 features per leaf → L5.1, L5.4.""",

12: """PURPOSE – The first 33 indices: formula, origin and r with the grade.

HOW TO READ – R780 = smoothed reflectance at 780 nm; r = Pearson r with the leaf grade over all leaves; bold = strongest of the group.

GREENNESS AND CANOPY STRUCTURE (17) – NDVI780/850/761, SR900/850/761, GNDVI, RDVI, MSR, TVI, MTVI1, MTVI2, MCARI1, TCARI, VIgreen, GI, RR: contrasts of NIR with red (or green). All fall with the grade (r −0.39 to −0.52), except TCARI (+0.01) and GNDVI (−0.16). Strongest SR761 (−0.52).

PIGMENT RATIOS (12) – PSSRa/b/c, RARSa/b/c, SIPI, NPCI, PSRI, ARI, PPR, NRI: chlorophyll, carotenoid and anthocyanin ratios. Strongest PSSRb (−0.53) and ARI (+0.52); ratios built on blue or 675/700-nm bands (PSSRc +0.02, RARSa +0.06) do not respond.

PHOTOSYNTHESIS AND STRESS (4) – PRI (xanthophyll cycle), NPQI (chlorophyll degradation), RVSI (red-edge curvature, +0.55 – strongest of all published indices), HI (−0.53).

NOTE – Many indices have almost the same r because they use the same red–NIR contrast; the redundancy filter (L5.4) keeps one of each group. Full forms are listed in the glossary of the guide.

REFERENCES – Original papers in the table (e.g. Raun et al., 2001; Jordan, 1969; Gitelson et al., 1996, 2001, 2002; Haboudane et al., 2002, 2004; Blackburn, 1998; Chappelle et al., 1992; Peñuelas et al., 1994, 1995; Merzlyak et al., 1999; Gamon et al., 1992; Barnes et al., 1992; Merton and Huntington, 1999; Mahlein et al., 2013).

OUTPUT – Index values → L5.1, L5.4.""",

13: """PURPOSE – The remaining 15 indices, the red-edge parameters and the complete selection pool.

TABLE 1 – Water (WI, WI/NDVI, NWI-2: the 970-nm water band); SWIR disease–water (DWSI-1, DWSI-4, ROTI); SWIR disease indices (DWSI-2, -3, -5, NDWI, MSI, NDII, RBI_M, NDBI, RBI_R). Strongest ROTI (−0.52) and NWI-2 (+0.45).
TABLE 2 – Red-edge parameters: REP (−0.49), Dr (−0.37), SDr (−0.47).
TABLE 3 – The other 24 features of the pool: 21 continuum-removal parameters (L4.1; |r| up to 0.54), NDSI_best and RSI_best (795, 805 nm; |r| 0.60) and the White Rust Index WRI = NDSI(780, 830) (|r| 0.59) from L5.3 (found on training leaves).
POOL – 48 + 3 + 21 + 3 = 75 features → L5.4.

REFERENCES – Peñuelas et al. (1997) WI; Babar et al. (2006) NWI-2; Apan et al. (2004) DWSI; Bhattacharya and Chattopadhyay (2013) ROTI; Gao (1996) NDWI; Hunt and Rock (1989) MSI; Hardisky et al. (1983) NDII; Mandal et al. (2023) RBI_M and NDBI (rice blast); Selvaprakash et al. (2026) RBI_R; Cho and Skidmore (2006) red-edge extraction; Kokaly and Clark (1999) continuum removal; Thenkabail et al. (2004) narrow-band pairs; Mahlein et al. (2013) the index form used for the WRI.

OUTPUT – The 75-feature pool for the redundancy filter and ReliefF.""",

14: """PURPOSE – How the red edge changes with the grade.

CHARTS – (1) Mean first derivative of each grade, 650–780 nm (×10⁻³ nm⁻¹); (2–4) mean REP, Dr and SDr by grade.
REP 709.0, 708.5, 705.2, 703.7, 702.1 and 701.4 nm for grades 0–9: a blue shift of 7.6 nm. Dr 12.90 → 10.81 ×10⁻³ nm⁻¹ (−16%); SDr 0.512 → 0.403 (−21%). The derivative curves cross near 700 nm: below it diseased leaves rise earlier, above it they rise less steeply.

INTERPRETATION – Chlorophyll loss narrows the red absorption well, moving the red edge to shorter wavelengths and lowering its slope; the change is monotonic with the grade. RVSI (r = 0.55), which measures the curvature of the red edge between 712 and 752 nm, is the strongest published index.

METHOD NOTE – REP is found by the maximum-derivative method at 1 nm (Cho and Skidmore, 2006, describe linear extrapolation as an alternative).

OUTPUT – Red-edge parameters → L5.4 pool.""",

15: """PURPOSE – Continuum removal and the 21 band-depth parameters (Step L4.1). A worked example is in Part D of the Word guide.

METHOD – (1) Upper convex hull of the 1-nm smoothed reflectance: the straight segments that touch the spectrum from above (monotone-chain algorithm). (2) Continuum between two hull points a and b: Rc(λ) = R(a) + [R(b) − R(a)]·(λ − a)/(b − a). (3) Continuum-removed reflectance CR = R/Rc: 1 on the hull, below 1 inside an absorption. (4) Band depth BD = 1 − CR.
Two hulls: (i) one hull over 400–2400 nm → the whole-spectrum CR curves; (ii) a separate hull inside each of 7 regions – 400–560 nm (blue–green pigments), 561–750 (chlorophyll), 930–1100 (970-nm water), 1110–1350 (1200-nm water), 1350–1800 (1450-nm water), 1800–2100 (1940-nm water, cellulose), 2100–2400 (cellulose, lignin, protein). In each region: MBD = maximum BD, λMBD = its wavelength, A = ΣBD × 1 nm → 7 × 3 = 21 parameters (CR_MBD_*, CR_lam_*, CR_A_*). No scaling.

CHART – One grade-0 leaf (11 Feb, plot 1, L3): reflectance, whole-spectrum hull and CR (CR 0.158 at 680 nm, 0.170 at 1450 nm, 0.193 at 1950 nm; 1 at the hull points).

WHY – CR puts every absorption on a common baseline, so its depth can be compared between leaves and dates independently of overall brightness.

REFERENCES – Kokaly and Clark (1999): dried-leaf spectra; continuum removed over absorption features and band depth related to nitrogen, lignin and cellulose. Shukla et al. (2023): Alternaria blight of mustard, ASD leaf spectra of grades 0–4; continuum-removed spectra differed between grades in 400–560, 561–750, 750–760, 930–1100 and 1110–1350 nm – these regions were adopted (750–760 nm, which has no absorption of its own, is read from the whole-spectrum curve).

OUTPUT – CR curves and 21 parameters per leaf → L5.1, L5.4.""",

16: """PURPOSE – How the absorption features change with the grade.

CHART 1 – Mean whole-spectrum CR of each grade (y = R/Rc). Inside every absorption the grade-9 curve lies above grade 0: 680 nm 0.184 → 0.297; 1450 nm 0.232 → 0.339; 1950 nm 0.201 → 0.285. On the NIR plateau CR ≈ 1.

CHART 2 – Maximum band depth (MBD) of each region by grade. MBD falls with the grade in six regions: 400–560 nm 0.399 → 0.331; 561–750 0.793 → 0.679; 930–1100 0.044 → 0.034; 1110–1350 0.082 → 0.067; 1350–1800 0.729 → 0.617; 1800–2100 0.730 → 0.644. 2100–2400 nm is not monotonic (0.110, 0.122, 0.095, 0.081, 0.072, 0.088).

INTERPRETATION – Diseased leaves absorb less: less chlorophyll (red) and less water (970, 1200, 1450, 1940 nm); dry-matter absorption hardly changes.

OUTPUT – CR response → L5.1, L5.4.""",

17: """PURPOSE – The 21 continuum-removal parameters and their relation with the grade.

CHART – |r| of each parameter with the grade (all leaves), sorted. Strongest: CR_A_561_750 (area of the red chlorophyll feature) 0.54; CR_MBD_561_750 0.47; CR_MBD_1350_1800 0.45; CR_lam_1800_2100 0.45 (positive: the deepest point of the 1940-nm water band moves from 1907.7 nm at grade 0 to 1914.9 nm at grade 9); CR_A_1350_1800 0.43. Weakest: CR_lam_1110_1350 0.03, CR_lam_2100_2400 0.09, CR_lam_561_750 0.11.

TABLE – Absorber of each region, MBD and area from grade 0 to 9, and r of the area: areas fall in every region except 2100–2400 nm (9.1 → 9.3; r −0.16).

INTERPRETATION – Depth and area follow chlorophyll and water. The λMBD parameters correlate weakly in a straight-line sense, yet they can separate classes in a non-linear way – ReliefF later ranks several of them highly (slide 32).

OUTPUT – 21 CR parameters → L5.4 pool.""",

18: """PURPOSE – Model-free description of the leaf response (Step L5.1; all 2255 leaves; descriptive only).

METHOD – Mean and SD of reflectance, first derivative and CR for each grade; % difference from grade 0: D(λ) = (mean_g − mean_0)/mean_0 × 100; Pearson r of every 5-nm band, CR band and index with the grade; 'sensitive region' = |r| > 0.65. The same is repeated in 13 panels – 3 leaf positions, 3 growth stages, 3 varieties, 4 dates – with at least 5 leaves per grade in a panel; REP and Dr per grade in every panel. A panel is one level of one factor (e.g. all L3 leaves).

WHY – Shows where and how white rust changes the spectrum before any model; the panels show whether the response holds within each date and leaf position (the grade rises with date and on lower leaves).

KEY NUMBERS – 13 panels; highest |r| 0.616 (first derivative at 800 nm); no band with |r| > 0.65.

REFERENCES – Mahlein et al. (2010): sugar-beet leaves with three diseases; spectral difference at each wavelength. Lv et al. (2023); Tian et al. (2021): leaf spectra compared stage by stage. Shukla et al. (2023): sensitive regions = r > 0.65. Zhang et al. (2012): red-edge parameters compared between classes.

OUTPUT – Response curves and correlation tables → interpretation of L5.2–L5.6.""",

19: """PURPOSE – Mean spectra of the grades and their difference from grade 0.

CHART 1 – Mean reflectance of each grade (all leaves). CHART 2 – % difference of each grade from grade 0.
At grade 9: 680 nm +45%, 695 nm +46%, 1450 nm +50%, 1950 nm +70%, 2400 nm +61%, 800 nm −9%. Grade 1 differs little (≤ 6% in the red, +7% at 1450 nm). The blue end (400–450 nm) is not monotonic.

INTERPRETATION – Red ↑ = chlorophyll loss; NIR ↓ = damage to the internal leaf (mesophyll) structure that scatters NIR light; water bands ↑ = less leaf water. The small change of grade-1 leaves predicts that early detection is the hardest part (slide 49).

OUTPUT – Response pattern → L5.2 band search.""",

20: """PURPOSE – Where the spectrum correlates best with the grade.

CHART 1 – Pearson r of each 5-nm band with the grade for reflectance, first derivative and CR. Reflectance: positive in the red (0.46 at 695 nm) and water bands, negative in the NIR (−0.38 at 750 nm). First derivative: +0.62 at 800 nm and −0.55 at 720 nm. CR: 0.50–0.54 in 600–720 nm.
Why FD800 is positive: in healthy leaves the NIR plateau is flat after 780 nm (FD ≈ −0.00005), in diseased leaves reflectance is still rising (FD ≈ +0.00017) – the red edge is stretched.

CHART 2 – The 15 indices and CR parameters with the highest |r| (0.49–0.55): RVSI 0.55, CR_A_561_750 0.54, HI 0.53, PSSRb 0.53, SR761 0.52, ROTI 0.52, ARI 0.52 … – many near-identical members of the red–NIR family.

TABLE – Max |r| 0.457 (reflectance, 695 nm), 0.616 (first derivative, 800 nm), 0.539 (CR, 700 nm); none above 0.65.

INTERPRETATION – One feature explains at most r² ≈ 0.38 of the grade variance, so combinations of features are needed. The 0.65 rule of Shukla et al. (2023) selects nothing here, so L5.2 uses the top-5% rule.

OUTPUT – Correlation pattern → L5.2, L5.4.""",

21: """PURPOSE – Does the correlation hold within every panel?

CHART 1 – Highest |r| with the grade within each panel, for reflectance and first derivative. The derivative is always above reflectance; L3 0.651 (the only panel above 0.65), LL 0.537; 11 Feb weakest (FD 0.33, reflectance 0.21).
CHARTS 2–5 – r curves of the first derivative by leaf position, growth stage, variety and date; the peak lies at 785–860 nm in 11 of the 13 panels.

INTERPRETATION – The NIR-shoulder derivative signal is not created by pooling dates or leaf positions. It is weakest on 11 Feb because grades were then mostly 0–1 (little range to correlate with).

OUTPUT – Panel check → confidence in the L5.2 bands.""",

22: """PURPOSE – Response by leaf position and growth stage.

CHARTS – % difference from grade 0 of each grade for L3, L5, LL and for vegetative, flowering and pod-formation leaves (n leaves per grade in the legend; grades with fewer than 5 leaves omitted).

NUMBERS – At grade 9 all leaf positions and the flowering and pod stages show 680 nm +34 to +47% and 1950 nm +43 to +89%. Vegetative leaves (highest grade 7) change mainly in the red edge (+35% at 695 nm) and hardly in the water bands (below +9%).

INTERPRETATION – Early in the crop's life the disease first changes the pigments; the water loss becomes visible later.

OUTPUT – Panel response → interpretation of the models.""",

23: """PURPOSE – Response by variety and date.

CHARTS – % difference from grade 0 by variety (V1–V3) and by date.

NUMBERS – The varieties respond alike (680 nm +43 to +46% at grade 9). 11 Feb: grades 1–5 only and changes below 8%. 3 Mar: largest change (680 nm +50%, 1950 nm +103%). On 13 Mar the differences are smaller because even grade-0 leaves were ageing (grade-0 REP 704.2 nm and Dr 10.3 ×10⁻³ nm⁻¹ on that date, slide 24).

INTERPRETATION – The response grows through the season; the date matters, which is why results are also reported by date (slide 48).

OUTPUT – Date effect → L7 strata.""",

24: """PURPOSE – Red-edge position and amplitude of each grade within every panel.

CHARTS – Mean REP (top row) and Dr (bottom row) of each grade within leaf positions, stages, varieties and dates ('None' = fewer than 5 leaves).

NUMBERS – REP of the highest grade lies 1.2–8.5 nm below grade 0 in all 13 panels (e.g. L3 710.4 → 703.5 nm; flowering 709.2 → 701.3; 11 Feb 711.5 → 710.3 at grade 5; 13 Mar 704.2 → 701.3). Dr is lower in 12 of 13 panels (exception: vegetative, 13.61 → 13.69 at grade 7). Healthy leaves also differ between panels: LL grade-0 REP 705.5 vs L3 710.4 nm; pod-stage grade-0 Dr 10.55 – leaf age lowers the red edge too.

INTERPRETATION – The red-edge blue shift with disease is consistent and not a date or leaf-position artefact; leaf ageing shifts it in the same direction, one reason why neighbouring grades overlap.

OUTPUT – Robust red-edge response → features of L5.4.""",

25: """PURPOSE – How the optimal wavelengths (OW) were selected (Step L5.2; 1571 training leaves; the grade 0–9 is used as an ordered scale).

(1) R² MAPS – For every pair of the 401 five-nm bands (λ1 < λ2) NDSI = (Rλ1 − Rλ2)/(Rλ1 + Rλ2) and RSI = Rλ1/Rλ2 are computed for every leaf and correlated with the grade (R² = r²). Each map holds 401 × 400/2 = 80,200 pairs, i.e. 160,400 two-band indices in the two maps. Effective range = bands of pairs with R² > 0.5 in both maps; as no pair reached 0.5 (maximum 0.355), the top 5% of each map was used (R² ≥ 0.216 for NDSI, ≥ 0.213 for RSI) → 6 ranges, 237 bands. Unscaled reflectance (R² is scale-free).

(2) SHAP – A random forest (500 trees) predicts the grade from the 474 candidates (reflectance + first derivative at the 237 bands); TreeExplainer gives each band's contribution to each prediction; importance = mean |SHAP|; the top 40% are kept → 190 bands. No scaling (trees).

(3) CARS–PLS – The 190 bands are z-scored (training mean and SD). The number of PLS components is chosen by Monte-Carlo cross-validation (50 random plot divisions, 1–15 components → 14). CARS runs 50 iterations: each draws a Monte-Carlo subset of leaves, fits PLS, drops the bands with the smallest |coefficients| (the share kept falls exponentially, a·e^(−k·i)) and re-samples the rest with weights ∝ |coefficient|. Every subset is scored by GroupKFold(3) RMSE; the subset with the lowest RMSE = OW.

REGRESSION NOTE – PLS regression on the grade is used only to rank bands; the final models are classifiers.

REFERENCES – Ma et al. (2026): rice blast; NDSI/RSI R² maps (R² > 0.5) to find effective ranges, then SHAP-CARS with MCCV. Tian et al. (2021): rice leaf blast; top 5% of features kept. Lundberg and Lee (2017): SHAP values. Breiman (2001): random forest. Li et al. (2009): CARS – competitive adaptive reweighted sampling of PLS coefficients; the subset with the lowest cross-validated error is kept.

OUTPUT – 38 OW (all first-derivative bands) → L5.5.""",

26: """PURPOSE – The R² maps and the effective ranges.

FIGURES – NDSI and RSI R² maps of the training leaves: x = λ2, y = λ1 (400–2400 nm), colour = R² with the grade (0–0.35); white contour = top-5% threshold. Each map has 80,200 band pairs.
TABLE – The six effective ranges (bands in the top 5% of both maps): 520–665 nm (30 bands), 685–1370 (138), 1415–1475 (13), 1490–1540 (11), 1715–1885 (35), 2045–2090 (10) = 237 bands.

INTERPRETATION – The best pair, NDSI/RSI(795, 805) with R² = 0.355, is two neighbouring NIR-shoulder bands: a normalised difference of adjacent bands is a slope, so it repeats the FD800 signal (slide 20). The two maps look alike because for close bands NDSI and RSI are monotonic transforms of each other (NDSI = (RSI − 1)/(RSI + 1)).

OUTPUT – Effective ranges → SHAP.""",

27: """PURPOSE – SHAP ranking of the candidate bands and the number of PLS components for CARS.

CHART 1 (SHAP) – Mean |SHAP| (grade units: average change of the random forest's predicted grade caused by the band) of the 25 most important of the 474 candidates: FD815 0.597, FD800 0.382, FD685 0.297, FD1815 0.196, FD825 0.155, FD1810 0.116, FD1820 0.105 …; only one reflectance band (R700) in the top 25.
CHART 2 (MCCV) – RMSE of PLS models with 1–15 components over 50 random plot divisions: 2.279 (1 component) → 2.033 (14) → 2.037 (15); 14 components chosen (lowest).
TABLE – Selection chain: 474 candidates → 190 SHAP-kept bands → CARS (50 iterations, 14 components) → 38 OW.

INTERPRETATION – The random forest relies on the slopes of the red edge / NIR shoulder and on the SWIR slopes at 1810–1820 nm (rising flank of the 1940-nm water band; the 1800-nm detector join showed almost no step after correction, L1.1).

OUTPUT – 190 bands and 14 components → CARS (slide 28).""",

28: """PURPOSE – The CARS subsets and the 38 optimal wavelengths.

CHART 1 – Mean first derivative of grade 0 (green) and grade 9 (red), 400–2400 nm; black points = the 38 OW.
CHART 2 – Number of bands kept at each CARS iteration: 104, 69, 53, 47, 38 … 1 (exponentially decreasing); orange point = iteration 5 (38 bands).
CHART 3 – GroupKFold(3) RMSE of each CARS subset: minimum 1.998 at iteration 5 (38 bands, orange point); between 23 and 69 bands the RMSE stays within 1.998–2.010; it rises to 2.27 with one band.
TABLE – The 38 OW by region: green 525–595 nm (7: FD525, 535, 550, 560, 565, 590, 595); red, red edge and NIR shoulder 645–870 nm (10: 645, 650, 665, 755, 800, 810, 825, 830, 855, 870); 970-nm water feature 915–1095 nm (9: 915, 975, 995, 1000, 1055, 1075, 1080, 1090, 1095); 1190–1465 nm (5: 1190, 1250, 1350, 1455, 1465); 1725–1820 nm (7: 1725, 1755, 1795, 1800, 1810, 1815, 1820).

INTERPRETATION – All 38 are derivative bands on the flanks of pigment and water absorptions, where disease changes the slope. FD995 and FD1000 lie on the rising side of the 970-nm water feature; after the splice correction the 1000-nm join adds no step, so they are not a detector artefact. The minimum is shallow, so the exact number of bands matters less than the regions; the later VIF step removes the remaining collinearity.

REFERENCES – Li et al. (2009); Ma et al. (2026) – subset with the lowest cross-validated error = optimal wavelengths.

OUTPUT – 38 OW → L5.5.""",

29: """PURPOSE – Data-driven leaf indices: best NDSI, best RSI and the White Rust Index (Step L5.3; 1571 training leaves; no scaling).

(1) BEST NDSI AND RSI – All pairs of 5-nm bands at least 10 nm apart: 79,800 pairs for each index (the 400 neighbouring pairs 5 nm apart excluded), ranked by R² with the grade. Best: NDSI(795, 805) and RSI(795, 805), R² = 0.355.

(2) WHITE RUST INDEX – WRI = NDSI(λ1, λ2) + w·R(λ3). Candidates: the 200 best NDSI pairs with λ1 and λ2 at least 50 nm apart (taken from the 76,636 such pairs) × 5 weights w ∈ {−1, −0.5, 0, 0.5, 1} = 1000 combinations; for w ≠ 0 the third band λ3 was searched every 10 nm over 400–2400 nm. The index is chosen by |r| with the grade. Second score: balanced accuracy (BA) of healthy vs diseased with one threshold, BA = (sensitivity + specificity)/2 at the best threshold = (1 + max Youden J)/2.
The chosen indices are then computed for every leaf from the 1-nm reflectance.

RESULT – Best w = 0 → WRI = NDSI(780, 830), r = −0.591, BA 0.760. The highest BA of all combinations was 0.775 for NDSI(800, 870) (r = −0.571); |r| was preferred because the grade is the ordered label of Task B (difference in BA only 0.015).

REFERENCES – Thenkabail et al. (2004): narrow-band pairs over 400–2500 nm for crops; 22 optimal bands. Mahlein et al. (2013): sugar-beet disease indices built as a normalised difference of two bands ≥ 50 nm apart plus a weighted single band (w from −1 to 1). Ma et al. (2026): R² maps of NDSI and RSI pairs.

OUTPUT – NDSI_best, RSI_best and WRI for every leaf → L5.4.""",

30: """PURPOSE – Result of the WRI search.

CHART 1 – Best WRI for each weight w (|r| with the grade): 0.525 (w = −1), 0.557 (−0.5), 0.591 (0), 0.477 (0.5), 0.443 (1).
TABLE – Bands of each: w = −1: 760/940 nm with λ3 = 690; −0.5: 760/940, λ3 = 700; 0: 780/830 (no λ3); 0.5 and 1: 765/945, λ3 = 760.
CHART 2 – Mean WRI of the training leaves by grade: 0.0027, 0.0016, −0.0009, −0.0025, −0.0047, −0.0068.

INTERPRETATION – A third band lowered |r|, so the WRI is a two-band index on the NIR shoulder. Healthy leaves have R780 > R830 (plateau reached; WRI > 0); diseased leaves are still rising at 830 nm (WRI < 0) – the same stretched red edge seen in FD800.

OUTPUT – WRI → L5.4 pool.""",

31: """PURPOSE – From 75 features to the five-feature leaf vegetation-index set (VI) (Step L5.4; 1571 training leaves).

(1) RELEVANCE – Task A: single-feature Jeffries–Matusita (JM) distance between healthy and diseased leaves (Gaussian classes, JM = 2(1 − e^−B)). Task B: |r| with the grade.
(2) GREEDY REDUNDANCY FILTER – Take the most relevant feature; remove every feature whose |Pearson r| or |Spearman ρ| with it exceeds 0.9; move to the next remaining feature; repeat. Pearson catches linear and Spearman monotonic redundancy. Raw values (scale-free).
(3) RELIEFF – k = 10 neighbours, features min–max scaled inside the algorithm. For each leaf, the 10 nearest leaves of the same class (hits) and of every other class (misses) are found; a feature's weight rises when it differs between the leaf and its misses and falls when it differs from its hits. The top five per task = VI.

SINGLE-FEATURE JM (Task A relevance) – For one feature with healthy mean μ1, SD σ1 and diseased mean μ2, SD σ2 (sample SDs, training leaves): B = (μ1 − μ2)²/(8σ²) + ½ ln(σ²/(σ1σ2)) with σ² = (σ1² + σ2²)/2 (Bhattacharyya distance under Gaussian classes), JM = 2(1 − e^−B): 0 = identical distributions, 2 = fully separable. Unscaled values (JM does not change with rescaling).

CHART – JM (healthy vs diseased) of all 29 Task A features kept by the filter (Excel Table L5.4.2), sorted; orange = the five VI features. WRI 0.455, WI/NDVI 0.383, NWI-2 0.277, CR_MBD_1350_1800 0.273, HI 0.264, CR_lam_2100_2400 0.256, RR 0.231, CR_lam_400_560 0.205, REP 0.192, CR_A_1800_2100 0.178, VIgreen 0.178, SDr 0.164, CR_lam_1800_2100 0.163, GNDVI 0.147, CR_lam_930_1100 0.135, PSRI 0.131, Dr 0.107, CR_A_930_1100 0.107, CR_A_400_560 0.107, CR_lam_1110_1350 0.099, RARSc 0.091, CR_A_2100_2400 0.065, TCARI 0.058, CR_lam_561_750 0.046, NPQI 0.042, DWSI-2 0.039, CR_lam_1350_1800 0.030, RARSa 0.027, PPR 0.014. The filter kept 29 (A) and 31 (B) features; counts by family are on slide 33.

READING – No single feature separates healthy from diseased leaves well (maximum 0.455 of 2); separation comes from combining features – the 17-feature Task A set reaches JM 1.71 (slide 38).

REFERENCES – Lin et al. (2024): rice sheath blight from ASD canopy spectra; features ranked by JM between healthy and diseased, every feature with r > 0.9 to a kept one removed. Nitu et al. (2025): Pearson and Spearman above 0.9 = redundant indices. Kira and Rendell (1992): the Relief algorithm. Robnik-Šikonja and Kononenko (2003): ReliefF for several classes. Ma et al. (2026): Relief top five; Lv et al. (2023): ReliefF ranking.

OUTPUT – VI of five features per task → L5.5.""",

32: """PURPOSE – ReliefF weights of every feature kept by the filter and the resulting VI.

CHARTS – All 29 features of Task A and all 31 of Task B, sorted by weight; orange = top five (VI).
Task A: CR_lam_2100_2400 0.040, CR_lam_1800_2100 0.035, WRI 0.033, HI 0.030, CR_lam_930_1100 0.027 … lowest PSRI 0.007.
Task B: REP 0.024, RSI_best 0.023, CR_lam_1800_2100 0.018, RVSI 0.017, CR_lam_561_750 0.017 … lowest PSRI 0.003.
TABLE – VI of each task with the relevance used by the filter: JM healthy vs diseased for Task A (CR_lam_2100_2400 0.256, CR_lam_1800_2100 0.163, WRI 0.455, HI 0.264, CR_lam_930_1100 0.135) and |r| with the grade for Task B (REP 0.491, RSI_best 0.596, CR_lam_1800_2100 0.442, RVSI 0.553, CR_lam_561_750 0.102).

INTERPRETATION – ReliefF rewards features that separate neighbouring leaves of different classes, not only straight-line correlation: CR_lam_2100_2400 has the top Task A weight although it is only 6th by JM (0.256) and its r with the grade is −0.10 (the deepest point can switch between the 2100- and 2300-nm dry-matter features). CR parameters fill 3 (A) and 2 (B) of the five places; CR_lam_1800_2100 is in both VIs.

OUTPUT – VI-A and VI-B → L5.5.""",

33: """PURPOSE – Summary of the index selection chain.

BOXES – 75 features → 29 / 31 kept by the filter → 5 / 5 in the VI → 17 / 16 in the DSF (Task A / Task B).
TABLE – Counts by feature family. Published indices: 13 (A) and 16 (B) pass the filter; one reaches each VI (HI in A, RVSI in B); none survives VIF < 10. Red-edge parameters: 3 / 1 kept; REP in VI-B. Continuum-removal parameters: 12 / 13 kept, 3 / 2 in the VI and in the DSF. Band-search indices: 1 each (WRI in A, RSI_best in B), removed by VIF.

INTERPRETATION – The indices are combinations of reflectance at red-edge, NIR and SWIR bands, so they are strongly collinear with the first-derivative OW and VIF removes them; the final DSF = 14 first-derivative bands + 3 (A) or 2 (B) CR wavelengths.

OUTPUT – Overview of the selection.""",

34: """PURPOSE – Which features the redundancy filter removed.

TABLES – For each kept feature (in order of relevance, #) the features it removed as near copies (|r| or |ρ| > 0.9). Left: Task A (relevance JM). Right: Task B (relevance |r|). Bold = kept feature that entered the VI.

EXAMPLES – Task A: WI/NDVI removed 14 red–NIR features (NDVI, SR, PSSR family, CR_A_561_750 …); NWI-2 removed 7 water/SWIR indices; WRI removed NDSI_best and RSI_best. Task B: RSI_best removed NDSI_best and WRI; RVSI removed HI, CR_A_561_750, ROTI, RDVI and SDr; PSSRb removed 9 NDVI/SR features.

INTERPRETATION – Many published indices measure the same contrast; keeping the most relevant member of each group keeps the information and removes repetition.

OUTPUT – Kept features → ReliefF.""",

35: """PURPOSE – Disease-specific feature set (DSF) by variance inflation factor (Step L5.5; 1571 training leaves).

METHOD – Pool = 38 OW + 5 VI features of the task = 43 features. VIF_j = 1/(1 − R_j²), where R_j² is the R² of feature j regressed on all other features of the pool (VIF 10 ↔ 90% of the feature explained by the others). The feature with the largest VIF is removed, all VIFs are recomputed, and so on until every VIF < 10. Task A: 26 features removed (first FD560 with VIF 1818, then FD1815 659, FD590 557); Task B: 27 removed. VIF is computed on z-scored features (it does not change the value).

FUSION – The DSF joins side by side (feature-level fusion) the raw values of the kept first-derivative bands and continuum-removal parameters; no scaling is stored with it; every scale-sensitive model z-scores each column with training constants (slide 5).

RESULT – 43 → 17 (A) and 43 → 16 (B); 13 first-derivative bands are shared by both sets.

REFERENCES – Lv et al. (2023): southern corn leaf blight; features with VIF above 10 not used for modelling. Shafiee et al. (2021); Bijlwan et al. (2025): joined features scaled inside the model with training constants.

OUTPUT – DSF-A and DSF-B → L5.6, L6.""",

36: """PURPOSE – The final leaf feature sets.

TABLE – DSF-A (17): FD1810, FD1820, FD1795, FD665, FD830, FD1055, FD535, FD1455, FD1075, FD755, FD595, FD1250, FD1190, FD1755 + CR_lam_2100_2400, CR_lam_1800_2100, CR_lam_930_1100. DSF-B (16): the same 13 shared bands + FD810 (instead of FD830) + CR_lam_1800_2100, CR_lam_561_750.
CHART – VIF of the 16 task-B features: 2.09 (FD535) to 7.75 (FD1190), all below 10.

MEANING OF THE BANDS – FD535, FD595 green; FD665 red; FD755 top of the red edge; FD810/FD830 NIR shoulder; FD1055, FD1075 the 970-nm water feature; FD1190, FD1250 the 1200-nm water feature; FD1455 the 1450-nm water band; FD1755 the 1730-nm feature; FD1795–FD1820 the rising flank of the 1940-nm water band; CR_lam = position of the deepest absorption in a region.

OUTPUT – DSF → JM (L5.6) and models (L6).""",

37: """PURPOSE – Two checks before modelling: separability of healthy and diseased leaves and of the grades (L5.6) and the main structure of the spectra (L5.7).

L5.6 JM – Task A: on the 17 task-A DSF features, healthy vs diseased and grade 0 vs each diseased grade (6 pairs). Task B: on the 16 task-B DSF features, every pair of grades (15 pairs). Both on the 1571 training leaves, z-scored. For two classes with mean vectors μ1, μ2 and covariance matrices Σ1, Σ2: Bhattacharyya distance under Gaussian classes B = ⅛(μ1 − μ2)ᵀΣ⁻¹(μ1 − μ2) + ½ ln(|Σ|/√(|Σ1||Σ2|)), Σ = (Σ1 + Σ2)/2, and JM = 2(1 − e^−B), from 0 (identical) to 2 (fully separable). The single-feature JM used as Task A relevance in L5.4 is the same formula with one feature. WHAT IT SHOWS: before any classifier, how well the selected features separate healthy from diseased leaves (expectation for Task A) and which grade pairs they can tell apart (expectation for Task B).

L5.7 PCA – On all 2255 leaves, 401 z-scored 5-nm reflectance bands: eigenvectors of the correlation matrix; explained variance = eigenvalue / sum of eigenvalues; scores of PC1–PC3 with 95% grade ellipses; loadings = weight of each wavelength in a component. WHAT IT SHOWS: the main directions of variation of all spectra and whether grades form separate groups; unsupervised, not used for selection.

REFERENCES – Mandal et al. (2023): rice blast canopy spectra; JM between ten severity levels on GA-PLS bands – almost all pairs > 1.92 except levels 4 and 5. Jolliffe and Cadima (2016): PCA review. Selvaprakash et al. (2026): PCA of rice-blast leaf spectra. Bijlwan et al. (2025): z-score before PCA.

OUTPUT – JM matrix and PCA scores/loadings → interpretation of L6–L7.""",

38: """PURPOSE – How well the selected features separate healthy from diseased leaves (Task A) and the grades (Task B).

TASK A (table, 17 DSF-A features) – healthy vs diseased JM 1.71 (382 healthy, 1189 diseased training leaves); grade 0 vs 1, 3, 5, 7, 9 = 1.52, 1.68, 1.80, 1.88, 1.96. Source: computed from the per-leaf values of the Excel sheet L5_features with the L5.6 method; the same code reproduces the Excel Task B values exactly (0 vs 1 = 1.390, 0 vs 9 = 1.943, 3 vs 5 = 0.514) and the single-feature JM of Table L5.4.2 (WRI 0.4545). These Task A values are not yet in the methodology Excel – add them to sheet L5.6.

TASK B (matrix, darker red = larger distance, and bar chart of the 15 pairs, 16 DSF-B features) – Grade 0 vs 1, 3, 5, 7, 9 = 1.39, 1.61, 1.75, 1.84, 1.94. Neighbouring grades: 1–3 0.93, 3–5 0.51, 5–7 0.51, 7–9 0.85. Distant pairs: 1–9 1.76, 3–9 1.37, 5–9 1.11.

INTERPRETATION – The DSF-A features separate healthy from diseased leaves well (1.71; single features reached at most 0.455), and grade 1 is the hardest diseased grade (1.52). On the DSF-B features, healthy leaves are well separated from severely diseased ones (1.94, about the 1.9 usually taken as separable) and moderately from grade 1 (1.39); the middle grades 3–5–7 overlap strongly. Expectation: Task A works (test macro-F1 0.845, slide 46); in Task B most errors fall between neighbouring grades – confirmed by the RF confusion matrix (slide 47: recall 0.20 for grade 3 and 0.21 for grade 5).

OUTPUT – Expectations for Tasks A and B.""",

39: """PURPOSE – Main structure of the leaf spectra (PCA).

CHART 1 – Variance explained: PC1 56.1%, PC2 31.9%, PC3 6.8%, PC4 2.3%, PC5 1.8% (94.8% by three, 98.9% by five components).
CHART 2 – Loadings. PC1 is positive at every wavelength (0.02–0.06), largest in the SWIR and the visible = overall brightness. PC2 is positive in the NIR (0.08 at 750–900 nm) and negative in the red (−0.05 at 680 nm) and water bands (−0.06 at 1450 nm) = NIR versus red/water contrast, the direction in which disease moves a leaf (healthy: high PC2). PC3 is positive in 450–720 nm and negative near 1650 nm = pigment-related.
CHART 3 – PC1–PC2 scores of a sample of 120 leaves per grade with 95% ellipses: the ellipses shift gradually from grade 0 to 9 but overlap strongly.

INTERPRETATION – Most variance is brightness and leaf structure, not disease, and the grades do not form separate clusters – in line with the low JM of neighbouring grades. This is why supervised selection (L5.2–L5.5) is used rather than PCA scores.

OUTPUT – Description → interpretation of L6–L7.""",

40: """PURPOSE – The leaf models (Step L6).

INPUT – The DSF of each task (17 features A, 16 B): raw values joined side by side (fusion), z-scored column by column inside each scale-sensitive model.

MACHINE LEARNING (all 1571 training leaves; balanced class weights) – SVM (RBF kernel), random forest (500 trees), k-NN and PLS-DA.
(1) SFFS (sequential floating forward selection): start empty, add the feature that raises the inner GroupKFold(3) macro-F1 most, then drop any selected feature whose removal raises it (floating step); subsets of 1–15 features with default settings (SVM C = 1, γ = scale; RF 500 trees; k-NN k = 5; PLS-DA 2 components); the best subset is kept.
(2) Grid search on that subset with GroupKFold(3): SVM C {0.1, 1, 10, 100} × γ {0.001, 0.01, 0.1, scale}; RF max_features {sqrt, 0.3} × min_samples_leaf {1, 3, 5}; k-NN k 3–11 × uniform/distance weights; PLS-DA 1–15 components.
(3) Refit on all training leaves. Scaling: StandardScaler inside the SVM and k-NN pipelines (training folds), built-in scaling in PLS-DA, none for RF.

NETWORKS (Tasks A and B) – DNN-F1: fully connected network on the feature vector. DT-EDNet (dual-transformer network of Ma et al., 2026), EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto on pseudo-images: the p features arranged in a k × k grid (k = smallest whole number ≥ √p: 5 × 5 for 17, 4 × 4 for 16 features). AdamW (learning rate 6 × 10⁻⁴, weight decay 10⁻⁵, cosine decay to 10⁻⁶), batch 32, label smoothing 0.01, gradient clipping 1.2, up to 300 epochs, early stopping with patience 60 on the validation OA of the 526 validation leaves; inputs z-scored with the 1045 fitting leaves.

STABILITY – SFFS repeated over 50 random GroupKFold(3) divisions (SVM, k-NN, PLS-DA) or 20 divisions with 100 trees (RF) → selection frequency.

REFERENCES – Pudil et al. (1994): floating search methods (SFFS). Tian et al. (2021); Lv et al. (2023): SFFS-wrapped SVM and k-NN on leaf spectra. Chen et al. (2023): tobacco viruses; SVM and RF on ASD leaf spectra (binary and six-grade models). Mandal et al. (2023): SVM, RF and PLS on ASD rice-blast spectra. Cortes and Vapnik (1995) SVM; Breiman (2001) RF; Barker and Rayens (2003) PLS-DA. Ma et al. (2026): DT-EDNet and comparison networks trained with identical settings; best validation model tested once. He et al. (2016) ResNet; Tan and Le (2019) EfficientNet; Woo et al. (2023) ConvNeXt V2; Loshchilov and Hutter (2019) AdamW.

OUTPUT – Fitted models → L7.""",

41: """PURPOSE – SFFS features, inner-fold scores and best grid settings of the machine-learning models.

TABLE – For each task and model: number of SFFS features (of the DSF), the selected features, the inner GroupKFold(3) macro-F1 of the SFFS subset with default settings, the best grid setting and the macro-F1 after the grid. The grid raised the inner score by at most 0.009 (Task B k-NN 0.358 → 0.367).
Task A: RF 11 features {max_features sqrt, min_samples_leaf 1} 0.862; SVM 10 {C 10, γ 0.1} 0.859; k-NN 9 {k 5, uniform} 0.833; PLS-DA 13 {6 components} 0.741.
Task B: RF 10 {sqrt, leaf 3} 0.416; SVM 13 {C 1, γ scale} 0.410; k-NN 6 {k 7, distance} 0.367; PLS-DA 5 {2 components} 0.225.

INTERPRETATION – RF had the best inner-fold score in both tasks, but SVM was within 0.006 – a difference inside fold-to-fold noise; on the test SVM was best for Task A (slide 45). FD1820 is in all eight subsets, FD1810 and CR_lam_1800_2100 in seven. The linear PLS-DA lagged in both tasks: the class boundaries are non-linear.

SETTINGS EXPLAINED – C = penalty for misclassified training leaves (larger = more flexible boundary); γ = reach of the RBF kernel (larger = more local boundary); max_features = number of features tried at each tree split; min_samples_leaf = smallest number of leaves in a tree's end node; k = number of neighbours that vote; weights = equal votes or votes weighted by distance.

OUTPUT – Tuned models → test (L7).""",

42: """PURPOSE – Training of the networks.

CHARTS – Validation OA by epoch of the five networks for Task A and Task B.
TABLES – Epochs run, best epoch and best validation OA. Task A: DNN-F1 0.922 (epoch 148 of 208), DT-EDNet 0.920 (8 of 68), EfficientNet-B0 0.897 (7 of 67), ResNet18 0.930 (7 of 67), ConvNeXt V2-Atto 0.935 (63 of 123). Task B: DNN-F1 0.490 (90), DT-EDNet 0.458 (10), EfficientNet-B0 0.458 (101), ResNet18 0.456 (15), ConvNeXt V2-Atto 0.498 (34).

READING – Training stops 60 epochs after the best epoch (patience), so epochs run = best epoch + 60. The image networks reached their best within 7–15 epochs in Task A and then stopped improving.

NOTE – Validation OA is optimistic because the best epoch was chosen on it; the test (slides 45–47) gives the honest figure.

OUTPUT – One fitted network per task and architecture → L7.""",

43: """PURPOSE – How stable the SFFS feature choice is.

CHARTS – Share of repeated random GroupKFold(3) divisions in which SFFS selected each DSF feature: Task A with SVM (50 divisions), Task B with RF (20 divisions, 100 trees).
Task A: FD1795, FD1810, FD1820, FD830 1.00; CR_lam_1800_2100 0.92; FD755 0.90; FD1055 0.86 … FD1455 0.16.
Task B: CR_lam_1800_2100, FD810, FD1810, FD1820 1.00; CR_lam_561_750 0.95; FD1455 0.85 … FD1190 0.10.

INTERPRETATION – Features chosen in ≥ 90% of divisions do not depend on which plots happen to fall in a fold. FD1810 and CR_lam_1800_2100 – both SWIR water features – are stable in both tasks.

REFERENCE – Tian et al. (2021): SFFS repeated over divisions to check stability.

OUTPUT – Robust feature list.""",

44: """PURPOSE – How the models were tested (Step L7).

METHOD – Every fitted model predicts the 684 test leaves (15 plots) once; scaling uses the training constants of each model.
Task A: macro-F1 (main), overall accuracy (OA), Cohen's kappa, sensitivity, specificity, AUC.
Task B: macro-F1 (main), OA, kappa, per-grade precision, recall and F1, within-one-grade accuracy and quadratic weighted kappa (QWK).
95% confidence interval of the main metric: the 15 test plots are resampled with replacement 2000 times and the metric recomputed; the 2.5th–97.5th percentiles form the interval. Results are also given by stratum and for grade-1 leaves.

FORMULAS – OA = Σ n_ii/N; κ = (p_o − p_e)/(1 − p_e); precision = TP/(TP + FP); recall = TP/(TP + FN); F1 = 2PR/(P + R); macro-F1 = mean F1 over classes; within-one = share of leaves with |predicted − observed class| ≤ 1; QWK = 1 − Σw_ij O_ij/Σw_ij E_ij with w_ij = (i − j)²/(K − 1)².

WHY MACRO-F1 – The classes are unbalanced (170 healthy vs 514 diseased test leaves): calling every leaf diseased gives OA 0.75 but macro-F1 0.43. Within-one accuracy and QWK credit near misses between ordered grades.

REFERENCES – Sokolova and Lapalme (2009): performance measures for classification. Cohen (1960): kappa. Cohen (1968): weighted kappa for ordered classes. Cross et al. (2024): wheat stripe rust leaf spectra in 10 classes – exact accuracy 45–52%, within one class 79–96%. Efron and Tibshirani (1993): the bootstrap.

OUTPUT – Test metrics of every model, by task and by stratum.""",

45: """PURPOSE – Main test metric of every model.

CHARTS – Test macro-F1 of all nine models.
Task A: SVM 0.845, ConvNeXt V2-Atto 0.836, RF 0.835, DNN-F1 0.832, ResNet18 0.825, DT-EDNet 0.824, EfficientNet-B0 0.823, k-NN 0.763, PLS-DA 0.704.
Task B: RF 0.375, SVM 0.374, DT-EDNet 0.369, DNN-F1 0.364, k-NN 0.354, ResNet18 0.345, ConvNeXt V2-Atto 0.336, EfficientNet-B0 0.320, PLS-DA 0.196.

INTERPRETATION – The top models differ by ≤ 0.02, well inside the SVM interval (0.791–0.897). The networks did not beat SVM and RF: with 16–17 tabular features and about 1000 fitting leaves the pseudo-image has little spatial structure to exploit. The linear PLS-DA is clearly weaker.

OUTPUT – Best models: SVM (Task A) and RF (Task B).""",

46: """PURPOSE – Detection of diseased leaves (Task A).

TABLE – OA, kappa, macro-F1, sensitivity, specificity and AUC of all models.
ROC – True positive rate vs false positive rate of the SVM over all decision thresholds; AUC 0.941 (diagonal = chance, 0.5).
CONFUSION MATRIX (rows = observed, columns = predicted) – 148 healthy correct, 22 healthy called diseased, 63 diseased missed, 451 diseased correct.

WORKED – OA = (148 + 451)/684 = 0.876; sensitivity = 451/514 = 0.877; specificity = 148/170 = 0.871; precision (diseased) = 451/473 = 0.954; F1 diseased 0.914, F1 healthy 0.777 → macro-F1 0.845; kappa 0.692 (expected chance agreement p_e = 0.596).

INTERPRETATION – SVM is balanced. PLS-DA (specificity 0.506) and EfficientNet-B0 (0.712) call many healthy leaves diseased. About half of the 63 missed leaves are grade 1 (30 of 116, slide 49).

OUTPUT – Task A result.""",

47: """PURPOSE – The six grades (Task B).

TABLE – OA, kappa, macro-F1, within-one-grade accuracy and QWK of all models.
CHART – Precision, recall and F1 of each grade (RF).
CONFUSION MATRIX (rows = observed, columns = predicted, RF).
RF recall: grade 0 0.865 (147 of 170), grade 1 0.431, grade 3 0.197, grade 5 0.211, grade 7 0.291, grade 9 0.400. OA 0.427 (292 of 684 exact); within one grade 0.798 (546 of 684); QWK 0.676; macro-F1 0.375. DT-EDNet had the highest OA (0.453) but lower macro-F1 and QWK.

INTERPRETATION – Errors fall mostly between neighbouring grades, as the JM matrix predicted (slide 38) and as Cross et al. (2024) found for stripe rust. The leaf clip measures a small spot, while the grade describes the whole leaf.

OUTPUT – Task B result.""",

48: """PURPOSE – Performance within leaf positions, stages, dates and varieties.

CHARTS – Macro-F1 of the best model within each stratum: Task A (SVM) and Task B (RF).
Task A: L3 0.85, L5 0.83, LL 0.85; vegetative 0.78, flowering 0.85, pod formation 0.91; 11 Feb 0.67, 24 Feb 0.94, 3 Mar 0.83, 13 Mar 0.86; V1 0.83, V2 0.84, V3 0.87.
Task B: LL 0.44 (best), L3 0.35, L5 0.34; vegetative 0.28, flowering 0.33, pod 0.40; 11 Feb 0.22, 24 Feb 0.30, 3 Mar 0.31, 13 Mar 0.40; V1 0.42, V2 0.34, V3 0.37.

INTERPRETATION – Detection is stable across leaf positions and varieties and weakest on 11 Feb and in vegetative leaves, when diseased leaves were few and mostly grade 1. Grading works best where the full range of grades is present (LL leaves, 13 Mar).

OUTPUT – Robustness of the models.""",

49: """PURPOSE – Can the lightest infection be detected?

CHART – Share of the 116 grade-1 test leaves detected as diseased by each Task A model: SVM 0.741, RF 0.767, k-NN 0.741, PLS-DA 0.741, DNN-F1 0.698, DT-EDNet 0.759, EfficientNet-B0 0.819, ResNet18 0.767, ConvNeXt V2-Atto 0.828.
TABLE – SVM: recall of grade-1 leaves 0.741 (116 leaves).

INTERPRETATION – 74% of the lightest infections (1–5% of leaf area) are detected, against 88% of all diseased leaves. The networks with higher grade-1 recall had lower specificity (EfficientNet-B0 0.712, ConvNeXt V2-Atto 0.782): catching early infection costs false alarms.

OUTPUT – Limit of early detection.""",

50: """PURPOSE – Main findings, each linked to its slide.

– Red edge: REP 709.0 → 701.4 nm from grade 0 to 9, Dr −16% – chlorophyll loss (slides 14, 24).
– Reflectance at grade 9: red +45%, water bands +50 to +70%, NIR −9% (slides 19, 22–23).
– Continuum removal: every absorption becomes shallower; CR parameters take 2–3 of the five VI places (slides 16–17, 32).
– Strongest single signal: first derivative at 800 nm (|r| 0.616); White Rust Index = NDSI(780, 830), r = −0.591 (slides 20, 29–30).
– Feature set: 13 first-derivative bands shared by both tasks plus SWIR water-band CR parameters (slide 36).
– Detection (A): SVM macro-F1 0.845, AUC 0.941. Six grades (B): RF 43% exact, 80% within one grade (slides 45–47).

CONCLUSION – A leaf-clip spectrum detects white rust reliably; exact grades remain difficult because neighbouring grades overlap spectrally (JM 0.51–0.93).

POSSIBLE NEXT STEPS – Apply the same steps and test plots to the 2026-27 season; relate the leaf DSF bands to canopy/UAV spectra.""",
}
