# LIII · Aplicaciones y pilotos propuestos

No se contactó con fabricantes ni se realizó un piloto de producción. Las duraciones y criterios son propuestas internas. No hay evidencia de disposición a pagar ni estimación fiable de precio.

## Orden de evaluación

| Orden | Usuario y operación evitable | Integración y ventaja que debe demostrar |
|---|---|---|
| 1 | Equipos que encargan revisiones humanas por lote para una decisión discreta | Integración de software relativamente sencilla. Estado de compra antes de cada orden y control exacto de empates. La mayoría irrevocable es básica. El valor diferencial tendría que estar en la programación y la integración. Excluir contratos prepagados o tareas que requieran toda la distribución. |
| 2 | Laboratorio de óptica o fabricante de cámaras de un píxel | Alto interés científico, integración compleja. Ensayar ahorro de tiempo o fotones por objeto frente a la regla simple más barata que cumpla los mismos límites. No se conoce el coste marginal. |
| 3 | Microscopía de materiales con filtro espectral programable | Cada banda que se puede omitir evita una etapa real, pero su duración varía. Verificar picos por banda y velocidad de sintonización. El control fijo fue fuerte en LII. |
| 4 | Equipos de prueba electrónica con lecturas secuenciales | Solicitar trazas con marcas temporales, costes y criterios finales. Las lecturas en paralelo pueden anular el beneficio. Aún no se ha demostrado una ventaja en obleas ni en dispositivos. |

Aplazar control médico o de seguridad, decisiones con perjuicio personal y cualquier función sin tolerancia definida. Un sensor que captura todas las bandas simultáneamente solo podría ahorrar almacenamiento o cálculo si omitir bandas no acorta la exposición.

## Instituciones y actores que podrían evaluar compatibilidad

- [Texas Instruments DLP6500FLQ](https://www.ti.com/product/DLP6500FLQ) es una referencia de componentes. Con DLPC900 declara máximos de 9.523 patrones binarios/s y 1.031 patrones grises de ocho bits/s precargados con modulación de iluminación. Para entrada externa gris cita hasta 360 Hz. Son límites del componente, no tasas de una cámara terminada.
- [ViALUX ALP Controller Suite](https://www.vialux.de/Website/PDF/ALP/E_ALP-4%20Controller-Suite.pdf) es un potencial proveedor de control programable para un banco de micromirrors. Verificar compatibilidad de secuencias, disparo, licencias y transferencia. No se implementó conexión a su API.
- [Photon etc. HyperCube](https://www.photonetc.com/products/hypercube/) es un ejemplo de filtro sintonizable. Un integrador de este tipo de óptica podría evaluar decisiones secuenciales por banda. La interfaz disponible y el coste por salto necesitan confirmación.
- [Amazon Mechanical Turk](https://requester.mturk.com/pricing) es una plataforma de operaciones de etiquetado, no un comprador confirmado. Contrastar comisiones y pagos indivisibles con el contrato real.
- Los rivales técnicos inmediatos son la lógica actual del instrumento, una selección fija de bandas, potencia con reparación voraz, Cake Cutting y reglas de parada por estabilidad. Se debe comparar también con la decisión empresarial de conservar el proceso actual. No se atribuyen tecnologías de un artículo a productos comerciales concretos.

## Presupuesto físico de cribado

Supuesto simplificador de una exposición por patrón binario no firmado y suma de planos por software. Representar L niveles uniformes exige como máximo techo(log₂ L) planos binarios con ganancias conocidas, si se acepta el error propagado. Q56 a siete niveles consumiría 168 planos, B86 binario 86, B58 binario 58 y C23 con hasta 280 valores positivos en escala 1/280 requeriría hasta 207 planos con nueve bits. Q26 se valorará según los niveles efectivamente implementados. Para 27 coeficientes Walsh firmados con dos patrones complementarios se obtienen 54 planos. Repetir en las dos fechas duplica estos números si no hay referencia reutilizable. Validar cada rama con sus propios límites de amplitud, soporte y ruido.

En el ejemplo de TI, 56 patrones grises precargados a velocidad máxima requieren al menos 54,3 ms de presentación frente a 86 binarios en unos 9,03 ms. La comparación solo ilustra cuánto puede cambiar el orden de costes. La cifra de nueve bits de C23 no cabe en una lectura gris de ocho bits con la resolución nominal indicada. Para planos de peso 2^j/D y error máximo por plano eⱼ se debe presupuestar Σ 2^j eⱼ/D antes de añadir deriva y error de modulación. Los patrones complementarios acumulan errores en ambas partes. Una política que usa cuatro fallos por suma no implica que se toleren cuatro por plano ni un patrón defectuoso permanente.

## Piloto A · Programación de compras

Duración propuesta de tres semanas con un responsable de compras y un ingeniero. Primera semana, congelar una decisión de mayoría, universo de asignaciones, empates, precios, lotes mínimos, latencia y gastos de coordinación. En la segunda, reproducir campañas cerradas sin revelar votos restantes al planificador. Comparar compra completa, orden al azar, regla simple por pendientes y propuesta. En la tercera, si hay aprobación presupuestaria, contrastar en lotes prospectivos independientes con una auditoría ciega adicional pagada. Prohibir la cancelación de trabajo ya encargado. Criterio de aceptación de cero discrepancias frente a la votación completa en replay y límite inferior unilateral del 95 % del ahorro incremental por campaña positivo frente a la mejor regla congelada. Analizar cambios de composición del panel. Si cada tarea exige estimar la distribución, redefinir la calidad y repetir la validación.

## Piloto B · Control de adquisición óptica

Duración propuesta de seis semanas con ingeniero de óptica, responsable de calidad y desarrollador. Necesarios modulador, detector, controlador sincronizado, referencia de alta calidad, cronómetro y medidor de energía del sistema. Dos semanas para caracterizar respuesta, ruido por nivel, saturación, coste de patrón, simultaneidad y estabilidad de la muestra. Dos semanas con datos históricos y objetos de desarrollo, calibración segregada y motor en observación. Dos semanas para secuencias prospectivas sobre objetos nuevos en orden aleatorio con referencia completa intercalada. Conservar todas las abstenciones. Registrar identificación de objeto, aparato y jornada, versión, patrones emitidos, inicio y fin, señal, energía de enchufe, etiquetas, defecto, coste y decisión. Alternar referencia completa, potencia reparada, Cake Cutting, selección fija y controlador. Predefinir tarea, gravedad mínima, margen de calidad, horizonte y métrica por banda. No ajustar con el ensayo.

Criterio propuesto de beneficio neto positivo tras integración amortizada y coste de decisiones incorrectas, límite inferior unilateral al 95 % por objeto o día independiente, y límite superior de error entre paradas inferior al 1 %. Para cero fallos independientes de probabilidad común hacen falta 299 paradas para el último criterio. Para sensibilidad a defectos usar como denominador los casos positivos independientes y exigir un límite propio. Corregir multiplicidad y definir cobertura mínima de paradas para que abstenerse siempre no suponga éxito. Si no se alcanza la muestra, declarar inconcluso o extender el ensayo con diseño secuencial predefinido.

## Licencia

Antes de atribuir valor de licencia, obtener evidencia del coste marginal, interfaz accesible y control competitivo. El máximo teórico de pago anual sería el ahorro diferencial conservador frente al mejor proceso alternativo tras los costes propios del cliente. Hoy no existe un importe respaldado. El primer contrato razonable sería una evaluación técnica de integración con criterios de salida y derechos de datos, no una regalía respaldada por ventas supuestas.
