# Septiembre de 2026 en Documents/Codex: qué hay y qué vale

Zona leída: `/Users/xavimartinezcontero/Documents/Codex/2026-09-*`. Solo lectura. Abajo, `S/` significa `/Users/xavimartinezcontero/Documents/Codex`, y `T3/` significa `S/2026-09-17/referenced-chatgpt-conversation-this-is-an-3`.

## 1. Lo principal

- **Casi todo el mes es CAMBRA, la empresa.** Aparte hay un estudio de mercados y tres apps nuevas (9 de septiembre). No hay nada de WeightLab, Interacciones, OLFUCKTORY, AQUA ni TRACE. La marca NUEVO / YA ESTÁ / CONTRADICE no se aplica: `AUDITORIA_WEIGHTLAB.md` y `MATRIZ_INTERACCIONES.csv` tampoco mencionan CAMBRA.
- **CAMBRA cambió de producto durante el mes.** Hasta el 10 de septiembre analizaba comisiones de tarjeta y buscaba proveedores de pago. Desde el 13 pasó a proteger cobros en restaurantes (Secure / CHECK-IN) y acabó como app de recompensas y fidelidad para hostelería.
- **A fecha de estos documentos no hay clientes, ingresos ni cobros reales demostrados.** Lo probado son pruebas locales, una visita de prueba en un local de demostración y mediciones de laboratorio.
- **La última especificación es la V1.3 del 21 de septiembre.** Pagos, canje entre locales, avisos y Wallet seguían cerrados o incompletos ese día.
- **La solicitud a Y Combinator contiene cifras inventadas**, marcadas en rojo por el propio documento. No deben usarse como datos.

Etiquetas: **demostrado** = lo he recalculado o contado yo en los archivos; **medido** = hay registro de medición en la carpeta; **comunicado** = solo lo afirma un documento.

## 2. Carpetas

9.493 archivos, 5.788 distintos por SHA-256 (sin node_modules, site-packages, .git, .venv ni cachés).

| Ruta | Tamaño | Qué es |
|---|---:|---|
| `S/2026-09-06/a-v` | 174 MB | Diseño del analizador de comisiones: unas 250 imágenes y 3 instrucciones de implementación |
| `S/2026-09-06/estoy` | 0,3 MB | Solicitud a Y Combinator, versiones 1, 2 y 3 |
| `S/2026-09-06/pue` | 115 MB | Vídeo de 15 segundos; casi todo es ffmpeg incluido |
| `S/2026-09-07/cambra-production-qa` | 0,6 MB | 9 capturas de la web |
| `S/2026-09-09/files-pasted-by-the-user-s` | 1,8 MB | Hoja de compras de infraestructura |
| `S/2026-09-09/l` | 335 MB | Campaña para proveedores de pago: estudio, contactos, correos, auditorías y borrador de acuerdo |
| `S/2026-09-09/quiero-que-hagas-un-estudio-muy` | 280 MB | Estudio de países y especificación de tres apps (Trae 3, ¿Quién dijo eso?, Promo 2030) |
| `S/2026-09-13/deep-research-plugin-deep-research-work` | 40 MB | CAMBRA Secure / CHECK-IN: planes, informes sobre Stripe, 7 modelos financieros, grupos V1.9 |
| `S/2026-09-15/referenced-chatgpt-conversation-this-is-an` | 3 MB | Pegatina para imprimir |
| `S/2026-09-16/referenced-chatgpt-conversation-this-is-an` | 22 MB | Arte de cordones; la versión válida es `outputs/*BASE44_FINAL` |
| `S/2026-09-17/referenced-chatgpt-conversation-this-is-an` | 109 MB | Especificaciones V1.7 y V1.8 |
| `S/2026-09-17/...-2` | 26 MB | Especificación V1.9 de datos del local |
| `T3/` | 318 MB | **La carpeta central**: auditoría, código, app nativa, pagos y especificación V1.3 |
| `S/2026-09-17/...-4` | 74 MB | 182 imágenes distintas |
| `S/2026-09-17/...-5` | 155 MB | Especificación final para el constructor (diseño V2) |
| `S/2026-09-20/referenced-chatgpt-conversation-this-is-an` | 152 MB | 21 fotos editadas |
| `S/2026-09-20/...-2` | 0,7 MB | Especificación V1.2 |
| `S/2026-09-21/referenced-chatgpt-conversation-this-is-an` | 2,5 MB | Modelo financiero del primer año |
| `S/2026-09-28/referenced-chatgpt-conversation-this-is-an` | 375 MB | Ampliación del catálogo de locales |

Vacías: `S/2026-09-01/realtime-voice-chat`, `S/2026-09-07/cambra-mobile-qa`, `S/2026-09-10/nos`, `S/2026-09-13/referenced-chatgpt-conversation-this-is-an`, `S/2026-09-14/ser-f-cil-conseguir-clientes`, `S/2026-09-15/para-lo-de-cambra-checkin-veo` y las dos `S/2026-09-27/construccion-app-site-cambra-metete-en*`. `S/2026-09-06/est` solo tiene un .DS_Store.

## 3. Cifras que he comprobado

| Cifra | Resultado | Archivo |
|---|---|---|
| Catálogo: 1.357 locales nuevos | **Demostrado.** 1.357 filas e identificadores distintos; 1.133 + 1.357 = 2.490 en 11 destinos; 4.004 en total | `S/2026-09-28/.../outputs/CAMBRA_DISCOVERY_AMPLIACION_2026-09-28/COUNTS.csv`, `combined/NEW_ADDITIONS.csv`, `combined/VENUES.csv` |
| 771 con fuente y 586 sin comprobar | **Demostrado** el recuento; no que los locales existan o estén abiertos | mismo `COUNTS.csv` |
| Marbella y Marsella comparten identificadores | **Demostrado.** 110 colecciones y solo 100 identificadores: `COL28-MAR-01` a `-10` están repetidos | mismo directorio, `COLLECTIONS.csv` |
| Año 1, caso base: 376.146 € de ingresos, 98.284 € de resultado, caja mínima −19.710 €, ARR 1.037.340 € | **Demostrado** que la hoja da esos valores. Son supuestos, no ventas | `S/2026-09-21/.../outputs/CAMBRA_Modelo_Ano1.xlsx` |
| Navegación con datos ya vistos: 1.340 → 101 ms | **Medido** en laboratorio, 6 transiciones y datos ficticios; las series concuerdan | `T3/outputs/performance-before.json`, `performance-after.json` |
| Pruebas locales de la V1.3 | **Medido.** El registro termina con 130 de 130. El informe dice 120 de 120: el registro es posterior (02:12 frente a 01:54) | `T3/work/master-spec-v1/test-results.txt`, `RELEASE_READINESS.md` |
| Plan a 3 años: 4.989 locales y ARR de 43,8 M€ | **Demostrado** que está en la hoja. Es un objetivo, no una previsión apoyada en datos | `S/2026-09-13/deep-research-plugin-deep-research-work/outputs/cambra-3y-5000/` |

## 4. Estado del producto

### Auditoría del 18 de septiembre (`T3/outputs/CAMBRA_AUDITORIA_COMPLETA_2026-09-18.md`, comunicado)

- 206 archivos de entidades, 60 funciones y 44 páginas. Las entidades consultadas tenían cero registros y no había conectores.
- 50 verificadores ejecutados: 34 pasan y 16 fallan. No había un recorrido completo probado.
- Bloqueos: estado de visita incompatible, prueba NFC que se perdía en la web, alta y precio en círculo, perfil del TPV incompatible, y canje sin pantalla para iniciarlo.

### Después de la auditoría

| Fecha | Qué dicen los documentos | Límite |
|---|---|---|
| 18 sep | V1.8: 103 comprobaciones locales; aceptación 66 pasan, 0 fallan y 39 bloqueadas | Diez puertas externas sin superar |
| 18 sep | Visita de prueba completada en un local de demostración; 38 consultas corregidas | Clientes reales: BLOQUEADO |
| 18 sep | App nativa: 21 pruebas; exporta en iOS y Android | Sin versiones firmadas ni teléfonos reales |
| 20 sep | Se retira el programa de agentes y los 100 € por recomendación | Cierre del servidor sin confirmar en ejecución real |
| 21 sep | V1.3 en la copia `6ab01f081341449514cfed12`; 28 entidades sincronizadas | Pagos, canje entre locales, avisos y correo semanal incompletos |
| 21 sep | Auditoría de pagos: 12 defectos por prioridad | «No es correcto presentar Stripe como integrado de extremo a extremo» |

Hay **dos apps Base44**: la principal `6aa7c54f72bb6e61324a5930` y la copia simplificada `6ab01f081341449514cfed12`. La V1.3 solo se aplicó a la copia. La de comisiones de tarjeta es otra: `6a16288b833b3c26d7ac1fab`.

### Qué especificación manda

`T3/outputs/CAMBRA_V1_Master_Spec_v1.3.md`. Contiene íntegra la V1.2 del 20 de septiembre (**demostrado** comparando los textos) más una enmienda del 21. Sustituye a V1.7, V1.8, V1.9 y a la especificación final de la carpeta `-5`.

Puntos clave: suscripción desde 149 € al mes por local con curva continua; alta de 249 €; comisión de red propuesta del 0,5 %; recompensa distinta para cada local; carga de 50 € con 5 € extra solo si hay fondos y socio regulado; piloto de 5, 10 y 30 locales en pocos barrios.

## 5. Precios: siete modelos en un mes

| Fecha | Modelo | Archivo |
|---|---|---|
| 9–10 sep | 25 % del ahorro verificado durante 24 meses | `S/2026-09-09/l/outputs/CAMBRA_Auditoria_Modelo_PSP_2026-09-10.md` |
| 13 sep | 1 % por comanda, mínimo 0,35 € | `S/2026-09-13/.../CAMBRA_Secure_business_plan_v0.1.md` |
| 13 sep | 0,50 € por activación | `S/2026-09-13/.../CAMBRA_Secure_sin_POS_v0.2.md` |
| 13 sep | 0,75 %, mínimo 0,25 o 0,35 €; alta 149 o 199 € | `S/2026-09-13/.../CAMBRA_CHECK-IN™_Master_Blueprint_v0.3.docx` |
| 13 sep | 29 € al mes con 1.000 check-ins y 0,04 € por extra | `S/2026-09-13/.../CAMBRA_CHECKIN_decisiones_producto.md` |
| 17–18 sep | Tramos de 99 a 699 € al mes y alta de 249 € | `T3/work/master-spec-v1/PAYMENTS_AUDIT.md` |
| 20–21 sep | Curva continua desde 149 € y 0,5 % de red | `T3/outputs/CAMBRA_V1_Master_Spec_v1.3.md` |

Por eso los modelos financieros no se pueden mezclar. Para unos 5.000 locales, el de 0,75 % da 26,0 M€ de ingresos en el tercer año y el de 29 € al mes da 5,8 M€. En el primero, el caso conservador acaba con caja de −485.503 €.

## 6. Primera etapa: comisiones de tarjeta

- Veredicto del estudio: **«prometedor pero sin demostrar»**. El ahorro realista para un comercio de 1 a 5 M€ es de 25 a 45 puntos básicos, unos 2.400 € al año para CAMBRA (comunicado). Archivo: `S/2026-09-09/l/work/supply_analysis/docx_body_complete.txt`. El paquete de investigación usa otra base: 18 puntos básicos y 1.800 €.
- Las tarifas de intercambio y de las redes de tarjetas no se negocian a esa escala. Solo se negocia el margen del proveedor.
- Riesgo legal abierto en Francia: posible registro IOBSP/ORIAS si el proveedor paga por la introducción.
- Campaña del 10 de septiembre: 59 proveedores preparados; la auditoría posterior cuenta 15 correos enviados, 14 programados, 1 respuesta humana y 4 automáticas. No consta tarifa ni acuerdo firmado.
- El software de esa etapa declara 4.950 pruebas en 358 archivos (comunicado), pero el recorrido completo con comercios reales estaba sin validar.

## 7. Estudio de países y tres apps (9 de septiembre)

Son **dos recomendaciones distintas hechas para Base44 el mismo mes**:

| Documento | Recomienda |
|---|---|
| `S/2026-09-09/quiero-que-hagas-un-estudio-muy/outputs/Estudio_global_fintech_SaaS_Base44_2026.docx` | Senegal primero (80,7 sobre 100), con una «sala de resultados» para la diáspora; presupuesto de 90 días de 4.000 a 15.500 € |
| `.../outputs/especificacion_maestra_tres_apps.docx` | Trae 3 en Côte d'Ivoire, después ¿Quién dijo eso? y Promo 2030 |

Las puntuaciones son de elaboración propia y editables. No hay entrevistas, pilotos ni pagos. No he visto continuación de ninguna de las dos en septiembre.

## 8. Lo que sale mal o hay que corregir

1. Sin recorrido completo probado con clientes reales; el lanzamiento figuraba como bloqueado.
2. Pagos sin integrar de extremo a extremo: 12 defectos abiertos el 21 de septiembre.
3. La versión 3 para Y Combinator marca en rojo, como inventados o sin verificar, clientes, ingresos y caja.
4. Contradicción: el estudio del 9 de septiembre habla de «cinco comercios reales en validación, sin ahorro verificado»; el paquete del 10 dice pre-lanzamiento, sin cartera declarada.
5. Stripe es el único proveedor hallado con alta presencial a importe cero documentada, pero prohíbe el cobro de deudas. Guardar una tarjeta no garantiza que haya fondos.
6. El informe del primer año concluye que 1 M€ de ingresos **no es defendible**. Con 5.000 € de caja no llega: faltan 24.710 € contando un colchón de 5.000 €, y 42.832 € si los cobros se retrasan.
7. El catálogo no está listo: ningún local verificado ni emparejado con Google, y 10 identificadores duplicados.
8. La mejora de velocidad no afecta a la primera apertura: 1.518 frente a 1.425 ms, que el informe no considera relevante.
9. La afirmación comercial sobre Dojo (12.000 €) no tenía fuente primaria.
10. 64 funciones frente a un límite configurado de 60 (comunicado).

## 9. Pendientes que siguen abiertos en los documentos

Pueden haberse resuelto después de septiembre; no he mirado otros meses.

- Corregir los 12 defectos de pagos y probar un cobro, una devolución y una liquidación.
- Probar tarjetas NTAG 424 reales con iPhone y Android.
- Medir el cobro en mesa: objetivo de 20 a 30 segundos.
- Socio regulado para el saldo cargado; revisión legal, fiscal y de privacidad.
- Certificados de Apple Wallet y Google Wallet; versiones firmadas de la app.
- Decidir cuál de las dos apps Base44 es la buena y pasar los cambios.
- Separar los identificadores de Marbella y Marsella; verificar los 4.004 locales.
- Confirmar que el programa de agentes está cerrado en el servidor.
- Saber qué pasó con los 14 correos programados.
- Sustituir todo lo marcado en rojo antes de reutilizar la solicitud a Y Combinator.

## 10. Qué no he leído

| Material | Motivo |
|---|---|
| `S/2026-09-17/...-5/outputs/CAMBRA_FINAL_BUILDER_SPEC.md` (121 KB) | Leídos unos 29 KB del principio, 9 KB del final y el índice; sustituida por la V1.3 |
| `S/2026-09-17/...-2/work/spec.md`, `T3/work/spec.md`, `T3/work/somewhere_next.md`, V1.7 y V1.8 | Solo principio o índice; sustituidas |
| `S/2026-09-20/...-2/outputs/CAMBRA_V1_Master_Spec.md` | No leída aparte: su texto está íntegro en la V1.3, que sí he leído entera |
| `S/2026-09-09/quiero-que-hagas-un-estudio-muy/work/portfolio_manual_content.md` (128 KB) | Leídos unos 29 KB, el índice, el plan de 90 días y las conclusiones |
| `S/2026-09-09/l/work/supply_analysis/docx_body_complete.txt` (539 KB) | Leídos 22 KB: resumen y secciones 1 a 8 |
| `S/2026-09-09/l/work/cambra_tech_review/*.txt` (155 KB) | Leídos el inicio y el estado de capacidades |
| Textos de correos a proveedores (más de 500 KB) y hojas de contactos | Solo el principio; contienen datos de terceros que no copio |
| Blueprint v0.3 y especificación de cola V1.1 | Leída la primera mitad del primero y el inicio de la segunda; v0.2 y v1 no leídas |
| `S/2026-09-06/a-v` y `estoy` | Principio de las tres instrucciones; versión 3 entera; versión 2 e informe, solo en parte |
| Imágenes, vídeo, PDF renderizados | No abiertos; los PDF parecen copias de los documentos Word |
| Código, registros y JSON grandes | Solo finalidad y resultados |
| Datos descargados (Global Findex 2025, WEO abril 2026) y librerías incluidas | Descartados: son de terceros |

**Aviso:** el inventario calcula la huella de cada archivo. Al hacerlo leyó, sin mostrarlos ni copiarlos, los bytes de un `.xcode.env` y un `.keystore` dentro de `T3/work/native-prebuild-earlier`. No los he vuelto a tocar.
