from model import *
import random
random.seed(12)
def LA(f,e,c):
    if f==0: return []
    return (rep(2*e,2) if c%2==1 else rep(e,0))+LA(f-1,2*e,c//2)
def Left(T,c): return LA(T,1,c)
hdd=lambda u:(u[0],u[1:]) if u else (0,[])
def rl(n=3): return [random.randint(1,6) for _ in range(random.randint(0,n))]
def E(k,L,U): return ((rep(k,0)+[5]+L,3,U,B),(rep(k,0)+[2,2]+L,*hdd(U),B))
def O(x,k,H,U): return ((rep(k,0)+rep(x,2)+rep(x//2,0)+H,3,U,B),(rep(k+1,0)+[5]+rep(x//2-1,0)+rep(x,2)+H,*hdd(U),B))
def reach(c,tgt,maxn=10**8):
    n=0
    while not eq(c,tgt):
        c=step(c); n+=1
        if n>maxn: return None
    return n
# E and O hold (count by search)
for _ in range(30):
    k=random.randint(1,6); L=rl(); U=rl(); s,t=E(k,L,U); print('E',reach(s,t),6*k+1) if _<2 else reach(s,t)
for w in range(0,4):
    x=2**(w+1)
    for _ in range(4):
        k=random.randint(1,5); H=rl(); U=rl(); s,t=O(x,k,H,U)
        n=reach(s,t); assert n is not None,(x,k)
    print('O ok x=',x,n)
# REPLAY
def REPLAY(w,H,V):
    x=2**(w+1)
    return ((rep(x//2-1,0)+H,0,rep(x,3)+V,A),(rep(x//2,0)+rep(x,2)+H,*hdd(V),B))
for w in range(0,5):
    for _ in range(3):
        H=rl(); V=[random.randint(0,6) for _ in range(random.randint(1,3))]
        s,t=REPLAY(w,H,V); n=reach(s,t); x=2**(w+1); assert n==3*x*x-x+1,(w,n)
print('REPLAY ok')
# Inc chain: RS(c,k) -> RS(c+1,k+1) with tail 3::3::U
def RS(T,c,k,l0,tail): return (rep(k,0)+[5]+Left(T,c)+l0,)+(tail[0],tail[1:],B)
for T in range(1,6):
    for c in range(0,2**T-1):
        k=random.randint(1,4); l0=rl(); U=[3]+rl() if random.random()<.5 else []
        s=RS(T,c,k,l0,[3,3]+U); t=RS(T,c+1,k+1,l0,U if U else [0])
        n=reach(s,t); assert n is not None,(T,c)
print('Inc ok')
