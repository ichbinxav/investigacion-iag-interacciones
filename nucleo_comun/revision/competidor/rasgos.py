"""Rasgos por documento y por frase para los competidores de documentos/selector. Guarda por separado desarrollo y examen."""
from comun import *
import pickle, re, collections, math
ad=B.app('documentos'); sl=B.app('selector'); D,E=B.reparto('documentos',ad); assert [r['id'] for r in ad.R]==[r['id'] for r in sl.R]; assert (D,E)==B.reparto('selector',sl)
pal=lambda s: re.findall(r'\w+',s.lower())
def caso(i):
    r=sl.R[i]; o,b,t,h,cita,enq,comp,q,W,tot=ad.pre(i); U,c,ev,*_=sl.pre(i); nd=len(t); top=max(b)+1e-9
    # orden por enlaces completo
    e=ad.inicio(i); pasos=[]
    while ad.acciones(e): pasos.append(ad.rasgos(e)); e=ad.aplica(e,'enlace')
    orden=list(e[1]); rk=np.argsort(orden); rb=np.argsort(o); cita=np.array(cita); FD=[]; dd=[{j for j,_ in u} for u in U]
    for j in range(nd):
        FD.append([rk[j],rb[j],b[j]/top,enq[j],cita[:,j].max(),cita[orden[0]][j],cita[orden[1]][j],cita[j].max(),t[j],comp,max(enq),sum(x>.9 for x in enq),int(i>=0 and r['id'].startswith('wiki')),*[int(j in dd[k]) for k in range(1,6)],*[len(dd[k]) for k in range(1,6)],len(r['ts'][j])])
    # frases: el texto entero de cada documento no guarda cortes, así que solo se usan posición, longitud y planes
    FS=[]; ids=[]
    for j in range(nd):
        for k in range(len(r['ts'][j])):
            pl=[int((j,k) in U[m]) for m in range(1,6)]; ids.append((j,k)); FS.append(FD[j]+[k,r['ts'][j][k],r['ts'][j][k]/max(1,sum(r['ts'][j])),*pl,sum(1 for x in U[1] if x[0]==j),sum(1 for x in U[4] if x[0]==j),*[len(u) for u in U[1:6]]])
    return dict(i=i,id=r['id'],pasos=np.array(pasos,'f4'),orden=orden,tok=np.array(t,float),hace=h,ev=ev,FD=np.array(FD,'f4'),FS=np.array(FS,'f4'),ids=ids,ts=np.array([r['ts'][j][k] for j,k in ids],float),tt=np.array(r['tt'],float),U=U,c=np.array(c,float),RS=np.array([sl.rasgos((i,k)) for k in range(7)],'f4'),dd=dd)
if __name__=='__main__':
    for nom,X in (('des',D),('exa',E)): pickle.dump([caso(i) for i in X],open(os.path.join(AQUI,f'rasgos_{nom}.pkl'),'wb'))
