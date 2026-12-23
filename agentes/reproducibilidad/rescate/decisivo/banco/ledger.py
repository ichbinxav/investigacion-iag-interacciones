"""Registro inmutable de huellas de particiones.

Requisito 2 del encargo: las particiones son separadas y su huella SHA-256 de
tokens queda registrada; si una ejecucion posterior produce una huella distinta
para la misma particion, el banco **aborta**. El registro es append-only: una
entrada nunca se reescribe, solo se compara.
"""
from __future__ import annotations

import datetime as _dt
from pathlib import Path
from typing import Any, Dict

from .hashing import read_json, write_json


class LedgerConflict(RuntimeError):
    """La huella observada no coincide con la ya registrada."""


class Ledger:
    def __init__(self, path):
        self.path = Path(path)
        self.data: Dict[str, Any] = (
            read_json(self.path) if self.path.is_file() else {"entradas": {}}
        )

    def _save(self) -> None:
        write_json(self.path, self.data)

    def check_and_record(self, clave: str, sha256: str, detalle: Dict[str, Any]) -> str:
        """Registra `sha256` bajo `clave`, o aborta si ya hay otra distinta.

        Devuelve "nueva" o "confirmada".
        """
        prev = self.data["entradas"].get(clave)
        if prev is None:
            self.data["entradas"][clave] = {
                "sha256": sha256,
                "primera_vez": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
                "detalle": detalle,
            }
            self._save()
            return "nueva"
        if prev["sha256"] != sha256:
            raise LedgerConflict(
                "ABORTADO: la particion '%s' ya estaba registrada con huella de tokens\n"
                "  registrada: %s  (%s)\n"
                "  observada : %s\n"
                "  detalle registrado: %r\n"
                "  detalle observado : %r\n"
                "Los tokens evaluados han cambiado entre ejecuciones. No se compara nada."
                % (clave, prev["sha256"], prev["primera_vez"], sha256, prev["detalle"], detalle)
            )
        return "confirmada"

    def get(self, clave: str):
        return self.data["entradas"].get(clave)
