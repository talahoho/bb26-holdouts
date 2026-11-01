// from clean stop (B, 1 3^a 4 5^b, head on blank right) run to next clean stop (pos==hi, parse). usage: trans m.txt a b maxsteps
#include <stdio.h>
#include <stdlib.h>
int W[2][6],D[2][6],N[2][6],H[2][6];
int main(int argc,char**argv){
  char buf[256]; FILE*f=fopen(argv[1],"r"); if(!fgets(buf,256,f))return 1; fclose(f);
  for(int s=0;s<2;s++)for(int c=0;c<6;c++){char*p=buf+s*19+c*3;
    if(p[0]=='-'){H[s][c]=1;}else{H[s][c]=0;W[s][c]=p[0]-'0';D[s][c]=p[1]=='R'?1:-1;N[s][c]=p[2]-'A';}}
  int a=atoi(argv[2]),b=atoi(argv[3]); long long maxs=atoll(argv[4]);
  long long SZ=1<<20; unsigned char*t=calloc(SZ,1); long long pos=SZ/2,lo=pos; int s=1;
  t[pos++]=1; for(int i=0;i<a;i++)t[pos++]=3; t[pos++]=4; for(int i=0;i<b;i++)t[pos++]=5;
  long long hi=pos; long long n=0;
  while(n<maxs){int c=t[pos]; if(H[s][c]){printf("HALT %lld\n",n);return 0;}
    t[pos]=W[s][c];pos+=D[s][c];s=N[s][c];n++; if(pos<lo)lo=pos; if(pos>hi)hi=pos;
    if(pos==hi){ long long i=lo; if(t[i]!=1)continue; i++; int aa=0; while(t[i]==3){aa++;i++;} if(t[i]!=4)continue; i++; int bb=0; while(t[i]==5){bb++;i++;}
      int cc=0; while(t[i]==1){cc++;i++;} while(i<=hi && t[i]==0)i++; if(i<=hi)continue;
      if(s==1&&cc==0&&aa==a&&bb==b) continue;
      printf("%c a=%d b=%d c=%d steps=%lld lo=%lld\n",65+s,aa,bb,cc,n,lo-SZ/2); return 0; }
  }
  printf("none in %lld (width %lld)\n",maxs,hi-lo);
}
