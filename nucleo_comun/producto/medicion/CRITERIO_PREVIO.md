# Criterio escrito antes de medir (23-12-2026)
Política exportada: la tabla ya aprendida y congelada `politica_documentos.json` y la regla de `politica_votos.json`. No se reajusta nada.
Compilación: clang -Os para Cortex-M0+ (Thumb), tamaño de las secciones del objeto. No hay placa: no se mide tiempo ni energía en ella.

Éxito, si se cumplen todas:
1. Tabla sin valores Q: misma decisión que `nucleo.py` en todos los estados recorridos del examen y en puntos al azar.
2. Versión de enteros de 16 bits: mismo estado final en al menos el 99,9 % de los casos de examen, y mismos fallos ±1.
3. Decisor + tabla + auditoría: como mucho 4 KB de programa y 256 bytes de RAM, sin bibliotecas externas.
4. La mejor versión ocupa la mitad o menos que la copia literal en coma flotante, y no más que el rival habitual (el mismo árbol, ya podado, escrito como si/si no).
La política de un solo umbral se mide también; si gana en tamaño y en resultado, se dice.
Desarrollo: solo para comprobar rangos de los enteros. Examen: mitad `reparto` ya fijada.
