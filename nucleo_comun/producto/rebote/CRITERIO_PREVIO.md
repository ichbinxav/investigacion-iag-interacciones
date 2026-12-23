# Criterio escrito antes de medir (23-12-2026)
**Pregunta.** ¿Sirve en otro aparato el certificado obtenido en uno? Es la base de cualquier producto horizontal.

**Datos.** Dígitos de scikit-learn (1.797 imágenes de 8×8), barajados: 600 para entrenar, 600 para certificar, 597 de examen. Seis «aparatos» sintéticos: normal, luz al 60 %, ruido (desviación 2 sobre 16), imagen corrida un píxel, saturación (×1,8 con tope 16), y una columna central muerta.
**Decisión.** Dar la misma clase que el mismo modelo leyendo los 64 píxeles *en ese aparato*. Fallo = clase distinta.
**Método.** Leer píxeles por tandas (16, 24, 32, 40, 48, 56, 64), en orden fijado con el entrenamiento, y parar si la ventaja supera t. Se elige el t más bajo que supera, uno tras otro de mayor a menor, la prueba binomial exacta de riesgo ≤ 1 % con 95 % de confianza.
**Rival.** Número fijo de píxeles, certificado igual en el mismo aparato.
**Coste.** Píxeles leídos. Ni energía ni tiempo.

La partición 0 decide. Las particiones 1 a 4 solo enseñan estabilidad (comparten imágenes).
- **H1, no se traslada:** el t del aparato normal incumple el 1 % en al menos 2 de los otros 5 (binomial, p < 0,01).
- **H2, recertificar compensa:** con t propio, al menos un 20 % menos de píxeles que el rival en 3 o más de los 6, sin incumplimientos significativos.
- **H3, la media engaña:** un t certificado con la mezcla (100 imágenes de certificación por aparato, distintas entre sí) cumple en la media del examen y algún aparato incumple (p < 0,01).
