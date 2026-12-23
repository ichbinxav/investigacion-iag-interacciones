# cz_d: Cognition Zero H108 a H115 (intérpretes) frente a PHI CORE y la Inventora

Escrito el 23-12-2026. Bloque: generar intérpretes (99/100), descubrir cuánta memoria hace falta, abstenerse, probar muchos casos en un ensayo.

## Resultado en una frase
**No hay porte: no existe `cz_d.py`.** Ningún mecanismo del bloque cumple a la vez las tres condiciones (funciona frente a un rival fuerte, no está dentro, y su código se puede aprovechar con el contrato de hoy). El motivo principal es de tipo de problema: el aprendiz original **pregunta programas enteros que él mismo escribe**, con marcas propias, y el contrato de PHI CORE da a un lenguaje solo la historia ya observada. No se ha lanzado el banco común porque no hay pieza que medir.

## De dónde sale cada cosa
- Afirmaciones: `cognition_zero/COGNITION_ZERO_Traspaso_Maestro.md`, sección «H108 a H115».
- Rivales y repetición: `agentes/cz_h101_h115/INFORME.md` (repitió todas las cifras en este Mac con Python 3.11) y `auditoria/13/INFORME.md`. No repito lo que ya midieron.
- Código original: `Descargas/COGNITION_ZERO_H108_H115_INTERPRETES.zip` (369 archivos, 3,7 MB). Según `cognition_zero/PROCEDENCIA.md` está también dentro de `COGNITION_ZERO_Traspaso_Maestro.zip`; eso no lo he abierto.
- **Se puede ejecutar:** sí. Python puro, sin dependencias. Hoy he ejecutado `indexed.py` tal cual (ver «Medidas de hoy»).
- PHI CORE y la Inventora: comparados leyendo `phi_core/nucleo.py`, `phi_core/lenguajes/automatas.py` y `programas.py` (cabeceras y estructura; no línea a línea), `automejora/maquina/motor.py` (cabecera y lista de funciones) y `LEEME.md`. `enteros.py` y `continuo.py`: solo por `QUE_PUSIMOS.md`.

## Mapa
«Rival fuerte» = lo que dicen las dos revisiones citadas. «Sin comprobar» = las cifras se repiten, pero nadie le ha puesto un rival.

| Mecanismo | Qué afirma el documento | Qué queda frente a un rival fuerte | ¿Funciona? | En PHI CORE | En la Inventora | Código original |
|---|---|---|---|---|---|---|
| **H108** Deducir cuántos argumentos toma cada instrucción (conservación de expresiones) | Resuelve un sistema de ecuaciones con varios programas y rechaza si hay dos lecturas | Sin rival. Solo repetido dentro de H109 | Sin comprobar | No. El contrato no tiene programas ni sintaxis | No | `induction.py`, `active_views.py` (`syntax`) |
| **H109** Descubrir qué hay que guardar («vistas») y escribir las ecuaciones | 550/550 certificados, 33.000/33.000 aciertos, 284 a 379 consultas | Cifras repetidas igual. Sin rival externo. El primer lote sirvió para desarrollar | Sin comprobar | No. Lo más cercano es que `automatas` saca solo el número de estados, pero con otro método y sin preguntar | No | `active_views.py` (`learn_active`), `lab.py`, `confirm.py` |
| **H110** Conexiones con una ronda corrupta | C2+1 rondas bastan y hacen falta; 550/550 | Teorema correcto. En su propio simulador pierde: con marcas distintas, 2,55 rondas frente a 2,84, y sin las 39 configuraciones previas | No frente a un rival fuerte (en ese simulador) | No. PHI CORE trata el ruido con probabilidades, no con rondas repetidas | No | `robust/routing.py`, `protected.py` |
| **H111** Memoria de longitud arbitraria: cada celda copia una sola fuente; se recorre el programa hacia atrás. Descubre que 8 registros no bastan y pasa a leyes de posición | 120/120 certificados. Con excepción lejana: 0/50 certificados (2.992/3.000 aciertos); 50/50 solo cuando un juez lo rechaza | Repetido igual. Sin rival. Hoy: aprende una pila con 187 preguntas (500/500), pero con «intercambiar si hay dos» da una ley falsa sin avisar (441/500) | Con condiciones | No. `automatas` tiene estados finitos y memoria corta; no hay cinta. Medido hoy: pila 0,96, cola 0,81 | No. Sus piezas son siempre tablas | `indexed.py` (`infer`, `fit`, `origin`, `execute`, `emit`), `memory_lab.py` |
| **H112** Condiciones por longitud del argumento, y abstención | 96 certificados y 24 abstenciones, con juez de sí/no durante la búsqueda | Repetido igual. Sin rival. Usa juez | Sin comprobar | Parecido: `enteros` tiene condiciones y reloj (según `QUE_PUSIMOS.md`) | Parecido: leyes `i`, `ci` (condición entre dos leyes) | `grow.py`, `unified.py` |
| **H113** Listas y cortes (`mem[1::-1] + mem[2:]`) | 10.500/10.500 contra `deque` y XML | Repetido igual. Sin rival. El operador se añadió a mano tras ver el fallo | Sin comprobar | No | No | `sequence_memory.py`, `external.py`, `queue_trials.py` |
| **H114** Autómata aprendido (L*) dentro de una instrucción, que elige entre dos leyes | 58/80 sin docente, 80/80 con docente | El L* moderno (Rivest-Schapire) iguala certificados con un 6 a 9 % menos de preguntas | Con condiciones (dos ramas, visibles en la primera celda) | Parecido: `automatas` aprende máquinas de estados, pero de la historia, sin preguntar | Parecido: `nci`, una tabla nueva de dos valores decide entre dos leyes | `composition.py`, `lstar.py` |
| **H115** Generar el intérprete sin ayuda, probando cuatro formas en orden fijo (99/100) | 68 certificados con pruebas cortas, 99 con ampliadas; 160.563 consultas | Aguanta semillas nuevas (58/60) y quitarle una ventaja (59/60). Si la rama no toca la primera celda, entrega 20 modelos de 100 y los 20 son falsos | Con condiciones | Parecido: varios lenguajes proponen y la comprobación con episodios apartados elige. No emite un programa aparte | No | `autonomous.py` (`invent`), `blind.py`, `demo.py`, `audit.py` |
| **H115** Abstenerse | Si ninguna forma pasa sus controles, no entrega nada | Con rama escondida se abstiene en 80 de 100 y lo que entrega es falso. La reparación del auditor (`auditoria/13/c_profundo.py`) certifica 99/100 | Con condiciones: solo si sus propias pruebas ven el fallo | **La misma idea reescrita**: `nucleo.py` dice «no lo sé» si ninguna ley supera con margen a la ley ignorante en episodios que no se usaron para ajustar | No he visto abstención en `motor.py` | `autonomous.py` (rama `abstain`) |
| **H115** Palabra secreta y reparación desde un contraejemplo | 0/40 la encuentra; dada desde fuera, 40/40 reparados con perturbaciones | Encontrarla de una en una era imposible (0,21 % de probabilidad) | Con condiciones: repara, no descubre | Parecido en la reparación (`repara` del contrato). No busca contraejemplos | No | `stress.py`, `repair.py`, `revision.py` |
| **Probar muchos casos en un ensayo** | No es de Cognition Zero: lo añadió el revisor | 16/16 palabras secretas de 9 y 10 letras, con 15 a 74 preguntas; se le daban la longitud y la instrucción. El trabajo crece como 4^k | Con condiciones | No. El contrato da un mando por paso y una salida por paso: no cabe un lote | No | No hay original. `agentes/cz_h101_h115/e_secreta.py` |
| **H115** Separación de H101 (89 por prefijo, 10 por retraso) | Demostración | Correcta con el contrato indicado | Sí (es una demostración, no un mecanismo) | No procede | No procede | `separation.py`, `delayed_proof.py` |

## Por qué no hay porte
Repaso de los únicos candidatos serios:

1. **Generar intérpretes (H115) y memoria indexada (H111).** Es lo que funciona, con condiciones, y no está dentro. Pero el aprendizaje vive en `indexed.infer`, que necesita tres cosas que el contrato no da:
   - **Escribir la pregunta entera.** Carga la memoria con marcas y luego lee celda a celda. En el contrato, `ajusta` recibe la historia y no pregunta; las entradas las elige el núcleo.
   - **Marcas propias.** Medido hoy: usa 118 símbolos distintos como dato. Un universo del contrato da un mando con mínimo y máximo (por ejemplo 0 a 3): no se puede meter una marca única por celda.
   - **Programas largos.** Medido hoy: hasta 231 pasos por pregunta. El núcleo corta los episodios a 12 pasos.
   
   De `indexed.py` solo servirían `origin`, `fit` y `execute` (unas 30 líneas). La parte que aprende habría que inventarla de nuevo para datos pasivos. Eso es reinventar, no recuperar.
2. **Abstenerse.** Ya está dentro, reescrito, y el original falla justo donde importa (entrega modelos falsos sin avisar).
3. **Autómatas dentro de instrucciones (H114).** `lstar.py` es reutilizable, pero L* necesita preguntar y el rival moderno lo iguala con menos preguntas. `automatas` ya cubre el caso pasivo.
4. **Probar muchos casos en un ensayo.** No es código original y no cabe en un contrato de un mando por paso.

Además, **el banco común no lo notaría**: sus diez tipos (lineal, tabla, oculto, física, función, azar, cambia, pequeño, mixta, episodio) no tienen memoria de longitud arbitraria. Para ver una mejora tendría que escribir yo los mundos a medida de la pieza, que es el defecto que las revisiones señalan en el original («los simuladores usan las mismas familias que el aprendiz sabe representar»).

## Qué habría que cambiar para cubrirlo
Por orden de coste:
1. **Un lenguaje pasivo «cinta con leyes de origen»** (pieza opcional, sin tocar el contrato). Estado = la lista de entradas del episodio. Cada operación tiene una ley «la celda j copia la celda L(j), el dato o nada». Se predice remontando hacia atrás con `origin` y `execute` de `indexed.py`. Lo nuevo sería buscar las leyes en la historia, sin marcas. Es donde hoy se ve hueco: la cola (0,81).
2. **Que un lenguaje pueda proponer experimentos.** Un método opcional, por ejemplo `pregunta(historia, forma) -> lista de entradas`, que el núcleo ejecute como un episodio. Con eso `lstar.py` y la idea de «cargar y leer» de `infer` entrarían casi sin cambios. Es un cambio de contrato y de `nucleo.py`: no me corresponde.
3. **Universos con salida solo al final y datos de texto.** Es el problema original completo. Queda fuera de «entradas y salidas numéricas paso a paso».

## Medidas de hoy
Una sola semilla y mundos escritos por mí: orientan, no prueban.

| Qué | Resultado |
|---|---|
| `indexed.infer` original en una pila (apilar, quitar) | 187 preguntas distintas, 500/500 programas nuevos de 20 a 60 pasos, 0,05 s |
| Igual, añadiendo «intercambiar las dos primeras si existen» | 222 preguntas, **441/500**, sin aviso. Es `infer` a solas: no he pasado el conducto entero de `autonomous.py`, que según el documento (H113) aquí se abstenía |
| Lo que pide para aprender | Programas de hasta 231 pasos y 118 símbolos distintos como dato |
| PHI CORE de hoy, pila en forma de contrato (mandos: operación y dato 0 a 3; se ve la cima), 100 observaciones, semilla 10 | acierto 0,96 (listón 0,29), «fiable», lenguaje `enteros` |
| PHI CORE de hoy, cola (se ve el primero), 100 observaciones, semilla 10 | acierto 0,81 (listón 0,29), «fiable», lenguaje `enteros`; su ley dice «AZAR» al quitar |

Lectura: en paseos al azar de 15 pasos la pila casi nunca es profunda, y PHI CORE ya acierta el 96 % sin tener cinta. La cola deja un 19 % sin explicar. No he medido 300 observaciones ni más semillas.

Incidencias: el portátil iba cargado (unos 18 procesos del banco común, de otros). Las dos medidas de PHI CORE tardaron 55 y 76 s de reloj, por encima de los 45 s previstos (2,5 y 3,2 s de cálculo propio).

## No hecho
- No he lanzado `banco.sh` ni he creado `cz_d.py`.
- No he repetido H108, H109, H112, H113 ni H114: cito la repetición de `agentes/cz_h101_h115`.
- No he probado el lenguaje pasivo de cinta: es una propuesta.
- No he abierto `universos`, `agente_conjunto/examen` ni `agente_conjunto/resultados`.

## Programas de hoy (carpeta temporal, se puede borrar sola)
`/private/tmp/claude-501/s/366774785156/scratchpad/cz_d/mio/orig_pila.py` y `/private/tmp/claude-501/s/366774785156/scratchpad/cz_d/mio/phi_pila.py`. Los mundos, para rehacerlos:
- Pila original: `a` apila el dato, `b` quita la cima, `c` intercambia las dos primeras si hay dos; salida = cima o vacío.
- Pila y cola del contrato: `forma = entrada [(0,1,entero), (0,3,entero)], salida ['entero']`; operación 0 mete el dato (pila: delante; cola: detrás), operación 1 quita el primero; se ve el primero, 4 si está vacía; `reset` vacía.
