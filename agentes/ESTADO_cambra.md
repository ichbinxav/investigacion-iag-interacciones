# CAMBRA: estado consolidado

Fecha de redacción: 23-dic-2026. Alcance: CAMBRA (web, producto, textos, cuentas, negocio) y sus variantes. El último material de producto encontrado es del **29-oct-2026**: nada de lo que sigue describe el estado vivo de las aplicaciones en diciembre.

## 0. Cómo leerlo

Etiquetas:
- **Demostrado**: comprobado directamente en el archivo original, en Git o en los datos (por mí o por un lector que lo abrió).
- **Medido**: número que sale de un registro bruto o de un recuento de datos.
- **Comunicado**: lo afirma un informe o un documento; no hay registro bruto que lo respalde a la vista.

No se ha ejecutado ninguna prueba de software ni se ha abierto ninguna web.

Abreviaturas de ruta:
- `C` = `/Users/xavimartinezcontero/Documents/Codex`
- `P1P5` = `C/2026-08-11/vam/work/cambra-global-p1-p5` (repo de CAMBRA Pagos)
- `FIX` = `C/2026-08-23/contin-a-el-proyecto-cambra-desde/work/cambra-final-fix`
- `LIVE` = `C/2026-08-23/contin-a-el-proyecto-cambra-desde/work/cambra-live-20260910`
- `S13` = `C/2026-09-13/deep-research-plugin-deep-research-work`
- `T3` = `C/2026-09-17/referenced-chatgpt-conversation-this-is-an-3`
- `B` = `C/2026-10-04/entra-en-cambra-el-copy-el`
- `R8` = `C/2026-10-08/referenced-chatgpt-conversation-this-is-an`
- `O17` = `C/2026-10-17/referenced-chatgpt-conversation-this-is-an-2/outputs`
- `INF` = informes de lectores en `agentes/codex_*/INFORME.md`

## 1. Qué es

CAMBRA no es un producto: es una marca que ha tenido **cuatro productos sucesivos en cuatro meses**. Todos usan Base44; Stripe aparece como proveedor previsto.

| Etapa | Producto | Fechas | App / dominio | Estado al final del material |
|---|---|---|---|---|
| 1 | **CAMBRA Pagos**: audita lo que un comercio paga por cobrar con tarjeta y cobra una parte del ahorro | jul a 13-sep | App `6a16288b833b3c26d7ac1fab`, cambra.global, repo `ichbinxav/cambra-global` | Su propia puerta de lanzamiento dice `NOT_GO_READY`; sin continuidad después |
| 2 | **CAMBRA Secure / CHECK-IN**: evitar cuentas impagadas en restaurantes | 13 a 17-sep | Documentos, demo y landing | Sustituido |
| 3 | **CAMBRA recompensas / fidelidad / Discovery** para hostelería | 17 a 28-sep | App `6aa7c54f72bb6e61324a5930` y copia `6ab01f081341449514cfed12` | Sustituido; la copia es hoy «CAMBRA old», retirada |
| 4 | **CAMBRA™ City Club**: guía de París, revista y club (de pago, pero **apagado**) | oct | App `6abc2d31e2af84c8351d6108`, cambra.club | **La viva.** Revista publicada; Club cerrado con lista de espera |

> **(corregido 23-12, conversaciones)** La etapa 4 **no es un club de pago**: el **5-oct a las 19:37** el
> usuario decidió **lanzar gratis** (Discovery, listas y Social abiertos) y conservar todo lo de pago
> apagado hasta que él diga «OPEN MEMEBERSHIP»: «Este cambio NO ES UN PIVOT FUERA DE MEMBERSHIP. Es una
> estrategia de lanzamiento.» Las admisiones del Club quedaron para **enero de 2027**. Verificado en el
> original (`codex_breve/1004_01a108ba…`, mensaje del usuario). Detalle en `ESTADO_CONVERSACIONES.md` §1.
> Las etapas 2 y 3 de esta tabla son además **un solo producto y una sola app**, creada el 14-sep.
| 4b | **CAMBRA BRAIN**: motor editorial privado que alimenta la revista | 8 a 29-oct | App `6ac6f698b74e3bfcbbf01107`, repo `ichbinxav/cambra-brain` | Funcionando el 26/27-oct |

**En ninguna etapa hay clientes de pago, socios firmados ni ingresos demostrados.**

## 2. Cronología

| Fecha | Hecho | Etiqueta |
|---|---|---|
| 9-jul | Cierre de CAMBRA Pagos con «326.108 € de ahorro» (cifra no real, ver 5) | Demostrado que no es real |
| 11 a 12-ago | Versiones 0.90 a 0.95; 2.061 a 2.178 pruebas | Comunicado |
| 17-ago | v0.97 recibe NO-GO de una auditoría independiente; v0.98 | Comunicado |
| 20-ago | Foto de producción: 18 marcas (12 no demo), 30 diagnósticos, 0 tarifas observadas en extractos | Medido |
| 22 a 27-ago | Tabla de tarifas v4: NO-GO y luego cargada, pero inactiva | Demostrado |
| 8 a 10-sep | Último gran bloque de código de Pagos (41 commits el 9-sep, 103 el 10-sep) | Demostrado (Git) |
| 10 a 11-sep | Campaña a proveedores de pago: 15 correos enviados y 14 programados | Comunicado (auditoría del buzón) |
| 13-sep | Giro a Secure / CHECK-IN; último trabajo real en el repo de Pagos: una demo de check-in | Demostrado (Git) |
| 17 a 21-sep | Giro a recompensas; especificación V1.3; modelo del año 1 | Demostrado |
| 27 a 28-sep | Discovery y ampliación del catálogo a varios destinos | Demostrado |
| 4 a 7-oct | City Club de París, bloques hasta el 57 | Demostrado |
| 8-oct | Empieza BRAIN | Demostrado |
| 15-oct | El usuario autoriza publicar; primera publicación autónoma | Demostrado |
| 17 a 18-oct | Dos revisiones críticas; precio 79 € y topes de gasto | Demostrado |
| 20 a 23-oct | Averías: copia de seguridad (27 de 35 ciclos) y cuota (7 de 8 ciclos) | Medido |
| 23-oct | Último dato del radar de redes; no vuelve a recoger | Medido |
| 24 a 26-oct | 144 ciclos editoriales sin error | Medido |
| 29-oct | Última entrega de BRAIN | Demostrado |
| nov a dic | Sin trabajo de producto CAMBRA; solo la marca legal en un material ajeno | Demostrado en lo leído |

## 3. Resultados que se sostienen

### CAMBRA Pagos
| Resultado | Ruta | Etiqueta |
|---|---|---|
| El código publicado el 10-sep (`08a78a9`) es la línea oficial de Git: mismo árbol que el commit equivalente de `origin/main` | `LIVE`, `P1P5` | Demostrado |
| 4.915 pruebas en 354 archivos el 8-sep | `FIX/.release-evidence/vitest-raw.json` | Medido |
| 4.950 pruebas en 358 archivos el 9-sep | `INF` (ago_b, sep) | Comunicado |
| Tabla v4: 548 filas, 30 países, 18 proveedores; 320 con URL y cita; 288 aptas para cálculo | `INF` (ago_b) | Medido |
| Seguridad y calidad: 130 candidatos de fallo, 35 verificados, 14 arreglados (incluidos los 3 críticos) | `INF` (ago_b) | Comunicado |
| SEO: de 132 páginas indexables a 14 en el sitemap | `INF` (ago_b) | Comunicado |

### Secure, CHECK-IN y recompensas
| Resultado | Ruta | Etiqueta |
|---|---|---|
| Stripe documenta guardar una tarjeta presencial sin cobrar y cargarla después; es un «sí condicionado», porque prohíbe el cobro de deudas y revisa servicios financieros | `S13/Informe_CAMBRA_Secure_Stripe_y_alternativas.md` | Comunicado (cita documentación pública) |
| Especificación V1.3 completa y construible | `T3/outputs/CAMBRA_V1_Master_Spec_v1.3.md` | Demostrado que existe |
| Catálogo del 28-sep: 4.004 sitios, 1.357 altas nuevas; 771 con fuente | `C/2026-09-28/referenced-chatgpt-conversation-this-is-an/outputs/` | Medido |

### City Club y revista
| Resultado | Ruta | Etiqueta |
|---|---|---|
| Bloque 57: 1.375 pruebas, 0 fallos | `B/work/audit57/final-verification.json` | Comunicado (el registro bruto estaba en `/tmp`) |
| Catálogo de París: 1.589 fichas, 1.585 recomendables, 35 colecciones | `INF` (oct_a) | Medido |
| Navegación interna 199 a 355 ms; primera carga 3.562 ms | `B/work/audit55/browser-measurements.json`, `INF` (oct_a) | Medido |
| App publicada en cambra.club; última versión del material `aef906e8`, 23-oct | `R8/outputs`, `INF` (oct_b2, oct_c) | Comunicado |
| 1.686 de 1.686 pruebas, 23-oct | `INF` | Comunicado |
| Vídeo de marca de 6 s terminado y fotografías entregadas | `B/outputs` | Demostrado que existen |

### BRAIN
| Resultado | Ruta | Etiqueta |
|---|---|---|
| Publica solo: 81 ediciones; la última con 8 piezas | `R8/outputs/repair27/restored-brain-2026-10-27` | Medido (recuento propio) |
| 578 ciclos: 574 terminados, 2 fallidos, 1 omitido, 1 en curso; 0 errores en los 144 del 24 al 26-oct | Misma ruta | Medido |
| Copia de seguridad descargada y verificada en local | `R8/outputs/repair27` | Comunicado; los datos restaurados existen |
| Suite del 18-oct: 2.323 correctas y 5 omitidas de 2.328 | `INF` (oct_c) | Medido |
| Suite del 29-oct: 2.498 de 2.503 | `R8/outputs/repair29` | Comunicado |
| Colecciones: de 2.004 a 1.166 ms | `INF` | Comunicado |

## 4. Resultados desfavorables

**Negocio**
- Pagos: 0 clientes de pago probados, 0 tarifas observadas en los 8 extractos y ningún caso completo de consentimiento a factura.
- Campaña a proveedores: 1 respuesta humana y 4 automáticas de 15 envíos, medido solo unas horas después. Riesgo regulatorio en Francia (IOBSP/ORIAS) sin resolver.
  **(corregido 23-12, conversaciones)** «No hay lectura posterior» es falso y la campaña fue mucho mayor:
  el 10-sep constan **59/59 proveedores cubiertos y 80 direcciones intentadas** por Outlook (verificado en
  `codex_breve/0909_01a08733…`), más formularios y unas 50 invitaciones de LinkedIn, y **hubo seguimiento
  del 11 al 16-sep** con unas 20 empresas que contestaron, derivaron o abrieron incidencia (Paybyrd, Nexi
  Checkout, Nexi Alemania, Dojo, easypay, Worldpay, Checkout.com, Viva.com…). Por tanto el pendiente de
  §7 **no es «responder al único contacto humano»**, sino cerrar **varios hilos y reuniones a medias**.
- El propio estudio de Pagos concluye «prometedor pero sin demostrar».
- Club: 0 socios firmados en el material leído. Pago sin conectar (`payment_provider` nulo).
- Siete modelos de precio en un mes y modelos financieros incompatibles entre sí.
- BRAIN: 3 prospectos de alianza, ninguno es un acuerdo. Campañas de anuncios de 560 €: solo propuesta, no publicadas.

**Técnica y calidad**
- Pagos: `NOT_GO_READY`, 12 requisitos pendientes, 8 de 8 sellos sin emitir, 892 pruebas de aceptación sin ejecutar, 20 requisitos críticos incumplidos (`FIX/config/intelligence`, demostrado).
- Alrededor del 32 % de las pruebas de Pagos solo miran texto (comunicado). Un número alto de pruebas no equivale a producto probado.
- App de recompensas el 18-sep: 206 entidades, 60 funciones y 0 registros; 34 de 50 verificadores pasan.
- BRAIN: 32 de 114 revisiones aptas y 61 rechazos por afirmaciones sin apoyo. **Las 31 aprobaciones son de IA; ninguna humana.**
- La revisión del 17-oct vio eventos de Metz, Aix-en-Provence y Gwangju colocados en barrios de París, posibles duplicados y seis de los siete días siguientes sin plan (`R8/entregables/CAMBRA_BRAIN_Revision_actualizada_17_octubre_2026.docx`). No verifiqué si quedó corregido.
- 0 de 1.684 sitios con foto propia (comunicado).
- **El radar de redes se paró el 23-oct** (medido, hallazgo de esta consolidación): última recogida a las 16:10 UTC y último análisis a las 21:07 UTC; cero actividad el 24, 25 y 26. El motor editorial siguió. Los informes del 25, 27 y 29 no lo mencionan.
- La exportación real de los datos de CAMBRA (no de BRAIN) nunca se hizo.

**Seguridad y cumplimiento**
- Tres claves pegadas en un chat (Google, Open Places y Powens de pruebas), con aviso de rotarlas y sin constancia de que se hiciera (`B/work/audit39/baseline/CAMBRA_DISCOVERY_HANDOFF.md`, sección 24).
- El 21-ago el repo de Pagos era público, con `main` sin proteger y un posible token antiguo. Sin constancia de cierre.
- Textos legales del Club provisionales; cambio de correo y borrado de cuenta manuales (auditoría del 23-oct).

## 5. Contradicciones y versión buena

| Contradicción | Decisión | Base |
|---|---|---|
| Precio del Club: 69 €/mes, 690 €/año y 100 € de alta, o 79 €/mes | **79 €/mes**. Los otros «nunca aprobados» | `R8/outputs/repair18/brain/collaboration/decisions/club-seo-2026-10-16.json` |
| Cuál es la app buena | **`6abc2d31…`**. `6ab01f…` está retirada | `launch-2026-10-15.json` (misma carpeta) |
| City Club «nunca publicado» o publicado | **Publicado** desde mediados de octubre. Lo primero vale solo hasta el 7-oct | Comparación de `INF` oct_a con `R8` |
| Topes de gasto: 150 € conjuntos, o Google 200 € y Apify 150 € | **Google 200 €, Apify 150 €, 500 llamadas/día**. El techo conjunto es anterior, del mismo 18-oct | `R8/work/cambra-brain/CLAUDE.md` |
| Google: 181,39 € o 221,95 € | **221,95 €**, lectura posterior del mismo contador. Son reservas internas, no factura | `O17`, `INF` |
| «El radar sigue después del 23-oct», pero no hay datos | **Estaba parado, al menos hasta el 26-oct**. Causa muy probable: el código exige una fecha de caducidad que solo el usuario puede renovar en los secretos de Base44 | `R8/work/repair23/brain/base44/functions/brain-discovery/lib/service.mjs`, líneas 182 a 197, y datos restaurados |
| Bloque 55: informe con 1.246 pruebas y 0 fallos; registro local con 1.234 y 4 fallos | **No probado como verde.** El registro es 14 minutos anterior al informe, así que pudo arreglarse. Lo supera el bloque 57 | `B/work/audit55/local-full-tests55.log` |
| Pagos: versión publicada o repositorio | **Son la misma línea.** Buena: `origin/main` (`212ce155`) | Git en `P1P5` y `LIVE` |
| Las 4.915 pruebas ¿son de la versión oficial? | **No exactamente.** Son de `3ecabc43`, commit local que no está en `origin/main` y con cambios sin confirmar. Puede haber trabajo sin subir | Git en `FIX` |
| «326.108 € de ahorro» | **No real.** Extrapola a un año 19 movimientos de prueba de Stripe de 2 días | `C/2026-08-03/cambra-project-handoff-notes/outputs/CIERRE_CAMBRA_09jul2026.md` |
| Solicitud YC: 27 análisis, 3 clientes de pago, ingresos de agosto y septiembre, sociedad constituida el 15-jul | **No usar.** El documento las marca en rojo como no verificadas. La fecha de constitución requiere papel oficial | `C/2026-09-06/estoy/work/master-v3-source.md` |
| «Cinco comercios reales» (9-sep) o pre-lanzamiento sin cartera (10-sep) | **Pre-lanzamiento, sin cartera demostrada.** No localicé el pasaje literal de los cinco; donde aparecen cinco comercios es como objetivo de prueba | `C/2026-09-09/l/outputs/CAMBRA_Paquete_Outreach_PSP_Launch10_INDICE_2026-09-10.md`, línea 96 |
| Mercados de Pagos: 30, 33 o 10 | **10** en la puerta de lanzamiento (ES IT PT GB GR HR DE PL CZ CY). 30 es la cobertura de la tabla de tarifas | Auditoría previa al lanzamiento del 20-ago en `P1P5` |
| Precio de Pagos | **25 % del ahorro durante 24 meses**, configurado pero sin aprobación legal (`recoverEconomicsV2LegalApproved: false`) | `P1P5/config/product-policy.json` |
| Plan financiero: 26,0 M€ o 5,8 M€ con 5.000 locales; año 1 de 376.146 € | **Ninguno vale como previsión.** Son hipótesis de productos ya sustituidos | `S13/outputs`, `C/2026-09-21/referenced-chatgpt-conversation-this-is-an/outputs` |
| Demo con 50.230 € de ~~coste~~ **ahorro** anual **(corregido 23-12, conversaciones)** | **Demostración sin datos reales.** Son **ahorro** combinado (45.909,60 online + 4.320 en tienda), no coste: la propia hoja lo llama «COMBINED SAVINGS». Verificado en el original | `C/cambra-report-verificado-demo*.png`; `codex_breve/0803_019fc89f-fc8d…` |

**Sin resolver sin conexión**
1. A qué app apunta hoy `cambra.global`. En agosto era Pagos; el encabezado del traspaso del 27-sep la asigna a `6ab01f…`, hoy retirada; el informe de publicación de esa carpeta dice que solo había vista previa.
2. Si el repo de Pagos sigue público.
3. Si el radar se renovó después del 26-oct.
4. La factura real de Google. **(corregido 23-12, conversaciones)** **Apify ya no está sin resolver:** el
   **1-nov a las 13:21** el usuario mandó quitar el plan general y Codex lo canceló; última factura
   **0,00 USD**, activo hasta el **17-nov** y después plan gratuito con 7 días de retención (verificado en
   `codex_breve/1101_01a19707…`). Consecuencia: no hay gasto abierto, pero **el radar social de BRAIN se
   queda sin plan**, así que el tope de 150 € de §5 ya no aplica. **Gasto que sí sigue abierto: Instantly**
   (baja pedida el 1-nov y **no completada**; cargos de 144 USD y 78,26 € en octubre y 36 buzones), más
   Mimika, Apollo y la cuenta de Apple para desarrolladores. Ver `ESTADO_CONVERSACIONES.md` §2.

## 6. Decisiones tomadas

Del usuario, según los registros de decisiones:
- **15-oct**: publicar en cambra.club. Éxito principal: personas que vuelven y guardan planes. La IA contrasta y publica sin aprobación humana por pieza. Presupuesto publicitario inicial cero. Sin dominios nuevos. Web ahora, tiendas de Apple y Google más adelante. Sin reservas automáticas.
- **Club**: solicitar, validar a mano y después pagar. 79 €/mes, Stripe, cerrado con lista de espera. Concierge aplazado. Revista abierta a buscadores.
- **18-oct**: 500 llamadas/día, Google 200 €, Apify 150 € y radar activo después del 23-oct.
- **19-oct**: publicar BRAIN y CAMBRA. Autoriza intentar cuatro fuentes de eventos sin proxies; seguían apagadas, y dos de ellas prohíben el acceso automatizado.
- **Prohibido**: compras, anuncios, reservas, usar la app antigua y que BRAIN escriba en CAMBRA.

Del producto anterior:
- Los proveedores de pago no compensan a CAMBRA; solo paga el comercio.
- El programa de agentes de 100 € se retiró el 20-sep.

No consta una decisión escrita de **cerrar** CAMBRA Pagos. Simplemente se dejó.

## 7. Pendiente

| Área | Qué falta |
|---|---|
| Seguridad | Rotar tres claves; visibilidad y protección del repo; token antiguo; destino de cambra.global |
| Operación de BRAIN | Estado desde el 29-oct; radar; conciliar gasto; destino externo de copias, que debe elegir el usuario |
| Datos de CAMBRA | Primera exportación real con sesión del propietario y ensayo de restauración |
| Club | Textos legales, Stripe, primeros socios, dos cuentas reales, móviles, cambio de correo y borrado |
| Calidad editorial | Ubicación de eventos, duplicados, fotos propias y alguna revisión humana por muestreo |
| Piloto de enero de 2027 | Previstos 1 hotel, 8 restaurantes, 3 locales de noche, 2 de bienestar, 3 de cultura y unos 100 miembros; ninguno firmado en lo leído |
| Pagos | Decidir si se archiva; responder al único contacto humano si no se hizo; salvar o descartar `3ecabc43` |
| Empresa | Documento oficial de constitución de la sociedad |

## 8. Los 5 siguientes pasos, por valor

1. **Cerrar los agujeros de seguridad y propiedad.** Rotar las tres claves, comprobar el repo y el token, y ver a qué app apunta cambra.global. Es barato y evita un daño real. Hecho cuando cada clave antigua ya no funciona.
2. **Decidir por escrito un solo producto.** Recomendación: City Club, porque es lo único publicado, y archivar Pagos con una nota. Hecho cuando haya una decisión fechada y solo una lista de tareas.
3. **Conseguir la primera prueba de demanda.** De 5 a 10 personas ajenas usando cambra.club durante dos semanas y un local firmado para el piloto. Medir lo que el usuario definió como éxito: cuántas vuelven y guardan planes. El piloto de enero no es creíble sin esto.
4. **Comprobar BRAIN en vivo.** Ver qué ha publicado y gastado desde el 29-oct, renovar o apagar el radar a propósito y comparar las reservas con las facturas. Revisar a mano 20 piezas, con especial atención a la ubicación.
5. **Preparar el cobro solo si el paso 3 sale bien.** Textos legales definitivos, Stripe a 79 €/mes, exportación de datos de CAMBRA y una restauración ensayada fuera de Base44.

## 9. Qué no se ha leído o comprobado

- El estado vivo de webs, apps, Stripe, GitHub, buzones y facturas.
- El código completo de las apps; solo archivos concretos.
- El registro de decisiones largo (unos 270 KB), cinco especificaciones completas, los traspasos diarios de BRAIN (más de 230) y parte de la auditoría del 23-oct.
- El contenido de las copias de BRAIN, salvo recuentos, por privacidad.
- Correos y contactos de terceros, salvo recuentos de la campaña. Una consulta mostró direcciones de proveedores; no se reproducen aquí.
- ZIP e imágenes, salvo lo descrito por los lectores.
- `codex_nov_c2` no tenía informe al revisar, y `codex_subagentes` no existía. Comprobado el 23-dic:
  `codex_nov_c2` sigue vacío (su zona, 2026-11-07, es de olfato y ya se ha leído aparte) y
  `codex_subagentes` **no existe**, así que los registros de `~/.codex/sessions` siguen sin leer por nadie.
- Ninguna zona declaró `Codex/2026-12-22/quiero-que-ejecutes-la-campa-a` (7,0 GB). Revisada el 23-dic: es
  WeightLab e Interacciones, **sin nada de CAMBRA**.

**Añadido el 23-dic al releer `…/2026-10-08/…/work/repair20/consumer-base/AGENTS.md`** (61 KB, que los
lectores habían dejado sin abrir): el **bloque 56 del 7-oct preparó un plan de socios comerciales de
29/49/99 € sin IVA**, declarado **no aprobado y con las compras desactivadas** [demostrado]. Es un octavo
modelo de precio, y conviene contarlo al decidir el precio único del paso 2. El mismo archivo confirma el
bloque 57 (1.375/1.375) y su alcance real, «Copy preview only», sin publicación.
