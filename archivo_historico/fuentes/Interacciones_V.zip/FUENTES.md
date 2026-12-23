# Fuentes consultadas

## Datos públicos y transformaciones

Las tablas derivan del UCI Machine Learning Repository. Se identifican los cambios hechos para este análisis. Las fichas indican [Creative Commons Atribución 4.0 Internacional](https://creativecommons.org/licenses/by/4.0/). Se mantiene la advertencia específica de Air Quality. Los autores de los datos no han avalado este análisis.

- Tüfekci, P. y Kaya, H. (2014). [Combined Cycle Power Plant](https://doi.org/10.24432/C5002N). Primera hoja de Folds5x2_pp.xlsx, cuatro predictores y potencia.
- De Vito, S. (2008). [Air Quality](https://doi.org/10.24432/C59K5F). Cinco sensores PT08, temperatura, humedad relativa y absoluta y CO de referencia. Se quitaron filas incompletas o con −200 en estas columnas. La [ficha de UCI](https://archive.ics.uci.edu/dataset/360/air+quality) también indica que solo admite usos de investigación y excluye el uso comercial. Este material se incluye para investigación. Véase De Vito et al. (2008), [On field calibration of an electronic nose for benzene estimation in an urban pollution monitoring scenario](https://www.sciencedirect.com/science/article/pii/S0925400507007691), Sensors and Actuators B, 129(2), 750–757.
- Yeh, I. (1998). [Concrete Compressive Strength](https://doi.org/10.24432/C5PK67). Se renombran las nueve columnas del fichero de hormigón.
- Cortez, P., Cerdeira, A., Almeida, F., Matos, T. y Reis, J. (2009). [Wine Quality](https://doi.org/10.24432/C56S3T). Solo vinos tintos. Columnas renombradas.
- Nash, W., Sellers, T., Talbot, S., Cawthorn, A. y Ford, W. (1994). [Abalone](https://doi.org/10.24432/C55C7W). Se codifica I, F, M como 0, 1, 2. La variable de salida se expresa en anillos.
- Fanaee-T, H. (2013). [Bike Sharing](https://doi.org/10.24432/C5W894). Nueve predictores y cnt en hour.csv. Se excluyeron los identificadores, las dos columnas que suman la respuesta y otras variables temporales.
- Candanedo, L. (2017). [Appliances Energy Prediction](https://doi.org/10.24432/C5VC8G). Fecha y ocho temperaturas interiores en milésimas de °C, sin T6 ni mediciones externas. Se respetó el orden temporal.

Los seis ficheros de regresión se escribieron en CSV con hasta diez dígitos significativos. La preparación completa se encuentra en datos_reales.py y habitaciones.py. Los cálculos de los resultados son propios.

## Antecedentes más próximos

Búsqueda exploratoria del 21 de diciembre de 2026 con fuentes web y publicaciones científicas. No constituye una revisión sistemática ni un dictamen de prioridad. Algunas comparaciones se basan en resúmenes o extractos.

1. Binev et al., [sección 1.2 sobre el radio y el centro de recuperación óptima](https://par.nsf.gov/servlets/purl/10533991). También [Foucart, Optimal prediction of vector-valued functions from point samples](https://doi.org/10.1016/j.jco.2025.101981).
2. Mustăţa, C., [Extensions of semi-Lipschitz functions on quasi-metric spaces](https://ictp.acad.ro/jnaat/journal/article/view/2001-vol30-no1-art8/1581). Una función base válida transforma las desigualdades con límites negativos en desigualdades con límites no negativos.
3. [Set Membership identification of nonlinear systems](https://www.sciencedirect.com/science/article/pii/S0005109804000470). Recuperación de sistemas no lineales con restricciones de error.
4. [Finding Rough Set Reducts with SAT](https://users.aber.ac.uk/rkj/pubs/papers/rs05.pdf). Discernibilidad y reducción de atributos. Sela Perelman et al., [Sensor placement for fault location identification in water networks](https://arxiv.org/abs/1507.07134). Cobertura de pares en diseño de sensores.
5. Chandrasekaran, Karp, Moreno-Centeno y Vempala, [Algorithms for Implicit Hitting Set Problems](https://doi.org/10.1137/1.9781611973082.48). Justifica tratar la búsqueda mediante contraejemplos como un método con antecedentes.
6. [Functional Epsilon Entropy](https://arxiv.org/abs/1910.08276) y Lenz et al., [Function-Correcting Codes](https://arxiv.org/abs/2102.03094). La codificación con información adicional y distancias dependientes del par ya existe.
7. Awasthi et al., [Understanding Simultaneous Train and Test Robustness](https://proceedings.mlr.press/v167/awasthi22a.html). Robustez simultánea al aprender y al predecir.
8. Blum y Nguyen, [Robustly Reliable Learning for Regression](https://arxiv.org/abs/2610.17381). El resumen presenta recorte de cotas en regresión Lipschitz para datos consistentes y trata la corrupción más general para un punto dado. No se verificó la totalidad de la prepublicación. Hay que comparar su formulación con el teorema 2 antes de atribuir novedad.

## Posible aportación y qué la invalidaría

La hipótesis editorial es que merece una nota el criterio exacto previo a la medición para una respuesta desconocida, con cotas dirigidas, incertidumbre en el estado y un límite de errores común a las etiquetas y las referencias. La demostración proporciona una pareja adversa explícita, una regla de estimación y una traducción al diseño de coste mínimo. Si una formulación conocida ya incluye ese mismo criterio o si resulta un corolario directo sin consecuencias adicionales, la originalidad matemática sería débil. Aporta más valor contrastar con esa literatura y replicar en otra vivienda que acumular nuevas simulaciones con los mismos datos.
