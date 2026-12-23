# Robots, drones y vehículos: cuánto hay que mirar

## Respuesta
**Se puede certificar cuándo hace falta volver a mirar. No está medido cuánto ahorra.** La prueba no llegó a ejecutarse: esperé los 9 minutos fijados y no hubo turno. El guion está escrito, pero sin probar siquiera una vez.

- **Qué necesita el robot:** en cada instante, saber si puede seguir y aún frenar a tiempo. No necesita una imagen completa nueva cada vez.
- **Qué certificado cabe:** «lo visto hace un rato todavía BASTA» y «a partir de este instante, sin mirar otra vez, NO se puede garantizar». Los dos son exactos bajo las hipótesis de abajo (DEMOSTRADO). La principal es una velocidad máxima de lo que se mueve.
- **Qué no certifica:** el mínimo de miradas de todo un viaje, ni qué es cada objeto (peatón, señal, semáforo).
- **Hasta dónde llega:** en sitio despejado, el ejemplo da más de un segundo sin mirar. Con algo a 2 m, 0,17 s. A menos de 1,48 m, nada: hay que frenar.
- **50 % de la energía total:** no demostrado. En el robot publicado que revisé, ni apagando del todo CPU y GPU se llegaría: son el 40 %.
- **Límite comercial:** no sirve para apagar el escáner de seguridad certificado. Sirve para la percepción cara: cámaras, redes neuronales, mapas y envío de datos.

## Información usada y mínima
| | Hoy | Mínimo |
|---|---|---|
| Cuándo mirar | Cadencia fija, o adaptada a velocidad y entorno | Antes de que venza el plazo del teorema 1 |
| Hacia dónde | Vuelta completa | Todas, si los objetos pueden ir a más de la mitad de la velocidad del robot (proposición 2) |
| Hasta qué distancia | Todo el alcance | Lo alcanzable antes de la siguiente mirada; mirar menos lejos obliga a volver antes |
| Planificar | Muchas consultas de choque por tramo | Las que cubran el tramo (teorema 3) |

## Matemáticas

### Teorema 1: cuándo caduca una mirada (DEMOSTRADO)
**Hipótesis.** Robot de radio r en el plano. En t₀ mira; N es el conjunto cerrado de puntos donde, según esa lectura, podría haber un obstáculo (lo visto, lo tapado y lo que queda fuera de alcance). Cualquier punto de N es compatible con la lectura. Los obstáculos son puntos con velocidad máxima w en cualquier dirección. No hay más información (mapa, intención, otros sensores). Ante la duda, el robot solo frena: si empieza ahora, con edad de la lectura e = t − t₀, su centro sigue c(τ), con τ entre 0 y T, y luego queda parado. Chocar es quedar a distancia ≤ r antes de detenerse.

**Enunciado.** Está garantizado que frenar desde ahora evita el choque **si y solo si**, para todo τ de [0, T], dist(c(τ), N) > r + w(e + τ).

**Demostración.**
1. *Basta.* Un obstáculo que estaba en q ∈ N ha recorrido como mucho w(e+τ). Su distancia a c(τ) es al menos |q − c(τ)| − w(e+τ) > r.
2. *Sin eso no se puede.* Si falla en algún τ, como N es cerrado hay q ∈ N con |q − c(τ)| ≤ r + w(e+τ). Un obstáculo que sale de q hacia c(τ) y se detiene al llegar queda a distancia ≤ r en ese momento. La lectura habría sido idéntica, así que nadie puede distinguir ese caso. ∎

Para continuar un paso más se aplica lo mismo al trayecto «un paso y después frenar».

**Lo que no dice.** Esperar siempre al último instante no asegura el mínimo de miradas del viaje. Una mirada temprana puede ver un hueco que después queda tapado y dar un plazo más largo. El certificado es por instante.

**Caso comprobable a mano (DEDUCIDO).** Obstáculo posible de frente a distancia D, velocidad v = 1,5 m/s, frenada a = 3 m/s², r = 0,3 m, w = 1,6 m/s:

plazo = (D − r − v²/2a − w·v/a)/(v + w) = (D − 1,475)/3,1

| D | Plazo | Pasos completos de 50 ms |
|---|---|---|
| 5 m | 1,137 s | 22 |
| 2 m | 0,169 s | 3 |
| 1,475 m o menos | 0 | 0: frenar |

Es un cálculo con parámetros elegidos, **no un ahorro medido**. Solo considera el frente; manda el punto más exigente de N. Con objetos más rápidos que w, la garantía desaparece.

### Proposición 2: cuándo no sobra ninguna dirección (DEMOSTRADO)
**Hipótesis.** Las del teorema 1, con una lectura recién hecha (e = 0), w > 0 y frenada recta y constante desde v > 0: c(τ) avanza vτ − aτ²/2 y T = v/a. Una dirección omitida puede tener un obstáculo a cualquier distancia mayor que r.

**Enunciado.** Todas las direcciones son necesarias si y solo si w > v/2.

**Demostración.** Sea q a distancia r + ε del robot, con ε > 0 tan pequeño como se quiera.
1. La distancia de q al robot tras frenar es como mucho r + ε + v²/2a; justo detrás es exactamente esa. El obstáculo puede cubrir wT = wv/a.
2. Si w > v/2, entonces wv/a > v²/2a. Con ε pequeño, el obstáculo alcanza al robot venga de donde venga. Omitir cualquier dirección rompe la garantía.
3. Si w ≤ v/2, un obstáculo justo detrás necesitaría wτ ≥ ε + vτ − aτ²/2 para algún τ ≤ v/a. Pero vτ − aτ²/2 ≥ vτ/2 ≥ wτ, así que no llega. Esa dirección sobra. ∎

En el ejemplo de arriba (v = 1,5; w = 1,6) hacen falta todas. Recortar la zona trasera solo se puede certificar cuando el robot va al menos al doble de velocidad que los objetos.

### Teorema 3: comprobar un tramo recto (DEMOSTRADO)
**Hipótesis.** Disco de radio r que recorre el eje entre 0 y L; se protege el rectángulo [0, L] × [−r, r] (los extremos se comprueban aparte). Solo se puede preguntar, en puntos sᵢ del eje, la distancia exacta dᵢ > r al obstáculo más próximo. Los obstáculos son conjuntos cerrados cualesquiera.

**Enunciado.** Las respuestas certifican que el rectángulo está libre si y solo si los intervalos abiertos |u − sᵢ| < √(dᵢ² − r²) cubren [0, L].

**Demostración.**
1. *Basta.* Si (u, y) está en el rectángulo y u está en el intervalo i, su distancia a sᵢ cumple (u − sᵢ)² + y² < dᵢ². No puede haber obstáculo.
2. *Sin eso no se puede.* Si u queda sin cubrir, el punto (u, r) dista al menos dᵢ de cada sᵢ. Añadir ahí un obstáculo no cambia ninguna respuesta y ocupa el rectángulo. ∎

El alcance habitual es dᵢ − r. En un pasillo con holgura constante d, el cociente de consultas tiende a √((d−r)/(d+r)). Con d = 0,5, r = 0,3 y L = 10 m, el mínimo es 26 intervalos abiertos con alcance d − r y 13 con la franja. Es **un caso favorable calculado a mano**; con mucha holgura la ventaja desaparece.

**Contra un rival más fuerte no sirve:** si el programa conoce la forma de los obstáculos, compara cada uno con la cápsula entera de una vez. Y si hay un mapa de distancias ya calculado, cada consulta es una lectura de memoria barata. No lo vendería por separado.

## Qué existe ya
- **Mirar solo cuando hace falta, en drones:** hay un trabajo que usa conjuntos alcanzables y autodisparo para vigilar sensores y replanificar con garantía ([artículo](https://par.nsf.gov/servlets/purl/10188558); visto solo en el buscador, el PDF no se pudo leer). La idea del teorema 1 es CONOCIDA en esencia; no la presento como nueva.
- **Elegir la latencia de percepción:** [preimpresión 2401.13585](https://www.arxiv.org/pdf/2401.13585), solo en el buscador.
- **Comprobación adaptativa de choques sin fallos:** Schwarzer, Saha y Latombe, 2005 ([ficha](https://dblp.uni-trier.de/rec/journals/trob/SchwarzerSL05.html); resumen visto en el buscador).
- **Reutilizar distancias para saltar comprobaciones:** [resumen, 2013](https://link.springer.com/10.1007/978-3-642-36279-8_22), solo en el buscador.
- **El choque no siempre es el cuello de botella:** buscar vecinos puede costar tanto o más ([1607.04800](https://arxiv.org/pdf/1607.04800), solo en el buscador).
- **Escáneres de seguridad:** usan 1,6 m/s como velocidad de aproximación según ISO 13855, y por defecto deben ver un objeto dos veces seguidas (fabricantes, solo en el buscador; [SICK](https://sick.com/blog-size-protective-field-industrial-autonomous-vehicle), [DigiKey](https://www.digikey.com/en/articles/how-safety-laser-scanners-can-protect-people-and-machines)). No consulté el texto de las normas.

## Energía: el techo
Si la parte evitable es una fracción f del gasto y se quita una fracción q, el ahorro total es f·q (DEDUCIDO, si lo demás no cambia). Para el 50 % hace falta f ≥ 50 %.

En un robot terrestre publicado ([2511.20467](https://arxiv.org/html/2511.20467v1), tabla leída mediante un extractor automático):

| Parte | Vatios | Del total |
|---|---|---|
| CPU + GPU | 24,11 | 39,9 % |
| Motores | 23,3 | 38,6 % |
| Total | 60,41 | 100 % |

- Quitar **todo** el gasto de CPU y GPU daría como mucho un 39,9 % (DEDUCIDO). Es un techo, no una previsión.
- Ese trabajo ya declara un 38,1 % menos de potencia frente a su configuración básica y un 31,0 % frente a otra mejor ajustada. **El rival de energía ya es fuerte.** Son vatios, no energía por viaje.
- En drones, no encontré un reparto verificable. Un estudio defiende que calcular más rápido acorta el vuelo y puede ahorrar batería ([MAVBench](https://arxiv.org/pdf/1905.06388), solo en el buscador): recortar cálculo puede salir caro si el dron espera en el aire.
- En vehículos no hice cuentas: no reuní datos.

## Prueba preparada, sin ejecutar
«CRITERIO.md» fija el éxito antes de medir; «prueba.py» es el guion y «corre.sh» lo lanza con turno. Límite: 30 s de cálculo. Todo es sintético.

- **Cuándo mirar:** 720 rayos, 20 Hz, tres densidades. Rivales con la misma garantía: periodo fijo ajustado y plazo calculado al mirar. Éxito: al menos un 20 % menos de barridos, como mucho un 1 % menos de avance y ningún «sí» falso.
- **Prueba en contra:** objetos al doble de la velocidad supuesta.
- **Tramos rectos:** consultas frente a los métodos con d − r y frente a una cota inferior demostrable.
- **Diferencia con el teorema:** el guion usa una condición más prudente (toda la zona de frenado y el tiempo total). Garantiza lo mismo, pero puede mirar antes de lo imprescindible. No mide el mínimo exacto.
- **Coste propio:** cuenta también los cálculos de holgura. Ahorrar barridos no implica ahorrar cálculo ni energía.

## Adaptador y producto
**Adaptador.** Entra la lectura (distancias por dirección y hora), velocidad, frenada, radio, retrasos y error máximos, y la velocidad máxima supuesta de los objetos. Sale «sigue», «mira ya» o «frena», más el plazo y el punto que lo limita. Los retrasos y errores se restan del plazo.

**¿Cabe?** Probablemente (CONJETURA). 720 distancias de 2 bytes son 1.440 bytes, y cada comprobación recorre 1.440 segmentos con aritmética sencilla. Falta medirlo en un microcontrolador. Con nubes 3D completas no lo he estimado.

**Con el núcleo actual no encaja todavía:**
- Su garantía estadística pide casos sin orden e intercambiables; un viaje no lo es.
- Haría falta el modo exacto, y «CORRECCIONES.md» avisa de que con `exacto=True` se ignora `puede_parar`. Hay que corregirlo antes.

**Qué compraría el cliente.** Un módulo de software que da permiso para saltarse la percepción cara y deja un registro verificable de cada permiso.

| Cliente | Para qué | Condición |
|---|---|---|
| Robots de almacén o limpieza | Menos ejecuciones de red neuronal y menos datos | Conservar el escáner de seguridad encendido |
| Fabricantes de cámaras y telémetros | Modo «avisa cuando caduque» | Que el sensor pueda dormir y despertar a tiempo |
| Drones de inspección | Menos replanificación en zonas abiertas | Que no aumente el tiempo de vuelo |
| Vehículos en vía pública | No lo ofrecería ahora | Falta tratar la intención, las señales y la identificación |

## Dónde no se puede
- Entre mucha gente o cerca de esquinas: el plazo se acerca a cero.
- Sin una velocidad máxima creíble de los objetos: no hay certificado.
- Con sensores que fallan (cristal, lluvia, negro mate): N estaría mal construido y la garantía no valdría.
- Cuando el aparato gasta igual encendido que mirando: menos lecturas no bajan el consumo.
