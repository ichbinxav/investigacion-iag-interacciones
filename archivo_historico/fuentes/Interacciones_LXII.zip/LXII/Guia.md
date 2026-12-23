# Guía privada de ejecución

## Uso del SDK

El selector del archivo mix.json se ejecuta en CPU con sdk.py y lee puntuaciones de árboles desde JSON. Usa los dos clasificadores ajustados en 2Wiki y el corte ya fijado. El objeto recibe la pregunta, una lista de títulos y otra de cuerpos. El módulo de tokenización abre tokenizer.json en la carpeta actual, por lo que hay que ejecutar desde LXII. Los títulos se tratan como identificadores. No hay API externa ni envío a proveedores en el SDK.

~~~python
from sdk import Core
core = Core()
result = core.plan("Who developed Orion?", ["Orion", "Lumen"],
                   ["Orion was built by Lumen.", "Lumen is a studio."],
                   approved=True, cap=512)
print(result)
~~~

En una copia limpia con los requisitos de selección instalados, probar los siguientes comandos.

~~~bash
python cli.py <demo.jsonl
python cli.py --approved <demo.jsonl
python cli.py --approved --cap 2 <demo.jsonl
~~~

El modo full conserva todo, estimated aplica la selección y review no entrega prompt porque no cabe. invalid indica entrada incorrecta. Las posiciones devueltas empiezan en cero. El argumento approved es una confirmación del integrador de que el dominio es admisible o que la prueba se ejecuta en sombra. No se detecta automáticamente el idioma ni la deriva. Más de diez documentos, duplicados exactos y candidatos vacíos provocan respaldo completo. No presupongas que se han encontrado todos los documentos relevantes ni que la procedencia sea fiable. Separar permisos, filtrado de datos y seguridad de las instrucciones del contenido de los documentos antes de usarlo con datos reales.

## Reproducción

Trabajar en un directorio aislado para evitar sobrescribir resultados. El paquete contiene resultados individuales y pesos pequeños, sin los bancos completos ni los grandes modelos públicos. Los hashes de protocolo son compromisos locales de contenido sin sello de tiempo independiente. audit contiene el material previo con su propia documentación. No es un conjunto de pruebas adicional. Los inventarios de cada versión tienen ámbitos distintos.

1. Python 3.12 en Linux x86-64. Instalar requirements.txt en un entorno de selección, con tokenizers 1.0.0. En un segundo entorno instalar generation.txt, que usa tokenizers 0.21.4 y PyTorch CPU. En el ensayo se usó PyTorch 2.6.0+cpu, Transformers 4.48.3, LLMLingua 0.2.2 y CPU AMD EPYC 9V74. No hay medición GPU. Indicar la ruta del intérprete del segundo entorno mediante GENPY. No instalar ambas versiones de tokenizers en el mismo entorno. env.sh se usó para dar prioridad a las dependencias de generación instaladas en /tmp/pkg62. Si se usan entornos independientes, retirar esa línea de PYTHONPATH y conservar el resto de ajustes.
2. Para revisar los resultados guardados sin descargar modelos, ejecutar en el primer entorno python report.py, python deviations.py solo si está /tmp/wiki.parquet, python economy.py, python calculator.py, python capped_score.py, python paired.py y python verify.py. El registro report.log muestra primero todos los casos principales y luego solo los que también tienen LLMLingua-2. Las pequeñas variaciones de CPU entre ejecuciones son esperables.
3. En una máquina limpia con permiso de red, bash sources.sh descarga las dos particiones, los modelos, los tokenizadores y el vocabulario de recuento en rutas fijas. El paquete no contiene credenciales. Cotejar inputs.sha256. Si el proveedor cambia un archivo, no considerar idéntica la repetición. Ver fuentes más abajo. El script no instala los paquetes de Python. El procesado es local una vez descargados los datos.
4. bash reproduce.sh regenera las selecciones, sin volver a generar los textos salvo que se indique. Para nueva generación retirar de la copia de trabajo gen.jsonl, official.jsonl, capped.jsonl y replica.jsonl pues son ficheros reanudables. Ejecutar NEW_GENERATION=1 GENPY=/ruta/al/python bash reproduce.sh. En la copia no cargar local.pkl de otra persona. El script select62.py lo crea de cero y el exportador lo usa para crear mix.json. Los archivos temporales pickle quedan fuera de la entrega.
5. Para ampliar el prefijo, ajustar LIMIT en gen.py u official.py y ejecutar los analizadores por separado después de crear otra copia y fijar un nuevo protocolo. Las comprobaciones de tamaño de paired.py y capped_score.py pertenecen a los cortes históricos. No mezclar una ampliación con observaciones previas. En las pruebas de desarrollo la primera descarga de FLAN fue incompleta, se obtuvo la versión correcta por otra URL. El intento BF16 del compresor oficial falló en la conversión a NumPy, se repitió en FP32. La ejecución oficial se reanudó tras una interrupción de memoria. El generador se mantuvo en BF16 en todos los canales. No se usa un lector extractivo.

## Fuentes y licencias

- [2WikiMultihopQA, validación](https://huggingface.co/datasets/framolfese/2WikiMultihopQA) y [HotpotQA, distractor, validación](https://huggingface.co/datasets/hotpotqa/hotpot_qa). Uso de investigación sobre textos de Wikipedia. Verificar atribuciones, derechos sobre el contenido y licencias de cada corpus antes de distribuir.
- [google/flan-t5-small](https://huggingface.co/google/flan-t5-small), [Microsoft LLMLingua-2 BERT](https://huggingface.co/microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank), [biblioteca oficial de Microsoft](https://github.com/microsoft/LLMLingua) con licencia MIT. Los pesos se descargan por separado y están sujetos a sus condiciones. Los textos comprimidos para evaluación son privados.
- Los hashes de los modelos descargados aparecen en inputs.sha256. Los enlaces de análisis de algoritmos y patentes están en IP.md. La carpeta audit conserva el material de entrada del usuario. La rama física, los experimentos de GPU y la cuantización de WeightLab no forman parte del benchmark LXII. El resto de LXI se conserva sin alterar y por separado.
