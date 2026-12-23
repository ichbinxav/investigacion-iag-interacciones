#!/bin/zsh
# empieza cuando acaban las otras recogidas, para no duplicar peticiones
cd "$(dirname "$0")" || exit 1
while [ ! -s ../combinado_05B/noticias.zh.pkl ]; do sleep 30; done
exec /Users/xavimartinezcontero/entornos/wave2_unimol_20261125/bin/python -I textos.py /Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json ../wl27_prueba/nuevos.json
