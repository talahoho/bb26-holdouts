import sys
R={};L={}
for l in open(sys.argv[1]):
    s,p,t=l.split();p=int(p);t=int(t)
    (R if s=='R' else L)[abs(p)]=t
Rf=lambda p:2*p**3+3*p-4
Lf=lambda q:(q**3+9*q*q+19*q-9)//4 if q%2 else (q**3+6*q*q+4*q-16)//4
badR=[p for p,t in R.items() if Rf(p)!=t]; badL=[q for q,t in L.items() if Lf(q)!=t or (q**3+(9 if q%2 else 6)*q*q+(19 if q%2 else 4)*q-(9 if q%2 else 16))%4]
# derived from the rule: L(2p-1)=R(p)+6p^2-p-1, L(2p)=L(2p-1)+1
badD=[p for p in range(1,max(R)) if (2*p-1 in L and L[2*p-1]!=R[p]+6*p*p-p-1) or (2*p in L and L[2*p]!=L[2*p-1]+1)]
print("right extensions",len(R),"max p",max(R),"mismatch",len(badR))
print("left extensions",len(L),"max q",max(L),"mismatch",len(badL))
print("rule-decomposition mismatches",len(badD))
print("last events:",max(R),R[max(R)],max(L),L[max(L)])
