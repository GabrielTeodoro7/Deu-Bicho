// The Fiscal follows the trail: a raccoon with food in the bag drops a crumb every few steps unless crouching,
// and he walks from crumb to crumb, oldest first, sweeping each up, until he reaches whoever left them.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include "HappyMart.h"
namespace deubicho {
using M = HappyMart;
struct TrailProbe { // a friend of HappyMart: the crumbs are private state

static void Begin(M& m, unsigned seed) {
  Tuning t;
  t.creatures = t.events = false;
  m.Start(seed, 1, t);
  while (m.ticks <= m.Calm) m.Tick(Walker::Step);
}

static int Live(const M& m) { int n = 0; for (const auto& p : m.crumbs) n += p.cell >= 0; return n; }

// A walk of 30 to 40 cells on foot on the Fiscal's floor, far from his room and the counters. False if none was found.
static bool Pick(M& m, unsigned seed, int& from, int& to) {
  unsigned r = seed * 2654435761u + 7;
  for (int tries = 0; tries < 4000; ++tries) {
    r = r * 1103515245u + 12345;
    const int a = int(r % unsigned(Dock::Count));
    r = r * 1103515245u + 12345;
    const int b = int(r % unsigned(Dock::Count));
    if (Dock::Floor(a) != Dock::Floor(b) || !m.floor.Open(a) || !m.floor.Open(b) || m.floor.Tile(a) == 'H' || m.floor.Tile(b) == 'H' || m.ByRoom(a) || m.ByRoom(b)) continue;
    const auto& route = m.floor.Route(b);
    if (!route.Valid(a) || route.Distance[a] < 30 || route.Distance[a] > 40) continue;
    bool fine = true; // the whole walk on one floor and clear of his room
    for (int c = a; c != b && fine; c = route.Step(c)) fine = Dock::Floor(c) == Dock::Floor(a) && !m.ByRoom(c) && m.floor.Tile(c) != 'H';
    if (fine) { from = a; to = b; return true; }
  }
  return false;
}

// Crew 0 walks from `from` to `to` at walking pace, carrying `food`. Returns the number of steps.
static int Stroll(M& m, int from, int to, int food, EStealthMove how) {
  auto& a = m.game.Crew[0];
  a.cell = from;
  m.at[0] = Walker::Centre(from);
  m.game.Bags[0].Carried = food;
  const auto& route = m.floor.Route(to);
  int steps = 0;
  for (int c = route.Step(from); c >= 0; c = route.Step(c)) {
    m.Enter(0, c, how);
    m.at[0] = Walker::Centre(c);
    m.ticks += 6; // about a cell every 0.3 s
    ++steps;
    if (c == to) break;
  }
  m.noise = -1; // the walk itself is not what we are testing
  return steps;
}

// The Fiscal standing at the start of the trail, patrolling. True if he got to the end of it within 30 s.
static bool Follow(M& m, int from, int to, int& swept) {
  m.guard = from;
  m.body = Walker::Centre(from);
  m.act = EFiscalAct::Roam;
  m.alert.State = EFiscalState::Patrol;
  m.clue = from;
  m.feint = -1;
  m.lamp[0] = false; // torch off: he has to find them by the trail, not by the light
  const int before = Live(m);
  int newest = m.crumbRead;
  for (int t = 0; t < 30 * 20; ++t) {
    m.Tick(Walker::Step);
    assert(m.crumbRead >= newest); // oldest first: never back along the trail
    newest = m.crumbRead;
    if (Dock::Manhattan(m.guard, to) <= 2 || m.alert.State != EFiscalState::Patrol) { swept = before - Live(m); return true; }
  }
  swept = before - Live(m);
  return false;
}

static void Run() {
  int walks = 0, reached = 0, control = 0, sweptAll = 0;
  for (unsigned seed = 0; seed < 40; ++seed) {
    int from = -1, to = -1;
    {
      M m;
      Begin(m, seed);
      if (!Pick(m, seed, from, to)) continue;
      // Crouched, or with an empty bag, no crumbs.
      Stroll(m, from, to, 3, EStealthMove::Crouch);
      assert(Live(m) == 0);
      Stroll(m, to, from, 0, EStealthMove::Walk);
      assert(Live(m) == 0);
      // Walking with food: one every CrumbEvery steps, on the cells walked.
      const int steps = Stroll(m, from, to, 3, EStealthMove::Walk);
      assert(Live(m) == std::min(M::Trail, steps / M::CrumbEvery));
      for (const auto& p : m.crumbs) if (p.cell >= 0) assert(m.floor.Route(to).Valid(p.cell) && m.floor.Route(to).Distance[p.cell] < steps);
    }
    M m;
    Begin(m, seed);
    Stroll(m, from, to, 3, EStealthMove::Walk);
    ++walks;
    int swept = 0;
    const bool got = Follow(m, from, to, swept);
    reached += got;
    sweptAll += swept;
    // The same walk crouched leaves nothing to follow: he has to stumble on them.
    M quiet;
    Begin(quiet, seed);
    Stroll(quiet, from, to, 3, EStealthMove::Crouch);
    int none = 0;
    control += Follow(quiet, from, to, none);
    assert(none == 0);
  }
  assert(walks >= 30);
  assert(reached * 100 >= walks * 80); // shortcut: a door or a climb can still break a trail; check in Unreal
  assert(control * 2 <= reached); // roaming, and drawn to the loneliest, he sometimes finds them anyway
  std::printf("fiscal trail ok: %d walks with food, he followed the crumbs to them within 30 s in %d (%d crumbs swept), the same walk crouched only %d\n",
              walks, reached, sweptAll, control);
}
};
}
int main() { deubicho::TrailProbe::Run(); }
