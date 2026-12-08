import pandas as pd, numpy as np, pickle
d=pickle.load(open('data.pkl','rb')); leaf=d['leaf']; F=d['feat']; tr=leaf.split.eq('TRAIN').values
V=pickle.load(open('vif3.pkl','rb'))
old=['FD1810','FD1820','FD810','FD1795','FD665','FD1055','FD535','FD1455','FD1075','FD755','FD595','FD1250','FD1190','FD1755','CR_lam_1800_2100','CR_lam_561_750']
G=[0,1,3,5,7,9]
def jm(cols):
    X=F.loc[tr,cols].values.astype(float); X=(X-X.mean(0))/X.std(0,ddof=1); g=leaf.grade.values[tr]
    M=np.zeros((6,6))
    for i,a in enumerate(G):
        for j,b in enumerate(G):
            if i>=j: continue
            A,B=X[g==a],X[g==b]; m=A.mean(0)-B.mean(0); S1=np.cov(A,rowvar=False); S2=np.cov(B,rowvar=False); S=(S1+S2)/2
            Bh=m@np.linalg.solve(S,m)/8+0.5*(np.linalg.slogdet(S)[1]-0.5*(np.linalg.slogdet(S1)[1]+np.linalg.slogdet(S2)[1]))
            M[i,j]=M[j,i]=2*(1-np.exp(-Bh))
    return M
np.set_printoptions(precision=2,suppress=True)
print(jm(old)); M=jm(V['B']['dsf']); print(M); pickle.dump(M,open('jm3.pkl','wb'))
