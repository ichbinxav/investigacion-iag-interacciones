# Criterio escrito antes de medir (23-12-2026)
Éxito del prototipo, todo a la vez:
1. **Solidez.** En problemas pequeños enumerados por fuerza bruta, ningún certificado aceptado (bueno o inventado al azar) afirma algo falso: ni «basta» ni «con menos de L no se puede». Un solo caso falso = fracaso.
2. **Acuerdo.** Los dos verificadores (Python y JavaScript, sin código común) dan el mismo veredicto en todos los casos.
3. **Ataques.** Se rechazan todas las manipulaciones que vuelven falsa la afirmación. Se apunta aparte lo que ningún verificador puede ver (lecturas inventadas pero coherentes).
4. **Rapidez.** Comprobar un certificado de 2.000 posiciones tarda menos de 1 s.
5. **Utilidad del suelo.** Mediana de L/Q (suelo / leído) de al menos 0,8 en ventanas. Si no, el suelo se da por flojo.
Se informará aunque perjudique: bytes del certificado frente a bytes ahorrados, y tiempo de comprobar frente a recalcular con todos los datos.
Rivales: ventanas, la misma parada exacta leyendo de izquierda a derecha; dígitos, orden fijo por importancia con la misma parada exacta. El modelo de dígitos se ajusta con una mitad y se examina en la otra. Sin retoques tras ver el examen.
