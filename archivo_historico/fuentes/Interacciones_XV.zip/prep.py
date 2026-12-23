from datos import *
def save(name,x,y,split=None,shuffle=False):
 x=np.asarray(x);y=np.asarray(y,dtype=int)
 if shuffle:
  ix=np.random.default_rng(515).permutation(len(y));x=x[ix];y=y[ix]
 assert np.isfinite(x).all()
 np.savez_compressed(name+'.npz',x=x,y=y,split=split or len(y)//5*2)
 print(name,len(y),y.sum(),flush=True)
for nm,a,c,b,t in datasets():
 if nm=='potencia':save('electricidad',np.round(a[:,1]*a[:,2]/10),b>=8000)
 if nm=='vuelos':save('aviacion',a[:,0],b>=180)
 if nm=='bosque':save('forestal',-a[:,0],b==1)
a=np.load('nuevo.npy').astype(int);save('agricultura',a[:,2]+a[:,3],a[:,1]>=2200,int(sum(a[:,0]<=2020)))
z=np.load('estaciones.npz');a=np.vstack([z['meteo'],z['saale']]).astype('i8')
save('meteorologia',np.round(a[:,0]*a[:,1]/1000),a[:,3]>=2200,len(z['meteo']))
a=pd.read_csv('housing.csv');save('inmobiliario',a.median_income,a.median_house_value>=500000,shuffle=True)
a=pd.read_csv('diamonds.csv');save('joyeria',a.carat,a.price>=15000,shuffle=True)
with zipfile.ZipFile('wine.zip') as f:a=pd.concat([pd.read_csv(f.open(k),sep=';') for k in f.namelist() if k.endswith('.csv')])
save('vino',a.alcohol,a.quality>=8,shuffle=True)
with zipfile.ZipFile('steel.zip') as f:a=np.loadtxt(f.open('Faults.NNA'))
save('acero',-a[:,4],a[:,30],shuffle=True)
with zipfile.ZipFile('bank.zip') as z, zipfile.ZipFile(io.BytesIO(z.read('bank.zip'))) as f:a=pd.read_csv(f.open('bank-full.csv'),sep=';')
save('banca',a.duration,a.y=='yes',shuffle=True)
