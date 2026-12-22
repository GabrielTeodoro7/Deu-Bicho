#include "HeistRound.h"
#include "HeistRules.h"
#include <cassert>
int main() {
    FHeistRound r;
    r.Start(UHeistRules::ForCrew(1, 0).LootTarget, 1);
    r.OnLootDelivered(6);
    assert(!r.bExitOpen);
    r.OnLootDelivered(7);
    assert(r.bExitOpen && r.Result == EHeistResult::InProgress);
    r.Start(0, 99);
    r.OnLootDelivered(100);
    assert(!r.bExitOpen && r.CrewAlive == 4);
    r.Start(1, -5);
    assert(r.CrewAlive == 1);
}
