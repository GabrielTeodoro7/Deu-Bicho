// DEU BICHO! | Gabriel Teodoro / GATEON Games
// Engine-independent disguise durability; authoritative caller supplies elapsed milliseconds.
#include <algorithm>
#include <cstdint>
namespace gateon {
class Disguise {
 int integrity_=10000;
public:
 int integrity() const noexcept { return integrity_; }
 bool active() const noexcept { return integrity_>0; }
 void equip() noexcept { integrity_=10000; }
 void tick(int milliseconds, bool sprinting, bool observed) noexcept {
  if(milliseconds<=0 || !active()) return;
  const int rate=(sprinting?2:0)+(observed?3:0);
  const auto loss=static_cast<std::int64_t>(milliseconds)*rate;
  integrity_=static_cast<int>(std::max<std::int64_t>(0,integrity_-loss));
 }
 void caughtStealing() noexcept { integrity_=0; }
};
}
#ifdef DISGUISE_TEST
#include <cassert>
#include <climits>
int main(){
 gateon::Disguise d; assert(d.active()); assert(d.integrity()==10000);
 d.tick(1000,false,false); assert(d.integrity()==10000);
 d.tick(1000,true,false); assert(d.integrity()==8000);
 d.tick(1000,false,true); assert(d.integrity()==5000);
 d.tick(-1,true,true); assert(d.integrity()==5000);
 d.tick(1000,true,true); assert(!d.active());
 d.tick(INT_MAX,true,true); assert(d.integrity()==0);
 d.equip(); assert(d.active()); d.tick(INT_MAX,true,true); assert(!d.active());
 d.equip(); d.caughtStealing(); assert(!d.active());
 gateon::Disguise a,b; a.tick(1000,true,true); for(int i=0;i<10;++i)b.tick(100,true,true); assert(a.integrity()==b.integrity());
}
#endif
