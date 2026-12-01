/* Randomised backtracking search for 7x9 binary arrays (wrap-around) in which every non-zero
   3x2 window appears exactly once and the zero window never appears (PRBA property).
   Prints each array found as 7 lines of 9 bits, then a blank line. Usage: search_7x9 seed count */
#include <stdio.h>
#include <stdlib.h>
#define R 7
#define C 9
#define r 3
#define c 2
static int g[R][C]; static int used[64]; static long nodes, limit;
static int order[R*C][2];
static int win(int i,int j,int *full){ int v=0; *full=1;
  for(int a=0;a<r;a++)for(int b=0;b<c;b++){int x=g[(i+a)%R][(j+b)%C]; if(x<0){*full=0;return 0;} v|=x<<(a*c+b);} return v;}
static int place(int k){ if(k==R*C) return 1; if(++nodes>limit) return -1;
  int i=order[k][0], j=order[k][1]; int first=rand()&1;
  for(int t=0;t<2;t++){ int v=t^first; g[i][j]=v; int added[r*c], na=0, ok=1;
    for(int a=0;a<r&&ok;a++)for(int b=0;b<c&&ok;b++){ int x=(i-a+R)%R, y=(j-b+C)%C, full; int w=win(x,y,&full);
      if(!full) continue; if(w==0||used[w]){ok=0;break;} used[w]=1; added[na++]=w; }
    if(ok){ int res=place(k+1); if(res!=0) return res; }
    for(int q=0;q<na;q++) used[added[q]]=0; }
  g[i][j]=-1; return 0; }
int main(int argc,char**argv){ int seed=atoi(argv[1]), want=atoi(argv[2]); srand(seed); int found=0;
  for(int k=0;k<R*C;k++){order[k][0]=k/C; order[k][1]=k%C;}
  for(long tries=0; found<want; tries++){
    for(int i=0;i<R;i++)for(int j=0;j<C;j++)g[i][j]=-1; for(int w=0;w<64;w++)used[w]=0;
    nodes=0; limit=2000000; if(place(0)==1){ found++; for(int i=0;i<R;i++){for(int j=0;j<C;j++)putchar('0'+g[i][j]); putchar('\n');} putchar('\n'); fflush(stdout);} }
  return 0; }
