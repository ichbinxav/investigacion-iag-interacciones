# PHI CORE: contrato

Una sola maquina para cualquier universo que tenga entradas y salidas. No se le dice que tipo de universo es.

## Universo (`universos/*.py`)
- `forma`: dict con `entrada` = lista de (minimo, maximo, entero?) por cada mando, y `salida` = lista de 'entero' o 'real' por cada cosa que se ve. Nada mas: ni nombre, ni familia, ni ruido.
- `reset() -> salida` y `step(u) -> salida`. Las dos son tuplas. Cada llamada cuesta 1 observacion. Una funcion sin memoria es un universo cuyo estado no importa.
- `limpio(u)` y `tol` son solo para el examinador (salida sin ruido y tolerancia). La maquina recibe una fachada sin ellos.
- Cada archivo expone `UNIVERSOS = {nombre: funcion(semilla) -> universo}`.

## Historia
Lista de episodios. Cada episodio es `[(None, o0), (u1, o1), (u2, o2), ...]`.

## Lenguaje (`lenguajes/*.py`)
Cada archivo expone `LENGUAJES = [objeto, ...]`. Un lenguaje tiene:
- `nombre`
- `aplica(forma) -> bool`: solo por los tipos.
- `ajusta(historia, forma, memoria, segundos) -> [Modelo]`: hasta 8 candidatos, el mejor primero. `memoria` es un dict propio del lenguaje que se conserva entre universos (puede estar vacio). Lista vacia si no tiene nada que decir. Debe acabar en `segundos`.
- `recuerda(modelo, historia, memoria)` (opcional): guarda lo que sirva para otro universo. Solo se llama si el modelo ha pasado la comprobacion.
- `repara(modelo, historia_nueva, forma, segundos) -> [Modelo]` (opcional): arreglar una parte en vez de reaprender.

## Modelo
- `bits`: longitud de su descripcion en bits (mas largo, menos creible).
- `inicia(o0) -> estado`
- `predice(estado, u) -> salida` (tupla, la mas probable)
- `logp(estado, u, o) -> float`: log de la probabilidad (o densidad) que daba a `o`. Tiene que ser honrado: normalizado, con su ruido dentro, y nunca -inf (suelo de -30).
- `avanza(estado, u, o) -> estado`
- `texto()`: la ley, para que la lea una persona.
