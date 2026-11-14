public class Sim{public static void main(String[] a){String code=a[0];double secs=Double.parseDouble(a[1]);int nq=0;int[][] W=new int[8][2],D=new int[8][2],N=new int[8][2];int p=0;
 while(p<code.length()){for(int s=0;s<2;s++){char c0=code.charAt(p),c1=code.charAt(p+1),c2=code.charAt(p+2);W[nq][s]=c0=='-'?0:c0-'0';D[nq][s]=c1=='L'?-1:1;N[nq][s]=c2=='-'?-1:(c2=='Z'?-2:c2-'A');p+=3;}nq++;if(p<code.length()&&code.charAt(p)=='_')p++;}
 byte[] t=new byte[1<<26];int pos=1<<25,q=0;long n=0;long dl=System.nanoTime()+(long)(secs*1e9);int status=0;
 outer:for(;;){for(int i=0;i<(1<<20);i++){int s=t[pos],nx=N[q][s];if(nx<0){if(nx==-2){t[pos]=(byte)W[q][s];n++;}status=1;break outer;}t[pos]=(byte)W[q][s];pos+=D[q][s];q=nx;n++;}
  if(System.nanoTime()>dl)break;if(pos<(1<<22)||pos>(1<<26)-(1<<22)){status=3;break;}}
 System.out.println("RES status="+status+" steps="+n+" log="+(n>0?Math.log10((double)n):0));}}

