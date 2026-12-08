import numpy as np, pickle
from sty import *
import res
E=res.ev()
# ---------------- L6: SFFS paths
for t in 'AB':
    fig,ax=plt.subplots(figsize=(10.5,5.3))
    for m in res.ML:
        o=res.mlres(t,m)
        if not o: continue
        ks=sorted(o['path']); v=[o['path'][k][0] for k in ks]
        if t=='C': v=[-x for x in v]
        ax.plot(ks,v,'-o',ms=3.5,color=MC[m],label=m+(' (PLS-DA)' if m=='PLS' and t!='C' else ''))
        kb=len(o['sub']); ax.plot([kb],[o['sffs_cv'] if t!='C' else -o['sffs_cv']],'*',ms=13,color=MC[m],mec='k',mew=.5)
    ax.set_xlabel('Number of features'); ax.set_ylabel('pooled out-of-fold RMSE (lower = better)' if t=='C' else 'pooled out-of-fold macro-F1')
    ax.legend(frameon=False,ncol=4,loc='lower right' if t!='C' else 'upper right'); ax.set_xlim(0.5,15.5)
    title(ax,f'SFFS path, Task {t}: inner GroupKFold(3) score by number of features (star = subset kept)'); save(fig,f'L6_sffs_{t}.png')
# ---------------- L6: network validation curves
for t in 'AB':
    fig,ax=plt.subplots(figsize=(10.5,5.3)); any_=False
    for m in res.NNT[t]:
        o=res.nnres(t,m)
        if not o: continue
        h=np.array(o['hist']); y=h[:,1] if t!='C' else -h[:,1]; any_=True
        ax.plot(h[:,0],y,lw=1,color=MC[m],label=f"{m} (best epoch {o['best_epoch']})")
        ax.plot([o['best_epoch']],[o['best_val'] if t!='C' else -o['best_val']],'o',color=MC[m],mec='k',ms=6)
    ax.set_xlabel('Epoch'); ax.set_ylabel('Validation RMSE' if t=='C' else 'Validation macro-F1'); ax.legend(frameon=False,fontsize=8)
    title(ax,f'Network validation {"RMSE" if t=="C" else "macro-F1"} by epoch, Task {t} (526 validation leaves; dot = epoch kept)'); save(fig,f'L6_nets_{t}.png')
# ---------------- L6: stability
for t in 'AB':
    s=res.stab(t)
    if not s: continue
    it=sorted(s['freq'].items(),key=lambda z:-z[1])
    fig,ax=plt.subplots(figsize=(10.5,5.3)); barh(ax,[a for a,_ in it],[b for _,b in it],fmt='%.2f',colors=[NAVY if b>=0.9 else GREY for _,b in it])
    ax.axvline(0.9,c='#d62728',ls='--',lw=1); ax.set_xlabel('Selection frequency'); ax.set_xlim(0,1.12)
    title(ax,f"SFFS stability, Task {t} ({s['model']}): selection frequency over {s['N']} random GroupKFold(3) divisions of the training plots"); save(fig,f'L6_stab_{t}.png')
# ---------------- L7
lab={'A':'macro-F1','B':'macro-F1','C':'R²'}
for t in 'AB':
    T=E[t]['table']; ms=[m for m in T.index if not m.startswith('Baseline')]; base=[m for m in T.index if m.startswith('Baseline')][0]
    k='R2' if t=='C' else 'macro_F1'; v=T.loc[ms,k].values; lo=T.loc[ms,'CI_low'].values; hi=T.loc[ms,'CI_high'].values
    fig,ax=plt.subplots(figsize=(10.5,5.3)); x=np.arange(len(ms))
    ax.bar(x,v,color=[MC[m] for m in ms],yerr=[v-lo,hi-v],capsize=3,error_kw=dict(lw=.8,ecolor='#333'))
    for xx,vv in zip(x,v): ax.text(xx+0.12,vv,f'{vv:.3f}',ha='left',va='bottom',fontsize=7.5)
    b=T.loc[base,k]; ax.axhline(b,c='#555',ls='--',lw=1); ax.text(-0.45,b,f'majority / mean baseline {b:.3f}',va='bottom',ha='left',fontsize=8,color='#555')
    bm=E[t]['best']; ax.set_xticks(x,[m+(' ★' if m==bm else '') for m in ms],rotation=30,ha='right'); ax.grid(axis='x',visible=False)
    ax.set_ylabel(f'{lab[t]} (684 test leaves)')
    title(ax,f'Test {lab[t]} of every model with 95% plot-bootstrap CI, Task {t} (★ = chosen by inner score)'); save(fig,f'L7_main_{t}.png')
# Task A metric panel
T=E['A']['table']; ms=[m for m in T.index if not m.startswith('Baseline')]
ks=['OA','BA','sensitivity','specificity','MCC','AUC']; cols=['#2c5f8a','#6a9a5b','#d62728','#2ca02c','#9467bd','#d4a106']
fig,ax=plt.subplots(figsize=(10.5,5.3)); x=np.arange(len(ms)); w=0.13
for i,(kk,c) in enumerate(zip(ks,cols)): ax.bar(x+(i-2.5)*w,T.loc[ms,kk].values,w,color=c,label=kk)
ax.set_xticks(x,ms,rotation=30,ha='right'); ax.set_ylim(0,1.05); ax.legend(frameon=False,ncol=6,fontsize=8,loc='upper center'); ax.grid(axis='x',visible=False)
title(ax,'Task A: OA, balanced accuracy, sensitivity, specificity, MCC and AUC on the test leaves'); save(fig,'L7_A_metrics.png')
# Task B metric panel
T=E['B']['table']; ms=[m for m in T.index if not m.startswith('Baseline')]
ks=['OA','BA','macro_F1','MCC','QWK','within1']; labs=['OA','BA','macro-F1','MCC','QWK','within one grade']
fig,ax=plt.subplots(figsize=(10.5,5.3)); x=np.arange(len(ms))
for i,(kk,c,l) in enumerate(zip(ks,cols,labs)): ax.bar(x+(i-2.5)*w,T.loc[ms,kk].values,w,color=c,label=l)
ax.set_xticks(x,ms,rotation=30,ha='right'); ax.set_ylim(0,1.05); ax.legend(frameon=False,ncol=6,fontsize=8,loc='upper center'); ax.grid(axis='x',visible=False)
title(ax,'Task B: OA, balanced accuracy, macro-F1, MCC, QWK and within-one-grade accuracy'); save(fig,'L7_B_metrics.png')
# ROC (all task-A models)
fig,ax=plt.subplots(figsize=(7.5,6)); bm=E['A']['best']
for m,(fp,tp,_) in E['A']['roc'].items():
    ax.plot(fp,tp,color=MC[m],lw=2.2 if m==bm else 1,label=f"{m} (AUC {E['A']['table'].loc[m,'AUC']:.3f})"+(' ★' if m==bm else ''))
ax.plot([0,1],[0,1],'--',c='grey',lw=1); ax.set_xlabel('False positive rate (1 − specificity)'); ax.set_ylabel('True positive rate (sensitivity)')
ax.legend(frameon=False,fontsize=8,loc='lower right'); title(ax,'ROC curves of the task-A models (★ = chosen by inner score)'); save(fig,'L7_A_roc.png')
# confusion matrices
for t,labels in (('A',['Healthy','Diseased']),('B',[str(g) for g in res.G])):
    bm=E[t]['best']; cm=E[t]['cm'][bm]; rn=cm/cm.sum(1,keepdims=True)
    fig,ax=plt.subplots(figsize=(6.4 if t=='B' else 5.2,5.2)); im=ax.imshow(rn,cmap='Blues',vmin=0,vmax=1); ax.grid(False)
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]): ax.text(j,i,f'{cm[i,j]}\n{rn[i,j]*100:.0f}%',ha='center',va='center',fontsize=8 if t=='B' else 10,color='w' if rn[i,j]>0.5 else 'k')
    ax.set_xticks(range(len(labels)),labels); ax.set_yticks(range(len(labels)),labels); ax.set_xlabel('Predicted'+(' grade' if t=='B' else '')); ax.set_ylabel('Observed'+(' grade' if t=='B' else ''))
    fig.colorbar(im,ax=ax,shrink=.8,label='share of the observed row'); title(ax,f'Confusion matrix, task {t} ({bm})'); save(fig,f'L7_{t}_cm.png')
# per-grade P/R/F1 of best B
bm=E['B']['best']; pc=E['B']['per_class'][bm]
fig,ax=plt.subplots(figsize=(10.5,5.3)); x=np.arange(6); w=.27
for i,(kk,c) in enumerate(zip(['precision','recall','F1'],['#86b6d8','#2c5f8a','#d62728'])):
    ax.bar(x+(i-1)*w,pc[kk].values,w,color=c,label=kk.capitalize() if kk!='F1' else 'F1')
ax.set_xticks(x,[f'Grade {g}\n(n = {int(n)})' for g,n in zip(res.G,pc['n'].values)]); ax.legend(frameon=False); ax.set_ylim(0,1); ax.grid(axis='x',visible=False)
title(ax,f'Task B: precision, recall and F1 of each grade ({bm})'); save(fig,'L7_B_pergrade.png')
# strata
for t in 'AB':
    S=E[t]['strata']; k={'A':'BA','B':'macro_F1','C':'R2'}[t]; kl={'A':'balanced accuracy','B':'macro-F1','C':'R²'}[t]
    labs=[f"{a}: {b}" for a,b in zip(S.stratum,S.level)]; v=S[k].values.astype(float).copy(); alt=np.zeros(len(v),bool)
    if t=='A':
        for i in range(len(v)):
            if np.isnan(v[i]) and S.n_diseased.values[i]==0: v[i]=S.specificity.values[i]; alt[i]=True
    fig,ax=plt.subplots(figsize=(10.5,5.6)); x=np.arange(len(v)); vv=np.nan_to_num(v)
    groups=S.stratum.values; pal={'Leaf position':'#2c5f8a','Stage':'#6a9a5b','Date':'#d4a106','Variety':'#9467bd','Spray':'#d62728'}
    bars=ax.bar(x,vv,color=[pal[g] for g in groups])
    for bb,a_ in zip(bars,alt):
        if a_: bb.set_hatch('//'); bb.set_alpha(.6)
    for xx,val,n,a_ in zip(x,v,S.n.values,alt): ax.text(xx,(0 if np.isnan(val) else val),('n/a' if np.isnan(val) else f'{val:.2f}')+(' spec.' if a_ else '')+f'\nn={n}',ha='center',va='bottom' if (np.isnan(val) or val>=0) else 'top',fontsize=6.5)
    if alt.any(): ax.text(0.99,0.02,'hatched: healthy leaves only – specificity shown',transform=ax.transAxes,ha='right',fontsize=7.5,style='italic')
    ax.set_xticks(x,labs,rotation=45,ha='right',fontsize=8); ax.grid(axis='x',visible=False); ax.set_ylabel(kl)
    title(ax,f'{kl[0].upper()+kl[1:]} of the chosen model ({E[t]["best"]}) within each stratum, Task {t}'); save(fig,f'L7_strata_{t}.png')
# low severity (A)
L=E['A']['lowsev']; fig,ax=plt.subplots(figsize=(10.5,5.3)); barv(ax,L.model.tolist(),L.value.tolist(),colors=[MC[m] for m in L.model],rot=30)
sens=E['A']['table'].loc[L.model,'sensitivity'].values; ax.plot(np.arange(len(L)),sens,'D',color='k',ms=5,label='sensitivity, all diseased leaves')
ax.legend(frameon=False,loc='upper left'); ax.set_ylim(0,1.12); ax.set_ylabel('Recall of grade-1 leaves')
title(ax,f'Low-severity check: share of the {int(L.n.iloc[0])} grade-1 test leaves detected as diseased (task A)'); save(fig,'L7_lowsev.png')
print('figs ok')
