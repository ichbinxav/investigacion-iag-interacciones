import json,sys
for a in sys.argv[1:]:
    L=[json.loads(x) for x in open(a)]; i,R=L[0],[r for r in L[1:] if 'error' not in r]
    print(a,i,'cambios',len(R),'errores',len(L)-1-len(R))
    for nom,G in(('todos',R),('neutros',[r for r in R if r['neutro']]),('posible fallo',[r for r in R if not r['neutro']]),('con suspenso',[r for r in R if r['malas']])):
        S={k:sum(r['s'][k] for r in G) for k in R[0]['s']}; n={k:sum(r['n'][k] for r in G) for k in S}; rep=sum(r['rep'] for r in G)
        P={k:sum(r['puerta'][k] for r in G) for k in R[0]['puerta']}
        print(nom,len(G),'ejecuciones',n,'\n  ms',{k:round(v*1e3,1) for k,v in S.items()},'repeticion',round(rep*1e3,1),
         '\n  valores+rep / funcion: sin registro %.3f; con registro %.3f'%((S['valores']+rep)/S['funcion'],(S['valores']*i['rho_graba']+rep)/(S['funcion']*i['rho_dep'])),
         '\n  puerta ms',{k:round(v*1e3,1) for k,v in P.items()},'escapan',{k:sum(r['escapan'][k] for r in G) for k in R[0]['escapan']},'malas',sum(r['malas'] for r in G))
    print('gana/pierde por cambio (sin registro):',sum(r['s']['valores']+r['rep']<r['s']['funcion'] for r in R),sum(r['s']['valores']+r['rep']>r['s']['funcion'] for r in R))
    for r in R: print(r['f'][14:],r['tipo'],r['n'],r['malas'],'%.2f %.2f %.2f'%(r['s']['funcion']*1e3,r['s']['valores']*1e3,r['rep']*1e3),r['escapan'])
