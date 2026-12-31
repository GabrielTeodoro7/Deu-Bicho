#pragma once
// Modo streamer (calendar 06/01, approved 26/12): the live chat votes for one event per night.
// Three of the events are drawn for the night, the window opens once after the scare-only start, each viewer
// counts once (a new vote replaces the old one), a tie goes to a seeded draw, and the winner fires after a short
// on-screen warning. The engine feeds the chat's votes and plays the event; nothing here touches the world.
// The blackout keeps the 27/12 light fix: lamps fade once, never flicker faster than one change a second.
#include <algorithm>
#include <cstdint>
#include <map>
#include <string>
#include <vector>
namespace deubicho {
enum class EVoteEvent : uint8_t { Blackout, ExtraMonster, FakeSpeaker, OffKeyMusic, LockedDoor, Count };
inline constexpr struct { const char* name; const char* chat; } VoteText[] = { // chat: what it does; the screen puts "!1".."!3" in front by its place tonight
  {"Apagão no setor", "apaga as luzes de um setor por 20 s"},
  {"Monstro extra", "solta um monstro a mais por 60 s"},
  {"Aviso falso", "o alto-falante anuncia o Fiscal num corredor errado"},
  {"Música desafinada", "a música do mercado desafina por 30 s"},
  {"Porta emperrada", "uma porta do andar trava por 15 s"},
};
struct Vote {
  static constexpr float Opens = 150;    // s into the night: after the 1-2 min of scares only, never before a monster can be
  static constexpr float Window = 60;    // s the chat has to vote
  static constexpr float Warning = 10;   // s the winner shows on screen before it happens
  static constexpr float LastCall = 120; // s before the door frees: too late to open a vote, the end is the streamer's
  static constexpr int Options = 3;
  static constexpr float LampChangeMin = 1; // s between two light changes, as in the 27/12 fix
  enum class EPhase : uint8_t { Off, Waiting, Open, Warning, Fired, Skipped };
  struct FNight {
    bool streamer = false;
    uint32_t seed = 1;
    float doorFrees = 0;           // s into the night when the exit unlocks
    EVoteEvent pick[Options]{};
    std::map<std::string, int> ballot; // viewer -> option index
    EPhase phase = EPhase::Off;
    int winner = -1;
    float closedAt = 0;
  };
  static uint32_t Next(uint32_t& s) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
  static FNight Start(bool streamer, uint32_t seed, float doorFrees) {
    FNight n;
    n.streamer = streamer;
    n.seed = seed ? seed : 1;
    n.doorFrees = doorFrees;
    n.phase = streamer ? EPhase::Waiting : EPhase::Off;
    std::vector<EVoteEvent> all;
    for (int e = 0; e < int(EVoteEvent::Count); ++e) all.push_back(EVoteEvent(e));
    for (int i = 0; i < Options; ++i) { // draw three different events for tonight
      const int k = i + int(Next(n.seed) % uint32_t(all.size() - i));
      std::swap(all[i], all[k]);
      n.pick[i] = all[i];
    }
    return n;
  }
  // One chat message. Only "!1".."!3" (the order on screen) counts; a viewer's newest vote replaces the old one.
  static bool Cast(FNight& n, const std::string& viewer, const std::string& msg) {
    if (n.phase != EPhase::Open || viewer.empty() || msg.size() < 2 || msg[0] != '!') return false;
    const int o = msg[1] - '1';
    if (o < 0 || o >= Options || (msg.size() > 2 && msg[2] != ' ')) return false;
    n.ballot[viewer] = o;
    return true;
  }
  static int Tally(const FNight& n, int o) {
    int c = 0;
    for (const auto& b : n.ballot) c += b.second == o;
    return c;
  }
  // Call every tick with the seconds into the night. Returns the event to play now, or Count when nothing fires.
  static EVoteEvent Tick(FNight& n, float t) {
    switch (n.phase) {
      case EPhase::Waiting:
        if (t >= n.doorFrees - LastCall - Window - Warning) { n.phase = EPhase::Skipped; break; }
        if (t >= Opens) n.phase = EPhase::Open;
        break;
      case EPhase::Open:
        if (t >= Opens + Window) {
          int best = -1, top = 0;
          std::vector<int> tied;
          for (int o = 0; o < Options; ++o) {
            const int c = Tally(n, o);
            if (c > top) { top = c; tied = {o}; } else if (c == top && c > 0) tied.push_back(o);
          }
          if (top == 0) { n.phase = EPhase::Skipped; break; } // nobody voted: nothing happens
          best = tied.size() == 1 ? tied[0] : tied[Next(n.seed) % uint32_t(tied.size())];
          n.winner = best;
          n.closedAt = t;
          n.phase = EPhase::Warning;
        }
        break;
      case EPhase::Warning:
        if (t >= n.closedAt + Warning) { n.phase = EPhase::Fired; return n.pick[n.winner]; }
        break;
      default: break;
    }
    return EVoteEvent::Count;
  }
  // Blackout: how lit a lamp is, from 1 to 0 and back, s after the event fired. One fade down, 20 s dark, one fade up.
  static float BlackoutLight(float s) {
    constexpr float Fade = 3, Dark = 20;
    if (s <= 0 || s >= Fade + Dark + Fade) return 1;
    if (s < Fade) return 1 - s / Fade;
    if (s < Fade + Dark) return 0;
    return (s - Fade - Dark) / Fade;
  }
};
} // namespace deubicho
