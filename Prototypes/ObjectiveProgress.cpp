// DEU BICHO! | Gabriel Teodoro / GATEON Games
// Standalone C++17 prototype. Unreal integration pending.
#include <cstdint>
#include <set>
#include <cassert>
namespace deu_bicho {
class ObjectiveProgress {
    std::set<std::uint32_t> completed;
    const std::set<std::uint32_t> required;
public:
    explicit ObjectiveProgress(std::set<std::uint32_t> ids): required(ids) {}
    bool record(std::uint32_t id) {
        return required.count(id) && completed.insert(id).second;
    }
    bool ready() const { return !required.empty() && completed.size()==required.size(); }
    std::size_t remaining() const { return required.size()-completed.size(); }
    void reset() { completed.clear(); }
};
}
#ifdef DEU_BICHO_TEST
int main() {
    using deu_bicho::ObjectiveProgress;
    ObjectiveProgress p({1,2,3});
    assert(p.remaining()==3); assert(!p.ready());
    assert(!p.record(99)); assert(p.record(2)); assert(!p.record(2));
    assert(p.remaining()==2); assert(p.record(1)); assert(!p.ready());
    assert(p.record(3)); assert(p.ready()); assert(p.remaining()==0);
    assert(!p.record(3)); p.reset(); assert(!p.ready()); assert(p.remaining()==3);
    ObjectiveProgress empty({}); assert(!empty.ready()); assert(!empty.record(1));
}
#endif
