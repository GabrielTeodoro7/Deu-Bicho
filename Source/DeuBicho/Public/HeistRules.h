#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "HeistRules.generated.h"

USTRUCT(BlueprintType)
struct FHeistDifficulty {
 GENERATED_BODY()
 UPROPERTY(BlueprintReadOnly) int32 BotSlots = 0;
 UPROPERTY(BlueprintReadOnly) int32 LootTarget = 0;
 UPROPERTY(BlueprintReadOnly) float ThreatMultiplier = 1.f;
};

UCLASS()
class DEUBICHO_API UHeistRules : public UBlueprintFunctionLibrary {
 GENERATED_BODY()
public:
 UFUNCTION(BlueprintPure, Category="Heist")
 static FHeistDifficulty ForCrew(int32 Humans, int32 RequestedBots);
};