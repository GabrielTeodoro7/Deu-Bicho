#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "MartFace.h"
#include "Rules/Gait.h"
#include "Rules/Grip.h"
#include "Rules/Trolley.h"
#include "Rules/Paws.h"
#include "Templates/PimplPtr.h"
#include "MartRaccoon.generated.h"

class AMartStage;
struct FBuddyMove;
class UAnimSequence;
class UAudioComponent;
class UBoxComponent;
class UCameraComponent;
class UPointLightComponent;
class USpotLightComponent;
class USpringArmComponent;
class UVOIPTalker;
class UStaticMeshComponent;
class USoundAttenuation;
class USoundBase;

// Crossfading clip player. Each new clip fades in over whatever was showing, so nothing ever snaps.
UCLASS(Transient)
class DEUBICHO_API UMartAnim : public UAnimInstance {
    GENERATED_BODY()
public:
    float LidShut = 65; // degrees that close his eyes
    struct FLayer { const UAnimSequence* Clip = nullptr; float Time = 0, Weight = 0, Rate = 1, Blend = .2f; bool bLoop = true, bGait = false; };
    void Loop(const UAnimSequence* Clip, float Rate, float Blend = .2f, bool bGait = false); // gaits share one step phase
    void Once(const UAnimSequence* Clip, float Rate = 1, float Blend = .1f);
    bool Busy() const { return Layers.Num() && !Layers.Last().bLoop && Layers.Last().Time < End(Layers.Last()) - .12f; }
    bool Playing(const UAnimSequence* Clip) const { return Layers.Num() && Layers.Last().Clip == Clip; }
    bool Footfall(); // true once per planted foot
    TArray<FLayer> Layers;
    float Mouth = 0; // 0..1. A line played by Speak opens it by itself
    // Life on top of any clip. Bones a model does not have are left alone.
    void Face(deubicho::EFace How, float Power = 1) { Mien = How; MienPower = FMath::Clamp(Power, 0.f, 1.f); }
    UAudioComponent* Speak(USoundBase* What, float Volume = 1, float Pitch = 1, USoundAttenuation* Range = nullptr, const FString& Said = FString()); // from his mouth, which follows how loud it is and the letters of Said. Without a range it is heard everywhere
    float Effort = 0; // breathing: 0 at rest, 1 out of breath
    bool bAlive = true; // false: neither blinks nor breathes
    struct FLively {
        deubicho::FMask Mask;
        float Tail[4] = {}, Lift[4] = {}, Lid[2] = {}, EyeX = 0, EyeY = 0, Jaw = 0, Pucker = 0, Wide = 0, Chest = 0, Flop = 0, EarBack = 60, EarFront = 60;
        FVector Hang = FVector::ZeroVector; // clothes: strings sideways and forward in degrees, and the hop of phones and backpack in cm
        float Tip = 0, ChestTurn = 0, ChestNod = 0, HipsTurn = 0, Rise = 0, Shrug = 0; // only a scripted scene uses these: degrees, and cm
    } Lively; // what is on the bones this frame
    bool bScripted = false; // AMartProof writes Lively, Gaze and GazeUp itself and nothing here touches them
    float Gaze = 0, GazeUp = 0; // degrees the head turns on top of the clip
    void Look(const FVector* At, float Most, float Dt); // null looks ahead again
    const UAnimSequence* Arms = nullptr; // replaces the arms of whatever is playing
    float ArmsWeight = 0, ArmsAt = 0; // seconds into that clip
    const UAnimSequence* ArmsWere = nullptr; // the gesture before it, and how far the change from one to the other has come
    float ArmsWereAt = 0, ArmsMix = 1;
    struct FTouch { FName Bone; FVector Offset = FVector::ZeroVector; int32 Hand = 0; float Power = 0; } Touch; // fingertips on a spot of his own body; the offset is of the body at rest
    int32 Build = INDEX_NONE; // which of the measured bodies in Rules/Bodies.h: his arms do not go through it
    FName Head = TEXT("cabeca"); // the bone that follows Look
    bool bPaws = false; // only two arms in front of somebody's own eyes, see AMartRaccoon::Peer
    bool bLone = false; // no right arm on this copy: the fist with the torch is there instead
    deubicho::FPaws PawLife; // Rules/Paws.h: his wrists and every finger. Whoever moves him ticks it
    static FVector Neck() { return FVector(0, 4, 84); } // of the model: his own camera sits here, 18 cm over the shoulders and a hand in front of them, and what his paws do is counted from here
    // His own steps, over whatever clip is playing: Rules/Gait.h. Whoever moves him fills Legs every frame.
    deubicho::Gait::FGait Gait;
    deubicho::Gait::FIn Legs; // place, facing, speed and size are read here, where the picture is drawn
    int32 Who = 0; // which of the four ways of walking
    bool bWalk = false, bTorso = true; // bTorso: false leaves the clip from the waist up
    float Walking = 0, Torso = 0; // how much of it there is, eased
    float Rungs = -1; // cm up a ladder, below 0 on the floor
    float Lamp = 0; // the right paw holds the torch
    FVector LampAt = FVector::RightVector; // and points it there, in the space of the model
    static void Fist(const FVector& Wrist, const FVector& Index, const FVector& Little, FVector& Thumb, FVector& Along, FVector& Palm); // the axes of a closed right hand at rest
    static FTransform Held(const USkeletalMesh* Body, float Spin = 0); // where the torch lies, from the bone of the hand. Spin: degrees around the index finger
    struct FPush { bool bOn = false, bHangs = false; FVector At[2] = {FVector::ZeroVector, FVector::ZeroVector}; float Lean = 0, Off = 0, Heel = 0; } Push; // both wrists on the bar of a cart, in the space of the model: Rules/Trolley.h
    float Freeze = 0; // both bodies stop dead for an instant when a blow lands
protected:
    virtual void NativeUpdateAnimation(float Dt) override;
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
private:
    const deubicho::Gait::FIn& Place(const USkeletalMeshComponent& M, float Dt);
    static float End(const FLayer& L);
    int32 LastFoot = 0;
    bool bStepped = false;
    void Liven(float Dt);
    void Meet(); // learns what this model's bones can do, once per model
    const void* Known = nullptr;
    bool bEyed = false, bFurry = false, bPlaced = false;
    FQuat HeadRest = FQuat::Identity;
    deubicho::EFace Mien = deubicho::EFace::Neutro;
    FString Script; // what he is saying
    float TalkAge = 0, TalkLong = 1;
    void Dangle(float Step);
    FVector ChestAt = FVector::ZeroVector, ChestSpeed = FVector::ZeroVector, HangSpeed = FVector::ZeroVector;
    bool bHung = false;
    float MienPower = 1, Beat = 0, Heard = 0, Crest = 0, FlopSpeed = 0, WasYaw = 0;
    FVector WasAt = FVector::ZeroVector;
    deubicho::FDice Dice;
    deubicho::FBlink Blink;
    deubicho::FSight Sight;
    deubicho::FTail Side, Up;
    deubicho::FLips Shape;
    TWeakObjectPtr<UAudioComponent> Talk;
};

// Sprint travels with the predicted moves, so clients run without rubber-banding.
UCLASS()
class DEUBICHO_API UMartMovement : public UCharacterMovementComponent {
    GENERATED_BODY()
public:
    bool bRun = false, bClimb = false; // bClimb: both paws on a ladder of Dock::Planta::Links, up and down with the stick
    static constexpr float Rungs = 230; // cm a second
    virtual float GetMaxSpeed() const override;
    virtual void UpdateCharacterStateBeforeMovement(float DeltaSeconds) override;
    virtual void PhysCustom(float deltaTime, int32 Iterations) override;
    virtual bool CanAttemptJump() const override;
    virtual void UpdateFromCompressedFlags(uint8 Flags) override;
    virtual FNetworkPredictionData_Client* GetPredictionData_Client() const override;
private:
    float Pinned = 0; // seconds he has wanted to go and has not
    void Unstick();
};

UCLASS()
class DEUBICHO_API AMartRaccoon : public ACharacter {
    GENERATED_BODY()
public:
    static constexpr float Fringe = .2f; // the lens: the least that can be felt
    AMartRaccoon(const FObjectInitializer& Init);
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Why) override;
    virtual void Tick(float Dt) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    virtual void MoveBlockedBy(const FHitResult& Impact) override;

    bool IsRunning() const;
    float Pace() const;
    float OwnPace() const; // before the night has its say
    void Throw();
    void Lob(const FVector& Where); // a computer raccoon: up and over, to that spot
    void Drive(const FVector& Stick, bool bRun, bool bCrouch, float FovBase, bool bCalm, float Fear);
    UFUNCTION(NetMulticast, Reliable) void ShowOnce(uint8 Move); // 0 floor, 1 throw, 2 shelf, 3 his feet go from under him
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
    UFUNCTION(Server, Reliable) void ServerView(bool bLight, bool bTight);
    static void Tailor(class USkeletalMeshComponent* Body, int32 Hero, const AMartStage* From, TArray<TObjectPtr<UStaticMeshComponent>>* Out = nullptr); // hood, build and what he wears on his head
    void Look(bool bLight, bool bTight = false) { bLamp = bLight; bNarrow = bLight && bTight; ServerView(bLight, bNarrow); }
    bool Lights(const FVector& Where) const; // whether his beam is on that point
    bool FirstPerson() const; // a person's raccoon that is still in the game: always seen from inside his head
    // The camera of whoever looks through this raccoon, his player or a dead friend. Nothing else in a shift has a camera.
    void Peer(float Dt, float FovBase, bool bCalm, float Fear);
    void Stretch(const FVector& To, float Long = .6f, deubicho::EHold What = deubicho::EHold::Small); // the free paw goes out and closes on something: centimetres from the eyes, forward, right, up
    void Fidget(deubicho::EPaw What); // a mania, a gesture or the fright, for his own eyes and for everybody else's
    UFUNCTION(Server, Reliable) void ServerSign(uint8 Which); // 0 thumb up, 1 point, 2 wave, 3 hush, 4 three two one
    UFUNCTION(NetMulticast, Reliable) void ShowSign(uint8 Which);
    FVector Feet() const;
    FVector EyeAt() const { return Feet() + FVector(0, 0, EyeTall * (bIsCrouched ? .6f : 1.f)); }
    bool Rung(FVector& Low, FVector& High, FVector& Out) const; // the ladder of the cell he stands in, and where it lets go upstairs
    bool Climbing() const;
    void Climb(bool bOn); // his own player, or the server for the computer
    void Go(const FVector& Where, bool bRun = false); // computer raccoon: walk there
    void Struck(const FVector& From); // server: thrown back by a blow
    void Jolt(const FVector& From); // owner: the head snaps with it
    // Carts: hold the handle, or climb in and kick.
    UPROPERTY(Replicated) TObjectPtr<class AMartProp> Cart;
    UPROPERTY(Replicated) bool bRiding = false;
    UFUNCTION(Server, Reliable) void ServerCart(bool bRide);
    UFUNCTION(Server, Reliable) void ServerKick();
    AMartProp* CartNear() const;
    void LeaveCart();
    // Two can have the bar. The cart does the walking: his stick goes to the server, which moves the cart, and he goes where the bar goes.
    UFUNCTION(Server, Unreliable) void ServerPush(FVector_NetQuantizeNormal Way, uint8 How); // How: 1 running, 2 heels in
    bool Pushing() const;
    bool Urging(FVector& Way, uint8& How) const; // server: what he wants of it now
    float Kilos() const; // what he hangs on the bar besides himself
    void Haul(class AMartProp* C, float Seconds); // testing: takes the bar and pushes by himself for so long
    float Adrift = 0; // cm between him and his place at the bar: something is holding him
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
    bool bPulled = false, bWalk = false, bWasPulled = false;
    FName Pose;
    double PoseEnd = 0;
    FVector Toward = FVector::ZeroVector;
    float Iris = 1, EyeTall = 80, EyeNow = 0, Stride = 0, Grab = 0, NextThud = 0, Roll = 0, RollSpeed = 0, Nod = 0, NodSpeed = 0;
    FVector Head = FVector::ZeroVector, HeadSpeed = FVector::ZeroVector, Foot = FVector::ZeroVector, FootSpeed = FVector::ZeroVector; // the two ends of a body on a chain
    FRotator Aim = FRotator::ZeroRotator;
    FQuat Sway = FQuat::Identity;
    UPROPERTY() TObjectPtr<USpotLightComponent> Torch; // the hot middle
    UPROPERTY() TObjectPtr<USpotLightComponent> Spill; // and the weak edge around it
    UPROPERTY() TObjectPtr<USpotLightComponent> Kin; // the same beam as friends get it: pale fur a step away burns out long before the shop does
    void Channels();
    void Fill();
    double ChannelsAt = 0;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Paw; // the torch in his own hand. Everything of the fist hangs from it
    UPROPERTY() TObjectPtr<UStaticMeshComponent> FistMesh;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Thumb;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Knob;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> LensMesh;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> HeldLens; // and the lens of the one the others see
    UPROPERTY() TObjectPtr<UPointLightComponent> Leak; // what the head of the torch throws back on his fingers
    UPROPERTY() TObjectPtr<class UInstancedStaticMeshComponent> Dust; // solid specks with no light of their own: only the beam shows them
    TPimplPtr<deubicho::Grip> Hold;
    FRotator Wobble = FRotator::ZeroRotator, LookWas = FRotator::ZeroRotator;
    FVector LensAt = FVector::ZeroVector;
    float Glimmer = 1, Winded4 = 0;
    void Carry(float Dt, bool bCalm, float Fear, float Room, bool bAway, bool bFlat, const deubicho::FPawsOut& Life); // the fist, for his own eyes
    void Beside(deubicho::FPawsIn& In, const FVector& From, float Yaw, float Size) const; // the wall or the shelf his left paw can touch
    void Motes(bool bOn);
    void Trail(float Dt, bool bCalm); // the camera behind him
    FVector ShotAt = FVector::ZeroVector;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Held; // the torch everybody else sees in his hand
    UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Hands; // his own two arms, for his own eyes
    FVector EyeWas = FVector::ZeroVector, EyeSlip = FVector::ZeroVector, ReachTo = FVector::ZeroVector;
    double PeerAt = -9, ReachEnd = 0, NextBump = 0;
    float ReachLong = .6f, Spun = 0;
    deubicho::EHold ReachKind = deubicho::EHold::Small;
    double NextSign = 0;
    bool bTucked = false; // the torch is out of the picture for a moment, but its light has not moved
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Toy; // the torch while his bare paw plays with it
    float Squeeze = 0;
    int32 Dressed = -1;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Worn;
    double NextKick = 0;
    void Wheel(float Dt);
    void Hitch(class AMartProp* C, bool bRide);
    FVector Urge = FVector::ZeroVector;
    uint8 UrgeHow = 0;
    double UrgeAt = -9, HaulEnd = -9, NextPush = 0, Guilt = -9; // Guilt: until then he looks about to see who heard that
    float Lane = 0, Loose = 0; // cm from the middle of the bar; how long he has been held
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
    bool bWasFlat = false, bWasAir = false;
public:
    bool bSlid = false; // server: the puddle has already had him
private:
    float ShotYaw = 0, ShotLong = 0, Fell = 0, Weary = 0, Fright = 0, Trauma = 0, ShelfReady = 0, FearNow = 0, Still = 0, Rested = 0;
    double Relief = 0; // until then he looks like somebody who got away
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
    // The cart: Rules/Trolley.h. shortcut: what is aboard only weighs and falls, it is worth nothing at the dock; give it a value in HeistSession when groceries go by cart.
    UPROPERTY(ReplicatedUsing=OnRep_Goods) TArray<uint8> Goods; // products, the last one on top
    UPROPERTY(Replicated) uint8 Strain = 0; // how hard they push, 0 to 255
    UPROPERTY(Replicated) bool bHeel = false; // somebody has his heels in the floor
    void Fill(int32 Many);
    FVector Bar(float X) const; // that far to the left of the middle of the bar
    FVector Stand(float X) const; // and where the feet behind it go
private:
    UPROPERTY() TObjectPtr<UBoxComponent> Box;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Look;
    double Quiet = 0, Hush = 0, ShelfReady = 0, NextShove = 0;
    deubicho::Trolley::FTrolley Weight;
    deubicho::Trolley::FSway Sway;
    float Turned = 0, Loaded = -1, Caster = 0; // radians the wheels have turned
    bool bSpilt = false; // fell out of a cart: it does not hop back in
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Aboard;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Tyres; // they hide the four that are part of the model
    UFUNCTION() void OnRep_Goods();
    void Rock(float Dt);
    void Roll(float Dt);
    void Crash(float Lost);
    UPROPERTY() TObjectPtr<class UAudioComponent> Rattle;
    UFUNCTION() void OnRep_Kind();
    UFUNCTION() void OnKick(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, int32 Body, bool bSweep, const FHitResult& Hit);
    UFUNCTION() void OnBump(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
    UFUNCTION(NetMulticast, Unreliable) void Bang(FVector_NetQuantize Where, float Loud);
};
