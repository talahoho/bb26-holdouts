// fast2.c - faster plain simulator for BB(2,6): same result as tools/fast.c, no logging.
//   usage: fast2 m.txt maxsteps        prints "HALT at step N ..." (transitions executed, halting '---' not counted) or "no halt in N steps"
// Differences from fast.c: packed transition table (write | move | next | halt flag in one int), tape bounds checked once per chunk of
// CH steps (the head moves at most one cell per step, so a margin of CH cells is enough), no min/max tracking.
// Written to give a second, independent, quick way to confirm long halters by plain simulation (about 1.5-2x faster than fast.c).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define CH 4096
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage: fast2 m.txt maxsteps\n");return 2;}
  char buf[256]; FILE*f=fopen(argv[1],"r"); if(!f||!fgets(buf,256,f)){fprintf(stderr,"cannot read %s\n",argv[1]);return 2;} fclose(f);
  int64_t N=(int64_t)atof(argv[2]);
  // entry: bits 0-2 write, bit 3 move right, bits 4-5 unused, bit 6 halt, bit 7 next state; index = st*8+sym  (sym 0..5)
  uint8_t T[16]; memset(T,0,sizeof T); char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){
    if(p[0]=='-') T[s*8+v]=0x40; else T[s*8+v]=(p[0]-'0')|(p[1]=='R'?8:0)|((p[2]-'A')<<7);
    p+=3;} if(*p=='_')p++;}
  int64_t SZ=(int64_t)1<<30; uint8_t*tape=calloc(2*SZ,1);
  uint8_t*q=tape+SZ; int st=0; int64_t t=0;
  while(t<N){
    int64_t n=N-t; if(n>CH)n=CH;
    if(q<tape+CH+16||q>tape+2*SZ-CH-16){printf("tape overflow at %lld\n",(long long)t);return 1;}
    int64_t i;
    for(i=0;i<n;i++){
      uint8_t e=T[(st<<3)|*q];
      if(e&0x40){t+=i; printf("HALT at step %lld state %c sym %d pos %lld\n",(long long)t,'A'+st,*q,(long long)(q-tape-SZ));return 0;}
      *q=e&7; q+=(e&8)?1:-1; st=e>>7;
    }
    t+=n;
  }
  printf("no halt in %lld steps; head %lld state %c\n",(long long)t,(long long)(q-tape-SZ),'A'+st);
  return 0;}
