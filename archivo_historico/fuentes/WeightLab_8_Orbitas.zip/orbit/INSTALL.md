# Ejecución reproducible

Directorio de trabajo Linux x86-64, Python 3.12.16, g++ 14.2.0, CPU Xeon Platinum 8573C. El lector espera orden little endian. Se midió en CPU compartida con uno o dos hilos por proceso y sin acelerador. Las mediciones de velocidad son indicativas. No se midió energía. Se requieren NumPy, SciPy, tokenizers, zstandard y, para regenerar los textos de WikiText, pyarrow. Usar una copia de trabajo para cada repetición, porque los programas de evaluación escriben los JSON del mismo nombre. Mantener el ZIP original para contrastar.

## Comprobar la entrega

Descomprimir el paquete de investigación, dejar el ZIP de pesos al lado del directorio orbit y entrar en orbit. Solo usar archivos de confianza con los decodificadores nativos.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash setup.sh
source ./env
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python prepare.py ../WeightLab_8_Orbitas_Pesos.zip
python restore_mix.py --check
python restore_mix.py
python checks.py
python evaluate.py 70 last70 straight safe pkg25 utf pkg3
python evaluate.py 1000 last1000 straight mix
python evaluate.py 70 new8 straight safe pkg25 utf
python tables.py
python lower.py
```

La primera ejecución de restore_mix.py crea el fichero de partida de 1B con apertura exclusiva. El lector recompone los índices y la cabecera sin aproximar los pesos. Se verificó que el SHA-256 coincide con el original. checks.py verifica las variantes disponibles. Para comprobar primero solo los números de este estudio bastan NumPy, tables.py y lower.py con los JSON adjuntos. Los CSV principales son alltests, all_languages, bounds y layer7. El tamaño raw de las referencias se completa con configuración y tokenizador en el informe. Los archivos de control pkg25, pkg3 y safe contienen solo los pesos y el directorio, con recursos compartidos. Los archivos straight y utf contienen sus propios recursos, por lo que su tamaño se lee directamente del disco.

## Corpus y corridas

```bash
mkdir -p trabajo
python fetch.py data
ln -s corpus/wikitext-test.txt wikitext-test.txt
python sample.py
bash ud.sh trabajo/ud
python ud.py trabajo/ud
bash transfer.sh trabajo/otro
python transfer.py trabajo/otro
python multilingual.py trabajo/ud 70 pkg25 straight safe utf
python multilingual.py trabajo/ud 1000 mix straight
python external.py trabajo/otro 70 pkg25 straight safe utf
python external.py trabajo/otro 1000 mix straight
for k in direct dense verify
do
  python engine.py "$k" utf
done
```

Las ventanas de WikiText-2 vienen como ID por reproducibilidad, igual que cal.npy y dev.npy heredadas de la serie. WikiText-2 raw procede de Salesforce/wikitext en Hugging Face y conserva su licencia [CC BY-SA](https://huggingface.co/datasets/Salesforce/wikitext). El procedimiento para regenerar los ID del test consta en sample.py. Los corpus multilingües proceden de las ramas r2.15 de [Universal Dependencies](https://universaldependencies.org/). Los scripts descargan de sus repositorios los archivos de prueba. Cada corpus conserva su licencia particular. Se incluyen hashes e inicios, sin redistribuir los textos UD. Comparar los JSON de entrada originales antes de interpretar una repetición. No se incluyeron los modelos originales ni los pesos de Qwen. La selección de tokens de UD utiliza el campo text y, en VTB, admite ausencia de espacio inicial tras el signo igual.

## Reconstrucción desde los pesos originales

Descargar de EleutherAI/pythia-70m y EleutherAI/pythia-1b sus model.safetensors con nombres 70.safetensors y 1000.safetensors. Las huellas requeridas están en inputs.sha256 y 1b.sha256. El original de 1B se usó durante la calibración. En la evaluación FP se recurrió también a descargas por rangos. Para generar solo la referencia de cuatro bits de 1B, la llamada siguiente evita sobrescribir la base ya incluida.

```bash
grep '70.safetensors' inputs.sha256 | sha256sum -c -
sha256sum -c 1b.sha256
python -c "from billion import build1; build1(['ref'])"
python evaluate.py 1000 last1000 ref
python evaluate.py 1000 new8 fp ref
python multilingual.py trabajo/ud 1000 ref
python external.py trabajo/otro 1000 ref
```

Para regenerar la investigación, trabajar en otra copia del directorio con las bases pkg25 y mix, el tokenizador, los dos originales y un directorio de trabajo vacío. No colocar los binarios de destinos nuevos en el directorio de código al regenerar. Los enlaces deben apuntar a la misma corrida. El procedimiento de construcción de la base 70M depende del banco y la optimización de WeightLab 6. Esta entrega fija esos bytes y no requiere volver a optimizarlos. En 1B billion.py build regenera ambas bases si se ejecuta en un directorio limpio. Las ulteriores etapas están incluidas.

```bash
source ./env
mkdir -p trabajo
python calib.py trabajo 70 1000
python orbit.py trabajo 70 joint plain shuffle sort water local reverse
python orbit.py trabajo 1000 joint
for f in trabajo/*bin
do
  ln -s "$f" "$(basename "$f")"
done
python guard.py trabajo 70 utf compact random entry exit
python rows1.py trabajo
python center1.py trabajo
python guard.py trabajo 1000 utfc
python straight.py trabajo 70
python straight.py trabajo 1000
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python random1.py trabajo trabajo/ud
python lower.py
python tables.py
```

El control 1000_utf previo al ajuste de centrado se puede regenerar como utfraw. Los resultados etiquetados 1000_utfc sí incluyen la corrección. La versión 70_utf ya incorporaba centrado. El control random1 sustituye en memoria dos registros enteros de longitud fija y calcula el SHA-256 del flujo resultante sin duplicar la parte invariable en disco. En el caso de 70M las cinco variantes se serializaron físicamente. Para repetir los ensayos de UD hay que regenerar antes los ID. El archivo finalruns.sh reanuda experimentos ausentes, y additional.sh hace lo mismo para el otro grupo. En una copia con JSON existentes pueden omitir corridas, usar las llamadas individuales para forzarlas.

## Qwen2.5-7B

```bash
python get7.py trabajo
python layer7.py trabajo plain water local four sort shuffle
python layer7.py trabajo iso shrink pooled
```

Se necesita el corpus ya regenerado con fetch.py data. Los rangos del primer fragmento se verifican por tamaño y se registran en get7.log con SHA-256. El repositorio en origen puede cambiar. Se observó la revisión d149729398750b98c0af14eb82c78cfe92750796. Si cambia main, fijar esa revisión y comprobar los hashes. El fichero de cabecera en larger sirve para calcular los límites. El código mide una matriz completa, incorpora explícitamente los índices y la cabecera local. Queda fuera el resto del modelo. Los tiempos se tomaron con cargas de CPU diferentes. Las pruebas iso, shrink y pooled reutilizan el conjunto de prueba y son exploratorias.

## Limitaciones de repetibilidad

Las semillas de muestreo y emparejamiento están en el código. Las operaciones de coma flotante, los hilos y las implementaciones BLAS pueden cambiar decisiones de cuantización. Las referencias conservadas y las comprobaciones SHA-256 permiten distinguir reconstrucción de un artefacto existente de volver a entrenar su codificador. Varios primeros intentos excedieron la memoria y se reiniciaron. La versión de referencia de 1B se puede reproducir directamente con evaluate.py o por rangos con resume_teacher.py y un directorio de trabajo vacío. No interpretar la última etapa de una reanudación como el tiempo total de evaluación. Ni los tiempos de construcción de una variante a partir de una base ni sus lecturas de memoria incluyen el coste de producir esa base.

Para la comprobación de Qwen en ventanas reservadas se usó independent7.py. Obtener el rango down si no estaba en caché como archivo separado y comprobar el hash de extra7.log antes de interpretar el experimento.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -c "from get7 import get,off;get('down',*off('model.layers.0.mlp.down_proj.weight'))" trabajo
python independent7.py trabajo
bash repeat7.sh trabajo/hold
python hold_stats.py
```

Antes de repetir esta segunda prueba, archivar el subdirectorio hold del directorio de trabajo si ya existe. Al comparar contra los resultados incluidos, si se cambia de implementación BLAS puede ser necesario repetir la primera prueba con los mismos hilos que la segunda y comparar entre las dos ejecuciones propias. El script exige igualdad de SHA-256 de los bytes del modelo para los controles repetidos.

Se conservan los resultados de la primera tentativa de reconstruir plain con un hilo en larger/plain1thread.json. Su verificación falló, con cuatro bytes menos al variar el número de hilos en cálculo matricial. repeat7.sh usa el mismo número de hilos que cada ejecución original para que la comparación principal sea bit a bit reproducible. three.py agrupa por intervalo las tres muestras del control a tres bits y exige que las huellas de ambas redes coincidan en las tres corridas. budget.py reconstruye la longitud del ZIP sin comprimir de las referencias. No hace falta escribir cientos de MB para comprobar la longitud de un contenedor ZIP_STORED.

El archivo protocol.md es una bitácora interna ampliada durante el ensayo. No constituye un prerregistro público. En los registros antiguos figuran rutas de trabajo del entorno de origen. Se pueden sustituir por cualquier directorio local con espacio suficiente.
