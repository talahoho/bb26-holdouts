import json,scr,an2
from concurrent.futures import ThreadPoolExecutor
have={json.loads(l)['r'] for l in open('un.jsonl')}
def clean(r):
    p=scr.P(r); 
    for k in ('gr','gt','gk','rd','rs','rp'): p.pop(k,None)
    return scr.S(p)
D=an2.D; g=[x[0]['r'] for x in an2.greedy(D,140)]
new=[r for r in dict.fromkeys(clean(r) for r in g) if r not in have and an2.valid(r)]
print(len(new))
def run(r):
    d=scr.ev(r,'DE','./bdfa5f'); open('un.jsonl','a').write(json.dumps(d)+'\n')
with ThreadPoolExecutor(2) as ex: list(ex.map(run,new))
