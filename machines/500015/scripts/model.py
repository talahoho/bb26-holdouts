from snap import T
def hd(l): return (l[0],l[1:]) if l else (0,[])
def step(c):
    l,h,r,s=c; w,d,ns=T[(s,h)]
    if d==1: x,r2=hd(r); return ([w]+l,x,r2,ns)
    x,l2=hd(l); return (l2,x,[w]+r,ns)
def run(n,c):
    for _ in range(n): c=step(c)
    return c
def nz(l):
    l=list(l)
    while l and l[-1]==0:l.pop()
    return l
def eq(a,b): return nz(a[0])==nz(b[0]) and a[1]==b[1] and nz(a[2])==nz(b[2]) and a[3]==b[3]
A,B=0,1
blk=lambda i:[2,2,3,2,3]*i
def C(q): return ([],0,[3]*q+blk(q-3)+[2],A)
def S(i,n,l0=[]): return ([1]+[3]*(n+2)+[1]+l0,3,[3]*i+blk(i)+[2,4,3,2,3]+blk(n)+[2],A)
def E1(t,l0=[]): return ([1,3,1]+l0,3,[3]*t+blk(t)+[2,2,3,2],A)
def E2(t,l0=[]): return ([1,1]+l0,3,[3]*(t+1)+blk(t)+[2,2,3,2,1,2],A)
if __name__=='__main__':
    for q in range(6,40):
        assert eq(run(q+29,C(q)),S(1,q-5)),q
    print('prelude ok')
    for i in range(1,9):
        for n in range(1,9):
            assert eq(run(12*i+21,S(i,n)),S(i+1,n-1)),(i,n)
    print('bounce ok')
    for i in range(1,12):
        q=i+4;t=i+1
        c=run(12*i+31,S(i,0)); assert eq(c,E1(t)),(i,c)
        c=run(12*q-21,E1(t)); assert eq(c,E2(t)),(i,c)
        c=run(12*q-21,E2(t)); assert eq(c,C(q+1)),(i,c)
    print('end ok')
