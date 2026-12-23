import csv,re
F=list(csv.DictReader(open('filas_matriz/FILAS_COGNITION_ZERO.csv',encoding='utf-8-sig'),delimiter=';'))
for r in F:
    t=r['Resultado']+r['Comparador']+r['Hallazgo']+r['Límites']
    if re.search(r'60,32|64,82|45,29|79,60|28\.204|66,57|68,58|65,60|CSR',t) or 'h82·H75' in r['Versión'] or 'H74' in r['Versión']:
        print('##',r['Versión'],'[',r['Signo'],r['Estado'],']\n HAL',r['Hallazgo'],'\n COM',r['Comparador'],'\n RES',r['Resultado'],'\n LIM',r['Límites'],'\n F',r['Archivos'][:200])
