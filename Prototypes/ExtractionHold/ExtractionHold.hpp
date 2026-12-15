#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include <cmath>
namespace deubicho {
// Server-authoritative candidate: caller supplies validated zone occupancy.
class ExtractionHold {
    double elapsed_ = 0;
    double required_;
public:
    explicit ExtractionHold(double seconds = 3.0) noexcept
        : required_(std::isfinite(seconds) && seconds > 0 ? seconds : 3.0) {}
    bool update(double dt, bool inZone, bool carryingObjective, bool contested) noexcept {
        if (!inZone || !carryingObjective || contested) { elapsed_ = 0; return false; }
        if (std::isfinite(dt) && dt > 0) {
            const double remaining = required_ - elapsed_;
            elapsed_ += dt >= remaining ? remaining : dt;
        }
        return elapsed_ >= required_;
    }
    double progress() const noexcept { return elapsed_ / required_; }
    void reset() noexcept { elapsed_ = 0; }
};
}
