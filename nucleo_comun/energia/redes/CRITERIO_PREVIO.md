# Criterio escrito antes de medir (23-12-2026)

Datos: sintéticos. 200 emplazamientos, 14 días, pasos de 5 min. Cada uno tiene 1 portadora de cobertura (siempre encendida) y 2 de capacidad, cada una con su propia radio.
Ajuste: días 1-7. Examen: días 8-14 (mismos emplazamientos). Tres semillas.
Vatios: ninguno medido. Potencia relativa con el modelo publicado de una radio 5G (arXiv 2209.11600).

Daño: intervalos en que la demanda supera el 90 % de la capacidad encendida, pero no el 90 % de la total (daño evitable). Tope medio: 0,1 %.
Todos los rivales incluyen el apagado de símbolos.

- Rival: umbral único encender/apagar para toda la red, 24 h, ajustado con el tope de daño.
- Propuesta: elegir cuántas portadoras hacen falta según la demanda total y un margen por emplazamiento, repartiendo un único presupuesto de daño (E + λ·daño).
- Control: el mismo margen para toda la red (separa el efecto de la regla y el del ajuste por emplazamiento).
- Cota: oráculo sin retraso y sin daño.

ÉXITO: en las tres semillas, la propuesta gasta al menos un 10 % menos de energía de radio que el rival en el examen, con daño medio ≤ 0,15 %. 
META DEL DUEÑO: 50 % menos que el rival; se comprueba también si el propio oráculo llega.
Menos lecturas: decidir cada 5, 15 y 60 min, reajustando el margen. Éxito si con 12 veces menos lecturas se conserva al menos el 90 % del ahorro respecto a no apagar portadoras, con daño ≤ 0,15 %.
Se guarda también el examen con demanda +20 % (sin reajustar), aunque se pierda.
