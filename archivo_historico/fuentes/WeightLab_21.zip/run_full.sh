#!/usr/bin/env bash
# Full Qwen replay, NOT a GPU deployment benchmark. Requires old WeightLab_19.zip.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
old="$(realpath "${1:?Usage: run_full.sh WeightLab_19.zip NEW_DIRECTORY [prepare-only]}")"
work="${2:?Choose new directory}"
mode="${3:-run}"
mkdir "$work"
work="$(realpath "$work")"
python3 - "$old" "$work" "$here" <<'PY'
import sys,pathlib,zipfile,shutil
old,work,here=map(pathlib.Path,sys.argv[1:])
with zipfile.ZipFile(old) as z:
    for m in z.infolist():
        p=pathlib.PurePosixPath(m.filename)
        if p.is_absolute() or '..' in p.parts:raise ValueError(p)
    z.extractall(work)
# Keep original codec as a separate reference. Old format is unchanged.
shutil.copyfile(work/'tc19.cpp',work/'tc19_original.cpp')
shutil.copyfile(here/'tc21.cpp',work/'tc19.cpp')
# Isolate legacy /tmp paths, so concurrent jobs cannot overwrite each other's models.
(work/'jobtmp').mkdir()
for p in work.glob('*.py'):
    s=p.read_text()
    p.write_text(s.replace('/tmp/',str(work/'jobtmp')+'/'))
# Save historical losses separate from new outputs.
for name in ['scores19.npz','awloss.npz','results19.txt','pack19.log','audit19.txt','distill19.npy']:
    p=work/name
    if p.exists():p.rename(work/('historical_'+name))
for p in work.glob('learn19_*.npz'):p.unlink()
PY
if [[ "$mode" == "prepare-only" ]]; then echo "Prepared: $work"; exit 0; fi
cd "$work"
# Fail early if free space is too low. 35 GiB recommended for downloads and output.
python3 - <<'PY'
import shutil
import numpy,scipy
if shutil.disk_usage('.').free<35*1024**3:raise SystemExit('Need at least 35 GiB available')
PY
bash run19.sh 2>&1 | tee full21.log
# Historical vs re-run candidates. Same corpus, not independent.
python3 - <<'PY' | tee comparison21.json
import numpy as np,json
out={}
for name,p in [('old','historical_scores19.npz'),('new','scores19.npz')]:
 a=np.load(p);l=a['loss'];ix=l[:,:,:48].mean(2).argmin(1);c=l[np.arange(8),ix]
 win=2+c[2:,:48].mean(1).argmin()
 out[name]={'selected_variant':int(win),'old_window_ppl':float(np.exp(c[win,48:192].mean())), 'additional_all_windows_ppl':float(np.exp(c[win,192:].mean())), 'tc4_additional_all_windows_ppl':float(np.exp(c[1,192:].mean()))}
print(json.dumps(out,indent=2))
PY
