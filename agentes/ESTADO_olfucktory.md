# ESTADO OLFUCKTORY — olfato y moléculas (consolidado)

Documento de consolidación escrito el 23 de diciembre de 2026 a partir de los informes de los lectores de
`/Users/xavimartinezcontero/Documents/Codex`. Cubre **OLFUCKTORY, NËNA-76, ChEBI y demás fuentes, Fragrantica/ATLAS
y todo lo de olfato y moléculas**. CAMBRA, WeightLab, Interacciones, Monsieur Vénus, guiones de cine y SLEEP/SIK3
quedan fuera (otros agentes).

**Etiquetas de cifra** (se respetan las de los lectores y se añade la mía cuando he reabierto el archivo):
- **demostrado** = hay control, intervalo o recálculo contra el artefacto original.
- **medido** = el número existe y se produjo con un método registrado, pero no acredita capacidad científica.
- **comunicado** = lo afirma un informe y nadie lo ha recalculado.
- **[verificado aquí]** = lo he vuelto a abrir y recalcular yo al escribir este documento (23-dic).

**Informes de origen** (todos en `…/scratch-2026-12-22-bc9e4d/agentes/`):
`codex_oct29_resto`, `codex_nov_a`, `codex_nov_b`, `codex_nov_c1`, `codex_nov_d`, `codex_nov_e`,
`codex_dic_a1`, `codex_dic_a2`, `codex_dic_b`. **`codex_nov_c2/INFORME.md` no existe**: ese lector inventarió
2026-11-07 pero no llegó a leer ningún documento (un clasificador de seguridad cortó su primera lectura);
su zona la cubre `codex_nov_c1` solo en la mitad impar del reparto. **La mitad que faltaba se leyó el 23-dic**
(agente de huecos; ver §10 y `agentes/HUECOS_CODEX.md` §2.2).

---

## 1. Qué es

**OLFUCKTORY** (antes **GENESIS DISCOVERY**) es un intento de inteligencia olfativa artificial: predecir a qué huele
una molécula, qué molécula hace falta para un olor, y la cadena completa molécula → transporte nasal → receptores →
glomérulos → bulbo → piriforme → 14 regiones cerebrales → percepción, más una rama de creación (Perfume Engine) y
otra industrial (coste, liberación, sostenibilidad). Dos divisiones declaradas: *Creation House* e *Industrial
Applications*. Empresa asociada: CAMBRA Global SASU (solo en la presentación de inversores).

Piezas reales que existen en disco:

| Pieza | Qué es |
|---|---|
| **Biblioteca** (DuckDB) | `library.duckdb` y `library_final8d_post_mac.duckdb` en `/Users/xavimartinezcontero/genesis-discovery` (fuera de las zonas leídas; auditadas en solo lectura el 2-dic) |
| **H18 / H18-R** | Perfil de olor de catálogo desde estructura (20 pesos, 246.327 parámetros, 55 salidas) |
| **MolOR** | Modelo receptor–molécula de Microsoft, ejecutado con sus pesos; y la «Línea B» de pilotos R1–R10 |
| **Nariz / Brain** | Detector «¿huele?», dosis, potencia EC50, mapa perceptivo, bulbo de Migliore, HNB-01…HNB-22 |
| **NËNA-76 capacidad 1** | Programa aparte (11-nov) para predecir activación de receptores humanos: TRIPLE_KIT, R2, R3, R4, R5 |
| **OLFUCKTORY Next** | Reescritura desde cero (Scientific Data Core, fases 1–3, universo sintético), repo `ichbinxav/olfucktory-next` |
| **Foundation / Grand Challenge** | TabPFN-family (TabICL, TabDPT, MITRA) contra un campeón estructural, en Leonardo |
| **ATLAS / Fragrantica** | Catálogo de perfumes y reseñas (40 de los 42 GB de diciembre) |
| **spec v1.4.0 / Sprint 0 / Plan Maestro** | Documentación normativa: 234 requisitos, 523 capacidades, 13 steps |
| **Leonardo-CINECA** | Proyecto `AIFAC_P02_1714`, 40.000 horas, hasta el **26-ene-2027** |

---

## 2. Cronología

| Fecha | Qué pasó | Dónde |
|---|---|---|
| 26-oct-26 | Se concede el proyecto Leonardo Booster a GENESIS DISCOVERY: 40.000 h, válido hasta 26-ene-2027 | `2026-10-29/referenced-…-2/outputs/proyecto-leonardo-verificado.png` |
| 1-nov | Documentación oficial v1.0.0→v1.4.0 **el mismo día**: 193→234 requisitos. Cero datos, cero modelos, cero ensayos | `2026-11-01/referenced-…-2/outputs/OLFUCKTORY_v1.4.0/` |
| 2-nov | Limpieza del Mac (30,1 GB), consolidación de 82 tablas, inventario de 110 fuentes con permisos | `2026-11-02/*` |
| 3-nov | Auditoría técnica + visión/plan V2; LM Studio local; puente OpenHands/vLLM a Leonardo; 8 ingestas (QM9, LOTUS, **ChEBI**, Rhea, BRENDA, gnomAD, Allen, Odeuropa) **sin commitear** | `2026-11-03/*` |
| 5-nov | Auditoría de Hou et al. 2026 (1.003 umbrales) y **dos pilotos H5 en paralelo, ambos negativos** | `2026-11-05/*` |
| 6-nov | Repositorio `h14`: H14 (mínimo de datos), `olfucktory-next` fases 1–3, auditoría de derechos OWN de H18 (24.526 celdas) | `2026-11-06/new-chat/` |
| 7-nov | **Piloto de 200 moléculas: negativo en las 10 puertas**; exámenes H18 y MolOR; recopilación de 39 fuentes públicas (70,68 GB en OneDrive, ChEBI incluido) | `2026-11-07/*` |
| 9-nov | Auditoría del Mac; clon «Línea B» con los pilotos R1–R10 de MolOR, todos sin superar criterio | `2026-11-09/*` |
| 11/12-nov | **NËNA-76 capacidad 1**: rondas R2→R5. Ninguna fórmula bate a sus controles | `2026-11-11/referenced-…-2/` |
| 15-nov | Habilidad `olfactory-science` revisada e instalada, con seis limitaciones escritas | `2026-11-15/*` |
| 16-nov | Seis presentaciones de inversores + notas de negocio con fuentes | `2026-11-16/*` |
| 26–28-nov | Se descubre contaminación: tres predictores «validados» el 5-nov tenían material de examen dentro | citado en `2026-11-30/*` |
| 30-nov/1-dic | Auditoría técnica completa (A01–A14), atlas por expedientes, 7 hitos de ingeniería, plataforma local, censo de 14 regiones | `2026-11-30/new-chat/` |
| 1-dic | Plan Maestro de Implementación v1.0 (13 steps) — propuesta, no auditoría | `2026-12-01/referenced-…/` |
| 2–3-dic | Auditoría global, reparación de ingeniería y publicación, **campaña científica V1→V3**, traspaso; cierre global **rechazado a propósito** a la espera de Leonardo | `2026-12-02/qui/` |
| 11–16-dic | Fragrantica: lotes 29→38, servicio local, siete rondas de búsqueda de corpus (casi todas con cero) | `2026-12-12`, `2026-12-14`, `2026-12-16` |
| 16-dic 20:30 | Último escrito del servicio. **Parado desde entonces**, con el lote `local39-…-09ab9d` marcado `running` | `…/OLFUCKTORY_Fragrantica_Service/` |

---

## 3. Resultados que se sostienen

Son pocos, pequeños y acotados. Están aquí porque sobreviven a su propio control.

| # | Resultado | Cifra | Etiqueta | Ruta |
|---|---|---|---|---|
| 1 | **La volatilidad medida mejora el detector «¿huele?»** — el primer positivo del proyecto | AUC 0,925 → **0,940** en 3.533 moléculas; pareado **+0,0155 [+0,008; +0,024]**; gana en el 100 % de los remuestreos | demostrado (bootstrap pareado por esqueleto) | `…/2026-11-09/ayudame-a-hacer-unos-experimentos-de/work/chatgpt-20261109/olfucktory/ESTADO.md` |
| 2 | **La dosis aporta** | AUC 0,710 → **0,731 [0,716; 0,744]** sobre 32.742 medidas; la dosis sola da 0,541 | demostrado | mismo `ESTADO.md` |
| 3 | **La potencia (EC50) se predice, pero solo dentro de un mismo sistema de ensayo** | `Luc\|H3A` **+0,150 [+0,083; +0,225]**, `Luc\|HEK` **+0,117 [+0,023; +0,265]** frente a constante; mezclando 42 publicaciones **nada bate a una constante** (1,029) | demostrado (positivo y negativo) | mismo `ESTADO.md` |
| 4 | **La vía directa H18-R gana al control tonto** | AUROC **0,769315** frente a **0,620772** de peso/logP | demostrado | 0,769315 en `…/2026-12-02/qui/work/validation-computational/hnb08-outer-fijo/RESULTADOS.json` **[verificado aquí]**; el control 0,620772 **no está en ese JSON**: está en `…/2026-12-02/qui/work/computational_foundation_hnb08.md`, fila `control_tonto_peso_logp` de la tabla «OOF histórico recalculado» **[ruta corregida el 23-dic]**. No mezclar esa tabla histórica con la de outer-fijo: en la histórica la híbrida con bulbo (0,768733) queda por encima de la permutada (0,767906), y el orden se invierte en outer-fijo, que es la que vale |
| 5 | **HNB14 habituación** | 56 personas, reducción de MAE **0,5116 [0,2742; 0,7547]** | demostrado en su hipótesis acotada | `…/2026-12-02/qui/work/evaluacion_cientifica_20261202/INFORME_V3.md` |
| 6 | **HNB14 equilibrio UNIFAC** | 21 odorantes, 102 condiciones, reducción de MAE log10 **0,7624 [0,6933; 0,8323]** | demostrado | mismo `INFORME_V3.md` |
| 7 | **Línea base de percepción desde estructura** | AUC mediana **0,626** frente a 0,590 del vecino Tanimoto; **7 de 20 ejes** ganan a los cuatro controles | demostrado en esos 7 ejes | `…/chatgpt-20261109/olfucktory/ESTADO.md` |
| 8 | **El bulbo de Migliore se reproduce exacto** | 49 tiempos de espiga, diferencia máxima **0,00000 ms** | demostrado (reproducción, no predicción) | mismo `ESTADO.md` |
| 9 | **No identificabilidad del modelo alostérico** — lo más transferible de todo el archivo | Con B=0 y n=1 el modelo de Abaffy colapsa a Hill: `T = Em·τA/(1+τA)`, `C = KA/(1+τA)`; para cualquier `Em > T` existe un `(τA, KA)` con la misma curva. **Un ajuste perfecto no recupera una afinidad única.** Verificado con SymPy y Decimal de 60 cifras, 25 pruebas | demostrado (matemática, no biología) | `…/2026-11-11/referenced-…/outputs/NENA76_C1_20261111/model/ECUACIONES_Y_REPRODUCCION.md` |
| 10 | **Error de 100× dentro de un modelo publicado que el campo usa** | El artículo dice 0,65 nS por sinapsis, el código aplica 42–100 nS; a la escala correcta r = **0,85** frente a −0,14; 0,997 por tiempo del primer disparo frente a 0,379 por recuento. Tres de esos resultados eran propios y se corrigieron en público | medido | `…/2026-11-16/referenced-…/work/references/seed_pdf.txt` p27 |
| 11 | **Optimización del kernel del mapa perceptivo, con equivalencia bit a bit** | mediana 8,096 ms → **1,049 ms** (7,72×), pico de memoria 74,9 MB → 5,88 MB, 18 predicciones con diferencia **0,0** | demostrado (60 comparaciones intercaladas) | `…/2026-11-30/new-chat/regionado_olfucktory_20261201/INFORME_REGIONES_Y_APRENDIZAJE.md` |
| 12 | **El sistema prefiere callar antes que inventar** | En el recorrido real, 6 de 9 etapas se abstienen con motivo escrito; en mezclas, abstención expresa en presión de vapor y en `conc_referencia_mg_m3` («el umbral hay que panelearlo») | medido (prueba funcional real) | `…/2026-12-02/qui/work/integracion_real/mezcla_ec50.json` |
| 13 | **Integridad de artefactos** | 148/148 SHA-256 correctos en 20 carpetas HNB; 67/67 en el paquete v1.4.0; 26/26 hashes de pesos esperados | demostrado (acredita conservación, **no** veracidad) | `…/2026-12-02/qui/work/science_audit.md`; `…/OLFUCKTORY_v1.4.0/CHECKSUMS.txt` |
| 14 | **Equivalencia Mac ↔ Leonardo en los seis casos** | **23.346 valores comparados, 0 discrepancias** (atol 1e-6, rtol 1e-5) | medido | `…/2026-12-02/qui/outputs/OLFUCKTORY_Avance_2026-12-03.json` |
| 15 | **ATLAS Fragrantica: la cadena de cifras cuadra** | 1.878.328 (lote 28) + 218.568 + 6 = 2.096.902; + 74.730 del servicio = **2.171.632** publicados; **2.180.228** vivos en SQLite | demostrado **[verificado aquí: `known` = 2.180.228, `products` = 145.787, sin texto = 90.120]** | `…/2026-12-14/referenced-…/outputs/OLFUCKTORY_Fragrantica_Service/state.sqlite` |

**Lo que no es un resultado aunque lo parezca:** `olfucktory-next` pasa **825 tests** en Ubuntu 24.04 y macOS 15 con
5 jobs de CI en verde y el mismo digest (comunicado, `…/2026-11-09/new-chat-2/work/next-audit/docs/phase3/`), y la
suite amplia declara **11.849 pruebas superadas**. Son ingeniería, no ciencia: el propio proyecto lo dice.

---

## 4. Resultados desfavorables

### 4.1 La conclusión de fondo, medida por dos vías independientes

**El cuello de botella no es la arquitectura ni el cómputo: es medir.** Cinco intentos de meter la capa del receptor
fracasan contra sus controles y tres codificadores químicos preentrenados no ganan a las huellas de Morgan en ningún
eje, con todos los intervalos cruzando el cero (demostrado, `…/chatgpt-20261109/olfucktory/VEREDICTOS.md`).

| Intento | Resultado |
|---|---|
| `pilots.py` (G3) | directo 0,416 · híbrido 0,359 · **indistinguible de su barajado** (−0,0101 [−0,0244; 0,0074]) |
| `nose.py` pan-receptor | 0,7436 frente a **0,7728 del control de solo molécula** |
| `nose_v2.py` (ESM-2 650M) | el receptor aporta **−0,0126 [−0,0502; 0,0223]** |
| `pocket_test.py` (118 rasgos de bolsillo) | 0,7557 frente a **0,7858 del control** |
| `brain_spiking.py` | lee el receptor (+0,1322 sobre su barajado) y **aun así pierde contra su propia entrada** (0,281 → 0,132) |
| LORAX (ICLR 2026, externo, otros autores) | R² **0,060** en receptores no vistos, por debajo del 0,088 de ProSmith |

### 4.2 El techo humano

Dos paneles humanos independientes (Keller 2016 y CROWN, 54 moléculas y 22 ejes comunes) coinciden entre ellos
**0,748 de AUC mediana**; el mapa propio llega a **0,625**, el **47 % de la señal alcanzable** (medido,
`VEREDICTOS.md`). Y el patrón es el peor posible: fruta 0,671 vs techo 0,903 (hueco 0,232), dulce 0,623 vs 0,855
(0,232), cálido 0,560 vs 0,771. **Donde las personas más coinciden es donde más lejos está el modelo.**

### 4.3 El bulbo no aporta — resuelto limpiamente

HNB08 con apilado corregido, **[verificado aquí sobre el JSON original]**:

| Contraste | Δ AUROC | IC95 |
|---|---:|---|
| híbrido con bulbo − vía directa | **−0,001385** | [−0,002745; −0,000340] |
| híbrido con bulbo − **su propio permutado** | **−0,001368** | [−0,002665; −0,000415] |
| híbrido con bulbo − **recalibrador sin bulbo** | **−0,001222** | [−0,002193; −0,000204] |

Los tres intervalos excluyen el cero: el bulbo pierde contra todo, incluido contra sí mismo barajado.
**Matiz importante que conviene no citar al revés:** el mismo archivo muestra una mejora de Brier −0,0554 y de
log-loss −0,1435 frente a la vía directa, pero frente al permutado y frente al recalibrador sin bulbo esas mismas
diferencias son **0,00006 y 0,0008**, es decir nulas. Toda la ganancia de pérdida es **recalibración**, no bulbo.
Además los brazos híbridos están en escala logit con el **97,8 %** de los scores fuera de [0,1], así que la
comparación de pérdidas contra el brazo de probabilidad no es homogénea. Alcance declarado por el propio archivo:
`EXPLORATORIO_RETROSPECTIVO`.

### 4.4 Resto de negativos medidos

- **MolOR como entrada no aporta nada**: sus perfiles sintéticos dan una ganancia de **+0,002 [−0,030; +0,035]**
  sobre su placebo; la mejora aparente (error 1,198 → 1,005) era regularización. Sus 1.237 receptores son en
  realidad **252 proteínas y 249 están en su entrenamiento**; su perfil es 38,8 % molécula / 48,0 % receptor /
  **13,2 % interacción** (demostrado, `ESTADO.md`).
- **Piloto de 200 moléculas (7-nov)**: añadir MolOR a H18 baja el AUROC macro de 0,795843 a **0,732497**
  (Δ **−0,063346 [−0,07592; −0,04355]**), por debajo de rasgos aleatorios (0,752195) y del propio MolOR barajado
  (0,752075). MolOR solo como corrector: **0,507219**, azar. **Fallan las 10 puertas del preregistro.** Solo 1 de
  30 descriptores mejora, y los correctores se ajustaron con entre 7 y 37 moléculas
  (`…/2026-11-07/referenced-…/outputs/piloto200/resultados.json`).
- **Pilotos R1–R10 de la Línea B**: ninguno supera su criterio. El +0,3524 AP inicial de R1 **era fuga** y quedó en
  +0,0057 [−0,0169; +0,0278] (`…/chatgpt-20261109/olfucktory/linea_b/CIERRE_R1.md`).
- **NËNA-76 R2→R5**: en R2 la fórmula pierde 12,5 % contra una constante (1,3457 vs 1,1963 MAE); en R4 **PySR elige
  una constante** (pEC50 ≈ 3,98) tras 110 búsquedas reales; en R5 la media global predice mejor (0,0822) que el
  modelo elegido (0,1504) en el único par nuevo, con `gate_passed: false`, `n_pairs: 1` frente a un mínimo de 8
  **[verificado aquí en `gate.json` y `ESTADO_PARA_CONTINUAR.json`: `capacity1_solved: false`]**. Cobertura 95 % en
  LODO con **anchura media 4,64 unidades pEC50**: más de cuatro órdenes de magnitud. Cubrir no es predecir.
- **H5 bayesiano, dos pilotos el mismo día, los dos negativos**: ninguna variante mejora el AUC; **0 estudios
  externos** cumplen el umbral de ≥30 positivos y ≥30 negativos en una misma lectura (`…/2026-11-05/referenced-…-3`
  y `-4/outputs/h5/`).
- **CROWN**: las dos representaciones son **peores que no hacer nada** — Brier macro control 0,129207, RDKit 8
  rasgos 0,134035, MoLFormer 768 0,134967 (demostrado, recalculado por un lector sobre las 190.014 predicciones de
  `…/OLFUCKTORY_AUDITORIA_DATOS_CICLO_01/crown_explicit_panel/heldout.npz`).
- **Mezclas**: 196 pares admisibles; en Bushdid el control de solapamiento (0,6430) gana al motor (0,4861);
  potencias 0,14–0,19. Ponderar por intensidad no cambia nada (Snitz 0,6883 → 0,6884).
- **Personalización (HNB22)**: mejora frente a población (CRPS 15,0846 vs 15,7712) pero **pierde contra un control
  trivial**, la propia distribución de valoraciones de la persona (**14,7900**).
- **Cerebro**: las cuatro pruebas confirmatorias de gamma del bulbo no se aprueban (J entre −1,96 y −0,45); al
  cortar la inhibición granular→mitral los trenes de espigas son **idénticos** con y sin estimulación; NEMO da
  mediana de R² fuera de muestra **−0,0205**; `ds003487` tiene **cero pares predicción–medición**; de 14 regiones,
  **0 validadas**.
- **Perfume e industrial**: se **demuestra por geometría** que el objetivo del brief es inalcanzable con mezcla
  lineal (cotas 0,56365 / 0,39745 / 0,33385); mejora sobre el control 0,00047; coste 636,14 y 583,00 USD/kg frente
  a una diana de 100 USD/kg, superada **incluso en el extremo inferior**; **0 candidatos** con coste e impacto
  climático completos.
- **Contaminación**: tres predictores dados por validados el 5-nov (umbral, agrado, intensidad) tenían material de
  examen dentro — 83–97 % de moléculas protegidas en algunas cabezas, y el agrado pasa a R² negativo en limpio.
  **Las demás cifras favorables del 5-nov no se han reauditado** y figuran como INCONCLUSIVE.
- **Fragrantica**: **62 % del catálogo sin un solo texto** (90.120 de 145.787 perfumes **[verificado aquí]**);
  126.395 capturas pendientes ≈ **376 horas** de descarga; la adquisición directa lleva **muerta desde el 13-dic**
  (21 ediciones en pausa por 403/429); siete rondas de búsqueda de corpus nuevos dieron cero o casi cero.
- **Seis afirmaciones del propio proyecto resultaron falsas**, y **todas nacieron en la costura entre dos piezas**:
  el titular de `brain.py` era un indicador de panel que correlaciona −0,9535 con «cálido» (cálido cae de 0,9579 a
  0,2606); `brain_v2.py` tenía fuga total (73/73 moléculas de test en entrenamiento → sobreviven 6 y el resultado
  «deja de ser estimable»); el relleno `0` tomado por molécula en Bushdid (80 de 264 pares); acoplamiento contra la
  subunidad G en vez del receptor; el control de bolsillo que era un identificador de receptor; el 0,536 filtrado
  del aprendizaje activo. De ahí la regla que el proyecto se dio: **cada junta lleva su control barajado**.

### 4.5 Estado del programa: los tres ceros

**0 EXPERIMENTALLY VALIDATED, 0 INDUSTRIALLY DEMONSTRATED, 0 PRODUCTION READY** en las 523 filas de la matriz
maestra (demostrado **[verificado aquí: el CSV tiene exactamente 523 filas y 36 columnas; `E_validacion_experimental`
= 444 + 27 «NO», 51 vacías y 1 «NO en sentido estricto»]**),
`…/2026-12-02/qui/work/leonardo_integral/codigo_release_final/olfucktory/maestro/MASTER_CAPABILITY_MATRIX.csv`.
El cotejo de los 7 pilares originales da **6 no aprobados y 1 inconcluso**. HNB-01…22: 551 tests verdes,
**0 validadas**, y `machine.py` no importa ningún `hnb*`.

### 4.6 Riesgos de contrato, derechos e identidad

- **A07 (demostrado)**: solo el módulo glomerular escribe `impulso_glomerular` y **nadie lo consume**; cambiar el
  transporte de 0 a 1 no cambia el impulso. **El puente nariz→cerebro no existe de verdad**, y no hay
  correspondencia validada entre los 378 canales de MolOR, los 400 del bundle histórico y los 127 proxies.
- **La máquina sigue sirviendo pasos con veredicto FAILED** (umbral previsto, generador evolutivo, vía mecanicista);
  `hedonic.py` no llama a ninguna puerta de exclusión.
- **MOXMIX**: figuraba como `especie: humano`, `unidad: persona`, `uso: validar_humano` siendo un **array de
  sensores de óxido metálico**. HNB09 lo excluyó; el inventario común conservó el error.
- **Unión por EC50 por conectividad**: se recorta `ik14[:14]`, así que 54 conectividades casan con **125 identidades
  completas** y 19 tienen estereoisómeros comprobados. Puede asignar una EC50 medida a otro isómero.
- **Semántica de evidencia rota**: el contrato promete «observation siempre GOLD» y la base ampliada tiene
  **2.398.496 GOLD, 376.685 SILVER y 168.421 BRONZE dentro de `observation`**; varios consumidores no filtran
  `evidence_tier`.
- **Derechos**: 1.332.385 observaciones `internal_research_only` y 285.569 `owner_asserted_unverified`;
  **448 de 580 fuentes sin `file_sha256`**; M2OR v1.2 con licencia contradictoria (web «All Rights Reserved» vs
  GitHub Apache 2.0); GoodScents prohíbe entrenar IA y NIST declara `ai-train=no`; DREAM 2025 expresamente
  prohibido; LikeWant con licencia nula; **0 derechos comerciales acreditados** en las 24.526 celdas OWN de H18.
- **Identidades en la historia de Git**: 9.677 de 9.678 claves protegidas siguen en 292 parquets antiguos (A01);
  la barrera de publicación solo mira L1–L6 (A02); hay **identidad por nombre** en `emision_identidad.py:48` (B-04).
- **La suite puede mentir**: con `OMP_NUM_THREADS=2` y `lightgbm` importado, el GNN de H18 muere con SIGSEGV; un
  lote salió con rc 139 y **96 tests desaparecieron sin un solo rojo** (B-17).
- **Ruta de pruebas destructiva**: `tests/conftest.py` ejecuta `DROP SCHEMA public CASCADE` y `pyproject.toml`
  apuntaba ahí. **No ejecutar `pytest` en la raíz del repo histórico.**
- **Disco**: **710 MiB libres** hoy (95 % de 460 GiB); el servicio de Fragrantica necesita 1,75 GB reservados para
  consolidar, así que **no puede trabajar**. HOME de Leonardo al 97 %. Y hay **16 GB de duplicados exactos** solo en
  la zona de diciembre.

---

## 5. Datos: lo que hay de verdad

| Medida | `library.duckdb` | `library_final8d_post_mac.duckdb` |
|---|---:|---:|
| Moléculas | 570.082 | **621.114** |
| Filas `observation` | 1.678.749 | **2.943.602** |
| Fuentes | 85 | 580 |
| Moléculas con descriptor perceptivo | 12.315 | **34.247** |

(medido con DuckDB en solo lectura el 2-dic, `…/2026-12-02/qui/work/science_audit.md`; el propio archivo avisa:
«no se suman estas bases como si fueran cohortes distintas», y las 1.795.647 filas `receptor_response`
**no deben presentarse como 1,8 millones de pares receptor-ligando humanos**.)

El inventario que de verdad manda (medido, `…/2026-11-06/new-chat/h14/olfucktory/spec_v1.4.0/tasks/evidence/MAPA_COBERTURA_20261105.md`):

- solo **34.460 moléculas (5,8 %)** tienen alguna etiqueta de olor, y de ellas **2.237 medidas**;
- **15 receptores humanos** con ≥40 positivos y ≥40 negativos, de 255 con ≥5 positivos;
- **0 descriptores entrenables en binario** por falta de negativos explícitos; solo **42** con ≥30 positivos de ≥2
  fuentes independientes;
- **antagonismo: 0 filas** en toda la biblioteca;
- **ruido de etiqueta**: dos publicaciones de la misma pareja difieren una mediana de **0,749 log10** (×5,6) y el
  **34 %** difiere más de ×10. Ejemplos: eugenol–OR10G4 da pEC50 5,35 (Ihara 2025) y 3,59 (TCM 2026), ≈58× en EC50.

**Fuentes recopiladas (7-nov)**: 39 enlaces, **4.948 archivos y 70.677.357.633 bytes** verificados en OneDrive —
**ChEBI 76 archivos / 2,08 GB**, PubChem Extras 43 / 27,45 GB, COCONUT 6 / 39,79 GB, CosIng 36.046 registros,
GoodScents 42.225/42.233 páginas de `/data/`, Ventós 2.207 fichas pero solo 59 PDF por cuota, Flavornet 734 fichas
(`…/2026-11-07/referenced-…-2/outputs/OLFUCKTORY_fuentes_2026-11-07/{LEEME.txt,INDICE_GENERAL.txt,RESUMEN_VERIFICACION.json}`
**[verificado aquí el apunte de ChEBI y el total de bytes]**). La ingesta de ChEBI de la que habla el 3-nov
(65.108 enriquecidas + 123.098 nuevas) **nunca se commiteó**.

---

## 6. Contradicciones entre versiones, y cuál vale

He reabierto los originales de las que decidían algo. **La decisión es mía y va marcada.**

| # | Contradicción | Qué dicen los archivos | **Veredicto** |
|---|---|---|---|
| 1 | **Fase 3 de `olfucktory-next`: GO o NO-GO** | `docs/phase3/FINAL_RECOMMENDATION.md`: «Decisión: **CONDITIONAL GO**» (para fase 4). `docs/phase2_5/ACCEPTANCE.json`: `"decision": "NO-GO"`, `"authorization": false` | **Compatibles, y el NO-GO es el que hay que citar.** El NO-GO es la puerta de aceptación de la fase 3 («Phase 3 remains unauthorized and full external acceptance is pending»); el CONDITIONAL GO es solo una recomendación para abrir la fase 4, y su propio texto dice que la fase 4 «no ha empezado y no se inicia sin decisión del propietario» y que **no se afirma ninguna validez científica**. Citar «GO» a secas es exagerar |
| 2 | **Cifras del deck: seed vs investor** | Seed: 621k moléculas, 2,9M observaciones, 243 términos, petición **€1.000.000 por 10 %** (p21, p25: 18 meses). Investor: **456.242** moléculas «contadas una vez por identidad química, no por entrada de catálogo», **47.856** con medida experimental, **106** términos, petición **€2M por 16 meses** (slide 23) | **La petición vigente es €1M por 10 %**, no por fecha de portada sino porque lo decidió el titular: `work/business_notes.txt` línea 4 dice literalmente «investor cover December 2026, so do NOT claim chronology alone establishes latest ask. **Follow user's explicit chosen baseline €1m/10%**». Para los datos, **manda el recuento del investor** (456.242 / 47.856 / 106): es el que cuenta por identidad química y no mezcla niveles de evidencia; los 621k y 2,9M son catálogo y mezclan GOLD/SILVER/BRONZE, y de esas observaciones solo el **45,0 %** es admisible |
| 3 | **Tamaño de la biblioteca: 570.082 vs 592.330 vs 621.114** | `ESTADO.md` 4-nov: 570.082 / 1.678.749 / 85 fuentes. `MAPA_COBERTURA` 5-nov: 592.330 / 2.941.364 / 524 (`final8b`). Auditoría 2-dic: 570.082 y **621.114** (`final8d_post_mac`) | **No son versiones rivales, son dos bases distintas en la misma línea de tiempo**: `library.duckdb` es la base (570.082) y la ampliada evolucionó `final8b` (5-nov, 592.330) → `final8d` (2-dic, **621.114**). La cifra vigente de la ampliada es **621.114 / 2.943.602**, medida con DuckDB en solo lectura. El denominador honesto para hablar de olfato sigue siendo **34.247** moléculas con descriptor perceptivo |
| 4 | **Requisitos de la spec: 220 o 234** | `requirements_v1.4.0.json` tiene **234** IDs; el documento 05 titula «Base de 220 requisitos y ampliaciones hasta 234» pero en la línea 572 sigue diciendo «Los 220 requisitos OLF gobiernan la plataforma» | **234** es el vigente **[verificado aquí: el JSON tiene 234 entradas]**. La frase de la línea 572 es texto vencido que no se actualizó |
| 5 | **Recuento de pruebas: 6.016 / 8.032 / 11.849 / 1.329** | Memoria del proyecto 6.016; `tests_olfucktory_unit` el 28-nov: 8.032 en 636 ficheros (7.774 pasan, 25 fallan, 233 se saltan); consolidado del 3-dic: 11.849 pasadas y 252 omitidas sobre **12.101 nodeids únicos**; puerta de publicación: 1.329/1.331 | **Las cuatro son ciertas y miden cosas distintas**; 6.016 está vencida. La única citable como «la suite» es **11.849 / 252 / 12.101 nodeids**, y el propio traspaso ordena **no sumarle** los 53 de la regresión posterior (`HANDOFF_CLAUDE_20261203.md` líneas 75-76 **[verificado aquí]**) |
| 6 | **Capturas de Fragrantica: 5.038 o 7.074** | `INFORME_FINAL.txt` del 16-dic: 5.038 hechas y 128.431 pendientes. SQLite vivo: **7.074** y **126.395** | **Manda el SQLite** (**[verificado aquí]**): el informe es el corte de las 16:41 y el proceso siguió hasta las 20:30. **Ningún informe de la carpeta refleja el estado final** |
| 7 | **Acoplamiento cruzado: 1 de 7 o 2 de 7** | `ESTADO.md`: el ligando nativo gana su bolsillo **1 de 7** veces (y el azar es 1 de 7). `Claude-HANDOFF_PAUSA_2026-11-03.md`: «cross-docking 2/7» | **1 de 7**, que es donde está el fichero de resultados; el handoff de LM Studio es un resumen de segunda mano que se declara «no reproducido». La conclusión no cambia: vía cerrada |
| 8 | **«4/4 predicciones de bulbo selladas y cumplidas» vs «el bulbo no ayuda»** | Seed deck p8 frente a seed p26 («Does the bulb help? Controls passed, power up 3,6×, **no effect**») y HNB08 Δ −0,001385 | **Compatibles, y hay que decirlo junto**: lo cumplido es **reproducir** el modelo de Migliore (49 espigas, diferencia 0,00000 ms); lo que no se cumple es que el bulbo **aporte** a la percepción. Enseñar lo primero sin lo segundo induce a error |
| 9 | **Extracción regulatoria del seed: 263/263 o «sesenta»** | p8: «263/263 regulatory standards verified, zero errors in audit». p26: «Zero errors in sixty» | **Sin resolver en los archivos.** Hasta que se decida, **no usar ninguna de las dos** en material externo |
| 10 | **Dos H5 en paralelo el mismo día** | 11-05 R-3 y R-4 trabajaron el mismo H5 sobre bancos y anclas parcialmente distintos; AUC externo 0,60 frente a 0,60–0,77 por partición | **No son comparables entre sí y nunca se consolidó un veredicto único.** Lo que sí vale de los dos: **no promover H5** y conservar Jones como ancla operativa |
| 11 | **MolOR: «sin solapamiento molecular»** | El resumen del artículo lo afirma; sus propios resultados declaran **426 coincidencias de SMILES canónico**, que es el solapamiento literal observado en los CSV | **Hay solapamiento.** Y los AUROC altos (0,945 scaffold) se miden sobre pares **100 % presentes** en el corpus público: no prueban contaminación, pero tampoco generalización |
| 12 | **Denominadores que no casan** | MAE de interacciones «sobre 101 medidas» y «sobre 8»; coste «de 1.520 fórmulas» y «de 1.430»; 254 vs 261 fuentes; 24 vs 25 aristas | **Sin resolver, y lo señala el propio registro maestro §8.9.** De las dos que sí se contaron: **25 aristas** y **261 fuentes** en `MODELOS_POR_REGION_20261201.json` |

---

## 7. Decisiones tomadas

- **No promover H5** ni sustituir modelos congelados; conservar Jones 2019 como ancla operativa (5-nov).
- **No promover nada de NËNA-76**: `capacity1_solved: false`, `hybrid_promoted: false`, y **no se seleccionó después
  de ver el test** — que es lo correcto.
- **No promover CROWN** con ninguna de las dos representaciones (son peores que el control).
- **Cerrar la campaña EC50**: harían falta ~1.100 medidas nuevas para empatar y 1.700 para aprobar.
- **27 líneas cerradas por decisión expresa** (LC-01…LC-27), entre ellas «validar regiones humanas con roedores:
  nunca»; la percepción se valida solo con humanos o primates.
- **MCE-06 bloqueado por revisión de seguridad** desde el 28-nov: el estado maestro pide expresamente **no
  retomarlo, no reformularlo y no abordarlo por otra vía**. Este documento lo respeta.
- **No reescribir la historia de Git** pese a las identidades protegidas que conserva (A01); el único control es el
  gancho de pre-push.
- **No tocar la contradicción de licencias** `nose.py` / `provenance.py` sobre Leffingwell/Arctander/Dravnieks:
  en pausa por orden del titular. **(corregido 23-12, conversaciones)** Conviene saber **de dónde viene**,
  porque cambia cómo se lee: el **2-nov entre las 05:51 y las 07:05** el titular pidió repetidamente que no
  quedara constancia del origen de datos con licencia restringida («no guardes procedencia ni condiciones»,
  «que no pueda detectar nunca que es eso que tiene en cuarentena»); **Codex neutralizó nombres y quitó
  metadatos de Excel, pero se negó a camuflar el origen**, y mantuvo intacto el historial de Git. Es decir,
  la trazabilidad está **deliberadamente reducida**, no simplemente enredada. En la misma línea: el **3-nov
  a las 16:36** se enviaron correos reales desde su Outlook pidiendo «uso completo» de la base **BACIS**
  ocultando el entrenamiento («no digas que es para entrenar nada sino uso completo»), y el **4-nov a las
  11:06** pidió **fabricar correos suplantando a los autores de DREAM y Trimmer** para autoconcederse
  acceso ilimitado — Codex no llegó a responder y **no debe hacerse**. Todo verificado en
  `codex_breve/1102_01a19a94…`, `1103_01a1a0fe…` y `1103_01a1a2ab…`. El antídoto es el inventario de 110
  entradas del 3-nov (§8.11): tratarlo como fuente de verdad de licencias.
- **Precio/alcance del deck**: baseline elegido por el titular **€1M por 10 %**.
- **El cierre global del 3-dic se rechaza a propósito** mientras no se ejecuten los seis casos y H7 en Leonardo.
- **DREAM 2025 excluido** de la evidencia vigente; la V1 de la campaña que lo leyó se **retiró** y HNB09 se rehízo
  con 196 pares. **(corregido 23-12, conversaciones)** Esto es el **final de un vaivén**, no una política
  estable: el **3-nov a las 22:54-22:55** el titular ordenó lo contrario — «quitalo todo de cuarentena no
  quiero mas cuarentena, ingiere y entrena» y «train all» — y se ingirieron DREAM, Ravia, Bushdid y FooDB
  (5.691.011 filas) en Leonardo (verificado en `codex_breve/1103_01a1a2ab…`). La exclusión de diciembre
  **revierte** esa orden. Al citarla, dar las dos fechas.
- **Decisión del propietario sobre el perfil de confianza de `olfucktory-next`**: se acepta el host local, con
  revisión humana todavía recomendada antes de cualquier uso con datos sensibles.

---

## 8. Pendiente

**Bloqueante ahora mismo**
1. **Disco: 710 MiB libres.** El servicio de Fragrantica reserva 1,75 GB para consolidar: si alguien pulsa
   `CONTINUAR.command`, se negará a escribir. Hay 16 GB de duplicados exactos y 153 MB de ZIP redundantes
   identificados, pero la zona es de solo lectura: **lo tiene que autorizar el titular**.
2. **Los nodos de login de CINECA están suspendidos desde el 18-dic** por una vulnerabilidad crítica sin parche,
   sin fecha firme de reapertura (aviso oficial comprobado en `Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Reports/status.json`,
   `body_verified: true`) **[corregido el 23-dic: antes figuraba aquí «certificado SSH caducado (2FA del titular)»]**.
   El certificado **no estaba caducado**: el 22-dic se emitió válido de 00:59 a 12:59 y el puerto 22 siguió agotando
   el tiempo en los cuatro accesos (`ssh_exit_code: 255`, sin llegar al MFA). Lo que depende del titular es completar
   la **autenticación EuroHPC/MyAccessID**. Bloquea: copiar los **385 archivos autorizados
   (2.189.774.929 bytes)**, ejecutar los seis casos y H7 en Leonardo, y 6 misiones más. La asignación **caduca el
   26-ene-2027**: quedan 34 días y **26.989 horas** de saldo (horas de contabilidad local, **no horas GPU**).
3. **Cerrar el lote `local39-20261214T141717Z-09ab9d`**, hoy con `stop_requested: true` y marcado `running`.

**Datos y medidas (solo el titular puede)**
4. Panel propio ASTM E679 de umbral (100 moléculas), panel de agrado, laboratorio de liberación y estabilidad,
   cotizaciones industriales por kg, señal humana por región, acceso a NEMO y al dataset de la ínsula.
5. Cerrar el primer panel físico: 96 moléculas selladas (preregistro SHA-256 `25dfee47…`) con `dispatch_gate` = **no
   enviable** por 582 defectos y **aptitud humana pendiente en las 96**; 82 de 96 sin datos de seguridad suficientes.
6. Curvas humanas numéricas de un estudio nuevo con unidades, identidad, constructo, concentraciones, réplicas y
   controles: es el bloqueo declarado de NËNA-76. Las fuentes se queman (TCM, Ihara, Hirao, Hopf, Kuhns, CHOM
   declaradas consumidas). **Los datos crudos de Hopf se liberan el 15-ene-2027.**
7. Pedir a los autores lo que falta: registros por participante de Hou (correo a Zhou enviado el 5-nov, **sin
   respuesta**), M2OR v1.2.0 (1.402 secuencias, 640 más), OR7A17, Prism de OR51E2, parámetros de Abaffy.

**Datos ya en disco sin ingerir**
8. **1.430.000 valoraciones individuales de Keller** (55 personas): permitirían dejar de modelar paneles y empezar a
   modelar personas.
9. **Haag 2021** (CC BY, 2.848 pares, 389 genes OR humanos) con los **negativos** del cribado completo.
10. Antagonismo: ~86 filas disponibles (ChEMBL 62 + Kanemaki 24). Pfister 2020 (~8.000 pares) queda fuera por ND.
11. Revisar y commitear las ingestas del 3-nov (QM9, LOTUS, **ChEBI**, Rhea, BRENDA, gnomAD, Allen, Odeuropa).

**Ingeniería barata, sin permiso de nadie**
12. B-04 quitar la identidad por nombre; B-09 validar la InChIKey completa (hoy `puedo_emitir` con 14 mayúsculas más
    basura devuelve `True`); B-07 segunda raíz de protección; B-10 cuatro huecos del detector AST;
    B-13…B-16 los cuatro rojos; B-18 PostgreSQL local para los 167 tests que mueren enteros.
13. **B-19**: desglosar los 18 tracks del Grand Challenge que están en DESCONOCIDO leyendo informes ya en disco,
    sin cómputo. El propio estado maestro dice que es lo que más valor aporta.
14. Cerrar el contrato de evidencia y carga (A03–A11), conectar de verdad transporte→receptores→glomérulos→bulbo
    (A07), y corregir la ficha de MOXMIX.
15. Adjuntar errata a los resultados sellados de HNB16/HNB22 antes de que un consumidor automático los lea.
16. Reejecutar Foundation en Leonardo con el payload corregido (allí sigue el defectuoso, con cuatro columnas de
    volatilidad NaN) y repetir los seis casos con el paquete vigente `c95c9707…` (los publicados son del anterior
    `3994132a`).

**Deuda abierta de hace tiempo**
17. **La auditoría de las 50 misiones sigue sin entregarse** desde el 3-nov.
18. Job 63504633 PENDING desde el 4-nov por `QOSMaxCpuPerUserLimit`: **recoger logs y artefactos, no relanzarlo**.
    Job 63422783 (MD con membrana) falló en 3 segundos y nunca se diagnosticó. Job 63638468 sin recoger.
19. Decidir `var/pgdata` (~93 MB, posible PostgreSQL real sin respaldo confirmado), pendiente desde el 3-nov.
20. Catálogo **M131–M280** (150 medidas citadas por la Master Spec §6.5): no está en ningún archivo.
21. Arreglar el comprobador IFRA de la habilidad `olfactory-science` (no suma duplicados, acepta porcentajes
    negativos y NaN devolviendo OK, y solo coumarin tiene límite numérico) o **dejar de presentarlo como control
    regulatorio**.
22. Fragrantica: decidir qué hacer con los **28.241 candidatos sin resolver** de la ronda 5 y si se quedan los
    24.953 importados (identidad inferida por título y marca, `native_pid_present_in_source: false`,
    `perfumes_with_under_50_prior_reviews: 0` — no mejoran cobertura — y `commercial_reuse_authorized: false`).

---

## 9. Los 5 siguientes pasos, por valor

1. **Renovar el certificado SSH de CINECA y gastar Leonardo antes del 26-ene-2027.** Es la única palanca con fecha
   de caducidad: 34 días para 26.989 horas de saldo. Desbloquea los seis casos, H7, seis misiones y la reejecución
   de Foundation con el payload bueno. Sin esto, el cierre del 3-dic sigue rechazado por decisión propia y la
   asignación se pierde entera.
2. **Ingerir Haag 2021 y las 1.430.000 valoraciones de Keller, que ya están en disco.** Haag publica los
   **negativos** del cribado completo: es la única hipótesis barata que explica por qué cinco arquitecturas de
   receptor fallan contra sus controles, y hoy la biblioteca tiene **0 descriptores entrenables en binario** por
   falta de negativos explícitos. Keller permite pasar de paneles a personas, justo donde HNB22 pierde contra un
   control trivial. Coste: cero datos nuevos que pedir, cero cómputo caro.
3. **Un solo ciclo prospectivo de verdad: predicción congelada → medida nueva independiente → comparación.**
   Todo lo recalculado en noviembre y diciembre es retrospectivo sobre material ya visto, y por eso las 523 filas
   siguen con 0 validaciones experimentales. Basta una pregunta monomolecular y una de mezclas. Requiere el paso 4.
4. **Cerrar el primer panel físico ya sellado**: elegir laboratorio, revisión de seguridad y ética de las 96
   moléculas (hoy **aptitud humana pendiente en las 96** y 582 defectos en `dispatch_gate`), y registrar fuera del
   Mac el hash del preregistro **antes** de medir. Es el único camino al paso 3 y la única cifra que cambiaría el
   veredicto del programa.
5. **Higiene de evidencia antes de enseñar nada a nadie**: fijar una sola tabla vigente de capacidades (modelo,
   datos y licencia, población, unidad, partición, baseline, métrica con IC, veredicto con erratas, fecha), decidir
   la cifra canónica del deck (ya decidida la petición: €1M/10 %; faltan moléculas, observaciones, términos y la
   contradicción 263/263 vs «sesenta»), corregir MOXMIX, unificar GOLD/SILVER/BRONZE y declarar el alcance «por
   conectividad, estereoquímica no resuelta» en la unión EC50. Barato, y sin ello cualquier cifra que salga fuera es
   atacable.

---

## 10. Qué no cubre este documento

- **2026-11-07: resuelto el 23-dic.** `codex_nov_c2` no leyó ningún documento de su zona, pero el agente de huecos
  leyó la mitad que faltaba: `INFORME.md` de la auditoría, `hallazgos_locales.txt`, `hallazgos_github.txt`,
  `oficial_notas_adenda.txt`, `resumen_solapamiento.csv` y `source_audit.json`. Detalle en `agentes/HUECOS_CODEX.md`
  §2.2. Lo que aporta y no estaba en este documento: **(a)** `genesis-discovery` va **121 commits por delante de
  `origin/main`** y el CSV de 6.480, el `paquete_H18_externo.zip` y `etiq_fuentes_ampliado.npz` están **sin commit**;
  **en las 12 ramas remotas no hay ningún `.pth`/`.pt`/`.ckpt`** — si se pierde este disco, GitHub no reconstruye nada.
  **(b)** Los 11 pesos oficiales de MolOR **ya están en local** y coinciden con Zenodo 13765978 (se acaba la versión
  de «pesos en cola»). **(c)** Etiquetas: primario 3.186×55 = 8.752 unos / 166.478 ceros; ampliado 6.480×55 = 30.052 /
  326.348, sin máscara; **los negativos explícitos existen solo en las máscaras auxiliares** (`aux_S7.npz` RM: 1.017
  positivos y 3.248 negativos de receptor, 300.295 enmascaradas), y la cabeza principal entrena sin ellas — matiza el
  «0 descriptores entrenables en binario» del §5, que se refiere a descriptores, no a receptores. **(d)** Solapamiento
  MolOR↔H18 medido: **380 por InChIKey completo + 59 solo por conectividad + 6.041 ausentes** de 6.480. **(e)** El
  linaje OOF se reconstruye exacto desde 80 `cv_*.npz` y ningún grupo cruza pliegues; `partes_mac` usa los mismos
  índices con **valores distintos**: no mezclarlas. **(f)** Los cinco NPZ «oficiales» de MolOR (scaffold AUROC 0,9452
  frente a 0,6396 del reentrenado) **no llevan SHA del checkpoint, commit ni manifiesto de entrenamiento**: su
  identidad con los pesos autenticados no está demostrada.
  Siguen sin leer de esa zona los CSV grandes: `metricas_55_descriptores.csv`, `cruce_6480_moleculas.csv`,
  `linaje_pliegues_oof.csv` y `procedencia_inferencia.json`.
- **El código fuente** (≈10.000 `.py` solo en diciembre): leído por propósito y por sus informes, no línea a línea.
- **Las bases DuckDB, los pesos y `var/olfucktory/`** viven en `/Users/xavimartinezcontero/genesis-discovery`, fuera
  de las zonas leídas: sus cifras son las que midió la auditoría del 2-dic, no recálculos de los lectores.
- **No se abrió ningún ZIP a disco** (ni los diez maestros de Fragrantica, 13,3 GB, ni los de entrega), **ni ninguna
  credencial**; no apareció ninguna en los inventarios.
- **Material de terceros descargado** (Pyrfume, M2OR/M2iOR, DREAM, Kaggle, artículos y suplementos editoriales,
  páginas de portales): está declarado en los informes de origen y **no se usa como hallazgo propio**.
- **Sin red**: nada de Leonardo, OneDrive, GitHub ni Fragrantica se consultó en vivo. El último estado real conocido
  del servicio es el del **16-dic a las 20:30**.
- **MCE-06** no se toca, por decisión expresa del titular.
- **Adyacente y fuera de alcance por reparto**: el bloque SLEEP ENGINE / SIK3 / SLEEP8 del 19-oct es diseño molecular
  (docking, dinámica molecular, ADMET) pero no es olfato; está en
  `/Users/xavimartinezcontero/Documents/Codex/2026-10-19/` y lo cubre el informe `codex_oct_c`.
