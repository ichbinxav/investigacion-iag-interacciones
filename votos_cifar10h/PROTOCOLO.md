# ¿Cuánto se puede ahorrar en votos humanos?

Escrito el 22 de diciembre de 2026, antes de simular ningún ahorro. Solo se había mirado la estructura de los datos.

**Datos:** `cifar10h-raw.zip` de `jcpeterson/cifar-10h` (SHA-256 `4b0283f9…35aa3`). 2.571 participantes, 200 imágenes cada uno, 514.200 votos sin contar controles de atención. 1,50 USD por participante.

**Decisión:** la clase más votada de cada imagen con todos los votos.

## Pagando por encargo de 200 imágenes, como en el estudio

- **A. Certeza:** entre rondas se cancelan los encargos cuyas 200 imágenes ya no pueden cambiar de ganador. Conserva todas las decisiones por construcción.
- **A2. Certeza eligiendo encargos:** igual, pero cada ronda compra antes los encargos con más imágenes sin decidir.
- **B. Corte fijo:** comprar solo los primeros K participantes.

Órdenes: por `annotator_id` y 100 al azar. **La documentación no dice que `annotator_id` sea el orden de llegada**; es lo más parecido que hay. Rondas de igual tamaño: 5 (como LII), 10, 20 y 50. Los encargos de una ronda empezada se pagan todos.

## Si se pudieran repartir las imágenes una a una

Cada encargo llevaría 200 imágenes todavía sin decidir. Es una estimación optimista: supone que los votos son intercambiables entre personas y encargos siempre llenos.

- **C. Certeza por imagen.** **D. Parar al llegar a una ventaja de m votos.** **E. Pedir k votos fijos por imagen.**

m y k se eligen en una mitad de las imágenes como el menor valor que conserva el 99,5 % de los ganadores, y se evalúan en la otra mitad, en los dos sentidos.

## Criterios

- **La regla de certeza (A) se abandona** si con 5 rondas en el orden por identificador ahorra menos del 3 %, o si el corte fijo conserva al menos el 99,5 % de las decisiones con el doble de ahorro.
- **La parada adaptativa aporta** si D gasta menos votos que E conservando en la mitad reservada al menos los mismos ganadores.
- Se informa también del acierto frente a la etiqueta oficial de CIFAR-10.
