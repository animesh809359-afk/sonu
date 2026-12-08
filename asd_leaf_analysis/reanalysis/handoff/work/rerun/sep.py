import pickle, numpy as np, pandas as pd, time
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import umap
D=pickle.load(open('data.pkl','rb')); leaf=D['leaf']; r5=D['r5']
assert (r5.leaf_id.values==leaf.leaf_id.values).all()
R=r5.iloc[:,2:].values.astype(float); wl=np.array(r5.columns[2:],float); g=leaf.grade.values
Z=(R-R.mean(0))/R.std(0,ddof=1)
pca=PCA().fit(Z); S=pca.transform(Z); ev=pca.explained_variance_ratio_*100
print('PCA %',np.round(ev[:5],3), 'cum5',round(ev[:5].sum(),3))
S30=S[:,:30]
t0=time.time(); ts=TSNE(2,perplexity=30,init='pca',random_state=42).fit_transform(S30); print('tsne',int(time.time()-t0))
t0=time.time(); um=umap.UMAP(n_neighbors=15,min_dist=0.1,random_state=42).fit_transform(S30); print('umap',int(time.time()-t0))
U=R/np.linalg.norm(R,axis=1,keepdims=True); COS=np.clip(U@U.T,-1,1); SAM=np.arccos(COS)
G=[0,1,3,5,7,9]
mc=np.array([[COS[np.ix_(g==a,g==b)].mean() for b in G] for a in G])
ms=np.array([[SAM[np.ix_(g==a,g==b)].mean() for b in G] for a in G])
np.set_printoptions(precision=4,suppress=True); print(mc); print(ms)
off=SAM[~np.eye(len(g),dtype=bool)]
print('SAM pairwise: median %.4f p95 %.4f max %.4f'%(np.median(off),np.percentile(off,95),off.max()), 'cos min %.4f'%COS.min())
pickle.dump(dict(ev=ev,S=S[:,:10],load=pca.components_[:3],ts=ts,um=um,mc=mc,ms=ms,COS=COS.astype(np.float32),SAM=SAM.astype(np.float32),wl=wl),open('out/sep.pkl','wb'))
