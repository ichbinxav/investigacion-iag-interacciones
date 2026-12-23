#!/usr/bin/env python3
"""Piloto de revisión humana por tandas. Solo usa la biblioteca estándar de Python (3.9 o posterior).

  python3 revision.py planificar --casos 400 --tolerancia 0.02     cuántos casos hay que revisar
  python3 revision.py iniciar   CARPETA                            crea la carpeta de un cliente
  python3 revision.py preparar  CARPETA TANDA                      lotes/lote_TANDA.csv -> colas/cola_TANDA.csv
  python3 revision.py cerrar    CARPETA TANDA                      lee la cola rellena; pide árbitro si hay discrepancias
  python3 revision.py aprender  CARPETA                            tras la semana 1: tabla por tipo; congela la regla
  python3 revision.py certificar CARPETA SEMANA                    emite certificados/certificado_semana_N.md

Los CSV usan punto y coma y UTF-8, y se abren con Excel. Se aceptan decimales con coma.
"""
import argparse, csv, hashlib, io, json, math, os, random, secrets, sys, datetime

# ---------- Estadística ----------
def cola_binomial(k, n, p):
    """P(X <= k) con X binomial(n, p)."""
    if k >= n or p <= 0: return 1.0
    if p >= 1: return 0.0
    a, b = math.log(p), math.log1p(-p)
    return min(1.0, math.fsum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * a + (n - i) * b) for i in range(k + 1)))

def limite_superior(k, n, alfa):
    """Clopper-Pearson: la mayor tasa compatible con k fallos en n casos."""
    if n == 0 or k >= n: return 1.0
    lo, hi = k / n, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        if cola_binomial(k, n, m) > alfa: lo = m
        else: hi = m
    return hi

def limite_inferior(k, n, alfa): return 0.0 if k == 0 or n == 0 else 1 - limite_superior(n - k, n, alfa)

def cota_errores(k, tandas, alfa, sens=1.0):
    """Máximo de errores que quedan, ya corregidos los k encontrados, en el resto no elegido a propósito.
    tandas = [(resto M_t, muestra al azar a_t)], con la regla fijada antes de sortear las muestras. Demostración en INFORME.md."""
    M, n = sum(m for m, _ in tandas), sum(a for _, a in tandas)
    if M == 0: return 0
    if n == 0 or sens <= 0 or any(a == 0 and m > 0 for m, a in tandas): return M
    if all(a == m for m, a in tandas) and sens == 1: return 0                       # se ha revisado todo
    f = min(a / m for m, a in tandas if m)
    p = min(1.0, max(limite_superior(k, n, alfa), (k + 1) / n))                       # (k+1)/n: condición del teorema de Hoeffding
    return max(0, min(M, math.floor(n * p / (f * sens) + 1e-9) - k))

# ---------- Prioridad ----------
def logit(c): c = min(max(c, 1e-3), 1 - 1e-3); return math.log(c / (1 - c))

class Regla:
    """Probabilidad de error según confianza y tipo de caso. Sin datos equivale a 1 - confianza."""
    def __init__(self, tipos=(), w=None): self.t = {s: i for i, s in enumerate(tipos)}; self.w = w or [0.0, -1.0] + [0.0] * (2 * len(self.t))
    def _x(self, conf, tipo):
        z = logit(conf); x = {0: 1.0, 1: z}; i = self.t.get(tipo)
        if i is not None: x[2 + 2 * i] = 1.0; x[3 + 2 * i] = z / 3
        return x
    def p(self, conf, tipo): e = sum(self.w[i] * v for i, v in self._x(conf, tipo).items()); return 1 / (1 + math.exp(-max(-30, min(30, e))))
    @classmethod
    def aprender(cls, datos):
        """datos = [(confianza, tipo, error 0/1)]. Regresión logística encogida hacia 1 - confianza (Newton)."""
        r = cls(sorted({t for _, t, _ in datos})); d = len(r.w); base = r.w[:]; pen = [0.1, 1.0] + [0.5, 1.0] * len(r.t)
        X = [(r._x(c, t), y) for c, t, y in datos]
        def coste(w):
            s = sum(p / 2 * (a - b) ** 2 for p, a, b in zip(pen, w, base))
            for x, y in X: e = sum(w[i] * v for i, v in x.items()); s += (max(e, 0) + math.log1p(math.exp(-abs(e)))) - y * e
            return s
        act = coste(r.w)
        for _ in range(40):
            g = [pen[i] * (r.w[i] - base[i]) for i in range(d)]; H = [[pen[i] if i == j else 0.0 for j in range(d)] for i in range(d)]
            for x, y in X:
                e = sum(r.w[i] * v for i, v in x.items()); p = 1 / (1 + math.exp(-max(-30, min(30, e)))); q = p * (1 - p)
                for i, v in x.items():
                    g[i] += (p - y) * v
                    for j, u in x.items(): H[i][j] += q * v * u
            paso = resolver(H, g); t = 1.0
            while t > 1e-6:
                w = [a - t * b for a, b in zip(r.w, paso)]; c = coste(w)
                if c <= act: break
                t /= 2
            else: break
            fin = act - c < 1e-8; r.w, act = w, c
            if fin: break
        return r

def resolver(A, b):
    n = len(b); A = [f[:] + [v] for f, v in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i])); A[i], A[p] = A[p], A[i]
        for k in range(i + 1, n):
            m = A[k][i] / A[i][i]
            if m:
                for j in range(i, n + 1): A[k][j] -= m * A[i][j]
    x = [0.0] * n
    for i in reversed(range(n)): x[i] = (A[i][n] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
    return x

def elegir(casos, cupo, azar, regla, tabla, rng):
    """casos = [(id, tipo, confianza)]; tabla[tipo] = (coste, siempre). Devuelve dirigidos {id: motivo}, muestra al azar y tamaño del resto.
    Orden: 1) los de «siempre persona», quepan o no; 2) mayor daño esperado hasta agotar el cupo dirigido; 3) sorteo entre TODO el resto."""
    coste = lambda t: tabla[t][0] if t in tabla else max([v[0] for v in tabla.values()] or [1])       # tipo desconocido: el coste mayor
    siempre = lambda t: tabla[t][1] if t in tabla else True                                           # y siempre persona
    dirig = {i: 'siempre' for i, t, c in casos if siempre(t)}
    otros = [(-regla.p(c, t) * coste(t), rng.random(), i) for i, t, c in casos if i not in dirig]; otros.sort()
    for _, _, i in otros[:max(0, cupo - azar - len(dirig))]: dirig[i] = 'riesgo'
    resto = [i for i, _, _ in casos if i not in dirig]
    return dirig, set(rng.sample(resto, min(azar, len(resto)))), len(resto)

# ---------- Archivos ----------
def leer(ruta):
    if not os.path.exists(ruta): raise SystemExit(f'No se encuentra {ruta}.')
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        t = f.read(); d = ';' if ';' in t.split('\n')[0] else ','
        return [{(k or '').strip(): (v or '').strip() for k, v in fila.items() if k} for fila in csv.DictReader(io.StringIO(t), delimiter=d)]
def escribir(ruta, campos, filas):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if os.path.exists(ruta): raise SystemExit(f'Ya existe {ruta}; no se sobrescribe.')
    with open(ruta, 'w', encoding='utf-8-sig', newline='') as f: w = csv.DictWriter(f, campos, delimiter=';', extrasaction='ignore', restval=''); w.writeheader(); w.writerows(filas)
def num(s): return float(str(s).replace(',', '.'))
def si(s): return str(s).strip().lower() in ('s', 'si', 'sí', '1', 'x')
def sha(ruta): return hashlib.sha256(open(ruta, 'rb').read()).hexdigest()
def igual(a, b): return a.strip().casefold() == b.strip().casefold()

class Piloto:
    def __init__(s, d):
        s.d = d; s.cfg = json.load(open(s.r('config.json'), encoding='utf-8')); s.tabla, s.grave = {}, {}
        for f in leer(s.r('consecuencias.csv')):
            if f['tipo']: s.tabla[f['tipo']] = (num(f['coste']), si(f['siempre_persona'])); s.grave[f['tipo']] = si(f['grave'])
        if not s.tabla: raise SystemExit('Falta rellenar consecuencias.csv con el cliente.')
        s.reg = [json.loads(l) for l in open(s.r('registro.jsonl'), encoding='utf-8')] if os.path.exists(s.r('registro.jsonl')) else []
        ant = ''
        for l in s.reg:
            h = l.pop('cadena')
            if hashlib.sha256((ant + json.dumps(l, sort_keys=True, ensure_ascii=False)).encode()).hexdigest() != h: raise SystemExit('El registro está alterado: no se puede continuar.')
            l['cadena'] = ant = h
    def r(s, *p): return os.path.join(s.d, *p)
    def anotar(s, **k):
        k['hora'] = datetime.datetime.now().isoformat(timespec='seconds'); ant = s.reg[-1]['cadena'] if s.reg else ''
        k['cadena'] = hashlib.sha256((ant + json.dumps(k, sort_keys=True, ensure_ascii=False)).encode()).hexdigest(); s.reg.append(k)
        with open(s.r('registro.jsonl'), 'a', encoding='utf-8') as f: f.write(json.dumps(k, sort_keys=True, ensure_ascii=False) + '\n')
    def busca(s, que, **k): return next((l for l in reversed(s.reg) if l['que'] == que and all(l.get(a) == b for a, b in k.items())), None)
    def regla(s, semana):
        if semana == 1: return Regla(), 'fija: 1 - confianza'
        l = s.busca('regla')
        if not l: raise SystemExit('Antes de la semana 2 hay que ejecutar «aprender».')
        j = json.load(open(s.r('regla.json'), encoding='utf-8'))
        if sha(s.r('regla.json')) != l['sha']: raise SystemExit('regla.json ha cambiado después de congelarla.')
        return Regla(j['tipos'], j['pesos']), j['modo']
    def semana(s, t): return 1 if t <= s.cfg['tandas_semana'] else 2

    def preparar(s, t):
        if s.busca('sorteo', tanda=t): raise SystemExit(f'La tanda {t} ya está sorteada.')
        lote = s.r('lotes', f'lote_{t:02d}.csv'); L = leer(lote); ids = [f['id'] for f in L]
        if len(set(ids)) != len(ids) or not all(ids): raise SystemExit('Hay identificadores repetidos o vacíos en el lote.')
        regla, modo = s.regla(s.semana(t)); huella, cons = sha(lote), sha(s.r('consecuencias.csv')); ini = s.busca('sorteo', semana=s.semana(t)); conf = sha(s.r('config.json'))
        if ini and ini['config'] != conf: raise SystemExit('config.json ha cambiado dentro de la semana. Vuelva a la versión anterior o empiece una semana nueva.')
        if ini and ini['consecuencias'] != cons: raise SystemExit('consecuencias.csv ha cambiado dentro de la semana. Vuelva a la versión anterior o empiece una semana nueva.')
        semilla = secrets.token_hex(16); rng = random.Random(semilla); c = s.cfg          # se sortea DESPUÉS de fijar la huella del lote
        casos = [(f['id'], f['tipo'], num(f['confianza']) if f.get('confianza') else 0.5) for f in L]
        dirig, muestra, M = elegir(casos, c['cupo_tanda'], c['azar_tanda'], regla, s.tabla, rng)
        filas = [dict(f, motivo=dirig.get(f['id'], 'azar')) for f in L if f['id'] in dirig or f['id'] in muestra]
        C = leer(s.r('controles.csv')) if os.path.exists(s.r('controles.csv')) else []; k = c['controles_tanda']
        filas += [dict(f, motivo='control') for f in C[(t - 1) * k:t * k]]; rng.shuffle(filas)
        for i, f in enumerate(filas, 1): f['orden'] = i; f['caso'] = f.get('enlace') or f['id']
        escribir(s.r('privado', f'seleccion_{t:02d}.csv'), ['orden', 'id', 'tipo', 'decision', 'confianza', 'motivo', 'verdad'], filas)
        campos = ['orden', 'caso'] + (['decision'] if c['modo'] == 'juicio' else []) + ['respuesta_persona', 'mas_grave_de_lo_previsto', 'minutos', 'revisor', 'nota']
        escribir(s.r('colas', f'cola_{t:02d}.csv'), campos, [{k: v for k, v in f.items() if k in ('orden', 'caso', 'decision')} for f in filas])
        s.anotar(que='sorteo', tanda=t, semana=s.semana(t), lote=huella, consecuencias=cons, config=conf, semilla=semilla, regla=modo, casos=len(L), dirigidos=len(dirig), resto=M, azar=len(muestra), seleccion=sha(s.r('privado', f'seleccion_{t:02d}.csv')))
        n = sum(1 for v in dirig.values() if v == 'siempre'); print(f'Tanda {t}: {len(L)} casos, {len(filas)} a revisar -> colas/cola_{t:02d}.csv')
        if n > c['cupo_tanda'] - c['azar_tanda']: print(f'AVISO: {n} casos de «siempre persona» superan el cupo dirigido; se revisan todos y la tanda se alarga.')

    def cerrar(s, t):
        z = s.busca('sorteo', tanda=t); rs = s.r('privado', f'seleccion_{t:02d}.csv')
        if not z or sha(rs) != z['seleccion']: raise SystemExit('Falta el sorteo de la tanda o la selección ha cambiado.')
        if s.busca('cierre', tanda=t): raise SystemExit('La tanda ya está cerrada.')
        cola = {f['orden']: f for f in leer(s.r('colas', f'cola_{t:02d}.csv'))}; ra = s.r('colas', f'arbitraje_{t:02d}.csv')
        arb = {f['orden']: f for f in leer(ra)} if os.path.exists(ra) else {}; sal, faltan, jui = [], [], s.cfg['modo'] == 'juicio'
        for f in leer(rs):
            q = cola.get(f['orden'], {}); a = q.get('respuesta_persona', '')
            if not a: raise SystemExit(f'Falta la respuesta del caso {f["orden"]}. «No lo sé» se escribe NS y pasa al árbitro.')
            mal = (not si(a)) if jui else not igual(a, f['decision']); fin = f['decision'] if not mal else a
            if mal:
                b = arb.get(f['orden'], {}).get('respuesta_arbitro', '')
                if not b: faltan.append((f, q)); continue
                mal = (not si(b)) if jui else not igual(b, f['decision']); fin = b if mal else f['decision']
            sal.append(dict(f, respuesta_final=fin, error=int(mal), grave=int(mal and (s.grave.get(f['tipo'], True) or si(q.get('mas_grave_de_lo_previsto', '')))), minutos=q.get('minutos', ''), revisor=q.get('revisor', '')))
        if faltan:
            if arb: raise SystemExit(f'Faltan {len(faltan)} respuestas del árbitro en {ra}.')
            filas = []
            for f, q in faltan:
                v = [f['decision'], q['respuesta_persona']]; random.Random(z['semilla'] + f['orden']).shuffle(v); filas.append(dict(orden=f['orden'], caso=q['caso'], opcion_1=v[0], opcion_2=v[1]))
            escribir(ra, ['orden', 'caso'] + ([] if jui else ['opcion_1', 'opcion_2']) + ['respuesta_arbitro', 'arbitro', 'nota'], filas); print(f'{len(faltan)} discrepancias: que otra persona rellene {ra} y repita «cerrar».'); return
        rr = s.r('privado', f'resultado_{t:02d}.csv'); escribir(rr, ['orden', 'id', 'tipo', 'decision', 'confianza', 'motivo', 'verdad', 'respuesta_final', 'error', 'grave', 'minutos', 'revisor'], sal)
        s.anotar(que='cierre', tanda=t, resultado=sha(rr)); C = [f for f in sal if f['motivo'] != 'control']
        print(f'Tanda {t} cerrada: {sum(f["error"] for f in C)} errores ({sum(f["grave"] for f in C)} graves) en {len(C)} casos revisados.')
        w, k, T = s.muestra(s.semana(t)); n = sum(a for _, a in T); fmax = max((a / m for m, a in T if m), default=1); M = sum(m for m, _ in T)
        inf = n * limite_inferior(k['grave'], n, .01 / s.cfg['tandas_semana']) / fmax / M if M else 0
        if inf > s.cfg['tolerancia_grave']: print(f'PARAR: los errores graves fuera de lo revisado son como mínimo el {100*inf:.1f} %, más que la tolerancia. Desde ahora se revisa todo hasta corregir el sistema.')
        for f in C:
            if f['grave'] and f['motivo'] == 'azar': print(f'  Error grave que la regla no habría visto: caso {f["id"]}, tipo «{f["tipo"]}». Hay que comentarlo hoy con el cliente.')

    def muestra(s, w):
        filas, T = [], []
        for z in [l for l in s.reg if l['que'] == 'sorteo' and l['semana'] == w]:
            c = s.busca('cierre', tanda=z['tanda'])
            if not c: continue
            rr = s.r('privado', f'resultado_{z["tanda"]:02d}.csv')
            if sha(rr) != c['resultado']: raise SystemExit(f'{rr} ha cambiado después de cerrar la tanda.')
            filas += leer(rr); T.append((z['resto'], z['azar']))
        return filas, {q: sum(int(f[q]) for f in filas if f['motivo'] == 'azar') for q in ('error', 'grave')}, T

    def aprender(s):
        if s.busca('regla'): raise SystemExit('La regla ya está congelada.')
        if any(l['que'] == 'sorteo' and l['semana'] == 2 for l in s.reg): raise SystemExit('La semana 2 ya ha empezado.')
        F, k, T = s.muestra(1)
        if len(T) < s.cfg['tandas_semana']: raise SystemExit('Faltan tandas de la semana 1 por cerrar.')
        D = [(num(f['confianza'] or .5), f['tipo'], int(f['error'])) for f in F if f['motivo'] != 'control']
        r = Regla.aprender(D) if s.cfg['aprender_prioridad'] else Regla(); modo = 'aprendida en la semana 1' if s.cfg['aprender_prioridad'] else 'fija: 1 - confianza'
        json.dump(dict(modo=modo, tipos=list(r.t), pesos=r.w), open(s.r('regla.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); s.anotar(que='regla', sha=sha(s.r('regla.json')))
        filas = []
        for t in sorted(set(s.tabla) | {f['tipo'] for f in F}):
            A = [f for f in F if f['tipo'] == t and f['motivo'] == 'azar']; R = [f for f in F if f['tipo'] == t and f['motivo'] != 'control']; e, n = sum(int(f['error']) for f in A), len(A); co, sp = s.tabla.get(t, (max(v[0] for v in s.tabla.values()), True))
            inf, sup = limite_inferior(e, n, .05), limite_superior(e, n, .05)
            prop = 'siempre persona (ya decidido)' if sp else 'proponer «siempre persona»' if s.grave.get(t, True) and inf > s.cfg['tolerancia_grave'] else 'pocos datos: seguir igual' if n < 30 else 'por riesgo y muestra'
            filas.append(dict(tipo=t, coste=co, revisados=len(R), errores=sum(int(f['error']) for f in R), al_azar=n, errores_al_azar=e, tasa_minima=f'{100*inf:.1f} %', tasa_maxima=f'{100*sup:.1f} %', propuesta=prop))
        escribir(s.r('informes', 'tabla_por_tipo.csv'), list(filas[0]), filas); print('Regla congelada (' + modo + '). Tabla para la reunión: informes/tabla_por_tipo.csv')

    def certificar(s, w):
        F, k, T = s.muestra(w); c = s.cfg; z = s.busca('sorteo', semana=w)
        if not z or len(T) < c['tandas_semana']: raise SystemExit(f'SIN CERTIFICADO: {len(T)} de {c["tandas_semana"]} tandas cerradas. No se enseñan cifras parciales.')
        if z['config'] != sha(s.r('config.json')) or z['consecuencias'] != sha(s.r('consecuencias.csv')): raise SystemExit('config.json o consecuencias.csv no son los que se usaron en la semana.')
        n, M = sum(a for _, a in T), sum(m for m, _ in T); ctrl = [f for w2 in (1, 2) for f in s.muestra(w2)[0] if f['motivo'] == 'control']
        ok = sum(int(f['error']) for f in ctrl); corr = len(ctrl) >= 30; sens = limite_inferior(ok, len(ctrl), .01) if corr else 1.0; alfa = .04 if corr else .05
        q = {x: cota_errores(k[x], T, alfa, sens) for x in k}; tasa = {x: q[x] / M if M else 0 for x in q}; tol = c['tolerancia_grave']
        ver = 'CUMPLE' if tasa['grave'] <= tol else 'NO DEMOSTRADO'
        total = sum(l['casos'] for l in s.reg if l['que'] == 'sorteo' and l['semana'] == w and s.busca('cierre', tanda=l['tanda'])); R = [f for f in F if f['motivo'] != 'control']; dr = [f for f in R if f['motivo'] == 'riesgo']; por100 = lambda q: f'{100*sum(int(f["error"]) for f in q)/len(q):.1f}'.replace('.', ',') if q else '-'
        txt = f"""# Certificado de la semana {w}: {ver}

Cliente: {c['cliente']}. Sistema: {c['sistema']}. Emitido: {datetime.date.today():%d/%m/%Y}.

**Qué se afirma.** De los {total} casos de la semana, {total-M} se eligieron a propósito y los revisó una persona. En los otros {M}, después de corregir lo encontrado, quedan **como mucho {q['grave']} errores graves ({100*tasa['grave']:.2f} %)**. Tolerancia acordada: {100*tol:.2f} %.
Errores de cualquier tipo en esos {M} casos: como mucho {q['error']} ({100*tasa['error']:.2f} %).

**Con qué seguridad.** 95 % para cada una de las dos cifras: si se repitiera el sorteo muchas veces, cada cota quedaría corta en no más de 1 de cada 20.

**En qué se basa.** {n} casos al azar entre esos {M}, con {k['grave']} errores graves y {k['error']} en total. {f'El revisor detectó {ok} de {len(ctrl)} controles; se cuenta con que detecta al menos el {100*sens:.1f} %.' if corr else '**Supuesto no comprobado: el revisor no se equivoca** (hay menos de 30 controles).'}
Errores encontrados y corregidos en toda la semana: {sum(int(f['error']) for f in R)}, de ellos {sum(int(f['grave']) for f in R)} graves, en {len(R)} casos revisados. Errores por cada 100 revisados: {por100(dr)} en los elegidos por riesgo y {por100([f for f in R if f['motivo'] == 'azar'])} en los elegidos al azar.

**Qué no se afirma.** No dice que no quede ningún error. No cubre los casos revisados por una persona (también puede equivocarse), otros sistemas, otros datos ni semanas futuras. {'Los controles deben ser errores reales del sistema que no se descubrieron revisando casos; si son inventados, el 95 % deja de estar garantizado.' if corr else ''}
Si no se cumple, no se repite el cálculo hasta que salga: se sigue con una semana nueva, que tiene su propio certificado.

Regla usada: {s.regla(w)[1] if w == 1 or s.busca('regla') else '-'}. Cierre del registro: `{s.reg[-1]['cadena'] if s.reg else '-'}`.
"""
        os.makedirs(s.r('certificados'), exist_ok=True); p = s.r('certificados', f'certificado_semana_{w}.md')
        if os.path.exists(p): raise SystemExit(f'Ya existe {p}; un certificado no se recalcula.')
        open(p, 'w', encoding='utf-8').write(txt); s.anotar(que='certificado', semana=w, veredicto=ver, sha=sha(p)); print(txt)

# ---------- Planificación ----------
def plan(casos, tandas, dirigidos, tol, sens=.926, alfa=.04):
    """Menor muestra al azar por tanda con la que se certifica habiendo visto 0, 1, 2 y 3 errores graves."""
    M = casos - dirigidos; r = {}
    for k in range(4):
        r[k] = next((a for a in range(1, M + 1) if cota_errores(k, [(M, a)] * tandas, alfa, sens) <= tol * M * tandas), None)
    return r

CONFIG = dict(cliente='(nombre)', sistema='(qué sistema y qué versión)', modo='ciego', tandas_semana=5, cupo_tanda=100, azar_tanda=60, controles_tanda=6, tolerancia_grave=0.02, aprender_prioridad=False)

def main():
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); b = a.add_subparsers(dest='q', required=True)
    p = b.add_parser('planificar'); p.add_argument('--casos', type=int, default=400); p.add_argument('--tandas', type=int, default=5); p.add_argument('--dirigidos', type=int, default=40); p.add_argument('--tolerancia', type=float, default=.02); p.add_argument('--acertados', type=int, default=60, help='controles que se espera que detecte el revisor, de 60')
    for x in ('iniciar', 'aprender'): b.add_parser(x).add_argument('carpeta')
    for x, y in (('preparar', 'tanda'), ('cerrar', 'tanda'), ('certificar', 'semana')): p = b.add_parser(x); p.add_argument('carpeta'); p.add_argument(y, type=int)
    v = a.parse_args()
    if v.q == 'planificar':
        r = plan(v.casos, v.tandas, v.dirigidos, v.tolerancia, limite_inferior(v.acertados, 60, .01)); print(f'{v.casos} casos por tanda, {v.tandas} tandas, {v.dirigidos} dirigidos por tanda, tolerancia {100*v.tolerancia:g} %, {v.acertados} de 60 controles detectados')
        for k, n in r.items():
            if n is None: print(f'  con {k} graves en la muestra: imposible aun revisando todo el resto (por la incertidumbre del revisor)'); continue
            print(f'  se certifica con hasta {k} graves en la muestra: {n} al azar por tanda ({n*v.tandas} en total). Probabilidad de lograrlo si la tasa real es', ', '.join(f'{100*x*v.tolerancia:.2f} %: {100*cola_binomial(k, n*v.tandas, x*v.tolerancia):.0f} %' for x in (.05, .1, .25, .5)))
    elif v.q == 'iniciar':
        os.makedirs(v.carpeta, exist_ok=True); aqui = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plantillas'); os.makedirs(os.path.join(v.carpeta, 'lotes'), exist_ok=True)
        if os.path.exists(os.path.join(v.carpeta, 'config.json')): raise SystemExit('La carpeta ya está iniciada.')
        json.dump(CONFIG, open(os.path.join(v.carpeta, 'config.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for n in ('consecuencias.csv', 'controles.csv'): open(os.path.join(v.carpeta, n), 'wb').write(open(os.path.join(aqui, n), 'rb').read())
        print('Carpeta creada. Rellene config.json, consecuencias.csv y controles.csv, y deje los lotes en lotes/lote_01.csv, etc.')
    else:
        s = Piloto(v.carpeta)
        if v.q == 'aprender': s.aprender()
        else: getattr(s, v.q)(v.tanda if v.q != 'certificar' else v.semana)
if __name__ == '__main__': main()
