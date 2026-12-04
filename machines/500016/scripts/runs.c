#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  long long N=atoll(argv[1]);int MINLEN=atoi(argv[2]);
  char buf[128];FILE*f=fopen("m.txt","r");if(!fgets(buf,128,f))return 1;fclose(f);
  int W[2][6],D[2][6],T[2][6];char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){if(p[0]=='-'){W[s][v]=0;D[s][v]=0;T[s][v]=s;}else{W[s][v]=p[0]-'0';D[s][v]=p[1]=='R'?1:-1;T[s][v]=p[2]-'A';}p+=3;}if(*p=='_')p++;}
  long long SZ=1LL<<24;unsigned char*tp=calloc(2*SZ,1);long long pos=SZ;int st=0;
  int dir=0;long long start=SZ,t0=0;
  for(long long t=1;t<=N;t++){int v=tp[pos];tp[pos]=W[st][v];int d=D[st][v];pos+=d;st=T[st][v];
    if(d!=dir){ if(dir!=0 && llabs(pos-d-start)>=MINLEN) printf("t=%lld %c from %lld to %lld len %lld\n",t0,dir>0?'R':'L',start-SZ,pos-d-SZ,llabs(pos-d-start)); dir=d;start=pos-d;t0=t;}
  }
  return 0;}
