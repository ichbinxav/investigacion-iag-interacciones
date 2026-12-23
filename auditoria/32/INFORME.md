# Auditoría 32: compensacion_05B

23-12-2026. Nada de lo existente se ha tocado. Los textos del examen ya estaban abiertos: lo medido aquí es posterior y no cambia ningún veredicto.

## Veredicto
**La tesis principal se sostiene.** Con los mismos bytes, compensar baja la perplejidad un 60,2 %, 12,8 % y 3,0 % a 2, 3 y 4 bits. He recalculado toda la tabla y todos los contrastes (diferencia menor de 1e-13) y he rehecho en CPU 48 resultados por matriz de la capa 0 (`q`, `k`, `v`; seis métodos): coinciden con lo guardado a menos del 0,11 %. No he encontrado fuga entre calibración y examen. Fallan un par de frases del informe, la fuerza del rival y la posibilidad de volver a ejecutarlo.

## Qué he ejecutado
| Prueba | Resultado |
|---|---|
| Intervalos con bloques de 1, 8, 32 y 64 ventanas | Los tres principales no cambian (4 bits: [−3,3; −2,7] en el peor caso) |
| Solape de 13 fichas entre calibración y examen | 6 de 854 ventanas; sin ellas, −60,3, −12,7 y −3,0 %. De 32 fichas, ninguno. En los textos nuevos con `tres`, ninguno |
| Bytes de los archivos oficiales, leídos de sus cabeceras | 186.885.120 y 185.902.080, como dice |
| Contrastes de `textos_nuevos` con otra fórmula de intervalo | Iguales a menos de 0,05 puntos |
| Pruebas de `repaso.py` | Decodificador original: igual a menos de 5e-7; mismos bytes |
| Huellas | Cuadran todas. Cinco de `CONGELADO_F.sha256` apuntan a la carpeta temporal borrada; sus copias tienen la misma huella |

## Fallos
**Medios**
1. **No se puede ejecutar como está.** 43 programas apuntan a `/private/tmp/.../042050857586`, que ya no existe. Las piezas están, repartidas entre `lib/`, `estados64/` y `agentes/reproducibilidad/rescate/`. `prepara.sh` las reúne.
2. **El GPTQ propio era aún más flojo de lo reconocido.** La rejilla reajusta la escala con el error completo del grupo; a GPTQ no se le dio ese reajuste (`lib/motor.cpp`, `escalar`). Con él, su error reservado baja entre un 1 y un 9 % (4 matrices, 3 bits). No explica la ventaja (el error de GPTQ sigue siendo de 1,9 a 4,8 veces el nuestro), pero «el control justo es el GPTQ propio» y el −27,9 % / −6,7 % de «códec en vez de cuadrícula» dicen de más. Úsese `gptqf4`.
3. **La cifra −60 / −13 / −3 % parte de una escala mala.** Entre las mejores versiones con y sin compensación es −52,9 %, −11,1 % y −2,3 % (recalculado). Está en la auditoría general (sección 67), no en `INFORME.md`.

**Leves**
4. **Explicación equivocada.** El informe atribuye el grupo distinto (a 2 y 4 bits) al redondeo de la escala inicial, sin comprobarlo. La escala inicial es la misma. A 4 bits, la escala reajustada cae a 0,0007 pasos FP16 del punto medio y cada programa redondea a un lado; a 2 bits empatan dos vueltas (error 0,0811796). Es inofensivo (`identidad.py`, `traza.py`).
5. E3 de `textos_nuevos` figura como «cumple» en `analisis_f.txt`. Con mi fórmula el extremo es 0,00: bien dado como no demostrado en la sección 70.
6. `SHA256SUMS` se hizo antes de `estados64/` y `textos_nuevos/`: 163 archivos sin huella en esa lista (algunos sí la tienen en los `CONGELADO*` y `SELLADOS`).

## Mejoras medidas
Error ponderado en activaciones **no usadas para ajustar**; mismos bytes y mismo decodificador. **No he medido perplejidad ni KL.**

| Cambio | Antes | Después | Vale |
|---|---:|---:|---|
| Dos repasos, `o_proj` capa 0, 3 bits | 0,000927 | 0,000871 (−6,1 %) | sí |
| Dos repasos, `o_proj` capa 3, 3 bits | 0,007021 | 0,006818 (−2,9 %) | sí |
| Dos repasos, `q_proj`, `up_proj` y `down_proj` capa 0, 3 bits | | −0,7, −0,8 y −0,1 % | casi nada |
| Calibrar con 416 ventanas en vez de 128, `up_proj` capa 0, 3 bits | 0,013752 | 0,013329 (−3,1 %) | sí |
| Lo mismo, 4 bits | 0,003577 | 0,003456 (−3,4 %) | sí |
| Calibrar con 128 en vez de 64, `down_proj` capa 0, 3 bits | 0,002960 | 0,002647 (−10,6 %) | sí |
| Amortiguación 0,2 en vez de 0,01, `down_proj` capa 0, 3 bits | 0,002647 | 0,002577 (−2,6 %) | **no se generaliza** |
| Lo mismo, `down_proj` capa 2, 4 bits (64 ventanas) | 0,000239 | 0,000315 (+31,8 %) | **no: empeora** |

- **Repasos** (`repaso.py`): tras la primera pasada, cada grupo de 128 se recodifica con los demás fijos y solo se acepta si mejora. Es descenso por coordenadas, no un método nuevo. El error de ajuste nunca sube y el decodificador original lee los bytes (`prueba_repaso.py`). A 4 bits en `q_proj` no aporta.
- **La palanca más clara es calibrar con más texto.** `down_proj` tiene 4.864 entradas: con 64 ventanas su error reservado es 1,9 veces el de ajuste.
- La amortiguación fija del 1 % es razonable. Subirla parecía ganar un 10 % en la capa 0 con 64 ventanas; con 128 casi desaparece y en la capa 2 perjudica.

**Límites:** capas 0, 2 y 3; entradas del modelo original, sin cuantizar lo anterior; en las matrices de la red MLP, una de cada 5 o 10 filas; 16 a 128 ventanas de ajuste salvo donde se dice.

## Qué falta
- Perplejidad o KL de los repasos y de calibrar con 256–512 ventanas, con textos nuevos y contra EXL3. Con ganancias de error de pocos puntos, no espero que cambie el «no ganamos» de la sección 71.
- No he repetido las capas 1 a 23, los `gptqf4` ni la rejilla de 64 estados salvo un repaso en una matriz. De `textos_nuevos/revision/` solo he visto la lista de archivos.
- Con la máquina cargada, varias órdenes pasaron de 40 segundos (hasta unos 3 minutos de reloj; 36 s de CPU como mucho), y una llegó a 1,47 GB de memoria. Dos siguieron en segundo plano y se solaparon.

## Para la IAG (PHI CORE)
**Ayuda:** la disciplina (criterio firmado, examen sellado, mismos bytes, ajuste separado del examen) y dos avisos: medir siempre la distancia entre ajuste y reserva, y no fijar un parámetro global mirando una sola pieza. Como servicio, permite cargar un modelo de lenguaje en menos memoria si PHI CORE lo usa como módulo.
**No ayuda:** comprimir pesos no añade razonamiento, memoria ni aprendizaje. A 3 bits todavía empeora el modelo. No es un avance hacia la IAG y no debe contarse como tal.

## Para repetirlo
`zsh prepara.sh RAIZ TMP` y después `AUD32=TMP python -I -B programa.py RAIZ ...`. La columna usada en la tabla es `exa` (ventanas del examen ya abierto). Datos en `error_reservado.jsonl`, `ventanas_calibracion.jsonl` y `amortiguacion.jsonl`.
