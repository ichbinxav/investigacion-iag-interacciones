# Criterio escrito antes de medir
Prueba: longitud adaptativa del borrador en decodificación especulativa. Coste (unidades de MODELO, no julios) de una ronda con k propuestas:
rho + (k+1) + 0,02·k. rho = coste compartido por ronda / coste por token verificado. Rho: 0,25, 1, 4, 16, 64.
Texto: código de la biblioteca estándar de Python; el modelo grande se emula con el texto real (acierto = el borrador coincide). Borrador: n-gramas.
Archivos separados: aprender el borrador / ajustar / examen. El examen se usa una sola vez.
Rivales ajustados con los datos de ajuste para cada rho: no especular, longitud fija mejor (0-16), umbral de confianza por token mejor (con tope).
Regla propia: seguir mientras lambda·(probabilidad calibrada de que todo lo propuesto se acepte) > 1 (coste de verificar uno más).
ÉXITO: en el examen, al menos 10 % menos coste que la mejor longitud fija Y al menos 3 % menos que el mejor umbral, con intervalo del 95 % (remuestreo por archivos) entero por debajo de 1, en 3 o más de los 5 rho.
Cualquier otro resultado es fracaso y se cuenta.
