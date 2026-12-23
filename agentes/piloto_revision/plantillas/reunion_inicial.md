# Reunión inicial con el cliente (60–90 minutos)

> **¿Qué pasa cuando el sistema se equivoca, y cuáles de esos errores tendría que revisar siempre una persona?**

Asisten quien usa el resultado, quien responde de los errores y quien conoce los datos. Primero hablan ellos; no se enseña ninguna cifra.

1. Cuente las tres últimas veces que el sistema se equivocó. ¿Quién se dio cuenta, cuándo y qué costó?
2. ¿Qué **tipos de caso** hay? Entre 3 y 10, y cada caso se puede asignar a uno **antes** de revisarlo. Una fila por tipo en `consecuencias.csv`.
3. Para cada tipo: ¿qué pasa si falla?, ¿quién lo sufre?, ¿se puede deshacer?, ¿cuánto se tarda en notar?
4. **¿Siempre persona?** Sí, si basta un solo error para causar un daño que no se puede deshacer, o si lo exige una norma o un contrato. Lo decide el cliente. El programa nunca quita un tipo de esta lista.
5. **¿Grave?** Sí, si el cliente querría una llamada el mismo día.
6. **Coste** relativo: el error más leve vale 1. «¿Cuántos errores leves cambiaría por uno de estos?»
7. **Tolerancia** de errores graves en lo que no se revisa a propósito. Se elige con `revision.py planificar`, viendo cuánto trabajo cuesta.
8. ¿Hay al menos 60 **errores reales** ya conocidos que llegaran por reclamaciones, devoluciones u otra vía distinta de revisar casos? Son los controles.
9. ¿Cuántos casos entran al día y cuántos puede revisar una persona sin prisas? ¿Quién hace de árbitro?

| Acuerdo | Valor |
|---|---|
| Sistema y versión | |
| Tipos que siempre revisa una persona | |
| Tolerancia de errores graves | |
| Casos al día, cupo y muestra al azar | |
| Revisores y árbitro | |
| Quién puede parar el sistema | |
| Fecha y firmas | |
