import sys
L={}
for l in open(sys.argv[1]):
    s,p,t=l.split()
    if s=='L': L[-int(p)]=int(t)
f=lambda q:2*q**3-q*q-16*q+16
bad=[q for q in L if q>=3 and L[q]!=f(q)]
print("left extensions",len(L),"max q",max(L),"mismatch",len(bad),"last",max(L),L[max(L)])
