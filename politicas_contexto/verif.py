import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, json, os
camp=common.CAMP
for m in ['L','full']:
    mine=common.read_lines(f'probe/{m}.jsonl')
    theirs=common.read_lines(os.path.join(camp,m+'.jsonl'))
    ok=0; bad=[]
    for k,v in mine.items():
        t=theirs.get(k)
        if t is None: bad.append((k,'missing')); continue
        same=all(v[f]==t[f] for f in ['answer','em','f1','input','output','prompt_sha256'])
        if same: ok+=1
        else: bad.append((k,{f:(v[f],t[f]) for f in ['answer','em','input','output','prompt_sha256'] if v[f]!=t[f]}))
    print(m,'identical',ok,'of',len(mine))
    for b in bad[:5]: print('  ',b)
