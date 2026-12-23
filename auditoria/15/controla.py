"""Control antes/despues: cada afirmacion que la fuente desmiente o que falta. Uso: controla.py documento_IAG documento_INVENTARIO"""
import sys,re,os
a,b=(open(x).read() for x in sys.argv[1:3])
F=[('H90: «con 16 no fallo ninguno»',a,r'al azar por acción no falló ninguno \|',1),('faltan XV, XX, XLIV, LI, LVIII, LIX',a,r'Faltan originales de Interacciones \(XV',1),
('Q22 sin decir que falla con ruido',a,r'1 % de respuestas equivocadas',0),('83 % sin decir que es la misma vara',a,r'con la misma vara',0),('BM25 mas barato, omitido',a,r'BM25',0),
('WL28: 0,8 % del modelo, omitido',a,r'0,8 % del modelo',0),('12 preguntas donde bastan 7',a,r'uno, 12 preguntas la reparan',1),('automejora «sin construir»',a,r'aprender\.\*\* Sin construir',1),
('ventanas, no citada',a,r'ventanas/DEMOSTRACION',0),('phi_core, no citado',a,r'phi_core/CRITERIO',0),('(R) sobre cifras del refutador, sin avisar',a,r'nadie intentó tumbarlas aparte',0),
('H65: rutas mas largas, omitido',a,r'rutas salen más largas',0),('5 comprobaciones sin su condicion',a,r'en el 60 % de los casos',0),('no revisadas: faltan H70 y H100',a,r'H100 \(calibración\)',0),
('579 sin decir que es Jordan y 3 bits',a,r'Gauss de Jordan',0),('INV: 445 de 450 «no aparece»',b,r'no aparece en nuestros archivos',1),('INV: solo faltan XXXIII y XLIII sin decir lo demas',b,r'están también X a XX',0),
('INV: filas sin decir como se cuentan',b,r'cabecera es la fila 1',0),('INV: 1/(f+1) sin su contraejemplo',b,r'hay contraejemplo',0),('INV: 0 % sin decir que es con 3 bits',b,r'\*\*0 %\*\* con 3 bits',0)]
m=[n for n,t,r,malo in F if bool(re.search(r,t))==bool(malo)]
print('defectos presentes',len(m),'de',len(F));[print('  -',x) for x in m]
rot=0
for p in sys.argv[1:3]:
    for l in re.findall(r'\]\(([^)]+)\)',open(p).read()):
        if not l.startswith('http') and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(p)),l)):rot+=1;print('enlace roto',l)
print('enlaces rotos',rot)
