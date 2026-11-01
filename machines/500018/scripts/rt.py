import sys
m=open('m.txt').read().strip().split('_')
T={}
for s,row in enumerate(m):
    for c in range(6):
        x=row[c*3:c*3+3]; T[(s,c)]=None if x=='---' else (int(x[0]),1 if x[1]=='R' else -1,'AB'.index(x[2]))
a,b=int(sys.argv[1]),int(sys.argv[2]); mode=sys.argv[3] if len(sys.argv)>3 else 'R'
tape={};pos=0;s=0;n=0;last=None
def rle():
    lo=min(min(tape),pos);hi=max(max(tape),pos);out=[];prev=None;cnt=0
    for i in range(lo,hi+1):
        c=tape.get(i,0);tok=(('['+'AB'[s]+']') if i==pos else '')+str(c)
        if i==pos:
            if prev is not None: out.append(prev if cnt==1 else f'{prev}^{cnt}')
            out.append(tok);prev=None;cnt=0;continue
        if c==prev:cnt+=1
        else:
            if prev is not None: out.append(prev if cnt==1 else f'{prev}^{cnt}')
            prev=c;cnt=1
    if prev is not None: out.append(prev if cnt==1 else f'{prev}^{cnt}')
    return ' '.join(map(str,out))
while n<=b:
    c=tape.get(pos,0);t=T[(s,c)]
    if t is None:print('HALT');break
    w,d,ns=t;
    if n>=a and last is not None and d!=last and ((mode=='R' and d==-1) or (mode=='L' and d==1)):
        print(n,rle())
    tape[pos]=w;last=d;pos+=d;s=ns;n+=1
