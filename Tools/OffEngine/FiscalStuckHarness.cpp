// The Fiscal against doors, cartons and corners: he steps aside within a second instead of standing there six.
#include "HappyMart.h"
#include <cassert>
#include <cmath>
#include <cstdio>
using namespace deubicho;
int main() {
  // The cartons are furniture for him alone, and they never cut the store in two.
  Dock::FFloor plain, his;
  his.bPiles = true;
  const auto& open = plain.Route(Dock::Drop);
  const auto& round = his.Route(Dock::Drop);
  for (int c : Dock::Piles) assert(plain.Open(c) && !his.Open(c) && !round.Valid(c));
  for (int c = 0; c < Dock::Count; ++c) if (open.Valid(c) && !Dock::Pile(c)) assert(round.Valid(c));
  assert(&plain.Route(Dock::Drop) != &his.Route(Dock::Drop)); // kept apart in the cache

  // Stepping aside: never into the cell he was pushing at, never through a wall, always somewhere that still leads there.
  for (int goal : {Dock::Drop, HappyMart::Switch, HappyMart::Security}) {
    const auto& path = his.Route(goal);
    for (int c = 0; c < Dock::Count; ++c) {
      if (!path.Valid(c) || c == goal) continue;
      const int a = Walker::Aside(his, path, c);
      if (a < 0) continue;
      assert(a != path.Step(c) && his.Pass(c, a) && path.Valid(a) && Dock::Manhattan(a, c) == 1);
      for (int d = 0; d < 4; ++d) if (const int n = Dock::Neighbor(c, d); n != path.Step(c) && his.Pass(c, n) && path.Valid(n)) assert(path.Distance[a] <= path.Distance[n]);
    }
  }

  // Whole nights: walking, he never stands still for more than 1.5 s away from a ladder.
  int worst = 0, stalls = 0;
  for (unsigned seed = 0; seed < 64; ++seed) {
    HappyMart m;
    m.Start(seed, seed % 4 + 1);
    Point anchor = m.Body();
    int since = 0;
    for (int t = 0; t < 20 * 600 && m.State().Running(); ++t) {
      m.Tick(.05);
      const Point b = m.Body();
      if (t <= 401 || m.Act() != EFiscalAct::Roam || m.GuardClimb() > 0 || Dock::LinkOf(m.Guard()) >= 0) { anchor = b; since = 0; continue; }
      if (std::hypot(b.x - anchor.x, b.y - anchor.y) > 30) {
        worst = std::max(worst, since);
        stalls += since > 20;
        anchor = b; since = 0;
      } else ++since;
    }
  }
  std::printf("fiscal stuck ok: longest stand %.2f s, %d over a second\n", worst * .05, stalls);
  assert(worst <= 30);
}
