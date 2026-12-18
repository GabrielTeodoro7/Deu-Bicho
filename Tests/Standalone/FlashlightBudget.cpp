// DEU BICHO! — Gabriel Teodoro & GATEON Games
// Standalone deterministic flashlight battery model. Server-owned elapsed time.
#include <cstdint>
#include <algorithm>
namespace deubicho {
class FlashlightBudget {
public:
    explicit FlashlightBudget(std::uint32_t capacity) : capacity_(capacity), remaining_(capacity) {}
    bool setEnabled(bool enabled) noexcept {
        enabled_ = enabled && remaining_ != 0;
        return enabled_;
    }
    void advance(std::uint32_t elapsedMs) noexcept {
        if (!enabled_) return;
        remaining_ -= std::min(remaining_, elapsedMs);
        if (!remaining_) enabled_ = false;
    }
    // Returns accepted charge; recharging never silently switches the light on.
    std::uint32_t recharge(std::uint32_t amount) noexcept {
        const auto accepted = std::min(amount, capacity_ - remaining_);
        remaining_ += accepted;
        return accepted;
    }
    bool enabled() const noexcept { return enabled_; }
    std::uint32_t remaining() const noexcept { return remaining_; }
    bool low() const noexcept { return remaining_ <= capacity_ / 5; }
private:
    std::uint32_t capacity_, remaining_;
    bool enabled_ = false;
};
}
#ifdef DEUBICHO_FLASHLIGHT_TEST
#include <cassert>
#include <limits>
#include <iostream>
int main() {
    using deubicho::FlashlightBudget;
    FlashlightBudget f(1000);
    assert(!f.enabled());
    f.advance(500); assert(f.remaining()==1000);
    assert(f.setEnabled(true));
    f.advance(799); assert(!f.low());
    f.advance(1); assert(f.low());
    f.advance(0); assert(f.remaining()==200);
    f.advance(200); assert(!f.enabled() && f.remaining()==0);
    assert(!f.setEnabled(true));
    assert(f.recharge(300)==300 && !f.enabled());
    assert(f.recharge(UINT32_MAX)==700 && f.remaining()==1000);
    assert(f.recharge(1)==0);
    f.setEnabled(true); f.advance(UINT32_MAX); assert(f.remaining()==0);
    FlashlightBudget z(0); assert(!z.setEnabled(true) && z.recharge(1)==0);
    FlashlightBudget m(UINT32_MAX); m.setEnabled(true); m.advance(1);
    assert(m.recharge(UINT32_MAX)==1 && m.remaining()==UINT32_MAX);
    std::cout << "14 assertions passed\n";
}
#endif
