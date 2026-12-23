"""Inserta las correcciones revisadas en la auditoria. No borra texto: pone cada nota junto a la frase. Aborta si una cita no esta en su linea."""
import csv, hashlib, shutil, sys
A='AUDITORIA_WEIGHTLAB.md'; D='agentes/contradicciones/'
antes=open(A,encoding='utf-8').read(); assert hashlib.sha256(antes.encode()).hexdigest().startswith('c9d97afb9ca13bb3'),'version inesperada'
L=antes.split('\n')
N={ # linea: nota
3:"WL27 se recuperó y se comprobó después: secciones 48 y 61.",
53:"F no se distingue de GPTQ: juntando los dos lotes, −0,85 % [−3,5; +2,1]. Además se eligió entre cinco variantes después de ver los resultados (secciones 19.5 y 28.6). Lo que sí se sostiene es que ocupa un 40 % menos que ese archivo. Donde abajo dice «con mejor perplejidad en un lote», léase «sin diferencia demostrada».",
99:"era cierto en los paquetes. La campaña local sí mide la salida: 73.338 tokens frente a 75.321 en 3.205 preguntas. Tampoco es ya cierto que el piloto de 3 preguntas sea lo único generativo.",
150:"llama.cpp se instaló después (sección 34).",
229:"son 25 aciertos frente a 26 y 28, de 512, sin intervalo. No se puede decir que empeore; la sección 49 lo deja en «casi igual». Vale también para las otras menciones de esta sección y para la tabla de 22.3.",
271:"este es un cuantizador antiguo. La comparación con el códec actual está en las secciones 31 y 57.",
273:"lo medido no es el error de los pesos, sino el de la salida de cada capa con entradas reales. Vale para todo este apartado y para la tabla de 22.3.",
297:"la diferencia de perplejidad es +0,10 % [−0,77; +1,00] en 8 ventanas, y 5 de 8 mejoran. No refuta nada: el error baja y no se detecta un cambio de perplejidad.",
495:"56 de las 70 pérdidas contienen la respuesta: es formato, no información perdida. El análisis está hecho en la sección 23.",
508:"son seis palabras, no cuatro; así cuadra el F1 de 0,50.",
539:"(1) GPTQ es +20,5 %, no +20,4 %. (2) Aquí solo se midieron dos métodos. Después, compn4 dio +1,49 % [0,99; 1,97] en los textos en inglés y +4,54 % de media en tres idiomas, comprimiendo solo capas internas. No está probado que el umbral del 2 % «solo tenga sentido» en un 7B.",
554:"ya se calculó: +276,69 % (sección 54).",
592:"el +1,0045 % se midió con el resto del modelo en 16 bits, y el +0,72 % de WL27 sobre GPTQ: no son la misma prueba. Sobre cuerpos comprimidos propios, Órbitas 11 da entre +1,00 y +1,28 %. El +0,72 % tampoco era demasiado optimista: el examen grande en inglés dio +0,41 % [0,35; 0,47] (sección 61).",
597:"es solo tamaño calculado. Nadie midió la calidad de esa combinación.",
601:"el modelo completo más pequeño puntuado en Órbitas 12 tiene 3,483 bits (sección 28).",
612:"resuelto en la sección 28: el 85 % del salto viene del menú de formatos.",
626:"solo es −1 en el lote A. En el B es −0,6 y con los dos juntos −0,9, con cinco puntos y casi todas las diferencias dentro del ruido. «Invalida» es excesivo; vale también para la tabla de 22.3.",
630:"lo falso es que el error conserve su dirección. La compensación entre bloques sí existe y es débil: 24 de 27 fronteras (secciones 36 y 52).",
652:"las diferencias son de 0,2 % y 0,02 % en 8 ventanas por lote. Lo medido es que ocupa menos y no se detecta pérdida.",
663:"no prueba nada sobre criterios: Órbitas 11 usaba un orden fijo, no un criterio de calidad (sección 28.2).",
686:"tres órdenes de magnitud es en Pythia-70M (3.119 veces). En Qwen 0,5B son 8 veces.",
691:"no se sostiene en general. En el 0,5B la tabla cuesta +14,6 % a 3 bits y +4,6 % a 4 con reparto uniforme; en el 7B, una salida sencilla de 4 bits cuesta +3,33 % en inglés. Puede salir barato con bastantes bits, calibración o buen reparto (secciones 51, 57 y 61).",
825:"el intervalo de WL20 es [−0,15; +8,46]. A su favor, mejora a AWQ un 9,0 % [4,1; 13,8].",
827:"la tabla pone 3,497 y 3,498: ninguno baja de 3,49.",
831:"no es una ley: en una muestra concreta la perplejidad puede bajar. El 2,27 % es solo de la muestra histórica de 144; en la adicional la diferencia es −0,07 %.",
907:"(1) **Vocabulario:** no sale «casi gratis»; depende de los bits, la calibración y el reparto (secciones 51, 57 y 61). (2) **Trellis:** no está demostrado que sea el mecanismo decisivo. Ese interruptor cambia tres cosas a la vez y las pruebas posteriores no ven que ninguna domine (secciones 31 y 70.2).",
920:"(1) **WL27:** el examen grande en inglés dio +0,41 % [0,35; 0,47], menos que el +0,72 %: el factor 1,6 a 2 no se confirma. Que la cabeza de Órbitas 11 sea mejor no está demostrado, porque nunca se compararon. (2) **Interacciones:** 46 de 116 es con coincidencia exacta; contando si contiene la respuesta, conserva 825 de 968. (3) **7B a 3 bits:** sí se probó y no cumple: Órbitas 11 dio +16,0 % frente al GPTQ oficial. A 3,498 bits, WL20 da +3,97 % [−0,15; +8,46].",
937:"la evidencia no llega a «no predicen». En la sección 57 el error ordena casi igual que la perplejidad. Lo correcto es que ninguno de los cuatro garantiza la calidad final.",
1002:"es un modelo de 0,5B, en un banco de desarrollo y con una referencia mala, porque el contexto completo lo confunde. Un filtro sencillo hace casi lo mismo (secciones 46 y 53). A favor: la mejora aguanta exigiendo la palabra entera y no es azar.",
1208:"ya se comparó (sección 61): WL27 empata con nuestro Q5_K en inglés (−0,07 % [−0,17; +0,04]) y pierde en cuatro de los otros cinco idiomas. El rival de 4 bits es propio, no GPTQ. Queda cerrado también 27.6.",
1210:"se sirve comprimido en la GPU de Apple con un programa propio y ahorra 738 MB (secciones 48 y 61). Sigue sin probarse en vLLM.",
1235:"medido en la sección 61: con una conversación no hay diferencia demostrada (192 ms frente a 199) y con 16 va un 8 % más lento. La horquilla era un cálculo teórico. **No usar «responde un 15 % más rápido».**",
1302:"solo es cierto para Órbitas 12. Órbitas 11 midió nueve modelos completos de 7B entre 2,6 y 3,4 bits; a 3,0 la perplejidad es 24,26, un 16,0 % peor que GPTQ.",
1355:"esa cifra es de 3,498 bits (WL20). A 3,0 bits, el 7B medido da +16 % y el 0,5B duplica la perplejidad.",
1530:"solo una parte. De la distancia, 0,125 bits son la escala de cada grupo, que los estados no tocan. A 3 bits, 64 estados mejoraron la perplejidad un 4,3 % (sección 68).",
1545:"las cifras no salen de la tabla de encima: suma 51,9 % y el producto da 61,5 %. No se puede concluir independencia sin recuperar los datos.",
1555:"con las cifras de esta misma sección (0,07764 y 0,0740) es un 4,9 %.",
1711:"los bloques 2 a 23 serían 22, no 21. Probablemente son del 3 al 23. Sin comprobar: no hay GGUF para verlo.",
1736:"no consta que los seis grupos se eligieran en ventanas distintas de las que los miden. Si fueron las mismas, la cifra está inflada. No se han encontrado los datos.",
1748:"son 10,96 MB, casi once.",
1752:"es al revés: 10,96 MB es menos que 14,72 MB (el 74 %).",
1760:"ya se calculó: +276,69 % (sección 54).",
1811:"el error acumulado solo baja en una frontera: sigue acumulándose. Un modelo y una calibración no contradicen a «toda la literatura».",
1821:"es peor en error interno (+14,7 %). En perplejidad no está demostrado: +0,53 % [−0,54; +1,48].",
1828:"frente al GPTQ oficial citado ahí es un 45,4 %; el 39 % es contra otro control. El 0,87 % tampoco está demostrado: [−2,07; +0,60].",
1940:"mezcla dos puertas. La de 3.157 es la lineal: +25/−14, p = 0,11, no demostrado. El +32/−15 es de la de árbol, con 3.151.",
1944:"frente al umbral fijo gana 4 y pierde 0 (p = 0,125): no demostrado. El otro contraste usa una referencia distinta.",
2056:"es correcto pero tiene poco efecto: el segundo candidato queda a 0,00000006 nats y gana el 53 % de los remuestreos (sección 49).",
2084:"lo medido es ±8,03 o ±14,53 puntos; el segundo queda fuera de «6 a 9».",
2098:"es entre 3,3 y 62: faltaba la fila de 3 bits de la propia tabla.",
2102:"esas ventanas son para comparar sin emparejar, y el proyecto sí emparejaba. Emparejando hacen falta de 16 a 589. No es «la distancia exacta».",
2129:"no es una confirmación independiente: es la misma suma de los mismos archivos de tokenizador (0,1860 bits).",
2142:"vale para ese banco. En la sección 34 se evaluó convirtiendo los pesos y coincidió al 0,011 %.",
2143:"la campaña completa no cabe, pero la capa de salida del 7B sí se examinó después (secciones 61 y 66).",
2167:"más abajo se cuentan cuatro derrotas. Además, estos dos son versiones de un mismo ensayo.",
2178:"cinco veces frente a una lectura simple. Frente al par con el que se compara son 2,47.",
2221:"sí se ha tocado: Glasgow, que se ensayó, es de ese régimen.",
2354:"la sección 59 no reproduce ni 157 ni 203. Lo citable son 18 encargos con cinco rondas y 136 con cincuenta eligiendo encargos.",
2472:"resuelto en la sección 61: la de 4 bits es claramente peor en inglés (+3,33 % frente a +0,41 %).",
2510:"depende de la calibración (sección 63): solo en inglés, +0,8 % de media en tres idiomas; con los tres idiomas, −12,9 %.",
2578:"esta tabla usa MiB y el resto del informe MB. En MB son 988, 262, 247 y 154. Pasa lo mismo en la sección 35.",
2582:"el límite de 4 bits es del programa de la campaña. Las secciones 51 y 57 usan el códec a 5 y 6 bits.",
2583:"faltan las dos cosas. A 2 bits y con los mismos bytes, mejorar el códec baja la perplejidad un 52,9 % (sección 67), aunque un bit más pesa todavía más.",
2764:"ya está publicado: VBQ reparte por frecuencia y SoftWater por sensibilidad (sección 62). No es una ventaja propia.",
2864:"ese Q5_K no estaba calibrado. La sección 64 retiró la comparación por injusta.",
3026:"solo en WikiText; en Wikipedia, con la misma calibración, sale un 2,2 % peor (sección 70). Los bytes internos son un 25,2 % menos, no un 24 %.",
3027:"en el examen se volvió derrota: 3 bits pierden por 1,90 % calibrando en inglés y por 0,78 % en tres idiomas (sección 70).",
3034:"hecha en la sección 70. También está medida ya la perplejidad de los 64 estados.",
3126:"separado en la sección 70.2.",
3129:"vale para la perplejidad y frente a gptqf4. Medido frente al original, en el examen de EXL3, quitar la rejilla sube la KL de 0,042 a 0,075: la rejilla sí pesa a 4 bits.",
}
CUBIERTAS={905:907,923:920,924:920}            # filas de la misma tabla que comparten nota
casos=list(csv.DictReader(open(D+'casos.csv',encoding='utf-8-sig')))
for c in casos:
    n=int(c['linea'])
    if n==3127: continue
    assert c['texto_actual'] in L[n-1],(n,'cita ausente'); assert n in N or n in CUBIERTAS,(n,'sin nota')
AV={ # avisos al empezar seccion
147:"**Foto antigua.** El disco, los programas instalados y el estado de la campaña han cambiado desde que se escribió.",
582:"**Leer con las secciones 28, 51, 57 y 61**, que corrigen varias conclusiones de esta: el reparto de Órbitas 11, el coste del vocabulario y la comparación de cabezas.",
894:"**Síntesis superada en parte.** Conclusiones vigentes: WL28 mejora a Q5_K calibrado en seis idiomas y empeora fuera de ellos (66); a 4 bits el códec gana a un GPTQ propio reforzado (70); frente a EXL3 no ganamos (71); WL27 no acelera (61); un 7B a 3 bits se probó y no cumple. De los pasos de 22.4 están hechos el 4 (sección 23) y el 5 (sección 28).",
1186:"**El argumento de velocidad de 27.5 quedó desmentido al medirlo** (sección 61). También están resueltos 27.3 y 27.6.",
1721:"**Los datos de esta sección no se han encontrado** y su pregunta central ya se midió en la sección 54.",
}
ins={}
def fin(n):
    i=n-1; s=L[i].lstrip()
    if s.startswith('#'): return i
    if s.startswith('|'):
        while i+1<len(L) and L[i+1].lstrip().startswith('|'): i+=1
        return i
    while i+1<len(L) and L[i+1].strip() and not L[i+1].lstrip().startswith(('- ','* ','#','|')) and not (L[i+1].lstrip()[:1].isdigit() and '. ' in L[i+1][:5]): i+=1
    return i
for n,t in N.items():
    s=L[n-1].lstrip(); lista=s.startswith(('- ','* ')) or (s[:1].isdigit() and '. ' in s[:5])
    t=t[0].upper()+t[1:]
    ins.setdefault(fin(n),[]).append(('   ' if lista else '')+'> **Corrección (23-12-2026).** '+t)
for n,t in AV.items(): assert L[n-1].startswith('## '); ins.setdefault(n-1,[]).insert(0,'> **Aviso (23-12-2026).** '+t)
S=[]
for i,l in enumerate(L):
    S.append(l)
    if i in ins:
        for t in ins[i]: S+=['',t]
        if i+1<len(L) and L[i+1].strip(): S.append('')
out='\n'.join(S)
# comprobaciones: quitando lo insertado queda el original; una nota por caso
i=0
for l in S:
    if i<len(L) and l==L[i]: i+=1
assert i==len(L),'se perdio texto original'
assert out.count('> **Corrección (23-12-2026).**')==len(N) and out.count('> **Aviso (23-12-2026).**')==len(AV)
if '--escribe' in sys.argv:
    shutil.copy(A,D+'AUDITORIA_antes_de_corregir.md'); open(A,'w',encoding='utf-8').write(out)
print(len(casos),'casos;',len(N),'notas;',len(AV),'avisos;',len(L),'->',len(S),'lineas', 'ESCRITO' if '--escribe' in sys.argv else 'ensayo')
