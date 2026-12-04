# list model identical to the Lean Cfg: (l, h, r, s), l nearest-first
m=open('m.txt').read().strip().split('_')
T={}
for s,row in enumerate(m):
    for v in range(6):
        c=row[3*v:3*v+3]; T[(s,v)]=None if c=='---' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
A,B=0,1
def hd(l): return (l[0],l[1:]) if l else (0,[])
def step(c):
    l,h,r,s=c; t=T[(s,h)]
    if t is None: raise Exception("HALT")
    w,d,ns=t
    if d==1: x,r2=hd(r); return ([w]+l,x,r2,ns)
    x,l2=hd(l); return (l2,x,[w]+r,ns)
def run(n,c):
    for _ in range(n): c=step(c)
    return c
def nz(l):
    l=list(l)
    while l and l[-1]==0: l.pop()
    return l
def eq(a,b): return nz(a[0])==nz(b[0]) and a[1]==b[1] and nz(a[2])==nz(b[2]) and a[3]==b[3]
rep=lambda k,x:[x]*k
def until(c,pred,maxn=10**7):
    n=0
    while not pred(c):
        c=step(c); n+=1
        if n>maxn: raise Exception("timeout")
    return n,c
