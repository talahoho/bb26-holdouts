#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
  char buf[256]; FILE*f=fopen(argv[1],"r"); if(!fgets(buf,256,f))return 1; fclose(f);
  long long maxs=atoll(argv[2]);
  int W[2][6],D[2][6],N[2][6],H[2][6];
  for(int s=0;s<2;s++)for(int c=0;c<6;c++){char*p=buf+s*19+c*3;
    if(p[0]=='-'){H[s][c]=1;}else{H[s][c]=0;W[s][c]=p[0]-'0';D[s][c]=p[1]=='R'?1:-1;N[s][c]=p[2]-'A';}}
  long long SZ=1<<20; unsigned char*t=calloc(SZ,1); long long pos=SZ/2; int s=0; long long n=0;
  long long lo=pos,hi=pos; int cnt=0;
  while(n<maxs){int c=t[pos]; if(H[s][c]){printf("HALT %lld\n",n);return 0;}
    t[pos]=W[s][c];pos+=D[s][c];s=N[s][c];n++; if(pos<lo)lo=pos; if(pos>hi)hi=pos;
    // clean check when head at lo
    if(pos==hi){
      long long i=lo; if(t[i]!=1)continue; i++; int a=0; while(t[i]==3){a++;i++;} if(t[i]!=4)continue; i++; int b=0; while(t[i]==5){b++;i++;}
      int cc=0; while(t[i]==1){cc++;i++;} while(i<=hi && t[i]==0)i++; if(i<=hi)continue;
      printf("%lld %c a=%d b=%d c=%d w=%lld\n",n,65+s,a,b,cc,hi-lo+1);
      if(++cnt>=atoi(argv[3]))break;
    }
  }
}
