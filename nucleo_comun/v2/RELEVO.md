# Relevo de la versión 2 del núcleo (23-12-2026, parada ordenada antes de apagar el Mac)

## Estado
| Pieza | Estado | Dónde |
|---|---|---|
| Aprender y certificar | **Acabado**, solo desarrollo | `nucleo2.py` (SHA-256 9adcbfb47c…), `banco2.py`, `desarrollo2.py`, `APRENDER.md`, `informes/aprender_y_certificar.json` |
| Vigilar | **Acabado**, solo desarrollo | `vigilancia.py`, `prueba_vigilancia.py`, `VIGILAR.md`, `informes/vigilar.json` |
| Auditor de la versión 2 | **Cortado a medias** al parar | `auditoria/` (guiones y `resultados.jsonl` parciales). Hay que repetirlo |
| Cierre (arreglos y `ESTADO.md`) | Sin empezar | — |
| Galaxy Zoo | Tarea fijada y adaptador escrito, **sin medir nada** | `TAREA_GALAXY_ZOO.md`, `gz.py`, `ad_galaxias.py` |
| Rivales de Galaxy Zoo | Congelados por la otra conversación | `../../rivales_galaxy_zoo/`, huella 0dfc9b517d79c2ae |
| Examen | **Cerrado, sin abrir** | `../datos_nuevos/` (archivos sin permiso de lectura; fuera del repositorio) |
| Criterio | Borrador, sin sellar | `CRITERIO_V2.md`, `NOTAS_EXAMEN.md` |

## Qué dice el desarrollo (no confirma nada)
- La versión 2 gana a la versión 1 en las tres aplicaciones antiguas: 22 % menos en votos, 11 % en documentos y 32 % en selector.
- Frente a los mejores rivales: **empata** en votos (regla de dos rasgos) y en selector (tamaño fijo), y **pierde** en documentos contra D1 (9-14 % más gasto).
- Vigilancia: avisa en plazo en el 94-95 % de las pruebas con votos (la versión 1, 25-33 %) y auditar cuesta mucho menos.
- Números a batir en Galaxy Zoo (desarrollo): 10,78 votos (umbral de probabilidad, «con ventaja») y 11,58 (parada óptima estricta).

## Para reanudar, por orden
1. Repetir el auditor y el cierre: relanzar el flujo guardado en `informes/flujo_v2.js` con `resumeFromRunId: wf_8d5c85e9-84c` (reutiliza los dos constructores ya acabados y repite auditor y cierre). Si la reanudación no está disponible, lanzar solo esas dos fases con los informes de `informes/`.
2. Medir la versión 2 en la mitad de DESARROLLO de Galaxy Zoo con `ad_galaxias.py`, las 3.000 galaxias de calibración y `propuesta` vacía. Sin variantes del adaptador.
3. Rehacer el reparto de MuSiQue por grupos de preguntas conectadas (el 61 % comparte párrafos), mirando solo la estructura.
4. Sellar `CRITERIO_V2.md`, congelar con SHA-256 núcleo, vigilancia, adaptadores y rivales, y avisar a la otra conversación para la copia etiquetada.
5. Abrir el examen UNA vez: `chmod 400` sobre `../datos_nuevos/galaxy_zoo/examen.npz` y evaluar todo a la vez, pieza a pieza.

## Avisos
- Todo cálculo se lanza con `../turno.sh` delante (dos plazas; no arranca con batería ≤ 4 % ni con menos de 1.000 MB de disco).
- Los costes por caso de la versión 1 que usó `desarrollo2.py` estaban en una carpeta temporal y se pierden al apagar: se recalculan en unos 12 s por aplicación.
- No hay ningún proceso mío en marcha tras esta parada.
