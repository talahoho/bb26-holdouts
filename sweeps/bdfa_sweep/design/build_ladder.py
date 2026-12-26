import collections,glob
R=open('/tmp/p/cand').read().split()
T=collections.defaultdict(dict); P=collections.defaultdict(set); ms=[]
for f in ('/tmp/p/val0','/tmp/p/val1'):
    for l in open(f):
        x=l.split()
        if x[0]=='R':
            i=int(x[2]); T[i][x[1]]=float(x[4])
            if x[3]=='1': P[i].add(x[1])
        elif x[0]=='D': ms.append(x[1])
N=len(ms); left=set(ms); order=[]; cost=0; tot={i:sum(T[i].values()) for i in range(len(R))}
remain=dict(tot); n=0
while True:
    best=max((i for i in range(len(R)) if i not in order),key=lambda i:len(P[i]&left)/remain[i],default=None)
    if best is None or not P[best]&left: break
    got=P[best]&left; cost+=remain[best]; n+=len(got); order.append(best); left-=got
    for i in remain:
        for m in got: remain[i]-=T[i][m]
    if len(order)%10==0 or len(order)<=3: print(len(order),n,'%.1f%%'%(100*n/N),'ms/machine %.1f'%(cost/N/1000),'marg_us_per_proof',int(remain[best]/max(1,len(got))), 'caps',R[best].split(',')[11])
any_=set().union(*P.values()); print('N',N,'union',len(any_),'ladder len',len(order), 'bigcap in ladder',sum(1 for i in order if R[i].split(',')[11]!='800'))
open('/tmp/p/order','w').write('\n'.join(R[i] for i in order)+'\n')
