#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerState.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SaveGame.h"
#include "HappyMart.h"
#include "HappyMartState.generated.h"
namespace deubicho { struct FLine; }

UENUM(BlueprintType)
enum class EMartAction : uint8 {
    Right, Down, Left, Up, Use, Aid, Carry, Release, SelfAid, ReturnAtCounter,
    Help, Emergency, CancelEmergency, Throw
};

// The family's pantry between shifts. Lives on the host's machine.
UCLASS()
class DEUBICHO_API UMartSave : public USaveGame {
    GENERATED_BODY()
public:
    UPROPERTY() int32 Night = 1;
    UPROPERTY() int32 Story = 0; // 0 new, 1 opening seen, 2 met Dom Guaxin
    UPROPERTY() int32 Pantry = 4;
    UPROPERTY() int32 Best = 1;
};

USTRUCT(BlueprintType)
struct FMartMemberView {
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) int32 Cell = 0;
    UPROPERTY(BlueprintReadOnly) int32 Status = 0;
    UPROPERTY(BlueprintReadOnly) int32 PackValue = 0;
    UPROPERTY(BlueprintReadOnly) int32 Carrier = -1;
    UPROPERTY(BlueprintReadOnly) int32 Helper = -1;
    UPROPERTY(BlueprintReadOnly) int32 Ping = -1;
    UPROPERTY(BlueprintReadOnly) float SecondsLeft = 0;
    UPROPERTY(BlueprintReadOnly) float AidSeconds = 0;
    UPROPERTY(BlueprintReadOnly) float Stamina = 0;
    UPROPERTY(BlueprintReadOnly) bool bConnected = false;
    UPROPERTY(BlueprintReadOnly) bool bKit = false;
    UPROPERTY(BlueprintReadOnly) bool bPick = false;
    UPROPERTY(BlueprintReadOnly) bool bHidden = false;
    UPROPERTY(BlueprintReadOnly) bool bWinded = false;
    UPROPERTY(BlueprintReadOnly) bool bStale = false; // he has learnt this hiding place
    UPROPERTY(BlueprintReadOnly) int32 Locker = -1; // shut inside this one
    UPROPERTY(BlueprintReadOnly) bool bFound = false; // and he knows it
    UPROPERTY(BlueprintReadOnly) int32 Tosses = 0;
};

USTRUCT(BlueprintType)
struct FMartLootView {
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) int32 Id = -1;
    UPROPERTY(BlueprintReadOnly) int32 Cell = -1;
    UPROPERTY(BlueprintReadOnly) int32 Owner = -1;
    UPROPERTY(BlueprintReadOnly) int32 Value = 0;
    UPROPERTY(BlueprintReadOnly) bool bHeavy = false;
    UPROPERTY(BlueprintReadOnly) bool bDelivered = false;
};

USTRUCT(BlueprintType)
struct FMartView {
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) TArray<FMartMemberView> Crew;
    UPROPERTY(BlueprintReadOnly) TArray<FMartLootView> Loot;
    UPROPERTY(BlueprintReadOnly) int32 GuardCell = -1;
    UPROPERTY(BlueprintReadOnly) FVector2D GuardAt = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float GuardYaw = 0;
    UPROPERTY(BlueprintReadOnly) uint8 GuardAct = 0;
    UPROPERTY(BlueprintReadOnly) FVector2D ButcherAt = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float ButcherYaw = 0;
    UPROPERTY(BlueprintReadOnly) uint8 ButcherAct = 0; // EButcherAct, 0 while he is not on shift
    UPROPERTY(BlueprintReadOnly) float Hour = 23;
    UPROPERTY(BlueprintReadOnly) uint8 Call = 0; // loudspeaker, see ECall
    UPROPERTY(BlueprintReadOnly) int32 CallCell = -1;
    UPROPERTY(BlueprintReadOnly) int32 Night = 1;
    UPROPERTY(BlueprintReadOnly) int32 Pantry = 0;
    UPROPERTY(BlueprintReadOnly) int32 Best = 1;
    UPROPERTY(BlueprintReadOnly) bool bHungry = false; // the family went without
    UPROPERTY(BlueprintReadOnly) float Wriggle = 0; // how close the captive is to breaking free
    UPROPERTY(BlueprintReadOnly) int32 Alert = 0;
    UPROPERTY(BlueprintReadOnly) int32 Delivered = 0;
    UPROPERTY(BlueprintReadOnly) int32 Required = 0;
    UPROPERTY(BlueprintReadOnly) int32 Score = 0;
    UPROPERTY(BlueprintReadOnly) int32 Outcome = 0;
    UPROPERTY(BlueprintReadOnly) int32 Cage = -1;
    UPROPERTY(BlueprintReadOnly) int32 Medical = -1;
    UPROPERTY(BlueprintReadOnly) int32 Spare = -1;
    UPROPERTY(BlueprintReadOnly) float Hold = 0;
    UPROPERTY(BlueprintReadOnly) bool bEvidence = false;
    UPROPERTY(BlueprintReadOnly) bool bPowered = false;
    UPROPERTY(BlueprintReadOnly) bool bCameras = false;
    UPROPERTY(BlueprintReadOnly) bool bDoorClosed = false;
    UPROPERTY(BlueprintReadOnly) bool bEmergency = false;
    UPROPERTY(BlueprintReadOnly) bool bFuse = false;
};

UCLASS(Config=Game)
class DEUBICHO_API AMartController : public APlayerController {
    GENERATED_BODY()
public:
    UFUNCTION(Server, Reliable, BlueprintCallable, Category="HappyMart")
    void ServerAct(EMartAction Action, int32 Target, uint8 Stance);
    AMartController();
    virtual void BeginPlay() override;
    virtual void PlayerTick(float DeltaTime) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    int32 GetSlot() const { return Slot; }
    const deubicho::FLine* Speaking() const;
    UFUNCTION(Exec) void Noite(int32 Night);
    UFUNCTION(Exec) void Ir(int32 X, int32 Y);
    UFUNCTION(Exec) void Olhar(float Pitch, float Yaw);
    UPROPERTY() TObjectPtr<class AMartStage> Stage;
private:
    friend class AHappyMartState;
    UPROPERTY(Replicated) int32 Slot = -1; // which crew member this player drives
    double NextInputTime = 0;
    void Watch(const struct FMartMemberView& Self, const struct FMartView& View);
    int32 Seen = 0, Shut = -1;
    struct FScene { FName Where; const deubicho::FLine* Lines; int32 Count; };
    TArray<FScene> Scenes;
    int32 Line = 0;
    double LineAt = 0;
    bool bLeave = false;
    UPROPERTY() TObjectPtr<class UAudioComponent> Music;
    void Begin(FName Where, const deubicho::FLine* Lines, int32 Count);
    void Open();
    bool PlayScene();
    double ScareEnds = 0, NextWord = 0, NextShout = 0;
    TSharedPtr<class IVoiceCapture> Mic;
    float Loud = 0;
    void Listen(float Dt);
    UFUNCTION(Server, Unreliable) void ServerSpeak(uint8 Level);
public:
    // Comfort settings, saved per machine.
    UPROPERTY(Config) float Sensitivity = 1;
    UPROPERTY(Config) float ViewAngle = 82;
    UPROPERTY(Config) bool bCalmCamera = false;
    UPROPERTY(Config) bool bMicOpen = true;
};

UCLASS()
class DEUBICHO_API AHappyMartState : public AGameStateBase {
    GENERATED_BODY()
public:
    AHappyMartState();
    virtual void Tick(float DeltaSeconds) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="HappyMart")
    bool BeginShift(const TArray<AMartController*>& Players, int32 Seed);
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="HappyMart")
    bool Rejoin(AMartController* Player);
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="HappyMart")
    void Leave(AMartController* Player);
    UPROPERTY(BlueprintReadOnly, Replicated, Category="HappyMart")
    FMartView View;

    // Reported by physical props on the server.
    void Clatter(const FVector& Where);
    void Spill(const FVector& Where);
    void Trip();
    void Apply(AMartController* Sender, EMartAction Action, int32 Target, uint8 Stance);
private:
    deubicho::HappyMart Mission;
    TArray<TWeakObjectPtr<AMartController>> Slots;
    TArray<FUniqueNetIdRepl> Ids;
    void Publish();
    void Drive(int32 Index);
    void Settle();
    UPROPERTY() TObjectPtr<UMartSave> Save;
};
