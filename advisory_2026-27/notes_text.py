# Hand-written parts of the speaker notes of the 2026-27 advisory-committee deck.
# Each entry: steps = methodology steps the slide shows (the studies section is built from
# their "What the papers did / How I follow the papers" bullets), cites = papers cited on the
# slide (in slide order; a tuple gives the role of the paper on this slide), text = the notes.
# Slides 39, 40 and 42-46 keep their existing notes; only their reference lists are rebuilt.

MANUAL_DID = {
    "Saharan 2014": "Monograph on white rust of crucifers: Albugo candida is an obligate oomycete; zoosporangia release zoospores in cool, wet weather; local infection gives white pustules, mainly on the lower leaf surface, and systemic infection of the inflorescence gives hypertrophied racemes (stagheads); epidemiology and management are reviewed.",
    "Mahlein 2016": "Review of imaging sensors for plant disease detection (RGB, multispectral, hyperspectral, thermal, fluorescence): each sensor records a different effect of the pathogen on the plant, so the choice and combination of sensors, data analysis and machine learning decide how early and how reliably a disease is found.",
    "Barrs 1962": "Re-examined the relative turgidity method: leaf discs are weighed fresh, at full turgor after floating on water and after oven drying; RWC = (FW − DW)/(TW − DW) × 100.",
    "Premachandra 1990": "Cell membrane stability of soybean leaves from the electrical conductivity of leaf discs in water before and after heating; low stability = more electrolyte leakage = damaged membranes.",
    "Riches 2020": "Measured photosynthesis, stomatal conductance and transpiration of single leaves with the leaf chamber of a portable photosynthesis system (LI-COR), together with trace-gas emissions.",
    "Wellburn 1994": "Equations for chlorophyll a, chlorophyll b and total carotenoids from the absorbance of leaf extracts in different solvents (DMSO included), for spectrophotometers of different resolution.",
    "Lichtenthaler 1983": "Equations for total carotenoids and chlorophylls a and b of leaf extracts in different solvents from absorbance at fixed wavelengths.",
    "Lee 2005": "Collaborative study of the pH-differential method (AOAC Official Method 2005.02): absorbance at 520 and 700 nm at pH 1.0 and pH 4.5 gives total monomeric anthocyanin.",
    "Bradford 1976": "Protein assay by binding of Coomassie Brilliant Blue G-250, read at 595 nm.",
    "Kira 1992": "Introduced RELIEF: a feature gets a high weight when it differs between a sample and its nearest neighbour of the other class (near miss) but not between the sample and its nearest neighbour of the same class (near hit).",
    "Robnik-Šikonja 2003": "Analysed ReliefF (k nearest neighbours, several classes, robust to noise) and RReliefF (the version for a continuous target) and showed that they find features that act together, which simple filters miss.",
    "Pudil 1994": "Sequential floating forward selection (SFFS): after every forward step, features are removed again as long as the criterion improves, which avoids the nesting problem of plain forward selection.",
    "Li 2009": "Competitive adaptive reweighted sampling (CARS): over many Monte Carlo runs, wavelengths with small PLS regression coefficients are removed (exponentially decreasing function plus adaptive reweighted sampling); the subset with the lowest cross-validated RMSE is kept.",
    "Meinshausen 2010": "Stability selection: a selection method is run on many random subsamples and only features chosen in a high proportion of the runs are kept, which controls false selections.",
    "Lundberg 2017": "SHAP (Shapley additive explanations): the contribution of every feature to every prediction from cooperative game theory; the mean |SHAP| ranks the features of any model, including tree ensembles.",
    "Haralick 1973": "Defined the grey-level co-occurrence matrix (GLCM) and the texture measures computed from it (contrast, correlation, entropy, angular second moment, homogeneity and others) for image classification.",
    "Peng 2005": "mRMR (minimum redundancy, maximum relevance): features are added one at a time to maximise mutual information with the target and minimise mutual information with the features already chosen.",
    "Hu 2018": "Squeeze-and-excitation (SE) block: channel weights learned from globally pooled features re-scale the feature maps of a convolutional network.",
    "Woo 2018": "CBAM (convolutional block attention module): channel attention followed by spatial attention, added to convolutional blocks.",
    "He 2016": "ResNet: residual (skip) connections make very deep convolutional networks trainable; ResNet18 is the 18-layer version.",
    "Tan 2019": "EfficientNet: network depth, width and input resolution scaled together by one compound coefficient; B0 is the smallest model.",
    "Woo 2023": "ConvNeXt V2: convolutional network with global response normalisation, pre-trained as a fully convolutional masked autoencoder; Atto is the smallest version.",
    "Loshchilov 2019": "AdamW: weight decay decoupled from the adaptive gradient step of Adam, which regularises better than L2 regularisation inside Adam.",
    "Wolpert 1992": "Stacked generalisation: a second-level model learns how to combine the predictions of first-level models from their out-of-sample (cross-validated) predictions.",
    "Efron 1993": "The bootstrap: the data are resampled with replacement many times to estimate the sampling distribution of a statistic and its percentile confidence interval.",
    "Benjamini 1995": "False discovery rate: the Benjamini–Hochberg step-up procedure on sorted p-values controls the expected share of false positives when many tests are made.",
    "Rondeaux 1996": "OSAVI = (NIR − R)/(NIR + R + 0.16): a soil-adjusted vegetation index with a fixed soil factor.",
    "Zhu 2017": "Tobacco mosaic virus: leaves of inoculated and healthy plants imaged with a hyperspectral camera 2, 4 and 6 days after inoculation, before symptoms (about 5 days); SPA-selected wavelengths with machine-learning classifiers detected infection before symptoms.",
}

MANUAL_FOLLOW = {
    "Saharan 2014": "Pathogen biology, symptoms and stagheads on the slide.",
    "Mahlein 2016": "Choice of four cameras that record different plant responses.",
    "Barrs 1962": "Relative water content method.",
    "Premachandra 1990": "Membrane stability index from conductivity of leaf discs (as in the methodology, with Sairam, 1994).",
    "Riches 2020": "Gas exchange (Pn, gs, E) with the LI-6400.",
    "Wellburn 1994": "Chlorophyll a and b equations for the DMSO extract.",
    "Lichtenthaler 1983": "Carotenoid equation.",
    "Lee 2005": "Anthocyanin by the pH-differential method.",
    "Bradford 1976": "Total protein.",
    "Kira 1992": "Origin of the Relief ranking used in the selection.",
    "Robnik-Šikonja 2003": "ReliefF for classes, RReliefF for the DI, k = 10 neighbours.",
    "Pudil 1994": "SFFS for the final feature subset of each model.",
    "Li 2009": "CARS with PLS weights and the cross-validated RMSE.",
    "Meinshausen 2010": "Stability: how often each band is selected over repeated runs.",
    "Lundberg 2017": "Mean |SHAP| of a random forest to rank bands and to explain the best models.",
    "Haralick 1973": "The eight GLCM measures.",
    "Peng 2005": "mRMR to choose six texture features.",
    "Hu 2018": "SE block in the DT-EDNet embedding.",
    "Woo 2018": "CBAM in the kernel transformer block.",
    "He 2016": "ResNet18 as a comparison network.",
    "Tan 2019": "EfficientNet-B0 as a comparison network.",
    "Woo 2023": "ConvNeXt V2-Atto as a comparison network.",
    "Loshchilov 2019": "AdamW optimiser for all networks.",
    "Wolpert 1992": "Stacking trained on out-of-fold predictions.",
    "Efron 1993": "95% intervals from 2000 bootstrap resamples of whole test plots.",
    "Benjamini 1995": "Correction for testing many features.",
    "Rondeaux 1996": "OSAVI for the pot crop mask.",
    "Zhu 2017": "Early-date samples of infected and healthy plants before symptoms.",
}

SLIDES = {}

SLIDES[1] = dict(steps=[], cites=[], text="""
PURPOSE – Title slide of the advisory-committee meeting for the 2026-27 season: AI-based multimodal UAV sensing of white rust (Albugo candida) in Indian mustard.
WHAT TO SAY – The work measures the crop at three levels: canopy (four UAV cameras over the field), leaf (ASD FieldSpec leaf spectra) and plant (net-house pots). The same three objectives are answered at each level: (1) characterise the disease signal of each sensor, (2) detect the disease and grade its severity with single and fused sensors, (3) detect infection during the latent period, before symptoms. The deck covers the objectives, the data collected in the field and the net house, the processing and the analysis of each objective.
HOW TO PRESENT – 'This meeting presents the data collection plan and the full methodology for 2026-27; I would like the committee's suggestions on the design, the analysis and the timeline.'
""")

SLIDES[2] = dict(steps=[], cites=[], text="""
PURPOSE – Order of the talk.
SECTIONS – (1) Objectives. (2) Data collection: field experiment, layout, sensors, timeline, ground truth and the net-house pot study. (3) Methodology: overall flowchart, UAV image processing, data split and the single z-score. (4) UAV analysis: Objectives 1, 2 and 3 at field (canopy) level. (5) ASD and net house: the leaf-level and plant-level analyses. (6) Expected outcomes.
BOTTOM LINE – Season 2026-27 has four UAV cameras at canopy level, ASD leaf spectra at leaf level and a net-house pot study at plant level; the same three objectives are answered at each level and the results are compared, not pooled.
""")

SLIDES[3] = dict(steps=["A1"], cites=["Saharan 2014", ("Ram 2018", "Losses: yield of protected and unprotected subplots of Indian mustard varieties; the paper's review lists reported white rust losses of 17–37%."), ("Chattopadhyay 2011", "Weather that favours white rust (morning RH > 97%, afternoon RH > 40%, Tmax 16–24 °C), shown on the slide."), ("Mishra 2009", "Plant changes after infection: loss of pigments, changes in protein, phenols and sugars."), ("Bock 2010", "Limits of visual scoring: slow, subjective, rater error largest between neighbouring classes."), "Mahlein 2016"], text="""
PURPOSE – Why white rust needs a sensor-based assessment.
PATHOGEN – Albugo candida is an oomycete (not a true fungus). Local infection forms white pustules (blisters), mainly on the lower leaf surface, with chlorosis on the upper surface; systemic infection of the young inflorescence produces swollen, malformed racemes (stagheads) with sterile flowers.
LOSSES – White rust is one of the major diseases of Indian mustard in India; losses come from leaf infection and from stagheads, which replace pods.
WEATHER – Infection and spread need cool, very humid weather: morning RH > 97%, afternoon RH > 40% and Tmax 16–24 °C (forecasting thresholds for Brassica juncea in India).
PLANT CHANGES – Infected leaves lose chlorophyll and carotenoids, lose water and change structure and transpiration. These are exactly the properties that optical and thermal sensors measure.
PRESENT ASSESSMENT – Visual scoring of leaves on a 0–9 scale: slow, subjective, and possible only after pustules appear, i.e. after the latent period, when management is already late.
APPROACH (right, top) – UAV cameras record pigment, structure, water and temperature changes of the whole field repeatedly; machine learning and deep learning turn these measurements into disease estimates.
LEVELS (right, bottom) – leaf (ASD spectroradiometer), plant (net-house images) and canopy (UAV, field).
NEED – A fast, field-wide, objective and early assessment of white rust; this is the aim of the three objectives.
""")

SLIDES[4] = dict(steps=["A2"], cites=[("Mahlein 2016", "Pigment loss is recorded in the visible and red-edge bands by hyperspectral and multispectral cameras."), ("Liu 2024", "Colour, texture and temperature features from UAV optical and thermal images of a leaf disease."), ("Feng 2022", "Water and tissue damage in NIR–SWIR bands and indices; thermal and RGB features fused with them."), ("Calderón 2013", "Thermal camera: infected plants transpire less and become warmer than healthy plants.")], text="""
PURPOSE – Why several cameras: each records a different effect of white rust on the plant.
ROW 1 – Pigment loss and chlorosis → hyperspectral and multispectral cameras (visible and red-edge bands) → bands, red-edge parameters (REP, Dr, SDr) and chlorophyll indices. Chlorophyll loss shifts the red edge to shorter wavelengths and raises red reflectance.
ROW 2 – Chlorotic patches and an uneven canopy → RGB, multispectral and hyperspectral images → colour indices, texture (GLCM) and the texture fusion index (TTFI). The white pustules form mainly on the lower leaf surface, so the cameras looking down see the chlorotic patches and the uneven canopy, not the pustules.
ROW 3 – Water loss and tissue damage → hyperspectral NIR–SWIR bands and ASD leaf spectra → NIR and SWIR bands and water indices.
ROW 4 – Reduced transpiration → thermal camera → canopy temperature and its normalised forms: CTD (canopy minus air temperature), CTR (canopy/air ratio), NRCT (normalised relative canopy temperature).
KEY POINT – Because each camera records a different effect, the cameras are analysed separately first (Objective 1: one disease-specific feature set per camera) and then fused (Objective 2).
""")

SLIDES[5] = dict(steps=[], cites=[], text="""
PURPOSE – The three objectives, the question each answers, and their expected outputs (wording of the approved objectives kept unchanged).
OBJECTIVE 1 – Characterise white rust through multimodal UAV sensing. Question: which features of each sensor follow white rust? Outputs: optimal wavelengths (OW), the White Rust Index (WRI) and a disease-specific feature set (DSF) for each camera.
OBJECTIVE 2 – Detect and discriminate disease severity through AI-based multimodal data fusion. Question: which camera or fusion and which model detects and grades severity best? Output: accuracy of the 15 sensor sets (single cameras and all combinations) with all models.
OBJECTIVE 3 – Pre-symptomatic stage. Question: can infected subplots be found on 2, 5 and 8 days after inoculation, before pustules appear? Outputs: pre-symptomatic models, the earliest detection day and maps. In the analysis this is detection of an infection that is already present (confirmed by microscopy or PCR) during the latent period, not prediction of a future infection.
LINK – Objective 1 selects the features of each camera on the training plots; Objectives 2 and 3 use them unchanged, so no feature is chosen twice and the test plots never influence the selection.
""")

SLIDES[6] = dict(steps=[], cites=[], text="""
PURPOSE – All data of the season in one table: level, data, place, what one sample is and what it is used for.
CANOPY – UAV hyperspectral, multispectral, RGB and thermal images of the field (NePPA, 48 plots) on 14 dates (baseline + 13). One sample = one subplot on one date = mean of its crop pixels. Used for Objectives 1–3 (main analysis).
CANOPY LABELS – Leaf scores of 5 plants per subplot (15 leaves) → disease index (DI) on 13 dates; the label of every UAV model.
LEAF – ASD FieldSpec leaf spectra of the centre plant of every subplot (3 graded leaves), 13 dates + baseline; one sample = one graded leaf; leaf-level analysis.
PLANT – Net house, 48 pots: RGB, multispectral and thermal images plus ASD leaf spectra (the ASD is the only hyperspectral sensor in the net house); one sample = one plant on one date; plant-level analysis.
SUPPORT – Physiology (10 parameters), IARI station weather and confirmation leaves, in the field and the net house; used to explain the sensor signals, for epidemiology and to confirm the pre-symptomatic labels.
INDEPENDENT TEST – UAV images and GPS-tagged patches in farmers' fields (Bharatpur), 2–3 dates; used only to test the frozen models.
""")

SLIDES[7] = dict(steps=[], cites=[], text="""
SECTION DIVIDER – Data collection: field experiment, layout, sensors, timeline, ground truth, farmers' fields and the net-house pot study, season 2026-27.
""")

SLIDES[8] = dict(steps=["A1", "A1.1"], cites=[("Blasch 2023", None), ("Chattopadhyay 2011", None), ("Mishra 2009", None)], text="""
PURPOSE – Design of the field experiment.
SITE AND SEASON – NePPA field, ICAR-IARI, New Delhi, rabi 2026-27.
TREATMENTS – 3 varieties (V1 PM 26, V2 Pusa Vijay, V3 PM 37) × 4 sowing dates at 7-day intervals (D1 19 Nov, D2 26 Nov, D3 3 Dec, D4 10 Dec 2026) = 12 treatments.
INOCULATION – All 36 plots of R1–R3 on 30 Dec 2026, in the evening, with a zoosporangial suspension of A. candida (1.5 × 10⁵ zoosporangia mL⁻¹) sprayed on both leaf surfaces. One inoculation date on four sowing dates gives four crop ages at inoculation (D1 41, D2 34, D3 27, D4 20 days).
HEALTHY PLOTS – One uninoculated plot of every treatment (plots 1–12) in a separate block, 10 m from the inoculated block, so that spores from neighbouring plots do not infect them.
PLOT – 5 m × 3 m, divided into 4 quadrant subplots (2.5 m × 1.5 m) separated by 0.5 m bunds and 2 m channels. 48 plots × 4 subplots = 192 subplots, the sampling units on each of the 14 dates.
WHY THIS DESIGN – Different crop ages and varieties create a range of severity; each inoculated treatment has a healthy plot of the same age and variety; whole plots are later kept together in the training/test split.
OUTPUT – One inoculation date on four crop ages × three varieties gives a range of severity, with healthy plots of the same age and variety.
""")

SLIDES[9] = dict(steps=["A1", "A1.2"], cites=[], text="""
PURPOSE – Field layout with the plot codes.
LAYOUT – Total 48 m × 24 m with a 10 m buffer zone. Healthy block (plots 1–12, uninoculated control) is separated from the inoculated block (R3 13–24, R2 25–36, R1 37–48). Each plot code gives sowing date (D1–D4) and variety (V1–V3); the number in brackets is the plot ID. Channels and bunds separate the plots; the Amrit Sarovar pond lies beside the field.
WHY SEPARATE – Healthy plots inside the inoculated block would be infected by spores from neighbouring plots. The healthy block is kept healthy by distance and protection (Step A1.2) and is needed as the control for the pre-symptomatic comparison, the baseline corrections and the healthy class of Task A.
USE – The same plot IDs are used for the training/test split (15 test plots fixed before the first flight: 1, 4, 5, 8; 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48) and for the UAV regions of interest (48 plots, 192 subplots).
""")

SLIDES[10] = dict(steps=["A2"], cites=[], text="""
PURPOSE – The UAV cameras and handheld instruments, their bands, pixel sizes and what they record.
RGB (DJI Phantom) – 3 bands, ground pixel about 0.8 cm: colour and texture.
MULTISPECTRAL (MicaSense RedEdge-MX) – 475, 560, 668, 717 and 840 nm, about 2 cm: bands, indices and texture.
THERMAL (FLIR Vue Pro R) – 7.5–13.5 µm, about 3.9 cm: canopy temperature.
HYPERSPECTRAL (Headwall Co-Aligned HP) – VNIR–SWIR 400–2500 nm, 613 bands of which 483 are usable (water-absorption and noisy edge bands removed), about 2.2 cm: pigments, structure and water.
ASD FIELDSPEC 4 (leaf clip) – 350–2500 nm on single leaves with its own lamp: leaf spectra without sun, sky or soil.
IRGA AND LABORATORY – LI-6400 gas exchange and leaf samples from the designated subplot: gas exchange, pigments, RWC, MSI and protein.
OUTPUT – All UAV cameras are flown on the same dates over the same subplots; the ASD and the ground instruments give leaf spectra, labels and physiology for the same subplots. Methods and references of each step are on slides 11–13 and 20–21.
""")

SLIDES[11] = dict(steps=["A2.1", "A3.1", "A7"], cites=[], text="""
PURPOSE – Calendar of the field data.
DATES – 14 data dates: baseline flight on 29 Dec (DAI −1, one day before inoculation), inoculation on 30 Dec (DAI 0, no data), 3 pre-symptomatic dates (1, 4, 7 Jan = 2, 5, 8 DAI) and 10 post-symptomatic dates (11 Jan = 12 DAI, then every 7 days to 15 Mar = 75 DAI).
ON EVERY DATE – The four UAV cameras, ASD leaf spectra, the RGB digital camera and the visual disease scoring.
CONFIRMATION LEAVES – 2, 5 and 8 DAI only (microscopy or PCR), to confirm that inoculated subplots are infected and healthy subplots are not, while no pustules are visible.
PHYSIOLOGY – IRGA gas exchange and the biochemical parameters (RWC, MSI, pigments, protein) on 8, 19, 40 and 61 DAI.
WHY A BASELINE FLIGHT – Before symptoms the disease signal is small compared with differences between plots (soil, emergence, density). The DAI −1 flight lets every subplot be compared with itself (own baseline) and the healthy plots remove the effect of the date (healthy baseline) – the corrections of Objective 3 (slides 31, 39, 40).
WHY 12 DAI AS FIRST POST-SYMPTOMATIC DATE – The latent period of A. candida isolates at 18–20 °C is about 9–12 days, so pustules are expected from about 12 DAI.
""")

SLIDES[12] = dict(steps=["A3"], cites=[("Conn 1990", None), ("Mishra 2009", None), ("Liu 2024", None), ("Bock 2010", None)], text="""
PURPOSE – How the ground truth (label) of every UAV model is measured.
GRADES (table) – Each leaf graded 0, 1, 3, 5, 7 or 9 by the leaf area covered by pustules: 0, 1–5%, 6–10%, 11–25%, 26–50%, > 50%. The same limits define the classes of the subplot DI: healthy (DI = 0), very low (0–5), low (5–10), moderate (10–25), high (25–50), very high (> 50).
SAMPLING (left) – 5 tagged plants per subplot: the centre plant (★, also the ASD plant) and 4 corner plants; on each plant leaves L3, L5 and the lowest green leaf; both leaf surfaces are inspected because pustules form mainly on the lower surface. 5 plants × 3 leaves = 15 graded leaves per subplot and date.
DISEASE INDEX – DI (%) = Σ(grade × number of leaves) / (9 × 15) × 100. The grading key uses standard area diagrams.
WHY – The DI is the label of every UAV model; five plants spread over the subplot represent the area seen by the cameras; written grade limits and one trained scorer for all dates reduce rater error.
OUTPUT – One DI per subplot and date from 15 graded leaves → the labels of Task A (DI = 0 vs > 0), Task B (DI class) and Task C (DI %).
""")

SLIDES[13] = dict(steps=["A4", "A7", "A6", "A3.1"], cites=[("Tian 2021", "ASD FieldSpec 4 with the leaf clip on graded leaves, as for rice leaf blast."), ("Barrs 1962", None), ("Premachandra 1990", None), ("Riches 2020", None), ("Wellburn 1994", None), ("Lichtenthaler 1983", None), ("Lee 2005", None), ("Bradford 1976", None), ("Chattopadhyay 2011", "Station weather (Tmax, Tmin, RH I, RH II, rainfall, sunshine) related to white rust development."), ("Zhang 2024", "Infection confirmed in the tissue itself on the imaging days, before relating spectra to infection.")], text="""
PURPOSE – The other field data: ASD leaf spectra, physiology, station weather and confirmation leaves.
ASD LEAF SPECTRA – ASD FieldSpec 4 with the leaf clip (own halogen lamp) on the 3 graded leaves of the centre plant of every subplot; 2 readings per leaf (each side of the midrib), averaged; white reference as in the protocol; ViewSpec splice correction at the 1000 and 1800 nm detector joins. 192 subplots × 3 leaves = 576 leaves per date: 576 on the baseline date, 1728 on the 3 pre-symptomatic dates and 5760 on the 10 post-symptomatic dates.
PHYSIOLOGY (4 dates: 8, 19, 40, 61 DAI) – On the designated subplot of each plot: chlorophyll a and b (DMSO extraction, spectrophotometry), carotenoids, anthocyanin (pH differential), total protein (Bradford), relative water content, membrane stability index (electrolyte leakage) and gas exchange (Pn, gs, E) with the LI-6400 IRGA. Method and reference of each parameter are in the table.
STATION WEATHER – IARI observatory, daily Tmax, Tmin, RH I (morning), RH II (afternoon), rainfall and sunshine. Only station data are used; there is no microclimate logger. Within one season every subplot has the same weather on a date, so weather is used for epidemiology (disease progress vs weather), not as a model input.
CONFIRMATION LEAVES – On 2, 5 and 8 DAI, 6 extra leaves (not the tagged ones) from each of the 48 plots, i.e. 288 leaves per date and 864 in total, checked by microscopy or PCR. Inoculated plots must test positive and healthy plots negative while no pustules are visible; only confirmed subplots enter the pre-symptomatic data set.
WHY – Leaf spectra record the disease without sun, sky, soil or atmosphere and link leaf and canopy; physiology explains why the camera features respond; confirmation proves that the pathogen was present on the flight day, which later symptoms alone cannot show (a plot can be infected later by spores from its neighbours).
OUTPUT – Leaf spectra for the leaf-level analysis, physiology to explain the sensor signals, weather for epidemiology and confirmed pre-symptomatic labels.
""")

SLIDES[14] = dict(steps=["A5", "A8"], cites=[("Chen 2023", None), ("Mandal 2023", None), ("Zhu 2017", "Separate early-date samples of inoculated and healthy plants before symptoms."), ("Lv 2023", "Healthy vs infected labels during the asymptomatic stage; here infection is confirmed by microscopy or PCR."), ("Yuan 2025", None)], text="""
PURPOSE – The labels (tasks) of the models and the independent test data.
POST-SYMPTOMATIC DATES (12–75 DAI) – Task A: healthy (DI = 0) vs diseased (DI > 0). Task B: DI class 0, 1, 3, 5, 7, 9. Task C: DI (%) as a number (regression). Each task answers a different question (is it diseased? how severe? what score?) and has its own models and metrics.
PRE-SYMPTOMATIC DATES (2, 5, 8 DAI) – Healthy: subplot of a non-inoculated plot, no pustules on any date (both surfaces), confirmation leaves negative. Latent infected: inoculated subplot whose infection is confirmed by microscopy or PCR on 2, 5 or 8 DAI while no pustules are visible yet (latent period). Subplots that fit neither group are not used.
FARMERS' FIELDS (independent test) – (1) Choose 8–10 fields and patches of every DI class (2.5 m × 1.5 m, the size of a subplot). (2) Grade 5 plants, leaves L3, L5, LL → patch DI → class. (3) Patch locations geotagged with RTK GNSS and marked with coloured flags so that label and pixels come from the same place. (4) Fly the four cameras with the IARI settings on 2–3 dates. (5) Test: patch features → frozen models (no refitting).
OUTPUT – Labels for Tasks A, B, C and for the pre-symptomatic task, and an independent test set under natural infection.
""")

SLIDES[15] = dict(steps=["N1", "N2"], cites=[("Mishra 2009", None)], text="""
PURPOSE – Design of the net-house pot study (plant level). Full details of set-up, ground data, processing and analysis are on slides 42–45.
EXPERIMENT – Mustard in the net house of the Division of Plant Pathology, IARI. 12 treatments = 4 sowing dates (D1 26 Nov, D2 3 Dec, D3 10 Dec, D4 17 Dec 2026; 7-day intervals) × 3 varieties (V1 PM 26, V2 Pusa Vijay, V3 PM 37). 48 pots, one plant each: 36 inoculated (12 treatments × 3 replications, R1–R3) + 12 healthy (one per treatment) in a separate isolation compartment.
INOCULATION – 6 Jan 2027; 1.5 × 10⁵ zoosporangia mL⁻¹; polythene cover for 3 days after inoculation; RH 80–90%, about 19 °C.
DATA COLLECTION – DAI −1 (baseline), 2, 5, 8 and 12 DAI, then every 7 days to 75 DAI (14 dates); visual severity on the 0–9 scale.
LAYOUT (bottom) – Isolation compartment with the 12 healthy pots; inoculated compartment with R3, R2 and R1 (12 pots each); pot code = sowing date and variety, number = pot ID.
WHY – Humidity can be kept high after inoculation, the inoculation date is exact and there is no outside inoculum or fungicide, so healthy and inoculated plants differ only by the inoculum.
""")

SLIDES[16] = dict(steps=["N3"], cites=[], text="""
PURPOSE – Calendar of the net-house data.
DATES – 14 data dates: 5 Jan (DAI −1, baseline), inoculation 6 Jan (DAI 0), 8, 11 and 14 Jan (2, 5, 8 DAI, latent period), then 18 Jan (12 DAI) and every 7 days to 22 Mar (75 DAI).
ON EVERY DATE – RGB digital camera, MicaSense multispectral camera, FLIR thermal camera, ASD leaf spectra and visual disease severity.
CONFIRMATION LEAVES – 2, 5, 8 DAI (microscopy or PCR).
PHYSIOLOGY – IRGA and biochemical parameters on 8, 19, 40 and 61 DAI, the same DAI as the field.
WHY THE SAME DAI AS THE FIELD – Plant-level and canopy-level results (earliest detection day, selected bands, physiology–DI relations) are compared date by date (slide 45).
""")

SLIDES[17] = dict(steps=["D1", "A5"], cites=[], text="""
PURPOSE – How many samples each data set has and how they are divided into training (33 plots) and test (15 plots), 70:30.
UAV, PER CAMERA – Post-symptomatic: 10 dates × 192 subplots = 1920 subplot-dates (1320 training / 600 test). Pre-symptomatic: 3 dates = 576 (396 / 180). Baseline: 192 subplots (132 / 60).
LEAF GRADES – 2880 grades per date (192 subplots × 15 leaves) → subplot DI; they are labels, not samples.
ASD LEAF SPECTRA – 13 dates (pre- and post-symptomatic) = 7488 leaves (5148 / 2340); with the baseline date 8064 (5544 / 2520). Pre- and post-symptomatic leaves are analysed separately (slide 46).
PHYSIOLOGY – 48 values per parameter and date (one designated subplot per plot); description only.
NET HOUSE – 48 pots × 14 dates = 672 plant-dates: 462 training (33 pots) / 210 test (15 pots), split by whole pots.
FARMERS' FIELDS – 2–3 dates, at least 300 patch-dates, all used as independent test only.
RULE – The 15 test plots (4 healthy + 11 inoculated) are fixed before the first flight and used once; everything else is learned on the 33 training plots.
""")

SLIDES[18] = dict(steps=[], cites=[], text="""
SECTION DIVIDER – Methodology: overall flowchart, UAV image processing, features, data split and the single z-score.
""")

SLIDES[19] = dict(steps=[], cites=[], text="""
PURPOSE – The whole methodology in one flowchart.
TOP ROW – Data collection (UAV images of 4 cameras on 14 dates, leaf scores → DI, ASD leaves, physiology, station weather, farmers' fields, net house) → image processing (calibration → crop mask → subplot means) → features (bands, red edge, continuum removal, indices, texture, thermal) → split by plots (7:3) and one z-score with training-plot constants.
OBJECTIVES – Objective 1: characterisation and the disease-specific feature set (DSF) of each camera. Objective 2: detection and severity by fusion. Objective 3: pre-symptomatic detection (infected subplots in the latent period).
SIDE ANALYSES – Epidemiology (station weather vs disease progress); ASD (leaf level) and net house (plant level) with the same three objectives.
HOW TO PRESENT – Each later slide is one box of this chart; the methods and references are given on those slides.
""")

SLIDES[20] = dict(steps=["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "B10.1", "B13"], cites=[("Aasen 2018", None), ("Guo 2021", None, "B2"), ("Ma 2026", "Noisy bands excluded before the analysis; here 613 → 483 bands, then Savitzky–Golay smoothing.", "B3"), ("Leinonen 2004", None), ("Kruse 1993", None, "B9"), ("Zhang 2019a", None), ("Liu 2024", None, "B13")], text="""
PURPOSE – From raw UAV images to one value per feature, subplot and date.
1 CALIBRATION – Reflectance from the calibration panels imaged on every flight (empirical line); thermal radiance → temperature (°C). Only calibrated values can be compared between dates, plots and cameras.
2 MOSAICS – Orthomosaics by structure from motion; RTK-surveyed ground control points for georeferencing.
3 HS BANDS – 613 → 483 usable bands (noisy edges and water-absorption bands removed); Savitzky–Golay smoothing (window 5, order 2).
4 PROJECTION – UTM zone 43N; clip to the field.
5 CO-REGISTRATION – MS, RGB and thermal mosaics registered to the hyperspectral mosaic; every camera keeps its own pixels (no resampling), because fusion is done at subplot level and resampling would interpolate measured values and change texture.
6 ROIS – 48 plot and 192 subplot polygons.
7 SAM + NDVI – Spectral angle mapper (angle 0.3 rad to mustard reference spectra from training regions) and NDVI (R898, R684).
8 CROP MASK – NDVI > 0.6 AND classified as mustard by SAM; eroded by 1 pixel to drop mixed edge pixels. Soil, shadow and grass between rows change the spectrum and temperature independently of disease.
9 MASK TRANSFER – The hyperspectral crop polygons are moved onto the MS, RGB and thermal images with an inner buffer (half a pixel diagonal plus the registration error), so all cameras use the same plants.
10 SUBPLOT VALUE – Mean of the crop-mask pixels of each subplot (flowers kept as part of the crop).
OUTPUT – One value per feature for every subplot and date: the mean of its crop pixels.
""")

SLIDES[21] = dict(steps=["C1", "C1.1", "C2", "C3", "C4", "C5"], cites=[("Demetriades-Shah 1990", None), ("Shukla 2023", None), ("Ma 2026", None, "C2"), ("Liu 2024", None), ("Feng 2022", "CTD, CTR and NRCT computed from canopy and air temperature to remove the effect of air temperature.")], text="""
PURPOSE – The candidate features of each camera (before any selection).
HYPERSPECTRAL (1056) – 483 reflectance bands + 483 first-derivative bands (966); red-edge parameters REP, Dr (maximum of the first derivative in the red edge) and SDr (its sum) (3); continuum-removal parameters, 4 regions × 3 (band depth, its wavelength, area) (12); 48 published indices + best NDSI, best RSI and the White Rust Index (51); GLCM texture of the first 3 principal components (8 measures × 3 = 24). 966 + 3 + 12 + 51 + 24 = 1056.
MULTISPECTRAL (58) – 5 bands; 12 indices + the best two-band normalised difference (13); GLCM texture of the 5 bands (40). 5 + 13 + 40 = 58.
RGB (33) – 6 colour indices + hue, saturation, value (9); GLCM texture of R, G, B (24).
THERMAL (18) – Mean, median, SD, percentiles and maximum temperature difference (6); CTD, CTR, NRCT and the difference from the healthy plots of the same flight (4); GLCM texture (8).
WHY – The first derivative removes brightness offsets and sharpens the red edge; continuum removal puts every absorption feature on a common 0–1 baseline; indices summarise pigments, structure and water and can be compared with other studies; texture records the uneven canopy that spectra miss; the normalised temperatures remove the effect of air temperature.
OUTPUT – Indices, red-edge and continuum-removal parameters are computed on reflectance first; all features are then z-scored once (slide 23).
""")

SLIDES[22] = dict(steps=["D1", "D2"], cites=[("Ma 2026", None), ("Hastie 2009", None), ("Roberts 2017", "Grouped cross-validation: related samples (here the 4 subplots and dates of a plot) are kept in the same fold."), ("Bijlwan 2025", None)], text="""
PURPOSE – How the data are divided so that the test is honest.
TEST PLOTS – 15 of the 48 plots (4 healthy: 1, 4, 5, 8; 11 inoculated: 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48), chosen to cover every treatment and fixed before the first flight; 33 training plots (8 healthy + 25 inoculated). Whole plots are assigned: the 4 subplots and all dates of a plot are on one side only, because they share soil, crop and inoculum.
MACHINE LEARNING – Inner validation by GroupKFold(3) by plot inside the 33 training plots: three rounds of 22 fitting + 11 scoring plots (fold diagram, right).
NETWORKS – 22 fitting plots + 11 validation plots for early stopping.
SAME SPLIT EVERYWHERE – Every camera, sensor set, model and the ASD leaves use the same test plots, folds and validation plots, so results can be compared directly.
WHY – A model must be tuned on data it is not tested on; tuning on the test plots would make the test accuracy optimistic; a random split of subplots would put neighbouring subplots of one plot on both sides (leakage).
OUTPUT – A plot is never on both sides; tuning happens only inside the 33 training plots; the 15 test plots are predicted once.
""")

SLIDES[23] = dict(steps=["D3"], cites=[("Hastie 2009", "One unsupervised z-score before the folds; every step that uses the labels stays inside the training plots."), ("Bijlwan 2025", None), ("Feng 2020", None), ("Huang 2020", None), ("Shafiee 2021", None), ("Nguyen 2023", None)], text="""
PURPOSE – One normalisation (z-score) of every feature, done once, at the beginning.
TOP ROW – Physical values first (reflectance, °C, white-referenced leaf spectra) → formulas computed on these physical values (indices, derivative and continuum removal on reflectance; CTD on °C) → split (33 training / 15 test plots) → mean and SD of each feature from the training plots only → z = (x − mean)/SD applied to all plots.
BOTTOM ROW – Every later step reads the same stored z-scores: selection (CARS, filters, ReliefF, mRMR, VIF), fusion (joined z-scores of the cameras), ML models (SFFS, SVM, RF, k-NN, PLS) and networks (DNN-F1, DNN-F2, DT-EDNet); new data (test plots, farmers' fields) are scaled with the same stored constants.
WHY – Features have very different units and ranges (reflectance 0–1, first derivative about 100 times smaller, °C, texture in tens or hundreds); PLS, PCA, SVM, k-NN and networks are sensitive to these ranges; one z-score puts every feature on one scale for every step, and fitting it on the training plots keeps the test plots out.
WHY NOT RE-SCALE LATER – The z-score uses no labels, so it can be done once before the folds; scaling again inside a step would change the features between steps.
OUTPUT – Mean and SD learned on the training plots, applied to all plots, stored and read by every later step; nothing is scaled again.
""")

SLIDES[24] = dict(steps=[], cites=[], text="""
SECTION DIVIDER – UAV analysis: Objective 1 (characterisation), Objective 2 (detection and severity), Objective 3 (pre-symptomatic detection).
""")

SLIDES[25] = dict(steps=["1.1.1", "1.6.1", "1.7.1", "1.8.0"], cites=[("Mustafa 2023", "Responses described from the asymptomatic to the symptomatic period."), ("Ma 2026", "Selection of bands, indices and texture before the models."), ("Mishra 2009", "Physiological explanation of the white rust signal."), ("Tian 2021", "Analysis of the asymptomatic stage.")], text="""
PURPOSE – The four activities of Objective 1.
1 DESCRIBE (all 48 plots) – Response curves, correlation with DI, results by stratum and continuum-removed spectra (slide 26).
2 SELECT (33 training plots) – Optimal wavelengths, indices and the WRI, texture and the TTFI, per camera → disease-specific feature set (DSF) (slides 27–30).
3 EXPLAIN (all plots) – Plant parameters related to the DI and to the DSF (slide 31, left).
4 EARLY STAGE (pre-symptomatic samples) – Baseline analysis, pre-symptomatic curves and features (slide 31, right).
WHY DESCRIBE ON ALL PLOTS BUT SELECT ON TRAINING PLOTS – Description does not fit anything that is later tested; selection does, so it uses only the training plots.
OUTPUT – The DSF of each camera and task, used unchanged by Objectives 2 and 3.
""")

SLIDES[26] = dict(steps=["1.1.1", "1.1.2", "1.1.3", "1.1.4"], cites=[("Mahlein 2013", None), ("Shukla 2023", "Correlation of reflectance and derivatives with the disease grade in mustard."), ("Ma 2026", None), ("Blasch 2023", None)], text="""
PURPOSE – How each camera feature changes with severity (description, all 1920 post-symptomatic subplot-dates per camera).
MEAN SPECTRA AND FEATURES – Mean ± SD per DI class (0, 1, 3, 5, 7, 9) and the % difference from class 0.
CORRELATION WITH DI – Pearson and Spearman r of every feature with the DI, all dates pooled and per date.
CONTINUUM REMOVAL – Continuum-removed spectra by class; sensitive regions compared with those from reflectance and the first derivative.
STRATA – Results by variety, sowing date, growth stage and DAI, because severity, crop age and stage change together.
OUTPUT – How each camera feature changes with severity, across varieties, sowing dates, stages and days after inoculation.
""")

SLIDES[27] = dict(steps=["1.2.1", "1.2.2"], cites=[("Ma 2026", None), ("Mandal 2023", None), ("Demetriades-Shah 1990", "The first derivative is about 100 times smaller than reflectance, so the two are z-scored before PLS."), ("Tian 2021", None), ("Lundberg 2017", None), ("Li 2009", None), ("Meinshausen 2010", None)], text="""
PURPOSE – Optimal wavelengths (OW) of the hyperspectral camera (Step 1.2), on the 33 training plots (1320 subplot-dates).
483 REFLECTANCE BANDS – Unscaled reflectance; NDSI and RSI R² maps with the DI.
BAND-PAIR MAPS – NDSI = (Rλ1 − Rλ2)/(Rλ1 + Rλ2) and RSI = Rλ1/Rλ2 for every band pair; R² of each with the DI.
EFFECTIVE RANGES – Bands that occur in pairs with R² > 0.5 in both maps (if no pair reaches 0.5, the top 5% of pairs).
WHY Z-SCORE ONLY AFTER THE MAPS – A ratio of z-scores has no physical meaning, so the maps use reflectance; the first derivative (FD) is about 100 times smaller than reflectance and PLS is scale-sensitive, so the candidates are z-scored before SHAP and CARS.
CANDIDATES – Reflectance and FD bands inside the effective ranges, z-scored with the training-plot constants.
SHAP TOP 40% – Random forest (500 trees); bands ranked by mean |SHAP|; the top 40% kept.
SHAP BEFORE CARS – SHAP drops bands with no model contribution; Monte Carlo cross-validation (MCCV) sets the number of PLS components; CARS removes redundant bands.
CARS – PLS regression weights, 50 iterations; the subset with the lowest GroupKFold(3) RMSE is kept.
STABILITY – Repeat runs with different random seeds; how often each band is selected.
OW – About 10–15 reflectance or FD bands, used by the models.
YOUR NOTE (kept) – the native 483 bands are used, without 6-nm binning, as advised.
OUTPUT – About 10–15 optimal wavelengths, selected on the training plots only.
""")

SLIDES[28] = dict(steps=["1.3.1", "1.3.2", "1.4.1", "1.4.2"], cites=[("Mahlein 2013", "Same index form (NDSI + w × R), the 50-nm rule, the weights and balanced accuracy; here on the native bands, without 6-nm steps."), ("Ma 2026", None), ("Lin 2024", None), ("Robnik-Šikonja 2003", None), ("Nitu 2025", None)], text="""
PURPOSE – Hyperspectral indices, the White Rust Index (WRI) and the redundancy filter → five indices (VI) per task.
WRI (top) – WRI = NDSI(λ1, λ2) + w × Rλ3, searched on the 33 training plots (1320 subplot-dates) on unscaled reflectance; λ1 and λ2 at least 50 nm apart; w ∈ {−1, −0.5, 0, 0.5, 1}; the combination with the highest |r| with DI is kept and its balanced accuracy (healthy vs diseased) is reported. The form follows the disease-specific indices of sugar-beet diseases.
66 CANDIDATES – 48 published indices + 3 red-edge parameters + 12 continuum-removal parameters (4 regions × 3) + best NDSI, best RSI (bands at least 10 nm apart) and the WRI; all from unscaled reflectance.
RANK BY RELEVANCE – |r| with DI (Tasks B, C); JM distance between healthy and diseased (Task A); training plots, all dates pooled.
GREEDY FILTER – Keep the top-ranked index; remove every index with Pearson or Spearman |r| > 0.9 to it; repeat with the remaining ones.
RELIEFF / RRELIEFF – ReliefF for classes (Tasks A, B), RReliefF for the DI (Task C); k = 10 neighbours; the top 5 per task = VI.
WHY |r| > 0.9 – There is no universal limit; above 0.9 means strong redundancy, and the same cut-off was used for wavelengths and indices of a crop disease.
WHY FILTER BEFORE RELIEFF – ReliefF does not remove near-copies: two almost identical indices get almost the same weight, so both would enter the top 5.
UNSCALED OR Z-SCORED? – The indices are made from unscaled reflectance; |r|, the JM distance and ReliefF (which divides by each feature's range) give the same result on z-scores.
YOUR NOTE (kept) – native wavelengths only, no 6-nm bins.
OUTPUT – Five non-redundant indices (VI) per task, from the training plots only; the WRI stays only if selected; the same filter + ReliefF gives the top five of the MS spectral, RGB colour and thermal groups; all go to the VIF step with the OW and texture.
""")

SLIDES[29] = dict(steps=["C3", "1.5.1", "1.5.2"], cites=[("Guo 2021", "PCA before texture so that the texture is computed on a few component images."), ("Haralick 1973", None), ("Yue 2019", "Texture depends on pixel size, so it stays within its own camera."), ("Lin 2024", "Same greedy |r| > 0.9 filter as for the indices."), ("Peng 2005", None), ("Ma 2026", None, "1.5.2")], text="""
PURPOSE – Texture features and the Tri-band Texture Fusion Index (TTFI).
PRINCIPAL COMPONENTS – PCA of the crop pixels with loadings from the training plots (all dates); the first 3 PCs (> 95% of the variance) become three images.
GLCM – Grey-level co-occurrence matrix in a 3 × 3 window, distance 1, 4 directions, 64 grey levels; 8 measures × 3 PCs = 24 texture features per subplot.
|r| > 0.9 FILTER – Greedy, by relevance, as for the indices (Pearson or Spearman); near-copies removed.
MRMR – Mutual information with DI minus the redundancy with the features already kept; the top 6 = TF1–TF6.
TTFI SEARCH – 120 ordered triplets of TF1–TF6 (6 × 5 × 4) × 3 formulas = 360 candidates: TTFI1 = (TFa + TFb)/TFc; TTFI2 = TFa × TFb/TFc; TTFI3 = TFa × (TFa + TFb)/(TFb + TFc), from the unscaled texture values; the candidate with the highest |r| with DI is kept.
WHY PCA FIRST – GLCM of all 483 bands would give 3864 near-identical features; 3 PC images keep > 95% of the variance.
GLCM MEASURES – Mean, variance, homogeneity, contrast, dissimilarity, entropy, second moment and correlation.
MS AND RGB TEXTURE – No PCA: GLCM of the 5 MS bands (40) or of R, G, B (24); each camera keeps its own texture.
OUTPUT – Six texture features (TF1–TF6) and one TTFI per camera (HS, MS, RGB), from the training plots only; both go to the VIF step.
""")

SLIDES[30] = dict(steps=["1.6.1", "1.6.2", "1.6.3", "1.6.4", "1.6.5"], cites=[("Ma 2026", "Hyperspectral bands: effective ranges → SHAP → CARS."), ("Robnik-Šikonja 2003", None), ("Mustafa 2023", None), ("Liu 2024", None), ("Huang 2020", None), ("Feng 2022", "Normalised temperatures (CTD, CTR, NRCT) kept as thermal features without screening."), ("Lv 2023", None), ("Tian 2021", "VIF < 10 on the selected pool before SFFS.")], text="""
PURPOSE – Feature selection for each camera separately → disease-specific feature set (DSF).
HYPERSPECTRAL – Bands R + FD (966): effective ranges → SHAP top 40% → CARS → OW ≈ 10–15. Indices (66): |r| > 0.9 filter → ReliefF/RReliefF → VI top 5. Texture (24, 3 PCs): |r| > 0.9 filter → mRMR top 6 → TF1–TF6 + TTFI. Pool of 22–27 features → VIF < 10 → DSF-HS.
MULTISPECTRAL – Spectral (18: 5 bands + 13 indices): |r| > 0.9 → ReliefF/RReliefF → top 5. Texture (40 = 8 measures × 5 bands): |r| > 0.9 → mRMR top 6 + TTFI-MS. Pool 12 → VIF < 10 → DSF-MS.
RGB – Colour (9: 6 indices + mean H, S, V): |r| > 0.9 → ReliefF/RReliefF → top 5. Texture (24 = 8 measures × R, G, B): |r| > 0.9 → mRMR top 6 + TTFI-RGB. Pool 12 → VIF < 10 → DSF-RGB.
THERMAL – Statistics (6) + texture (8): |r| > 0.9 → ReliefF/RReliefF → top 5. Normalised temperatures (4: CTD, CTR, NRCT, difference from the healthy plots) always kept, not screened. Pool 9 → VIF < 10 → DSF-TIR.
VIF < 10 – The variance inflation factor of every feature in the pool is computed; the largest is removed one at a time until all are below 10, so no feature is almost a linear combination of the others.
RUN – Once per task (A, B, C) on the 33 training plots; ReliefF for Tasks A and B (classes), RReliefF for Task C (DI %), k = 10.
WHY PER CAMERA – About 1000 HS candidates would otherwise swamp the few RGB and thermal features, and the value of each camera could not be compared.
OUTPUT – One DSF per camera and task (4 × 3 = 12); cameras are joined only in Objective 2.
""")

SLIDES[31] = dict(steps=["1.7.1", "1.7.2", "1.8.0", "1.8.1", "1.8.3"], cites=[("Mishra 2009", None), ("Calderón 2013", None), ("Stewart-Oaten 1986", "Before–after–control–impact: the latent infected vs healthy difference is measured relative to the baseline date."), ("Vickers 2001", None), ("Benjamini 1995", None), ("Zarco-Tejada 2018", "Features that respond before visible symptoms and from which date.")], text="""
PURPOSE – Why the features respond (physiology) and which features respond before symptoms (description; parameters are not model inputs).
PHYSIOLOGICAL BASIS (left) – 10 plant parameters on 4 dates (7 Jan = 8 DAI, no symptoms; 18 Jan; 8 Feb; 1 Mar), 48 subplots per date.
EFFECT OF INFECTION (Step 1.7.1) – Outliers beyond median ± 3 SD checked and removed only if faulty. Inoculated vs healthy: paired t-test of the R1–R3 mean against the healthy plot of the same treatment, 12 pairs per date (Wilcoxon signed-rank test if not normal). Variety and sowing date: two-way ANOVA on the 36 inoculated plots, LSD at 5%.
LINK WITH DI AND FEATURES (Step 1.7.2) – Pearson r of each parameter with the subplot DI (18 Jan, 8 Feb, 1 Mar; DI = 0 on 7 Jan) and with the DSF features of the same subplot and date, e.g. red edge ↔ chlorophyll, thermal ↔ stomatal conductance.
PRE-SYMPTOMATIC STAGE (right) – 2, 5, 8 DAI (1, 4, 7 Jan); healthy vs latent infected subplots; plot means of all 48 plots.
BALANCE ON DAI −1 (29 Dec) – t-test and 90% confidence interval of healthy vs inoculated plots before inoculation: the groups should not differ before infection.
BACI LOGIC (diagram) – Before (DAI −1) and after (2, 5, 8 DAI) × healthy and latent infected. Healthy plots carry plot + date effects; latent infected plots carry plot + date + infection. Infection effect = change of the latent infected − change of the healthy.
ANCOVA ON PLOT MEANS (Step 1.8.0) – x(date) = β0 + β1·group + β2·x(DAI −1) + variety + sowing date + ε; β1 = infection effect with its 95% CI; Benjamini–Hochberg correction over the features.
THEN – Curves + t-test per date (1.8.1) → selection with the binary label (1.8.2) → earliest date per feature and camera (1.8.3).
OUTPUT – Why the features respond, and which features respond before symptoms and from which date (baseline-adjusted effect).
""")

SLIDES[32] = dict(steps=["2.1", "2.2", "2.4", "2.5", "2.6", "2.5.1", "2.7"], cites=[("Maimaitijiang 2020", None), ("Mustafa 2023", None), ("Tian 2021", "Machine-learning models with SFFS, tuned by cross-validation inside the training data."), ("Ma 2026", "Pseudo-image network DT-EDNet and its comparison networks."), ("Ouhami 2021", None), ("Efron 1993", None)], text="""
PURPOSE – The steps of Objective 2: detect white rust and grade its severity with single and fused cameras.
INPUT – DSF of the 4 cameras (Objective 1), per camera and task; 33 training plots (1320 subplot-dates); the single z-score.
15 SENSOR SETS × 3 TASKS – 4 single cameras, 6 pairs, 4 triplets and all four (S1–S15); Tasks A, B, C.
FEATURE-LEVEL FUSION (Step 2.2) – The DSFs of the cameras of a set are joined; VIF < 10 again on the joined set.
MACHINE LEARNING (feature level) – SVM/SVR, random forest, k-NN, PLS-DA/PLSR; SFFS (≤ 15 features) + grid search with GroupKFold(3) by plot; refit on the 33 plots.
FEATURE-FUSION NETWORKS (feature + intermediate level) – DNN-F1: one joined input (15 sets); DNN-F2: one branch per camera (11 fused sets); fit on 22 plots, early stopping on 11.
PSEUDO-IMAGE NETWORKS (feature level) – The features of a set arranged as a k × k image; DT-EDNet compared with EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto; Tasks A, B.
DECISION-LEVEL FUSION (late fusion, Step 2.5.1) – One model per camera; majority vote, soft vote and stacking of out-of-fold predictions (11 fused sets).
TEST – Once, on the 15 test plots (600 subplot-dates). Metrics: macro-F1, kappa, AUC (A); within-one-class accuracy, weighted kappa (B); R², RMSE, RPD (C); 95% intervals from 2000 bootstrap resamples of whole plots.
COMPARE – Ranking of sets and models; fusion gain = fused set − best single camera; drop-one-camera ablation; SHAP of the best models; results by variety, sowing date, stage and date → severity maps → frozen models tested once in farmers' fields.
OUTPUT – Test-plot accuracy of every camera, fusion level and model with 95% intervals, severity maps and the farmers' field test.
""")

SLIDES[33] = dict(steps=["2.1", "2.2", "2.5", "2.5.1"], cites=[("Mahlein 2019", "Single sensors are the reference for the gain of each combination."), ("Samadzadegan 2025", "Pixel-, feature- and decision-level fusion as defined in a review of more than 950 fusion studies; pixel level is not used here because severity is scored per subplot."), ("Feng 2020", "Fused sources compared with single sources."), ("Maimaitijiang 2020", "One network branch per camera, joined inside the network."), ("Fei 2023", None)], text="""
PURPOSE – The 15 sensor sets and the levels at which cameras can be fused.
SENSOR SETS – Single: S1 HS, S2 MS, S3 RGB, S4 TIR (no fusion; the reference for the fusion gain). Pairs: S5 HS+MS, S6 HS+RGB, S7 HS+TIR, S8 MS+RGB, S9 MS+TIR, S10 RGB+TIR. Triplets: S11 HS+MS+RGB, S12 HS+MS+TIR, S13 HS+RGB+TIR, S14 MS+RGB+TIR. All four: S15 (start of the drop-one-camera ablation). S5–S15 = 11 fused sets.
DATA (PIXEL) LEVEL – Raw images or bands stacked pixel by pixel (early fusion). Not used: severity is scored per subplot, so a label for every pixel cannot be collected.
FEATURE LEVEL – DSF z-scores of the cameras of a set joined in one table, VIF < 10 again. Used by the ML models, DNN-F1 and the pseudo-image networks; all 15 sets.
INTERMEDIATE LEVEL – One network branch per camera; the learned outputs are joined inside the network. Used by DNN-F2; 11 fused sets.
DECISION LEVEL – One model per camera (the best ML model of S1–S4); only the predictions are combined (majority vote, soft vote, stacking of out-of-fold predictions); 11 fused sets.
OUTPUT – 15 sensor sets × 3 tasks at subplot level; the three fusion levels and each fused set vs its best single camera are compared on the same test plots.
""")

SLIDES[34] = dict(steps=["2.3", "2.4"], cites=[("Lv 2023", None), ("Mustafa 2023", None), ("Chen 2023", None), ("Roberts 2017", None), ("Abdulridha 2023", None), ("Yuan 2025", None), ("Mandal 2023", None), ("Tian 2021", None)], text="""
PURPOSE – How the machine-learning models are built for every sensor set and task.
STEPS (top) – Input: joined DSF z-scores of the set after VIF < 10 → SFFS: at most 15 features, criterion macro-F1 (A, B) or −RMSE (C) → grid search on the SFFS subset with the same GroupKFold(3) folds → refit with the best setting on all 33 training plots → test once on the 600 subplot-dates of the 15 test plots.
MODELS AND GRIDS (table) – SVM/SVR with RBF kernel: C ∈ {0.1, 1, 10, 100}, γ ∈ {0.001, 0.01, 0.1, scale}, ε ∈ {0.1, 0.5} for SVR; balanced class weights. Random forest: 500 trees, max_features ∈ {√p, 0.3}, min_samples_leaf ∈ {1, 3, 5}; balanced class weights; scale-free. k-NN: k ∈ {3, 5, 7, 9, 11}, uniform or distance weights. PLS-DA/PLSR: 1–15 components, own scaling off.
WHY SFFS FOR EACH MODEL – Each model learns differently, so each gets its own small subset; a feature that becomes redundant can be dropped again.
WHY GROUPKFOLD(3) BY PLOT – The 4 subplots and 10 dates of a plot are related; splitting whole plots (3 × 22 fit + 11 score) gives an honest inner score.
WHY NO SCALER INSIDE THE FOLDS – Every feature is already a z-score from the training plots (slide 23); PLS scaling is off; random forest is unaffected by scale.
STABILITY – For the best model of each task, SFFS repeated over 100 random GroupKFold(3) divisions; how often each feature is chosen.
OUTPUT – 4 models × 15 sensor sets × 3 tasks = 180 tuned models, each with its own SFFS subset, refitted on 33 plots and tested once.
""")

SLIDES[35] = dict(steps=["2.5", "2.6"], cites=[("Maimaitijiang 2020", "DNN-F1 (one joined input) and DNN-F2 (one branch per camera) as in soybean yield fusion."), ("Deng 2024", None), ("Hu 2018", None), ("Woo 2018", None), ("Loshchilov 2019", None), ("Ma 2026", "DT-EDNet, its comparison networks and its ablation."), ("He 2016", None), ("Tan 2019", None), ("Woo 2023", None)], text="""
PURPOSE – The three kinds of deep networks and their common training.
DNN-F1 (input level; 15 sensor sets; Tasks A, B, C) – Input: joined z-scores of the set (after VIF) → dense 64 → dense 32 (each with batch normalisation, ReLU, dropout 0.3) → output softmax (A, B) or linear (C).
DNN-F2 (intermediate level; 11 fused sets; Tasks A, B, C) – One branch per camera (HS, MS, RGB, TIR; dense 32 each, with BN, ReLU, dropout 0.3; 2–4 branches per set) → concatenation → dense 32 → output.
DT-EDNET (pseudo-image; Tasks A, B) – The p features of a set arranged as a k × k image (k = ⌈√p⌉, at least 3; group order; empty cells 0) → convolutional embedding (3 × 3 convolution, 128 channels) with squeeze-and-excitation → dual transformer: 1 kernel block (with CBAM attention) + 4 token blocks, 4 heads → class token → LayerNorm → softmax head.
TRAINING (same for all networks) – AdamW, learning rate 6 × 10⁻⁴, weight decay 10⁻⁵, cosine schedule to 10⁻⁶; 300 epochs, batch 32, gradient clipping 1.2; class-weighted cross-entropy with label smoothing 0.01 (A, B); fit on 22 plots, stop on 11 plots (patience 60), best epoch kept.
COMPARISONS AND ABLATION – EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto with identical settings; hyperspectral inputs OW, VI, TF, OW + VI, OW + TTFI, OW + VI + TTFI; other inputs the DSFs of the 15 sets; DT-EDNet without SE, without the dual transformer, and without both.
OUTPUT – DNN-F1 (15 sets) and DNN-F2 (11 sets) for Tasks A, B, C; DT-EDNet and three comparison networks for Tasks A, B; same z-scores, plots and training settings.
""")

SLIDES[36] = dict(steps=["2.5.1"], cites=[("Maimaitijiang 2020", None), ("Wolpert 1992", None), ("Feng 2020", None), ("Fei 2023", None), ("Ouhami 2021", None), ("Lu 2025", None)], text="""
PURPOSE – Decision-level (late) fusion: one model per camera, then only their predictions are combined.
CAMERA MODELS (left) – The best ML model of S1 (HS), S2 (MS), S3 (RGB) and S4 (TIR) from Step 2.4; for a set only its own cameras are used: 2 (S5–S10), 3 (S11–S14) or 4 (S15).
ON THE 33 TRAINING PLOTS – Out-of-fold predictions: each camera model, refitted on 2 of the 3 GroupKFold(3) folds, predicts the 3rd. A stacking model (multinomial logistic regression for A, B; ridge regression for C), tuned by GroupKFold(3), is trained on these predictions (class probabilities or DI, not z-scored again).
ON THE 15 TEST PLOTS, ONCE – Camera models refitted on all 33 plots give class probabilities (A, B) or DI (C) for every test subplot; three fused predictions: stacking (A, B, C), soft vote = unweighted mean probability or DI (A, B, C), majority vote with equal votes, ties → highest mean probability (A, B); Step 2.7 metrics for each; fusion gain = fused set − best single camera.
WHY OUT-OF-FOLD – The stacking model must learn from predictions on plots the camera models did not see; voting needs no training.
COMPARED WITH – Feature-level fusion (ML, Step 2.4) and DNN-F2 on the same test plots; a Bayesian decision rule is the alternative.
OUTPUT – Decision-level results of the 11 fused sets (majority vote: A, B; soft vote and stacking: A, B, C), compared with feature-level fusion and DNN-F2.
""")

SLIDES[37] = dict(steps=["2.7"], cites=[("Ma 2026", None), ("Mandal 2023", None), ("Brodersen 2010", None), ("Cohen 1968", None), ("Cross 2024", None), ("Abdulridha 2023", None), ("Efron 1993", "2000 bootstrap resamples of whole test plots; the 40 subplot-dates of a plot stay together."), ("Roberts 2017", "Plots resampled as whole units because their subplots and dates are related.")], text="""
PURPOSE – How every model is evaluated on the test plots (Step 2.7).
TABLE – Task A (healthy vs diseased): confusion matrix, overall accuracy (OA), kappa, balanced accuracy, macro-F1, sensitivity, specificity, AUC; main metric macro-F1. Task B (DI class): confusion matrix, OA, kappa, balanced accuracy, macro-F1, within-one-class accuracy, quadratic weighted kappa; main metric macro-F1. Task C (DI %): R², RMSE, RPD = SD/RMSE; main metric R². Tasks A and B also report precision, recall and F1 of each class.
RULE – Every model is applied once; the test plots are never used for selection, tuning or early stopping.
CONFUSION MATRIX (Task A) – Observed healthy predicted healthy = TN; observed healthy predicted diseased = FP (false alarm); observed diseased predicted healthy = FN (missed); observed diseased predicted diseased = TP. Sensitivity = TP/all diseased; specificity = TN/all healthy; balanced accuracy = their mean.
WHY MACRO-F1 – Every class gets the same weight; overall accuracy rewards a model that predicts the largest class.
ORDERED CLASSES (Task B) – Within-one-class accuracy and weighted kappa: a near miss counts less than a far miss.
LOW-SEVERITY CHECK – Task A recall and Task C RMSE for subplots with 0 < DI ≤ 10: is light, early infection detected?
95% INTERVALS – 2000 bootstrap resamples of whole test plots.
OUTPUT – One metric row per model × sensor set × task with 95% intervals → ranking, fusion gain, results by stratum and maps (Steps 2.8–2.10).
""")

SLIDES[38] = dict(steps=["2.8", "2.10", "2.11"], cites=[("Feng 2022", None), ("Deng 2024", "Fusion gain of three cameras over single cameras and pairs; DI drawn for every unit on the field."), ("Ma 2026", "Network comparison and module ablation."), ("Lundberg 2017", "SHAP of the best ML model of each task."), ("Blasch 2023", None), ("Liu 2024", "Severity maps from UAV images."), ("Yuan 2025", None)], text="""
PURPOSE – How the results are compared, mapped and tested on independent data.
TEST RESULTS (Step 2.7, centre) – Every model × sensor set × task tested once on 600 subplot-dates.
RANKING (Step 2.8) – All model × sensor-set results per task, ranked by macro-F1 (A, B) or R² (C).
FUSION GAIN (Step 2.8) – Fused set − best single camera in it, at feature, intermediate and decision level.
ABLATION AND SHAP (Step 2.8) – Drop each camera from S15 with the best model; network comparison and DT-EDNet ablation; SHAP of the best ML model per task.
RESULTS BY STRATUM (Step 2.10) – Macro-F1 and R² by variety, sowing date, growth stage and date on the test plots.
MAPS (Step 2.10) – DI class and DI per subplot on the field layout for the 10 dates; error maps of the test plots.
FARMERS' FIELDS (Step 2.11) – Frozen models applied once to the GPS-tagged patches; same processing and z-score constants; no refitting or tuning; same metrics.
NOTE – All results come from the 15 test plots, except the farmers' fields, which are an independent test under natural infection (Bharatpur).
OUTPUT – Best camera and fusion for each task, why they work, where they work or fail, maps of white rust, and whether the frozen models transfer to farmers' fields.
""")

SLIDES[41] = dict(steps=["S1", "S2", "S3", "S4", "S5", "S6", "S7"], cites=[("Ram 2018", None), ("Moshou 2005", None), ("Huang 2020", None), ("Chattopadhyay 2011", "Staghead-favourable weather limits (Tmax 20–29 °C, Tmin > 12 °C, morning RH > 97%) used to count favourable days.", "S7")], text="""
PURPOSE – Stagheads (systemic infection of the inflorescence) are assessed separately at plot level.
COUNT – Staghead severity (%) = racemes with stagheads / total racemes × 100 on the 5 tagged plants of a plot.
LABELS – One plot on one date: presence and severity.
FEATURES – Plot-level features: staghead pixel fraction (SAM class), RGB colour and texture, hyperspectral indices.
SELECTION AND MODELS – |r| > 0.9 filter, ReliefF, VIF; random forest, SVM/SVR, k-NN, PLS; training plots only.
EVALUATION – Test plots; checked against leaf severity so that the staghead model is not just a leaf-severity model.
WEATHER AND MAPS – Staghead-favourable days from the station record; staghead severity maps.
OUTPUT – Stagheads are a systemic symptom: plot-level severity is modelled from inflorescence features and checked against leaf severity.
""")

SLIDES[47] = dict(steps=[], cites=[("Ma 2026", "Sensitive ranges, a disease index and feature sets of a hyperspectral disease study."), ("Feng 2022", "Best fusion of camera data for disease severity."), ("Zarco-Tejada 2018", "Detection before visible symptoms and maps of where infection is present.")], text="""
PURPOSE – What the study will deliver.
1 CHARACTERISE – Sensitive spectral ranges, spectral signatures, the White Rust Index and the DSF of each camera across stages and severity, at plant (net house), canopy and leaf level.
2 DETECT AND DISCRIMINATE – The best sensor or sensor fusion and model for detection and severity throughout the crop stages and across varieties.
3 DETECT EARLY – Detection of infected subplots during the latent period (pre-symptomatic), the earliest detection day and detection maps for timely management.
OVERALL – A tested protocol for UAV-based detection, severity assessment and early detection of white rust in Indian mustard.
""")

SLIDES[48] = dict(steps=[], cites=[], text="""
CLOSING – Thank the committee and invite suggestions on the design, the data collection and the analysis.
""")
