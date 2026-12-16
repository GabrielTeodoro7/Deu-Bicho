// DEU BICHO! - Gabriel Teodoro & GATEON Games
// Standalone C++17 prototype; Unreal integration pending.
#include <algorithm>
#include <cstdint>
#include <cassert>
#include <iostream>
namespace deubicho {
class NoiseBudget {
 int level_=0; int remainder_=0;
public:
 int level() const noexcept { return level_; }
 bool audible() const noexcept { return level_>=60; }
 bool emit(int strength, int occlusion) noexcept {
  if(strength<0 || strength>100 || occlusion<0 || occlusion>100) return false;
  level_=std::min(100,level_+strength*(100-occlusion)/100);
  return true;
 }
 bool advance(std::int64_t ms) noexcept {
  if(ms<0) return false;
  // 1 point per 100ms; cap before adding to avoid overflow.
  auto total=std::min<std::int64_t>(ms,10000)+remainder_;
  level_=std::max(0,level_-static_cast<int>(total/100));
  remainder_=level_==0?0:static_cast<int>(total%100);
  return true;
 }
 void reset() noexcept {level_=0; remainder_=0;}
};
}
int main(){
 using deubicho::NoiseBudget; NoiseBudget n;
 assert(n.level()==0 && !n.audible());
 assert(n.emit(80,50) && n.level()==40);
 assert(n.emit(20,0) && n.audible());
 assert(n.emit(100,100) && n.level()==60);
 assert(!n.emit(-1,0) && n.level()==60);
 assert(!n.emit(101,0) && !n.emit(1,101));
 assert(n.advance(99) && n.level()==60);
 assert(n.advance(1) && n.level()==59 && !n.audible());
 assert(!n.advance(-1) && n.level()==59);
 assert(n.emit(100,0) && n.level()==100);
 assert(n.advance(INT64_MAX) && n.level()==0);
 n.emit(70,0); n.reset(); assert(n.level()==0 && !n.audible());
 std::cout << "12 test cases passed\n";
}
