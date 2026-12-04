import sys
from snap import *
A=int(sys.argv[1]);B=int(sys.argv[2])
tape={};p=0;s=0;prevd=0
for n in range(1,B+1):
    v=tape.get(p,0);w,d,ns=T[(s,v)]
    if w: tape[p]=w
    else: tape.pop(p,None)
    if n>A and d!=prevd and prevd!=0:
        lo=min(tape);hi=max(tape)
        print(n,'turn at',p,'AB'[s],'|',rle(tape,lo,hi)[:200])
    prevd=d
    p+=d;s=ns
