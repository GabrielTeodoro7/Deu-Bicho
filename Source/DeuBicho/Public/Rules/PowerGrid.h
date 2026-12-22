#pragma once
// DEU BICHO! — Gabriel Teodoro & GATEON Games
// Standalone gameplay prototype; server-owned, single-threaded.
#include <array>
#include <cstdint>
namespace deubicho {
class PowerGrid {
public:
 enum class Circuit : unsigned { Lights, Cameras, Exit };
 enum class Result { Changed, Unchanged, Invalid, Locked };
 Result set(Circuit c, bool powered) noexcept {
  const auto i=static_cast<unsigned>(c);
  if(i>=states.size()) return Result::Invalid;
  if(!generator) return Result::Locked;
  if(states[i]==powered) return Result::Unchanged;
  states[i]=powered; return Result::Changed;
 }
 void setGenerator(bool powered) noexcept { generator=powered; }
 bool powered(Circuit c) const noexcept {
  const auto i=static_cast<unsigned>(c);
  return i<states.size() && generator && states[i];
 }
 // Emergency egress remains possible without electricity; alarm is separate.
 bool emergencyExitAvailable() const noexcept { return true; }
private:
 bool generator=true;
 std::array<bool,3> states{{true,true,true}};
};
}
