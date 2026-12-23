# Criterio, escrito antes de repetir ningún análisis (23-12-2026)

**Qué se repite.** Solo análisis de CPU sobre resultados guardados. No se carga ningún modelo ni se usa la GPU.

**Cómo.** Cada programa original se copia a `codigo/`, sin tocar su lógica. Solo se cambian las rutas de lectura y salida, y cada cambio queda anotado. Se ejecuta dentro de una jaula de macOS que niega la red y toda escritura fuera de esta carpeta.

**Niveles de resultado, por análisis**

| Nivel | Condición |
|---|---|
| IDÉNTICO | la salida coincide byte a byte con la publicada |
| IGUAL EN NÚMEROS | mismas cifras; el JSON difiere como mucho en 1e-9 relativo, o solo cambia el texto (rutas, orden) |
| DIFIERE | cualquier otra cosa; se enumeran las cifras |
| NO REPETIBLE | falta un dato, un programa o la salida publicada con que comparar; se dice cuál |

**Éxito del encargo:** toda prueba acaba en uno de esos niveles. Ningún fallo se omite.

**Rival fuerte.** Repetir el mismo programa con la misma semilla solo demuestra que es determinista: un error de cálculo se repetiría igual. Por eso las cifras principales se calculan además con un programa propio (`independiente.py`), que:
- lee los datos brutos por su cuenta;
- usa otra semilla (20261223) y, además, un intervalo analítico;
- debe dar la misma cifra central (diferencia relativa menor de 1e-6) y el mismo veredicto. Cada extremo del intervalo puede moverse como mucho un 5 % de su anchura por el cambio de semilla. Si se mueve más, se publica como diferencia.

**Control negativo del comparador.** Se altera a propósito una cifra de una salida publicada: el comparador debe detectarlo. Si no, sus «iguales» no valen.

**Hashes.** Se comprueba cada archivo citado en una lista de hashes de las pruebas. Un archivo que falta y uno que ha cambiado se cuentan por separado.

**Qué no demuestra esto.** Que los modelos vuelvan a dar las mismas pérdidas: eso exige GPU y no se ha hecho.
