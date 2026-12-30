# unbiased measurement: candidate settings on random pools
import json,random,an2,scr,collections,sys
from concurrent.futures import ThreadPoolExecutor
g=[x[0]['r'] for x in an2.greedy(an2.D,60)]
D=an2.D; cnt=collections.Counter()
for d in D: cnt.update(d['w'].keys())
for d in sorted(D,key=lambda d:-sum(1/cnt[m]**1.5 for m in d['w'])/(d['t']+0.5)):
    if len(g)>=130: break
    if d['r'] not in g: g.append(d['r'])
L=scr.lad('bdfa4')
for r in L:
    d=scr.P(r); d.update(S='1200',T='15000',lf='1')
    for wn,wr,wc in ((3,1,8),(4,0,4)):
        e=dict(d,wn=str(wn),wr=str(wr),wc=str(wc)); 
        if an2.valid(scr.S(e)): g.append(scr.S(e))
g=list(dict.fromkeys(g)); print(len(g))
open('cand.txt','w').write('\n'.join(g)+'\n')
open('DE','w').write(open('D').read()+open('E').read())
def run(r):
    d=scr.ev(r,'DE'); open('un.jsonl','a').write(json.dumps(d)+'\n')
with ThreadPoolExecutor(2) as ex: list(ex.map(run,g))
