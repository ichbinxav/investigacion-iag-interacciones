from evalmix import *
# Never use previously cached activations or partially supplied checkpoints.
m=json.loads(Path('mix_manifest.json').read_text())
assert len(m)==30
for key,(n,h) in m.items():
 p=root/key
 if not p.is_file() or p.stat().st_size!=n or digest(p)!=h:raise ValueError(key)
if list(root.glob('mix*.npy')):raise ValueError('Use a clean weights directory')
expected=json.loads(Path('mix_language.json').read_text())
run()
actual=json.loads(Path('mix_language.json').read_text())
for k in ('pred','truth'):assert expected[k]==actual[k]
np.testing.assert_allclose(actual['loss'],expected['loss'],atol=0.005)
