// Voz por proximidade: a voice fades with distance, is muffled behind a shut door, leaks out of a locker,
// and the Fiscal's steps grow as he comes closer.
#include <cassert>
#include <cstdio>
#include "DockFloor.h"
#include "Rules/Talk.h"
using namespace deubicho;
using namespace Dock;

int main() {
  FFloor f;
  // A long clear run on the ground floor, to walk a listener away from a speaker.
  int a = -1, far = 0;
  for (int p = 0; p < Width * FloorRows && a < 0; ++p) {
    int n = 0;
    while (p % Width + n + 1 < Width && f.Clear(p, p + n + 1)) ++n;
    if (n >= 12) { a = p; far = n; }
  }
  assert(a >= 0);
  const FHeard same = Talk::Voice(f, a, a, false, false);
  assert(same.volume == 1 && same.lowpass == 20000);
  const FHeard next = Talk::Voice(f, a, a + 1, false, false);  // 2 m: whole voice
  assert(next.volume == 1);
  float last = 1;
  for (int k = 1; k <= far; ++k) { // never louder as you walk away
    const float v = Talk::Voice(f, a, a + k, false, false).volume;
    assert(v <= last && v >= 0);
    last = v;
  }
  assert(Talk::Voice(f, a, a + 10, false, false).volume == 0); // 20 m: gone
  assert(Talk::Voice(f, a, a + 5, false, false).volume > .4f);  // 10 m: still clear

  // Another floor: nothing.
  const int up = At(1, a % Width, Row(a));
  assert(Talk::Voice(f, a, up, false, false).volume == 0);

  // A locker: quieter and muffled, but it still carries.
  const FHeard locked = Talk::Voice(f, a, a + 3, true, false), open = Talk::Voice(f, a, a + 3, false, false);
  assert(locked.volume > 0 && locked.volume < open.volume && locked.lowpass == Talk::SlitHz);

  // A shut door: find two cells that see each other only while the cold room door is open.
  const int door = At(0, 23, 3);
  FFloor shut;
  shut.ClosedDoor = door;
  int s = -1, l = -1;
  for (int p = 0; p < Width * FloorRows && s < 0; ++p)
    for (int q = 0; q < Width * FloorRows; ++q)
      if (p != door && q != door && Talk::Metres(p, q) <= 10 && f.Clear(p, q) && !shut.Clear(p, q) && shut.Open(p) && shut.Open(q)) { s = p; l = q; break; }
  assert(s >= 0);
  const FHeard through = Talk::Voice(shut, s, l, false, false), clear = Talk::Voice(f, s, l, false, false);
  assert(through.lowpass == Talk::DoorHz && std::fabs(through.volume - clear.volume * Talk::DoorGain) < 1e-6f);

  // Shelves only (blocked even with every door open): softer than clear, less than a door.
  int r = -1, t = -1;
  for (int p = 0; p < Width * FloorRows && r < 0; ++p)
    for (int q = p + 1; q < Width * FloorRows; ++q)
      if (f.Open(p) && f.Open(q) && Talk::Metres(p, q) <= 8 && !f.Clear(p, q)) { r = p; t = q; break; }
  assert(r >= 0);
  const FHeard shelf = Talk::Voice(f, r, t, false, false);
  assert(shelf.lowpass == Talk::ShelfHz && shelf.volume > 0);

  // His steps: louder every step closer, heard further than a voice, and the last metres jump.
  float before = 0;
  for (int k = far; k >= 0; --k) {
    const float v = Talk::Steps(f, a + k, a).volume;
    assert(v >= before);
    before = v;
  }
  assert(Talk::Steps(f, a + 10, a).volume > 0);                // 20 m: you hear him, a voice would be gone
  assert(Talk::Steps(f, a, a).volume == 1);
  const float mid = Talk::Steps(f, a + 6, a).volume, close = Talk::Steps(f, a + 1, a).volume;
  assert(close - mid > .3f);
  assert(Talk::Steps(shut, s, l).lowpass == Talk::DoorHz);
  std::printf("TalkHarness ok: run of %d cells, door pair %d-%d, shelf pair %d-%d, steps at 20 m %.2f\n", far, s, l, r, t, Talk::Steps(f, a + 10, a).volume);
}
