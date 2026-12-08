import sys, time, pickle, itertools, numpy as np
from common import *
task,name=sys.argv[1],sys.argv[2]
cols=DSF[task]; y=target(task)[TR]; X=FEAT.loc[TR,cols].values.astype(float); folds=FOLD[TR]
t0=time.time(); cache={}
def J(S,folds=folds,trees=500):
    key=(tuple(sorted(S)),trees,folds.tobytes()[:0] if folds is FOLD[TR] else hash(folds.tobytes()))
    if key not in cache:
        ii=[cols.index(c) for c in S]; cache[key]=crit(task,y,oof(name,task,X[:,ii],y,folds,None,trees))
    return cache[key]
def sffs(J,kmax=15):
    S=[]; best={}
    while len(S)<min(kmax,len(cols)):
        sc=[(J(S+[f]),f) for f in cols if f not in S]; s,f=max(sc,key=lambda z:z[0]); S=S+[f]
        if len(S) not in best or s>best[len(S)][0]: best[len(S)]=(s,list(S))
        while len(S)>2:
            sc=[(J([g for g in S if g!=h]),h) for h in S]; s2,h=max(sc,key=lambda z:z[0])
            if s2>best[len(S)-1][0]+1e-12: S=[g for g in S if g!=h]; best[len(S)]=(s2,list(S))
            else: break
    return best
path=sffs(J)
bk=max(path,key=lambda k:(round(path[k][0],10),-k)); sub=path[bk][1]; ii=[cols.index(c) for c in sub]
grid={'SVM':dict(C=[0.1,1,10,100],gamma=[0.001,0.01,0.1,'scale'],**({'epsilon':[0.1,0.5]} if task=='C' else {})),
      'RF':dict(max_features=['sqrt',0.3],min_samples_leaf=[1,3,5]),
      'k-NN':dict(n_neighbors=[3,5,7,9,11],weights=['uniform','distance']),
      'PLS':dict(n_components=list(range(1,min(15,len(sub))+1)))}[name]
res=[]
for vals in itertools.product(*grid.values()):
    p=dict(zip(grid.keys(),vals)); res.append((crit(task,y,oof(name,task,X[:,ii],y,folds,p)),p))
gcv,gp=max(res,key=lambda z:z[0])
oofpred=oof(name,task,X[:,ii],y,folds,gp)
m=M(name,task,gp).fit(X[:,ii],y); Xt=FEAT.loc[TE,sub].values.astype(float)
out=dict(task=task,model=name,dsf=cols,path=path,sub=sub,sffs_cv=path[bk][0],grid=res,grid_best=gp,grid_cv=gcv,
         oof=oofpred,test_pred=m.predict(Xt),test_score=(m.score(Xt) if task=='A' else None),seconds=time.time()-t0)
pickle.dump(out,open(f'out/ml_{task}_{name}.pkl','wb'))
print(task,name,len(sub),round(path[bk][0],4),gp,round(gcv,4),int(time.time()-t0),'s',flush=True)
