// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Engine-independent prototype; server must supply monotonic ticks and authenticated crew IDs.
#include <array>
#include <cstdint>
#include <optional>
namespace deu_bicho {
class CrewPing {
public:
 enum class Kind { Danger, Help, Objective };
 struct Ping { Kind kind; int target; std::uint64_t tick; };
 bool send(unsigned player, Kind kind, int target, std::uint64_t now) {
  if(player>=slots.size() || target<0 || (kind!=Kind::Danger && kind!=Kind::Help && kind!=Kind::Objective)) return false;
  auto& p=slots[player];
  if(p && (now<p->tick || now-p->tick<cooldown)) return false;
  p=Ping{kind,target,now}; return true;
 }
 std::optional<Ping> active(unsigned player, std::uint64_t now) const {
  if(player>=slots.size()) return {};
  const auto& p=slots[player];
  if(!p || now<p->tick || now-p->tick>=lifetime) return {};
  return p;
 }
 void reset(){ slots={}; }
private:
 static constexpr std::uint64_t cooldown=2, lifetime=8;
 std::array<std::optional<Ping>,4> slots{};
};
}
#ifdef DEU_BICHO_TEST
#include <cassert>
#include <limits>
int main(){
 using P=deu_bicho::CrewPing; P p;
 assert(!p.active(0,0));
 assert(!p.send(4,P::Kind::Help,1,0));
 assert(!p.send(0,P::Kind::Help,-1,0));
 assert(!p.send(0,static_cast<P::Kind>(99),1,0));
 assert(p.send(0,P::Kind::Help,1,10));
 assert(!p.send(0,P::Kind::Danger,2,11));
 assert(!p.send(0,P::Kind::Danger,2,9));
 assert(p.send(1,P::Kind::Objective,3,11));
 assert(p.active(0,17)->target==1);
 assert(!p.active(0,18));
 assert(!p.active(1,10));
 assert(p.send(0,P::Kind::Danger,2,18));
 assert(p.active(0,18)->kind==P::Kind::Danger);
 assert(!p.active(4,18));
 p.reset(); assert(!p.active(1,18));
 auto max=std::numeric_limits<std::uint64_t>::max();
 assert(p.send(0,P::Kind::Help,0,max));
 assert(p.active(0,max));
 assert(!p.send(0,P::Kind::Help,0,0));
}
#endif
