# Quién paga por revisión humana y cuánto

> **Corregido tras la revisión (23-12-2026).** Manda este recuadro si contradice al texto.
> - **El hueco de la garantía estadística no existe tal como se escribió.** En revisión documental para litigios ya hay productos comerciales, como Relativity, que publican al 95 % lo que queda sin revisar. No se encontró lo mismo en codificación clínica, etiquetado o traducción.
> - Donde dice Toloka, léase Yandex Tasks (documentación antigua). El contrato de Puerta de Hierro es de febrero de 2024.

23 de diciembre de 2026. Estudio de escritorio: no se ha hablado con ningún cliente.

**Conclusión.** Hay gasto real en España, sobre todo en codificación clínica y en servicios lingüísticos para instituciones. Pero "revisar menos parando cuando hay suficiente confianza" ya existe en productos comerciales. No encontré ninguno que publique una garantía estadística con sus condiciones; eso es un hueco posible, no una demanda demostrada. Los contratos españoles vistos son pequeños para vivir solo de un porcentaje del ahorro.

Cómo leer las etiquetas:
- **LEÍDO**: el dato salió al abrir la página enlazada con una herramienta que la resume. No es una copia literal comprobada a mano.
- **BUSCADOR**: solo apareció en el resumen del buscador. Confirmar antes de usarlo.
- **CÁLCULO** y **SUPUESTO**: míos; están en `calculos.py`.

## 1. Quién paga y cuánto

### España, contratos públicos

| Quién paga | Qué compra | Precio | Etiqueta |
|---|---|---|---|
| [Hospital Clínico de Valladolid](https://www.eldiadevalladolid.com/noticia/zde858497-dd30-4c16-8f6b845dbf3c4371/202610/aprobados-casi-370-000-para-codificar-informes-del-clinico) | Codificar 122.400 informes en 24 meses | 368.213 € autorizados; unos 3,0 € por informe de media | LEÍDO y CÁLCULO |
| [Hospital Puerta de Hierro](https://contratos-publicos.comunidad.madrid/contrato-publico/servicio-codificacion-episodios-asistenciales-hospital-universitario-puerta-3) | Codificación, 24 meses | 548.133 € sin IVA; 1 oferta (Navalon) | LEÍDO |
| [Hospital Príncipe de Asturias](https://contratos-publicos.comunidad.madrid/contrato-publico/codificacion-clinica-0) | Codificación, 12 meses | 126.849 € sin IVA; 1 oferta (Navalon) | LEÍDO |
| [Hospital 12 de Octubre](https://contratos-publicos.comunidad.madrid/contrato-publico/servicio-codificacion-episodios-asistenciales-hospital-universitario-12-octubre-0) | Codificación, 12 meses | 57.138 € sin IVA, un 31 % bajo el presupuesto (ASHO) | LEÍDO y CÁLCULO |
| [Fundación Alcorcón](https://contratos-publicos.comunidad.madrid/contrato-publico/servicio-codificacion-altas-hospitalizacion-hospital-universitario-fundacion-0) | Codificación, 12 meses | 22.000 € sin IVA, un 37 % bajo el presupuesto (ASHO) | LEÍDO y CÁLCULO |
| [Moncloa](https://theobjective.com/espana/2026-01-16/moncloa-pagara-traducir-web-catalan-servicio-24-7/) | Traducción a lenguas cooficiales **con segunda revisión por otro traductor** | Máximo 0,064 €/palabra. [Adjudicado con un 53 % de baja](https://jcarlosmelian.substack.com/p/la-respuesta-que-acabo-siendo-el), unos 0,030 €/palabra | LEÍDO y CÁLCULO; la baja viene de un blog |
| [Congreso](https://theobjective.com/espana/2024-11-19/congreso-contratos-lenguas-cooficiales/) (2024) | Transcripción | 1,65 €/min en castellano; 2,85 €/min en cooficiales (Pangeanic) | LEÍDO en prensa |
| [Agencia Tributaria](https://www.boe.es/diario_boe/txt.php?id=BOE-B-2026-17049) | Traducción automática de sus webs, 26 meses | Valor estimado 949.627 € | LEÍDO. Que incluye revisión humana lo dice [un medio de opinión](https://www.periodistadigital.com/economia/20260820/gobierno-sanchez-despilfarra-430-000-e-traducir-catalan-vasco-gallego-e-ingles-webs-agencia-tributaria-noticia-689405239483/) |
| [Parlamento de Navarra](https://parlamentodenavarra.es/sites/default/files/contenido-estatico-archivos/PCR%20servicios%20transcripci%C3%B3n%20PN%202025.pdf) | Transcripción lista para publicar, frente a uso del motor automático | 80 €/hora frente a 10 €/hora, IVA incluido | BUSCADOR: **una segunda búsqueda no lo confirmó** |

La media de Valladolid mezcla altas, cirugía ambulatoria, derivaciones y listas de espera. No es el precio de un alta, y la noticia no aclara si incluye IVA.

### Precios internacionales

| Proveedor | Precio | Etiqueta |
|---|---|---|
| [Amazon A2I](https://aws.amazon.com/augmented-ai/pricing/) | 0,03 $ por página o imagen revisada, 0,02 $ desde 100.000. Es solo la plataforma. Su ejemplo con 3 revisores da 0,061 $ por página | LEÍDO y CÁLCULO |
| [Prolific](https://www.prolific.com/pricing) | Comisión del 42,8 % a empresas; pago recomendado desde 12 $/hora: unos 17 $/hora | LEÍDO y CÁLCULO |
| [Rev](https://www.rev.com/services/transcription) | 0,25 $/min con IA; desde 1,99 $/min con persona: 8 veces más | LEÍDO y CÁLCULO |
| [Nanonets](https://docs.nanonets.com/docs/base-price-per-unit) | Revisión humana: 1 crédito por página. Extracción automática: 0,30. No publica cuánto vale el crédito | LEÍDO |
| [Etiquetado externo](https://bestdataannotationcompany.com/pricing) | Desde 0,02 $ por recuadro o entidad; desde 6 $/hora (Label Your Data) | LEÍDO en un comparador que no dice quién lo gestiona |
| [Revisión de documentos en litigios](https://complexdiscovery.com/summer-2026-ediscovery-pricing-survey-widens-the-gap-between-on-site-and-remote-review-answers/) | En remoto, el 51 % responde 25-40 $/hora y el 36 % responde 0,50-1 $ por documento | LEÍDO; encuesta de solo 47 respuestas |

Dos cambios que obligan a descartar guías antiguas: [Mechanical Turk cerró el 30 de septiembre de 2026](https://www.mturk.com/pricing) y [Google declaró obsoleta en enero de 2024 la revisión humana de Document AI](https://docs.cloud.google.com/document-ai/docs/deprecation). El ejemplo de Amazon con Mechanical Turk ya solo sirve como referencia histórica.

## 2. Quién reduce ya las revisiones

| Competidor | Qué hace | ¿Garantía estadística publicada? |
|---|---|---|
| [Hyperscience](https://help.hyperscience.ai/v42/docs/transcription-accuracy-and-automation) | El cliente fija la precisión y el sistema calcula cuánto automatizar. [El control baja del 10 % al 1 %](https://help.hyperscience.ai/v42/docs/transcription-settings) según crecen los datos | No. Avisa de que el objetivo no siempre se alcanza |
| [Toloka](https://yandex.ru/support/tasks-requester/ru/guide/dynamic-overlap) (documentación antigua, en Yandex) | Pide otra etiqueta solo si no llega a la confianza fijada; usa Bayes | No como garantía. Supone errores repartidos por igual. No confirmé que siga a la venta |
| [Appen](https://success.appen.com/appen-success-center/settings/guide-to-dynamic-judgments-in-quality-flow) | Mínimo, máximo y parada por acuerdo o confianza | No |
| [Appian](https://docs.appian.com/suite/help/26.9/aidc-4.5/risk-tolerance.html) | Umbrales, segundo modelo y muestreo del 5-30 % | No; tampoco justifica el tamaño de la muestra |
| super.AI | El buscador mostró "SLA contractual del 95-99 %" | **Contradictorio**: [su página actual](https://super.ai/llms.txt) no lo menciona |
| [Cleanlab](https://cleanlab.ai/blog/multiannotator) | Biblioteca abierta para decidir qué reetiquetar | No la encontré. [Handshake la compró en enero de 2026](https://techcrunch.com/2026/01/28/ai-data-labeler-handshake-buys-cleanlab-an-acquisition-target-of-multiple-others) (BUSCADOR) |
| [TrustGate](https://dev.to/cohorte-ai/how-we-certify-ai-reliability-with-one-number-conformal-prediction-for-llms-open-source-eaj) | Código abierto con predicción conforme | Sí, la anuncia, pero certifica la fiabilidad del sistema, no cada decisión. El artículo no detalla los supuestos |

**Lo que dice la investigación, y no favorece vender garantías fáciles:**

- Un [estudio de extracción de recibos](https://arxiv.org/abs/2608.14639) encontró que el método habitual por campo incumple su objetivo sin avisar. Su versión más estricta apenas automatiza un 6 %.
- Otro [trabajo](https://arxiv.org/abs/2606.29054) encontró que, en 31 de 44 problemas, ningún filtro podía cumplir a la vez un 10 % de error y un máximo de 20 % sin responder. Si la IA falla demasiado, no hay regla que lo arregle.

## 3. Los tres tipos de cliente en España

El orden es juicio mío, según las pruebas públicas de gasto y el encaje con repartir mejor las revisiones.

### 1. Empresas que codifican informes para hospitales

- **Por qué:** ASHO y Navalon ganan contratos repetidos. Si cobran un importe cerrado, el ahorro de horas sería margen suyo.
- **La IA ya está dentro:** Castilla y León licitó [codificación automática de urgencias por 975.000 €](https://ted.europa.eu/en/notice/431975-2025/xml).
- **En contra:** ASHO defiende que [el profesional tiene la última palabra](https://www.navarrainformacion.es/2026/11/04/la-ia-ya-puede-leer-un-informe-de-alta-y-sugerir-los-codigos-de-cada-diagnostico-y-procedimiento/). Son pocos compradores y los datos son sanitarios.
- **Dato que falta:** cuántos informes se revisan dos veces y cuánto se tarda.
- **Pregunta:** "En el último mes, ¿cuántos informes pasaron por una segunda persona, cuántos minutos llevó cada uno y cuántos códigos cambiaron?"

### 2. Empresas de etiquetado y evaluación de IA con base en España

- **Por qué:** es el encaje técnico más directo, porque varias personas etiquetan lo mismo. [Sigma AI](https://sigma.ai/about), de Madrid, declara más de 25.000 colaboradores. [Pangeanic](https://pangeanic.com/data-for-ai/data-annotation), de Valencia según el buscador, usa solapamiento controlado y dice que influye en el precio.
- **En contra:** pueden usar ya la parada por confianza. No publican precios ni cuántas etiquetas repiten. Si cobran por etiqueta, reducirlas puede bajar sus ingresos.
- **Dato que falta:** votos por elemento y quién se queda el ahorro.
- **Pregunta:** "En su último proyecto, ¿cuántas etiquetas pagaron por elemento, qué regla decidía pedir otra y, si hubieran pedido un 20 % menos, quién se habría quedado el dinero?"

### 3. Empresas de traducción y transcripción para instituciones

- **Por qué:** cobran por palabra o minuto y sufren mucha presión de precio, como muestra la baja del 53 % de Moncloa.
- **En contra:** el contrato puede **prohibir** el ahorro. Moncloa exige segunda revisión de cada traducción. Aquí hay que cambiar el pliego, no solo el método.
- **Dato que falta:** en qué contratos se permite revisar solo una parte.
- **Pregunta:** "Enséñeme la cláusula de revisión de sus tres últimos contratos: ¿en cuál podrían entregar una parte sin segunda revisión, y quién responde si hay un error?"

### Descartados por ahora

- **Moderación de contenidos:** [unos 2.000 despidos en Barcelona](https://www.elnacional.cat/es/sociedad/despido-mas-2000-moderadores-meta-barcelona-juicio_1692820_102.html) tras irse Meta (BUSCADOR).
- **Multas de zonas de bajas emisiones:** hay validación manual en los pliegos, pero no encontré precio por imagen ni comprobé si la ley permite saltársela.
- **Vender por miedo al Reglamento de IA:** las obligaciones de alto riesgo del anexo III se [aplazaron al 2 de diciembre de 2027](https://www.garrigues.com/es_ES/garrigues-digital/publicado-reglamento-omnibus-digital-ia-redefine-plazos-simplifica-requisitos).

## 4. El problema del tamaño

SUPUESTO: se ahorra el 30 % de **todo** el contrato y el proveedor cobra una quinta parte del ahorro.

| Contrato | Ingreso al año |
|---|---:|
| Puerta de Hierro | 16.444 € |
| Valladolid | 11.046 € |
| 12 de Octubre | 3.428 € |
| Alcorcón | 1.320 € |

Es una cuenta generosa: solo una parte del contrato es revisión. Vender hospital a hospital no parece suficiente; habría que llegar a la empresa que reúne muchos contratos.

## 5. Preguntas que deciden todo

| Falta saber | Pregunta |
|---|---|
| Si duele | "¿Qué hicieron la última vez que la revisión les retrasó o encareció una entrega?" |
| Si basta lo que ya tienen | "¿Qué umbral o muestreo usan hoy y por qué no lo han bajado más?" |
| Si la garantía vale dinero | "¿Quién tendría que firmar para revisar menos, y qué prueba le pediría?" |
| Cuánto cuesta un error | "¿Cuánto costó el último error que llegó al cliente?" |
| Si hay datos | "¿Guardan cada voto por separado, con persona y fecha, o solo la decisión final?" |

**Señal para abandonar:** que respondan que su umbral actual basta, que el contrato obliga a revisarlo todo o que no guardan los votos por separado.

## 6. Criterios y límites

Se cumplieron los criterios de `CRITERIOS_ANTES.md` en precios (más de 6) y competidores (7, dos con pruebas débiles). El de clientes se cumple **solo en parte**: para etiquetado hay empresas que venden el servicio, no una prueba pública de cuánto pagan por repetir etiquetas.

- El buscador funciona desde Estados Unidos y ve mal los pliegos españoles. No abrí ningún pliego completo.
- "No encontré garantía publicada" no significa que no exista: puede estar en contratos privados.
- Apenas hay datos de bancos, aseguradoras y empresas privadas españolas. Podrían ser mejores clientes.
- No calculé el tamaño del mercado: faltan volúmenes fiables.
- Al consultar dos PDF, la herramienta web guardó copias automáticas (unos 626 KB) en su carpeta interna, fuera de esta. No se usaron ni se borraron.
