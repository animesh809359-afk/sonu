import pickle, glob, numpy as np, pandas as pd
from sklearn.metrics import (f1_score, balanced_accuracy_score, matthews_corrcoef, cohen_kappa_score, roc_auc_score,
                             recall_score, precision_score, confusion_matrix, r2_score)
from common import LEAF, TR, TE, target, GR
MODELS=['SVM','RF','k-NN','PLS','DNN-F1','DT-EDNet','EfficientNet-B0','ResNet18','ConvNeXt V2-Atto']
lt=LEAF[TE].reset_index(drop=True); assert (LEAF.nn_part.values=='test').tolist()==TE.tolist()
plots=lt['plot'].values; up=np.unique(plots)
def load(task):
    R={}
    for m in MODELS:
        for pre in ('ml','nn'):
            f=f'out/{pre}_{task}_{m}.pkl'
            if glob.glob(f):
                o=pickle.load(open(f,'rb')); R[m]=dict(pred=np.asarray(o['test_pred']),score=o.get('test_score'),
                    inner=(o['grid_cv'] if pre=='ml' else o['best_val']),kind=pre)
    return R
def mA(y,p,s=None):
    d=dict(OA=(y==p).mean(),BA=balanced_accuracy_score(y,p),macro_F1=f1_score(y,p,average='macro'),MCC=matthews_corrcoef(y,p),
           kappa=cohen_kappa_score(y,p),sensitivity=recall_score(y,p,pos_label=1,zero_division=0),specificity=recall_score(y,p,pos_label=0,zero_division=0))
    d['AUC']=roc_auc_score(y,s) if s is not None and len(np.unique(y))==2 else np.nan
    return d
def amae(y,p):
    return np.mean([np.abs(p[y==c]-c).mean() for c in np.unique(y)])
def mB(y,p):
    return dict(OA=(y==p).mean(),BA=balanced_accuracy_score(y,p),macro_F1=f1_score(y,p,average='macro'),MCC=matthews_corrcoef(y,p),
                kappa=cohen_kappa_score(y,p),QWK=cohen_kappa_score(y,p,weights='quadratic'),within1=(np.abs(y-p)<=1).mean(),
                MAE=np.abs(y-p).mean(),AMAE=amae(y,p))
def mC(y,p):
    rmse=np.sqrt(np.mean((y-p)**2))
    return dict(R2=r2_score(y,p),RMSE=rmse,MAE=np.abs(y-p).mean(),AMAE=amae(y,p),RPD=y.std(ddof=1)/rmse,bias=(p-y).mean(),r=np.corrcoef(y,p)[0,1])
def boot(y,p,f,B=2000):
    rng=np.random.RandomState(42); idx={q:np.where(plots==q)[0] for q in up}; v=[]
    for _ in range(B):
        ii=np.concatenate([idx[q] for q in rng.choice(up,len(up),replace=True)]); v.append(f(y[ii],p[ii]))
    return np.percentile(v,[2.5,97.5])
out={}
for task in 'ABC':
    R=load(task); yall=target(task); y=yall[TE]; ytr=yall[TR]; rows=[]
    if task=='A': base=np.full(len(y),np.bincount(ytr).argmax()); bname='Baseline: always "diseased" (training majority)'
    elif task=='B': base=np.full(len(y),np.bincount(ytr).argmax()); bname='Baseline: always grade 0 (training majority)'
    else: base=np.full(len(y),ytr.mean()); bname='Baseline: training mean grade (%.2f)'%ytr.mean()
    for m,o in list(R.items())+[(bname,dict(pred=base,score=(np.full(len(y),0.5) if task=='A' else None),inner=np.nan,kind='base'))]:
        p=o['pred']
        if task=='A': d=mA(y,p,o['score']); ci=boot(y,p,lambda a,b:f1_score(a,b,average='macro'))
        elif task=='B': d=mB(y,p.astype(int)); ci=boot(y,p.astype(int),lambda a,b:f1_score(a,b,average='macro'))
        else: d=mC(y,p); ci=boot(y,p,r2_score)
        d.update(model=m,inner=o['inner'],CI_low=ci[0],CI_high=ci[1]); rows.append(d)
    T=pd.DataFrame(rows).set_index('model'); out[task]=dict(table=T,R=R,y=y,base=base)
    print(task); print(T.round(3).to_string())
pickle.dump(out,open('out/eval.pkl','wb'))
