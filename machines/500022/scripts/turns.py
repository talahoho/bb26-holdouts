m=open('m.txt').readline().strip().split('_')
T={}
for s,row in enumerate(m):
    for v in range(6):
        c=row[3*v:3*v+3]; T[(s,v)]=None if c=='---' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
tape={};pos=0;st=0;d=0;ext=[];last=0
import sys
N=int(float(sys.argv[1]));pk=[];lo=hi=0
for t in range(N):
    r=T[(st,tape.get(pos,0))]; tape[pos]=r[0];pos+=r[1];st=r[2]
    if r[1]!=d:
        pk.append((t,pos,r[1])); d=r[1]
print(len(pk))
# long sweeps
big=[(pk[i][0],pk[i][1],pk[i+1][1]-pk[i][1]) for i in range(len(pk)-1) if abs(pk[i+1][1]-pk[i][1])>=30]
print(len(big));
for b in big[:60]: print(b)
