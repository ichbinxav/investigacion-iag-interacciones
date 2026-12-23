# Revisión final de `AUDITORIA_TOTAL.md`

23-12-2026. La he contrastado con los 39 informes, las 7 comprobaciones, `CONTRADICCIONES.md` y `HUECOS.md`. No he cambiado `AUDITORIA_TOTAL.md`: las correcciones están aquí para aplicarlas. «L» es la línea de ese archivo. «Ejecutado» es repetido hoy por mí; el resto es leído.

## Veredicto

**Se puede usar con las correcciones de abajo.** No he encontrado ninguna cifra mal copiada de los informes. Fallan un recuento incompleto, varias condiciones que no se dicen y defectos de PHI CORE que se quedaron fuera. No hay claves, correos, teléfonos ni nombres de personas. No falta ningún fallo que las comprobaciones dejaran como grave.

## 1. Lo que hay que corregir

| L | Dice | Debe decir | Prueba |
|---|---|---|---|
| 96 | 87 programas con carpeta temporal | **Al menos 94.** Faltan 7 de `vectores_05B` (3 `.py` y 4 `.sh`), con la misma carpeta borrada | Ejecutado: `grep -l private/tmp` en los `.py` y `.sh`. Hay más en `automejora` (4) y `agentes` (18), sin revisar si les afecta |
| 116 | «Con episodios largos», una ley cierta no llega a fiable con 100 observaciones | Eso pasa **con el largo que usa hoy el núcleo**, 12: 0 de 20, antes 20 de 20. Con 5 se recupera | `phi_core/pruebas/`, prueba `episodios`; `REVISION_NUCLEO.md`, punto 1; `nucleo.py`, `largo=12` |
| 9 | Nadie encontró fugas demostradas entre ajuste y examen | Añadir: salvo solapes pequeños que no cambian la conclusión. En `intercambios_05B`, un artículo de la elección está también en el examen (3 ventanas). En `compensacion_05B`, 6 de 854 ventanas comparten 13 fichas | 35, fallo 2; 32, tabla |
| 41 | Con un 80 % de detección sale el 62 %; con el 58 %, el 5 % | Añadir la condición: es con una tasa real del 0,2 %. Y el éxito pactado exige además detectar 48 de 60 controles: baja al **36 % y al 0 %** | Ejecutado: `piloto_exacto.py`. HUECOS da 37 % y 4 % por simulación; no se contradicen |
| 11, 56 | La Inventora gasta más en total | Añadir: a 0,02 s por observación. A 0,2 s gana a la Memoria, +10,4 % [5,7; 14,9], y con el Compresor no se distingue, +2,9 % [−1,8; 7,3] | Ejecutado: `v4total.py` |
| 19, 29 | `agente_conjunto` y `wl28_salida`, sin marca | Marcar «una sola mirada» el resultado principal: la comprobación 1 solo repitió 2 mundos del agente y la 5 no rehízo la KL de WL28 | comprobaciones 1 y 5 |
| 20 | El examen trata igual a todas las máquinas | Vale para preguntas, ruido y semillas. No para el reloj: corren en procesos sueltos y no alternadas, como piden las reglas | 04, fallo 4 |
| 35 | «Solo lo confirmado» | La sección incluye también cosas de una sola mirada, que sí van marcadas. Cambiar el título | L93 |
| 189 | No consta que faltara encargar las carpetas 39 a 46 | Se repartieron 40 partes (01 a 38, 47 y 48): esas carpetas no estaban encargadas | HUECOS, primera línea |

## 2. Lo que se quedó fuera

### PHI CORE: lo más importante

`phi_core` tiene una revisión propia, `phi_core/pruebas/REVISION_NUCLEO.md`, con cinco fallos graves. La auditoría solo recoge uno entero, el del lenguaje tramposo. Ejecutado hoy con el núcleo actual (`7ccc1ea8…`), siempre con **leyes de juguete**:

| Fallo | Resultado hoy | ¿Lo arregla `fia`? |
|---|---|---|
| Dos cambios seguidos en el mundo (`dos_piezas`) | Acierto **0,24**, y se declara fiable en 33 de 40. Con un solo cambio, 1,00 | No: 0,279, fiable en 4 de 40 |
| Una salida real constante tapa una ley perfecta (`mixtas`) | Acierto 0,61 y «no lo sé» 20 de 20, si la ley pone a la constante una desviación de 0,1, 0,001 o 0,00001 | No: igual |
| Cambio que toca una entrada de cada cinco (`expresable`) | Avisa 9 de 20 y sigue «fiable» 20 de 20 | Sin probar |
| Se fía de una ley falsa con pocos episodios | HUECOS: 15 de 15 con 60 observaciones y 3 de 15 con 120. Mi repetición no acabó en 38 s | Sí, según `REVISION_NUCLEO.md` |

- El primero es llamativo: el arreglo de la reparación **ya está puesto** y la revisión medía con él 0,720. Hoy sale 0,24. Una causa posible, sin comprobar, es que ahora no vigila con menos de 30 pasos de comprobación.
- Con `fia`, además, la máquina no llega a fiable en 0 de 40 casos con un solo cambio (210 observaciones; antes, 36 de 40). Es otro precio de la mejora 1.
- Con los lenguajes de verdad no está medido. Hay que hacerlo **antes de congelar**: añadirlo al paso 3 de la sección 4.

### Medios confirmados que no aparecen

- **IAG-Q:** los contadores de «0 errores» de Q17, Q18 y Q25 no pueden fallar, y «menos de 1 falsa de cada 500» no vale en general: en Q14 se escapa 1 de cada 56 (05, comprobación 1).
- **Núcleo común:** al reiniciar se olvida la alarma, y el criterio del 10 % castiga a quien cumple. Lo segundo hay que cambiarlo antes de congelar la versión 2 (24, comprobación 4).
- **Matriz de Interacciones:** «el máximo es 158» en CIFAR-10H es falso. La regla de LII da 157 con 5 rondas, 202 con 12 y 234 con 22 (16, comprobación 3).
- **XXXV:** el ahorro es del 7,3 %, no del 18,98 %, y sin una fuente queda en el 1,8 % (17, comprobación 3).
- **`AUDITORIA_WEIGHTLAB.md`, 19.5:** el error real es del 10,7 al 16,9 %, no del 6,2 % (37, comprobación 7).
- **WeightLab 22 en CODEX:** el barrido siguió pese a saltarse el umbral de parada, 1,52 y 5,82 frente a 1,5 (38, comprobación 7).
- **`e8_pythia`:** no dice que fuera del ajuste empeora, de 140,08 a 141,09 (14, comprobación 3).
- **Conversaciones:** la fuente de los ocho informes `conv_*` ya no existe; sus citas no se pueden comprobar (48, comprobación 7).
- **`phi/memoria_economia`, una sola mirada:** elegir por desacuerdo depende de una pista que dan los datos, y falta en la tabla una LRU de 440 entradas, que gana (HUECOS, 3).

## 3. Comprobado y bien

- **Ejecutado:** la tabla de v4 con seis vidas, los dos topes, la cuenta del piloto, la prueba del lenguaje tramposo con y sin `fia` (0,203 y 1,000) y la huella de `nucleo.py`: todo igual.
- **Rutas:** existen todos los archivos de mejoras citados.
- **Graves:** están todos los que las comprobaciones dejaron en grave, más el del piloto. Los demás se rebajaron con motivo escrito.
- **Datos sensibles:** búsqueda por patrones de claves, correos, teléfonos, DNI y cuentas en los `.md` de `auditoria/`, sin aciertos. Es una búsqueda simple: no prueba que no haya otros datos.
- **Proyectos excluidos:** no se citan ni se proponen trabajos sobre ellos.

## 4. Lo que no he mirado

- No he repetido las medidas de los informes, solo las de la lista anterior. Si un informe y su comprobación se equivocan igual, aquí no se ve.
- No he comprobado que los 9 ZIP de la limpieza de disco no tengan nada exclusivo. Conviene hacerlo antes de borrar.
- No he abierto `phi_core/universos`, OneDrive ni credenciales.
- `nucleo.py` sigue en obras: estas cifras valen para la huella indicada.

Repetir, desde RAIZ: `python -W ignore -I -B phi_core/pruebas/revision_nucleo.py dos_piezas` (o `mixtas`, `expresable`, `mentirosa`), con `ARREGLO=fia` delante para la segunda columna.
