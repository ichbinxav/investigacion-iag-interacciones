# PHI CORE: qué le pusimos nosotros y qué aprende sola

Escrito el 23-12-2026 a las 12:45, antes de congelar y sin haber pasado el examen.

## Incorporado por nosotros (no cuenta como aprendido)
- **El bucle** (`nucleo.py`): proponer leyes, elegir qué probar donde discrepan, comprobar con episodios apartados, decir «no lo sé», vigilar cambios, reparar, guardar.
- **Cuatro lenguajes**, cada uno con su vocabulario:
  - `enteros`: copiar, lineal módulo n, operaciones de dos y tres variables, condiciones, reloj, **tablas en blanco** de 1 a 5 variables.
  - `automatas`: máquinas de estados (fijas o con azar) y memoria corta.
  - `continuo`: biblioteca de términos (productos, potencias, seno, coseno, tanh, retardos), filtro de ruido y un proceso gaussiano de reserva.
  - `programas`: operaciones de bits y enteros, polinomios pequeños, lineales módulo p, árboles.
- **Planificar** (`planifica.py`).
- **Las piezas de `candidatos/`** (costura, cizalla, catas, eco, ocultas, prima): salen de nuestras matemáticas de hoy. Si alguna entra, es **incorporada por nosotros**.

## Lo que la máquina hace sin que se lo demos
- Elegir, en cada universo, **qué lenguaje** vale y escribir **la ley concreta** con sus números.
- Dentro de un universo: rellenar tablas (`enteros`), inventar términos combinando los que usa (`continuo`), descubrir el número de estados (`automatas`).
- **Entre universos**, con `recuerda()`: tablas rellenadas, macros sacadas de programas comprobados, plantillas de términos y cableados de máquinas.

## Qué mide cada parte del examen
| Pregunta | Cómo se ve |
|---|---|
| ¿La integración aporta fuera de práctica? | Acierto frente al mejor rival en 12 familias que nadie de este lado ha visto |
| ¿Qué componente aporta? | La misma máquina sin cada lenguaje y sin cada pieza del bucle |
| ¿Aprende y reutiliza algo no incorporado? | Vidas con memoria frente a recién nacida. **Es secundario en el criterio, y es lo más flojo:** en práctica, la memoria solo ayudó cuando la pieza se repetía tal cual |

**Aviso:** el examen principal mide aprender *dentro* de un universo con mecanismos que pusimos nosotros. Aprobarlo demostraría que la integración es general, no que la máquina cree mecanismos. Eso lo mide la Inventora.
