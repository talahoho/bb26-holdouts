import sys
m=open('m.txt').read().strip()
T={}
for s,r in enumerate(m.split('_')):
    for v in range(6):
        t=r[3*v:3*v+3]
        T[(s,v)]=None if t[0]=='-' else (int(t[0]),1 if t[1]=='R' else -1,'AB'.index(t[2]))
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
def run(N,hook):
    tape={};p=0;s=0;lo=hi=0
    for n in range(1,N+1):
        v=tape.get(p,0);tr=T[(s,v)]
        if tr is None: print('HALT',n);return
        w,d,ns=tr
        if w: tape[p]=w
        else: tape.pop(p,None)
        p+=d;s=ns
        if p<lo or p>hi:
            k='L' if p<lo else 'R'
            lo=min(lo,p);hi=max(hi,p)
            hook(n,k,p,s,tape,lo,hi)
if __name__=='__main__':
    N=int(sys.argv[1])
    def hook(n,k,p,s,tape,lo,hi):
        if k=='L' or n%1==0: print(n,k,p,'AB'[s],rle(tape,lo,hi))
    run(N,hook)
