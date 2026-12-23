import os
from pathlib import Path
src=Path(os.environ.get("WLSRC","raw")).absolute()
out=Path(os.environ.get("WLOUT","packed")).absolute()
src.mkdir(exist_ok=True,parents=True)
out.mkdir(exist_ok=True,parents=True)
