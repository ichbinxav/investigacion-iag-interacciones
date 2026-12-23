# A dónde queremos llegar, proyecto por proyecto

23 de diciembre de 2026. Cada objetivo trae el punto de partida medido y cómo se sabrá si se cumple. Propuesta mía: tú decides cuáles valen y cuáles sobran.

**Regla para todos:** el criterio se escribe antes de medir, el examen se pasa una vez y lo desfavorable se publica igual.

---

## Las tres pruebas que hay que cerrar antes de abrir nada más

| Prueba | Qué debe resolver | Quién |
|---|---|---|
| **Selector reconstruido** | Reproducir el resultado histórico y compararlo con recuperación fuerte, a presupuestos equivalentes | Esta conversación |
| **Núcleo, versión 2** | Entrar en aplicaciones nuevas, sin ajustes a mano después del examen, y ahorrar contando calibración, verificación y fallos | INTERACCIONES |
| **Inventora y PHI CORE** | Ganar a memoria, mecanismos fijos y otros rivales con el mismo presupuesto, en familias reservadas, tras corregir los cuatro fallos | IAG |

**Reglas:** versiones y protocolos congelados antes del examen; resultados guardados caso a caso; se cuentan derrotas y regresiones; no se llama garantía a una media medida, ni descubrimiento a algo sin buscar antecedentes.

**Qué garantiza exactamente la «garantía» del selector:** que, en preguntas del mismo tipo que las usadas para calibrar, la probabilidad de dejar fuera algún documento necesario no pasa del nivel pedido. Es de media, no por tipo de pregunta; no garantiza respuestas correctas; y deja de valer si cambia el banco hasta que se recalibra.

**La frase pública fiel hoy:** «En un banco evaluado, nuestro sistema mejoró las respuestas y redujo el coste frente a enviar todo el contexto; seguimos comprobando su ventaja frente a alternativas fuertes».

Hay **dos proyectos distintos**, y sus pruebas no se mezclan: ahorrar recursos no demuestra inteligencia, y resolver algo nuevo no demuestra que sea barato.

---

# A. Eficiencia: Interacciones y WeightLab

> **¿Cuál es la información y el cálculo mínimos para conseguir un resultado con la calidad y la fiabilidad exigidas?**

**No se construye desde cero: ya existe.** Hay algoritmos de adquisición y parada, certificados, cotas y contraejemplos, y aplicaciones a contexto de IA y detección de anomalías. Lo que toca es auditarlo, conservar lo que funciona y demostrar una ventaja frente a lo mejor que hay. **La adaptación a cualquier sistema es una ambición, no algo demostrado.**

El algoritmo tiene cinco partes. Esto es lo que hay de cada una:

| Parte | Qué hace | Estado real |
|---|---|---|
| **Adquirir** | Elegir qué documento, sensor o dato consultar | **Construido.** En el núcleo común, `acciones` y `aplica` del adaptador |
| **Resolver** | Dar una respuesta con lo que ya se tiene | **Prestado.** Usamos métodos de fuera; no es nuestro y no hace falta que lo sea |
| **Comprobar** | Decidir si la respuesta vale o hay que seguir | **Construido y demostrado** en algunos casos: si lo que falta no puede cambiar la decisión, se para |
| **Administrar** | Elegir entre mirar más, calcular, verificar, reparar o parar | **Construido, pero no gana.** Elige la misma regla que escribiría una persona |
| **Representar** (WeightLab) | Guardar y ejecutar modelos con menos bits | **Construido.** Gana a GPTQ y AWQ; pierde con EXL3 |

## A1. El núcleo: un solo programa para cualquier aplicación

| | |
|---|---|
| **Dónde estamos** | 234 líneas de núcleo y adaptadores de 18 a 39 líneas. Funciona en dos aplicaciones y cumple el riesgo prometido |
| **El problema** | No le gana a una regla sencilla: en una aplicación pierde por un 12 %. Si los datos cambian, su aviso no salta: 3,4 % de fallos cuando prometía un 1 % |
| **Objetivo** | Que gaste menos que **el mejor método conocido de cada aplicación**, no menos que mirarlo todo |
| **Cómo se sabrá** | Aplicaciones elegidas de antemano, con datos públicos y nuevos; ganar con claridad en dos o más, sin gastar un 3 % de más en ninguna; coste completo, vigilancia incluida; y avisar pronto cuando los datos cambien |
| **Pendiente** | El criterio lo escribe INTERACCIONES antes de medir, con cinco correcciones suyas que acepto |

**Antes de ampliarlo hay que consolidar lo que hay:** terminar de recuperar el código ([XXXIV a XLIV ya aparecieron](interacciones_recuperadas/RESUMEN.md) en el ZIP de OneDrive; de XXXIII hay ya el comparador y sus dos módulos; tras revisar 86 ZIP no aparece código de XLIII ni de LV), reproducir las demostraciones y separar lo original de lo que ya estaba publicado. Eso es lo que hace la auditoría de hoy.

## A2. Las matemáticas: cuándo es imposible mirar menos

Es la mitad más sólida, y no necesita ni datos ni ordenador.

- **Lecturas que pueden mentir:** con f respuestas falsas bastan C(f+1)+f rondas. Demostrado.
- **Ventanas:** cuánto se desperdicia como mucho, y que ningún método exacto lo mejora. Demostrado y [revisado por mí](revision_ventanas/REVISION.md).
- **Descubrir frente a certificar:** el sobrecoste baja como 1/(f+1); la forma literal es falsa en general. Demostrado, con contraejemplo.

**Objetivo:** que un matemático de fuera las lea y diga si alguna es nueva. **Para qué sirven:** dicen dónde buscar ahorro y dónde no perder el tiempo.

## A3. WeightLab: modelos más pequeños

| | |
|---|---|
| **Dónde estamos** | En el 7B, 337 MB frente a 375 de Q5_K, con la mitad de desviación en seis idiomas. A 4 bits ganamos a GPTQ y AWQ (−13 %) |
| **El problema** | **Frente a EXL3 perdemos:** a igual tamaño, un 11–15 % más de error. El reparto por capas ya lo hace `llama.cpp` gratis y el reparto por filas está publicado (VBQ, SoftWater) |
| **Objetivo** | En el 7B entero, a igual tamaño, menos error que EXL3, con el intervalo entero a favor |
| **Plazo** | Bloqueado: hacen falta unos 15 GB de disco |

---

# B. IAG: aprender problemas nuevos

> **¿Puede una máquina descubrir qué importa, aprender las reglas, notar cuándo fallan y construir soluciones para situaciones nuevas?**

Seis etapas. Dónde estamos de verdad:

| Etapa | Estado |
|---|---|
| 1. Aprender sistemas pequeños desconocidos | **Hecho** en mundos artificiales: [el agente aprobó su examen](agente_conjunto/RESULTADO.md) |
| 2. Elegir experimentos útiles | **Hecho a medias.** Ayuda con ruido; sin ruido, casi da igual |
| 3. Detectar cambios y excepciones | **Falla.** Si la regla se rompe entre el 1 y el 10 % de las veces, avisa en 11 de 100 mundos |
| 4. Transferir lo aprendido | **Sin demostrar.** Es lo que miden [las reglas de automejora](automejora/REGLAS.md) |
| 5. Componer habilidades | Sin empezar |
| 6. Funcionar en familias muy distintas | Sin empezar. Y con evaluación de fuera, nada |

## B1. El agente conjunto

**El problema de fondo:** casi toda su ventaja está donde el mecanismo ya se lo dimos nosotros. Fuera de su biblioteca, +2,4 puntos con el cero dentro del intervalo.

**Objetivo:** ganar con claridad donde el mecanismo **no** esté en su biblioteca, comprobado con un programa. Al menos 60 mundos de ese tipo, un rival de su misma clase y 3 puntos o más con el intervalo entero por encima de cero.

## B2. PHI CORE

[Criterio ya congelado](phi_core/CRITERIO.md): 12 familias a ciegas, 20 universos cada una. Pasa solo si cumple las cuatro: gana 3 puntos o más al mejor rival de ese mismo examen; pierde claramente en 2 familias como mucho; dice «no lo sé» en 19 de 20 mundos de puro azar; y avisa de los cambios en 16 de 20. **Punto de partida: ninguno.** Solo está probado con un lenguaje de juguete.

## B3. Automejora

Tres pasos: que use piezas que ella inventó, que le sirvan en un tipo de mundo nuevo, y que invente mejor que recién nacida. Se para en el primero que falle. Necesita una noche de cálculo, y solo se lanzará si antes gana en la práctica a los rivales reforzados.

---

## Cómo se conectan

- La IAG **propone** explicaciones y planes.
- Interacciones **decide qué mirar** para distinguirlas y qué comprobar.
- WeightLab **abarata** los modelos, cuando haya alguno.

Son herramientas que encajan, pero cada una se mide por separado y con su propio criterio.

---

## 4. Revisión humana: el piloto que se puede vender

| | |
|---|---|
| **Dónde estamos** | [Protocolo escrito](agentes/piloto_revision/PROTOCOLO_CLIENTE.md), con criterio firmado antes: dos semanas, 60 casos al azar y 40 dirigidos al día |
| **El problema** | Las personas fallan donde falla el sistema: una sola ve el 74 % de los errores reales |
| **Objetivo** | Un cliente real que pase las dos semanas y firme el certificado |
| **Cómo se sabrá** | Certificado «CUMPLE» en la segunda semana y el revisor detectando 48 de 60 controles |
| **Plazo** | Depende de encontrar cliente, no de nosotros. **Es lo único que puede dar dinero a corto plazo** |

---

## Fuera por ahora: OLFUCKTORY y CAMBRA

Xavi los ha dejado fuera el 23-12-2026. No se trabaja en ellos y no tienen objetivo aquí.

---

## Lo que yo haría primero

1. **El examen nuevo del agente**, fuera de su biblioteca. Es barato y responde a la pregunta de fondo.
2. **Liberar disco** para poder medir el 7B. Hoy bloquea WeightLab y la prueba de contexto.
3. **Buscar el cliente del piloto.** Es lo único que puede entrar dinero sin inventar nada nuevo.
4. **Pedir a un matemático que lea la demostración de ventanas.**

## Lo que no prometo

- Nada de esto es todavía una IAG, ni está cerca.
- Ningún resultado nuestro lo ha repetido alguien de fuera.
- Las cifras que no hayan pasado por un intento de tumbarlas pueden caerse. Ya ha pasado varias veces hoy.
