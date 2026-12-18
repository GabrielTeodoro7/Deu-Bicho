// DEU BICHO! - Gabriel Teodoro / GATEON Games
// Standalone C++17 prototype. Server owns elapsed time and eligibility.
#include <cstdint>
namespace deubicho {
class RescueProgress {
    std::uint32_t elapsed_ = 0;
    bool done_ = false;
public:
    static constexpr std::uint32_t RequiredMs = 3000;
    bool tick(std::uint32_t ms, bool helperActive, bool targetDown,
              bool inRange, bool interrupted) noexcept {
        if (done_) return true;
        if (!helperActive || !targetDown || !inRange || interrupted) {
            elapsed_ = 0; return false;
        }
        const auto remaining = RequiredMs - elapsed_;
        elapsed_ += ms < remaining ? ms : remaining;
        done_ = elapsed_ == RequiredMs;
        return done_;
    }
    std::uint32_t progress() const noexcept { return elapsed_; }
    void reset() noexcept { elapsed_ = 0; done_ = false; }
};
}
#ifdef DEUBICHO_TEST
#include <cassert>
#include <limits>
#include <iostream>
int main() {
    deubicho::RescueProgress r;
    assert(!r.tick(1000,true,true,true,false));
    assert(r.progress()==1000);
    assert(!r.tick(1000,true,true,true,true));
    assert(r.progress()==0);
    assert(!r.tick(2999,true,true,true,false));
    assert(r.tick(1,true,true,true,false));
    assert(r.tick(0,false,false,false,true));
    r.reset();
    assert(!r.tick(3000,false,true,true,false));
    assert(!r.tick(3000,true,false,true,false));
    assert(!r.tick(3000,true,true,false,false));
    assert(r.tick(std::numeric_limits<std::uint32_t>::max(),true,true,true,false));
    assert(r.progress()==3000);
    std::cout << "12 assertions passed\n";
}
#endif
