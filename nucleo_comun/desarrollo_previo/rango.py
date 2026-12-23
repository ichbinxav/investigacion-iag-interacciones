import collections, banco as B
ad = B.app('documentos'); D, _ = B.reparto('documentos', ad)
print('documentos por pregunta', collections.Counter(len(ad.R[i]['d']) for i in D).most_common(12))
c = collections.Counter(); ej = []
for i in D:
    o, b, *_ = ad.pre(i); h = ad.R[i]['hace']; p = max(o.index(j) for j in h) + 1; c[p, len(o)] += 1
    if p == len(o) == 10 and len(ej) < 5: ej.append((ad.R[i]['id'], ad.R[i]['q'], [(ad.R[i]['t'][j], round(b[j], 2), j in h, ad.R[i]['d'][j][:70]) for j in o]))
print(sorted(c.items(), key=lambda x: -x[1])[:14])
for e in ej[:3]: print(*e[:2]); [print('    ', x) for x in e[2]]
