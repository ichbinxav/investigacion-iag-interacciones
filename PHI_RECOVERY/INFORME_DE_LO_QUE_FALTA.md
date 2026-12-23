# Qué falta por recuperar de PHI

> Estado a 23‑12‑2026, **antes** de poder abrir la conversación con tu cuenta.

## En una línea

No tengo el programa original de **ninguna** de las 153 iteraciones de PHI. Tengo los 23 programas de IAG‑Q y el resumen de PHI del documento.

## Chat

| Tramo | Respuestas de ChatGPT | Tus mensajes |
|---|---|---|
| IAG‑Q01 a Q26 | sí | sí |
| IAG‑Q27 a Q98 | **faltan** | sí, sin separar por experimento |
| PHI‑01 a 149 | **faltan**; hay un resumen de una línea | sí, sin separar por experimento |
| PHI‑150 a 153 y el final | sí | sí |

El texto pegado no trae ningún bloque de programa en Python: solo los nombres de los archivos.

## Resumen iteración a iteración

La historia que pegaste el 23‑12 da una línea por cada PHI del 22 al 153. Es un **resumen** hecho por ChatGPT, no las respuestas originales. Está en `INDICE_PHI_001-153.csv`, junto al estado de cada una.

**Muchas de las 153 no son programas.** La propia historia dice que muchas eran ideas, demostraciones o propuestas. De las 132 que describe una a una, solo 44 traen alguna cifra propia.

## Programas

| Bloque | Estado |
|---|---|
| IAG‑Q01 a Q30 | 23 archivos. Q20 no es un programa aparte: es la prueba de cambios que va dentro de Q19. Q14 necesita tener a Q13 en la misma carpeta |
| **IAG‑Q28** | **falta**, y existió: el chat nombra `iag_q28.py`. Según la historia, buscaba una «métrica cuadrática oculta» |
| IAG‑Q31 a Q98 | seguramente no hay programas que recuperar: la historia los describe como ideas y una fórmula |
| PHI‑01 a 153 | faltan todos los originales |

## PHI, tramo a tramo

«Programa» es código **nuestro** hecho en esta revisión; ninguno es el original. Está en `codigo_python/reconstruido_en_esta_revision/`. El documento da las cifras por bloques, así que cuento bloques y no iteraciones.

- **Cifra o fórmula principal reproducida:** 7 bloques
- **Compatible, no idéntico:** 19 bloques
- **No se puede comprobar:** 13 bloques
- **Propuesta o sin cifras:** 5 bloques

| PHI | Estado | Cifra del documento | Programa |
|---|---|---|---|
| 01–02 | Propuesta o sin cifras | — | — |
| 03 | No se puede comprobar | 6.360 / 8.007 / 28.259 consultas | — |
| 04–10 | Propuesta o sin cifras | — | — |
| 11–20 | Cifra o fórmula principal reproducida | 930 estados, 2.790 y 5.580 expansiones (el 34,11 % y el 104,38 % solo son compatibles) | `busqueda_circuitos/a1_mapa930.py` |
| 21 | Cifra o fórmula principal reproducida | 1.396.119 y 26.058 evaluaciones | `busqueda_circuitos/a8_confirma21.py` |
| 22–26 | Cifra o fórmula principal reproducida | fórmula 2^(n−r); no hay más cifras | `busqueda_circuitos/e2_restricciones.py` |
| 27–33 | Propuesta o sin cifras | — | — |
| 34–35 | Compatible, no idéntico | 200/200 recurrencias: el método funciona | `memoria_economia/07_recurrencias.py` |
| 36 | Compatible, no idéntico | 120/120 leyes | `dinamica/10_varios.py` |
| 37–40 | Propuesta o sin cifras | — | — |
| 41–42 | Compatible, no idéntico | 1.347 a 903 instrucciones; 2.790 y 5.580 sí salen exactas | `busqueda_circuitos/a1_mapa930.py` |
| 43–48 | Propuesta o sin cifras | — | — |
| 49–50 | Compatible, no idéntico | 19.188, 38.376 y 25.584 cuadran como 3, 6 y 4 veces 6.396 | `busqueda_circuitos/a7_tres_modulos.py` |
| 51–52 | No se puede comprobar | −46,86 % de operaciones, −6,80 % de tiempo | `memoria_economia/14_programas_afines.py` |
| 53–55 | No se puede comprobar | 11.006 frente a 70.058 | `memoria_economia/04_orbitas.py` |
| 56–58 | Compatible, no idéntico | 30.903 frente a 30.300 | `matematicas/a_certificados.py` |
| 59–64 | Cifra o fórmula principal reproducida | 2.548 composiciones y coordenadas (las 7.873 firmas, no) | `memoria_economia/13_algebra_y_macros.py` |
| 65–67 | No se puede comprobar | 1.119 a 556 | `memoria_economia/13_algebra_y_macros.py` |
| 68–70 | No se puede comprobar | 29.672 a 71.744 (+141,79 %) | `memoria_economia/13_algebra_y_macros.py` |
| 71–73 | Compatible, no idéntico | protección 4:1, +24,75 % | `matematicas/f_economia.py` |
| 74–76 | No se puede comprobar | 78.408 / 97.977 / 86.289 | `matematicas/f_economia.py` |
| 77–78 | Compatible, no idéntico | 111,28 / 60,39 / 58,64 ms | `memoria_economia/11_caches.py` |
| 79–81 | Compatible, no idéntico | 322.093 frente a 369.695 | `memoria_economia/12_criterios_cache.py` |
| 82–84 | Compatible, no idéntico | 4.167.467 a 3.217.644 | `memoria_economia/10_descarte_criterios.py` |
| 85–87 | Compatible, no idéntico | 1.024.000 a 2.008 consultas; sumas acumuladas | `memoria_economia/08_politicas.py` |
| 88–91 | No se puede comprobar | 1.015.333 actualizaciones | — |
| 92–94 | No se puede comprobar | 400 / 249 / 221 consultas | `memoria_economia/09_certificado.py` |
| 95–98 | Cifra o fórmula principal reproducida | 812, 579, 241.920 y 330.504 | `busqueda_circuitos/b1_gauss.py y b4_semilla_bidir.py` |
| 99–101 | Cifra o fórmula principal reproducida | 128.904 y 40.824 transiciones | `busqueda_circuitos/b3_coincidencia.py` |
| 102–103 | No se puede comprobar | 28.800 a 3.330 (los 9.300 estados sí salen) | `busqueda_circuitos/c3_cinco_bits.py` |
| 104–107 | No se puede comprobar | 155 cotas mejoradas de 600 | `busqueda_circuitos/b6_cotas.py` |
| 108–110 | Cifra o fórmula principal reproducida | mapa de 52.277 estados (las 40 distancias, no) | `busqueda_circuitos/c1_esferas.py` |
| 111–113 | No se puede comprobar | 826.836 a 129.348 | `busqueda_circuitos/e1_reversibles.py` |
| 114–118 | Compatible, no idéntico | 2.709.030 a 3.234; 1.656.608 a 5.808 | `memoria_economia/05_potencias.py` |
| 119–120 | Compatible, no idéntico | 186.065 a 172.831 | `memoria_economia/05_potencias.py` |
| 121–123 | Compatible, no idéntico | fórmulas correctas; el coste no se puede comprobar | `dinamica/02_discreto.py` |
| 124–126 | Compatible, no idéntico | 761 leyes, 435 frente a 3.020 (salen 436 y 3.081) | `matematicas/b_leyes761.py` |
| 127–129 | Compatible, no idéntico | 60/60 leyes | `dinamica/02_discreto.py` |
| 130–132 | No se puede comprobar | 4.994 consultas | `dinamica/03_automatas.py` |
| 133–135 | No se puede comprobar | 14/36 frente a 12/36 | `refutar_2/r6_varios.py` |
| 136–138 | Compatible, no idéntico | error 0,0569 % | `dinamica/04_henon_campo.py` |
| 139–145 | Compatible, no idéntico | Hénon, campo y el 0,349247; el 409 frente a 599 no se puede comprobar | `dinamica/04_henon_campo.py y reconstruido/phi140_146.py` |
| 146–149 | Compatible, no idéntico | 1.440 conexiones (salen las 1.440, sin falsas) | `reconstruido/phi140_146.py` |
| 150–153 | Compatible, no idéntico | 19/30 estructuras (salen 74 de 100), avisos 30/30 | `reconstruido/phi150_153.py` |

## Ojo con los temas de IAG‑Q en la historia

La historia agrupa Q01 a Q25 por temas «aproximados», y varios **no** son lo que hacen los programas:

| | La historia dice | El programa hace |
|---|---|---|
| Q07 a Q12 | álgebra y reducción de observaciones | física cuántica: Hamiltonianos, tiempo de medida, estado GHZ y circuito de Bell |
| Q16 a Q20 | sistemas cuánticos y correlaciones | operación mayoría, 14 clases de funciones equivalentes y reutilizar leyes |
| Q21 y Q22 | circuitos, equivalencias e invariantes | memoria de leyes con comprobación |
| Q23 a Q25 | circuitos, equivalencias e invariantes | elegir entre tres familias de leyes módulo 17 y rechazar las ajenas |

Vale el programa, no la historia.

## Cómo se completa

1. Entrar en ChatGPT con la cuenta que tiene este chat y copiar la conversación entera.
2. Si los archivos ya no se pueden descargar, buscar el código dentro de los mensajes.
3. Lo que no aparezca se queda como «falta». No se rellena con código inventado.
