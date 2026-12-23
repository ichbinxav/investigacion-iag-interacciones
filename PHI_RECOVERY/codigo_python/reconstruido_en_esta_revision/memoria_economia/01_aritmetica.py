"""Aritmetica interna de PHI-01..10, 34..94, 114..120. Solo usa cifras del documento."""
import itertools, math
def pct(a,b): return 100*(b-a)/a
def show(t,a,b,dicho=None):
    print(f"  {t}: {a:,} -> {b:,}  {pct(a,b):+.2f} %  (x{b/a:.3f})"+(f"   documento: {dicho}" if dicho else ""))
print("PHI-03"); show("primero->segundo",6360,8007); show("primero->tercero",6360,28259)
print("PHI-41/42"); show("instr",1347,903); show("expans",2790,5580); print("   2790/930 =",2790/930," 5580/930 =",5580/930," 31*30 =",31*30)
print("PHI-49"); show("A->B",1934913,19188); show("B->C macros",19188,38376); show("B->D selectivo",19188,25584)
show("instr C",4838,3083); show("instr D",4838,3924)
print("   19188/3, 38376/6, 25584/4 =",19188/3,38376/6,25584/4)
def esprimo(n): return n>1 and all(n%k for k in range(2,int(n**.5)+1))
P=[p for p in range(5,100) if esprimo(p)]
for r in (1,2,3,4):
    s=[c for c in itertools.combinations(P,r) if sum(p*(p-1) for p in c)==6396]
    print(f"   6396 como suma de p(p-1) con {r} primos distintos 5..97:",s[:12],len(s))
print("   600 problemas = 3 x 200; busqueda media desde cero",1934913/600,"= fraccion del mapa medio x3:",1934913/600/(6396/3*3))
print("PHI-50"); show("ampliado",4824,3072); show("dinamico",4824,3183); print("   9549/3183 =",9549/3183)
print("PHI-51/52"); show("ops",1104953,587188,"46,86 %"); show("ms",405.08,377.53,"6,80 %"); print("   ops/problema",1104953/30000,587188/30000)
print("PHI-53/55"); show("ciclos",1773497,70058); show("PHI",1773497,11006); print("   por consulta",1773497/600,70058/600,11006/600)
print("PHI-56/58"); show("tabla->certificado",30300,30903); print("   30300/300 =",30300/300," 31907-30903 =",31907-30903,"(/100 aleatorias =",(31907-30903)/100,")")
print("PHI-59/61: 42^2+28^2 =",42**2+28**2,"(dice 2548); 42 = 7*6; 28 = 4!+4 =",math.factorial(4)+4)
print("PHI-62/64: 25^2 =",25**2,"(afines mod 5 con a=0 incluido); 4^2 =",16)
print("PHI-65/67"); show("sin aprendizaje",1119,556); show("con aprendizaje",1119,856)
print("PHI-68/70"); show("familia nueva",29672,71744,"+141,79 %"); print("   evolucion/base =",234848/29672)
print("PHI-71/73"); show("evolucionado",71945,101783); show("protegido 4:1",71945,89749,"cota teorica +25 %")
print("PHI-74/76"); show("protegido eval",78408,97977); show("compartido eval",78408,86289); show("protegido ms",97.15,122.18); show("compartido ms",97.15,133.97); show("compartido vs protegido ms",122.18,133.97)
print("PHI-77/78"); show("completa",111.28,60.39); show("selectiva",111.28,58.64); show("selectiva vs completa",60.39,58.64); print("   repetidas =",16000-8091,"  8091-40 =",8091-40,"(casi 8000 = la mitad exacta)")
print("PHI-79/81"); show("vs LRU",369695,322093); a=369695-322093; print("   ahorro",a,"-> hacen falta",1528267/a,"bloques de 16000 =",round(1528267/a*16000),"tareas; coste/tarea ent.",1528267/16/4000,"eval",322093/16000)
show("coste total con aprendizaje",369695,322093+1528267)
print("PHI-82/84"); show("coste",4167467,3217644); print("   descartados 35/40 =",35/40)
print("PHI-85/87: 256*4000 =",256*4000); show("ms",265,397); show("consultas",1024000,2008)
print("PHI-88/91: 1015333/(256*8000) =",1015333/(256*8000)," 1015333/(128*8000) =",1015333/(128*8000))
print("PHI-92/94: 256*400 =",256*400); show("fijo act.",102400,53553); show("adapt act.",102400,28993); show("fijo cons.",400,249); show("adapt cons.",400,221)
print("PHI-114/116: 480/16 =",480/16); show("ops",2709030,3234); show("ops+prep",2709030,3234+5304); print("   t medio",2709030/480," mult/pred",3234/480,"  5304 = 24*13*17 =",24*13*17)
print("PHI-117/118"); show("pasos",1656608,5808); show("ms",204.846,9.565); print("   t medio",1656608/300,"pasos/pred",5808/300,"  veces mas rapido",204.846/9.565)
print("PHI-119/120"); show("mult",186065,172831); show("ms",171.43,186.54); print("   mult/exponente",186065/2000,172831/2000,"  pow es",171.43/22.34,"x mas rapido que binario y",186.54/22.34,"x que PHI")
print("PHI-36: 6000/120 =",6000/120)
