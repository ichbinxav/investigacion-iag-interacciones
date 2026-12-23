# Criterio escrito antes de medir (23-12-2026)
Idea: no repasar un bloque si una lectura normal del disco ya comprobó su suma hace poco. Garantía exigida a todos: ningún bloque pasa más de T sin comprobarse.
Métodos: `fijo` (repaso completo cada T); `duet2` (lo ya publicado, ajustado para cumplir T: visita cada T/2 y salta lo leído desde la visita anterior); `edad_m` (visita cada T/m, repasa solo si edad > T-T/m). m y la fusión de huecos G se eligen con semillas 0-2, por carga; G también se ajusta para duet2. Examen: semillas 100-109.
Cargas: archivo, web, uniforme, copia completa con hora variable, base de datos con lecturas pequeñas (no acreditan bloque entero).
ÉXITO si en al menos 3 de 5 cargas `edad_m` (a) gasta ≥50 % menos energía adicional modelada que `fijo` y (b) ≥10 % menos que `duet2`, y el hueco máximo nunca supera T. Si no, fracaso. Se dará además el efecto sobre la energía TOTAL del disco, que es lo que cuenta.
Previsión: se perderá en archivo y en base de datos.
Modelo (supuestos, no vatios medidos): 1 MiB por bloque, 200 MB/s, 8 ms por salto; ficha de un disco de 18 TB: reposo 5,26 W, lectura seguida 7,85 W, lectura aleatoria 9,45 W.
