import sys
from snap import T
def rle(tape,lo,hi):
    out=[];prev=None;c=0
    for i in range(lo,hi+1):
        v=tape.get(i,0)
        if v==prev:c+=1
        else:
            if prev is not None: out.append(f"{prev}^{c}" if c>1 else str(prev))
            prev=v;c=1
    out.append(f"{prev}^{c}" if c>1 else str(prev))
    return ' '.join(out)
def trace(a,b):
    tape={};p=0;s=0;lo=hi=0;lastd=None;n=0
    while n<b:
        v=tape.get(p,0);w,d,ns=T[(s,v)]
        if w: tape[p]=w
        else: tape.pop(p,None)
        p+=d;s=ns;n+=1;lo=min(lo,p);hi=max(hi,p)
        if lastd is not None and d!=lastd and n>=a:
            print(n,'turn',('R→L' if lastd==1 else 'L→R'),'p=',p,'AB'[s],rle(tape,min(lo,p),max(hi,p)))
        lastd=d
trace(int(sys.argv[1]),int(sys.argv[2]))
