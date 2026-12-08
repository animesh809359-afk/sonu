"""Part 3: remove L8; rebuild the cross-check, deviations, findings, literature comparison, references and appendix."""
import sys, copy, unicodedata, numpy as np, pandas as pd
sys.path.insert(0,'/tmp/claude-0/s/456182216175/scratchpad/rerun')
import res
from dx import T, W
f3=res.f3

def tbl_after(r,cap):
    e=cap.getnext()
    while e.tag!=W('w:tbl'): e=e.getnext()
    return e
def findh(r,prefix):
    for e in r.els():
        if e.tag==W('w:p') and (r._style(e) or '').startswith('Heading') and T(e).startswith(prefix): return e
    raise KeyError(prefix)
def capf(r,sub):
    hits=[e for e in r.els() if e.tag==W('w:p') and T(e).startswith('Table ') and sub in T(e)]
    assert len(hits)==1,(sub,len(hits)); return hits[0]
def rows_of(tb):
    return [[ ' '.join(T(p) for p in tc.findall(W('w:p'))) for tc in tr.findall(W('w:tc'))] for tr in tb.findall(W('w:tr'))]
def replace_tbl(r,cap,header,rows,widths=None,**kw):
    old=tbl_after(r,cap); new=r.TBL(header,rows,widths,**kw); old.addprevious(new); old.getparent().remove(old); return new

# ------------------------------------------------------------------ L8 out, headings renumbered
def l8(r):
    r.replace('→ L3–L8.','→ L3–L7.',count_expected=1)
    h=r.find('18. Step L8'); nxt=r.find('19. Cross-check'); r.delete_between(h,nxt)
    r.set_text(nxt,'18. Cross-check of every step')
    r.set_text(r.find('20. Deviations'),'19. Deviations from the methodology')
    r.set_text(r.find('21. Main findings'),'20. Main findings')

# ------------------------------------------------------------------ cross-check
def checks(r):
    cap=capf(r,'Cross-check summary'); old=rows_of(tbl_after(r,cap))
    keep=[x for x in old[1:] if x[0] in ('L1','L1.1','L2','L4','L4.1','L5.1','L5.2','L5.3')]
    st={t:res.stab(t) for t in 'AB'}
    new=[['L5.4','Kept features per task counted in Excel (A 29, B 31); no two kept features with |r| > 0.9; VI = the three largest ReliefF weights of each task (10% of the kept features, LARGE formula)','PASS'],
         ['L5.5','DSF size counted (A 16, B 15); every final VIF < 10 (MAX formula); every DSF feature is an optimal wavelength or a VI','PASS'],
         ['L5.6','JM = 2(1 − e^−B) recomputed in Excel from the Bhattacharyya distance B of every class pair; all JM within 0–2','PASS'],
         ['L5.7','Explained variance of the 401 components sums to 100% (SUM); cosine similarity and SAM of two leaves recomputed from their reflectance with SUMPRODUCT, SQRT and ACOS equal Python (< 1e-9); cosine matrix diagonal = 1','PASS'],
         ['L6','Class counts (COUNTIF) and weights w = N/(K·n) recomputed; Σ n·w = N; SFFS subsets inside the task DSF; scalers fitted on the real training leaves only (before oversampling)','PASS'],
         ['L6','Pooled out-of-fold macro-F1 of every ML model recomputed with COUNTIFS / SUMXMY2 from the out-of-fold predictions of the 1571 training leaves: difference < 1e-6','PASS'],
         ['L7','Every metric of every model recomputed with Excel formulas from the test predictions (confusion matrices, OA, BA, macro-F1, MCC, kappa, sensitivity, specificity, within-one, QWK, MAE, AMAE): difference < 1e-6','PASS'],
         ['L7','Each point estimate inside its plot-bootstrap 95% CI; 684 test leaves per model; the model files reproduce the test predictions','PASS']]
    replace_tbl(r,cap,['Step','Check','Result'],keep+new,[1,7,1.2],bold_first_col=True)
    r.set_text(r.find('In addition, the script verify_v2.py'),
               'In addition, two scripts recompute key results by a different route: verify_v2.py for the data steps L1–L5.3, which this re-analysis did not change (independent smoothing call, scipy convex hull for continuum removal), and verify_v3.py for the re-analysed steps L5.4–L7 (VIF by least squares, JM by determinant and inverse, SAM leaf by leaf, PCA by singular value decomposition, metrics from the confusion matrix, and the model files applied to the test leaves with predict.py).')
    cap2=capf(r,'Independent recomputation of key results'); old=rows_of(tbl_after(r,cap2))
    v2=[x for x in old[1:] if x[0].split(' ')[0] in ('L1','L1.1','L2','L4','L4.1','L5.3') or (x[0].startswith('L5.4') and '0.9' in x[0]) and 'task C' not in x[0]]
    v3=pd.read_csv('/tmp/claude-0/s/456182216175/scratchpad/rerun/out/verify_v3.csv')
    def fm(x):
        x=float(x)
        if x==0: return '0'
        if abs(x)>=1000 or x==int(x): return f'{x:.0f}'
        return f'{x:.3g}' if abs(x)>=1e-3 else f'{x:.1e}'
    rows=[['verify_v2']+x[:5] for x in v2]+[['verify_v3',c,fm(v),fm(e),fm(t),q] for c,v,e,t,q in v3[['check','value','expected','tolerance','result']].itertuples(index=False) if not c.startswith('L2') and 'task C' not in c]
    r.set_caption(cap2,'Table 80.','Independent recomputation of key results (verify_v2.py: L1–L5.3; verify_v3.py: L5.4–L7 and the model files).')
    replace_tbl(r,cap2,['Script','Check','Value','Expected','Tolerance','Result'],rows,[1.1,5.2,1,1,1,0.9])
    assert (v3.result=='PASS').all()

# ------------------------------------------------------------------ deviations
def devs(r):
    cap=capf(r,'Deviations and adaptations')
    rows=[['DEV-1','L1','Files contain one spectrum per leaf (instrument average)','Not applicable'],
          ['DEV-2','L2','2025-26: 1571 training / 684 test leaves','Same plot split applied'],
          ['DEV-3','L5.3','Best weight w = 0','WRI reported as NDSI(780, 830); λ3 not used'],
          ['DEV-4','L6','Run time of SFFS stability','Best ML model of each task: 50 random GroupKFold(3) divisions (SVM, k-NN, PLS) or 20 divisions with 100 trees (RF) instead of 100'],
          ['DEV-5','L7','Leaf data','Low severity checked with the grade-1 leaves (Task A recall; Task B grade-1 and any-grade recall)'],
          ['DEV-6','L6','The 4 × 4 pseudo-image is smaller than the input of EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto (ConvNeXt V2-Atto needs at least 32 × 32)','Enlarged to 32 × 32 by nearest-neighbour repetition (each cell becomes an 8 × 8 block; no new values); networks trained from scratch']]
    replace_tbl(r,cap,['Code','Step','Situation in 2025-26','What was done'],rows,[1,1,3.6,3.6],bold_first_col=True)

# ------------------------------------------------------------------ findings
def findings(r):
    h=r.find('20. Main findings'); lit=findh(r,'Comparison with the literature')
    bl=[e for e in r.els()[r.els().index(h)+1:r.els().index(lit)] if e.tag==W('w:p') and T(e).strip()]
    k=next(i for i,e in enumerate(bl) if T(e).startswith('Continuum-removal parameters fill'))
    tpl=copy.deepcopy(bl[0])
    for e in bl[k:]: e.getparent().remove(e)
    E=res.ev(); V=res.V; S=res.SEP; SD=res.SEPD; ms,mc=S['ms'],S['mc']
    wd=np.diag(SD['sam']).mean(); bd=SD['sam'][~np.eye(4,dtype=bool)].mean(); wg=np.diag(ms).mean(); bg=ms[~np.eye(6,dtype=bool)].mean()
    shared=set.intersection(*[set(c for c in res.DSF[t] if c.startswith('FD')) for t in 'AB'])
    ncr={t:sum(c.startswith('CR_') for c in res.VI[t]) for t in 'AB'}
    nA,_=res.class_w('A','train'); nB,_=res.class_w('B','train')
    JA=res.JMA; JM=res.JM; nb=[JM[i,i+1] for i in range(5)]
    def tb(t): return E[t]['table']
    def best(t): return E[t]['best']
    def bl_(t,k_):
        T_=tb(t); return T_.loc[[i for i in T_.index if 'aseline' in str(i)][0],k_]
    def top(t):
        T_=tb(t); k_=E[t]['main']; return T_.drop(index=[i for i in T_.index if 'aseline' in str(i)])[k_].idxmax()
    A,B=tb('A'),tb('B'); a,b=best('A'),best('B')
    ls=E['A']['lowsev'].set_index('model').loc[a]
    sa=E['A']['strata']; sd=sa[sa.stratum=='Date']
    txt=[f'ReliefF top 10% (Lv et al., 2023): three VI per task – A {", ".join(res.VI["A"])}; B {", ".join(res.VI["B"])}. Continuum-removal parameters fill {ncr["A"]} and {ncr["B"]} of the three places; the wavelength of the maximum band depth in 1800–2100 nm (CR_lam_1800_2100: 1907.7 nm at grade 0, 1914.9 nm at grade 9) is in the VI of Tasks A and B.',
         f'DSF (38 optimal wavelengths + 3 VI, VIF < 10): A {len(res.DSF["A"])}, B {len(res.DSF["B"])} features; {len(shared)} first-derivative bands are shared by both tasks; largest VIF {max(V["A"]["vif"].values()):.2f} and {max(V["B"]["vif"].values()):.2f}.',
         f'Task A (DSF-A): healthy vs diseased JM = {JA["healthy vs diseased"]["JM"]:.3f}; grade 0 vs grade 1 {JA["0 vs 1"]["JM"]:.3f}, rising to {JA["0 vs 9"]["JM"]:.3f} for grade 0 vs 9. Task B (DSF-B): grade 0 vs 9 JM = {JM[0,5]:.3f}; 0 vs 1 {JM[0,1]:.3f}; neighbouring diseased grades (1 vs 3 … 7 vs 9) {min(nb[1:]):.3f}–{max(nb[1:]):.3f} (lowest 3 vs 5).',
         f'PCA: PC1–PC3 explain {S["ev"][0]:.1f}, {S["ev"][1]:.1f} and {S["ev"][2]:.1f}% of the variance (5 PCs {S["ev"][:5].sum():.2f}%). t-SNE and UMAP group the leaves by date more than by grade (13 March a separate cluster); mean SAM within a date {wd:.3f} rad vs {bd:.3f} between dates, within a grade {wg:.3f} vs {bg:.3f} between grades; grade 0 vs 9 {ms[0,5]:.3f} rad; mean cosine ≥ {mc.min():.3f} for every grade pair.',
         f'Class imbalance (training leaves: {nA[0]} healthy vs {nA[1]} diseased; grade 9 only {nB[5]} of 1571) handled inside each model: balanced class weights (SVM, RF), random oversampling of the training part after scaling (k-NN, PLS-DA), class-weighted cross-entropy (networks); models scored on pooled out-of-fold predictions; test metrics class-balanced (BA, macro-F1, MCC, AMAE) and compared with a majority-class baseline.',
         f'Task A, chosen model (highest inner score): {a}, macro-F1 {A.loc[a,"macro_F1"]:.3f} (95% CI {A.loc[a,"CI_low"]:.3f}–{A.loc[a,"CI_high"]:.3f}), BA {A.loc[a,"BA"]:.3f}, MCC {A.loc[a,"MCC"]:.3f}, AUC {f3(A.loc[a,"AUC"])}; baseline macro-F1 {bl_("A","macro_F1"):.3f}. Highest test macro-F1: {top("A")} {A.loc[top("A"),"macro_F1"]:.3f} (not used for the choice).',
         f'Task B, chosen model: {b}, macro-F1 {B.loc[b,"macro_F1"]:.3f} (95% CI {B.loc[b,"CI_low"]:.3f}–{B.loc[b,"CI_high"]:.3f}), BA {B.loc[b,"BA"]:.3f}, QWK {B.loc[b,"QWK"]:.3f}, within one grade {B.loc[b,"within1"]:.3f}, AMAE {B.loc[b,"AMAE"]:.2f} class steps; baseline macro-F1 {bl_("B","macro_F1"):.3f}. Highest test macro-F1: {top("B")} {B.loc[top("B"),"macro_F1"]:.3f}.',
         f'Low severity: {ls["value"]*100:.0f}% of the {int(ls["n"])} grade-1 test leaves were called diseased by {a}.',
         f'Task A by date ({a}): BA {", ".join(f"{pd.Timestamp(l).strftime("%d %b")} {v:.2f}" for l,v in zip(sd.level,sd.BA))}; the 126 fungicide-block test leaves are all healthy (only specificity can be computed: {sa[sa.level.astype(str).str.startswith("Fungicide")].specificity.iloc[0]:.3f}).']
    anchor=bl[k-1]
    for t in txt:
        e=copy.deepcopy(tpl); r.set_text(e,t); anchor.addnext(e); anchor=e

# ------------------------------------------------------------------ literature
def lit(r):
    cap=capf(r,'compared with the disease papers'); old=rows_of(tbl_after(r,cap)); keep={x[0].split(' (')[0].split(' et al')[0].split(' and')[0]:x for x in old[1:]}
    E=res.ev(); A,B=E['A']['table'],E['B']['table']; a,b=E['A']['best'],E['B']['best']; JM=res.JM; nb=[JM[i,i+1] for i in range(5)]
    S=res.SEP; SD=res.SEPD; ms,mc=S['ms'],S['mc']; wd=np.diag(SD['sam']).mean(); bd=SD['sam'][~np.eye(4,dtype=bool)].mean()
    nets=[m for m in res.NN if m in A.index]; nf=', '.join(f'{m} {A.loc[m,"macro_F1"]:.3f}' for m in nets)
    bn=max(nets,key=lambda m:A.loc[m,'macro_F1']); rng=max(A.loc[nets,'macro_F1'])-min(A.loc[nets,'macro_F1'])
    dt='DT-EDNet is the best network' if bn=='DT-EDNet' else f'DT-EDNet ({A.loc["DT-EDNet","macro_F1"]:.3f}) is not the best network ({bn} {A.loc[bn,"macro_F1"]:.3f})'
    rows=[keep['Hueni'],keep['Shukla'],
          ['Cross et al. (2024)','Wheat stripe rust leaf spectra, 10 classes: exact accuracy 45–52%, 79–96% within one class.',f'Six grades ({b}): OA {B.loc[b,"OA"]:.2f}, within one grade {B.loc[b,"within1"]:.2f}.','Same pattern: neighbouring grades overlap; within-one accuracy is much higher than exact accuracy.'],
          ['Zhang et al. (2022)','Rice leaf blast grades from hyperspectral images of whole leaves: 88–98% accuracy (SVM, PNN).',f'Six grades OA {B.loc[b,"OA"]:.2f} ({b}); detection OA {A.loc[a,"OA"]:.2f} ({a}).','Lower for grades: a leaf-clip spectrum samples a small part of the leaf, while the grade describes the whole leaf.'],
          ['Ma et al. (2026)','Rice blast: DT-EDNet best of the compared networks (canopy hyperspectral).',f'Task A macro-F1: {nf}.',f'Not confirmed: on the leaf DSF the networks differ by {rng:.3f} in macro-F1 and {dt}; the DSF (15–16 tabular features) gives the pseudo-image little spatial structure.'],
          ['Mandal et al. (2023)','Rice blast canopy spectra: almost all severity pairs separable (JM > 1.92) except levels 4 and 5.',f'Only grade 0 vs 9 nearly separable (JM {JM[0,5]:.2f}); 0 vs 1 {JM[0,1]:.2f}; neighbouring diseased grades JM {min(nb[1:]):.2f}–{max(nb[1:]):.2f}.','Partly: leaf grades of white rust overlap more than canopy levels of rice blast.'],
          ['Selvaprakash et al. (2026)','Rice blast leaf and canopy spectra: PCA explained 98% of the variance in five components; t-SNE and UMAP separated healthy and diseased spectra; cosine similarity showed two tight clusters (> 0.95); SAM < 0.06 rad within clusters.',f'PCA: five components {S["ev"][:5].sum():.2f}%; t-SNE/UMAP group the leaves by date (13 March separate) more than by grade; mean SAM within a date {wd:.3f} vs between dates {bd:.3f} rad; grade 0 vs 9 {ms[0,5]:.3f} rad; mean cosine ≥ {mc.min():.3f}.','Partly: PCA agrees; the projections and the SAM show groups, but here the sampling date, not the grade, forms them, and healthy and diseased leaves overlap.'],
          keep['Mahlein']]
    replace_tbl(r,cap,['Paper','What they found','This analysis (2025-26 leaves)','Agreement'],rows,[1.3,2.6,2.6,2.6],bold_first_col=True)

# ------------------------------------------------------------------ references
NEW=['Baccianella, S., Esuli, A., Sebastiani, F. (2009). Evaluation measures for ordinal regression. Ninth International Conference on Intelligent Systems Design and Applications (ISDA 2009), 283–287. https://doi.org/10.1109/ISDA.2009.230',
     'Batista, G.E.A.P.A., Prati, R.C., Monard, M.C. (2004). A study of the behavior of several methods for balancing machine learning training data. ACM SIGKDD Explorations Newsletter 6(1), 20–29. https://doi.org/10.1145/1007730.1007735',
     'Byrt, T., Bishop, J., Carlin, J.B. (1993). Bias, prevalence and kappa. Journal of Clinical Epidemiology 46(5), 423–429. https://doi.org/10.1016/0895-4356(93)90018-V',
     'Cawley, G.C., Talbot, N.L.C. (2010). On over-fitting in model selection and subsequent selection bias in performance evaluation. Journal of Machine Learning Research 11, 2079–2107.',
     'Chicco, D., Jurman, G. (2020). The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation. BMC Genomics 21, 6. https://doi.org/10.1186/s12864-019-6413-7',
     'Cuenca-Romero, C., Apolo-Apolo, O.E., Rodríguez Vázquez, J.N., Egea, G., Pérez-Ruiz, M. (2024). Tackling unbalanced datasets for yellow and brown rust detection in wheat. Frontiers in Plant Science 15, 1392409. https://doi.org/10.3389/fpls.2024.1392409',
     'Forman, G., Scholz, M. (2010). Apples-to-apples in cross-validation studies: pitfalls in classifier performance measurement. ACM SIGKDD Explorations Newsletter 12(1), 49–57. https://doi.org/10.1145/1882471.1882479',
     'Gorodkin, J. (2004). Comparing two K-category assignments by a K-category correlation coefficient. Computational Biology and Chemistry 28(5–6), 367–374. https://doi.org/10.1016/j.compbiolchem.2004.09.006',
     'Hastie, T., Tibshirani, R., Friedman, J. (2009). The Elements of Statistical Learning: Data Mining, Inference, and Prediction, 2nd ed. Springer, New York. https://doi.org/10.1007/978-0-387-84858-7',
     'Kruse, F.A., Lefkoff, A.B., Boardman, J.W., Heidebrecht, K.B., Shapiro, A.T., Barloon, P.J., Goetz, A.F.H. (1993). The spectral image processing system (SIPS) – interactive visualization and analysis of imaging spectrometer data. Remote Sensing of Environment 44(2–3), 145–163. https://doi.org/10.1016/0034-4257(93)90013-N',
     'LeCun, Y., Bottou, L., Orr, G.B., Müller, K.-R. (1998). Efficient BackProp. In: Orr, G.B., Müller, K.-R. (eds) Neural Networks: Tricks of the Trade. Lecture Notes in Computer Science 1524. Springer, Berlin, 9–50. https://doi.org/10.1007/3-540-49430-8_2',
     'McInnes, L., Healy, J., Melville, J. (2018). UMAP: Uniform Manifold Approximation and Projection for dimension reduction. arXiv:1802.03426. https://arxiv.org/abs/1802.03426',
     'Menon, A.K., Narasimhan, H., Agarwal, S., Chawla, S. (2013). On the statistical consistency of algorithms for binary classification under class imbalance. Proceedings of the 30th International Conference on Machine Learning, PMLR 28(3), 603–611.',
     'Moscovich, A., Rosset, S. (2022). On the cross-validation bias due to unsupervised preprocessing. Journal of the Royal Statistical Society Series B: Statistical Methodology 84(4), 1474–1502. https://doi.org/10.1111/rssb.12537',
     'Nguyen, C., Sagan, V., Skobalski, J., Severo, J.I. (2023). Early detection of wheat yellow rust disease and its impact on terminal yield with multi-spectral UAV-imagery. Remote Sensing 15(13), 3301. https://doi.org/10.3390/rs15133301',
     'Ojo, M.O., Zahid, A. (2023). Improving deep learning classifiers performance via preprocessing and class imbalance approaches in a plant disease detection pipeline. Agronomy 13(3), 887. https://doi.org/10.3390/agronomy13030887',
     'Shafiee, S., Lied, L.M., Burud, I., Dieseth, J.A., Alsheikh, M., Lillemo, M. (2021). Sequential forward selection and support vector regression in comparison to LASSO regression for spring wheat yield prediction based on UAV imagery. Computers and Electronics in Agriculture 183, 106036. https://doi.org/10.1016/j.compag.2021.106036',
     'van der Maaten, L., Hinton, G. (2008). Visualizing data using t-SNE. Journal of Machine Learning Research 9, 2579–2605.']
FIX={'Beal, D., Eamon':'Beal, D., Eamon, M. (2009). Preliminary results of testing and a proposal for radiometric error correction using dynamic, parabolic linear transformations of "stepped" data (PCORRECT.EXE). Technical note, Analytical Spectral Devices Inc., Boulder, Colorado, 5 pp. (as cited by Hueni and Bialek, 2017, reference 12).',
     'Mandal, N., Das, D.K.':'Mandal, N., Das, D.K., Sahoo, R.N., Adak, S., Kumar, A., Viswanathan, C., Mukherjee, J., Rajashekara, H., Ranjan, R., Das, B. (2022). Assessing rice blast disease severity through hyperspectral remote sensing. Journal of Agrometeorology 24(3), 241–248. https://doi.org/10.54386/jam.v24i3.1587',
     'Selvaprakash, R.':'Selvaprakash, R., Rabi, N.S., Aundy, K., Rajeev, R., Viswanathan, C. (2026). Early detection of rice blast disease using hyperspectral remote sensing. Plant Science Today 13(1), 1–10. https://doi.org/10.14719/pst.11111'}
DROP=('Abdulridha, J.','Deng, J.','Meyer, H.','Zhang, J., Pu, R., Yuan, L.')
def _key(t): return unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower()
def refs(r):
    h=findh(r,'References'); ap=findh(r,'Appendix')
    E=r.els(); ps=[e for e in E[E.index(h)+1:E.index(ap)] if e.tag==W('w:p') and T(e).strip()]
    tpl=copy.deepcopy(ps[1])
    for e in ps:
        t=T(e)
        if t.startswith(DROP): e.getparent().remove(e); continue
        for k,v in FIX.items():
            if t.startswith(k): r.set_text(e,v)
    for t in NEW:
        e=copy.deepcopy(tpl); r.set_text(e,t); ap.addprevious(e)
    E=r.els(); ps=[e for e in E[E.index(h)+1:E.index(ap)] if e.tag==W('w:p') and T(e).strip()]
    for e in ps: e.getparent().remove(e)
    for e in sorted(ps,key=lambda e:_key(T(e))): ap.addprevious(e)
    return len(ps)

# ------------------------------------------------------------------ appendix
def appendix(r):
    cap=capf(r,'Scripts of the analysis')
    r.set_caption(cap,'Table 83.','Scripts of the analysis (thesis_build/asdL2 for L1–L5.3; reanalysis/scripts for L5.4–L7).')
    rows=[['asdL2/configL.py','all','paths, split, seeds and every setting'],
          ['asdL2/l01_qc.py','L1, L1.1','leaf table, checks, duplicates, parabolic splice correction'],
          ['asdL2/l02_split.py','L2','split, network parts, inner folds'],
          ['asdL2/l03_l04_features.py','L3–L4.1','Savitzky–Golay, derivative, 5-nm bands, indices, red edge, continuum removal'],
          ['asdL2/l05_describe.py','L5.1','response curves (all leaves and 13 panels), correlations'],
          ['asdL2/l06_select.py, l06b_wri.py, l06c_wri_ba.py','L5.2–L5.3','R² maps, SHAP-CARS, WRI search and its balanced accuracy'],
          ['asdL2/verify_v2.py','L1–L5.3','independent recomputation of the data steps'],
          ['reanalysis/scripts/load.py, common.py','all','feature table, split, folds, targets, oversampling, model definitions'],
          ['reanalysis/scripts/vif.py, jm.py, jmA.py','L5.4–L5.6','top-10% ReliefF VI, VIF → DSF, JM (Task A and B)'],
          ['reanalysis/scripts/sep.py, figsep.py','L5.7','PCA, t-SNE, UMAP, cosine and SAM matrices'],
          ['reanalysis/scripts/ml.py, final_ml.py','L6','ML models: SFFS + grid search on pooled out-of-fold scores, class weights / oversampling; final model files'],
          ['reanalysis/scripts/nets.py','L6','DNN-F1, DT-EDNet and image networks with class-weighted loss'],
          ['reanalysis/scripts/stab.py','L6 check','SFFS stability of the best ML model of each task'],
          ['reanalysis/scripts/evalm2.py','L7','test metrics, CIs, baselines, strata, low severity'],
          ['reanalysis/scripts/verify_v3.py','L2, L5.4–L7','independent recomputation of the re-analysed steps'],
          ['reanalysis/scripts/predict.py','use','apply a saved model file to new leaf features'],
          ['reanalysis/scripts/sty.py, figs_a.py, figs_b.py, fig_order.py','figures','figures of L5.4–L7 and the order of the steps']]
    replace_tbl(r,cap,['File','Step','Content'],rows,[3,1.3,4],bold_first_col=False)

def run(r):
    l8(r); checks(r); devs(r); findings(r); lit(r); n=refs(r); appendix(r); return n
