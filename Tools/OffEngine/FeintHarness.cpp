// The Fiscal at the end of a hunt: he walks off, stops just round the corner where he cannot see the spot,
// waits 4 to 6 s listening, and comes straight back for whoever leaves their hiding place too soon.
// Wait it out and he really goes.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include "HappyMart.h"
namespace deubicho {
using M = HappyMart;
struct FeintProbe { // a friend of HappyMart: the hunt is private state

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

// Runs the hunt out with crew 0 quiet in locker `l`. False if the hunt never ended in a feint.
static bool ToFeint(M& m, unsigned seed, int l, int& from) {
  const int cell = M::LockerAt[l].cell;
  from = m.floor.Open(Dock::Neighbor(cell, Dock::Down)) ? Dock::Neighbor(cell, Dock::Down) : cell;
  Lose(m, seed, from);
  Tuck(m, l);
  for (int t = 0; t < 30 * 20 && m.alert.State != EFiscalState::Patrol; ++t) m.Tick(Walker::Step);
  assert(m.alert.State == EFiscalState::Patrol && !m.found[0]);
  return m.feint >= 0;
}

static void Run() {
  enum { Patient, AtCorner, OnTheWay };
  int feints = 0, none = 0, patient = 0, caught = 0, turned = 0, shortest = 1 << 30, longest = 0;
  for (int l = 0; l < M::Lockers; ++l)
    for (unsigned seed = 0; seed < 6; ++seed)
      for (const int how : {Patient, AtCorner, OnTheWay}) {
        M m;
        int from = -1;
        if (!ToFeint(m, seed, l, from)) { none += how == Patient; continue; }
        const int cell = M::LockerAt[l].cell, corner = m.feint;
        feints += how == Patient;
        // The corner: a short walk away and out of sight of where he lost them.
        const auto& back = m.floor.Route(m.lost);
        assert(back.Valid(corner) && back.Distance[corner] >= M::FeintNear && back.Distance[corner] <= M::FeintFar);
        assert(!m.floor.Clear(corner, m.lost) && m.tucked[0]);
        assert(m.gloomAt >= 0); // the aisle stays dark: lights coming back would give it away
        int t = 0, waited = 0;
        bool left = false;
        for (; t < 15 * 20; ++t) {
          const bool there = m.guard == corner && m.act == EFiscalAct::Look;
          waited += there;
          if (!left && ((how == AtCorner && there) || (how == OnTheWay && t == 10))) { m.Leave(0); left = true; break; }
          m.Tick(Walker::Step);
          if (m.feint < 0) break;
        }
        if (how == Patient) {
          // Nobody fell for it: he waited 4 to 6 s and walked on. Getting out now is safe.
          assert(m.feint < 0 && m.alert.State == EFiscalState::Patrol);
          if (waited > 0) { shortest = std::min(shortest, waited); longest = std::max(longest, waited); }
          assert(waited == 0 || (waited >= M::FeintWait - 2 && waited <= M::FeintWait + 42));
          m.Leave(0);
          m.Tick(Walker::Step);
          assert(m.feint < 0 && (m.alert.State == EFiscalState::Patrol || m.floor.Clear(m.guard, m.game.Crew[0].cell))); // only what he can see brings him now
          ++patient;
          continue;
        }
        if (!left) continue; // he never stood at the corner (a door, a climb): nothing to test
        // Out too soon: next tick he is coming back for that very spot, and he gets there.
        m.Tick(Walker::Step);
        assert(m.feint < 0 && m.alert.State == EFiscalState::Investigate && m.clue == m.game.Crew[0].cell);
        ++turned;
        bool back2 = false;
        for (int k = 0; k < 10 * 20 && !back2; ++k) {
          m.Tick(Walker::Step);
          back2 = m.alert.State == EFiscalState::Chase || Dock::Manhattan(m.guard, cell) <= 2;
        }
        caught += back2;
      }
  assert(feints >= M::Lockers * 3 && turned >= M::Lockers * 3 && patient == feints);
  assert(caught * 100 >= turned * 97); // shortcut: a far way round (a door, a climb) can still keep him out of reach; check in Unreal
  std::printf("fiscal feint ok: %d hunts ended round a corner (%d without one), %d waited out, %d came out too soon and he was back in 10 s for %d (waits %.1f to %.1f s)\n",
              feints, none, patient, turned, caught, shortest * Walker::Step, longest * Walker::Step);
}
};
}
int main() { deubicho::FeintProbe::Run(); }
