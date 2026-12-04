import sys
from snap import T
MAP={0:'.',1:'X',2:'y',3:'x',4:'4',5:'Y'}
def trace(a,b):
    tape={};p=0;s=0;lo=hi=0;lastd=None;n=0
    while n<b:
        v=tape.get(p,0);w,d,ns=T[(s,v)]
        if w: tape[p]=w
        else: tape.pop(p,None)
        p+=d;s=ns;n+=1;lo=min(lo,p);hi=max(hi,p)
        if lastd is not None and d!=lastd and n>=a:
            st=''.join(MAP[tape.get(i,0)] for i in range(lo-1,hi+2))
            h=p-(lo-1)
            print(f"{n:6d} p={p:4d} {'AB'[s]} {st[:h]}[{st[h]}]{st[h+1:]}")
        lastd=d
trace(int(sys.argv[1]),int(sys.argv[2]))
