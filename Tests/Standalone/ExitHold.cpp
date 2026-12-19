// DEU BICHO! — Gabriel Teodoro & GATEON Games
#include <cstdint>
#include <cassert>
#include <iostream>
namespace deubicho {
class ExitHold {
  std::uint32_t required_, elapsed_=0;
  bool complete_=false;
public:
  explicit ExitHold(std::uint32_t required) : required_(required ? required : 1) {}
  // Server-authoritative snapshot: eligible crew, crew in zone, objective, danger.
  bool tick(std::uint32_t dt, unsigned eligible, unsigned present, bool objective, bool danger) noexcept {
    if (complete_) return true;
    if (!objective || danger || eligible==0 || present!=eligible) { elapsed_=0; return false; }
    const auto left=required_-elapsed_;
    elapsed_ += dt < left ? dt : left;
    return complete_=elapsed_==required_;
  }
  std::uint32_t elapsed() const noexcept { return elapsed_; }
  void reset() noexcept { elapsed_=0; complete_=false; }
};
}
int main(){
  using deubicho::ExitHold;
  ExitHold e(3000);
  assert(!e.tick(1000,2,1,true,false));
  assert(e.elapsed()==0);
  assert(!e.tick(1000,2,2,true,false));
  assert(e.elapsed()==1000);
  assert(!e.tick(1000,2,2,true,true));
  assert(e.elapsed()==0);
  assert(!e.tick(1000,0,0,true,false));
  assert(!e.tick(1000,2,3,true,false));
  assert(!e.tick(1000,2,2,false,false));
  assert(!e.tick(2999,2,2,true,false));
  assert(e.tick(UINT32_MAX,2,2,true,false));
  assert(e.elapsed()==3000);
  assert(e.tick(0,0,0,false,true));
  e.reset();
  assert(e.elapsed()==0);
  assert(!e.tick(0,1,1,true,false));
  ExitHold zero(0);
  assert(!zero.tick(0,1,1,true,false));
  assert(zero.tick(1,1,1,true,false));
  std::cout << "17 assertions passed\n";
}
