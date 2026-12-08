"""Front matter, Sections 1-2, L1.1, L2 citation fixes, L5.4-L5.7."""
import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/456182216175/scratchpad/rerun')
import res
from dx import T, W
FIG='/tmp/claude-0/s/456182216175/scratchpad/rerun/fig/'
CH=lambda c,s: f'(Excel chart {c}; data in the "Chart data" cells of sheet {s}).'
def sec_body(r,head_prefix,next_prefix):
    h=r.find(head_prefix); n=r.find(next_prefix,start=h.getnext())
    return h,n
def front(r):
    p=r.find('White rust of Indian mustard'); r.set_text(p,'White rust of Indian mustard – updated methodology: parabolic splice correction, continuum removal, class-imbalance handling and spectral separability (PCA, t-SNE, UMAP, cosine similarity and spectral angle)')
    r.replace('Steps L1–L8 (with L1.1 and L4.1)','Steps L1–L7 (with L1.1 and L4.1)',1)
    r.replace('FieldSpec data (Steps L1–L8)','FieldSpec data (Steps L1–L7)',1)
    r.replace('the test metrics are reported per stratum (Step L7).','the test metrics are reported per stratum (Step L7). Prediction uses the ASD leaf spectra only: no calendar, crop or weather covariates enter any model.',1)
    # Table 2
    cap=r.find('Table 2. '); old=cap.getnext()
    rows=[['Detector joins','step left in the data; derivative bands 995–1005 nm excluded','parabolic splice correction of every spectrum and residual check (L1.1)','Hueni and Bialek (2017); Eljanyani et al. (2026)'],
          ['Continuum removal','not included','whole-spectrum CR curves and 21 band-depth parameters in 7 regions (L4.1), selected with the indices (L5.4)','Shukla et al. (2023); Kokaly and Clark (1999)'],
          ['Redundancy filter','|r| ≥ 0.95 on all leaves','greedy filter per task: most relevant feature kept, |Pearson r| or |Spearman ρ| > 0.9 removed','Lin et al. (2024)'],
          ['Size of the VI','five ReliefF features per task','top 10% of the ReliefF ranking (3 of the 29–31 features kept by the filter)','Lv et al. (2023)'],
          ['Leaf response','curves by grade and selected strata','curves of every grade for each leaf position, growth stage, variety and date (reflectance, derivative, CR, difference) and red edge per panel (L5.1)','Mandal et al. (2023); Shukla et al. (2023)'],
          ['Red edge','definitions only','formulas, worksheet formulas for every leaf (sheet L4_RedEdge) and figures (L4)','Zhang et al. (2012)'],
          ['Separability (L5.7)','PCA only','PCA, t-SNE and UMAP projections of all leaves; leaf × leaf cosine-similarity and spectral-angle (SAM) matrices and their grade and date means','Selvaprakash et al. (2026); Kruse et al. (1993)'],
          ['Class imbalance (L6)','class weights in some models; network epoch chosen by validation OA','SVM and RF: balanced class weights; k-NN and PLS-DA: random oversampling of the training part only; networks: class-weighted cross-entropy and epoch chosen by validation macro-F1','Menon et al. (2013); Batista et al. (2004); Cuenca-Romero et al. (2024); Nguyen et al. (2023)'],
          ['Model scoring (L6)','mean of the fold scores; best model chosen on the test leaves','pooled out-of-fold macro-F1 for SFFS and grid search; best model chosen by its training-only (inner) score','Forman and Scholz (2010); Cawley and Talbot (2010)'],
          ['Metrics (L7)','OA, kappa, macro-F1, AUC, QWK','added balanced accuracy, MCC, MAE and macro-averaged MAE, a majority-class baseline and the spray block as a stratum','Brodersen et al. (2010); Chicco and Jurman (2020); Baccianella et al. (2009)'],
          ['Outlier screening','Isolation Forest flags','checks of Step L1 (range, duplicates, record sheet)','–'],
          ['Tasks','A, B and C (grade regression)','A (healthy vs diseased) and B (six grades) only; regression only ranks bands inside feature selection','–'],
          ['Steps removed','L8 calendar and crop baseline; L9 leaf–canopy link; L10 pre-symptomatic','not part of this analysis: prediction from the ASD leaf data only','–']]
    new=r.TBL(['Item','Earlier 2025-26 analysis','This analysis','Reference'],rows,[1.3,2,3.2,2.2],bold_first_col=True)
    old.addprevious(new); r.b.remove(old)
    # Section 2 intro + Figure 2
    p=r.find('Data preparation (L1–L4.1) works leaf by leaf')
    r.set_text(p,'Data preparation (L1–L4.1) works leaf by leaf; description (L5.1, L5.7) uses all leaves; selection (L5.2–L5.6) and model fitting (L6) use only the training leaves; the test leaves are used once at L7. No step uses calendar, crop or weather covariates.')
    cap=r.find('Figure 2. '); r.swap_image(cap.getprevious(),FIG+'step_order.png','Order of the steps of the updated methodology applied to the 2025-26 ASD leaf data.')
    # Table 3
    cap=r.find('Table 3. '); old=cap.getnext()
    rows=[['L1–L4.1 checks, splice correction, pre-processing, indices, continuum removal','✓ (leaf by leaf)','',''],
          ['L5.1 response curves; L5.7 PCA, t-SNE, UMAP, cosine, SAM','✓ description','',''],
          ['L5.2–L5.6 selection','','✓','never used'],
          ['L6 ML (SFFS + grid, GroupKFold(3), pooled out-of-fold score)','','✓ all 1571','never used'],
          ['L6 networks','','✓ fit 1045 + validation 526','never used'],
          ['L7 test metrics','','','✓ once']]
    new=r.TBL(['Step','All leaves (2255)','Training leaves (1571)','Test leaves (684)'],rows,[3.6,1.6,1.8,1.6]); old.addprevious(new); r.b.remove(old)
    # Table 4
    cap=r.find('Table 4. '); old=cap.getnext()
    rows=[['L1','Leaf table and data checks','Leaf table (sheet Leaf_table) and the checked spectra → L1.1, L2.'],
          ['L1.1','Detector joins: parabolic splice correction and residual check','Splice-corrected 1-nm spectra → L3 (all later steps use the corrected spectra).'],
          ['L2','Same 7:3 split by plot and inner validation','Split column, fold column and network part of every leaf → L3–L7.'],
          ['L3','Pre-processing: smoothing, range, derivative, 5-nm bands','1-nm and 5-nm smoothed reflectance and first-derivative spectra → L4, L4.1, L5, L6.'],
          ['L4','Spectral indices and red-edge parameters','Index table (sheet L4_values) → L5.1, L5.4.'],
          ['L4.1','Continuum removal: CR spectra and band-depth parameters','21 continuum-removal parameters (sheet L4_values, columns CR_…) → L5.4; CR spectra → L5.1.'],
          ['L5.1','Leaf response: curves of every grade by variety, growth stage, date and leaf position','Response curves, red-edge tables and r tables → interpretation of L5.2–L5.6.'],
          ['L5.2','Effective ranges and optimal wavelengths (R² maps → SHAP-CARS)','Leaf OW (38 bands) → L5.5.'],
          ['L5.3','Leaf indices: best NDSI, RSI and the White Rust Index','NDSI_best, RSI_best, WRI → L5.4.'],
          ['L5.4','Redundancy filter and ReliefF ranking (indices + continuum-removal parameters)','VI (top 10%: 3 features per task) → L5.5.'],
          ['L5.5','Variance inflation factor → leaf disease-specific feature set (DSF)','Leaf DSF of Tasks A and B (16 and 15 features) → L5.6, L6.'],
          ['L5.6','Separability of the classes (Jeffries–Matusita distance)','JM of healthy vs diseased (Task A) and of every grade pair (Task B) → expectation for L6–L7.'],
          ['L5.7','Spectral separability: PCA, t-SNE, UMAP, cosine similarity and SAM','Projections and similarity matrices → interpretation (date and grade structure of the spectra).'],
          ['L6','Leaf models: machine learning and networks with class-imbalance handling','Fitted models (folder models) and test predictions → L7.'],
          ['L7','Test metrics of the leaf models','Metric tables with 95% CIs, baselines and strata → conclusions.']]
    new=r.TBL(['Step','Title','Output'],rows,[0.8,3.6,4.6],bold_first_col=True); old.addprevious(new); r.b.remove(old)
def norm(r):
    p=r.find('The selected features of different types')
    r.set_text(p,'The selected features of different types – first-derivative bands (nm⁻¹, of the order of 10⁻⁴) and continuum-removal parameters (wavelength in nm of the order of 2000, band depth 0–1, area 2–130) – are joined side by side into the disease-specific feature set (DSF, Step L5.5). The DSF table stores their raw values. Every scale-sensitive model then z-scores each column with training-leaf constants (SVM, k-NN and PLS-DA: a StandardScaler inside the model, fitted on the training part of each inner fold and on all 1571 training leaves for the final model; networks: mean and SD of the 1045 network-fitting leaves); random forest uses the raw values because it is scale-free. Where random oversampling is used (k-NN, PLS-DA), the scaler is fitted on the real training leaves before the copies are drawn, so duplicated leaves do not change the constants. Because the z-score works on each column separately, joining raw values and then z-scoring each column gives the same table as z-scoring each feature and then joining.')
    p=r.find('Answer: scaling is not needed')
    r.set_text(p,'Answer: scaling is not needed for the scale-free selection steps (R² maps, correlation filter, VIF, JM, random forest/SHAP; ReliefF scales internally) or for the cosine and spectral-angle matrices (both ignore the length of the spectrum), but it is needed for every scale-sensitive step – CARS–PLS, PCA, the SFFS-wrapped SVM, k-NN and PLS-DA models and the networks – and above all when features of different types and units are joined (fusion). Scaling is therefore done inside each model, after the fusion and never before the split: constants computed on all leaves, test leaves included, would leak information into cross-validation and test results (Moscovich and Rosset, 2022). In this analysis the raw values were joined and every scale-sensitive model z-scored the columns itself (Shafiee et al., 2021; Bijlwan et al., 2025; Hastie et al., 2009).')
    cap=r.find('Table 5. '); old=cap.getnext()
    rows=[['L5.2 R² maps (NDSI, RSI vs grade)','No','R² (squared Pearson r) does not change when a variable is rescaled; indices must be formed from reflectance, not from z-scores','reflectance','Mandal et al. (2023); Ma et al. (2026)'],
          ['L5.2 SHAP (random forest)','No','tree splits depend only on the order of the values','raw bands','Hastie et al. (2009)'],
          ['L5.2 CARS–PLS','Yes','PLS weights depend on the variance of each band; without scaling, bands with larger variance dominate','z-score, training-leaf mean and SD','Shafiee et al. (2021); Hastie et al. (2009)'],
          ['L5.3 indices, WRI search','No (must not)','a ratio or normalised difference of z-scores has no physical meaning','reflectance','Mahlein et al. (2013)'],
          ['L5.4 redundancy filter (Pearson, Spearman), JM relevance','No','correlations and the Jeffries–Matusita distance do not change with rescaling','raw values','Lin et al. (2024)'],
          ['L5.4 ReliefF','No separate step','the algorithm divides each feature difference by the feature range (0–1) itself','internal min–max','Robnik-Šikonja and Kononenko (2003)'],
          ['L5.5 VIF','No','VIF comes from the correlation matrix, which does not change with rescaling','z-scored (no effect)','Lv et al. (2023)'],
          ['L5.6 JM between classes','No','the Gaussian JM distance does not change when the same linear rescaling is applied to both classes','z-scored (numerical stability only)','Mandal et al. (2023)'],
          ['L5.7 PCA','Yes','PCA follows variance; bands with larger variance would dominate the components (correlation-matrix PCA)','z-score, all leaves (description)','Jolliffe and Cadima (2016); Bijlwan et al. (2025)'],
          ['L5.7 t-SNE, UMAP','Yes (through PCA)','both use Euclidean distances; they are run on the first 30 z-scored principal components','first 30 PCs','van der Maaten and Hinton (2008); McInnes et al. (2018)'],
          ['L5.7 cosine similarity, SAM','No (must not)','both measure the angle between two spectra and ignore their length (overall brightness); z-scoring would change the angle','5-nm reflectance, unscaled','Kruse et al. (1993); Selvaprakash et al. (2026)'],
          ['L6 concatenation of the selected features (fusion of feature types)','Yes, for scale-sensitive models','joined features have very different units (10⁻⁴ nm⁻¹ vs 2000 nm); distance- and margin-based models would be dominated by the largest unit','raw values joined, then z-scored column by column inside each model','Shafiee et al. (2021); Bijlwan et al. (2025)'],
          ['L6 ML-SFFS with SVM, k-NN, PLS-DA','Yes','the wrapped model is scale-sensitive, so every subset SFFS tries must be scaled','StandardScaler inside the model (each fold; before oversampling for k-NN and PLS-DA)','Shafiee et al. (2021); Hastie et al. (2009)'],
          ['L6 random forest','No','scale-free (splits on the order of the values)','raw values','Hastie et al. (2009)'],
          ['L6 networks (DNN-F1, pseudo-image networks)','Yes','gradient training converges faster and more reliably when every input has mean 0 and similar variance','z-score, 1045 fitting leaves','LeCun et al. (1998)'],
          ['L7 test leaves','Use the training constants','test leaves must never enter a mean or SD; constants from all leaves bias cross-validation and test estimates','constants of each fitted model','Roberts et al. (2017); Moscovich and Rosset (2022)']]
    new=r.TBL(['Step and method','Needs a z-score?','Why','In this analysis','Reference'],rows,[1.8,1.2,3,1.8,1.8]); old.addprevious(new); r.b.remove(old)
def l11_l2(r):
    n=r.replace('Beal and Eamon, ASD technical note','Beal and Eamon, 2009')
    n+=r.replace('Beal and Eamon (ASD technical note)','Beal and Eamon (2009)')
    assert n>=3,n
    p=r.findp('• Tian et al. (2021); Lv et al. (2023): Rice leaf blast; southern corn leaf blight: cross-validation')
    r.set_text(p,'• Tian et al. (2021); Lv et al. (2023): Rice leaf blast; southern corn leaf blight: four-fold cross-validation repeated 100 times inside the training data for SFFS and the classifiers. Here the folds are formed from whole plots (GroupKFold(3)) because leaves of one plot are not independent (Roberts et al., 2017); every grade occurs in every fold.')

def card_rows(d):
    L=['Concept (what)','Why (justification)','Position in the analysis','Samples used','Input data (values used)','Settings','Normalisation / scaling','Formulas',
       'What the papers did','How it was done with my data','Result','Output → next step','Notes and alternatives','Interview question','References']
    return [(l,d[l]) for l in L]
def l54(r):
    h=r.find('12. Step L5.4'); nxt=r.find('13. Step L5.5')
    E=r.els(); scope=E[E.index(h):E.index(nxt)]
    def rp(old,new):
        for e in scope:
            if old in T(e): r.replace(old,new,scope=e); return
        raise KeyError(old)
    rp('ReliefF (Tasks A, B) and RReliefF (Task C) with k = 10 rank the rest; the top five per task are the leaf VI.','ReliefF with k = 10 ranks the rest; the top 10% of each ranking (three features per task) are the leaf VI.')
    for e in scope:
        if e.tag==W('w:tbl'):
            for p in e.iter(W('w:p')):
                t=T(p)
                if 'the top five per task are the leaf VI.' in t: r.set_text(p,t.replace('ReliefF (Tasks A, B) and RReliefF (Task C) with k = 10 rank the rest; the top five per task are the leaf VI.','ReliefF with k = 10 ranks the rest; the top 10% of each ranking (three features per task) are the leaf VI.'))
                elif t.startswith('Pool = 51 indices and red-edge parameters'): r.set_text(p,t.replace('|r| with the grade for Tasks B and C','|r| with the grade for Task B').replace('ReliefF (A, B) or RReliefF (C), k = 10 neighbours, min–max scaling; top five per task.','ReliefF, k = 10 neighbours, min–max scaling; top 10% of the ranking per task, the rule of Lv et al. (2023): 10% of the 29–31 kept features = 2.9–3.1, rounded to the nearest whole number = 3 features.'))
                elif t.startswith('Redundancy filter: Pearson and Spearman r on the original values'): r.set_text(p,t.replace('|r| (B, C)','|r| (B)').replace('ReliefF / RReliefF: min–max','ReliefF: min–max').replace(' RReliefF also scales the grade to 0–1.',''))
                elif t.startswith('• JM (one feature, Gaussian classes)'): r.set_text(p,t.replace('relevance of Tasks B, C','relevance of Task B'))
                elif t.startswith('• 75 features → kept after the filter'): r.set_text(p,t.replace('Task A 29, Task B 31, Task C 31','Task A 29, Task B 31'))
                elif t.startswith('• VI Task C:'): p.getparent().remove(p)
                elif t.startswith('After L4, L4.1 and L5.3; its top five'): r.set_text(p,'After L4, L4.1 and L5.3; its top 10% per task (three features, the VI) enter L5.5.')
                elif t.startswith('• Ma et al. (2026): Rice blast; correlation among indices and Relief ranking'): p.getparent().remove(p)
                elif t.startswith('• VI Task A:'): r.set_text(p,'• VI Task A: '+', '.join(res.VI['A'])+'.')
                elif t.startswith('• VI Task B:'): r.set_text(p,'• VI Task B: '+', '.join(res.VI['B'])+'.')
                elif t.startswith('• Continuum-removal parameters fill 3, 2 and 2'): r.set_text(p,'• Continuum-removal parameters fill 2 and 1 of the three VI places (A, B): the wavelength of the maximum band depth in the 1800–2100 nm water band (CR_lam_1800_2100: 1907.7 nm at grade 0, 1914.9 nm at grade 9) is in both VIs, its 2100–2400 nm counterpart (CR_lam_2100_2400) in Task A; WRI (A), REP and RSI_best (B) complete the VI.')
                elif t=='VI (5 features per task) → L5.5.': r.set_text(p,'VI (3 features per task) → L5.5.')
                elif t.startswith('Lin et al. (2024); Nitu et al. (2025); Kokaly and Clark (1999); Shukla et al. (2023); Ma et al. (2026); Lv et al. (2023)'):
                    r.set_text(p,t.replace('Shukla et al. (2023); Ma et al. (2026); Lv et al. (2023)','Shukla et al. (2023); Lv et al. (2023)'))
    # Table 49 and Table 53
    cap=r.find('Table 49. ',start=h); old=cap.getnext()
    new=r.TBL(['Task','Pool','Kept after |r| > 0.9 filter','Continuum-removal parameters kept','ReliefF top 10% (VI)','Continuum-removal parameters in VI'],
              [['A',75,29,12,3,2],['B',75,31,13,3,1]]); old.addprevious(new); r.b.remove(old)
    cap=r.find('Table 53. ',start=h); r.set_caption(cap,'Table 53.','Leaf VI: top 10% of the ReliefF ranking (three features per task).'); old=cap.getnext()
    new=r.TBL(['Rank','Task A','Task B'],[[k+1]+[res.VI[t][k] for t in 'AB'] for k in range(3)]); old.addprevious(new); r.b.remove(old)
    cap=r.find('Figure 65. ',start=h); r.swap_image(cap.getprevious(),FIG+'L54_counts.png','Features kept by the redundancy filter and in the VI')
    r.set_caption(cap,'Figure 65.','Features kept by the redundancy filter (of 75), continuum-removal parameters kept, the VI (top 10%) and the continuum-removal parameters in it '+CH('c28d','L5.4'))
    cap=r.find('Figure 68. ',start=h); fg=cap.getprevious(); r.b.remove(fg); r.b.remove(cap)          # RReliefF chart of Task C
    cap=r.find('Table 52. ',start=h); tb=cap.getnext(); r.b.remove(tb); r.b.remove(cap)               # filter table of Task C
    for k,t in zip((66,67),'AB'):
        cap=r.find(f'Figure {k}. ',start=h); r.swap_image(cap.getprevious(),FIG+f'L54_relief_{t}.png',f'ReliefF weights task {t}')
        lab='ReliefF'; n={'A':29,'B':31}[t]; c={'A':'c28a','B':'c28b'}[t]
        r.set_caption(cap,f'Figure {k}.',f'{lab} weights, task {t} (top 10 of the {n} features kept by the filter; gold bars = top 10% = VI) '+CH(c,'L5.4'))
def l55(r):
    h=r.find('13. Step L5.5'); nxt=r.find('14. Step L5.6'); r.delete_between(h.getnext(),nxt)
    V=res.V; ds={t:V[t]['dsf'] for t in 'AB'}
    shared=[c for c in ds['A'] if c in ds['B'] and c.startswith('FD')]
    intro='For each task, the leaf OW (38 first-derivative bands, L5.2) and the three VI features (L5.4) are pooled and the feature with the largest variance inflation factor (VIF) is removed until all VIF < 10; the rest is the leaf DSF.'
    d={'Concept (what)':intro,'Why (justification)':'Collinear inputs make models unstable and hard to interpret.',
       'Position in the analysis':'After L5.2 and L5.4; the DSF is the only input of the L6 models.','Samples used':'1571 training leaves.',
       'Input data (values used)':'Training leaves: the 38 optimal wavelengths (5-nm first-derivative bands, L5.2) + the 3 VI features of each task (L5.4) = 41 features. The resulting DSF table = the RAW (unscaled) values of the selected first-derivative bands, continuum-removal parameters and indices placed side by side (concatenated); no scaling is stored with it.',
       'Settings':'Pool = 38 OW + 3 VI of the task; the feature with the largest VIF is removed one at a time until all VIF < 10.',
       'Normalisation / scaling':'VIF computed on z-scored features (training-leaf mean and SD); the VIF itself does not depend on the scale. The stored, concatenated DSF values stay raw – scaling is done later inside each scale-sensitive model (L6). Constants from: training leaves.',
       'Formulas':['• VIF_j = 1 / (1 − R_j²), R_j² = R² of feature j regressed on all other features of the pool'],
       'What the papers did':['• Lv et al. (2023): Southern corn leaf blight; features with VIF above 10 not used for modelling.'],
       'How it was done with my data':[f'• Task {t}: 41 → {len(ds[t])} features in {len(V[t]["rounds"])} rounds ({len(V[t]["rounds"])-1} removed): '+', '.join(ds[t])+'.' for t in 'AB'],
       'Result':[f'• {len(shared)} first-derivative bands are shared by both tasks (green–red 535–665 nm, red-edge shoulder 755 nm, NIR 1055–1075 nm, SWIR 1190–1820 nm) and CR_lam_1800_2100 is in both sets; DSF-A adds FD830 and CR_lam_2100_2400, DSF-B adds RSI_best.',
                 f'• Largest VIF left: A {max(V["A"]["vif"].values()):.2f}, B {max(V["B"]["vif"].values()):.2f} (all < 10).'],
       'Output → next step':'Leaf DSF of Tasks A and B (16 and 15 features) → L5.6, L6.',
       'Notes and alternatives':'VIF removes collinearity, so the many inter-correlated red-edge and SWIR derivative bands collapse to a few representatives. With the smaller VI (three features), two VI features survive in each task.',
       'Interview question':'Why VIF < 10? → Collinear inputs make coefficients and feature importances unstable; VIF above 10 marks strong collinearity, the rule of Lv et al. (2023).',
       'References':'Lv et al. (2023)'}
    els=[r.P(intro),r.CAP('Table 54.','Step card of Step L5.5 – Variance inflation factor → leaf disease-specific feature set (DSF).'),r.CARD('Step L5.5 – Variance inflation factor → leaf disease-specific feature set (DSF)',card_rows(d)),r.H('Results',2),
         r.CAP('Table 55.','Leaf DSF of each task.'),r.TBL(['Task','Pool','Rounds','DSF size','DSF'],[[t,41,len(V[t]['rounds']),len(ds[t]),', '.join(ds[t])] for t in 'AB'],[0.6,0.6,0.7,0.8,6.5]),
         r.CAP('Table 56.','Removal order: the feature with the largest VIF in every round (removed while ≥ 10; the last row of each task is the largest VIF left).'),
         r.TBL(['Task','Round','Feature','VIF'],[[t,k+1,f,f'{v:.3f}'] for t in 'AB' for k,(f,v) in enumerate(V[t]['rounds'])]),
         r.CAP('Table 57.','VIF of the final DSF features.'),
         r.TBL(['Task','Feature','VIF'],[[t,f,f'{v:.3f}'] for t in 'AB' for f,v in V[t]['vif'].items()]),
         r.FIG(FIG+'L55_vif_B.png','VIF of the task-B DSF'),r.CAP('Figure 69.',f'VIF of the {len(ds["B"])} features of the task-B DSF (all < 10; dashed line = 10) '+CH('c29','L5.5'),fig=True)]
    r.after(h,els)
def l56(r):
    h=r.find('14. Step L5.6'); nxt=r.find('15. Step L5.7'); r.delete_between(h.getnext(),nxt)
    r.set_text(h,'14. Step L5.6 – Separability of the classes (Jeffries–Matusita distance)')
    JM=res.JM; JA=res.JMA; G=res.G
    intro='Jeffries–Matusita (JM) distance on the z-scored DSF: healthy vs diseased leaves and grade 0 vs each grade on the Task A DSF; every pair of grades on the Task B DSF.'
    pairs=[(i,j) for i in range(6) for j in range(i+1,6)]
    d={'Concept (what)':intro,'Why (justification)':'Shows which classes the selected features can separate before any classifier.',
       'Position in the analysis':'After L5.5; a check of the DSF before modelling.','Samples used':'1571 training leaves (Task A and Task B DSF).',
       'Input data (values used)':'Training leaves: the DSF features of Task A (16) and Task B (15) (L5.5); healthy/diseased label and the six grades.',
       'Settings':'JM under Gaussian classes on the z-scored DSF (mean and SD of the training leaves); Task A: healthy (grade 0) vs diseased (grade > 0) and grade 0 vs each grade; Task B: all 15 grade pairs. JM ranges from 0 (identical) to 2 (fully separable).',
       'Normalisation / scaling':'z-score of the DSF features with the training-leaf mean and SD before the JM distance (numerical stability only; JM does not change with a common linear rescaling). Constants from: training leaves.',
       'Formulas':['• B = ⅛ (μ1 − μ2)ᵀ Σ⁻¹ (μ1 − μ2) + ½ ln( |Σ| / √(|Σ1| |Σ2|) ), Σ = (Σ1 + Σ2)/2','• JM = 2 (1 − e^(−B))'],
       'What the papers did':['• Mandal et al. (2023): Rice blast; Jeffries–Matusita distance between the ten severity levels on the bands chosen by GA-PLS; almost all pairs separable (JM > 1.92) except levels 4 and 5.',
                              '• Lin et al. (2024): Rice sheath blight; JM distance between healthy and diseased samples used to judge single wavelengths and indices.'],
       'How it was done with my data':[f'• Task A: JM healthy vs diseased and grade 0 vs each grade on the {len(res.DSF["A"])} z-scored DSF-A features.',f'• Task B: JM for all 15 grade pairs on the {len(res.DSF["B"])} z-scored DSF-B features.'],
       'Result':[f'• Task A: healthy vs diseased JM = {JA["healthy vs diseased"]["JM"]:.2f}; grade 0 vs 1: {JA["0 vs 1"]["JM"]:.2f}, rising to {JA["0 vs 9"]["JM"]:.2f} for grade 0 vs 9.',
                 f'• Task B: grade 0 vs 9: JM = {JM[0,5]:.2f} (near-complete separation); 0 vs 1: {JM[0,1]:.2f}; neighbouring grades poorly separated (1 vs 3: {JM[1,2]:.2f}; 3 vs 5: {JM[2,3]:.2f}; 5 vs 7: {JM[3,4]:.2f}; 7 vs 9: {JM[4,5]:.2f}).'],
       'Output → next step':'JM distances → expectation for L6–L7 (healthy and diseased leaves separable; neighbouring grades will be confused).',
       'Notes and alternatives':'JM assumes Gaussian classes; it is a guide, not a test.',
       'Interview question':'What does the JM distance add? → It shows, before any classifier, which classes the selected features can separate; neighbouring grades are expected to overlap (Mandal et al., 2023).',
       'References':'Mandal et al. (2023); Lin et al. (2024)'}
    ta=[[k,f'{v["JM"]:.3f}',f'{v["B"]:.3f}'] for k,v in JA.items()]
    mat=[[f'Grade {G[i]}']+[f'{JM[i,j]:.2f}' for j in range(6)] for i in range(6)]
    tb=[[G[i],G[j],f'{JM[i,j]:.3f}',f'{-np.log(1-JM[i,j]/2):.3f}'] for i,j in pairs]
    els=[r.P(intro),r.CAP('Table 58.','Step card of Step L5.6 – Separability of the classes (Jeffries–Matusita distance).'),r.CARD('Step L5.6 – Separability of the classes (Jeffries–Matusita distance)',card_rows(d)),r.H('Results',2),
         r.CAP('Table 59.','Task A: Jeffries–Matusita (JM) and Bhattacharyya (B) distance of healthy vs diseased leaves and of grade 0 vs each grade (DSF-A, training leaves).'),r.TBL(['Classes','JM','Bhattacharyya'],ta),
         r.CAP('Table 60.','Task B: JM distance between grades (DSF-B, training leaves; 0 = identical, 2 = fully separable).'),r.TBL(['Grade']+[f'Grade {g}' for g in G],mat,bold_first_col=True),
         r.CAP('Table 61.','Task B: JM and Bhattacharyya distance of the 15 grade pairs.'),r.TBL(['Grade a','Grade b','JM','Bhattacharyya'],tb),
         r.FIG(FIG+'jm.png','JM matrix',width_in=4.6),r.CAP('Figure 70.','Jeffries–Matusita distance matrix of the grades, task-B DSF (0 = identical, 2 = fully separable) '+CH('c30','L5.6'),fig=True),
         r.FIG(FIG+'L56_jm_pairs.png','JM pairs'),r.CAP('Figure 71.','Jeffries–Matusita distance between grade pairs (max 2), task-B DSF '+CH('c30','L5.6'),fig=True)]
    r.after(h,els)

def l57(r):
    h=r.find('15. Step L5.7'); r.set_text(h,'15. Step L5.7 – Spectral separability: PCA, t-SNE, UMAP, cosine similarity and spectral angle (SAM)')
    S=res.SEP; ev=S['ev']; mc,ms=S['mc'],S['ms']; SD=res.SEPD; G=res.G
    intro=('To visualise disease separability, the leaf spectra are projected into low-dimensional spaces with principal component analysis (PCA), '
           't-distributed stochastic neighbour embedding (t-SNE) and uniform manifold approximation and projection (UMAP); the similarity of every pair of spectra is measured with a cosine-similarity matrix, and their pairwise dissimilarity with the spectral angle mapper (SAM), as in Selvaprakash et al. (2026).')
    wd=np.diag(SD['sam']).mean(); bd=SD['sam'][~np.eye(4,dtype=bool)].mean(); wg=np.diag(ms).mean(); bg=ms[~np.eye(6,dtype=bool)].mean()
    d={'Concept (what)':intro,
       'Why (justification)':'Shows, before any model, whether leaves of different grades form separate groups in the whole spectrum and whether other factors (sampling date, leaf age) dominate the spectral structure. Cosine similarity and SAM compare the shape of two spectra and ignore their overall brightness.',
       'Position in the analysis':'Description after L3 (all leaves); not used for selection or modelling.','Samples used':'All 2255 leaves.',
       'Input data (values used)':'All 2255 leaves: 5-nm smoothed reflectance, 401 bands, 400–2400 nm (L3).',
       'Settings':'PCA on z-scored bands (mean and SD of all leaves); t-SNE (2 dimensions, perplexity 30, PCA initialisation, seed 42) and UMAP (15 neighbours, minimum distance 0.1, seed 42) on the scores of the first 30 components (99.998% of the variance); cosine similarity and SAM for every pair of leaves (2255 × 2255) on the unscaled reflectance; matrices ordered by grade, then date; means within and between grades and dates.',
       'Normalisation / scaling':'PCA: z-score of each band with the mean and SD of all 2255 leaves (descriptive step, not used for selection). t-SNE and UMAP: the first 30 z-scored principal components. Cosine similarity and SAM: none – both depend only on the angle between two spectra, so scaling must not be applied. Constants from: all 2255 leaves (PCA).',
       'Formulas':['• z = (R − mean) / SD for each band; PCs = eigenvectors of the correlation matrix; explained % = eigenvalue / Σ eigenvalues × 100',
                   '• cos(x, y) = Σ xᵢyᵢ / (√Σ xᵢ² · √Σ yᵢ²); SAM(x, y) = arccos(cos(x, y)) in radians (0 = same shape)',
                   '• t-SNE: places the leaves so that neighbour probabilities in 2-D match those in the 30-PC space (Kullback–Leibler divergence); UMAP: fuzzy nearest-neighbour graph laid out in 2-D'],
       'What the papers did':['• Selvaprakash et al. (2026): Rice blast; leaf and canopy reflectance (350–2500 nm), Savitzky–Golay smoothing; PCA, t-SNE and UMAP projections to visualise the separation of healthy and diseased spectra; a cosine-similarity matrix of all samples and a SAM distance matrix of pairwise spectral dissimilarity; PCA explained 98% of the variance in five components.',
                              '• Kruse et al. (1993): defined the spectral angle mapper as the angle between two spectra treated as vectors; the angle does not change when a spectrum is multiplied by a gain (illumination).',
                              '• Bijlwan et al. (2025): Wheat diseases; variables z-scored before principal component analysis so that variables with large values do not dominate.'],
       'How it was done with my data':[f'• PC1 {ev[0]:.1f}%, PC2 {ev[1]:.1f}%, PC3 {ev[2]:.1f}% of the variance (first three {ev[:3].sum():.1f}%, first five {ev[:5].sum():.1f}%).',
                                       '• t-SNE and UMAP computed from the first 30 PC scores; points coloured by grade and, separately, by sampling date.',
                                       '• Cosine and SAM matrices of all 2255 × 2255 leaf pairs; mean of each grade × grade and date × date block.'],
       'Result':['• The projections group the leaves first by date: the 13 March leaves form a separate cluster in t-SNE and UMAP; within a date the grades overlap and shift gradually.',
                 f'• Mean SAM within a date {wd:.3f} rad vs between dates {bd:.3f} rad; within a grade {wg:.3f} vs between grades {bg:.3f} rad: the date changes the spectral shape more than the grade.',
                 f'• Grade 0 vs grade 9: mean SAM {ms[0,5]:.3f} rad (grade 0 vs grade 0: {ms[0,0]:.3f}); mean cosine similarity ≥ {mc.min():.3f} for every grade pair – the spectra are very similar in shape and differ only slightly with the grade.'],
       'Output → next step':'Projections and similarity matrices → interpretation of L6–L7 (date effect; overlap of neighbouring grades).',
       'Notes and alternatives':'t-SNE and UMAP keep neighbourhoods, not distances: the size of a cluster and the gap between clusters have no direct meaning, so they are used for visualisation only. PCA is unsupervised: the main variance (brightness, leaf structure, date) is not the disease signal.',
       'Interview question':'Why cosine similarity and SAM besides PCA? → They compare the shape of two spectra regardless of brightness (leaf angle, illumination), so they show whether diseased leaves differ in shape and not only in level (Kruse et al., 1993; Selvaprakash et al., 2026).',
       'References':'Selvaprakash et al. (2026); Kruse et al. (1993); van der Maaten and Hinton (2008); McInnes et al. (2018); Bijlwan et al. (2025); Jolliffe and Cadima (2016)'}
    # replace intro paragraph, caption and card
    E=r.els(); i=E.index(h); old_intro,old_cap,old_card=E[i+1],E[i+2],E[i+3]
    assert T(old_cap).startswith('Table 60.'), T(old_cap)
    for o,n in ((old_intro,r.P(intro)),(old_cap,r.CAP('Table 60.','Step card of Step L5.7 – Spectral separability: PCA, t-SNE, UMAP, cosine similarity and spectral angle (SAM).')),
                (old_card,r.CARD('Step L5.7 – Spectral separability: PCA, t-SNE, UMAP, cosine similarity and spectral angle (SAM)',card_rows(d)))):
        o.addprevious(n); r.b.remove(o)
    cap=r.find('Table 62. ',start=h); anchor=cap.getnext()
    els=[r.FIG(FIG+'sep_proj_grade.png','projections by grade'),r.CAP('Figure 74a.','PCA, t-SNE and UMAP projections of all 2255 leaf spectra coloured by grade '+CH('c41a','L5.7'),fig=True),
         r.FIG(FIG+'sep_proj_date.png','projections by date'),r.CAP('Figure 74b.','The same projections coloured by sampling date '+CH('c41b','L5.7'),fig=True),
         r.FIG(FIG+'sep_cos_sam.png','cosine and SAM matrices'),r.CAP('Figure 74c.','Cosine-similarity matrix and pairwise spectral dissimilarity (spectral angle mapper, SAM) of all 2255 × 2255 leaf pairs, leaves ordered by grade and then date (colour range 2–98%; block means in sheet L5.7).',fig=True),
         r.CAP('Table 62a.','Mean cosine similarity between the leaves of two grades (all 2255 leaves; 1 = identical shape).'),
         r.TBL(['Grade']+[f'Grade {g}' for g in G],[[f'Grade {G[i]}']+[f'{mc[i,j]:.4f}' for j in range(6)] for i in range(6)],bold_first_col=True),
         r.CAP('Table 62b.','Mean spectral angle (SAM, radians) between the leaves of two grades (0 = identical shape).'),
         r.TBL(['Grade']+[f'Grade {g}' for g in G],[[f'Grade {G[i]}']+[f'{ms[i,j]:.3f}' for j in range(6)] for i in range(6)],bold_first_col=True),
         r.FIG(FIG+'sep_grade_means.png','grade means'),r.CAP('Figure 74d.','Mean cosine similarity and mean SAM between grades '+CH('c42','L5.7'),fig=True),
         r.CAP('Table 62c.','Mean spectral angle (SAM, radians) and cosine similarity between the leaves of two sampling dates.'),
         r.TBL(['Date']+SD['dates'],[[SD['dates'][i]]+[f'{SD["sam"][i,j]:.3f} / {SD["cos"][i,j]:.4f}' for j in range(4)] for i in range(4)],bold_first_col=True),
         r.P(f'The spectra of one date are more alike in shape (mean SAM {wd:.3f} rad) than those of different dates ({bd:.3f} rad); the difference between grades is smaller (within {wg:.3f} vs between {bg:.3f} rad). Like the PCA and the JM distances of L5.6, the projections show a gradual change with the grade rather than separate grade groups; models must therefore learn the disease signal across dates, which is why the test metrics are also reported by date (L7).')]
    r.after(anchor,els)
