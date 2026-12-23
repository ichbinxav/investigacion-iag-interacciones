"""Huellas SHA-256 de archivos, arrays y configuraciones.

Compatible con Python 3.9 (no usa hashlib.file_digest).
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, Iterable

CHUNK = 1 << 20


def sha_file(path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(CHUNK), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def sha_tokens(arr) -> str:
    """Huella de un array de tokens.

    Se normaliza a int64 contiguo en orden C antes de hashear, de forma que la
    huella depende solo de los identificadores y de la forma, nunca del dtype
    con el que se guardara ni del orden de memoria.
    """
    import numpy as np

    a = np.ascontiguousarray(np.asarray(arr, dtype=np.int64))
    h = hashlib.sha256()
    h.update(("shape=" + "x".join(str(d) for d in a.shape) + ";").encode())
    h.update(a.tobytes(order="C"))
    return h.hexdigest()


def sha_json(obj: Any) -> str:
    """Huella canonica de una estructura JSON (claves ordenadas, sin espacios)."""
    return sha_bytes(
        json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    )


def sha_code(paths: Iterable[Path]) -> Dict[str, str]:
    """Huella de cada archivo de codigo, con ruta relativa al paquete."""
    out: Dict[str, str] = {}
    for p in sorted(Path(x) for x in paths):
        out[p.name] = sha_file(p)
    return out


def code_fingerprint() -> Dict[str, Any]:
    """Huellas de todos los modulos de este paquete y del paquete completo."""
    here = Path(__file__).resolve().parent
    files = sorted(here.glob("*.py"))
    per_file = {p.name: sha_file(p) for p in files}
    return {
        "directorio": str(here),
        "archivos": per_file,
        "sha256_conjunto": sha_json(per_file),
    }


def atomic_write_text(path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def write_json(path, obj: Any) -> None:
    atomic_write_text(path, json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False))


def read_json(path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))
