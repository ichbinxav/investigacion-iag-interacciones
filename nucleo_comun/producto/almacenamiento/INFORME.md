# Almacenamiento: qué hace falta leer para saber que una copia sirve

## Respuesta
- **Decisión real:** ¿se puede recuperar cada dato ahora?, ¿aguantaría m pérdidas más?, ¿cuánto puedo esperar a volver a mirar? Hoy se suele leer todo cada cierto tiempo.
- **Mínimo exacto:** si un dato está repartido en n fragmentos y bastan k, leer y verificar **k+m** prueba que se recupera aunque se pierdan m más. Con menos no se puede. DEMOSTRADO, suponiendo sumas de comprobación fiables y guardadas aparte.
- **Eso no es gratis:** los fragmentos no leídos se pueden estar estropeando. Leer k+m responde a «¿se recupera hoy?», no a «¿está todo sano?».
- **Ahorro con la misma protección:** repartir en el tiempo las lecturas de un mismo grupo, en vez de verificarlo entero de golpe. Con código 10+4 salen un 27 % menos de lecturas de verificación; con 3 copias, un 18 %. Es CALCULADO, para fallos raros (1 por mil fragmentos y periodo), independientes y descontando reparaciones. **La prueba simulada, con muchos más fallos, no alcanzó el éxito fijado en ninguno de sus 6 casos.**
- **No es matemática nueva:** el escalonado de revisiones es conocido en seguridad industrial. Y quien ya revisa cada disco por su cuenta tiene casi todo el beneficio: le quedaría un 4-6 %.
- **Dónde no hay nada que hacer:** una sola copia sin redundancia. Para afirmar con certeza que está intacta hay que leerla entera.
- **No demostrado:** ahorro de energía, de dinero o en un sistema real.

## 1. Preguntas distintas, mínimos distintos

| Pregunta | Basta con | ¿Con menos no? | Ya existe |
|---|---|---|---|
| ¿Esta copia única está intacta? | Leer todo y comparar huella | Cierto: el bloque sin leer puede ser el malo | Sí |
| ¿Se recupera el dato, con margen m? | k+m fragmentos buenos | Cierto, sin error (teorema 1) | Leer con código corrector, sí |
| ¿Lo prueba siempre algo de edad ≤ τ? | (k+m)/τ lecturas por unidad de tiempo | Cierto (teorema 2) | No lo he encontrado como informe de producto |
| ¿Hay al menos una fracción f dañada? (con riesgo δ) | ln(1/δ)/ln(1/(1−f)) bloques al azar | Casi: es el óptimo salvo redondeo y repeticiones (teorema 3) | Sí: auditoría remota |
| ¿Son iguales dos copias? | Comparar huellas (riesgo de colisión) | Sin riesgo haría falta mandar el dato entero en el peor caso | Sí |
| ¿Qué ha cambiado desde la última copia? | El registro de cambios del propio sistema | Hay que mandar los cambios | Sí: instantáneas incrementales |

Muestreo (DEDUCIDO de la fórmula): 459 lecturas detectan con 99 % un daño del 1 %, sea cual sea el tamaño. Si el archivo **entero** lleva un único código que resiste perder 4/14, bastan 14 lecturas para un 99 %, o 62 para un riesgo de 10⁻⁹. **Trampa:** en los sistemas corrientes el código va por grupos pequeños. Un solo grupo perdido entre millones es una pérdida, y el muestreo casi nunca lo ve.

## 2. Demostraciones
**Teorema 1 (mínimo exacto).** *Hipótesis:* n fragmentos; k cualesquiera reconstruyen y menos de k no; un fragmento verificado está bien; de los no leídos no se sabe nada. *Afirmación:* el certificado más pequeño sin error de «hay al menos k+m buenos» tiene k+m fragmentos.
1. Basta: k+m buenos quedan en k tras perder m.
2. Hace falta: con q < k+m buenos vistos, el mundo en que todos los no leídos están dañados da las mismas lecturas y tiene solo q buenos. Afirmarlo sería falso en ese mundo. ∎

Leyendo de uno en uno hasta juntar k+m se gastan k+m más los malos encontrados. Comprobado por fuerza bruta en (n,k,m) = (3,1,0), (3,1,1), (5,3,0) y (6,4,1).
Frente a leer los n, en 10+4 y m=0 son 28,6 % menos lecturas; en 3 copias, 66,7 % (m=0) o 33,3 % (m=1). **Responden a menos** que leerlo todo: no es un ahorro a igual protección.

**Teorema 2 (certificado siempre fresco).** *Afirmación:* para tener en todo instante k+m verificaciones buenas de edad ≤ τ hacen falta de media (k+m)/τ lecturas, y se alcanza.
1. Cada ventana de duración τ contiene al menos k+m lecturas distintas. Partiendo el tiempo en ventanas disjuntas sale la cota.
2. Leer en ronda, uno cada τ/(k+m), pone k+m fragmentos distintos en cada ventana (si no hay fallos). ∎

Consecuencia: si cada fragmento se lee cada T en ronda, siempre hay k+m con edad ≤ T(k+m)/n. La edad **no** prueba que sigan bien ahora; para eso hace falta una tasa de fallo supuesta.

**Teorema 3 (auditoría con riesgo).** Hay N bloques, t dañados. Leyendo q bloques distintos, ningún método, ni adaptativo, detecta siempre con probabilidad mayor que 1 − C(N−q,t)/C(N,t).
1. Se elige el conjunto dañado al azar uniforme. Mientras solo se ven bloques buenos, la siguiente elección no recibe información: fijado el azar interno, los q bloques son un conjunto fijo.
2. La probabilidad de que ninguno esté dañado es la de arriba. El peor caso no puede ir mejor que esa media.
3. Leer q al azar la alcanza para cualquier conjunto dañado. ∎

**Teorema 4 (verificar el grupo de golpe es lo peor).** *Hipótesis:* cada fragmento se verifica cada T; fallos independientes de tasa h, con hT→0; reparación inmediata al detectar; se pierde con r = n−k+1 dañados. Primer orden en h.
1. La tasa de pérdida es h^r · Σ_A Σ_{i∈A} media de ∏_{j∈A, j≠i} a_j, con A los conjuntos de r fragmentos y a_j la edad de la última verificación de j.
2. Cada a_j recorre [0,T] uniformemente. Por la desigualdad de Hölder, la media del producto de r−1 edades es ≤ T^{r−1}/r.
3. La igualdad se da cuando todas coinciden. Así que ningún escalonado es peor a primer orden. Con r=2 todos empatan, porque solo interviene una edad, de media T/2. ∎

Con fases al azar, la pérdida es r/2^{r−1} veces la de verificar juntos.
**Tope.** Por Jensen, la media del producto es ≥ (T/e)^{r−1}. Luego, a igual pérdida, ningún escalonado con un mismo periodo para todos ahorra más de 1 − r^{1/(r−1)}/e: 36 % si r=3, 45 % si r=5. Es una cota, no algo alcanzado. DEMOSTRADO solo en esa clase de calendarios.

## 3. Prueba
Rival: verificar el grupo entero cada T, escalonando entre grupos. Datos sintéticos. Criterio previo y enmienda en [CRITERIO.md](CRITERIO.md).

**Simulación con fallos muy exagerados (MEDIDO, 4 semillas de examen).** B = mismo periodo, repartido. D = reacciona leyendo el resto del grupo y usa un periodo más largo, elegido con otra semilla.

| Caso | Pérdidas B/A | Lecturas B/A | Pérdidas D/A | Lecturas D/A | ¿Éxito de D? |
|---|---|---|---|---|---|
| 4+1 | 0,97 | 1,11 | 0,97 | 1,11 | No |
| 3 copias | 0,68 | 1,09 | 0,90 | 0,99 | No |
| 4+2 | 0,72 | 1,19 | 0,94 | 1,04 | No |
| 10+4 | 0,31 | 1,58 | 0,75 | 1,21 | No |
| 10+4, 5 % de fragmentos malos (10 veces) | 0,34 | 1,60 | 0,66 | 1,22 | No |
| 10+4, golpes a la vez | 0,89 | 1,44 | 0,98 | 1,12 | No |

**0 de 6.** Baja la pérdida, pero con un 3-9 % de fragmentos rotos por periodo cada reparación obliga a leer otros, y eso se come el ahorro. En 10+4, D quedó en el periodo más largo que probé, así que no está del todo ajustado.

**Cálculo exacto para fallos más raros (CALCULADO, añadido después de ver lo anterior).** Lecturas totales con la **misma pérdida** que A, incluidas las k de cada reparación:

| Caso | 1 % de fallos por periodo | 0,1 % | 0,01 % |
|---|---|---|---|
| 4+1 | +4,0 % | +0,4 % | 0 % |
| 3 copias | −17,2 % | −18,2 % | −18,3 % |
| 4+2 | −11,5 % | −15,4 % | −15,8 % |
| 8+3 | −14,7 % | −22,3 % | −23,0 % |
| 17+3 | −4,2 % | −20,2 % | −21,8 % |
| 10+4 | −17,7 % | −27,0 % | −27,9 % |

Contraste: con las hipótesis del cálculo (sin reponer el grupo tras perderlo), otra simulación da B/A de 1,031, 0,724, 0,752 y 0,351; el cálculo, 1,024, 0,697, 0,757 y 0,344. Los cuatro caen dentro del margen del 95 %. En la primera tanda, que sí repone, B salió un 3-9 % mejor que el cálculo, y tres de cuatro casos quedaban fuera de margen.

**Rival más fuerte:** discos que se revisan por separado, con fases al azar. Frente a él, la ronda perfecta ahorra solo un 3,7 % en 10+4 y un 5,7 % en 3 copias (DEDUCIDO, primer orden).

## 4. Qué se hace ya
- La revisión escalonada **por zonas de un mismo disco** es de Oprea y Juels, 2010 (CONOCIDO, [artículo](https://khoury.northeastern.edu/home/alina/papers/DiskScrubbing.pdf), leído por pasajes). Aprovecha que los errores salen juntos. Es otra cosa y se puede sumar.
- Escalonar pruebas de componentes redundantes es práctica conocida en seguridad funcional (CONOCIDO, visto solo en el buscador: [61508 Association](https://61508.org/wp-content/uploads/2023/11/T6A044-Staggered-Proof-Testing-Coefficients-V1-e032024.pdf)). La idea del teorema 4 viene a ser esa.
- Baker y otros, 2006, relacionan pérdida y frecuencia de revisión; según el resumen automático de la página, no tratan el desfase entre copias ([artículo](https://ar5iv.labs.arxiv.org/html/cs/0508130)).
- Ceph: en su [diseño para códigos](https://docs.ceph.com/en/latest/dev/osd_internals/erasure_coding/ecbackend/), cada fragmento se comprueba con su propia suma. Por tanto no haría falta leerlos a la vez. Su revisión profunda viene por defecto semanal (visto solo en el buscador, [Red Hat](https://docs.redhat.com/en/documentation/Red_Hat_Ceph_Storage/4/html/configuration_guide/ceph-scrubbing-options_conf)). No he comprobado si hoy lee todos los fragmentos de un grupo a la vez.
- Auditoría remota por muestreo: Ateniese y otros ([artículo](https://web.njit.edu/~crix/publications/acm-tissec11a.pdf), visto solo en el buscador).

## 5. Adaptador, aparato y cliente
**Adaptador.** Recibe por fragmento: grupo, disco, fecha de la última verificación correcta y resultado. Devuelve qué leer ahora y un informe por grupo: «k+m verificados, el más antiguo de tal fecha». Las lecturas normales de usuarios, si comprueban la suma, también cuentan.
- No necesita el núcleo aprendido: la regla es exacta y corta. En los términos del contrato, cada acción es leer un fragmento y `puede_parar` es «ya hay k+m buenos». Ojo: «CORRECCIONES.md» dice que hoy el núcleo ignora `puede_parar` con `exacto=True`; hay que arreglarlo antes.
- **¿Cabe?** Sí en un servidor: una fecha de 8 bytes por fragmento, o una por zona de disco. En una cámara o sensor con una sola memoria no hay redundancia y no aporta nada.
- **Coste a vigilar:** elegir fragmento a fragmento rompe la lectura seguida del disco. Mejor desfasar discos enteros, que conserva casi todo el beneficio.

**Qué compraría el cliente** (CONJETURA, sin hablar con ninguno): un informe continuo de «tus copias se recuperan, con este margen y esta antigüedad», útil para auditorías y copias de seguridad, y un ajuste del calendario de revisión. El primero parece más vendible que el segundo. Clientes: quien opera Ceph o similar, copias de seguridad y archivos a largo plazo. Las grandes nubes seguramente ya lo tienen resuelto por dentro.

**Tamaño del premio** (DEDUCIDO, con cifras supuestas): un disco de 20 TB a 200 MB/s tarda unas 28 h en leerse, un 17 % de la semana. Un 27 % menos libera un 4,5 % del tiempo del disco. No es un 27 % de la energía: el disco sigue girando.

## 6. Límites y dudas abiertas
- Fallos simultáneos (firmware, corte de luz, borrado, cifrado malicioso): el escalonado apenas ayuda.
- Se supone que verificar no estropea y que se detecta todo daño. Bits correctos no garantizan que la aplicación arranque: la restauración de prueba sigue haciendo falta.
- No se modelan averías de disco entero ni el tiempo de reconstrucción. Con ellas quedan menos fallos ocultos por tolerar y el ahorro bajaría.
- Falta: probarlo con trazas reales y un clúster; saber qué sistemas revisan el grupo de golpe; el mejor calendario si los fragmentos tienen periodos distintos.

## Reproducir
[prueba.py](prueba.py) y [resto.py](resto.py) (0, 1, 2) → [resultados.jsonl](resultados.jsonl); [exacto.py](exacto.py) → [exacto.json](exacto.json); [contraste.py](contraste.py) → [contraste.json](contraste.json). Lanzar con `turno.sh`.
Dos avisos: cuatro ejecuciones superaron los 30 s pedidos (32, 56, 52 y 58 s). En `contraste.py` corregí después de ejecutarlo la escala de los totales esperados (28/30) y ajusté el JSON a mano; las razones B/A no cambian.
