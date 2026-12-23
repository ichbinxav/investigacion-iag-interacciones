# Refutacion 2: resultados 05, 06, 07 y 08
Ningun teorema principal ha caido. Caen o se recortan varias conclusiones practicas. Pruebas repasadas a mano; programas en `refuta_2_*.py`.

## 05. Horizonte de la memoria: CORREGIDO, variante de algo conocido, probar
- Pruebas: correctas. El corolario 1 vale tambien para el acierto, no solo para la probabilidad: basta sumar y restar la medida invisible a la biblioteca uniforme.
- Conjetura (n casillas identifican una pieza): intente tumbarla y aguanta en casos que el autor no acabo. 5x5 binario: 5.624 barajas distintas de 5.624 piezas; 4x4 con 3 salidas: 90.492 barajas distintas y ninguna coincidencia en lo revisado (no dio tiempo a contar aparte todas las piezas); 3x3 con 4 y 5 salidas: 8.240 de 8.240 y 57.675 de 57.675. Sigue sin demostrar.
- NO se sigue "guardar solo piezas enteras, no migas". El teorema es de peor caso, su propia conjetura dice que n casillas bastan para una pieza sola, y su tabla aprende casi todo con 7 de 9 casillas.
- Rival fuerte dentro del nucleo: `enteros`, que ya guarda tablas. n=20 sin ruido, 3 semillas: piezas 1,0/1,0/1,0; enteros con memoria 0,45/0,51/0,41. La ventaja es real cuando la pieza vuelve igual.
- Con ruido se hunde. Nucleo, 12 semillas, 10 % de ruido: n=20 .565 contra .491 sin memoria (sin ruido .903 contra .506); n=28 .506 contra .440. Barrido, 18 casillas: de +.40 a +.075, y descarta la pieza buena en 121 de 150.
- Su cifra de barrido se repite exacta. Aviso: el nucleo ha cambiado y `examina` ya llama a `acaba`; su prueba guarda ahora cada pieza dos veces.
- Antecedentes: recuperacion de orbitas a partir de invariantes (arXiv 1712.10163) y reconstruccion por k-orbitas. El teorema 1 es contar orbitas de una base permutada.

## 06. Disfraces: CORREGIDO, variante de algo conocido, probar
- T1, T2, T4 y T5: pruebas correctas. T2 con orden 5 da diferencia 0 con 3 celdas. T4: 240 disfraces nuevos, orden 3 a 48, 0 fallos. T3 y la conjetura del 2,754 no los he vuelto a medir.
- 3(n-1) no es el minimo: la ultima fila sale gratis porque en cada columna falta un solo simbolo. Bastan 3n-4 celdas para n>=3 (240 de 240). "El 3 no se puede bajar" solo vale para n enorme: el suelo es 31 con n=16 (frente a 45) y 66 con n=31 (frente a 90).
- Elegir preguntas no gana en los ciclicos. Falto comparar con su propio metodo pasivo: con ruido 10 % y preguntas AL AZAR acierta 12 de 12 con 120 observaciones en n=16 (el telescopio usa 162) y 12 de 12 con 330 en n=31 (telescopio 326). El cambio `pide` no esta justificado ahi. Si serviria en grupos no ciclicos, que el pasivo no cubre.
- Rival fuerte `enteros`, 300 observaciones: Z16 0,48 y 0,40, Z13 0,58; con `disfraz`, 1,0 en los tres.
- Peligro: declara fiable una ley ciclica falsa en D16 (medido por el autor).
- Antecedentes: recuperar tablas de operacion de grupos (arXiv 0805.0514) y comprobar si una tabla es de grupo (arXiv 1105.1842). No encontre la cuenta con filas, columnas y simbolos disfrazados.

## 07. Capacidad de crecimiento: AGUANTA, conocido, no aporta
- Teorema 1 contra emparejamiento exacto: 20.000 casos, 0 fallos. Tablas del autor repetidas iguales (pieza x2+y2 y x2+1).
- Es planificacion de tareas de duracion 1 con plazo. El reparto con encarecimiento acotado esta en la busqueda de Levin y en OOPS (arXiv cs/0207097), que da la mitad del tiempo a lo aprendido.
- Rival que faltaba: la pieza en la gramatica, pero pagando 1 operacion. Peor razon 1,29, viejas 62,0 %, nuevas 27,8 %: casi igual que el peaje 0,25 (1,25; 61,4 %; 29,4 %). El peaje solo anade la garantia para cualquier tamano.
- El peaje pequeno nunca es la mejor opcion de media. Lo unico util es mitad y mitad, que ya se conocia, y no esta medido en el nucleo.

## 08. Olvidar bien: CORREGIDO, variante de algo conocido, no aporta
- T1, T2, T3, L4 y T5: pruebas correctas. T1: cicatriz a 6,1 veces de la cota como mucho en 1.800 casos. T2: 1.500 casos, 0 fallos. T5: 1 uso de cada 1.507, igual.
- Experimento repetido con 10 bibliotecas nuevas (300 a 309): gana si vuelve la pieza, pero menos. Con memoria 35 %, 1,5 veces (cicatriz) o 2,4 (mixta), no 3; con 50 %, 6 veces.
- Universo nuevo: la cicatriz cuesta hasta un 26 % mas con memoria 20 % (el autor decia 1 a 13 %); la mixta, un 39 %.
- Resuelve un problema que no hay: su experimento pelea por 144 bytes y un millon de piezas de 40 bits son 5 MB. Los lenguajes del nucleo limitan el numero de piezas (30, 40 o 60) por tiempo de busqueda, no por bits, y las cicatrices anaden candidatos.
- Con piezas cambiadas, que es lo que falla en el nucleo, pierde: 51.563 contra 28.537 con memoria 50 %.
- Antecedentes: filtros de pertenencia aproximada, reparto voraz de bits, adivinar con ayuda.
