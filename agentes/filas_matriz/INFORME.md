# Filas de Cognition Zero para la matriz (23-12-2026)

> **Corregido y pegado en la matriz (23-12-2026).** Manda este recuadro si contradice al texto de abajo, que describe la primera versión.
> - Las 199 filas ya están en la matriz, al final del CSV y del JSON y en su propio apartado del texto.
> - 97 filas cambiaron. Reproducidas: de 15 a 81. Favorables: de 48 a 32. Neutrales: de 103 a 112. Desfavorables: de 48 a 55.
> - 16 filas dejaron de ser favorables: 9 son ahora neutrales y 7 desfavorables. Ninguna mejoró de signo.
> - Tres lectores contrastaron el sentido de cada cambio con los informes y hallaron fallos en 35 filas, 11 de ellos graves. Están corregidos. Nadie ha vuelto a leer las filas después de esa última corrección, salvo la comprobación automática.
> - Detalle: `CAMBIOS.csv`, `REGLA_CORRECCION.md` y `CONTRADICCIONES.csv` (ahora 14).
> - Para repetirlo, desde la carpeta raíz: `python -I agentes/filas_matriz/corregir.py agentes/filas_matriz --escribe`, después `pegar.py .` y `comprobar_matriz.py .`

**Resultado.** Hay 199 filas listas en `FILAS_COGNITION_ZERO.csv`, con las 13 columnas y el formato de la matriz. La matriz no se ha tocado: su huella sigue siendo be796cd5…

| | Filas |
|---|---:|
| Documentado (solo leído) | 184 |
| Reproducido, siempre por comprobaciones hechas fuera de este encargo | 15 |
| Simulación / demostración / datos reales | 131 / 54 / 14 |
| Favorable / neutral / desfavorable | 48 / 103 / 48 |

De los 140 números, 19 no tienen fila porque no traen cifra ni teorema propios, o porque repiten otro. Están en `HIPOTESIS_SIN_FILA.csv`.

## Lo que más importa
- **COGNITION-01 pierde contra un rival sencillo.** El híbrido con memoria acierta 519 de 1.440, frente a 435 de la búsqueda básica. Una búsqueda bidireccional sin memoria acierta 1.388. El rival lo añadió hoy la sesión coordinadora.
- **H118 V2 no gana siempre a la caché.** El chat anuncia ahorros de hasta el 67,99 %. Su informe tiene otra carga en la que pierde un 92,66 % (0 victorias de 9).
- **Casi todo es simulado y con rivales propios.** Muchas mejoras se invierten al poner una caché completa, una tabla ya hecha o un algoritmo especializado.
- **Las leyes de lecturas falsas (H110, H118, H120, H136) son lo más aprovechable.** Se parecen a las líneas 310 y 314 de la matriz: el término por repetir f+1 veces es el mismo y Cognition Zero suma f rondas para resolver discrepancias. No se ha buscado bibliografía en este encargo, así que no se afirma novedad.

## Cruce con las 338 filas
- Ningún resultado numerado repite exactamente una fila de la matriz.
- 55 filas tienen algún parentesco: 32 enlaces de «misma idea» y 32 de «concuerda» (`CRUCE_CON_MATRIZ.csv`). Son juicios míos.
- 9 resultados del Traspaso sí están ya en la matriz (series XXX, LII, LV, LXII y LXIII). No se les ha hecho fila (`REPETIDOS_DEL_TRASPASO.csv`).
- 12 choques en `CONTRADICCIONES.csv`: 2 contradicciones, 1 sin resolver, 6 omisiones, 2 desfases y 1 de numeración. Ninguno obliga a corregir la matriz.
- Sin resolver: en H37–H47 el chat da 12.530 tanto para los 11 últimos problemas como para los 50.
- Rival automático (parecido de palabras): solo coloca 13 de mis 64 enlaces entre sus diez primeros. Sus tres mejores candidatos por fila están en `PARECIDOS_AUTOMATICOS.csv`, también los que no marqué. El cruce por cifras compartidas solo dio coincidencias casuales en las filas, salvo los 1.797 dígitos, que son el mismo banco de datos (línea 124).

## Comprobación
- Un programa busca cada cifra de Comparador y Resultado en las líneas citadas: no falta ninguna. Admite números escritos con letra y no detecta una cifra correcta mal explicada.
- 133 cuentas rehechas con las cifras publicadas, sin discrepancias.
- Relectura de 30 filas sorteadas (semilla 20261223): 0 errores de cifra, comparador o signo y 3 defectos de redacción o de límites, corregidos (`RELECTURA_30.csv`). El criterio de fracaso era más de 3 errores.
- Los 3 defectos sobre 30 hacen esperar más de ese tipo en las filas no releídas.

## Límites y cambios sobre el plan
- Releí yo mismo las filas que escribí. No es una revisión independiente, aunque el criterio la llamaba así.
- El criterio reservaba «reproducido» a `teoremas.py`. Lo amplié a COGNITION-01 y H140 porque sus repeticiones aparecieron en la carpeta mientras trabajaba. No ejecuté ninguna.
- Los ZIP originales llegaron a mitad del trabajo. Usé los informes de H140 y H118 V2; las demás filas salen del Traspaso y los chats. No contrasté las filas de H65 a H130 con sus ZIP.
- Las filas nuevas de H131 a H140 y las reescritas de H118 V2 y COGNITION-01 son posteriores al sorteo. Se escribieron con la fuente delante, pero no entraron en él.
- De H1 a H64 solo existen los chats y el resumen: no hay código en los ZIP recibidos.
- El código de H74, H75–H82, H65/H66, H110/H120, H116 y H130/H140 lo revisan otros agentes. Si cambian algo, hay que actualizar Estado y Signo antes de pegar las filas.

## Archivos
`filas_a.py` a `filas_d.py` contienen las filas; `generar.py` las valida y cruza; `extras.py`, `cruce_cifras.py` y `sorteo.py` hacen el resto. `CITAS.csv` lleva la frase literal de cada fila y `comprobacion.json` los recuentos. `FILAS_antes_de_releer.csv` es la versión sorteada.

Para repetir: `python -I generar.py CARPETA`, luego `extras.py` y `cruce_cifras.py` con la misma carpeta.
