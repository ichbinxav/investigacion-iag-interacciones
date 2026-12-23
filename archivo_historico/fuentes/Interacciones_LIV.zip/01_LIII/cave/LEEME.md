# LIII · Proteger la peor banda de un cubo

Se reejecutó una nueva selección de bandas sobre las 29 escenas de [CAVE de Columbia](https://cave.cs.columbia.edu/repository/Multispectral), con filtro sintonizable y CCD. El [informe técnico](https://cave.cs.columbia.edu/Statics/publications/pdfs/Yasuma_TR08.pdf) describe las capturas. Son mediciones históricas, no hardware accionado por el controlador. Se excluye la imagen watercolors de 8 bits RGBA. No se distribuyen los archivos fuente. El repositorio universitario determina las condiciones de reutilización. No se ha verificado autorización comercial.

El protocolo local se fijó antes de calcular los resultados nuevos, después de conocer las métricas de LII. No hay observaciones nuevas, independencia externa ni prerregistro público. Para reproducir con Python 3.12 y NumPy, pandas, Pillow y SciPy, desde esta carpeta ejecutar

    sha256sum -c protocol.sha256
    mkdir -p zips
    while read -r url; do curl -fSL --retry 2 "$url" -o "zips/${url##*/}"; done < urls.txt
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python run53.py zips

El ensayo usa la matriz de segundos momentos G de las 31 bandas normalizadas sobre píxeles. La política sin calibración recibe solo la submatriz de bandas pares. Para la reconstrucción lineal Q se comprueba que las columnas de índices no adquiridos sean nulas. Las diagonales de (I−Q)G(I−Q)ᵀ dan errores cuadráticos medios de banda sin conservar todos los cubos en memoria. Las alternativas ridge usan la matriz media de los otros 28 objetos y por ello necesitan 868 bandas previas por modelo. Los ensayos se solapan y no se suman como campañas independientes. El coste nominal no incluye tiempo de sintonización, exposición variable por banda ni energía, todos desconocidos. No es viable programar aquí máscaras arbitrarias sobre la base de las bandas individuales ya archivadas. Cake Cutting y la reparación de distancia Walsh no son comparadores equivalentes en este instrumento.

El protocolo de parada a partir de la curvatura es una hipótesis empírica. Un pico espectral aislado en una banda no muestreada y cero en todas las vecinas deja el indicador nulo. Sin una restricción adicional no puede haber garantía determinista de la peor banda. La interpolación requiere solo bandas ya leídas. El máximo de los RMSE por banda es distinto de un máximo píxel a píxel.

## Resultado

Se ejecutaron 1.189 combinaciones escena y regla, 41 por escena. El primer proceso terminó abruptamente y la ejecución definitiva computó G por bloques para reducir memoria. Ejecutar python check.py para reproducir frontier.log, con columnas de método, presupuesto, incumplimientos globales, incumplimientos por banda y RMSE global medio. results.csv conserva todos los resultados y run.log los contrastes.

| Método | Bandas totales | RMSE medio | Media del peor RMSE por banda | Escenas malas globales | Escenas con banda mala |
|---|---:|---:|---:|---:|---:|
| LII fijo de 21 | 609 | 0,004175 | 0,015337 | 0 | 20 |
| Uniforme | 609 | 0,004258 | 0,017257 | 0 | 24 |
| Diferencia primaria | 609 | 0,003013 | 0,009353 | 0 | 11 |
| Curvatura | 609 | 0,003008 | 0,009330 | 0 | 10 |
| QR calibrado y ridge | 609 | 0,002290 | 0,006993 | 0 | 4 |
| Parada por curvatura | 885 | 0,000150 | 0,000701 | 0 | 0 |
| Completo | 899 | 0 | 0 | 0 | 0 |

La diferencia primaria reduce el error global medio un 27,8 % frente al fijo LII, con 29 victorias sobre 29. En peor banda hay 22 victorias y siete empates. Frente al uniforme hay 26 victorias en la métrica global y 26 victorias en peor banda. Los cuatro contrastes del signo bilaterales corregidos por Bonferroni dan p ≤0,000061 bajo independencia y equiprobabilidad de los signos no empatados. Se interpretan como evidencia descriptiva, por el uso repetido de las escenas y el sensor compartido. El calibrado QR gana en promedio a costa de información externa. Los presupuestos de la curva son exploratorios. Con 17 bandas por diferencia se consigue el objetivo global en las 29 escenas y se incumple en al menos una banda en 15. La parada por curvatura reduce solo 14 de 899 capturas, un 1,56 %, sin fallos en el archivo. No acredita una tasa poblacional menor del 1 %.
