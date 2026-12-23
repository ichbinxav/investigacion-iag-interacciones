from layer7 import *
folder=Path('larger/hold');folder.mkdir(exist_ok=True)
for k in sys.argv[2:]:
 tag=k.replace('four','') or 'plain';bits=4 if 'four' in k else 2.5
 measure(tag,bits,folder,False)
 name='first_'+tag+str(bits)+'.json'
 f=folder.parent/name
 if f.exists():
    assert json.load(f.open())['sha256']==json.load((folder/name).open())['sha256']
    print('identical',name,flush=True)
