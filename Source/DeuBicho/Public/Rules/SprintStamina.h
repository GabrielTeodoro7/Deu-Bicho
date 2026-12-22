#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include <algorithm>
#include <cmath>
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
