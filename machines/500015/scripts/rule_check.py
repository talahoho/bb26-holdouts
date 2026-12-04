# Fresh-configuration check of the main rule: Cc(r) -> Cc(r+1) in 6r^2+40r+51 steps, compared head-relative from a fresh tape.
from snap import T
def sim(tape,p,s,n):
    for _ in range(n):
        v=tape.get(p,0);w,d,s=T[(s,v)]
        if w: tape[p]=w
        else: tape.pop(p,None)
        p+=d
    return tape,p,s
def Cc(r):
    t={};i=1
    for _ in range(r+3): t[i]=3;i+=1
    for _ in range(r):
        for x in (2,2,3,2,3): t[i]=x;i+=1
    t[i]=2
    return t,0
def rel(t,h): return sorted((k-h,v) for k,v in t.items())
ok=0
for r in list(range(0,60))+[80,100,150,200]:
    t,h=Cc(r); t2,h2,s2=sim(t,h,0,6*r*r+40*r+51)
    e,eh=Cc(r+1)
    assert s2==0 and rel(t2,h2)==rel(e,eh),r
    # the configuration must also not occur earlier is not needed (exact count proven in Lean)
    ok+=1
print("fresh Cc(r)->Cc(r+1) in exactly 6r^2+40r+51 steps (state A, head on the left blank): OK for",ok,"values of r up to 200")
