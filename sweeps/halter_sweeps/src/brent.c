// brent.c - plain simulation with exact-configuration repeat detection (Brent) for machines that stay in a bounded region.
// usage: brent CODE cap  -> HALT steps | CYCLE start=.. period=.. | OUT steps (tape left the 8192-cell region) | CAP steps maxdist
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
#define N 8192
int main(int c,char**v){char*s=v[1];u64 cap=strtoull(v[2],0,10);int K=(int)(strchr(s,'_')-s)/3;int W[8][8],D[8][8],NX[8][8];char*p=s;int Q=0;
 while(*p){for(int a=0;a<K;a++){W[Q][a]=p[0]=='-'?0:p[0]-'0';D[Q][a]=p[1]=='L'?-1:1;NX[Q][a]=p[2]=='-'?-1:p[2]-'A';p+=3;}Q++;if(*p=='_')p++;}
 static unsigned char t[N],sv[N];int h=N/2,q=0;int lo=h,hi=h;u64 n=0,power=1,lam=1;int sq=0,sh=h;int saved=0;
 u64 maxd=0;
 // Brent: compare full config with saved one every step (cheap check on state/head first)
 memcpy(sv,t,N);sq=q;sh=h;
 while(n<cap){int a=t[h],nx=NX[q][a];if(nx<0){printf("HALT steps=%llu span=%d\n",n,hi-lo+1);return 0;}
  t[h]=W[q][a];h+=D[q][a];q=nx;n++;if(h<8||h>=N-8){printf("OUT steps=%llu\n",n);return 0;}if(h<lo)lo=h;if(h>hi)hi=h;
  if(q==sq&&h==sh&&!memcmp(t+lo-1,sv+lo-1,hi-lo+3)){printf("CYCLE period=%llu at_steps=%llu span=%d\n",lam,n,hi-lo+1);return 0;}
  if(lam==power){memcpy(sv+lo-1,t+lo-1,hi-lo+3);/* clear stale outside */sq=q;sh=h;power*=2;lam=0;}
  lam++;}
 printf("CAP steps=%llu span=%d\n",n,hi-lo+1);return 0;}
