"""L7: test metrics of every leaf model (684 test leaves, 15 plots), computed once."""
import pickle, glob, numpy as np, pandas as pd
from sklearn.metrics import (f1_score, balanced_accuracy_score, matthews_corrcoef, cohen_kappa_score, roc_auc_score, roc_curve,
                             precision_recall_fscore_support, confusion_matrix, r2_score)
from common import LEAF, TR, TE, target, GR
ML=['SVM','RF','k-NN','PLS']; NN=['DNN-F1','DT-EDNet','EfficientNet-B0','ResNet18','ConvNeXt V2-Atto']
lt=LEAF[TE].reset_index(drop=True); plots=lt['plot'].values; up=np.unique(plots)
def load(task):
    R={}
    for m in ML+NN:
        pre='ml' if m in ML else 'nn'; f=f'out/{pre}_{task}_{m}.pkl'
        if glob.glob(f):
            o=pickle.load(open(f,'rb')); p=np.asarray(o['test_pred'],float)
            if task=='C': p=np.clip(p,0,9)                          # DEV-6: predictions limited to the 0-9 scale
            R[m]=dict(pred=p if task=='C' else p.astype(int),score=o.get('test_score'),
                      inner=(o['grid_cv'] if pre=='ml' else o['best_val']),family=('ML' if pre=='ml' else 'DL'),
                      inner_kind=('pooled out-of-fold, 3 inner folds (1571 training leaves)' if pre=='ml' else 'validation leaves (526, 11 plots)'))
    return R
def amae(y,p): return np.mean([np.abs(p[y==c]-c).mean() for c in np.unique(y)])
def mA(y,p,s):
    P,Rc,F,_=precision_recall_fscore_support(y,p,labels=[0,1],zero_division=0)
    return dict(OA=(y==p).mean(),BA=balanced_accuracy_score(y,p),macro_F1=F.mean(),MCC=matthews_corrcoef(y,p),kappa=cohen_kappa_score(y,p),
                sensitivity=Rc[1],specificity=Rc[0],precision_diseased=P[1],precision_healthy=P[0],F1_healthy=F[0],F1_diseased=F[1],
                AUC=(roc_auc_score(y,s) if s is not None else np.nan))
def mB(y,p):
    P,Rc,F,_=precision_recall_fscore_support(y,p,labels=range(6),zero_division=0)
    d=dict(OA=(y==p).mean(),BA=balanced_accuracy_score(y,p),macro_F1=F.mean(),MCC=matthews_corrcoef(y,p),kappa=cohen_kappa_score(y,p),
           QWK=cohen_kappa_score(y,p,weights='quadratic'),within1=(np.abs(y-p)<=1).mean(),MAE=np.abs(y-p).mean(),AMAE=amae(y,p))
    for i,gg in enumerate(GR): d[f'F1_g{gg}']=F[i]
    return d
def mC(y,p):
    rmse=np.sqrt(np.mean((y-p)**2))
    return dict(R2=r2_score(y,p),RMSE=rmse,MAE=np.abs(y-p).mean(),AMAE=amae(y,p),RPD=y.std(ddof=1)/rmse,bias=(p-y).mean(),r=np.corrcoef(y,p)[0,1])
MAIN={'A':('macro_F1',lambda a,b:f1_score(a,b,average='macro')),'B':('macro_F1',lambda a,b:f1_score(a,b,average='macro',labels=range(6),zero_division=0)),'C':('R2',r2_score)}
def boot(y,p,f,B=2000):
    rng=np.random.RandomState(42); idx={q:np.where(plots==q)[0] for q in up}; v=[]
    for _ in range(B):
        ii=np.concatenate([idx[q] for q in rng.choice(up,len(up),replace=True)]); v.append(f(y[ii],p[ii]))
    return np.percentile(v,[2.5,97.5])
def metrics(task,y,p,s=None): return mA(y,p,s) if task=='A' else (mB(y,p) if task=='B' else mC(y,p))
STRATA=[('Leaf position','leaf',['L3','L5','LL']),('Stage','stage',['Vegetative','Flowering','Pod formation']),
        ('Date','date',sorted(lt.date.astype(str).unique())),('Variety','variety',['V1','V2','V3']),('Spray','spray',['Unsprayed','Fungicide (block C)'])]
lt['spray']=np.where(lt.unsprayed.values==1,'Unsprayed','Fungicide (block C)'); lt['date']=lt.date.astype(str)
out={}
for task in 'AB':
    R=load(task); yall=target(task); y=yall[TE]; ytr=yall[TR]; rows=[]
    if task=='C': base=np.full(len(y),ytr.mean()); bname='Baseline: training mean grade (%.2f)'%ytr.mean(); bs=None
    else:
        base=np.full(len(y),np.bincount(ytr).argmax()); bs=(np.full(len(y),0.5) if task=='A' else None)
        bname='Baseline: always "diseased" (training majority)' if task=='A' else 'Baseline: always grade 0 (training majority)'
    for m,o in list(R.items())+[(bname,dict(pred=base,score=bs,inner=np.nan,family='Baseline',inner_kind=''))]:
        d=metrics(task,y,o['pred'],o['score']); ci=boot(y,o['pred'],MAIN[task][1])
        d.update(model=m,family=o['family'],n=len(y),inner=o['inner'],CI_low=ci[0],CI_high=ci[1]); rows.append(d)
    T=pd.DataFrame(rows).set_index('model')
    models=[m for m in R]; best=max(models,key=lambda m:R[m]['inner'])
    res=dict(table=T,R=R,y=y,base=base,best=best,main=MAIN[task][0])
    # inner (training-only) score vs test score
    res['inner_test']=pd.DataFrame([dict(model=m,family=R[m]['family'],inner_estimate=R[m]['inner'],inner_source=R[m]['inner_kind'],
        test=(T.loc[m,'macro_F1'] if task!='C' else -T.loc[m,'RMSE'])) for m in models])
    if task!='C':
        K=2 if task=='A' else 6
        res['cm']={m:confusion_matrix(y,R[m]['pred'],labels=range(K)) for m in models}
        res['per_class']={m:pd.DataFrame(np.array(precision_recall_fscore_support(y,R[m]['pred'],labels=range(K),zero_division=0)).T,
                          columns=['precision','recall','F1','n'],index=(['healthy','diseased'] if task=='A' else [f'grade {g}' for g in GR])) for m in models}
    if task=='A':
        res['roc']={m:roc_curve(y,R[m]['score']) for m in models}
    if task=='C':
        res['by_grade']=pd.DataFrame([dict(grade=g,n=int((y==g).sum()),**{m:R[m]['pred'][y==g].mean() for m in models}) for g in GR])
    # low-severity check
    g=lt.grade.values; ls=[]
    for m in models:
        p=R[m]['pred']
        if task=='A': ls.append(dict(model=m,check='grade-1 leaves called diseased (recall)',n=int((g==1).sum()),value=(p[g==1]==1).mean()))
        if task=='B':
            ls.append(dict(model=m,check='grade-1 leaves given grade 1 (exact recall)',n=int((g==1).sum()),value=(p[g==1]==1).mean()))
            ls.append(dict(model=m,check='grade-1 leaves given any grade > 0',n=int((g==1).sum()),value=(p[g==1]>=1).mean()))
        if task=='C': ls.append(dict(model=m,check='RMSE of leaves with grade 0–1',n=int((g<=1).sum()),value=np.sqrt(np.mean((p[g<=1]-g[g<=1])**2))))
    res['lowsev']=pd.DataFrame(ls)
    # strata of the best model
    p=R[best]['pred']; s=R[best]['score']; st=[]
    for lab,col,levels in STRATA:
        for lv in levels:
            mk=(lt[col].astype(str).values==lv)
            if mk.sum()==0: continue
            yy,pp=y[mk],p[mk]; row=dict(stratum=lab,level=lv,n=int(mk.sum()))
            if task=='A':
                row.update(n_healthy=int((yy==0).sum()),n_diseased=int((yy==1).sum()),OA=(yy==pp).mean(),
                           sensitivity=((pp==1)&(yy==1)).sum()/max((yy==1).sum(),1),specificity=(((pp==0)&(yy==0)).sum()/(yy==0).sum() if (yy==0).sum() else np.nan),
                           BA=(balanced_accuracy_score(yy,pp) if len(np.unique(yy))>1 else np.nan),
                           macro_F1=(f1_score(yy,pp,average='macro') if len(np.unique(yy))>1 else np.nan))
            elif task=='B':
                row.update(grades_present=int(len(np.unique(yy))),OA=(yy==pp).mean(),BA=balanced_accuracy_score(yy,pp),
                           macro_F1=f1_score(yy,pp,average='macro',labels=np.unique(yy),zero_division=0),within1=(np.abs(yy-pp)<=1).mean())
            else:
                row.update(R2=(r2_score(yy,pp) if yy.std()>0 else np.nan),RMSE=np.sqrt(np.mean((yy-pp)**2)),MAE=np.abs(yy-pp).mean())
            st.append(row)
    res['strata']=pd.DataFrame(st)
    out[task]=res
    with pd.option_context('display.width',250,'display.max_columns',30):
        print('== Task',task,'best by inner score:',best); print(T.round(3).to_string())
pickle.dump(out,open('out/eval2.pkl','wb'))
