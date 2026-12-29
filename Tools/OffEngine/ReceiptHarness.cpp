#undef NDEBUG
// O mapa do caixa: the 3 best foods, one per aisle, best first; each till prints once a night.
#include "Rules/Receipt.h"
#include <cassert>
#include <cstdio>
using namespace deubicho;
int main() {
  const FFood food[]={{10,1,5},{11,1,9},{20,2,7},{30,3,2},{40,4,8},{50,5,0},{-1,6,99},{12,1,3}};
  Receipt r; r.Start(); FFood out[Receipt::Lines];
  const int n=r.Print(0,food,8,out);
  assert(n==3 && out[0].cell==11 && out[1].cell==40 && out[2].cell==20);          // 9 in aisle 1 beats 5 there; 2 and empty and no cell are out
  assert(r.Print(0,food,8,out)==0 && r.Print(1,food,8,out)==3 && r.Print(9,food,8,out)==0); // same till: once; another till: yes
  Receipt q; q.Start(); assert(q.Print(2,food,2,out)==1 && out[0].value==9);          // two foods in one aisle: one line
  unsigned x=3;
  for (int night=0;night<2000;++night) {
    FFood f[40]; for (auto& e:f) { x^=x<<13; x^=x>>17; x^=x<<5; e={int(x%300),int(x/300%9),int(x/2700%20)}; }
    Receipt k; k.Start(); FFood o[Receipt::Lines]; const int m=k.Print(0,f,40,o);
    for (int i=0;i<m;++i) { for (int j=0;j<i;++j) assert(o[i].aisle!=o[j].aisle && o[i].value<=o[j].value);
      for (const auto& e:f) if (e.aisle==o[i].aisle && e.cell>=0) assert(e.value<=o[i].value); }    // the best of its aisle
    if (m==Receipt::Lines) for (const auto& e:f) { bool in=false; for (int i=0;i<m;++i) in|=o[i].aisle==e.aisle; if (!in) assert(e.value<=o[m-1].value); } // no left-out aisle beats the last line
  }
  std::puts("ReceiptHarness: best 3 foods, one per aisle, each till prints once");
}
