# ¿Se puede leer menos modelo con certificado de que la siguiente palabra no cambia? (23-12-2026)

## Respuesta
**Sí, pero el certificado útil no es una cota: es comprobar varias palabras a la vez.** «Palabra» significa aquí *token*, y siempre se elige la más probable.

| Dónde se recorta | ¿Sirve una cota previa? | Qué sirve | Resultado |
|---|---|---|---|
| **Capas** | No. Ni conociendo gratis cuánto falta: 0 de 768 casos | Nada aquí: ninguna salida temprana compensa | 0 % |
| **Bits, todo el modelo** | No con lo probado | Adivinar con los bits altos y comprobar en bloque con todos | **40 %** menos bits leídos si la referencia es de 16 bits; **15 %** si es de 8; **0 %** si es de 4 |
| **Filas de la capa de salida** | **Sí** | Orden «centinelas» | 4,90 bits por peso sin riesgo; **2,76** con riesgo de 1 entre 1.000 por palabra |

- **Cuándo compensa:** si y solo si el borrador acierta la primera palabra más a menudo que su coste relativo (Teorema 4).
- **Lee menos, no calcula menos.** Con la referencia de 16 bits se hace entre 1,7 y 2,3 veces más cálculo. Solo ahorra energía si leer pesos supone al menos entre el 63 % y el 77 % del gasto. Eso apunta a equipos con uno o pocos usuarios, no a servidores con muchas peticiones juntas.
- **Frente a un modelo que ya está a 4 bits no hemos ganado nada en el cuerpo.** Queda la capa de salida, cerca de un 3 % del total en el 7B.
- Adivinar y comprobar es una técnica **conocida**, también con los bits del propio modelo. Lo que puede ser propio es pequeño: el orden «centinelas» con su mínimo, y el argumento que descarta las cotas por capas. No afirmo que sean nuevos.

No se ha medido ni tiempo ni energía.

## 1. Certificados

Notación: h es el estado final antes de la normalización, g > 0 sus ganancias, W la tabla de salida y w'ᵢ = wᵢ⊙g.

**Lema 1 [DEMOSTRADO]. La normalización final no influye en la elección.** Las puntuaciones son sᵢ = wᵢ·(g⊙h)/ρ(h), con ρ(h) > 0 común a todas las filas. Dividir por un positivo no cambia el orden. Por tanto gana la fila con mayor w'ᵢ·h. ∎

**Teorema 1 [DEMOSTRADO]. Certificado de lo que falta, y es exacto.** Hipótesis: el estado verdadero es h+u y de u solo se sabe que ‖u‖ ≤ R. Sea i la ganadora con h, y

> r = min sobre j≠i, w'ⱼ≠w'ᵢ, de (w'ᵢ−w'ⱼ)·h / ‖w'ᵢ−w'ⱼ‖.

Si R < r, i gana para todo u permitido (salvo empate con filas idénticas). Si R > r, hay un u permitido con el que i pierde.

*Prueba.* Sea Dⱼ = w'ᵢ−w'ⱼ. Por Cauchy-Schwarz, Dⱼ·(h+u) ≥ Dⱼ·h − ‖Dⱼ‖R > 0 si R < r. Al revés: para el j que da el mínimo y r < R' ≤ R, se toma u = −R'Dⱼ/‖Dⱼ‖. Entonces Dⱼ·(h+u) = ‖Dⱼ‖(r−R') < 0. ∎

*Consecuencia.* Con solo una norma no existe un certificado mejor. Para mejorarlo hay que guardar o leer más información.
Comprobado en 2.000 casos pequeños: 0 fallos por los dos lados.

**Cota previa de una capa [DEMOSTRADO].** La entrada normalizada x cumple ‖x‖ ≤ √d. La atención de cada cabeza es una media ponderada de valores, luego su norma no pasa de la del mayor. Como |silu(a)| ≤ |a|, la otra mitad de la capa no pasa de ‖D‖·‖G‖·√d·maxₙ‖Uₙ‖·√d (ganancias incluidas en G y U). Así se obtiene R usando solo pesos.

**Medido (Qwen2.5 0,5B, 12 peticiones, 768 palabras):**

| Se salta | Coincide la elección | Certificado, conociendo la norma verdadera | Norma que falta / radio admisible (mediana) |
|---|---:|---:|---:|
| 1 capa | 65,9 % | 0 % | 59 |
| 2 capas | 43,0 % | 0 % | 96 |
| 4 capas | 22,3 % | 0 % | 242 |
| 6 capas | 8,9 % | 0 % | 446 |

La cota previa de la última capa es de unos 244.000, frente a una norma real de 59. Como ni la norma real basta, la cota previa tampoco puede bastar en ningún caso.

## 2. Saltarse capas deja una deuda

**Teorema 2 [DEMOSTRADO para el cálculo estándar].** En la posición t se para tras la capa ℓ < L. Si una posición posterior se calcula entera:
1. necesita las claves y valores de t en las capas ℓ+1…L, y por tanto hay que terminar en t las capas ℓ+1…L−1 completas y las claves y valores de L;
2. lo único que t se ahorra es el resto de la capa L (consultas, proyección de salida y MLP) y la tabla de salida.

*Prueba.* La posición posterior t' usa en la capa m la suma Σₛ α(t',s)·v(s,m). Los α salen de un softmax, luego son positivos para todo s ≤ t': entra v(t,m), y k(t,m) entra en los α. Ambos son funciones de la salida de t en la capa m−1. Con m = L hace falta la salida de L−1, y por inducción todas las anteriores. La salida de t en la capa L no entra en ninguna atención: solo alimenta la tabla de salida de t. ∎

*Comprobado:* al anular en todas las posiciones pasadas la salida de la última capa, la puntuación final cambia exactamente 0. En la penúltima cambia hasta 0,69.

**Techo de cálculo evitable [DEDUCIDO]:** por palabra generada, 30,5 % en el 0,5B (casi todo, tabla de salida) y **11,0 % en el 7B**. En el texto de la petición, un 4,1 % y un 3,5 %: ahí se puede omitir sin ningún certificado, porque nadie mira esas salidas.

La deuda se puede pagar en bloque. Así se leen menos veces los pesos de las capas altas, aunque se hagan las mismas multiplicaciones.

## 3. Comprobar en bloque es al menos tan bueno como certificar antes

**Procedimiento (conocido).** Un sustituto barato propone k palabras. El modelo completo procesa las k+1 posiciones en una sola lectura de los pesos. Se aceptan las propuestas hasta el primer fallo, y se añade la palabra correcta del modelo.

**Teorema 3 [DEMOSTRADO].**
(a) *Es exacto.* En aritmética exacta la salida es idéntica a la del modelo completo.
(b) *Domina.* Sea A un método con certificado previo correcto: usa un sustituto S, emite cuando certifica y, si no, ejecuta el modelo completo pagando la deuda pendiente en la misma lectura. Hay una regla de propuesta con el mismo S que produce el mismo texto con las mismas lecturas, salvo como mucho una lectura completa más al final.

*Prueba.* (a) Inducción: una palabra aceptada es la elección del modelo completo con un pasado ya correcto; la primera que falla se sustituye por esa elección, también con pasado correcto. (b) Se propone con S mientras A certifique, y se comprueba donde A no certifica. Como los certificados de A son correctos, todas esas propuestas se aceptan. Las lecturas completas caen en los mismos sitios. Si el texto acaba con palabras certificadas, falta comprobar ese último tramo: una lectura. ∎

*Lo que significa.* La regla de propuesta puede además seguir donde A no sabe certificar. Un certificado previo solo aporta dos cosas: ahorrar la última comprobación y poder mostrar la palabra antes. La excepción son las partes sin deuda (Teorema 2, punto 2): la tabla de salida.

**Teorema 4 [DEMOSTRADO]. Cuándo compensa.** Unidad: leer el modelo entero una vez. c es lo que cuesta leer el sustituto por palabra y Sᵢ la probabilidad de que las i primeras propuestas sean correctas; se supone que Sᵢ no depende de k y se desprecia el corte final. El coste por palabra es

> C(k) = (1 + kc) / (1 + S₁ + … + S_k).

1. Existe un k que ahorra **si y solo si S₁ > c**.
2. El ahorro nunca llega a 1 − c.

*Prueba.* Cada ronda lee 1 + kc y produce 1 + (número de aceptadas), cuya media es 1 + ΣSᵢ. C(k) < 1 equivale a ΣSᵢ > kc. Como Sᵢ no crece con i, ΣSᵢ ≤ kS₁. Si S₁ ≤ c, nunca se cumple; si S₁ > c, se cumple con k = 1. Además ΣSᵢ ≤ k, y (1+kc)/(1+k) > c cuando c < 1. ∎
Comprobado en 20.000 casos al azar: 0 fallos.

**Condición de energía [DEDUCIDO].** Sean μ la parte del gasto debida a leer pesos, y γ lo que cuesta calcular una palabra con el sustituto respecto al modelo completo. Ahorra si

> μ(1+kc) + (1−μ)(k+1+kγ) < 1 + ΣSᵢ.

El segundo término nunca baja de 1 por palabra: en cálculo siempre se pierde. Servir a muchos usuarios a la vez ya reparte la lectura de pesos, baja μ y quita la ventaja.

## 4. Medida del modelo entero
Los borradores son prefijos de bits del mismo modelo. La longitud k se eligió con 6 peticiones y se juzgó con otras 6.

| Referencia | Borrador | Coste c | Acierto | k | Bits leídos que se ahorran | Posiciones comprobadas por palabra |
|---|---|---:|---:|---:|---:|---:|
| 16 bits | 8 bits | 0,53 | 98,2 % | 12 | 28,9 % | 1,25 |
| **16 bits** | **6 bits** | 0,41 | 95,1 % | 7 | **39,9 %** (entre 28 y 52 según la petición) | 1,25 |
| 16 bits | 4 bits | 0,28 | 79,2 % | 5 | 32,3 % | 1,69 |
| 16 bits | 3 bits | 0,22 | 51,0 % | 1 | 17,8 % | 1,35 |
| 8 bits | 4 bits | 0,53 | 79,4 % | 2 | 14,8 % (entre −3 y 23) | 1,24 |
| **4 bits** | 3 bits | 0,78 | 55,6 % | 0 | **0 %** | 1 |
| 16 bits | 12 a 23 capas | 0,64–0,97 | 0–66 % | 0 | **0 %** | 1 |

Las filas de 6 bits (referencia de 16) y 4 bits (referencia de 8) también son las que se habrían elegido mirando solo las 6 primeras peticiones.

**Contra una regla sencilla [MEDIDO].** Usar sin más el modelo de 6 bits lee un 59 % menos y se aparta de la referencia en cerca de 5 de cada 100 elecciones. La garantía cuesta, por tanto, unos 19 puntos de ahorro.

| Criterio previo | Veredicto |
|---|---|
| 1. Cotas por capas: 0 % y menos del 20 % | Predicción cumplida: 0 % y 0 % |
| 2. Ahorro de al menos el 30 % | Cumple con 16 bits. No con 4. La de 8 bits es exploratoria: 14,8 % |
| 3. Salir en la capa 18 o antes no compensa | Se cumple; tampoco más tarde |

## 5. Capa de salida: orden «centinelas»
Aquí no hay deuda y cada fila es independiente, así que la cota sí trabaja.

**Regla.** Se leen todas las filas a 2 bits. Las 64 mejores se leen enteras; sea θ la mejor puntuación. Cada una de las demás sube de nivel solo hasta que su máximo posible queda por debajo de θ. Si llega al final, se lee entera.

**Teorema 5 [DEMOSTRADO].** Hipótesis: en cada fila i y nivel ℓ se conocen un centro y un radio que contienen la puntuación verdadera, con máximo posible Uᵢ(ℓ); las filas son independientes y cualquier valor del intervalo es posible. Sea s* la puntuación ganadora.
1. La regla es correcta.
2. Todo certificado correcto que use estas tablas lleva cada fila no ganadora al menos al primer nivel con Uᵢ(ℓ) ≤ s*, o la lee entera.
3. Si la ganadora está entre las 64, la regla lee ese mínimo (salvo empates) más, como mucho, las 64 filas enteras. Tampoco supera en más que eso a la regla de `precision_certificada`.

*Prueba.* (1) θ es una puntuación real: una fila con máximo menor que θ no gana, y las demás se leen enteras. (2) Si Uᵢ(ℓ) > s*, es posible que la fila i valga Uᵢ(ℓ) y la ganadora s*; ganaría i y el certificado sería falso. (3) Si la ganadora está entre las 64, θ = s*, y cada fila para en el primer nivel con Uᵢ < s*. La regla anterior compara con el mejor mínimo posible, que no supera s*, así que nunca descarta antes. ∎

**Medido** (tabla del 7B, 40 estados nuevos):

| | Bits por peso | Mínimo posible con esas tablas | Regla anterior (otros 100 estados) | Fallos |
|---|---:|---:|---:|---:|
| Sin riesgo | **4,90** | 4,90 | 6,30 | 0 de 40 |
| Riesgo de 1 entre 1.000 | **2,76** | 2,75 | 3,21 | 0 de 40 |

- El criterio de 4 bits **no se cumple** sin riesgo, y ya no se arregla ordenando mejor las lecturas: estamos en el mínimo.
- Afinar el radio tampoco. La hipótesis «cualquier valor es posible» ignora que cada peso está dentro de su casilla. Aprovecharlo reduce el radio un 1,6 % de media en una simulación con números al azar [MEDIDO]. Hacen falta otras tablas o aceptar riesgo.
- Con riesgo, el certificado cuesta alrededor de un 3 % más que la regla sin garantía de 2 bits y 64 repasos (2,68, medida en otros estados).
- Bajar el riesgo a uno entre un millón ensancha el radio un 15 % [DEDUCIDO].
- En el 7B a 4,5 bits, la capa de salida es el 7,7 % de lo leído. Pasarla a 2,76 ahorra cerca de un **3,0 % del total** [DEDUCIDO].
- Sirve también dentro de la comprobación en bloque: la palabra propuesta es una centinela natural [CONJETURA; no probado].

## 6. Qué garantiza y qué no
- **Aritmética real.** El Teorema 3 es de aritmética exacta. Aquí, en 32 bits, comprobar en bloque o de una en una movió las puntuaciones hasta 0,00008, y el menor margen fue 0,003: 0 cambios en 768. Solo medí esa diferencia en 20 posiciones. Con cálculo en 16 bits será mayor. Para garantizar identidad hay que fijar el orden de las operaciones o repetir los casos con margen menor que dos veces el error máximo.
- **Solo vale eligiendo la más probable.** Para sortear palabras se conserva la distribución con otra regla conocida.
- Se garantiza coincidir con la referencia, no que la referencia tenga razón.
- Se cuentan bits de pesos. No se cuentan la memoria del contexto ni la escritura.
- Son 12 peticiones, un modelo pequeño y una cuantización sencilla: el 40 % no debe trasladarse al 7B.
- Dos de los cálculos duraron 76 y 74 segundos, algo más del minuto fijado.

## 7. Antecedentes
**Leído en parte:**
- [SPEQ, 2025](https://arxiv.org/html/2510.18525v1): el borrador son 4 de los bits del propio modelo de 16. Declara 97,7 % de aceptación y 1,74 veces mejor eficiencia energética en su acelerador. **Es la misma idea del apartado 4 y con mejor borrador que el mío.**
- [Contabilidad de energía al adivinar palabras, octubre de 2026](https://arxiv.org/pdf/2610.40287): medido en H100 y H200. Con un solo usuario, el mejor esquema de cada modelo ahorra un 54 % (mediana) de la energía al generar. El ahorro baja al agrupar usuarios y puede volverse pérdida. Encaja con la condición de energía de arriba.

**Visto solo en el buscador:**
- [QSpec](https://arxiv.org/pdf/2410.11305v3) y [QuantSpec](https://pdf.arxiv.org/pdf/2502.10424): borrador de menos bits.
- [LayerSkip](https://arxiv.org/abs/2404.16710) y [Kangaroo](https://arxiv.org/html/2404.18911v1): borrador de menos capas. LayerSkip entrena el modelo para ello, lo que puede cambiar mi 0 %.
- [CALM](https://arxiv.org/pdf/2207.07061): salida temprana con garantía estadística, no palabra a palabra; ya señala el problema de la deuda.
- [Mediciones con un usuario](https://arxiv.org/pdf/2602.09113): algunos esquemas gastaron **más** energía pese a ser más rápidos.

Los Teoremas 1, 3a y 4 son cuentas elementales y seguramente conocidas. No busqué antecedentes del Teorema 5; el más cercano que ya teníamos es FEXIPRO.

## 8. Abierto
1. Tiempo y energía reales, con uno y con varios usuarios.
2. Si un borrador mejor (menos de 3 bits y más del 80 % de acierto) hace rentable una referencia de 4 bits. El Teorema 4 da la vara de medir: acierto mayor que coste.
3. Un certificado de capas con más información que una norma. El Teorema 1 solo cierra las normas.
4. «Centinelas» y regla anterior sobre los mismos estados, y dentro de la comprobación en bloque.

## Archivos
`CRITERIO_PREVIO.md` · `mide.py` → `medida_16.json`, `medida_8.json`, `medida_4.json` · `simula.py` → `simulacion.json` · `comprueba.py` → `comprueba.txt` · `cabeza.py` → `cabeza.json`. Se lanzan con `py.sh`.
