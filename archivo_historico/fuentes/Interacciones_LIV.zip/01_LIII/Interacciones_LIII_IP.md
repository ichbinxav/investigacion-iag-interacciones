# Interacciones LIII · Antecedentes conservados de LII · Antecedentes y posible protección

**Conclusión a 21 de diciembre de 2026.** La idea amplia de comprobar el error mientras se mide y detener un instrumento al llegar a un umbral ya aparece en trabajos publicados y documentos de patente. La evidencia examinada no permite afirmar que LII sea una invención patentable. Recomiendo preservar en privado los detalles inéditos que puedan quedar y delimitar un mecanismo físico específico antes de decidir un depósito.

Es una búsqueda de alcance inicial realizada con asistencia de IA. No constituye un dictamen jurídico, un examen oficial de novedad ni un análisis de libertad de operación. No se presentó solicitud ni se divulgó el proyecto a terceros durante esta revisión.

## 1. Qué se conocía

| Antecedente y enlace | Consecuencia para LII |
|---|---|
| Ji y Carin, [Cost-sensitive feature acquisition and classification](https://doi.org/10.1016/j.patcog.2006.11.008), 2007 | Decidir la siguiente adquisición y cuándo dejar de medir considerando el coste de las pruebas y los errores ya se formuló en clasificación. La tarea específica de certificar una reconstrucción óptica exige otro análisis. |
| Ward, [Compressed Sensing with Cross Validation](https://arxiv.org/abs/0803.1845), prepublicación de 2008 | Reservar proyecciones independientes para estimar la distancia entre una señal y sus posibles reconstrucciones tiene antecedente directo. |
| Malioutov, Sanghavi y Willsky, [Sequential Compressed Sensing](https://users.ece.utexas.edu/~sanghavi/cs_journal_final.pdf) | Estimación secuencial del error y parada al lograr precisión suficiente. El trabajo contempla diferentes tipos de medidas, entre ellas Fourier y Bernoulli, y escenarios con ruido. Es una referencia esencial para cualquier reivindicación matemática amplia. |
| Waudby-Smith y Ramdas, [Confidence sequences for sampling without replacement](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html), NeurIPS 2020 | La validez simultánea en sucesivos tiempos de muestreo sin reemplazo está estudiada. Resulta relevante al auditar un subconjunto de patrones de una población finita. Hay que respetar el mecanismo aleatorio y el parámetro cubierto por la demostración. |
| [Orthogonal single-pixel imaging using an adaptive under-Nyquist sampling method](https://doi.org/10.1016/j.optcom.2021.127326), Optics Communications, 2021 | Parada adaptativa basada en la estabilización de una curva de varianza por segmentos en una cámara de píxel único, con ensayos de Hadamard y otras transformadas. La estabilización por sí sola no certifica el error máximo de una escena desconocida. |
| Bates y colaboradores, [Distribution-Free, Risk-Controlling Prediction Sets](https://arxiv.org/abs/2101.02703), 2021 | El control de pérdida esperada mediante calibración ya existe. Para LII interesa distinguir el riesgo conjunto de parar y fallar, el riesgo entre las paradas y la calidad por objeto. |
| Martinini y colaboradores, [Incremental Undersampling MRI Acquisition With Neural Self Assessment](https://doi.org/10.1016/j.sigpro.2024.109746), Signal Processing, 2025 | Ya se utiliza autoevaluación neuronal para controlar una adquisición física incremental en otro dominio. |
| Yang y Zhang, [Conformalized Rate-Adaptive Sensing](https://arxiv.org/abs/2607.26887), prepublicación de julio de 2026, [resumen JSM](https://ww2.amstat.org/meetings/jsm/2026/onlineprogram/abstract.cfm?sid=6003&tid=6005) | Según el resumen disponible, CoRAS estima el primer tiempo de cruce de un umbral de error y calibra una cota superior con imágenes de comportamiento parecido. Es un competidor conceptual directo. Conviene verificar específicamente la calidad en el instante de salida cuando el error puede volver a subir después del primer cruce. |

Estos textos identifican comparadores. Su inclusión en la tabla no implica que se hayan ejecutado sus implementaciones en LII. Antes de publicar, contrastar las hipótesis y constantes de cada teorema con los textos completos. Una coincidencia de propósito no prueba por sí sola la identidad de dos métodos.

## 2. Documentos de patente y rasgos que hay que comparar

La columna central resume elementos de las reivindicaciones indicadas. El alcance completo requiere leer cada reivindicación, su expediente, sus traducciones oficiales y el estado de cada miembro de la familia. En los documentos chinos se consultó la traducción disponible en Google Patents.

| Documento | Elementos observados | Pregunta relevante para una implementación industrial |
|---|---|---|
| [CN111968032B](https://patents.google.com/patent/CN111968032B/en), reivindicaciones 1, 3 y 4. [Publicación inicial en 2020](https://patents.google.com/patent/CN111968032A/en) | Iluminación estructurada de píxel único, agrupación por bandas, dispersión, ajuste polinómico y parada según la pendiente o su variación. Incluye Hadamard como opción. | ¿Qué aporta el dispositivo sobre este método en las mismas escenas y a la misma exposición? Distinguir estadística de bandas de una comprobación independiente con cobertura cuantificada. |
| [CN114820283B](https://patents.google.com/patent/CN114820283B/en), reivindicación 1 | Cálculo de índices con un conjunto de imágenes y una matriz Hadamard, recuento y ordenación para extraer filas o columnas de codificación en imagen espectral. | Comparar el mecanismo de selección de patrones y qué datos necesita para ordenar. La ordenación informada por imágenes ya tiene antecedentes. |
| [EP1940290B1](https://patents.google.com/patent/EP1940290B1/en), reivindicación 1 | En PET/SPECT, agrupación periódica en histograma, transformación en componentes independientes o no correlacionadas y parada al comparar una varianza con un umbral. | Diferenciar el sensor, el tratamiento de los datos y la señal física que suspende la captura. El concepto general de terminar por ruido medido es anterior. |
| [US20110109773A1](https://patents.google.com/patent/US20110109773A1/en), reivindicación 1 publicada | Aproximación de una región de imagen, lectura no lineal para calcular el error y subdivisión recursiva si se excede el umbral. | Precisar linealidad de cada lectura y si se divide la escena o se controla otro parámetro de adquisición. |
| [WO2022096335A1](https://patents.google.com/patent/WO2022096335A1/en), reivindicaciones 1 y 2 publicadas | En medicina nuclear, una red segmenta órgano y fondo. Sus estadísticas determinan parámetros de parada, con objetivos de señal/ruido o contraste. | Comparar la necesidad de una red entrenada y de segmentación, así como la forma de seleccionar el parámetro de parada. |

Un documento chino o estadounidense publicado puede ser relevante para la novedad en Europa. Su mera existencia no acredita que un tercero pueda impedir una venta en Francia. Una publicación A1 puede reflejar una solicitud distinta de las reivindicaciones finalmente concedidas. La mención de una concesión histórica tampoco demuestra su vigencia actual.

## 3. Qué investigaría antes de gastar en una patente

El único candidato que priorizaría para evaluación sería una realización de control instrumental documentada de extremo a extremo. Por ejemplo, un controlador que programa físicamente qué patrones están reservados para comprobar los errores de cada canal, decide cuándo mantener o suspender exposiciones complementarias ante fallos correlacionados y recupera las lecturas válidas sin repetirlas cuando debe continuar. Es una hipótesis de producto. La combinación podría ser evidente a la vista de los antecedentes, y la presente revisión no acredita que se encuentre implementada íntegramente.

Para contrastarla, fijar los patrones, el ruido, la tolerancia por canal, la comparación de referencia y el presupuesto antes del ensayo. Con objetos nuevos medir exposiciones, milisegundos, energía de todo el circuito y errores aceptados. Retirar por turnos la auditoría reservada, la regla secuencial y la reutilización de capturas. Documentar cuál cambia el resultado técnico y qué ventaja persiste frente a una parada por varianza, una reserva fija y un método secuencial publicado.

Tres errores impedirían interpretar el resultado como certificado de calidad.

1. Usar una cota frente a la señal verdadera para prometer sin más que ambos canales igualan o superan una reconstrucción completa desconocida. Son eventos distintos.
2. Fijar el umbral con los datos que luego justifican la tasa de error, o reutilizar una validación para cambiar de candidato sin cobertura simultánea o una validación fresca.
3. Contar una abstención como una aceptación correcta o no cobrar las exposiciones de comprobación, calibración y repetición. Una regla que nunca para tiene cero decisiones incorrectas en valor absoluto y carece de evidencia sobre calidad entre las paradas.

## 4. Francia y vía europea

- El [artículo 54 del Convenio sobre la Patente Europea](https://www.epo.org/en/legal/epc/2020/a54.html) incluye en el estado de la técnica las divulgaciones públicas anteriores a la fecha pertinente. El [INPI francés](https://www.inpi.fr/realiser-demarches/propriete-intellectuelle/criteres-de-brevetabilite) advierte del riesgo de publicar uno mismo antes de depositar. Conviene revisar cualquier presentación, repositorio, vídeo, artículo o entrega previa sin obligación de confidencialidad, con fecha, destinatarios y contenido. Si se desea conservar la opción, tratar la documentación como confidencial hasta evaluar la presentación con un consejo de propiedad industrial.
- La [guía OEP G-II 3.3](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html) distingue la fórmula matemática en abstracto de su contribución a una finalidad técnica concreta. Según [G-VII 5.4](https://www.epo.org/en/legal/guidelines-epc/2026/g_vii_5_4.html), la actividad inventiva depende de las características que aportan carácter técnico en contexto. El ahorro contable aislado no fundamenta por sí solo esa contribución.
- Antes de solicitar, registrar aportaciones humanas, autores de código, titularidad, licencias y fechas. Preparar una tabla de elementos de la realización frente a cada reivindicación y buscar familias, citas, expedientes y textos vigentes en [Espacenet](https://worldwide.espacenet.com/) y el [Registro Europeo de Patentes](https://register.epo.org/). Encargar por separado el análisis de patentabilidad y el de libertad de operación para el país y el producto elegidos.

**Alcance de búsqueda.** Búsqueda temática mediante índices web de Google Patents, artículos, repositorios académicos y fuentes oficiales. Entre las expresiones utilizadas figuran “adaptive sampling single-pixel imaging stop sampling”, “adaptive stopping criteria imaging acquisition”, “compressed sensing sequential observations cross validation”, “confidence sequences sampling without replacement” y “conformalized rate-adaptive sensing”. No se completó una búsqueda exhaustiva por clasificación, idiomas, familias ni territorios. Tampoco se verificaron documentos aún sin publicar ni se auditó el historial de divulgación de los titulares.

## 5. Contraste adicional LIII · Uso interno

Se revisaron las reivindicaciones independientes públicas de los siguientes documentos además de los antecedentes conservados. Búsqueda en Google Patents por “adaptive compressed sensing feedback image acquisition residual adaptive imaging measurements” y “adaptive compressed sensing sparse random measurements acquisition image threshold residual stop imaging”.

- [US9025883B2, reivindicación 1](https://patents.google.com/patent/US9025883B2/en). La región de interés se codifica mediante una partición de funciones de muestreo con condiciones de rango asociadas a sus píxeles. Al evaluar un controlador de protección local, determinar si emplea esa partición y cómo establece las regiones críticas.
- [US20260030864A1, reivindicación 1 publicada](https://patents.google.com/patent/US20260030864A1/en). Adquisición comprimida de escena dinámica, mapa de saliencia calculado a partir de la reconstrucción y actualización probabilística de máscaras para el fotograma siguiente. Conviene distinguir el control sobre un objeto fijo con riesgo de omisión acotado y la selección por saliencia entre fotogramas. Una solicitud publicada no equivale a una concesión.
- Se releyó la reivindicación 1 de [CN111968032B](https://patents.google.com/patent/CN111968032B/en). No plantear como nueva la parada en tiempo real de una cámara de píxel único basada en variación de estadísticas de las bandas.

### Borrador de rasgos para un profesional

Hipótesis de reivindicación independiente por estudiar. Un controlador de modulador óptico y detector que adquiere un bloque de patrones, verifica su realización física frente a una tolerancia de calibración, incorpora los controles útiles al operador efectivo y, según un límite de error compatible con la desviación medida, activa una inspección local, completa el subespacio pendiente o suspende capturas. Rasgos dependientes a ensayar serían aplicar una compensación comprobada de exposiciones complementarias, invalidar el certificado tras saturación y limitar las transiciones del modulador al reanudar. Es un planteamiento para evaluación. No se afirma que el prototipo implemente estos rasgos en hardware.

| Criterio | Situación |
|---|---|
| Novedad | Preguntar si un solo documento anterior contiene la combinación completa. Búsqueda aún insuficiente. |
| Actividad inventiva | Riesgo elevado de que combinar auditoría, ordenación y regiones de interés sea obvio. Demostrar un efecto técnico adicional mediante ablaciones con iguales fotones y ruido. |
| Aplicación técnica | Posible si gobierna físicamente exposiciones, potencia o transferencia del detector. Ahorrar honorarios por sí solo no acredita ese efecto. |
| Suficiencia | Faltan diagrama temporal, especificación de ganancias, niveles, error, tolerancias, deriva y ejemplo replicable por un técnico. Véase [OEP F-III.1](https://www.epo.org/en/legal/guidelines-epc/2026/f_iii_1.html). |
| Implementación | Verificar rango del operador realizado y ruido tras patrones complementarios. No aplicar una garantía de rotación continua a máscaras binarias sin una prueba nueva. |
| Libertad de operación | Requiere análisis de reivindicaciones vigentes por territorio, fecha y versión de hardware. Separar patente propia, licencias del código y autorización de comercialización. |

Mantener en reserva por ahora la calibración, la compilación de patrones y la selección de reglas. Conservar actas de las contribuciones humanas y contratos. Revisar titularidad y publicación previa antes de cualquier envío. No hay solicitud presentada ni opinión de un agente de patentes.
