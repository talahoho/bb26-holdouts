import json,sys,collections
sys.path.insert(0,'chk/deciders'); import blockdfa_pds_check as C
def valid(r):
    try: C.parse_rung(r); return True
    except Exception: return False
D=[json.loads(l) for l in open('evo.jsonl')]
D=[d for d in D if d['w'] and valid(d['r'])]
def greedy(D,n):
    got=set(); out=[]; t=0
    pool=list(D)
    for i in range(n):
        d=max(pool,key=lambda d:len(set(d['w'])-got)/(d['t']+0.15))
        new=set(d['w'])-got
        if not new: break
        got|=new; t+=d['t']; out.append((d,len(new),len(got),t)); 
    return out
if __name__=='__main__':
    g=greedy(D,60)
    for d,n,u,t in g[::3]: print(n,u,round(t,1),' '.join(x for x in d['r'].split() if x.split('=')[0] in 'b wn wr wc bag ex rg Ln Lm La Lz mir ht gf'.split()))
    print(len(g), g[-1][2], g[-1][3])
    open('greedy.txt','w').write('\n'.join(d['r'] for d,*_ in g)+'\n')
