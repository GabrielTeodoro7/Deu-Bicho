#include "Rules/CellSteer.h"
#include <cassert>
#include <cmath>
#include <cstdio>
int main() {
    using namespace Dock;
    FFloor f;
    const int mid = Index(8, 8);
    assert(Steer(f, mid, 1, 0) == Right && Steer(f, mid, -1, .2f) == Left);
    assert(Steer(f, Index(11, 6), 0, 1) == Down && Steer(f, Index(11, 6), .2f, -1) == Up);
    assert(Steer(f, mid, 0, 0) == -1 && Steer(f, mid, NAN, NAN) == -1);
    assert(Steer(f, Index(1, 2), 1, 0) == -1);             // shelf ahead
    assert(Steer(f, Index(1, 2), .8f, .6f) == Down);       // slides along it
    assert(Steer(f, Index(1, 2), .99f, .1f) == -1);        // a straight push does not
    assert(Steer(f, Index(0, 0), -1, -1) == -1 && Steer(f, -1, 1, 0) == -1);
    f.ClosedDoor = Index(8, 5);
    assert(Steer(f, Index(8, 4), 0, 1) == -1);
    for (int p = 0; p < Count; ++p) for (int a = 0; a < 360; a += 5) {
        const int d = f.Open(p) ? Steer(f, p, std::cos(a * .0174533f), std::sin(a * .0174533f)) : -1;
        assert(d < 0 || f.Open(Neighbor(p, d)));
    }
    std::puts("cell steer ok");
}
