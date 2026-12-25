// DEU BICHO! — Gabriel Teodoro / GATEON Games
// What the floor promises on any plan: routes, sight, hearing. PlantaHarness checks this plan in particular.
#include "DockFloor.h"
#include <cassert>
#include <cstdio>

int main() {
    using namespace Dock;
    const FFloor floor;
    int reachable = 0, hides = 0, pickups = 0, exits = 0, pairs = 0;
    assert(!floor.Open(-1) && !floor.Open(Count));
    assert(Index(-1, 1) == -1 && Index(Width, 2) == -1 && At(0, 3, FloorRows) == -1 && Neighbor(At(0, 3, FloorRows - 1), Down) == -1);
    assert(!floor.Clear(0, -1) && !floor.Route(-1).Valid(0) && floor.Route(At(0, 1, 1)).Step(-1) == -1);
    assert(!floor.Clear(At(0, 14, 15), At(0, 16, 15)));                 // shelf
    assert(!floor.Clear(At(0, 14, 13), At(0, 15, 14)));                 // closed corner
    assert(floor.Clear(At(0, 24, 13), At(0, 34, 13)));
    assert(floor.Pass(At(0, 11, 3), At(0, 12, 3)) && !floor.Pass(At(0, 11, 2), At(0, 12, 2)) && !floor.Clear(At(0, 11, 2), At(0, 12, 2))); // thin wall
    assert(!floor.Clear(Planta::Links[1].from, Planta::Links[1].to));   // nobody sees through a ceiling
    for (int a = 0; a < Count; ++a) {
        if (!floor.Open(a)) { if (a % 97 == 0) assert(!floor.Route(a).Valid(a)); continue; }
        ++reachable;
        hides += floor.Tile(a) == 'H';
        pickups += floor.Tile(a) == 'L';
        exits += floor.Tile(a) == 'E';
        for (int b = a % 23; b < Count; b += 23) assert(floor.Clear(a, b) == floor.Clear(b, a));
        if (reachable % 19) continue; // every goal would be 17 million walks
        const auto path = floor.Route(a);
        assert(path.Step(a) == a && path.Distance[a] == 0);
        for (int b = 0; b < Count; ++b) {
            if (!floor.Open(b)) { assert(!path.Valid(b)); continue; }
            assert(path.Valid(b));
            ++pairs;
            if (b != a) {
                const int n = path.Step(b), cost = n == LinkOf(b) ? LinkCost : 1;
                assert(floor.Open(n) && (cost == LinkCost ? floor.Climb(b) == n : Manhattan(b, n) == 1 && !FFloor::Walled(b, n)));
                assert(path.Distance[n] + cost == path.Distance[b]);
            }
            for (int d = 0; d < 4; ++d) if (const int n = Neighbor(b, d); floor.Pass(b, n)) assert(path.Distance[b] <= path.Distance[n] + 1);
            if (const int n = floor.Climb(b); n >= 0) assert(path.Distance[b] <= path.Distance[n] + LinkCost);
        }
        if (reachable % 190 == 0) { // the kept copy and a fresh flood are the same route, whatever is shut
            for (int k = 0; k < 6; ++k) {
                FFloor f; f.ClosedDoor = k & 1 ? At(0, 23, 3) : -1; f.bTables = k & 2; f.bHatchShut = k & 4;
                const auto fresh = f.Flood(a);
                const auto& kept = f.Route(a);
                for (int b = 0; b < Count; ++b) assert(fresh.Distance[b] == kept.Distance[b]);
            }
        }
    }
    assert(hides == 25 && pickups >= 8 && exits == 1);
    const int origin = At(0, 24, 13), east = At(0, 27, 13);
    assert(floor.Sees(origin, Right, east, false));
    assert(!floor.Sees(origin, Left, east, false));
    assert(!floor.Sees(origin, Right, east, true));
    assert(floor.Sees(origin, Right, At(0, 33, 13), false) && !floor.Sees(origin, Right, At(0, 34, 13), false)); // eighteen metres
    assert(!floor.Sees(origin, Down, At(0, 27, 14), false));
    assert(floor.Sees(origin, Down, origin, true));
    assert(floor.Hears(origin, east, EStealthMove::Walk, false));
    assert(!floor.Hears(origin, east, EStealthMove::Crouch, false));
    assert(floor.Hears(origin, east, EStealthMove::Crouch, true));
    assert(!floor.Hears(-1, east, EStealthMove::Run, true));
    // Between floors: only near a stairwell, only something loud, and not through a shut hatch.
    const auto& pipe = Planta::Links[1];
    assert(floor.Hears(pipe.to, pipe.from, EStealthMove::Run, true) && !floor.Hears(pipe.to, pipe.from, EStealthMove::Walk, false));
    assert(!floor.Hears(At(1, 40, 10), At(0, 40, 11), EStealthMove::Run, true)); // right above, no stairs
    const auto& hatch = Planta::Links[4];
    FFloor shut; shut.bHatchShut = true;
    assert(floor.Hears(hatch.to, hatch.from, EStealthMove::Run, true) && !shut.Hears(hatch.to, hatch.from, EStealthMove::Run, true));
    std::printf("OK (%d walkable, %d routes walked back, %d caches, %d hiding spots)\n", reachable, pairs, pickups, hides);
}
