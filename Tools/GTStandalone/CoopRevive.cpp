// DEU BICHO! — Gabriel Teodoro & GATEON Games
// Standalone C++17 prototype. Server owns inputs and elapsed ticks.
// Test: c++ -std=c++17 -Wall -Wextra -Werror -DGT_REVIVE_TEST CoopRevive.cpp -o revive && ./revive
#include <cstdint>
namespace gt {
enum class ReviveResult { Idle, Progress, Completed, Invalid };
class CoopRevive {
    unsigned progress_ = 0;
    unsigned helper_ = 0, target_ = 0;
public:
    unsigned progress() const noexcept { return progress_; }
    ReviveResult tick(unsigned helper, unsigned target, bool helperActive,
                      bool targetDown, bool inRange, bool uninterrupted) noexcept {
        if (helper >= 4 || target >= 4 || helper == target) {
            progress_ = 0; return ReviveResult::Invalid;
        }
        if (!helperActive || !targetDown || !inRange || !uninterrupted) {
            progress_ = 0; return ReviveResult::Idle;
        }
        if (helper != helper_ || target != target_) {
            progress_ = 0; helper_ = helper; target_ = target;
        }
        if (++progress_ == 30) {
            progress_ = 0; return ReviveResult::Completed;
        }
        return ReviveResult::Progress;
    }
};
}
#ifdef GT_REVIVE_TEST
#include <cassert>
int main() {
    using namespace gt;
    CoopRevive r;
    assert(r.tick(0,0,true,true,true,true)==ReviveResult::Invalid);
    assert(r.tick(4,1,true,true,true,true)==ReviveResult::Invalid);
    for(int i=0;i<29;++i) assert(r.tick(0,1,true,true,true,true)==ReviveResult::Progress);
    assert(r.progress()==29);
    assert(r.tick(0,1,true,true,false,true)==ReviveResult::Idle);
    assert(r.progress()==0);
    assert(r.tick(0,1,true,true,true,true)==ReviveResult::Progress);
    assert(r.tick(2,1,true,true,true,true)==ReviveResult::Progress);
    assert(r.progress()==1);
    for(int i=1;i<29;++i) assert(r.tick(2,1,true,true,true,true)==ReviveResult::Progress);
    assert(r.tick(2,1,true,true,true,true)==ReviveResult::Completed);
    assert(r.progress()==0);
    assert(r.tick(2,1,true,false,true,true)==ReviveResult::Idle);
}
#endif
