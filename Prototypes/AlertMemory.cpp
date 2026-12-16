// DEU BICHO! - Gabriel Teodoro / GATEON Games
// Engine-independent NPC alert hysteresis; integer milliseconds.
#include <algorithm>
#include <cstdint>
namespace deu_bicho {
enum class Alert { Calm, Suspicious, Searching };
class AlertMemory {
    int evidence_ = 0;
    Alert state_ = Alert::Calm;
public:
    Alert update(std::int64_t elapsedMs, bool seesPlayer) noexcept {
        if (elapsedMs <= 0) return state_;
        const auto dt = std::min<std::int64_t>(elapsedMs, 10000);
        const auto delta = seesPlayer ? dt * 2 : -dt;
        evidence_ = static_cast<int>(std::clamp<std::int64_t>(evidence_ + delta, 0, 10000));
        if (evidence_ >= 8000) state_ = Alert::Searching;
        else if (state_ == Alert::Searching && evidence_ > 4000) return state_;
        else if (evidence_ >= 3000 || (state_ != Alert::Calm && evidence_ > 1000)) state_ = Alert::Suspicious;
        else state_ = Alert::Calm;
        return state_;
    }
    int evidence() const noexcept { return evidence_; }
    void reset() noexcept { evidence_ = 0; state_ = Alert::Calm; }
};
}
#ifdef DEU_BICHO_TEST
#include <cassert>
#include <limits>
#include <iostream>
int main() {
 using namespace deu_bicho;
 AlertMemory a,b;
 assert(a.update(0,true)==Alert::Calm);
 assert(a.update(-1,true)==Alert::Calm);
 assert(a.update(1500,true)==Alert::Suspicious);
 assert(a.update(2500,true)==Alert::Searching);
 assert(a.update(1000,false)==Alert::Searching);
 assert(a.update(3000,false)==Alert::Suspicious);
 assert(a.update(3000,false)==Alert::Calm);
 assert(a.update(std::numeric_limits<std::int64_t>::max(),true)==Alert::Searching);
 assert(a.evidence()==10000);
 a.reset(); assert(a.evidence()==0);
 for(int i=0;i<40;++i) a.update(100,true);
 b.update(4000,true); assert(a.evidence()==b.evidence());
 assert(a.update(1,false)==b.update(1,false));
 std::cout << "12 assertions passed\n";
}
#endif
