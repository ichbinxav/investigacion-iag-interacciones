# Criterio, escrito antes de ejecutar nada (23-12-2026)
Pregunta: ¿C_r = ⌈r·ρ⌉ para toda familia de preguntas que cubra m ≤ 5 canales y todo r ≥ 1? C_r = mínimo de preguntas (con repetición) que cubre cada canal r veces; ρ = coste fraccionario.

**Reducción a un número finito de r (demostrada a mano).** Sea ρ = p/q irreducible. La igualdad vale para todo r si y solo si vale para r = 1,…,q.
(⇒) trivial. (⇐) En r = q da C_q = p. Para r = kq+j, 1 ≤ j ≤ q, se concatenan k planes de orden q y uno de orden j: C_r ≤ kp + ⌈jp/q⌉ = ⌈rp/q⌉; y C_r ≥ rρ siempre. Por tanto no hace falta la base de Hilbert completa: q decide en los dos sentidos.

**Éxito (demostración asistida por ordenador):** para cada familia, (a) pesos enteros por canal que prueban ρ ≥ p/q, (b) planes enteros de ⌈jp/q⌉ preguntas para j = 1..q; todo comprobado con enteros por un segundo programa que no comparte código, y con prueba de que el inventario de familias está completo.
**Fracaso:** una familia y un r ≤ q con C_r > ⌈rρ⌉, confirmado por búsqueda exhaustiva sin podas.
**Rivales fuertes:** (1) hipótesis nula: hay un contraejemplo con r > 2 en 5 canales (allí solo se había mirado r ≤ 2); (2) en 6 canales, la explicación sencilla «solo falla si la familia se parte en dos trozos independientes; entonces basta redondear cada trozo». Se dará por refutada si hay un fallo con familia conexa.
**Controles:** recuentos de familias contra un cálculo aparte (números de Dedekind); dos triángulos debe dar 4,6,10,12; un certificado estropeado a propósito debe ser rechazado.
