// DEU BICHO! — Gabriel Teodoro & GATEON Games
// Standalone route selection: bounded integer costs, deterministic ties.
#include <cstdint>
#include <vector>
#include <optional>
#include <cassert>
#include <iostream>
namespace deu {
struct Route { std::uint32_t id, distance, exposure, noise; bool blocked; };
std::optional<std::uint32_t> choose(const std::vector<Route>& routes, std::uint32_t dangerWeight) {
    std::optional<std::uint32_t> best;
    std::uint64_t cost = 0;
    for (const auto& r : routes) {
        if (r.blocked) continue;
        // Use 64-bit arithmetic; maximum score is UINT64_MAX.
        const auto score = std::uint64_t(r.distance) + r.noise + std::uint64_t(r.exposure) * dangerWeight;
        if (!best || score < cost || (score == cost && r.id < *best)) { best = r.id; cost = score; }
    }
    return best;
}
}
int main() {
    using deu::choose;
    assert(!choose({}, 1));
    assert(!choose({{1,1,1,1,true}}, 1));
    assert(choose({{1,1,9,0,false},{2,5,0,0,false}}, 1)==2);
    assert(choose({{1,1,9,0,false},{2,5,0,0,false}}, 0)==1);
    assert(choose({{2,1,0,0,false},{1,1,0,0,false}}, 1)==1);
    assert(choose({{1,1,0,9,false},{2,5,0,0,false}}, 1)==2);
    assert(choose({{1,0,0,0,true},{2,9,9,9,false}}, 1)==2);
    assert(choose({{1,UINT32_MAX,UINT32_MAX,UINT32_MAX,false},{2,0,0,0,false}}, UINT32_MAX)==2);
    std::cout << "8 assertions passed\n";
}
