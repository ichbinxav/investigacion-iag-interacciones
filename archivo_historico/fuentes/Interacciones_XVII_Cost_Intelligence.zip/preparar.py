import os,zipfile, pandas as pd,numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import rdFingerprintGenerator
RDLogger.DisableLog('rdApp.*')
gen=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=128)
def fp(s):
 m=Chem.MolFromSmiles(str(s))
 if m is None or m.GetNumAtoms()==0: return np.zeros(130,np.float32)
 return np.r_[gen.GetFingerprintAsNumPy(m),m.GetNumAtoms()/100,m.GetNumHeavyAtoms()/100].astype(np.float32)
a=pd.read_csv('data/chem.csv',low_memory=False)
cols=['Aryl SMILES','Amine SMILES','Catalyst SMILES','Base SMILES','Solvent SMILES']
blocks=[]
for c in cols:
 vals,ix=np.unique(a[c].fillna('').astype(str),return_inverse=True)
 blocks.append(np.stack([fp(s) for s in vals])[ix])
# no yields, product fingerprint, IDs, published split or source used as inputs
x=np.column_stack(blocks)
np.savez_compressed('data/quimica.npz',x=x,y=(a.Yield.values>=70),source=a.Source.values.astype(str))
def table(z,f,**kwargs):
 with zipfile.ZipFile('data/'+z) as zz:return pd.read_csv(zz.open(f),**kwargs)
a=table('secom.zip','secom.data',sep=r'\s+',header=None)
b=table('secom.zip','secom_labels.data',sep=r'\s+',header=None)
ix=np.argsort(pd.to_datetime(b[1].str.strip(),dayfirst=True,format='%d/%m/%Y %H:%M:%S').values,kind='stable')
np.savez_compressed('data/semicon.npz',x=a.values[ix],y=(b[0].values[ix]==1))
a=table('water.zip','water-treatment.data',header=None,na_values='?')
# COD outlet >100 mg/L, study criterion only; upstream raw measurements only.
y=a[25];valid=y.notna()
ix=np.argsort(pd.to_datetime(a[0].str[2:],dayfirst=True,format='%d/%m/%y').values[valid],kind='stable')
np.savez_compressed('data/agua.npz',x=a.loc[valid,1:22].values[ix],y=(y[valid].values[ix]>100))
with zipfile.ZipFile('data/concrete.zip') as z:a=pd.read_excel(z.open('Concrete_Data.xls'))
# Historical V used same data; age holdout only, not novel independent dataset
np.savez_compressed('data/hormigon.npz',x=a.iloc[:,:8].values,y=(a.iloc[:,8].values<20),age=a.iloc[:,7].values)
