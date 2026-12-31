#pragma once
#include <algorithm>

// O mapa do caixa (approved 29/12): a raccoon can make a till print the night's receipt. It lists where the best food
// is tonight, one line per aisle, but the printer is loud and the Fiscal hears it. Once a night per till.
namespace deubicho {
struct FFood { int cell=-1,aisle=-1,value=0; };
struct Receipt {
  static constexpr int Lines=3,Tills=8,Noise=75,PrintTime=60; // noise 0..100, as the Fiscal hears it; he must stand at the till 3 s while it prints
  bool printed[Tills]{};
  void Start() { *this=Receipt{}; }
  // The best food of the night, at most one line per aisle, best first. Returns the number of lines, 0 if this till already printed.
  int Print(int till,const FFood* food,int n,FFood (&out)[Lines]) {
    if (till<0 || till>=Tills || printed[till]) return 0;
    printed[till]=true;
    int k=0;
    for (int i=0;i<n;++i) {
      const FFood& f=food[i];
      if (f.cell<0 || f.value<=0) continue;
      int same=-1; for (int j=0;j<k;++j) if (out[j].aisle==f.aisle) same=j;
      if (same>=0) { if (f.value>out[same].value) out[same]=f; continue; }
      if (k<Lines) { out[k++]=f; continue; }
      int low=0; for (int j=1;j<k;++j) if (out[j].value<out[low].value) low=j;
      if (f.value>out[low].value) out[low]=f;
    }
    std::stable_sort(out,out+k,[](const FFood& a,const FFood& b){ return a.value>b.value; });
    return k;
  }
};
} // namespace deubicho
