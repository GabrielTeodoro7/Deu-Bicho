#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include "DockFloor.h"
namespace Dock {
// World-space stick to one grid direction. A blocked diagonal slides along the other axis.
inline int Steer(const FFloor& Floor, int Cell, float X, float Y) {
    const float AX = X < 0 ? -X : X, AY = Y < 0 ? -Y : Y;
    if (!(AX > .1f) && !(AY > .1f)) return -1;
    const int H = X < 0 ? Left : Right, V = Y < 0 ? Up : Down;
    const int First = AX >= AY ? H : V, Second = AX >= AY ? V : H;
    if (Floor.Pass(Cell, Neighbor(Cell, First))) return First;
    return (AX < AY ? AX : AY) > .35f && Floor.Pass(Cell, Neighbor(Cell, Second)) ? Second : -1;
}
}
