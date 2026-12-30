import glob,collections
lad=[l for l in open('ladder_full.txt').read().split('\n') if l]
res=collections.defaultdict(dict)
for f in glob.glob('F.out*')+glob.glob('G.out*'):
    for l in open(f):
        if l[0]=='R': x=l.split(); res[x[1]][int(x[2])]=(int(x[3]),int(x[4]))
print('machines',len(res))
alive=set(res); left=set(range(len(lad))); order=[]; t=0; got=0
while left:
    best=None
    for r in left:
        w=sum(1 for m in alive if res[m][r][0]==1); c=sum(res[m][r][1] for m in alive)/1e6
        k=(w/c,-c)
        if best is None or k>best[0]: best=(k,r,w,c)
    (k,r,w,c)=best
    if not w: break
    order.append(r); left.remove(r); got+=w; t+=c; alive-={m for m in alive if res[m][r][0]==1}
    if len(order)%10==0: print(len(order),got,int(t),'marg/core-h',int(w/c*3600))
print('final',len(order),got,int(t))
open('ladder.txt','w').write('\n'.join(lad[r] for r in order)+'\n')
