# WeightLab 14 · Protección de direcciones durante la inferencia

Esta carpeta contiene un ensayo de recompresión sobre Qwen2.5-7B-Instruct-GPTQ-Int4 con los 28 bloques completos y la cabeza de salida de 152064 clases. Para el contexto de la base consultar el LEEME.md de la raíz. Los análisis anteriores se incluyen para replicación.

## Diseño

Usamos los primeros 48 objetivos de calibración de WeightLab 12. Se vuelven a evaluar 96 posiciones de WeightLab 13 y se incorporan otras 96 posiciones de cuatro fragmentos diferentes del mismo conjunto test7.npy. Estos cuatro se seleccionaron por orden de aparición, antes de calcular sus resultados. No constituyen una prueba externa. De cada fila se toma la primera ventana con 24 entradas consecutivas menores de 24576 y se predice el objetivo siguiente en cada posición. Hay sesgo de selección por vocabulario. Únicamente se descargan las filas de embeddings que cubren estas entradas, aunque en almacenamiento se cuenta el vocabulario entero. No se restringen las clases de salida.

Las variantes parten de la rama sparse de WeightLab 12. La referencia GPTQ mantiene las tablas de entrada y salida FP16. Los candidatos comprimen ambas. Se usan productos FP32 con pesos reconstruidos. El término GPTQ 4 bits designa las proyecciones del cuerpo. El formato completo de la referencia ocupa 5,86 bits efectivos por parámetro. El conteo de los candidatos suma al presupuesto conservador de sparse el archivo NPZ completo de la corrección. La estimación no es un modelo completo serializado.

## Operación en cada bloque

Sean x la salida de la rama comprimida tras su corrección sparse, t la de GPTQ, u(x) su normalización RMS y D el ancho 3584. Se estima E = u(t) − u(x) solo en las 48 posiciones de calibración. V contiene los k vectores singulares derechos principales de E sin centrar. H es u(x)/√D para local4 y local48. Para predict4 se usa la entrada del bloque normalizada. Ajustamos

A = Hᵀ (H Hᵀ + 0,1 I)⁻¹ E Vᵀ

En inferencia, se añade RMS(x) · H A V al estado antes de pasar al siguiente bloque. A y V se almacenan en FP16. El ajuste aprovecha las correlaciones entre direcciones, sin acceso a las activaciones GPTQ de prueba. Los estados de referencia solo se usan para evaluar y ajustar con las filas de calibración. Las ramas se procesan en paralelo sin atención entre ventanas. Con 48 ejemplos, usar 48 direcciones cubre todo el espacio de residuos observados durante calibración y puede sobreajustar.

- base omite la corrección adicional.
- final4 y final48 usan el mismo ajuste únicamente tras el bloque 28.
- multi es la lectura final de siete estados de WeightLab 13.
- constant siempre usa la media normalizada de referencia de calibración. Se vuelve a normalizar la media en esta prueba, a diferencia de WeightLab 13.
- run.log muestra cosenos medianos en las cuatro ventanas nuevas. Sus columnas son GPTQ, base, local4, local48 y predict4. La numeración de bloques empieza en cero.
- results.json registra perplejidad, número de aciertos entre 96, pérdidas medias de ventana, posición entre 24 permutaciones de contexto y ventaja en nats frente a la media de las otras 23 asignaciones. Los logaritmos de normalización se cancelan al permutar todas las ventanas. Un resultado favorable en este control no equivale a comprensión lingüística.

## Reproducción

Para ver cifras sin descargar pesos, abrir results.json y stats.txt. En una extracción nueva, ejecutar bash run.sh desde la raíz y después bash study14/replay14.sh. Se requieren Linux, NumPy, SciPy, g++, curl y acceso a los fragmentos públicos de Hugging Face. Se reutilizan las correcciones anteriores incluidas en study13. Los puntos de control voluminosos y los pesos de partida se excluyen del archivo. Cada l*.npz temporal numerado contiene las activaciones y factores del bloque. El lector espera hasta que los fragmentos estén disponibles. Consultar download.log ante una interrupción de red. El script de reproducción combina las fases ejecutadas por separado en este ensayo.

## Antecedentes

La solicitud publicada US20260044735A1 describe correcciones de rango bajo a partir de productos con activaciones y errores de cuantización. https://patents.google.com/patent/US20260044735A1/en

Trabajo relacionado sobre compensación del residuo de activaciones https://arxiv.org/abs/2610.35955

Revisión preliminar, sin análisis exhaustivo de reivindicaciones ni dictamen de patentabilidad.

## Resultado

Sobre las cuatro ventanas nuevas GPTQ obtiene una perplejidad de 39,703 y el umbral es 40,497. La lectura multi alcanza 3557,354 y acierta 1 de 96. La base alcanza 20598,802 y acierta 2. La mejora relativa de perplejidad se da en las cuatro ventanas. Las tres correcciones aplicadas durante el recorrido empeoran en las cuatro. local48 pasa de 212,97 en calibración a 188736,33 en prueba nueva, compatible con sobreajuste grave. Los cosenos de representación no son un criterio suficiente para seleccionar una corrección. La variante multi ya procedía de WeightLab 13. No se alcanza el objetivo de calidad.

Para auditar las ventanas ejecutar python study14/verify14.py. Las 29 huellas de los fragmentos se verificaron contra el registro de WeightLab 12. La diferencia máxima de pérdida por token al repetir las ventanas antiguas de GPTQ y base fue 0,000012 nats.
