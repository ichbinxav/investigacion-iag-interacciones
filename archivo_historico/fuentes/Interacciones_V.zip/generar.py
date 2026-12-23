from pathlib import Path
import numpy as np,json,csv
p=Path(__file__).parent;R=p/'resultados';out=p/'output';out.mkdir(exist_ok=True)
def data(n):return json.loads((R/(n+'.json')).read_text())
labels={
 'power':['Central eléctrica','MW','Temperatura ambiente|Vacío de escape|Presión atmosférica|Humedad relativa','C5002N'],
 'air':['Calidad del aire · CO','mg/m³','S1|S2|S3|S4|S5|Temperatura|Humedad relativa|Humedad absoluta','C59K5F'],
 'concrete':['Resistencia del hormigón','MPa','Cemento|Escoria|Cenizas|Agua|Superplastificante|Árido grueso|Árido fino|Edad','C5PK67'],
 'wine':['Vino tinto','puntos','Acidez fija|Acidez volátil|Ácido cítrico|Azúcar residual|Cloruros|SO₂ libre|SO₂ total|Densidad|pH|Sulfatos|Alcohol','C56S3T'],
 'abalone':['Abulón','anillos','Sexo o inmadurez|Longitud|Diámetro|Altura|Peso total|Peso de la carne|Peso de vísceras|Peso de concha','C55C7W'],
 'bike':['Alquiler de bicicletas','bicis/h','Estación|Año|Hora|Laborable|Tiempo atmosférico|Temperatura|Sensación térmica|Humedad|Viento','C5W894']}
front=list(csv.DictReader((R/'fronteras.csv').open()))
fields=[]
for k,(name,u,cols,doi) in labels.items():
    d=data(k);z=np.load(R/(k+'.npz'))
    fields.append(dict(name=name,u=u,cols=cols.split('|'),doi=doi,span=round(d['scale']*10000),full=d['full']['mae'],
      test=d['te'],grid=d['grid'],calls=data('cortes')[k]['calls'],key=k,feat=d['features'],
      mae=[float(v['holdout_mae']) for v in front if v['case']=='model' and v['dataset']==k],
      w={uk:z[uk].tolist() for uk in ('width','missing1','corrupt1','observed')}))
model=data('power')
z=np.load(R/'power.npz')
G=z['full'];T=z['inputs']
observed=np.zeros((6,6),int);np.add.at(observed,tuple(T[:,:2].T),1)
L=G.min((2,3));U=G.max((2,3))
assert np.array_equal(L+U,np.squeeze(z['reconstruction']))
cuts=[model['cuts'][x]['right_endpoints'] for x in ('AT','V')]
with open(R/'central_reducida.csv','w',encoding='utf-8',newline='') as h:
    writer=csv.writer(h);writer.writerow(['AT_min_excl','AT_max_incl','V_min_excl','V_max_incl','full_min_MW','full_max_MW','midpoint_MW','bound_MW','real_rows'])
    for i,j in np.ndindex(6,6):
        x,y=cuts;l=L[i,j];u=U[i,j]
        writer.writerow([(['']+x)[i],(x+[''])[i],(['']+y)[j],(y+[''])[j],l/10000,u/10000,(l+u)/20000,(u-l)/20000,observed[i,j]])
payload=dict(power=dict(cuts=cuts,lo=L.tolist(),hi=U.tolist(),obs=observed.tolist()),fields=fields,house=data('conjunto'),labels=data('habitaciones')['zones'])
doc=(p/'informe.html').read_text(encoding='utf-8').replace('/*PAYLOAD*/',json.dumps(payload,separators=(',',':'),ensure_ascii=False))
(out/'Interacciones_V.html').write_text(doc,encoding='utf8')
