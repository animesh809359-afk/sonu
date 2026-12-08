import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,
                     'grid.color':'#e5e5e5','axes.axisbelow':True,'savefig.dpi':200})
NAVY='#2c5f8a'; HI='#d4a106'; GREY='#9aa7b4'
G=[0,1,3,5,7,9]; GC=['#1a9641','#74c476','#d4a106','#f4845f','#d7301f','#7f0000']
MC={'SVM':'#1f77b4','RF':'#2ca02c','k-NN':'#ff7f0e','PLS':'#9467bd','DNN-F1':'#8c564b','DT-EDNet':'#d62728',
    'EfficientNet-B0':'#e377c2','ResNet18':'#7f7f7f','ConvNeXt V2-Atto':'#17becf'}
def title(ax,t): ax.set_title(t,loc='left',fontweight='bold',fontsize=11)
def barh(ax,labels,vals,fmt='%.3f',colors=None):
    y=np.arange(len(labels))[::-1]; b=ax.barh(y,vals,color=colors or NAVY); ax.set_yticks(y,labels,fontsize=8)
    for yy,v in zip(y,vals): ax.text(v,yy,' '+fmt%v,va='center',fontsize=7)
    ax.grid(axis='y',visible=False); return b
def barv(ax,labels,vals,fmt='%.3f',colors=None,rot=45):
    x=np.arange(len(labels)); b=ax.bar(x,vals,color=colors or NAVY)
    for xx,v in zip(x,vals): ax.text(xx,v,fmt%v,ha='center',va='bottom' if v>=0 else 'top',fontsize=7)
    ax.set_xticks(x,labels,rotation=rot,ha='right' if rot else 'center',fontsize=8); ax.grid(axis='x',visible=False); return b
def save(fig,name): fig.tight_layout(); fig.savefig('fig/'+name); plt.close(fig)
