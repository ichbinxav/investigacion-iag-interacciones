from pathlib import Path
w=[int(x) for x in Path('minrows.txt').read_text().split()]
def check(w):
 assert len(w)==len(set(w))
 d=[sum((x&v).bit_count()%2 for x in w) for v in range(1,256)]
 print(len(w),min(d),max(d))
 assert min(d)>=9 and max(d)<=len(w)-9
check(w)
for p in Path('.').glob('new*.log'):
 a=p.read_text().splitlines()
 if a and a[0].startswith('SOL'): check(list(map(int,a[1].split())))
