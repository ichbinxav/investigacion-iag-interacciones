# Reparto de bits en varias rondas

Escrito antes de medir nada en GPU, 22 de diciembre de 2026. Qwen2.5-0.5B-Instruct, archivo completo de unos 3 bits por peso.

**Pregunta:** ¿repetir medir e intercambiar mejora el reparto «sencillo» de una ronda, y mejora a decidirlo todo en una sola pasada?

## Qué cambia y qué no

- **Grupos:** la atención y la red interna de cada bloque, 48 en total. Un paso sube o baja un bit a todas sus teselas, entre 2 y 6 bits.
- **Vocabulario fijo**, con las anchuras de la partida.
- **Tope de bytes:** los del reparto sencillo, 185.236.167. Cuentan escalas, índices y cabeceras. Ningún brazo puede pasarlo, salvo la partida, que ocupa 185.250.503.
- Cada tesela se codifica siempre desde el peso original.

## Textos, sin solape (ninguna secuencia de 24 tokens en común)

| Uso | Ventanas de 256 | Origen |
|---|---|---|
| Escalas del códec | 12 de 128 | principio de `cal` |
| Calibración: elegir cambios | 64 | primera mitad de `cal` |
| Validación: aceptar y parar | 256 | segunda mitad de `cal` |
| Examen: una vez, al final | 512 | `dev`, ventanas 152 a 663 |

`test` no se toca. Las 152 primeras de `dev` ya están gastadas: solo sirven para comprobar que este código repite 43,32 y 38,89.

## Rondas

1. Desde el reparto sencillo, medir en calibración +1 y −1 de cada grupo.
2. Elegir los cambios con una mochila exacta: menor suma de efectos sin pasar del tope. Dos versiones: con el efecto medido y con el efecto más un error típico, que evita cambios debidos al ruido. Se miden enteras y se queda la mejor en calibración.
3. Medir el nuevo reparto en validación contra el anterior. Se acepta si el intervalo del 95 % excluye el cero.
4. Volver a medir los grupos cambiados y los de los bloques contiguos. Cada dos rondas, además, 8 grupos al azar de los demás, para ver si las medidas viejas siguen valiendo.
5. Si una ronda no se acepta y había medidas viejas, se mide todo otra vez y se intenta una vez más. Si tampoco se acepta, se para. Tope: 8 rondas.

## Controles de una sola pasada, desde la partida y con las mismas ventanas

- **Una ronda nueva:** solo ±1 bit. Separa el efecto de tener más ventanas del efecto de las rondas.
- **Una pasada extrapolada:** hasta −2 y +3 bits por grupo, usando solo las medidas de ±1 y suponiendo que cada bit divide el error entre 4. En las redes internas, como mucho +2.
- **Una pasada medida:** lo mismo, pero con cada nivel medido.

El **control principal** es el de menor perplejidad en validación. Se fija antes de abrir el examen.

## Criterio de éxito, en el examen

- **Las rondas mejoran** si el reparto final baja la pérdida frente al sencillo y el intervalo del 95 % excluye el cero.
- **Las rondas aportan** solo si además mejoran al control principal con el intervalo excluyendo el cero. Si no, basta una pasada.

Lo demás es descriptivo. Intervalos emparejados por ventana, 20.000 réplicas, semilla 7, sin corregir por comparaciones múltiples.

## Si queda tiempo

La misma búsqueda por tensor (168 grupos), desde el reparto sencillo. Se hace antes del examen, que se abre una sola vez para todos los brazos. Si no se ejecuta, se dirá.

## Ejecución

Un proceso, menos de 1,5 GB de memoria y trabajos de GPU de menos de 15 minutos, reanudables desde disco. Pesos en bf16, como el ensayo anterior, pero evaluados de 4 en 4 ventanas. Los logits se calculan por franjas del vocabulario para no pasar de memoria (corrección hecha tras un primer intento que paró por memoria; ese intento llegó a medir solo la partida en las ventanas ya gastadas, 43,3172, y esa medida se apartó y se repite; otros dos intentos pararon igual, también en esta comprobación). Antes de seguir, el código tiene que repetir las perplejidades del ensayo anterior con menos de 0,1 de diferencia.

**Ajuste antes de medir:** el diseño inicial tenía 128 ventanas de calibración y +3 bits también en las redes internas. Se redujo porque la cola de GPU daba un turno cada 30 a 100 minutos. No se había medido nada en calibración, validación ni examen.

## Límites conocidos de antemano

Un modelo, un idioma y una fuente (WikiText-2). Pesos descomprimidos en memoria: los bytes salen del formato y no se escribe el archivo. Los intervalos no recogen la dependencia entre ventanas seguidas del mismo artículo.
