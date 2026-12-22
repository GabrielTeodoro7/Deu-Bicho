#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include <cmath>
namespace deubicho {
// Crew identity matters even if the number of survivors has not changed.
class ExtractionHold {
    double elapsed_ = 0;
    double required_;
    unsigned crew_ = 0;
public:
    explicit ExtractionHold(double seconds = 3.0) noexcept
        : required_(std::isfinite(seconds) && seconds > 0 ? seconds : 3.0) {}
    bool update(double dt, bool inZone, bool carryingObjective, bool contested, unsigned crew = 1) noexcept {
        if (!inZone || !carryingObjective || contested || !crew || (crew & ~15u)) {
            reset();
            return false;
        }
        if (crew != crew_) { reset(); crew_ = crew; }
        if (std::isfinite(dt) && dt > 0) {
            const double remaining = required_ - elapsed_;
            elapsed_ += dt + 1e-12 * required_ >= remaining ? remaining : dt;
        }
        return elapsed_ >= required_;
    }
    double progress() const noexcept { return elapsed_ / required_; }
    void reset() noexcept { elapsed_ = 0; crew_ = 0; }
};
}
