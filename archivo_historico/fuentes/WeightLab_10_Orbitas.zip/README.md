# WeightLab 10 · Órbitas

Investigación privada. Qwen2.5-7B-Instruct-GPTQ-Int4 con 7.615.616.512 parámetros originales. Abrir primero el informe de resultados. La numeración se refiere a la continuación de Órbitas 9 y es independiente de las entregas del otro cuaderno.

## Comprobar los resultados sin descargar pesos

Usar una carpeta de trabajo nueva en Linux x86-64, Python 3.12 y las dependencias de requirements.txt. Para las comprobaciones puramente numéricas bastan NumPy y SciPy. Primero ejecutar las comprobaciones de integridad, antes de regenerar resultados. Los registros regenerados pueden cambiar de orden o algunos decimales.

```bash
sha256sum -c SHA256SUMS
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python audit10.py
python teoria_test.py
python patch.py --test
python scoring.py --test
python certificate.py --test
python quickproof.py
python analyze.py
python certificate.py
python integridad.py
python story.py
```

La tabla de resultados por posición se encuentra en score_main.npz y score_extra.npz. Las columnas de cada conjunto siguen el orden de names. loss es la NLL en nats, acc el indicador de acierto, conf la probabilidad máxima, agree la coincidencia del mejor token con el primer modelo y kl la divergencia desde el primero. El primer modelo es nominal en main y matched en extra. Las demás columnas se conservan para auditoría. Los archivos windows_main.csv y windows_extra.csv resumen cada ventana. En blocks.csv los índices de bloque empiezan en cero.

El archivo de certificados almacena márgenes redondeados hacia abajo y sumas superiores del normalizador de los controles. certificate.py verifica la cota usando los testigos guardados. Se puede recalcular un testigo nuevo con la función run del mismo módulo pasando rerun=True, en una copia de trabajo. El resultado depende del testigo numérico, pero la comprobación de separación usa enteros.

## Ejecutar los pesos ya comprimidos

Descomprimir el paquete de investigación y los cinco ZIP de pesos en el mismo directorio. Se forma una sola carpeta packed. Los metadatos de licencia y manifiesto repetidos son idénticos. No se concatenan los ZIP. El lector requiere CPU con AVX2 y FMA, g++ con C++17 y OpenMP. Compila las bibliotecas de lectura en un directorio temporal si no están instaladas localmente.

```bash
export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=2
python infer.py --verify
python infer.py --policy acc --sample
python infer.py --policy tempered --sample
python infer.py --policy acc --prompt 'The capital of France is' --steps 1
```

El lector es de referencia. El ejemplo utiliza texto crudo y no la plantilla de chat. Cada paso de generación vuelve a calcular todo el contexto. Ninguna de las puntuaciones de calidad se deriva de esa frase. El programa permite elegir las políticas none, acc, local, patch y direct. La opción adicional tempered multiplica los logits de patch por la única constante FP32 de beta.f32 situada en el paquete científico. Se contabilizan sus cuatro bytes por separado. Se puede especificar WLOUT si la carpeta de los pesos tiene otro nombre. El programa puede leer directorios completos, pero para desplegar una sola variante bastan los archivos comunes, las 196 matrices y los correctores elegidos. El archivo format.json describe las convenciones. Los archivos c2 se aplican a acc, patch y direct. Los c3 se aplican exclusivamente a local. Sin corrección no se usan c2 ni c3. Cada política de salida añade solo su archivo respectivo. La verificación global sí requiere los cinco paquetes.

## Regenerar el ensayo a partir del modelo de origen

Usar otra copia del paquete científico sin la carpeta packed. Se recomienda disponer de 12 GB de disco libre, memoria adicional para el sistema y los productos FP32, y acceso HTTPS al repositorio de Qwen. La compresión de todas las capas tiene un coste alto en CPU. El script descarga intervalos del checkpoint de origen, los verifica y reutiliza mediante enlaces físicos dentro de la misma unidad. Las cabeceras g1 y g2 contienen exclusivamente los índices de los tensores. El aviso de pesos modificados está en NOTICE.

```bash
bash run.sh
```

El script se detiene si ya hay una carpeta de pesos de salida para evitar mezclar experimentos. Conserva los archivos sin comprimir para repetir controles y produce todos los archivos de despliegue. Pueden generarse cinco ZIP independientes con python package.py --bundle. No se incluye la descarga completa de la referencia. El código de preparación comprueba las huellas SHA-256, dado que main puede cambiar. Ante divergencias utilizar la revisión del repositorio coincidente. En el momento del ensayo, la API devolvió e9c932ac1893a49ae0fc497ad6e1e86e2e39af20 como revisión principal. Las huellas de los intervalos son la identificación del contenido realmente utilizado.

En la ejecución original las etapas se solaparon. El bloque 0 se procesó con blocks.py, los siguientes seis con runfast.py y los restantes con lean.py, con reanudación parcial en 7 y 16. Al pasar al modo de bajo consumo, se conservaron las matrices del bloque 7 que ya se habían codificado. El archivo blocks.log termina en una espera agotada por el relevo de proceso. Los registros de CPU se solapan y no deben sumarse como un tiempo de servicio. El script secuencial reproduce el algoritmo. Diferentes bibliotecas, órdenes de reducción, tamaños de lote o procesadores pueden cambiar el resultado numérico e incluso la elección de puntos discretos. Para reproducir las puntuaciones del modelo concreto se deben usar los cinco archivos de pesos suministrados.

## Interpretación y límites

- Teoria.md deriva la compensación de rango reducido. salida.md fija el contraste adicional. Certificado.md prueba las cotas específicas de mezcla.
- Control.md documenta el origen de las muestras y las verificaciones del checkpoint. Diagnostico.md diferencia estas ramas de las anteriores.
- Precedentes.md y AntecedentesSalida.md comparan literatura, solicitudes y limitaciones de la revisión. El trabajo no está publicado ni se presenta como dictamen jurídico.
- Las pruebas complementarias opcionales que necesitan el corpus WikiText íntegro y archivos de la ronda anterior se describen en Control.md. Para reproducir las cifras no se necesitan esos textos. Las ventanas de identificadores ya están incluidas.
