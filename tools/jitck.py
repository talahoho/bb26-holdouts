#!/usr/bin/env python3
"""jitck.py CODE CKPT SLICE_STEPS [TOTAL_STEPS]: plain-C machine-specific simulator (as jitk.py) with a checkpoint file, so a long run can be done in
slices that each fit a time limit.  Run it repeatedly with the same CKPT; it resumes, runs SLICE_STEPS more steps (or until TOTAL), saves, and prints
 'HALT n state sym head span lo hi' | 'PROGRESS n'. Step convention: the halting transition is not counted. Independent of acck/hl2/casc."""
import sys,os,subprocess,tempfile,hashlib
code,ck=sys.argv[1],sys.argv[2];sl=int(float(sys.argv[3]));tot=int(float(sys.argv[4])) if len(sys.argv)>4 else 1<<62
rows=code.split('_');K=len(rows[0])//3;Q=len(rows)
L=['#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\ntypedef unsigned long long u64;\nint main(){const char*CK="%s";u64 SZ=1ull<<28;unsigned char*t=calloc(2*SZ,1);unsigned char*p=t+SZ,*lo=p,*hi=p;u64 n=0;int q0=0,cq=0;'%ck]
L.append('FILE*f=fopen(CK,"rb");if(f){long long dlo,dhi,dp;fread(&n,8,1,f);fread(&q0,4,1,f);fread(&dp,8,1,f);fread(&dlo,8,1,f);fread(&dhi,8,1,f);fread(t+SZ+dlo,1,dhi-dlo+1,f);fclose(f);p=t+SZ+dp;lo=t+SZ+dlo;hi=t+SZ+dhi;}')
L.append('u64 N=n+%dULL;if(N>%dULL)N=%dULL;switch(q0){'%(sl,tot,tot)+''.join('case %d:goto S%d_;'%(q,q) for q in range(Q))+'}')
for q,row in enumerate(rows):
    L.append('S%d_:switch(*p){'%q)
    for a in range(K):
        c=row[3*a:3*a+3]
        if c=='---':L.append('case %d:printf("HALT %%llu state %c sym %d head %%ld span %%ld %%ld\\n",n,(long)(p-t-SZ),(long)(lo-t-SZ),(long)(hi-t-SZ));return 0;'%(a,chr(65+q),a))
        else:
            w=c[0];d='+' if c[1]=='R' else '-';nx=ord(c[2])-65
            L.append('case %d:*p=%s;p%s%s;n++;if(p<lo)lo=p;if(p>hi)hi=p;if(__builtin_expect(n>=N,0)){cq=%d;goto done;}goto S%d_;'%(a,w,d,d,nx,nx))
    L.append('}')
L.append('done:{FILE*g=fopen(CK,"wb");long long dlo=lo-t-SZ,dhi=hi-t-SZ,dp=p-t-SZ;fwrite(&n,8,1,g);fwrite(&cq,4,1,g);fwrite(&dp,8,1,g);fwrite(&dlo,8,1,g);fwrite(&dhi,8,1,g);fwrite(t+SZ+dlo,1,dhi-dlo+1,g);fclose(g);}printf("PROGRESS %llu\\n",n);return 0;}')
src='\n'.join(L)
h=hashlib.md5((code+ck).encode()).hexdigest()[:10];d=os.path.join(tempfile.gettempdir(),'jitck_'+h);os.makedirs(d,exist_ok=True)
f=os.path.join(d,'s.c');b=os.path.join(d,'s.bin')
if not os.path.exists(b) or open(f).read()!=src:
    open(f,'w').write(src);subprocess.run(['gcc','-O2','-o',b,f],check=True)
os.execv(b,[b])
