// triage simulator: for each machine in stdin (id\tcode), run up to N steps, print extent at decade checkpoints
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct {uint8_t w,d,q;} T; // d: 0=L 1=R ; halt: w=255
int parse(const char*s,T t[2][6]){ if(strlen(s)!=37||s[18]!='_')return 0; for(int q=0;q<2;q++)for(int v=0;v<6;v++){const char*c=s+q*19+v*3; if(c[0]=='-'){t[q][v].w=255;}else{t[q][v].w=c[0]-'0';t[q][v].d=c[1]=='R';t[q][v].q=c[2]-'A';}} return 1;}
int main(int argc,char**argv){ long long N=argc>1?atoll(argv[1]):50000000LL; char id[64],code[64];
 const int W=1<<24; uint8_t*tape=malloc(W);
 while(scanf("%63s %63s",id,code)==2){ T t[2][6]; if(!parse(code,t))continue; memset(tape,0,W); int h=W/2,mn=h,mx=h,q=0; long long step=0,cp=1000; int halted=0; long long nz=0;
  printf("%s",id);
  int ovf=0;
  while(step<N){ // run to next checkpoint
   long long lim=cp<N?cp:N;
   while(step<lim){ uint8_t v=tape[h]; T*x=&t[q][v]; if(x->w==255){halted=1;break;} nz+=(v==0&&x->w!=0)-(v!=0&&x->w==0); tape[h]=x->w; h+=x->d?1:-1; q=x->q; step++; if(h<mn)mn=h; if(h>mx)mx=h; if(mn<16||mx>W-16){ovf=1;break;} }
   printf("\t%d,%d,%lld",h-W/2-0,0,nz); printf(":%d:%d",mn-W/2,mx-W/2);
   if(halted||ovf)break; cp*=10; }
  printf("\t%s\t%lld\n",halted?"HALT":ovf?"OVF":"-",step); }
}
