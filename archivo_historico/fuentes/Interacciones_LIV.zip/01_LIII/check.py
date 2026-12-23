import pandas as pd
a=pd.read_csv('Interacciones_LIII_Benchmarks/blocks.csv.gz')
assert len(a)==(45032+1797)*5 and a.error.max()<.05 and not a.wrong.any()
assert a[(a.b==64)&(a.tag!='digits')].calls.sum()==491669
s=pd.read_csv('sparse/summary.csv').query("study=='extra'")
assert s.OK.sum()==552 and s.incorrect.sum()==0
assert len(pd.read_csv('cave/results.csv'))==1189
assert len(pd.read_csv('Interacciones_LIII_Benchmarks/gas.csv'))==13465
print('OK')
