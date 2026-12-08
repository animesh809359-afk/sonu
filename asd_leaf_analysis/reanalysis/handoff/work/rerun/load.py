import os
import pandas as pd, pickle
f=os.environ.get('STEPS_XLSX','/tmp/claude-0/s/456182216175/scratchpad/meth/steps.xlsx')
d={}
d['leaf']=pd.read_excel(f,'Leaf_table',header=3)
d['feat']=pd.read_excel(f,'L5_features',header=1)
d['r5']=pd.read_excel(f,'Data_R5',header=1)
d['l4']=pd.read_excel(f,'L4_values',header=1)
d['pred']=pd.read_excel(f,'L7_Predictions',header=1)
pickle.dump(d,open('data.pkl','wb'))
for k,v in d.items(): print(k,v.shape)
print(d['leaf'].head(3).T)
