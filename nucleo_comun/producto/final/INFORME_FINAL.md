# Mínima información con certificado: hasta dónde se puede llegar (23-12-2026)

## 1. La respuesta

**Sí te explicas, y la idea tiene sentido.** Pero lo que puede ser igual para todos es el **certificado**, no el ahorro.

- **«Con esto basta»** se puede ofrecer en casi cualquier sistema digital, si antes se fija la pregunta. Es exacto cuando se conocen las reglas del sistema, y con un riesgo pactado cuando solo hay ejemplos.
- **«Con menos no se puede»** solo sale en algunos casos: reglas conocidas, una lista cerrada de situaciones o un ruido conocido. Siempre se refiere a unas lecturas concretas, no a «la mínima información del universo».
- **Ahorrar el 50 % en el 60-70 % de los sistemas no está demostrado.** En ninguno de los 20 sectores del mapa tenemos un 50 % del coste total frente a un buen rival. Tampoco hemos medido ningún ahorro de energía o dinero.
- **No hay matemática nueva acreditada.** Casi todas las piezas son conocidas. Lo que podría ser propio es juntarlas en un certificado que el cliente compruebe sin fiarse de nosotros. Que alguien pague por eso es una CONJETURA: no se ha preguntado a ningún cliente.

**Recomendación:** no construir todavía un producto para todos. Empezar por empresas que evalúan versiones de IA, y comprobar primero si pagarían.

### Tus dos dudas de partida
Las dos son correctas.

1. **La mitad de cálculos no es la mitad de energía.** Ahorro total = φ·s − h. φ es la parte del gasto que podemos tocar, s lo que recortamos de ella y h lo que gasta el propio método. Si solo podemos tocar el 40 % del gasto, llegar al 50 % es imposible, aunque ese 40 % desapareciera. [DEMOSTRADO, si el resto del gasto no cambia. Lo que se pueda apagar gracias a leer menos cuenta dentro de φ]
2. **Leer menos no quita trabajo físico.** En calefacción, a igual temperatura hace falta el mismo calor, se lea lo que se lea. [DEMOSTRADO en un modelo sencillo de una zona] Ahí el ahorro viene de controlar mejor, y eso es otro producto.

**Cuándo sí se puede llegar al 50 %:** cuando casi todo el gasto se paga por unidad (caso evaluado, ensayo, dato enviado), sobra mucho y el cliente aún no usa un buen método. También juntando ahorros que quiten cosas distintas: tres del 21 % dejan el gasto que tocan en la mitad. Si quitan lo mismo, no se acumulan. [DEMOSTRADO como cuenta; que un cliente real lo cumpla está sin medir]

## 2. Qué vale en general y qué depende de cada sistema

**En general:**

| Resultado | Condición | Certeza |
|---|---|---|
| Basta cuando hay una respuesta válida para todas las situaciones que encajan con lo leído | Conocer qué situaciones son posibles | DEMOSTRADO |
| 299 casos seguidos sin fallos acreditan un riesgo de hasta el 1 %, con un 95 % de confianza | Regla fijada antes; casos independientes y parecidos a los futuros | DEMOSTRADO y CONOCIDO |
| Si todo debe salir bien, con 298 no llega | Sin nada que relacione este aparato con otros ya probados | DEMOSTRADO y CONOCIDO |
| Para probar «con menos no» hacen falta **gemelos**: dos casos iguales en lo leído que exigen respuestas distintas | Respuesta única y sin error | DEMOSTRADO |
| Hay problemas donde ahorrar es casi imposible: con riesgo del 1 %, un 1-2 % en totales exactos | Datos impredecibles | DEMOSTRADO |

**Depende de cada sistema:** qué pregunta importa, qué error se acepta, cuánto cuesta cada lectura, cómo de rápido puede cambiar lo que se mide y cuánto se paga de verdad.

**Donde no se puede llegar:**
- **Preguntas futuras sin definir.** Hay que guardarlo todo, comprimido sin pérdida. [DEMOSTRADO]
- **Mínimo sacado solo de ejemplos** cuando las lecturas nunca se repiten, como en fotos detalladas. [DEMOSTRADO; un árbitro reparó un hueco de la prueba]
- **Mínimo de un modelo de IA suelto.** No existe si no se fija una familia de modelos posibles. [DEMOSTRADO]
- **Hipótesis falsas.** Si el sensor miente o el entorno cambia, la garantía cae. En una prueba simulada, 425 de 570 avisos llegaron tarde. [MEDIDO]
- **«Es la verdad».** Solo se certifica que coincide con una referencia. Si la referencia se equivoca, el certificado también.

## 3. Sistema por sistema

«Ahorro» es frente a un **buen rival**, con las correcciones de los árbitros. Casi todo son pruebas pequeñas o simuladas. **Ninguna cifra es de dinero, y solo la batería se ha estimado como energía.**

| Sistema | Qué sobra | ¿«Basta»? | ¿«Con menos no»? | Ahorro defendible | Certeza |
|---|---|---|---|---|---|
| **Sensor con alarma** | Lecturas lejos del umbral | Exacto, si se sabe a qué velocidad puede cambiar | Exacto en lecturas, con sensor exacto | Lecturas: 13 % si el aviso debe llegar en 10 s, 1 % si en 5 min; algo menos en la versión para chip. Batería: como mucho 1,9 % | MEDIDO en simulación; batería DEDUCIDA |
| **Vigilancia de máquinas** | Medidas cuando está sana | Exacto, si se sabe cómo empeora | Exacto, con sensor exacto | Lecturas: 4-9 % con aviso en 1 h | MEDIDO en simulación |
| **Climatización** | Lecturas que no cambian la orden | Exacto con límites físicos ciertos | Exacto sin ruido ni tolerancia; con ruido, no | Lecturas: 4-12 %. Energía por leer menos: 0 | MEDIDO en simulación; el 0, DEMOSTRADO en un modelo |
| **Luces** | Lecturas de luz y avisos repetidos | Sí en el peor caso; no en el método que ahorró | En algunos casos | Lecturas de luz: 26-31 % (podría ser solo 17 % en la franja estrecha), sin garantía ni comparación con un chip que vigila solo. En mensajes, perdemos | MEDIDO en simulación |
| **Cámaras** | Píxeles, para «¿ha aparecido algo?» | Exacto sin ruido, con tamaño mínimo pactado | Exacto en ese caso | Ninguno: leemos 16 veces más. A cambio, el rival corregido falla el 63 % si se juntan zonas claras y oscuras | MEDIDO en simulación |
| **Robots** | Miradas con el camino libre | Exacto, con velocidad máxima conocida | Necesita la corrección del árbitro | No demostrado: el 61 % menos de barridos es frente a un rival tosco | MEDIDO, medio examen |
| **Antenas** | Direcciones medidas | Exacto, si se conoce la energía total | Exacto con esa información | Medidas: 23-41 % con riesgo del 1 % | MEDIDO en canales simulados |
| **Telemetría de servidores** | Detalle que ninguna alarma usa | Exacto para alarmas ya fijadas | Exacto en número de mensajes distintos | No demostrado: la prueba no se ejecutó | Sin medir |
| **Almacenamiento** | Revisiones repetidas | Exacto, solo para «hoy» | Exacto en fragmentos | Lecturas: 4-6 % frente a discos revisados por separado | DEDUCIDO |
| **Bases de datos** | Bloques que no cambian el resultado | Exacto en «¿la suma pasa de X?» | Exacto con esos resúmenes | Lecturas: 1,4 % | MEDIDO en datos sintéticos |
| **Buscadores** | Distancias completas | Exacto por consulta | Solo para un orden de lectura | Entre 12 % menos y el triple de bytes, según los datos | MEDIDO |
| **Pruebas de software** | Pruebas cuyas entradas no cambiaron | Exacto si la prueba es determinista | Exacto si no se analiza el código | Ninguno propio (0,06 %). El método conocido ya ahorra | MEDIDO, 60 pruebas pequeñas |
| **Laboratorio** | Ensayos negativos uno a uno | Exacto si el ensayo no falla | Suelo demostrado | Ensayos: 23-27 % con 1-5 % de positivos. Método de 1959; no apto aún para pacientes | Cálculo y simulación |
| **IA en el móvil** | Pesos de la última capa | Con riesgo; el «riesgo cero» no está probado | Solo con información muy limitada | 0 % frente al mejor rival | MEDIDO en un modelo |
| **IA que vota varias respuestas** | Respuestas cuando ya hay ganadora | Exacto o con riesgo | Exacto con ganadora única | 0 % frente al rival bien calibrado | Simulación |
| **Descartar modelos candidatos** | Casos cuando ya no puede ganar | Exacto | Exacto en fallos necesarios | Evaluaciones: 53 % en un escenario y 1,6 % en otro | MEDIDO, 30 modelos pequeños |
| **Aceptar una versión de IA** | Casos cuando ya está claro | Con riesgo del 5 % por lado | En media, no en cada caso | Casos: 11-23 % frente a 5 revisiones intermedias; 0 % frente a Wald (1945), que es el método usado | Cálculo exacto en problemas teóricos |
| **Entrenar IA** | Épocas | No, sin suponer cómo son las curvas | No | Perdemos: 69 % de las épocas frente a 65 % | MEDIDO |

**Sin estudiar:** motores, bombas y refrigeración de centros de datos. Las carpetas con esos nombres contienen iluminación y telemetría. Los sensores de gas o CO₂, caros de leer, parecen más prometedores que los de temperatura, pero es CONJETURA.

## 4. Ideas matemáticas

**Han sobrevivido, dentro de sus hipótesis**
- **Caducidad:** cada lectura vale hasta que la física permita que cambie la respuesta. Sirve para sensores y máquinas.
- **Gemelos:** la forma de probar que falta información. Si no se puede calcular el mínimo exacto, se entrega una horquilla: «bastan U, hacen falta al menos L».
- **Filtro de imposibles:** dice pronto dónde no hay ahorro. Es de lo más sólido.
- **Tope de gasto:** probar un atajo sin gastar en total más de un pequeño porcentaje sobre lo habitual, si los costes se conocen y comprobar es exacto.
- **Solapes:** cuándo dos ahorros se suman, se multiplican o se anulan.
- **Ventanas:** la «regla de la derecha», de la línea anterior, tiene el menor desperdicio posible en el peor caso entre métodos que nunca fallan. Falta revisión externa.

**Han caído o se han recortado**
- «Todos los vectores soporte de una SVM son imprescindibles»: falso, hay contraejemplo.
- «El rival de vídeo falla siempre»: estaba mal ajustado. Corregido, no falló en 700 objetos aislados.
- «30 % menos lecturas en máquinas»: baja al 4-9 % con un rival mejor.
- «Con mayoría nunca se ahorra la mitad en cuadrículas»: falso sin condiciones sobre los tamaños.
- «Con azar no hay tope de gasto seguro»: falso.
- «Ahorrar la mitad al recalcular exige pocos cambios»: falso. Se midió un 54 % con el 30 % de filas cambiadas.
- «Los dos verificadores siempre coinciden»: falso. Uno rechaza `1.0` donde el otro lo acepta.
- El auditor de «recorte máximo posible» en grupos de sensores: es correcto, pero dice muy poco justo donde más se ahorra.

**Ya eran conocidas:** parar a tiempo (Wald, 1945), mezclar muestras (1959), la regla de los 299 casos, elegir qué medir con pares en conflicto, guardar resultados y rehacer solo lo cambiado, y leer primero los bits importantes. **Dos patentes deben verse con un especialista:** una de Omron sobre cuándo volver a medir y otra de IBM sobre cortar cálculos en circuitos. Ambas figuran como activas.

## 5. El producto

| Común a todos | En cada adaptador |
|---|---|
| **Contrato:** pregunta, error aceptado e hipótesis firmadas | Qué pregunta hace ese cliente |
| **Filtro previo:** «aquí hay ahorro», «aquí no» o «no se sabe» | Qué se puede leer y cuánto cuesta |
| **Certificado:** «basta» y, si existe, el suelo «con menos no» | Límites físicos, ruido o ejemplos |
| **Verificador** pequeño que ejecuta el cliente | La regla para parar |
| **Vigilancia:** revisar una muestra y volver al método completo si falla | Integración con el chip, servidor o programa |
| **Cuenta neta:** descuenta certificado y vigilancia | La factura real |

**Qué hay hoy**
- Un prototipo de certificado para sumas con umbral, con dos verificadores. Hay que unificar cómo se escriben los números.
- Una tabla de decisión de 480 bytes, compilada para un chip pequeño y no probada en placa.
- Un núcleo común que se conecta a varias aplicaciones, pero **no supera en general a reglas sencillas**, y su aviso de cambios falló en votos. Hay arreglos propuestos, sin confirmar con datos nuevos.

**Tres límites comerciales**
- El certificado puede costar más que lo ahorrado: en imágenes diminutas ocupó 512 bytes frente a 64 de la imagen.
- El certificado con riesgo no se traslada sin más de un aparato a otro.
- A fabricantes de sensores, luces y cámaras hoy solo se les puede ofrecer **garantía**, no un gran ahorro.

## 6. Por qué cliente empezar

**Empresas que prueban a menudo versiones de IA y pagan por cada caso evaluado.** Pregunta: «¿puede salir esta versión?».

- **A favor:** todo es digital, cada caso evitado se cuenta y el suelo teórico se puede calcular. El mismo cliente podría usar el descarte de candidatos.
- **En contra:** la técnica es pública y ya hay competencia, como [CELEUS](https://arxiv.org/abs/2606.20820). El 50 % frente a un buen método es imposible en los tres problemas calculados. Si el cliente ya usa Wald, no ahorra nada.
- **Solidez de la elección:** baja. Las notas las puso una sola persona, y este sector queda primero solo en el 37 % de los sorteos.

**Segundo:** telemetría, solo para alarmas ya definidas. Las grandes tecnológicas entrarían por estas dos puertas, pero son el cliente más difícil: muchas ya tienen equipo propio. La otra tanda propone preguntar también a operadores de **agua de consumo**, por sus análisis pagados uno a uno. Es una segunda vía que conviene sondear, no una contradicción resuelta.

## 7. Las tres pruebas siguientes

Los umbrales son propuestas mías; hay que fijarlos antes de empezar.

1. **¿Alguien paga?** Hablar con 10 responsables de evaluación de IA y pedir una factura o un desglose de costes. Enseñar un certificado de ejemplo.
   - *Seguir:* al menos 3 aportan datos y aceptan un piloto pagado.
   - *Parar:* evaluar es menos del 5 % de su presupuesto, o ya paran a tiempo.
2. **¿Funciona con evaluaciones reales?** Repetir decisiones pasadas con historiales completos, sin gastar casos nuevos. Comparar con lo que hace hoy el cliente, con 5 revisiones intermedias, con Wald y con CELEUS.
   - *Seguir:* al menos un 20 % menos de coste que su método actual, con todo descontado y el riesgo cumplido. Hay que decir aparte cuánto se debe a métodos públicos.
   - *Parar:* un método gratuito da lo mismo y el cliente no valora el certificado.
3. **¿Es de verdad horizontal?** Usar el mismo contrato, formato y verificador en telemetría real con alarmas fijadas. Rivales: agrupar en origen y sumar en nodos intermedios. Otra persona escribe un segundo verificador.
   - *Seguir:* no se toca la parte común, los verificadores coinciden también con archivos mal escritos y bajan los datos facturados tras contar certificado y señal de vida.
   - *Parar:* hay que rehacer la parte común, o el certificado cuesta más que lo ahorrado.

Medir energía en una placa queda para cuando un fabricante lo pida: en los sensores estudiados el margen de batería es demasiado pequeño para empezar por ahí.

## 8. De dónde sale esto

Resume los trabajos de las carpetas vecinas y **nueve revisiones internas**; donde discrepan, mandan las revisiones. No he hecho cálculos nuevos ni repetido pruebas. Las revisiones no equivalen a una revisión externa.

- Sistemas: "[IA y bases de datos](../arbitro_pruebas_1/REVISION.md)", "[buscadores, vídeo, redes y almacenamiento](../arbitro_pruebas_2/REVISION.md)", "[sensores, clima, telemetría y luces](../arbitro_pruebas_3/REVISION.md)", "[máquinas, robots, software y laboratorio](../arbitro_pruebas_4/REVISION.md)", "[mapa, certificado y venta](../arbitro_pruebas_5/REVISION.md)", "[patrones, detector, recálculo y mezcla](../arbitro_pruebas_6/REVISION.md)".
- Ideas: "[1](../arbitro_ideas_1/REVISION.md)", "[2](../arbitro_ideas_2/REVISION.md)", "[3](../arbitro_ideas_3/REVISION.md)".
- Mapa de los 20 sectores: "[mapa](../mapa/INFORME.md)". Núcleo: "[resultado](../../RESULTADO.md)" y "[cierre](../../investigacion/nucleo_cierre/CIERRE.md)". Ventanas: "[demostración](../../../ventanas/DEMOSTRACION.md)". Agua: "[cierre](../../investigacion/producto_cierre/CIERRE.md)".
- La compresión de modelos (WeightLab) la cierra la otra tanda: "[cierre](../../investigacion/compresion_cierre/CIERRE.md)".
