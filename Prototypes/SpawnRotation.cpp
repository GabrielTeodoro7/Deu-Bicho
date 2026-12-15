// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Engine-independent deterministic spawn selection; UE integration pending.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <optional>
#include <vector>
struct Spawn { unsigned id; bool enabled; bool occupied; bool visible; };
std::optional<unsigned> chooseSpawn(const std::vector<Spawn>& points, std::optional<unsigned> previous, std::uint32_t seed) {
    std::vector<unsigned> eligible;
    for (const auto& p : points) if (p.enabled && !p.occupied && !p.visible) eligible.push_back(p.id);
    std::sort(eligible.begin(), eligible.end());
    eligible.erase(std::unique(eligible.begin(), eligible.end()), eligible.end());
    if (eligible.size() > 1 && previous) eligible.erase(std::remove(eligible.begin(), eligible.end(), *previous), eligible.end());
    if (eligible.empty()) return std::nullopt;
    seed ^= seed >> 16; seed *= 0x7feb352du; seed ^= seed >> 15; seed *= 0x846ca68bu; seed ^= seed >> 16;
    return eligible[seed % eligible.size()];
}
#ifdef DEU_BICHO_SELF_TEST
int main() {
    assert(!chooseSpawn({}, {}, 0));
    assert(!chooseSpawn({{1,false,false,false},{2,true,true,false},{3,true,false,true}}, {}, 1));
    assert(chooseSpawn({{7,true,false,false}}, 7, 0)==7);
    std::vector<Spawn> p{{1,true,false,false},{2,true,false,false},{3,true,false,false},{2,true,false,false}};
    for (unsigned s=0;s<1000;++s) { auto a=chooseSpawn(p,1,s); assert(a && (*a==2 || *a==3)); auto q=p; std::reverse(q.begin(),q.end()); assert(a==chooseSpawn(q,1,s)); }
}
#endif
