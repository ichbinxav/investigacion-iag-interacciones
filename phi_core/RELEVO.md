# Relevo de PHI CORE (23-12-2026, 13:10)

Parado a mano y limpio porque se va a apagar el Mac. **La máquina NO está congelada y el examen a ciegas NO se ha pasado ni abierto.**

## Qué hay
- `nucleo.py` (bucle), `lenguajes/` (enteros, automatas, continuo, programas), `planifica.py`. Copia y huellas de este momento: `copias/1310/` y `HUELLAS_1310.sha256`.
- `CRITERIO.md`: qué tiene que cumplir, escrito antes de medir. `QUE_PUSIMOS.md`: qué es nuestro y qué aprende sola.
- `universos/`: examen a ciegas y rivales, escritos por otro agente. **No abrir `examen.py`.**
- `examen_corre.py`: pasa un caso y lo guarda. Probado solo con un rival.
- `pruebas/REVISION_NUCLEO.md`: fallos del núcleo. Aplicados: reparar encadenado, longitud, presupuesto del examen, `acaba()`, listón, mínimos, no vigilar con menos de 30 pasos de comprobación y el arreglo del lenguaje tramposo (`_fia`: 0 de 20). Sin aplicar, porque no cambiaron nada en 150 mundos: `vigila`, `constante`.
- `bloques13/`: los 13 bloques de PHI reconstruidos (RESUMEN_A, B y C).
- `teoria/`: 64 resultados matemáticos con sus refutaciones, `UNION.md` y su refutación.

## Qué estaba corriendo y se cortó
1. **Piezas candidatas** (`candidatos/`: costura, cizalla, catas, eco, ocultas, prima). Las seis están escritas. Su medida en el banco común quedó así (de 60 casos): cizalla 60, ocultas 60, prima 60, catas 57, costura 57, eco 46. **Faltaba el revisor**, que debía repetirlas con semillas nuevas y probarlas juntas. No hay veredicto: ninguna ha entrado en la máquina.
2. **Cognition Zero en PHI** (`candidatos/cz_*.md` y `cz_*.py`): el mapa de qué mecanismos funcionan, cuáles están dentro y qué código original se aprovecha. Escritos a, d y e; b y c a medias. Faltaba el cierre (`COGNITION_ZERO_EN_PHI.md`).
3. **Base del banco con el núcleo arreglado** (`pruebas/banco_base_v2`): 36 de 60. La base vieja (`banco_base`) es del núcleo anterior al arreglo `_fia`.

## Para reanudar
Base del banco, desde `phi_core/pruebas` (se salta lo hecho):

```bash
nohup ./banco.sh banco_base_v2 - 4 > /dev/null 2>&1 &
```

Los dos trabajos de agentes se reanudan desde la conversación de Claude con sus guiones, copiados en `../relevo_temporales/`: `enchufar-matematicas` (wf_a0844572-5f5) y `cognition-zero-en-phi` (wf_77b5beb4-cd2). Los agentes que no habían acabado empiezan su parte de nuevo, pero sus archivos ya escritos siguen ahí.

## Orden de lo que falta
1. Acabar `banco_base_v2` y comparar cada candidata contra ella (`banco_lee.py banco_base_v2 banco_X`). Las medidas de las candidatas empezaron con el núcleo anterior: repetir las que queden dudosas.
2. Revisor: semillas nuevas, todas juntas. Entra solo lo que mejore sin dañar. Lo que entre cuenta como incorporado por nosotros.
3. Congelar (huellas) y avisar para la copia etiquetada.
4. Examen, una sola vez, semillas 5000 a 5019, 12 familias: primero `phi` y los cinco rivales; después la máquina sin cada pieza. Ejemplo de un caso: `examen_corre.py resultados_examen phi 0 5000`.
5. Leer con el criterio. No tocar nada entre congelar y leer.

## Incidencias de hoy
- 11:16: un agente llenó el disco con una salida que se copiaba a sí misma. Resuelto.
- 13:01: rompí `nucleo.py` unos 3 minutos al aplicar un arreglo. Corregido; las pruebas del núcleo pasan.
- Temporales de los agentes: copia en `../relevo_temporales/scratchpad_2026-12-23_1310.tgz` (sin datos grandes).
