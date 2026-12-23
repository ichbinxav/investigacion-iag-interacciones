import typst,sys
from pathlib import Path
Path('output/pdf').mkdir(parents=True,exist_ok=True)
src=Path('Budgeted_Necessity.typ')
try:
 data,warnings=typst.compile_with_warnings(str(src),root=str(Path.cwd()))
 for w in warnings[:10]:print('warning',w, getattr(w,'diagnostic','')[:250])
 Path("output/pdf/Budgeted_Necessity.pdf").write_bytes(data)
 print('bytes',len(data))
except Exception as e:
 print(str(e),getattr(e,'diagnostic','')[:3200])
 sys.exit(1)
