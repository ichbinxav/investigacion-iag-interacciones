from pathlib import Path
import json,sys
def page(out,root=Path('.')):
 objs={name:json.load(open(root/f'{file}.json')) for name,file in [('analysis','outcomes'),('holdout','confirmation'),('boot','resampling'),('refine','refine'),('cross','contrast'),('pool','pooled')]}
 content=Path('page.tpl').read_text().replace('__DATA__',json.dumps(objs,ensure_ascii=False,separators=(',',':'),allow_nan=False))
 Path(out).write_text(content)
if __name__=='__main__':page(sys.argv[1] if len(sys.argv)>1 else 'WeightLab_11_Orbitas.html')
