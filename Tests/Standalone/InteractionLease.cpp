// DEU BICHO! - Gabriel Teodoro & GATEON Games
// Standalone server-side exclusive interaction lease, C++17.
#include <cstdint>
#include <limits>
#include <cassert>
namespace deubicho {
class InteractionLease {
    std::uint64_t owner_=0, deadline_=0, generation_=0, clock_=0;
public:
    bool advance(std::uint64_t now) noexcept {
        if(now<clock_) return false;
        clock_=now;
        if(owner_ && now>=deadline_) owner_=0;
        return true;
    }
    std::uint64_t acquire(std::uint64_t player, std::uint64_t now, std::uint64_t ttl) noexcept {
        if(!advance(now)||!player||!ttl||owner_||ttl>std::numeric_limits<std::uint64_t>::max()-now||generation_==std::numeric_limits<std::uint64_t>::max()) return 0;
        owner_=player; deadline_=now+ttl; return ++generation_;
    }
    bool release(std::uint64_t player,std::uint64_t token,std::uint64_t now) noexcept {
        if(!advance(now)||!owner_||player!=owner_||token!=generation_) return false;
        owner_=0; return true;
    }
    std::uint64_t owner() const noexcept { return owner_; }
};
}
#ifdef DEUBICHO_TEST
int main(){
    deubicho::InteractionLease l;
    assert(!l.acquire(0,0,5));
    assert(!l.acquire(1,0,0));
    auto a=l.acquire(1,1,5); assert(a==1);
    assert(!l.acquire(2,2,5));
    assert(!l.release(2,a,2));
    assert(!l.release(1,a+1,2));
    assert(!l.advance(1));
    assert(l.advance(6)&&l.owner()==0);
    auto b=l.acquire(1,6,5); assert(b==2);
    assert(!l.release(1,a,7));
    assert(l.release(1,b,7)&&l.owner()==0);
    assert(!l.acquire(1,std::numeric_limits<std::uint64_t>::max(),1));
}
#endif
