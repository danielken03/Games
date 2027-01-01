// Independent check of the block puzzle (blocks/core.js). Shares no code with it: shapes are written out again here.
//   g++ -O3 -fopenmp -o /tmp/bs tools/blocks_solver.cpp
//   /tmp/bs all6           every possible way to put 7 X's on the 6x6 board (8,347,680), solved or proved impossible
//   /tmp/bs check < boards one board a line, "<size> <x> <x> ...": solves each from its X's alone
#include <bits/stdc++.h>
using namespace std; typedef unsigned __int128 B; typedef vector<pair<int,int>> Cs;
static const vector<vector<string>> S6={{"####"},{"##","##"},{"###",".#."},{"###","#.."},{"##.",".##"},{"###"},{"##","#."},{"##"},{"#"}};
static vector<vector<string>> set9(){vector<vector<string>> v={{"###.","####"},{"#..","##.",".##"},{"#.#","###"},{".#.","###",".#."},{"#..","#..","###"},{"###",".#.",".#."},{"##","##","#."},{"####","#..."}};
  for(auto&s:S6)if(s!=vector<string>{"####"})v.push_back(s);return v;}
struct Solver{int n;vector<vector<vector<B>>> at;/*[square][piece] masks whose first square is this one*/vector<int> size;int np;
  Solver(int n,const vector<vector<string>>&set):n(n){np=set.size();at.assign(n*n,vector<vector<B>>(np));
    for(int p=0;p<np;p++){Cs c;for(int r=0;r<(int)set[p].size();r++)for(int k=0;k<(int)set[p][r].size();k++)if(set[p][r][k]=='#')c.push_back({r,k});size.push_back(c.size());
      std::set<Cs> ways;for(int f=0;f<2;f++){for(int t=0;t<4;t++){int a=99,b=99;for(auto&q:c)a=min(a,q.first),b=min(b,q.second);Cs d;for(auto&q:c)d.push_back({q.first-a,q.second-b});sort(d.begin(),d.end());ways.insert(d);for(auto&q:c)q={q.second,-q.first};}for(auto&q:c)q.second=-q.second;}
      for(auto&w:ways)for(int r=0;r<n;r++)for(int k=0;k<n;k++){B m=0;bool ok=true;int first=999;for(auto&q:w){int y=r+q.first,x=k+q.second;if(y>=n||x>=n){ok=false;break;}m|=(B)1<<(y*n+x);first=min(first,y*n+x);}if(ok)at[first][p].push_back(m);}}}
  static int low(B b){uint64_t l=(uint64_t)b;return l?__builtin_ctzll(l):64+__builtin_ctzll((uint64_t)(b>>64));}
  // fill the first empty square with each unused piece in turn; the pieces add up to exactly the empty squares.
  // returns 1 solved, 0 impossible, -1 gave up after lim steps
  int go(B full,unsigned used,long&lim,mt19937*g)const{B e=~full&((((B)1)<<(n*n))-1);if(!e)return 1;if(--lim<0)return -1;int s=low(e);
    int o[20];for(int i=0;i<np;i++)o[i]=i;if(g)for(int i=np-1;i>0;i--)if((*g)()%3==0)swap(o[i],o[(*g)()%(i+1)]);
    for(int i=0;i<np;i++){int p=o[i];if(used>>p&1)continue;for(B m:at[s][p])if(!(m&full)){int r=go(full|m,used|1u<<p,lim,g);if(r)return r;}}return 0;}
};
int main(int c,char**v){Solver s6(6,S6),s9(9,set9());int a=0,b=0;for(int x:s6.size)a+=x;for(int x:s9.size)b+=x;fprintf(stderr,"cells: %d + 7 = 36? %d   %d + 14 = 81? %d\n",a,a+7==36,b,b+14==81);
  if(string(v[1])=="all6"){long tot=0,ok=0;vector<uint64_t> L;
    for(uint64_t m=127;m<(1ULL<<36);){L.push_back(m);uint64_t q=m&-m,r=m+q;m=(((r^m)>>2)/q)|r;}
    #pragma omp parallel for schedule(dynamic,2000) reduction(+:tot,ok)
    for(size_t i=0;i<L.size();i++){long lim=LONG_MAX;tot++;ok+=s6.go(L[i],0,lim,nullptr)==1;}
    printf("all %ld boards: %ld solvable (%.2f%%), %ld impossible\n",tot,ok,100.0*ok/tot,tot-ok);return 0;}
  vector<pair<int,B>> L;string line;while(getline(cin,line)){stringstream t(line);int n,x;t>>n;B m=0;int k=0;while(t>>x)m|=(B)1<<x,k++;if(k!=(n==6?7:14)){puts("BAD COUNT");return 1;}L.push_back({n,m});}
  long ok=0,no=0,un=0;
  #pragma omp parallel for schedule(dynamic,20) reduction(+:ok,no,un)
  for(size_t i=0;i<L.size();i++){const Solver&s=L[i].first==6?s6:s9;int r=-1;mt19937 g(i);for(int t=0;t<40&&r<0;t++){long lim=t<39?200000L<<(t/8):2000000000L;r=s.go(L[i].second,0,lim,t?&g:nullptr);}
    ok+=r==1;no+=r==0;un+=r<0;if(r!=1){
      #pragma omp critical
      printf("board %zu: %s\n",i,r?"gave up":"IMPOSSIBLE");}}
  printf("%zu boards: %ld solved, %ld impossible, %ld undecided\n",L.size(),ok,no,un);return no?1:0;}
