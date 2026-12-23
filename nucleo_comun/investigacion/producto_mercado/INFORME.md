# ¿Qué cliente tiene más coste evitable demostrable y menos competencia? (23-12-2026)

## Respuesta
**Los operadores de agua de consumo medianos y grandes que pagan análisis a un laboratorio externo.** Es la mejor combinación que he encontrado, no un negocio demostrado. No hay ningún sector que gane a la vez en dinero, prueba y falta de rivales.

**Por qué ellos**
- La ley ya dice cuándo se puede medir menos: tres años por debajo del 60 % del límite para bajar la frecuencia; por debajo del 30 %, para quitar el parámetro. Hace falta además una evaluación de riesgo favorable.
- Guardan los resultados. En España se notificaron 15,8 millones de determinaciones en agua de consumo en 2024.
- En 2024, **al menos** el 96,6 % de las zonas que midieron mercurio no tuvo ningún resultado por encima del 50 % del límite. En selenio, al menos el 99,6 %; en níquel, el 95,6 %; en plomo, el 89,3 %.
- Hay facturas públicas: un operador adjudicó 3,77 millones de euros por tres años de análisis.

**Lo que enfría la idea**
- **No sé qué parte de la factura es evitable.** Quitar un metal no ahorra casi nada si el laboratorio mide todos a la vez.
- Una estimación oficial británica, vista solo en el buscador, da 0,7 millones de libras al año de ahorro frente a 2,35 millones de coste inicial. Es un mercado pequeño.
- **Nuestra matemática casi no hace falta:** la regla legal se comprueba con una hoja de cálculo. Lo vendible es el expediente que acepta Sanidad.
- Ya hay un rival en EE. UU. y una herramienta pública española para parte del trabajo.

**Orden que propongo:** 1) agua de consumo, como prueba barata; 2) inspección de tuberías en refinerías, con más dinero por cliente pero con especialistas ya dentro; 3) ensayos clínicos, solo a través de un socio. **No entraría** en abaratar IA ni en vender «menos lecturas de sensor».

**Decisión:** no programar nada hasta que un operador enseñe su factura desglosada y el ahorro neto pase del 10 % (sección 6).

## 1. Comparación

«Leído» = he abierto la fuente. «Buscador» = solo he visto el resumen del buscador.

| Cliente | Coste evitable con prueba pública | Competencia encontrada | Valoración |
|---|---|---|---|
| **Agua de consumo** | Regla legal [1, 2]. Nueva Jersey estimó ≥5,1 M$ al año de ahorro sobre 6,4 M$ de análisis de plaguicidas, con un estudio de 1 M$ (1996) [3]. Leído | NJBSoft avisa de quién mide de más [4]; GEPSA, del Ministerio y AEAS, ayuda a hacer el plan [5]. Leído. Laboratorios y consultoras | **Primera opción.** Prueba clara, poco dinero por cliente |
| **Refinerías: puntos de medida de espesor** | Un caso: 55 % menos puntos en corrosión general y 39 % en localizada [6]. Otro: 27 % menos coste de inspección, pero **añadiendo 73 puntos** [7]. Leído; son vendedores | Becht y Vysus (leído); E2G/CorrSolutions (buscador) | Segunda. Un fallo es una fuga |
| **Ensayos clínicos: cotejo con el original** | Solo el 1,1 % de los datos se corrige por ese cotejo [8]. En ensayos de más de 1.000 personas iniciados en 2024, el 30 % aún lo coteja todo y el 82 % lo revisa todo [9]. Leído | CluePoints, comprada por EQT en 2024; Cyntegrity, Lokavant, TRI (buscador) | Mucho dinero, terreno ocupado |
| **Aguas subterráneas contaminadas** | Tres sitios: entre 6 y 51 % menos muestras, mediana 39 % [10]. Leído | MAROS y otros métodos públicos; Locus (buscador) | La mejor prueba técnica, pero **de 300 a 36.500 $ al año por sitio** y el estudio cuesta de 6.000 a 10.000 $ |
| **Calibración industrial** | Una planta eliminó 234 calibraciones al año; otra halló un 4,5 % fuera de tolerancia (buscador, vendedores) | Beamex/Emerson, Endress+Hauser, Fluke | Servicio ya ofrecido por fabricantes |
| **Laboratorio farmacéutico** | McKinsey habla de 25–45 % por digitalizar (buscador). No es ahorro por medir menos | Sin estudiar a fondo | Regulación pesada; prueba insuficiente |
| **Revisión humana de IA** | No encontré una medida pública fiable de cuánto se revisa de más | Umbral de confianza ya incluido en productos de documentos: Google, ABBYY (buscador) | Puede existir, pero **hoy no es demostrable desde fuera** |
| **Revisión de documentos legales** | La revisión es el 73 % del coste de entregar documentos, según RAND 2012 (buscador) | Revisión asistida, asentada desde hace más de diez años | Coste grande, llegamos tarde |
| **Mamografías** | 44 % menos lecturas en un ensayo aleatorizado (buscador) | ScreenPoint y otros; producto sanitario | Fuera de alcance |
| **Chips** | Un fabricante redujo a la mitad el tiempo de prueba de un producto y un 17 % el de otro (buscador) | Advantest, NI, PDF Solutions; patentes | Ocupado |
| **Uso de modelos de IA** | Ahorro propio frente al filtro sencillo: 0,19 $ por 1.000 preguntas (`union_coste`) | Muchos proveedores, caché incluida y precios a la baja | **Descartar** |
| **Sensores con batería** | Ahorro propio deducido: ≤1,9 % de carga (`producto/sensores_bateria`) | Reglas del fabricante y una patente | **Descartar** |

«Poca competencia» significa que en unas pocas búsquedas solo encontré un producto que haga justo eso. **No prueba que no haya más.**

## 2. Lo que dicen los datos españoles
Fuente: Ministerio de Sanidad, informe de 2024 [11] y su anexo de parámetros [12], leídos. Recuento en `cota_zonas.py`; las clases suman el total publicado en los 14 parámetros.

### Teorema 1. Zonas limpias a partir de un recuento — DEMOSTRADO
**Hipótesis.** Hay Z zonas, cada una con al menos un resultado. Cada resultado pertenece a una sola zona. En total, K resultados superan un corte c.
**Enunciado.** Al menos max(0, Z−K) zonas no tienen ningún resultado por encima de c. Sin más información, la cota no se puede mejorar.
**Prueba.**
1. A cada zona con algún exceso se le asigna uno de sus excesos.
2. Dos zonas no comparten resultado, así que las asignaciones son distintas. Hay, pues, como mucho K zonas con exceso, y nunca más de Z.
3. Quedan al menos Z − min(Z,K) = max(0, Z−K) zonas limpias.
4. *No se mejora:* si K ≤ Z, se pone un exceso en cada una de K zonas; si K > Z, uno en cada zona y el resto en cualquiera. Se alcanza la igualdad. ∎

**Comprobación.** 216 repartos con 3 zonas y uno o dos resultados por zona: ninguno incumple la cota y 162 la alcanzan. Es un argumento elemental; no se reclama novedad.

| Parámetro | Zonas que lo midieron | Corte (% del límite) | Resultados por encima | Zonas limpias, como mínimo |
|---|---:|---:|---:|---:|
| Antimonio | 7.766 | 50 | 20 | 99,7 % |
| Selenio | 7.784 | 50 | 32 | 99,6 % |
| Tri + tetracloroeteno | 7.749 | 50 | 92 | 98,8 % |
| Cobre | 7.982 | 50 | 152 | 98,1 % |
| Mercurio | 7.772 | 50 | 261 | 96,6 % |
| Benceno | 7.756 | 50 | 303 | 96,1 % |
| Níquel | 7.931 | 50 | 352 | 95,6 % |
| Cadmio | 7.796 | **20** | 631 | 91,9 % |
| Plomo | 8.383 | 50 | 898 | 89,3 % |
| Benzo(a)pireno | 7.750 | 50 | 861 | 88,9 % |
| Arsénico | 7.817 | 50 | 1.292 | 83,5 % |
| Fluoruro | 7.981 | 47 | 1.666 | 79,1 % |
| Nitrito | 8.262 | **20** | 3.618 | 56,2 % |
| Nitrato | 8.179 | 20 | 26.488 | sin información |

**Lectura correcta (DEDUCIDO).** Esas zonas pasaron en 2024 la parte numérica para bajar frecuencia. Con cadmio y nitrito pasaron también la de quitar el parámetro. **No significa que puedan hacerlo ya:**
- es un año y la ley pide tres;
- falta la evaluación de riesgo y haber cumplido la frecuencia;
- algunas pueden tener ya la reducción concedida;
- *E. coli*, enterococo y turbidez no se pueden reducir nunca.

**Plaguicidas.** Son 1.517.505 determinaciones, el 9,6 % del total. El 99,67 % no pasa de 0,03 µg/L, que es el 30 % del límite general. Para varias sustancias y para las no autorizadas el límite es más estricto, así que ese porcentaje no vale para todas. No aplico el teorema: hay cientos de sustancias por zona.

## 3. Por qué muchos resultados limpios pueden ahorrar poco

### Teorema 2. Quitar parte de un paquete no ahorra — DEMOSTRADO
**Hipótesis.** Una visita cuesta c₀. Cada paquete g cuesta c_g si se pide al menos uno de sus parámetros, sin descuento por pedir menos. Cada parámetro está en un solo paquete.
**Enunciado.** Al dejar de medir un conjunto R, el ahorro es la suma de c_g de los paquetes contenidos enteros en R, más c₀ si no queda nada que medir.
**Prueba.** Si queda algún parámetro de g, su coste sigue siendo c_g y aporta cero. Si no queda ninguno, desaparece c_g. La visita solo desaparece si no queda ningún paquete. Se suma. ∎

**Consecuencia.** Lo que hay que contar no son parámetros limpios, sino **paquetes enteros limpios en la misma zona**. Los datos nacionales no lo dicen. Si el laboratorio cobra cada parámetro por separado, el ahorro sí es proporcional.

### Teorema 3. Cuándo se puede demostrar el ahorro sin hacer un experimento — DEMOSTRADO
**Hipótesis.** Un historial fijo de casos. Se compara el método actual con otro que elige lecturas según lo ya leído. Medir no cambia lo medido. Los costes se conocen.
**Enunciado.**
(a) Si el historial guarda todas las lecturas que pediría el método nuevo y la decisión de referencia, su coste y sus discrepancias **en ese historial** se calculan exactamente.
(b) Si el método nuevo pide una lectura que falta, dos de sus valores posibles llevan a decisiones distintas y nada más permite descartarlos, hay dos realidades compatibles con el historial y con resultados distintos: no se puede saber.
**Prueba.** (a) Se repite el método paso a paso; cada lectura pedida está guardada, así que se conocen sus elecciones, su coste y su decisión. (b) Se completa la lectura ausente con cada uno de los dos valores que llevan a decisiones distintas. El historial es el mismo y una de las dos discrepa de la referencia. ∎

**Consecuencia (DEDUCIDO).** El mejor cliente es quien **hoy lo mide todo y lo archiva**. Agua, ensayos clínicos y aguas subterráneas lo cumplen bastante bien. En inspección y ensayos clínicos hay que vigilar la tercera hipótesis: medir provoca reparaciones y correcciones. Nada de esto garantiza el futuro.

## 4. Dinero real y precio posible

| Factura pública | Importe | Al año |
|---|---:|---:|
| Mancomunidad de los Canales del Taibilla, adjudicado, 2023–2026 [13] | 3.770.504 € | 1.256.835 € |
| Consorcio de Aguas de la Zona Gaditana, estimado, 48 meses [14] | 551.340 € | 137.835 € |

**Tope de precio — DEMOSTRADO, con cuentas simples.** Si el cliente gasta F al año, evita una parte s y tramitarlo le cuesta T al año, no pagará de forma racional más de sF − T solo por ese ahorro.

**Ejemplo SUPUESTO**, con s entre 10 y 20 %, T = 0 y cobrando un tercio del ahorro:
- factura de 138.000 €: entre 4.600 y 9.200 € al año;
- factura de 1,26 millones: entre 42.000 y 84.000 € al año.

Con facturas como la segunda hay negocio de servicio. Con facturas como la primera, solo si el trabajo es casi automático.

## 5. Rivales y razones para no comprar
**Rivales, de más a menos peligroso (CONJETURA)**
1. **Hacerlo en casa.** El técnico de calidad aplica el 60 % y el 30 % con una hoja de cálculo.
2. **El programa que ya usan.** NJBSoft compara historial y norma en EE. UU.; copiarlo es fácil.
3. **GEPSA**, para el plan sanitario. Su página no menciona que calcule reducciones; no pude abrir el manual.
4. **Laboratorio o consultora.** El laboratorio cobra por análisis: tiene poco interés en ofrecerlo, pero puede bajar el precio.

**Razones para decir que no**
- «Ahorro poco y, si pasa algo, salgo en el periódico.»
- «Necesito permiso de Sanidad.» En Aragón exige tener antes el plan aprobado e implantado [15].
- «Ni siquiera cumplo la frecuencia actual.» Es la primera deficiencia que cita el Ministerio [11]. Ese cliente necesita medir **más**.
- «El contrato con el laboratorio ya está firmado.»
- «Mis análisis van en paquete.»
- «Mi personal cuesta lo mismo.» Un laboratorio propio solo ahorra reactivos si no reduce capacidad.
- «El límite va a cambiar.» El del plomo baja de 10 a 5 µg/L en 2030 en red, depósitos y salida de planta, y en 2035 en el grifo [12]. El corte de 5 µg/L usado aquí será entonces el 100 % del límite, así que el recuento del plomo dejará de servir.

En aguas subterráneas la resistencia está documentada: al presentar los recortes, cada punto que se quería quitar tenía para alguien un valor subjetivo, y el informe avisa de la oposición de los interesados [10].

## 6. Prueba barata antes de construir
**Cliente:** operador con plan sanitario aprobado, tres años de datos, laboratorio externo y factura superior a 300.000 € al año (umbral mío).

**Oferta:** «Le digo qué análisis puede pedir que le reduzcan, cuánto ahorra de verdad y le preparo la solicitud. También le digo dónde mide de menos.»

1. Pedir tres años de resultados, el calendario y la factura por paquetes.
2. Comprobar por zona, punto y parámetro: 60 %, 30 %, frecuencia cumplida, exclusiones y permisos ya concedidos.
3. Contar solo paquetes enteros y visitas eliminadas.
4. Fijar antes cuándo se vuelve a medir más: subida de tendencia, cambio de captación, tormenta o cambio de límite.
5. Contrastar con lo que haría el técnico con su hoja de cálculo.

**Seguir** si se cumplen las cuatro: ahorro neto ≥10 % de la factura; el técnico no lo tenía ya; Sanidad acepta tramitarlo; el cliente paga el piloto. **Parar** si falla una. Con tres operadores que digan que no por el mismo motivo, pasar a refinerías y solo como socio de una empresa de inspección.

**Encaje con lo nuestro (DEDUCIDO).** Sirven la contabilidad de coste y riesgo y la vigilancia de cambios. Pero la del núcleo **falla en votos**: no se puede vender como alarma. La fórmula de ventanas, WeightLab y la política aprendida no aportan nada aquí.

## 7. Qué queda abierto
- Qué parte de la factura son paquetes enteros evitables. **Es la pregunta que decide todo.**
- Cuántas reducciones se piden, se conceden y ya están aplicadas.
- Si las zonas limpias de 2024 lo fueron también en 2022 y 2023.
- Si algún programa europeo ya lo hace. La búsqueda fue corta.
- La cifra británica (0,7 M£ de ahorro anual al tercer año; 2,35 M£ de coste en tres años): los documentos de Defra dieron error al abrirlos.
- Revisión humana de IA: podría haber más dinero, pero solo se sabrá con datos de un cliente.
- Ningún cliente ha sido contactado. No hay ahorro real demostrado.

## Fuentes
Leídas:
1. [Directiva (UE) 2020/2184, anexo II, parte C](https://legislation.gov.uk/eudr/2020/2184/annex/II/part/C) (copia británica del texto de la UE)
2. [Real Decreto 3/2023](https://boe.es/buscar/act.php?id=BOE-A-2023-628), leído mediante extracción automática por partes
3. [USGS, Nueva Jersey, plaguicidas](https://www.usgs.gov/publications/vulnerability-public-drinking-water-supplies-new-jersey-pesticides)
4. [NJBSoft, reglas de auditoría](https://njbsoft.com/2019/12/23/new-audit-rules-in-sams-drinking-water)
5. [GEPSA](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/gepsa/home.htm)
6. [Becht, ARPEL 2025](https://arpel.org/hubfs/Archivos%202025%20%5BEva%5D/Innovarpel%202025/Presentaciones/Bloque%201/B1A_C2_%20Goldstein%20-%20Becht.pdf)
7. [Vysus, 2025](https://www.vysusgroup.com/case-studies/significant-benefits-realised-through-condition-monitoring-location-cml-optimisation)
8. [Medidata y TransCelerate, 2014](https://www.clinicalleader.com/doc/medidata-transcelerate-biopharma-inc-clinical-trial-0001) (nota de prensa; el [artículo](https://link.springer.com/article/10.1177/2168479014554400) no se pudo abrir)
9. [ACRO, junio de 2025](https://www.acrohealth.org/wp-content/uploads/2025/06/ACRO_2025-RBQM-Report_Final-062425.pdf)
10. [EPA 542-R-04-001a, 2004](https://clu-in.org/download/char/542-r-04-001a.pdf)
11. [Sanidad, informe 2024](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/docs/2024_Informe_AC.pdf)
12. [Sanidad, anexo III de 2024](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/docs/2024_Anexo_III._Parametros.pdf)
13. [TED 471691-2023](https://ted.europa.eu/en/notice/471691-2023/pdf)
14. [TED 204217-2026](https://ted.europa.eu/en/notice/204217-2026/pdf)
15. [Aragón, programa de vigilancia 2024](https://www.aragon.es/documents/d/guest/pvach_2024-pdf)

Vistas solo en el buscador: [Defra](https://consult.defra.gov.uk/water-quality/drinking-water-regulations-2017/supporting_documents/Water%20Supply%20Water%20Quality%20Impact%20Assessment.pdf) · [EQT y CluePoints](https://eqtgroup.com/news/2024/eqt-to-acquire-majority-position-to-support-the-growth-of-cluepoints-a-leading-provider-of-ai-powered-software-solutions-used-for-data-interrogation-and-analytics-in-clinical-trials/) · [E2G](https://e2g.com/industry-insights-ar/optimizing-corrosion-monitoring-programs-with-bayesian-analysis) · [Locus](https://envirotech-online.com/news/groundwater-monitoring/111/locus-technologies/new-long-term-monitoring-optimization-software-helps-customers-reduce-groundwater-well-monitoring-nbsp/8274) · [calibración, Cork](https://www.manufacturing.net/home/article/13149748/new-calibration-approach-improves-efficiency) · [calibración, 4,5 %](https://de.slideshare.net/JohnCumminsCPIP/key-steps-in-transforming-a-calibration-program-slideshare) · [McKinsey](https://www.mckinsey.com/industries/life-sciences/our-insights/digitization-automation-and-online-testing-embracing-smart-quality-control) · [RAND](https://www.rand.org/pubs/research_briefs/RB9650.html) · [Google, revisión humana](https://docs.cloud.google.com/document-ai/docs/hitl) · [ABBYY](https://www.abbyy.com/blog/human-in-the-loop-ai/) · [mamografía](https://pubmed.ncbi.nlm.nih.gov/39904652/) · [chips](https://semiengineering.com/adaptive-test-ramps-for-data-intelligence-era) · [chips, caso ams](https://www.electronicdesign.com/technologies/test-measurement/article/21206483/semiconductor-test-real-time-adaptive-test-algorithm-can-safely-reduce-wafer-testing-time-and-cost)

**Archivos:** `cota_zonas.py`, `cota_zonas.json`, `salida.txt`. Un solo cálculo, de menos de un segundo. No se guardaron aquí los documentos consultados.
