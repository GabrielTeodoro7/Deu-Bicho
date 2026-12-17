// Gabriel Teodoro & GATEON Games — DEU BICHO!
// Engine-independent cooperative contextual ping limiter. Time is server ticks.
#include <cstdint>
#include <array>
#include <cassert>
#include <iostream>
namespace DeuBicho {
class CoopPing {
    struct Slot { bool used=false; std::uint64_t last=0; };
    std::array<Slot,4> slots{};
public:
    enum class Result { Accepted, InvalidPlayer, Cooldown, StaleClock };
    Result request(unsigned player, std::uint64_t tick) noexcept {
        if(player>=slots.size()) return Result::InvalidPlayer;
        auto& s=slots[player];
        if(s.used && tick<s.last) return Result::StaleClock;
        if(s.used && tick-s.last<20) return Result::Cooldown;
        s={true,tick}; return Result::Accepted;
    }
    void reset() noexcept { slots={}; }
};
}
#ifdef DEU_BICHO_TEST
int main(){using P=DeuBicho::CoopPing; using R=P::Result; P p;
assert(p.request(0,0)==R::Accepted);
assert(p.request(0,0)==R::Cooldown);
assert(p.request(0,19)==R::Cooldown);
assert(p.request(1,19)==R::Accepted);
assert(p.request(0,20)==R::Accepted);
assert(p.request(0,19)==R::StaleClock);
assert(p.request(4,20)==R::InvalidPlayer);
assert(p.request(3,UINT64_MAX)==R::Accepted);
assert(p.request(3,0)==R::StaleClock);
p.reset(); assert(p.request(0,0)==R::Accepted);
std::cout<<"10 assertions passed\n";}
#endif
