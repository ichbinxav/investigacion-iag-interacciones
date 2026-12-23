"""Cota por recuento: zonas de abastecimiento sin ningun resultado por encima de un corte.
Fuente: Ministerio de Sanidad, informe de agua de consumo 2024, Anexo III (tablas "Datos generales" y "por intervalos").
Cada fila: Z zonas controladas, VP, corte (tope de la clase inferior), N determinaciones, clases por encima del corte."""
import json, itertools, random
F = {
 "antimonio":(7766,10,5,43254,[19,0,1]), "arsenico":(7817,10,5,44873,[979,257,51,5]),
 "benceno":(7756,1,.5,41757,[301,1,1]), "benzo(a)pireno":(7750,.010,.005,41886,[852,5,3,1]),
 "cadmio":(7796,5,1,44911,[631]), "cobre":(7982,2,1,69948,[133,9,8,2]),
 "fluoruro":(7981,1.5,.7,47068,[1314,315,36,1]), "mercurio":(7772,1,.5,62521,[253,8]),
 "niquel":(7931,20,10,65448,[258,73,14,7]), "nitrito":(8262,.5,.10,139225,[3558,52,5,3]),
 "plomo":(8383,10,5,85721,[708,186,4]), "selenio":(7784,20,10,43286,[29,3]),
 "tri+tetracloroeteno":(7749,10,5,44463,[61,19,11,1]), "nitrato":(8179,50,10,99604,[25210,1130,148]),
}
# suma de comprobacion: clases por debajo del corte publicadas
B = {"antimonio":27594+15640,"arsenico":25034+18547,"benceno":27073+14381,"benzo(a)pireno":26724+14301,
 "cadmio":29181+15099,"cobre":45549+24247,"fluoruro":17903+27499,"mercurio":27471+34789,"niquel":39966+25130,
 "nitrito":67973+67634,"plomo":50754+25919+8150,"selenio":26328+16926,"tri+tetracloroeteno":28237+16134,"nitrato":15935+57181}
out=[]
for p,(Z,VP,c,N,al) in F.items():
    K=sum(al); r=dict(parametro=p,zonas=Z,corte_sobre_VP=round(c/VP,3),por_encima=K,min_zonas_limpias=max(0,Z-K),
        min_pct=round(100*max(0,Z-K)/Z,1),pct_determinaciones_bajo_corte=round(100*(1-K/N),2),descuadre=N-K-B[p])
    out.append(r); print(r)
json.dump(out,open("cota_zonas.json","w"),ensure_ascii=False,indent=1)
# comprobacion exhaustiva del lema: 3 zonas, hasta 2 resultados cada una (0 bajo, 1 alto)
op=[t for n in (1,2) for t in itertools.product((0,1),repeat=n)]
m=0; igual=0
for z in itertools.product(op,repeat=3):
    K=sum(map(sum,z)); l=sum(1 for t in z if not any(t)); assert l>=3-K; m+=1; igual+= l==max(0,3-K)
print("casos",m,"alcanzan la cota",igual)
