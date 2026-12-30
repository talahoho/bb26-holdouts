import glob,collections,sys
n=sum(1 for l in open('F') if l.strip())
lad=[l for l in open(sys.argv[1]).read().split('\n') if l]
res=collections.defaultdict(dict)
for f in glob.glob('F.out*'):
    for l in open(f):
        if l[0]=='R': x=l.split(); res[x[1]][int(x[2])]=(int(x[3]),int(x[4]))
def evalorder(order):
    cum=[];t=0;got=0;alive=set(res)
    for r in order:
        dt=sum(res[m][r][1] for m in alive)/1e6; won={m for m in alive if res[m][r][0]==1}
        alive-=won; got+=len(won); t+=dt; cum.append((got,t,len(won),dt))
    return cum
full_l=[l for l in open('ladder_full.txt').read().split('\n') if l]
c=evalorder([full_l.index(r) for r in lad])
full=274381/n
for i in list(range(9,len(c),10))+[len(c)-1]:
    g,t,_,_=c[i]; print('rungs %3d proofs %3d  time %.0fs  full-list: %.0f proofs %.2f core-h  %.0f/core-h'%(i+1,g,t,g*full,t*full/3600,g/t*3600))
for a,b in ((0,27),(27,54),(54,80),(80,len(c))):
    g=c[b-1][0]-(c[a-1][0] if a else 0); t=c[b-1][1]-(c[a-1][1] if a else 0); print('block',a,b,'marginal/core-h',int(g/t*3600))
