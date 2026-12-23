# Reparto de bits entre capas y tensores con límite de tamaño

## Respuesta

1. **Qué queda resuelto.** Si el daño total es la suma de los daños por grupo, el reparto óptimo con tope de bytes se calcula exactamente (programación dinámica) y se puede certificar con una cota dual. Es conocido desde hace décadas. En los datos guardados la cota dual queda a 0,0006–0,0007 nats del óptimo: mejorar el optimizador ya no da nada.
2. **Qué falla.** El óptimo lo es de la *suma*, no del modelo. En tres repartos de Qwen2.5-0.5B a 3 bits, la mejora real fue solo el 72–76 % de la suma. Como suma y conjunto se midieron en las mismas 64 ventanas, esa diferencia **no puede ser ruido de muestreo por elegir medidas afortunadas** (teorema 3): el daño no es aditivo. Esto separa las dos causas que "rondas_05B/INFORME.md" dejaba sin separar.
3. **La elección afortunada es otra pérdida, aparte.** Con selección en 32 ventanas y juicio en las otras 32, la suma cae de −0,204 a −0,174 (un 15 %).
4. **Cómo corregirlo.** Medir una vez el conjunto elegido; volver a medir los grupos desde el reparto nuevo; aceptar solo con ventanas aparte; repetir. Encoger toda la suma por un factor fijo corrige la *previsión*, pero no puede cambiar la *elección* (teorema 5).
5. **Límite.** Con medidas sueltas, sin una cota sobre las interacciones, no hay garantía posible. Con interacciones por pares de tamaño hasta η, el peor caso al elegir m grupos crece como η·m(m−1), y ese orden no se puede rebajar (teorema 4).

No reclamo ningún método nuevo. No se ha medido ningún modelo: todo sale de registros existentes.

## Notación

K grupos. En el grupo k se elige una opción x_k con coste c_k(x_k) en bytes. X es el conjunto (finito, no vacío) de repartos con coste total ≤ B. F(x) es la pérdida real y F(0) la de la partida. d_k(x_k) es el cambio de pérdida al mover solo el grupo k. A(x) = Σ d_k(x_k) es la suma; D(x) = F(x) − F(0), el efecto real; R(x) = D(x) − A(x), el **resto**. x̂ minimiza A en X; x* minimiza F en X. El arrepentimiento es F(x̂) − F(x*).

## Demostraciones

### Teorema 1. Óptimo y certificado de la suma (CONOCIDO; prueba incluida)
**Hipótesis:** costes enteros en unidades de u bytes; pérdida = A.
(a) La recursión V_k(b) = min_j { V_{k−1}(b − c_k(j)) + d_k(j) }, con V_0(b) = 0 si b ≥ 0 e infinito si b < 0, da el óptimo.
(b) Para todo λ ≥ 0, L(λ) = Σ_k min_j [d_k(j) + λ c_k(j)] − λB ≤ min_X A.

**Prueba.** (a) Inducción en k: fijada la opción j del grupo k, lo que queda es el problema de k−1 grupos con presupuesto b − c_k(j); se toma el mínimo sobre j. (b) Si x está en X, A(x) ≥ A(x) + λ(coste(x) − B), porque el paréntesis es ≤ 0. El lado derecho es Σ[d_k(x_k) + λc_k(x_k)] − λB ≥ L(λ). ∎

El problema es la mochila de elección múltiple; su uso para cuantizadores arbitrarios es de Shoham y Gersho (1988).

### Teorema 2. Certificado tras una sola medida conjunta (DEMOSTRADO; elemental)
**Hipótesis:** X finito; existe ρ con R(x) ≥ −ρ para todo x de X. Sin suponer signo ni forma de las interacciones.
**Tesis:** F(x̂) − F(x*) ≤ R(x̂) + ρ.

**Prueba.** F(x̂) − F(x*) = [A(x̂) − A(x*)] + R(x̂) − R(x*). El corchete es ≤ 0 porque x̂ minimiza A. Y −R(x*) ≤ ρ. ∎

R(x̂) se obtiene midiendo el conjunto una vez. ρ **no** se obtiene de las medidas sueltas: es una hipótesis. Si |R| ≤ ε en X, queda la cota habitual 2ε.

### Teorema 3. Mismas ventanas: el resto no es ruido de selección (DEMOSTRADO; elemental)
**Hipótesis:** evaluación determinista; sueltas, partida y conjunto se miden en las mismas ventanas W; F_w es la pérdida en la ventana w.
**Tesis:** si F_w es aditiva para cada w de W, el resto medio en W vale exactamente cero para todo x, aunque x se haya elegido mirando W.

**Prueba.** En cada w, D_w(x) = Σ_k d_{k,w}(x_k) por aditividad. Al promediar sobre W se conserva la igualdad. Vale para todo x a la vez y, por tanto, para el que se elija después de mirar. ∎

**Consecuencia:** un resto distinto de cero demuestra no aditividad en esas ventanas (incluido el redondeo numérico, que forma parte de F). **No dice** cuánto vale el resto medio en texto nuevo: elegir en W todavía puede favorecer ciertos valores del resto.

### Teorema 4. Límite de las medidas sueltas (DEMOSTRADO)
**Hipótesis:** K ≥ 2m grupos, cada uno con una sola mejora posible, de igual coste; caben exactamente m. D(S) = Σ_{k∈S} d_k + Σ_{pares de S} I_kl, con |I_kl| ≤ η. El método solo ve los d_k y es determinista.
**Tesis:** (a) si elige m grupos minimizando la suma, su arrepentimiento frente a cualquier otro conjunto de m es ≤ η·m(m−1). (b) Si todos los d_k son iguales, para cualquier método que elija m grupos hay interacciones admisibles con arrepentimiento exactamente η·m(m−1).

**Prueba.** (a) Un conjunto de m tiene m(m−1)/2 pares, así que |R| ≤ ηm(m−1)/2; se aplica el teorema 2 con ρ igual a ese valor. (b) Sea S lo elegido. Como K ≥ 2m, hay T disjunto de S con m grupos. Se pone I = +η dentro de S, −η dentro de T y 0 en el resto. Las sueltas no cambian, luego el método sigue eligiendo S. La diferencia es ηm(m−1)/2 + ηm(m−1)/2. ∎

**Corolario.** Sin cota η el arrepentimiento no está acotado. *Comprobado por enumeración:* m = 1, 2, 3 da 0; 0,02; 0,06 con η = 0,01, igual que la fórmula.

### Teorema 5. Qué correcciones no cambian nada (DEMOSTRADO)
**Hipótesis:** D(x) = h(A(x)) en X, con h estrictamente creciente.
**Tesis:** minimizar A y minimizar D dan los mismos repartos. En particular con D = cA, c > 0.
**Prueba.** A(x) < A(y) si y solo si h(A(x)) < h(A(y)). ∎

Un resto grande no implica elegir mal: el orden solo cambia por la parte del resto que **no** es función de la suma.

### Teorema 6. Primera y última medida (DEMOSTRADO; es el valor de Shapley de un juego de pares)
**Hipótesis:** D(S) = Σ_{k∈S} f_k + Σ_{pares de S} I_kl. Primera: p_k = D({k}). Última: u_k = D(S) − D(S∖{k}).
**Tesis:** D(S) = ½ Σ_{k∈S} (p_k + u_k).
**Prueba.** p_k = f_k y u_k = f_k + Σ_{l≠k} I_kl. Al sumar en k, cada par aparece dos veces en Σu_k. Luego ½Σ(p_k + u_k) = Σf_k + Σ_{pares} I_kl. ∎

Un término extra J que solo actúa con los K grupos juntos produce un error (K/2 − 1)·J: con muchos grupos se amplifica. *Comprobado:* 300 casos al azar con K = 6, error 0 al redondeo mostrado en ambas fórmulas.

**Uso:** u_k dice qué grupo pierde valor junto a los demás. Cuesta una medida por grupo, no una por pareja. Pero para *predecir* D(S) no sirve: u_k ya exige conocer D(S).

### Teorema 7. Cuándo sumar energías es razonable (DEMOSTRADO)
**Hipótesis:** pérdida cuadrática E(x) = ‖Σ_k v_k(x_k)‖², con v_k el error que llega a la salida desde el grupo k, en un producto escalar fijo. E_k = ‖v_k‖². C(x) es la matriz de cosenos entre los v_k, y para todo x de X sus valores propios están en [a, b], con a > 0. x̂ minimiza ΣE_k.
**Tesis:** E(x̂) ≤ (b/a)·E(x*).
**Prueba.** Con s_k = √E_k, E = sᵀCs, luego aΣE_k ≤ E ≤ bΣE_k. Entonces E(x̂) ≤ bΣE_k(x̂) ≤ bΣE_k(x*) ≤ (b/a)E(x*). ∎

Si los v_k son aleatorios, de media cero e independientes, la suma es exacta en esperanza, porque los productos cruzados tienen media cero. Si hay cancelación perfecta (a = 0), la cota no dice nada. Aquí el teorema es solo orientativo: a 3 bits la perplejidad casi se duplica y nada avala una pérdida cuadrática.

## Pruebas con las medidas guardadas

Fuente: "rondas_05B/mediciones.jsonl" (555 medidas) e "intercambios_05B/". Unidades: nats por token (Δ ln perplejidad). 48 grupos; vocabulario fijo. "ee" es el error típico por ventana.

### 1. Suma frente a conjunto en las mismas 64 ventanas — MEDIDO

| Reparto | Cambios | Suma | Real | Resto ± ee | Real/suma |
|---|---:|---:|---:|---:|---:|
| Una pasada, ±1 bit | 30 | −0,1838 | −0,1401 | 0,0437 ± 0,0124 | 0,76 |
| Una pasada, extrapolada | 33 | −0,1769 | −0,1276 | 0,0492 ± 0,0135 | 0,72 |
| Una pasada, varios bits medidos | 31 | −0,1956 | −0,1399 | 0,0557 ± 0,0125 | 0,72 |
| Ronda 1, completa | 21 | −0,0573 | −0,0385 | 0,0189 ± 0,0074 | 0,67 |
| Ronda 1, prudente | 12 | −0,0504 | −0,0387 | 0,0117 ± 0,0050 | 0,77 |

- Aquí la suma de la fila extrapolada usa los niveles **medidos**, no los extrapolados.
- Las filas comparten ventanas y muchas medidas sueltas: no son cinco confirmaciones independientes.
- El programa imprime también una fila "sencillo" (0,75). **No vale:** en 5 de sus 22 grupos la medida suelta usó tope de 6 bits y el conjunto, tope de 4. No era el mismo cambio.
- En las rondas siguientes las sumas son de milésimas y la proporción real/suma no es informativa.

### 2. El ensayo anterior no demostraba interacciones «mínimas» — MEDIDO
La auditoría (sección 56) las llama mínimas porque en 12 conjuntos el resto fue de −0,005 a +0,006. Pero con 24 ventanas su error típico es de 0,014–0,015. En el primero, 0,005 ± 0,027 (95 %, aproximado) es compatible con perder cerca de una cuarta parte de la mejora. Además, los 12 conjuntos tienen casi el mismo tamaño y suma. Lo correcto es «no se detectaron».

### 3. Dónde aparece la falta de aditividad — MEDIDO
- **Efecto a distancia.** Tras pasar de la partida al sencillo, los grupos *no tocados* valen 0,83 veces lo que valían [0,79; 0,87]; con la mitad de las ventanas como control del ruido, 0,84. Desde el sencillo en adelante ya no cambian: 0,98 a 1,00, con intervalos que incluyen el 1.
- **Entre los tocados.** En los 12 de 22 grupos del primer cambio donde existen ambas medidas, la última vale 0,72 veces la primera. Mayores caídas: atención de los bloques 5, 6 y 8. En la ronda 1 (6 de 12 grupos), 0,84.
- Faltan los demás grupos porque el recorte entre 2 y 6 bits impide deshacer el cambio. Por eso **el teorema 6 no se pudo contrastar entero**.

### 4. Una corrección global que falla — MEDIDO, resultado negativo
Probé la ley 1 + θD = Π(1 + θd_k), con un solo parámetro. Exige que los grupos no tocados se escalen por 1 + θD. La θ que sale de esos grupos es 1,2–1,5; la que sale de los conjuntos, 3,6–4,7; desde el sencillo, 24–25. Ni siquiera reajustando θ por el cambio de base concuerdan. **Descartada para estos datos.**

Un factor constante aprendido en los tres controles (0,73) prevé la ronda 1 así: −0,042 frente a −0,038 real, y −0,037 frente a −0,039. Sirve para prever el tamaño, son solo dos casos emparentados y, por el teorema 5, no mejora la elección.

### 5. Las tres pérdidas entre lo previsto y lo obtenido — MEDIDO
Para «una pasada, ±1 bit»: suma −0,184 → real en calibración −0,140 (no aditividad) → validación −0,118 ± 0,004 (cambio de ventanas; mezcla selección y diferencias entre textos). El sencillo, elegido con otras ventanas, también baja de −0,114 a −0,105, así que no toda la segunda caída es selección.

### 6. Forma de las curvas — MEDIDO
- 32 de 48 grupos tienen curva pérdida-bytes no convexa. Un reparto que solo use multiplicadores o la envolvente convexa pierde puntos: el mejor factible que encontró da −0,154 (±1 bit) frente a −0,184 exacto. Sin relleno final, que aquí no probé.
- El segundo bit añade menos de lo previsto por «error entre 4 por bit»: d(+2)/d(+1) mediana 1,12 en atención y 1,17 en redes internas, frente a 1,25. Hay mucha dispersión.
- 4 de 120 subidas empeoran y 2 de 96 bajadas mejoran en calibración. Puede ser ruido.

### 7. Certificado condicionado — DEDUCIDO
Si ningún reparto permitido rindiera más que su suma (ρ = 0), al de ±1 bit le quedarían como mucho 0,044 nats por ganar en calibración, y al de varios bits 0,056. Varias rondas ganaron 0,019 más que cualquiera de los dos, sin contradecirlo. **ρ = 0 no está demostrado:** algún conjunto medido rindió un poco más que su suma, dentro del ruido.

## Procedimiento recomendado — DEDUCIDO, no ensayado como tal

1. Medir sueltas y conjunto en las mismas ventanas, con **exactamente** los mismos cambios y topes.
2. Mochila exacta con niveles medidos; no extrapolar bits ni usar solo la envolvente convexa.
3. Medir el conjunto. Informar por separado suma, real y validación.
4. Desde el reparto nuevo, volver a medir todos los grupos si el cambio fue grande (aquí, 0,11 nats movió hasta los lejanos). Si fue pequeño (0,04 o menos), bastan los tocados.
5. Aceptar solo con ventanas que no eligieron. Parar cuando la mejor suma disponible sea menor que el error de medida. En el final de las rondas era de 0,0007 nats: con cambios de ±1 bit no queda nada visible, salvo interacciones favorables no medidas.

En lo ya medido, este tipo de bucle ganó a la mejor pasada única: −2,4 % [−2,8; −2,1] de perplejidad en examen. Gastó casi el doble de medidas, así que no prueba que iterar sea mejor a igual coste.

## Antecedentes

- [Shoham y Gersho, 1988](https://dblp.org/rec/journals/tsp/ShohamG88.html): reparto entre cuantizadores arbitrarios. Visto solo en el buscador.
- [CLADO, 2307.05657](https://arxiv.org/abs/2307.05657): mide errores por pares de capas y resuelve un programa entero cuadrático. Leído el resumen; no anuncia garantía formal.
- [CoopQ/IMPQ, 2509.15455](https://arxiv.org/abs/2509.15455v1): Shapley e interacciones por pares para modelos de lenguaje. Solo buscador; no pude leer el PDF.
- [TWLA, 2606.13054](https://arxiv.org/pdf/2606.13054): términos entre capas vecinas y programación dinámica. Solo buscador.
- [2609.25916](https://arxiv.org/pdf/2609.25916): mochila de elección múltiple con refinamiento entre capas. Solo buscador.

Corregir interacciones por pares, por tanto, ya está publicado. Los teoremas 2 a 7 son pasos elementales; no busqué cada enunciado y no los presento como nuevos.

## Abierto

1. Una cota ρ comprobable sin medir muchos conjuntos. Sin ella no hay certificado sobre la pérdida real.
2. Si modelar pares gana a volver a medir, **a igual número de medidas**. Los datos guardados no lo permiten.
3. Contrastar entero el teorema 6 y detectar interacciones de tres o más grupos: hacen falta cambios reversibles.
4. Si la no aditividad persiste con el códec compensado, cerca de 4 bits y en 7B. Aquí solo hay un modelo de 0,5B, WikiText en inglés y el códec antiguo.
5. El vocabulario quedó fijo; falta su interacción con el cuerpo.

## Reproducir

`./corre.sh analiza.py` y `./corre.sh analiza2.py`: segundos, un proceso, sin modelo ni GPU. Salidas: `resultados.txt`, `resultados2.txt` y `sueltas.npz`. El examen de "rondas_05B" no se usó para elegir ni ajustar nada; solo se cita su resultado. Todo el análisis es posterior a ver los informes previos.
