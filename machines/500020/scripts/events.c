// prints (time, w) at every "state A, head on a 4, all cells left of head blank" event; w = tape right of head up to last nonzero
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
  char buf[256]; FILE*f=fopen(argv[1],"r"); fgets(buf,256,f); fclose(f);
  long long N=(long long)atof(argv[2]);
  int W[2][6],D[2][6],T[2][6],H[2][6]; char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){
    if(p[0]=='-'){H[s][v]=1;W[s][v]=0;D[s][v]=0;T[s][v]=0;}
    else{H[s][v]=0;W[s][v]=p[0]-'0';D[s][v]=p[1]=='R'?1:-1;T[s][v]=p[2]-'A';}
    p+=3;} if(*p=='_')p++;}
  int SZ=1<<12; static unsigned char tp[1<<13]; int pos=SZ,mn=SZ,mx=SZ,st=0;
  for(long long t=0;t<N;t++){
    int v=tp[pos];
    if(st==0&&v==4&&pos==mn){ printf("%lld ",t); for(int i=pos+1;i<=mx;i++)putchar('0'+tp[i]); putchar('\n'); }
    if(H[st][v]){printf("HALT %lld\n",t);return 0;}
    tp[pos]=W[st][v]; pos+=D[st][v]; st=T[st][v];
    if(pos<mn)mn=pos; if(pos>mx)mx=pos;
  }
}
