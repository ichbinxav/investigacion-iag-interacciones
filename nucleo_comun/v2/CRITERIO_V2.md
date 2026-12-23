# Núcleo común, versión 2: criterio (BORRADOR hasta fijar los datos nuevos; 23-12-2026)

**Objetivo.** Un solo núcleo que, en cada aplicación, gaste menos que el mejor método conocido de esa aplicación con el mismo riesgo, y que diga cuánto queda hasta el mínimo.

**Qué cambia respecto a la versión 1** (todo sale de trabajos ya hechos, en `investigacion/nucleo_*` y `revision/competidor`):
1. Las reglas sencillas se prueban con todos los casos, en orden fijo; solo lo aprendido aparta casos (procedimiento P*).
2. Reglas de dos señales.
3. Aprendizaje con árboles potenciados y parada óptima.
4. Detector de cambios con reinicio y auditoría que para cuando el veredicto es seguro.
5. Informe de techo: suelo certificado de coste, para saber cuánto margen queda.

**Desarrollo.** Solo la mitad de desarrollo de la versión 1. La mitad de examen antigua está gastada: no confirma nada.

**Examen (una vez, con el núcleo y los adaptadores congelados con SHA-256).** Datos NUEVOS, por fijar: [FIJAR al menos cuatro aplicaciones con datos públicos no usados en el proyecto]. Las aplicaciones se eligen antes de mirar resultados y se publican todas.

**Rivales.** En cada aplicación, el mejor método conocido de su bibliografía más las mejores reglas sencillas, ajustados con los mismos casos, el mismo riesgo y la misma confianza. Entre los que cumplen el riesgo.

**Éxito.**
- Riesgo cumplido en todas, y en 40 repartos al azar incumple como mucho el 10 %.
- Coste total, con auditoría: gana con claridad (intervalo del 95 % entero a favor) en al menos dos aplicaciones y en ninguna gasta más de un 3 % extra.
- Cambios: si el riesgo sube al triple, avisa dentro del retraso fijado para cada aplicación [FIJAR con la cota de `nucleo_alarma`], con las falsas alarmas dentro de su garantía.
- Se publica, sin que decida: distancia al suelo certificado y tamaño de cada adaptador, separando su modelo propio.

**Fracaso.** Cualquier otra cosa. Se publica igual.

## Añadido el 23-12 a las 12:50, antes de congelar nada (sigue siendo BORRADOR)

El examen debe responder a las cuatro filas de `QUE_HAY_QUE_DEMOSTRAR.md` que tocan a Interacciones, cada una por separado:

| Qué se demuestra | Cómo se examina | Fracasa si |
|---|---|---|
| **Ahorro** | Coste total (calibración, vigilancia, verificaciones y vuelta a la referencia incluidas) frente a la mejor alternativa fuerte de cada aplicación, con la misma exigencia de riesgo. Intervalos que cuentan el azar de calibrar | No hay ventaja clara en al menos dos aplicaciones, o pierde más de un 3 % en alguna |
| **Fiabilidad** | Demostración escrita con hipótesis explícitas, más examen reservado que intenta romperlas: repartos al azar, riesgo por grupo reconocible, casos dependientes | El riesgo real pasa del declarado más veces de lo que permite la confianza |
| **Adaptación** | Aplicaciones nuevas: el adaptador solo describe la aplicación; el núcleo calibra con un presupuesto de casos fijado y se evalúa sin intervenir ni reajustar | Hace falta retocar el núcleo o ajustar a mano por aplicación |
| **Vigilancia** | Cambios reservados de distribución (parte «dev» de MuSiQue, casos difíciles de Galaxy Zoo): avisos a tiempo, falsas alarmas, fallos antes del aviso y coste añadido | No avisa dentro del retraso prometido o supera su tope de falsas alarmas |

**Reglas.** Versión congelada con SHA-256 antes de abrir. Un solo examen. Si se retoca algo después de verlo, esa prueba pasa a ser desarrollo y hace falta otra con datos nuevos. Resultados caso a caso, con derrotas y regresiones. Nada se llama «propio y original» sin enunciado preciso, demostración y antecedentes contrastados.

**Por componente.** El examen mide también cada pieza quitándola (reglas de dos señales, política aprendida, prueba con todos los casos, vigilancia nueva), para decir cuál da la ventaja y cuánta.

## Añadido el 23-12 a las 13:00: «qué puede hacer hoy la máquina sin intervención» (BORRADOR)

1. **Entrega:** un programa ejecutable que recibe una aplicación (acciones permitidas, costes y requisito de calidad, en un adaptador), explora dentro de un presupuesto de casos, elige una estrategia y se evalúa en datos nuevos. Una sola orden, sin parámetros por aplicación.
2. **Sin intervención:** entre entregar la aplicación y el resultado del examen no interviene nadie. Toda decisión de diseño tomada mirando esa aplicación cuenta como ajuste manual y se declara en una lista.
   - Para Galaxy Zoo, el adaptador será el de votos de la versión 1 (escrito antes de tener estos datos), cambiando solo el número de respuestas. No se probarán variantes del adaptador con datos de Galaxy Zoo.
3. **Coste de aprender:** se suma al coste total. Se da el coste con el aprendizaje incluido y el número de casos a partir del cual compensa frente a cada rival.
4. **Si no gana a la buena regla sencilla:** se entrega la prueba fallida, el código y qué pieza falla. No se presenta una mejora auxiliar (por ejemplo, la vigilancia) como si resolviera la misión.
5. **Sin ramas nuevas** hasta pasar este examen.
