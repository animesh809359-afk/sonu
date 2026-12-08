import sys, time, math, pickle, numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn, timm
from sklearn.metrics import f1_score
from common import LEAF, FEAT, DSF, target
task,name=sys.argv[1],sys.argv[2]; torch.set_num_threads(int(sys.argv[3]) if len(sys.argv)>3 else 4)
SEED=42; torch.manual_seed(SEED); np.random.seed(SEED)
cols=DSF[task]; p=len(cols); y=target(task); part=LEAF.nn_part.values
X=FEAT[cols].values.astype(np.float32); fit=part=='fit'; val=part=='validation'; tst=part=='test'
mu=X[fit].mean(0); sd=X[fit].std(0,ddof=1); Z=(X-mu)/sd          # constants from the 1045 fitting leaves
reg=task=='C'; K=1 if reg else int(y.max())+1
k=max(3,math.ceil(math.sqrt(p)))
def img(Z):                                                           # k x k pseudo-image, empty cells 0
    out=np.zeros((len(Z),k*k),np.float32); out[:,:p]=Z; return out.reshape(-1,1,k,k)
class SE(nn.Module):
    def __init__(s,c,r=8): super().__init__(); s.f=nn.Sequential(nn.Linear(c,c//r),nn.ReLU(),nn.Linear(c//r,c),nn.Sigmoid())
    def forward(s,x): return x*s.f(x.mean((2,3)))[:,:,None,None]
class CBAM(nn.Module):
    def __init__(s,c,r=8):
        super().__init__(); s.mlp=nn.Sequential(nn.Linear(c,c//r),nn.ReLU(),nn.Linear(c//r,c)); s.sp=nn.Conv2d(2,1,3,padding=1)
    def forward(s,x):
        a=torch.sigmoid(s.mlp(x.mean((2,3)))+s.mlp(x.amax((2,3))))[:,:,None,None]; x=x*a
        m=torch.cat([x.mean(1,keepdim=True),x.amax(1,keepdim=True)],1); return x*torch.sigmoid(s.sp(m))
class KTB(nn.Module):                                                 # kernel transformer block: convolution + CBAM, residual
    def __init__(s,c): super().__init__(); s.c=nn.Sequential(nn.Conv2d(c,c,3,padding=1),nn.BatchNorm2d(c),nn.GELU()); s.cb=CBAM(c)
    def forward(s,x): return x+s.cb(s.c(x))
class DTEDNet(nn.Module):                                             # Ma et al. (2026): conv embedding, SE, 1 KTB + 4 TTB, class token
    def __init__(s,K,d=128,h=4,drop=0.03):
        super().__init__(); s.emb=nn.Conv2d(1,d,3,padding=1); s.se=SE(d); s.ktb=KTB(d)
        s.cls=nn.Parameter(torch.zeros(1,1,d)); s.pos=nn.Parameter(torch.zeros(1,k*k+1,d)); nn.init.trunc_normal_(s.pos,std=0.02)
        L=nn.TransformerEncoderLayer(d,h,2*d,drop,activation='gelu',batch_first=True,norm_first=True); s.ttb=nn.TransformerEncoder(L,4)
        s.ln=nn.LayerNorm(d); s.head=nn.Linear(d,K)
    def forward(s,x):
        x=s.ktb(s.se(s.emb(x))); t=x.flatten(2).transpose(1,2); t=torch.cat([s.cls.expand(len(t),-1,-1),t],1)+s.pos
        return s.head(s.ln(s.ttb(t)[:,0]))
def build():
    if name=='DNN-F1': return nn.Sequential(nn.Linear(p,64),nn.BatchNorm1d(64),nn.ReLU(),nn.Dropout(0.3),
                                           nn.Linear(64,32),nn.BatchNorm1d(32),nn.ReLU(),nn.Dropout(0.3),nn.Linear(32,K))
    if name=='DT-EDNet': return DTEDNet(K)
    tm={'EfficientNet-B0':'efficientnet_b0','ResNet18':'resnet18','ConvNeXt V2-Atto':'convnextv2_atto'}[name]
    return timm.create_model(tm,pretrained=False,in_chans=1,num_classes=K)
def inp(Z):
    if name=='DNN-F1': return torch.tensor(Z)
    t=torch.tensor(img(Z))
    if name in ('EfficientNet-B0','ResNet18','ConvNeXt V2-Atto'): t=Fn.interpolate(t,size=(32,32),mode='nearest')   # each cell repeated as a block; 32 x 32 is the smallest input ConvNeXt V2-Atto accepts
    return t
Xf,Xv,Xt=inp(Z[fit]),inp(Z[val]),inp(Z[tst])
yf=torch.tensor(y[fit],dtype=torch.float32 if reg else torch.long); yv=y[val]
net=build(); opt=torch.optim.AdamW(net.parameters(),lr=6e-4,weight_decay=1e-5)
sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,T_max=300,eta_min=1e-6)
if reg: lossf=nn.MSELoss()
else:
    cnt=np.bincount(y[fit],minlength=K); w=len(y[fit])/(K*cnt)            # balanced class weights (fitting leaves)
    lossf=nn.CrossEntropyLoss(weight=torch.tensor(w,dtype=torch.float32),label_smoothing=0.01)
def pred(X):
    net.eval()
    with torch.no_grad(): o=torch.cat([net(X[i:i+256]) for i in range(0,len(X),256)])
    return o.squeeze(1).numpy() if reg else torch.softmax(o,1).numpy()
g=torch.Generator().manual_seed(SEED); best=-1e9; bestep=0; hist=[]; t0=time.time(); state=None
for ep in range(1,301):
    net.train(); perm=torch.randperm(len(yf),generator=g)
    for i in range(0,len(perm),32):
        b=perm[i:i+32]
        if len(b)<2: continue
        opt.zero_grad(); o=net(Xf[b]); l=lossf(o.squeeze(1) if reg else o,yf[b]); l.backward()
        nn.utils.clip_grad_norm_(net.parameters(),1.2); opt.step()
    sch.step(); pv=pred(Xv)
    if reg: sc=-float(np.sqrt(np.mean((yv-pv)**2))); oa=None
    else: lab=pv.argmax(1); sc=f1_score(yv,lab,average='macro'); oa=float((lab==yv).mean())
    hist.append((ep,sc,oa))
    if sc>best+5e-5: best=sc; bestep=ep; state={k_:v.clone() for k_,v in net.state_dict().items()}
    if ep-bestep>=60: break
net.load_state_dict(state); pt=pred(Xt)
out=dict(task=task,model=name,k=k,epochs_run=ep,best_epoch=bestep,best_val=best,hist=hist,seconds=time.time()-t0,
         test_pred=(pt if reg else pt.argmax(1)),test_score=(pt[:,1] if task=='A' else None),class_w=(None if reg else w))
pickle.dump(out,open(f'out/nn_{task}_{name}.pkl','wb'))
torch.save(dict(state_dict=net.state_dict(),features=cols,mean=mu,sd=sd,k=k,task=task,model=name,n_out=K),f'models/nn_{task}_{name}.pt')
print(task,name,'k',k,'epochs',ep,'best',bestep,round(best,4),int(time.time()-t0),'s',flush=True)
