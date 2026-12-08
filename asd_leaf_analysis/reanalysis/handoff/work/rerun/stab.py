import sys, time, pickle, numpy as np
from common import *
task,name,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); trees=100 if name=='RF' else 500
cols=DSF[task]; y=target(task)[TR]; X=FEAT.loc[TR,cols].values.astype(float); plots=PLOT[TR]; up=np.unique(plots)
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
t0=time.time(); ck=f'out/stab_{task}_{name}.partial.pkl'
import os
subs=pickle.load(open(ck,'rb')) if os.path.exists(ck) else []   # resume after an interruption
for r in range(len(subs),N):
    perm=np.random.RandomState(r).permutation(up); grp={p:i%3 for i,p in enumerate(perm)}   # 11 plots per fold
    folds=np.array([grp[p] for p in plots]); cache={}
    def J(S):
        k=tuple(sorted(S))
        if k not in cache:
            ii=[cols.index(c) for c in S]; cache[k]=crit(task,y,oof(name,task,X[:,ii],y,folds,None,trees))
        return cache[k]
    path=sffs(J); bk=max(path,key=lambda k:(round(path[k][0],10),-k)); subs.append(path[bk][1])
    print(r,len(path[bk][1]),round(path[bk][0],4),int(time.time()-t0),flush=True)
    pickle.dump(subs,open(ck,'wb'))
freq={c:np.mean([c in s for s in subs]) for c in cols}
pickle.dump(dict(task=task,model=name,N=N,trees=trees,subs=subs,freq=freq),open(f'out/stab_{task}_{name}.pkl','wb'))
print('done',sorted(freq.items(),key=lambda z:-z[1])[:8])
