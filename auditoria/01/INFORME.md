# Auditoría 01: agente_conjunto

23-12-2026. Posterior al examen: nada de esto cambia sus cifras oficiales. No se ha tocado ningún archivo de `agente_conjunto/`.

## Veredicto
**Los tres criterios se sostienen.** Recalculado con otro programa desde los 210 archivos guardados: C1 300 de 300, C2 0 de 300, C3 +1,73 puntos [+1,23 a +2,23] frente a `ric`. Cuadran las huellas de reglas vigentes, agente, examen y resultados. Repetidos 2 mundos con el agente congelado: idénticos en todo menos el tiempo. No he encontrado fuga del examen al agente en el código. Lo que falla es una frase sobre las fechas, la alarma para excepciones raras y parte del rastro de la revisión.

## Fallos
**Medios**
1. **Las fechas no apoyan que el examen fuera ciego.** `RESULTADO.md` (Límites) dice que lo apoyan. El examen quedó congelado a las 7:09, en la misma carpeta; después se modificaron `contextos.py` (7:25), `hipotesis.py` (7:40), `conjunto.py` (7:56) y `clasicos.py` (7:57). Las fechas solo apoyan que el agente se cerró antes del lanzamiento (8:05). No es prueba de trampa: es que la ceguera descansa solo en la palabra de quien lo construyó.
2. **La alarma excluye por diseño las excepciones raras.** `piezas/base.py`, `_TASA`: el desajuste genérico empieza en el 15 % de fallos, y las excepciones van del 1 al 10 %. De ahí buena parte del 11 de 100.
3. **La revisión no se puede rehacer entera con lo guardado.** `comp.py`, `fin.py` y `grupo3.py` leen `todo.json`; `grupo3.py` lee también `cabeB_*.json`; `cabe.py` y `planrival.py`, `mundos_*.pkl`. No están (los mundos sí se regeneran con `gen.py`). El reparto dentro/fuera de la biblioteca depende hoy de `g3.json`.

**Leves**
4. El intervalo publicado vale para estas 12 familias. Para hablar de familias nuevas, la unidad es la familia (ver mejora 2).
5. Los rivales también acaban avisando: contando lo que ven durante la prueba, `ric` pasa de 284 a 298 de 300 mundos ajenos. La ventaja en alarma con 300 observaciones es sobre todo de rapidez.
6. El revisor probó dos versiones de `ric` con más memoria en F1, F8 y F10 (75 mundos) y `RESULTADO.md` no lo cuenta. No mejoran: la ventaja quedaría en +1,85 y +1,98.
7. `CONGELADO_REGLAS_v1.sha256` no cuadra con `CONTRATO.md` ni `mundo.py`: se cambiaron a las 6:44, antes de construir nada, y no está explicado en el diario.

## Mejoras medidas
**1. Alarma para excepciones raras** (`alarma_rara.py`). Añade la hipótesis «ley del catálogo más un fallo extra del 2 al 12 %», con el mismo previo y el mismo umbral que la original.

| Prueba, mundos nuevos | Antes | Después |
|---|---|---|
| Confirmación, 190 mundos con excepciones | 7 | **13** |
| de ellos, sin ruido (41) | 7 | **13** |
| de ellos, con ruido (149) | 0 | 0 |
| Falsas alarmas, 560 mundos de catálogo | 0 | 0 (límite superior unilateral del 95 %: 0,53 %) |
| Agente completo, 14 mundos sin ruido con excepciones | 4 | 7 |
| Agente completo, 25 mundos de catálogo | 0 | 0 |

- **Solo sirve sin ruido.** Las dos primeras pruebas usan exploración pareja, no la del agente; con el agente completo hay pocos mundos.
- Antes probé a calibrar el umbral con mundos de catálogo: 65 de 300 avisos, pero 10 falsas alarmas de 390 (2,6 %), que incumple C2. Descartado. La versión fija pasó de 25 a 41 de 300 en esos mundos de ajuste; la tabla usa semillas nuevas.
- Con ruido el límite está en los datos: aun conociendo el ruido, para un fallo extra del 5 % harían falta unas 360, 640 y 900 observaciones por acción (ruido 5, 10 y 15 %). Hay unas 46.

**2. C3 con la familia como unidad.** En mundos ajenos, +3,42 [+2,46 a +4,42] por vidas pasa a **+3,42 [+1,37 a +5,47]** por familias (12, t). El doble de ancho; sigue por encima de cero.

**3. Texto propuesto para `RESULTADO.md`.** Donde dice «se apoya en su palabra y en las fechas de los archivos, que lo apoyan pero no lo prueban», poner: «se apoya solo en su palabra: el agente se siguió modificando hasta 47 minutos después de congelar el examen».

## Para PHI CORE
- **Ayuda:** la verosimilitud común con ruido compartido por todo el mundo (0 falsas alarmas), planificar llevando el contexto recordado y la alarma con dos escalas de fallo.
- **No ayuda, tal como está:** memoria, elegir qué explorar, comprobación aparte y reserva. Ninguna mostró efecto en tareas.
- **Sigue sin resolverse:** crear piezas que nadie le dio. En los 31 mundos fuera de la biblioteca no hay ventaja demostrada en tareas (+2,4 [−2,0 a +6,6]).
- **Siguiente examen:** guardarlo donde el constructor no pueda leerlo, y publicar su huella antes de escribir el agente.

## Lo que falta
- No he repetido el examen entero (solo 2 mundos), ni los rivales, ni la práctica, ni la replanificación del revisor; de esta última solo he rehecho cuentas con sus salidas.
- No he recalculado qué mundos caben en la biblioteca; uso `g3.json`.
- No he construido el rival de la misma clase que falta.
- `alarma_rara.py` no se ha medido en tareas ni en las excepciones del examen ya abierto.

Programas y datos: `pruebas/`. `recalc.py` y `um.py` se lanzan desde `agente_conjunto/`; los demás reciben una copia de sus carpetas de código.
