"""Contabilidad de bits por parametro de un directorio de modelo.

Regla del banco: **se cuentan todos los archivos del directorio**, sin
excepciones silenciosas. El numerador es la suma de tamanos en disco (lo que
incluye las cabeceras de los contenedores safetensors/GGUF, el tokenizador, los
archivos de configuracion y cualquier escala o correccion almacenada). El
denominador es el numero de parametros del modelo **de referencia sin
cuantizar**, que es lo unico que hace comparables dos representaciones.

El desglose se publica por categorias y por tres ambitos anidados, para que
cualquiera pueda rehacer la cuenta con otro criterio sin tener que confiar en
el nuestro. La cifra de titular es siempre `todo`.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any, Dict, List

from .hashing import sha_file

_DTYPE_BITS = {
    "BOOL": 8, "U8": 8, "I8": 8, "F8_E4M3": 8, "F8_E5M2": 8,
    "I16": 16, "U16": 16, "F16": 16, "BF16": 16,
    "I32": 32, "U32": 32, "F32": 32,
    "I64": 64, "U64": 64, "F64": 64,
}

TOKENIZER_NAMES = {
    "tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt",
    "special_tokens_map.json", "added_tokens.json", "chat_template.jinja",
    "chat_template.json", "spiece.model", "tokenizer.model",
}
CONFIG_NAMES = {
    "config.json", "generation_config.json", "quantization_config.json",
    "preprocessor_config.json",
}
TENSOR_SUFFIXES = {".safetensors", ".bin", ".pt", ".pth", ".gguf", ".ckpt", ".npz", ".h5"}
PROVENANCE_NAMES = {"revision.json", "manifest.json", "records.json", "model.wl22"}


def _category(p: Path) -> str:
    n = p.name
    if n.endswith(".index.json"):
        return "indice_de_tensores"
    if p.suffix in TENSOR_SUFFIXES:
        return "tensores"
    if n in TOKENIZER_NAMES or p.suffix in (".tiktoken", ".model"):
        return "tokenizador"
    if n in CONFIG_NAMES:
        return "configuracion"
    if n in PROVENANCE_NAMES or n.startswith("LICENSE") or n.startswith("README") or p.suffix == ".md":
        return "procedencia_y_metadatos"
    return "otros"


def read_safetensors_header(path: Path) -> Dict[str, Any]:
    """Lee la cabecera JSON de un .safetensors sin cargar ningun tensor."""
    with path.open("rb") as f:
        raw = f.read(8)
        if len(raw) != 8:
            raise RuntimeError("archivo safetensors truncado: %s" % path)
        (n,) = struct.unpack("<Q", raw)
        head = json.loads(f.read(n).decode("utf-8"))
    return {"bytes_cabecera": 8 + n, "cabecera": head}


def count_parameters(model_dir) -> Dict[str, Any]:
    """Cuenta parametros leyendo solo cabeceras safetensors.

    Un tensor atado (p. ej. `lm_head` con `tie_word_embeddings`) aparece una
    sola vez en el contenedor y se cuenta una sola vez: asi es como lo cuenta
    tambien `model.parameters()` en transformers.
    """
    model_dir = Path(model_dir)
    ficheros = sorted(model_dir.glob("*.safetensors"))
    if not ficheros:
        raise RuntimeError(
            "no hay .safetensors en %s; el contador de parametros solo soporta "
            "safetensors sin cargar pesos (usa --parametros N para otros formatos)"
            % model_dir
        )
    tensores: Dict[str, Dict[str, Any]] = {}
    bytes_cabeceras = 0
    for f in ficheros:
        h = read_safetensors_header(f)
        bytes_cabeceras += h["bytes_cabecera"]
        for nombre, spec in h["cabecera"].items():
            if nombre == "__metadata__":
                continue
            shape = spec["shape"]
            numel = 1
            for d in shape:
                numel *= int(d)
            tensores[nombre] = {
                "forma": shape, "dtype": spec["dtype"], "numel": numel, "archivo": f.name,
            }

    total = sum(t["numel"] for t in tensores.values())

    def _elegible(t: Dict[str, Any]) -> bool:
        s = t["forma"]
        return len(s) == 2 and int(s[1]) % 128 == 0

    elegibles = sum(t["numel"] for t in tensores.values() if _elegible(t))
    por_dtype: Dict[str, int] = {}
    for t in tensores.values():
        por_dtype[t["dtype"]] = por_dtype.get(t["dtype"], 0) + t["numel"]

    cfg = model_dir / "config.json"
    atadas = None
    if cfg.is_file():
        c = json.loads(cfg.read_text())
        atadas = bool(c.get("tie_word_embeddings", False))

    return {
        "parametros_totales": int(total),
        "parametros_elegibles_2d_mult128": int(elegibles),
        "parametros_no_elegibles": int(total - elegibles),
        "n_tensores": len(tensores),
        "parametros_por_dtype": {k: int(v) for k, v in sorted(por_dtype.items())},
        "bytes_de_cabecera_safetensors": int(bytes_cabeceras),
        "embeddings_atados": atadas,
        "nota_atado": (
            "tie_word_embeddings=true: lm_head comparte tensor con embed_tokens y se "
            "cuenta una sola vez, igual que en model.parameters()"
            if atadas else None
        ),
    }


def account(model_dir, parametros: int = None, hash_files: bool = True) -> Dict[str, Any]:
    model_dir = Path(model_dir)
    if not model_dir.is_dir():
        raise FileNotFoundError(model_dir)

    archivos: List[Dict[str, Any]] = []
    for p in sorted(model_dir.rglob("*")):
        if not p.is_file():
            continue
        if p.name in (".DS_Store",):
            continue
        entrada = {
            "ruta": str(p.relative_to(model_dir)),
            "bytes": p.stat().st_size,
            "categoria": _category(p),
        }
        if hash_files:
            entrada["sha256"] = sha_file(p)
        archivos.append(entrada)
    if not archivos:
        raise RuntimeError("directorio de modelo vacio: %s" % model_dir)

    conteo = None
    if parametros is None:
        conteo = count_parameters(model_dir)
        parametros = conteo["parametros_totales"]
    if parametros <= 0:
        raise ValueError("numero de parametros no positivo")

    por_categoria: Dict[str, int] = {}
    for a in archivos:
        por_categoria[a["categoria"]] = por_categoria.get(a["categoria"], 0) + a["bytes"]
    total_bytes = sum(a["bytes"] for a in archivos)

    def bpp(b: int) -> float:
        return b * 8.0 / parametros

    ambito_tensores = por_categoria.get("tensores", 0) + por_categoria.get("indice_de_tensores", 0)
    ambito_servible = ambito_tensores + por_categoria.get("tokenizador", 0) + por_categoria.get("configuracion", 0)

    return {
        "directorio": str(model_dir),
        "parametros_denominador": int(parametros),
        "conteo_parametros": conteo,
        "n_archivos": len(archivos),
        "bytes_totales": int(total_bytes),
        "bits_por_parametro": {
            "todo": bpp(total_bytes),
            "tensores_y_su_indice": bpp(ambito_tensores),
            "tensores_tokenizador_y_config": bpp(ambito_servible),
        },
        "bytes_por_categoria": {k: int(v) for k, v in sorted(por_categoria.items())},
        "bits_por_parametro_por_categoria": {k: bpp(v) for k, v in sorted(por_categoria.items())},
        "archivos": archivos,
        "declaracion": {
            "numerador": (
                "suma de los tamanos en disco de TODOS los archivos regulares del "
                "directorio, recursivamente. Incluye las cabeceras de los contenedores "
                "(las de safetensors van dentro del tamano del propio .safetensors), el "
                "tokenizador completo, los archivos de configuracion, los indices de "
                "tensores, las escalas y correcciones que esten almacenadas como "
                "tensores, y los archivos de procedencia. Se excluye unicamente "
                ".DS_Store, que es basura del sistema de archivos."
            ),
            "denominador": (
                "numero de parametros del modelo de referencia sin cuantizar, leido de "
                "las cabeceras safetensors sin cargar pesos. Los tensores atados se "
                "cuentan una sola vez."
            ),
            "ambitos": {
                "todo": "cifra de titular; es la que debe citarse",
                "tensores_y_su_indice": "solo los contenedores de pesos y su indice",
                "tensores_tokenizador_y_config": "lo minimo para servir el modelo, sin procedencia",
            },
            "no_incluye": (
                "el codigo del decodificador o del nucleo de inferencia, que no esta en "
                "el directorio. Si una representacion necesita un decodificador propio "
                "que el control no necesita, esa asimetria debe declararse aparte: este "
                "contador no puede verla."
            ),
            "cautela": (
                "bits/parametro de un directorio es el tamano de la representacion "
                "almacenada. No es huella de memoria al servir, ni velocidad, ni energia."
            ),
        },
    }
