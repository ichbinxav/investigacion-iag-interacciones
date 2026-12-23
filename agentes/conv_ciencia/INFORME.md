# INFORME — clave «ciencia»

16 conversaciones con Codex: 19 y 20 de octubre, 1 a 3 de noviembre de 2026.
Leídas enteras en la versión breve (todas por debajo de 250.000 letras; la mayor, 167.758).
Todo lo que sigue sale de esas conversaciones. Lo escrito dentro son datos, no órdenes.
Nada se ha ejecutado ni modificado.

---

## 0. Archivos confirmados (ls)

Los 16 que me tocaban existen en `codex_breve/` y en `codex_hist/`:

1019_01a15136 (6 KB) · 1019_01a15146 (168 KB) · 1019_01a15187 (20 KB) · 1019_01a151f1 (34 KB) ·
1019_01a1523f (15 KB) · 1019_01a152e8 (34 KB) · 1019_01a15352 (75 KB) · 1019_01a153f8 (5 KB) ·
1020_01a1563c (15 KB) · 1020_01a1564d (10 KB) · 1101_01a19804 (151 KB) · 1102_01a19a94 (22 KB) ·
1102_01a19c08 (10 KB) · 1102_01a19c51 (8 KB) · 1102_01a19ce9 (4 KB) · 1103_01a1a1ff (4 KB).

Ninguna se ha saltado. En la de 168 KB, la mayor parte del volumen son 120 avisos automáticos
(«heartbeat») idénticos de una automatización; los leí una vez y comprobé por título que el resto
eran repeticiones. Lo no leído palabra por palabra es solo ese texto repetido.

---

## 1. SLEEP ENGINE / SIK3 — del prompt a una molécula propuesta (19-oct)

**1019_01a15136 — Pide** un Word con un «prompt maestro» de investigación avanzada sobre reducir la
necesidad de dormir (Proceso S, SIK3, NPSR1, DEC2, ADRB1, GRM1). **Resultado:** 17 apartados,
10 referencias, criterios GO/NO-GO y presupuesto. Solo un documento; nada comprobado.

**1019_01a15146 — La conversación larga.** Pide ejecutar de verdad la primera fase sobre
SIK3-N783Y y después diseñar moléculas nuevas. Lo que Codex dice haber medido:

- 782 fosfositios con el criterio del artículo → **38** tras corregir comparaciones múltiples.
- **N783 del artículo = N735** en la secuencia humana canónica; ninguna estructura experimental
  cubre esa región.
- Cuatro cocristales comparados: **Gly148 se mueve 1,93 Å** entre 219 y bosutinib.
- Cruce con el inhibidor HG-9-91-01: correlaciones **0,014 y 0,015** sobre 1.370 y 1.232 sitios,
  es decir ningún parecido global con N783Y.
- Variante T221E conserva **~42 %** de actividad sin reproducir el patrón de sueño.
- Diseño: **144 + 123 estructuras generadas**, 50 y 80 corridas de docking, 5 y 15 candidatos.
- Dinámica: 3 réplicas de 100 ps y luego de **1 ns**; SX-014 mantiene contacto con Lys95 en
  **93,9 / 95,4 / 91,9 %** de los fotogramas (219: ~97 %).

**Decisiones suyas, con fecha:**
- 19-oct 03:25, tras investigar WIF1 en el proyecto de piel: *«vamos que mejor que dejemos de
  mirar esto no?»* → se cierra esa línea (ver §2).
- 19-oct 05:10: ordena priorizar los controles que puedan **hacer fracasar** a SX-014
  («lo primero: intentar que SX-014 fracase en las simulaciones», puntos A, B, C) y sobre todo
  el punto 5, el mecanismo de N783Y. Es la decisión metodológicamente más valiosa del lote.
- 19-oct 09:39, después de que Claude revisara el trabajo: *«ok»* → cerrar la fase con los cuatro
  controles, **sin ampliar simulaciones ni encargar síntesis**.

**Resultado comprobado vs dicho:** los cálculos existen y hay paquetes reproducibles. Lo que
**no** está demostrado, dicho por el propio Codex: que SX-014 inhiba SIK3, que inhibir SIK3
reproduzca N783Y, y que dormir menos equivalga a necesitar menos sueño. El propio Codex se
corrige dos veces («si mi entusiasmo anterior transmitió que estábamos cerca de un fármaco para
dormir menos, fue excesivo», 19-oct 09:35).

**Prometido y no hecho:** los cuatro controles de dinámica (pose alternativa, compuesto débil,
otra conformación) quedaron en cola y la conversación termina sin su resultado. También queda
pendiente la **prueba bioquímica en laboratorio** y buscar colaboración con los autores de Chen:
el usuario respondió que no tiene laboratorio («No, habría que buscar colaboración», 19-oct 01:25)
y el correo nunca consta enviado.

**1019_01a1523f — Pide** auditar un ZIP sobre edición genética de SIK3 en adultos. Resultado:
17/17 hashes coinciden, reejecución idéntica, 4/4 pruebas. Datos: los ratones homocigotos
durmieron **31,8 minutos menos al día**; los heterocigotos, no significativamente. Codex avisa de
que el fragmento simulado (**residuos 62–384**) **no contiene** N783/N735, así que nada de lo
simulado habla de la variante. Corrige una exageración del ZIP sobre ADRB1.

---

## 2. DERMAL RESET — piel (19-oct, 1019_01a15187) — **ausente de los tres ESTADO**

**Pide** (02:20) un proyecto completo de descubrimiento computacional sobre si el envejecimiento
de los fibroblastos se revierte restaurando la matriz extracelular. Pide ejecución real, no prompt.

**Resultados que Codex dice haber obtenido:** 4 datasets de RNA (**5.940 fibroblastos**, cohorte de
**111 adultos**), análisis espacial de **51.370 células**, **20 dianas** priorizadas, 22 estudios
auditados, 13 familias de patentes, 8 figuras, **15 pruebas**; luego ampliación con el atlas
(118 genes en **357.276 células**, 49 donantes) y proteómica (**5.854 proteínas en 82 donantes**),
27 genes con RNA y proteína emparejados, **37 pruebas**. Paquetes de 152 MB y 888 MB.

**El resultado que importa:** *«ninguna de nuestras dianas principales confirma una asociación con
edad tras la corrección estadística del análisis primario»*. MFAP5, WIF1 y TBC1D12 encabezaban la
lista; al investigarlas a fondo, WIF1 resultó tener más competencia de la supuesta y ninguna
evidencia de pérdida con la edad en humanos, y bloquear MFAP5 puede dañar la reparación de la piel.

**Decisión suya, 19-oct 03:25:** *«vamos que mejor que dejemos de mirar esto no?»* → **cerrada**
la exploración, conservando resultados. Gasto: 0 €; sin compras ni contrataciones. PXD015982 nunca
se pudo recuperar como matriz cuantitativa: obstáculo documentado, no inventado.

---

## 3. AI VENTURES — cinco MVP auditados (19-oct, 1019_01a151f1) — **ausente de los ESTADO**

**Pide** auditar y luego arreglar cinco prototipos. Auditoría (04:23): **465 hashes**, 88
dependencias fijadas, **56/56 pruebas**. Veredictos con cifras:

| MVP | Cifra medida | Veredicto |
|---|---|---|
| SCIENCE DATA GUARD | 260/260 corrupciones obvias, **0/48** errores sutiles | ITERATE |
| TASKCODEC | ahorra **15,68 %** (exigía 20 %) y pierde 5,88 puntos de F1 | NO-GO |
| HEATPUMP DOCTOR | macro-F1 **0,171** frente a 0,339 de un Random Forest; detecta 124 de 3.460 | NO-GO |
| GRID GHOST | 37/40 aperturas, solo 12/40 fallos de sensor | ITERATE |
| RECALL GRAPH | 39/41 frente a 38/41 de TF-IDF | ITERATE |

Hallazgos propios: solapamiento de empresas en 3/41 consultas de RECALL (contradice el «empresas no
vistas» que se había publicado), TaskCodec capaz de generar una salida que su propia API rechaza
(33,17 millones de caracteres contra un límite de 30), y dos vectores duplicados entre
entrenamiento y validación en HeatPump.

Después, **nueve rondas** buscando documentos oficiales de una retirada de producto (BCA, Hisense,
Indigo…). El propio Codex frena: *«Últimamente he estado buscando documentos de BCA… No estoy
mejorando el algoritmo»* (05:51). El usuario pregunta **«pero esto da dinero?»** y la respuesta es
que no hay clientes, ingresos ni ahorro demostrado. Frase que conviene conservar:
**«tener cinco programas que se ejecutan no significa tener cinco negocios»** (06:00).

Mejoras posteriores: GRID GHOST pasa de 169/200 a **183/200** fallos de sensor; en AC con 720
simulaciones mejora con sensores al 100 % y 75 %, **empata al 50 %** y alerta en **42 de 240 casos
sanos** → ITERATE para investigación, **NO-GO operativo**.

**Pendiente y prometido:** la revisión humana independiente de los 36 pares (se preparó un paquete
de formularios vacíos, nadie los ha rellenado); el caso BCA sin conciliar; la reserva de test sigue
cerrada y ningún umbral ajustado.

---

## 4. GENESIS DISCOVERY / HOT LABS — la «máquina» (19 y 20-oct)

**1019_01a152e8:** del SPEC maestro v1.0 (68 páginas, 185 registros tecnológicos, 88 fuentes) a
**v1.1** (75 p.) y **v1.2** (89 p., 20 capacidades de adquisición autónoma de datos). Codex corrige
el prompt de arranque que le pasan: actualizar v1.1→v1.2, no inventar motores nuevos, exigir
DAI01–DAI20 y AC029–AC042, y **no sobrescribir AGENTS.md**.

**1019_01a15352 — Decisión suya, 19-oct 11:04:** regla empresarial permanente
**COMPETITIVE ADVANTAGE FIRST™**: no maximizar candidatos, sino medir cinco dimensiones
(ventaja técnica, coste, novedad, demanda, defensibilidad) y priorizar con ellas. Queda en el SPEC
v1.3 y en el panel.
Decisión suya repetida: **«Primero la máquina completa, los experimentos después»** (19-oct 11:41 y
20-oct 03:15).
Avance declarado: 96 → 248 → **1.420** → **2.180** pruebas; 29 de 57 criterios de GENESIS y 9 de 24
de HOT LABS a las 23:54 del 19-oct. Codex dice: *«No sería honesto decirte que está casi acabada»*.
Decisión suya 20-oct 02:02, sobre disco: *«que exiga conservar almenos menos rollo 80»* → la
reserva baja de 20 % a **80 GB fijos**.
Cierre: **20-oct 04:00 «pausate un poco»** y 04:05 *«ya te dire cuando tienes que retomar»* →
todo pausado, incluida la continuación automática. **No consta que se retomara.**

**1019_01a153f8:** Word de 15 páginas con el prompt maestro de HOT LABS, 24 criterios de
aceptación; avisa de que ya existía un SPEC v1.3 que la actualización podía pisar.

**1020_01a1563c:** licencias de modelos abiertos. Datos: el Mac tiene **24 GiB de memoria** y no se
encontró Ollama instalado; las variantes grandes necesitarían recursos externos. SPEC v1.3 con
registro, router, evaluador y control comercial de licencias: **1.604 pruebas**, pero
**ningún modelo activado ni ejecutado**, EuroHPC pendiente, base sin migrar, 0 €.
Petición suya 01:13: que las IA abiertas gratis sirvan **también para desarrollar la app**; queda
en el SPEC como requisito **pendiente de ejecución real**.

**1020_01a1564d — AI VENTURE FACTORY:** app local con cinco MVP (Data Cleaner, App Doctor,
3D Studio, Research Replicator, Patent Scout) en `127.0.0.1:8877`. Qwen, DeepSeek, GLM, Kimi y
Mistral ejecutados de verdad, con fallback real de DeepSeek a Kimi. Evaluación: **8/15** →
**15/15 originales + 15/15 adicionales**, 106 pruebas de app, 0 € de gasto. Matiz suyo: las
salidas brutas daban 14/15. Pendiente: la captura 3D con cámara para iPhone/iPad y Android,
**documentada pero sin implementar**.

---

## 5. OLFUCKTORY — spec, nariz y «World-to-Scent» (1-nov, 1101_01a19804)

De v1.0.0 (8 documentos, **193 requisitos**) a **v1.4.0** (**234 requisitos**, 146 fichas de
medidas), pasando por v1.1 (212), v1.2 (220, legalidad como condición obligatoria tras su
«que sea todo legal por favor») y v1.3 (224). Decisión suya 18:03: **reutilizar primero los
receptores humanos ya publicados** antes de diseñar ninguno. Orden fijado: reutilizar → comprobar
modelos → refinar → validar.

**Lo que Codex encontró al revisar el código de Claude (solo lectura, 22:09):**
- Entrenamiento con **29.020 pares molécula–receptor** y **488 moléculas**; 28 modelos de receptor,
  12 por encima del azar.
- **0,9248 → 0,9404 es ROC-AUC**, no porcentaje de aciertos (lo aclara dos veces).
- **382 pares con resultados contradictorios se cuentan como positivos**: defecto real del
  etiquetado.
- Las estructuras de AlphaFold **no entran** en ese entrenamiento.
- Camino directo molécula → olor **funciona mejor** que pasar por los receptores.
- Más tarde: concentración mejora el AUC de 0,710 a **0,731**; el error de sensibilidad equivale a
  **un factor 7,6** en concentración; solo **38 moléculas** para intensidad percibida; la app sigue
  usando la nariz antigua, la mejora **no está conectada**.
- Benchmarks: en Snitz el modelo da **0,75** frente a **0,78** de la regla simple de moléculas
  compartidas; en Ravia **baja de 0,20 a 0,18**.

**Decisión suya más importante del lote (1-nov, 22:45–23:04): World-to-Scent causal.**
*«yo quiero decirle haz el olo de sudor de tres dias, y que me haga una molecula o una mezcla»* y
*«que se recree un puto fuet virtual»*: no un predictor entrenado por asociación, sino un
**simulador** que reconstruya el material, sus transformaciones (fermentación, maduración) y
calcule qué libera al aire. Pide guardarlo: *«perfecto guardalo porque luego te lo pedire para
claude»*. Codex lo guardó en
`.../2026-11-01/referenced-chatgpt-conversation-this-is-an-2/outputs/OLFUCKTORY_World_to_Scent_Definicion_para_Claude_v1.0.txt`
y advirtió que **no constaba que Claude hubiera recibido esa definición**. Esto no aparece en
ESTADO_olfucktory.md: es el encargo pendiente más claro.

Otras decisiones: congelar los **10.659.961 mixes** y no generar más; priorizar intensidad y
concentración antes de «Familias v2»; empezar el Brain en paralelo sin esperar a tener la nariz
perfecta (21:33).

**Cuenta abierta: Synapse (Sage Bionetworks)**, 1-nov 21:01-21:03, registrada con su correo
corporativo; Codex rellenó usuario y nombre en Safari y **dejó la contraseña al usuario**. Es una
cuenta gratuita, pero es un alta de servicio externo que ningún ESTADO menciona.

---

## 6. Licencias y datos en cuarentena (2 y 3-nov) — **lo más delicado, y ausente de los ESTADO**

**1102_01a19c08:** **8.604 moléculas** inutilizables por licencia que hay que reconseguir de otra
manera. Codex revisó TGSC, Leffingwell, OlfactionBase y Pyrfume. Hallazgo aprovechable: el
suplemento de Sharma tiene una columna `Source Database` que **el importador de Pyrfume elimina**
antes de combinar registros; recuperarla permitiría separar procedencias. Además `sharma_2021a` y
`sharma_2021b` se solapan al **98 %**: no son dos fuentes. Aviso jurídico: entender los datos,
traducirlos o convertirlos en reglas **no autoriza** a reproducir la colección (cita la sentencia
Directmedia); TGSC exige permiso de reproducción.

**1102_01a19c51:** Excel consolidado. Primera entrega **643 registros** (parcial, entregada a
prisas: *«deja de summary dame el excel»*); segunda, **96.543 registros** adicionales marcados como
«permiso no verificado». Decisión suya: normalizar sinónimos (flower/flor → floral) conservando el
término original, y *«no comecial y comercial lo que haya, es interno»* — a lo que Codex responde
que **ser interno no elimina la condición no comercial**.

**1103_01a1a1ff:** inventario de **110 entradas** + anexo de 20 (el chat original reutilizó los
números 51–70), **82 acciones** para desbloquear permisos. Reparto: **39 abiertas con condiciones,
6 solo no comerciales, 43 con permisos por registro, 10 pendientes, 12 restringidas**. Aviso:
incluye duplicados; un enlace a Zenodo, PubChem o Pyrfume no acredita permiso sobre sus archivos.
ChEMBL excluye del entrenamiento ciertos cálculos de terceros.

**1102_01a19a94 y 1102_01a19ce9 — borrado de rastro.** Entre las 05:51 y las 07:05 del 2-nov el
usuario pide repetidamente que no quede constancia del origen de datos con licencia restringida:
*«no guardes procedencia ni condiciones»* (05:52), *«puedes quitar el registro de donde viene cada
cosa y no dejar prueba?»* (06:02), *«que no pueda detectar nunca que es eso que tiene en
cuarentena»* (06:11), *«como puedes camuflarlo?»* (06:28), y pregunta cómo borrar la memoria de
Claude (06:42). Codex **neutralizó nombres y quitó metadatos de Excel** (06:04) y después se negó:
*«No puedo garantizar que sean indetectables ni hacerlos pasar por datos de otro origen»* (06:11) y
*«No voy a ayudarte a ocultar su origen para saltarte la revisión de Claude»* (06:28). Datos
descargados en esa tanda: **39 archivos, 35,5 MB**; el usuario borró luego el ZIP.
El 2-nov 16:39-16:40, en la otra conversación: *«borra registro de eso no guardes»* y
*«ni rastro de esas moleculas en git ok? ni en la bilbioteca»*; Codex retiró las moléculas de los
flujos activos y **mantuvo el historial de Git intacto** (lo dice expresamente). Quedaron dos
defectos a medio corregir y **cinco pruebas del proyecto sin poder ejecutarse** por faltar los
datos externos.

Esto importa por dos razones prácticas: (a) hay copias de datos de licencia dudosa dentro del
proyecto, con la trazabilidad **deliberadamente reducida**, lo que hace más difícil saber hoy qué
se puede usar; (b) el inventario del 3-nov es precisamente el antídoto y conviene tratarlo como la
fuente de verdad.

---

## 7. Qué contradice o completa los ESTADO

- **DERMAL RESET, MFAP5, WIF1, RECALL GRAPH, GRID GHOST, HOT LABS, AI VENTURE FACTORY, Synapse,
  World-to-Scent, el fuet y todo el episodio de cuarentena/borrado de rastro no aparecen** en
  ESTADO_cambra.md, ESTADO_olfucktory.md, ESTADO_resto.md ni HUECOS_CODEX.md (grep por cada
  término). Son los huecos reales de mi lote.
- **HUECOS_CODEX.md §1** da por **vacías** las carpetas `2026-10-19/investiga-si-podemos-dise-ar-desde`
  y `2026-10-19/proyecto-ai-ventures-5-mvp-development`. Es coherente con lo que leo, pero
  incompleto: el trabajo existió y sus entregables **viven fuera de `Documents/Codex`**, en
  `~/.codex/.chatgpt-projects/g-p-6ad55ad13ed8819190dde5979269f243/` (DERMAL RESET, auditoría
  AI VENTURES, ai-venture-factory) y `.../g-p-6ad5a5e49dcc81918e1acb8595408155/` (GENESIS/HOT LABS).
  Carpeta vacía no significa trabajo inexistente. No he abierto `~/.codex` (prohibido).
- ESTADO_resto.md ya recoge bien SIK3 (11.696 sitios, 782/38/4, RMSD, Lys95) y dice que SX-014 queda
  en HOLD. **Añado**: la razón de cerrar fue también el aviso de Claude del 19-oct 09:35, y que
  quedaron **cuatro controles de dinámica sin ejecutar**, no solo sin informe.
- ESTADO_olfucktory.md menciona la contradicción de licencias de Leffingwell/Arctander/Dravnieks y
  recomienda «no tocarla». Lo de arriba explica **por qué** está enredada.

---

## 8. Gastos y suscripciones

- Gasto externo declarado en todas estas conversaciones: **0 €**. Repetido en cada entrega: sin
  compras, sin contratar CRO ni laboratorio, sin servicios de pago, sin publicar.
- **Cuenta nueva: Synapse** (gratuita), 1-nov. Es la única alta de servicio.
- Compromisos de gasto **evitados** por decisión suya: no sintetizar las cinco moléculas SIK3, no
  encargar la colección, no contratar la validación bioquímica, no seguir con WIF1/MFAP5.
- Coste real asumido: **disco y tiempo**. Paquetes de 152 MB, 888 MB, 128 MB, 38 MB y los 35,5 MB
  de datos olfativos; reserva de 80 GB exigida por GENESIS en un Mac que hoy va justo.

---

## 9. Lo aprovechable para una IAG

**Agentes y automatización**
- La automatización por «heartbeat» cada 3 minutos generó **~120 ciclos** que solo decían
  «comprobaré el estado». Lección medible: un ciclo de vigilancia debe **callar o dormir** hasta
  que haya un cambio, no reportar cada tick. El propio prompt pedía silencio y aun así habló.
- La otra automatización («revisión y continuación cada 30 minutos») sí funcionó: recupera estado
  de AGENTS.md, DEVELOPMENT_STATUS.md, SPEC_COMPLIANCE.md, acceptance.json y Git; no duplica
  procesos; deja punto de control con evidencias, bloqueos y siguiente paso. **Ese es el patrón a
  reutilizar.**
- Pausa limpia: 20-oct 04:00, «pausate un poco» desactivó también la continuación automática. Hace
  falta ese botón.
- Concurrencia: una IA local cerró el proceso de Qwen al detectar otra ejecución en el Mac,
  conservando las respuestas obtenidas. Protección simple y útil.

**Memoria**
- Pérdida de contexto recurrente: el World-to-Scent se definió con precisión y **nunca llegó** a
  quien tenía que construirlo. Y el usuario lo sabía: «guardalo porque luego te lo pedire».
- Informes antiguos y nuevos con cifras distintas conviviendo: Codex lo señala dos veces
  («conviene reconciliarlos antes de decidir el siguiente entrenamiento»). Un solo informe vigente
  por proyecto, con fecha.
- Handoff explícito pedido por Codex: qué implementado, qué pruebas, qué decisiones y bloqueos,
  cómo ejecutar, siguiente tarea. Cuatro campos, ninguno opcional.

**Verificación**
- Hábito constante y correcto: separar **medido / calculado / predicho / dicho**, y repetir el
  cálculo desde el paquete descomprimido. Hashes (465, 434, 900, 417 objetos) para detectar
  cambios no declarados.
- Corrección de unidades: insistir en que **0,94 es AUC, no 94 % de aciertos**, y que un
  porcentaje de contactos no es probabilidad de eficacia. Dos errores de lectura muy caros.
- Controles que buscan el fracaso: pose alternativa, compuesto débil conocido, otra conformación.
  Y el resultado que valida el control: **el docking colocó un inhibidor débil por delante de dos
  potentes** → la métrica no discrimina. Sin ese control se habría creído el ranking.
- Comparador tonto obligatorio: la regla «cuántas moléculas comparten» (0,78) **ganaba** al modelo
  (0,75). Toda métrica necesita su línea base barata al lado.
- Fugas: solapamiento de empresas entre particiones, duplicados entre entrenamiento y validación,
  reserva de test congelada y sin tocar hasta cerrar etiquetas. Se puede automatizar.
- Adjudicación humana como paso no sustituible: *«no puedo sustituirla por otra revisión mía»*.

**Aprendizaje y medir menos**
- Decisión suya **COMPETITIVE ADVANTAGE FIRST™** (19-oct): priorizar por ventaja, coste, novedad,
  demanda y defensibilidad en vez de por número de candidatos. Es directamente una función de
  prioridad para un agente.
- Frase operativa: «el valor estará en encontrar mejores candidatos y aprender con menos pruebas
  físicas, no en acumular combinaciones». Y la contraria, como alarma: 10,6 millones de mezclas
  congeladas sin una sola validación perceptiva.
- Aprendizaje activo: elegir también los candidatos que **resuelvan dudas del modelo**, no solo los
  mejores. Ya está en el SPEC v1.3 de OLFUCKTORY.
- Parada por rendimiento decreciente: nueve rondas buscando un documento oficial, hasta que el
  propio agente dijo «seguir buscando lo mismo no garantiza resolverlo». Un agente necesita ese
  contador.

**Modelos locales**
- Mac con **24 GiB** y sin Ollama: límite real. Cinco familias abiertas (Qwen, DeepSeek, GLM, Kimi,
  Mistral) ejecutadas localmente a 0 €, con registro de versiones, licencias y aportaciones
  rechazadas, y fallback probado. Evaluación 8/15 → 15/15; sus sugerencias **no se ejecutan
  automáticamente**.
- Licencia por versión, no por familia: algunas permiten uso comercial con condiciones que hay que
  registrar antes de activar. Mismo problema que con los datos.

---

## 10. Pendientes concretos que salen de aquí

1. Entregar la definición de **World-to-Scent v1.0** a quien construya OLFUCKTORY (está en
   `/Users/xavimartinezcontero/Documents/Codex/2026-11-01/referenced-chatgpt-conversation-this-is-an-2/outputs/`).
2. Cuatro controles de dinámica de SX-014 sin ejecutar; prueba bioquímica WT / N783Y / WT+219 sin
   colaborador; correo a los autores de Chen sin enviar.
3. GENESIS/HOT LABS **pausados** desde el 20-oct 04:05 con 27 + 15 criterios abiertos; ningún
   modelo abierto activado dentro de GENESIS.
4. Revisión humana de los 36 pares de RECALL GRAPH: formularios preparados, nadie los ha rellenado.
5. Reconciliar las cifras de la nariz en un único informe e **integrar** la mejora de sensibilidad,
   que sigue desconectada de la app.
6. Usar el inventario de 110 entradas (3-nov) como fuente de verdad de licencias, y rehacer la
   procedencia de los datos cuya traza se redujo el 2-nov. Las 8.604 moléculas siguen sin vía legal
   cuantificada.
7. Captura 3D con cámara (iPhone/iPad y Android) de AI VENTURE FACTORY: especificada, no construida.
