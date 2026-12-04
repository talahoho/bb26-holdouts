# Validates every Lean lemma statement (list model identical to Lean `step`) with random contexts.
import random
from model import *
random.seed(11)
cnt=0
def chk(name,n,c,res):
    global cnt
    got=run(n,c); assert eq(got,res),(name,n,c,got,res); cnt+=1
def rl(n=4,lo=0,hi=6): return [random.randint(lo,hi) for _ in range(random.randint(0,n))]
hdd=lambda u:(u[0],u[1:]) if u else (0,[])
for _ in range(200):
    a=random.randint(0,6); X=rl(); U=rl(); j=random.randint(0,9); m=random.randint(0,6)
    # Z1: B on 0, zone of j zeros then a, m fours to the right
    if j>=1:
        chk('Zcycle',5,(rep(j,0)+[a]+X,0,rep(m,4)+U,B),(rep(j-1,0)+[a]+X,0,rep(m+1,4)+U,B))
    else:
        chk('Zend',1,(rep(0,0)+[a]+X,0,rep(m,4)+U,B),(X,a,[2]+rep(m,4)+U,A))
    # ZN
    k=random.randint(1,9)
    chk('ZN',5*k-3,(rep(k,0)+[a]+X,3,U,B),(X,a,[2]+rep(k,4)+U,A))
    # E_fin
    chk('Efin',k+4,(X,5,[2]+rep(k,4)+U,A),(rep(k,0)+[2,2]+X,*hdd(U),B))
    # O4 finishing: h>=1
    hh=random.randint(1,6); H=rl()
    R0=rep(2*hh,2)+H
    chk('O4',k+5,(rep(hh,0)+R0,2,rep(k,4)+U,B),(rep(k+1,0)+[5]+rep(hh-1,0)+R0,*hdd(U),B))
    # prelude (blank/3-tail): B on 0 with left cell 0
    chk('pre4',4,(rep(1,0)+X,0,U,B) if False else ([0]+X,0,U,B),([0]+X,3,U,B)) if True else None
    # SW: twos -> threes
    xx=2*random.randint(1,8); Y=rl(); R=rl()
    chk('SW',xx,(rep(xx-1,2)+[a]+Y,2,R,A),(Y,a,rep(xx,3)+R,A)) if True else None
print("lemma instances OK:",cnt)
