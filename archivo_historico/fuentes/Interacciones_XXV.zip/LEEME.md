# Interacciones XXIII–XXV

Empezar por Interacciones_XXV.md. La primera parte corresponde a la comparación ampliada con Interacciones_XXI_Comparativa.zip. La segunda detalla la prueba de los límites del margen y los certificados. XXIII y XXIV conservan sus propios informes. Los ficheros CSV no requieren ejecutar código.

## Acceso rápido

- XXV/general/adquisicion.py contiene la interfaz de vectores generales, con lecturas exactas y detector conservador. XXV/general/maquina.csv conserva sus resultados.
- XXV/general/universal.py aprende relaciones y genera general_resumen.csv. Los índices de las aristas del árbol están en relaciones.csv. La matriz completa de distancias se reconstruye al ajustar. XXV/general/robusto.py implementa las bandas para el ruido y admite decisiones pendientes.
- XXV/motor.py implementa la cadena ordenada y el detector opcional por cortes. XXV/validar_motor.py muestra cómo pasar un lector que solo entrega un valor cada vez.
- XXV/estres_cercania.csv contiene los cambios artificiales invisibles. XXV/general/ruido_resumen.csv contiene la prueba de ruido con la nueva variante. No son medidas de laboratorio.

## Ejecución

Python 3.12.16 en el ensayo. Desde la raíz instalar las dependencias con python -m pip install -r requirements.txt. Cada programa se ejecuta en su propia carpeta. Los programas experimentales vuelven a generar resultados, por lo que conviene ejecutarlos en una copia. No se necesitan credenciales ni servicios externos una vez instaladas las dependencias.

En XXV/general, ejecutar python universal.py, python adquisicion.py, python pareado.py, python certificado_grafo.py, python robusto.py y python transferencia.py. El último programa utiliza XXIV/electricidad.npz. Los resultados de la comparativa recibida están en los CSV combined_summary, results, adaptive, optimized y stress. En control se preservan los programas de partida. Para volver a comprobar la reproducción, ejecutar allí python adaptive.py y python stress.py y después, un nivel más arriba, python pareado.py. Los demás métodos del archivo original se comparan a partir de sus resultados guardados.

En XXV, ejecutar python espectro.py, python calibrado.py, python detectar.py, python exacto.py, python minimo.py, python pruebas.py, python validar_motor.py, python estres_cercania.py y python auditoria.py. Los oráculos de grupo son simulados. Los scripts de XXIII y XXIV se describen en sus informes. En la raíz python comprobar.py verifica la integridad de la entrega antes de volver a generar los CSV.

## Procedencia

- Car Evaluation, Steel Plates Faults, SECOM e Individual Household Electric Power Consumption proceden de UCI, CC BY 4.0. Véanse XXIII y XXIV. electricidad.npz y lotes.npz son derivados numéricos. El conjunto de datos eléctrico original se encuentra en https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption .
- Los datos de Corn proceden del paquete previo XXI, Cargill y Eigenvector. Se usaron también las bases incluidas en scikit-learn load_wine, load_digits y las variables de load_diabetes sin su objetivo. Ninguna tarea en este paquete evalúa diagnósticos.
- Archivos de espectros de UCR con documentación de cada base en su ZIP original. https://www.timeseriesclassification.com/aeon-toolkit/Coffee.zip , https://www.timeseriesclassification.com/aeon-toolkit/Beef.zip y https://www.timeseriesclassification.com/aeon-toolkit/Meat.zip .
- El uso previsto es reproducir el análisis. Antes de redistribuir las bases de terceros con una publicación, comprobar los términos de cada distribuidor o proporcionar solo enlaces de origen.

Los costes informados son número de valores consultados en una reproducción retrospectiva. Los porcentajes de ahorro carecen de interpretación monetaria o energética directa. La detección no es garantía para sistemas arbitrarios.
