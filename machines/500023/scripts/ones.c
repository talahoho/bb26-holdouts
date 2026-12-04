// ones m.txt maxsteps : statistics of 1-cells strictly right of the head (halt needs B entering a 1 moving right)
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  char buf[256];FILE*f=fopen(argv[1],"r");fgets(buf,256,f);fclose(f);long long N=(long long)atof(argv[2]);
  int W[2][6],D[2][6],T[2][6],H[2][6];char*p=buf;
  for(int s=0;s<2;s++){for(int v=0;v<6;v++){if(p[0]=='-'){H[s][v]=1;W[s][v]=D[s][v]=T[s][v]=0;}else{H[s][v]=0;W[s][v]=p[0]-'0';D[s][v]=p[1]=='R'?1:-1;T[s][v]=p[2]-'A';}p+=3;}if(*p=='_')p++;}
  long long SZ=1<<20;unsigned char*tp=calloc(2*SZ,1);long long pos=SZ,mx=SZ;int st=0;
  long long hist[8]={0};long long Bright1=0;
  for(long long t=0;t<N;t++){int v=tp[pos];if(H[st][v]){printf("HALT %lld\n",t);return 0;}
    // count ones right of head
    int c=0;for(long long i=pos+1;i<=mx;i++)c+=(tp[i]==1);
    hist[c>7?7:c]++;
    tp[pos]=W[st][v];pos+=D[st][v];st=T[st][v];if(pos>mx)mx=pos;}
  printf("steps %lld; histogram of #1-cells right of head (0..7+):",N);for(int i=0;i<8;i++)printf(" %lld",hist[i]);printf("\n");return 0;}
