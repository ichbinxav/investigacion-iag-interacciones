import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common
a=common.read_lines('bt2/G.jsonl')
for B in ['8','16']:
    b=common.read_lines(f'bt{B}/G.jsonl')
    same_ans=sum(a[k]['answer']==b[k]['answer'] for k in a)
    same_in=sum(a[k]['input']==b[k]['input'] for k in a)
    same_out=sum(a[k]['output']==b[k]['output'] for k in a)
    dem=sum(a[k]['em']!=b[k]['em'] for k in a)
    print(f'batch{B}: answer iguales {same_ans}/{len(a)}  input iguales {same_in}  output iguales {same_out}  EM discrepantes {dem}')
    diff=[k for k in a if a[k]['answer']!=b[k]['answer']][:3]
    for k in diff: print('   ', repr(a[k]['answer'])[:70],'||',repr(b[k]['answer'])[:70])
