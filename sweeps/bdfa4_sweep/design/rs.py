from scr import *
import random,sys,threading
seen={}
if os.path.exists('rs.jsonl'):
    for l in open('rs.jsonl'): d=json.loads(l); seen[d['r']]=d
lock=threading.Lock()
DROP={'Rn','Rm','Ra','Rz','S','T','Ln','Lm','La','Lz','b','mir','pds','pcR','pc','cg','cgm'}
def gen(rng):
    base=P(rng.choice(L)); d={k:v for k,v in base.items() if k not in DROP}
    if rng.random()<0.25: d={}
    d['b']=str(rng.choice([1,2,2,3,3,4,4,5,6]))
    d['Ln']=str(rng.choice([1,2,2,3,4,6])); d['Lm']=str(rng.choice([1,1,2,2,3,4]))
    d['La']=str(rng.choice([0,1,1,2,2,3,4,6])); d['Lz']=str(rng.choice([0,0,1,2]))
    if int(d['La'])+int(d['Lz'])>8: d['Lz']='0'
    d.update(mir=str(rng.randint(0,1)),pds='1',S='3000',T='60000')
    return S(d)
def one(seed):
    rng=random.Random(seed); r=gen(rng)
    if r in seen: return
    n='/dev/shm/x%d'%seed; open(n,'w').write(r+'\n'); t=time.time()
    p=subprocess.run(['./bdfa4',n,'--all'],stdin=open('p4k'),capture_output=True,text=True); os.unlink(n)
    if p.returncode: d={'r':r,'bad':p.stderr[:100]}
    else:
        R=[l.split() for l in p.stdout.split('\n') if l.startswith('R ')]
        d={'r':r,'t':sum(int(x[4]) for x in R)/1e6,'w':{x[1]:[int(x[4]),int(x[5]),int(x[6])] for x in R if x[3]=='1'}}
    with lock: open('rs.jsonl','a').write(json.dumps(d)+'\n')
start=int(sys.argv[1]); T0=time.time()
with ThreadPoolExecutor(2) as ex:
    fs=[ex.submit(lambda s:(time.time()-T0<float(sys.argv[2])) and one(s),s) for s in range(start,start+100000)]
