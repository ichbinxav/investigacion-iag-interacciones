#!/usr/bin/env python3
"""Verify the bundled files and restore the WeightLab 27 working tree."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent

def verify_manifest(root, name="SHA256SUMS"):
    lines = (root / name).read_text(encoding="utf-8").splitlines()
    for line in lines:
        expected, relative = line.split("  ", 1)
        path = (root / relative).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError(f"Ruta fuera del paquete: {relative}")
        with path.open("rb") as file:
            actual = hashlib.file_digest(file, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 incorrecto: {path}")
    print(f"SHA-256 verificado para {len(lines)} archivos en {root}")

def restore(destination):
    verify_manifest(ROOT, "SHA256SUMS_traspaso")
    destination.mkdir(parents=True, exist_ok=False)
    package = ROOT / "paquetes" / "WeightLab_27.zip"
    with zipfile.ZipFile(package) as archive:
        for member in archive.infolist():
            if not (destination / member.filename).resolve().is_relative_to(destination):
                raise ValueError(f"Ruta inválida del ZIP: {member.filename}")
        archive.extractall(destination)
    verify_manifest(destination)
    for checkpoint in (ROOT / "reanudacion").glob("*-27.npz"):
        shutil.copyfile(checkpoint, destination / "WL27" / checkpoint.name)
    print(f"Árbol restaurado en {destination}")
    try:
        import numpy
    except ImportError:
        print("Instala NumPy para ejecutar WL27/verify.py. La integridad de archivos ya está verificada.")
    else:
        subprocess.run([sys.executable, "verify.py"], cwd=destination / "WL27", check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, default=ROOT / "trabajo")
    args = parser.parse_args()
    restore(args.destino.resolve())
