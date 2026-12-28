// The Fiscal lost somebody: the lamps of the aisle where they vanished go out while he hunts. Slowly, once,
// never the lamp over a player, and back as slowly when the hunt ends.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include "HappyMart.h"
namespace deubicho {
using M = HappyMart;
struct GloomProbe { // a friend of HappyMart: the hunt is private state

static void Lose(M& m, unsigned seed, int from) {
  Tuning t;
  t.creatures = t.events = false;
  m.Start(seed, 1, t);
  while (m.ticks <= M::Calm) m.Tick(Walker::Step);
  m.guard = from;
  m.body = Walker::Centre(from);
  m.act = EFiscalAct::Roam;
  m.alert.State = EFiscalState::Chase;
  m.alert.Timer = .01f;
  m.lost = m.clue = from;
  m.noise = -1;
}

static void Tuck(M& m, int l) {
  auto& a = m.game.Crew[0];
  a.cell = M::LockerAt[l].cell;
  m.at[0] = {M::LockerAt[l].x, M::LockerAt[l].y};
  m.locker[0] = l;
  m.hidden[0] = true;
  m.found[0] = false;
}

static void Run() {
  // The rule alone.
  {
    M m;
    m.Start(1, 1);
    const int at = M::LockerAt[0].cell, crew[1] = {Dock::Neighbor(at, Dock::Down)};
    assert(M::Gloom(at, -1, 1, crew, 0) == 0 && M::Gloom(at, at, 0, crew, 0) == 0); // nothing lost, nothing dark
    assert(M::Gloom(at, at, .5, nullptr, 0) == .5);
    assert(M::Gloom(at, at, 1, crew, 1) == 0 && M::Gloom(crew[0], at, 1, crew, 1) == 0); // over and next to a player: on
    int far = -1;
    for (int c = 0; c < Dock::Count && far < 0; ++c) if (Dock::SectorOf(c) == Dock::SectorOf(at) && Dock::Manhattan(c, at) > M::GloomReach) far = c;
    if (far >= 0) assert(M::Gloom(far, at, 1, nullptr, 0) == 0); // only the aisle around the spot
    int other = -1;
    for (int c = 0; c < Dock::Count && other < 0; ++c) if (Dock::SectorOf(c) != Dock::SectorOf(at) && Dock::Manhattan(c, at) <= M::GloomReach) other = c;
    if (other >= 0) assert(M::Gloom(other, at, 1, nullptr, 0) == 0); // not through the wall into the next sector
  }

  // Whole hunts, the player quiet in a locker near where he lost them.
  int hunts = 0, lamps = 0, worstOut = 0, worstBack = 0;
  for (int l = 0; l < M::Lockers; ++l)
    for (unsigned seed = 0; seed < 4; ++seed) {
      M m;
      const int cell = M::LockerAt[l].cell;
      const int from = m.floor.Open(Dock::Neighbor(cell, Dock::Down)) ? Dock::Neighbor(cell, Dock::Down) : cell;
      Lose(m, seed, from);
      Tuck(m, l);
      m.Tick(Walker::Step);
      assert(m.alert.State == EFiscalState::Search && m.GloomAt() == from);
      // Lamps in reach of the spot and not over the player.
      int ring[(2 * M::GloomReach + 1) * (2 * M::GloomReach + 1)], n = 0;
      for (int dy = -M::GloomReach; dy <= M::GloomReach; ++dy)
        for (int dx = -M::GloomReach; dx <= M::GloomReach; ++dx) {
          const int c = from + dy * Dock::Width + dx;
          if (c >= 0 && c < Dock::Count && Dock::SectorOf(c) == Dock::SectorOf(from) && Dock::Manhattan(c, from) <= M::GloomReach && Dock::Manhattan(c, cell) > 1) ring[n++] = c;
        }
      double prev[sizeof(ring) / sizeof(int)] = {};
      int outs[sizeof(ring) / sizeof(int)] = {};
      for (int i = 0; i < n; ++i) prev[i] = m.Gloom(ring[i]);
      int t = 0, dark = -1;
      for (; t < 30 * 20 && m.alert.State == EFiscalState::Search && !m.found[0]; ++t) {
        assert(m.Gloom(cell) == 0); // the one over the player stays on the whole hunt
        for (int i = 0; i < n; ++i) {
          const double g = m.Gloom(ring[i]);
          assert(g >= prev[i] - 1e-9); // while he hunts it only goes darker: no flicker
          assert(g - prev[i] <= 1. / M::GloomFall + 1e-9); // and slowly: 3 s from lit to dark
          outs[i] += prev[i] < .5 && g >= .5;
          prev[i] = g;
        }
        if (dark < 0 && m.GloomLevel() >= 1) dark = t;
        m.Tick(Walker::Step);
      }
      if (m.found[0]) continue;
      assert(m.alert.State == EFiscalState::Patrol && dark >= 0 && dark <= M::GloomFall + 1);
      for (int i = 0; i < n; ++i) assert(outs[i] == 1); // each lamp goes out once
      // He pretends to leave and waits round the corner: still dark, or the lights would give the trick away.
      for (int k = 0; k < 15 * 20 && m.feint >= 0 && m.alert.State == EFiscalState::Patrol; ++k) {
        assert(m.GloomAt() == from && m.GloomLevel() >= 1);
        m.Tick(Walker::Step);
      }
      for (int i = 0; i < n; ++i) prev[i] = m.Gloom(ring[i]);
      // Hunt over: back as slowly, never darker again.
      int back = 0;
      for (; back < 10 * 20 && m.GloomAt() >= 0; ++back) {
        for (int i = 0; i < n; ++i) {
          const double g = m.Gloom(ring[i]);
          assert(g <= prev[i] + 1e-9 && prev[i] - g <= 1. / M::GloomFall + 1e-9);
          prev[i] = g;
        }
        if (m.alert.State != EFiscalState::Patrol) break; // something else caught his ear
        m.Tick(Walker::Step);
      }
      if (m.alert.State == EFiscalState::Patrol) assert(m.GloomAt() < 0 && back <= M::GloomFall + 1);
      ++hunts; lamps += n;
      worstOut = std::max(worstOut, dark); worstBack = std::max(worstBack, back);
    }
  assert(hunts >= M::Lockers);
  std::printf("fiscal gloom ok: %d hunts, %d lamps gone out once each, dark in %.2f s, back in %.2f s, player's lamp always on\n",
              hunts, lamps, worstOut * Walker::Step, worstBack * Walker::Step);
}
};
}
int main() { deubicho::GloomProbe::Run(); }
