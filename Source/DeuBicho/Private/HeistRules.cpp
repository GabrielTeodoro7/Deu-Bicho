#include "HeistRules.h"
FHeistDifficulty UHeistRules::ForCrew(int32 Humans, int32 RequestedBots) {
 Humans = FMath::Clamp(Humans, 1, 4);
 FHeistDifficulty Rules;
 Rules.BotSlots = FMath::Clamp(RequestedBots, 0, 4-Humans);
 const float EffectiveCrew = Humans + 0.65f * Rules.BotSlots;
 Rules.LootTarget = FMath::RoundToInt(4.f + 3.f * EffectiveCrew);
 Rules.ThreatMultiplier = 0.65f + 0.15f * EffectiveCrew;
 return Rules;
}