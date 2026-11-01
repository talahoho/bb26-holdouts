import sys
from snap import T,rle
def trace(a,b):
    tape={};p=0;s=0;lo=hi=0;lastd=None;n=0
    while n<b:
        v=tape.get(p,0);w,d,ns=T[(s,v)]
        if w: tape[p]=w
        else: tape.pop(p,None)
        p+=d;s=ns;n+=1;lo=min(lo,p);hi=max(hi,p)
        if lastd is not None and d!=lastd and n>=a:
            print(n,('R→L' if lastd==1 else 'L→R'),'p=',p,'AB'[s],rle(tape,min(lo,p),max(hi,p)))
        lastd=d
trace(int(sys.argv[1]),int(sys.argv[2]))
