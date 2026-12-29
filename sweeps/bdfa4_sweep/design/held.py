import subprocess,time,collections,sys
T=time.time()
p=subprocess.run(['./bdfa4c',sys.argv[1]],input=open(sys.argv[2]).read(),capture_output=True,text=True,check=True)
c=collections.Counter(int(l.split()[2]) for l in p.stdout.split('\n') if l.startswith('P '))
el=time.time()-T; s=0; out=[]
for i in range(len(open(sys.argv[1]).read().split('\n'))-1):
    s+=c[i]
    if i+1 in (1,3,5,10,15,20,25,30,35,40,45,50,55,60): out.append((i+1,s))
print(out,'total',sum(c.values()),'wall',round(el))
