# Lean-style list model (l = left list nearest-first, h, r, s). Validates every lemma statement used in the Lean file.
from snap import T
def hd(l): return (l[0],l[1:]) if l else (0,[])
def step(c):
    l,h,r,s=c; w,d,ns=T[(s,h)]
    if d==1: x,r2=hd(r); return ([w]+l,x,r2,ns)
    x,l2=hd(l); return (l2,x,[w]+r,ns)
def run(n,c):
    for _ in range(n): c=step(c)
    return c
rep=lambda k,x:[x]*k
def eq(a,b):
    # compare configs modulo trailing zeros in lists
    def n(l):
        l=list(l)
        while l and l[-1]==0:l.pop()
        return l
    return n(a[0])==n(b[0]) and a[1]==b[1] and n(a[2])==n(b[2]) and a[3]==b[3]
A,B=0,1
cnt=0
def chk(name,n,c,res):
    global cnt
    got=run(n,c)
    assert eq(got,res),(name,n,c,got,res)
    cnt+=1
for k in range(0,8):
  for l in ([],[7],[9,2,3]):   # arbitrary context symbols (not read by sweep lemmas except via hd)
    for r in ([],[0],[2,2]):
      chk('BL1',k+1,(rep(k,1)+l,1,r,B),(hd(l)[1],hd(l)[0],rep(k+1,4)+r,B))
      chk('BR4',k+1,(l,4,rep(k,4)+r,B),(rep(k+1,1)+l,hd(r)[0],hd(r)[1],B))
for j in range(0,5):
  for i in range(0,6):
    for l in ([],[2]):
      for r in ([],[3,1],[0,4]):
        chk('ACONV',3*(i+1),(rep(j+1,5)+l,4,rep(i,4)+r,A),(rep(j+i+2,5)+l,hd(r)[0],hd(r)[1],A))
for kp in range(0,9):
  for m in range(0,7):
    for lp in ([],[5],[1,1],[4,5]):
      chk('CycI',2*kp+7,(rep(kp+2,1)+[5]+lp,0,rep(m,4),B),(rep(kp+1,1)+[4]+lp,0,rep(m+1,4),B))
      chk('CycII',2*kp+7,(rep(kp+2,1)+[4]+lp,0,rep(m,4),B),(rep(kp+2,1)+lp,0,rep(m+2-1,4),B))
      chk('Pair',4*kp+16,(rep(kp+3,1)+[5]+lp,0,rep(m,4),B),(rep(kp+2,1)+lp,0,rep(m+2,4),B))
for x in range(0,7):
  for k in range(0,6):
    for m in range(0,5):
      chk('Chain',4*k*x+2*x*x+14*x,(rep(k+2+x,1)+rep(x,5),0,rep(m,4),B),(rep(k+2,1),0,rep(m+2*x,4),B))
for kp in range(0,9):
  for M in range(0,8):
    chk('Ph2',2*(kp+2)+7,(rep(kp+2,1),0,rep(M,4),B),(rep(kp+2,1)+[3],0,rep(M+1,4),B))
    chk('Ph3',4*kp+M+11,(rep(kp+2,1)+[3],0,rep(M,4),B),(rep(M+1,1)+[1]+rep(kp+2,5),0,[],B))
def X(p): return (rep(2*p-1,1)+rep(p-1,5),0,[],B)
for q in range(0,40):
    p=q+2
    chk('Round',6*q*q+30*q+41,X(p),X(p+1))
chk('prologue',1,(  [],0,[],A),X(1))
chk('X1->X2',17,X(1),X(2))
print('all lemma instances OK:',cnt)
# edge-time law check from the rule
t=1
for p in range(1,200):
    assert t==2*p**3+3*p-4,(p,t); t+=6*p*p+6*p+5
print('R(p)=2p^3+3p-4 follows from rule for p<200')
