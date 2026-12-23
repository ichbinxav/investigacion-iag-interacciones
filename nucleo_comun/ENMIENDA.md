# Cambios respecto al criterio previo, anotados antes de abrir el examen (23-12-2026)

Todo lo visto hasta ahora es de la mitad de desarrollo.

1. **Rivales más duros en documentos.** BM25 resulta flojo aquí: en un tercio de las preguntas el segundo documento no comparte palabras con la pregunta y queda el último. Añado dos rivales que usan el mismo orden por enlaces que mi adaptador: *k primeros por enlace* y *enlace con umbral*. El criterio 2 se juzga contra el mejor de los cuatro.
2. **Segunda conexión del asistente documental (`selector`).** Con el adaptador barato el núcleo queda muy por debajo del selector histórico del proyecto (56 % de ahorro). Añado otra conexión donde ese selector, ya entrenado, propone cinco tamaños de contexto y el núcleo decide si basta. Su rival es usar un mismo tamaño para todas las preguntas. Riesgo: 2 %.
3. **Defecto corregido en el núcleo.** Al principio probaba primero una política demasiado barata y, al suspender, volvía a la referencia. Ahora cada familia se prueba de la más segura a la más barata.
4. **Tercera familia.** La conectan dos agentes que solo reciben el contrato y el núcleo congelado: uno, los sensores de XXXV; otro, un problema de su elección.

En desarrollo, con dos repartos por aplicación, el núcleo ganó o empató con el mejor rival sencillo en todas.
