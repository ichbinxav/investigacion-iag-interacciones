# Escrito antes de ejecutar redondeo_general.py
Pregunta: ¿el redondeo hasta 5 canales vale solo con la misma demanda r en todos los canales (la nota) o con cualquier demanda w (la propiedad estándar de redondeo entero, Baum-Trotter)?
- Exito: para toda familia de 1 a 5 canales y todo w de los multiplos k<=max(1,m-1), C_w = techo de la cota fraccionaria. Por el argumento de Carathéodory, eso basta para todo w.
- Fracaso: un solo w con C_w mayor que el techo. Se publica igual.
- Rival fuerte: que el resultado sea ya un caso del teorema publicado de ciclos impares disjuntos (grafos). Control: grafos de 6 vertices; deben fallar exactamente los que contienen dos triangulos disjuntos sin arista entre ellos, y ningun otro.
- Cota inferior exacta: desigualdades enteras a.x<=b validas para todos los conjuntos; se comprueba la validez con enteros, sin fiarse del calculo flotante.

# Escrito antes de ejecutar traduccion_y_f0.py
1. Traduccion de la proposicion publicada (cinco variables) a lecturas por grupos: r lecturas cubren w si y solo si los complementos suman como mucho r-w. Exito: coincide en todas las familias de 4 canales y todas las demandas hasta 3.
2. Estrella con f=0: ¿sigue valiendo «coste maximo si y solo si hay estrella»? El enunciado exige f>=1. Se publica el numero de excepciones, sea cual sea.
