import pandas as pd, numpy as np, pickle, json
d=pickle.load(open('data.pkl','rb')); leaf=d['leaf']; F=d['feat']
tr=leaf.split.eq('TRAIN').values
OW=[c for c in F.columns if c.startswith('FD')]
assert len(OW)==38
def vif_all(X):
    Z=(X-X.mean(0))/X.std(0,ddof=1)
    C=np.corrcoef(Z,rowvar=False)
    return np.diag(np.linalg.inv(C))
def vif_select(cols):
    cols=list(cols); rounds=[]
    while True:
        v=vif_all(F.loc[tr,cols].values.astype(float))
        j=int(np.argmax(v)); rounds.append((cols[j],float(v[j])))
        if v[j]<=10: return cols,rounds,dict(zip(cols,v))
        cols.pop(j)
VI5={'A':['CR_lam_2100_2400','CR_lam_1800_2100','WRI','HI','CR_lam_930_1100'],
     'B':['REP','RSI_best','CR_lam_1800_2100','RVSI','CR_lam_561_750'],
     'C':['RSI_best','ARI','CR_lam_2100_2400','GNDVI','CR_lam_1800_2100']}
res={}
for top in (5,3):
  for t in 'ABC':
    cols,rounds,v=vif_select(OW+VI5[t][:top])
    print(top,t,len(OW)+top,'rounds',len(rounds),'DSF',len(cols),cols)
    if top==3: res[t]={'pool':len(OW)+top,'rounds':rounds,'dsf':cols,'vif':v}
pickle.dump(res,open('vif3.pkl','wb'))
