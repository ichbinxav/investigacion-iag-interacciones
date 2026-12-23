# ESTADO · «El resto»: todo lo de Codex que no es olfato ni CAMBRA

Agente: resto. Fecha: 23 de diciembre de 2026.

**Qué es este documento.** Reúne lo que los 20 lectores de `/Users/xavimartinezcontero/Documents/Codex`
sacaron sobre: **WeightLab, Interacciones, AQUA, TRACE, Quantum Lab, LM Studio** y **todo proyecto que
no sea olfato (OLFUCKTORY/GENESIS) ni CAMBRA**. Los temas de olfato y CAMBRA los llevan otros dos
agentes y aquí no se tocan, salvo cuando hacen falta para explicar una contradicción.

Fuentes: los 18 `agentes/codex_*/INFORME.md` que existen. **No existen** `codex_nov_c2/INFORME.md`
(su agente se detuvo antes de escribir) ni `agentes/codex_subagentes/` (ídem): la zona 2026-11-07
mitad 2 y la lectura de los registros de subagentes quedan sin cubrir.

Etiquetas de cifras:
- **[demostrado]** = lo he abierto y comprobado yo hoy contra el archivo original.
- **[medido]** = el agente lector lo recalculó sobre los datos; yo no lo he repetido.
- **[comunicado]** = lo dice un documento y nadie lo ha contrastado.

Todo en solo lectura: no he modificado, movido, borrado ni ejecutado nada de `Documents/Codex`,
`~/.codex` ni `~/Desktop`. No he abierto credenciales. Sin red.

---

## 1. El titular: AQUA, TRACE y Quantum Lab no están en Codex; WeightLab e Interacciones **sí**

> **CORREGIDO el 23-dic por el agente de huecos.** El titular original de esta sección decía que
> WeightLab e Interacciones tampoco estaban en Codex. **Es falso.** Ninguna de las 20 zonas declaró la
> carpeta `/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a`
> (**7,0 GB, 5.195 archivos**), que es precisamente la campaña de WeightLab e Interacciones: 32
> carpetas `work/history_sources/WeightLab_*` (WL2–WL21, Órbitas 8–12, WL22 Unified, CPU_4bit,
> Cancelación, MatVec, Investigación 20-dic), `work/received/Interacciones_LXVIII/LXIX/LXX`,
> `outputs/WeightLab_22_UNIFIED/`, `outputs/Interacciones_LXX/` y los informes maestros
> `outputs/Reports/{INFORME_ESTADO.md, status.json, AUDITORIA_HISTORICA.md}` [demostrado, leídos el
> 23-dic]. Cifras y hallazgos en `agentes/HUECOS_CODEX.md` §2.1. Lo que sigue de esta sección vale
> para AQUA, TRACE y Quantum Lab, y para las carpetas de **agosto a 16-dic**.

**Los 18 lectores coinciden, sin una sola excepción: en las carpetas de Codex de agosto al 16 de
diciembre de 2026 no hay nada de WeightLab, del proyecto Interacciones, de AQUA, de TRACE ni de
Quantum Lab.**
Cada zona lo buscó por su cuenta, por nombre y por contenido, y los únicos aciertos fueron casualidades:
sumas de control de `package-lock.json`, la palabra inglesa «trace» en texto corriente, `trace_*` y
`aqua*` dentro de nombres químicos y de columnas, y el README de `ajv-formats` en un `node_modules`.
En la carpeta del 22-dic ocurre lo mismo con esos tres nombres: los 61 aciertos de «AQUA», «TRACE» y
«Quantum» son vocabularios de tokenizador (`ĠAqua`, `Ġtraced`, `ĠQuantum`), `libsystem_trace.dylib` y
un prompt de ejemplo [demostrado].

Comprobación propia que cierra el asunto por el otro lado: **«AQUA», «TRACE» y «Quantum» aparecen
0 veces en `AUDITORIA_WEIGHTLAB.md` y 0 veces en `MATRIZ_INTERACCIONES.md`** del espacio de trabajo
[demostrado]. Es decir, esos tres nombres no están ni en Codex ni en la auditoría de WeightLab: o son
proyectos que viven en otro sitio del disco, o no existen todavía como carpeta.

WeightLab e Interacciones viven en el espacio de trabajo de diciembre
(`…/scratch-2026-12-22-bc9e4d/`: `AUDITORIA_WEIGHTLAB.md`, `MATRIZ_INTERACCIONES.{csv,md,json}`,
`PREREGISTRO_WL27/WL28`, y las carpetas `exl3_05B`, `compensacion_05B`, `votos_cifar10h`…) **y también
en Codex, en `2026-12-22/quiero-que-ejecutes-la-campa-a`** (corrección del 23-dic; antes esta frase
decía «no en Codex»). Tratan cuantización a 4 bits de Qwen2.5-7B, GPTQ/AWQ, perplejidad, y las divisiones de la
matriz son: IA, Imagen y fotónica, Inspección industrial, Sensores y telemetría, Información humana,
Conciliación remota y Fundamentos comunes. Ni olfacción, ni cine, ni fintech.

**Consecuencia práctica:** todo lo que sigue es **NUEVO** respecto a WeightLab/Interacciones. No hay
nada que marcar como «YA ESTÁ» y solo hay **un** punto de contacto real, el de Leonardo (§3).

---

## 2. Cronología de «el resto»

| Fecha | Proyecto | Qué pasó |
|---|---|---|
| 14-jul-2026 (entregado 03-ago) | **Business OS** | Manual de empresa: 4 volúmenes de 18 previstos + 4 presentaciones |
| 03-ago | **Pasaporte → POLYMATH** | Dos versiones del diseño de un juego de cultura general; POLYMATH v2.0 sustituye a Pasaporte |
| 13-ago | **25 investigaciones** | Auditoría comparativa de 25 informes de IA + matriz + documento integrador |
| 09-sep | **Estudio global de países (Base44)** | 141 economías → 60 elegibles → 23 finalistas; Senegal 1.º |
| 09-sep | **Trae 3 / ¿Quién dijo eso? / Promo 2030** | Especificación maestra de tres apps; empezar por Trae 3 en Côte d'Ivoire |
| 09-oct | **Le Palace** | Guion de pódcast en francés, episodio 001, dos versiones |
| 19-oct | **SLEEP ENGINE / SIK3** | El trabajo científico más serio de esta lista: auditoría de Chen 2025, reanálisis propio, SLEEP8→SX-014, docking, dinámica, ADMET |
| 21-oct | **Videojuego / financiación** | Capítulo 24 suelto de un SPEC: ayudas públicas y decisión de montar OpenCode con Qwen |
| 26-oct | **GENESIS DISCOVERY / Leonardo** | Se concede la asignación HPC (válida hasta 26-ene-2027) |
| 28-oct → 30-oct | **Monsieur Vénus** | Dossier y tratamiento V1→V3.3, dos presupuestos y dossier de producción |
| 29-oct | **Dossieres de cine** | Cinco análisis de guiones (Memento, Truman, Sospechosos, 12 hombres, Cadena perpetua) |
| 29-oct | **Biblioteca de guiones** | 436 películas indexadas, 308 guiones descargados |
| 31-oct | **Leonardo** | Capturas del alta y de la solicitud HPC pendiente |
| 02-nov | **Auditoría de almacenamiento del Mac** | 30,1 GB retirados con autorización |
| 03-nov | **LM Studio + OpenHands** | Asistente local montado; puente a Leonardo preparado |
| 16-dic | **PC'UP BOOST 2026** | Reglamento de la incubadora deeptech de la ESPCI Paris–PSL, descargado y verificado |

Hay un salto que conviene ver: **hasta finales de octubre la actividad está muy repartida (cine,
juegos, manuales, sueño, videojuego); a partir del 1 de noviembre todo se concentra en olfato.**
Ninguno de los proyectos de esta lista tiene continuación documentada después del 1 de noviembre,
salvo la infraestructura (LM Studio, Leonardo) y el reglamento BOOST del 16 de diciembre.

---

## 3. El único cruce real con WeightLab: Leonardo (y hay prisa)

Esto es lo más accionable de todo el documento.

`AUDITORIA_WEIGHTLAB.md` §11.5 se titula **«Leonardo: cero»** y dice: certificado SSH válido, DNS
resuelto, **puerto 22 inalcanzable en los cuatro nodos de acceso, cero conexiones, cero trabajos
enviados, cero horas de GPU consumidas**; es un bloqueo de red, no de credenciales.

Pero Codex demuestra que la cuenta sí está viva y **sí se ha usado**:

| Dato | Valor | Etiqueta | Dónde |
|---|---|---|---|
| Proyecto **GENESIS DISCOVERY — AI-Native Scientific Discovery Platform**, AccountID **P02_1714**, código EHPC-AIF-2026PG01-1714, dominio «Computational Chemistry», host LEONARDO_B, **presupuesto 40.000 horas estándar**, validez **26-oct-2026 → 26-ene-2027**, estado **Active**, PI Xavier Martínez Contero | — | **[demostrado]** (abrí la captura) | `/Users/xavimartinezcontero/Documents/Codex/2026-10-29/referenced-chatgpt-conversation-this-is-an-2/outputs/proyecto-leonardo-verificado.png` |
| Cola de Leonardo el 3-nov: job 63441860 PENDING (8 GPU, 24 h, tope 192 GPU-h), 63441802 y 63444278 RUNNING, 435 tareas `docking_massive`, 4×A100 64 GiB por nodo | — | [medido] | `codex_nov_a/INFORME.md` §4 |
| **A 2-dic: 40.000 asignadas, 13.011 consumidas, 26.989 restantes**; historial Slurm desde 25-nov: 27 entradas = 17 COMPLETED, 7 CANCELLED, 3 FAILED | — | **[demostrado]** (abrí el original) | `/Users/xavimartinezcontero/Documents/Codex/2026-12-02/qui/work/leonardo_audit.md`, líneas 18 y 20 |
| El propio archivo avisa: son **unidades de contabilidad local de `saldo`, no horas GPU** | — | [demostrado] | mismo archivo, línea 22 |
| HOME de Leonardo al 97 % (48,24 de 50 G); WORK 947,4 G de 1 T | — | [medido] | mismo archivo |

**Resolución de la aparente contradicción:** no hay contradicción de hecho. `AIFAC_P02_1714` (como lo
llama nov_a) y `P02_1714` de la captura son el mismo proyecto. El «cero» de §11.5 describe **la sesión
de WeightLab de diciembre**, que no pudo abrir el puerto 22 desde este Mac; la cuenta, en cambio, lleva
13.011 unidades consumidas por GENESIS/OLFUCKTORY. Lo que §11.5 prueba es que **el bloqueo no es de la
asignación**. Dato NUEVO para esa auditoría: el presupuesto y la caducidad.

> **CORREGIDO el 23-dic (causa del bloqueo).** Esta sección decía «es un bloqueo de red local». El
> `status.json` del 22-dic en Codex dice otra cosa [demostrado]: **CINECA suspendió el acceso a los
> nodos de login el 18-dic por una vulnerabilidad crítica sin parche**, sin fecha firme de reapertura
> (aviso oficial comprobado, `body_verified: true`), y **el certificado SSH no estaba caducado**: se
> emitió válido de **00:59 a 12:59 del 22-dic** y aun así el puerto 22 agotó el tiempo en los cuatro
> accesos (`ssh_exit_code: 255`, `mfa_challenge_reached: false`). Lo que sigue pendiente del titular es
> la **autenticación EuroHPC/MyAccessID** (autorización concedida, proveedor Google confirmado, sin
> opción genérica en MyAccessID), no el MFA. **Renovar el certificado no desbloquea nada mientras
> CINECA no reabra**, y el plazo del 26-ene-2027 sigue corriendo.

**Lo urgente:** la validez termina el **26 de enero de 2027**. Desde hoy quedan **34 días** y 26.989
unidades sin gastar. Además, en diciembre la autenticación CINECA del Mac figura **caducada** y el
cliente rechazó el Device Authorization Grant [medido, `codex_dic_a1`], lo que bloquea tanto a
WeightLab como a los seis trabajos pendientes de olfato.

---

## 4. SLEEP ENGINE / SIK3: el trabajo científico más serio de esta lista

Carpeta: `/Users/xavimartinezcontero/Documents/Codex/2026-10-19/referenced-chatgpt-conversation-this-is-an-2/`
(2.425 archivos únicos, 672 MB) y `/Users/xavimartinezcontero/Documents/Codex/2026-10-19/investiga-si-podemos-dise-ar-desde-2/`.

Objetivo declarado como hipótesis: dormir 4–6 h con equivalencia funcional a ~8 h. Dianas priorizadas:
Proceso S, SIK3, NPSR1, DEC2/BHLHE41, ADRB1, GRM1. **Gasto externo en esta fase: 0 €.**

### Lo que se sostiene

| Resultado | Etiqueta | Ruta |
|---|---|---|
| Reanálisis fosfoproteómico propio y reproducible: **11.696 sitios**, 2.207 con p<0,05 nominal, **782** además con cambio >1,5×, **80 con q(BH)<0,05** y **38** con q+FC; sensibilidad Welch-log2 deja **10 y 4**. Error de BH frente a SciPy 3,2×10⁻¹⁴ | [medido, verificado por el lector contra el CSV y `summary.json`] | `…/work/reproduction_check/SIK3_reproducible/phosphoproteomics/results/` |
| 4.040 de 11.696 sitios tienen algún cero (tratados como no observados) | [medido] | mismo `summary.json` |
| Auditoría del péptido de la variante: 19 filas de SIK3, 7 péptidos únicos, 12 posiciones y **0 filas del péptido mutante `IQPSSPPPYHPSNHLFR`** → **S779 no se puede comparar entre genotipos** | [medido] | `…/results/SIK3_peptide_audit.json` |
| Comparación 3D de cuatro cocristales: resoluciones 2,725/2,838/2,416/1,900 Å, RMSD Cα 1,245/1,166/1,057/0 Å, 18–21 residuos a ≤4 Å, Gly147 +0,954 Å y Gly148 +1,929 Å, con verificación independiente SciPy/KDTree | [medido, paquete reproducible con hashes] | `…/outputs/SIK3_comparacion_3D_y_prioridad.pdf` |
| Cruce con farmacología: N783Y **no se parece** a la inhibición pan-SIK aguda (HG-9-91-01): ρ Spearman **0,014 y 0,015** sobre 1.370 y 1.232 sitios, ~49–51 % del mismo signo, 0 sitios con q<0,05 en ambos | [medido] | `…/outputs/SIK3_WT_219_frente_N783Y.pdf` |
| Control T221E recalculado: **41,99 %** de la actividad WT (40,73/47,10/38,14) | [medido] | mismo PDF |
| Cribado SLEEP8: 24 estructuras propuestas, 5 a docking + 3 controles, semilla 783, cajas 26 Å; afinidades **219 −10,06**, MRIA9 −10,24, S8-07 −9,935 kcal/mol en 8R4O | [medido, logs de Vina] | `…/investiga-si-podemos-dise-ar-desde-2/sik3_analysis/*_8R4O_783.log` |
| Dinámica molecular: 3 réplicas × 100 ps (0,60 ns de producción, 1,02 ns integrados); RMSD mediano 0,70–0,77 Å (219) y 0,84–1,14 Å (SX-014); contacto Lys95 95/96/98 % vs 90/98/89 % | [medido] | `…/outputs/SIK3_SX014_vs_219_simulaciones_3.0.pdf` |
| Hipótesis nueva y falsable: N783Y convierte PPPN en PPPY y **el recuento de motivos PPxY pasa de 2 a 3** | [demostrado por cálculo de secuencia, según el informe] | `…/outputs/SIK3_N783Y_mecanismo_controles_ADMET_5.0.pdf` |
| Confianza estructural: **pLDDT 35,41 en N735**, toda la ventana 720–750 por debajo de 50, frente a 94,52 de media en el dominio quinasa | [comunicado, cálculo del proyecto sobre el modelo público] | mismo PDF |

### Lo desfavorable

1. **La pregunta central sigue abierta.** El dominio simulado (residuos 62–384) **no contiene la
   variante N783Y**; ninguna simulación la incluye.
2. **SX-014 no existe físicamente**: no hay lote, ni medida de inhibición. Es una molécula propuesta.
3. **Los dos métodos ADMET se contradicen** en barrera hematoencefálica (BBB ADMET-AI 0,558/0,510
   frente a RF 0,740/0,890) y no confirman la mejora de hERG. Veredicto escrito: HOLD.
4. **Los compuestos están fuera del dominio de aplicación** de los modelos: Tanimoto 0,21–0,25 con
   los vecinos más próximos.
5. **La estadística publicada por Chen se desinfla al corregir**: de 782 sitios «alterados» a 38 con
   BH+1,5× y a 4 con Welch-log2.
6. **El fenotipo no es el objetivo**: dormir 31,8 min menos al día con más delta NREM relativo no
   demuestra menos necesidad de sueño. Es el NO-GO que repiten los nueve informes.
7. **MM/GBSA y energía libre (RBFE) quedaron aplazadas**; los cuatro controles de dinámica estaban
   «en curso» al cerrar el documento 5.0 y **ese resultado no está en la carpeta**.
8. La portadora humana es **una sola** persona (mujer >70 años, autorreporte ~3 h, actigrafía 6,3 h).

**Decisión que tomaron y que sigue vigente:** GO a una fase mecanística barata; **NO-GO** a afirmar
que una molécula reproduce N783Y, reduce la necesidad fisiológica de dormir o es segura.

**Lo mejor de aquí para cualquier otro proyecto** es el método: separar observado/simulado/predicho,
fijar hipótesis y comparadores antes de medir, y publicar el negativo con el mismo detalle que el
positivo. Es exactamente la disciplina que WeightLab aplica con sus controles triviales.

---

## 5. Monsieur Vénus (largometraje): las versiones y cuál manda

Es el proyecto con más versiones encadenadas y donde más fácil es equivocarse de documento.

### 5.1 Contradicción de presupuesto — resuelta abriendo los tres originales

| | Dossier V3 (28-oct) | 1.er presupuesto (29-oct) | **2.º presupuesto (30-oct)** |
|---|---|---|---|
| Ruta | `2026-10-28/…this-is-an/work/v3/produccion.txt` | `2026-10-29/…this-is-an/outputs/produccion_monsieur_venus/Monsieur_Venus_desglose_y_presupuesto.xlsx` | `2026-10-29/…this-is-an-5/outputs/produccion_monsieur_venus/MONSIEUR_VENUS_Presupuesto_y_plan.xlsx` |
| Coste base | — | **5.723.198 €** | **3.987.143,25 €** |
| Contingencia 10 % | — | 572.319,80 € | 398.714,325 € |
| **Total** | «4,5–5 M€, modelo central 5 M€» | **6.295.517,80 €** | **4.385.857,575 €** |
| Jornadas | 36 | **48** (46 principales + 2) | **42 + 2 de reserva** |
| Geografía | Francia | Francia, base regional (Hauts-de-France / periferia Î-d-F) | **Coproducción: FR 51 %, BE 20 %, LU 15 %, ES 14 %**; rodaje BE 25 d, LU 13 d, París 4 d |

Todo esto lo he verificado hoy abriendo las dos hojas [demostrado]. **La buena es la del 30 de
octubre**: lo dice en su propia cabecera («Base de trabajo 30 octubre 2026»), es la más reciente, la
única que cuadra con el techo de 5 M€ que el usuario fijó (deja 614.142 € de margen) y la única con
estructura de financiación. Los **1.909.660 €** de diferencia no son un error de cálculo: son un
**cambio de plan**, de rodar en Francia a una coproducción a cuatro con rodaje en Bélgica y Luxemburgo.
El primer presupuesto se pasaba 1.295.518 € del techo y por eso se rehízo.

Otras cifras del documento vigente [demostrado]: fuentes de financiación objetivo 4.001.327,99 €,
**financiación adicional sin asignar 384.529,58 €**, **financiación confirmada 0 €**, pico de puente
condicionado 1.384.768,92 €, interés orientativo del flujo 57.377,82 €, Les Bains 47.500 €,
Tax Shelter neto provisional 38 %, tipo de préstamo puente hipotético 9 %.

### 5.2 Contradicción de época 1995 / 1996 — resuelta, y el informe de octubre se queda corto

El lector de octubre (`codex_oct_c`) marcó una «incoherencia de época»: V1 y V2 sitúan la acción en
**1996**, V3 la traslada a **1995**, y las notas de música siguen tituladas «París 1996».

He abierto los tres documentos maestros de 29-oct [demostrado]:

| Documento | Menciones «1995» | Menciones «1996» |
|---|---|---|
| `Monsieur_Venus_Maestro_V3_1_corregido.docx` | 58 | 31 |
| `Monsieur_Venus_Maestro_V3_2.docx` | 56 | 30 |
| **`Monsieur_Venus_Maestro_V3_3.docx`** | 55 | 30 |

Y he leído en qué contexto aparece ese 1996. **No es un resto sin limpiar: es trama.** El documento
dice literalmente «París, de marzo a diciembre de 1995. Tu V3 dice expresamente que no hay salto a
1996», registra como **resuelto** que «no hay epílogo en 1996», y los 30 usos restantes son el
catálogo de Nueva York que anuncia **cinco proyectos para 1996** sobre Jacques, que es justo el
detonante dramático de que se marche.

**Conclusión, corrigiendo el informe de octubre:** la época está cerrada en **1995** desde V3.1 y la
incoherencia **ya no existe en los documentos vigentes**. Lo único desactualizado es la cabecera de
`2026-10-28/…/work/music_fashion_rights.md`, que sigue diciendo «Monsieur Vénus, París 1996» y
contiene 13 menciones de 1996 frente a 12 de 1995 [demostrado]. Es una nota de trabajo, no un
entregable, pero induce a error a quien la lea sola.

### 5.3 Lo que no cuadra todavía

- El dossier V3 habla de **44 secuencias y 120 min**; la hoja del 30-oct dice **«secuencias cubiertas:
  37»** y **«duración acumulada orientativa: 136,517 minutos»** [demostrado]. Nadie ha reconciliado
  esas dos cuentas, y la base narrativa que declara el primer presupuesto es «V3.3 + restituciones V3,
  **88 escenas**».
- La **edición de 1884 de Rachilde nunca se cotejó** (solo la Brossier de 1889, con 12 pasajes
  verificados y traducción propia). Sin ese cotejo no se puede sostener que la adaptación sea «más fiel».
- **Nada está negociado**: 0 € confirmados, sin productora, reparto deseado sin contactar
  (Lily-Rose Depp, Benjamin Voisin, Amanda Lear, Julien de Saint Jean), 10 títulos musicales
  candidatos y **ninguna licencia conseguida**.

---

## 6. Cine: biblioteca de guiones y dossieres

### 6.1 Biblioteca de guiones (29-oct) — la entrega más limpia de todo Codex

Ruta: `/Users/xavimartinezcontero/Documents/Codex/2026-10-29/referenced-chatgpt-conversation-this-is-an-4/outputs/biblioteca_guiones/`.
La leyeron dos agentes (mitad 1 y mitad 2) y sus cifras coinciden.

| Dato | Valor | Etiqueta |
|---|---|---|
| Películas en el índice | **436** | [medido] |
| Guiones descargados | **308** (252 PDF, 46 HTML, 10 TXT) | [medido] |
| Sin archivo | 128 (97 no localizados, 28 edición/archivo, 3 permiso sin verificar) | [medido] |
| Tamaño y SHA-256 frente al manifiesto | **308 de 308 coinciden**, 0 repetidos | [medido] |
| Páginas PDF | **29.982**, coincide PDF a PDF en 252 de 252 | [medido] |
| **El archivo corresponde a la película indicada** | **308 de 308** (261 por el título, 20 por portada, 27 por escaneo) | [medido, mitad 2] |
| Cobertura por época | <1970: 30/74 · 1970-99: 79/119 · 2000-19: 82/120 · ≥2020: 117/123 | [medido] |
| Área peor cubierta | Autor europeo: **13 de 45** | [medido] |
| De las 15 películas prioritarias | **solo 1 tiene guion** (Dangerous Liaisons) | [medido] |

**Contradicción entre las dos mitades, resuelta:** la mitad 1 cuenta **27** PDF sin texto útil; la
mitad 2 cuenta **28**. Vale el 28: la mitad 2 añade *Challengers* (F301), que extrae muchos
caracteres pero son símbolos ilegibles, así que el umbral «menos de 200 caracteres por página» de la
mitad 1 no lo detecta. Criterio correcto = «¿se puede buscar texto?», no «¿hay bytes?».

Defectos reales encontrados: **The Long Goodbye (F172) está incompleto** («Missing page 21», el PDF
salta de la 20 a la 22) y el índice no lo avisa, además de fechar el borrador en 1982 cuando la
portada dice **1972**. Tres títulos (L'Avventura F113, Viridiana F138, La pasión de Juana de Arco
F149) son **traducciones inglesas firmadas**, no el texto original, y la columna «Versión» no lo dice.
The Passenger (F117) es un libro publicado escaneado entero. Casablanca (F003) empieza con ficha de la
película estrenada: no es documento de producción.

Disco: los 10 ZIP ocupan 2,25 GB; los 9 que no son el final suman **1,88 GB** y, comparados por
huella, **no contienen ningún guion que falte en la carpeta final** [medido]. Son el borrado más
seguro disponible en todo este inventario.

### 6.2 Cinco dossieres de guion (29-oct)

Están **dentro del repositorio de BRAIN**, donde es fácil perderlos:
`/Users/xavimartinezcontero/Documents/Codex/2026-10-08/referenced-chatgpt-conversation-this-is-an/work/cambra-brain/`.

| Película | Estado |
|---|---|
| Memento | **Completo**, 11 apartados; el último da **12 principios para un thriller social en París, 1995** |
| Cadena perpetua | Cortado en «END CHUNK 3» |
| El show de Truman | Llega al apartado 9 |
| Sospechosos habituales | Cortado en «PART2» |
| Doce hombres sin piedad | Cortado en «NEXT» |

Los 12 principios de Memento apuntan al mismo proyecto que Monsieur Vénus (París, 1995). **Son
material de un guion propio guardado dentro del código de otro proyecto.** Cuatro de cinco sin terminar.

### 6.3 Le Palace (pódcast, 09-oct)

Carpeta `/Users/xavimartinezcontero/Documents/Codex/2026-10-09/referenced-chatgpt-conversation-this-is-an/`.

- **Versión vigente: `outputs/Le_Palace_guion_oral_FR.docx`** (9-oct, 07:09): 16 capítulos,
  **19.626 palabras**, **95 fuentes**, duración calculada 2 h 11 – 2 h 31 (2 h 15 a 145 palabras/min)
  [medido por los dos lectores, que coinciden].
- Versión anterior: `Le_Palace_episode_complet_FR.docx`, 21.449 palabras, idéntica por SHA-256 a
  `work/Le_Palace_version_precedente.docx`.
- **Lo mejor del trabajo**: cada fuente lleva escrito su «apoyo» y su «límite», y los relatos sensibles
  se atribuyen a quien los cuenta. Es un patrón reutilizable en cualquier proyecto.
- Reservas del propio documento: la fecha de apertura es discutida (1 o 10 de marzo), las cifras de
  asistencia son publicidad del local, no se afirma la causa de la muerte de Emaer, varios libros y
  artículos de pago se consultaron solo por ficha.
- **No consta grabación.** `work/research/` está vacía. La duración es un cálculo, no una medición.

---

## 7. Negocio, juegos y método

### 7.1 Business OS (03-ago)
`/Users/xavimartinezcontero/Documents/Codex/2026-08-03/business-operating-system-methodology/outputs`.
Manual para dirigir una empresa por país. **Entregados 4 volúmenes (00–03) de los 18 previstos (00–17)**
y 4 presentaciones [medido]. La empresa de ejemplo, **LUMEN Paris, y todas sus cifras (210 M€,
27,4 M€) son ficticias** y no valen como prueba [demostrado por lectura]. Lo reutilizable es el método:
construir el año sumando bloques con dueño, prueba y fecha, y lanzar en 8 fases.

### 7.2 Pasaporte → POLYMATH (03-ago)
`/Users/xavimartinezcontero/Documents/Codex/2026-08-03/global-culture-game-design/outputs/`
(`POLYMATH_GDD.pdf`, `pasaporte_gdd.html`). POLYMATH v2.0 **sustituye** a Pasaporte: cambia 195 países
por categorías/temas/subtemas, el Pasaporte por un Mapa de Maestría, mantiene el rival asíncrono y
exige que las preguntas salgan de hechos con fuente (7 agentes de IA + revisión humana). **Es solo
diseño: sin prototipo, sin pruebas con jugadores.** Su propio plan ordena probar primero con 15–20
personas y preguntas hechas a mano, **sin IA** — consejo que conviene no saltarse.

### 7.3 Las 25 investigaciones (13-ago)
`/Users/xavimartinezcontero/Documents/Codex/2026-08-13/yaml-entrega-1-resumen-ejecutivo-2/`.
25 informes de IA sobre investigación avanzada, con auditoría comparativa (.docx), matriz (.xlsx) y un
documento integrador. Resultado: **16 aportaciones recomendadas** (9 prioritarias, 6 medias, 1 baja);
mejor puntuadas R9 4,76, R13 4,75, R17 4,65 — son notas de criterio, no medidas [comunicado].

Lo malo: **14 de los 25 informes no contienen ninguna dirección web** y por tanto no se pueden
comprobar [medido]; **R19 se apoyaba en un artículo retirado** el 24-sep-2024 (Protzko y otros)
[comunicado]. Y un aviso importante: **el documento integrador interpreta «Cambra» como la Cambra de
Comerç de Barcelona** y lo declara supuesto de trabajo. Es, con casi total seguridad, una confusión
con la empresa del usuario: **ese documento no se debe reutilizar sin aclararlo**.

### 7.4 Estudio global de países y tres apps (09-sep)
`/Users/xavimartinezcontero/Documents/Codex/2026-09-09/quiero-que-hagas-un-estudio-muy/`.
Dos recomendaciones distintas hechas para Base44 **el mismo mes y sin reconciliar**:

| Documento | Recomienda |
|---|---|
| `outputs/Estudio_global_fintech_SaaS_Base44_2026.docx` | **Senegal primero** (80,7/100), con «sala de resultados» para la diáspora; presupuesto de 90 días 4.000–15.500 € |
| `outputs/especificacion_maestra_tres_apps.docx` | **Trae 3 en Côte d'Ivoire**, después ¿Quién dijo eso? y Promo 2030 |

Partida: 141 economías → 60 elegibles → 23 finalistas [comunicado]. **Las puntuaciones son de
elaboración propia.** No hay entrevistas, ni pilotos, ni pagos, ni continuación en septiembre. La
propia especificación aconseja **no automatizar hasta tener dos agencias que paguen**.

### 7.5 Videojuego y financiación (21-oct)
`/Users/xavimartinezcontero/Documents/Codex/2026-10-21/referenced-chatgpt-conversation-this-is-an/work/contexto-financiacion.md`
(2,4 KB): es el **capítulo 24 de un SPEC cuyo resto no está en el disco**. Lista ayudas (CNC FAJV,
Bpifrance, CDTI NEOTEC, ENISA, ACCIÓ, Europa Creativa MEDIA, EIC) y deja escrito que **no se
verificaron convocatorias, importes, plazos ni elegibilidad**, y que ninguna cifra es presupuesto
aprobado. Decisión de esa fecha: **montar OpenCode con Qwen**; MiMo y MiniMax quedaron sin elegir;
sociedad española o francesa, abierto. En la misma carpeta hay **324 MB de un instalador de VSCode**.

### 7.6 PC'UP BOOST 2026 (16-dic)
`/Users/xavimartinezcontero/Documents/Codex/2026-12-16/que/outputs/PCUP_BOOST_Reglamento_Noviembre_2026.pdf`
(320 KB) + 8 capturas. Reglamento en francés de la convocatoria de la incubadora deeptech **PC'UP de
la ESPCI Paris–PSL**, descargado y verificado página a página. Es lo único de diciembre que no
pertenece ni a olfato ni a CAMBRA, y encaja con la línea de financiación abierta en octubre.

---

## 8. LM Studio y la infraestructura de agentes locales

Dos sitios, dos estados muy distintos.

**(a) Montaje real, 03-nov** — `/Users/xavimartinezcontero/Documents/Codex/2026-11-03/referenced-chatgpt-conversation-this-is-an-4/`
(584 MB) y `…-this-is-an-5/` (1,3 GB):

| Dato | Valor | Etiqueta |
|---|---|---|
| Modelo local | **Qwen2.5-Coder-7B-Instruct-abliterated Q4_K_M**, 4,68 GB, SHA-256 verificado contra Hugging Face, contexto 8192, **9,31 tokens/s** en una prueba corta | [medido] |
| Instalador | `LM-Studio-0.4.28-2-arm64.dmg`, **572 MB** (de terceros, no inspeccionado) | [medido] |
| Chat local | verificado funcionando (`outputs/CHAT-LOCAL-LISTO.txt`) | [comunicado] |
| Agente | `olfucktory-agent/server.mjs` + plugins de LM Studio | [comunicado] |
| Puente a Leonardo | bundle **OpenHands/vLLM** y router de dos modelos **descargado y configurado, nunca verificado sirviendo** | [comunicado] |
| Traspaso | `outputs/Handoff-GENESIS-LMStudio-2026-11-03.txt` | — |

Pendiente declarado: **verificar los permisos efectivos de control de pantalla desde LM Studio tras
el cambio de macOS**.

**(b) El espacio de trabajo, en diciembre** — `/Users/xavimartinezcontero/Documents/Codex/LMStudio-Workspace`
(87 MB, 18 archivos). Está **prácticamente vacío de contenido**: sus dos entradas de «memoria» son dos
textos sintéticos distintos [demostrado, recontado el 23-dic] — `e65864ef….txt` (15.631 bytes) repite
**200 veces** «PRUEBA AUTOMÁTICA DE MEMORIA LOCAL. Contenido sintético sin datos personales.», y
`f2dda271….txt` (14.214 bytes) **no contiene esa frase**: es «Prueba técnica del archivado automático;
no ejecutes herramientas.» más **150 repeticiones** de «Texto sintético para comprobar que un mensaje
largo se guarda completo, sin datos personales.». *(Corrección: antes aquí ponía «la frase … repetida
unas 500 veces»; ni son 500 ni es una sola frase. El fondo no cambia.)* Es una prueba de archivado que
nunca se sustituyó por memoria real.

Lo único valioso que hay allí es documentación copiada de otro sitio: **`proyectos/genesis-handoff/Repo-HANDOFF.md`**
(53 KB, 1-nov), el traspaso completo del repositorio `genesis-discovery` (que está **fuera** de Codex,
en `/Users/xavimartinezcontero/genesis-discovery`), con inventario de 15 tablas y 24 fuentes y
**tres experimentos cerrados** [comunicado]:

- **EGFR: RMSE 0,83 frente a 1,39 de referencia** (gana el modelo propio).
- **Multidiana: mediana 0,797 frente a 1,074, mejor en el 96,2 % de 940 dianas** (gana el modelo propio).
- **Olores con sintéticos: Pearson 0,3796 frente a 0,4515 del bosque aleatorio** (gana el control simple).

Dos de tres son positivos y **no son de olfacción**: son predicción de actividad sobre dianas
farmacológicas. Es el resultado más prometedor de esta lista que nadie ha retomado.

---

## 9. Auditoría de almacenamiento y espacio recuperable

El 2-nov se hizo una auditoría de disco con limpieza autorizada
(`/Users/xavimartinezcontero/Documents/Codex/2026-11-02/referenced-chatgpt-conversation-this-is-an/outputs/`):
**30,1 GB retirados** (30,074 de borrados completos + 0,047 de caché npm); libre de 11,090 a 39,581 GB,
neto medido 28,491 GB [medido, verificado byte a byte por el lector]. Reparto inicial: `.codex`
87,976 GB, conjunto Codex 112,840 GB en 8 raíces, `genesis-discovery` 23,231 GB, 131,466 GB del volumen
sin conciliar. Protegidos: 8 modelos GGUF (35,888 GB), sesiones de Codex (16,267 GB),
`thread_history_1.sqlite` (3,557 GB).

**Hoy el disco vuelve a estar al límite: 644 MiB libres** (medido por mí hoy). Candidatos de esta zona,
todos verificados como redundantes por quien los contó, y **ninguno borrado**:

| Qué | Ruta | Tamaño |
|---|---|---|
| 9 ZIP antiguos de la biblioteca de guiones (ningún guion exclusivo) | `2026-10-29/…-an-4/outputs/*.zip` | **1,88 GB** |
| Instalador de VSCode | `2026-10-21/…/work/downloads/VSCode-darwin-arm64.zip` | **324 MB** |
| `TableS2.xlsx` de Wang 2018 (artículo de terceros) | `2026-10-19/…-an-2/work/wt_n783y_compare/wang/data/` | 148 MB |
| Renders intermedios duplicados por SHA (CAMBRA + Monsieur Vénus) | `2026-10-18/…/work/render*`, `2026-10-28/…/work/render*` | 118 MB |
| `pnas…sd02.xlsx` repetido 4 veces (3 copias sobran) | varias bajo `2026-10-19/…-an-2/work/` | 78 MB |
| `vendor/` (numpy, matplotlib… copiados dentro del proyecto) | `2026-10-19/…-an-2/work/structure_analysis/vendor/` | ~60 MB |
| Instalador de LM Studio | `2026-11-03/…-an-4/outputs/LM-Studio-0.4.28-2-arm64.dmg` | 572 MB |

Total aproximado recuperable **sin perder una línea de trabajo propio: ~3,1 GB**. Requiere decisión del
titular; nadie ha borrado nada.

---

## 10. Resultados desfavorables, reunidos

1. **De todos los proyectos de esta lista, ninguno tiene un usuario, un cliente, un euro cobrado ni un
   experimento físico.** Sin excepción.
2. SIK3: el dominio simulado no contiene la variante; SX-014 no tiene lote; los ADMET se contradicen;
   la estadística del artículo base se cae de 782 a 38 sitios al corregir; el fenotipo no es el objetivo.
3. Monsieur Vénus: **0 € confirmados**, 384.529,58 € sin fuente asignada, sin productora, sin licencias
   musicales, sin reparto contactado, y la edición original de 1884 nunca cotejada.
4. Biblioteca de guiones: 128 películas sin archivo, **14 de las 15 prioritarias**, 28 PDF no
   buscables, un guion incompleto sin avisar y **sin autorización individual documentada** (vale para
   estudio, no para redistribuir).
5. Cuatro de los cinco dossieres de cine están **cortados a mitad**, y están guardados dentro del
   código de otro proyecto.
6. Business OS: **4 volúmenes de 18**, con empresa y cifras ficticias.
7. POLYMATH: solo diseño, cero prototipo, cero jugadores.
8. 25 investigaciones: 14 de 25 sin enlaces comprobables, una apoyada en un artículo retirado, y el
   documento integrador habla de otra «Cambra».
9. Estudio de países y tres apps: **dos recomendaciones incompatibles el mismo mes**, puntuaciones de
   elaboración propia, sin una sola entrevista.
10. Videojuego: un capítulo suelto; el SPEC que lo contiene **no está en el disco**.
11. LM Studio: la memoria del asistente son dos textos de prueba sintéticos (200 y 150 repeticiones,
    corregido el 23-dic); OpenHands/vLLM
    **nunca se verificó sirviendo**.
12. Leonardo: **26.989 unidades sin gastar y 34 días de validez**, con la autenticación caducada.
13. Hay **~3,1 GB de basura verificada** en estas carpetas y el disco con 644 MiB libres.
14. La mitad 2 de la zona 2026-11-07 y los registros de subagentes **no se leyeron**: dos agentes se
    detuvieron antes de escribir su informe.

---

## 11. Contradicciones entre versiones y cuál es la buena

| Contradicción | Dónde | Veredicto |
|---|---|---|
| Presupuesto de Monsieur Vénus: 4,5–5 M€ (dossier 28-oct) vs **6.295.517,80 €** (29-oct) vs **4.385.857,58 €** (30-oct) | las tres rutas de §5.1 | **Vale la del 30-oct**, `…-an-5/…/MONSIEUR_VENUS_Presupuesto_y_plan.xlsx`: es la más reciente, lo declara en su cabecera, cumple el techo de 5 M€ y es la única con estructura de coproducción. La diferencia es un cambio de plan, no un error [demostrado] |
| Época de Monsieur Vénus: 1996 (V1/V2) vs 1995 (V3) | `work/dossier.txt`, `work/v2/`, `work/v3/`, `Maestro_V3_*.docx` | **Vale 1995**, cerrado desde V3.1. Los 30 «1996» de V3.3 son trama (catálogo de Nueva York), no un resto sin limpiar: el propio texto declara resuelto «no hay epílogo en 1996». **Solo está desactualizada la cabecera de `2026-10-28/…/work/music_fashion_rights.md`** [demostrado] |
| Jornadas de rodaje: 36 (dossier) vs 48 (1.er presupuesto) vs 42+2 (2.º) | ídem | **42 + 2 de reserva** (25 BE + 13 LU + 4 FR) [demostrado] |
| Unidades del guion: 44 secuencias / 120 min vs 37 secuencias / 136,5 min vs 88 escenas | dossier V3 vs hoja 30-oct vs hoja 29-oct | **Sin resolver.** Son tres cuentas distintas de la misma película y nadie las ha reconciliado. Pendiente real |
| PDF no buscables de la biblioteca: **27** vs **28** | `codex_oct29_4a` vs `codex_oct29_4b` | **28.** La mitad 2 añade *Challengers* (F301): extrae muchos caracteres pero son símbolos. El criterio bueno es «¿se puede buscar?», no «¿hay bytes?» |
| The Long Goodbye (F172): borrador «march 7, 1982» (índice) vs 1972 (portada) | `Indice_maestro.csv` | **1972**, lo que dice la portada. El índice está mal y además no avisa de que falta la página 21 |
| Le Palace: 21.449 palabras / 2 h 23–2 h 45 vs 19.626 / 2 h 11–2 h 31 | las dos .docx de `R9/outputs/` | **Vale `Le_Palace_guion_oral_FR.docx`** (la oral, posterior): 19.626 palabras, 16 capítulos, 95 fuentes |
| Leonardo: «cero conexiones, cero horas» (WeightLab §11.5) vs proyecto activo con 13.011 unidades consumidas | `AUDITORIA_WEIGHTLAB.md` vs `2026-12-02/qui/work/leonardo_audit.md` | **Ambos son ciertos.** §11.5 describe el bloqueo de red de la sesión de WeightLab; la cuenta sí se ha usado desde GENESIS. `AIFAC_P02_1714` = `P02_1714` = GENESIS DISCOVERY [demostrado] |
| Base44: empezar por Senegal vs empezar por Trae 3 en Côte d'Ivoire | los dos .docx del 09-sep | ~~Sin resolver.~~ **Lo resolvió él (corregido 23-12, conversaciones):** el **9-sep a las 23:49**, tras preguntar «PERO REALMENTE CREES QE SE USARIAN?» y aparecer cuatro competidores, descartó la idea de Senegal y pidió **hacer las tres apps**: «me gustan las tres podriamos hacer las tres no?» (verificado en `codex_breve/0909_01a087cf…`). La especificación de las tres es posterior. Sigue sin haber nada construido ni probado con personas |
| Acoplamiento cruzado: 1 de 7 (`ESTADO.md`) vs 2/7 (handoff de LM Studio) | `olfucktory/ESTADO.md` vs `LMStudio-Workspace/…/Claude-HANDOFF_PAUSA_2026-11-03.md` | **Vale 1 de 7**: es donde está el fichero de resultados; el handoff se declara a sí mismo «no reproducido aquí» |

---

## 12. Decisiones ya tomadas (no hay que volver a discutirlas)

| Decisión | Fecha | Dónde consta |
|---|---|---|
| **SIK3: GO** a una fase mecanística barata; **NO-GO** a afirmar que una molécula reproduce N783Y, reduce la necesidad de dormir o es segura | 19-oct | los nueve PDF de `2026-10-19/…-an-2/outputs/` |
| SX-014 queda en **HOLD**: sin ventaja ADMET demostrada | 19-oct | `SIK3_N783Y_mecanismo_controles_ADMET_5.0.pdf` |
| **POLYMATH v2.0 sustituye a Pasaporte**; probar antes con 15–20 personas y preguntas a mano, sin IA | 03-ago | `POLYMATH_GDD.pdf` |
| **Montar OpenCode con Qwen**; MiMo y MiniMax descartados de momento | 21-oct | `contexto-financiacion.md` |
| Monsieur Vénus: **techo de 5 M€ fijado por el usuario**; se rehace el presupuesto para respetarlo, pasando a coproducción FR/BE/LU/ES | 30-oct | `MONSIEUR_VENUS_Presupuesto_y_plan.xlsx`, hoja Hipotesis |
| Monsieur Vénus: **la acción transcurre de marzo a diciembre de 1995; no hay epílogo en 1996; la efigie nunca es pública** | 29-oct | `Monsieur_Venus_Maestro_V3_3.docx` |
| ~~Le Palace: **la versión oral es la buena**~~ → **es la última entregada, no aprobada por él** **(corregido 23-12, conversaciones)**: la conversación del 9-oct acaba con la entrega y **el usuario no llega a decir si le sirve** (verificado en `codex_breve/1009_01a11ed8…`). Lo que sí decidió: rechazar la V1 («esta muy GPT no puede ser nada GPT») y que Dalí se reserva para otro episodio, que lo hará él | 09-oct | `R9/outputs/` |
| Biblioteca de guiones: material **para estudio, no para redistribuir** | 29-oct | `LEEME.txt` |
| **30,1 GB borrados con autorización expresa** el 2-nov; 8 modelos GGUF y las sesiones de Codex quedan protegidos | 02-nov | `registro-limpieza.json` |
| No se automatizan las tres apps **hasta tener dos agencias que paguen** | 09-sep | `especificacion_maestra_tres_apps.docx` |

---

## 13. Pendiente

**Bloqueante por fecha**
- Renovar la autenticación CINECA (2FA) y decidir qué se corre en Leonardo antes del **26-ene-2027**:
  26.989 unidades de 40.000 sin gastar.
- **El puerto 22 está cerrado en origen, no aquí** (corregido el 23-dic): CINECA suspendió los nodos
  de login el 18-dic por una vulnerabilidad crítica sin parche, sin fecha de reapertura. No hay nada
  que arreglar en el Mac; lo que depende del titular es completar la **autenticación
  EuroHPC/MyAccessID**. Vigilar el aviso oficial de CINECA y reintentar en cuanto reabran.

**SIK3**
- Escribir a los autores de Chen pidiendo constructos y datos individuales (el contacto está publicado
  y **la consulta sigue sin enviarse**).
- Ejecutar los cuatro controles de dinámica ya fijados (pose alternativa de SX-014, PAT-048, SX-014 en
  8R4U, 219 en 8R4U) y publicarlos completos.
- Etapa 1 de validación de SX-014: 336 pozos (de 1.008 previstos), sin cotizar.
- Probar la hipótesis PPxY con péptidos WT/NY frente a dominios WW de especificidad conocida.

**Monsieur Vénus**
- Vincular una productora francesa; sustituir estimaciones por ofertas; cerrar los 384.529,58 € sin asignar.
- Reconciliar 44 / 37 secuencias y 88 escenas, y 120 / 136,5 minutos.
- Corregir la cabecera de `music_fashion_rights.md` (dice 1996).
- Cotejar la edición de 1884 si se quiere sostener que es más fiel.

**Cine**
- Corregir la ficha de F172 y buscar su página 21; marcar en «Versión» las tres traducciones.
- Añadir *The Curious Case of Benjamin Button* (`work/new100/downloads/N104.pdf`, 199 páginas), **ya
  descargado y excluido solo para dejar justo 100**.
- Reintentar Oldboy y The Watermelon Woman (fallaron por error 429, no por falta de archivo).
- Seis prioritarias tienen vía de acceso localizada: Bad Education, The Skin I Live In, The Servant,
  The Piano Teacher, The Cook the Thief…, In the Mood for Love.
- OCR de los 28 PDF, si se quiere buscar dentro.
- **Sacar los cinco dossieres de cine del repositorio de BRAIN** y terminar los cuatro cortados.

**Infraestructura y otros**
- Verificar permisos de control de pantalla de LM Studio tras el cambio de macOS; verificar
  OpenHands/vLLM **sirviendo** de verdad.
- Sustituir la «memoria» de prueba de `LMStudio-Workspace` o retirarla.
- Decidir si se retoman los tres experimentos de `Repo-HANDOFF.md` (EGFR y multidiana son positivos).
- Business OS: decidir si se continúa (faltan los volúmenes 04 a 17).
- Aclarar a qué «Cambra» se refiere el documento integrador de las 25 investigaciones antes de reusarlo.
- Elegir entre Senegal y Côte d'Ivoire, o archivar las dos.
- ~~Localizar el resto del SPEC del videojuego (solo está el capítulo 24).~~
  **(corregido 23-12, conversaciones)** **No hay nada que localizar: se borró por orden suya.** El **1-nov
  a las 15:44** escribió «quita los proyectos. del videojuego que quede mas espacio» y Codex eliminó School
  Quest entero (unos 41 GiB); el **2-nov a la 01:17** insistió: «todo lo del videojuego borramelo»
  (verificado en `codex_breve/1029_01a186fc…` y `1102_01a19997…`). Lo único que puede quedar es una copia
  del arte del 23-oct en `OneDrive-…/RESONA-respaldo/2026-10-23/` (829 archivos, sin SPEC). La decisión
  pendiente ya no es buscarlo, sino **decidir si el proyecto está muerto**.
- Decidir sobre los ~3,1 GB de basura verificada (§9).
- Releer la zona 2026-11-07 mitad 2 y los registros de subagentes: nadie los cubrió.

---

## 14. Los 5 siguientes pasos, por valor

1. **Leonardo antes del 26 de enero.** Es el único recurso con fecha de caducidad y valor económico
   real: 26.989 unidades de 40.000, concedidas a GENESIS DISCOVERY en química computacional. Renovar
   la autenticación EuroHPC/MyAccessID, vigilar la reapertura de los nodos de login de CINECA
   (suspendidos desde el 18-dic, no es un bloqueo local) y decidir qué se corre. Si no se usa, se pierde,
   y de paso desbloquea los seis trabajos pendientes de otros frentes.
2. **Mandar el correo a los autores de Chen (SIK3).** Cuesta media hora, el contacto está publicado y
   lleva dos meses sin enviarse. Es lo único que puede desatascar la pregunta central: hoy S779 no se
   puede comparar entre genotipos porque el péptido mutante no está en la tabla pública. Todo lo demás
   de SIK3 (docking, dinámica, ADMET) está topado por ese dato que falta.
3. **Fijar el documento maestro de Monsieur Vénus y buscar productora.** El presupuesto del 30-oct ya
   cumple el techo de 5 M€ y tiene estructura de coproducción; lo único que falta para dar el paso es
   reconciliar las tres cuentas de secuencias y arreglar la cabecera de la nota de música. Con 0 €
   confirmados, cada semana sin productora es tiempo muerto.
4. **Liberar los ~3,1 GB y proteger lo frágil.** El disco está a 644 MiB. Los 9 ZIP antiguos de guiones
   (1,88 GB) están verificados como redundantes y el instalador de VSCode (324 MB) es basura pura. En
   el mismo movimiento, sacar los cinco dossieres de cine del repositorio de BRAIN, donde se van a
   perder.
5. **Decidir qué se mata.** Business OS (4 de 18), POLYMATH (sin prototipo), las tres apps africanas
   (dos recomendaciones incompatibles), el videojuego (un capítulo suelto) y la biblioteca de guiones
   llevan dos meses sin tocarse. Mantener seis proyectos abiertos sin avanzar ninguno cuesta más que
   cerrarlos: archivarlos explícitamente libera atención para Leonardo y SIK3, que sí tienen reloj.

---

## 15. Qué no he leído

- **`agentes/codex_nov_c2/INFORME.md` y `agentes/codex_subagentes/INFORME.md` no existen**: sus agentes
  se detuvieron antes de escribirlos. La zona 2026-11-07 mitad 2 y los registros de subagentes quedaban
  sin cubrir. **Actualización del 23-dic:** la mitad 2 del 7-nov ya está leída (ver
  `agentes/HUECOS_CODEX.md` §2.2); los registros de subagentes de `~/.codex/sessions` **siguen sin leer
  por nadie**.
- **Carpeta que ninguna zona declaró y que yo no vi: `Codex/2026-12-22/quiero-que-ejecutes-la-campa-a`**
  (7,0 GB, 5.195 archivos), la campaña de WeightLab e Interacciones. Leída por encima el 23-dic: tres
  informes maestros enteros, el resto por volumen. Ver §1 y `HUECOS_CODEX.md` §2.1.
- Los informes de los 18 lectores: leí enteros los que tocan mis temas (ago_a, oct_c, oct29_resto,
  oct29_4a, oct29_4b) y, de los demás, las secciones de WeightLab/Interacciones, LM Studio, Le Palace,
  dossieres de cine, 25 investigaciones, estudio de países y almacenamiento. **No he leído las partes
  de olfato ni de CAMBRA**, que llevan otros dos agentes.
- De los originales de Codex abrí hoy solo seis: las dos hojas de presupuesto de Monsieur Vénus, los
  tres .docx maestros V3.1/V3.2/V3.3, el dossier de producción del 30-oct, `music_fashion_rights.md`,
  `leonardo_audit.md` y la captura `proyecto-leonardo-verificado.png`. Todo lo demás viene de los
  informes de los lectores con su etiqueta.
- **No abrí** los 308 guiones, las imágenes de maquetación, los ZIP (no se descomprimen por la regla de
  disco), los suplementos y artículos de terceros (TableS2.xlsx de Wang 2018, pnas sd02.xlsx, PDB
  8R4O/8R4U, AlphaFold AF-Q9Y2K2), `userdb-documento-identidad.png` (posible dato personal), ni ningún
  archivo de credenciales.
- No ejecuté nada de `Documents/Codex`, `~/.codex` ni `~/Desktop`. Sin red.
