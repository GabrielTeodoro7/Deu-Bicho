#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/Lobby.h"
#include "MartYard.generated.h"

class AMartRaccoon;
class AMartStage;
class UAudioComponent;
class USpotLightComponent;
class UStaticMeshComponent;

// The car park between the drive and the robbery. The server owns the van, who is ready and when they go in. Nothing here can hurt anybody.
UCLASS(NotPlaceable)
class DEUBICHO_API AMartYard : public AActor {
    GENERATED_BODY()
public:
    AMartYard();
    static AMartYard* Find(const UWorld* In);
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Why) override;
    virtual void Tick(float Dt) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;

    enum EPart : uint8 { DoorL = 1, DoorR = 2, Hatch = 4, Lights = 8, Radio = 16 };
    // What a player can ask for, in one byte. See Ask.
    enum EAsk : uint8 { Ready = 0, Horn = 32, Leave = 33, Seat = 40, Gesture = 64, Dress = 96 };
    void Welcome(AMartRaccoon* Who); // server: a pawn arrives
    void Ask(AMartRaccoon* Who, uint8 What); // server: validated here
    void Goodbye(); // server: everybody out of the van, bots gone, on to the door

    UPROPERTY(Replicated) uint8 Parts = 0;
    UPROPERTY(Replicated) float Countdown = -1;
    UPROPERTY(Replicated) uint8 Peeking = 0; // the ESign on show
    static FVector Origin() { return FVector(0, -12000, 0); }
    FTransform Van() const;
    FTransform SeatAt(int32 Which) const;
    // The thing under the eyes of this player: what to ask for, and the words for the HUD.
    struct FReach { int32 What = -1; const TCHAR* Name = TEXT(""); const TCHAR* Verb = TEXT(""); };
    FReach Reach(const AMartRaccoon& Who, const FVector& Eye, const FVector& Way) const;
    static const TCHAR* GestureClip(int32 Which);
    static void Converse(AActor* Host, uint8 Which); // every machine: deubicho::Talks out of the mouths of whoever plays those two
    static constexpr int32 Gestures = 6;
    UFUNCTION(NetMulticast, Reliable) void Chat(uint8 Which);
private:
    UFUNCTION(NetMulticast, Unreliable) void Honk();
    UPROPERTY() TObjectPtr<AMartStage> Stage;
    UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Pieces;
    UPROPERTY() TObjectPtr<USpotLightComponent> Beams[2];
    UPROPERTY() TObjectPtr<UAudioComponent> Music;
    UPROPERTY() TArray<TObjectPtr<AMartRaccoon>> Mates;
    UPROPERTY() TArray<TObjectPtr<AActor>> Carts;
    TArray<double> NextMove;
    TArray<int32> Spot;
    float Open[3] = {};
    uint8 LastParts = 0, LastPeek = 0;
    float PeekAge = 0;
    deubicho::FMuster Muster;
    deubicho::FSmallTalk Talk;
    deubicho::FFirstSign Sign;
    deubicho::ETopic News = deubicho::ETopic::Any;
    double NewsAt = 0;
    bool bGone = false;
    TArray<AMartRaccoon*> Everyone() const;
    void Fill();
    void Stroll(int32 i);
    void Serve(float Dt);
    void Show(float Dt);
    void Tell(deubicho::ETopic What);
    FVector Glass() const; // where he stands when he looks out
};
