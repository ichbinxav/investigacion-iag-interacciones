# Diario del agente conjunto
- El examen lo escribió un único ayudante aparte que no vio el agente ni los rivales. Quien construye el agente no ha abierto `examen/`; solo sabe que hay 12 familias ajenas, 25 mundos de cada una.
- Huella de `examen/CONGELADO_EXAMEN.sha256`: b219db39938084a548a060226261b06b2d83720b651fe7be5783dc6e359b0b00

## Antes de abrir el examen (23-12-2026)
- Grupos de práctica A, B, C y D escritos por quien construye el agente (`practica/practica.py`). A y B caben casi enteros en su vocabulario; C se escribió a propósito fuera de él y luego parte se incorporó; D sirvió para comprobar que no se pasa de tiempo.
- Tareas resueltas en mundos ajenos de práctica, versión congelada o casi: A 100 %, B 99,5 %, C 94,0 %, D entre 94,6 y 95,6 %. Rival elegido (`ric`: catálogo + tablas + bosque con leyes y pasado): A 93,0, B 94,5, C 92,2, D 88,8.
- Fuera de su vocabulario la primera versión **empataba** con el rival (92,2 contra 92,2). Se añadieron composición de dos leyes, árboles de dos niveles y más memorias.
- Falsas alarmas en 400 mundos públicos del catálogo: 0. Mayor sospecha −0,7; umbral 3.
- Defecto propio corregido en el rival: con más de 3 variables por acción ignoraba las demás al planificar (pasó de 74,6 a 88,8 en D). Los otros grupos no se repitieron con el arreglo, porque ahí ninguna acción toca más de 3 variables.
- La comprobación aparte sabe qué tipo de explicación ganó con todos los datos (para no repetir el cálculo caro); es una fuga pequeña, solo de la familia.
- El presupuesto del agente se cuenta por operaciones, no por reloj: repetible.

**Pronóstico:** C1 por encima del 85 %. C2 entre 0 y 2 falsas alarmas de 300. C3 entre +1,5 y +3 puntos frente a `ric`, con intervalo por encima de 0. En las versiones recortadas, casi todo lo aportará «inventar»; memoria y «elegir» aportarán poco o nada en tareas.
