from budget import *
for n,base,budget in [(160,'g4',3.35),(70,'g4',3.10),(410,'nf',3.65)]:
 buildmix(n,'relaxed',base,0,budget)
 evaluate(n,'relaxed','test')
