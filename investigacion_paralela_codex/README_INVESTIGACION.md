# Pruebas paralelas de certificación e identificación

Fecha: 23-12-2026. Rama independiente `codex/experimentos-mates-20261223`, nacida de `main` en `e616aeeb333ec6ccff49d6ba5ee3bc674c61e84a`. No se usan archivos de examen ni se cambia el agente conjunto.

## Qué se ha probado

`experimento_decisiones.py` enumera mundos binarios equiprobables. Cada observación revela un bit. El coste óptimo esperado se calcula exactamente con la recurrencia de Bellman sobre el conjunto de mundos aún compatibles. La política candidata lee el bit que separa más pares de mundos con respuestas diferentes, dividido por su coste. Las fracciones son exactas.

| Familia | Instancias examinadas | Candidata peor que óptimo | Peor ejemplo |
|---|---:|---:|---|
| Etiquetas binarias arbitrarias, 3 bits, coste 1 | 127 (hasta complementar etiqueta) | 21 | 3 frente a 2; máscara 102 = XOR de los bits 1 y 2, pero elige primero el bit irrelevante 0 |
| Dos o tres decisiones OR compartidas, 4 bits, coste 1, subconjuntos de tamaño 1–3 que cubren las 4 variables | 255 | 0 | Empate dentro de esta familia enumerada |
| De dos a cuatro OR de pares, 5 bits, coste 1, cubren las 5 variables | 165 | 0 | Empate dentro de esta familia enumerada |
| Dos o tres OR compartidas, 4 bits, cuatro vectores de costes explícitos | 1.020 | 747 | OR(3), OR(0,1,3), OR(0,2,3), costes (1,1,1,2): 5 frente a 3 |
| Dos o tres OR compartidas, 4 bits, cuatro distribuciones producto asimétricas fijadas, coste 1 | 1.020 | 282 | Probabilidades (1/8,1/8,1/2,7/8), OR(0,1), OR(0,3), OR(0,2,3): 31/8 frente a 183/64 |

**No inferir optimalidad para OR con mundos equiprobables y costes iguales:** el banco es pequeño. La política de separación queda refutada como regla universal, y falla tanto con costes desiguales como con probabilidades desiguales. Cada grupo de 1.020 casos combina 255 estructuras con cuatro vectores fijados; no representa una distribución de aplicaciones reales. Los resultados con probabilidad desigual usan peso del par igual al producto de probabilidades de ambos mundos.

`experimento_intervenciones.py` contrasta dos mecanismos: H0: y=x; H1: y=x XOR a. Si el entorno pasivo fija a=0, todos los historiales pasivos tienen la misma distribución en ambos mecanismos y el error mínimo con prior uniforme es 1/2. Al intervenir con a=1, una respuesta sin ruido los identifica y el error baja a cero. Es una instancia de identificabilidad conocida, no una física descubierta ni una idea inédita.

## Matemáticas: estado exacto y límites

Sea S el conjunto de mundos compatibles y L(w) la etiqueta de decisión. Si L es constante en S, V(S)=0. En otro caso, con mundos equiprobables y lectura determinista de bit a:

V(S) = min_a {c_a + P(S_0|S) V(S_0) + P(S_1|S) V(S_1)},

omitiendo bits que no separen S. Con mundos equiprobables, P(S_i|S)=|S_i|/|S|. La prueba es inducción en el número de mundos: toda política tiene alguna primera lectura; una vez observado su resultado, cada subproblema debe resolverse y la inducción da su coste mínimo. El código calcula V como `Fraction`.

La intuición que falla: contar pares separados no mide si la observación es necesaria para la *decisión*. Para XOR(b1,b2), b0 no cambia la respuesta, pero separa pares de mundos con etiquetas diferentes porque esos pares también difieren en otros bits. El contador de pares premia un bit completamente irrelevante.

**Propuesta aún sin probar:** puntuar cada lectura por la disminución esperada del coste futuro estimado, no por el número bruto de pares. Medir también el coste de calcular esa puntuación. Buscar el menor contraejemplo en OR con costes homogéneos, probabilidades heterogéneas y fallos persistentes. Comparar formalmente con SBFE y certificación bajo correlaciones (Deshpande et al. 2013, https://arxiv.org/abs/1303.0726; Ghuge et al. 2026, https://arxiv.org/abs/2604.02611).

**Proposición de identificabilidad:** si dos mecanismos inducen la misma ley de resultados para cualquier secuencia de acciones permitidas, ninguna política puede distinguirlos mejor que su prior. Prueba: inducción en la longitud del historial; la distribución del primer resultado coincide y la acción siguiente es una función del historial previo, cuya distribución también coincide. En el ejemplo, la igualdad solo vale para las acciones pasivas. La intervención la rompe.

## Reproducir

```bash
python3 experimento_decisiones.py
python3 experimento_intervenciones.py
python3 -m unittest -v test_experimentos.py
```

Python estándar, sin descargas ni dependencias. Se probaron cuatro comprobaciones pequeñas independientes; todas pasan.

## Siguientes experimentos de esta rama

1. Añadir distribuciones de bits no uniformes y observaciones ruidosas; distinguir probabilidades de mundos y reglas de coste.
2. Construir un rival más fuerte para OR compartidas: Bellman aproximado por horizonte corto y cota inferior admisible, contabilizando su tiempo.
3. Buscar contraejemplos a cualquier cota propuesta; mantener el oráculo exacto en instancias pequeñas.
4. Construir familias de mecanismos pasivamente indistinguibles, con intervenciones de precio distinto y una acción que permita abstenerse.
5. Solo después, conectar programas a datos de desarrollo del repositorio. Antes de tocar un examen, congelar criterio y versión con el dueño de esa conversación.

Estos experimentos no validan ahorro en producción, novedad científica ni IAG.
