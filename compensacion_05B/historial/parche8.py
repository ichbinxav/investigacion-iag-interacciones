p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/brazo.py';s=open(p).read()
def c(a,b):
 global s;assert s.count(a)==1,a;s=s.replace(a,b)
c("def evalua(ids):\n","def evalua(ids):\n ctypes.CDLL(None).malloc_zone_pressure_relief(None,ctypes.c_size_t(0))\n")
c("[evalua(d[k:k+214]) for k in range(0,len(d),214)]","[evalua(d[k:k+107]) for k in range(0,len(d),107)]")
c("l=evalua(tokens('cal')[160:224])","l=np.concatenate([evalua(tokens('cal')[a:a+32]) for a in(160,192)])")
open(p,'w').write(s)
p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/PROTOCOLO.md';s=open(p).read()
s=s.replace("## ","## ")+"""
**Notas de ejecución fijadas antes del examen.** Se calcula en MPS con piezas de menos de 10 MB por el límite de 1,5 GB de memoria. Los tokens salen de `ids_cal.npy` e `ids_examen.npy`. Los códigos viven en RAM y toda evaluación decodifica desde ellos; de cada brazo quedan sus bytes exactos y el SHA-256 de la carga. Orden: orig, comp3, codec3, comp4, codec4, comp2, codec2, gptq4, gptq3, gptq_of, awq_of, rtn4, rtn3, compn3, compn4, compn2, codecq3, codecq4, codecq2.
"""
open(p,'w').write(s)
