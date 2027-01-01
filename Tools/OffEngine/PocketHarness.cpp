// The cute thing in each pocket: Chonky's biscuit stops the Fiscal to eat, Sparky's headphones hear him from twice as far,
// Sneaky's hairpin opens the cage sooner, Bandit's spare battery fills the torch once.
#include <cassert>
#include <cstdio>
#include "HappyMart.h"
namespace deubicho {
using M = HappyMart;
struct PocketProbe { // a friend of HappyMart: the pockets are private state

static void Begin(M& m, unsigned seed, int crew) {
  Tuning t;
  t.creatures = t.events = false;
  m.Start(seed, crew, t);
  while (m.ticks <= m.Calm) m.Tick(Walker::Step);
  for (int i = 0; i < crew; ++i) m.lamp[i] = false;
}

// An open cell on the Fiscal's floor, 10 to 18 cells from him on foot, away from his room and the counters.
static int Spot(const M& m, unsigned seed) {
  const auto& back = m.floor.Route(m.guard);
  unsigned r = seed * 2654435761u + 11;
  for (int tries = 0; tries < 6000; ++tries) {
    r = r * 1103515245u + 12345;
    const int c = int(r % unsigned(Dock::Count));
    if (Dock::Floor(c) != Dock::Floor(m.guard) || !m.floor.Open(c) || m.floor.Tile(c) == 'H' || m.ByRoom(c) || !back.Valid(c)) continue;
    if (back.Distance[c] >= 10 && back.Distance[c] <= 18 && Dock::Manhattan(c, m.guard) <= M::SnackSmell) return c;
  }
  return -1;
}

static void Biscuit() {
  int tries = 0, ate = 0;
  for (unsigned seed = 0; seed < 30; ++seed) {
    M m;
    Begin(m, seed, 1);
    m.act = EFiscalAct::Roam;
    m.alert.State = EFiscalState::Patrol;
    m.feint = -1;
    const int c = Spot(m, seed);
    if (c < 0) continue;
    auto& a = m.game.Crew[0];
    a.cell = c;
    m.at[0] = Walker::Centre(c);
    assert(!m.Biscuit(0, c)); // nobody cast: no biscuit
    m.Cast(0, 0);
    assert(!m.Biscuit(0, c)); // Bandit has none
    m.Cast(0, 1);
    assert(!m.Biscuit(0, Dock::Count)); // off the map
    assert(m.Biscuit(0, c));
    assert(m.Used(0) && m.Snack() == c);
    assert(!m.Biscuit(0, c)); // one a night
    // Chonky slips away to another floor: only the biscuit is left there.
    for (int k = 0; k < Dock::Count; ++k) if (Dock::Floor(k) != Dock::Floor(c) && m.floor.Open(k) && !m.ByRoom(k)) { a.cell = k; m.at[0] = Walker::Centre(k); break; }
    ++tries;
    int eating = 0, first = -1;
    for (int t = 0; t < 30 * 20; ++t) {
      m.Tick(Walker::Step);
      if (m.Eating()) { assert(m.guard == c); ++eating; if (first < 0) first = t; }
    }
    assert(m.Snack() == -1); // eaten or trodden in
    if (eating) {
      ++ate;
      assert(eating >= M::Munch - 2 && eating <= M::Munch); // 4 s over it, then on his round
    }
  }
  assert(tries >= 20);
  assert(ate * 100 >= tries * 80); // shortcut: a door or a climb can still keep him from it; check in Unreal
  std::printf("pocket biscuit ok: thrown %d times within 20 cells, he walked to it and ate for 4 s in %d\n", tries, ate);
}

static void Others() {
  M m;
  Begin(m, 3, 4);
  for (int i = 0; i < 4; ++i) m.Cast(i, i);
  // Headphones: 12 cells away on his floor, only Sparky hears him.
  int far = -1;
  for (int c = 0; c < Dock::Count && far < 0; ++c) if (Dock::Floor(c) == Dock::Floor(m.guard) && Dock::Manhattan(c, m.guard) == 12) far = c;
  assert(far >= 0);
  for (int i = 0; i < 4; ++i) m.game.Crew[i].cell = far;
  assert(m.Footsteps(3) && !m.Footsteps(0) && !m.Footsteps(1) && !m.Footsteps(2));
  for (int i = 0; i < 4; ++i) m.game.Crew[i].cell = m.guard;
  for (int i = 0; i < 4; ++i) assert(m.Footsteps(i)); // close by, everybody does
  // Hairpin: Sneaky's screws take 70% of the pushes. The lock it used to open is gone, see Rules/CageTricks.h.
  int pushes[4] = {};
  for (int i = 0; i < 4; ++i) {
    M c;
    Begin(c, 3, 4);
    c.Cast(i, i);
    c.guard = Dock::At(0, 6, 31);
    for (int k = 0; k < 4; ++k) { c.game.OnCaught(k, c.cage); c.game.Jail(k); c.Pick(k); } // everybody inside: nobody to wait for
    while (c.Tricks().UsedBits() == 0) { c.tricks.Tick(); pushes[i] += c.Do(i, M::Command::Trick, CageTricks::Pack(ECageTrick::Hinge)); assert(pushes[i] < 200); }
  }
  assert(pushes[2] >= pushes[0] * .69 && pushes[2] <= pushes[0] * .76); // whole pushes: 12 a screw for 16
  assert(pushes[1] == pushes[0] && pushes[3] == pushes[0]);
  // Spare battery: Bandit only, once, back to full even when flat.
  m.charge[0] = 0;
  m.spent[0] = true;
  assert(!m.Spare(1) && !m.Spare(3));
  assert(m.Spare(0));
  assert(m.Charge(0) == 1 && !m.spent[0] && m.Used(0));
  m.charge[0] = 0;
  assert(!m.Spare(0));
  assert(!m.Used(2) && !m.Used(3)); // the hairpin and the headphones never run out
  std::printf("pocket others ok: headphones hear him at 12 cells (others need 8), hairpin x0.7 on the screws, spare battery once\n");
}

static void Run() { Biscuit(); Others(); }
};
}
int main() { deubicho::PocketProbe::Run(); }
