// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Engine-independent checkpoint eligibility prototype. UE integration pending.
#include <cassert>
#include <cstdint>
namespace db {
struct Checkpoint {
    std::uint32_t sequence = 0;
    bool trySave(bool objectiveComplete, bool allReady, bool encounterActive) {
        if (!objectiveComplete || !allReady || encounterActive || sequence == UINT32_MAX) return false;
        ++sequence;
        return true;
    }
};
}
#ifdef DB_CHECKPOINT_TEST
int main() {
    for (unsigned mask=0; mask<8; ++mask) {
        db::Checkpoint c;
        bool expected = mask == 3;
        assert(c.trySave(mask&1,mask&2,mask&4)==expected);
        assert(c.sequence==unsigned(expected));
    }
    db::Checkpoint c{UINT32_MAX};
    assert(!c.trySave(true,true,false));
    assert(c.sequence==UINT32_MAX);
}
#endif
