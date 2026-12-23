import json
from pathlib import Path
from reconstructed.bench import main
if __name__=='__main__':
    out=main(); p=Path(__file__).parent/'results'/'reconstructed.json'; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))
