s=open('/home/claude/bb26/machines/500020/m.txt').readline().strip().split('_')
T={}
for q,row in enumerate(s):
    for v in range(6):
        c=row[3*v:3*v+3]; T[(q,v)]=None if c=='---' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
for j in range(0,9):
    w='2'+'1'*(2*j+2)
    tape={0:4}
    for i,c in enumerate(w): tape[i+1]=int(c)
    pos=0;st=0;t=0;lo=0;phase=0;t_ext=None;t_ev=None
    while True:
        r=T[(st,tape.get(pos,0))]
        tape[pos]=r[0];pos+=r[1];st=r[2];t+=1
        if pos<lo:
            lo=pos; t_ext=t; ext_tape=''.join(str(tape.get(i,0)) for i in range(lo,max(tape)+1))
        if lo<0 and st==0 and tape.get(pos,0)==4 and pos==lo:
            hi=max(k for k,v in tape.items() if v!=0)
            print(j,'steps to LEXT',t_ext,'steps to next event',t,'new edge',lo,'w=',''.join(str(tape.get(i,0)) for i in range(pos+1,hi+1)),'tape at ext',ext_tape if j<2 else '', 'expected',  '22'+'10'*(j+1)+'2'); break
