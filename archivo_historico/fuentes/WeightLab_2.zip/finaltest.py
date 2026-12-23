from evaluate import *
if not os.path.exists('alice.npy'):
 t=Tokenizer.from_file('/tmp/tokenizer.json');a=open('/tmp/alice.txt').read()
 ids=np.array([t.encode(a[i:i+2500]).ids[:129] for i in range(12000,132000,5000)]);np.save('alice.npy',ids)
ids=np.load('alice.npy')
for m in sys.argv[1:]:
 run(m,ids);os.replace(m+'.json','alice_'+m+'.json')
