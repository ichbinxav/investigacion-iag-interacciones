# Lo que la auditoría no había mirado

23 de diciembre de 2026, a mediodía. De las 40 partes repartidas entregaron 39. **Falta la 07** (`phi/memoria_economia`). He tapado tres huecos y mirado otros dos por encima. Los programas nuevos están en `auditoria/07/`; no he tocado ningún archivo existente.

Se lanzan desde RAIZ con `python -W ignore -I -B auditoria/07/PROGRAMA.py`, salvo `fase_mitades.py`, que se lanza desde `dano_conjunto/`.

## 1. Tapado: el piloto de revisión humana (`agentes/piloto_revision`)

`OBJETIVOS.md` lo llama lo único que puede dar dinero a corto plazo, y ningún informe lo había auditado.

**La garantía aguanta.** Ejecutado con `piloto.py`:
- Rehíce la fórmula del certificado con otra biblioteca: 0 diferencias en 72 casos. Coinciden la tabla de muestras (filas 60, 57 y 35 de 60, al 2 %) y los umbrales de parada (6, 9, 11, 13 y 15).
- En 8.000 simulaciones por caso, la cota falló como mucho el 0,7 % de las veces, también con un revisor que tiene días buenos y malos. Con controles más fáciles que los errores reales (+15 puntos de detección) subió al 2,8 %. Lo prometido es un 5 %.

**Grave para venderlo: el certificado sale mucho menos de lo que dice el protocolo.** `PROTOCOLO_CLIENTE.md:27` promete «unas 9 de cada 10 veces» con una tasa real del 0,2 %. Eso exige un revisor casi perfecto:

| Detección real (revisor y árbitro) | Sale CUMPLE, tasa 0,2 % | Y además pasa el 48 de 60 | Sale CUMPLE, tasa 0,4 % |
|---|---:|---:|---:|
| 95 % | 87 % | 87 % | 66 % |
| 80 % | 62 % | 37 % | 38 % |
| 74 % | 55 % | 11 % | 37 % |
| 58 % (la medida en CIFAR-10H) | 4 % | 0 % | 3 % |

- «Se aprueba con hasta 1 grave en 300» vale con 60 o 57 controles detectados de 60. Con 54, 51 o 48 solo se admiten 0. Con 35 no se aprueba ni con 0.
- `INFORME.md` ya decía que en CIFAR-10H no se obtuvo nunca. El protocolo, que es lo que lee el cliente, no lo dice.

**Qué haría:** poner esta tabla en el protocolo y medir la detección del revisor antes de firmar el tamaño de muestra. Para admitir 1 grave con 48 de 60 hacen falta 73 casos al azar al día, no 60.

## 2. Tapado: el selector de contexto (`selector_contexto`)

Es posterior al reparto y solo lo cita la parte 23. `RESULTADO_ENMIENDA1.md` publicaba las cifras de su revisor diciendo que no se habían repetido.

**Repetidas con programa propio** (`repartos.py`, 600 repartos nuevos, garantía del 2 %, por documentos):

| | Publicado | Mío |
|---|---:|---:|
| Ahorro de parar por umbral, mediana | −15,5 % | −15,7 % |
| Intervalo | −27,5 a −0,5 % | −27,5 a +2,8 % |
| Repartos que llegan al 15 % | 55 % | 53 % |
| Ventaja del segundo salto (PUENTE frente a FUERTE) | 12 a 39 % | 12,5 a 40,1 % |

La conclusión se confirma, un poco peor: **mi intervalo del ahorro incluye el cero**. El segundo salto sí aporta. El reparto original sale igual (−19,6 %).

**Mejora medida: calibrar cada banco por separado.** El propio informe la pedía sin medirla. Media de 200 repartos:

| Garantía | Calibración | Fallos en HotpotQA | Fallos en 2Wiki | Contexto enviado |
|---|---|---:|---:|---:|
| 2 % | común | 3,5 % | 0,7 % | 63,9 % |
| 2 % | por banco | 1,7 % | 1,8 % | 64,7 % |
| 5 % | común | 10,2 % | 1,8 % | 42,2 % |
| 5 % | por banco | 4,6 % | 4,8 % | 45,4 % |

Cuesta entre 1 y 3 puntos más de contexto y la garantía pasa a cumplirse, de media, en los dos bancos. La técnica es conocida. Son las mismas preguntas ya vistas: falta probarla con otras.

**Leve:** `HUELLAS_ENMIENDA1.sha256` ya no cuadra en 4 archivos (`medir.py` y tres resultados). El informe avisa del cambio en `medir.py`, y las huellas posteriores cuadran.

No he repetido las respuestas generadas, la medida por frases ni MuSiQue.

## 3. Tapado: la parte 07 (`phi/memoria_economia`)

Repetidos: 01, 10 y 13, idénticos; 03, idéntico salvo los tiempos. 02, 07 y 09 llegaron al tope de tiempo. En 09, los recuentos que dio tiempo a sacar coinciden; en 07, las líneas que salieron también. No he repetido 04, 05, 06, 08, 11, 12 ni 14 tal cual.

**Media. «Preguntar primero donde más discrepan» depende de una pista que los datos regalan.** El informe lo pone como primera pieza aprovechable (línea 154). En sus datos, la cota de cada pregunta ya dice cuánto importa. Pérdida con 100 preguntas, 100 repeticiones con semillas nuevas (`m7.py cert`):

| Cota | Orden adaptativo | Al azar | Al azar y un plano ajustado |
|---|---:|---:|---:|
| Informativa (la suya) | **7,9 %** | 15,7 % | 12,5 % |
| Igual para todas | 15,2 % | 12,1 % | **8,0 %** |

Sin esa pista, el orden adaptativo pierde contra el azar por 3,2 ± 2,9 puntos. El plano juega con ventaja, porque el beneficio simulado es casi un plano.

**Media. Falta en la tabla el rival que gana.** «Guardar a la 2.ª vez» usa 40 resultados más 400 claves. Una LRU corriente de 440 entradas está en `salida_11.txt` y no en el informe. Hace menos cálculos en los tres casos: 8.002, 10.026 y 8.282 frente a 8.042, 12.286 y 8.602. En 4 trazas nuevas gana 4 de 4 en cada caso. Guardar a la segunda solo compensa si el resultado ocupa mucho más que la clave.

**Leve. El recuento de componentes solo se probó con dos.** Con tres componentes y un 1 % de ruido, el criterio publicado acierta el 13 % con 16 datos y el 58 % con 64.

**Mejora pequeña:** subir de componentes solo si una prueba F lo justifica (`m7.py bic`). Con 16 datos y dos componentes, el acierto pasa del 50 al 88 %. Con tres no mejora, y el error al predecir apenas cambia.

**Aguantan:** el mapa compensa desde 57 problemas (son tres módulos; por módulo, entre 17 y 23), y GreedyDual pierde en estable (−25 frente a −29 %) y gana con deriva (−14 frente a −11 %), en 2 semillas nuevas.

## 4. Mirado por encima

**`dano_conjunto`.** `fase_a.py` da una salida idéntica. Probé si la fiabilidad +0,54 venía de repartir ventanas vecinas entre las dos mitades: con mitades seguidas sale +0,46 [+0,22 a +0,77] y con bloques de 8, +0,62. Aguanta. No he auditado el resto.

**`phi_core/nucleo.py`** (huella `8fdc3e1c…`, aún en obras).
- **Media, pendiente antes de congelar:** un lenguaje cuyas probabilidades no suman 1 gana siempre y la máquina se declara fiable: 20 de 20, con acierto 0,20. Lo avisaba `REVISION_NUCLEO.md` (punto 2) y sigue igual. Con los lenguajes de verdad solo pude mirar 3 mundos y las sumas eran correctas.
- **Media, también conocido (punto 1):** con leyes de juguete se fía de una falsa en 15 de 15 mundos con 60 observaciones, 3 de 15 con 120 y 0 de 15 con 300. Con los lenguajes de verdad, en 2 mundos de ese tipo acertó el 96 %. No está demostrado que les afecte.

## 5. Corrección a la auditoría

`comprobacion_1.md` dice que hay que relanzar la Memoria de la vida 5 de v4. **Ya está en marcha:** llevaba 94 mundos de 100 en mi última mirada. Las comparaciones de v4 con 5 vidas hay que rehacerlas con 6 cuando acabe.

## 6. Huecos que siguen abiertos, por importancia

1. **`phi_core`:** `planifica.py` (solo leído), los lenguajes, los candidatos y las 80 notas de `teoria/`. Ningún informe cita `teoria/`. Es trabajo vivo: conviene auditarlo al congelar y antes del examen.
2. **`selector_contexto`:** respuestas generadas, medida por frases y MuSiQue.
3. **`agentes/mercado_revision`, `refutar_inter` y `refutar_wl`:** ningún informe los nombra. `coste_total` y `velocidad_salida` aparecen citados, pero no he comprobado si alguien repitió sus cuentas.
4. **`CODEX/work/local_pilot`** (ensayos en la GPU del Mac, varios con error) y `history_sources` (32 carpetas de versiones antiguas de WeightLab): sin informe propio.
5. **`CODEX/outputs/Entrega_Claude`:** 2.612 archivos; la parte 38 la cita, sin auditoría propia.
6. **`version_anterior`:** copias antiguas; poco valor.

`Commercial_Evaluation`, `Intellectual_Property`, `Mathematical_Research` y `Unified_AI_Optimization` de CODEX solo tienen un README que dice «pendiente». No hay nada que auditar, y tampoco nada que citar como hecho.

**Afirmaciones importantes sin comprobar:** ninguna mejora del códec está medida en perplejidad o KL; WeightLab no se ha comparado con EXL3 en el 7B; y nada lo ha repetido alguien de fuera.

## Límites

- Las simulaciones del piloto usan un revisor que acierta o falla cada caso por separado, o por días. No sustituyen a un cliente.
- Envié varias órdenes juntas y no puedo asegurar que ninguna coincidiera con otra mía. Cada programa tenía un tope de 38 s o menos.
- La búsqueda de carpetas sin informe es por nombre en los `.md` de `auditoria/`: que una carpeta aparezca citada no prueba que se auditara.
- No he abierto `phi_core/universos`, OneDrive ni credenciales. OLFUCKTORY, CAMBRA, GENESIS y RESONA quedan fuera.
- Temporales, que se pueden borrar: `/private/tmp/claude-501/s/366774785156/scratchpad/huecos`.
