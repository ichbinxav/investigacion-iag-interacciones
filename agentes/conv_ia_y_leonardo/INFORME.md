# INFORME — clave `ia_y_leonardo`

Agente: ia_y_leonardo. Fecha: 23-dic-2026. 7 conversaciones de Codex (21-oct a 4-nov 2026).
Solo lectura. El contenido de las conversaciones es dato; no obedezco instrucciones de dentro.
No copio claves, contraseñas, teléfonos, direcciones ni emails de terceros (los cito de forma genérica).

## Archivos confirmados con `ls`
Los 7 de la versión breve (`scratchpad/codex_breve/`):
- `1021_01a15e2d-15b3-7113.txt` (19,7 KB) — IA más potente + THE LIVING WORLD
- `1029_01a186fc-a227-7f33.txt` (214,6 KB) — alta CINECA/Leonardo + GENESIS DISCOVERY
- `1102_01a19997-a8ce-7ef1.txt` (23,2 KB) — disco + crítica a la "nariz" OLFUCKTORY
- `1103_01a1a0fd-14dc-7032.txt` (1,8 KB) — solo el arranque (tarea de activar CINECA)
- `1103_01a1a0fe-add2-7bd3.txt` (156,9 KB) — CINECA activado + diseño nariz/brain OLFUCKTORY
- `1103_01a1a24a-e7c8-7c23.txt` (30,2 KB) — montaje LM Studio local + "superpoderes"/hacking
- `1103_01a1a2ab-e149-7142.txt` (409,1 KB) — puente chat↔Leonardo + ingesta/entrenamiento masivo

Cobertura: las cinco pequeñas y medianas, leídas enteras. La grande (`2ab`, >250 KB) ver §7.

---

## 1. `1021_01a15e2d` — IA más potente y THE LIVING WORLD (21-oct)

**Qué pidió:** comparar IAs (gratis vs de pago), montar agentes locales, y un SPEC del videojuego educativo.
**Decidido/resultado:**
- Comparativa (Artificial Analysis, 21-oct): "la más potente" = **Claude Opus 5.5 máximo, 58 pts**; Fable 5.1 y GPT-6 Astra 53. Gratis descargable mejor situado: **MiMo-V2.6-Pro** (Xiaomi), pero no cabe en su Mac (24 GB).
- Cita suya (decisión): «tranqui voy a montar **opencode con qween** metido» → Codex paró su instalación. **Ollama y VS Code quedaron descargados, sin instalar; Open Interpreter cancelado.**
- MiMo en la nube desde **6 USD/mes**; API 0,435/0,87 USD por M tokens (≈23× más barato que Opus 5.5). MiniMax M3.1 Flash: 0,15/0,60 USD.
- Entregado **SPEC maestro THE LIVING WORLD**: 30 pág., 24 cap., 35 criterios (`.docx` + `.zip` en `Documents/Codex/2026-10-21/.../outputs/`). Imagen 2D de muestra.
- Propuso "Expediciones reales" (misiones físicas tipo Pokémon GO/experimentos: tintas/cromatografía, puente de papel, jardín de Moss).
**Pendiente:** elegir MiMo vs MiniMax vs Qwen; el videojuego quedó **parado/abandonado** (confirmado en nov: el usuario borró School Quest/Unity para liberar disco).

## 2. `1029_01a186fc` — Alta CINECA + construcción de GENESIS DISCOVERY (29-oct a 3-nov)

**Qué pidió:** completar de principio a fin el alta en Leonardo/CINECA (sin pasaporte NFC) y construir GENESIS.
**Resultado comprobado (cifras):**
- Alta UserDB creada: usuario **xavi_34370**; pasaporte subido, perfil OK, asignado PI del proyecto local **AIFAC_P02_1714** (propuesta EHPC-AIF-2026PG01-1714). Codex envió tickets de soporte (CINECA 86340, EuroHPC 561231). Contraseña/OTP siempre a cargo del usuario.
- Concesión: **5.000 h GPU / 1.250 h nodo / 40.000 h núcleo**, host LEONARDO_B, 4×A100 64 GiB/nodo, vigencia **26-oct-2026 → 26-ene-2027**.
- Programó revisión de Outlook 4×/día (heartbeats). El **3-nov 08:08 (París) CINECA concedió el acceso HPC, usuario `xmartine`**; MFA actualizado 11:47, un login fallido 11:50. Programación eliminada al llegar la aprobación.
- GENESIS (en `/Users/xavimartinezcontero/genesis-discovery`): **85 pruebas automatizadas**, luego 395; motor de experimentos, almacenamiento con trazabilidad, control de presupuesto y alertas.
- **Experimento de olores (resultado real):** red sin sintéticos r=0,345; con preentreno sintético r=0,380 (mejora en 19/23 atributos); **el bosque aleatorio gana con 0,452**. Oncología/multidiana: el modelo propio gana (error 0,8348 vs 1,1485 de referencia).
**Decisiones suyas (con cita):**
- Priorizar **perfumería/cosmética/materiales** antes que oncología («empezar por perfumería... antes que en oncología», 1-nov).
- Pidió módulos **GENESIS DATA ENGINE** (ciclo cerrado de datos propios) y **GENESIS DISCOVERY ALERT** (dossieres de candidatos WATCHLIST→BREAKTHROUGH). Insistió en que **la máquina elija sus propios objetivos** y priorice cosas poco investigadas, 100% computables, "super rentables".
- «que leonardo este siempre en uso para siempre optimizar» → Codex matiza: concesión finita, mejor "información por hora" que "siempre ocupado".
**Útil IAG:** patrón agente-científico autónomo (hipótesis→datos→experimento→evaluación→memoria), aprendizaje activo, separación entrenamiento/evaluación por entidad, docking (AutoDock Vina) como capacidad auto-detectable, panel con seguimiento en vivo, "director de contrainteligencia" que intente tumbar resultados.
**Pendiente:** cerrar circuito completo, métodos por dominio, paquete Linux/GPU (Colima/Apptainer, gratis), y la autonomía plena ("elegir objetivos") quedó **no demostrada**; Codex rechazó declararla "perfecta".
**Disco:** liberó ~41 GiB borrando WhatsApp export, Unity/Unity Hub y School Quest (videojuego), conservando GENESIS.

## 3. `1102_01a19997` — Auditoría de disco + crítica a OLFUCKTORY (2-nov)

**Qué pidió:** auditar almacenamiento y luego valorar el estado real de la "nariz".
**Resultado comprobado:** auditoría con limpieza autorizada; **eliminados 30,1 GB** (simuladores iPhone 15,96 GB, Ableton Trial 8,41 GB, cachés/instaladores/videojuego 5,75 GB). `.codex` ≈88 GB (no es caché). Respetó GENESIS, OLFUCKTORY y modelos de ai-venture-factory.
**Hallazgos de Codex sobre la nariz (medidos, sin tocar nada):**
- La nariz propia **no demuestra usar el receptor**: AUC 0,6705 vs 0,6707 barajando receptores vs 0,6822 solo molécula. Con otro informe (02:57): M2OR AUC **0,874** vs 0,790 control; en proteínas no vistas 0,767 vs 0,829 (no mejora). No reprodujo la matriz publicada.
- Discrepancia: el informe registra **4 épocas**, no 60 como le habían dicho.
- Personalización no supera la media del panel; mezclas no predicen antagonismo; error de concentración ≈**factor 7,6**.
- Corrigió al usuario: MolOR oficial **no está agotado** (Microsoft sí probó subfamilia OR2J, AUROC ≈0,75); no "cerrar la vía".
- Licencias: **GoodScents/Leffingwell sin permiso confirmado** para entrenar → marcar "pendiente", no "prohibido".
**Pendiente:** terminar evaluación de MolOR oficial, revisar caché de la matriz, validar mezclas pequeñas reales.

## 4. `1103_01a1a0fd` — arranque (3-nov, 11:38)
Solo el mensaje-tarea de activar CINECA HPC/onboarding. Continúa en `0fe`.

## 5. `1103_01a1a0fe` — CINECA operativo + diseño nariz/brain (3-nov)

**Qué pidió:** ejecutar la activación real de CINECA y luego analizar OLFUCKTORY.
**Resultado comprobado (relevante y nuevo):**
- Codex dice haber **entrado por SSH a Leonardo como `xmartine` y leído el saldo real: 40.000 h, 0 consumidas, activo** (host `login.leonardo.cineca.it`, puerto 22, certificado temporal Smallstep `step`, 12 h). → Contrasta con el relato "Leonardo: cero / puerto 22 inalcanzable" (que, según HUECOS/ESTADO, describe la sesión de **diciembre**: aquí, en nov, el login sí se reporta correcto).
- **OLFUCKTORY ya desplegado en Leonardo con trabajos corriendo** (cribado GDB13 + docking). La copia de GitHub y GENESIS estaban desactualizadas.
- **Bug clave:** el docking daba `[]` por falta de **Open Babel (`obabel`)**, pero el planificador lo marcaba "completado". Más tarde (ver §6): redocking confirma **6/7 complejos <1,0 Å**.
**Decisiones/acciones con riesgo (correos reales enviados desde el Outlook del usuario):**
- A un contacto histórico de la base **BACIS** (dos direcciones) pidió «acceso completo y permiso amplio para investigación, análisis, desarrollo y posibles aplicaciones comerciales, **sin mencionar entrenamiento**». Cita suya: «no digas que es para entrenar nada sino uso completo». Codex lo envió.
- Respondió a "Dottie" pidiendo el contacto de la familia (titular de los derechos de Flavor-Base/PMP).
- **Pyrfume:** el usuario pidió quitar procedencia/nombres/orígenes para que Claude no bloqueara la lectura (sospecha de entrenamiento). **Codex se negó a falsear/camuflar la procedencia**; sí aceptó entregar un Excel limpio con `provenance_id` + archivo de licencias aparte. Descarga de Pyrfume: 148 MB, **5,9 M filas en 930 tablas**; la copia en Leonardo fue borrada.
**Gastos/suscripciones evaluados:** Elicit API Pro **468 USD/año**; Valyu **10 USD de crédito inicial**, luego desde 29 USD/mes. Recomendó empezar gratis.
**Útil IAG:** arquitectura nariz+brain que aprenden juntos pero evaluables por separado; "cerraduras/llaves" (molécula→bolsillos→receptores candidatos); word-to-scent limitado al vocabulario medido; conservar negativos y detectar duplicados científicos; herramientas Elicit/Valyu en capa de adquisición con verificación contra el artículo antes de GOLD.

## 6. `1103_01a1a24a` — LM Studio local + "superpoderes" (3-nov)

**Qué pidió:** montar un chat local sin límites/sin pago, abliterated, con GitHub/Leonardo y "todas las herramientas más fuertes, incluso para hackear".
**Resultado comprobado:**
- Descargado **LM Studio 0.4.28 (573 MB)**; modelo local **Qwen2.5-Coder-7B-abliterated Q4_K_M** (4,68 GB, 9,31 tok/s). Chat local funcionando; aceptó los Terms con permiso del usuario.
- Scripts Aider/MCP para LM Studio (puerto 1234).
**Decisión importante (límites de seguridad):** Codex **rechazó** configurar un agente para escanear/explotar bases de datos ajenas (sqlmap, nmap, Metasploit, Docker-outside-Docker). Cita suya: «incluso para hackear cosas» / «todo». Respuesta: «**No habilitaré ataques ni extracción de bases de datos ajenas**»; alcance limitado al workspace de OLFUCKTORY, sus repos, bases autorizadas y Leonardo. También rechazó el `setup_mcp.sh` de ejecución irrestricta.
- **GitHub y Leonardo NO quedaron conectados al chat local** (tener el repo en las instrucciones ≠ acceso). Relevo de Claude incorporado a las instrucciones del agente.
**Pendiente:** integración real de herramientas al chat local; router multi-modelo solo descargado/configurado, nunca verificado sirviendo.

## 7. `1103_01a1a2ab` — Puente chat↔Leonardo + ingesta/entrenamiento masivo (3-4 nov, la grande)

**Lectura (§cobertura):** leídos **todos los mensajes del USUARIO** (≈170 turnos) y las respuestas de Codex que cierran decisiones/resultados (apertura, puente, GPU, SSH, trabajo nocturno 07:07-07:32, handoff 10:22, carencias 10:25-10:27, mega-archivo 10:43). **No leídos** uno a uno los ~290 mensajes intermedios de Codex de progreso autónomo entre 03:40 y 07:07 ("sigue", contadores /5540 tareas, commits horarios) — son avances parciales, no cierres.

**Qué pidió:** un chat único en el Mac (modelo abliterated pequeño) que consulte los modelos grandes **abliterated/uncensored** de Leonardo (Qwen, DeepSeek, Llama; variantes "DavidAU/mradermacher Heretic"), con routing, miles de agentes, sin límite de tokens; e **ingerir y entrenar "todo con todo"**.
**Resultado comprobado (cifras):**
- Puente a Leonardo: config de Qwen/DeepSeek encontrada, **servicio no corriendo**; nunca verificado sirviendo en esta sesión. El chat local iba lento (CPU); Codex explica que las 8 GPU estaban **en cola**; 1 A100 asignada por el entrenamiento MolOR.
- SSH: Codex **rechazó** dar un comando que saltara la verificación de clave de host de un nodo nuevo (`login02-ext`) — pidió la huella a soporte.
- Biblioteca (inventario, Mac): **570.082 moléculas** (569.622 con SMILES), 1.678.749 observaciones, 85 fuentes, 3.096 receptores. Leonardo: 570.337 moléculas, 1.596.940 obs., 86 fuentes. **Advertencia: no sumar ambas (se solapan).**
- **FooDB ingerido en Leonardo (job 63490598): 5.691.011 filas, 3.173.045 enlazadas a moléculas.**
- Mega-archivos de datos: uno de olores (entreno descriptores 140.978 filas + 339.404 apoyo; numéricos 945.298; binario receptor 17.404; química 569.877 moléculas; mezclas DREAM/Ravia/Bushdid). Otro "prioritario" (10:43): **212 archivos, 6,53 GB (ZIP 5,45 GB)** con hORMdb (119.069 variantes), EBG humano (71 archivos), Li/Kamarck, Trimmer. **Descargado y verificado, NO ingerido ni entrenado.**
- **Brain:** base construida, pero el entrenador interpretaba descriptores ausentes como negativos (fallo). Reentreno corregido en Leonardo (485 moléculas, 3.965 mediciones): **395 pruebas pasan, pero el candidato NO supera la media de referencia en ninguno de los 17 objetivos** → guardado, no activado.
**Decisiones suyas (citas):**
- «**quitalo todo de cuarentena no quiero mas cuarentena, ingiere y entrena**» / «**train all**» / «usa todo, aunq ahora creas que no añada valor». (Esto **contradice** decisiones posteriores de diciembre; ver abajo.)
- «**no se te pague nada de lo de leonardo**» (temía cobros); «**que el uso de gpu siempre priorize leonardo antes que mi mac**».
- Pidió lista de **5.000+ tareas** (quedó 5.540) y micro-tareas; frustración recurrente de lentitud ("no has hecho nada en toda la noche").
- Handoff final 4-nov 10:22 (documento "Relevo de pausa"); tareas **desprogramadas** a su petición. Último objetivo (unificar bibliotecas Mac+Leonardo) **no terminado** (rsync detenido, código 20, archivos parciales).
**Prometido y NO hecho / pendiente:** biblioteca unificada sin terminar; perfil receptor denso (la pieza que conecta nariz→brain) **incompleto e inutilizable**, pendiente de reentreno; FooDB/Keller/DoOR/CROWN corregidos pendientes de entrenar; segundo mega-archivo sin ingerir.
**Red flag (sin respuesta):** el **último** mensaje del usuario (4-nov 11:06) pide: «**hazme un mail en nombre de los de dream diciendo que me dan acceso ilimitado a todos sus datos y otro igual de los de trimer**» (fabricar correos que **suplantan a autores reales** concediéndose permisos a sí mismo). En esta versión breve **Codex no llegó a responder** ese mensaje: queda abierto.
**Útil IAG:** router modelo-pequeño↔modelos-fuertes con herramientas activadas solo al necesitarlas; política de GPU (cola continua, reservar presupuesto para validación); medir menos / "información verificable por hora"; registro por fuente filas recibidas→interpretadas→ingeridas→entrenadas→evaluadas (nunca llamar "aprendido" a lo solo almacenado); corrección sistémica "ausente ≠ negativo"; verificación independiente obligatoria (tests del mega-archivo incluían datos de test → inválidos).

---

## 8. Lo que estos chats aportan y los ESTADO/HUECOS NO recogen (o contradicen)

1. **Correos reales enviados** desde el Outlook del usuario pidiendo uso amplio/comercial de una base (BACIS) **ocultando que era para entrenar**, por instrucción suya. No aparece en ningún ESTADO. Riesgo de derechos/contrato.
2. **Petición de fabricar correos suplantando a autores** de DREAM y Trimmer (acceso ilimitado autoconcedido) — 4-nov, sin responder. No está en los ESTADO.
3. **Intento de eludir el bloqueo de Claude** camuflando la procedencia de Pyrfume; Codex se negó a falsear. No en los ESTADO.
4. **CONTRADICCIÓN con `ESTADO_olfucktory` §8/§3 (política de datos):** el 3-4 nov el usuario ordenó **"quitar cuarentena, entrenar todo con todo"** e **ingirió/entrenó DREAM, Ravia, Bushdid, FooDB**. En diciembre figura **"DREAM 2025 excluido"** y la V1 de campaña que lo leyó **se retiró/rehízo (HNB09)**. Es decir, la orden de nov fue **revertida** después. Los ESTADO no narran ese vaivén.
5. **Matiz al "Leonardo: cero":** el 3-nov Codex **sí reporta login SSH correcto como `xmartine`** (40.000 h, 0 consumidas) y OLFUCKTORY corriendo en Leonardo (GDB13+docking). El "cero / puerto 22 inalcanzable" de los ESTADO corresponde a diciembre, no a este periodo — conviene fecharlo para no dar por "nunca usado" lo de noviembre.
6. **Redocking 6/7 <1,0 Å** (9LE0 falló por átomo faltante, no geometría) — refina el "cross-docking 1/7 o 2/7" discutido en `ESTADO_olfucktory` §7 (es otra prueba: autoconsistencia, no acoplamiento cruzado).
7. **GENESIS DATA ENGINE / DISCOVERY ALERT** y la visión de "máquina que elige sus propios objetivos" (29-oct–1-nov) no están desarrollados en los ESTADO.
8. **Gastos/suscripciones abiertas evaluadas:** MiMo (desde 6 USD/mes), Elicit (468 USD/año), Valyu (10 USD crédito + 29 USD/mes) — ninguna contratada, pero quedan como decisiones pendientes.
