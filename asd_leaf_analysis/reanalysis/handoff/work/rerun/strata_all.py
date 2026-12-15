"""Step 7: performance of EVERY model within each stratum (leaf position, stage, date, variety).
Same definitions as evalm2.py (strata of the chosen model): Task A balanced accuracy (also sensitivity,
specificity, macro-F1); Task B macro-F1 over the grades present in the stratum (also BA, within one grade)."""
import pickle, numpy as np, pandas as pd
from sklearn.metrics import f1_score, balanced_accuracy_score
from common import LEAF, TE, target
E=pickle.load(open('out/eval2.pkl','rb'))
lt=LEAF[TE].reset_index(drop=True); lt['date']=lt.date.astype(str)
STRATA=[('Leaf','leaf',['L3','L5','LL']),('Stage','stage',['Vegetative','Flowering','Pod formation']),
        ('Date','date',sorted(lt.date.unique())),('Variety','variety',['V1','V2','V3'])]
out={}
for task in 'AB':
    R=E[task]['R']; y=np.asarray(E[task]['y']); rows=[]
    for m,o in R.items():
        p=np.asarray(o['pred'])
        for lab,col,levels in STRATA:
            for lv in levels:
                mk=(lt[col].astype(str).values==lv); yy,pp=y[mk],p[mk]
                r=dict(model=m,stratum=lab,level=lv,n=int(mk.sum()))
                if task=='A':
                    r.update(BA=balanced_accuracy_score(yy,pp),macro_F1=f1_score(yy,pp,average='macro'),
                             sensitivity=((pp==1)&(yy==1)).sum()/(yy==1).sum(),specificity=((pp==0)&(yy==0)).sum()/(yy==0).sum(),
                             n_healthy=int((yy==0).sum()),n_diseased=int((yy==1).sum()))
                else:
                    r.update(macro_F1=f1_score(yy,pp,average='macro',labels=np.unique(yy),zero_division=0),
                             BA=balanced_accuracy_score(yy,pp),within1=(np.abs(yy-pp)<=1).mean(),grades_present=int(len(np.unique(yy))))
                rows.append(r)
    out[task]=pd.DataFrame(rows)
pickle.dump(out,open('out/strata_all.pkl','wb'))
for task,col in [('A','BA'),('B','macro_F1')]:
    D=out[task]; D['lv']=D.stratum+': '+D.level
    W=D.pivot(index='lv',columns='model',values=col).loc[D.lv.unique()]
    with pd.option_context('display.width',250): print('== Task',task,col,'(chosen:',E[task]['best'],')'); print(W.round(3).to_string())
    print('overall test macro-F1:', E[task]['table']['macro_F1'].round(3).to_dict())
