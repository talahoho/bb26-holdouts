// plain: ext CODE maxsteps -> lines "x step" for first visit of each new extreme (step = transitions executed on arrival)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){const char*s=v[1];long long N=(long long)atof(v[2]);int K,Q=0,W[8][8],D[8][8],T[8][8];
 const char*e=strchr(s,'_');int len=e?(int)(e-s):(int)strlen(s);K=len/3;const char*p=s;
 while(*p&&Q<8){for(int a=0;a<K;a++){W[Q][a]=p[0]=='-'?0:p[0]-'0';D[Q][a]=p[1]=='L'?-1:1;T[Q][a]=p[2]=='-'?-1:p[2]-'A';p+=3;}Q++;if(*p=='_')p++;}
 long long SZ=1LL<<27;unsigned char*t=calloc(2*SZ,1);long long pos=SZ,mn=SZ,mx=SZ,st=0,i;
 for(i=0;i<N;i++){int sym=t[pos];int nx=T[st][sym];if(nx<0){printf("HALT %lld\n",i);break;}t[pos]=W[st][sym];pos+=D[st][sym];st=nx;
  if(pos<mn){mn=pos;printf("%lld %lld\n",mn-SZ,i+1);}if(pos>mx){mx=pos;printf("%lld %lld\n",mx-SZ,i+1);}if(pos<8||pos>2*SZ-8)break;}
 return 0;}
