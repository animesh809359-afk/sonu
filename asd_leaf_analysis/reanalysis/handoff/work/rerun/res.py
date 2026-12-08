"""All re-analysis results in one place (read by the report, workbook and deck builders)."""
import pickle, glob, numpy as np, pandas as pd, os
B=os.path.dirname(os.path.abspath(__file__))+'/'
ld=lambda f: pickle.load(open(B+f,'rb'))
D=ld('data.pkl'); LEAF=D['leaf']; FEAT=D['feat']
V=ld('vif3.pkl'); JM=ld('jm3.pkl'); JMA=ld('jmA.pkl'); SEP=ld('out/sep.pkl'); SEPD=ld('out/sep_date.pkl')
G=[0,1,3,5,7,9]; ML=['SVM','RF','k-NN','PLS']; NN=['DNN-F1','DT-EDNet','EfficientNet-B0','ResNet18','ConvNeXt V2-Atto']
NNT={'A':NN,'B':NN}
TASKS='AB'                      # Tasks A and B only (Task C, grade regression, not analysed)
VI={'A':['CR_lam_2100_2400','CR_lam_1800_2100','WRI'],'B':['REP','RSI_best','CR_lam_1800_2100']}
DSF={t:V[t]['dsf'] for t in TASKS}
TASKN={'A':'Task A – healthy vs diseased leaf','B':'Task B – six leaf grades'}
MAINLAB={'A':'macro-F1','B':'macro-F1'}
def mlres(t,m):
    f=B+f'out/ml_{t}_{m}.pkl'; return pickle.load(open(f,'rb')) if os.path.exists(f) else None
def nnres(t,m):
    f=B+f'out/nn_{t}_{m}.pkl'; return pickle.load(open(f,'rb')) if os.path.exists(f) else None
def stab(t):
    fs=[f for f in glob.glob(B+f'out/stab_{t}_*.pkl') if not f.endswith('.partial.pkl')]; return pickle.load(open(fs[0],'rb')) if fs else None
def ev(): return ld('out/eval2.pkl')
def best_ml(t):
    sc={m:mlres(t,m)['grid_cv'] for m in ML if mlres(t,m)}; return max(sc,key=sc.get)
def class_w(t,part='fit'):
    from common import target, TR
    y=target(t); nn=LEAF.nn_part.values
    m=(nn=='fit') if part=='fit' else TR
    yy=y[m]; K=len(np.unique(yy)); n=np.bincount(yy); return n, len(yy)/(K*n)
def f3(x,nd=3):
    try:
        if x is None or (isinstance(x,float) and np.isnan(x)): return '—'
    except Exception: pass
    return f'{x:.{nd}f}'
