// DEU BICHO! — Gabriel Teodoro & GATEON Games
// Standalone gameplay prototype; server-owned, single-threaded.
#include <array>
#include <cstdint>
#include <cassert>
#include <iostream>
namespace deubicho {
class PowerGrid {
public:
 enum class Circuit : unsigned { Lights, Cameras, Exit };
 enum class Result { Changed, Unchanged, Invalid, Locked };
 Result set(Circuit c, bool powered) noexcept {
  const auto i=static_cast<unsigned>(c);
  if(i>=states.size()) return Result::Invalid;
  if(!generator) return Result::Locked;
  if(states[i]==powered) return Result::Unchanged;
  states[i]=powered; return Result::Changed;
 }
 void setGenerator(bool powered) noexcept { generator=powered; }
 bool powered(Circuit c) const noexcept {
  const auto i=static_cast<unsigned>(c);
  return i<states.size() && generator && states[i];
 }
 // Emergency egress remains possible without electricity; alarm is separate.
 bool emergencyExitAvailable() const noexcept { return true; }
private:
 bool generator=true;
 std::array<bool,3> states{{true,true,true}};
};
}
#ifdef DEUBICHO_POWER_TEST
int main(){
 using G=deubicho::PowerGrid; using C=G::Circuit; using R=G::Result;
 G g;
 assert(g.powered(C::Lights));
 assert(g.powered(C::Cameras));
 assert(g.set(C::Cameras,false)==R::Changed);
 assert(!g.powered(C::Cameras));
 assert(g.powered(C::Lights));
 assert(g.set(C::Cameras,false)==R::Unchanged);
 g.setGenerator(false);
 assert(!g.powered(C::Lights));
 assert(!g.powered(C::Exit));
 assert(g.emergencyExitAvailable());
 assert(g.set(C::Lights,false)==R::Locked);
 g.setGenerator(true);
 assert(g.powered(C::Lights));
 assert(!g.powered(C::Cameras));
 assert(g.set(static_cast<C>(99),true)==R::Invalid);
 assert(!g.powered(static_cast<C>(99)));
 std::cout<<"14 assertions passed\n";
}
#endif
