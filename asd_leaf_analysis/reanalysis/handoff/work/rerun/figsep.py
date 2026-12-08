import pickle, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e5e5e5','axes.axisbelow':True})
D=pickle.load(open('data.pkl','rb')); leaf=D['leaf']; s=pickle.load(open('out/sep.pkl','rb')); g=leaf.grade.values
G=[0,1,3,5,7,9]; GC=['#1a9641','#74c476','#d4a106','#f4845f','#d7301f','#7f0000']
dates=sorted(leaf.date.astype(str).unique()); DC=['#2b83ba','#abdda4','#fdae61','#d7191c']
P=[('PCA (PC1–PC2, z-scored spectra)',s['S'][:,:2],'PC1 (%.1f%%)'%s['ev'][0],'PC2 (%.1f%%)'%s['ev'][1]),
   ('t-SNE (perplexity 30)',s['ts'],'t-SNE 1','t-SNE 2'),('UMAP (15 neighbours, min_dist 0.1)',s['um'],'UMAP 1','UMAP 2')]
rng=np.random.RandomState(0); order=rng.permutation(len(g))
for kind in ('grade','date'):
    fig,ax=plt.subplots(1,3,figsize=(13,4.4),dpi=200)
    for a,(t,Y,xl,yl) in zip(ax,P):
        if kind=='grade':
            for gr,c in zip(G,GC): m=g[order]==gr; a.scatter(Y[order][m,0],Y[order][m,1],s=5,c=c,alpha=.7,lw=0,label=f'Grade {gr}')
        else:
            dd=leaf.date.astype(str).values[order]
            for d_,c in zip(dates,DC): m=dd==d_; a.scatter(Y[order][m,0],Y[order][m,1],s=5,c=c,alpha=.7,lw=0,label=d_)
        a.set_title(t,fontsize=10,fontweight='bold'); a.set_xlabel(xl); a.set_ylabel(yl)
    h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,loc='lower center',ncol=6,frameon=False,markerscale=3)
    fig.suptitle('Leaf spectra (all 2255 leaves) in low-dimensional space, coloured by '+('grade' if kind=='grade' else 'sampling date'),fontweight='bold',fontsize=12)
    fig.tight_layout(rect=(0,.08,1,.95)); fig.savefig(f'fig/sep_proj_{kind}.png'); plt.close()
o=np.lexsort((leaf.date.astype(str).values,g)); bounds=[np.searchsorted(g[o],gr) for gr in G[1:]]
fig,ax=plt.subplots(1,2,figsize=(12,5.3),dpi=200)
for a,(M,t,cm,lab) in zip(ax,[(s['COS'],'Cosine similarity','viridis','cosine similarity'),(s['SAM'],'Spectral angle (SAM, radians)','magma_r','SAM (rad)')]):
    Mo=M[np.ix_(o,o)]; v=(np.percentile(Mo,2),np.percentile(Mo,98))
    im=a.imshow(Mo,cmap=cm,vmin=v[0],vmax=v[1],interpolation='nearest'); a.grid(False)
    for b in bounds: a.axhline(b,c='w',lw=.6); a.axvline(b,c='w',lw=.6)
    mids=[(np.r_[0,bounds][i]+np.r_[bounds,len(g)][i])/2 for i in range(6)]
    a.set_xticks(mids,[str(x) for x in G]); a.set_yticks(mids,[str(x) for x in G]); a.set_xlabel('Grade (leaves sorted by grade, then date)'); a.set_ylabel('Grade')
    a.set_title(t+', leaf × leaf',fontsize=11,fontweight='bold'); fig.colorbar(im,ax=a,shrink=.8,label=lab+' (2–98% range)')
fig.tight_layout(); fig.savefig('fig/sep_cos_sam.png'); plt.close()
fig,ax=plt.subplots(1,2,figsize=(11,4.6),dpi=200)
for a,(M,t,cm,fmt) in zip(ax,[(s['mc'],'Mean cosine similarity','viridis','%.4f'),(s['ms'],'Mean SAM (radians)','magma_r','%.3f')]):
    im=a.imshow(M,cmap=cm); a.grid(False); a.set_xticks(range(6),G); a.set_yticks(range(6),G); a.set_xlabel('Grade'); a.set_ylabel('Grade')
    for i in range(6):
        for j in range(6):
            nv=(M[i,j]-M.min())/(M.max()-M.min()); dark=(nv<0.45) if cm=='viridis' else (nv>0.6)
            a.text(j,i,fmt%M[i,j],ha='center',va='center',fontsize=8,color='w' if dark else 'k')
    a.set_title(t+' between grades',fontsize=11,fontweight='bold'); fig.colorbar(im,ax=a,shrink=.85)
fig.tight_layout(); fig.savefig('fig/sep_grade_means.png'); plt.close()
JM=pickle.load(open('jm3.pkl','rb'))
fig,a=plt.subplots(figsize=(5.9,5.25),dpi=200); im=a.imshow(JM,cmap='YlOrRd',vmin=0,vmax=2); a.grid(False)
for i in range(6):
    for j in range(6): a.text(j,i,'%.2f'%JM[i,j],ha='center',va='center',fontsize=9,color='w' if JM[i,j]>1.05 else 'k')
a.set_xticks(range(6),G); a.set_yticks(range(6),G); a.set_xlabel('Grade'); a.set_ylabel('Grade'); a.set_title('Jeffries–Matusita distance (task-B DSF)',fontweight='bold')
fig.colorbar(im,ax=a,shrink=.8); fig.tight_layout(); fig.savefig('fig/jm.png'); plt.close()
print('ok')
