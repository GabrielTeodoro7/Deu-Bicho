// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Engine-independent prototype; server must supply authoritative occupancy.
#include <cassert>
#include <cstdint>
#include <limits>
namespace gateon {
class Extraction {
    unsigned required_, held_ = 0;
    bool complete_ = false;
public:
    explicit Extraction(unsigned requiredTicks): required_(requiredTicks ? requiredTicks : 1) {}
    bool tick(unsigned alive, unsigned inside, bool objective, bool contested) noexcept {
        if (complete_) return true;
        if (!objective || contested || alive == 0 || inside != alive) { held_ = 0; return false; }
        if (held_ < required_) ++held_;
        complete_ = held_ == required_;
        return complete_;
    }
    unsigned progress() const noexcept { return held_; }
};
}
#ifdef EXTRACTION_TEST
int main() {
    using gateon::Extraction;
    Extraction x(3);
    assert(!x.tick(2,2,false,false));
    assert(!x.tick(0,0,true,false));
    assert(!x.tick(2,3,true,false));
    assert(!x.tick(2,2,true,false));
    assert(x.progress()==1);
    assert(!x.tick(2,1,true,false));
    assert(x.progress()==0);
    assert(!x.tick(2,2,true,false));
    assert(!x.tick(2,2,true,true));
    assert(x.progress()==0);
    assert(!x.tick(2,2,true,false));
    assert(!x.tick(2,2,true,false));
    assert(x.tick(2,2,true,false));
    assert(x.tick(0,0,false,true));
    Extraction y(0); assert(y.tick(1,1,true,false));
    Extraction z(std::numeric_limits<unsigned>::max()); assert(!z.tick(1,1,true,false));
}
#endif
