# Validates every Lean lemma statement of BB26_500015.lean on many instances (list model identical to Lean `step`).
import random
from model import *
random.seed(1)
cnt=0
def chk(name,n,c,res):
    global cnt
    got=run(n,c); assert eq(got,res),(name,n,c,got,res); cnt+=1
bar=lambda x:{2:5,3:1}.get(x,x); unbar=lambda x:{5:2,1:3}.get(x,x)
rep=lambda k,x:[x]*k
def rl(): return [random.choice([0,1,2,3,4,5,7,9]) for _ in range(random.randint(0,4))]
mkR=lambda l,r,s:(l,)+hd(r)+(s,)  # (l,h,r',s)
def mkR(l,r,s): h,r2=hd(r); return (l,h,r2,s)
def mkL(l,r,s): h,l2=hd(l); return (l2,h,r,s)
# AR / AL
for _ in range(300):
    u=[random.choice([2,3]) for _ in range(random.randint(0,12))]; l=rl(); r=rl()
    chk('AR',len(u),mkR(l,u+r,A),mkR([bar(x) for x in u][::-1]+l,r,A))
    v=[random.choice([1,5]) for _ in range(random.randint(0,12))]
    chk('AL',len(v),mkL(v+l,r,A),mkL(l,[unbar(x) for x in v][::-1]+r,A))
# zigzag
for _ in range(100):
    L=rl(); rest=rl()
    chk('ZIG',10,(L,4,[3,2,3,2,2]+rest,A),([1,5,1,5]+L,5,[4]+rest,A))
    chk('HEND',18,(L,4,[3,2,3,2],A),([5,5,1,5,1,5]+L,1,[2],A))
    l=rl() or [5]
    chk('H2',3,(l,0,[],A),mkL(l,[1,2],A))
# S0 -> S1 and bounce
for q in range(5,30):
    n=q-5
    S0=([3]*(q-1)+[1],3,[4,2,3,2,3]+blk(q-4)[0:0]+[x for x in blk(q-4)]+[2][0:0]+[2],A)
    S0=([3]*(q-1)+[1],3,[4]+[2,3,2,3]+blk(q-4)+[2],A)
    chk('S0',q+2,C(q),S0)
    chk('S0toS1',27,S0,S(1,n))
for i in range(1,9):
  for n in range(1,9):
    l0=rl()
    chk('Bounce',12*i+21,S(i,n,l0),S(i+1,n-1,l0))
  l0=rl()
  chk('End1',12*i+31,S(i,0,l0),E1(i+1,l0))
  t=i+1
  chk('End2',12*t+15,E1(t,l0),E2(t,l0))
  chk('End3',12*t+15,E2(t),C(t+4))
print('all lemma instances OK:',cnt)
for q in (3,4):
    assert eq(run(6*q*q+4*q-15,C(q)),C(q+1)),q
assert eq(run(13,([],0,[],A)),C(3))
t=13
for q in range(3,300):
    assert t==2*q**3-q*q-16*q+16,(q,t); t+=6*q*q+4*q-15
print('round(3),round(4) and L(q)=2q^3-q^2-16q+16 from the rule OK')
