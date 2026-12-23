# Correcciones posteriores al examen (23-12-2026)

`ENMIENDA.md` y `CRITERIO_PREVIO.md` no se tocan, porque están congelados. Esto los corrige. Informe completo: [revision/auditor.json](revision/auditor.json).

1. **Es falsa la última frase de la enmienda**, «en desarrollo […] el núcleo ganó o empató con el mejor rival sencillo en todas». En documentos, semilla 0, pierde: 996 frente a 763 de *enlace con umbral* (1,305 [1,262; 1,350]). No repetí esa semilla después de añadir los rivales por enlace, así que la señal de que documentos perdería estaba disponible antes del examen.
2. **El criterio 5 no se cumple en votos.** Tras pasar a casos difíciles los fallos suben al 3,44 % (promesa: 1 %) y el aviso no salta en 5.000 casos (mediana). Causas: apuestas demasiado grandes y un capital que se agota en el tramo bueno y nunca se reinicia. En documentos sí avisa (mediana 427 casos). Falsas alarmas: 0 de 40 y 1 de 40.
3. **La auditoría no es gratis.** En votos sube el coste un 70 %: el ahorro real baja del 93,4 % a cerca del 88,8 % (deducido). En documentos sube un 2,1 %, sin contar que auditar pediría a alguien que anotase la evidencia.
4. **Defectos del núcleo sin efecto en las cifras actuales, pendientes de arreglo:** `cota` se desborda con muchos casos y pierde el margen (n·p por encima de unos 745); con `exacto=True` se ignora `puede_parar`; las raíces sin acciones conservan una celda antigua.
5. La idf de documentos usa también los textos del examen. Con idf solo de desarrollo: 1,132 frente al rival, en vez de 1,123.

Repartos al azar parados a las 10:19 por la batería: selector 40 de 40, documentos 19 de 40, votos 0 de 20.
