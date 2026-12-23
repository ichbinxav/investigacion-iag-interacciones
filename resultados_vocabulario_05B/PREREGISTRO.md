# Preregistro — banco de pruebas: comprimir SOLO la tabla de vocabulario

Fecha: 2026-12-22. Escrito ANTES de ejecutar ningún punto de la rejilla.

## 0. Objeto

Medir la curva tamaño/calidad de comprimir **únicamente** `model.embed_tokens.weight`
en `Qwen2.5-0.5B-Instruct`, dejando el cuerpo del modelo intacto en bf16.

Hechos verificados antes de empezar:
- `embed_tokens.weight` = 151.936 × 896 = **136.134.656** parámetros.
  (El encargo decía 152.064 filas; el `config.json` del checkpoint dice `vocab_size: 151936`
   y el tensor real tiene 151.936 filas. El recuento de parámetros, 136.134.656, coincide.)
- Parámetros únicos del modelo: 494.032.768 → la tabla es el **27,556 %**.
- `tie_word_embeddings: true` y `lm_head.weight.data_ptr() == embed_tokens.weight.data_ptr()`:
  es el mismo tensor de entrada y de salida. Comprimirlo daña ambos caminos a la vez.
- No hay ninguna fila nula: las 151.936 tienen norma > 1e-6.

## 1. Qué se comprime y qué no

Se comprime el tensor `model.embed_tokens.weight` y nada más. Todos los demás tensores
(24 bloques, normas, sesgos) quedan en su bf16 original, sin tocar. La reconstrucción se
escribe de vuelta en bf16, igual que hace el evaluador del proyecto (simulación
descuantizada, no es un banco de velocidad empaquetado).

## 2. Rejilla declarada

Anchuras: **2, 2,5, 3, 3,5, 4, 5 y 6 bits** por peso (más la sobrecarga real de escala).
Modos: **escalar** (`scalar22`) y **trellis** (`encode22`, Hadamard aleatorizada + libro
gaussiano + Viterbi), ambos del códec del proyecto, con `refine=3` y grupo de 128.
14 puntos + la referencia bf16 sin tocar.

Las anchuras fraccionarias no las soporta el códec (b entero). Se realizan por
**intercalado determinista de filas** (Bresenham) dentro del conjunto completo de filas:
para 2,5 bits, la mitad de las filas va a 2 y la otra mitad a 3, repartidas de forma
uniforme por índice. Se elige el intercalado, y no una asignación por bandas de
identificador, precisamente para **no** introducir estructura de frecuencia en los puntos
fraccionarios: así sirven de control del experimento 5.

Sobrecarga real contabilizada: cada grupo de 128 pesos lleva una escala FP16 →
`16·b + 2` bytes por grupo, es decir **b + 0,125 bits por peso**. Todos los bytes
declarados son los bytes reales que devuelve el códec (`buf.nbytes`), no una estimación.
Cada fila son 896 = 7×128 pesos exactos, así que ningún grupo cruza filas y la asignación
por fila es exacta.

## 3. Métricas

Sobre la partición de **prueba** (`test.jsonl`), vocabulario **completo**, **sin ningún
filtro de identificador**, temperatura 1,0 (sin calibración de temperatura):

1. `ppl` = exp(media de la NLL por token de todos los tokens puntuados).
2. `acc` = acierto top-1 (argmax == etiqueta).
3. **Desglose por tipo de token objetivo**: NLL y acierto calculados por separado sobre
   los objetivos de identificador **bajo** (`id < 24576`) y **alto** (`id >= 24576`).
4. Desglose fino auxiliar en 6 bandas de 24.576 identificadores.
5. NLL media por ventana guardada para cada punto, para poder comparar en pareado
   contra la referencia y dar intervalos de confianza por bootstrap de ventanas.

## 4. Datos

Ventanas contiguas, sin solape, de 513 tokens (512 predicciones por ventana).
- **dev**: 252 ventanas = 129.024 predicciones. Solo para elegir.
- **test**: 574 ventanas = 293.888 predicciones. Solo para medir.
Se registra el SHA-256 de la matriz exacta de tokens de cada partición, y el de la
tokenización completa previa al recorte.

Frecuencia observada en test: el 88,01 % de los objetivos cae en los 24.576 primeros
identificadores (que son el 16,18 % de las filas) y el 11,99 % en la cola. Esto confirma
empíricamente que el orden de identificador aproxima el orden de frecuencia.

## 5. Reglas de decisión, fijadas ahora

- **Movimiento apreciable de la perplejidad**: se define *a priori* como
  **ΔPPL ≥ +1,0 %** respecto de la referencia bf16. El **codo** es la menor anchura
  cuyo ΔPPL en **dev** se queda por debajo del 1,0 %.
- **Elección de modo**: gana el modo con menor PPL en **dev** a igualdad de bytes.
- **Hipótesis de la cola**: se declara confirmada si ΔNLL(alto) > ΔNLL(bajo) con un
  intervalo del 95 % (bootstrap pareado por ventanas) que excluye el 0.
- **Variante de protección** (punto 5 del encargo): a media de bits igualada (3,0),
  se comparan tres asignaciones con el **mismo** presupuesto de bytes:
  cola protegida (filas raras con más bits), cabeza protegida (filas frecuentes con más
  bits) y uniforme. Se acepta una variante solo si mejora la PPL **en dev** respecto de la
  uniforme con los mismos bytes o menos.
- Ninguna elección se toma mirando test. La rejilla completa se reporta también en test
  por transparencia, pero todas las afirmaciones de selección salen de dev.

## 6. Lo que este banco NO mide

No mide velocidad, ni memoria empaquetada, ni energía: la inferencia se hace con pesos
reconstruidos en bf16. No sustituye la reprueba en el 7B. La extrapolación al 7B es
conservadora en una dirección (allí la tabla es el 14,3 % y no está atada) y optimista en
otra (aquí cualquier daño se amplifica).
