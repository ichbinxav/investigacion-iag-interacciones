# Precisión residual certificada: primera medida con datos reales (23-12-2026)

Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Programa: `mide.py`; lectura: `lee.py`; comprobación aparte: `otro.py`. Capa de salida de Qwen2.5 7B, 100 estados reales.

## En corto
- **La idea funciona**: se puede saber que un cálculo sobra sin terminarlo. Ninguna decisión certificada cambió.
- **Con garantía absoluta apenas ahorra; con un riesgo de 1 entre 1.000, sí.**
- **Una regla sencilla sin garantía es más barata** y en 3.000 casos no falló.
- **Solo sirve donde hay una decisión**, no en las capas internas. En el modelo entero el ahorro es de unos 2 de cada 100 bits leídos.

| Método | Bits leídos por peso | Decisiones iguales |
|---|---:|---:|
| Certificado A, sin riesgo | 6,30 | 100 de 100 |
| **Certificado B, riesgo 0,1 % por decisión** | **3,21** | **100 de 100** |
| Rival fijado: todo a 4 bits y repasar 16 | 4,67 | 100 de 100 |
| Rival visto después: todo a 2 bits y repasar 16 | 2,67 | 2.995 de 3.000 |
| Rival visto después: todo a 2 bits y repasar 64 | 2,68 | 3.000 de 3.000 |

| Criterio | Veredicto |
|---|---|
| 1. Ninguna certificada distinta | Cumple |
| 2. Media de 4 bits o menos | A **no cumple**; B cumple |
| 3. Mejor que el rival fijado | B gasta un 31 % menos. Pero gasta un 20 % más que la regla de 2 bits y 64 repasos, elegida después |

Las tres predicciones se cumplieron: A no llega, B entre 3 y 4,5, el rival acierta las 100.

## Comprobaciones
- Error por encima de la cota: 0 veces, en las 100 decisiones con todos los niveles y en 456 millones de pares a 2 y 3 bits.
- Otro programa, en CPU y doble precisión, con otros 6 estados y 12.000 filas: 0 fallos a 3, 4 y 6 bits. A 4 bits el error típico es 0,19, la cota A 14,8 y la cota B 3,2. La cota A es enorme: por eso no ahorra.
- Con 0, 16 y 256 direcciones comunes (exploratorio), B gasta 3,82, 3,23 y 3,86. Sin ellas la regla de 2 bits y 16 repasos baja a 93 de 100.

## Una propiedad útil [demostrado]
El sorteo del redondeo se hace una sola vez. Al elegir siempre la palabra más probable, cada decisión certificada coincide con la del modelo de referencia, y ese no depende del sorteo. Por tanto, mientras no haya un fallo, los estados tampoco dependen de él. Así, la probabilidad de algún fallo en T palabras es como mucho T veces el riesgo de una. No hace falta volver a sortear. Vale para elegir la más probable, no para elegir al azar según probabilidades.

## Límites
- **Mide bits leídos, no tiempo ni energía.** Subir de nivel solo unas filas puede ser más lento que leerlo todo seguido.
- **No ahorra espacio:** hay que guardar también los bits altos.
- La capa de salida es el 7,7 % de los pesos que se leen por palabra. Pasar de 4,5 a 3,2 bits ahí ahorra un 2,2 % del total.
- Las capas internas producen cantidades que usa todo lo demás. Ahí no hay ganador que certificar.
- Los pesos de referencia son los de `mix_337.bin`, no los originales. El código por bloques es más tosco que Q4_K: los aciertos «sin repasar» (91 de 100 a 4 bits) no describen a Q4_K.

## ¿Es nuevo?
Las piezas, no:
- Subir de precisión hasta poder certificar: [Shewchuk, 1997](https://www.cs.cmu.edu/~quake/robust.html), en geometría.
- Mirar por encima la capa de salida y repasar las mejores: [SVD-softmax, 2017](https://proceedings.neurips.cc/paper/2017/hash/4e2a6330465c8ffcaa696a5a16639176-Abstract.html), sin garantía.
- Encontrar el máximo exacto con direcciones principales, enteros y cotas: [FEXIPRO, 2017](https://www.comp.polyu.edu.hk/~csmlyiu/conf/SIGMOD17_fexipro.pdf). **Es el antecedente más cercano.**
- Cota de error con sorteo para vectores comprimidos: [RaBitQ, 2024](https://arxiv.org/abs/2405.12497v1).
- Recalcular en alta precisión solo lo dudoso dentro de un modelo de lenguaje: [LAMP, 2026](https://arxiv.org/html/2601.21623).

No encontré la propiedad de arriba aplicada a la salida de un modelo de lenguaje, pero la búsqueda fue corta y no leí esos artículos enteros. No prueba que sea nueva.
