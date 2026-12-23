"""Galaxy Zoo: tarea común para el núcleo y para los rivales. Solo lee la mitad que se le pida."""
import hashlib, numpy as np
def carga(ruta):                                   # ids, recuentos (n, 3) de la primera pregunta: lisa, con rasgos, artefacto
    z = np.load(ruta); m = ~z['aviso']; return z['ids'][m], z['votos'][m].astype(int)
def orden(i, recuento):                            # los votos de una galaxia en un orden fijo y reproducible, sacado de su nombre
    v = np.repeat(np.arange(3), recuento); g = np.random.default_rng(int(hashlib.sha256(('orden-v2-' + str(i)).encode()).hexdigest(), 16) % 2**63); g.shuffle(v); return v
def correctas(recuento): return np.flatnonzero(recuento == recuento.max())   # la más votada del panel entero; en empate valen todas las empatadas
