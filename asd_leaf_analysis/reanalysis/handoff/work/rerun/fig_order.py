from sty import *
from matplotlib.patches import FancyBboxPatch
C={'prep':('#e8f0f8','#5b7fa6'),'desc':('#fdf3dc','#c9a23a'),'sel':('#e8f3e3','#6a9a5b'),'mod':('#f8e6ee','#a65b7f')}
rows=[[('L1 Leaf table + checks\n2339 → 2255 leaves','prep'),('L1.1 Parabolic splice\ncorrection','prep'),('L2 Split by plot\n33 train / 15 test plots','prep'),('L3 SG 11/2, FD,\n400–2400 nm, 5-nm','prep'),('L4 indices, REP, Dr,\nSDr; L4.1 CR (21)','prep')],
      [('L5.5 VIF < 10 → DSF\n(16 / 15 / 15 features)','sel'),('L5.4 |r| > 0.9 filter\n+ ReliefF top 10% → VI','sel'),('L5.3 NDSI, RSI,\nWhite Rust Index','sel'),('L5.2 R² maps,\nSHAP-CARS → 38 OW','sel'),('L5.1 Response curves\n13 panels (all leaves)','desc')],
      [('L5.6 JM distance\n(Tasks A, B)','sel'),('L5.7 Separability:\nPCA, t-SNE, UMAP,\ncosine, SAM','desc'),('L6 ML: SFFS + grid;\nclass weights / ROS','mod'),('L6 Networks: DNN-F1\n+ 4 nets, weighted loss','mod'),('L7 Test metrics\n684 test leaves (once)','mod')]]
fig,ax=plt.subplots(figsize=(10.8,6.4)); ax.set_xlim(0,10.8); ax.set_ylim(0,6.4); ax.axis('off')
w,h=1.86,0.95; xs=[0.12+i*2.14 for i in range(5)]; ys=[4.9,3.2,1.5]; pos={}
for r,(row,y) in enumerate(zip(rows,ys)):
    for c,(t,k) in enumerate(row):
        x=xs[c]; fc,ec=C[k]
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.08',fc=fc,ec=ec,lw=1.2))
        ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8.2); pos[(r,c)]=(x,y)
def arr(x1,y1,x2,y2): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='->',color='#444',lw=1))
for c in range(4): arr(xs[c]+w,ys[0]+h/2,xs[c+1],ys[0]+h/2)
arr(xs[4]+w/2,ys[0],xs[4]+w/2,ys[1]+h)
for c in range(4,0,-1): arr(xs[c],ys[1]+h/2,xs[c-1]+w,ys[1]+h/2)
arr(xs[0]+w/2,ys[1],xs[0]+w/2,ys[2]+h)
for c in range(4): arr(xs[c]+w,ys[2]+h/2,xs[c+1],ys[2]+h/2)
ax.text(5.4,6.15,'Order of the steps of the updated methodology applied to the 2025-26 ASD leaf data',ha='center',fontsize=11,fontweight='bold')
ax.text(5.4,0.75,'Blue: leaf-by-leaf preparation · Yellow: description of all 2255 leaves (L5.1, L5.7) · Green: selection on the 1571 training leaves only (L5.2–L5.6)\n'
        'Pink: models fitted on the training leaves (L6) and the 684 test leaves (15 plots) predicted once (L7). Prediction uses the ASD leaf data only.',ha='center',fontsize=7.6,style='italic')
fig.savefig('fig/step_order.png',dpi=200,bbox_inches='tight'); print('ok')
