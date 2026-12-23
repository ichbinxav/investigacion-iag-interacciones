# Interacciones XXXIV–XLII y XLIV, recuperadas (23-12-2026)

Salen del ZIP `CAMBRA_CODIGO_E_INFORMES_PARA_CLAUDE_2026-12-23.zip` de OneDrive. Estaban repartidas con otro nombre dentro de `Interacciones_LIX.zip`. Las he reconstruido con su mapa: 259 archivos, todos con la huella correcta ([programa](programas/reconstruye.py)). Faltan algunos registros y datos grandes, que esta edición no trae.

**Siguen sin aparecer XXXIII (solo hay su tabla) y XLIII.**

## Lo más valioso: la teoría de XLIV
[Teoría completa](XLIV_Teoria.pdf). Pregunta: ¿cuánto más cuesta encontrar una respuesta y certificarla que certificarla cuando ya se conoce?

Hay n posiciones y preguntas del tipo «¿hay algún uno entre estas posiciones seguidas?», con hasta f respuestas falsas.

- **Teorema:** para cada tamaño, a partir de cierto número de fallos el sobrecoste relativo es una constante dividida por **f+1**. Es la «estabilización 1/(f+1)» que se daba por perdida.
- **Valores exactos** para 2 a 6 posiciones. Con dos: 1 + 1/(3(f+1)).
- **Límite para 128 posiciones y dos fallos:** el sobrecoste óptimo está entre el 12,92 % y el 37,50 %. Prometer menos del 5 % para cualquier entrada es imposible.

**Lo que he repetido con otro método:** los doce valores de la tabla para 2, 3 y 4 posiciones y de 0 a 3 fallos. Todos salen iguales ([programa](programas/xliv_repite.py)). La demostración la he leído y no he encontrado fallos. No he repetido las filas de 5 y 6 posiciones ni las cotas de 128.

**Novedad:** sin confirmar. El propio documento cita antecedentes directos del planteamiento (Grossman, Komargodski y Naor, 2020). Lo que habría que enseñar a un especialista es la estabilización y los valores exactos.

## Las demás

| Versión | Qué aporta | Frente a un rival justo |
|---|---|---|
| XXXIV | Elegir la pregunta óptima en casos muy pequeños; hacen falta tres bancos de medida para detectar uno averiado | Las reglas sencillas casi empatan: solo un caso con victoria estricta |
| XXXV | Mínimo exacto = positivos + ⌈racha de ceros / 16⌉. **Confirma lo que supuse en el inventario** | El 51,25 % es contra leer una a una. Es un **18,98 %** frente al mejor método por grupos ajustado (Dorfman) y un **10,48 %** eligiendo el mejor en cada fuente. Repetido: resultados idénticos |
| XXXVI | Árbol según los dos bits previos; cuatro bits por lectura con pesos 1, 2, 4, 8 | El árbol **pierde**: una regla fija gasta un 39 % y un 34 % menos en las dos imágenes (elegida después). La de cuatro bits es exacta, pero exige un aparato que sume con pesos |
| XXXVII | Elegir política aprendiendo del coste pasado | 21,2 % menos que la mejor regla fija; 12,3 % eligiendo la mejor en cada fuente |
| XXXVIII | Reforzar solo lo que falta para tolerar un fallo | 17,3 % menos que preguntar todo dos veces. Si el fallo ocurre, cuesta un 55 % más |
| XXXIX | Mínimo exacto en el peor caso: (f+1)n + f. **Repetido** en 9 casos con mi [programa](programas/xxxix_repite.py) | Es una cota: en el peor caso, agrupar no ayuda |
| XL | Calcula qué valores siguen siendo posibles con hasta f mentiras | Exacto; pasos conocidos (programación dinámica) |
| XLI | Descontar los fallos en cuanto se descubren | Gana o pierde según cuándo ocurre el fallo |
| XLII | Dos bits: sobrecoste óptimo 1 + 1/(3(f+1)). **Repetido** para 0 a 3 fallos ([programa](programas/xlii_repite.py)) | El selector de políticas no tiene ventaja significativa; lo dice el propio informe |

Todos los ahorros son lecturas simuladas sobre datos ya guardados. No se midió tiempo, energía ni dinero.
