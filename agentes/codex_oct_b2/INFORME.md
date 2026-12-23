# Codex 2026-10-08 y 2026-10-09, mitad 2

Abreviaturas de ruta:
- **R8** = `/Users/xavimartinezcontero/Documents/Codex/2026-10-08/referenced-chatgpt-conversation-this-is-an`
- **R9** = `/Users/xavimartinezcontero/Documents/Codex/2026-10-09/referenced-chatgpt-conversation-this-is-an`

Etiquetas: **medido** = lo he recontado yo en los datos guardados. **Comunicado** = lo dice un informe y no lo he comprobado. **Demostrado**: no lo uso, porque aquí no hay demostraciones matemáticas.

## 1. Lo principal

1. En estas dos carpetas **no hay ciencia**: nada de WeightLab, Interacciones, OLFUCKTORY, AQUA ni TRACE. Busqué esos nombres en los documentos únicos de las dos mitades. Solo sale la palabra corriente «trace». No hay nada que cotejar con `AUDITORIA_WEIGHTLAB.md` ni con `MATRIZ_INTERACCIONES.csv`.
2. Lo que hay son dos proyectos y un trabajo suelto:
   - **CAMBRA y CAMBRA BRAIN**: guía o club de París y su motor editorial automático.
   - **Le Palace**: guion de pódcast en francés, listo para grabar.
   - **Dossieres de cine**: cinco análisis de guiones, varios sin terminar.
3. El motor editorial quedó estable: 144 ciclos seguidos sin error de etapa entre el 24 y el 26 de octubre (medido).
4. Lo débil: ningún cierre de tarea de los departamentos se verificó (0 de 81), ninguna pieza tuvo aprobación humana y el Club no puede cobrar.
5. El último estado que consta es del 29 de octubre de 2026. No he mirado la web ni las apps en vivo.

## 2. Inventario

| Dato | Valor (medido) |
|---|---|
| Archivos, sin node_modules, .git ni cachés | 9.852 |
| Tamaño | 434.683.893 bytes |
| Contenidos únicos por SHA-256 | 4.241 |
| Documentos .md .txt .docx .pdf .html | 1.583, de ellos 723 únicos |
| Mitad 2 (líneas pares) | 362 documentos únicos, 7.883.422 bytes |

El reparto se hizo sobre la lista ordenada de documentos únicos (primera copia de cada uno).

| Carpeta | Proyecto | Qué es |
|---|---|---|
| `R8/entregables` | CAMBRA BRAIN | Auditoría y plan del 17 oct, con 69 fichas de trabajo (docx) |
| `R8/outputs/repair18` | CAMBRA y BRAIN | Reparación del 18 oct y copia del código con 233 notas de colaboración de mi mitad |
| `R8/outputs/audit20` | CAMBRA y BRAIN | Auditoría del 20 oct, con pruebas aisladas y estudio de modelos |
| `R8/outputs/repair20` | CAMBRA y BRAIN | Reparación del 20 oct y primera copia de seguridad completa |
| `R8/outputs/audit23` | CAMBRA y BRAIN | Auditoría del 23 oct (html) y textos de pantalla |
| `R8/outputs/repair23`, `repair23b`, `repair25`, `repair27`, `repair29` | CAMBRA y BRAIN | Reparaciones sucesivas; 23b y 27 traen copias restauradas de los datos |
| `R8/work/repair20`, `R8/work/repair23`, `R8/work/cambra-brain`, `R8/work/baseline` | CAMBRA y BRAIN | Código de trabajo |
| `R8/work/cambra-brain/DOSSIER_MEMENTO_2000.md` y otros cuatro | Dossieres de cine | Análisis de guiones con fecha 29 oct |
| `R9/outputs`, `R9/work` | Le Palace | Guion final, borradores y estadísticas |
| `/Users/xavimartinezcontero/Documents/Codex/2026-10-08/i-want-to-make-a-product` | Ninguno | Vacía |

`outputs/repair27/restored-brain-2026-10-27` y `outputs/repair23b/restored-brain-2026-10-23` contienen **datos privados**. Aquí solo doy recuentos.

## 3. CAMBRA y BRAIN: cómo está montado

| App | Identificador | Estado según los documentos |
|---|---|---|
| CAMBRA (cambra.club) | `6abc2d31e2af84c8351d6108` | Viva. Los documentos antiguos la llaman «copy» |
| CAMBRA BRAIN | `6ac6f698b74e3bfcbbf01107` | Privada, solo administrador |
| CAMBRA old | `6ab01f081341449514cfed12` | Retirada. No tocar |

BRAIN lee fuentes, redacta, revisa y publica una edición. CAMBRA la lee. BRAIN nunca escribe en CAMBRA.

### Decisiones de Xavi registradas

Están en `R8/outputs/repair18/brain/collaboration/decisions/` salvo que se indique otra cosa. Son citas del registro de Claude, no las he contrastado con los chats.

| Fecha | Decisión |
|---|---|
| 16 oct | Club a **79 €/mes** con Stripe, por solicitud. Sustituye a 69 €/mes, 690 €/año y 100 € de matrícula, «nunca aprobados». Sigue cerrado: solo lista de espera |
| 16 oct | Tope de 500 llamadas al modelo al día (en `R8/outputs/repair18/brain/CLAUDE.md`) |
| 16 oct | Leer Shotgun, DICE y RA solo si lo permiten. Resultado: bloqueado hasta tener permiso |
| 17 oct | Catálogo automático con criterio de gusto; Sezame como fuente de descubrimiento |
| 17 oct | Se repite la prohibición de leer Shotgun, DICE, RA y Fever automáticamente |
| 17 oct | Los departamentos «han de hacer cosas», no informes |
| 18 oct | Google Places: **200 € al mes** como máximo (comentario en `R8/work/repair20/consumer/base44/functions/places-api/google-photos.mjs`, línea 18) |

Esto aclara dos cifras que se contradicen entre documentos: el precio vigente es 79 €/mes y el tope de Google, 200 €. Las cifras de 69 €, 20 € y 300 € son anteriores o de otros textos.

## 4. Comprobaciones contra los datos

### 4.1 Copias de seguridad de BRAIN

| Copia | Archivos | Filas que cuento | Filas del informe |
|---|---|---|---|
| `R8/outputs/repair23b/restored-brain-2026-10-23` | 38 | 10.544 | 10.544 |
| `R8/outputs/repair27/restored-brain-2026-10-27` | 38 | 14.237 | 14.237 |

- El hash del manifiesto y el de la prueba de recuperación coinciden como texto. No recalculé el hash.
- Los fragmentos del 27 cuadran (745). En la del 23 hay 487 en el archivo y 485 declarados; no sé la causa.
- Ambas pruebas dicen `productionRestorePerformed=false`: la copia se reconstruyó en local, **nunca se ensayó sobre producción**.
- Las 6.161 filas del 20 oct y las 16.202 del 29 oct son solo comunicadas.

### 4.2 Motor, 15 a 27 de octubre (`BrainPipelineRun`)

| Medida | Valor (medido) |
|---|---|
| Ciclos | 578: 574 terminados, 2 fallidos, 1 omitido por ocupado, 1 en curso |
| Ciclos con error en alguna etapa | 75 (13 %), casi todos marcados como terminados |
| Con error por día | 18 oct: 18 de 47. 19: 3 de 48. 20: 18 de 52. 21: 11 de 48. 22: 14 de 48. 23: 10 de 53 |
| 24, 25 y 26 oct | 0 de 48 cada día: 144 ciclos seguidos limpios |
| Llamadas al modelo | 2.477 en total; de 199 a 263 por día completo, salvo 146 el 18 |

Los informes dejaban pendiente «observar 24 horas». Estos datos lo cumplen, aunque ningún informe que leí lo dice. Coincide con la reparación del 23, pero no prueba por sí solo que sea la causa.

### 4.3 Producción editorial (copia del 27 oct)

| Medida | Valor (medido) |
|---|---|
| Ediciones | 81. Piezas en la última: 8 |
| Títulos distintos | 24, algunos variantes del mismo tema |
| Aprobaciones y retiradas | 31 y 7, todas de `ai_policy`; **0 humanas** |
| Revisiones de IA | 32 aptas de 114 (28 %) |
| Motivo principal de rechazo | Afirmaciones sin apoyo: aparece 61 veces |
| Llamadas por aprobación | Unas 80, contando todo el uso del motor |
| Traducciones | 123 registros: 79 idiomas aceptados y 164 rechazados, contando todas las versiones |
| Motivo principal de rechazo al traducir | Números cambiados (78 solo por eso) |
| Última edición del 27 oct | 6 de 8 piezas con cinco idiomas; faltan en y fr en cocina francesa, y en en Kurt Schwitters |
| Sitios propuestos | 585: 259 aceptados y 326 rechazados |
| Radar Apify | 60 registros del 17 al 23 oct, 4,18 USD **reservados** (no es factura) |

18 de los 60 registros del radar llevan la nota «Ejecución lanzada fuera del programador de BRAIN».

### 4.4 Departamentos (`BrainDepartmentAction`)

| Resultado | Acciones (medido) |
|---|---|
| Hechas | 285 de 513 (56 %) |
| Rechazadas por cola llena | 115 de 215 tareas |
| Cierres de tareas | 81, todos en `needs_human`; ninguno verificado |
| Entregables | 35, todos hechos: archivos internos |

Hacen encargos y archivos internos. No hay prueba de que resuelvan trabajo real de fuera.

### 4.5 CAMBRA

| Dato | Valor | Etiqueta | Fuente |
|---|---|---|---|
| Google, octubre | 221,95 € reservados y 2.602 fotos, sobre un tope de 200 € | medido en el registro; no es factura | `R8/outputs/audit20/consumer/google-usage.json` |
| Afinidad | 64 % idéntico para cualquier sitio con el mismo rasgo tras tres «Me interesa» | medido por ellos; vi el resultado guardado | `R8/outputs/audit20/consumer/isolated-probes.json` |
| Respaldo de la revista | Aceptaba una edición del año 2000 | igual | igual |
| Pago del Club | El servidor rechaza siempre el pago; sin proveedor | comunicado | `R8/outputs/audit20/consumer/report.md` |
| Analítica sin consentimiento | Apagada en el código | visto en código, no en producción | `R8/work/repair20/consumer/src/api/base44Client.js` |

Los fallos de afinidad, respaldo y espera sin límite figuran como corregidos el 20 oct (comunicado).

### 4.6 Pruebas de software

| Registro | Resultado | Etiqueta |
|---|---|---|
| brain58, 13 oct | 898: 896 correctas, 2 pendientes | registro visto (`R8/work/cambra-brain/outputs/cambra-pruebas-58.txt`) |
| brain61, 13 oct | 1.101 de 1.101 | registro visto (`R8/outputs/brain61-final-all-tests.log`) |
| brain63 | 1.159 de 1.159 | registro visto (`R8/outputs/brain63-all-tests.log`) |
| c89, 15 oct | 1.921 de 1.921 | registro visto (`R8/outputs/c89/tests.log`) |
| BRAIN, 18 oct | 2.328: 2.323 correctas, 5 omitidas | registro visto (`R8/outputs/repair18/BRAIN_FINAL_CHECKS_V2.json`) |
| BRAIN, 29 oct | 2.503: 2.498 correctas, 5 omitidas | comunicado |
| CAMBRA, 29 oct | 1.686 | comunicado |

No ejecuté ninguna prueba. De los 60 archivos del manifiesto final de BRAIN del 20 oct, 53 coinciden con `R8/work/repair20/brain` y 7 no: `orchestrator`, `translate`, sus copias, el empaquetador y dos pruebas. Así que esa carpeta **no es exactamente la versión del manifiesto**; no sé cuál es más nueva.

## 5. Cronología

| Fecha | Hecho (comunicado salvo que se diga) |
|---|---|
| 8-9 oct | Primer piloto: dos llamadas; el revisor pidió cambios |
| 13 oct | Prueba de exclusión con Actors: un ganador por ronda en 5 rondas de 20. `upsert` no la garantiza: 20 contendientes dieron 4 filas |
| 15-16 oct | Despliegue autorizado, motor cada 30 minutos, tope de 500 llamadas |
| 17 oct | Auditoría con 69 fichas |
| 18 oct | Auditoría de Claude: un artículo vivo con datos falsos, 95 registros de fuentes vetadas, 0 de 1.684 sitios con foto real |
| 20 oct | Auditoría: 0 copias completas y 27 de 35 ciclos con error de copia. Reparado ese día con la primera copia, de 6.161 filas |
| 23-29 oct | Cinco reparaciones: copias, traducciones, revisión, pantallas |
| 29 oct | 8 piezas publicadas, 6 con cinco idiomas; 4 variantes pendientes |

## 6. Le Palace

| Dato | Valor |
|---|---|
| Versión vigente | `R9/outputs/Le_Palace_guion_oral_FR.docx` (9 oct, 07:09) |
| Versión anterior | `R9/outputs/Le_Palace_episode_complet_FR.docx`, idéntica por SHA a `R9/work/Le_Palace_version_precedente.docx` |
| Extensión | 16 capítulos y 19.626 palabras. A 145 por minuto, 2 h 15 min (medido) |
| Fuentes | 95 identificadores en `R9/work/edited_manuscript.json` (medido) |

Lo bueno: cada fuente lleva su límite escrito y los relatos sensibles se atribuyen a quien los cuenta. Lo pendiente: varios libros no se leyeron enteros, algunos artículos eran de pago y se vieron en parte, y las fuentes discrepan en fechas como la apertura del local. El propio guion lo avisa.

La duración es un cálculo por número de palabras. No consta grabación.

## 7. Dossieres de cine

| Película | Ruta | Estado |
|---|---|---|
| Memento | `R8/work/cambra-brain/DOSSIER_MEMENTO_2000.md` | Completo: 11 apartados. El último da 12 principios para un thriller social ambientado en París en 1995 |
| Cadena perpetua | `R8/work/cambra-brain/outputs/dossier-shawshank.md` | Cortado: acaba en «END CHUNK 3», dentro del escena por escena |
| El show de Truman | `R8/work/cambra-brain/outputs/dossier-the-truman-show.md` | Llega al apartado 9; faltan los finales que sí tiene Memento |
| Sospechosos habituales | `R8/work/cambra-brain/dossier_the_usual_suspects.md` | Cortado: acaba en «PART2», tras la estructura |
| Doce hombres sin piedad | `R8/work/cambra-brain/docs/DOSSIER_12_HOMBRES_SIN_PIEDAD.md` | Cortado: acaba en «NEXT», tras personajes |

Parecen material para un guion propio, pero están guardados dentro del código de BRAIN. No he encontrado ese guion en esta zona.

## 8. Pendiente según los propios informes

1. Exportar y recuperar de verdad la copia de CAMBRA con la sesión del propietario.
2. Sacar las copias fuera de la plataforma y ensayar una restauración completa.
3. Comparar los 221,95 € reservados con la factura real de Google.
4. Textos legales definitivos: los del alta son provisionales.
5. Pago del Club: Stripe, avisos firmados, bajas y devoluciones.
6. Cambio de correo y borrado de datos sin intervención manual.
7. Decidir qué hacer con los 95 registros de RA, DICE, Fever y Shotgun, y pedir acceso formal.
8. Ejecutores reales para las tareas de los departamentos.
9. Prueba con dos cuentas reales, móvil y tiendas.
10. Traducciones pendientes.
11. Le Palace: verificar las reservas y grabar.
12. Terminar o archivar los cuatro dossieres incompletos.
13. Confirmar si se guardaron los 90 archivos locales de Claude que el 18 oct estaban sin guardar.

## 9. Qué no he leído entero

| Qué | Por qué |
|---|---|
| 233 notas de `R8/outputs/repair18/brain/collaboration` | Solo la cabecera de cada una (unos 400 caracteres) |
| `R8/work/repair20/brain/src/collaboration/HANDOFF.md` (156 KB) | Líneas 1-259 enteras; del resto, los títulos |
| `CONTINUOUS-QUEUE.md`, `QUEUE-72.md` y entregas base44 y codex de `R8/work/repair20/brain/src/collaboration` | Principio o títulos de las colas; entregas sin leer. Son historial de octubre |
| `CLAUDE.md` y `docs/*` de BRAIN | Unos 9 KB del primero y 2,6 KB de cada uno de los otros |
| `AGENTS.md` de CAMBRA (61 KB, dos copias) | Sin leer: la auditoría del 20 dice que mezcla cifras superadas |
| Textos de pantalla de `R8/outputs/audit23` y `audit20/visual` | Solo el principio de algunos |
| Guion de Le Palace | Inicio, índice y parte de las fuentes; no los 16 capítulos |
| Dossieres de cine | Principio, títulos y final |
| `R8/outputs/c89/before`, `R8/work/baseline` | Versiones anteriores, sin leer |
| Código, imágenes y registros | Solo lo necesario para comprobar cifras |
| PDF de `audit_document/render_final` y `audit20/render-*` | Son impresiones de los docx ya leídos |
| `R8/work/cortado-public-page.html` | Página descargada de terceros, descartada |

Las apps y la web en vivo no se han consultado. Las líneas impares corresponden a la mitad 1.
