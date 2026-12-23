# WeightLab · Traspaso para Claude

Corte del 22 de diciembre de 2026. Abre primero `01_HANDOFF_CLAUDE.md`. El último resultado es WeightLab 27.

- `paquetes/` contiene las entregas archivadas. El ZIP portátil de recuperación incluye WeightLab 27. Los paquetes grandes y las versiones anteriores conservan sus enlaces originales en `03_ARCHIVOS_Y_DESCARGAS.md`.
- `reanudacion/` contiene los estados finales reales del ensayo de Qwen, incluidos los de GPTQ, AWQ y las variantes de WeightLab. Sirven para evaluar nuevas capas de salida sin volver a ejecutar los 28 bloques. Conservan las mismas 240 posiciones del protocolo histórico.
- `referencias/` contiene datos y documentación para orientarse antes de extraer el paquete de investigación.
- `02_PROMPT_PARA_CLAUDE.md` se puede pegar al iniciar la sesión en Claude.
- `recuperar.py` verifica el paquete, extrae el código y ejecuta la comprobación de métricas si está instalado NumPy. Los pesos repartidos en archivos separados son opcionales para esta primera comprobación.

En Mac o Linux, descomprime el ZIP portátil y ejecuta `python3 recuperar.py` desde la carpeta que contiene este archivo. La extracción se hace en `trabajo/`. Si necesitas repetirla, utiliza una copia nueva o solicita otro destino mediante `--destino`.

Los enlaces de Library requieren la cuenta de Xavier. Para trabajar desde Claude, descarga y aporta los ZIP necesarios o abre esta carpeta desde Claude Code en tu ordenador. Claude no recibe acceso a Library ni al directorio temporal de Codex por abrir el documento.
