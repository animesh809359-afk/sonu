"""Independent recomputation of the key re-analysis results by a different route."""
import numpy as np, pandas as pd, pickle, glob, joblib, os
from sklearn.metrics import f1_score, matthews_corrcoef, cohen_kappa_score, r2_score
import res
from common import FEAT, LEAF, TR, TE, target, ros, FOLD
rows=[]
def chk(name,value,expected,tol,ok=None):
    if ok is None: ok=abs(value-expected)<=tol
    rows.append(dict(check=name,value=value,expected=expected,tolerance=tol,result='PASS' if ok else 'FAIL'))
# L2
tr_plots=set(LEAF['plot'][TR]); te_plots=set(LEAF['plot'][TE]); chk('L2 plots with leaves in both training and test',len(tr_plots&te_plots),0,0)
# L5.4
W=pd.read_excel(os.environ.get('STEPS_XLSX','/tmp/claude-0/s/456182216175/scratchpad/meth/steps.xlsx'),'L5.4',header=None)
kept=W.iloc[29:121,0:5]; kept.columns=['task','rank','feature','rel','rem']; kept=kept.dropna(subset=['feature'])
rel=W.iloc[123:214,0:4]; rel.columns=['task','feature','weight','r']; rel=rel.dropna(subset=['feature']); rel['weight']=rel.weight.astype(float)
for t in 'AB':
    k=set(kept[kept.task==t].feature); n=len(k); top=rel[rel.task==t].sort_values('weight',ascending=False).feature.tolist()[:int(round(0.1*n))]
    chk(f'L5.4 task {t}: VI ⊂ kept features (missing)',len(set(res.VI[t])-k),0,0)
    chk(f'L5.4 task {t}: VI = top 10% of ReliefF (0.1 × {n} kept = {0.1*n:.1f} → {len(top)}, nearest whole number) (differences)',len(set(top)^set(res.VI[t])),0,0)
# L5.5 VIF by least squares
OW=[c for c in FEAT.columns if c.startswith('FD')]
for t in 'AB':
    X=FEAT.loc[TR,res.DSF[t]].values.astype(float); X=(X-X.mean(0))/X.std(0); v=[]
    for j in range(X.shape[1]):
        A=np.c_[np.ones(len(X)),np.delete(X,j,1)]; b=np.linalg.lstsq(A,X[:,j],rcond=None)[0]; r2=1-np.sum((X[:,j]-A@b)**2)/np.sum((X[:,j]-X[:,j].mean())**2); v.append(1/(1-r2))
    chk(f'L5.5 task {t}: largest VIF of the DSF < 10 (least squares)',max(v),10,0,ok=max(v)<10)
    chk(f'L5.5 task {t}: VIF by least squares vs inverse correlation (max |difference|)',max(abs(a-res.V[t]['vif'][c]) for a,c in zip(v,res.DSF[t])),0,1e-6)
    chk(f'L5.5 task {t}: DSF ⊂ OW ∪ VI (features outside)',len(set(res.DSF[t])-set(OW)-set(res.VI[t])),0,0)
# L5.6 JM with det/inv
def jm(A,B):
    m=A.mean(0)-B.mean(0); S1=np.cov(A,rowvar=False); S2=np.cov(B,rowvar=False); S=(S1+S2)/2
    Bh=m@np.linalg.inv(S)@m/8+0.5*np.log(np.linalg.det(S)/np.sqrt(np.linalg.det(S1)*np.linalg.det(S2))); return 2*(1-np.exp(-Bh))
g=LEAF.grade.values[TR]
X=FEAT.loc[TR,res.DSF['B']].values.astype(float); X=(X-X.mean(0))/X.std(0,ddof=1)
for a,b,i,j in ((0,9,0,5),(0,1,0,1),(3,5,2,3)): chk(f'L5.6 JM grade {a} vs {b} recomputed (|difference|)',abs(jm(X[g==a],X[g==b])-res.JM[i,j]),0,1e-6)
X=FEAT.loc[TR,res.DSF['A']].values.astype(float); X=(X-X.mean(0))/X.std(0,ddof=1)
chk('L5.6 JM healthy vs diseased recomputed (|difference|)',abs(jm(X[g==0],X[g>0])-res.JMA['healthy vs diseased']['JM']),0,1e-6)
# L5.7
R=res.D['r5'].iloc[:,2:].values.astype(float); rng=np.random.RandomState(1); I=rng.randint(0,len(R),300); J=rng.randint(0,len(R),300)
sam=np.array([np.arccos(np.clip(R[i]@R[j]/np.sqrt((R[i]@R[i])*(R[j]@R[j])),-1,1)) for i,j in zip(I,J)])
chk('L5.7 SAM of 300 random leaf pairs recomputed (max |difference|, rad)',np.abs(sam-res.SEP['SAM'][I,J]).max(),0,1e-3)
chk('L5.7 cosine matrix symmetric, diagonal = 1 (max |difference|)',max(np.abs(np.diag(res.SEP['COS'])-1).max(),np.abs(res.SEP['COS'][:50,:50]-res.SEP['COS'][:50,:50].T).max()),0,1e-5)
Z=(R-R.mean(0))/R.std(0,ddof=1); sv=np.linalg.svd(Z,compute_uv=False); evs=sv**2/np.sum(sv**2)*100
chk('L5.7 PCA variance by SVD vs eigen-decomposition (max |difference| %)',np.abs(evs[:10]-res.SEP['ev'][:10]).max(),0,1e-6)
# L6
for t in 'AB':
    n,w=res.class_w(t,'train'); chk(f'L6 task {t}: Σ n_c · w_c = N (class weights)',float((n*w).sum()),float(n.sum()),1e-9)
y=target('B')[TR]; Xs=np.arange(len(y)).reshape(-1,1); Xr,yr=ros(Xs,y)
chk('L6 oversampling: equal class counts after ROS (max − min)',np.bincount(yr).max()-np.bincount(yr).min(),0,0)
chk('L6 oversampling draws only leaves of the training part (outside)',len(set(Xr.ravel())-set(Xs.ravel())),0,0)
oo=[]
for t in 'AB':
    for m in res.ML:
        o=res.mlres(t,m)
        if not o: continue
        yy=target(t)[TR]; sc=f1_score(yy,o['oof'],average='macro') if t!='C' else -np.sqrt(np.mean((yy-o['oof'])**2)); oo.append(abs(sc-o['grid_cv']))
chk(f'L6 pooled out-of-fold score (macro-F1 or −RMSE) of {len(oo)} ML models recomputed from the saved predictions (max |difference|)',max(oo),0,1e-9)
dd=[]
for f in sorted(glob.glob('models/ml_*.joblib')):
    mm=joblib.load(f)
    if mm['scaler'] is not None: dd.append(np.abs(mm['scaler'].mean_-FEAT.loc[TR,mm['features']].values.astype(float).mean(0)).max())
chk(f'L6 scalers of {len(dd)} ML model files: mean = mean of the 1571 real training leaves, not of the oversampled set (max |difference|)',max(dd),0,1e-9)
import predict
dm=[];dn=[]
for f in sorted(glob.glob('models/*.joblib'))+sorted(glob.glob('models/*.pt')):
    n=os.path.basename(f).rsplit('.',1)[0]; o=pickle.load(open('out/'+n+'.pkl','rb'))
    _,p,_,_=predict.predict(f,FEAT.loc[TE],clip=False); d=float(np.abs(np.asarray(p,float)-np.asarray(o['test_pred'],float)).max())
    (dn if f.endswith('.pt') else dm).append(d)
chk(f'{len(dm)} ML model files (.joblib) reproduce the reported test predictions through predict.py (max |difference|)',max(dm),0,1e-9)
if dn: chk(f'{len(dn)} network files (.pt) reproduce the reported test classes / values through predict.py (max |difference|)',max(dn),0,1e-4)
# L7
E=res.ev()
for t in 'AB':
    T=E[t]['table']; y=E[t]['y']; dmax=0
    for m,o in E[t]['R'].items():
        p=o['pred']
        if t=='C': dmax=max(dmax,abs(1-np.sum((y-p)**2)/np.sum((y-y.mean())**2)-T.loc[m,'R2']))
        else:
            K=2 if t=='A' else 6; cm=np.zeros((K,K))
            for a,b in zip(y,p): cm[a,b]+=1
            P=np.diag(cm)/np.maximum(cm.sum(0),1); Rc=np.diag(cm)/cm.sum(1); F=np.where(P+Rc>0,2*P*Rc/np.maximum(P+Rc,1e-12),0)
            c=np.trace(cm); s=cm.sum(); pk=cm.sum(0); tk=cm.sum(1); mcc=(c*s-pk@tk)/np.sqrt((s**2-pk@pk)*(s**2-tk@tk))
            dmax=max(dmax,abs(F.mean()-T.loc[m,'macro_F1']),abs(Rc.mean()-T.loc[m,'BA']),abs(mcc-T.loc[m,'MCC']))
    chk(f'L7 task {t}: main metrics recomputed from the confusion matrix / residuals (max |difference|)',dmax,0,1e-9)
    k='R2' if t=='C' else 'macro_F1'; inside=all(T.loc[m,'CI_low']-1e-12<=T.loc[m,k]<=T.loc[m,'CI_high']+1e-12 for m in T.index)
    chk(f'L7 task {t}: every point estimate inside its plot-bootstrap 95% CI',int(not inside),0,0)
    chk(f'L7 task {t}: test leaves per model',min(len(o['pred']) for o in E[t]['R'].values()),684,0)
pd.DataFrame(rows).to_csv('out/verify_v3.csv',index=False); print(pd.DataFrame(rows).to_string())
