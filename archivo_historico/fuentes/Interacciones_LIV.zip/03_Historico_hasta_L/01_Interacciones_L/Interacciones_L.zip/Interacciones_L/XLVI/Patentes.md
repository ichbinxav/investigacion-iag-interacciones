# Interacciones XLVI · examen preliminar europeo
Uso interno. No se ha presentado solicitud ni solicitado dictamen independiente.

| Elemento | Antecedente que hay que contrastar | Consecuencia |
|---|---|---|
| Muestreo guiado por una imagen de mayor resolución | [SASSI](https://imagesci.ece.cmu.edu/files/paper/2021/SASSI_PAMI21.pdf) y [AdaHSI](https://doi.org/10.1109/ICASSP49357.2023.10095165) | La idea amplia ya se investiga |
| Adquisición comprimida por subcubos | [US8570442B2](https://patents.google.com/patent/US8570442B2/en), reivindicación 1 | Cotejar operaciones físicas y temporales |
| Control de resolución hiperespectral | [US8797431B2](https://patents.google.com/patent/US8797431B2/en) | Determinar qué controla realmente el sensor |
| Superresolución | [CN116934586A](https://patents.google.com/patent/CN116934586A/en) | Comparar el mecanismo de reconstrucción elemento por elemento |

La hipótesis a investigar es un controlador que escoge dos particiones espaciales complementarias, las asigna a canales según las operaciones que admite el sensor y obliga a la reconstrucción a respetar los agregados obtenidos. XLVI implementa alternancia y reproyección en software. El controlador físico y su comportamiento bajo ruido siguen pendientes. Si la cámara obliga a duplicar exposiciones por máscara, puede desaparecer la ventaja. La prueba decisiva sería comparar, con idéntico flujo de fotones, tiempo y calibración, una partición común y dos alternadas, aislando además la contribución de la reproyección.

La [OEP, G-II 3.3](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html) contempla la contribución técnica de los métodos matemáticos. Hay que examinar [novedad](https://www.epo.org/en/legal/epc/2020/a54.html) y [actividad inventiva](https://www.epo.org/en/legal/epc/2020/a56.html). Mantener confidencial el diseño hasta decidir sobre la presentación. Esta búsqueda no cubre todas las familias, territorios ni reivindicaciones vigentes. No acredita libertad de operación.
