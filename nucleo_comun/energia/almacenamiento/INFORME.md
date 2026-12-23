# Almacenamiento, copias y comprobación de integridad

## Respuesta
**No hay un ahorro del 50 % demostrado leyendo menos.** En un disco duro encendido manda el consumo fijo. Repasar entero cada semana un disco de 18 TB supone cerca del **6,8 %** de su energía, y una vez al mes el 1,7 % [DEDUCIDO de la ficha]. Ese es el techo de cualquier método que solo quite repasos.

Probé a no repasar lo que una lectura normal ya comprobó. **Fracasó según el criterio previo: 0 de 5 cargas** (hacían falta 3). Quitó como mucho el 37 % de la energía *adicional* modelada del repaso, cerca del 2,5 % de la energía total del disco. La idea básica ya existe (Duet, 2015).

Lo que sí puede pasar del 50 % ataca el consumo fijo: apagar discos de archivo o necesitar menos discos. Es conocido, se usa ya y no sirve para todo.

## 1. En qué se va la energía
| Dato | Valor | Tipo |
|---|---|---|
| Electricidad del almacenamiento en centros de datos de EE. UU., 2023 | 16 de 176 TWh, un 9 % | CONOCIDO [1]; el 9 % es DEDUCIDO |
| Parte de discos duros | 12,3 TWh | CONOCIDO [1] |
| Disco de 18 TB: reposo / lectura seguida / lectura aleatoria | 5,26 / 7,85 / 9,45 W | CONOCIDO [2] |
| El mismo, cabezas retiradas y giro lento / motor parado | 2,73 / 1,31 W | CONOCIDO [2] |

Cuenta del repaso, suponiendo 200 MB/s de media (la ficha da 270 de máximo): 18 TB son 25 h. La energía añadida es 25 × (7,85 − 5,26) = 65 Wh. En una semana el reposo gasta 168 × 5,26 = 884 Wh, luego 65 / (884 + 65) = **6,8 %**. Si el disco tiene más trabajo, o se cuentan servidor y refrigeración fijos, el porcentaje baja. No hay vatios medidos por mí. En memoria flash la proporción es otra y no la he calculado.

Consecuencia: aunque **todo** el almacenamiento bajara a la mitad, el centro de datos ahorraría en torno a un 4,5 % (sin contar el arrastre de la refrigeración).

## 2. Qué es evitable y qué se hace ya
| Gasto | Remedio | Situación |
|---|---|---|
| Discos girando sin uso | Pararlos | CONOCIDO. Con un repaso mensual de 25 h y parado el resto: 1,54 frente a 5,35 W, **−71 % del disco** [DEDUCIDO]. No cuenta arranques, bandeja ni servidor; exige aceptar segundos de espera y datos que casi nadie lea |
| Tres copias completas | Código 12+4: 1,33 veces los datos en vez de 3 | CONOCIDO y habitual. −56 % de capacidad bruta [DEDUCIDO]; solo ahorra energía si se retiran discos, y no hay ganancia si ya se usa |
| Copias completas repetidas | Copias incrementales, registro de bloques cambiados, deduplicación | CONOCIDO. Es el rival correcto, no la copia completa |
| Repaso y copia leen lo mismo dos veces | Una sola pasada para ambos | CONOCIDO: Duet informa de ≥50 % menos **lecturas y escrituras de mantenimiento** [3]; no es energía |
| Repasar lo recién leído | Darlo por comprobado | CONOCIDO: Duet [3]; Schwarz y otros (2004) aprovechan discos ya encendidos [4] |

No se debe suprimir el repaso: en un estudio de campo detectó más del 60 % de los errores latentes [5, visto solo en el buscador].

## 3. Matemáticas
**A. Mínimo de repasos.** *Hipótesis:* un bloque; tiempo continuo; una lectura normal que llega al disco comprueba su suma; ningún hueco entre comprobaciones puede pasar de T. *Afirmación:* en un hueco natural g el mínimo es ⌈g/T⌉−1 repasos, y repasar justo al cumplir T lo alcanza sin conocer el futuro. *Prueba:* k repasos parten g en k+1 trozos de longitud ≤T, luego k+1 ≥ g/T. Repasar cada T deja exactamente ⌈g/T⌉ trozos. Los huecos distintos no se afectan y los costes se suman. ∎ [DEMOSTRADO; 512 casos pequeños enumerados, 0 discrepancias]

**B. Techo con lecturas al azar.** *Hipótesis adicional:* lecturas de Poisson de ritmo λ, x = λT. *Afirmación:* la fracción mínima de repasos frente al repaso fijo es **x/(eˣ−1)**. *Prueba:* cada comprobación reinicia el proceso. El ciclo dura min(X,T), de media (1−e⁻ˣ)/λ, y acaba en repaso con probabilidad e⁻ˣ. El ritmo es λ/(eˣ−1); el fijo es 1/T. ∎ [DEMOSTRADO] Para quitar la mitad hacen falta x ≥ 1,256 lecturas completas de **cada** bloque por periodo. Con x = 0,05 se quita solo el 2,5 %.

**C. Versión por visitas.** Se visita cada T/m y se repasa si la edad supera τ = T(1−1/m). *Garantía:* lo no repasado tiene edad ≤τ y en la visita siguiente ≤T. *Coste:* k repasos dentro de un hueco g cumplen kτ < g. ∎ [DEMOSTRADO] Además, si el daño llega en un instante uniforme, la espera media hasta detectarlo es E[g²]/(2E[g]) ≤ T/2: no peor que la del repaso fijo.

**D. Un muestreo no sustituye al repaso.** *Hipótesis:* n bloques, uno solo dañado en posición uniforme e independiente, y nada más informa sobre él. *Afirmación:* detectarlo con probabilidad ≥1−δ exige leer al menos (1−δ)n bloques de media en un disco sano. *Prueba:* hasta tocar el dañado, el método ve lo mismo que en el disco sano y lee el mismo conjunto Q; la probabilidad de que lo contenga es E|Q|/n. ∎ [DEMOSTRADO] **Leer la mitad deja escapar la mitad de los daños aislados.** Muestrear sí detecta daños extensos: 459 bloques bastan para ver con el 99 % un daño del 1 %. Pero responde a otra pregunta.

No afirmo que A-D sean resultados nuevos.

## 4. Prueba
Simulación de 8.192 bloques de 1 MiB. Ajuste con 3 semillas y examen con otras 10. Criterio previo en [CRITERIO.md](CRITERIO.md). Energía **modelada** sobre el reposo, con saltos de 8 ms supuestos. El rival es Duet adaptado para cumplir la misma garantía T.

| Carga | Bloques repasados frente al fijo | Ahorro de energía adicional frente al fijo | Frente al rival | Total del disco, repaso semanal [DEDUCIDO] |
|---|---:|---:|---:|---:|
| Archivo | 100 % | **0 %** | 1,7 % | 0 % |
| Web desigual | 78,4 % | 14,9 % | 5,4 % | 1,0 % |
| Uniforme, x≈1 | 59,8 % | 34,7 % | 18,3 % | 2,4 % |
| Copia completa a hora variable | 63,0 % | 37,0 % (20-50) | 34,5 % | 2,5 % |
| Base de datos, lecturas pequeñas | 100 % | **0 %** | 0 % | 0 % |

[MEDIDO en simulación, salvo la última columna] El hueco máximo no pasó de T en ningún caso. En archivo el ajuste eligió el repaso fijo: saltar bloques habría gastado un 3,5 % **más**, por los saltos. En «uniforme» la teoría daba 58,2 %; la diferencia encaja con las visitas discretas y las lecturas servidas desde memoria.

Con copias completas hay algo más simple: si el plazo T supera el intervalo máximo entre copias, la propia copia basta y el repaso añadido es cero [DEDUCIDO de A]. Exige que la copia lea todos los bloques del disco, incluidas las réplicas y la paridad.

**La paradoja:** si se paran los discos de archivo, el repaso pasa a pesar cerca del 18 % de lo que queda, pero ahí apenas hay lecturas que aprovechar.

**Límites:** cargas inventadas; visitas instantáneas; no se modelan escrituras, réplicas, el gasto de guardar edades (2 bytes por MiB, unos 34 MB por disco) ni la energía del procesador. Esto último favorece al método. En contra: lo leído de paso al unir huecos no se acreditó.

## 5. Hasta dónde llega el objetivo
- «50 % menos de lecturas de mantenimiento» es posible en algunos casos. «50 % menos de energía» por esa vía, no: el techo es el 6,8 % del disco en el caso semanal calculado.
- El 50 % del disco es plausible en archivo que hoy esté siempre girando. Falta saber qué parte de los sistemas está así: no he encontrado base para decir que sea el 60-70 %.
- Prueba útil siguiente: medir en el enchufe un equipo de copias durante una semana, siempre girando y con parada programada, contando arranques y accesos fallidos.

## Fuentes
1. [LBNL, 2024](https://eta-publications.lbl.gov/sites/default/files/2024-12/us_data_center_energy_usage_report_lbnl-2001637.pdf), leídos los apartados de almacenamiento; los 176 TWh, solo en el buscador.
2. [Manual del Exos X18 SATA](https://www.seagate.com/www-content/product-content/enterprise-hdd-fam/exos-x18/_shared/en-us/docs/100865854a.pdf), tabla 6 leída.
3. [Duet, SOSP 2015](https://www.eecg.utoronto.ca/~ashvin/publications/opportunistic-storage-maintenance.pdf), leídos fragmentos.
4. [Schwarz y otros, 2004](https://www.crss.ucsc.edu/pub/schwarz-mascots04.html), solo en el buscador.
5. [Schroeder y otros, FAST 2010](https://static.usenix.org/events/fast10/tech/full_papers/schroeder.pdf), solo en el buscador.

Lo dicho sobre códigos 12+4, parada de discos y copias incrementales es conocimiento general, sin fuente leída aquí.

Archivos: [prueba.py](prueba.py), [resultados.json](resultados.json), [salida.txt](salida.txt). Cálculo: unos 6 s.
