import math
for eps in [.49,.75,1.49,2]:
    step=math.floor(2*eps)+1
    bits=int(math.log2(1+15//step))
    trials=read=0
    for v in range(2**bits):
        for fault in range(3):
            for stuck in range(16):
                y=[round((v*step+e)/step) for e in (-eps,eps,0)]
                y[fault]=stuck
                trials+=1;read+=2+(y[0]!=y[1])
                z=y[0] if y[0]==y[1] else sorted(y)[1]
                assert z==v
    print(eps,step,bits,trials,read,3*trials)
