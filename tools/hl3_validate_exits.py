import subprocess,random,re,sys
random.seed(int(sys.argv[1]));N=float(sys.argv[2]);nm=int(sys.argv[3])
L=[l.strip() for l in open('list.txt')]
ids=[int(l.split()[0]) for l in open('prior.tsv')]
sel=random.sample(ids,nm)
cfgs=[(1,2,0,3,21845,0),(3,2,1,4,40000,0),(5,3,0,5,60001,1),(7,2,1,3,2000,0),(4,5,1,6,30000,1),(9,4,0,5,12345,0),(2,3,0,4,100,0),(1,6,1,5,50000,1)]
tot=bad=0;nex=0
for id in sel:
    m=L[id-500000]
    ex={}
    for ln in subprocess.run(['./ext',m,str(N)],capture_output=True,text=True).stdout.split('\n'):
        a=ln.split()
        if len(a)==2 and a[0]!='HALT': ex[int(a[0])]=int(a[1])
    for (B,r,s,wl,ph,sl) in cfgs:
        o=subprocess.run(['./hl3',m,'2','22',str(B),str(r),str(s),str(wl),str(ph),str(sl),'1'],capture_output=True,text=True).stdout
        tot+=1
        for ln in o.split('\n'):
            if ln.startswith('EXIT'):
                _,x,stp=ln.split();x=int(x);stp=int(stp)
                if stp<=N-1:
                    nex+=1
                    if ex.get(x)!=stp: bad+=1;print('MISMATCH',id,(B,r,s,wl,ph,sl),'cell',x,'hl3',stp,'plain',ex.get(x),flush=True)
print('machines',nm,'runs',tot,'exits checked',nex,'mismatches',bad)
