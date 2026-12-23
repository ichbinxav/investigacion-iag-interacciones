"""A corrupted table must make the recorded proof fail."""
from pathlib import Path
import tempfile,subprocess,sys,numpy as np
wd=Path.cwd()
with tempfile.TemporaryDirectory() as work:
 p=Path(work)
 for name in ['certificate.cc','replay7.py','witness7.npz','head_pkg25_joint.json']:
    (p/name).symlink_to(wd/name)
 d=np.load('mass_pkg25_joint.npz');Z=d['Z'];H=d['H']
 j,k=np.argwhere(np.load('witness7.npz')['d0'])[0]
 H[j,k]+=10
 np.savez(p/'mass_pkg25_joint.npz',Z=Z,H=H)
 r=subprocess.run([sys.executable,'replay7.py'],cwd=p,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 assert r.returncode!=0 and 'AssertionError: (0, 7,' in r.stderr.decode(),r.stderr.decode()
 print('First-round exclusion rejected after deliberately changing H',j,k)
