# Codex, 29 de octubre a 1 de noviembre de 2026 (salvo la carpeta «-an-4»)

Base de todas las rutas: `/Users/xavimartinezcontero/Documents/Codex/`

Etiquetas: **medido** = lo he recalculado o leído en los datos; **comunicado** = lo dice un documento y no lo he comprobado; **demostrado** = hay prueba. En esta zona no hay nada demostrado científicamente.

## 1. Lo importante

1. **OLFUCKTORY es solo documentación.** No hay datos descargados, modelos entrenados ni ensayos.
2. **Hay una asignación de cálculo que caduca pronto.** Una captura del 31-oct-2026 muestra el proyecto GENESIS DISCOVERY activo en Leonardo Booster, con 40.000 horas estándar y validez del 26-oct-2026 al 26-ene-2027.
3. **No hay nada de WeightLab, CAMBRA, AQUA ni TRACE** en los textos de esta zona.
4. **Lo útil para la IAG es el método de trabajo**, no resultados (apartado 6).

## 2. Inventario (medido)

3.076 archivos, 2.241 únicos por SHA-256, 835 duplicados exactos, 1.002,9 MB. Sin node_modules, site-packages, .git, .venv ni cachés.

| Carpeta | Proyecto | Qué es |
|---|---|---|
| `2026-10-29/new-chat`, `new-chat-2` | ninguno | Vacías |
| `2026-10-29/referenced-chatgpt-conversation-this-is-an` | Monsieur Vénus | Guion V3.1, V3.2 y V3.3, y primer presupuesto |
| `2026-10-29/referenced-chatgpt-conversation-this-is-an-2` | GENESIS / acceso a Leonardo | Capturas del alta en CINECA y guía de acceso (tercero) |
| `2026-10-29/referenced-chatgpt-conversation-this-is-an-3` | Material de lectura | 50 guiones de cine en PDF, de terceros |
| `2026-10-29/referenced-chatgpt-conversation-this-is-an-5` | Monsieur Vénus | Dossier de producción y segundo presupuesto |
| `2026-10-30`, `2026-10-31` | ninguno | No existen |
| `2026-11-01/referenced-chatgpt-conversation-this-is-an` | Gestión personal | 8 capturas de cancelación de suscripciones |
| `2026-11-01/referenced-chatgpt-conversation-this-is-an-2` | OLFUCKTORY | Documentación oficial v1.0.0 a v1.4.0 |

## 3. OLFUCKTORY

Carpeta: `2026-11-01/referenced-chatgpt-conversation-this-is-an-2/outputs/`. La versión vigente es `OLFUCKTORY_v1.4.0/`.

| Versión | Requisitos (medido en los 5 ZIP) |
|---|---|
| v1.0.0 | 193 |
| v1.1.0 | 212 |
| v1.2.0 | 220 |
| v1.3.0 | 224 |
| v1.4.0 | 234 |

Comprobado en los JSON de `OLFUCKTORY_v1.4.0/registers/`:

| Dato | Resultado | Estado |
|---|---|---|
| Requisitos | 234 IDs únicos; 234 «no auditado», 234 «pendiente», 0 con evidencia | medido |
| Medidas | 146 (130 + 16); las 146 con valor, datos y modelo nulos | medido |
| Fuentes de datos | 63 candidatas, 0 adquiridas, 0 accesos | medido |
| Permisos | 819 decisiones, todas en HOLD | medido |
| Fuentes de reseñas | 3 candidatas, 39 decisiones, todas en HOLD | medido |
| Referencias / decisiones / preguntas | 95 / 28 / 31; las 31 sin resultados | medido |
| Integridad de v1.4.0 | 67 de 67 huellas de `CHECKSUMS.txt` coinciden | medido |
| Integridad de los 5 ZIP | sin errores de CRC | medido |

La validación «PASS» (2.692 comprobaciones, comunicado) es documental: IDs, enlaces y maquetación. No dice nada sobre si las ideas funcionan.

Escala: mil millones de estructuras por 400 receptores son 4×10^11 pares. A 30 s de CPU cada uno salen 3,33×10^9 horas de núcleo (cuenta comprobada; los 30 s son un supuesto del documento). Por eso se propone cribar por niveles.

## 4. Acceso a Leonardo

Capturas en `2026-10-29/referenced-chatgpt-conversation-this-is-an-2/outputs/`.

| Captura | Qué se ve |
|---|---|
| `proyecto-leonardo-verificado.png` (31-oct) | Proyecto activo, LEONARDO_B, 40.000 horas estándar, del 26-oct-2026 al 26-ene-2027 |
| `solicitud-hpc-enviada.png` (31-oct) | Solicitud de acceso enviada |
| `solicitud-hpc-pendiente.png` (31-oct) | Solicitud pendiente en ese momento |

- La documentación de OLFUCKTORY del 1-nov dice que no se asume acceso a cómputo. Las capturas muestran un proyecto concedido, pero a nombre de **GENESIS DISCOVERY** y en química computacional. No prueban que se pueda usar para otro proyecto.
- `AUDITORIA_WEIGHTLAB.md`, apartado 11.5, dice que hubo certificado SSH válido, puerto 22 inalcanzable y cero horas de GPU consumidas. **Dato NUEVO** respecto a ese apartado: el presupuesto y la fecha de caducidad. No lo contradice.
- Desde el 23-dic-2026 quedan 34 días.

## 5. Monsieur Vénus

| | Primer presupuesto (29-oct) | Segundo presupuesto (30-oct) |
|---|---|---|
| Archivo | `.../this-is-an/outputs/produccion_monsieur_venus/Monsieur_Venus_desglose_y_presupuesto.xlsx` | `.../this-is-an-5/outputs/produccion_monsieur_venus/MONSIEUR_VENUS_Presupuesto_y_plan.xlsx` |
| Coste base | 5.723.198 € | 3.987.143,25 € |
| Contingencia | 10 % | 10 % |
| Total | 6.295.517,80 € | 4.385.857,58 € |
| Jornadas | 48 | 42 + 2 de reserva |

He vuelto a sumar los capítulos del segundo y cuadra; en el primero, el total corresponde a sus capítulos más el 10 %. Son estimaciones sin ofertas. Las fuentes de financiación propuestas suman 4.001.327,99 €, faltan 384.529,58 € por asignar y lo confirmado es **0 €**. No hay productora.

Los dos presupuestos difieren en 1.909.660 € y parten de repartos de rodaje distintos. El dossier de la carpeta -an-5 es el posterior.

## 6. Útil para la IAG (método, no resultados)

| Idea | Dónde |
|---|---|
| Comparar ruta directa, por mecanismo e híbrida con las mismas particiones y presupuesto | `markdown/01_MASTER_SPEC_v1.4.0.md`, `source_materials/SOURCE-07_prompt_maestro_pegado.txt` |
| Fijar hipótesis, efecto mínimo y comparadores antes de medir | `markdown/05_REQUIREMENTS_TRACEABILITY_v1.4.0.md` (VAL-001) |
| Un test usado para elegir deja de ser test | `markdown/06`, apartado 6 |
| Separar observado, simulado y predicho; una predicción nunca asciende a medición | `SOURCE-07`, apartado 2 |
| Devolver nulo con motivo, nunca cero; permitir abstenerse | `SOURCE-07`, apartado 20 |
| Que varios modelos emparentados coincidan no es prueba independiente | requisito OPS-015 |
| Pseudoetiquetas con linaje, y comparación con y sin ellas | `markdown/12_CONTROLLED_LEARNING_v1.3.0.md` |
| Selección activa frente a aleatoria y diversa con igual presupuesto | requisito DATA-038 |
| Memoria persistente de decisiones, hipótesis y refutaciones | requisito OPS-003 |
| Tres ejes separados: alcance, implementación y evidencia | `markdown/06`, apartado 2 |
| Topes de gasto y paradas con punto de control para agentes | requisito OPS-004 |

Ninguna se ha probado en esta zona.

## 7. Cruce con WeightLab e Interacciones

No hay coincidencias en .md, .txt, .json, .csv y código de la zona. Solo hay un cruce indirecto, el de Leonardo (apartado 4): NUEVO, sin contradicción.

## 8. Lo desfavorable

- 0 datos, 0 modelos, 0 ensayos en OLFUCKTORY.
- Cinco versiones con fecha del mismo día: crecieron los requisitos, no la evidencia.
- 150 medidas (M131 a M280) se mencionan sin definición.
- El documento 05 conserva títulos con «220 requisitos» aunque el total vigente es 234.
- Una revisión de trabajo (`work/science_review.md`) define SILVER de otra forma que los documentos finales. Vale la definición final.
- Los roles no tienen persona asignada.
- La película no tiene dinero confirmado ni productora.

## 9. No leído

- Los 50 guiones y unas 107 páginas web descargadas: de terceros.
- Texto íntegro del guion Monsieur Vénus y sus versiones: obra creativa; solo miré estructura, inicio de las correcciones y recuento de cambios.
- `userdb-documento-identidad.png`: posible dato personal; no se abrió. Tampoco las demás capturas de registro ni `Synapse_registro_preparado.png`.
- Documentos 07 y 09 de OLFUCKTORY: leídos en parte (las fichas por activo y las tablas de medidas, no).
- Copias de trabajo y versiones antiguas: no se leyeron enteras.
- Scripts: solo listados, ninguno ejecutado.
- Unas 700 imágenes de maquetación.
