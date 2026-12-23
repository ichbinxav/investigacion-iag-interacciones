# Protocolo: compensación de error guiada por activaciones en el códec (Qwen2.5-0.5B-Instruct)

Escrito antes de abrir ninguna perplejidad del examen. Los SHA-256 de este texto y del código están en `PROTOCOLO.sha256`; `brazo.py` se niega a tocar el examen si no coinciden.

**Modelo y alcance.** Se cuantizan las 168 matrices internas (357.826.560 pesos), con los mismos bits en todas. Vocabulario, normas y sesgos quedan sin comprimir en todos los brazos. Los controles oficiales usan las normas de su propio archivo. Evaluación en float32 (MPS).

**Calibración.** `cal.jsonl`, ventanas 0–127 de 512 tokens. Cada matriz se calibra con las salidas ya cuantizadas de las anteriores (orden qkv → o → gate/up → down). Amortiguación del 1 % de la diagonal media. Ventanas 160–223 de `cal`: ensayo para detectar fallos, no para decidir.

**Examen.** `dev.jsonl`, ventanas de 256 tokens (257 con el objetivo) desde la 152 hasta el final: 854. Las pérdidas de cada brazo se guardan en `resultados/sellado/` sin imprimirse y se abren una vez, con `analiza.py`, cuando estén todos los brazos.

**Brazos**
| Brazo | Qué es |
|---|---|
| orig | modelo sin comprimir |
| codec2/3/4 | códec actual: escala por columna H_ii^½, Hadamard, rejilla |
| comp2/3/4 | lo mismo con compensación LDL entre grupos y dentro del grupo; mismos bytes exactos |
| rtn3/4, gptq3/4 | cuadrícula escalar simétrica de grupos de 128, FP16 por grupo, escala por MSE; sin y con compensación |
| gptq_of, awq_of | controles oficiales de 4 bits |
| codecq2/3/4 (secundario) | códec sin compensar con escala (H_ii/E w_i²)^¼; mismos bytes |
| compn2/3/4 (secundario) | compensación sin escala por columna; 2 bytes menos por columna |

Las variantes secundarias y la escala por MSE de GPTQ se eligieron en la fase 1 con activaciones reservadas de `cal`.

**Contraste principal.** compB frente a codecB, B = 2, 3, 4. Éxito en B: el intervalo del 95 % del cambio de perplejidad queda entero por debajo de cero. Es un fracaso si incluye el cero o queda por encima, y se publica igual.
**Secundarios.** Tabla 2×2 rejilla × compensación a 3 y 4 bits; comp4 y compn4 frente a GPTQ y AWQ oficiales; codecq frente a codec; compn frente a comp. Sin corrección por multiplicidad: son descriptivos.

**Estadística.** Cambio = exp(media de diferencias de pérdida por ventana) − 1. Bootstrap emparejado por ventana, 20.000 réplicas, semilla 7. Como sensibilidad, el mismo cálculo por bloques de 8 ventanas contiguas.

**Fallos.** Si el ensayo muestra un error de código, los sellados afectados se descartan sin abrir, se corrige, se vuelve a firmar y se anota aquí y en el informe.

**Notas de ejecución fijadas antes del examen.** Se calcula en MPS con piezas de menos de 10 MB por el límite de 1,5 GB de memoria. Los tokens salen de `ids_cal.npy` e `ids_examen.npy`. Los códigos viven en RAM y toda evaluación decodifica desde ellos; de cada brazo quedan sus bytes exactos y el SHA-256 de la carga. Orden: orig, comp3, codec3, comp4, codec4, comp2, codec2, gptq4, gptq3, gptq_of, awq_of, rtn4, rtn3, compn3, compn4, compn2, codecq3, codecq4, codecq2.

**Segunda firma (09:17).** Con la primera firma solo se completó `orig`, y su examen no se ha abierto (está en `historial/firma1`). Se cambió únicamente la ejecución: los lotes se quedan en la GPU, sin una sincronización por lote, para que cada turno dure menos de 15 minutos. El ensayo da la misma perplejidad (20,3963). `orig` se repite con el código nuevo.
