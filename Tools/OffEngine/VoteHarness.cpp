// Modo streamer: the live chat votes for one event per night, once, after the scare-only start.
#include <cassert>
#include <cstdio>
#include <set>
#include "Rules/Vote.h"
using namespace deubicho;

int main() {
  // Off: nothing ever opens.
  Vote::FNight off = Vote::Start(false, 7, 900);
  for (float t = 0; t < 900; t += .5f) assert(Vote::Tick(off, t) == EVoteEvent::Count);
  assert(off.phase == Vote::EPhase::Off && !Vote::Cast(off, "ana", "!1"));

  // Three different events every night, and every event shows up across nights.
  std::set<int> seen;
  for (uint32_t s = 1; s < 200; ++s) {
    const Vote::FNight n = Vote::Start(true, s, 900);
    assert(n.pick[0] != n.pick[1] && n.pick[1] != n.pick[2] && n.pick[0] != n.pick[2]);
    for (auto e : n.pick) seen.insert(int(e));
  }
  assert(int(seen.size()) == int(EVoteEvent::Count));

  // Not open during the scare-only start; one vote per viewer, the newest counts; junk is ignored.
  Vote::FNight n = Vote::Start(true, 42, 900);
  assert(!Vote::Cast(n, "ana", "!1"));
  for (float t = 0; t < Vote::Opens; t += .5f) assert(Vote::Tick(n, t) == EVoteEvent::Count && n.phase == Vote::EPhase::Waiting);
  Vote::Tick(n, Vote::Opens);
  assert(n.phase == Vote::EPhase::Open);
  assert(Vote::Cast(n, "ana", "!1") && Vote::Cast(n, "bia", "!2") && Vote::Cast(n, "caio", "!2"));
  assert(Vote::Cast(n, "caio", "!1"));                 // caio changes his mind
  assert(Vote::Cast(n, "dani", "!3 bora"));
  assert(!Vote::Cast(n, "eva", "!4") && !Vote::Cast(n, "eva", "!12") && !Vote::Cast(n, "eva", "1") && !Vote::Cast(n, "", "!1"));
  assert(Vote::Tally(n, 0) == 2 && Vote::Tally(n, 1) == 1 && Vote::Tally(n, 2) == 1);

  // Closes after the window, warns, fires once, never again.
  float t = Vote::Opens;
  EVoteEvent fired = EVoteEvent::Count;
  float firedAt = 0;
  int fires = 0;
  for (; t < 900; t += .5f) {
    const EVoteEvent e = Vote::Tick(n, t);
    if (e != EVoteEvent::Count) { fired = e; firedAt = t; ++fires; }
  }
  assert(fires == 1 && fired == n.pick[0] && !Vote::Cast(n, "ana", "!2"));
  assert(firedAt >= Vote::Opens + Vote::Window + Vote::Warning && firedAt < Vote::Opens + Vote::Window + Vote::Warning + 1);

  // Nobody votes: nothing happens.
  Vote::FNight quiet = Vote::Start(true, 3, 900);
  for (float s = 0; s < 900; s += .5f) assert(Vote::Tick(quiet, s) == EVoteEvent::Count);
  assert(quiet.phase == Vote::EPhase::Skipped);

  // A tie goes to a draw between the tied ones only, and both sides win across seeds.
  std::set<int> tieWins;
  for (uint32_t s = 1; s < 100; ++s) {
    Vote::FNight tie = Vote::Start(true, s, 900);
    Vote::Tick(tie, Vote::Opens);
    Vote::Cast(tie, "a", "!1");
    Vote::Cast(tie, "b", "!3");
    Vote::Tick(tie, Vote::Opens + Vote::Window);
    assert(tie.winner == 0 || tie.winner == 2);
    tieWins.insert(tie.winner);
  }
  assert(tieWins.size() == 2);

  // A night too short for the vote to finish before the end: it never opens.
  Vote::FNight shortNight = Vote::Start(true, 5, Vote::Opens + Vote::Window + Vote::Warning + Vote::LastCall - 1);
  for (float s = 0; s < 400; s += .5f) assert(Vote::Tick(shortNight, s) == EVoteEvent::Count);
  assert(shortNight.phase == Vote::EPhase::Skipped);

  // Blackout fades once down and once up, never faster than one change a second, the 27/12 rule.
  int changes = 0;
  float prev = 1, lastChange = -10;
  bool down = false;
  for (float s = 0; s <= 30; s += .1f) {
    const float l = Vote::BlackoutLight(s);
    const bool nowDown = l < .5f;
    if (nowDown != down) { assert(s - lastChange >= Vote::LampChangeMin); lastChange = s; ++changes; down = nowDown; }
    assert(l >= 0 && l <= 1);
    prev = l;
  }
  assert(changes == 2 && prev == 1);
  std::printf("VoteHarness ok: tonight %s / %s / %s, fired %s at %.0f s\n", VoteText[int(n.pick[0])].name,
              VoteText[int(n.pick[1])].name, VoteText[int(n.pick[2])].name, VoteText[int(fired)].name, firedAt);
}
