# Contrato del agente conjunto (23-12-2026)

**Pregunta.** ¿Puede un solo agente aprender mundos nuevos con pocas pruebas, notar que su catálogo de leyes no basta, inventar la ley que falta y usar todo eso para cumplir objetivos mejor que rivales fuertes?

## Mundo (`comun/mundo.py`)
- 5 variables visibles de 5 valores y 6 acciones. Cada acción cambia una o más variables según una ley. Muchas no se pueden deshacer.
- El **catálogo público** tiene 355 leyes. El ruido (0, 5, 10 o 15 %; el agente no sabe cuánto) cambia el estado de verdad.
- Una **vida** son 10 mundos seguidos con leyes que se repiten en parte. El agente conserva su memoria dentro de la vida y empieza vacío en la siguiente.
- Ley **ajena**: cualquiera que no se pueda escribir como una ley del catálogo de las variables visibles actuales, para cada variable tocada, más ruido independiente.

## Qué se mide, igual para todos (`comun/correr.py`)
1. **Explorar:** 300 unidades por mundo. Cada `reset` y cada `step` cuestan 1.
2. **Informe por acción:** `catalogo`, `ajena` o `no_se`. Vale el emitido al acabar de explorar. Hay **alarma** si alguna acción sale `ajena`. Inventar la ley correcta no cambia la etiqueta: sigue siendo `ajena`, con su explicación en `detalle`.
3. **Predecir:** 100 pasos; cuentan las variables que la acción toca, contra la verdad sin ruido. Abstenerse cuenta como fallo en acierto y se publica también el acierto entre lo dicho.
4. **Cumplir objetivos:** 8 tareas por mundo (3 variables con valor fijado, mínimo de 2 a 5 pasos), con un límite de 2·mínimo+2 pasos. Se puede aprender durante el uso.

Interfaz de un agente: la clase `Azar` de `rivales/basicos.py`. Solo recibe `reset`, `step` y `quedan`. Prohibido leer el mundo, las semillas, el generador o los archivos del examen.
Tope de cálculo: 6 s de CPU de media por mundo y 20 s como máximo, un solo hilo.
