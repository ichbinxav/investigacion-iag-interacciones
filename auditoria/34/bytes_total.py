"Bytes internos del modelo entero con la escala corta (formula comprobada con assert en mide_escala.py sobre bytes reales)."
S=dict(q=(896,896),k=(128,896),v=(128,896),o=(896,896),g=(4864,896),u=(4864,896),d=(896,4864));X={3:135284736,4:180013056}
def by(b,kb):return 24*sum(m*(n//128)*(16*b+2) if kb(t)==16 else 8+2*m+2*(n//128)+(m*(n//128)*kb(t)+7)//8+m*(n//128)*16*b for t,(m,n) in S.items())
for b in(3,4):
 for nom,f in(('FP16 por grupo',lambda t:16),('kb=0',lambda t:0),('kb=0 y o_proj con kb=2',lambda t:2 if t=='o' else 0),('kb=2',lambda t:2)):print(b,nom,by(b,f),'menos EXL3:',by(b,f)-X[b])
