# Preguntas abiertas de Interacciones y WeightLab: qué está contestado y qué falta (23-12-2026)

## Respuesta
He reunido 52 preguntas: **29 tienen respuesta** (24 completa y 5 en parte, tabla A) y **23 siguen abiertas** (tabla B, ordenadas por utilidad).

1. **Las dudas matemáticas principales están casi cerradas.** Ya no es lo que frena el proyecto.
2. **Lo que falta es medir.** No hay ninguna factura real, ninguna prueba de las optimizaciones encadenadas ni ningún aparato medido. Las tres primeras de la tabla B deciden si hay producto; ninguna es un teorema.
3. **Cuatro respuestas salen de este trabajo:**
   - XLIV dejaba sin garantizar una brecha del 5 % para f de 1 a 13. Uniéndolo a la cota nueva de hoy, **f = 13 queda resuelto**; siguen abiertos de 1 a 12.
   - **Azar en los bordes de la fórmula de ventanas:** ahorra como mucho la mitad del peor desperdicio. Se logra con una sola ventana, y no en otros cinco casos pequeños.
   - **El error de pesos deja de servir para comparar métodos con calibración.** Compensar empeora ese error entre 1,14 y 2,09 veces, y la perplejidad mejora.
   - **LV:** se pueden decidir ampliaciones sobre la marcha si cada tanda usa máscaras nuevas y se suman los riesgos. Reutilizar lecturas rompe la garantía.
4. **Siete vías conviene cerrarlas** (tabla C).

*Alcance.* He leído los documentos citados en el encargo, las secciones 40–72 de la auditoría (del resto, solo lo que señaló una búsqueda de «abierto», «pendiente», «conjetura» y similares), la matriz con ese mismo filtro y los 12 informes de `investigacion/` que existían al escribir. No he releído los originales de cada versión. Faltaban por terminar otros cinco informes: suelo de compresión, compresión sin pérdida, contexto, leer pesos y cifras. No repetí las pruebas ajenas: la etiqueta de la tabla A es la de su documento.

## A. Preguntas con respuesta

### Ventanas y certificados
| Nº | Pregunta (dónde estaba abierta) | Respuesta | Tipo y prueba |
|---|---|---|---|
| 1 | ¿Vale la fórmula de ventanas para todo ancho? (XXVIII a XXXII) | Sí, con 1 < k < w | DEMOSTRADO, `ventanas/DEMOSTRACION.md` |
| 2 | ¿Hay un método determinista con peor exceso menor? | No | DEMOSTRADO, ahí mismo |
| 3 | ¿Y con k = 1 o k = w? | (w−1)·⌊(n+1)/(w+1)⌋, también óptimo | DEMOSTRADO, `ventanas_bordes` |
| 4 | ¿Ayuda leer al azar? | Sí, pero nunca más del 50 % del exceso a la larga; menos de 2/√w si k ≥ ⌈√w⌉ | DEMOSTRADO, `ventanas_azar` |
| 5 | ¿Y al azar en los bordes? (abierta en `ventanas_bordes`) | En parte: como mucho la mitad | DEMOSTRADO aquí, sección 2 |
| 6 | ¿Qué queda con costes distintos o errores de lectura? | Un factor max(k,m) sobre el certificado; con ruido, acertar con probabilidad 1−δ | DEMOSTRADO, `ventanas_ruido` |
| 7 | ¿Está perdida la «estabilización 1/(f+1)»? | No. En general es periódica, no siempre constante | DEMOSTRADO, `ventanas_certificado` |
| 8 | ¿Se puede prometer un 5 % sobre el certificado con 128 posiciones? | No hasta f = 7; sí desde f = 22 | DEMOSTRADO; el tramo hasta 7 usa un cálculo hecho con un solo método |
| 9 | ¿Desde cuándo está la estrategia a menos del 5 % de la *mejor posible*? (XLIV, f de 1 a 13) | En parte: también con f = 13. Quedan 1 a 12 | DEDUCIDO aquí, sección 1 |
| 10 | Walsh: ¿el mínimo es 26 o 27? (versión L) | 27, en esa familia | Enumeración repetida; depende de un resultado externo |
| 11 | ¿Cubre LV las ampliaciones sobre la marcha? (fila 236) | En parte: sí con máscaras nuevas y suma de riesgos. El 0,0903 % sigue sin poder comprobarse | DEMOSTRADO aquí, sección 4 |

### Núcleo común
| Nº | Pregunta | Respuesta | Tipo y prueba |
|---|---|---|---|
| 12 | ¿Hay un aviso que detecte cambios moderados? (XXXII, corrección 2) | Sí. Con promesa del 1 % y auditando el 5 %, tarda de media 6.313 casos si el riesgo se triplica | DEMOSTRADO lo de falsas alarmas; MEDIDO en simulación, `nucleo_alarma` |
| 13 | ¿Cuánto cuesta auditar? | Hay un suelo. En votos, avisar en 10.000 casos sube el coste un 23 %, no un 70 % | DEMOSTRADO el suelo; coste calculado con datos de desarrollo, `nucleo_auditoria` |
| 14 | ¿El empate en votos era el límite del problema? | No. Una regla de dos rasgos gasta un 30,5 % menos: 2,35 frente a 3,38 votos | MEDIDO, `revision/competidor` |
| 15 | ¿Cuántos casos hacen falta? (carencia del contrato) | Sin fallos y riesgo del 1 %: 907 el núcleo, 437 el procedimiento nuevo, 299 el mínimo | DEMOSTRADO, `nucleo_menosdatos` |
| 16 | ¿Se puede saber antes si merece la pena construir una política? | Sí, con un suelo certificado | DEMOSTRADO, `nucleo_limite` |
| 17 | ¿Se suman los riesgos al encadenar? | Solo si cada paso se mide dentro de la cadena. Lo mejor es comparar el final con el original | DEMOSTRADO, `union_riesgo` |
| 18 | ¿Es nuevo el núcleo? | Las piezas, no. Hay un antecedente muy cercano de 2026 | CONOCIDO, `revision/antecedentes.json` |
| 19 | ¿Sirve en otras aplicaciones? | En dígitos empata. En sensores gana un 5,6 %, pero por el predictor añadido: una regla fija cuesta lo mismo | MEDIDO, `revision/informe_*.json` |

### WeightLab
| Nº | Pregunta | Respuesta | Tipo y prueba |
|---|---|---|---|
| 20 | ¿Basta la salida a 4 bits frente a WL27? (sección 48) | No: +3,33 % frente a +0,41 % en inglés | MEDIDO, sección 61 |
| 21 | ¿Iguala WL28 a Q5_K calibrado con 37 MB menos? | Sí, en los seis idiomas calibrados. Fuera cambia más las predicciones | MEDIDO, sección 66 |
| 22 | ¿Es más rápida WL28? (sección 66) | No se ha demostrado, y alternando formatos en GPU sale más lenta que Q5_K | MEDIDO, `agentes/velocidad_salida` |
| 23 | ¿Rompe la calibración la relación entre error de pesos y perplejidad? (`codec_contra_estandar`, §5) | Sí | MEDIDO, sección 3 |
| 24 | ¿Ganan 3 bits a un buen 4 bits? | No: +1,90 % frente al GPTQ reforzado | MEDIDO, sección 70 |
| 25 | ¿Ganamos a EXL3? | No. Razones de KL de 0,969 y 1,007; hacía falta 0,87 | MEDIDO, sección 71 |
| 26 | ¿De dónde sale la diferencia entre el efecto de cada cambio y el del conjunto? (`rondas_05B`) | En parte: el daño no es aditivo, y además hay elección afortunada | DEMOSTRADO y MEDIDO en 0,5B, `compresion_bits` |
| 27 | ¿Se puede garantizar que comprimir no empeora más de un límite? | Sí en cada idioma probado; nunca en uno sin probar | DEMOSTRADO, `compresion_calidad` |
| 28 | ¿Sirve subir de precisión solo donde hay duda? | En la salida sí; en el modelo entero ahorra cerca de un 2 % de bits leídos | DEMOSTRADO y MEDIDO, `precision_certificada` |

### Dinero
| Nº | Pregunta | Respuesta | Tipo y prueba |
|---|---|---|---|
| 29 | ¿Compensa el selector de contexto? | En parte: 54,2 % menos frente a enviarlo todo sin caché. Frente al filtro sencillo, 14,4 %, sin demostrar igual calidad | Calculado con tokens medidos y precios supuestos, `agentes/coste_total` |

**Dos aparentes contradicciones que no lo son**
- *«5 % desde f = 14» (XLIV) y «desde f = 22» (hoy).* Miden cosas distintas: distancia a la mejor estrategia posible y sobrecoste sobre conocer ya la respuesta. No deben citarse juntas sin decirlo.
- *Aviso en 6.313 casos y «un 5 % fijo no puede con menos de 7.200».* Lo primero es el retraso medio. Lo segundo exige detectar el 90 % de los cambios dentro del plazo, con otro límite de falsas alarmas y otro riesgo.

**Documentos que siguen dando por abierto algo cerrado** (no los he tocado): filas 307 y 166 de la matriz (ventanas; la 166, además, el aviso de cambios), el §5 de `codec_contra_estandar/INFORME.md` y el límite «no se ha medido velocidad» de la sección 66.

## B. Lo que sigue abierto, por utilidad
El orden es un juicio mío: primero lo que puede cambiar una decisión, luego lo barato y por último lo que solo completa un teorema.

| Orden | Pregunta | Qué la resuelve | Qué decidiría |
|---:|---|---|---|
| 1 | ¿Baja la **factura real** por respuesta correcta? | 1.000 preguntas nuevas y tres opciones: original con caché, filtro sencillo y selector | Se abandona si no ahorra un 20 % o pierde más del 1 % de aciertos (criterio ya escrito, sección 46) |
| 2 | ¿Cuánto falla la **cadena completa** (modelo comprimido, menos contexto y menos revisión) frente al original? | Los mismos casos con todo puesto y sin nada. Sin fallos, 299 casos bastan para «menos del 1 %» | Si existe el motor conjunto o solo piezas sueltas |
| 3 | ¿Se confirman **con datos nuevos** la regla de dos rasgos, el procedimiento con menos casos y el aviso? | Un lote nuevo de votos, con todo congelado antes | Qué se integra en la siguiente versión del núcleo |
| 4 | ¿Cuánto cuesta una **lectura de grupo** en un aparato real? | Medir un solo aparato. Debe costar menos de 1,36 lecturas con comprobación de picos, o de 2,18 sin ella (sección 47) | Si las cuentas de sensores son ahorro o solo recuento |
| 5 | ¿Son nuevas las piezas propias? (ventanas, cancelar lecturas contradictorias, estrella, estabilización) | Que las lea un especialista externo | Si se publica. Es barato y ninguna búsqueda lo sustituye |
| 6 | ¿Cuánto cuestan de verdad desarrollar, revisar y anotar la evidencia? | Apuntar horas y precio en 1, 2 y 3 | El volumen mínimo para recuperar el gasto |
| 7 | ¿Se mantiene el ahorro de votos comprando en vivo, con el orden real de llegada? | Piloto con dos flujos. Los datos actuales no guardan ese orden | Vender o no el servicio de etiquetado |
| 8 | ¿Pasa WL28 una garantía por idioma? | 169 documentos nuevos por idioma | En qué idiomas se puede ofrecer |
| 9 | ¿Qué memoria y velocidad da el modelo entero servido? | Medirlo en un motor real | Si los 37 MB sirven de algo |
| 10 | ¿Gana el selector a LLMLingua-2 y a sistemas adaptativos en 7B? (LXIII) | Añadirlos a la prueba 1 | Si hay ventaja propia en contexto |
| 11 | ¿Superan los formatos propios a archivos escritos por llama.cpp? | Comparar con archivos originales | Quitar la nota «reimplementación» |
| 12 | ¿Llegan a KL 0,87 frente a EXL3 la rejilla continua y las escalas por fila y columna? | Protocolo y textos nuevos | Poco prometedor: la estimación del revisor es 0,92 a 4 bits y 0,87 a 3 |
| 13 | ¿Es aditivo el daño con el códec compensado, a 4 bits y en 7B? | Medidas sueltas y conjuntas con cambios reversibles | Si vale la pena volver a medir por rondas |
| 14 | ¿Qué KL nota una persona? | Juicios humanos o tareas | Dar sentido a los límites de KL |
| 15 | ¿Cuál es el diseño de auditoría óptimo con plazo finito? | Matemática; hoy hay un factor de 2,6 a 6,4 hasta el suelo | Abaratar el aviso |
| 16 | ¿Se puede aprender la tabla sin apartar casos? | Un procedimiento o una prueba de que no | Menos casos, solo si la tabla llega a aportar |
| 17 | ¿Es la regla de la derecha la mejor *en media* con bits independientes? | Falta un paso de intercambio; 78 de 78 casos a favor | Sería el resultado de ventanas más útil en la práctica |
| 18 | ¿Cuál es el valor exacto con azar, dentro y en los bordes? | Matemática. En w = 3, k = 2 está entre 0,1333 y 0,2176 por posición | Completa el teorema |
| 19 | Con 128 posiciones: ¿qué pasa con f de 1 a 12 (brecha) y de 8 a 21 (sobrecoste)? | Mejor estrategia, más que mejor cota: ver sección 1 | Completa XLIV |
| 20 | ¿Exceso óptimo con costes distintos y varias ventanas? ¿Y con ruido de tasa desconocida? | Matemática | Necesario solo si 4 sale bien |
| 21 | ¿Cuántas lecturas bastan para hasta 15 cambios? Entre 28 y 78 en LIX | Mejor diseño o mejor cota | Solo si 4 sale bien |
| 22 | ¿Son 23, 24 o 25 lecturas para 256 posiciones y cuatro fallos? | Depende de tablas de códigos: ver sección 5 | Casi nada |
| 23 | Ensayos sin resultado localizado (filas 95, 134, 318 y 333) y XXXIII y XLIII | Encontrar los archivos | Solo completar el archivo histórico |

## C. Vías que conviene cerrar
- **Afinar el optimizador del reparto de bits:** está a 0,0007 nats del óptimo de su propia suma.
- **Prometer que 3 bits igualan a un buen 4 bits**, y **presentar el códec como mejor que EXL3.**
- **Elegir métodos calibrados por error de pesos** (sección 3).
- **Subir solo las apuestas del aviso actual** sin cambiar también la auditoría.
- **La regla de certeza en encargos cerrados de votos:** ahorra un 0,7 % con cinco rondas.
- **Decir que el núcleo es nuevo o que gana a reglas sencillas.**

---

# Demostraciones y comprobaciones propias

## 1. XLIV: el caso f = 13 queda cerrado — DEDUCIDO
**Hipótesis.** 128 posiciones, preguntas «¿hay algún uno?» de anchura máxima 16, d = f+1 ≥ 3, coste limpio. R es el mejor peor cociente posible entre coste esperado y certificado. Se usan dos resultados ajenos:
- (a) la estrategia de XLIV tiene cociente U ≤ 1 + 9/(8d);
- (b) R ≥ 1 + A/d, con A = 0,42084 (`ventanas_certificado`, bloques de 7).

**Enunciado.** La brecha U/R − 1 es como mucho del 5 % para todo f ≥ 13.

**Prueba.** U/R ≤ (d + 9/8)/(d + A). Es ≤ 1,05 si y solo si 0,05·d ≥ 9/8 − 1,05·A = 0,68312, es decir, d ≥ 13,67. Como d es entero, d ≥ 14 y f ≥ 13. ∎

Con f = 13 la brecha es ≤ 4,883 %; con f = 12 esta cuenta da 5,247 % y no decide. Con la A antigua (2055/5301) se recupera el umbral de XLIV, f = 14.

**Límites.** Basta A ≥ 0,40477, pero los bloques de hasta 6 no llegan (0,3897 con bloques de 6). Depende, pues, del cálculo de bloques de 7, que solo se ha hecho con un método. No he repetido (a).

**Hacia dónde mirar — DEDUCIDO.** Con f = 2 las cotas son 1,375 y 1,1403. Para cerrar f = 2 solo con la cota inferior, A tendría que subir de 0,42 a 0,93. Con bloques pequeños crece despacio (0,390 y 0,421 para 6 y 7), así que parece más prometedor mejorar la estrategia. Esto último es un juicio, no una prueba.

## 2. Azar en los bordes — DEMOSTRADO
**Hipótesis.** n bits, ventanas de ancho w con 2 ≤ w ≤ n y umbral k = 1. Hay que decidir todas las ventanas sin error; el lector puede sortear y la cadena se fija antes del sorteo. Exceso = lecturas menos certificado mínimo.

**Enunciado.** Sea G = (w−1)·⌊(n+1)/(w+1)⌋, el mejor peor exceso determinista. El mejor peor exceso esperado ρₙ cumple **G/2 ≤ ρₙ ≤ G**, y con n = w es exactamente G/2. Por complemento, vale igual para k = w.

**Prueba.**
1. *Cota superior.* Sin sorteo ya se logra G.
2. *Cadenas malas.* Sea J = ⌊(n+1)/(w+1)⌋. El bloque j ocupa las w posiciones desde (j−1)(w+1)+1 y tiene un único uno, en un sitio uniforme e independiente de los demás bloques. Todo lo demás es 1. Caben porque J(w+1) − 1 ≤ n.
3. *Todas las ventanas son positivas.* Entre bloques hay un uno fijo y cada bloque tiene un uno, así que nunca hay w ceros seguidos.
4. *El exceso es al menos el número de ceros leídos.* Al parar, cada ventana tiene un uno conocido: si no, poner unos en lo no leído la haría positiva; y tampoco puede estar decidida como negativa, porque no lo es. Los unos leídos forman un certificado, luego C ≤ unos leídos.
5. *Ceros por bloque.* El propio bloque es una ventana, así que hay que leer su uno. Se fija el resto de bloques y un lector determinista. Mientras dentro del bloque solo salen ceros, el orden en que lee sus posiciones está determinado. El uno ocupa un puesto uniforme de ese orden: antes salen, de media, (w−1)/2 ceros.
6. Sumando los J bloques, la media es al menos J(w−1)/2 = G/2. Por el principio de Yao (CONOCIDO), todo lector con azar tiene una cadena con al menos ese exceso esperado.
7. *Con n = w.* Se lee en orden aleatorio uniforme hasta el primer uno. Con u ≥ 1 unos, C = 1 y salen de media (w−u)/(u+1) ceros, como mucho (w−1)/2. Sin unos, C = w y no sobra nada. Aquí G = w−1. ∎

Es el mismo argumento que el Teorema A de `ventanas_azar`, que pedía k ≥ 2; no lo presento como nuevo.

**Valores calculados — MEDIDO** (programa lineal sobre todos los lectores; las fracciones se reconocen a partir de decimales):

| n, w | G | G/2 | Valor con azar |
|---|---:|---:|---:|
| 2, 2 | 1 | 0,5 | 0,5 |
| 3, 2 | 1 | 0,5 | 3/5 |
| 4, 2 | 1 | 0,5 | 2/3 |
| 5, 2 | 2 | 1 | 44/43 |
| 3, 3 | 2 | 1 | 1 |
| 4, 3 | 2 | 1 | 8/7 |
| 5, 3 | 2 | 1 | 35/29 |

En los cinco casos con n > w, la mitad **no** se alcanza. El 3/5 de n = 3, w = 2 lo he comprobado también a mano:
- *Lector.* Con probabilidad 3/5 lee primero la posición 2. Con 1/5 lee la 1 y, si es uno, después la 3 y, si hace falta, la 2. Con 1/5, lo simétrico. El peor exceso esperado es 3/5.
- *Adversario.* Elige 101 con probabilidad 3/5, y 110 y 011 con 1/5 cada una. Ningún lector baja de 3/5.

Queda abierto el valor exacto para n general.

## 3. El error de pesos deja de ordenar los métodos con calibración — MEDIDO
`codec_contra_estandar` encontró que el orden por error de pesos y por perplejidad casi coincidían (correlación de rangos 0,9956), pero solo con métodos sin calibración. Preguntaba si uno con calibración rompe esa relación. Los datos ya estaban en `compensacion_05B`:

| Cambio, con los mismos bits | Error de pesos ‖W−Y‖²/‖W‖² | Error ponderado, activaciones reservadas | Perplejidad del modelo |
|---|---:|---:|---:|
| Añadir compensación al códec | **sube** entre 1,14 y 2,09 veces | baja a 0,25–0,74 | −60,2 %, −12,8 % y −3,0 % (2, 3 y 4 bits) |
| De redondeo simple a GPTQ, misma forma de escala | **sube** entre 1,31 y 2,11 veces | baja a 0,09–0,60 | −95,4 % y −21,2 % (3 y 4 bits) |

La inversión aparece en 18 de 18 combinaciones: tres matrices, tres precisiones y dos métodos.

**Por qué — DEMOSTRADO, elemental.** *Hipótesis:* un conjunto finito S de valores representables, igual para los dos métodos. El que elige en S el punto más cercano a W tiene por definición error ‖W−Y‖² ≤ el de cualquier otro Y de S. Compensar elige otro punto para reducir el error ponderado, luego su error de pesos no puede ser menor. ∎ (El códec con escala por columna mide la cercanía en su propia métrica, así que para la primera fila esto es una explicación, no una prueba.)

**Límites.** Los errores son de tres matrices de Qwen 0,5B; la perplejidad es del modelo entero en WikiText. No demuestra que el error ponderado ordene siempre bien. **Uso:** no descartar ni elegir un método calibrado por su error de pesos.

## 4. LV: ampliar decidiendo sobre la marcha — DEMOSTRADO
**Hipótesis.**
- El mapa verdadero x está fijo. Cada máscara es un vector binario uniforme e independiente; su lectura sin fallo es la suma exacta de x en ella.
- Hay como mucho cuatro lecturas falsas, elegidas por un adversario.
- En la tanda i, el mapa candidato zᵢ, el número de máscaras mᵢ y las discrepancias permitidas tᵢ dependen solo del pasado. **Las mᵢ máscaras son nuevas**: independientes de ese pasado.
- Se acepta zᵢ si sus discrepancias en esa tanda son ≤ tᵢ. En toda ejecución, Σ B(mᵢ,tᵢ) ≤ β, con B(m,t) = 2^(−m)·Σ_{j≤t+4} C(m,j).

**Enunciado.** P(aceptar un mapa falso) ≤ β.

**Prueba.**
1. Si z ≠ x, difieren en alguna posición. Fijado el resto de la máscara, incluir o no esa posición cambia la diferencia de sumas en una cantidad no nula. A lo sumo una de las dos opciones da diferencia cero, así que la máscara distingue z de x con probabilidad ≥ ½.
2. Cada lectura falsa oculta como mucho una diferencia. Aceptar un z falso exige, pues, como mucho t+4 máscaras que distingan entre m independientes.
3. Condicionado al pasado, eso tiene probabilidad ≤ P(Bin(m,½) ≤ t+4) = B(m,t).
4. La probabilidad de aceptar algo falso en alguna tanda es ≤ E[Σ B(mᵢ,tᵢ)] ≤ β. ∎

**Hace falta que las máscaras sean nuevas.** Si el candidato se elige mirando las mismas lecturas que luego lo «comprueban», puede haber un mapa falso que encaje con todas y se acepta siempre. En ese caso hay que multiplicar por todos los mapas posibles.

**Qué no resuelve.** El texto de LV no dice si reutiliza lecturas ni cómo reparte el riesgo. Por eso **el 0,0903 % sigue sin respaldo**. Además, es la probabilidad de «aceptar y equivocarse», no la de equivocarse una vez aceptado. La herramienta (desigualdad de la unión con azar nuevo) es CONOCIDA.

## 5. 23, 24 o 25 lecturas: por qué sigue abierto — CONOCIDO
La auditoría (sección 62) lo reduce a buscar la menor n con A(n, 9) ≥ 257, y A(n, 9) = A(n+1, 10). La [tabla de Brouwer](https://aeb.win.tue.nl/codes/binary-1.html), leída hoy con una herramienta que resume la página, da:

| n | A(n, 9) | ¿Llega a 257? |
|---:|---|---|
| 22 | 96–150 | no |
| 23 | 136–268 | no se sabe |
| 24 | 196–466 | no se sabe |
| 25 | 384–836 | sí |

El intervalo 23–25 es correcto. Cerrarlo exige un avance en teoría de códigos y no cambia nada práctico.

## Archivos
- `comprueba.py` y `comprueba.txt`: secciones 1, 2 y 4.
- `errores.py` y `errores.txt`: sección 3 y límites de fallo en votos (0,598 % el núcleo y 0,908 % la regla de dos rasgos, con 95 % de confianza cada uno por separado; el examen ya está usado).
- Para repetir, desde esta carpeta: `../../turno.sh` seguido del Python del proyecto y el archivo. Menos de dos segundos de cálculo cada uno.
