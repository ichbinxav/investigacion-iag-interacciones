import json
from math import comb,log,log2,ceil
for n,c in ((101,51),(101,60),(101,75),(101,90)):
    m=n//2; v=comb(c,m+1)/comb(n,m+1); print(n,c,"v=%.3g"%v,"bits minimos %.2f"%log2(1/v),"bastan",ceil(log2(ceil(n*log(2)/v))))
B=json.load(open("resultados.json"))["B"]
a=[r["ahorro"] for r in B]; t=[1-r["suelo_lecturas"]/r["rivales"][r["rival"]] for r in B]; l=[(5*r["rivales"][r["rival"]]-r["bits_pista"]) for r in B]
b=[1-r["un_bit_respuesta"]/r["rivales"][r["rival"]] for r in B]
print("ahorro bits",[round(x,3) for x in a],sum(a)/10); print("techo lecturas",[round(x,3) for x in t],sum(t)/10)
print("lecturas con pista vs rival",[round(1-(r["bits_pista"]-r["h"])/r["bits_rival"],3) for r in B]); print("pista=respuesta, lecturas",[round(x,3) for x in b])
print("relecturas para amortizar 320 bits de leer entera + sin contar elegir",[round(320/x) for x in l])
