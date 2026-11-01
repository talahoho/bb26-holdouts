import sys, itertools; sys.path.insert(0,'/home/claude/bb26/machines/500020')
from F import F
s=open('/home/claude/bb26/machines/500020/m.txt').readline().strip().split('_')
T={}
for q,row in enumerate(s):
    for v in range(6):
        c=row[3*v:3*v+3]; T[(q,v)]=None if c=='---' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
def run_event(w, maxs=10000):
    tape={0:4}
    for i,c in enumerate(w): tape[i+1]=int(c)
    pos=0; st=0; t=0
    while t<maxs:
        r=T[(st,tape.get(pos,0))]
        if r is None: return ('HALT',t)
        tape[pos]=r[0]; pos+=r[1]; st=r[2]; t+=1
        if pos<0: return ('LEFTEXT',t,tape,st)
        if st==0 and tape.get(pos,0)==4 and pos==0:
            hi=max(k for k,v in tape.items() if v!=0 or k==0)
            return ('E',t,''.join(str(tape.get(i,0)) for i in range(1,hi+1)))
    return ('TIMEOUT',)
tot=bad=0; skipped=0
for n in range(1,10):
    for w in itertools.product('012',repeat=n):
        w=''.join(w)
        if w[0] not in '12' or w[-1]=='0': continue   # words end in a nonzero digit (tape right of w blank)
        f=F(w)
        if f[0]!='E' or len(f[1])!=len(w): skipped+=1; continue   # HALT/LEXT/growth: separately
        M=1
        w1='1'+w[1:]
        M=0
        while M<len(w1) and w1[M]=='1': M+=1
        r=run_event(w)
        tot+=1
        if r[0]!='E' or r[2]!=f[1] or r[1]!=2*M+4:
            bad+=1
            if bad<5: print('BAD',w,f,r[:3] if r[0]=='E' else r[:2])
print('checked',tot,'bad',bad,'skipped(non-E or growth)',skipped)
# what the real TM does on skipped classes
from collections import Counter
c=Counter()
for n in range(1,9):
    for w in itertools.product('012',repeat=n):
        w=''.join(w)
        if w[0] not in '12' or w[-1]=='0': continue
        f=F(w)
        if f[0]=='E' and len(f[1])==len(w): continue
        r=run_event(w,5000)
        c[(f[0], r[0])]+=1
print(c)
