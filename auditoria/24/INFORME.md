# Auditoría 24: núcleo común (23-12-2026)

## Veredicto
La versión 1 está bien contada: **la generalidad no queda apoyada**, y `RESULTADO.md` lo dice. Las ocho huellas cuadran y la tabla de repartos (40+40+40) me sale igual desde los datos guardados. Quedaban defectos conocidos sin arreglar. Los he juntado en `nucleo11.py`, que usa los mismos adaptadores y no toca lo congelado:

| | Versión 1 | 1.1 | Datos |
|---|---:|---:|---|
| Selector, coste/referencia | 0,4118 | **0,3800** (−7,7 %) | 40 repartos |
| Documentos, coste/referencia | 0,7926 | **0,7215** (−9,0 %) | 20 repartos (0-19) |
| Votos, coste/referencia | **0,0582** | 0,0594 (**+2,2 %, peor**) | 12 repartos (0-11) |
| Repartos que pasan del riesgo | 0 / 0 / 0 | 0 / 0 / 0 | los mismos |
| Votos: avisa antes de 5.000 casos difíciles | 0 de 40 | **26 de 40** | mitad de examen |
| Votos: avisa antes de 10.000 | 0 de 40 | **38 de 40** | igual |
| Votos: sobrecoste de auditar | 71 % | **17,7 %** | igual |
| Votos: ahorro neto con auditoría (deducido) | 88,8 % | **92,3 %** | igual |

**No es una confirmación.** Todos estos datos ya estaban usados, los repartos se solapan y las familias propuestas se conocían de antes. Además, la 1.1 **no gana al mejor rival sencillo**: selector 0,3800 frente a 0,3770; documentos 0,7215 frente a 0,7148 (gana 7, empata 7, pierde 6). Pasa de perder a empatar, y lo hace sobre todo porque el adaptador le propone esa misma regla. Sin propuesta, la mejora baja al 3,8 % y al 5,6 %.

## Fallos
**Graves (ya conocidos, reproducidos aquí)**
1. El aviso de cambios no salta en votos: 0 de 40 en 10.000 casos con riesgo del 3,44 % y promesa del 1 % (`cambio11.py examen v1`).
2. En documentos pierde frente a «enlace con umbral»: por más del 3 % en 34 de 40 repartos, contra el mejor rival de cada uno (`tablas.py`).

**Medios**
3. **Nuevo. Al reiniciar el programa se olvida la alarma.** `Ejecutor` (nucleo.py, 223-234) no guarda capital ni alarma: tras avisar, un reinicio vuelve a la política barata (`pruebas11.py`, punto 3). El `Vigilante` de `v2/vigilancia.py`, aún en obras, escribe un registro pero no veo cómo reanudarlo (solo leído).
4. **Nuevo. El criterio «incumple como mucho el 10 % de los repartos» castiga a quien usa bien el riesgo.** Compara la tasa del examen, con su ruido, y no el riesgo real. Una política con riesgo real del 90 % de lo pedido, que cumple, sale como incumplidora el 27 % de las veces con 1.632 casos y el 23 % con 4.855 (`extra11.py`). El criterio de la versión 2 repite la frase: hay que cambiarla **antes** de congelar, por ejemplo contando solo los repartos cuya cota inferior del 95 % pase del límite.
5. `cota` se desborda: con 1.000 fallos de 5.000 da 0,2000 y lo exacto es 0,2095. Con `exacto=True` se ignora `puede_parar`: 15,0 tiradas en vez de 9,96. Ya conocidos; reproducidos.
6. El contrato pide `fallo` antes de recorrer la referencia (nucleo.py, 231). Una aplicación real aún no sabe entonces la respuesta.

**Leves**
7. **Nuevo. `repartos.py` (líneas 2-4) no reinicia la lista entre semillas**, así que el reparto «s» depende de en qué semilla empezó el proceso. En documentos hay mezcla de arranques. Los repartos siguen siendo al azar y las cifras valen, pero no se repiten con solo la semilla. `orden_repartos.py` recupera el arranque de los 117 guardados cuando lo pasé.
8. La prueba «sin estructura» de documentos (`cambios.py`, línea 12) baraja puntuaciones y enlaces, pero deja intacta la señal «palabras de la pregunta ya vistas». No es del todo sin señal. Solo leído.
9. `energia/buscadores` no tiene informe, y CERT, que prometía cero discrepancias, da 3 y 4 en imágenes (`salida.txt`). `energia/climatizacion` está vacía. No he mirado si `producto/` lo corrige.

## Qué cambia la 1.1
- Reglas de un rasgo probadas con todos los casos (P*, de `nucleo_menosdatos`) y una familia propuesta por el adaptador.
- Reglas de dos rasgos, elegidas en A y probadas en S. **Aportan poco**: 0,3806 → 0,3800 en selector, 0,7262 → 0,7215 en documentos y peor en votos (0,0586 → 0,0594).
- Aviso de `nucleo_alarma` con auditoría variable, estado que se guarda y auditoría cortada cuando el veredicto ya es seguro (0 veredictos distintos en 5.145; 48,0 → 23,9 votos).
- `cota` en logaritmos, `exacto` corregido y control de fallos 0/1, costes negativos y NaN.

Comprobado: 0 de 40 aprendizajes con la moneda pasan del 5 % prometido; las reglas de dos rasgos no cambian al alterar los datos de S; 2 falsas alarmas de 300 con riesgo justo en el límite (garantía: 4,9 %).

## Para PHI CORE
**Ayuda:** certificar «me fío / no lo sé» con pruebas en orden fijo; el aviso que no se agota, para la familia que cambia de ley; guardar ese estado entre vidas; probar las reglas sencillas con todos los datos.
**No ayuda:** el núcleo no aprende leyes ni construye ideas. Elige umbrales sobre señales que ya le da el adaptador; en sensores hace las mismas preguntas que sin él (según el verificador). Tampoco vale su garantía si los casos cambian. No es un paso hacia una IAG por sí solo.

## Límites y qué falta
- Un error mío: los 28 primeros repartos del selector no estaban emparejados por el fallo 7. Corregí `mide11.py`, los repetí y guardo los primeros en `selector_rep_sin_emparejar.jsonl`. `nucleo11.py` no cambió desde que lo congelé.
- La configuración se eligió con pocas semillas de desarrollo; «mitad propuesta» sale algo mejor en selector y documentos, pero lo sé después de medir.
- Varias órdenes pasaron de los 40 segundos pedidos: `garantia11.py` tardó 67 y algunos repartos de votos y documentos, entre 40 y 60.
- `nucleo_comun/v2` ya está en marcha con ideas parecidas y árboles potenciados. No la he auditado; le afectan los puntos 3 y 4. La 1.1 es una comparación, no un sustituto.
- Falta medir documentos 20-39 y votos 12-39 con la 1.1, y todo con datos nuevos.
- Solo leído: informes de `revision/` y de cuatro trabajos `nucleo_*`, y parte de `energia/`, `union_riesgo`, `dudas_cifras` y `patrimonio/REVISION.md`. Sin mirar: casi todo `producto/`, `ventanas_*`, `compresion_*`, el código de las integraciones y los datos cerrados.

Repetir: `./py.sh pruebas11.py`, `mide11.py APP rep SEMILLA`, `resumen11.py`, `cambio11.py examen v1|corta|variable 0 10`.
