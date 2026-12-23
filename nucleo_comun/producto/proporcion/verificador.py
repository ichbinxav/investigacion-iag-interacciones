"""Verificador del certificado «basta» (solo biblioteca estándar, solo enteros).
uso: python3 verificador.py problema.json certificado.json
El problema lo pone el CLIENTE; el certificado, el proveedor. No se fía de nada de lo que diga el certificado."""
import hashlib, json, sys
MAX = 2**53 - 1
class No(Exception): pass
def exige(c, m):
    if not c: raise No(m)
def ent(v, lo=-MAX, hi=MAX):
    exige(type(v) is int and lo <= v <= hi, 'entero no válido'); return v
def sha(b): return hashlib.sha256(b).digest()

def filas(p, resp):
    """Obligaciones: lista de (indices, pesos, umbral, positiva). Positiva: suma >= umbral. Negativa: suma <= umbral-1."""
    n = p['n']
    if p['tipo'] == 'ventanas':
        w, k = ent(p['ancho'], 1, n), ent(p['k']); m = n - w + 1
        exige(type(resp) is str and len(resp) == m and set(resp) <= {'0', '1'}, 'respuesta con otra forma')
        return [(range(s, s + w), [1] * w, k, resp[s] == '1') for s in range(m)]
    if p['tipo'] == 'umbrales':
        F = p['filas']; exige(type(resp) is str and len(resp) == len(F) and set(resp) <= {'0', '1'}, 'respuesta con otra forma')
        for f in F:
            exige(len(f['i']) == len(f['w']) == len(set(f['i'])), 'fila mal formada')
            for i, a in zip(f['i'], f['w']): ent(i, 0, n - 1); ent(a)
        return [(f['i'], f['w'], ent(f['t']), r == '1') for f, r in zip(F, resp)]
    if p['tipo'] == 'argmax':                      # gana el mayor; en empate, la clase de número menor
        W, b = p['W'], p['b']; c = ent(resp, 0, len(W) - 1); out = []
        exige(len(b) == len(W) and all(len(f) == n for f in W), 'modelo mal formado')
        for f in W + [b]:
            for a in f: ent(a)
        for r in range(len(W)):
            if r != c: out.append((range(n), [x - y for x, y in zip(W[c], W[r])], b[r] - b[c] + (1 if r < c else 0), True))
        return out
    raise No('tipo desconocido')

def lecturas(p, cert, n, dom):
    x = {}
    for q in cert['leido']:
        exige(type(q) is list and len(q) == 2, 'lectura mal formada'); i = ent(q[0], 0, n - 1); exige(i not in x, 'lectura repetida')
        x[i] = ent(q[1], dom[i][0], dom[i][1])
    if 'raiz' in p:                                # datos guardados y sellados de antemano (árbol de Merkle con sal)
        A = cert['ancla']; exige(len(A) == len(cert['leido']), 'faltan pruebas de origen'); prof = 0
        while 2**prof < n: prof += 1
        for (i, v), (sal, cam) in zip(cert['leido'], A):
            exige(len(cam) == prof, 'camino mal formado'); h = sha(b'h' + f'{i}|{v}|{sal}'.encode()); j = i
            for s in cam: s = bytes.fromhex(s); exige(len(s) == 32, 'camino mal formado'); h = sha(b'n' + (s + h if j & 1 else h + s)); j >>= 1
            exige(h.hex() == p['raiz'], 'la lectura no está en los datos sellados')
    return x

def lineal(p, cert):
    n = ent(p['n'], 1, 10**7); d = p['dominio']; dom = [d] * n if type(d[0]) is int else d; c = p['costes']; c = [c] * n if type(c) is int else c
    exige(len(dom) == len(c) == n, 'problema mal formado')
    for a in dom if type(d[0]) is not int else [d]: exige(ent(a[0]) <= ent(a[1]), 'dominio vacío')
    for a in c: ent(a, 1)
    x = lecturas(p, cert, n, dom); F = filas(p, cert['respuesta']); S = cert['suelo']; D = ent(S['den'], 1); L = ent(S['L'], 0); y = {}
    for j, v in S['y']: exige(ent(j, 0, len(F) - 1) not in y, 'peso repetido'); y[j] = ent(v, 0)
    carga = [0] * n; dual = 0
    for j, (I, W, t, pos) in enumerate(F):
        yj = y.get(j, 0); falta = 0; base = 0      # base: el peor valor posible sin leer nada
        for i, w in zip(I, W):
            lo, hi = dom[i]
            if not pos: w = -w
            peor = w * lo if w > 0 else w * hi; base += peor
            a = w * x[i] - peor if i in x else abs(w) * (hi - lo)     # lo que aporta leer i; si no se leyó, lo máximo que podría aportar
            if i in x: falta += a
            if yj: carga[i] += a * yj
        b = (t if pos else 1 - t) - base
        exige(falta >= b, f'NO BASTA: la obligación {j} sigue abierta'); dual += b * yj
    dual -= sum(max(0, s - ci * D) for s, ci in zip(carga, c))
    exige((L - 1) * D < dual or L == 0, 'SUELO FALSO: los pesos no prueban ese L')
    Q = sum(c[i] for i in x); return dict(basta=True, coste_leido=Q, coste_total=sum(c), suelo=L, minimo_exacto=Q == L)

def riesgo(p, cert):
    """Riesgo sobre N casos sellados, muestra de tamaño n fijado de antemano, con repetición y sorteada con la semilla."""
    N, n = ent(p['N'], 1), ent(p['n'], 1, 10**6); a, b = p['riesgo']; da, db = p['delta']
    exige(0 <= ent(a) < ent(b, 1) and 0 < ent(da) < ent(db, 1), 'problema mal formado')
    R = cert['registro']; exige(len(R) == n, 'la muestra no tiene el tamaño fijado'); f = 0
    for k, q in enumerate(R):
        exige(len(q) == 2 and ent(q[0]) == int.from_bytes(sha(f"{p['semilla']}|{k}".encode()), 'big') % N, 'ese caso no es el sorteado'); f += ent(q[1], 0, 1)
    m = a * N // b + 1; exige(m <= N, 'riesgo trivial'); z = N - m   # m: menor número de casos malos que incumple
    t = z**n; s = t; 
    if z == 0: s = 1 if f >= n else 0
    else:
        for k in range(f): t = t * (n - k) * m // ((k + 1) * z); s += t
    exige(s * db <= da * N**n, 'NO BASTA: la muestra no prueba ese riesgo')
    lo, hi = 1, n                                  # menor muestra que podría probarlo, aun sin ver fallos
    while lo < hi:
        h = (lo + hi) // 2; lo, hi = (lo, h) if z**h * db <= da * N**h else (h + 1, hi)
    return dict(basta=True, muestra=n, fallos=f, suelo_muestra=lo)

def verifica(pb, cb):
    try:
        p, c = json.loads(pb), json.loads(cb)
        exige(p['formato'] == 'basta-problema/1' and c['formato'] == 'basta-certificado/1', 'formato')
        exige(c['problema_sha256'] == sha(pb).hex(), 'el certificado es de otro problema')
        return True, (riesgo if p['tipo'] == 'riesgo' else lineal)(p, c)
    except No as e: return False, str(e)
    except Exception as e: return False, 'mal formado: ' + type(e).__name__
if __name__ == '__main__':
    ok, r = verifica(open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read()); print('ACEPTADO' if ok else 'RECHAZADO', json.dumps(r, ensure_ascii=False)); sys.exit(not ok)
