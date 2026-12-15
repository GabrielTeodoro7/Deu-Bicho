// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Standalone C++17 prototype; Unreal integration pending.
#include <algorithm>
#include <cmath>
#include <cassert>
#include <iostream>
namespace deubicho {
class SprintStamina {
    double energy_ = 100.0;
    bool exhausted_ = false;
public:
    double energy() const noexcept { return energy_; }
    bool exhausted() const noexcept { return exhausted_; }
    // Returns seconds of sprint actually permitted in this simulation step.
    double tick(double dt, bool wantsSprint, bool moving) noexcept {
        if (!std::isfinite(dt) || dt <= 0 || dt > 0.25) return 0;
        if (wantsSprint && moving && !exhausted_) {
            const double allowed = std::min(dt, energy_ / 25.0);
            energy_ = std::max(0.0, energy_ - allowed * 25.0);
            if (energy_ <= 1e-9) { energy_ = 0; exhausted_ = true; }
            return allowed;
        }
        energy_ = std::min(100.0, energy_ + dt * 15.0);
        if (energy_ >= 30.0) exhausted_ = false;
        return 0;
    }
};
}
#ifdef DEUBICHO_SELF_TEST
int main() {
    using deubicho::SprintStamina;
    SprintStamina s;
    for(int i=0;i<16;++i) assert(s.tick(.25,true,true)==.25);
    assert(s.exhausted() && s.energy()==0);
    for(int i=0;i<7;++i) assert(s.tick(.25,true,true)==0);
    assert(s.exhausted());
    assert(s.tick(.25,true,true)==0 && !s.exhausted());
    assert(s.tick(.25,true,true)==.25);
    const double before=s.energy();
    assert(s.tick(NAN,true,true)==0 && s.energy()==before);
    assert(s.tick(-1,true,true)==0 && s.energy()==before);
    assert(s.tick(1,true,true)==0 && s.energy()==before);
    for(int i=0;i<100;++i) assert(s.tick(.25,true,false)==0);
    assert(s.energy()==100);
    SprintStamina p;
    for(int i=0;i<39;++i) p.tick(.1,true,true);
    assert(std::abs(p.tick(.25,true,true)-.1)<1e-9 && p.exhausted());
    std::cout << "SprintStamina tests passed\n";
}
#endif
