#define main hlb_main
#include "hlb.cpp"
#undef main
int main(int argc,char**argv){ // cfgchk listfile secs mb hl : for every machine run all 6 configs, print steps per config
  FILE*f=fopen(argv[1],"r");double secs=atof(argv[2]);int mb=atoi(argv[3]),hl=atoi(argv[4]);
  static const int CL[6]={16,12,16,10,14,16};static const u64 CP[6]={21845,40000,1000,60001,65000,50000};
  MAXN=1u<<mb;NHS=(size_t)MAXN*2;NL=(uint32_t*)calloc(MAXN,4);NR=(uint32_t*)calloc(MAXN,4);NHT=(uint32_t*)calloc(NHS,4);HMS=1ull<<hl;HM=(MemoE*)calloc(HMS,sizeof(MemoE));
  char line[256];while(fgets(line,sizeof line,f)){char*sp=strchr(line,' ');if(sp)*sp=0;parse(line);printf("%s",line);
    for(int c=0;c<6;c++){Res r=run1(secs,CL[c],CP[c]);char a[48];p128(r.steps,a);printf(" %s%s",r.status==1?"":"?",a);}puts("");fflush(stdout);}}
