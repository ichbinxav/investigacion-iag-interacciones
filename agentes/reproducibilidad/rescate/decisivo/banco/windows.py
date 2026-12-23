"""Congelacion de conjuntos de ventanas de evaluacion.

Un "conjunto de ventanas" es un array int64 de forma (n, L+1): cada fila aporta
L predicciones (entrada = primeros L tokens, etiquetas = ultimos L). Se congela
una sola vez por (particion, tokenizador, n, L, politica) y se guarda con su
huella SHA-256. Todos los modelos que se comparan leen exactamente el mismo
archivo, de modo que la comparacion es **emparejada por ventana**.

Puntos del protocolo que se respetan aqui:
  * sin filtrado de vocabulario: se evaluan todas las posiciones, cualquiera
    que sea el identificador de la etiqueta;
  * particiones separadas (cal / dev / test), cada una con su propia huella;
  * la revision del dataset y la huella de los .jsonl de origen quedan dentro
    del archivo congelado.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from .hashing import sha_file, sha_json, sha_tokens

SPLITS = ("cal", "dev", "test")


@dataclass
class WindowSet:
    split: str
    tokens: np.ndarray          # (n, L+1) int64
    sha256: str                 # huella de los tokens
    meta: Dict[str, Any]

    @property
    def n_windows(self) -> int:
        return int(self.tokens.shape[0])

    @property
    def length(self) -> int:
        return int(self.tokens.shape[1] - 1)

    @property
    def n_predictions(self) -> int:
        return self.n_windows * self.length


def _read_texts(jsonl: Path) -> List[str]:
    textos = []
    with jsonl.open(encoding="utf-8") as f:
        for linea in f:
            if not linea.strip():
                continue
            t = json.loads(linea)["text"]
            if t:
                textos.append(t)
    if not textos:
        raise RuntimeError("particion vacia: %s" % jsonl)
    return textos


def freeze(
    data_dir,
    split: str,
    tokenizer_dir,
    n_windows: int,
    length: int,
    out_path,
    join: str = "\n\n",
    offset: int = 0,
) -> WindowSet:
    """Tokeniza la particion completa y recorta las ventanas.

    `offset` desplaza el inicio en tokens; permite extraer conjuntos disjuntos
    de la misma particion (util para el calculo de potencia con mas ventanas)
    sin reutilizar tokens ya evaluados.
    """
    from transformers import AutoTokenizer

    data_dir = Path(data_dir)
    jsonl = data_dir / (split + ".jsonl")
    if not jsonl.is_file():
        raise FileNotFoundError(jsonl)
    if split not in SPLITS:
        raise ValueError("particion desconocida: %s" % split)

    textos = _read_texts(jsonl)
    tok = AutoTokenizer.from_pretrained(
        str(tokenizer_dir), local_files_only=True, trust_remote_code=False
    )
    ids = tok(
        join.join(textos), add_special_tokens=False, return_attention_mask=False
    )["input_ids"]

    necesarios = offset + n_windows * (length + 1)
    if len(ids) < necesarios:
        raise RuntimeError(
            "la particion '%s' solo rinde %d tokens; hacen falta %d "
            "(offset %d + %d ventanas x %d)"
            % (split, len(ids), necesarios, offset, n_windows, length + 1)
        )

    arr = np.asarray(ids[offset:necesarios], dtype=np.int64).reshape(n_windows, length + 1)
    sha = sha_tokens(arr)

    manifest_origen = data_dir / "manifest.json"
    meta = {
        "particion": split,
        "jsonl": str(jsonl),
        "jsonl_sha256": sha_file(jsonl),
        "filas_texto": len(textos),
        "manifest_origen": json.loads(manifest_origen.read_text()) if manifest_origen.is_file() else None,
        "tokenizador": str(Path(tokenizer_dir)),
        "tokenizador_sha256": sha_file(Path(tokenizer_dir) / "tokenizer.json"),
        "tokenizador_clase": type(tok).__name__,
        "vocab_size": int(len(tok)),
        "n_ventanas": int(n_windows),
        "longitud": int(length),
        "predicciones": int(n_windows * length),
        "offset_tokens": int(offset),
        "tokens_disponibles": int(len(ids)),
        "separador": join,
        "add_special_tokens": False,
        "filtro_vocabulario": "ninguno: se puntuan todas las posiciones",
        "sha256_tokens": sha,
    }
    meta["sha256_config"] = sha_json(
        {k: meta[k] for k in (
            "particion", "jsonl_sha256", "tokenizador_sha256", "n_ventanas",
            "longitud", "offset_tokens", "separador",
        )}
    )

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out_path, tokens=arr, meta=np.array(json.dumps(meta, ensure_ascii=False))
    )
    return WindowSet(split=split, tokens=arr, sha256=sha, meta=meta)


def load(path) -> WindowSet:
    """Carga un conjunto congelado y **verifica** su huella de tokens."""
    path = Path(path)
    with np.load(path, allow_pickle=False) as z:
        arr = np.ascontiguousarray(z["tokens"].astype(np.int64))
        meta = json.loads(str(z["meta"]))
    sha = sha_tokens(arr)
    if sha != meta["sha256_tokens"]:
        raise RuntimeError(
            "ABORTADO: %s esta corrupto. Huella declarada %s, recalculada %s."
            % (path, meta["sha256_tokens"], sha)
        )
    return WindowSet(split=meta["particion"], tokens=arr, sha256=sha, meta=meta)
