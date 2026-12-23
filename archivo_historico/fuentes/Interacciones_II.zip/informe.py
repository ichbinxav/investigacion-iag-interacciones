"""Genera un HTML autónomo con los resultados calculados."""
import json,csv,os,sys
from pathlib import Path
os.chdir(Path(__file__).parent)
def read(k):return Path(k).read_text(encoding='utf-8')
def obj(k):return json.loads(read('resultados/'+k+'.json'))
def n(x,d=2):return f'{x:.{d}f}'.replace('.',',')
def row(values,flag=False):return ('<tr class="best">' if flag else '<tr>')+''.join('<td>'+x+'</td>' for x in values)+'</tr>'
q=obj('cuantica')['medias'];cot=obj('cotas')
quant=''.join(row([j]+[n(100*v)+' %' for v in [r['azar'],r['individual'],cot[j]['logrado'],r['optima']]],j=='4') for j,r in q.items())
tags=['BF16 en la salida','4 bits uniformes','3 bits uniformes','Al azar','Error de los pesos','Individual','Conjunta','80 % individual y 20 % conjunta']
qr=''.join(row([tag,n(r['bits_cabeza'],3),n(r['rmse_prueba'],3),n(r['PPL']),n(r['acierto'])+' %'],tag=='Conjunta') for tag,r in zip(tags,obj('resumen_qwen')['medias']))
series=[dict(val=float(r['autovalor_min']),nombres=r['cuarteto']) for r in csv.DictReader(read('resultados/diseno_olfato.csv').splitlines()) if r['n']=='0']
assert len(series)==4
v=obj('validacion');joint=[r for r in v['contrastes'] if r['nuevo']=='conjunta' and r['base']=='individual']
reg=[r for r in v['contrastes'] if r['nuevo']=='regularizada' and r['base']=='individual']
assert len(joint)==len(reg)==6 and all(24*r['gana_rmse']==r['n'] for r in joint)
assert all((r['delta_ppl']>0)==(r['n']==144) for r in joint)
assert all(r['bajo']<r['delta_ppl']<0<r['alto'] for r in reg)
text='La elección conjunta redujo el error de salida en los 28 fragmentos con los tres cuerpos. En cambio, la perplejidad bajó en la muestra de 528 predicciones y subió en la de 144 con los tres cuerpos. En Paths, los cambios fueron −1,63 % y +2,28 %. <strong>La regla 80/20 fue más estable</strong>. Su perplejidad bajó entre el 0,52 % y el 1,44 % en las seis comparaciones frente a la regla individual. Todos sus intervalos del 95 % incluyen cero. Elegir esta variante para una prueba futura es una decisión exploratoria.'
data=dict(trios=obj('teorema')['ejemplos'],cotas=cot,limites=obj('limites'),q=q,valid=v,dig=obj('resumen_digitos'),series=series)
html=read('plantilla.html')
for k,val in dict(CSS=read('estilo.css'),SCRIPT=read('interactivo.js'),JSON=json.dumps(data,ensure_ascii=False,separators=(',',':')),TABQ=qr,QSIM=quant,VALIDACION=text).items():html=html.replace('@@'+k+'@@',val)
assert '@@' not in html
out=Path(sys.argv[1] if len(sys.argv)>1 else 'Interacciones_II.html')
out.write_text(html,encoding='utf-8')
print(out,len(html))
