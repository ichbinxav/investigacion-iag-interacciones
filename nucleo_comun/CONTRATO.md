# Cómo conectar una aplicación al núcleo

El núcleo ([nucleo.py](nucleo.py)) decide qué consultar, cuándo parar y cuándo volver a la referencia. No se toca. Una aplicación nueva escribe un `Adaptador` en su propio archivo:

| Método | Qué devuelve |
|---|---|
| `inicio(caso)` | Estado sin haber consultado nada. El núcleo no mira dentro de los estados |
| `acciones(estado)` | `[(nombre, coste)]` de lo que se puede consultar ahora; `[]` si no queda nada. La primera es la habitual: repetirla hasta el final es la **referencia** |
| `aplica(estado, accion)` | Estado nuevo. No modifica el anterior |
| `rasgos(estado)` | Tupla de números con lo que se sabe, siempre igual de larga. **Nunca** información aún no consultada |
| `fallo(estado)` | 1 si parar aquí daría un resultado distinto del de la referencia. Solo se usa para aprender y auditar |
| `puede_parar(estado)` | Opcional. Con `exacto = True`, solo cuando el resultado ya es seguro |
| `unidades(estado)` | Opcional. Trabajo ya resuelto, si el caso es un tramo de un proceso continuo (por ejemplo, posiciones ya conocidas) |

El núcleo añade por su cuenta dos rasgos al final: pasos dados y coste de la acción habitual.

## Uso
```python
import nucleo
politica = nucleo.aprende(adaptador, casos_resueltos, riesgo=0.01)   # 95 % de confianza por defecto
motor = nucleo.Ejecutor(adaptador, politica, riesgo=0.01)            # audita el 5 % de los casos
nodo, coste = motor.caso(caso)                                       # nodo.e es el estado final; motor.alarma avisa de cambios
nucleo.mide(adaptador, politica, [nucleo.Nodo(adaptador, adaptador.inicio(c), 0, 0.0) for c in casos])   # costes, fallos, unidades
```
Si `exacto = True` no hay riesgo que probar y `riesgo` se ignora.

Ejemplo mínimo completo: la clase `Moneda` de [pruebas.py](pruebas.py), nueve líneas.

**Garantía.** Con probabilidad del 95 % sobre los casos de aprendizaje, el riesgo de la política elegida no pasa del pedido. Exige que los casos futuros se parezcan a los de aprendizaje (mismo origen, sin orden que importe). Si dejan de parecerse, solo queda la auditoría.
