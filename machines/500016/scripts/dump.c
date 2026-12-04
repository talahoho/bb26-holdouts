#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  long long N=atoll(argv[1]);
  char buf[128];FILE*f=fopen("m.txt","r");if(!fgets(buf,128,f))return 1;fclose(f);
  int W[2][6],D[2][6],T[2][6];char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){if(p[0]=='-'){W[s][v]=0;D[s][v]=0;T[s][v]=s;}else{W[s][v]=p[0]-'0';D[s][v]=p[1]=='R'?1:-1;T[s][v]=p[2]-'A';}p+=3;}if(*p=='_')p++;}
  long long SZ=1LL<<24;unsigned char*tp=calloc(2*SZ,1);long long pos=SZ,mn=SZ,mx=SZ;int st=0;
  for(long long t=0;t<N;t++){int v=tp[pos];tp[pos]=W[st][v];pos+=D[st][v];st=T[st][v];if(pos<mn)mn=pos;if(pos>mx)mx=pos;}
  printf("N=%lld pos=%lld state=%c span=[%lld,%lld]\n",N,pos-SZ,'A'+st,mn-SZ,mx-SZ);
  for(long long i=mn;i<=mx;i++){putchar('0'+tp[i]);}
  putchar('\n');return 0;}
