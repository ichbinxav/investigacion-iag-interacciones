# Intercambio de precisión E8

Experimento sobre Pythia-70M con los checkpoints WL26 ya existentes. Ejecutar los tres Python en su orden. Usar NumPy, SciPy y las dependencias de WL26. Las rutas reproducen la sesión original. Se necesitan cal.npy, hold.npy, long.npy y los paquetes 70_wl250.bin, 70_wl300.bin, 70_wl350.bin. Se usa una muestra de ventanas preexistentes y se acortan a 32 o 64 predicciones. La calibración selecciona pares antes de puntuar las dos muestras reservadas.

En el barrido ampliado, los 11 pares factibles se compararon mediante la suma de pérdidas de los cambios aislados y mediante su efecto conjunto. Ambos métodos seleccionaron el mismo par. Se reconstruyó y recargó el checkpoint final de 26.289.181 bytes, con relleno antes del índice. El archivo temporal no forma parte del ZIP. Se reprodujo su perplejidad histórica tras recargarlo. La prueba examina intercambios entre matrices enteras usando tres códecs ya generados. No cubre grupos finos ni el modelo de 7B.
