# predict left-edge arrival times from the empirical cycle law and compare with ext.log
L=[int(l.split()[2]) for l in open('ext.log') if l[0]=='L']
# start state: arrival at t=65 is (j=1? e=2, k=1) -> "2 1 2 1 2^2 4 2"
t=65; j=2; e=2**1; k=1   # blocks 1 2^(2^i), i=0..1 -> last exponent e=2
# j-index: last block exponent e=2^j; here e=2 -> j=1
j=1;e=2;k=1
pred={t}
while t<1.0e9:
    if k==2*e+1:
        t+= 16*e*e+12*e-3; j+=1; e*=2; k=1
    else:
        t+= (k+2*e+2)**2-2; k+=2
    pred.add(t)
S=set(L)
print(len(L),len(pred),all(x in pred for x in L if x>=65), max(x for x in L), sorted(pred-S)[:3])
print('mismatch', [x for x in L if x>=65 and x not in pred][:5])
print(sum(1 for x in L if x>=65 and x in pred), sum(1 for x in L if x>=65))
