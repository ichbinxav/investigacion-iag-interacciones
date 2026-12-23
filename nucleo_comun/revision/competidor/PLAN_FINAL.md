# Métodos finales, escritos antes de abrir el examen (23-12-2026)

Hasta aquí el examen no se ha evaluado con ningún método (0). `rasgos_exa.pkl` se calculó, pero no se ha leído. Sí conozco los resultados del núcleo en el examen (`examen_*.json`).

Seis métodos, dos por aplicación. Cada uno prueba su riesgo con delta = 0,05/2 (Clopper-Pearson), de la política más segura a la más barata, parando en el primer suspenso. Reparto entrenar/calibrar: permutación con semilla 777.

| Clave | Aplicación | Método | Entrena / calibra | ¿Conocimiento propio? |
|---|---|---|---|---|
| V1 | votos | ventaja `a` si nadie discrepa, `b` si alguien discrepa, 1<=a<=b<=5; la más barata que pasa con delta/15 (Bonferroni, 15 reglas) | nada / todo desarrollo | no: regla de dos rasgos |
| V2 | votos | bayesiano: prototipos encogidos (15) hacia la matriz de confusiones; para si P(error) <= umbral | 40 % / 60 % | sí |
| D1 | documentos | parada óptima ajustada con árboles potenciados sobre los rasgos del adaptador (`ls.LS`), orden por enlace | 50 % / 50 % | no |
| D2 | documentos | probabilidad por documento (hgb+et) con orden por enlaces y planes del selector | 50 % / 50 % | sí |
| S1 | selector | probabilidad por frase (hgb+et) con enlaces y planes | 50 % / 50 % | sí |
| S2 | selector | logística del riesgo por tamaño, menor coste + lam*riesgo | 50 % / 50 % | no |

Aviso: la forma de los métodos se eligió mirando todo el desarrollo, también la parte que calibra. En V1 ya había visto los recuentos (31 fallos en 2/3, tope 31); Bonferroni cubre las 15 reglas, pero no la elección de probar dos métodos y no tres.

En el examen se mide cada uno una vez, con cociente emparejado frente al núcleo, y se calculan oráculos descriptivos. Espero que S1 y S2 pierdan.

Ajustes elegidos en desarrollo, antes del examen: V1 = (2,3); V2 = umbral 0,024; D1 = lam 28000; D2 = índice 40; S1 = índice 34; S2 = índice 23.
