#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include "StealthNoise.h"
#include "StealthVision.h"

namespace Dock {
constexpr int Width = 17, Height = 11, Count = Width * Height;
constexpr float CellCm = 200.f;
enum EDirection : int { Right, Down, Left, Up };
constexpr int DX[] = {1, 0, -1, 0}, DY[] = {0, 1, 0, -1};

constexpr int Index(int x, int y) {
    return x >= 0 && x < Width && y >= 0 && y < Height ? y * Width + x : -1;
}
constexpr int Neighbor(int p, int d) {
    return p < 0 || p >= Count || d < 0 || d >= 4 ? -1 :
           Index(p % Width + DX[d], p / Width + DY[d]);
}
constexpr int AbsDelta(int v) { return v < 0 ? -v : v; }
constexpr int Manhattan(int a, int b) {
    return AbsDelta(a % Width - b % Width) + AbsDelta(a / Width - b / Width);
}

// Reverse flood. Multiple actors can share one route to the same objective.
struct FRoute {
    int Distance[Count];
    int Next[Count];
    FRoute() {
        for (int i = 0; i < Count; ++i) Distance[i] = Next[i] = -1;
    }
    bool Valid(int p) const { return p >= 0 && p < Count && Distance[p] >= 0; }
    int Step(int p) const { return Valid(p) ? Next[p] : -1; }
};

struct FFloor {
    // # shelves, H hide under counter, L food within reach of a shelf, E dock, M metal grate.
    static constexpr char Rows[Height][Width + 1] = {
        "H.L.L...M...L.L..",
        "L.....#.M.#......",
        "..###.#...#L###.L",
        "H.###.#LL.#.###.H",
        "...LH...M...HL..L",
        "L.L.MM..M..MML...",
        "..###..###.H###.L",
        "..###H.###..###..",
        "........H.....L..",
        ".E....##.##.....L",
        "....H..LM.L.H...H"
    };
    int ClosedDoor = -1;
    // The Fiscal's room: cells 0-1 by 0-1, behind the butcher. A way in from the aisle, another along the cold wall.
    static constexpr bool Den(int p) { return p >= 0 && p % Width < 2 && p / Width < 2; }
    // Thin walls stand between two cells, in either order.
    static constexpr bool Walled(int a, int b) {
        const int lo = a < b ? a : b, hi = a < b ? b : a;
        return (lo == Index(1, 0) && hi == Index(2, 0)) || (lo == Index(1, 1) && hi == Index(1, 2));
    }
    bool Pass(int a, int b) const { return Open(b) && !Walled(a, b); }
    bool bTables = false; // O Fiscal walks around the counters, the crew crawls under them
    char Tile(int p) const { return p >= 0 && p < Count ? Rows[p / Width][p % Width] : '#'; }
    bool Open(int p) const { return Tile(p) != '#' && p != ClosedDoor && !(bTables && Tile(p) == 'H'); }

    // Which side of a cell has goods facing it: a rack's open face or the cabinets along the wall. -1 means floor.
    int Shelf(int p) const {
        for (int d = 0; d < 4; ++d) {
            const int n = Neighbor(p, d);
            if (Tile(p) == '#' || n < 0 || Tile(n) != '#') continue;
            const bool row = (n % Width > 0 && Tile(n - 1) == '#') || (n % Width < Width - 1 && Tile(n + 1) == '#');
            if (row == (d == Up || d == Down)) return d;
        }
        const int x = p % Width, y = p / Width;
        return y == 0 ? int(Up) : x == 0 ? int(Left) : x == Width - 1 ? int(Right) : -1;
    }

    FRoute Route(int goal) const {
        FRoute r;
        if (!Open(goal)) return r;
        int queue[Count] = {goal};
        r.Distance[goal] = 0;
        r.Next[goal] = goal;
        int end = 1;
        for (int i = 0; i < end; ++i) {
            const int p = queue[i];
            for (int d = 0; d < 4; ++d) {
                const int n = Neighbor(p, d);
                if (!Pass(p, n) || r.Valid(n)) continue;
                r.Distance[n] = r.Distance[p] + 1;
                r.Next[n] = p;
                queue[end++] = n;
            }
        }
        return r;
    }

    // Integer supercover between tile centres. A ray crossing a corner must
    // clear both side cells, even when traced in the opposite direction.
    bool Clear(int a, int b) const {
        if (!Open(a) || !Open(b)) return false;
        int x = a % Width, y = a / Width;
        const int dx = b % Width - x, dy = b / Width - y;
        const int sx = dx < 0 ? -1 : 1, sy = dy < 0 ? -1 : 1;
        const int nx = AbsDelta(dx), ny = AbsDelta(dy);
        int ix = 0, iy = 0;
        while (ix < nx || iy < ny) {
            const int edge = (2 * ix + 1) * ny - (2 * iy + 1) * nx;
            const int from = Index(x, y);
            if (edge == 0) {
                const int side = Index(x + sx, y), other = Index(x, y + sy), to = Index(x + sx, y + sy);
                if (!Pass(from, side) || !Pass(from, other) || Walled(side, to) || Walled(other, to)) return false;
            }
            if (edge <= 0) { x += sx; ++ix; }
            if (edge >= 0) { y += sy; ++iy; }
            if (!Pass(from, Index(x, y))) return false;
        }
        return true;
    }

    bool Sees(int guard, int facing, int target, bool hidden) const {
        if (!Open(guard) || !Open(target) || facing < 0 || facing >= 4) return false;
        const int dx = target % Width - guard % Width, dy = target / Width - guard / Width;
        const int forward = dx * DX[facing] + dy * DY[facing];
        const int side = dx * DY[facing] - dy * DX[facing];
        const float distSq = float(dx * dx + dy * dy) * CellCm * CellCm;
        return forward >= AbsDelta(side) && StealthVision::CanSee(distSq, true, hidden)
            && Clear(guard, target);
    }

    bool Hears(int guard, int p, EStealthMove move, bool heavy) const {
        if (!Open(guard) || !Open(p)) return false;
        const float dx = float(p % Width - guard % Width) * CellCm;
        const float dy = float(p / Width - guard / Width) * CellCm;
        const float surface = Tile(p) == 'M' ? 1.5f : 1.f;
        // Shelves damp sound. Opening the service door restores a clear path.
        float gain = 1.f;
        if (!Clear(guard,p)) {
            FFloor open;
            gain = open.Clear(guard,p) ? .35f : .2f;
        }
        return StealthNoise::IsHeard(gain * surface * StealthNoise::Loudness(move, heavy), dx * dx + dy * dy);
    }
};
}
