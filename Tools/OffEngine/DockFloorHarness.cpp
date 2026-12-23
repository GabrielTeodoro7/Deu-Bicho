// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include "DockFloor.h"
#include <cassert>
#include <cstdio>

int main() {
    using namespace Dock;
    const FFloor floor;
    int reachable = 0, hides = 0, pickups = 0, exits = 0;
    assert(!floor.Open(-1) && !floor.Open(Count));
    assert(Index(-1, 1) == -1 && Index(Width, 2) == -1);
    assert(!floor.Clear(0, -1) && !floor.Route(-1).Valid(0));
    assert(floor.Route(0).Step(-1) == -1);
    assert(floor.Route(Index(2, 2)).Step(0) == -1);
    assert(!floor.Clear(Index(1, 2), Index(5, 2))); // gôndola
    assert(!floor.Clear(Index(1, 2), Index(2, 1))); // quina fechada
    assert(floor.Clear(Index(2, 0), Index(8, 0)));
    // the Fiscal's room: seen and entered through its two doorways only
    assert(!floor.Clear(Index(1, 0), Index(2, 0)) && !floor.Clear(Index(1, 1), Index(1, 2)) && !floor.Clear(Index(0, 0), Index(8, 0)));
    assert(floor.Clear(Index(1, 1), Index(2, 1)) && floor.Clear(Index(0, 1), Index(0, 2)));
    assert(floor.Route(Index(1, 0)).Distance[Index(2, 0)] == 3 && floor.Route(Index(1, 1)).Distance[Index(1, 2)] == 3);
    for (int a = 0; a < Count; ++a) {
        const auto path = floor.Route(a);
        if (!floor.Open(a)) { assert(!path.Valid(a)); continue; }
        ++reachable;
        hides += floor.Tile(a) == 'H';
        pickups += floor.Tile(a) == 'L';
        exits += floor.Tile(a) == 'E';
        assert(path.Step(a) == a && path.Distance[a] == 0);
        for (int b = 0; b < Count; ++b) {
            assert(floor.Clear(a, b) == floor.Clear(b, a));
            if (!floor.Open(b)) { assert(!path.Valid(b)); continue; }
            assert(path.Valid(b));
            int p = b, steps = 0;
            while (p != a) {
                const int n = path.Step(p);
                assert(floor.Open(n) && Manhattan(p, n) == 1);
                assert(path.Distance[n] + 1 == path.Distance[p]);
                p = n;
                assert(++steps <= Count);
            }
            assert(steps == path.Distance[b]);
            for (int d = 0; d < 4; ++d) {
                const int n = Neighbor(b, d);
                if (floor.Pass(b, n)) assert(path.Distance[b] <= path.Distance[n] + 1);
            }
        }
    }
    assert(hides >= 3 && pickups >= 8 && exits == 1);
    const int origin = Index(1, 1), east = Index(4, 1);
    assert(floor.Sees(origin, Right, east, false));
    assert(!floor.Sees(origin, Left, east, false));
    assert(!floor.Sees(origin, Right, east, true));
    assert(!floor.Sees(origin, Right, Index(10, 1), false));
    assert(!floor.Sees(origin, Down, Index(3, 4), false));
    assert(floor.Sees(origin, Down, origin, true));
    assert(floor.Hears(origin, east, EStealthMove::Walk, false));
    assert(!floor.Hears(origin, east, EStealthMove::Crouch, false));
    assert(floor.Hears(origin, east, EStealthMove::Crouch, true));
    assert(!floor.Hears(-1, east, EStealthMove::Run, true));
    std::printf("OK (%d walkable, %d directed pairs, %d caches, %d hiding spots)\n",
                reachable, reachable * reachable, pickups, hides);
}
