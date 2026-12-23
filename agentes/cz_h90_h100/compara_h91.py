import json,sys
P,R=sys.argv[1:3]
def strip(o):
    if isinstance(o,dict):return {k:strip(v) for k,v in o.items() if not (k=='ns' or k.endswith('_ns'))}
    if isinstance(o,list):return [strip(x) for x in o]
    return o
def rows(f):return [json.dumps(strip(r),sort_keys=True) for r in json.load(open(f))['rows']]
for a,b in [('automata_final.json','auto.json'),('active_final.json','act.json'),('struct_final.json','st.json'),('seq_final.json','seq.json'),('join_wide.json','joinw.json')]:
    x=rows(P+'/'+a);y=rows(R+'/'+b);s=set(x)
    print(a,'publicadas',len(x),'repetidas',len(y),'identicas',sum(r in s for r in y))
