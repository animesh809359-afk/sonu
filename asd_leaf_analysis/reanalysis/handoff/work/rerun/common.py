import pickle, os, numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.cross_decomposition import PLSRegression
from sklearn.metrics import f1_score
HERE=os.path.dirname(os.path.abspath(__file__))
D=pickle.load(open(os.path.join(HERE,'data.pkl'),'rb'))
LEAF=D['leaf']; FEAT=D['feat']
V=pickle.load(open(os.path.join(HERE,'vif3.pkl'),'rb'))
DSF={t:V[t]['dsf'] for t in V}
GR=[0,1,3,5,7,9]
TR=LEAF.split.eq('TRAIN').values; TE=~TR
FOLD=LEAF.inner_fold.values
PLOT=LEAF["plot"].values
def target(task):
    g=LEAF.grade.values
    if task=='A': return (g>0).astype(int)
    if task=='B': return np.array([GR.index(x) for x in g])
    return g.astype(float)
def ros(X,y,seed=42):
    """Random oversampling: every class drawn with replacement up to the largest class (training part only)."""
    rng=np.random.RandomState(seed); cls,cnt=np.unique(y,return_counts=True); m=cnt.max(); idx=[]
    for c,n in zip(cls,cnt):
        ii=np.where(y==c)[0]; idx.append(ii)
        if n<m: idx.append(rng.choice(ii,m-n,replace=True))
    idx=np.concatenate(idx); return X[idx],y[idx]
class M:
    def __init__(s,name,task,p=None,trees=500,seed=42):
        s.name,s.task,s.p,s.trees,s.seed=name,task,dict(p or {}),trees,seed
    def fit(s,X,y):
        s.sc=None; t=s.task; p=s.p; reg=(t=='C')
        if s.name=='SVM':
            s.sc=StandardScaler().fit(X); Xs=s.sc.transform(X)
            s.m=(SVR(C=p.get('C',1),gamma=p.get('gamma','scale'),epsilon=p.get('epsilon',0.1)) if reg else
                 SVC(C=p.get('C',1),gamma=p.get('gamma','scale'),class_weight='balanced')).fit(Xs,y)
        elif s.name=='RF':
            kw=dict(n_estimators=s.trees,max_features=p.get('max_features','sqrt'),min_samples_leaf=p.get('min_samples_leaf',1),n_jobs=4,random_state=s.seed)
            s.m=(RandomForestRegressor(**kw) if reg else RandomForestClassifier(class_weight='balanced',**kw)).fit(X,y)
        elif s.name=='k-NN':
            s.sc=StandardScaler().fit(X); Xs=s.sc.transform(X)
            k=p.get('n_neighbors',5); w=p.get('weights','uniform')
            if reg: s.m=KNeighborsRegressor(k,weights=w).fit(Xs,y)
            else: Xr,yr=ros(Xs,y,s.seed); s.m=KNeighborsClassifier(k,weights=w).fit(Xr,yr)
        elif s.name=='PLS':
            n=min(p.get('n_components',2),X.shape[1])
            if reg: s.m=PLSRegression(n,scale=True).fit(X,y)
            else:
                s.sc=StandardScaler().fit(X); Xr,yr=ros(s.sc.transform(X),y,s.seed)
                s.ncls=int(y.max())+1; Y=np.eye(s.ncls)[yr]
                s.m=PLSRegression(n,scale=False).fit(Xr,Y)
        return s
    def _x(s,X): return s.sc.transform(X) if s.sc is not None else X
    def predict(s,X):
        Xs=s._x(X)
        if s.name=='PLS':
            out=s.m.predict(Xs)
            return out.ravel() if s.task=='C' else out.argmax(1)
        return s.m.predict(Xs)
    def score(s,X):
        """continuous score of 'diseased' (Task A) for AUC"""
        Xs=s._x(X)
        if s.name=='SVM': return s.m.decision_function(Xs)
        if s.name=='PLS': return s.m.predict(Xs)[:,1]
        return s.m.predict_proba(Xs)[:,1]
def crit(task,y,pred):
    if task=='C': return -float(np.sqrt(np.mean((y-pred)**2)))
    return f1_score(y,pred,average='macro')
def oof(name,task,X,y,folds,p=None,trees=500):
    """pooled out-of-fold prediction over the inner folds (Forman and Scholz, 2010)"""
    pred=np.zeros(len(y)) if task=='C' else np.zeros(len(y),int)
    for f in np.unique(folds):
        te=folds==f; m=M(name,task,p,trees).fit(X[~te],y[~te]); pred[te]=m.predict(X[te])
    return pred
