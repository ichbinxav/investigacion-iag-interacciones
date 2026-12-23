# PHI Research — traspaso recuperado y reproducible parcial

Objetivo: IAG simbólica sin pesos neuronales ni Transformers. No se ha conseguido una IAG.

## Ejecutar (Mac/Linux/Leonardo CPU)
```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py
python -m unittest discover -s tests
# opcional: ejecutar originales en copias aisladas, revisar código antes
python run_originals.py --timeout 60
```
No se ha probado en Leonardo. Los originales pueden requerir recursos adicionales. El lanzador adapta rutas absolutas /mnt/data en copias temporales; no modifica los originales. No es un sandbox de seguridad.

## Procedencia
- `originals/`: 23 scripts IAG-Q recuperados y JSON históricos; no reejecutados en este traspaso. Q20 y Q28 no localizados, ni scripts Q31–98.
- `archives/`: ZIP históricos intactos, incluido el documento maestro previo.
- `docs/`: documento maestro Word y Markdown; resultados históricos no auditados.
- `reconstructed/`: cuatro pruebas nuevas inspiradas en PHI-92, 95, 124 y 150; no son los scripts históricos ni reproducen necesariamente sus parámetros.
- `results/reconstructed.json`: resultados efectivamente ejecutados en este traspaso.
- `coverage.csv`: inventario por iteración PHI; ningún original PHI localizado en los archivos montados.
- `MANIFEST.json`: hashes SHA-256 de los archivos.

## Continuación PHI-154
Integrar selección activa de experimentos para distinguir seno de cúbica, detección de cambio con control de falsas alarmas, reparación autónoma y validación de trayectorias. Comparar contra SINDy, identificación de sistemas y síntesis especializada. Contabilizar coste de entrenamiento, selección, verificación, memoria y tiempo. No afirmar originalidad sin revisión bibliográfica. No confundir selección de gramática predefinida con invención libre.
