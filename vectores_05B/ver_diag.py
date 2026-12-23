import json,glob
for f in sorted(glob.glob('out/diag_*json'),key=lambda f:(f.split('_b2_')[-1],f)): print(f[21:-5].ljust(34),round(json.load(open(f))['ppl'],3))
