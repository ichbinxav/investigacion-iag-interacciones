# Datos nuevos para el examen de la versión 2 (descargados el 23-12-2026 con permiso del dueño)

| Datos | Origen | Licencia | Estado |
|---|---|---|---|
| Galaxy Zoo DECaLS, campañas 1 y 2 | Zenodo, registro 4573248; md5 e9de511c… comprobado | CC BY 4.0 | 92.960 galaxias, de 20 a 70 votos (mediana 38). Recuentos enteros que suman el total. 1.854 con aviso de tamaño |
| MuSiQue-Ans 1.0 | Copia de terceros en Hugging Face (dgslibisey/MuSiQue); la copia no declara licencia; los autores la publican como CC BY 4.0 | Ver nota | 19.938 preguntas de entrenamiento (desarrollo) y 2.417 de «dev» (examen, cerrado) |

**Reparto de Galaxy Zoo:** por huella SHA-256 de `nucleo-v2-20261223-` + nombre; 46.569 de desarrollo y 46.391 de examen.

**La mitad de examen y el archivo original están cerrados (sin permiso de lectura) hasta congelar la versión 2.** Nadie ha mirado sus resultados: solo formato y recuentos totales.

Aviso del agente de datos: solo hay recuentos, sin orden de los votos. Barajar es legítimo porque el número de votos no dependía de las respuestas en estas campañas.

**Reparto de MuSiQue.** La parte «dev» tiene otra mezcla de dificultad que la de entrenamiento (2, 3 y 4 pasos: 52 %, 31 % y 17 %, frente a 72 %, 22 % y 6 %), y la garantía exige casos del mismo origen. Por eso:
- desarrollo y examen salen de la parte de entrenamiento, repartida por huella del identificador (`desarrollo.jsonl` y `examen.jsonl`, este cerrado);
- la parte «dev» queda cerrada como prueba natural de cambio para el aviso.
El archivo de entrenamiento original se borró tras repartirlo (se puede volver a bajar; sha256 83a75b1e…).
