// DEU BICHO! - Gabriel Teodoro / GATEON Games
// Standalone prototype; Unreal authority, collision and Blueprint adapter pending.
#include <cstdint>
#include <cassert>
#include <iostream>
namespace deubicho {
class DoorJam {
    std::uint32_t remaining_=0;
    bool closed_=true;
public:
    bool jam(bool inRange, bool hasCharge, std::uint32_t duration) noexcept {
        if (!closed_ || !inRange || !hasCharge || !duration || remaining_) return false;
        remaining_=duration; return true; // caller consumes one charge only on success
    }
    void tick(std::uint32_t elapsed) noexcept {
        remaining_ = elapsed >= remaining_ ? 0 : remaining_-elapsed;
    }
    bool open() noexcept { if (remaining_) return false; closed_=false; return true; }
    void close() noexcept { closed_=true; }
    bool blocked() const noexcept { return remaining_!=0; }
    std::uint32_t remaining() const noexcept { return remaining_; }
};
}
int main(){
    deubicho::DoorJam d;
    assert(!d.jam(false,true,3000));
    assert(!d.jam(true,false,3000));
    assert(!d.jam(true,true,0));
    assert(d.open());
    assert(!d.jam(true,true,3000));
    d.close();
    assert(d.jam(true,true,3000));
    assert(!d.jam(true,true,9000));
    assert(!d.open());
    d.tick(2999); assert(d.remaining()==1);
    d.tick(1); assert(!d.blocked());
    assert(d.open()); d.close();
    assert(d.jam(true,true,1));
    d.tick(UINT32_MAX); assert(d.remaining()==0);
    std::cout << "13 assertions passed\n";
}
