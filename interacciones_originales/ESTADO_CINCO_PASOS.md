# Interacciones: ejecución de los cinco pasos (23-12-2026)

## 1. Examen V2: estado de cierre

El examen reservado sigue cerrado. `nucleo_comun/v2/CRITERIO_V2.md` está marcado BORRADOR, pide al menos cuatro aplicaciones públicas fijadas previamente y `RELEVO.md` indica que el auditor quedó a medias. El relevo prohíbe abrir `nucleo_comun/datos_nuevos/*/examen.*` antes del cierre y de que INTERACCIONES pase el examen una vez. No se ha leído ni gastado ese examen aquí.

He repetido una comparación de desarrollo con el adaptador Galaxy Zoo ya escrito, 3.000 galaxias de calibración y 42.608 del resto del desarrollo, con `propuesta=[]`, semilla 0 y la política V2 íntegra. Frente a la regla `parar con ventaja de 5 votos` sobre los mismos votos:

| Medida, solo desarrollo | V2 | Ventaja 5 |
|---|---:|---:|
| Votos medios | 12,3634 | 11,9112 |
| Fallos | 482/42.608 (1,131 %) | 559/42.608 (1,312 %) |

Relación de costes V2/simple = 1,03797; IC emparejado por 2.000 remuestras de casos `[1,03635; 1,03967]`. El azar de calibración no está en el intervalo. Esta regla simple no fue recalibrada en esta prueba, y el rival fuerte estricto ya documentado usa 11,58 votos. No se contaron vigilancia ni coste de las consultas de calibración. Es señal de fracaso del límite del +3 % en este desarrollo, no un veredicto del examen. Código: `compara_desarrollo.py` (requiere `nucleo2.py`, `gz.py`, `ad_galaxias.py` y `desarrollo.npz` del repositorio).

**Cierre requerido antes de examinar:** completar auditor; fijar cuatro aplicaciones y sus rivales, riesgo y presupuesto; resolver el reparto por grupos conectados de MuSiQue; especificar la suma de coste de calibración y auditoría y el horizonte de amortización; congelar huellas de código y protocolo. Si se sigue con V2 sin cambios, publicar el resultado desfavorable sin reajustar tras abrir el examen.

**Auditoría parcial repetida aquí:** `a1_moneda.py fuga` pasó la prueba de separación entre datos de elección y de evaluación en tres semillas; enumeró 69 sucesiones de umbrales, con 0 diferencias frente al algoritmo, y el reparto de márgenes sumó 0,05 en seis repeticiones. Es una pieza del auditor, no el cierre de todos sus módulos.

## 2. Vigilancia

Ya existe `nucleo_comun/v2/vigilancia.py`, con teoría y ensayos de desarrollo en `VIGILAR.md`: aviso en plazo en 95,1 % de 4.800 repeticiones cuando el riesgo se triplica, y 0 falsas alarmas en 4.000 órdenes estables. El retraso prometido puede ser ~10.962 casos a riesgo 1 % y auditoría 5 %. No he repetido aquí las 4.800 pruebas ni la integración con Galaxy Zoo. **La vigilancia no convierte por sí sola el riesgo de una política en una garantía tras cambio**: entre el cambio y el aviso puede haber fallos. El examen debe registrar esos fallos y medir el coste de todas las auditorías y el retorno a referencia.

## 3. Ventaja frente a rivales

El objetivo escrito es dos aplicaciones con ventaja clara y ninguna con más de +3 %. El desarrollo de Galaxy Zoo arriba ya supera +3 % frente a una regla sencilla; frente al rival estricto de 11,58 votos la relación estimada de medias es 12,3634/11,58 = 1,0677 (los protocolos de sorteo y calibración son distintos, así que no es comparación emparejada). En documentos, el informe V2 registra +9,1 % frente a D1. Por tanto **no hay evidencia actual para afirmar que V2 cumple el criterio global**. Investigar mejoras en desarrollo es lícito, pero una V3 requiere código y protocolo nuevos y examen realmente nuevo.

## 4. Piloto físico preparado

Unidad propuesta: un lote de inspección con resultados de sensores almacenados, donde cada consulta tiene coste observado en segundos de instrumento y energía o tarifa. Adaptador: `acciones(estado)` devuelve lecturas permitidas y costes; `aplica` aporta el resultado; `fallo` compara la decisión final con una adjudicación completa e independiente. Registrar por lote: identificador, fuente, fecha, estrato, acciones disponibles, resultados completos, orden real, tiempo y coste marginal por acción, decisión de referencia y verdad adjudicada. Separar temporalmente calibración y prueba; fijar el riesgo y coste de error antes de operar. Ejecutar inicialmente en sombra sin suprimir ninguna medida física. Comparar por lote y por estrato con plan fijo, heurística especializada y referencia completa. Publicar coste completo por decisión correcta y fallos, con intervalos por bloques temporales. No hay cliente ni instrumental conectado en este turno; **no existe todavía una prueba física ni ahorro monetario medido**.

## 5. Paquete para revisión matemática externa

Enviar `ventanas/DEMOSTRACION.md` y `revision_ventanas/REVISION.md`, con los supuestos `1<k<w`, bits exactos, coste unitario y algoritmo determinista. Pedir al revisor: verificar el intercambio del certificado mínimo, el lema de `w+1` posiciones, la construcción extrema y los casos del adversario; buscar una formulación previa equivalente; separar resultado original del caso `n=w` ya conocido. Adjuntar la extensión de costes de esta rama, cuyo supuesto de dominancia y contraejemplo para costes arbitrarios deben comprobarse. La revisión interna no equivale a arbitraje externo. No se ha contactado aún a un especialista.

## Antecedentes iniciales, sin reivindicación de novedad

- Deshpande, Hellerstein y Kletenik (SODA 2014), *Approximation Algorithms for Stochastic Boolean Function Evaluation and Stochastic Submodular Set Cover*, DOI 10.1137/1.9781611973402.107: marco de evaluación secuencial y aproximaciones para varios umbrales simultáneos.
- Shin, Ramdas y Rinaldo, *E-detectors: A Nonparametric Framework for Sequential Change Detection* (2024), https://nejsds.nestat.org/journal/NEJSDS/article/59/text: antecedentes directos de detección secuencial con garantías de falsa alarma.

Una búsqueda inicial no acredita originalidad del teorema de ventanas ni de la extensión con costes. Hace falta lectura completa y revisión independiente.
