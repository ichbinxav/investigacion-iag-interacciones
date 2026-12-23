from pathlib import Path
import subprocess as sp
import zipfile
repo=['bemc22/AdaHSI','douglasyao/FR-Perturb','toto9820/Rateless-Set-Reconciliation-with-Listing-Guarantees','Hanyuyuan6/SHSI','ShalekLab/compressed_screening','google-research/group_testing','yangl1996/riblt']
for r in repo:
    n=r.split('/')[-1]
    rev=Path('revisions.txt').read_text().split(n+'.zip\n')[1].splitlines()[0]
    name=n+'.zip'
    sp.run(['curl','-fLsS','https://codeload.github.com/'+r+'/zip/'+rev,'-o',name],check=True)
    with zipfile.ZipFile(name) as a:
        assert a.comment.decode().strip()==rev
        a.extractall()
    folder=Path(n+'-'+rev)
    folder.rename(n+('-master' if n in ('compressed_screening','group_testing','riblt') else '-main'))
