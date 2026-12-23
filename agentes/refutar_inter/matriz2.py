import csv
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig'),delimiter=';'))
F={r['Versión']:r for r in rd('filas_matriz/FILAS_COGNITION_ZERO.csv')};X=rd('../MATRIZ_INTERACCIONES.csv')
for r in rd('filas_matriz/CRUCE_CON_MATRIZ.csv'):
    if r['Relación']=='misma idea':
        n=int(r['Línea en MATRIZ_INTERACCIONES.csv'].split()[0].strip('línea ') or 0);x=X[n-2]
        print('##',r['Versión CZ'],'->',n,r['Versión matriz'],'| CZ:',F[r['Versión CZ']]['Hallazgo'][:170],'|',F[r['Versión CZ']]['Resultado'][:130],'| M:',x['Hallazgo'][:170],'|',x['Resultado'][:130])
print()
for k,r in F.items():
    if r['Estado']=='reproducido':print(k,'|',r['Cómo se comprobó'][:260])
