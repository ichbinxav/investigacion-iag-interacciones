import sys,pickle; sys.path[:0]=[sys.argv[1]+'/examen',sys.argv[1]+'/comun']
import examen_ajeno as E
a,b=int(sys.argv[2]),int(sys.argv[3])
pickle.dump({v:E.vida(v) for v in range(a,b)},open(f'{sys.argv[1]}/mundos_{a:02d}.pkl','wb'))
