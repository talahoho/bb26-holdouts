exec(open('order.py').read())
a=load('ev8.jsonl'); 
# tr4 results for the same settings
t={}
for f in ('db1','screen2','seed3','db4','screen4','db5','screen6','db6','db7','db8'):
    for l in open(f+'.jsonl'):
        x=json.loads(l); t[x['r']]=x
json.dump(None,open('/dev/null','w'))
with open('tr4_c.jsonl','w') as f:
    for r in a:
        if r in t: f.write(json.dumps(t[r])+'\n')
out,cov=greedy((['ev8.jsonl','tr4_c.jsonl'],))
T=0
for i,(y,n,c) in enumerate(out):
    T+=y['t']
    if i%10==9 or i==len(out)-1: print(i+1,c,'ms/mach %.1f'%(T/12000*1000*(12000/ (4000+8000))))
open('lad1.txt','w').write('\n'.join(y['r'] for y,n,c in out)+'\n')
