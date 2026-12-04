import sys
m=open('machines/500021/m.txt').readline().strip().split('_')
T={}
for s,row in enumerate(m):
    for v in range(6):
        c=row[3*v:3*v+3];T[(s,v)]=None if c=='---' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
def word(j,k):
    w=[2]
    for i in range(j+1): w+=[1]+[2]*(2**i)
    return w+[4]*k+[2]
def cycle(j,k):
    w=[0]+word(j,k); tape={i:v for i,v in enumerate(w)}; pos=0;st=0;lo=0;t=0
    while True:
        r=T[(st,tape.get(pos,0))]
        if r is None: return 'HALT',t
        tape[pos]=r[0];pos+=r[1];st=r[2];t+=1
        if pos<lo:
            lo=pos; ww=[tape.get(i,0) for i in range(lo,max(tape)+1)]
            return t,ww,st
ok=True
for j in range(0,9):
    e=2**j
    ks=[1,3,5,2*e-1,2*e+1] if j<7 else [1,2*e-1,2*e+1]
    for k in sorted(set(x for x in ks if 1<=x<=2*e+1 and x%2==1)):
        t,ww,st=cycle(j,k)
        if k==2*e+1: exp=16*e*e+12*e-3; nj,nk=j+1,1
        else: exp=(k+2*e+2)**2-2; nj,nk=j,k+2
        good = t==exp and ww==[0]+word(nj,nk)[:len(ww)-1] and st==0
        # head arrives on the new blank, tape right of word may have stuff? compare exact
        full=[0]+word(nj,nk)
        good = t==exp and ww==full and st==0
        print(j,k,t,exp,good); ok&=good
print('ALL OK' if ok else 'FAIL')
print('exhaustive j<=6')
bad=0;n=0
for j in range(0,7):
    e=2**j
    for k in range(1,2*e+2,2):
        t,ww,st=cycle(j,k)
        exp=16*e*e+12*e-3 if k==2*e+1 else (k+2*e+2)**2-2
        nj,nk=(j+1,1) if k==2*e+1 else (j,k+2)
        n+=1; bad+= not(t==exp and ww==[0]+word(nj,nk) and st==0)
print(n,'cycles checked, bad =',bad)
