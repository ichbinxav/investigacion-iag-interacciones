"""Detector de cambios con reinicio (Shiryaev-Roberts con apuestas, reloj en casos). Solo biblioteca estandar."""
import math

class Alarma:
    """r: riesgo prometido. entre: casos por falsa alarma como minimo (A). E[falsas alarmas en N casos] <= N/A.
    Llamar a caso(fallo) una vez POR CASO, auditado o no: fallo=None si no se audito.
    La tasa de auditoria del caso siguiente se lee en .tasa ANTES de verlo y el sorteo debe ser independiente del caso."""
    def __init__(s, r, entre, veces=(1.5, 2, 3, 5, 10), baja=.05, alta=.05, umbral=None):
        s.veces = [c for c in veces if c * r < 1]; assert s.veces and 0 < r < 1
        s.r, s.A, s.baja, s.alta, s.umbral, s.avisos = r, float(entre), baja, alta, umbral, 0; s.reinicia()
    def reinicia(s): s.R = [0.0] * len(s.veces); s.tasa = s.baja
    def caso(s, fallo=None):
        L = [1.0] * len(s.R) if fallo is None else [c if fallo else (1 - c * s.r) / (1 - s.r) for c in s.veces]
        s.R = [(x + 1) * l for x, l in zip(s.R, L)]; m = sum(s.R) / len(s.R)
        if fallo is not None: s.tasa = s.alta if s.umbral is not None and m >= s.umbral else s.baja
        if fallo is not None and m >= s.A: s.avisos += 1; s.reinicia(); return True
        return False
