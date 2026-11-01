import sys
m=open('m.txt').read().strip().split('_')
T={}
for s,row in enumerate(m):
    for v in range(6):
        c=row[3*v:3*v+3]
        T[(s,v)]=None if c[0]=='-' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
def run(n):
    tape={};pos=0;st=0
    for t in range(n):
        r=T[(st,tape.get(pos,0))]
        if r is None: return None
        tape[pos]=r[0];pos+=r[1];st=r[2]
    return tape,pos,st
def show(n):
    tape,pos,st=run(n)
    lo=min(tape);hi=max(tape)
    s=''.join(str(tape.get(i,0)) for i in range(lo,hi+1))
    print(n,'pos',pos,'st','AB'[st],'span',lo,hi)
    print(' head idx',pos-lo)
    print(s)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]): show(n)
