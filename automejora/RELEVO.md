# Relevo de la Inventora (23-12-2026, 13:10)

Parado a mano y limpio porque se va a apagar el Mac. No hay archivos a medias.

## Hasta dónde llegó
- **Vidas de práctica v4:** las 18 completas (6 vidas × inventora, memoria, compresor; 100 mundos cada una). Están en `maquina/practica/v4/vida_*.jsonl`, con sus puntos de control `maq_*.pkl`.
- **Examen de práctica v4:** 63 trozos hechos de unos 450 (`maquina/practica/v4/ex_*.jsonl`). Cada trozo se escribe entero o no se escribe. **No he leído ningún resultado del examen.**
- Código exacto de la tanda: `maquina/practica/v4/codigo/` (con huellas). El motor no se ha tocado desde que empezó.

## Para reanudar (se salta lo hecho)
Desde `automejora/maquina`:

```bash
nohup practica/v4/sigue.sh > practica/v4/sigue.log 2>&1 &
```

```bash
nohup util/freno.sh >> practica/v4/freno.log 2>&1 &
```

La primera pasa lo que falta del examen con 8 procesos (bajar el 8 de `sigue.sh` si el Mac va justo). La segunda pausa esos procesos si la batería baja al 3 % o el disco a 900 MB.

## Lo que falta después
1. **Arreglar `util/resumen.py` antes de leer nada.** La auditoría encontró tres fallos: se rompe con 12 vidas o más, descarta mundos que no tengan todas las máquinas y cuenta mal los errores del rival (`../auditoria/04/INFORME.md`).
2. Leer el examen: Inventora frente a Nueva, Memoria, Compresor, Inventora de otra vida y Referencia, en cerca, cadena, índice y decide. Publicar también el coste total, no solo observaciones.
3. Solo si hay ventaja clara con rivales reforzados: preparar la prueba congelada de `REGLAS.md`.

## Lo que ya se sabe (de las vidas, no del examen; cifras de la auditoría)
- La Inventora gasta un 13,6 % menos de observaciones que la Memoria [9,1 a 18,0] y un 6,5 % menos que el Compresor [2,1 a 10,7].
- Contando el cálculo a 0,02 s por observación sale más cara: 7,6 % y 17,6 % más.
- Dos mundos de la vida 5 de la Inventora pasaron el tope de 30 s.
- Qué pusimos nosotros y qué crea ella: `maquina/LEEME.md`.
