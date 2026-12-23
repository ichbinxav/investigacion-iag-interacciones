import gzip, json
A='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
B='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/Leonardo_LXVIII/questions.jsonl.gz'
a=[json.loads(l) for l in gzip.open(A,'rt',encoding='utf-8')]
b=[json.loads(l) for l in gzip.open(B,'rt',encoding='utf-8')]
print(len(a),len(b))
print('keys a',sorted(a[0]), 'keys b', sorted(b[0]))
print('plans a',sorted(a[0]['plans']))
print('plans b',sorted(b[0]['plans']))
da={s['id']:s for s in a}; db={s['id']:s for s in b}
print('same ids', set(da)==set(db))
diff=0; fields=set()
for k in da:
    if da[k]!=db[k]:
        diff+=1
        for f in set(da[k])|set(db[k]):
            if da[k].get(f)!=db[k].get(f): fields.add(f)
print('rows differing',diff,'fields',fields)
# plan-level differences
pd=set()
for k in da:
    for m in set(da[k]['plans'])&set(db[k]['plans']):
        if sorted(map(tuple,da[k]['plans'][m]))!=sorted(map(tuple,db[k]['plans'][m])): pd.add(m)
print('plans differing', sorted(pd))
