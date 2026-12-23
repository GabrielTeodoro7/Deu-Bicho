#include "MartRaccoon.h"
#include "HappyMartState.h"
#include "MartPlay.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"
#include "Net/VoiceConfig.h"
#include "Sound/SoundBase.h"

using FMart = deubicho::HappyMart;
using EStatus = ECrewStatus;
static bool Down(int32 S) { return S == int32(EStatus::Downed) || S == int32(EStatus::Bleeding); }
static bool Upright(int32 S) { return S == int32(EStatus::Healthy) || S == int32(EStatus::Wounded) || S == int32(EStatus::Recovered); }

// ---------------------------------------------------------------- animation
struct FMartAnimProxy : public FAnimInstanceProxy {
    explicit FMartAnimProxy(UAnimInstance* Owner) : FAnimInstanceProxy(Owner) {}
    TArray<UMartAnim::FLayer> Layers;
    float Tail = 0, Mouth = 0, ArmsWeight = 0;
    const UAnimSequence* Arms = nullptr;
    // Bends a bone around an axis of the whole body, whatever the bone's own axes are.
    static void Bend(FPoseContext& Out, FCSPose<FCompactPose>& World, FName Name, const FVector& Axis, float Degrees) {
        const FBoneContainer& Container = Out.Pose.GetBoneContainer();
        const int32 Index = Container.GetPoseBoneIndexForBoneName(Name);
        if (Index == INDEX_NONE) return;
        const FCompactPoseBoneIndex B = Container.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
        if (B.GetInt() == INDEX_NONE) return;
        const FQuat Q = World.GetComponentSpaceTransform(B).GetRotation();
        Out.Pose[B].SetRotation(Out.Pose[B].GetRotation() * (Q.Inverse() * FQuat(Axis, FMath::DegreesToRadians(Degrees)) * Q));
    }
    virtual void PreUpdate(UAnimInstance* Owner, float Dt) override {
        FAnimInstanceProxy::PreUpdate(Owner, Dt);
        const auto* A = CastChecked<UMartAnim>(Owner);
        Layers = A->Layers;
        Tail = A->Tail;
        Mouth = A->Mouth;
        Arms = A->Arms;
        ArmsWeight = A->ArmsWeight;
    }
    virtual bool Evaluate(FPoseContext& Out) override {
        Out.ResetToRefPose();
        for (int32 i = 0; i < Layers.Num(); ++i) {
            const auto& L = Layers[i];
            FPoseContext Next(Out);
            Next.ResetToRefPose();
            FAnimationPoseData Data(Next);
            L.Clip->GetAnimationPose(Data, FAnimExtractContext(double(L.Time), false));
            const float W = i ? FMath::SmoothStep(0.f, 1.f, L.Weight) : 1.f;
            for (const FCompactPoseBoneIndex B : Out.Pose.ForEachBoneIndex()) Out.Pose[B].BlendWith(Next.Pose[B], W);
        }
        if (Arms && ArmsWeight > .01f) {
            FPoseContext Held(Out);
            Held.ResetToRefPose();
            FAnimationPoseData Data(Held);
            Arms->GetAnimationPose(Data, FAnimExtractContext(0., false));
            const FBoneContainer& Container = Out.Pose.GetBoneContainer();
            for (const FCompactPoseBoneIndex B : Out.Pose.ForEachBoneIndex()) {
                const FString Name = Container.GetReferenceSkeleton().GetBoneName(Container.MakeMeshPoseIndex(B).GetInt()).ToString();
                if (Name.StartsWith(TEXT("braco")) || Name.StartsWith(TEXT("antebraco")) || Name.StartsWith(TEXT("mao"))) Out.Pose[B].BlendWith(Held.Pose[B], ArmsWeight);
            }
        }
        if (FMath::Abs(Tail) > .1f || Mouth > .01f) {
            FCSPose<FCompactPose> World;
            World.InitPose(Out.Pose);
            for (const TCHAR* Name : {TEXT("rabo1"), TEXT("rabo2"), TEXT("rabo3"), TEXT("rabo4")}) Bend(Out, World, Name, FVector::UpVector, Tail);
            Bend(Out, World, TEXT("queixo"), FVector::ForwardVector, -26 * Mouth); // the model looks along +Y
        }
        return true;
    }
};

FAnimInstanceProxy* UMartAnim::CreateAnimInstanceProxy() { return new FMartAnimProxy(this); }
float UMartAnim::End(const FLayer& L) { return L.Clip ? float(L.Clip->GetPlayLength()) : 0; }

void UMartAnim::Loop(const UAnimSequence* Clip, float Rate, float Blend, bool bGait) {
    if (!Clip) return;
    if (Playing(Clip) && Layers.Last().bLoop) { Layers.Last().Rate = Rate; return; }
    FLayer L{Clip, 0, Layers.Num() ? 0.f : 1.f, Rate, Blend, true, bGait};
    if (bGait && Layers.Num() && Layers.Last().bGait) L.Time = Layers.Last().Time / End(Layers.Last()) * End(L);
    Layers.Add(L);
    if (Layers.Num() > 5) Layers.RemoveAt(0);
}

void UMartAnim::Once(const UAnimSequence* Clip, float Rate, float Blend) {
    if (!Clip) return;
    Layers.Add(FLayer{Clip, 0, Layers.Num() ? 0.f : 1.f, Rate, Blend, false, false});
    if (Layers.Num() > 5) Layers.RemoveAt(0);
}

void UMartAnim::NativeUpdateAnimation(float Dt) {
    Super::NativeUpdateAnimation(Dt);
    int32 Solid = 0;
    for (int32 i = 0; i < Layers.Num(); ++i) {
        auto& L = Layers[i];
        const float Length = End(L);
        L.Time = L.bLoop && Length > 0 ? FMath::Fmod(L.Time + Dt * L.Rate, Length) : FMath::Min(L.Time + Dt * L.Rate, Length);
        L.Weight = FMath::Min(1.f, L.Weight + Dt / FMath::Max(L.Blend, .01f));
        if (L.Weight >= 1) Solid = i;
    }
    if (Solid) Layers.RemoveAt(0, Solid);
}

bool UMartAnim::Footfall() {
    if (!Layers.Num() || !Layers.Last().bGait) return false;
    const int32 Foot = Layers.Last().Time < End(Layers.Last()) * .5f ? 0 : 1;
    return Foot != LastFoot && (LastFoot = Foot, true);
}

// ---------------------------------------------------------------- movement
class FMartSavedMove : public FSavedMove_Character {
public:
    bool bRun = false;
    virtual void Clear() override { FSavedMove_Character::Clear(); bRun = false; }
    virtual uint8 GetCompressedFlags() const override { return FSavedMove_Character::GetCompressedFlags() | (bRun ? FLAG_Custom_0 : 0); }
    virtual bool CanCombineWith(const FSavedMovePtr& Next, ACharacter* C, float MaxDelta) const override {
        return bRun == static_cast<const FMartSavedMove*>(Next.Get())->bRun && FSavedMove_Character::CanCombineWith(Next, C, MaxDelta);
    }
    virtual void SetMoveFor(ACharacter* C, float Dt, FVector const& Accel, FNetworkPredictionData_Client_Character& Data) override {
        FSavedMove_Character::SetMoveFor(C, Dt, Accel, Data);
        bRun = CastChecked<UMartMovement>(C->GetCharacterMovement())->bRun;
    }
    virtual void PrepMoveFor(ACharacter* C) override {
        FSavedMove_Character::PrepMoveFor(C);
        CastChecked<UMartMovement>(C->GetCharacterMovement())->bRun = bRun;
    }
};
class FMartPrediction : public FNetworkPredictionData_Client_Character {
public:
    explicit FMartPrediction(const UCharacterMovementComponent& M) : FNetworkPredictionData_Client_Character(M) {}
    virtual FSavedMovePtr AllocateNewMove() override { return FSavedMovePtr(new FMartSavedMove()); }
};
FNetworkPredictionData_Client* UMartMovement::GetPredictionData_Client() const {
    if (!ClientPredictionData) const_cast<UMartMovement*>(this)->ClientPredictionData = new FMartPrediction(*this);
    return ClientPredictionData;
}
void UMartMovement::UpdateFromCompressedFlags(uint8 Flags) {
    Super::UpdateFromCompressedFlags(Flags);
    bRun = (Flags & FSavedMove_Character::FLAG_Custom_0) != 0;
}
float UMartMovement::GetMaxSpeed() const {
    const auto* R = Cast<AMartRaccoon>(CharacterOwner);
    return R && MovementMode != MOVE_None ? R->Pace() : Super::GetMaxSpeed();
}
bool UMartMovement::CanAttemptJump() const {
    const auto* R = Cast<AMartRaccoon>(CharacterOwner);
    return R && R->Pace() > FMart::CrawlPace + 45 && Super::CanAttemptJump();
}

// ---------------------------------------------------------------- pawn
AMartRaccoon::AMartRaccoon(const FObjectInitializer& Init) : Super(Init.SetDefaultSubobjectClass<UMartMovement>(ACharacter::CharacterMovementComponentName)) {
    PrimaryActorTick.bCanEverTick = true;
    bUseControllerRotationYaw = false;
    GetCapsuleComponent()->InitCapsuleSize(22, 46);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); // friends never block a corridor
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
    GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetMesh()->SetRelativeLocationAndRotation(FVector(0, 0, -46), FRotator(0, -90, 0)); // the model faces +Y
    GetMesh()->SetRelativeScale3D(FVector(.85));
    GetMesh()->SetAnimInstanceClass(UMartAnim::StaticClass());
    auto* M = GetCharacterMovement();
    M->bOrientRotationToMovement = true;
    M->RotationRate = FRotator(0, 620, 0);
    M->MaxAcceleration = 1150;
    M->BrakingDecelerationWalking = 950;
    M->GroundFriction = 5;
    M->bUseSeparateBrakingFriction = true;
    M->BrakingFriction = 1.2f; // a short skid when he stops from a sprint
    M->JumpZVelocity = 350;
    M->AirControl = .35f;
    M->MaxStepHeight = 16;
    M->GetNavAgentPropertiesRef().bCanCrouch = true;
    M->SetCrouchedHalfHeight(33);
    M->bCanWalkOffLedgesWhenCrouching = true;
    M->InitialPushForceFactor = 90;
    M->PushForceFactor = 16000;
    Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
    Arm->SetupAttachment(GetCapsuleComponent());
    Arm->bUsePawnControlRotation = true;
    Arm->TargetArmLength = 235;
    Arm->SetRelativeLocation(FVector(0, 0, 32));
    Arm->SocketOffset = FVector(0, 34, 16);
    Arm->ProbeSize = 10;
    Arm->bEnableCameraLag = true;
    Arm->CameraLagSpeed = 11;
    Arm->CameraLagMaxDistance = 60;
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    Camera->SetupAttachment(Arm);
    Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow")); // keeps the hero readable in the dark
    Glow->SetupAttachment(Arm, USpringArmComponent::SocketName);
    Glow->SetIntensity(260);
    Glow->SetAttenuationRadius(520);
    Glow->SetLightColor(FLinearColor(.75f, .85f, 1));
    Glow->SetCastShadows(false);
    Glow->SetSpecularScale(.1f);
    Glow->SetVisibility(false);
}

void AMartRaccoon::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AMartRaccoon, Slot);
    DOREPLIFETIME_CONDITION(AMartRaccoon, Voice, COND_SkipOwner);
}

void AMartRaccoon::BeginPlay() {
    Super::BeginPlay();
    Stage = AMartStage::Find(GetWorld());
    if (!Stage) return;
    GetMesh()->SetSkeletalMesh(Stage->Raccoon);
    GetMesh()->SetAnimInstanceClass(UMartAnim::StaticClass());
    if (Stage->Skin) for (int32 i = 0; i < GetMesh()->GetNumMaterials(); ++i) GetMesh()->SetMaterial(i, Stage->Skin);
}

const FMartMemberView* AMartRaccoon::Self() const {
    const auto* State = GetWorld() ? GetWorld()->GetGameState<AHappyMartState>() : nullptr;
    return State && State->View.Crew.IsValidIndex(Slot) ? &State->View.Crew[Slot] : nullptr;
}

float AMartRaccoon::Pace() const {
    const auto* Me = Self();
    if (!Me) return 0;
    if (Down(Me->Status)) return FMart::CrawlPace;
    if (!Upright(Me->Status)) return 0;
    const auto& V = GetWorld()->GetGameState<AHappyMartState>()->View;
    for (const auto& M : V.Crew) if (M.Carrier == Slot) return FMart::CarryPace;
    if (bIsCrouched) return FMart::Pace(EStealthMove::Crouch);
    for (const auto& L : V.Loot) if (L.bHeavy && L.Owner == Slot && !L.bDelivered) return FMart::Pace(EStealthMove::Walk);
    const bool bRun = CastChecked<UMartMovement>(GetCharacterMovement())->bRun && !Me->bWinded;
    return FMart::Pace(bRun ? EStealthMove::Run : EStealthMove::Walk) * FMart::Burden(Me->PackValue);
}

bool AMartRaccoon::Dragged() const {
    const auto* Me = Self();
    return Me && Me->Status == int32(EStatus::Captured) && Me->Cell != GetWorld()->GetGameState<AHappyMartState>()->View.Cage;
}

bool AMartRaccoon::IsRunning() const {
    return !bIsCrouched && CastChecked<UMartMovement>(GetCharacterMovement())->bRun && GetVelocity().Size2D() > 200;
}

// Local player only.
void AMartRaccoon::Drive(const FVector& Stick, bool bRun, bool bCrouch, float FovBase, bool bCalm, float Fear) {
    CastChecked<UMartMovement>(GetCharacterMovement())->bRun = bRun && !bCrouch;
    if (bCrouch != bIsCrouched) { if (bCrouch) Crouch(); else UnCrouch(); }
    if (!Stick.IsNearlyZero()) AddMovementInput(Stick.GetSafeNormal());
    FearNow = Fear;
    const float Dt = GetWorld()->GetDeltaSeconds(), Rush = IsRunning() ? 1 : 0;
    Trauma = FMath::Max(0.f, Trauma - Dt * 1.6f);
    const float T = GetWorld()->GetTimeSeconds(), S = bCalm ? 0 : Trauma * Trauma;
    Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, FovBase + (bCalm ? 0 : Rush * 7), Dt, 4));
    Camera->SetRelativeRotation(FRotator(3 * S * FMath::PerlinNoise1D(T * 17), 3 * S * FMath::PerlinNoise1D(T * 19 + 40), 4 * S * FMath::PerlinNoise1D(T * 15 + 80)));
    Arm->TargetArmLength = FMath::FInterpTo(Arm->TargetArmLength, bIsCrouched ? 165 : 235 + Rush * 30 - Fear * 25, Dt, 3.5f);
    Glow->SetVisibility(true);
    // Squeezed against a wall the camera would sit inside his head.
    GetMesh()->SetOwnerNoSee(FVector::Dist(Camera->GetComponentLocation(), Arm->GetComponentLocation()) < 58);
}


void AMartRaccoon::ShowOnce_Implementation(uint8 Move) {
    auto* A = Cast<UMartAnim>(GetMesh()->GetAnimInstance());
    if (A && Stage) A->Once(Stage->Clip(Move == 2 ? TEXT("PegarPrateleira") : TEXT("Pegar")), Move == 1 ? 2.2f : 1.4f);
}

void AMartRaccoon::Throw() {
    const FRotator Aim(FMath::ClampAngle(GetControlRotation().Pitch + 14., -20., 50.), GetControlRotation().Yaw, 0);
    AMartProp::Spawn(GetWorld(), FMath::RandRange(0, 15), FTransform(Aim, GetActorLocation() + FVector(0, 0, 34) + Aim.Vector() * 38), Aim.Vector() * 950 + GetVelocity() * .5f);
    ShowOnce(1);
}

// Sprinting into a shelf brings some of it down, and he hears it.
void AMartRaccoon::MoveBlockedBy(const FHitResult& Impact) {
    Super::MoveBlockedBy(Impact);
    if (!HasAuthority() || !Impact.Component.IsValid() || !Impact.Component->ComponentHasTag(TEXT("Shelf"))) return;
    const float Now = GetWorld()->GetTimeSeconds();
    if (Now < ShelfReady || !IsRunning() || (GetVelocity().GetSafeNormal2D() | Impact.ImpactNormal) > -.75f) return;
    ShelfReady = Now + 2.5f;
    const FVector Out = Impact.ImpactNormal, Side = FVector::CrossProduct(Out, FVector::UpVector);
    for (int32 i = 0; i < 6; ++i)
        AMartProp::Spawn(GetWorld(), FMath::RandRange(0, 15), FTransform(FRotator(FMath::FRandRange(-40.f, 40.f), FMath::FRandRange(0.f, 360.f), 0),
            Impact.ImpactPoint + Out * 14 + Side * FMath::FRandRange(-70.f, 70.f) + FVector(0, 0, FMath::FRandRange(20.f, 110.f))), Out * FMath::FRandRange(60.f, 190.f) + FVector(0, 0, 60));
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>()) {
        State->Clatter(GetActorLocation());
        State->Spill(GetActorLocation());
    }
}

void AMartRaccoon::Tick(float Dt) {
    Super::Tick(Dt);
    if (!Stage) return;
    if (Dragged()) SetActorLocationAndRotation(Stage->Trail() + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2), FRotator(0, Stage->GuardFacing() + 180, 0));
    if (!Talker && !IsLocallyControlled() && GetPlayerState() && GetNetMode() != NM_DedicatedServer && GetNetMode() != NM_Standalone) {
        Talker = UVOIPTalker::CreateTalkerForPlayer(GetPlayerState()); // their voice comes from their mouth and fades with distance
        if (Talker) { Talker->Settings.ComponentToAttachTo = GetMesh(); Talker->Settings.AttenuationSettings = Stage->GetNear(); }
    }
    if (!IsHidden()) Animate(Dt);
}

void AMartRaccoon::Animate(float Dt) {
    auto* A = Cast<UMartAnim>(GetMesh()->GetAnimInstance());
    if (!A) return;
    const auto Clip = [this](const TCHAR* Name) { return Stage->Clip(Name); };
    const auto* Me = Self();
    const int32 Status = Me ? Me->Status : 0;
    const float Speed = GetVelocity().Size2D();
    const bool bPulled = Dragged(), bFlat = Down(Status) || Status == int32(EStatus::Carried) || bPulled;
    if (Status != LastStatus || bFlat != bWasFlat) {
        if (bFlat && !bWasFlat) A->Once(Clip(TEXT("Cair")), bPulled ? 2.f : 1.1f);
        else if (!bFlat && bWasFlat) A->Once(Clip(TEXT("Levantar")), 1, .25f);
        else if (Status == int32(EStatus::Wounded)) A->Once(Clip(TEXT("Apanhar")), 1, .06f);
        LastStatus = Status;
        bWasFlat = bFlat;
    }
    const bool bHeld = A->Busy() && !(Speed > 60 && (A->Playing(Clip(TEXT("Pegar"))) || A->Playing(Clip(TEXT("PegarPrateleira"))) || A->Playing(Clip(TEXT("Cocar")))));
    if (!bHeld) {
        const bool bHurt = Status == int32(EStatus::Wounded) || Status == int32(EStatus::Recovered);
        if (bPulled) A->Loop(Clip(TEXT("Rastejar")), 2.3f, .2f); // clawing at the floor
        else if (bFlat) A->Loop(Clip(Speed > 10 ? TEXT("Rastejar") : TEXT("Caido")), Speed > 10 ? Speed / FMart::CrawlPace : 1, .25f);
        else if (GetCharacterMovement()->IsFalling()) A->Loop(Clip(TEXT("Ar")), 1, .12f);
        else if (bIsCrouched) Speed > 12 ? A->Loop(Clip(TEXT("Furtivo")), FMath::Max(.5f, Speed / 80), .22f, true) : A->Loop(Clip(TEXT("FurtivoParado")), 1, .25f);
        else if (Speed > 200) A->Loop(Clip(TEXT("Correr")), Speed / 340, .18f, true);
        else if (Speed > 12) A->Loop(Clip(bHurt ? TEXT("Mancar") : TEXT("Andar")), FMath::Clamp(Speed / (bHurt ? 125 : 150), .45f, 1.5f), .2f, true);
        else if (Me && Me->bWinded) A->Loop(Clip(TEXT("Ofegar")), 1, .35f);
        else if (Stage->Dread(GetActorLocation()) > .45f) A->Loop(Clip(TEXT("Tremer")), 1, .4f);
        else A->Loop(Clip(TEXT("Parado")), 1, .25f);
        Still = Speed < 12 && A->Playing(Clip(TEXT("Parado"))) ? Still + Dt : 0;
        if (Still > 6) { A->Once(Clip(TEXT("Cocar")), 1, .3f); Still = FMath::FRandRange(-5.f, 0.f); }
    }
    if (A->Footfall()) Stage->Sound(Stage->Step, GetActorLocation(), bIsCrouched ? .08f : Speed > 235 ? .75f : .3f, FMath::FRandRange(.88f, 1.12f));
    const auto& V = GetWorld()->GetGameState<AHappyMartState>()->View;
    const bool bArmful = !bFlat && V.Loot.ContainsByPredicate([this](const FMartLootView& L) { return L.bHeavy && L.Owner == Slot && !L.bDelivered; });
    A->Arms = Clip(TEXT("Segurar"));
    A->ArmsWeight = FMath::FInterpTo(A->ArmsWeight, bArmful ? 1.f : 0.f, Dt, 9);
    A->Mouth = FMath::FInterpTo(A->Mouth, FMath::Max(Voice / 255.f, bPulled ? .6f + .4f * FMath::Sin(GetWorld()->GetTimeSeconds() * 11) : 0.f), Dt, 22);
    // Weight: he leans into turns, the tail lags behind them.
    const float Yaw = GetActorRotation().Yaw, Turn = FMath::FindDeltaAngleDegrees(LastYaw, Yaw) / FMath::Max(Dt, .001f);
    LastYaw = Yaw;
    Lean = FMath::FInterpTo(Lean, bFlat ? 0 : FMath::Clamp(Turn * Speed / 9000, -13.f, 13.f), Dt, 7);
    TailSpeed += (-A->Tail * 90 - TailSpeed * 9 - FMath::Clamp(Turn, -500.f, 500.f) * 3.2f) * FMath::Min(Dt, .03f);
    A->Tail = FMath::Clamp(A->Tail + TailSpeed * FMath::Min(Dt, .03f), -24.f, 24.f);
    GetMesh()->SetRelativeRotation(FRotator(-Lean, -90, 0)); // the model faces +Y, so pitch is its side lean
}

// ---------------------------------------------------------------- props
AMartProp::AMartProp() {
    bReplicates = true;
    bAlwaysRelevant = true;
    SetReplicateMovement(true);
    SetNetUpdateFrequency(20);
    Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Box"));
    RootComponent = Box;
    Box->SetCollisionProfileName(TEXT("PhysicsActor"));
    Box->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
    Box->SetNotifyRigidBodyCollision(true);
    Look = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Look"));
    Look->SetupAttachment(Box);
    Look->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void AMartProp::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME_CONDITION(AMartProp, Kind, COND_InitialOnly);
}

AMartProp* AMartProp::Spawn(UWorld* World, int32 What, const FTransform& At, const FVector& Velocity) {
    auto* P = World->SpawnActorDeferred<AMartProp>(StaticClass(), At, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    P->Kind = What;
    P->FinishSpawning(At);
    if (What >= 0) P->SetLifeSpan(75); // shortcut: loose groceries vanish, pool them if a shift ever needs hundreds
    if (!Velocity.IsZero()) {
        P->Box->SetPhysicsLinearVelocity(Velocity);
        P->Box->SetPhysicsAngularVelocityInDegrees(FMath::VRand() * 260);
    }
    return P;
}

void AMartProp::BeginPlay() {
    Super::BeginPlay();
    OnRep_Kind();
    if (HasAuthority()) Box->OnComponentHit.AddDynamic(this, &AMartProp::OnBump);
}

void AMartProp::OnRep_Kind() {
    const auto* Stage = AMartStage::Find(GetWorld());
    if (!Stage || Kind < Carton || (Kind >= 0 && Stage->Food.IsEmpty())) return;
    UStaticMesh* Mesh = Kind == Cart ? Stage->Cart.Get() : Kind == Carton ? Stage->Carton.Get() : Stage->Food[Kind % Stage->Food.Num()].Get();
    if (!Mesh) return;
    const float Scale = Kind >= 0 ? 1.9f : 1;
    const FBoxSphereBounds B = Mesh->GetBounds();
    Look->SetStaticMesh(Mesh);
    Look->SetRelativeScale3D(FVector(Scale));
    Look->SetRelativeLocation(-B.Origin * Scale);
    Box->SetBoxExtent(B.BoxExtent * Scale);
    Box->SetSimulatePhysics(true);
    Box->SetMassOverrideInKg(NAME_None, Kind == Cart ? 24 : Kind == Carton ? 6 : .8f);
    Box->SetLinearDamping(Kind == Cart ? .5f : .15f);
    Box->SetAngularDamping(Kind == Cart ? 1.2f : .4f);
    if (Kind == Cart) Box->SetCenterOfMass(FVector(0, 0, -B.BoxExtent.Z * .55f)); // rolls before it tips
}

void AMartProp::OnBump(UPrimitiveComponent*, AActor*, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit) {
    const double Now = GetWorld()->GetTimeSeconds();
    const float Speed = Push.Size() / FMath::Max(1.f, Box->GetMass()); // change of speed in this contact
    auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (!State) return;
    if (Kind == Cart && Theirs && Theirs->ComponentHasTag(TEXT("Fiscal")) && Box->GetPhysicsLinearVelocity().Size() > 190) State->Trip();
    if (Now < Quiet || Speed < 130 || GetGameTimeSinceCreation() < .1f || Now < 4) return;
    Quiet = Now + .5;
    State->Clatter(GetActorLocation());
    Bang(Hit.ImpactPoint, FMath::Clamp(Speed / 600, .2f, 1.f));
}

void AMartProp::Bang_Implementation(FVector_NetQuantize Where, float Loud) {
    if (auto* Stage = AMartStage::Find(GetWorld())) Stage->Sound(Kind == Carton ? Stage->Thud : Stage->Clang, Where, Loud, Kind == Cart ? .8f : FMath::FRandRange(1.1f, 1.5f));
}
