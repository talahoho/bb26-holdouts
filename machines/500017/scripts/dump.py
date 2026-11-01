import sys
from snap import *
N=int(sys.argv[1])
tape={};p=0;s=0
for n in range(N):
    v=tape.get(p,0);w,d,ns=T[(s,v)]
    if w: tape[p]=w
    else: tape.pop(p,None)
    p+=d;s=ns
lo=min(tape);hi=max(tape)
print(N,'head',p,'state','AB'[s],'span',lo,hi)
print(rle(tape,lo,hi))
