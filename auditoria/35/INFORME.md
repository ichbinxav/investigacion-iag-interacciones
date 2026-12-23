# Auditoría 35: combinado_05B e intercambios_05B

**Veredicto.** Las cifras publicadas se sostienen: las recalculé desde los datos guardados y coinciden. Las huellas cuadran y no encontré fugas de texto. Hay un supuesto oculto importante: en el vocabulario, el paso de 3 a 2 bits no lo decide la frecuencia, sino el número de identificador. Eso explica casi todo el daño en palabras raras del chino. No he vuelto a ejecutar el modelo.

## Fallos

**Medios**

1. **El corte entre 3 y 2 bits no usa la frecuencia** (`combinado.py`, líneas 28 y 33-37). La calibración solo vio 35.858 de las 151.936 filas. Las 111.663 filas a 3 o 2 bits, y otras 4.415 a 4 bits, tienen frecuencia cero y se ordenan por identificador. El 99 % de las filas chinas no vistas queda a 2 bits, frente al 27 % de las latinas. En chino, el 3,41 % de las palabras del examen cae en esas filas y empeora 0,63 nats; las que caen a 3 bits no cambian (+0,003). El protocolo no lo dice; solo consta en un comentario del código.
2. **El examen de `intercambios_05B` son 10 artículos, no 128 textos independientes.** Uno aporta 54 ventanas. La elección se hizo con 3 artículos, y uno está también en el examen (3 ventanas). La conclusión aguanta: ver la tabla.

**Leves**

3. **La mejora baja fuera de la elección, y la sección 56 no lo dice.** La suma prevista era −0,138 nats y en el examen quedó en −0,108 (78 %). «Interacciones mínimas» se midió en las mismas 24 ventanas de la elección.
4. **`combinado_05B` no se puede repetir tal cual.** `corre.sh` apunta a una carpeta temporal que ya no existe. El códec de `lib/` se copió a las 12:43, después de la prueba (10:42-10:59), y su huella es posterior. No está demostrado que sea el usado.
5. **`SHA256SUMS` de `intercambios_05B` solo cubre el protocolo y el programa**, no las sondas de partida ni los resultados. `combinado_05B` selló después `resultados.jsonl`.
6. **Bajar bits a la atención no se probó** en ningún bloque. El protocolo lo declara.

## Comprobado

| Prueba | Publicado | Comprobado |
|---|---|---|
| Ambos frente a actual, examen | −20,98 % [−21,74; −20,24] | igual; agrupando documentos parecidos, [−21,78; −20,18] |
| Solapamiento | +0,99 % [0,70; 1,28] | igual |
| Sencillo frente a partida | −10,21 % [−11,22; −9,19] | por artículo, [−11,21; −8,34]; con un voto por artículo, −9,65 % [−11,45; −7,82]; mejoran 10 de 10 |
| Conjunto frente a sencillo | −0,21 % [−0,53; +0,11] | con un voto por artículo, [−0,57; +0,15]: sigue sin demostrarse que aporte |

- **Fugas:** ninguna página común entre examen y calibración, ni con WL27. El 0,5 % de las secuencias de 8 fichas del examen aparece en la calibración; ningún documento pasa del 10 %.
- **Bytes del códec:** de 2 a 6 bits, 128 filas reales se reconstruyen desde los bytes declarados con error menor que 1e-7. Prueba la copia de `lib/`.

## Mejoras

1. **Desempate por escritura** (`empates.py`). Usa los mismos bytes. Ordena las filas no vistas según la masa esperada de su escritura, estimada solo con la calibración.

| Palabras del texto en filas a 2 bits | Antes | Después |
|---|---:|---:|
| Chino, examen / noticias | 3,41 / 3,69 % | 0,27 / 0,21 % |
| Inglés, examen / noticias | 0,99 / 0,76 % | 1,87 / 1,67 % |
| Español, examen / noticias | 0,48 / 0,57 % | 0,74 / 1,03 % |
| Media, examen / noticias | 1,63 / 1,67 % | 0,96 / 0,97 % |

   **Es un cambio de reparto, no una mejora de calidad demostrada:** falta medir la perplejidad. Empeora inglés y español. Las escrituras no calibradas (árabe, coreano, cirílico...) y los trozos UTF-8 pasan enteros a 2 bits; necesitan una reserva mínima. La idea nació al ver el examen: hay que probarla con textos nuevos.

2. **Intervalos por artículo** (`articulos.py`), en la tabla de arriba.

3. **Probado y descartado: optimizar mejor la suma** (`reparto.py`). La programación dinámica mejora la suma de −0,1378 a −0,1457 dentro de la elección. Al elegir con 12 ventanas y juzgar con las otras 12, gana 0,0007 nats y solo en 32 de 60 repartos. Exigir más señal a cada sonda empeora. El método voraz basta.

## Para PHI CORE

- **Ayuda:** no tratar lo no visto como cero ni dejar que lo ordene el identificador; reservarle probabilidad por clase. Contar fuentes independientes, no ventanas. Descontar la ganancia vista al elegir.
- **No ayuda:** el códec y el reparto de bits comprimen un modelo; no aprenden leyes nuevas.

## Falta

- Medir la perplejidad del desempate, con reserva para escrituras no calibradas y textos nuevos.
- No he mirado los registros del ensayo b3-m15 ni recalculado los bytes totales desde el plan, que exige cargar el modelo. No he leído el núcleo de PHI CORE, solo su contrato.

Ejecutado: `repasa.py`, `articulos.py`, `reparto.py`, `empates.py`; las salidas están en los `.txt`.
