#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  char buf[256];FILE*f=fopen(argv[1],"r");fgets(buf,256,f);fclose(f);long long N=(long long)atof(argv[2]);
  int W[2][6],D[2][6],T[2][6],H[2][6];char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){if(p[0]=='-'){H[s][v]=1;W[s][v]=D[s][v]=T[s][v]=0;}else{H[s][v]=0;W[s][v]=p[0]-'0';D[s][v]=p[1]=='R'?1:-1;T[s][v]=p[2]-'A';}p+=3;}if(*p=='_')p++;}
  long long SZ=1<<20;unsigned char*tp=calloc(2*SZ,1);long long pos=SZ;int st=0;
  long long cnt[2][6]={{0}};long long b2left[6]={0};long long bl=0;
  for(long long t=0;t<N;t++){int v=tp[pos];if(H[st][v]){printf("HALT %lld\n",t);return 0;}
    cnt[st][v]++; if(st==1&&v==2)b2left[tp[pos-1]]++;
    tp[pos]=W[st][v];pos+=D[st][v];st=T[st][v];}
  for(int s=0;s<2;s++){printf("%c:",'A'+s);for(int v=0;v<6;v++)printf(" %lld",cnt[s][v]);printf("\n");}
  printf("B reads 2: left neighbour histogram 0..5:");for(int i=0;i<6;i++)printf(" %lld",b2left[i]);printf("\n");return 0;}
