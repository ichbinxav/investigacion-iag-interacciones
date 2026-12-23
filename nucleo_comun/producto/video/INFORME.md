# Cámaras y vídeo: cuánta información hace falta para decidir

## Respuesta
**Hay certificado, pero no ahorro demostrado frente a un rival bien ajustado.** Para «¿ha aparecido algo?» se puede calcular el mínimo exacto de píxeles si el cliente firma tres cosas: el tamaño mínimo del objeto (s píxeles de lado), su contraste mínimo y el retraso admitido (D fotogramas). Ese mínimo es **⌊alto/s⌋·⌊ancho/s⌋ lecturas cada D fotogramas**. Con eso basta y, leyendo píxeles sueltos, con menos no se puede.

En la prueba:
- El certificado leyó **16 veces más** que el mejor rival ajustado con datos (12,8 frente a 0,8 conversiones por fotograma). En ahorro, **perdió**.
- Con objetos pequeños pero permitidos por el contrato, el certificado falló 0 de 3.000 y ese rival, 3.000 de 3.000. En garantía, **ganó**.
- Un ingeniero que ya use el tamaño mínimo para elegir la rejilla obtiene lo mismo: ahorro cero frente a él.

Lo vendible es **saber hasta dónde se puede recortar y poder probarlo**, no «ahorramos un X %». Para preguntas abiertas («¿quién es?», «¿es peligroso?») no hay hoy un mínimo demostrable: solo garantía estadística.

## 1. Qué se decide y qué información basta
| Pregunta | Se usa hoy | Basta con | Certificado posible |
|---|---|---|---|
| ¿Ha aparecido algo de tamaño >= s? | Imagen entera, muchas veces por segundo | Rejilla de paso s cada D fotogramas | Suficiencia y minimalidad (sección 2) |
| ¿Hay al menos K píxeles cambiados? (exacto) | Todos, N | «Sí»: K. «No»: N−K+1 | Exactos, pero **el «no» obliga a leer casi todo** |
| ¿Responde la red lo mismo que con todo? | Red en cada fotograma | Depende de la red y la escena | Suficiencia estadística; minimalidad no |
| Prueba grabada o visionado humano | Vídeo comprimido | No se sabe de antemano qué se preguntará | Ninguno para preguntas futuras |

## 2. Matemáticas
**Hipótesis H.** Escena de A×B píxeles. En cada instante de su presencia, el objeto contiene un cuadrado s×s donde todos los píxeles se apartan del fondo al menos c. Permanece al menos D fotogramas. Puede moverse. El fondo se conoce. Cada lectura mira un píxel en un instante. Hay que avisar dentro de los D primeros fotogramas.

**Teorema 1 (sin ruido). DEMOSTRADO.** Sea M=⌊A/s⌋·⌊B/s⌋. En cada ventana de D fotogramas bastan M lecturas y no bastan M−1, aunque se elijan sobre la marcha.
1. *Basta.* Se leen las filas y columnas s, 2s, 3s… en un solo fotograma, y se repite cada D. Todo intervalo de s posiciones contiene un múltiplo de s, así que todo cuadrado s×s contiene un punto leído. Todo objeto que dure D fotogramas coincide con un barrido. Como el barrido es instantáneo, el movimiento no importa.
2. *No basta menos.* En la ventana caben M cajas s×s×D sin solaparse. Con la escena vacía, M−1 lecturas dejan intacta alguna caja. Un objeto quieto solo en esa caja daría las mismas lecturas y, por tanto, las mismas elecciones y la misma respuesta. Una de las dos sería errónea.

Comprobado por fuerza bruta en 9 casos pequeños: coincide en los 9 (MEDIDO).

**Teorema 2 (con riesgo y con ruido). DEMOSTRADO.** Si se admite no ver un objeto con probabilidad ε y una falsa alarma por ventana con probabilidad α, la media de lecturas en escena vacía es >= (1−ε−α)·M.
Prueba: se coloca el objeto al azar en una de las M cajas y se usa el mismo azar y el mismo ruido en ambas escenas. Son idénticas hasta tocar la caja, lo que ocurre con probabilidad <= E[lecturas]/M. Luego 1−ε <= α + E[lecturas]/M. Aceptar un 1 % de riesgo **solo rebaja el mínimo cerca de un 1 %** si los objetos pueden ser los peores de H.

**Teorema 3 (recuento exacto). DEMOSTRADO.** Para saber si al menos K de N píxeles binarios han cambiado, sin más hipótesis, un «no» exige N−K+1 píxeles vistos sin cambio: con uno menos, los no leídos podrían completar K. Como lo normal es que no pase nada, ser exacto sin hipótesis casi no ahorra.

La técnica (cajas disjuntas, argumento del adversario) es CONOCIDA. No afirmo novedad.

**Límites del mínimo:**
- Vale para lecturas de píxeles sueltos. Si el sensor suma cargas de un bloque antes de convertir, puede bastar menos: sin ruido ni deriva de luz, y con un objeto de un solo signo, **una suma de toda la imagen** ya lo delata. El mínimo con sumas, ruido y deriva queda abierto.
- El objeto que incumple H se escapa. La hipótesis la firma el cliente; no la demuestra el producto.
- **Bits (DEDUCIDO):** cada punto solo necesita «dentro o fuera del margen»: 1 bit de salida y dos comparaciones, no un valor de 8-10 bits. Eso son bits de salida, no energía.

## 3. Prueba
Criterio previo: `CRITERIO_PREVIO.md`. Guion: `prueba.py`. Resultado: `resultado.json`. Escenas **sintéticas** de 128×128 sobre fotos de scikit-learn; s=8, c=0,2, D=20, ruido 0,02, luz ±4 %. El rival es la configuración más barata de 2.880 que supera la prueba de <=1 % de fallos con 3.000 casos de ajuste. Examen con otros dígitos y otras semillas; las dos fotos de fondo son las mismas.

Fallos en el examen (3.000 casos por fila), MEDIDO:

| Caso | Certificado | Rival ajustado | Rival, solo puntos | Sumas de 8×8, igual coste |
|---|---:|---:|---:|---:|
| **Conversiones por fotograma en reposo** | **12,8** | **0,8** | **3,2** | **12,8** |
| Dígitos grandes, como en el ajuste | 0 % | 0,30 % | 0 % | 0 % |
| Objeto mínimo de H (8×8) | 0 % | 100 % | 91,4 % | 39,4 % |
| Mínimo claro junto a otro oscuro | 0 % | 100 % | 82,7 % | 37,1 % |
| **Fuera de H (5×5)** | **63,3 %** | 100 % | 97,3 % | 99,2 % |
| Falsas alarmas en escena vacía | 0 de 3.000 | 0 | 0 | 0 |

- **Éxito A (ahorro): NO.** El rival gasta 16 veces menos porque aprovecha que los objetos vistos son grandes.
- **Éxito B (garantía): SÍ.** Con 0 de 3.000, el fallo real es <=0,10 % con 95 % de confianza. Aparte, la cuenta con ruido gaussiano independiente da <=0,097 % por objeto (DEDUCIDO).
- El rival no está mal hecho: se ajustó con objetos grandes y se examina con otros. Su garantía estadística no cubre ese cambio. Si se le dieran objetos mínimos en el ajuste, dejaría de ser tan barato.
- Leer todo cuesta 16.384 por fotograma; leer todo cada 20, 819,2. Son rivales flojos: no uso esas diferencias como ahorro.
- No se cuentan las relecturas de positivos (unas 0,06 por barrido vacío, DEDUCIDO), ni la lectura completa tras cada aviso, ni aprender y actualizar el fondo.
- A las sumas se les cobró una conversión por bloque, lo más favorable para ellas.
- Se simuló un barrido por objeto, no vídeos completos. No se midieron tiempo ni vatios.
- **Incumplimiento:** el cálculo tardó 98,9 s, por encima del límite de 30 s. No lo repetí.

Otra prueba de la carpeta (`energia/video`, incompleta y ajena) apunta a lo mismo. Al decidir cuándo repetir la red, leer todos los píxeles dejó un 34,9 % de análisis con actividad baja, y leer 1 de cada 4, un 93,2 %. Con actividad media el orden se invirtió (72,3 % y 64,5 %). Al cambiar ruido y contraste, el ahorro fue cero. **Leer menos para decidir puede obligar a calcular más después.**

## 4. Qué se hace ya y cuánto queda
| Ya existe | Dato publicado (CONOCIDO) | Hueco |
|---|---|---|
| Filtrar en la cámara: [Reducto](https://www.cs.princeton.edu/~ravian/publications/reducto_sigcomm20.pdf) (leído en parte) | Quita el 51-97 % de los fotogramas, pero **ahorra de media un 22 % de ancho de banda**; 47,8 fotogramas/s en una Raspberry Pi | Cumple la precisión en sus pruebas; no vi mínimo demostrado |
| Compresión que se adapta: [Axis Zipstream](https://whitepapers.axis.com/en-us/axis-zipstream-technology) (leído con resumen automático) | 25-99,7 % menos bits según escena y ajuste, medido por el fabricante | No certifica que se conserve una decisión |
| Codificar para máquinas: [comparación de 2025](https://arxiv.org/html/2512.10230v1) (leído con resumen automático) | Enviar rasgos en vez de vídeo: 90-97 % menos bits en sus pruebas; describe las normas como en desarrollo | Traslada cálculo a la cámara |
| Recalcular solo lo que cambia: [Event Neural Networks](https://arxiv.org/abs/2112.00891) (solo visto en el buscador) | Unas 10 veces menos cálculo; empeora con cámara en movimiento | Sin garantía de respuesta idéntica, según lo visto |
| Consultas con garantía: [SUPG](https://arxiv.org/abs/2004.00827) (solo visto en el buscador) | Garantía estadística de precisión o cobertura | La parte estadística **ya está inventada** |
| Sensor con aviso de movimiento: [HM01B0](https://www.sparkfun.com/himax-cmos-imaging-camera-hm01b0-monochrome.html) (leído con resumen automático) | Zona y umbral programables; <4 mW a 60 fotogramas/s y <2 mW a 30 | El umbral se elige a mano |

**Cuánto queda (CONJETURA):** poco en una cámara fija moderna y bien configurada. Más en instalaciones que analizan todo con una red en un servidor. No doy un porcentaje porque no lo he medido.

**Lecturas no son energía.** El buscador atribuye al HM01B0 <1,1 mW con un cuarto de los píxeles, frente a <2 mW a la misma cadencia. Son cotas, no medidas, pero no sugieren una reducción a la cuarta parte.

## 5. Adaptador y aparato
Entradas: tamaño, contraste y retraso firmados; fondo, ruido y deriva medidos. Con el núcleo actual:
- `inicio`: nada leído. `acciones`: puntos pendientes de la rejilla. `aplica`: lee un punto.
- `puede_parar`: hay un positivo confirmado o la rejilla está completa.
- `fallo`: respuesta distinta de la de referencia.

Bloqueo conocido: según `CORRECCIONES.md`, con `exacto=True` el núcleo ignora `puede_parar`. **Hoy no serviría para este modo.** Además, aquí no hace falta aprender: la rejilla se calcula con una fórmula y puede ir como tabla fija.

**¿Cabe?** El cálculo sí (DEDUCIDO): en el ejemplo, 256 valores de fondo y unas 512 comparaciones por barrido. El obstáculo es el sensor. Si convierte filas enteras, 16 filas de 128 son 2.048 conversiones, no 256: se pierde un factor 8. Si solo entrega la imagen completa, no se ahorra ninguna conversión; solo transmisión y cálculo posterior.

## 6. Qué compraría el cliente
1. **Fabricante de sensores o cámaras:** una herramienta que convierte «objeto de X cm a Y metros, aviso en Z segundos» en la configuración mínima y un informe comprobable. Es la mejor entrada.
2. **Integrador de seguridad o industria:** una auditoría que enseña qué objetos permitidos se escapan con los ajustes actuales. La prueba muestra justo ese fallo.
3. **Empresa de IA o nube:** un filtro previo a la red con riesgo auditado. Hay mucha competencia y solo cabe garantía estadística.

No debe venderse como ahorro del 50 % ni como garantía de seguridad para personas.

## 7. Abierto
- Mínimo exacto cuando se permiten sumas, con ruido y deriva.
- Fondo que cambia (hojas, sombras, lluvia) y cámara móvil: H deja de bastar.
- Vídeo real y sensor real con lectura dispersa, midiendo energía total.
- Combinar ambos: el ajuste barato a diario y la rejilla certificada como vigilancia, con menor frecuencia si se admite más retraso. Sin probar.
