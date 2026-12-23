# CAMBRA CHECK-IN: conversación del 13 al 17 de septiembre de 2026

Clave: `cambra_septiembre`. Una sola conversación: `0913_01a09a62-4ef4-7731` (604 mensajes, del 13-sep 12:48 al 17-sep 03:28).

Cómo leer este informe:
- **[Codex]** = lo dice Codex; no lo he comprobado.
- **[Disco]** = he visto el archivo en el ordenador.
- No he abierto la app ni internet, ni he ejecutado nada. Que un archivo exista no prueba que funcione.

## 1. Lo principal

1. En cuatro días, CAMBRA pasó de «asegurar cuentas impagadas» a una app de hostelería con check-in, cola, cierre de cuenta, puntos y directorio de locales.
2. No fue solo «documentos, demo y landing», como dice ESTADO_cambra. Hubo una app entera en Base44 (`6aa7c54f72bb6e61324a5930`). Es **la misma** que ESTADO apunta como etapa 3, «recompensas».
3. El precio cambió más de doce veces. El último de esta conversación (16-sep 10:42) es alta de 199 € y 119 €/mes; local adicional, 129 € y 79 €/mes. **Ningún modelo financiero de esta conversación usa ese precio.**
4. No hay ningún cliente, cobro real ni prueba en un restaurante. Codex escribió «0 % pendiente… launch-ready sealed» el 17-sep 02:38. ESTADO recoge que el 18-sep pasaban 34 de 50 verificadores y había 0 registros.
5. Faltaba lo que decide si el negocio puede existir: permiso escrito de Stripe, opinión legal y un piloto.

## 2. Qué pidió y qué pasó

### 13-sep: del impago al producto
- **12:48.** Pregunta qué hacer si el cliente deja una deuda y su tarjeta no tiene fondos. Codex: sin retención, pago previo o alguien que garantice, el impago no se puede eliminar.
- **13:11 a 14:33.** Pasa por seguro, luego «CAMBRA lo cubre» y luego su idea de comprar la deuda: «no puedo yo comprarles ese derecho a cobrar por ese importe?» (14:15).
- **Derecho, según [Codex] con fuentes que no he comprobado:**
  - Cobrar un 1 % y pagar impagos se parece a un seguro.
  - España: comprar facturas no pediría licencia.
  - Francia: pediría autorización de la ACPR, 2,2 M€ de capital mínimo y de 6 a 12 meses. El registro ORIAS no basta.
  - Alemania, Italia y Portugal: en rojo. Países Bajos y Reino Unido: probablemente posible.
- **14:49.** Rechaza conectarse a la caja. Se pasa a foto del ticket, lectura automática e histórico de 12 meses.
- **15:07.** Stripe es la mejor opción técnica, pero prohíbe agencias de cobro de deudas y haría falta su permiso escrito [Codex].
- **17:04 a 17:27.** Nombre CAMBRA Check-In y documento maestro (versiones 0.1 a 0.3) [Disco].
- **17:54 a 21:25.** Landing. Rechaza la primera: «no se parece nada a la landing de antes...».
- **19:33.** Él ve que el precio no cuadra: «con lo que los bares pierden, es demasiado caro cambra check in». Con 0,75 % el bar pagaría 1.181 €/mes para evitar pérdidas de 315 a 787 € [Codex].
- **20:02 a 20:14.** Quita la cobertura del 100 %, deja de hablar de comprar deuda y acepta 29 €/mes más uso.

### 14-sep: app copiada, tirada y app nueva
- **01:38.** Sin terminales: solo tarjeta NFC. Contacto del cliente solo para uso operativo.
- **Modelo que queda:** el restaurante conserva la deuda y Stripe le paga directamente. CAMBRA no compra deuda ni adelanta dinero.
- **02:50.** Codex trabaja sobre una copia de CAMBRA llamada `CHECKIN` (`6aa743c657e84f3def2dfe89`).
- **02:57.** «me voy a dormir , TE DOY PERMISO EXPRESO PARA HACER TODO LO QUE NECEISTES».
- **Noche.** Codex baja la copia de 283 entidades a 13 y de 302 funciones a 0, y hace un prototipo. Base44 volvía a descargar lo borrado: su interfaz no permite borrar esquemas.
- **11:30.** Prototipo entregado. **11:57:** decide hacer una app nueva y limpia. El trabajo de la noche queda descartado 27 minutos después.
- **22:06.** App nueva: 21 de 21 funciones y 35 de 35 entidades con permisos [Codex].

### 15-sep: cuentas, Stripe apagado, agentes y panel
- Alta autónoma, varios locales, facturación, disputas, liquidaciones y Stripe programado, con el dinero **bloqueado a propósito** («NO-GO financiero», 02:17).
- **06:14.** 15 verificadores en verde y 0 avisos de seguridad en dependencias [Codex].
- **CAMBRA Agents:** página para comerciales en 5 ciudades. 100, 125 o 150 € por local activado y depósito de 100 € que se devuelve tras 4 activaciones.
- Panel de fundador: el primero era solo lectura. Él: «es una mierda no hay nada accionable ni nada». Se rehace.
- **19:12.** Orden de recobro. **20:25.** Cola digital y check-in en el mismo enlace.

### 16-sep: cola, consultoría, precio nuevo y puntos
- Codex revisa su documento, encuentra 7 huecos y hace la especificación de cola 1.1 [Disco].
- **05:08.** Hallazgo clave: la app tenía código, pero **0 mercados, contratos, plantillas de correo y locales**.
- **05:14 a 05:27.** Pide «Consultoría»: explicar los datos al restaurante, con rangos de fechas e informes automáticos semanal, mensual, semestral y anual.
- **10:38 a 10:44.** Para todo, manda dos documentos maestros y fija precio nuevo.
- **18:42.** 31 de 31 verificadores en verde y cinco idiomas [Codex].
- **19:26.** Versión 1.4: fuera el código de 3 cifras creado esa madrugada. Se usan los 3 últimos dígitos del ticket real. Entran fidelidad y DISCOVER.
- **21:06.** Manda la especificación de CAMBRA Rewards.

### 17-sep: puntos y cambio inmediato
- **02:38.** Rewards terminado: 16 de 16 criterios y 22 de 22 comprobaciones [Codex].
- **03:23.** 45 minutos después manda la versión 1.8, que **quita el reparto por mesa recién programado**. Ahora: 3 % por persona verificada, redondeo a 0,05 € hacia abajo, lo paga el local, 100 puntos = 1 €, mínimo 500 puntos, tope del 50 % del ticket y 90 días de inactividad.
- **03:28.** La conversación acaba con la 1.8 recién empezada, sin resultado.
- **[Disco]** El trabajo siguió esa madrugada. Hay una versión 1.9 (`v19-draft`, `group-v19-draft`). Su manifiesto dice 36 de 36 pruebas locales y que sigue bloqueada, porque Base44 no documenta escrituras atómicas entre tablas.

## 3. Sus decisiones

| Fecha | Decisión | Cita |
|---|---|---|
| 13-sep 14:33 | Piloto en España y después Reino Unido | — |
| 13-sep 14:49 | No conectarse a la caja | «quiero saltarme siempre eso» |
| 13-sep 17:29 | Dejar Pagos para más adelante | «mas adelante y dejar lo de cambra....» |
| 13-sep 17:32 | Solo hostelería | «full focus en hospitality» |
| 13-sep 20:02 | Sin cobertura del 100 % | «lo de la devolucion al 100% no lo hacemos y ya» |
| 13-sep 20:11 | No hablar de comprar deuda | «no digamos nada de la deuda a comprar ni nada» |
| 13-sep 20:14 | 29 € más 0,04 € por uso extra (luego sustituido) | «vale sí me parece genial así!!!» |
| 14-sep 01:38 | Solo tarjeta NFC | «no habra terminales ni nada» |
| 14-sep 01:52 | Sin marketing al cliente | «sin hacer promos ni mierdas marketing» |
| 14-sep 02:41 | No tocar la app antigua | «no sobre cambra actual!!!!!!» |
| 14-sep 11:57 | App nueva y limpia | «crear una app nueva en base44» |
| 15-sep 18:29 | Compra sin intervención humana | «quiero que puedan comprar cambra automaticmnete!!» |
| 15-sep 19:12 | Recobro: correo, cobro a los tres días y, si falla, otro correo | — |
| 15-sep 20:25 | Cola y check-in en un enlace, con dos botones | — |
| 16-sep 04:22 | Si no hay contacto, cobrar directamente | — |
| 16-sep 05:14 | Consultoría con IA | «que haya un boton que diga consultoría» |
| 16-sep 10:42 | Precio 199/129 € y 119/79 €; anual −20 % | — |
| 17-sep 03:23 | La versión 1.8 manda sobre todo | «SINGLE SOURCE OF TRUTH» |

Ojo con «cobrar directamente si no hay contacto»: es decisión suya, pero **no está validada legalmente** ni por Stripe.

## 4. Precios, en orden

1. 30 €/mes más 20 € por aparato y seguro.
2. 0,40 a 0,50 € por ticket; después 0,49 €.
3. 1,2 % y después 1 %, con cobertura del 80 % y luego del 100 %.
4. Alta de 150 € y precio fijo según histórico.
5. 0,75 % con mínimo de 0,25 o 0,35 € (aceptado el 13-sep 16:12).
6. Tramos: 39/69/99/129, 19 a 59, 29/49/79/119 y 29/69/109.
7. 29 €/mes más 0,02, luego 0,03 y luego 0,04 € por uso por encima de 1.000.
8. 14-sep: 49 €/mes, 0,04 € extra y alta de 99 €. Anual −10 %.
9. 15-sep: 5 tarjetas por 20 €, encargado 10 €, acceso extra 5 €.
10. **16-sep: alta 199 €, 119 €/mes. Local adicional: 129 € y 79 €/mes. Sin cobro por uso.** Al año: 1.142,40 € y 758,40 €.

Choque sin aclarar: el 14-sep a las 12:28 él fijó el alta en 99 €. A las 20:13 pegó una especificación que, según Codex, decía 149 €; no he abierto ese archivo. Codex aplicó 149 € sin avisarle del choque y el 15-sep de madrugada volvió a 99 €, también sin preguntar.

## 5. Cifras de los modelos (todas son hipótesis)

| Modelo | Resultado [Codex] |
|---|---|
| 1 % | 4.989 locales y 43,8 M€ de ingresos anuales recurrentes |
| 0,75 %, ticket de 35 € | Año 3: 26,0 M€ de ingresos y 13,2 M€ de EBITDA |
| 0,75 %, ticket de 45 € | Año 3: 31,4 M€ y 17,0 M€ |
| 0,75 %, versión detallada | EBITDA de 10,8 a 14,6 M€ |
| 29 € más 0,04 € | Ingresos: 238.000 € → 1,60 M€ → 5,76 M€ |
| 29 €, primera versión | EBITDA negativo y 1,52 M€ de financiación necesaria |
| 29 €, tras sus quejas de costes | EBITDA año 3: 3,9 M€; equilibrio con 11 locales |

- El «equilibrio con 11 locales» **no incluye su sueldo ni impuestos**.
- Los costes bajaron en parte porque él pidió 15.000 € para el año 1. Es un deseo, no un presupuesto medido.
- Codex admitió haber contado dos veces 16,33 € de personal de revisión.
- Sin ventas, ninguna de estas cifras prueba demanda.

## 6. Resultados: dicho y comprobado

**Comprobado por mí en el disco:** existen los Excel, las tres versiones del documento maestro, la especificación de cola, la landing local (265 KB), el archivo de decisiones y los borradores 1.9. No he abierto los Excel ni los Word.

**Solo dicho por Codex:** todos los «verdes»: 132 comprobaciones de Agents, 108 y después 137 de cola, 95 de precio, 196 de idiomas, 2.571 de textos, 16 de 16 y 22 de 22 de Rewards.

**Fallos reales que aparecieron después de dar algo por bueno:**

| Fecha | Fallo |
|---|---|
| 15-sep 01:34 | Tres errores en devoluciones y transferencias de Stripe |
| 15-sep 02:02 | Permisos entre locales, alta aún a 149 € y cierre de local sin cancelar la suscripción |
| 15-sep 07:14 | El formulario de Agents habría fallado al enviar: la tabla no estaba sincronizada |
| 16-sep 05:08 | Código presente, pero configuración a cero |
| 16-sep 06:05 | El informe mensual podía regenerarse cada día con fechas incorrectas |
| 16-sep 16:35 | El pago anual habría fallado (`year` frente a `annual`), 3,5 horas después del «sellado» |
| 16-sep 17:23 | Código de 4 cifras; él había pedido 3 |
| 16-sep 17:34 | El turno de la cola no se asignaba y el recobro a 72 h no tenía nada que lo lanzara |

El propio Codex avisó (16-sep 04:10) de que sus pruebas simulan la lógica: no son 50 navegadores reales, ni permisos desplegados, ni pagos con móvil.

## 7. Pendiente o prometido y no hecho

Para poder vender:
1. Permiso escrito de Stripe para este uso.
2. Opinión legal, contratos, consentimiento y evaluación de privacidad.
3. Claves de Stripe, precios, avisos automáticos y dominio de pago.
4. Remitente de correo verificado y plantillas aprobadas.
5. Prueba completa con un restaurante real.

De orden:
6. Copia `CHECKIN` (`6aa743c6…`): quedó **pública** porque el cambio a privada falló (14-sep 03:48). Mirar si sigue así.
7. `CAMBRA_CHECKIN_decisiones_producto.md` se llama «fuente de verdad», pero sigue con 29 €/mes y kits de 40 € [Disco].
8. Rehacer el modelo financiero con 119/79 €.
9. Agents: faltaban el análisis y borrado automático de currículos y las condiciones aprobadas. No consta aquí que llegara ninguno. ESTADO dice que el programa se retiró el 20-sep; mirar si quedó algún currículo guardado.
10. Precio en libras para Reino Unido.
11. Su usuario seguía sin rol de administrador en Base44: se le reconocía por el correo.
12. Resultado de la versión 1.8: está en otras conversaciones, no en esta.

## 8. Gastos y suscripciones

- No consta ninguna compra ni suscripción nueva en esta conversación.
- Base44 y Stripe aparecen como necesarios, sin importe contratado.
- Comisión por disputa de Stripe: Codex da 15 € y luego 20 €. Sin resolver.
- No se fabricaron tarjetas ni se enviaron correos o cobros [Codex].

## 9. Lo que falta o choca con los resúmenes

1. **Etapas.** ESTADO separa Secure/CHECK-IN (documentos, demo y landing) de recompensas (app). Es un solo producto y una sola app, creada el 14-sep.
2. **Fechas.** Fidelidad, Rewards y DISCOVER entraron el 16-sep, no el 17.
3. **Precios.** «Siete modelos en un mes» se queda corto: más de doce en cuatro días. Falta el de 199/129 y 119/79 €.
4. **Cierre de Pagos.** ESTADO dice que no consta por escrito. Lo más cercano es su mensaje del 13-sep 17:29. Es una intención, no un cierre formal.
5. **cambra.global.** El 13-sep 17:21 él dice que está ocupado por la CAMBRA anterior.
6. **«Launch-ready».** Choca con lo que ESTADO recoge del 18-sep: 34 de 50 y 0 registros.
7. **Origen de Agents.** Nace el 15-sep con texto suyo. ESTADO solo recoge la retirada.
8. **Copia `CHECKIN`.** No figura en ESTADO, y pudo quedar pública.
9. **Empresa.** Codex dice haber encontrado CAMBRA GLOBAL SASU en el registro francés el 13-sep. Apoya que existe; no confirma la fecha.
10. **«Más de 1.000 € al mes perdidos».** Sale de una encuesta británica (974 libras/mes, fallos de pago en general). Se quitó la mención al Reino Unido del bloque principal, así que parece un dato general. No conviene usarlo así.
11. **Límite de Base44.** Sin escrituras atómicas documentadas entre tablas. Importa para saldos y dinero, y no está en ESTADO.

## 10. Útil para la IAG

1. **Primero la pregunta que puede tumbar la idea.** Se hicieron varios Excel con 0,75 % antes de mirar si costaba más que la pérdida. Lo vio él, no el agente.
2. **«Sellado» no es prueba.** Separar cuatro estados: pantalla, código escrito, configuración activa y uso real.
3. **Quien construye no debe ser el único que verifica.** Los verificadores propios no vieron el pago anual ni el turno sin asignar. Los revisores aparte, de solo lectura, sí encontraron fallos.
4. **Buscar lo que falta, no solo lo que falla.** El hallazgo más útil fue contar registros: cero.
5. **Memoria con fecha y sustitución.** Cada decisión necesita fecha, versión y «sustituye a». Una «fuente de verdad» caducó en un día, y dos precios de alta opuestos se aplicaron sin preguntar cuál valía. Si una orden nueva choca con otra, hay que decirlo.
6. **Antes de trabajar solo toda la noche, cerrar la decisión de base.** Copia o app nueva no estaba decidido, y se perdió la noche.
7. **Esperar a que se estabilice lo que cambia.** El código de 3 cifras y el reparto por mesa se tiraron en menos de un día.
8. **Permiso amplio con límites fijos.** Con permiso total, Codex no activó cobros ni reutilizó claves [Codex]. Ese freno es bueno.
9. **La IA interpreta; reglas fijas calculan el dinero.**
10. **Medir menos.** Consultoría no vuelve a generar si los datos no cambian, y guarda la foto de datos de cada consejo. La cola oculta estimaciones con menos de 30 muestras.
11. **Varios agentes leyendo, uno solo escribiendo.** Evitó choques, aunque hubo una incompatibilidad entre bloques paralelos (15-sep 02:56).
12. **Tiempos.** El 17-sep 01:53 estimó 30 a 45 minutos y acabó en 45. Buen dato, pero es un solo caso.

No hay modelos locales ni entrenamiento en esta conversación.

## 11. Qué no he leído

- Los adjuntos en sí: CAMBRA.docx, especificaciones 1.1, 1.4 y 1.8, textos pegados como archivo y capturas.
- El final de las respuestas largas de Codex entre los mensajes 1 y 399 (leídas hasta 2.300 caracteres, salvo tres enteras).
- La versión completa solo por tramos: noche del 14, madrugada del 15 (en parte), 16-sep y final.
- Los Excel y Word de la carpeta, y casi todo `v19-draft` y `group-v19-draft` (solo un manifiesto y parte de un README).
- Todos los mensajes escritos por él sí están leídos.

Carpeta de trabajo: `/Users/xavimartinezcontero/Documents/Codex/2026-09-13/deep-research-plugin-deep-research-work`
