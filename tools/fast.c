// Generic plain-C BB(2,6) simulator.  usage: fast m.txt maxsteps [extlog]
// Reads the machine string from the first line of m.txt (e.g. 1RB..._2LA...).
// Logs every edge extension as "L|R cell step" to extlog (default ext.log; use - for none).
// Prints HALT (with step count = transitions executed) or a no-halt summary.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage: fast m.txt maxsteps [extlog|-]\n");return 2;}
  char buf[256]; FILE*f=fopen(argv[1],"r"); if(!f||!fgets(buf,256,f)){fprintf(stderr,"cannot read %s\n",argv[1]);return 2;} fclose(f);
  long long N=(long long)atof(argv[2]);
  int W[2][6],D[2][6],T[2][6],H[2][6]; char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){
    if(p[0]=='-'){H[s][v]=1;W[s][v]=0;D[s][v]=0;T[s][v]=0;}
    else{H[s][v]=0;W[s][v]=p[0]-'0';D[s][v]=p[1]=='R'?1:-1;T[s][v]=p[2]-'A';}
    p+=3;} if(*p=='_')p++;}
  long long SZ=1LL<<28; unsigned char*tp=calloc(2*SZ,1);
  long long pos=SZ,mn=SZ,mx=SZ; int st=0; long long t;
  FILE*lg=NULL; const char*lgn=argc>3?argv[3]:"ext.log"; if(strcmp(lgn,"-"))lg=fopen(lgn,"w");
  for(t=0;t<N;t++){
    int v=tp[pos];
    if(H[st][v]){printf("HALT at step %lld state %c sym %d pos %lld span [%lld,%lld]\n",t,'A'+st,v,pos-SZ,mn-SZ,mx-SZ);return 0;}
    tp[pos]=W[st][v]; pos+=D[st][v]; st=T[st][v];
    if(pos<mn){mn=pos;if(lg)fprintf(lg,"L %lld %lld\n",mn-SZ,t+1);}
    if(pos>mx){mx=pos;if(lg)fprintf(lg,"R %lld %lld\n",mx-SZ,t+1);}
    if(pos<16||pos>2*SZ-16){printf("tape overflow at %lld\n",t);break;}
  }
  printf("no halt in %lld steps; span [%lld,%lld] head %lld state %c\n",t,mn-SZ,mx-SZ,pos-SZ,'A'+st);
  if(lg)fclose(lg); return 0;}
