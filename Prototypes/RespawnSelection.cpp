// DEU BICHO! — Gabriel Teodoro & GATEON Games
// Standalone C++17 prototype; Unreal integration pending.
#include <cstdint>
#include <optional>
#include <vector>
#include <algorithm>
namespace deubicho {
struct Spawn { std::uint32_t id; bool occupied, visible, reachable; };
// Caller supplies a server-generated random value; stable IDs make ordering irrelevant.
std::optional<std::uint32_t> SelectRespawn(const std::vector<Spawn>& points,
 std::uint32_t random, std::optional<std::uint32_t> previous = std::nullopt) {
 std::vector<std::uint32_t> eligible;
 for (const auto& p : points) {
  if (p.occupied || p.visible || !p.reachable) continue;
  // Reject ambiguous duplicate IDs, even if only one record is safe.
  if (std::count_if(points.begin(), points.end(), [&](const Spawn& q){return q.id==p.id;}) != 1) continue;
  eligible.push_back(p.id);
 }
 if (eligible.empty()) return std::nullopt;
 std::sort(eligible.begin(), eligible.end());
 if (previous && eligible.size()>1) eligible.erase(std::remove(eligible.begin(),eligible.end(),*previous),eligible.end());
 return eligible[random % eligible.size()];
}
}
#ifdef DEUBICHO_RESPAWN_TEST
#include <cassert>
#include <iostream>
int main(){using namespace deubicho;
 assert(!SelectRespawn({},0));
 assert(!SelectRespawn({{1,true,false,true}},0));
 assert(!SelectRespawn({{1,false,true,true}},0));
 assert(!SelectRespawn({{1,false,false,false}},0));
 assert(SelectRespawn({{1,false,false,true}},0,1)==1);
 std::vector<Spawn> p={{9,false,false,true},{2,false,false,true},{5,false,false,true}};
 assert(SelectRespawn(p,0)==2);
 assert(SelectRespawn(p,1)==5);
 assert(SelectRespawn(p,2)==9);
 assert(SelectRespawn(p,0,2)==5);
 assert(SelectRespawn(p,1,2)==9);
 std::reverse(p.begin(),p.end()); assert(SelectRespawn(p,1)==5);
 assert(!SelectRespawn({{1,false,false,true},{1,true,false,true}},0));
 std::cout<<"12 assertions passed\n";
}
#endif
