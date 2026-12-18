// DEU BICHO! - Gabriel Teodoro & GATEON Games
// Standalone prototype: per-interaction cooldown for repeated noise cues.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <limits>
namespace deubicho {
class NoiseCooldown {
    std::uint64_t interval_, last_ = 0;
    bool emitted_ = false;
public:
    explicit NoiseCooldown(std::uint64_t interval) : interval_(interval) {}
    bool tryEmit(std::uint64_t now) noexcept {
        if (emitted_ && (now < last_ || now - last_ < interval_)) return false;
        last_ = now;
        emitted_ = true;
        return true;
    }
    void reset() noexcept { emitted_ = false; last_ = 0; }
};
}
int main() {
    using deubicho::NoiseCooldown;
    NoiseCooldown a(500), b(500);
    assert(a.tryEmit(0));
    assert(!a.tryEmit(0));
    assert(!a.tryEmit(499));
    assert(b.tryEmit(499));
    assert(a.tryEmit(500));
    assert(!a.tryEmit(499));
    assert(!a.tryEmit(999));
    assert(a.tryEmit(1000));
    a.reset();
    assert(a.tryEmit(0));
    const auto max = std::numeric_limits<std::uint64_t>::max();
    NoiseCooldown c(10);
    assert(c.tryEmit(max-10));
    assert(c.tryEmit(max));
    assert(!c.tryEmit(0));
    NoiseCooldown d(0);
    assert(d.tryEmit(1));
    assert(d.tryEmit(1));
    std::cout << "14 assertions passed\n";
}
