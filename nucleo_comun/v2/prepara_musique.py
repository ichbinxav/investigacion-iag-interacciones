import sys, json
D = sys.argv[1]
for f in ('train', 'dev'):
    n = 0; pasos = {}; par = set(); claves = None
    for l in open(f'{D}/musique/musique_ans_v1.0_{f}.jsonl'):
        r = json.loads(l); n += 1; claves = claves or sorted(r); par.add(len(r['paragraphs'])); k = len(r.get('question_decomposition', [])); pasos[k] = pasos.get(k, 0) + 1
    print('musique', f, n, '| párrafos por pregunta', sorted(par), '| pasos', dict(sorted(pasos.items())), '| campos', claves)
