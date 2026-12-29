from scr import *
rs=[]
for b in (0,1,2,3,4,5,6,7,10,14,18,22):
    for mir in (0,1):
        d=P(L[b]); d.update(pds='1',S='3000',T='60000',mir=str(mir)); rs.append(S(d))
with ThreadPoolExecutor(2) as ex: res=list(ex.map(lambda r:run(r,'halters'),rs))
u=set().union(*[x for x,t in res]); print('halter proofs',len(u),'time',sum(t for x,t in res))
