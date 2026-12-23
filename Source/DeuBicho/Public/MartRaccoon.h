#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "MartRaccoon.generated.h"

class AMartStage;
struct FBuddyMove;
class UAnimSequence;
class UBoxComponent;
class UCameraComponent;
class UPointLightComponent;
class USpotLightComponent;
class USpringArmComponent;
class UVOIPTalker;
class UStaticMeshComponent;

// Crossfading clip player. Each new clip fades in over whatever was showing, so nothing ever snaps.
UCLASS(Transient)
class DEUBICHO_API UMartAnim : public UAnimInstance {
    GENERATED_BODY()
public:
    struct FLayer { const UAnimSequence* Clip = nullptr; float Time = 0, Weight = 0, Rate = 1, Blend = .2f; bool bLoop = true, bGait = false; };
    void Loop(const UAnimSequence* Clip, float Rate, float Blend = .2f, bool bGait = false); // gaits share one step phase
    void Once(const UAnimSequence* Clip, float Rate = 1, float Blend = .1f);
    bool Busy() const { return Layers.Num() && !Layers.Last().bLoop && Layers.Last().Time < End(Layers.Last()) - .12f; }
    bool Playing(const UAnimSequence* Clip) const { return Layers.Num() && Layers.Last().Clip == Clip; }
    bool Footfall(); // true once per planted foot
    TArray<FLayer> Layers;
    float Tail = 0; // degrees of lag, applied down the tail bones
    float Mouth = 0; // 0..1
    float Gaze = 0, GazeUp = 0; // degrees the head turns on top of the clip
    void Look(const FVector* At, float Most, float Dt); // null looks ahead again
    const UAnimSequence* Arms = nullptr; // replaces the arms of whatever is playing
    float ArmsWeight = 0, ArmsAt = 0; // seconds into that clip
    float Freeze = 0; // both bodies stop dead for an instant when a blow lands
protected:
    virtual void NativeUpdateAnimation(float Dt) override;
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
private:
    static float End(const FLayer& L);
    int32 LastFoot = 0;
};

// Sprint travels with the predicted moves, so clients run without rubber-banding.
UCLASS()
class DEUBICHO_API UMartMovement : public UCharacterMovementComponent {
    GENERATED_BODY()
public:
    bool bRun = false;
    virtual float GetMaxSpeed() const override;
    virtual bool CanAttemptJump() const override;
    virtual void UpdateFromCompressedFlags(uint8 Flags) override;
    virtual FNetworkPredictionData_Client* GetPredictionData_Client() const override;
};

UCLASS()
class DEUBICHO_API AMartRaccoon : public ACharacter {
    GENERATED_BODY()
public:
    AMartRaccoon(const FObjectInitializer& Init);
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    virtual void MoveBlockedBy(const FHitResult& Impact) override;

    bool IsRunning() const;
    float Pace() const;
    float OwnPace() const; // before the night has its say
    void Throw();
    void Lob(const FVector& Where); // a computer raccoon: up and over, to that spot
    void Drive(const FVector& Stick, bool bRun, bool bCrouch, float FovBase, bool bCalm, float Fear);
    UFUNCTION(NetMulticast, Reliable) void ShowOnce(uint8 Move); // 0 floor, 1 throw, 2 shelf
    void Shake(float Amount) { Trauma = FMath::Min(1.f, Trauma + Amount); }

    UPROPERTY(Replicated) int32 Slot = -1;
    UPROPERTY(Replicated) uint8 Voice = 0; // how loud this player is speaking
    bool Dragged() const;
    // The car park, see AMartYard. 0: not there. 1: on his feet. 2 to 5: in the van.
    UPROPERTY(Replicated) uint8 Sit = 0;
    UPROPERTY(Replicated) bool bSet = false; // ready to go in
    UFUNCTION(Server, Reliable) void ServerYard(uint8 What);
    UFUNCTION(NetMulticast, Unreliable) void ShowPose(FName Clip);
    bool Able() const; // on his feet and free to use his hands
    UPROPERTY(Replicated) bool bLamp = true;
    UPROPERTY(Replicated) bool bNarrow = false; // squeezing the beam
    UFUNCTION(Server, Reliable) void ServerView(bool bFirst, bool bLight, bool bTight);
    static void Tailor(class USkeletalMeshComponent* Body, int32 Hero, const AMartStage* From, TArray<TObjectPtr<UStaticMeshComponent>>* Out = nullptr); // hood, build and what he wears on his head
    void Look(bool bFirst, bool bLight, bool bTight = false) { bEyes = bFirst; bLamp = bLight; bNarrow = bLight && bTight; ServerView(bFirst, bLight, bNarrow); }
    bool Lights(const FVector& Where) const; // whether his beam is on that point
    bool Eyes() const { return bEyes; }
    bool FirstPerson() const; // seen from inside his head right now
    void Struck(const FVector& From); // server: thrown back by a blow
    void Jolt(const FVector& From); // owner: the head snaps with it
    // Carts: hold the handle, or climb in and kick.
    UPROPERTY(Replicated) TObjectPtr<class AMartProp> Cart;
    UPROPERTY(Replicated) bool bRiding = false;
    UFUNCTION(Server, Reliable) void ServerCart(bool bRide);
    UFUNCTION(Server, Reliable) void ServerKick();
    AMartProp* CartNear() const;
    void LeaveCart();
    // Computer raccoons.
    UPROPERTY(Replicated) int32 Hero = 0; // looks: 0 Bandit, 1 Chonky, 2 Sneaky, 3 Sparky
    UPROPERTY(Replicated) int32 Kind = -1;
    void Enlist(int32 Personality);
    void Follow(const FBuddyMove& Move);
    UFUNCTION(NetMulticast, Unreliable) void Say(uint8 What);
    FString Words; // what he is saying, for the subtitles
    double WordsEnd = 0;
    void Utter(const TCHAR* Throat, int32 Variants, float Volume, float Pitch = 1); // Words, out of his mouth: the recording if there is one, else that noise
    bool bLed = false; // somebody else is moving this body
    int32 Felt = 0; // last status the server reacted to
    bool bDriven = false;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USpringArmComponent> Arm;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Camera;
private:
    bool bEyes = true, bPulled = false, bWalk = false;
    FName Pose;
    double PoseEnd = 0;
    FVector Toward = FVector::ZeroVector;
    float Iris = 1, EyeBlend = 1, Stride = 0, Grab = 0, NextThud = 0, Roll = 0, RollSpeed = 0, Nod = 0, NodSpeed = 0;
    FVector Head = FVector::ZeroVector, HeadSpeed = FVector::ZeroVector, Foot = FVector::ZeroVector, FootSpeed = FVector::ZeroVector; // the two ends of a body on a chain
    FRotator Aim = FRotator::ZeroRotator;
    FQuat Sway = FQuat::Identity;
    UPROPERTY() TObjectPtr<USpotLightComponent> Torch; // the hot middle
    UPROPERTY() TObjectPtr<USpotLightComponent> Spill; // and the weak edge around it
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Paw;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Held; // the torch everybody else sees in his hand
    float Squeeze = 0;
    int32 Dressed = -1;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Worn;
    double NextKick = 0;
    void Wheel(float Dt);
    bool Weigh(FVector& At, FVector& Speed, const FVector& Anchor, float Length, float Dt);
public:
    static constexpr float Leash = 112; // of chain between his fist and the ankle
    FVector Shackled() const { return Foot; }
    void Startle(float Shock); // each of the four jumps in his own way
private:
    void Pull(float Dt);
    void Shine(float Dt);
    void Chill();
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Puff; // breath you can see
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Haze;
    FVector Mouth = FVector::ZeroVector, Aim2D = FVector::ForwardVector;
    float Exhale = 0;
    double NextTeeth = 0;
    UPROPERTY() TObjectPtr<UPointLightComponent> Glow;
    UPROPERTY() TObjectPtr<AMartStage> Stage;
    UPROPERTY() TObjectPtr<UVOIPTalker> Talker;
    const struct FMartMemberView* Self() const;
    int32 LastStatus = 0;
    bool bWasFlat = false;
    float LastYaw = 0, Lean = 0, TailSpeed = 0, Trauma = 0, ShelfReady = 0, FearNow = 0, Still = 0;
    void Animate(float Dt);
};

// Anything that can be shoved, thrown or knocked over. The server simulates, everyone sees.
UCLASS()
class DEUBICHO_API AMartProp : public AActor {
    GENERATED_BODY()
public:
    AMartProp();
    virtual void BeginPlay() override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    static AMartProp* Spawn(UWorld* World, int32 What, const FTransform& At, const FVector& Velocity = FVector::ZeroVector);
    static constexpr int32 Cart = -1;
    static constexpr int32 Carton = -2; // 0 and up are store products
    UPROPERTY(ReplicatedUsing=OnRep_Kind) int32 Kind = -100;
    virtual void Tick(float Dt) override;
    UBoxComponent* Hull() const { return Box; }
    FVector Nose() const { return GetActorRightVector(); } // the model faces +Y
private:
    UPROPERTY() TObjectPtr<UBoxComponent> Box;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Look;
    double Quiet = 0;
    UPROPERTY() TObjectPtr<class UAudioComponent> Rattle;
    UFUNCTION() void OnRep_Kind();
    UFUNCTION() void OnBump(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
    UFUNCTION(NetMulticast, Unreliable) void Bang(FVector_NetQuantize Where, float Loud);
};
