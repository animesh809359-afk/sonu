"""Speaker notes of the 53-slide re-analysis deck (Tasks A and B).

Slides 3 and 6-30 keep the notes of the 50-slide deck (slide references renumbered);
slides 1, 2, 4, 5 and 31-53 are rewritten from the re-analysis results (numbers taken from res.py)."""
import re
import numpy as np


def shift_refs(text):
    """Old slide numbers -> new ones: 1-39 stay, 40 -> 42, 41-50 -> 44-53."""
    def new(n):
        n = int(n)
        return n if n <= 39 else (42 if n == 40 else n + 3)
    return re.sub(r'(slides?|Slides?) (\d+)((?:\s*(?:–|-|and|,)\s*\d+)*)',
                  lambda m: m.group(1) + ' ' + str(new(m.group(2))) + re.sub(r'\d+', lambda q: str(new(q.group(0))), m.group(3)), text)


def notes_for(OLD, G):
    res, E = G['res'], G['E']
    TA, TB, ca, cb, ra, rb, bA, bB = (G[k] for k in ('TA', 'TB', 'ca', 'cb', 'ra', 'rb', 'bA', 'bB'))
    tA, tB, nm, models = G['tA'], G['tB'], G['nm'], G['models']
    DSF, VI, JM, JMA, ML, NNR, STAB = G['DSF'], G['VI'], G['JM'], G['JMA'], G['ML'], G['NNR'], G['STAB']
    SEP, SEPD = G['S_'], G['SD']
    nA, wA, nB, wB = G['nA'], G['wA'], G['nB'], G['wB']
    f3 = lambda v: f'{v:.3f}'
    f2 = lambda v: f'{v:.2f}'
    GR = [0, 1, 3, 5, 7, 9]
    shared = G['shared']
    nbr = G['nbr']

    def chart_items(slide, sid):
        ch = G['shp'](G['S'](slide), sid).chart
        cats = list(ch.plots[0].categories)
        vals = list(ch.plots[0].series[0].values)
        return sorted(zip(cats, vals), key=lambda z: -z[1])

    N = {}
    for k in range(1, 40):
        N[k] = shift_refs(OLD[k])
    for k in range(41, 51):
        N[k + 3] = shift_refs(OLD[k])

    # ------------------------------------------------------------------ 1
    N[1] = (
        'PURPOSE – Introduce the leaf-level re-analysis of the 2025-26 ASD spectra of Indian mustard leaves with white rust (Albugo candida).\n\n'
        'WHAT WAS DONE – Every sampled leaf was measured with an ASD FieldSpec spectroradiometer fitted with a leaf clip (a contact probe with its own light source; 350–2500 nm at 1 nm) and graded visually on the 0–9 leaf scale. Steps L1–L7: leaf table and checks (L1), split by plot (L2), pre-processing (L3), published indices and red-edge parameters (L4), continuum removal (L4.1), feature selection and separability (L5.1–L5.7), class-balanced models (L6) and one test (L7). Predictions use the ASD leaf spectra only.\n\n'
        'WHAT CHANGED IN THIS RE-ANALYSIS – (1) The leaf vegetation-index set (VI) is the top 10% of the ReliefF ranking (three features per task) instead of the top five (Lv et al., 2023). '
        '(2) L5.7 now tests spectral separability with PCA, t-SNE, UMAP, cosine similarity and the spectral angle (SAM), as in Selvaprakash et al. (2026). '
        '(3) Class imbalance is handled inside every model, and feature subsets and settings are scored by the macro-F1 of the pooled out-of-fold predictions. '
        '(4) The calendar-and-crop baseline (former L8) is removed. (5) The model of each task is chosen by its inner score before the test. Steps L1–L5.3 are unchanged.\n\n'
        'TASKS – Task A: healthy (grade 0) vs diseased (grade > 0). Task B: the six leaf grades 0, 1, 3, 5, 7, 9 as ordered classes; within-one-grade accuracy and weighted kappa credit near misses. Regression appears only as a ranking tool inside feature selection (R² maps, CARS–PLS, |r|, VIF).\n\n'
        'OUTPUT – Can a single leaf spectrum detect white rust and grade it, and which wavelengths carry the signal?')

    # ------------------------------------------------------------------ 2
    N[2] = (
        'PURPOSE – The analysis in four numbers and the chosen model of each task.\n\n'
        'NUMBERS – 2255 leaves: 2339 spectra were read; 9 spectra of leaf position L4 (not in the protocol) and 75 exact duplicate spectra were removed (all on 13 Mar, plots 13, 34, 38, 41, 42); no spectrum lay outside 0–1 in 400–2400 nm (Step L1). 13 panels: the response and the test results are also examined within 3 leaf positions, 3 growth stages, 3 varieties and 4 dates. 1571 / 684: training and test leaves from 33 and 15 whole plots (L2). 2 tasks: A and B.\n\n'
        f'TABLE – Chosen model of each task (highest inner score, fixed before the test) on the 684 test leaves; in brackets the 95% confidence interval from 2000 resamples of whole test plots.\n'
        f'Task A ({ca}): macro-F1 {f3(ra.macro_F1)} ({f3(ra.CI_low)}–{f3(ra.CI_high)}); balanced accuracy (BA) {f3(ra.BA)}; MCC {f3(ra.MCC)}; sensitivity {f3(ra.sensitivity)}; specificity {f3(ra.specificity)}; AUC {f3(ra.AUC)}; OA {f3(ra.OA)}.\n'
        f'Task B ({cb}): macro-F1 {f3(rb.macro_F1)} ({f3(rb.CI_low)}–{f3(rb.CI_high)}); BA {f3(rb.BA)}; MCC {f3(rb.MCC)}; within one grade {f3(rb.within1)}; QWK {f3(rb.QWK)}; OA {f3(rb.OA)}.\n'
        f'Baselines (always the training majority class): Task A macro-F1 {f3(bA.macro_F1)}, Task B {f3(bB.macro_F1)}.\n\n'
        f'MODEL CHOICE – The model is chosen on the training data only; the model with the highest test macro-F1 ({tA} {f3(TA.loc[tA, "macro_F1"])} in A, {nm(tB)} {f3(TB.loc[tB, "macro_F1"])} in B) is shown for information – choosing it after seeing the test would make the reported score optimistic (Cawley and Talbot, 2010).\n\n'
        'CLASS IMBALANCE AND NORMALISATION – Every model counters the unequal class sizes inside its own training data (slide 43); the z-score is applied only inside scale-sensitive steps and models, with training-leaf constants (slide 5).\n\n'
        f'OUTPUT – Main message: a leaf spectrum detects white rust well; exact grading is limited because neighbouring grades overlap ({rb.OA * 100:.0f}% exact, {rb.within1 * 100:.0f}% within one grade). Metric definitions: slide 47.')

    # ------------------------------------------------------------------ 4
    N[4] = (
        'PURPOSE – The order of the steps.\n\n'
        'FLOW – Blue = data preparation: L1 leaf table (2339 → 2255 leaves), L2 split by plot, L3 pre-processing, L4 indices and red edge, L4.1 continuum removal. Green = feature selection on the 1571 training leaves only: L5.2 optimal bands, L5.3 leaf indices, L5.4 redundancy filter + ReliefF (VI = top 10%, three features per task), L5.5 VIF → disease-specific feature set (DSF); L5.1 response curves describe all leaves. Pink = L5.6 JM separability of the DSF, L5.7 spectral separability of all leaves (PCA, t-SNE, UMAP, cosine, SAM), the class-balanced models (L6) and the single test (L7).\n\n'
        'WHY THIS ORDER – The split by plot comes before any step that uses statistics across leaves, so no test leaf influences the choice of bands, features, settings or scaling constants. Pre-processing, indices and continuum removal treat each leaf on its own and cannot leak information. L5.7 is unsupervised and descriptive: it uses no grade and selects nothing.\n\n'
        'NOT DRAWN – L1.1, the parabolic splice correction of the detector joins at 1000 and 1800 nm (applied to every spectrum before smoothing), is described in the methodology report. The former L8 (calendar-and-crop baseline) is no longer part of the analysis.\n\n'
        'REFERENCE – Roberts et al. (2017): cross-validation for data with group, spatial or temporal structure – whole groups must be held out together, otherwise errors are underestimated.\n\n'
        'OUTPUT – Roadmap of the talk.')

    # ------------------------------------------------------------------ 5
    N[5] = (
        'PURPOSE – Which normalisation is used in which step, why, and how the selected features are fused.\n\n'
        'Z-SCORE – z = (x − mean)/SD per feature; the mean and SD always come from training leaves, except in the descriptive PCA of L5.7.\n\n'
        'NO SCALING – Pre-processing (each leaf alone). Indices, continuum-removal parameters, NDSI, RSI and WRI: ratios or normalised differences of reflectance – an index made of z-scores would have no physical meaning. R² maps, Pearson/Spearman redundancy filter and JM relevance: R², correlations and JM do not change when a variable is rescaled. SHAP\'s random forest and the random-forest models: tree splits depend only on the order of the values. Cosine similarity and SAM (L5.7): both measure the angle between two spectra, i.e. their shape; a z-score per band would change that angle, so they use the unscaled reflectance.\n\n'
        'INTERNAL SCALING – ReliefF divides every feature difference by the feature range (min–max, 0–1).\n\n'
        'Z-SCORE INSIDE THE STEP – CARS–PLS (PLS weights follow variance; 1571 training leaves). VIF (computed on z-scores – no effect on the value). JM on the DSF (numerical stability only). PCA (correlation-matrix PCA on all 2255 leaves; descriptive); t-SNE and UMAP take the first 30 PC scores. SVM, k-NN and PLS-DA: StandardScaler inside the model, fitted on the training part of every inner fold during SFFS and the grid search and on all 1571 training leaves for the final model; for k-NN and PLS-DA the scaler is fitted on the real leaves before the oversampled copies are drawn, and the PLS internal scaling is switched off so the data are scaled once. Networks: mean and SD of the 1045 network-fitting leaves.\n\n'
        'FUSION – The DSF (L5.5) joins side by side the raw values of first-derivative bands (about 10⁻⁴ nm⁻¹), continuum-removal parameters (wavelengths about 2000 nm) and, in Task B, RSI_best: feature-level fusion by concatenation. Because the z-score works column by column, z-scoring the joined table inside a model is the same as joining z-scores.\n\n'
        'TEST LEAVES – Always transformed with the training constants of each fitted model; they never enter a mean or SD.\n\n'
        'REFERENCES – Bijlwan et al. (2025): crop-disease severity models with inputs centred and scaled by training constants, variables z-scored before PCA. Shafiee et al. (2021); Hastie et al. (2009): scale-sensitive models (PLS, SVM, k-NN) need standardised inputs. Jolliffe and Cadima (2016): PCA on the correlation matrix when variables differ in scale. Robnik-Šikonja and Kononenko (2003): ReliefF normalises differences by the feature range. Kruse et al. (1993): SAM compares spectral shape and is insensitive to brightness. Roberts et al. (2017): test data must not enter any pre-processing constant.\n\n'
        'OUTPUT – A scaling rule that keeps every index physically meaningful and every test honest.')

    # ------------------------------------------------------------------ 31
    o31 = OLD[31]
    o31 = o31.replace('From 75 features to the five-feature leaf vegetation-index set (VI)', 'From 75 features to the three-feature leaf vegetation-index set (VI)')
    o31 = re.sub(r'The top five per task = VI\.', 'VI = top 10% of each ranking: 0.1 × 29 = 2.9 (A) and 0.1 × 31 = 3.1 (B), rounded to the nearest whole number = 3 features per task (Lv et al., 2023, give no rounding rule).', o31)
    o31 = o31.replace('orange = the five VI features.', f'orange = the three VI features of Task A ({", ".join(VI["A"])}).')
    o31 = re.sub(r'the 17-feature Task A set reaches JM 1\.71 \(slide 38\)', f'the {len(DSF["A"])}-feature DSF-A reaches JM {JMA["healthy vs diseased"]:.2f} (slide 38)', o31)
    o31 = o31.replace('Ma et al. (2026): Relief top five; Lv et al. (2023): ReliefF ranking.', 'Lv et al. (2023): southern corn leaf blight – features ranked by ReliefF and the top 10% kept as the vegetation-index set.')
    o31 = o31.replace('VI of five features per task → L5.5.', 'VI of three features per task → L5.5.')
    assert 'five' not in o31.replace('5-nm', ''), o31
    N[31] = o31

    # ------------------------------------------------------------------ 32
    ia, ib = chart_items(32, 3), chart_items(32, 4)
    N[32] = (
        'PURPOSE – ReliefF weights of every feature kept by the filter and the resulting VI.\n\n'
        f'CHARTS – All {len(ia)} features of Task A and all {len(ib)} of Task B, sorted by weight; orange = top 10% (three features, the VI).\n'
        f'Task A: {", ".join(f"{a} {b:.3f}" for a, b in ia[:3])} (VI); next {ia[3][0]} {ia[3][1]:.3f} … lowest {ia[-1][0]} {ia[-1][1]:.3f}.\n'
        f'Task B: {", ".join(f"{a} {b:.3f}" for a, b in ib[:3])} (VI); next {ib[3][0]} {ib[3][1]:.3f} … lowest {ib[-1][0]} {ib[-1][1]:.3f}.\n'
        'TABLE – VI of each task with the relevance used by the filter: JM healthy vs diseased for Task A (CR_lam_2100_2400 0.256, CR_lam_1800_2100 0.163, WRI 0.455) and |r| with the grade for Task B (REP 0.491, RSI_best 0.596, CR_lam_1800_2100 0.442).\n\n'
        f'TOP 10% – 10% of 29 and 31 kept features = 2.9 and 3.1 → 3 per task (rule of Lv et al., 2023). The fourth-ranked features lie just below the cut ({ia[3][0]} {ia[3][1]:.3f} vs {ia[2][1]:.3f} in A; {ib[3][0]} {ib[3][1]:.3f} vs {ib[2][1]:.3f} in B) and no longer enter the VI.\n\n'
        'INTERPRETATION – ReliefF rewards features that separate neighbouring leaves of different classes, not only straight-line correlation: CR_lam_2100_2400 has the top Task A weight although it is only 6th by JM (0.256) and its r with the grade is −0.10 (the deepest point can switch between the 2100- and 2300-nm dry-matter features). CR parameters fill 2 (A) and 1 (B) of the three places; CR_lam_1800_2100 (deepest point of the 1940-nm water band) is in both VIs.\n\n'
        'OUTPUT – VI-A and VI-B → L5.5.')

    # ------------------------------------------------------------------ 33
    nfd = {k: sum(f.startswith('FD') for f in DSF[k]) for k in 'AB'}
    N[33] = (
        'PURPOSE – Summary of the index selection chain.\n\n'
        f'BOXES – 75 features → 29 / 31 kept by the filter → 3 / 3 in the VI (ReliefF top 10%) → {len(DSF["A"])} / {len(DSF["B"])} in the DSF (Task A / Task B).\n'
        'TABLE – Counts by feature family. Published indices: 13 (A) and 16 (B) pass the filter, none reaches the VI. Red-edge parameters: 3 / 1 kept; REP in VI-B, removed again by VIF. Continuum-removal parameters: 12 / 13 kept; 2 / 1 in the VI and in the DSF (CR_lam_2100_2400 and CR_lam_1800_2100 in A, CR_lam_1800_2100 in B). Band-search indices: 1 each (WRI in A, RSI_best in B); both in the VI, only RSI_best survives VIF.\n\n'
        f'INTERPRETATION – The indices are combinations of reflectance at red-edge, NIR and SWIR bands, so they are strongly collinear with the first-derivative optimal wavelengths and VIF removes most of them; the final DSF = {nfd["A"]} first-derivative bands + 2 CR wavelengths (A) and {nfd["B"]} first-derivative bands + RSI_best + 1 CR wavelength (B).\n\n'
        'OUTPUT – Overview of the selection.')

    # ------------------------------------------------------------------ 34
    N[34] = OLD[34].replace('Bold = kept feature that entered the VI.', 'Bold = kept feature that entered the VI (top 10%): WRI, CR_lam_2100_2400 and CR_lam_1800_2100 in A; RSI_best, REP and CR_lam_1800_2100 in B.')

    # ------------------------------------------------------------------ 35
    rA, rB = res.V['A']['rounds'], res.V['B']['rounds']
    N[35] = (
        'PURPOSE – Disease-specific feature set (DSF) by variance inflation factor (Step L5.5; 1571 training leaves).\n\n'
        f'METHOD – Pool = 38 optimal wavelengths + 3 VI features of the task = 41 features. VIF_j = 1/(1 − R_j²), where R_j² is the R² of feature j regressed on all other features of the pool (VIF 10 ↔ 90% of the feature explained by the others). The feature with the largest VIF is removed, all VIFs are recomputed, and so on until every VIF < 10. Task A: {len(rA) - 1} features removed (first {rA[0][0]} with VIF {rA[0][1]:.0f}, then {rA[1][0]} {rA[1][1]:.0f}, {rA[2][0]} {rA[2][1]:.0f}); Task B: {len(rB) - 1} removed (first {rB[0][0]} {rB[0][1]:.0f}). VIF is computed on z-scored features (it does not change the value).\n\n'
        'FUSION – The DSF joins side by side (feature-level fusion) the raw values of the kept first-derivative bands, continuum-removal parameters and RSI_best; no scaling is stored with it; every scale-sensitive model z-scores each column with training constants (slide 5).\n\n'
        f'RESULT – 41 → {len(DSF["A"])} (A) and 41 → {len(DSF["B"])} (B); {len(shared)} first-derivative bands are shared by both sets.\n\n'
        'REFERENCES – Lv et al. (2023): southern corn leaf blight; features with VIF above 10 not used for modelling. Shafiee et al. (2021); Bijlwan et al. (2025): joined features scaled inside the model with training constants.\n\n'
        'OUTPUT – DSF-A and DSF-B → L5.6, L6.')

    # ------------------------------------------------------------------ 36
    vA, vB = res.V['A']['vif'], res.V['B']['vif']
    lo = lambda v: min(v, key=v.get)
    hi = lambda v: max(v, key=v.get)
    N[36] = (
        'PURPOSE – The final leaf feature sets.\n\n'
        f'TABLE – DSF-A ({len(DSF["A"])}): {", ".join(DSF["A"])}. DSF-B ({len(DSF["B"])}): {", ".join(DSF["B"])}.\n'
        f'CHARTS – VIF of every feature of DSF-A ({vA[lo(vA)]:.2f} for {lo(vA)} to {vA[hi(vA)]:.2f} for {hi(vA)}) and DSF-B ({vB[lo(vB)]:.2f} for {lo(vB)} to {vB[hi(vB)]:.2f} for {hi(vB)}); all below 10.\n\n'
        'MEANING OF THE BANDS – FD535, FD595 green to yellow; FD665 red (chlorophyll absorption); FD755 the upper red edge; FD830 the NIR shoulder; FD1055, FD1075 the NIR plateau before the 1200-nm water feature; FD1190, FD1250 the 1200-nm water feature; FD1455 the 1450-nm water band; FD1755 the 1730-nm feature; FD1795–FD1820 the rising flank of the 1940-nm water band; CR_lam = position of the deepest absorption in a region (1800–2100 nm: the 1940-nm water band; 2100–2400 nm: dry-matter features); RSI_best = the best simple ratio of two bands from the R² map (slide 26).\n\n'
        'OUTPUT – DSF → JM (L5.6) and models (L6).')

    # ------------------------------------------------------------------ 37
    N[37] = (
        'PURPOSE – Two checks before modelling: separability of the classes on the selected features (L5.6) and the structure of the full spectra (L5.7).\n\n'
        f'L5.6 JM – Task A: on the {len(DSF["A"])} DSF-A features, healthy vs diseased and grade 0 vs each diseased grade (6 pairs). Task B: on the {len(DSF["B"])} DSF-B features, every pair of grades (15 pairs). 1571 training leaves, z-scored. For two classes with mean vectors μ1, μ2 and covariance matrices Σ1, Σ2: Bhattacharyya distance B = ⅛(μ1 − μ2)ᵀΣ⁻¹(μ1 − μ2) + ½ ln(|Σ|/√(|Σ1||Σ2|)), Σ = (Σ1 + Σ2)/2, and JM = 2(1 − e^−B), from 0 (identical) to 2 (fully separable).\n\n'
        'L5.7 SEPARABILITY – All 2255 leaves, 401 five-nm reflectance bands (400–2400 nm), no grade used. (1) PCA of the z-scored bands (correlation matrix): variance per component, loadings, scores. (2) t-SNE (perplexity 30) and UMAP (15 neighbours, minimum distance 0.1) on the first 30 PC scores: two-dimensional maps that keep near neighbours together; distances between far-apart clusters are not meaningful. (3) Cosine similarity cos θ = (x·y)/(‖x‖‖y‖) and spectral angle SAM = arccos(cos θ) in radians for every pair of leaves (2255 × 2255) on the unscaled reflectance; mean SAM within and between grades and dates. SAM = 0 means identical shape; it ignores overall brightness.\n\n'
        'WHAT IT SHOWS – Whether the grades form separate groups in the full spectra, or whether another factor (here the sampling date) dominates. Descriptive only: nothing is selected from it.\n\n'
        'REFERENCES – Mandal et al. (2023): rice blast canopy spectra; JM between ten severity levels on GA-PLS bands. Selvaprakash et al. (2026): rice blast leaf spectra – PCA, t-SNE, UMAP, cosine-similarity and SAM matrices to show healthy–diseased separability. Jolliffe and Cadima (2016): PCA. van der Maaten and Hinton (2008): t-SNE. McInnes et al. (2018): UMAP. Kruse et al. (1993): the spectral angle mapper.\n\n'
        'OUTPUT – JM matrix and the PCA, t-SNE, UMAP, cosine and SAM results → interpretation of L6–L7.')

    # ------------------------------------------------------------------ 38
    N[38] = (
        'PURPOSE – How well the selected features separate healthy from diseased leaves (Task A) and the grades (Task B).\n\n'
        f'TASK A (table, {len(DSF["A"])} DSF-A features) – healthy vs diseased JM {JMA["healthy vs diseased"]:.3f} ({nA[0]} healthy, {nA[1]} diseased training leaves); grade 0 vs 1, 3, 5, 7, 9 = {", ".join(f"{JMA[f"0 vs {g}"]:.3f}" for g in GR[1:])}.\n\n'
        f'TASK B (matrix, darker red = larger distance, and bar chart of the 15 pairs, {len(DSF["B"])} DSF-B features) – Grade 0 vs 1, 3, 5, 7, 9 = {", ".join(f"{JM[0, j]:.3f}" for j in range(1, 6))}. Neighbouring diseased grades: 1–3 {JM[1, 2]:.3f}, 3–5 {JM[2, 3]:.3f}, 5–7 {JM[3, 4]:.3f}, 7–9 {JM[4, 5]:.3f}. Distant pairs: 1–9 {JM[1, 5]:.3f}, 3–9 {JM[2, 5]:.3f}, 5–9 {JM[3, 5]:.3f}.\n\n'
        f'INTERPRETATION – The DSF-A features separate healthy from diseased leaves well ({JMA["healthy vs diseased"]:.2f}; single features reached at most 0.455), and grade 1 is the hardest diseased grade ({JMA["0 vs 1"]:.2f}). On the DSF-B features healthy leaves are well separated from grade 9 ({JM[0, 5]:.2f}, about the 1.9 usually taken as separable) and moderately from grade 1 ({JM[0, 1]:.2f}); the middle grades 3–5–7 overlap strongly ({JM[2, 3]:.2f}, {JM[3, 4]:.2f}). Expectation: Task A works; in Task B most errors fall between neighbouring grades – confirmed on slide 50.\n\n'
        'OUTPUT – Expectations for Tasks A and B.')

    # ------------------------------------------------------------------ 39
    ev = np.asarray(SEP['ev'])
    N[39] = shift_refs(OLD[39]).replace(
        'INTERPRETATION – ',
        f'COMPARISON – Five components explain {ev[:5].sum():.1f}% of the variance here; Selvaprakash et al. (2026) reported 98% in five components for rice-blast leaf spectra.\n\nINTERPRETATION – ')

    # ------------------------------------------------------------------ 40 (new)
    L = res.LEAF
    N[40] = (
        'PURPOSE – Do the grades form separate groups when all 401 bands are used, without any selection?\n\n'
        'CHARTS – t-SNE (left) and UMAP (right) maps of all 2255 leaves, computed from the first 30 PC scores of the z-scored 5-nm reflectance; top row coloured by grade, bottom row by sampling date. Each point is one leaf. The maps use no grade or date: the colours are added afterwards.\n\n'
        f'READING – Both methods split the leaves first by date: the 13 Mar leaves ({int((L.date == "2026-03-13").sum())}) form their own cluster, while 11 Feb, 24 Feb and 3 Mar overlap in a second large group. Inside each cluster the grades are mixed, like the overlapping grade ellipses of the PCA (slide 39).\n\n'
        'HOW TO READ t-SNE AND UMAP – Both keep near neighbours together; the size of a cluster and the gaps between clusters are not distances in the spectra. t-SNE: perplexity 30 (about 30 effective neighbours); UMAP: 15 neighbours, minimum distance 0.1. Random seed fixed.\n\n'
        'COMPARISON – Selvaprakash et al. (2026) saw a clear healthy vs diseased separation in rice-blast leaf spectra. Here the date effect (leaf age, weather and the 13 Mar measurement session) is larger than the white-rust effect in the full spectra – which is why the supervised steps (L5.2–L5.5) select the bands that carry the disease signal, and why the test results are also reported by date (slide 51).\n\n'
        'REFERENCES – van der Maaten and Hinton (2008): t-SNE. McInnes et al. (2018): UMAP. Selvaprakash et al. (2026).\n\n'
        'OUTPUT – Grades overlap in the full spectra; date is the main unsupervised structure.')

    # ------------------------------------------------------------------ 41 (new)
    ms, mc = SEP['ms'], SEP['mc']
    sd = SEPD['sam']
    DL = {'2026-02-11': '11 Feb', '2026-02-24': '24 Feb', '2026-03-03': '3 Mar', '2026-03-13': '13 Mar'}
    dd = list(SEPD['dates'])
    N[41] = (
        'PURPOSE – How similar are the shapes of the leaf spectra, within and between grades and dates?\n\n'
        'IMAGES – Cosine similarity (left) and spectral angle SAM (right, radians) of every pair of the 2255 leaves, on the unscaled reflectance (401 bands); leaves sorted by grade and, within a grade, by date. Colour scales cover the 2nd–98th percentile.\n'
        f'TABLES – Mean SAM between the leaves of two grades (6 × 6) and of two dates (4 × 4); the diagonal is the mean within a group. Grade 0 vs 9 {ms[0, 5]:.3f} rad; within grade 0 {ms[0, 0]:.3f}, within grade 9 {ms[5, 5]:.3f}. Dates: within {", ".join(f"{DL[d]} {sd[i, i]:.3f}" for i, d in enumerate(dd))}; 13 Mar vs the other dates {min(sd[3, :3]):.3f}–{max(sd[3, :3]):.3f}.\n\n'
        f'READING – Mean SAM within a date {G["wd"]:.3f} rad vs between dates {G["bd"]:.3f}; within a grade {G["wg"]:.3f} vs between grades {G["bg"]:.3f}. All leaves are very alike in shape (mean cosine similarity ≥ {mc.min():.3f} for every grade pair). The mean SAM to grade-0 leaves grows steadily with the grade ({", ".join(f"{ms[0, j]:.3f}" for j in range(6))} for grades 0–9), but the angles between dates are larger than those between grades.\n\n'
        'FORMULAS – cos θ = Σ x_i y_i / (√Σ x_i² · √Σ y_i²); SAM = arccos(cos θ). Both depend only on the shape of the spectra, not on their brightness, so no scaling is applied (slide 5).\n\n'
        f'COMPARISON – Selvaprakash et al. (2026), rice blast: two tight clusters with cosine > 0.95 and SAM < 0.06 rad within clusters, and three samples above 0.15 rad flagged as outliers. Here the within-grade angles are larger ({np.diag(ms).min():.3f}–{np.diag(ms).max():.3f} rad) and the groups follow the date, not the grade.\n\n'
        'REFERENCES – Kruse et al. (1993): spectral angle mapper. Selvaprakash et al. (2026).\n\n'
        'OUTPUT – The disease changes the spectral shape only slightly; this supports band selection and explains the limits of grading.')

    # ------------------------------------------------------------------ 42 (L6 method)
    N[42] = (
        'PURPOSE – The leaf models (Step L6).\n\n'
        f'INPUT – The DSF of each task ({len(DSF["A"])} features A, {len(DSF["B"])} B): raw values joined side by side (fusion), z-scored column by column inside each scale-sensitive model.\n\n'
        'MACHINE LEARNING (1571 training leaves) – SVM (RBF kernel, balanced class weights), random forest (500 trees, balanced class weights), k-NN and PLS-DA (both with random oversampling of the training part, slide 43).\n'
        '(1) SFFS (sequential floating forward selection): start empty, add the feature that raises the score most, then drop any selected feature whose removal raises it (floating step); subsets of 1–15 features with default settings (SVM C = 1, γ = scale; RF 500 trees; k-NN k = 5; PLS-DA 2 components); the best subset is kept (the smaller one on a tie).\n'
        '(2) Grid search on that subset: SVM C {0.1, 1, 10, 100} × γ {0.001, 0.01, 0.1, scale}; RF max_features {sqrt, 0.3} × min_samples_leaf {1, 3, 5}; k-NN k {3, 5, 7, 9, 11} × uniform/distance weights; PLS-DA 1 to 15 components (at most the subset size).\n'
        'SCORE – Both steps use the macro-F1 of the pooled out-of-fold predictions of GroupKFold(3) by plot: every training leaf is predicted once by a model that did not see its plot, and the macro-F1 is computed on all 1571 predictions together (not the mean of three fold scores).\n'
        '(3) Refit on all training leaves.\n\n'
        'NETWORKS – DNN-F1: fully connected network on the feature vector. DT-EDNet (dual-transformer network of Ma et al., 2026), EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto on pseudo-images: the p features in a k × k grid (k = smallest whole number ≥ √p: 4 × 4 for 15–16 features, empty cells 0). For the three image networks the 4 × 4 grid is enlarged to 32 × 32 by repeating each cell (nearest neighbour) – the smallest input ConvNeXt V2-Atto accepts; this enlargement is our own step (deviation DEV-6 in the report). AdamW (learning rate 6 × 10⁻⁴, weight decay 10⁻⁵, cosine decay to 10⁻⁶ over 300 epochs), batch 32, class-weighted cross-entropy with label smoothing 0.01, gradient clipping 1.2, up to 300 epochs; the weights of the epoch with the highest validation macro-F1 (526 validation leaves) are kept; training stops 60 epochs after it. Inputs z-scored with the 1045 fitting leaves.\n\n'
        'STABILITY – SFFS of the best machine-learning model of each task repeated over random GroupKFold(3) divisions (50 for SVM, 20 with 100 trees for RF) → selection frequency.\n\n'
        'MODEL CHOICE – The model with the highest inner score is fixed before the test: pooled out-of-fold macro-F1 for the machine-learning models, best validation macro-F1 for the networks. The two inner scores come from different leaves (all 1571 out-of-fold vs 526 validation leaves) – a limitation to keep in mind.\n\n'
        'REFERENCES – Pudil et al. (1994): SFFS. Tian et al. (2021); Lv et al. (2023): SFFS-wrapped SVM and k-NN on leaf spectra. Forman and Scholz (2010): pool the fold predictions before computing F1. Cawley and Talbot (2010): choosing a model on the reporting data is optimistic. Chen et al. (2023): SVM and RF on ASD leaf spectra. Mandal et al. (2023): SVM, RF and PLS on ASD rice-blast spectra. Cortes and Vapnik (1995) SVM; Breiman (2001) RF; Barker and Rayens (2003) PLS-DA. Ma et al. (2026): DT-EDNet and comparison networks with identical settings; best validation model tested once. He et al. (2016) ResNet; Tan and Le (2019) EfficientNet; Woo et al. (2023) ConvNeXt V2; Loshchilov and Hutter (2019) AdamW.\n\n'
        'OUTPUT – Fitted models and the chosen model of each task → L7.')

    # ------------------------------------------------------------------ 43 (new)
    nAf, wAf = res.class_w('A', 'fit')
    nBf, wBf = res.class_w('B', 'fit')
    N[43] = (
        'PURPOSE – The classes are unequal in size; how every model is kept from simply favouring the large classes.\n\n'
        f'CHART AND TABLE – Training leaves per grade: {", ".join(f"grade {g} {int(n)}" for g, n in zip(GR, nB))} (1571). Task A: {nA[0]} healthy vs {nA[1]} diseased. Weight of a class w = N/(K·n) (N leaves, K classes, n leaves of the class): Task A {wA[0]:.3f} healthy, {wA[1]:.3f} diseased; Task B {", ".join(f"{w:.3f}" for w in wB)} for grades 0–9. A rare class gets a large weight, so every class adds the same total weight (Σ n·w = N).\n'
        f'Networks use the weights of their 1045 fitting leaves: Task A {wAf[0]:.3f} / {wAf[1]:.3f}; Task B {", ".join(f"{w:.3f}" for w in wBf)}.\n\n'
        'HANDLING – SVM and random forest: balanced class weights (the penalty of a misclassified leaf, or its weight in the tree splits, is multiplied by w). k-NN and PLS-DA have no class weights: the training part of each fold is randomly oversampled (leaves of the smaller classes copied at random until all classes are as large as the largest); the scaler is fitted on the real leaves first, and the left-out fold and the test leaves are never oversampled. Networks: cross-entropy loss with the class weights.\n\n'
        'SCORING – SFFS and the grid search use the macro-F1 of the pooled out-of-fold predictions; the test reports class-balanced metrics (macro-F1, balanced accuracy, MCC, AMAE) next to a majority-class baseline.\n\n'
        'NOT USED – SMOTE (synthetic leaves between neighbours) was not used: random oversampling performed as well as more complex methods in Batista et al. (2004), and copies of real leaves keep every spectrum physically real.\n\n'
        'REFERENCES – Nguyen et al. (2023): class weights against class imbalance. Batista et al. (2004): random oversampling as good as complex methods. Cuenca-Romero et al. (2024): synthetic oversampling applied to the training set only. Ojo and Zahid (2023): class-weighted deep classifiers. Menon et al. (2013): inverse-frequency weighting is consistent for balanced accuracy. Forman and Scholz (2010): pooled fold predictions for F1. Cawley and Talbot (2010): model choice on the training data. Brodersen et al. (2010): balanced accuracy. Chicco and Jurman (2020): MCC. Baccianella et al. (2009): AMAE for ordinal classes.\n\n'
        'OUTPUT – Class-balanced models and scores.')

    # ------------------------------------------------------------------ 44 (SFFS table)
    rows = []
    for tk in 'AB':
        for m in sorted(res.ML, key=lambda m: -ML[(tk, m)]['grid_cv']):
            o = ML[(tk, m)]
            rows.append(f'{tk} {nm(m)}: {len(o["sub"])} features, SFFS {o["sffs_cv"]:.3f} → grid {o["grid_cv"]:.3f} ({G["gset"](m, o["grid_best"])})')
    gain = max(ML[k]['grid_cv'] - ML[k]['sffs_cv'] for k in ML)
    gk = max(ML, key=lambda k: ML[k]['grid_cv'] - ML[k]['sffs_cv'])
    N[44] = (
        'PURPOSE – SFFS features, inner scores and best grid settings of the machine-learning models.\n\n'
        'TABLE – For each task and model: number of SFFS features (of the DSF), the selected features, the pooled out-of-fold (OOF) macro-F1 of the SFFS subset with default settings, the best grid setting and the OOF macro-F1 after the grid.\n'
        + '\n'.join(rows) + '\n'
        f'The grid changed the score only for {gk[0]} {nm(gk[1])} (+{gain:.3f}); elsewhere the default setting was already the best.\n\n'
        f'INTERPRETATION – {nm(G["bA_ml"])} has the best inner score for Task A and {nm(G["bB_ml"])} for Task B among the machine-learning models; the differences between SVM and RF are within {max(abs(ML[(t, 'SVM')]['grid_cv'] - ML[(t, 'RF')]['grid_cv']) for t in 'AB'):.3f}. {", ".join(G["in7"]) if G["in7"] else "No feature"} {"are" if len(G["in7"]) > 1 else "is"} in seven of the eight subsets – the SWIR water-band features. The linear PLS-DA lagged in both tasks: the class boundaries are non-linear.\n\n'
        'SETTINGS EXPLAINED – C = penalty for misclassified training leaves (larger = more flexible boundary); γ = reach of the RBF kernel (larger = more local boundary); max_features = number of features tried at each tree split; min_samples_leaf = smallest number of leaves in a tree\'s end node; k = number of neighbours that vote; weights = equal votes or votes weighted by distance.\n\n'
        'OUTPUT – Tuned models → test (L7).')

    # ------------------------------------------------------------------ 45 (networks)
    lines = []
    for tk in 'AB':
        parts = []
        for m in res.NN:
            o = NNR[(tk, m)]
            parts.append(f'{m} {o["best_val"]:.3f} (epoch {o["best_epoch"]} of {o["epochs_run"]})' if o else f'{m} not run')
        lines.append(f'Task {tk}: ' + '; '.join(parts) + '.')
    N[45] = (
        'PURPOSE – Training of the networks.\n\n'
        'CHARTS – Validation macro-F1 (526 validation leaves) by epoch of the five networks for Task A and Task B.\n'
        'TABLES – Epochs run, best epoch and best validation macro-F1.\n' + '\n'.join(lines) + '\n\n'
        f'READING – Training stops 60 epochs after the best epoch (patience), so epochs run = best epoch + 60; the weights of the best epoch are kept. DNN-F1 needed the most epochs (best at {NNR[("A", "DNN-F1")]["best_epoch"]} in A and {NNR[("B", "DNN-F1")]["best_epoch"]} in B); DT-EDNet and ResNet18 peaked within {max(NNR[(t, m)]["best_epoch"] for t in "AB" for m in ("DT-EDNet", "ResNet18") if NNR[(t, m)])} epochs.\n\n'
        'NOTE – The best validation macro-F1 is optimistic because the best epoch was chosen on it; it is used only to choose between models, and the test (slides 48–50) gives the honest figure.\n\n'
        'OUTPUT – One fitted network per task and architecture → L7.')

    # ------------------------------------------------------------------ 46 (stability)
    sl = []
    for tk in 'AB':
        st = STAB[tk]
        if st is None:
            sl.append(f'Task {tk}: run not finished.')
            continue
        fr = sorted(st['freq'].items(), key=lambda z: -z[1])
        sl.append(f'Task {tk} ({nm(st["model"])}, {st["N"]} divisions{", 100 trees" if st["model"] == "RF" else ""}): ' + ', '.join(f'{a} {b:.2f}' for a, b in fr[:7]) + f' … lowest {fr[-1][0]} {fr[-1][1]:.2f}.')
    both = sorted(set.intersection(*[{k for k, v in STAB[t]['freq'].items() if v >= 0.9} for t in 'AB'])) if all(STAB[t] for t in 'AB') else []
    N[46] = (
        'PURPOSE – How stable the SFFS feature choice is.\n\n'
        'CHARTS – Share of repeated random GroupKFold(3) divisions of the 33 training plots in which SFFS selected each DSF feature, for the machine-learning model with the best inner score of each task.\n' + '\n'.join(sl) + '\n\n'
        'INTERPRETATION – Features chosen in at least 90% of divisions do not depend on which plots happen to fall in a fold' + (f'; {", ".join(both)} reach this in both tasks.' if both else '.') + ' Features with low frequency can be swapped for correlated neighbours without loss.\n\n'
        'REFERENCE – Tian et al. (2021): SFFS repeated over divisions to check stability.\n\n'
        'OUTPUT – Robust feature list.')

    # ------------------------------------------------------------------ 47 (L7 method)
    N[47] = (
        'PURPOSE – How the models were tested (Step L7).\n\n'
        'METHOD – Every fitted model predicts the 684 test leaves (15 plots) once; scaling uses the training constants of each model. The chosen model of each task (highest inner score) is reported first; all others are shown for comparison.\n'
        'Task A: macro-F1 (main), balanced accuracy (BA), Matthews correlation coefficient (MCC), overall accuracy (OA), Cohen\'s kappa, sensitivity, specificity, AUC. Baseline: every leaf called "diseased" (the training majority).\n'
        'Task B: macro-F1 (main), BA, multi-class MCC, OA, kappa, per-grade precision, recall and F1, within-one-grade accuracy, quadratic weighted kappa (QWK), MAE and AMAE in grade steps. Baseline: every leaf called grade 0.\n'
        '95% confidence interval of the main metric: the 15 test plots are resampled with replacement 2000 times and the metric recomputed; the 2.5th–97.5th percentiles form the interval. Results are also given by stratum and for grade-1 leaves.\n\n'
        'FORMULAS – OA = Σ n_ii/N; BA = mean recall over classes; κ = (p_o − p_e)/(1 − p_e); precision = TP/(TP + FP); recall = TP/(TP + FN); F1 = 2PR/(P + R); macro-F1 = mean F1 over classes; MCC = (TP·TN − FP·FN)/√((TP+FP)(TP+FN)(TN+FP)(TN+FN)) for two classes, Gorodkin\'s R_K for six; within-one = share of leaves with |predicted − observed class| ≤ 1; QWK = 1 − Σw_ij O_ij/Σw_ij E_ij with w_ij = (i − j)²/(K − 1)²; MAE = mean |predicted − observed class|; AMAE = mean over grades of the MAE within each grade.\n\n'
        f'WHY CLASS-BALANCED METRICS – Calling every leaf diseased gives OA {bA.OA:.2f} but macro-F1 {bA.macro_F1:.2f}, BA 0.50 and MCC 0; calling every leaf grade 0 gives within-one {bB.within1:.2f} but macro-F1 {bB.macro_F1:.2f}. The class-balanced metrics expose such models.\n\n'
        'REFERENCES – Sokolova and Lapalme (2009): performance measures. Brodersen et al. (2010): balanced accuracy. Chicco and Jurman (2020): MCC. Gorodkin (2004): multi-class MCC. Cohen (1960, 1968): kappa and weighted kappa. Baccianella et al. (2009): AMAE for ordinal classes. Cross et al. (2024): wheat stripe rust leaf spectra in 10 classes – exact accuracy 45–52%, within one class 79–96%. Efron and Tibshirani (1993): the bootstrap. Cawley and Talbot (2010): choice before the test.\n\n'
        'OUTPUT – Test metrics of every model, by task and by stratum.')

    # ------------------------------------------------------------------ 48 (main metric)
    def order(T):
        ms_ = models(T)
        return '; '.join(f'{nm(m)} {T.loc[m, "macro_F1"]:.3f} (inner {T.loc[m, "inner"]:.3f})' for m in sorted(ms_, key=lambda m: -T.loc[m, 'macro_F1']))
    N[48] = (
        'PURPOSE – Inner score and test macro-F1 of every model.\n\n'
        'CHARTS – Grey = inner score (pooled out-of-fold macro-F1 for machine learning, best validation macro-F1 for networks); coloured = test macro-F1 with its 95% confidence interval (whiskers); ★ = chosen model.\n'
        f'Task A (test, inner): {order(TA)}. Baseline {bA.macro_F1:.3f}.\n'
        f'Task B (test, inner): {order(TB)}. Baseline {bB.macro_F1:.3f}.\n\n'
        f'INTERPRETATION – The chosen models are {ca} (A) and {cb} (B). The highest test scores ({tA} in A, {nm(tB)} in B) lie inside the confidence intervals of the chosen models, so the test cannot rank the top models; picking the test winner afterwards would overstate the result. Inner scores are higher than test scores because the features, settings and epochs were chosen to maximise them (selection on the same leaves). The linear PLS-DA is clearly the weakest; every model is far above the baseline.\n\n'
        'OUTPUT – Chosen model and its honest test score per task.')

    # ------------------------------------------------------------------ 49 (Task A)
    cm = np.asarray(E['A']['cm'][ca])
    tn, fp, fn, tp = cm[0, 0], cm[0, 1], cm[1, 0], cm[1, 1]
    pc = E['A']['per_class'][ca]
    loSpec = sorted(models(TA), key=lambda m: TA.loc[m, 'specificity'])[:2]
    N[49] = (
        'PURPOSE – Detection of diseased leaves (Task A).\n\n'
        'TABLE – OA, BA, macro-F1, MCC, kappa, sensitivity, specificity and AUC of all models and the baseline; ★ = chosen.\n'
        f'ROC – True positive rate vs false positive rate of {ca} over all decision thresholds; AUC {ra.AUC:.3f} (diagonal = chance, 0.5).\n'
        f'CONFUSION MATRIX ({ca}; rows = observed, columns = predicted) – {tn} healthy correct, {fp} healthy called diseased, {fn} diseased missed, {tp} diseased correct.\n\n'
        f'WORKED – OA = ({tn} + {tp})/684 = {ra.OA:.3f}; sensitivity = {tp}/{tp + fn} = {ra.sensitivity:.3f}; specificity = {tn}/{tn + fp} = {ra.specificity:.3f}; BA = ({ra.sensitivity:.3f} + {ra.specificity:.3f})/2 = {ra.BA:.3f}; F1 healthy {pc.loc["healthy", "F1"]:.3f}, F1 diseased {pc.loc["diseased", "F1"]:.3f} → macro-F1 {ra.macro_F1:.3f}; MCC {ra.MCC:.3f}; kappa {ra.kappa:.3f}.\n\n'
        f'INTERPRETATION – {ca} is balanced between the two errors. {nm(loSpec[0])} (specificity {TA.loc[loSpec[0], "specificity"]:.3f}) and {nm(loSpec[1])} ({TA.loc[loSpec[1], "specificity"]:.3f}) call many healthy leaves diseased. {(f'{tA} had the highest test macro-F1 ({TA.loc[tA, "macro_F1"]:.3f}) but a lower inner score ({TA.loc[tA, "inner"]:.3f} vs {ra.inner:.3f}). ') if tA != ca else ''}{int(G["g1"].sum()) - G["det1"]} of the {fn} missed leaves are grade 1 (slide 52).\n\n'
        'OUTPUT – Task A result.')

    # ------------------------------------------------------------------ 50 (Task B)
    pcb = E['B']['per_class'][cb]
    cmb = np.asarray(E['B']['cm'][cb])
    exact = int(np.trace(cmb))
    w1 = int(sum(cmb[i, j] for i in range(6) for j in range(6) if abs(i - j) <= 1))
    N[50] = (
        'PURPOSE – The six grades (Task B).\n\n'
        'TABLE – OA, BA, macro-F1, MCC, within-one-grade accuracy, QWK and AMAE of all models and the baseline; ★ = chosen.\n'
        f'CHART – Precision, recall and F1 of each grade ({cb}).\n'
        f'CONFUSION MATRIX (rows = observed, columns = predicted, {cb}; darker = larger share of the row).\n'
        f'{cb} recall: ' + ', '.join(f'grade {g} {pcb.iloc[i]["recall"]:.3f}' for i, g in enumerate(GR)) +
        f'. OA {rb.OA:.3f} ({exact} of 684 exact); within one grade {rb.within1:.3f} ({w1} of 684); QWK {rb.QWK:.3f}; AMAE {rb.AMAE:.2f} grade steps; macro-F1 {rb.macro_F1:.3f}.\n\n'
        f'INTERPRETATION – Grade {GR[int(np.argmax(pcb["recall"].values))]} is recognised best (recall {pcb["recall"].max():.3f}); the diseased grades are mostly confused with their neighbours, as the JM matrix predicted (slide 38: neighbouring grades {min(nbr):.2f}–{max(nbr):.2f}) and as Cross et al. (2024) found for stripe rust. Grade 9 has only 91 training and 35 test leaves. The leaf clip measures a small spot, while the grade describes the whole leaf.\n\n'
        'OUTPUT – Task B result.')

    # ------------------------------------------------------------------ 51 (strata)
    SA = E['A']['strata'].set_index(['stratum', 'level'])
    SB = E['B']['strata'].set_index(['stratum', 'level'])
    order_ = [('Leaf position', ['L3', 'L5', 'LL']), ('Stage', ['Vegetative', 'Flowering', 'Pod formation']),
              ('Date', ['2026-02-11', '2026-02-24', '2026-03-03', '2026-03-13']), ('Variety', ['V1', 'V2', 'V3'])]
    fmt = lambda S, key: '; '.join(', '.join(f'{DL.get(l, l)} {S.loc[(s, l), key]:.2f}' for l in ls) for s, ls in order_)
    fung = SA.loc[('Spray', 'Fungicide (block C)')]
    low = G['lowd']
    TE = G['TEST']
    N[51] = (
        'PURPOSE – Performance of the chosen models within leaf positions, stages, dates and varieties.\n\n'
        f'CHARTS – Task A ({ca}): balanced accuracy in each stratum: {fmt(SA, "BA")}.\n'
        f'Task B ({cb}): macro-F1: {fmt(SB, "macro_F1")}.\n'
        f'FUNGICIDE BLOCK – The {int(fung.n)} test leaves of the fungicide block (block C) are all healthy, so only specificity can be computed: {fung.specificity:.3f}.\n\n'
        f'INTERPRETATION – Detection is stable across leaf positions and varieties. It is weakest on {DL[low]} (sensitivity {SA.loc[("Date", low), "sensitivity"]:.2f}): {int(((TE.date == low) & (TE.grade == 1)).sum())} of the {int(((TE.date == low) & (TE.grade > 0)).sum())} diseased test leaves of that date were grade 1, the lightest infection (slide 52). The date effect seen in t-SNE, UMAP and SAM (slides 40–41) also appears here. Grading stays low in every stratum.\n\n'
        'OUTPUT – Robustness of the models.')

    # ------------------------------------------------------------------ 52 (low severity)
    LS = G['LS']
    mL = G['mL']
    N[52] = (
        'PURPOSE – Can the lightest infection be detected?\n\n'
        'CHART – Share of the 116 grade-1 test leaves detected as diseased by each Task A model: ' + ', '.join(f'{nm(m)} {LS.loc[m, "value"]:.3f}' for m in mL) + '.\n'
        f'TABLE – {ca} (chosen): recall of grade-1 leaves {LS.loc[ca, "value"]:.3f} (116 leaves).\n\n'
        f'INTERPRETATION – {LS.loc[ca, "value"] * 100:.0f}% of the lightest infections (1–5% of leaf area) are detected by {ca}, against {ra.sensitivity * 100:.0f}% of all diseased leaves; the missed grade-1 leaves make up {100 * (int(G["g1"].sum()) - G["det1"]) / G["missed_all"]:.0f}% of all its missed diseased leaves. Models with higher grade-1 recall had lower specificity: catching early infection costs false alarms on healthy leaves.\n\n'
        'OUTPUT – Limit of early detection.')

    # ------------------------------------------------------------------ 53 (findings)
    N[53] = (
        'PURPOSE – Main findings, each linked to its slide.\n\n'
        '– Red edge: REP 709.0 → 701.4 nm from grade 0 to 9, Dr −16% – chlorophyll loss (slides 14, 24).\n'
        '– Reflectance at grade 9: red +45%, water bands +50 to +70%, NIR −9% (slides 19, 22–23).\n'
        f'– Continuum removal: every absorption becomes shallower; CR parameters take {G["crA"]} (A) and {G["crB"]} (B) of the three VI places (slides 16–17, 32).\n'
        '– Strongest single signal: first derivative at 800 nm (|r| 0.616); White Rust Index = NDSI(780, 830), r = −0.591 (slides 20, 29–30).\n'
        f'– Feature set: {len(shared)} first-derivative bands shared by both tasks plus CR_lam_1800_2100 (slide 36).\n'
        f'– Separability: in the full spectra the leaves group by date more than by grade (SAM {G["wd"]:.3f} rad within vs {G["bd"]:.3f} between dates; slides 39–41).\n'
        f'– Detection (A): {ca} macro-F1 {ra.macro_F1:.3f}, BA {ra.BA:.3f}, AUC {ra.AUC:.3f}. Six grades (B): {cb} {rb.OA * 100:.0f}% exact, {rb.within1 * 100:.0f}% within one grade, QWK {rb.QWK:.3f} (slides 48–50). Class imbalance is handled in every model (slide 43).\n\n'
        f'CONCLUSION – A leaf-clip spectrum detects white rust reliably; exact grades remain difficult because neighbouring grades overlap spectrally (JM {min(nbr):.2f}–{max(nbr):.2f}) and the sampling date shapes the spectrum more than the grade.\n\n'
        'POSSIBLE NEXT STEPS – Apply the same steps and test plots to the 2026-27 season; relate the leaf DSF bands to canopy/UAV spectra.')
    return N
