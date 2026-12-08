"""L6 and L7 sections rebuilt from the re-analysis results."""
import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/456182216175/scratchpad/rerun')
import res
from part1 import card_rows, FIG, CH
f3=res.f3
GRID={'SVM':'C {0.1, 1, 10, 100} × γ {0.001, 0.01, 0.1, scale}','RF':'max_features {sqrt, 0.3} × min_samples_leaf {1, 3, 5}','k-NN':'k {3, 5, 7, 9, 11} × weights {uniform, distance}','PLS':'1–15 components'}
def pfmt(p): return ', '.join(f'{k} = {v}' for k,v in p.items())
def l6(r):
    h=r.find('16. Step L6'); nxt=r.find('17. Step L7'); r.delete_between(h.getnext(),nxt)
    r.set_text(h,'16. Step L6 – Leaf models: machine learning and networks with class-imbalance handling')
    E=res.ev(); nA,wA=res.class_w('A','train'); nB,wB=res.class_w('B','train'); fA,fwA=res.class_w('A'); fB,fwB=res.class_w('B')
    ml={(t,m):res.mlres(t,m) for t in 'AB' for m in res.ML}; nn={(t,m):res.nnres(t,m) for t in 'AB' for m in res.NNT[t]}
    ml={k:v for k,v in ml.items() if v}; nn={k:v for k,v in nn.items() if v}
    best_inner={t:max([(o['grid_cv'],m) for (tt,m),o in ml.items() if tt==t]+[(o['best_val'],m) for (tt,m),o in nn.items() if tt==t]) for t in 'AB'}
    st={t:res.stab(t) for t in 'AB'}
    intro=('The leaf DSF of L5.5 is the input; SVM, random forest, k-NN and PLS-DA (SFFS and grid search scored on the pooled out-of-fold predictions of GroupKFold(3)), DNN-F1 and the four pseudo-image networks of the methodology are trained for Tasks A and B. '
           'The unequal class sizes are handled inside each model: balanced class weights (SVM, random forest), random oversampling of the training part (k-NN, PLS-DA) and a class-weighted loss (networks).')
    d={'Concept (what)':intro,
       'Why (justification)':f'Gives the leaf-level detection and grading models. The classes are unequal (training leaves: {nA[0]} healthy vs {nA[1]} diseased; grade 0 {nB[0]} … grade 9 {nB[5]} leaves), so a model trained without correction favours the frequent classes and the rare severe grades are seldom predicted.',
       'Position in the analysis':'After L5.5 (DSF); the models are tested once in L7; the model reported as best is fixed here, before the test leaves are used.',
       'Samples used':'Training leaves: ML on all 1571 (GroupKFold(3) by plot); networks fitted on 1045 and early-stopped on 526 validation-plot leaves.',
       'Input data (values used)':'Training leaves: the DSF of each task (16 and 15 features, L5.5) as concatenated RAW values (first-derivative bands in nm⁻¹ of the order of 10⁻⁴, continuum-removal wavelengths in nm of the order of 2000, RSI_best) with the targets. ML: all 1571 leaves with GroupKFold(3) folds by plot (L2). Networks: 1045 fitting + 526 validation leaves.',
       'Settings':['ML: SFFS (floating, 1–15 features, default settings SVM C = 1 γ = scale, RF 500 trees, k-NN k = 5, PLS 2 components) → grid search (SVM C {0.1, 1, 10, 100}, γ {0.001, 0.01, 0.1, scale}; RF max_features {sqrt, 0.3}, min_samples_leaf {1, 3, 5}; k-NN k {3–11}, uniform/distance; PLS 1–15 components) → refit on all 1571 training leaves.',
                   'Score of a subset or setting: macro-F1 of the pooled out-of-fold predictions of the three inner folds; the subset with the best score is kept (ties → fewer features).',
                   'Imbalance: SVM and RF class_weight = balanced; k-NN and PLS-DA random oversampling of the training part of each fold and of the final fit (every class drawn with replacement up to the size of the largest class).',
                   'Networks: AdamW 6e-4, weight decay 1e-5, cosine to 1e-6, 300 epochs, patience 60, batch 32, label smoothing 0.01, gradient clip 1.2; class-weighted cross-entropy (weights from the 1045 fitting leaves); model of the epoch with the highest validation macro-F1; pseudo-image k = ⌈√p⌉ = 4 (4 × 4, empty cells 0), enlarged to 32 × 32 (nearest neighbour) for EfficientNet-B0, ResNet18 and ConvNeXt V2-Atto, trained from scratch (no pretrained weights).',
                   'Best model of each task = highest inner score (ML: pooled out-of-fold score; networks: validation score); the test leaves play no part in the choice.'],
       'Normalisation / scaling':'The concatenated raw DSF values are z-scored column by column inside each scale-sensitive model. SVM, k-NN and PLS-DA: StandardScaler fitted on the training part of each inner fold (on all 1571 training leaves for the final model); for k-NN and PLS-DA the scaler is fitted on the real leaves before the oversampled copies are drawn (PLS internal scaling off). Random forest: none (scale-free). Networks: z-score with the mean and SD of the 1045 network-fitting leaves; validation and test leaves use the same constants. Constants from: inner-fold training part; 1571 training leaves (final ML models); 1045 fitting leaves (networks).',
       'Formulas':['• Class weight w_c = N / (K · n_c) (N leaves, K classes, n_c leaves of class c); weighted cross-entropy = −Σ w_yi log p_i,yi / Σ w_yi',
                   '• Random oversampling: each class c is enlarged from n_c to max_c n_c leaves by drawing its own leaves with replacement (training part only)',
                   '• SFFS criterion J(S) = macro-F1 of the out-of-fold predictions of subset S pooled over the three inner folds; add the best feature, then remove features while J improves (floating)'],
       'What the papers did':['• Ma et al. (2026): Rice blast; DT-EDNet and comparison networks with identical settings; model with the highest validation accuracy tested once.',
                              '• Tian et al. (2021): Rice leaf blast; LDA-, k-NN- and SVM-wrapped SFFS on leaf spectra. Lv et al. (2023): Southern corn leaf blight; SVM-wrapped SFFS.',
                              '• Chen et al. (2023); Mandal et al. (2023): Tobacco viruses: SVM and random forest on ASD leaf spectra (binary and six-grade models); rice blast: SVM, random forest, PLS and MARS on ASD spectra.',
                              '• Nguyen et al. (2023): Wheat yellow rust; class weights computed to offset the unequal number of samples in each disease status.',
                              '• Cuenca-Romero et al. (2024): Wheat yellow and brown rust; oversampling (SMOTE) compared when applied to the whole data set and to the training set only – only the latter keeps the test data real.',
                              '• Batista et al. (2004): Random oversampling performed as well as more complex oversampling methods on imbalanced data.',
                              '• Ojo and Zahid (2023): Plant disease images; class-weighted deep classifiers to counter class imbalance.',
                              '• Menon et al. (2013): Weighting the loss by the inverse class frequency is statistically consistent for balanced accuracy.',
                              '• Forman and Scholz (2010): Averaging F1 over folds is biased when folds are small or unbalanced; pooling the fold predictions before computing F1 is not.',
                              '• Cawley and Talbot (2010): Choosing a model with the data used to report its performance makes that performance optimistic.'],
       'How it was done with my data':[f'• ML: 8 model × task runs (SVM, RF, k-NN, PLS-DA × tasks A, B); SFFS kept {min(len(o["sub"]) for o in ml.values())}–{max(len(o["sub"]) for o in ml.values())} of the 15–16 DSF features (each run in the table below).',
                                       f'• Class weights (1571 training leaves): Task A healthy {wA[0]:.2f}, diseased {wA[1]:.2f}; Task B grade 0 {wB[0]:.2f} … grade 9 {wB[5]:.2f}.',
                                       f'• Networks: {sum(1 for v in nn.values() if v)} runs (DNN-F1, DT-EDNet and three image networks for A and B); early stopping chose epochs {min(v["best_epoch"] for v in nn.values() if v)}–{max(v["best_epoch"] for v in nn.values() if v)}.'],
       'Result':[f'• Best inner score: Task A {best_inner["A"][1]} ({best_inner["A"][0]:.3f} macro-F1), Task B {best_inner["B"][1]} ({best_inner["B"][0]:.3f}); these are the models reported as best in L7.']+
                ([f'• SFFS stability – features chosen in ≥ 90% of the repeated divisions: '+'; '.join(f'{t} ({st[t]["model"]}): '+', '.join(c for c,v in sorted(st[t]['freq'].items(),key=lambda z:-z[1]) if v>=0.9) for t in 'AB' if st[t])+'.'] if any(st.values()) else [])+
                ['• Test results in Step L7.'],
       'Output → next step':'Fitted models (folder models: .joblib for ML, .pt for networks) and test predictions → L7.',
       'Notes and alternatives':['SFFS stability for the best ML model of each task: SFFS repeated over 50 random GroupKFold(3) divisions (SVM, k-NN, PLS) or 20 divisions with 100 trees (RF); methodology: 100 (run time, DEV-4).',
                                 'The GroupKFold(3) folds of L2 were kept: every grade occurs in every fold and the pooled out-of-fold score does not depend on fold size, so stratified grouped folds would only have changed the folds already used in L5.2.',
                                 'The 4 × 4 pseudo-image is smaller than the input the image networks were designed for; it is enlarged to 32 × 32 (DEV-6).'],
       'Interview question':'Why choose the best model by the inner score and not by the test score? → Choosing on the test leaves would make the reported test result optimistic (Cawley and Talbot, 2010); the test leaves only report how well the chosen model works on new plots.',
       'References':'Ma et al. (2026); Tian et al. (2021); Lv et al. (2023); Chen et al. (2023); Mandal et al. (2023); Nguyen et al. (2023); Cuenca-Romero et al. (2024); Batista et al. (2004); Ojo and Zahid (2023); Menon et al. (2013); Forman and Scholz (2010); Cawley and Talbot (2010); Pudil et al. (1994); Cortes and Vapnik (1995); Breiman (2001); Wold et al. (2001); Barker and Rayens (2003); He et al. (2016); Tan and Le (2019); Woo et al. (2023); Loshchilov and Hutter (2019)'}
    mlrows=[[t,('PLS-DA' if m=='PLS' else m),len(res.DSF[t]),len(o['sub']),', '.join(o['sub']),f3(o['sffs_cv']),pfmt(o['grid_best']),f3(o['grid_cv'])] for (t,m),o in ml.items()]
    imb=[['SVM','class_weight = balanced (w_c = N/(K·n_c)) in the hinge loss','A, B','Menon et al. (2013); Nguyen et al. (2023)'],
         ['Random forest','class_weight = balanced in the Gini criterion of every tree','A, B','Menon et al. (2013); Nguyen et al. (2023)'],
         ['k-NN','random oversampling of the training part (after the scaler)','A, B','Batista et al. (2004); Cuenca-Romero et al. (2024)'],
         ['PLS-DA','random oversampling of the training part (after the scaler)','A, B','Batista et al. (2004); Cuenca-Romero et al. (2024)'],
         ['Networks','class-weighted cross-entropy; epoch chosen by validation macro-F1','A, B','Ojo and Zahid (2023); Nguyen et al. (2023)'],
         ['SFFS and grid search','pooled out-of-fold macro-F1 as the criterion','A, B','Forman and Scholz (2010)'],
         ['Choice of the best model','highest inner score; test leaves not used','A, B','Cawley and Talbot (2010)']]
    cw=[['A','healthy',nA[0],f'{wA[0]:.3f}',fA[0],f'{fwA[0]:.3f}'],['A','diseased',nA[1],f'{wA[1]:.3f}',fA[1],f'{fwA[1]:.3f}']]+[['B',f'grade {g}',nB[i],f'{wB[i]:.3f}',fB[i],f'{fwB[i]:.3f}'] for i,g in enumerate(res.G)]
    nnrows=[]
    for (t,m),o in nn.items():
        if not o: continue
        hh=dict((int(e),(s,oa)) for e,s,oa in o['hist']); be=o['best_epoch']
        nnrows.append([t,m,o['epochs_run'],be,f'{o["best_val"]:.3f}',f'{hh[be][1]:.3f}',int(o['seconds'])])
    els=[r.P(intro),r.CAP('Table 70.','Step card of Step L6 – Leaf models: machine learning and networks with class-imbalance handling.'),r.CARD('Step L6 – Leaf models: machine learning and networks with class-imbalance handling',card_rows(d)),r.H('Results',2),
         r.CAP('Table 71.','How the unequal class sizes are handled in each model, with the papers that support it.'),r.TBL(['Model / step','Handling','Tasks','Reference'],imb,[1.6,4,0.8,2.6],bold_first_col=True),
         r.CAP('Table 72.','Leaves and class weights per class: 1571 training leaves (SVM, RF) and 1045 network-fitting leaves (networks); w_c = N/(K·n_c).'),
         r.TBL(['Task','Class','Training leaves','Weight (ML)','Fitting leaves','Weight (networks)'],cw),
         r.CAP('Table 73.','ML models: SFFS features, pooled out-of-fold macro-F1 and best grid settings.'),
         r.TBL(['Task','Model','DSF','SFFS n','Features selected by SFFS','SFFS score','Best grid setting','Score after grid'],mlrows,[0.5,1.1,0.5,0.6,4.2,0.8,1.8,0.8]),
         r.FIG(FIG+'L6_sffs_A.png','SFFS A'),r.CAP('Figure 80.','SFFS path, Task A: pooled out-of-fold macro-F1 by number of features '+CH('c31a','L6'),fig=True),
         r.FIG(FIG+'L6_sffs_B.png','SFFS B'),r.CAP('Figure 81.','SFFS path, Task B: pooled out-of-fold macro-F1 by number of features '+CH('c31b','L6'),fig=True),
         r.CAP('Table 74.','Networks: epochs run, best epoch, best validation macro-F1 and validation OA at that epoch.'),
         r.TBL(['Task','Network','Epochs run','Best epoch','Best validation score','Validation OA','Seconds'],nnrows,[0.6,1.8,1,1,1.6,1.2,0.9]),
         r.FIG(FIG+'L6_nets_A.png','nets A'),r.CAP('Figure 83.','Network validation macro-F1 by epoch, Task A '+CH('c32a','L6'),fig=True),
         r.FIG(FIG+'L6_nets_B.png','nets B'),r.CAP('Figure 84.','Network validation macro-F1 by epoch, Task B '+CH('c32b','L6'),fig=True)]
    if any(st.values()):
        feats=sorted(set(c for t in 'AB' if st[t] for c in res.DSF[t]),key=lambda c:-max(st[t]['freq'].get(c,0) for t in 'AB' if st[t]))
        hdr=['Feature']+[f'Task {t} ({st[t]["model"]}, {st[t]["N"]} divisions)' for t in 'AB' if st[t]]
        rows=[[c]+[(f'{st[t]["freq"][c]:.2f}' if c in st[t]['freq'] else 'not in DSF') for t in 'AB' if st[t]] for c in feats]
        els+=[r.CAP('Table 75.','SFFS stability of the best ML model of each task: selection frequency of every DSF feature over repeated random GroupKFold(3) divisions of the training plots.'),r.TBL(hdr,rows,bold_first_col=True)]
        for t,c in zip('AB',('c40a','c40b')):
            if st[t]: els+=[r.FIG(FIG+f'L6_stab_{t}.png',f'stability {t}'),r.CAP('Figure 86.',f'SFFS stability, Task {t} ({st[t]["model"]}): selection frequency over {st[t]["N"]} random divisions (dashed line = 0.9) '+CH(c,'L6'),fig=True)]
    r.after(h,els)

def l7(r):
    h=r.find('17. Step L7'); nxt=r.find('18. Step L8'); r.delete_between(h.getnext(),nxt)
    E=res.ev(); TA,TB=E['A']['table'],E['B']['table']; bA,bB=E['A']['best'],E['B']['best']
    def top(T,k,asc=False):
        s=T[~T.index.str.startswith('Baseline')][k]; return (s.idxmin() if asc else s.idxmax()), (s.min() if asc else s.max())
    baseA=[i for i in TA.index if i.startswith('Baseline')][0]; baseB=[i for i in TB.index if i.startswith('Baseline')][0]
    ls=E['A']['lowsev'].set_index('model')
    intro=('Metrics on the 684 test leaves (15 plots), computed once for every L6 model: overall accuracy (OA), balanced accuracy (BA), macro-F1, Matthews correlation coefficient (MCC), kappa, sensitivity, specificity and AUC (Task A); '
           'the same class metrics plus quadratic weighted kappa (QWK), within-one-grade accuracy, MAE and macro-averaged MAE (Task B); each compared with a majority-class baseline.')
    d={'Concept (what)':intro,
       'Why (justification)':'Shows how well each model works on leaves of new plots. With unequal classes OA alone is misleading (always predicting "diseased" gives OA 0.75 on these test leaves); BA, macro-F1 and MCC weight every class, and ordered grades need metrics that credit near misses.',
       'Position in the analysis':'After L6; the only use of the 684 test leaves. The model reported as best was fixed in L6 by its inner score.',
       'Samples used':'684 test leaves (15 plots): 126 from the fungicide block and 558 unsprayed.',
       'Input data (values used)':'Test leaves (684, 15 plots): the DSF of each task, predicted once by every fitted L6 model; observed grades.',
       'Settings':['Tasks A, B: confusion matrix, OA, BA, macro-F1, MCC (multiclass form for Task B), kappa, per-class precision/recall/F1; Task A also sensitivity, specificity and AUC; Task B also within-one-grade accuracy, QWK, MAE and macro-averaged MAE (in grade classes).',
                   'Baseline: the training majority class (A: "diseased"; B: grade 0).',
                   '95% CI of the main metric (macro-F1) by resampling whole test plots 2000 times; results of the chosen model by leaf position, stage, date, variety and spray block; low-severity check; inner estimate vs test result.'],
       'Normalisation / scaling':'The test leaves are scaled with the constants of each fitted model (SVM, k-NN, PLS-DA pipelines: 1571 training leaves; networks: 1045 fitting leaves; RF: none); they never enter any constant.',
       'Formulas':['• OA = Σ n_ii / N; BA = mean over classes of recall_i; macro-F1 = mean F1_i, F1_i = 2P_iR_i / (P_i + R_i)',
                   '• MCC (2 classes) = (TP·TN − FP·FN) / √((TP+FP)(TP+FN)(TN+FP)(TN+FN)); K classes: R_K = (c·s − Σ p_k t_k) / √((s² − Σ p_k²)(s² − Σ t_k²)), c = correct, s = leaves, p_k, t_k = predicted and true counts of class k',
                   '• κ = (p_o − p_e) / (1 − p_e); QWK = 1 − Σ w_ij O_ij / Σ w_ij E_ij, w_ij = (i − j)² / (K − 1)²; within one grade = share with |predicted class − observed class| ≤ 1',
                   '• MAE = mean |ŷ − y|; macro-averaged MAE = mean over classes of the MAE within each class'],
       'What the papers did':['• Ma et al. (2026): Rice blast; OA, kappa, macro recall, macro-F1 and per-class scores.',
                              '• Lv et al. (2023): Southern corn leaf blight; overall accuracy and macro-F1 for asymptomatic detection, symptomatic detection and severity classes.',
                              '• Cross et al. (2024): Wheat stripe rust; exact and within-one-class accuracy of severity classes.',
                              '• Brodersen et al. (2010): Balanced accuracy (mean recall of the classes) avoids the optimism of accuracy on imbalanced data.',
                              '• Chicco and Jurman (2020): MCC is high only when all four cells of the confusion matrix are good, unlike accuracy and F1. Gorodkin (2004): the K-category correlation coefficient R_K (multiclass MCC).',
                              '• Baccianella et al. (2009): Macro-averaged MAE for ordinal classes, robust to imbalanced class sizes.',
                              '• Cohen (1968): Weighted kappa for ordered classes. Byrt et al. (1993): kappa depends on class prevalence.'],
       'How it was done with my data':['• Computed every metric once for the models of each task; the chosen model of each task (L6) is marked; Excel formulas in sheet L7_Formulas recompute the main metrics from the predictions (cross-check).'],
       'Result':[f'• Task A, chosen model {bA}: macro-F1 {TA.loc[bA,"macro_F1"]:.3f} (95% CI {TA.loc[bA,"CI_low"]:.3f}–{TA.loc[bA,"CI_high"]:.3f}), BA {TA.loc[bA,"BA"]:.3f}, MCC {TA.loc[bA,"MCC"]:.3f}, sensitivity {TA.loc[bA,"sensitivity"]:.3f}, specificity {TA.loc[bA,"specificity"]:.3f}, AUC {TA.loc[bA,"AUC"]:.3f}; baseline macro-F1 {TA.loc[baseA,"macro_F1"]:.3f}, BA 0.500, MCC 0.',
                 f'• Task B, chosen model {bB}: macro-F1 {TB.loc[bB,"macro_F1"]:.3f} (CI {TB.loc[bB,"CI_low"]:.3f}–{TB.loc[bB,"CI_high"]:.3f}), BA {TB.loc[bB,"BA"]:.3f}, MCC {TB.loc[bB,"MCC"]:.3f}, within one grade {TB.loc[bB,"within1"]:.3f}, QWK {TB.loc[bB,"QWK"]:.3f}, macro-averaged MAE {TB.loc[bB,"AMAE"]:.2f} grade classes; baseline macro-F1 {TB.loc[baseB,"macro_F1"]:.3f}.',
                 f'• Highest test values (for comparison only, not used to choose): Task A macro-F1 {top(TA,"macro_F1")[1]:.3f} ({top(TA,"macro_F1")[0]}); Task B {top(TB,"macro_F1")[1]:.3f} ({top(TB,"macro_F1")[0]}).',
                 f'• Low severity: {ls.loc[bA,"value"]*100:.0f}% of the {int(ls.loc[bA,"n"])} grade-1 test leaves were detected as diseased by {bA}.'],
       'Output → next step':'Metric tables with 95% CIs, baselines and strata → conclusions.',
       'Notes and alternatives':'Kappa depends on class prevalence (Byrt et al., 1993), so it is reported next to BA and MCC. Exact grades overlap (L5.6, L5.7), so within-one-grade accuracy, QWK and macro-averaged MAE are reported with macro-F1 (Cross et al., 2024).',
       'Interview question':'Why balanced accuracy and MCC? → With 75% diseased test leaves a model that always says "diseased" reaches OA 0.75 but BA 0.50 and MCC 0; BA and MCC expose such a model, OA does not (Brodersen et al., 2010; Chicco and Jurman, 2020).',
       'References':'Ma et al. (2026); Lv et al. (2023); Cross et al. (2024); Brodersen et al. (2010); Chicco and Jurman (2020); Gorodkin (2004); Baccianella et al. (2009); Cohen (1960); Cohen (1968); Byrt et al. (1993); Sokolova and Lapalme (2009); Efron and Tibshirani (1993); Cawley and Talbot (2010)'}
    def nm(m,b): return m+(' ★' if m==b else '')
    def inn(T,m,t): v=T.loc[m,'inner']; return '—' if v!=v else f'{v:.3f}'
    ra=[[nm(m,bA),TA.loc[m,'family'],inn(TA,m,'A'),f3(TA.loc[m,'OA']),f3(TA.loc[m,'BA']),f'{TA.loc[m,"macro_F1"]:.3f} ({TA.loc[m,"CI_low"]:.3f}–{TA.loc[m,"CI_high"]:.3f})',f3(TA.loc[m,'MCC']),f3(TA.loc[m,'kappa']),f3(TA.loc[m,'sensitivity']),f3(TA.loc[m,'specificity']),f3(TA.loc[m,'AUC'])] for m in TA.index]
    rb=[[nm(m,bB),TB.loc[m,'family'],inn(TB,m,'B'),f3(TB.loc[m,'OA']),f3(TB.loc[m,'BA']),f'{TB.loc[m,"macro_F1"]:.3f} ({TB.loc[m,"CI_low"]:.3f}–{TB.loc[m,"CI_high"]:.3f})',f3(TB.loc[m,'MCC']),f3(TB.loc[m,'kappa']),f3(TB.loc[m,'QWK']),f3(TB.loc[m,'within1']),f3(TB.loc[m,'MAE'],2),f3(TB.loc[m,'AMAE'],2)] for m in TB.index]
    pg=[[nm(m,bB)]+[f3(TB.loc[m,f'F1_g{g}']) for g in res.G] for m in TB.index if not m.startswith('Baseline')]
    cmA=E['A']['cm'][bA]; cmB=E['B']['cm'][bB]
    it=E['A']['inner_test']; itB=E['B']['inner_test']
    itr=[[t,nm(row.model,E[t]['best']),row.inner_source,f'{row.inner_estimate:.3f}',f'{row.test:.3f}'] for t,X in (('A',it),('B',itB)) for row in X.itertuples()]
    lsr=[[t,row.model,row.check,row.n,f'{row.value:.3f}'] for t in 'AB' for row in E[t]['lowsev'].itertuples()]
    def strat(t):
        S=E[t]['strata']
        if t=='A': return ['Stratum','Level','n','healthy / diseased','OA','BA','sensitivity','specificity','macro-F1'],[[x.stratum,x.level,x.n,f'{x.n_healthy} / {x.n_diseased}',f3(x.OA),f3(x.BA),(f3(x.sensitivity) if x.n_diseased else '—'),f3(x.specificity),f3(x.macro_F1)] for x in S.itertuples()]
        if t=='B': return ['Stratum','Level','n','grades present','OA','BA','macro-F1','within one'],[[x.stratum,x.level,x.n,x.grades_present,f3(x.OA),f3(x.BA),f3(x.macro_F1),f3(x.within1)] for x in S.itertuples()]
    W11=[1.6,0.5,0.6,0.6,0.6,1.5,0.6,0.6,0.7,0.7,0.6]
    els=[r.P(intro),r.CAP('Table 76.','Step card of Step L7 – Test metrics of the leaf models.'),r.CARD('Step L7 – Test metrics of the leaf models',card_rows(d)),r.H('Results',2),
         r.CAP('Table 77.','Test metrics, Task A – healthy vs diseased leaf (★ = model chosen by its inner score; inner = pooled out-of-fold or validation macro-F1; CI = 95% interval of macro-F1 over 2000 plot resamples).'),
         r.TBL(['Model','Family','Inner','OA','BA','macro-F1 (95% CI)','MCC','kappa','Sensitivity','Specificity','AUC'],ra,W11,bold_rows=[len(ra)-1]),
         r.FIG(FIG+'L7_main_A.png','main A'),r.CAP('Figure 90.','Test macro-F1 of every model with 95% plot-bootstrap CI, Task A '+CH('c33a','L7'),fig=True),
         r.FIG(FIG+'L7_A_metrics.png','A metrics'),r.CAP('Figure 91.','Task A: OA, balanced accuracy, sensitivity, specificity, MCC and AUC on the test leaves '+CH('c34','L7'),fig=True),
         r.FIG(FIG+'L7_A_roc.png','ROC',width_in=5.2),r.CAP('Figure 92.','ROC curves of the task-A models '+CH('c36','L7'),fig=True),
         r.CAP('Table 78.',f'Confusion matrix of the chosen task-A model ({bA}) on the 684 test leaves.'),
         r.TBL(['Observed \\ predicted','Healthy','Diseased'],[['Healthy',cmA[0,0],cmA[0,1]],['Diseased',cmA[1,0],cmA[1,1]]],bold_first_col=True),
         r.FIG(FIG+'L7_A_cm.png','CM A',width_in=4.2),r.CAP('Figure 93.',f'Confusion matrix, task A ({bA}); counts and share of the observed row.',fig=True),
         r.CAP('Table 79.','Test metrics, Task B – six leaf grades (MAE and macro-averaged MAE in grade classes; CI of macro-F1).'),
         r.TBL(['Model','Family','Inner','OA','BA','macro-F1 (95% CI)','MCC','kappa','QWK','Within one','MAE','Macro MAE'],rb,[1.6,0.5,0.6,0.6,0.6,1.5,0.6,0.6,0.6,0.6,0.5,0.6],bold_rows=[len(rb)-1]),
         r.FIG(FIG+'L7_main_B.png','main B'),r.CAP('Figure 94.','Test macro-F1 of every model with 95% plot-bootstrap CI, Task B '+CH('c33b','L7'),fig=True),
         r.FIG(FIG+'L7_B_metrics.png','B metrics'),r.CAP('Figure 95.','Task B: OA, balanced accuracy, macro-F1, MCC, QWK and within-one-grade accuracy '+CH('c35b','L7'),fig=True),
         r.CAP('Table 80.','Task B: F1 of each grade for every model.'),r.TBL(['Model']+[f'Grade {g}' for g in res.G],pg,bold_first_col=True),
         r.FIG(FIG+'L7_B_pergrade.png','B per grade'),r.CAP('Figure 96.',f'Task B: precision, recall and F1 of each grade ({bB}) '+CH('c35','L7'),fig=True),
         r.CAP('Table 81.',f'Confusion matrix of the chosen task-B model ({bB}) on the test leaves (rows = observed grade).'),
         r.TBL(['Observed \\ predicted']+[f'G{g}' for g in res.G],[[f'Grade {g}']+list(cmB[i]) for i,g in enumerate(res.G)],bold_first_col=True),
         r.FIG(FIG+'L7_B_cm.png','CM B',width_in=5),r.CAP('Figure 97.',f'Confusion matrix, task B ({bB}); counts and share of the observed row.',fig=True),
         r.CAP('Table 84.','Inner (training-only) estimate and test macro-F1 of every model.'),
         r.TBL(['Task','Model','Inner estimate from','Inner','Test'],itr,[0.5,1.7,3.6,0.8,0.8]),
         r.CAP('Table 85.','Low-severity check: grade-1 test leaves detected as diseased (Task A) and given grade 1 or any grade > 0 (Task B).'),
         r.TBL(['Task','Model','Check','Leaves','Value'],lsr,[0.5,1.6,4,0.7,0.7]),
         r.FIG(FIG+'L7_lowsev.png','low severity'),r.CAP('Figure 100.','Low-severity check: share of grade-1 test leaves detected as diseased (task A); diamonds = sensitivity on all diseased test leaves '+CH('c39','L7'),fig=True)]
    for t,c in zip('AB',('c38a','c38b')):
        hd,rows=strat(t)
        els+=[r.CAP('Table 86.',f'Task {t}: chosen model ({E[t]["best"]}) by leaf position, growth stage, date, variety and spray block.'),r.TBL(hd,rows),
              r.FIG(FIG+f'L7_strata_{t}.png',f'strata {t}'),r.CAP('Figure 101.',f'{"Balanced accuracy" if t=="A" else "macro-F1"} of the chosen model ({E[t]["best"]}) within each stratum, Task {t} '+CH(c,'L7'),fig=True)]
    r.after(h,els)
