"cociente mundo a mundo entre dos salidas de guarda_ok, por tramos. Uso: par.py a.txt b.txt [c d ...]"
import sys,re,math
g=lambda f:{int(m[1]):(int(m[6]),m[2],m[3],m[4]) for m in (re.match(r'(\d+) op(\d) n(\d) (\w+) ([\d.]+) (\d+) ',l) for l in open(f)) if m}
T={}
for a,b in zip(sys.argv[1::2],sys.argv[2::2]):
    A,B=g(a),g(b)
    for k in A.keys()&B.keys(): T.setdefault(k//10,[]).append((math.log(A[k][0]/B[k][0]),A[k][2],A[k][3]))
for k in sorted(T): x=[t[0] for t in T[k]]; print(f'mundos {k*10}-{k*10+9}: cociente {math.exp(sum(x)/len(x)):.2f} (n={len(x)})', *[f"n{q}:{math.exp(sum(y)/len(y)):.2f}({len(y)})" for q in '23' for y in [[t[0] for t in T[k] if t[1]==q]] if y])
