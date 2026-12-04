#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){char*s=v[1];unsigned long long cap=strtoull(v[2],0,10);int K=(int)(strchr(s,'_')-s)/3;int W[8][8],D[8][8],N[8][8];char*p=s;int Q=0;
while(*p){for(int a=0;a<K;a++){W[Q][a]=p[0]=='-'?0:p[0]-'0';D[Q][a]=p[1]=='L'?-1:1;N[Q][a]=p[2]=='-'?-1:p[2]-'A';p+=3;}Q++;if(*p=='_')p++;}
long L=1L<<31;unsigned char*t=calloc(L,1);long h=L/2;int q=0;unsigned long long n=0;
while(n<cap){int a=t[h];int nx=N[q][a];if(nx<0){printf("HALT steps=%llu\n",n);return 0;}t[h]=W[q][a];h+=D[q][a];q=nx;n++;if(h<=0||h>=L-1){printf("TAPEOUT n=%llu\n",n);return 0;}}
printf("CAP n=%llu\n",n);return 0;}
