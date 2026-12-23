import sys,pickle,os
s=open(sys.argv[2]).read().replace('[(2,5),(3,4)]','[(2,5)]').replace("memo={};t0","memo=pickle.load(open(PK,'rb')) if os.path.exists(PK) else {};t0").replace('    except Fin:e=None',"    except Fin:e=None\n    pickle.dump(memo,open(PK,'wb'));print('subproblemas',len(memo))")
PK=sys.argv[3];sys.argv=['x',sys.argv[1],'30'];exec(s)
