import json; exec(open('../buscadores/prueba.py').read().split("if __name__")[0]); out={}
for nom,m in (('digitos',32),('decreciente',64)):
    X,QA,QE,QC=datos(nom); C,a=kmeans(X,m); ra=np.sqrt(d2(X,C)[np.arange(len(X)),a]); tam=np.bincount(a,minlength=m)
    rad=np.array([ra[a==j].max() if tam[j] else 0 for j in range(m)]); CC=np.sqrt(d2(C,C))+1e-12; np.fill_diagonal(CC,np.inf)
    G=d2(QE,C); dk=np.sqrt(np.partition(d2(QE,X),K-1,1)[:,K-1]); r={x:[] for x in ('original_en_orden','original_por_lista','todos_los_pares','mas_radio','mas_anillo_por_vector')}
    for q in range(len(QE)):
        f=G[q].argmin(); h1=np.maximum((G[q]-G[q,f])/(2*CC[f]),0); h1[f]=0; h2=np.maximum(((G[q][:,None]-G[q][None])/(2*CC)).max(1),0); h3=np.maximum(h2,np.sqrt(G[q])-rad)
        o=np.argsort(G[q]); suf=np.minimum.accumulate(h1[o][::-1])[::-1]; r['original_en_orden'].append(tam[o][suf<=dk[q]].sum())
        for z,h in (('original_por_lista',h1),('todos_los_pares',h2),('mas_radio',h3)): r[z].append(tam[h<=dk[q]].sum())
        r['mas_anillo_por_vector'].append(((h3[a]<=dk[q])&(abs(np.sqrt(G[q])[a]-ra)<=dk[q])).sum())
    out[nom]={z:round(float(np.mean(v))/len(X),3) for z,v in r.items()}; print(nom,out[nom],flush=True)
json.dump(out,open('p2.json','w'),indent=1)
