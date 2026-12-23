# Revisión: sensores, climatización, telemetría e iluminación (23-12-2026)

## Resultado
**Casi todas las demostraciones aguantan bajo sus hipótesis. Ninguno de los cuatro trabajos demuestra un ahorro de energía apreciable, y ellos mismos lo dicen.** Hay que corregir cinco cosas:

1. **Telemetría, percentil: falso.** El informe dice que decidir «¿el 99 % baja de L?» para cualquier L futuro exige todas las frecuencias. En un servidor basta un número: el propio percentil.
2. **Sensores, mensajes: hueco.** «Un mensaje por cambio de estado» solo es mínimo si se avisa al instante. Si se admite el retraso D, a veces sobra uno.
3. **Sensores, adaptador: no es lo que se midió.** El 25,3 % es de la fórmula exacta. La tabla en C ahorra un 20,4 %.
4. **Climatización, batería: el 67 % y el 37 % con radio SF12 no incluyen la señal de «sigo vivo».** Con una por hora quedan en torno al 49 % y al 19 %.
5. **Telemetría, mensajes: el contraejemplo depende del precio de consultar.** Con consulta a 2 gana la regla sencilla; a 1, ganan los márgenes.

**Entregas.** Mis cuatro trabajos traen resultado; no recibí ningún null. Pero «motores» contiene iluminación y «refrigeracion_cpd», telemetría. En esta tanda **no hay ningún análisis de motores ni de refrigeración de centros de datos**.

## Qué hice
Leí enteros los cuatro informes y sus programas, repasé las demostraciones y lancé una prueba propia de 8,9 s: [criterio previo](CRITERIO_PREVIO.md), [programa](comprueba.py), [resultados](resultados.jsonl). No repetí las simulaciones originales; comparé sus cifras con los archivos guardados. No ejecuté el guion de telemetría.

## 1. Sensores con batería

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Regla de lectura: basta y es mínima | Se sostiene | La inducción es correcta. Exige que la señal pueda bajar tan deprisa como quiera y subir al máximo previsto. El «60 de 60» no prueba el mínimo por separado: el cálculo usa la misma función de salto. |
| Mínimo de mensajes | Hueco | La afirmación entregada omite «al instante». Contraejemplo abajo. |
| 25,3 / 11,6 / 2,2 % menos lecturas | Se sostiene, en sintético | El rival tenía pocos escalones y el adaptador real gasta más. Con D = 300 s, «sin tardías» se apoya en solo 6 superaciones. |
| Con física falsa falla mucho | Se sostiene | Coincide con los datos: 425/570 y 290/541. Que el periodo fijo no falle es obligado por construcción. |
| Carga: 1,9 % como mucho | Se sostiene como deducción | Las cuentas salen. «Como mucho» vale solo para 100 µC por lectura o menos, que es un supuesto. |
| Patente de Omron | Se sostiene y es más seria | Leí, mediante extractor, las reivindicaciones 1 y 13: diferencia al umbral, cambio máximo del historial, tiempo mínimo y siguiente medida. Usar una física conocida en vez del historial podría importar. Lo decide un especialista. |

**Contraejemplo de mensajes (DEMOSTRADO, a mano y por fuerza bruta).** H = 3, D = 1, cambio en el instante 1, final en el 5. Avisando al instante: mensajes en 0, 1 y 4, tres. Esperando un instante: en 0 y 2, dos, y ningún silencio pasa de 3. En la búsqueda pequeña mejora en 11 de 84 casos con D = 1. Con D = 0 no hay desacuerdos.

**Escalones (MEDIDO, mismo examen sintético).** Ninguna variante detectó tarde.

| Lecturas | D = 10 s | D = 60 s | D = 300 s |
|---|---:|---:|---:|
| Fórmula exacta | 165.632 | 90.464 | 32.632 |
| Adaptador en C | 176.386 | 92.786 | 32.707 |
| Escalones de 0,5 °C, sin ajustar | 189.457 | 94.782 | 32.963 |
| Mejor rival del informe (2-3 ritmos) | 221.697 | 102.337 | 33.351 |

- El adaptador gasta un 6,5 % más que la fórmula con D = 10 s. Frente al rival del informe ahorra 20,4, 9,3 y 1,9 %.
- Frente a escalones de 0,5 °C, la fórmula ahorra 12,6, 4,6 y 1,0 %. Mi criterio para llamar flojo al rival era bajar del 10 % con D = 10 s: **no se cumplió**. Aun así, la ventaja se reduce a la mitad.

## 2. Climatización

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Lector a la fecha límite: basta y es mínimo | Se sostiene | La demostración es correcta para ese modelo, órdenes exactas y perturbación sin memoria. No cubre la tolerancia de 0,5 °C, justo donde se da el ahorro principal. |
| Con ruido deja de ser mínimo | Se sostiene | Rehice el caso a mano: 11 lecturas frente a 2. |
| A igual temperatura, igual calor | Se sostiene | Es un balance, casi una identidad. Con tolerancia, leer menos sí cambia la temperatura: el −1,7 % medido viene de ahí. |
| Lecturas del examen | Se sostiene, en sintético | Coinciden con el archivo. El certificado conoce exactamente la física del simulador. La «velocidad aprendida» es la cota física por un factor (1,0 y 0,9), en rejilla de 0,1. Falta un rival ajustado con más finura. |
| Ventana abierta | Se sostiene | 41 y 48 episodios. La mediana solo cuenta episodios que acabaron en aviso; los abiertos al final no aparecen. |
| Guía 36 de ASHRAE: 19 % | Se sostiene | Comprobado en el texto del estudio: mediana del 19 % en 32 proyectos solo reprogramados. Es energía de climatización, no de todo el edificio. |
| Batería con SF12: 67 % y 37 % | Hueco | Se compara con un envío periódico que ya demuestra que el sensor vive. |

**Cuenta de la batería (DEDUCIDO con su propia tabla).** Un envío SF12 cuesta 392,98 mJ; 24 al día, unos 9.432. El método pasa de 17.600 a 27.032 y de 33.337 a 42.769 mJ, frente a 53.107: −49 % y −19 %. Es prudente, porque algunos cambios harían también de latido.

## 3. Telemetría

| Afirmación | Veredicto | Motivo |
|---|---|---|
| T+2 mensajes por servidor | Se sostiene | Correcto con un solo envío, sin diálogo y sin error. Es el mínimo de mensajes distintos, no de bits medios. Argumento estándar. |
| Cota de silencio | Se sostiene | El conjunto en que todos callan es un producto. Vale para la distribución condicionada al pasado completo. |
| Menos minutos no es menos mensajes | Se sostiene con su coste | 0,56 frente a 0,40 si consultar cuesta 2. Si cuesta 1, son 0,38 frente a 0,40 y gana el otro. Falta decirlo. |
| Responder a todo exige guardarlo todo | Se sostiene | Es casi la definición. Solo vale para respuestas exactas. |
| 603 bytes para cualquier umbral futuro | Hueco | La cuenta es correcta (4.824,8 bits), pero solo si se pide **cuántos** valores pasan de cada umbral. |
| Percentil con L posterior exige todas las frecuencias | **Falso** | Ver abajo. |
| Antecedentes | Sin comprobar | No los abrí. El informe reconoce que varios se vieron solo en el buscador. |
| Ahorro y adaptador | Sin comprobar | No hay ninguna medida ni archivo de resultados. Falta el rival de sumar por el camino. |

**Refutación del percentil (DEMOSTRADO).** Sea q el valor tal que como mucho k datos lo superan y es el menor con esa propiedad. Entonces «como mucho k datos pasan de L» equivale a q ≤ L, para todo L. Basta guardar q: 10 bits con 1.000 valores posibles, no 603 bytes. Lo comprobé en 7.350 casos pequeños sin errores. Con varios servidores no basta el percentil de cada uno, pero tampoco hacen falta todas las frecuencias: los recuentos se pueden recortar en k+1.

**Es también una buena noticia para el proyecto:** declarar la forma de la pregunta, aunque no el umbral, ya reduce mucho lo necesario.

## 4. Iluminación

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Leer cada τ basta y es el mayor hueco posible | Se sostiene | Correcto si la luz puede saltar por un rango mayor que la franja. Es de peor caso: dice que ahí no hay ahorro. |
| Mínimo de órdenes y factor ⌊log₂(W+1)⌋+1 | Se sostiene | Rehice las dos cotas y el rango 4W+4. El orden logarítmico y la regla de la mediana ya están en Yi y Zhang, comprobado en su texto. |
| La regla con memoria envía más | Se sostiene, en sintético | 1,220, 1,345 y 1,431; peor en los 30 días. Resultado negativo bien conservado. |
| 26-31 % menos lecturas | Hueco | Las cifras coinciden, pero no hay garantía. Con W = 5 el intervalo llega a 0,832, o sea, un 17 % de ahorro. Con W = 5 y 20 también pasa algo más de tiempo fuera que el rival. Falta el chip que vigila solo. |
| Franja más ancha: 65 % menos mensajes, 20 % más luz | Se sostiene, en sintético | Coincide con los datos. |
| Berkeley Lab: 24, 28 y 38 % | Se sostiene | Comprobado en el resumen: 240 estimaciones de 88 trabajos. Es frente a no tener esos controles. |

El modelo admite órdenes por encima de 100 puntos cuando r es casi 100. Afecta a los dos métodos y debe corregirse antes de usar datos reales.

## Qué se puede vender hoy
- **Sí se puede ofrecer como piloto:** una auditoría que diga «esto basta para esta pregunta» y, en modelos sencillos, «con menos no». El segundo certificado vale solo para el modelo declarado.
- **No se puede prometer:** el 50 % de energía, un mínimo universal, ni que leer menos ahorre batería apreciable.
- **Demanda:** sin comprobar en los cuatro.

## Orden de arreglos
1. Corregir la fila del percentil y precisar los 603 bytes.
2. Añadir «al instante» al teorema de mensajes, o resolver el mínimo con retraso D.
3. Publicar las cifras del adaptador real, no solo las de la fórmula.
4. Rehacer la batería de climatización con el mismo latido para todos.
5. Ejecutar telemetría con el rival que suma en nodos intermedios.
6. Encargar motores y refrigeración de centros de datos: faltan en esta tanda.

## Fuentes consultadas
- [Patente US9792253B2](https://patents.google.com/patent/US9792253B2/en), mediante extractor. No es una opinión legal.
- [LBNL, guía 36](https://eta-publications.lbl.gov/sites/default/files/2026-11/field-measured_energy_savings_0.pdf), pasajes con las cifras.
- [Berkeley Lab, iluminación](https://eta-publications.lbl.gov/publications/meta-analysis-energy-savings-lighting-controls-commercial-buildings), resumen mediante extractor.
- [Yi y Zhang](https://home.cse.ust.hk/~yike/soda09.pdf), pasajes sobre una dimensión.
