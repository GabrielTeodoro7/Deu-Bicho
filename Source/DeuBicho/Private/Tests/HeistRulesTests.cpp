#include "HeistRules.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHeistCrewBoundsTest,
    "DeuBicho.Heist.CrewBounds",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FHeistCrewBoundsTest::RunTest(const FString& Parameters)
{
    const int32 Inputs[] = {MIN_int32, -1, 0, 1, 2, 3, 4, 5, MAX_int32};
    for (const int32 Humans : Inputs)
    {
        for (const int32 Bots : Inputs)
        {
            const FHeistDifficulty Rules = UHeistRules::ForCrew(Humans, Bots);
            const int32 SafeHumans = FMath::Clamp(Humans, 1, 4);
            const FString Case = FString::Printf(TEXT("Humans=%d Bots=%d"), Humans, Bots);
            TestTrue(Case + TEXT(" valid bot count"), Rules.BotSlots >= 0 && Rules.BotSlots <= 4 - SafeHumans);
            TestTrue(Case + TEXT(" valid loot target"), Rules.LootTarget >= 7 && Rules.LootTarget <= 16);
            TestTrue(Case + TEXT(" valid threat"), FMath::IsFinite(Rules.ThreatMultiplier)
                && Rules.ThreatMultiplier >= 0.79f && Rules.ThreatMultiplier <= 1.26f);
        }
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FHeistCrewScalingTest,
    "DeuBicho.Heist.CrewScaling",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FHeistCrewScalingTest::RunTest(const FString& Parameters)
{
    const FHeistDifficulty Solo = UHeistRules::ForCrew(1, 0);
    const FHeistDifficulty Assisted = UHeistRules::ForCrew(1, 3);
    const FHeistDifficulty Full = UHeistRules::ForCrew(4, 99);
    TestEqual(TEXT("Solo bots"), Solo.BotSlots, 0);
    TestEqual(TEXT("Solo loot"), Solo.LootTarget, 7);
    TestTrue(TEXT("Solo threat"), FMath::IsNearlyEqual(Solo.ThreatMultiplier, 0.8f, 1e-4f));
    TestEqual(TEXT("Assisted bots"), Assisted.BotSlots, 3);
    TestEqual(TEXT("Assisted loot"), Assisted.LootTarget, 13);
    TestTrue(TEXT("Assisted threat"), FMath::IsNearlyEqual(Assisted.ThreatMultiplier, 1.0925f, 1e-4f));
    TestEqual(TEXT("Full crew has no bots"), Full.BotSlots, 0);
    TestEqual(TEXT("Full crew loot"), Full.LootTarget, 16);
    TestTrue(TEXT("Full crew threat"), FMath::IsNearlyEqual(Full.ThreatMultiplier, 1.25f, 1e-4f));
    for (int32 Humans = 1; Humans <= 4; ++Humans)
    {
        for (int32 Bots = 1; Bots <= 4 - Humans; ++Bots)
        {
            const FHeistDifficulty Before = UHeistRules::ForCrew(Humans, Bots - 1);
            const FHeistDifficulty After = UHeistRules::ForCrew(Humans, Bots);
            TestTrue(TEXT("Additional bot increases loot"), After.LootTarget > Before.LootTarget);
            TestTrue(TEXT("Additional bot increases threat"), After.ThreatMultiplier > Before.ThreatMultiplier);
        }
    }
    return true;
}
#endif
