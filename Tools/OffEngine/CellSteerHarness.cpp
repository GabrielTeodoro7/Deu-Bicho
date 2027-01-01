#include "Rules/CellSteer.h"
#include <cassert>
#include <cmath>
#include <cstdio>
int main() {
    using namespace Dock;
    FFloor f;
    const int mid = At(0, 30, 13);
    assert(Steer(f, mid, 1, 0) == Right && Steer(f, mid, -1, .2f) == Left);
    assert(Steer(f, At(0, 16, 15), 0, 1) == Down && Steer(f, At(0, 16, 15), .2f, -1) == Up);
    assert(Steer(f, mid, 0, 0) == -1 && Steer(f, mid, NAN, NAN) == -1);
    assert(Steer(f, At(0, 14, 16), 1, 0) == -1);             // shelf ahead
    assert(Steer(f, At(0, 14, 16), .8f, .6f) == Down);       // slides along it
    assert(Steer(f, At(0, 14, 16), .99f, .1f) == -1);        // a straight push does not
    assert(Steer(f, At(0, 1, 1), -1, -1) == -1 && Steer(f, -1, 1, 0) == -1);
    f.ClosedDoor = At(0, 23, 3);
    assert(Steer(f, At(0, 24, 3), -1, 0) == -1);
    for (int p = 0; p < Count; ++p) for (int a = 0; a < 360; a += 5) {
        const int d = f.Open(p) ? Steer(f, p, std::cos(a * .0174533f), std::sin(a * .0174533f)) : -1;
        assert(d < 0 || f.Open(Neighbor(p, d)));
    }
    std::puts("cell steer ok");
}
