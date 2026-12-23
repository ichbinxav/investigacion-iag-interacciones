from pathlib import Path
src=Path('kv.py').read_text().replace('new.npy','extra.npy').replace('(-1,0,0.0001,0.001)','(-1,0,0.001)')
for i in range(0,24,4):
 for bits in (2,4):
    code=src
    if bits==4:code=code.replace('(-1,0,0.001)','(-1,)').replace('/3).astype','/15).astype').replace('clip(0,3)','clip(0,15)').replace('np.arange(2)','np.arange(4)').replace('64,2)@[1,2]','64,4)@[1,2,4,8]').replace('==1920','==3712')
    import gc;gc.collect()
    exec(code.replace('[:4]',f'[{i}:{i+4}]').replace('kv.csv',f'test{bits}_{i}.csv').replace('kv.json',f'test{bits}_{i}.json'),{})
