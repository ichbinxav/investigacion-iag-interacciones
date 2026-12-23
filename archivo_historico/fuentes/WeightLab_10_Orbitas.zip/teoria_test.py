"""Verificación numérica pequeña de Teoria.md. Datos sintéticos, sin pesos reales."""
import numpy as np

rng = np.random.default_rng(20261220)
norm = np.linalg.norm


def equal(a, b):
    np.testing.assert_allclose(a, b, atol=3e-10, rtol=3e-10)


def ip(a, b):
    return float(np.sum(a * b))


def rms(x, eps=1e-6):
    return np.sqrt(np.mean(x ** 2, axis=1, keepdims=True) + eps)


def phi(x):
    return x / rms(x)


def trunc(x, r):
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    return (u[:, :r] * s[:r]) @ vt[:r]


def gain(e, p, a):
    return norm(e) ** 2 - norm(e - a*p) ** 2


def rr(z, e, lam, r):
    """Primal por factorización de Cholesky y truncamiento de la matriz transformada."""
    gram = z.T @ z + lam*np.eye(z.shape[1])
    chol = np.linalg.cholesky(gram)
    c = np.linalg.solve(chol, z.T @ e)
    u, s, vt = np.linalg.svd(c, full_matrices=False)
    left = np.linalg.solve(chol.T, u[:, :r]*s[:r])
    return left, vt[:r].T, s


def method(x, error, rank):
    s = rms(x)
    z, r = x/s, error/s
    gram = z @ z.T
    lam = 0.25*np.trace(gram)/len(x)
    q = np.linalg.solve(gram + lam*np.eye(len(x)), r)
    mat = r.T @ gram @ q
    _, vectors = np.linalg.eigh((mat + mat.T) / 2)
    v = vectors[:, -rank:].T
    u = z.T @ q @ v.T
    l, rr_v, _ = rr(z, r, lam, rank)
    equal(l @ rr_v.T, u @ v)
    return u, v, lam


def protocol():
    # Mismo rango y ganancia que el ensayo, pero anchura y muestra diminutas.
    x, e = rng.normal(size=(2, 35, 29))
    a = 0.5
    u, v, lam = method(x, e, 24)
    w, s = u @ v, rms(x)
    # Tercera vía, con dos diagonalizaciones en el espacio de observaciones.
    z, r = x/s, e/s
    eig, p = np.linalg.eigh(z @ z.T)
    eig = eig.clip(0)
    h = (p.T @ r)*np.sqrt(eig/(eig+lam))[:, None]
    ev, f = np.linalg.eigh(h @ h.T)
    vv = (f[:, -24:].T @ h)/np.sqrt(ev[-24:])[:, None]
    uu = z.T @ p @ (((p.T @ r) @ vv.T)/(eig+lam)[:, None])
    equal(uu @ vv, w)
    pred = (x/s @ u) @ v
    equal(s*pred, x @ w)
    equal(gain(e/s, pred, a), a*(2-a)*norm(pred)**2+2*a*lam*norm(w)**2)
    # Equilibrado por normas, almacenamiento FP16 y cálculo en FP32.
    b = np.sqrt(norm(v, axis=1)/norm(u, axis=0))
    ub, vb = u*b, v/b[:, None]
    equal(ub @ vb, w)
    equal(norm(ub, axis=0), norm(vb, axis=1))
    uf, vf = (t.astype(np.float16).astype(np.float32) for t in (ub, vb))
    assert np.isfinite(uf).all() and np.isfinite(vf).all()
    bound = norm(x, 2)*(norm(uf-ub)*norm(vb, 2)+norm(uf.astype(float), 2)*norm(vf-vb))
    stored = (x @ uf.astype(float)) @ vf.astype(float)
    assert norm(stored-x@w) <= bound + 1e-10
    xc = x.astype(np.float32)
    actual = xc + np.float32(a)*((xc @ uf) @ vf)
    delta = actual.astype(float)-x
    equal(gain(e, delta, 1), 2*ip(e, delta)-norm(delta)**2)
    finite_delta = delta-a*(x @ w)
    equal(gain(e, delta, 1)-gain(e, x @ w, a),
          2*ip(e-a*(x@w), finite_delta)-norm(finite_delta)**2)
    # Ajustar error ponderado puede aumentar el error sin pesos.
    x = np.array([[1.], [10.]])
    e = np.array([[1.], [0.]])
    u, v, _ = method(x, e, 1)
    post = e-a*x @ u @ v
    assert norm(post/rms(x)) < norm(e/rms(x)) and norm(post) > norm(e)
    print('Rango 24 y FP32 correctos. Error final ponderado %.6f y bruto %.6f.' %
          (norm(post/rms(x))**2, norm(post)**2))


def ridge_cases():
    lam, r, a = 1.7, 3, 0.63
    for n, d in [(7, 12), (16, 8)]:
        x = rng.normal(size=(n, d))
        e = rng.normal(size=(n, d))
        for z in [x, phi(x)]:
            left, right, s = rr(z, e, lam, r)
            w = left @ right.T
            p = z @ w
            # Solución dual independiente, obtenida con el Gram de las filas.
            k = z @ z.T
            q = np.linalg.solve(k + lam*np.eye(n), e)
            mat = e.T @ k @ q
            _, vectors = np.linalg.eigh((mat + mat.T) / 2)
            v = vectors[:, -r:]
            equal(w, (z.T @ q @ v) @ v.T)
            # Pérdida penalizada y reducción del error sin penalizar.
            energy = (s[:r]**2).sum()
            equal(gain(e, p, 1) - lam*norm(w)**2, energy)
            equal(ip(e, p), norm(p)**2 + lam*norm(w)**2)
            equal(gain(e, p, a), a*(2-a)*norm(p)**2 + 2*a*lam*norm(w)**2)
            # Restricción a direcciones prefijadas de entrada y salida.
            u = np.linalg.qr(rng.normal(size=(d, r)))[0]
            v = np.linalg.qr(rng.normal(size=(d, r)))[0]
            zu = z @ u
            m = np.linalg.solve(zu.T @ zu + lam*np.eye(r), zu.T @ e @ v)
            wp = u @ m @ v.T
            pp = z @ wp
            equal(ip(e, pp), norm(pp)**2 + lam*norm(wp)**2)
            assert gain(e, pp, 1) - lam*norm(wp)**2 <= energy + 1e-9
            # Evaluación fuera de muestra y cotas espectrales.
            z2 = rng.normal(size=(11, d))
            e2 = rng.normal(size=(11, d))
            p2 = z2 @ w
            dg = gain(e2, p2, a)/len(z2) - gain(e, p, a)/n
            dc = z2.T @ e2/len(z2) - z.T @ e/n
            ds = z2.T @ z2/len(z2) - z.T @ z/n
            equal(dg, 2*a*ip(w, dc) - a*a*ip(w, ds @ w))
            bound = 2*abs(a)*norm(w, 'nuc')*norm(dc, 2) + a*a*norm(w)**2*norm(ds, 2)
            assert abs(dg) <= bound + 1e-9
            best = ip(e2, p2) / ip(p2, p2)
            equal(gain(e2, p2, best), ip(e2, p2)**2/ip(p2, p2))
            assert gain(e2, p2, best) >= gain(e2, p2, a) - 1e-9
            # Redondear factores y ganancia por separado, luego multiplicar en FP64.
            l16, r16 = (t.astype(np.float16).astype(np.float64) for t in (left, right))
            a16 = float(np.float16(a))
            delta = a16*(z2 @ l16) @ r16.T - a*p2
            bound = norm(z2, 2) * (
                abs(a) * (norm(l16-left)*norm(right, 2) + norm(l16, 2)*norm(r16-right))
                + abs(a16-a)*norm(l16, 2)*norm(r16))
            assert norm(delta) <= bound + 1e-9
            loss = gain(e2, p2, a) - gain(e2, z2 @ l16 @ r16.T, a16)
            equal(loss, norm(delta)**2 - 2*ip(e2-a*p2, delta))
            assert abs(loss) <= 2*norm(e2-a*p2)*bound + bound**2 + 1e-9
    # Truncar la matriz ridge sin transformar puede elegir el eje erróneo.
    z = np.diag([3., 1.])
    e = np.diag([10./3, 4.])
    u, v, _ = rr(z, e, 1., 1)
    w = u @ v.T
    naive = trunc(np.linalg.solve(z.T @ z + np.eye(2), z.T @ e), 1)
    equal(gain(e, z @ w, 1) - norm(w)**2, 10.)
    equal(gain(e, z @ naive, 1) - norm(naive)**2, 8.)
    print('Ridge, proyecciones, transferencia y FP16 correctos. Ganancia penalizada 10 frente a 8.')


def interaction():
    x0, x1, teacher, forced = rng.normal(size=(4, 9, 6))
    u, v = rng.normal(size=(2, 6, 2))
    w = u @ v.T
    a = 0.4
    e0, e1 = teacher-x0, teacher-x1
    h = x1-x0
    p0, p1 = x0 @ w, x1 @ w
    equal(p1-p0, h @ w)
    g0, g1 = gain(e0, p0, a), gain(e1, p1, a)
    equal(g1-g0, -2*a*ip(h, p1) + 2*a*ip(e0, p1-p0) - a*a*ip(p1+p0, p1-p0))
    equal(g1, 2*a*(ip(teacher-forced, p1)+ip(forced-x1, p1)) - a*a*ip(p1, p1))
    # Cuatro mediciones con los mismos factores. Control adicional con predicción fija.
    equal(gain(e1, p1, a)-gain(e0, p1, a), -2*a*ip(h, p1))
    # Incremento de error del bloque antes y después de la corrección.
    prev = rng.normal(size=x1.shape)
    increment = e1-prev
    for step in (increment, increment-a*p1):
        equal(norm(prev+step)**2-norm(prev)**2, 2*ip(prev, step)+norm(step)**2)
    # Si se ajusta solo el incremento, el error acumulado puede crecer.
    a = 0.5
    u, v, lam = method(x1, increment, 2)
    pp = x1 @ u @ v/rms(x1)
    equal(gain(e1/rms(x1), pp, a), a*(2-a)*norm(pp)**2 + 2*a*lam*norm(u@v)**2
          + 2*a*ip(prev/rms(x1), pp))
    x1 = np.array([[1.]])
    u, v, _ = method(x1, -x1, 1)
    equal(gain(x1*0, x1 @ u @ v, a), -0.16)
    print('Interacción entre correcciones y descomposición del error correctas.')


def propagation():
    # Cinco bloques sintéticos con restauración de la escala de cada fila.
    teacher, student = rng.normal(size=(2, 4, 5))
    upper = norm(teacher-student)
    upper_pair = upper
    for _ in range(5):
        f, q, w = rng.normal(scale=0.25, size=(3, 5, 5))
        a = 0.27
        def corrected(h):
            return h + a*rms(h)*(phi(h) @ w)
        forced, raw = teacher @ q, student @ q
        teacher, student = teacher @ f, corrected(raw)
        lip = norm(q, 2)*norm(np.eye(5)+a*w, 2)
        upper = norm(teacher-corrected(forced)) + lip*upper
        assert norm(teacher-student) <= upper + 1e-9
        # Coeficiente medido en la trayectoria, no válido en otros datos por sí solo.
        k = norm(teacher-student)/norm(teacher-raw)
        upper_pair = k*(norm(teacher-forced) + norm(q, 2)*upper_pair)
        assert norm(teacher-student) <= upper_pair + 1e-9
    print('Propagación comprobada en cinco bloques sintéticos.')


def counterexample():
    # Una corrección ridge aprendida en otro ejemplo.
    u, v, _ = method(np.array([[0., 1.]]), np.array([[1.25, -2.5]]), 1)
    x = np.array([[0., 2.]])
    y = x + 0.5*x @ u @ v
    equal(y, [[1., 0.]])
    logits = (np.vstack([x, y]) @ np.array([10., 1.]))
    kl = np.log(np.cosh(logits/2))
    nll = np.logaddexp(0., logits)
    assert norm(y)**2 < norm(x)**2 and nll[1] > nll[0] and kl[1] > kl[0]
    print('Error cuadrático 4 → 1. NLL %.6f → %.6f. KL %.6f → %.6f.' % (*nll, *kl))


if __name__ == '__main__':
    protocol()
    ridge_cases()
    interaction()
    propagation()
    counterexample()
