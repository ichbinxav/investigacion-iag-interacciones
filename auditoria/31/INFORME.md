# Auditoría 31: rondas_05B

**Veredicto.** Las cifras principales se sostienen: las he rehecho desde las pérdidas guardadas y coinciden. No he visto fuga entre ajuste y examen. Dos frases de la interpretación no se sostienen y hay que corregirlas. Con lo ya medido se refuerza la conclusión de que iterar aporta, pero solo en validación.

## Comprobado (ejecutado)

- Examen: 7 perplejidades, 12 intervalos, y huella y bytes de los 6 repartos. Todo repite (`comprueba.py`).
- `SHA256SUMS`: 13 de 13 correctas. Tabla de grupos, MB, anchuras y correlaciones: repiten.
- Ventanas vecinas: con tramos de 64, rondas frente al control da −2,9 a −1,9 %. La conclusión no cambia.

## Fallos

**Medios**
1. **«Las prioridades solo cambian donde se tocan los bits» y «medir los vecinos aportó poco» (`INFORME.md`, «Cómo convergió») no se sostienen.**
   - La correlación de 0,999 en grupos lejanos es cierta, pero la ronda 3 se decidió por un cambio pequeño en un grupo ni tocado ni contiguo. `L12.attn +1` pasa de −0,0019 a −0,0056 (cambio −0,0036; IC −0,0049 a −0,0022).
   - Con la regla prudente, volver a medir solo lo tocado habría dado 0 cambios tras las rondas 1 y 3. Midiéndolo todo salieron los 2 y 3 cambios que se aceptaron. Valen poco: −0,45 % y −0,16 % en validación.
2. **«Este ensayo no separa» interacción y ruido: en buena parte sí.** Suma y efecto real se midieron en las mismas 64 ventanas, así que en ellas la diferencia es falta de aditividad, no ruido de muestreo. En el control principal son 0,056 de 0,196 (IC 0,032 a 0,080). El ruido de elección se ve en otro sitio: la mejora en validación es el 84-89 % de la de calibración (ese cociente mezcla también textos distintos).
   - Límite: los grupos se eligieron en esas ventanas y eso puede inflar la diferencia.
   - Límite: en `intercambios_05B` (24 ventanas de otros textos) la suma acierta, con cociente 0,96-1,04. La interacción depende de los textos.
3. **La carpeta no se puede volver a ejecutar tal cual.** `comun.py` carga el códec de una carpeta temporal que ya no existe, y `codec.py` no figura en `SHA256SUMS`. Hay dos copias idénticas (`combinado_05B/lib/` y `agentes/reproducibilidad/rescate/cabeza/lib/`), pero nada demuestra que sean la usada.

**Leves**
4. La ronda 5 se aceptó con z = −2,1 tras cuatro comparaciones sobre la misma validación. No pasa una corrección por repetición. Afecta a un 0,16 %.
5. Ya señalados en `REVISION.txt` y sin corregir en el informe: las 8 sondas al azar del protocolo nunca se ejecutaron; el examen no incluye el reparto de la ronda 1; otras pruebas del proyecto ya habían usado esas ventanas de examen; el método no es nuevo; no hay rival externo.

## Mejoras medidas

| Qué | Antes | Después |
|---|---|---|
| Iterar a menor gasto | «Las rondas gastaron casi el doble»: ventaja sin separar | Sencillo + **una** ronda gana al control principal un 1,0 % en validación (IC −1,5 a −0,5), con 7.816 ventanas evaluadas frente a 12.032 (65 %) |
| Repetir el análisis sin modelo | No arranca: falta la carpeta del códec | `base.py` lee las 555 medidas y rehace bytes, repartos y mochila |

- La primera fila es posterior y en validación, no en examen. El control se eligió como el mejor en esa misma validación, lo que juega en contra de la ronda. A favor de la ronda: el sencillo se eligió con otras 24 ventanas, así que vio textos distintos.
- **Probado y descartado: corregir la suma con un factor fijo.** Ajustado en los controles (0,732), baja el error en las rondas de 0,0056 a 0,0020. Fuera, en `intercambios_05B`, lo sube de 0,003 a 0,035. No usarlo: hay que medir el conjunto.
- **Regla de elección** (elegir con 32 ventanas, mirar en las otras 32; solo suma de efectos). Al principio gana la regla completa (−0,043 frente a −0,036 desde el sencillo). Tras la ronda 1, la completa empeora (+0,007) y la prudente queda en cero (+0,001). Medir las dos, como se hizo, es acertado. Con 64 ventanas ya no se distingue mucho más.

`TEXTO_PROPUESTO.md` trae las frases corregidas.

## Para la IAG (PHI CORE)

- **Ayuda:** la disciplina de actuar, volver a medir todo lo barato, probar el conjunto y aceptar solo con datos apartados. También ser atrevido cuando el efecto es grande y prudente cuando se acerca al ruido.
- **No ayuda:** la tabla de bits (códec antiguo, un modelo), el factor 0,732, ni suponer que los efectos se suman. Nada de aquí mide inteligencia general, y no he probado nada de esto dentro de PHI CORE.

## Falta

- Medir la ronda 1 en un examen nuevo, con ventanas sin gastar. Necesita GPU.
- Repetirlo sobre el códec con compensación y contra EXL3 o llama.cpp a igual tamaño.

## No mirado

No he cargado el modelo ni recodificado teselas: las pérdidas se toman como están guardadas. No he comprobado los programas de `revision/`, `cpu/` y `viejo/`, ni las citas externas de `REVISION.txt`. La ausencia de solape la he leído en `ventanas.json` y en el código, no la he recalculado. `decision.py` tardó algo más de 60 s y superó el límite de 40.

Reproducir: `python -W ignore -B comprueba.py` (y `decision.py`, `externo.py`, `cierre.py`, `cuentas.py`); salidas en `salida_*.txt`.
