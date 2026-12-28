import glob,collections
R=open('cand').read().split('\n')[:-1]
P=[set() for _ in R]; T=collections.defaultdict(lambda:[0.0]*len(R)); ms=[]
for f in sorted(glob.glob('selout/*')):
    for l in open(f):
        x=l.split()
        if x[0]=='R':
            i=int(x[2]); T[x[1]][i]=float(x[4])
            if x[3]=='1': P[i].add(x[1])
        elif x[0]=='D': ms.append(x[1])
N=len(ms); tot=[sum(T[m][i] for m in ms) for i in range(len(R))]
remain=tot[:]; left=set(ms); order=[]; cost=0; n=0; used=set(); marks=[]
while True:
    best=max((i for i in range(len(R)) if i not in used),key=lambda i:len(P[i]&left)/remain[i],default=None)
    if best is None or not P[best]&left: break
    got=P[best]&left; c=remain[best]; cost+=c; n+=len(got); order.append(best); used.add(best); left-=got
    for i in range(len(R)):
        if i not in used:
            for m in got: remain[i]-=T[m][i]
    marks.append((len(order),n,cost,len(got),c))
open('order','w').write('\n'.join(R[i] for i in order)+'\n')
full=325311
print('N',N,'union',n,'rungs',len(order))
for k,(o,cum,cost,g,c) in enumerate(marks):
    if o%10==0 or o in(1,3,len(marks)):
        w=marks[max(0,k-9):k+1]; rate=sum(x[3] for x in w)*full/N/(sum(x[4] for x in w)*1e-6*full/N/3600)
        print(o,cum,'%.2f%%'%(100*cum/N),'ms/mach %.1f'%(cost/N/1000),'full core-h %.2f'%(cost/1e6/N*full/3600),'marg proofs/core-h %d'%rate)
