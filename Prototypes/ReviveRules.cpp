// DEU BICHO! - Gabriel Teodoro / GATEON Games
// Standalone cooperative revive prototype; engine integration pending.
#include <cmath>
#include <algorithm>
#include <cassert>
#include <iostream>
namespace deu_bicho {
struct Revive {
 double progress = 0;
 bool step(double dt, bool downed, bool helper, bool safe, bool inRange) {
  if (!downed || !helper || !safe || !inRange) { progress=0; return false; }
  if (!std::isfinite(dt) || dt<=0) return false;
  progress=std::min(3.0,progress+std::min(dt,0.25));
  if(progress>=3.0) {progress=0; return true;}
  return false;
 }
};
}
#ifdef DEU_BICHO_TEST
int main(){using deu_bicho::Revive; Revive r;
 for(int i=0;i<11;++i) assert(!r.step(.25,true,true,true,true));
 assert(r.step(.25,true,true,true,true));
 assert(r.progress==0);
 r.step(.25,true,true,true,true); assert(!r.step(.25,true,true,false,true)); assert(r.progress==0);
 assert(!r.step(100,true,true,true,true)); assert(r.progress==.25);
 assert(!r.step(NAN,true,true,true,true)); assert(r.progress==.25);
 assert(!r.step(.25,true,false,true,true)); assert(r.progress==0);
 assert(!r.step(.25,false,true,true,true)); assert(!r.step(.25,true,true,true,false));
 std::cout<<"Revive tests passed\n";
}
#endif
