"""Download exact UCI public archives or use a local cache, then produce numerical tables."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
from pathlib import Path
import numpy as np,pandas as pd,io,zipfile,hashlib,urllib.request,json
p=Path(__file__).parent;src=p/'tmp';src.mkdir(exist_ok=True)
(p/'datos').mkdir(exist_ok=True)
sources={
 'power':('294/combined+cycle+power+plant','cc7b2a4977c0a44e8221c91d9a7e5746b3c68186cff7e5c61c70af6432b98c7a'),
 'concrete':('165/concrete+compressive+strength','dad85d14de8aee4e07479daa774e6b569a313715b71a3b92c95a07cf91c2c9a7'),
 'wine':('186/wine+quality','3ed56667f4b828242bd732d7d1dd7f2861e54432239d7fa63877014cbb0304d4'),
 'bike':('275/bike+sharing+dataset','b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401'),
 'air':('360/air+quality','d4a64013fb385288a8a48d9d193ca7079b2e1bbddf6f8d458feb8c08ab2b8a2a'),
 'abalone':('1/abalone','755a6a67c5b266961a3f149ea13be2cfb6e6c727e48cee3c83bc0b4526210ee4')}
def archive(k):
    url,digest=sources[k]
    dest=src/(k+'.zip')
    if not dest.exists():
        with urllib.request.urlopen('https://archive.ics.uci.edu/static/public/'+url+'.zip',timeout=80) as f:raw=f.read()
        dest.write_bytes(raw)
    assert hashlib.sha256(dest.read_bytes()).hexdigest()==digest
    return zipfile.ZipFile(dest)
def write(key,df):
    assert not df.isna().any().any() and np.isfinite(df.to_numpy(dtype=float)).all()
    df.to_csv(p/'datos'/(key+'.csv'),index=False,float_format='%.10g')
    print(key,df.shape,df.columns.to_list(),flush=True)
def main():
    write('power',pd.read_excel(io.BytesIO(archive('power').read('CCPP/Folds5x2_pp.xlsx')),sheet_name=0))
    df=pd.read_excel(io.BytesIO(archive('concrete').read('Concrete_Data.xls')))
    df.columns=['cement','slag','ash','water','plasticizer','coarse','fine','age','MPa']
    write('concrete',df)
    df=pd.read_csv(archive('wine').open('winequality-red.csv'),sep=';')
    df.columns=['fixed','volatile','citric','sugar','chlorides','freeSO2','totalSO2','density','pH','sulphates','alcohol','score']
    write('wine',df)
    df=pd.read_csv(archive('bike').open('hour.csv'))
    write('bike',df[['season','yr','hr','workingday','weathersit','temp','atemp','hum','windspeed','cnt']])
    df=pd.read_csv(archive('air').open('AirQualityUCI.csv'),sep=';',decimal=',',encoding='latin-1')
    df=df[['PT08.S1(CO)','PT08.S2(NMHC)','PT08.S3(NOx)','PT08.S4(NO2)','PT08.S5(O3)','T','RH','AH','CO(GT)']].replace(-200,np.nan).dropna()
    df.columns=['S1','S2','S3','S4','S5','T','RH','AH','CO']
    write('air',df)
    df=pd.read_csv(archive('abalone').open('abalone.data'),names=['sex','length','diameter','height','whole','shucked','viscera','shell','rings'])
    df['sex']=df.sex.map({'I':0,'F':1,'M':2});write('abalone',df)
if __name__=='__main__':main()
