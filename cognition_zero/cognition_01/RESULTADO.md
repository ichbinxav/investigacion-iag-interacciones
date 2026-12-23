# COGNITION_01: qué se sostiene
23-12-2026. Origen: `COGNITION_01.zip` (sha256 6cff9868…). Copia del código en `original/`.

**Se repite exacto.** 19.200 filas de validación y 9.216 de desarrollo, idénticas salvo los tiempos. Causalidad idéntica. Tres pruebas propias correctas.

**La mejora es real, pero frente a un rival débil.** Transferencia + novedad, presupuesto 2.000, 1.440 tareas:

| Método | Aciertos | Trabajo por acierto |
|---|---:|---:|
| Búsqueda en frío (original) | 435 (30,2 %) | 5.374 |
| Híbrido con memoria (original) | 519 (36,0 %) | 4.290 |
| Búsqueda bidireccional, sin memoria (rival añadido) | 1.388 (96,4 %) | 411 |

El híbrido gana 5,83 puntos a la búsqueda en frío [4,03; 7,57]. La bidireccional le gana 60,35 [56,53; 64,10]. Ve los mismos 16 ejemplos y tiene el mismo tope de candidatos; usa además que las ocho operaciones se pueden invertir. Comete 12 errores por 3 del híbrido, porque contesta muchas más tareas.

**¿Ayuda la memoria a ese rival?** Criterio escrito antes (`CRITERIO_memoria.txt`), semillas nuevas 5000–5019. Mixto menos bidireccional, en puntos:

| Presupuesto | Diferencia | Intervalo 95 % |
|---:|---:|---|
| 100 | −0,10 | [−1,88; 1,70] |
| **200 (principal)** | **−6,67** | [−9,20; −4,13] |
| 500 | −5,21 | [−7,74; −2,60] |
| 2.000 | +1,11 | [0,42; 1,87] |

No cumple el criterio. A favor: las piezas aprendidas superan siempre a piezas al azar (de 8 a 10 puntos) y, con presupuesto 100, la biblioteca sola gana 9,32 puntos en tareas que reutilizan piezas, a cambio de perder 23,02 en las nuevas.

**Causalidad.** El ensayo muestra lo conocido: intervenir distingue X→Y de Y→X y observar no.

**Límites.** Mundos pequeños con operaciones invertibles; si no se pueden invertir, este rival no sirve tal cual. No es una IAG ni lo afirma su autor.
