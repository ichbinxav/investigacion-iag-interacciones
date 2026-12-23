# Nuestro códec frente a EXL3 (Qwen2.5-0.5B-Instruct)

23 de diciembre de 2026. Congelado antes de medir ningún brazo con los textos del examen. Sustituye a `PROTOCOLO_BORRADOR.md`. Lectura de los archivos públicos y del texto de calibración autorizada por el usuario.

**Pregunta.** Con la misma calibración, ¿el códec de 64 estados compensado gana a EXL3 por más de lo que explican sus bytes de más?

| Brazo | Bytes internos | Calibración |
|---|---:|---|
| exl3_3 y exl3_4 (públicos, v0.0.38) | 135.285.408 y 180.013.728 | la suya: 250 × 2.048 |
| comps3 y comps4 | 139.776.000 y 184.504.320 | la misma, rehecha |
| rot4 (4 bits sin rejilla), secundario | 184.504.320 | la misma, rehecha |

- **Calibración igualada.** Se rehacen las 250 filas que construye por defecto el programa de EXL3 (commit c18e9b40), incluidas las 39 de fichas al azar. La ficha pública indica 250 × 2.048, pero no dice qué texto se usó: se supone el de defecto. Los estados se guardan en media precisión.
- **EXL3.** `blockblockblock/Qwen2.5-0.5B-Instruct-exl3-{3.0,4.0}bpw`, revisiones e28f3a38 y 7009334d. Se lee en memoria y no se guarda. Dos descodificadores escritos por separado coinciden hasta el redondeo (`contraste.txt`). No se ha ejecutado el programa original, que exige GPU NVIDIA o AMD.
- Vocabulario, normas y sesgos originales en todos. Los de EXL3 son idénticos al original en las capas 0, 12 y 23.
- Todo se evalúa en float32 en el mismo motor y desde los bytes.

**Textos.** 193 artículos de Wikipedia (en 65, es 63, zh 65), 256 predicciones cada uno, mismo peso por idioma. Ninguno comparte 24 fichas seguidas con los textos de EXL3, la calibración `tres` ni los exámenes anteriores. Sirvieron para calibrar el códec antiguo en `combinado_05B`, nunca para diseñar ni medir estos brazos. Las 90 noticias, ya abiertas, van aparte y son descriptivas.

**Medida principal.** Razón entre la KL media nuestra y la de EXL3, ambas frente al modelo original, emparejada por texto; 20.000 réplicas dentro de cada idioma, semilla 7, 95 %. La perplejidad es secundaria.

**Umbral: 0,87.** Gastamos 0,100 bits más por peso. Con un factor de error de unos 3,8 por bit, solo esos bytes ya deberían bajar el error a 0,87.

| Intervalo de la razón | Veredicto |
|---|---|
| Entero por debajo de 0,87 a 3 **y** a 4 bits | Ganamos |
| Entero por encima de 0,87 en alguno | No ganamos |
| Lo demás | No demostrado; no se añaden textos |

Los idiomas que empeoren se nombran junto al veredicto. `rot4` frente a `exl3_4` es descriptivo.

**Control antes de abrir.** En 64 ventanas de ensayo, la KL de EXL3 debe quedar entre la mitad y el doble de la que publica su ficha (0,1082 a 3 bits; 0,0277 a 4). Si no, no se abre el examen hasta explicarlo.

**Qué no dirá:** nada del 7B, de velocidad, de memoria al servir ni de EXL3 convertido con otras opciones.
