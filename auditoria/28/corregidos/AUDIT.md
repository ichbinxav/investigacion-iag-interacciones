# Auditoría de WeightLab 21 y 22

22 diciembre 2026. Copias independientes; ZIP originales sin modificar. **0 trabajos Slurm, 0 inferencias nuevas de modelos dentro de esta auditoría.** Resultados separados en `VALIDATION.json` y `audit_evidence/`.

## Hallazgos críticos originales

1. `lanzar.sh` enviaba tres etapas de una vez. Dev dependía del exit code de pilotos; test usaba `afterany` y podía ejecutarse tras fallos. No consultaba cuota, alcance del proyecto, almacenamiento ni coste máximo.
2. Las 480 combinaciones son solo tratamientos: 160 por familia. Con tres familias, seis controles internos por familia, BF16 y dos referencias externas por familia, dev tiene **507 tareas**. El lanzador original reservaba 3 pilotos de 1,5h, 507 dev de 6h y hasta 57 test de 6h: **3.388,5 GPU-h** de cota solicitada, no coste medido.
3. Con `WL_PACK=0`, el tamaño es la suma calculada de bytes generados; no existe un modelo comprimido guardado. Incluso con packing falta un cargador completo y una prueba de recarga equivalente. La inferencia reconstruye todos los pesos a BF16. No demuestra aceleración, ahorro de VRAM ni energía.
4. AWQ/GPTQ dependen de checkpoints locales compatibles y sus backends. Config.json solo no prueba disponibilidad de pesos, licencia, revisión ni compatibilidad. QTIP, AQLM, QuIP#, EXL2 y el conjunto completo de mecanismos históricos no están implementados en este paquete.
5. No había checkpoints dentro de la cuantización de un modelo; un timeout reinicia esa tarea. El simple `result.json` permitía omitir una ejecución aun si cambiaban código/datos/configuración. Los manifiestos podían sobrescribirse.
6. `hashlib.file_digest` no existe en Python 3.9/3.10. El compilador Linux/OpenMP original no es un comando portable al Mac. No hay lock de dependencias probado contra Leonardo.
7. Los 16 CPU solicitados para una GPU requieren revisar la equivalencia de facturación y límites por GPU; no basta con llamar GPU-h a toda la cuota. La copia pide 8 CPU y 120.000 MB por GPU, siempre sujetos a verificación remota.

## Correcciones en esta copia

- Lanzamiento **por etapa explícita** `pilot`, `dev` o `test`; sin `--submit` solo prepara/valida. No encadena campañas automáticamente.
- Gate compartido `../Leonardo_Jobs/resource_gate.py`: cuenta/proyecto/partición autorizados, snapshot de cuota de máximo 15 minutos, conversión documentada, límites CPU/memoria/GPU, reserva previa con lock y ledger único de Interacciones + WeightLab. Saldo desconocido o fallo ambiguo bloquean y conservan la reserva. Reconciliación usa `sacct JobID%64`, conserva consumo real y exige todas las tareas terminales.
- Pilotos por familia: BF16, WL22 3,5 bits y WL22 2,5 bits. Completitud y finitud verificadas; ratio de PPL cruda máximo 1,5 frente a BF16 como puerta conservadora de funcionamiento, **no criterio científico de éxito**. Dev exige resultados y receipt del piloto, tareas `COMPLETED/0:0` y dependencia `afterok`.
- Test se selecciona y congela solo después de disponer de **todos** los resultados dev. Conserva dos candidatos por presupuesto, tres controles internos y todas las referencias. No consulta el test para seleccionar. Hasta **48 tareas** con tres familias y dos controles externos por familia.
- Manifiestos, identidad de código y directorio de campaña inmutables. Marcador de completitud con hashes de resultados, código, datos y config. Se rechazan resultados previos sin evidencia de completitud. Una tarea terminada no se repite, pero el lanzador no puede reenviar una que falle (corregido con `--retry` en la copia de la auditoría 28); **no** añade checkpoint dentro de la cuantización.
- Python 3.9 compatible para hashing. Resultados atómicos y JSON sin NaN. El informe separa bytes de payload calculados, payload escrito y tamaño de representación completa aún no validado. `full_target` permanece falso hasta validar representación/cargador/controles.
- Packing activado por defecto solo en finalistas de test. Se estima reserva de almacenamiento y el gate exige espacio verificado para esa ruta.

**Cota final de la copia auditada:** 9 pilotos × 1,5h = 13,5 GPU-h; hasta 507 dev × 6h = 3.042 GPU-h; hasta 48 test × 6h = 288 GPU-h. Total máximo **3.343,5 GPU-h**. Son techos de walltime solicitados; no son tiempos experimentales, saldo disponible ni autorización de gasto. Cada etapa necesita su propio techo explícito y cuota fresca. Concurrencia común máxima 8, condicionada a que ambos lanzadores usen el mismo ledger y no existan envíos externos posteriores al snapshot.

## Validación efectuada

- Compilación C++17 nativa con Apple clang, sin OpenMP, para pruebas pequeñas CPU.
- WL22: 18 configuraciones sintéticas de ceros, normal y Laplace; decoder independiente, bytes físicos y no aumento de MSE al refinar. Pasan.
- WL21 vs tc19 original: 8.192 grupos normales de 128 números, seed 221. Reducción MSE **6,2271 % a 3 bits** y **5,4389 % a 4 bits**, igual número de bytes. Es reproducción de codec; no calidad de modelo completo.
- 8 tests sintéticos del gate compartido: límites conjuntos, saldo/antigüedad, CPU/memoria, fallo ambiguo, identificación de arrays y conciliación terminal. No llaman Slurm.
- Smoke de launcher con archivos de metadatos explícitamente ficticios: produce 9 pilotos/507 dev; rechaza envío sin preflight y dev sin piloto. No carga modelos ni llama Slurm.
- Sintaxis AST de Python y `bash -n` de los scripts corregidos. No se instalaron dependencias ni se tocaron entornos globales.

## Evidencia científica histórica

Los SHA256 recuperados de WL13/WL19 coinciden exactamente con `input_sha256.txt` de WL21. Se reejecutó `audit.py` sobre sus arrays históricos: 22 ventanas/528 tokens; variante paths PPL **82,5979** frente a TC4 **71,7536**, degradación **15,1133 %**, bootstrap pareado 95 % **[6,7614 %, 23,9376 %]**. Frente a AWQ: **11,5249 %**. No cumple 2 %. No es inferencia nueva.

La aritmética de `pythia_replay.json` es consistente: **2,493972 bits/parámetro**, PPL **124,4587** frente a **120,8419**, degradación **2,9930 % en solo 8 de las 63 ventanas guardadas; en las 63 es 6,20 % (IC 95 % 4,9 a 7,6), con un signo elegido a posteriori sobre ese mismo conjunto**. En esta auditoría se recalculó desde el JSON; no se reejecutó ese modelo. Los 36 contrastes sobre fragmentos Qwen en `local_probe.json` se conservan como resultados archivados, sin atribuirlos a esta sesión.

## Bloqueos y límites pendientes

Leonardo no está accesible en esta sesión; cuenta/cuota/almacenamiento/modelos/GPU y entorno remoto siguen sin verificar. Faltan pruebas GPU reales, backends AWQ/GPTQ, manifiesto de hashes/revisiones de todos los pesos originales, recarga completa de payload, métricas de representación completa de referencias, benchmarks de tareas, inferencia comprimida y energía. Los hashes de configuración no sustituyen hashes de todos los pesos. No se ha demostrado el objetivo ni superioridad sobre el mejor competidor comparable. Los bootstrap del paquete son exploratorios y no corrigen dependencias entre ventanas de un mismo documento ni todos los grados de selección histórica.

La investigación unificada de cinco mecanismos de WL22 no equivale a recuperar/implementar todas las versiones WL1–21. Los originales completos se conservan en los ZIP de entrada y las diferencias de esta copia en `CHANGES.patch`.
