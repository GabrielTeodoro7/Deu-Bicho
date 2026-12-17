// DEU BICHO! — Gabriel Teodoro & GATEON Games
// Portable prototype: server-authoritative extraction eligibility.
#include <cstdint>
#include <cassert>
#include <iostream>
namespace deu_bicho {
struct ExtractionGate {
    enum class Result { Waiting, Holding, Extracted, Invalid };
    std::uint64_t held = 0;
    bool extracted = false;
    static constexpr std::uint64_t requiredTicks = 30;
    Result step(unsigned active, unsigned inside, bool alarm, unsigned loot, std::uint64_t ticks) noexcept {
        if (active == 0 || active > 4 || inside > active || ticks > 10) return Result::Invalid;
        if (extracted) return Result::Extracted;
        if (inside != active || alarm || loot == 0) { held = 0; return Result::Waiting; }
        held += ticks;
        if (held >= requiredTicks) { held = requiredTicks; extracted = true; return Result::Extracted; }
        return Result::Holding;
    }
};
}
#ifdef DEU_BICHO_SELF_TEST
int main() {
    using G = deu_bicho::ExtractionGate; using R = G::Result;
    G g;
    assert(g.step(0,0,false,1,10)==R::Invalid);
    assert(g.step(5,5,false,1,10)==R::Invalid);
    assert(g.step(2,3,false,1,10)==R::Invalid);
    assert(g.step(2,2,false,1,11)==R::Invalid);
    assert(g.step(2,1,false,1,10)==R::Waiting);
    assert(g.step(2,2,false,0,10)==R::Waiting);
    assert(g.step(2,2,false,1,10)==R::Holding && g.held==10);
    assert(g.step(2,2,true,1,10)==R::Waiting && g.held==0);
    assert(g.step(2,2,false,1,10)==R::Holding);
    assert(g.step(2,2,false,1,10)==R::Holding);
    assert(g.step(2,2,false,1,10)==R::Extracted);
    assert(g.step(2,0,true,0,10)==R::Extracted);
    std::cout << "12 assertions passed\n";
}
#endif
