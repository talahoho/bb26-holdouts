// snap m.txt maxsteps : tape snapshot (RLE) at every left-edge extension
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
  char buf[256];FILE*f=fopen(argv[1],"r");fgets(buf,256,f);fclose(f);long long N=(long long)atof(argv[2]);
  int W[2][6],D[2][6],T[2][6],H[2][6];char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){if(p[0]=='-'){H[s][v]=1;W[s][v]=D[s][v]=T[s][v]=0;}else{H[s][v]=0;W[s][v]=p[0]-'0';D[s][v]=p[1]=='R'?1:-1;T[s][v]=p[2]-'A';}p+=3;}if(*p=='_')p++;}
  long long SZ=1<<20;unsigned char*tp=calloc(2*SZ,1);long long pos=SZ,mn=SZ,mx=SZ;int st=0;
  for(long long t=0;t<N;t++){int v=tp[pos];if(H[st][v]){printf("HALT %lld\n",t);return 0;}
    tp[pos]=W[st][v];pos+=D[st][v];st=T[st][v];if(pos>mx)mx=pos;
    if(pos<mn){mn=pos;
      printf("t=%lld L=%lld R=%lld w=%lld st=%c :",t+1,mn-SZ,mx-SZ,mx-mn+1,'A'+st);
      long long i=mn;while(i<=mx){int c=tp[i];long long j=i;while(j<=mx&&tp[j]==c)j++;if(j-i>1)printf(" %d^%lld",c,j-i);else printf(" %d",c);i=j;}printf("\n");}
  }
  return 0;}
