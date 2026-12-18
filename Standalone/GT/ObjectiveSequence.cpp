// DEU BICHO! - Gabriel Teodoro & GATEON Games
// Engine-independent objective progression; server owns this state.
// Test: c++ -std=c++17 -Wall -Wextra -Werror -pedantic -DGT_OBJECTIVE_TEST ObjectiveSequence.cpp -o objective && ./objective
#include <cstdint>
#include <array>
namespace gt {
enum class Objective : std::uint8_t { Explore, Recover, Rendezvous, Complete };
class ObjectiveSequence {
    Objective stage_ = Objective::Explore;
public:
    Objective stage() const noexcept { return stage_; }
    bool advance(Objective expected, bool condition) noexcept {
        if (!condition || expected != stage_) return false;
        switch (stage_) {
            case Objective::Explore: stage_ = Objective::Recover; return true;
            case Objective::Recover: stage_ = Objective::Rendezvous; return true;
            case Objective::Rendezvous: stage_ = Objective::Complete; return true;
            case Objective::Complete: return false;
        }
        return false;
    }
};
}
#ifdef GT_OBJECTIVE_TEST
#include <cassert>
int main() {
    using namespace gt;
    ObjectiveSequence s;
    assert(s.stage() == Objective::Explore);
    assert(!s.advance(Objective::Recover, true));
    assert(!s.advance(Objective::Explore, false));
    assert(s.advance(Objective::Explore, true));
    assert(!s.advance(Objective::Explore, true));
    assert(!s.advance(Objective::Rendezvous, true));
    assert(s.advance(Objective::Recover, true));
    assert(!s.advance(Objective::Rendezvous, false));
    assert(s.advance(Objective::Rendezvous, true));
    assert(s.stage() == Objective::Complete);
    assert(!s.advance(Objective::Complete, true));
    assert(!s.advance(static_cast<Objective>(255), true));
}
#endif
