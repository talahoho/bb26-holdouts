import sys
m=open('m.txt').readline().strip().split('_')
T={}
for s,row in enumerate(m):
    for v in range(6):
        c=row[3*v:3*v+3]; T[(s,v)]=None if c=='---' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
tape={};pos=0;st=0
def rl(lo,hi):
    out=[];prev=None;n=0
    for i in range(lo,hi+1):
        v=tape.get(i,0)
        if v==prev:n+=1
        else:
            if prev is not None: out.append(f"{prev}^{n}" if n>1 else str(prev))
            prev=v;n=1
    out.append(f"{prev}^{n}" if n>1 else str(prev)); return ' '.join(out)
marks=sorted(int(float(x)) for x in sys.argv[1:])
t=0
for M in marks:
    while t<M:
        r=T[(st,tape.get(pos,0))]; tape[pos]=r[0];pos+=r[1];st=r[2];t+=1
    ks=[k for k,v in tape.items()]
    lo,hi=min(ks),max(ks)
    print(f"t={t} st={'AB'[st]} head={pos} span=[{lo},{hi}]"); print(rl(lo,hi))
