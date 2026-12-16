// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Standalone prototype. Server must supply validated proximity and elapsed ticks.
#include <cstdint>
#include <algorithm>
namespace deu_bicho {
struct Revive {
    enum class State { Down, Revived, Expired };
    State state = State::Down;
    std::uint32_t remaining, progress = 0;
    const std::uint32_t required;
    Revive(std::uint32_t bleedout, std::uint32_t duration)
        : remaining(bleedout), required(std::max(1u, duration)) {
        if (!remaining) state = State::Expired;
    }
    void tick(std::uint32_t elapsed, bool eligibleHelper) {
        if (state != State::Down) return;
        if (!eligibleHelper) progress = 0;
        const auto needed = required - progress;
        // Expiry wins ties; no progress after terminal state.
        if (eligibleHelper && needed <= elapsed && needed < remaining) {
            progress = required; remaining -= needed; state = State::Revived; return;
        }
        if (elapsed >= remaining) { remaining = 0; state = State::Expired; return; }
        remaining -= elapsed;
        if (eligibleHelper) progress += elapsed;
    }
};
}
#ifdef REVIVE_TEST
#include <cassert>
#include <limits>
int main() {
    using R = deu_bicho::Revive; using S = R::State;
    R a(10,3); a.tick(2,true); assert(a.progress==2); a.tick(1,true); assert(a.state==S::Revived); a.tick(100,false); assert(a.state==S::Revived);
    R b(10,3); b.tick(2,true); b.tick(1,false); assert(b.progress==0); b.tick(2,true); assert(b.state==S::Down);
    R c(3,3); c.tick(3,true); assert(c.state==S::Expired); c.tick(1,true); assert(c.state==S::Expired);
    R d(0,3); assert(d.state==S::Expired);
    R e(5,0); e.tick(1,true); assert(e.state==S::Revived);
    R f(10,3); f.tick(9,true); assert(f.state==S::Revived && f.remaining==7);
    R g(10,3); g.tick(9,false); assert(g.remaining==1); g.tick(1,true); assert(g.state==S::Expired);
    R h(std::numeric_limits<std::uint32_t>::max(),std::numeric_limits<std::uint32_t>::max()); h.tick(1,true); h.tick(std::numeric_limits<std::uint32_t>::max(),true); assert(h.state==S::Expired);
}
#endif
