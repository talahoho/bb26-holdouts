# Fresh-configuration check of the main rule: X(p) -> X(p+1) in 6p^2+6p+5 steps, compared head-relative.
from snap import T
def sim(tape,p,s,n):
    for _ in range(n):
        v=tape.get(p,0);w,d,s=T[(s,v)]
        if w: tape[p]=w
        else: tape.pop(p,None)
        p+=d
    return tape,p,s
def X(p):
    t={}
    for i in range(p-1): t[i]=5
    for i in range(2*p-1): t[p-1+i]=1
    return t,3*p-2
def rel(t,h): return sorted((k-h,v) for k,v in t.items())
ok=0
for p in list(range(1,81))+[100,150,200,300]:
    t,h=X(p); t2,h2,s2=sim(t,h,1,6*p*p+6*p+5)
    e,eh=X(p+1)
    assert s2==1 and rel(t2,h2)==rel(e,eh),p
    ok+=1
print("fresh X(p)->X(p+1) in exactly 6p^2+6p+5 steps (state B, same word, head on blank): OK for",ok,"values of p up to 300")
# the step before the target must NOT already be X(p+1) is not needed (exact count proven in Lean)
