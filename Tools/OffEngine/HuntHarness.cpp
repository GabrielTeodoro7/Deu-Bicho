// The Fiscal after losing somebody: about 20 s of hunting, at most three hiding places near where they vanished,
// a listen at each. Whoever stays quiet gets away; a sound from inside gives you away. Never the same order twice.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <set>
#include <utility>
#include <vector>
#include "HappyMart.h"
namespace deubicho {
using M = HappyMart;
struct HuntProbe { // a friend of HappyMart: the hunt is private state

static bool Hideout(const M& m, int c) {
  for (const auto& l : M::LockerAt) if (l.cell == c) return true;
  return m.floor.Tile(c) == 'H';
}

// A quiet night with nobody else about, the Fiscal chasing and about to lose the trail at `from`.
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

// Shuts crew 0 inside locker `l` without him watching.
static void Tuck(M& m, int l) {
  auto& a = m.game.Crew[0];
  a.cell = M::LockerAt[l].cell;
  m.at[0] = {M::LockerAt[l].x, M::LockerAt[l].y};
  m.locker[0] = l;
  m.hidden[0] = true;
  m.found[0] = false;
}

static void Run() {
  // The plan: three places at most, all hiding places, close to where he lost them, never two looks at one counter.
  std::set<std::vector<int>> orders[M::Lockers];
  int planned = 0;
  for (int l = 0; l < M::Lockers; ++l)
    for (unsigned seed = 0; seed < 12; ++seed) {
      M m;
      const int from = Dock::Neighbor(M::LockerAt[l].cell, Dock::Down);
      Lose(m, seed, m.floor.Open(from) ? from : M::LockerAt[l].cell);
      m.Hunt(m.lost);
      assert(m.hunts >= 1 && m.hunts <= M::Hideouts);
      for (int k = 0; k < m.hunts; ++k) {
        assert(Hideout(m, m.hunt[k]) && Dock::Manhattan(m.hunt[k], m.lost) <= M::HuntReach && m.hunt[k] != m.cage);
        for (int j = 0; j < k; ++j) assert(Dock::Manhattan(m.hunt[j], m.hunt[k]) > 2);
      }
      orders[l].insert(std::vector<int>(m.hunt, m.hunt + m.hunts));
      ++planned;
    }
  size_t varied = 0, most = 0;
  int several = 0;
  for (const auto& o : orders) {
    if (o.begin()->size() < 2) continue; // one hiding place in reach: nothing to shuffle
    ++several;
    assert(o.size() >= 2); // the same spot, another night: another order
    ++varied; most = std::max(most, o.size());
  }
  assert(several >= 3);

  // Whole hunts: he stops, looks one way and then the other, checks his places, and gives up after about 20 s.
  int quiet = 0, betrayed = 0, worst = 0;
  std::set<int> rhythms;
  for (int l = 0; l < M::Lockers; ++l)
    for (unsigned seed = 0; seed < 6; ++seed) {
      for (const bool loud : {false, true}) {
        M m;
        const int cell = M::LockerAt[l].cell;
        const int from = m.floor.Open(Dock::Neighbor(cell, Dock::Down)) ? Dock::Neighbor(cell, Dock::Down) : cell;
        Lose(m, seed, from);
        Tuck(m, l);
        m.Tick(Walker::Step);
        assert(m.alert.State == EFiscalState::Search && m.hunts >= 1 && m.act == EFiscalAct::Look);
        assert(std::abs(m.alert.Timer - M::HuntTime * Walker::Step) < .06);
        const bool listed = std::find(m.hunt, m.hunt + m.hunts, cell) != m.hunt + m.hunts;
        std::set<int> checked;
        int t = 0, last = -1;
        bool spoke = false;
        double left = 0, right = 0;
        for (; t < 30 * 20 && m.game.Running(); ++t) {
          const EFiscalAct was = m.act;
          if (m.act == EFiscalAct::Look && m.hunts > 0) {
            const double turn = std::remainder(m.heading - m.huntFace, 6.283185307179586);
            left = std::max(left, turn); right = std::min(right, turn);
            if (was != EFiscalAct::Look || last != m.guard) { checked.insert(m.guard); last = m.guard; rhythms.insert(m.timer); }
            if (loud && !spoke && m.guard == cell && m.timer * 2 < m.look) { m.Clatter(m.at[0].x, m.at[0].y); spoke = true; } // a sneeze in the dark
          }
          m.Tick(Walker::Step);
          if (m.alert.State == EFiscalState::Patrol) break;
          if (m.found[0] || m.game.Crew[0].state != ECrewStatus::Healthy) break;
        }
        // Never more than three hiding places listened at; the rest of the time he walks the aisles nearby.
        int places = 0;
        for (int c : checked) places += Hideout(m, c) && c != from;
        assert(places <= M::Hideouts);
        if (!loud) {
          assert(left > .4 && right < -.4); // one side, then the other
          assert(!m.found[0] && m.game.Crew[0].state == ECrewStatus::Healthy); // quiet in the locker: he walks away
          assert(m.alert.State == EFiscalState::Patrol && t >= 15 * 20 && t <= 21 * 20); // about twenty seconds
          worst = std::max(worst, t);
          ++quiet;
        } else if (listed && spoke) {
          assert(m.found[0]); // he heard it from the door
          ++betrayed;
        }
      }
    }
  assert(rhythms.size() >= 5 && betrayed > 0);
  std::printf("fiscal hunt ok: %d plans, %zu of %d spots with a choice change order (up to %zu), %d quiet escapes (longest hunt %.1f s), %d sneezes found, %zu look lengths\n",
              planned, varied, M::Lockers, most, quiet, worst * Walker::Step, betrayed, rhythms.size());
}
};
}
int main() { deubicho::HuntProbe::Run(); }
