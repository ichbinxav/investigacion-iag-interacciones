# Criterios fijados antes del examen (23-12-2026)
Examen: semillas 910000 a 910029 (30), 12 tipos de mundo, n = 150/400/1000 observaciones, ruido 5/15/30 %: 3.240 mundos, 270 por tipo. Reserva: los 400 pasos siguientes de cada mundo. Las semillas 0, 1 y 2 fueron de desarrollo y no cuentan.
Propuesta: `certificado`. Alarma si una explicación ajena al catálogo comprime ln(100) = 4,61 nats más que la mejor ley del catálogo con cualquier ruido independiente. Nada se retoca tras ver el examen.
Rival fuerte: `mdl_completo` (BIC/MDL con las mismas leyes y las mismas variables ocultas). Rivales conocidos: `bondad_mdl`, `arbol`, `arbol_pasado`, `tabla_completa`. Controles: `mdl_ampliado` (mis clases sin certificado) y `residuo_permutado` (mi primera versión, descartada en desarrollo).
C1. Falsas alarmas (cat + sinley + ruido_sesgado, 810 mundos): 1 % o menos y límite superior exacto al 95 % de 2 % o menos.
C2. Dice «oculta» en al menos el 85 % de oc_despl + oc_period + oc_leyes (810 mundos).
C3. En esos 810, acierto en reserva al menos 5 puntos mejor que el mejor de los cuatro rivales conocidos, con intervalo (remuestreo por semilla) por encima de 0.
C4. Frente a `mdl_completo`: (a) al menos 50 puntos menos de falsas alarmas con ruido sesgado y (b) acierto en ocultas no inferior: límite inferior del intervalo por encima de -2 puntos.
C5. Variable oculta afirmada en falso (obs_tabla, obs_puerta, oc_iid, trampas): se informa sin umbral.
Pronóstico por el desarrollo: C4b probablemente falle, porque el certificado pierde detección con pocos datos y mucho ruido; en las trampas (4 variables, retardo) el sistema probablemente calle y diga «catálogo» por error.
