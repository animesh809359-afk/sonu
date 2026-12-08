import pickle, numpy as np
from common import FEAT, LEAF, TR, DSF
G=[0,1,3,5,7,9]
def bh(A,B):
    m=A.mean(0)-B.mean(0); S1=np.cov(A,rowvar=False); S2=np.cov(B,rowvar=False); S=(S1+S2)/2
    return m@np.linalg.solve(S,m)/8+0.5*(np.linalg.slogdet(S)[1]-0.5*(np.linalg.slogdet(S1)[1]+np.linalg.slogdet(S2)[1]))
cols=DSF['A']; X=FEAT.loc[TR,cols].values.astype(float); X=(X-X.mean(0))/X.std(0,ddof=1); g=LEAF.grade.values[TR]
res={'healthy vs diseased':bh(X[g==0],X[g>0])}
for k in G[1:]: res[f'0 vs {k}']=bh(X[g==0],X[g==k])
out={k:dict(B=v,JM=2*(1-np.exp(-v))) for k,v in res.items()}
for k,v in out.items(): print(k, round(v['JM'],3), round(v['B'],3))
pickle.dump(out,open('jmA.pkl','wb'))
