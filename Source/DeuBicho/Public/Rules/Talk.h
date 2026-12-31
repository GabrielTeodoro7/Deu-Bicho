#pragma once
// Voz por proximidade (calendar 05/01): how loud, and how muffled, one raccoon's voice reaches another.
// It fades with distance, it is muffled behind a shut door and less behind shelves, and from inside a locker
// it still leaks out through the slits. Another floor does not hear you. The same falloff, longer, makes the
// Fiscal's steps and the cart's creak grow as he comes closer (approved 27/12): you hear him before you see him.
// Shouting already draws him (AMartController::ServerSpeak -> HappyMart::Clatter); this does not change that.
#include "DockFloor.h"
#include <algorithm>
#include <cmath>
namespace deubicho {
struct FHeard { float volume = 0; float lowpass = 20000; }; // lowpass in Hz: 20000 is untouched
struct Talk {
  static constexpr float Full = 2, Gone = 20;   // metres: whole voice up to 2 m, nothing past 20 m
  static constexpr float StepsGone = 30;        // metres: his steps carry further than a voice
  static constexpr float DoorGain = .35f, DoorHz = 900;      // a shut door between you
  static constexpr float ShelfGain = .7f, ShelfHz = 2500;    // racks between you, nothing shut
  static constexpr float SlitGain = .55f, SlitHz = 1500;     // either of you inside a locker
  static float Metres(int a, int b) {
    const float dx = float(a % Dock::Width - b % Dock::Width), dy = float(Dock::Row(a) - Dock::Row(b));
    return std::sqrt(dx * dx + dy * dy) * Dock::CellCm / 100;
  }
  static float Fade(float m, float full, float gone) { return m <= full ? 1.f : m >= gone ? 0.f : (gone - m) / (gone - full); }
  // What is between two cells on one floor: nothing, shelves, or a shut door (clear if that door were open).
  static void Between(const Dock::FFloor& f, int a, int b, FHeard& h) {
    if (f.Clear(a, b)) return;
    Dock::FFloor open = f;
    open.ClosedDoor = -1;
    open.Doors = Dock::EFront::Open;
    const bool door = open.Clear(a, b);
    h.volume *= door ? DoorGain : ShelfGain;
    h.lowpass = std::min(h.lowpass, door ? DoorHz : ShelfHz);
  }
  static FHeard Voice(const Dock::FFloor& f, int speaker, int listener, bool speakerLocked, bool listenerLocked) {
    FHeard h;
    if (speaker < 0 || listener < 0 || Dock::Floor(speaker) != Dock::Floor(listener)) return {0, 20000};
    h.volume = Fade(Metres(speaker, listener), Full, Gone);
    if (h.volume <= 0) return {0, 20000};
    if (speaker != listener) Between(f, speaker, listener, h);
    if (speakerLocked || listenerLocked) { h.volume *= SlitGain; h.lowpass = std::min(h.lowpass, SlitHz); }
    return h;
  }
  // His steps and the cart: louder the closer he is, squared so the last metres jump. Same walls as a voice.
  static FHeard Steps(const Dock::FFloor& f, int fiscal, int listener) {
    FHeard h;
    if (fiscal < 0 || listener < 0 || Dock::Floor(fiscal) != Dock::Floor(listener)) return {0, 20000};
    const float near = Fade(Metres(fiscal, listener), 0, StepsGone);
    h.volume = near * near;
    if (h.volume <= 0) return {0, 20000};
    if (fiscal != listener) Between(f, fiscal, listener, h);
    return h;
  }
};
} // namespace deubicho
