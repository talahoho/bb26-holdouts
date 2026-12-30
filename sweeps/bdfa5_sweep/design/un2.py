import json,scr,an2
from concurrent.futures import ThreadPoolExecutor
D=[json.loads(l) for l in open('un.jsonl')]
g=[x[0]['r'] for x in an2.greedy(D,200)]
top=list(dict.fromkeys(g+[x[0]['r'] for x in an2.greedy(an2.D,30)]))
new=[]
for r in top:
    d=scr.P(r)
    new.append(scr.S(dict(d,mir='1' if d.get('mir','0')=='0' else '0')))
    new.append(scr.S(dict(d,S='3000',T='40000')))
    new.append(scr.S(dict(d,S='400',T='4000')))
    new.append(scr.S(dict(d,wn=str(min(12,int(d.get('wn',0))+3)))))
    new.append(scr.S(dict(d,wr='1',wc='3',wn=str(max(1,int(d.get('wn',0))-1)))))
def clean(r):
    p=scr.P(r)
    for k in ('gr','gt','gk','rd','rs','rp'): p.pop(k,None)
    return scr.S(p)
have={clean(d['r']) for d in D}; new=[clean(r) for r in new]
for r in top:
    p=scr.P(clean(r))
    new.append(scr.S(dict(p,b=str(int(p['b'])+1))))
    new.append(scr.S(dict(p,Ln='2',Lm='3',La=str(min(6,int(p.get('La',1))+2)))))
new=[r for r in dict.fromkeys(new) if r not in have and an2.valid(r)]
print(len(top),len(new))
def run(r):
    d=scr.ev(r,'DE','./bdfa5f'); open('un.jsonl','a').write(json.dumps(d)+'\n')
with ThreadPoolExecutor(2) as ex: list(ex.map(run,new))
