"""Junta las filas, comprueba formato, cifras frente a la fuente y aritmetica, cruza con las 338 y escribe los CSV.
Uso: python -I generar.py BASE  (BASE = carpeta scratch-2026-12-22-bc9e4d)"""
import sys,csv,re,json,math,collections,hashlib,os
B=sys.argv[1];D=B+'/agentes/filas_matriz'
exec(open(D+'/filas_a.py').read());exec(open(D+'/filas_b.py').read());exec(open(D+'/filas_c.py').read());exec(open(D+'/filas_d.py').read())
C=B+'/cognition_zero/';FU={'T':'COGNITION_ZERO_Traspaso_Maestro.md','E':'chats/existencia_de_la_IAG.txt','N':'chats/novelas_decadentes_y_COGNITION.txt','P':'chats/teoria_de_probabilidades_H121_H140.txt'}
TX={k:open(C+v,encoding='utf-8').read().split('\n') for k,v in FU.items()}
RU={k:'cognition_zero/'+v for k,v in FU.items()}
import zipfile
W=os.path.expanduser('~')+'/Downloads/'  # solo lectura
TX['C']=open(C+'cognition_01/RESULTADO.md',encoding='utf-8').read().split('\n');RU['C']='cognition_zero/cognition_01/RESULTADO.md'
TX['I']=open(W+'COGNITION_ZERO_H140_Informe.md',encoding='utf-8').read().split('\n');RU['I']='Descargas/COGNITION_ZERO_H140_Informe.md'
TX['V']=zipfile.ZipFile(W+'COGNITION_ZERO_H118_V2.zip').read('COGNITION_ZERO_H118_V2/README.md').decode().split('\n');RU['V']='Descargas/COGNITION_ZERO_H118_V2.zip::README.md'
DIV={'1':'1. IA','2':'2. Imagen y fotónica','4':'4. Sensores y telemetría','F':'Fundamentos comunes'}
M=list(csv.DictReader(open(B+'/MATRIZ_INTERACCIONES.csv',encoding='utf-8-sig'),delimiter=';'));COL=list(M[0]);assert len(M)==338
PAL={w:i for i,w in enumerate('cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis'.split())}
PAL.update({'una':1,'un':1,'veinte':20,'cien':100,'ningún':0,'ninguna':0,'decimosexta':16,'tercer':3,'cuarto':4,'doble':2})
SUP=str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉','-01234567890123456789')
def nums(t,ambos=False):
    "numeros normalizados; ambos=True admite tambien punto decimal ingles"
    s=set();t=t.translate(SUP).replace('\\','')
    for x in re.findall(r'\d+(?:[.,]\d+)*',t):
        if re.fullmatch(r'\d{1,3}(\.\d{3})+(,\d+)?',x):
            s.add(float(x.replace('.','').replace(',','.')))
            if ambos and x.count('.')==1 and ',' not in x:s.add(float(x))
        else:
            for p in ([x.replace(',','.')] if x.count(',')+x.count('.')==1 else re.split('[.,]',x)):s.add(float(p))
    if ambos:
        for w in re.findall(r'\w+',t.lower()):
            if w in PAL:s.add(float(PAL[w]))
    return s
def rangos(fu):
    for r in fu.split():
        a,*b=r[1:].split('-');yield r[0],int(a),int(b[0]) if b else int(a)
for f in FILAS:
    for k,x,y in rangos(f['fu']):assert 1<=x<=y<=len(TX[k]),(f['ver'],k,x,y,len(TX[k]))
def texto(fu):return '\n'.join('\n'.join(TX[k][a-1:b]) for k,a,b in rangos(fu))
es=lambda v:(f'{v:.4f}'.rstrip('0').rstrip('.')).replace('.',',')
cat=lambda f:(m:=re.match(r'CZ H(\d+)',f['ver'])) and int(m[1])<=64 and 'paquete' not in f['ver']  # catalogo H1-H64: solo chat
filas=[];pend=[];nar=0;malas=[]
for i,f in enumerate(FILAS,1):
    t=texto(f['fu']);falt=[x for c in ('res','comp') for x in sorted(nums(f[c])-nums(t,True))]
    if falt:pend.append((i,f['ver'],falt))
    ok=[]
    for e in f['ar']:
        v=eval(e[0],{'__builtins__':{}});tol=e[2] if len(e)>2 else .011
        nar+=1
        if abs(v-e[1])>tol:malas.append((f['ver'],e[0],v,e[1]))
        ok.append(es(e[1]))
    arch=' | '.join(f"{RU[k]}::líneas {a}-{b}" if a!=b else f"{RU[k]}::línea {a}" for k,a,b in rangos(f['fu']))
    como=f['como'] or 'Leído en la fuente; todas las cifras de Comparador y Resultado localizadas en ella por programa. '+('Sin código ni datos en los ZIP recibidos.' if cat(f) else 'Hay código en los ZIP recibidos, pero aquí no se ha ejecutado.')
    como=como.strip()
    if ok:como+=' Aritmética recalculada con las cifras publicadas: '+'; '.join(ok)+'.'
    filas.append(dict(zip(COL,[f['ver'],DIV[f['div']],f['tipo'],f['hal'],f['hip'],f['comp'],f['res'],arch,f['resp'],f['estado'],como,f['signo'],f['lim']])))
for k in ('Tipo','Respaldo','Estado','Signo','División'):
    voc={m[k] for m in M};assert all(x[k] in voc for x in filas),k
assert len({(x['Versión']) for x in filas})==len(filas),'version repetida'
def escribe(n,cab,rows):
    with open(D+'/'+n,'w',encoding='utf-8-sig',newline='') as h:
        w=csv.writer(h,delimiter=';',lineterminator='\r\n');w.writerow(cab);w.writerows(rows)
escribe('FILAS_COGNITION_ZERO.csv',COL,[[x[c] for c in COL] for x in filas])
# rival automatico del cruce: TF-IDF por palabras sobre hallazgo, hipotesis, comparador, resultado y limites
PAR=set('de la el en y a los las que con un una por se no del para al lo es su más sin sobre frente si como o hasta cada ni pero menos dos solo entre son'.split())
tok=lambda x:[w[:7] for w in re.findall(r'[a-záéíóúñü]{3,}',' '.join(x[c] for c in ('Hallazgo','Hipótesis','Comparador','Resultado','Límites')).lower()) if w not in PAR]
docs=[collections.Counter(tok(x)) for x in M+filas];df=collections.Counter(w for d in docs for w in d);N=len(docs)
def vec(d):
    v={w:(1+math.log(c))*math.log(N/df[w]) for w,c in d.items()};n=math.sqrt(sum(a*a for a in v.values()));return {w:a/n for w,a in v.items()}
V=[vec(d) for d in docs];VM,VF=V[:338],V[338:]
cos=lambda a,b:sum(x*b.get(w,0) for w,x in a.items())
cr=[];top=[]
for i,(f,x,v) in enumerate(zip(FILAS,filas,VF),1):
    s=sorted(((cos(v,m),j+2) for j,m in enumerate(VM)),reverse=True);pos={l:(r,c) for r,(c,l) in enumerate(s,1)}
    for rel,l,n in f['cr']:
        cr.append([i,x['Versión'],rel,l,M[l-2]['Versión'],M[l-2]['Hallazgo'],n,pos[l][0],f'{pos[l][1]:.3f}'.replace('.',',')])
    top+=[[i,x['Versión'],r,l,M[l-2]['Versión'],f'{c:.3f}'.replace('.',','),M[l-2]['Hallazgo'],'sí' if l in {q[1] for q in f['cr']} else 'no'] for r,(c,l) in enumerate(s[:3],1)]
# cita literal: linea de la fuente que contiene mas cifras de Resultado
ci=[]
for i,f in enumerate(FILAS,1):
    n=nums(f['res']);best=max(((len(n&nums(TX[k][l-1],True)),len(TX[k][l-1])>20,-l,k) for k,a,b in rangos(f['fu']) for l in range(a,b+1)))
    l=-best[2];ci.append([i,f['ver'],RU[best[3]],l,best[0],len(n),TX[best[3]][l-1].strip()[:600]])
escribe('CITAS.csv',['Fila CZ','Versión CZ','Archivo','Línea','Cifras de Resultado en esa línea','Cifras de Resultado','Cita literal (máx. 600 caracteres)'],ci)
escribe('CRUCE_CON_MATRIZ.csv',['Fila CZ','Versión CZ','Relación','Línea en MATRIZ_INTERACCIONES.csv','Versión matriz','Hallazgo matriz','Por qué','Puesto automático','Parecido automático'],cr)
escribe('PARECIDOS_AUTOMATICOS.csv',['Fila CZ','Versión CZ','Puesto','Línea matriz','Versión matriz','Parecido','Hallazgo matriz','Marcado a mano'],top)
cta=lambda k:dict(collections.Counter(x[k] for x in filas))
res={'filas':len(filas),**{k:cta(k) for k in ('Estado','Respaldo','Signo','Tipo','División')},'aritmetica_comprobada':nar,'aritmetica_mala':malas,'cifras_sin_localizar':pend,'cruces':dict(collections.Counter(c[2] for c in cr)),'filas_con_cruce':len({c[0] for c in cr}),'cruces_en_top10_automatico':sum(c[7]<=10 for c in cr)}
json.dump(res,open(D+'/comprobacion.json','w'),ensure_ascii=False,indent=1);print(json.dumps(res,ensure_ascii=False,indent=1))
