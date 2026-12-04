import sys
m=open('m.txt').read().strip()
T={}
for s,r in enumerate(m.split('_')):
    for v in range(6):
        t=r[3*v:3*v+3]
        T[(s,v)]=None if t[0]=='-' else (int(t[0]),1 if t[1]=='R' else -1,'AB'.index(t[2]))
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
            if p<lo: lo=p;k='L'
            else: hi=p;k='R'
            hook(n,k,p,s,tape,lo,hi)
def show(tape,lo,hi,p):
    return ''.join(str(tape.get(i,0)) for i in range(lo,hi+1))
if __name__=='__main__':
    N=int(sys.argv[1])
    def hook(n,k,p,s,tape,lo,hi):
        print(n,k,p,'AB'[s],show(tape,lo,hi,p))
    run(N,hook)
