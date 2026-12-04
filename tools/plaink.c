// plaink.c: plain k-symbol reference simulator; usage plaink CODE steps -> HALT n | DUMP identical in format to acck --dump
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){const char*s=v[1];long long N=(long long)atof(v[2]);int Q=0,K,W[8][8],D[8][8],X[8][8];const char*e=strchr(s,'_');K=(e?e-s:strlen(s))/3;
 const char*p=s;while(*p){for(int a=0;a<K;a++){W[Q][a]=p[0]=='-'?0:p[0]-'0';D[Q][a]=p[1]=='L'?-1:1;X[Q][a]=p[2]=='-'?-1:p[2]-'A';p+=3;}Q++;if(*p=='_')p++;}
 long long SZ=1LL<<27;unsigned char*t=calloc(2*SZ,1);long long pos=SZ,mn=SZ,mx=SZ;int q=0;long long n;
 for(n=0;n<N;n++){int a=t[pos];if(X[q][a]<0){printf("HALT %lld\n",n);return 0;}t[pos]=W[q][a];pos+=D[q][a];q=X[q][a];if(pos<mn)mn=pos;if(pos>mx)mx=pos;}
 long long f=-1,l=-1;for(long long i=mn;i<=mx;i++)if(t[i]){if(f<0)f=i;l=i;}
 printf("DUMP state=%c head_rel=%lld tape=",'A'+q,f<0?0:pos-f);for(long long i=f;i>=0&&i<=l;i++)putchar('0'+t[i]);putchar('\n');return 0;}
