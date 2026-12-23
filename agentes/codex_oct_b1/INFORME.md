# Trabajo antiguo de Codex, 8 y 9 de octubre de 2026 (mitad 1)

Zona leída, solo lectura:

- R8 = `/Users/xavimartinezcontero/Documents/Codex/2026-10-08/referenced-chatgpt-conversation-this-is-an`
- R9 = `/Users/xavimartinezcontero/Documents/Codex/2026-10-09/referenced-chatgpt-conversation-this-is-an`
- `/Users/xavimartinezcontero/Documents/Codex/2026-10-08/i-want-to-make-a-product`: **vacía**, sin un solo archivo.

Etiquetas usadas:

- **Demostrado**: prueba formal o comprobación completa. En esta zona no hay ningún resultado que la merezca.
- **Medido**: hay un registro o dato incluido que contiene la cifra y yo lo he abierto. No he reejecutado nada.
- **Comunicado**: lo dice un informe y no lo he contrastado con el dato.

## 1. Lo esencial

1. Aquí no hay nada de WeightLab, Interacciones, OLFUCKTORY, AQUA ni Cognition Zero. Hay tres trabajos: **CAMBRA** con su centro privado **BRAIN**, el pódcast **Le Palace** y unas notas de **cine** para un guion.
2. Aunque la carpeta es del 8 de octubre, el trabajo llega hasta el **29 de octubre**. Lo último es `R8/outputs/repair29/`.
3. BRAIN llegó a publicar solo artículos de revista. No llegó a ser una empresa autónoma: los departamentos producían sobre todo informes internos, redes publicó cero y el aprendizaje no está demostrado.
4. Le Palace tiene guion completo en francés, en dos versiones. Vale la segunda, `Le_Palace_guion_oral_FR.docx`.

## 2. Inventario

| Concepto | Cifra |
|---|---|
| Archivos sin librerías, `.git` ni cachés | 9.852 (434,7 MB) |
| Contenidos distintos por SHA-256 | 4.241 |
| Documentos md/txt/docx/pdf/html | 1.583, de ellos 723 distintos |
| Mi mitad (líneas impares de la lista ordenada) | 792 documentos, 646 contenidos distintos |
| R8 | 9.295 archivos, 726 MB en disco |
| R9 | 557 archivos, 118 MB en disco |

Más de la mitad son copias del mismo código en distintos puntos de reparación. También hay código de librerías de terceros, excluido del recuento.

## 3. Qué hay en cada carpeta

| Ruta | Proyecto | Qué es |
|---|---|---|
| `R8/entregables/` | CAMBRA | Auditoría del 17 de octubre, con 69 fichas de trabajo, y su revisión actualizada |
| `R8/outputs/audit20/` | CAMBRA | Auditoría del 20 de octubre con datos exportados: BRAIN, app, modelos, visual |
| `R8/outputs/audit23/` | CAMBRA | Auditoría del 23 de octubre (HTML y volcados de pantallas) |
| `R8/outputs/repair18/` | CAMBRA | Reparación del 18 de octubre; contiene copia del repositorio BRAIN con sus traspasos |
| `R8/outputs/repair20/`, `repair23/`, `repair23b/`, `repair25/`, `repair27/`, `repair29/` | CAMBRA | Reparaciones sucesivas, informes y pruebas de copia. `repair29` es la última |
| `R8/work/cambra-brain/` | BRAIN | Repositorio de trabajo. `CLAUDE.md` contiene las decisiones de Xavi; `collaboration/` los traspasos |
| `R8/work/repair20/`, `repair23/`, `baseline/` | CAMBRA | Copias de código para reparar y comparar |
| `R8/work/cambra-brain/`: `DOSSIER_MEMENTO_2000.md`, `dossier_the_usual_suspects.md`, `docs/DOSSIER_12_HOMBRES_SIN_PIEDAD.md`, `outputs/dossier-the-truman-show.md`, `outputs/dossier-shawshank.md` | Guion de cine | Cinco análisis de películas del 29 de octubre |
| `R9/outputs/` | Le Palace | Guiones finales en docx |
| `R9/work/` | Le Palace | Capítulos, reescrituras, imágenes de página y `production_stats.json` |

**Aviso de privacidad.** `R8/outputs/repair23b`, `R8/outputs/repair27` y `R8/work/repair20/private-backups` contienen copias de datos de la app. No he abierto su contenido. No deben compartirse ni subirse.

### Identificadores que conviene no confundir

| App | ID | Estado |
|---|---|---|
| CAMBRA BRAIN | `6ac6f698b74e3bfcbbf01107` | Centro privado |
| CAMBRA™ (viva) | `6abc2d31e2af84c8351d6108` | La de consumo, cambra.club |
| CAMBRA™ old | `6ab01f081341449514cfed12` | Retirada: no usar nunca |

Los documentos anteriores al 15 de octubre llaman «Copy» a la app viva y «original» a la retirada. Eso está corregido en `R8/outputs/repair18/brain/collaboration/patches/claude-md-app-names.md`, pero el código conservó la clave `copy`.

## 4. Cronología de CAMBRA y BRAIN

| Fecha | Qué pasó | Etiqueta | Fuente |
|---|---|---|---|
| 8 a 13 oct | Diseño y pruebas locales entre Codex, Claude y Base44, con el motor apagado | Comunicado | `R8/outputs/repair18/brain/collaboration/` |
| 14 oct | Primer ensayo real: una llamada; el texto no pasó la revisión de calidad (C82) | Comunicado | `…/handoffs/codex-readiness-82.md` |
| 15 oct | Primera publicación autónoma (Badaboum, 12:03 UTC), retirada sola a las 22:11. 33 ejecuciones programadas seguidas | Comunicado | `…/handoffs/claude-autonomous-production-2026-10-15.md` |
| 17 oct | 1 pieza publicada, 205 de 500 llamadas, 370 candidatos, 1.152 eventos de 82 fuentes; 4 de 36 borradores aprobados a la primera en 7 días | Comunicado | `R8/entregables/CAMBRA_BRAIN_Revision_actualizada_17_octubre_2026.docx` |
| 18 oct | Auditoría profunda: 47 revisiones, 8 aprobadas; unas 50 llamadas por pieza aprobada; redes 238 → 12 → 1 → 0 publicadas | Comunicado | `R8/work/cambra-brain/collaboration/audits/2026-10-18-auditoria-profunda.md` |
| 20 oct | Auditoría: 27 de 35 ciclos con error de copia por tamaño; 221,95 € de Google reservados frente a un tope de 200 € | **Medido** | `R8/outputs/audit20/` |
| 20 oct | Reparación: copia diaria de 6.161 filas; pruebas BRAIN 2.460/2.465 y CAMBRA 1.679/1.679 | Comunicado | `R8/outputs/repair20/` |
| 23 oct | Auditoría: 7 de 8 ciclos con error de cuota de lecturas (350 en 60 s); 6 piezas, solo 1 en cinco idiomas | Comunicado | `R8/outputs/audit23/Auditoria-CAMBRA-BRAIN-23-octubre-2026.html` |
| 23 oct | Reparación: 80 encargos leídos en 32 consultas o menos; copia de 10.544 registros restaurada en un entorno aislado | Copia: **medido**. Resto: comunicado | `R8/outputs/repair23/`, `repair23b/` |
| 25 oct | 6 de 8 piezas en cinco idiomas; pruebas 2.490/2.495 | Comunicado | `R8/outputs/repair25/` |
| 27 oct | Copia de 14.237 registros; pruebas 2.494/2.499 | Copia: **medido**. Pruebas: comunicado | `R8/outputs/repair27/` |
| 29 oct | Copia de 16.202 registros en 932 fragmentos; pruebas 2.498/2.503; 8 piezas, 6 en cinco idiomas | Comunicado | `R8/outputs/repair29/` |

En las cuentas de BRAIN con cinco de diferencia (por ejemplo 2.498 de 2.503), las cinco son pruebas omitidas. En el registro del 18 de octubre que he abierto, los fallos son 0.

## 5. Cifras contrastadas con los datos incluidos

| Cifra del informe | Archivo de datos | Resultado |
|---|---|---|
| Google 221,95 € y 2.602 fotos | `R8/outputs/audit20/consumer/google-usage.json` (221951250 micros) | Coincide |
| 27 de 35 ciclos con error de copia | `R8/outputs/audit20/brain/data-BrainPipelineRun.json` | Coincide: 27 de 35 con «maximum allowed size» |
| 20 departamentos, 97 acciones, 39 filas de Apify | `departments-map.json`, `data-BrainDepartmentAction.json`, `data-BrainCollectionRun.json` (misma carpeta) | Coinciden los recuentos |
| 10.544 filas, 38 entidades, 39 lotes | `R8/outputs/repair23b/recovery-proof.json` | Coincide; el propio archivo dice `productionRestore=false` |
| 14.237 filas, 43 lotes | `R8/outputs/repair27/recovery-proof.json` | Coincide |
| 2.328 pruebas, 2.323 pasan, 0 fallan, 5 omitidas | `R8/outputs/repair18/BRAIN_FINAL_CHECKS_V2.json` | Coincide |
| Ciclo programado terminado con 9 llamadas | `R8/outputs/repair20/scheduled-run.json` | Coincide |
| Guion de 19.626 palabras y 95 fuentes | `R9/work/production_stats.json` | Coincide con la portada. Mi recuento, con títulos y notas finales incluidos, da unas 20.240: compatible |

Los 221,95 € son un contador interno de **reservas**, no una factura de Google.

## 6. Lo desfavorable

| Qué | Etiqueta | Fuente |
|---|---|---|
| BRAIN no era una agencia autónoma: 72 agentes sin herramientas configuradas y departamentos que entregan informes | Comunicado | `R8/outputs/audit20/brain/audit-report.txt` |
| Había acciones cerradas como «hechas» sin el resultado prometido | Comunicado | misma auditoría |
| Se publicaron artículos con datos falsos (La Station) | Comunicado | auditoría del 18 de octubre |
| Analítica sin consentimiento, marcada como urgente. La corrección no la he verificado | Comunicado | misma |
| Se leyeron vía Apify fuentes excluidas (RA, DICE, Fever, Shotgun): 4 ejecuciones y 95 registros. Xavi autorizó intentarlo el 19 de octubre; siguen apagadas | Comunicado | misma, y `R8/work/cambra-brain/CLAUDE.md` |
| 82 % de los rechazos por afirmaciones sin respaldo | Comunicado | misma |
| Redes: 238 propuestas y ninguna publicada | Comunicado | misma |
| La copia de seguridad no se completó ni una vez hasta el 20 de octubre | Fallos medidos; «cero copias» comunicado | `R8/outputs/audit20/brain/` |
| La reparación del 20 de octubre no bastó: el 23, 7 de 8 ciclos fallaban por cuota | Comunicado | `R8/outputs/audit23/` |
| La afinidad del 64 % que veía el usuario era genérica: salía casi igual para todos | Comunicado | `R8/outputs/audit20/consumer/report.md` |
| 0 de 1.684 sitios con foto propia | Comunicado | auditoría del 18 de octubre |
| Club, reservas y anuncios no están operativos. No hay proveedor de pago | Comunicado | `R8/outputs/audit23/`, `repair29/` |

## 7. Decisiones de Xavi recogidas en los archivos

Fuente: `R8/work/cambra-brain/CLAUDE.md`. Son las vigentes a finales de octubre; pueden haber cambiado.

- 500 llamadas de IA al día; Apify hasta 150 €/mes; Google hasta 200 €/mes.
- Club a 79 €/mes, cerrado de momento.
- Artículos de 500 palabras como mínimo.
- BRAIN solo añade sitios. No se usan proxies.

## 8. Pendiente al cerrar octubre

1. Destino externo para las copias de seguridad.
2. Exportación real de los datos de CAMBRA con la sesión propietaria.
3. Probar una restauración en producción: solo se ha hecho aislada.
4. Conciliar el contador de Google con la factura.
5. Textos legales definitivos: privacidad sigue como borrador.
6. Pagos del Club, reservas y cuentas publicitarias.
7. Ejecutores reales para los departamentos y vaciar sus colas.
8. Dos piezas sin los cinco idiomas.
9. Probar alta, acceso externo, dos cuentas, móvil y tiendas de aplicaciones.
10. Cambio de correo, borrado de cuenta y recepción real de los correos.
11. Redirección 301 de FOUND Paris.
12. Observar 24 horas seguidas sin fallos.

La auditoría del 17 de octubre deja 69 fichas con prioridad, dependencias y criterio de cierre. Sirve como lista de control, pero varias ya se atendieron en las reparaciones posteriores.

## 9. Le Palace

| Versión | Archivo | Datos |
|---|---|---|
| Primera | `R9/outputs/Le_Palace_episode_complet_FR.docx` | 21.449 palabras, 2 h 23 a 2 h 45, 16 capítulos (comunicado) |
| **Posterior, oral** | `R9/outputs/Le_Palace_guion_oral_FR.docx` | 19.626 palabras, 2 h 11 a 2 h 31, 16 capítulos, 95 fuentes |

- Texto en francés para una sola voz. Dalí se reserva para otro episodio.
- Las fuentes llevan cada una su «apoyo» y su «límite». Es lo más aprovechable del trabajo.
- Reservas del propio documento: la fecha de apertura es discutida (1 o 10 de marzo); las cifras de asistencia son publicidad del local; las relaciones íntimas y las drogas se atribuyen a quien las cuenta; no se afirma la causa de la muerte de Emaer; varios libros y emisiones solo se consultaron por su ficha.
- La duración es un cálculo por velocidad de lectura. No consta grabación.
- `R9/work/research/` está vacía. No he comprobado las fuentes en la web (sin red).

## 10. Notas de cine

Cinco análisis (Memento, Doce hombres sin piedad, Sospechosos habituales, El show de Truman y Cadena perpetua) para un thriller social de época sobre deseo y élites en París, 1995. Están guardados dentro del repositorio de BRAIN, donde es fácil perderlos. Solo he leído el inicio y la estructura; no he visto un guion propio.

## 11. Cruce con WeightLab e Interacciones

No aplica. Busqué en los 723 documentos distintos: WeightLab, WL27, WL28, OLFUCKTORY, UniMol, CIFAR, safetensors, AQUA y Cognition Zero. Cero coincidencias. Por eso no hay nada que marcar como NUEVO, YA ESTÁ o CONTRADICE.

## 12. Qué no he leído

- De los 380 traspasos distintos solo leí enteros unos pocos; del resto, la cabecera, y alguna salió cortada.
- Revisiones, encargos y documentos técnicos de BRAIN: solo título y primeras líneas.
- Colas de trabajo (`QUEUE-*`, `CONTINUOUS-QUEUE.md`): solo el principio.
- `informe-modelos.md`: el primer tercio.
- Plan del 17 de octubre: leído en dos pasadas; en la segunda omití los pasos numerados de cada ficha y las líneas muy largas quedaron cortadas.
- Le Palace: portada, primer capítulo, reservas y parte de las fuentes. No el cuerpo.
- Dossieres de cine: inicio y estructura.
- PDF, imágenes, volcados de pantalla, registros largos y código.
- Copias de datos privados, a propósito.
- `R8/work/cortado-public-page.html`: página descargada de un tercero.
- La otra mitad de la lista, que corresponde a otro agente.
