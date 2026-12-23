import sys
sys.argv[1:]=['surcharge2.json','surcharge3.json','surcharge21.json']
src=open('Teoria/verify_game.py').read().replace('C=[pack(x,[d]*n)','C=[d+pack(x,[d]*n)').replace('    val.cache_clear()', '    lb+=sum(weights)*d\n    val.cache_clear()').replace('p*terminal(x,H)/C[x]','p*(terminal(x,H)+d)/C[x]').replace("print(n,B,d,lb,(lb-1)*d,Z,bound,flush=True)","print(n,B,d,lb,(lb-1)*d,Z,flush=True)")
exec(src)
