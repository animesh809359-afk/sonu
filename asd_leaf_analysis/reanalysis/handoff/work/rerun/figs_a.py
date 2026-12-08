import os
import pickle, pandas as pd, numpy as np
from sty import *
f=os.environ.get('STEPS_XLSX','/tmp/claude-0/s/456182216175/scratchpad/meth/steps.xlsx')
W=pd.read_excel(f,'L5.4',header=None)
rel=W.iloc[123:214,0:4]; rel.columns=['task','feature','weight','r']; rel=rel.dropna(subset=['feature'])
rel['weight']=rel.weight.astype(float)
kept={'A':29,'B':31,'C':31}; nm={'A':'ReliefF','B':'ReliefF','C':'RReliefF'}
VI={}
for t in 'AB':
    d=rel[rel.task==t].sort_values('weight',ascending=False); VI[t]=d.feature.tolist()[:3]
    top=d.head(10); fig,ax=plt.subplots(figsize=(10.5,5.3))
    barh(ax,top.feature.tolist(),top.weight.tolist(),colors=[HI]*3+[NAVY]*7)
    ax.set_xlabel('Weight'); title(ax,f'{nm[t]} weights, task {t} (top 10 of the {kept[t]} features kept; gold = top 10% → VI)')
    save(fig,f'L54_relief_{t}.png')
print(VI)
CR={t:sum(v.startswith('CR_') for v in VI[t]) for t in 'AB'}
fig,ax=plt.subplots(figsize=(9,4.4)); x=np.arange(2); w=.26
for k,(lab,vals,c) in enumerate([('Kept after |r| > 0.9 filter',[29,31],NAVY),('Continuum-removal parameters kept',[12,13],'#2ca02c'),
                                  ('VI (top 10%)',[3,3],HI),('Continuum-removal parameters in VI',[CR[t] for t in 'AB'],'#d62728')]):
    w=.2; b=ax.bar(x+(k-1.5)*w,vals,w,color=c,label=lab)
    for xx,v in zip(x+(k-1.5)*w,vals): ax.text(xx,v,str(v),ha='center',va='bottom',fontsize=8)
ax.set_xticks(x,['Task A','Task B']); ax.set_ylabel('Number of features'); ax.set_ylim(0,40); ax.legend(frameon=False,fontsize=8,ncol=4,loc='upper center')
title(ax,'Features kept by the redundancy filter (of 75) and in the VI'); ax.grid(axis='x',visible=False); save(fig,'L54_counts.png')
V=pickle.load(open('vif3.pkl','rb'))
for t in 'AB':
    v=V[t]['vif']; s=sorted(v.items(),key=lambda z:-z[1])
    fig,ax=plt.subplots(figsize=(10.5,5.3)); barh(ax,[a for a,_ in s],[b for _,b in s])
    ax.axvline(10,c='#d62728',ls='--',lw=1); ax.set_xlabel('VIF'); title(ax,f'VIF of the {len(v)} features of the task-{t} DSF (all < 10)'); save(fig,f'L55_vif_{t}.png')
JM=pickle.load(open('jm3.pkl','rb'))
pairs=[(i,j) for i in range(6) for j in range(i+1,6)]
fig,ax=plt.subplots(figsize=(10.5,5.3)); barv(ax,[f'{G[i]} vs {G[j]}' for i,j in pairs],[JM[i,j] for i,j in pairs],rot=45)
ax.set_ylabel('JM distance'); ax.set_xlabel('Grade pair'); ax.set_ylim(0,2.05); title(ax,'Jeffries–Matusita distance between grade pairs (max 2), task-B DSF'); save(fig,'L56_jm_pairs.png')
