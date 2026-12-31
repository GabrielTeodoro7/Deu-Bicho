#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
#include "StealthNoise.h"
#include "StealthVision.h"

#include "Rules/Planta.h"
#include <vector>

namespace Dock {
// Three floors stacked in rows: ground, mezzanine, basement. p / Width / FloorRows is the floor.
constexpr int Width = Planta::Width, FloorRows = Planta::Rows, Floors = Planta::Floors, Height = FloorRows * Floors, Count = Width * Height;
constexpr float CellCm = 200.f;
constexpr float WorldX0 = 20000.f, WorldY0 = 0.f; // north-west corner of the store in the engine
constexpr int LinkCost = 4;                       // steps a ladder is worth on a route
enum EDirection : int { Right, Down, Left, Up };
constexpr int DX[] = {1, 0, -1, 0}, DY[] = {0, 1, 0, -1};

constexpr int Floor(int p) { return p < 0 || p >= Count ? -1 : p / Width / FloorRows; }
constexpr int Row(int p) { return p / Width % FloorRows; } // inside its floor
constexpr int Index(int x, int y) {
    return x >= 0 && x < Width && y >= 0 && y < Height ? y * Width + x : -1;
}
constexpr int At(int floor, int x, int row) { return row >= 0 && row < FloorRows ? Index(x, floor * FloorRows + row) : -1; }
constexpr int Neighbor(int p, int d) {
    return p < 0 || p >= Count || d < 0 || d >= 4 ? -1 : At(Floor(p), p % Width + DX[d], Row(p) + DY[d]);
}
// The other end of the ladder or pipe in this cell, -1 for none.
constexpr int LinkOf(int p) {
    for (const auto& l : Planta::Links) if (l.from == p || l.to == p) return l.from == p ? l.to : l.from;
    return -1;
}
constexpr int AbsDelta(int v) { return v < 0 ? -v : v; }
constexpr int Manhattan(int a, int b) { // another floor is far, whatever is above
    return AbsDelta(a % Width - b % Width) + AbsDelta(Row(a) - Row(b)) + 40 * int(Floor(a) != Floor(b));
}
// Sectors by name, so the plan can be drawn again without moving anybody.
constexpr int Sectors = int(sizeof(Planta::Sectors) / sizeof(Planta::Sectors[0]));
constexpr int Named(const char* name) {
    for (int i = 0; i < Sectors; ++i) {
        const char *a = Planta::Sectors[i].name, *b = name;
        while (*a && *a == *b) { ++a; ++b; }
        if (*a == *b) return i;
    }
    return -1;
}
constexpr bool In(int sector, int p) {
    const auto& s = Planta::Sectors[sector];
    return p >= 0 && Floor(p) == s.floor && p % Width >= s.x1 && p % Width < s.x2 && Row(p) >= s.y1 && Row(p) < s.y2;
}
constexpr int SectorOf(int p) { for (int i = 0; i < Sectors; ++i) if (In(i, p)) return i; return -1; }

// The front of the store: three doorways between the tills and the car park. Food is handed over just inside the middle one.
constexpr int Front = Planta::Sectors[Named("Caixa 07")].y2; // first row outside
constexpr int Drop = At(0, 30, Front - 1);
constexpr int Yard = Named("Estacionamento");
constexpr bool Outside(int p) { return Row(p) >= Front && In(Yard, p); }
constexpr bool Middle(int p) { return p % Width >= 28 && p % Width <= 31; }
enum class EFront : unsigned char { Open, Shut, Middle }; // Middle: only that one is open
static_assert(Outside(Planta::Van) && !Outside(Drop) && Drop >= 0);

// Carton piles stacked against the racks every night (AMartGameMode::OpenShift spawns them here). The Fiscal walks round them.
constexpr int Piles[] = {At(0, 14, 4), At(0, 19, 4), At(0, 26, 4), At(0, 44, 4), At(0, 3, 21), At(0, 18, 29), At(0, 41, 21), At(0, 51, 20), At(0, 25, 24), At(0, 53, 34)};
constexpr bool Pile(int p) { for (int c : Piles) if (c == p) return p >= 0; return false; }

// World centimetres, for the engine. Nobody else converts.
constexpr int FloorAt(float Z) { return Z >= 700 ? 1 : Z < -150 ? 2 : 0; }
constexpr int CellAt(float X, float Y, float Z) {
    const float x = (X - WorldX0) / CellCm, y = (Y - WorldY0) / CellCm;
    return x < 0 || y < 0 || x >= Width || y >= FloorRows ? -1 : At(FloorAt(Z), int(x), int(y));
}
constexpr float CentreX(int p) { return WorldX0 + (p % Width + .5f) * CellCm; }
constexpr float CentreY(int p) { return WorldY0 + (Row(p) + .5f) * CellCm; }
constexpr float CentreZ(int p) { return p < 0 || p >= Count ? 0 : Planta::FloorCm[Floor(p)]; }
// The rules' own continuous position (deubicho::Point) from the world, and back. y carries the floor.
constexpr float RuleX(float X) { return X - WorldX0 - CellCm / 2; }
constexpr float RuleY(float Y, float Z) { return Y - WorldY0 - CellCm / 2 + FloorAt(Z) * FloorRows * CellCm; }
constexpr int RuleFloor(double y) { const int f = int((y + CellCm / 2) / (FloorRows * CellCm)); return f < 0 ? 0 : f >= Floors ? Floors - 1 : f; }
constexpr float WorldX(double x) { return float(x) + WorldX0 + CellCm / 2; }
constexpr float WorldY(double y) { return float(y - RuleFloor(y) * double(FloorRows * CellCm)) + WorldY0 + CellCm / 2; }
constexpr float WorldZ(double y) { return Planta::FloorCm[RuleFloor(y)]; }

// Reverse flood. Multiple actors can share one route to the same objective.
struct FRoute {
    short Distance[Count];
    short Next[Count]; // may be the other end of a ladder
    FRoute() {
        for (int i = 0; i < Count; ++i) Distance[i] = Next[i] = -1;
    }
    bool Valid(int p) const { return p >= 0 && p < Count && Distance[p] >= 0; }
    int Step(int p) const { return Valid(p) ? Next[p] : -1; }
};

struct FFloor {
    int ClosedDoor = -1;
    bool bHatchShut = false; // the way down from the machine room into his office, until somebody uses the panel
    static constexpr int Office = Named("Sala do Fiscal");
    static constexpr bool Den(int p) { return In(Office, p); }
    static constexpr bool Hatch(int p) { return Planta::Links[4].from == p || Planta::Links[4].to == p; }
    // Thin walls stand between two cells, in either order.
    static constexpr bool Walled(int a, int b) {
        const int lo = a < b ? a : b, hi = a < b ? b : a;
        if (lo < 0) return false;
        const int w = Planta::Walls[lo / Width][lo % Width] - '0';
        return (hi == lo + 1 && (w & 1)) || (hi == lo + Width && (w & 2));
    }
    EFront Doors = EFront::Open;
    // A wall tonight: the drawn ones, and the front once it has locked. For everybody.
    bool Barred(int a, int b) const {
        if (Walled(a, b)) return true;
        return Doors != EFront::Open && Outside(a) != Outside(b) && !(Doors == EFront::Middle && Middle(a) && Middle(b));
    }
    bool Pass(int a, int b) const { return Open(b) && !Barred(a, b); }
    // Where the ladder in this cell takes you now, -1 for nowhere.
    int Climb(int p) const { const int to = bHatchShut && Hatch(p) ? -1 : LinkOf(p); return Open(to) ? to : -1; }
    bool bTables = false; // O Fiscal walks around the counters, the crew crawls under them
    char Tile(int p) const { return p >= 0 && p < Count ? Planta::Tiles[p / Width][p % Width] : '#'; }
    bool bPiles = false;  // the cartons count as furniture: only for his big body
    bool Open(int p) const { return Tile(p) != '#' && p != ClosedDoor && !(bTables && Tile(p) == 'H') && !(bPiles && Pile(p)); }

    // Which side of a cell has goods facing it: a rack's open face or the cabinets along the wall. -1 means floor.
    int Shelf(int p) const {
        for (int d = 0; d < 4; ++d) {
            const int n = Neighbor(p, d);
            if (Tile(p) == '#' || n < 0 || Tile(n) != '#') continue;
            const bool row = (n % Width > 0 && Tile(n - 1) == '#') || (n % Width < Width - 1 && Tile(n + 1) == '#');
            if (row == (d == Up || d == Down)) return d;
        }
        for (int d = 0; d < 4; ++d) if (Tile(p) != '#' && (Tile(Neighbor(p, d)) == '#' || Walled(p, Neighbor(p, d)))) return d;
        return -1;
    }

    // Kept: the store asks for the same few goals all night. Good until 64 other routes have been asked for on this thread.
    const FRoute& Route(int goal) const {
        static thread_local std::vector<FRoute> kept(64);
        static thread_local int keys[64] = {}; // apart from the routes, to be searched quickly. No key is 0
        static thread_local unsigned used[64] = {}, clock = 0;
        const int key = ((goal + 2) * (Count + 1) + ClosedDoor + 1) * 24 + int(bPiles) * 12 + int(Doors) * 4 + int(bTables) * 2 + int(bHatchShut); // below 1.6e9
        int old = 0;
        for (int k = 0; k < 64; ++k) {
            if (keys[k] == key) { used[k] = ++clock; return kept[k]; }
            if (used[k] < used[old]) old = k;
        }
        keys[old] = key;
        used[old] = ++clock;
        return kept[old] = Flood(goal);
    }
    // Everything one step away on the drawing, walls already taken out. -1 ends the list; the ladder has LinkCost.
    struct FWays { short to[6]; bool low, grate, front; }; // low: only they fit. grate: it rings. front: a step from the car park
    static const FWays& Ways(int p) {
        static const auto all = [] {
            std::vector<FWays> v(Count);
            for (int c = 0; c < Count; ++c) {
                int k = 0;
                for (int d = 0; d < 4; ++d) if (const int n = Neighbor(c, d); FFloor{}.Pass(c, n)) v[c].to[k++] = short(n);
                if (const int n = LinkOf(c); n >= 0) v[c].to[k++] = short(n);
                v[c].to[k] = -1;
                v[c].front = Floor(c) == 0 && (Row(c) == Front || Row(c) == Front - 1);
                v[c].low = FFloor{}.Tile(c) == 'H';
                v[c].grate = FFloor{}.Tile(c) == 'M';
            }
            return v;
        }();
        return all[p];
    }
    bool Step(int p, int n) const { return n != ClosedDoor && !(bTables && Ways(n).low) && !(bPiles && Pile(n)) && !(Doors != EFront::Open && Ways(n).front && Barred(p, n)) && !(bHatchShut && Ladder(p, n) && Hatch(n)); } // n out of Ways(p)
    static constexpr bool Ladder(int p, int n) { return AbsDelta(n - p) > Width; } // the same, and it changes floor
    FRoute Flood(int goal) const {
        FRoute r;
        if (!Open(goal)) return r;
        // One ring for each distance still open: a ladder reaches LinkCost rings ahead.
        static thread_local std::vector<int> ring[LinkCost + 1];
        for (auto& q : ring) q.clear();
        ring[0].push_back(goal);
        r.Distance[goal] = 0;
        r.Next[goal] = short(goal);
        for (int far = 0, empty = 0; empty <= LinkCost; ++far) {
            auto& now = ring[far % (LinkCost + 1)];
            empty = now.empty() ? empty + 1 : 0;
            const auto reach = [&](int p, int n, int cost) {
                if (r.Distance[n] >= 0 && r.Distance[n] <= far + cost) return;
                r.Distance[n] = short(far + cost);
                r.Next[n] = short(p);
                ring[(far + cost) % (LinkCost + 1)].push_back(n);
            };
            for (std::size_t i = 0; i < now.size(); ++i) {
                const int p = now[i];
                if (r.Distance[p] != far) continue;
                for (const short* n = Ways(p).to; *n >= 0; ++n) if (Step(p, *n)) reach(p, *n, Ladder(p, *n) ? LinkCost : 1);
            }
            now.clear();
        }
        return r;
    }

    // Integer supercover between tile centres. A ray crossing a corner must
    // clear both side cells, even when traced in the opposite direction.
    bool Clear(int a, int b) const {
        if (Floor(a) != Floor(b) || !Open(a) || !Open(b)) return false;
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
                if (!Pass(from, side) || !Pass(from, other) || Barred(side, to) || Barred(other, to)) return false;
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
        if (Floor(guard) != Floor(p)) return Below(guard, p, move, heavy);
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
    // Up and down a stairwell, if both ends are close to it: muffled, but it carries.
    bool Below(int guard, int p, EStealthMove move, bool heavy) const {
        for (const auto& l : Planta::Links) {
            const int near = Floor(l.from) == Floor(p) ? l.from : l.to, far = near == l.from ? l.to : l.from;
            if (Floor(near) != Floor(p) || Floor(far) != Floor(guard) || Climb(near) < 0) continue;
            const float cm = CellCm * (Manhattan(p, near) + Manhattan(guard, far) + LinkCost);
            if (StealthNoise::IsHeard(.6f * StealthNoise::Loudness(move, heavy), cm * cm)) return true;
        }
        return false;
    }
};
}
