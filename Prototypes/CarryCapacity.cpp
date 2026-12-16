// DEU BICHO! - Gabriel Teodoro / GATEON Games
// Standalone C++17 prototype: abstract inventory weight budget.
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
class CarryCapacity {
    std::uint32_t limit_, used_ = 0;
    std::map<std::uint32_t, std::uint32_t> items_;
public:
    explicit CarryCapacity(std::uint32_t limit): limit_(limit) {}
    bool add(std::uint32_t id, std::uint32_t weight) {
        if (!id || !weight || weight > limit_ - used_) return false;
        if (!items_.emplace(id, weight).second) return false;
        used_ += weight; return true;
    }
    bool remove(std::uint32_t id) {
        auto it = items_.find(id);
        if (it == items_.end()) return false;
        used_ -= it->second; items_.erase(it); return true;
    }
    std::uint32_t used() const { return used_; }
    std::uint32_t remaining() const { return limit_ - used_; }
};
int main() {
    CarryCapacity c(10);
    assert(c.add(1,6)); assert(!c.add(1,2)); assert(!c.add(2,5));
    assert(c.add(2,4)); assert(c.remaining()==0); assert(!c.add(3,1));
    assert(c.remove(1)); assert(!c.remove(1)); assert(c.used()==4);
    assert(!c.add(0,1)); assert(!c.add(3,0)); assert(c.add(3,6));
    CarryCapacity empty(0); assert(!empty.add(1,1));
    CarryCapacity max(UINT32_MAX); assert(max.add(1,UINT32_MAX));
    assert(!max.add(2,1)); assert(max.remove(1)); assert(max.remaining()==UINT32_MAX);
    std::cout << "17 assertions passed\n";
}
