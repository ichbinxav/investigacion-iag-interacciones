# Incidencias durante el examen (23-12-2026)

1. **Un trozo del rival `mix` no arrancó** (vidas 10 a 14, hacia las 8:22). El proceso murió sin escribir ninguna vida ni mensaje de error. Coincide con un rato en que el disco estaba lleno; la causa no está probada.
   - No es un «error de programa en un mundo»: no llegó a empezar ninguno. Contarlo como fallado habría favorecido al agente, porque `mix` es un rival.
   - Antes de completarlo se repitieron las vidas 5 y 6 en otra carpeta: salieron idénticas a las del examen, salvo los tiempos.
   - Se completó solo ese trozo, con el mismo programa congelado y sin haber mirado resultados.
2. **Tiempos de cálculo (S7):** durante el examen hubo otros programas en marcha en el Mac. Pueden inflar el gasto medido, no los aciertos.
3. **Cómo leer S1 y S5 (aviso de otra sesión):** `correr.py` llama a `observa()` durante las 100 predicciones, y el agente y los rivales se reajustan con esos datos. La predicción mide también lo que aprenden durante la propia prueba, sobre todo con 100 unidades. Es igual para todos y no afecta a C1 (la alarma se da antes) ni a la comparación de C3.
4. **Reinicio del Mac (9:49).** A las 9:42 el Mac entró en reposo por batería baja, con un 1 % de carga (registro de energía del sistema). Al intentar hibernar falló la escritura, con poco disco libre, y se reinició. La última escritura del examen es de las 9:40.
   - Quedaron guardadas 1.048 de las 1.050 vidas. Faltaban la 54 y la 59 de `bos`, un rival que se eligió pasar el último.
   - Comprobado antes de reanudar: huellas de reglas, agente y examen intactas; ningún archivo vacío, roto ni con vidas repetidas; 0 mundos con error.
   - Se guardó una copia en `resultados_copia_tras_reinicio/` y se relanzó la misma cola congelada, que se salta las vidas ya guardadas. No se había mirado ningún resultado.
