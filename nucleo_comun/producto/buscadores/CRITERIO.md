# Criterio escrito antes de medir (23-12-2026)
Tarea: 10 vecinos más próximos (euclídea). Coste: bytes de vectores leídos por consulta; para listas, vectores leídos. No es energía.
Datos: dígitos de scikit-learn (64 dim, reales); sintético con grupos y espectro decreciente (128); gaussiano isótropo (128, caso adverso).
Consultas de ajuste y de examen separadas. Los rivales se ajustan en ajuste a exhaustividad (recall) media >= 0,99, sin certificado.

- C1 (exactitud): la cascada certificada devuelve el conjunto exacto en TODAS las consultas. Un fallo = error.
- C2 (ahorro): bytes de la cascada <= 0,5 x (int8 + reordenación) Y <= 1,0 x el mejor rival ajustado, en al menos 2 de 3 datos.
- C3 (parada en listas): la parada adaptativa calibrada lee <= 0,8 x el mejor entre nprobe fijo y poda por distancia al centro,
  los tres calibrados con la misma garantía, y su exhaustividad en examen es >= 0,985, en al menos 2 de 3 datos.
- C4 (margen restante): se informa cascada / certificado mínimo de su propia familia. Si es < 1,2, no queda casi nada que ganar con otra orden de lectura.
- Se examina además un cambio de consultas (más ruidosas) y se conserva el resultado aunque sea malo.

## Enmienda tras el primer intento (solo se habían visto los dígitos)
El primer intento agotó 60 s (más de lo permitido) y solo dio los dígitos: `salida_intento1.txt`. Cambios, antes de ver ningún sintético:
base sintética de 6.000 vectores y 64 listas; un proceso por conjunto con tope de 30 s; mínimo calculado de forma exacta y no en rejilla;
variante «con siembra» (leer enteros primero los 10 mejores candidatos para fijar pronto el umbral), elegida en ajuste. Para los dígitos esa variante es exploratoria.

## Segunda enmienda (vistos dígitos y decreciente; no isótropo)
Los rivales reordenaban con float32, que los encarece. Se añaden dos rivales más fuertes que reordenan con int8 completo: `prefijo PCA int8 -> int8` y `1 bit -> int8`
(`rivales2.py`). C2 se juzga contra el mejor de TODOS los rivales.
Nota: la primera versión de `rivales2.py` no terminó (en dígitos ninguna opción sin float32 final llegaba a 0,99; en los otros dos se agotó el tiempo).
Se reescribe con un último paso float32 sobre F candidatos (F en 0,12,15,20, elegido en ajuste) y cálculo por bloques. No se había visto ninguna cifra de estos rivales.
