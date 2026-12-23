# Nuestro códec frente a EXL3 (Qwen2.5-0.5B-Instruct)

**Borrador del 22 de diciembre de 2026. Sin congelar.** Se congela después de cerrar el examen de `compensacion_05B/textos_nuevos/`. Necesita permiso del usuario para leer unos 315 MB de Hugging Face y el texto de calibración de EXL3 de GitHub.

**Pregunta.** Con el mismo texto de calibración, ¿el códec de 64 estados compensado gana a EXL3 por más de lo que explican sus bytes de más?

| Brazo | Bytes internos | Calibración |
|---|---:|---|
| orig | 715.653.120 | ninguna |
| comps3 | 139.776.000 | texto de EXL3 |
| comps4 | 184.504.320 | texto de EXL3 |
| EXL3 3,0 bpw | 135.285.408 | la suya (250 × 2.048 tokens) |
| EXL3 4,0 bpw | 180.013.728 | la suya |

- Archivos públicos `blockblockblock/Qwen2.5-0.5B-Instruct-exl3-{3.0,4.0}bpw`, versión 0.0.38. Solo se leen los tensores internos, capa a capa y sin guardarlos. Vocabulario, normas y sesgos originales en todos los brazos.
- Nuestros brazos ven menos tokens de calibración que EXL3; se intentará llegar a 256 ventanas de 512. No consta que esos archivos usaran el texto incluido en el programa: es lo que hace por defecto.
- **Antes de medir:** contrastar el descodificador (`dec.py`) con otra implementación, y quitar del examen todo texto que comparta 24 tokens seguidos con la calibración.

**Textos.** Los 193 artículos de Wikipedia aún libres (en 65, es 63, zh 65), 256 predicciones cada uno, mismo peso por idioma. Las 90 noticias, aparte y solo descriptivas.

**Medida principal.** Razón de KL con el modelo original, nuestra / EXL3, emparejada por texto; 20.000 réplicas dentro de cada idioma, semilla 7, 95 %. La perplejidad es secundaria.

**Umbral: 0,87.** Gastamos 0,100 bits más por peso. Con un factor de error de unos 3,8 por bit, solo esos bytes ya deberían bajar el error a 0,87.

| Intervalo de la razón | Veredicto |
|---|---|
| Entero por debajo de 0,87 a 3 **y** a 4 bits | Ganamos |
| Entero por encima de 0,87 en alguno | No ganamos |
| Lo demás | No demostrado; no se añaden textos |

Los idiomas que empeoren se nombran junto al veredicto.

**Qué no dirá:** nada del 7B, de velocidad ni de memoria al servir. En el 0,5B no se puede probar llama.cpp a 3 bits: su ancho de 896 obliga a usar formatos mayores (el archivo IQ3_M usa 4,29 bits reales en las capas internas).
