#include "MartPlay.h"
#include "HappyMartState.h"
#include "MartRaccoon.h"
#include "MartFilm.h"
#include "MartProof.h"
#include "MartYard.h"
#include "Rules/Script.h"
#include "Rules/Voices.h"
#include "Rules/Mode.h"
#include "Rules/Director.h"
#include "Rules/Shifts.h"
#include "HAL/IConsoleManager.h"
#include "Camera/CameraActor.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/CameraComponent.h"
#include "CanvasItem.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Components/LocalFogVolumeComponent.h"
#include "Materials/MaterialParameterCollection.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "UObject/ConstructorHelpers.h"
#include "Engine/Canvas.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/Engine.h"
#include "Engine/ObjectLibrary.h"
#include "AssetRegistry/AssetData.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "MediaTexture.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "EngineUtils.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "AudioDevice.h"
#include "GameFramework/GameUserSettings.h"
#include "SocketSubsystem.h"
#include "IPAddress.h"
#include "VoiceModule.h"
#include "Interfaces/VoiceCapture.h"
#include "Sound/SoundWaveProcedural.h"
#include "Styling/CoreStyle.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/SlateRenderer.h"
#include "Widgets/SWindow.h"
#include "TimerManager.h"

using FMart = deubicho::HappyMart;
static bool Fallen(int32 Status) { return Status == int32(ECrewStatus::Downed) || Status == int32(ECrewStatus::Bleeding); }
static bool Claimable(const FMartMemberView& M, int32 Cage) { return M.bConnected && (M.Status == int32(ECrewStatus::Dead) || (M.Status == int32(ECrewStatus::Captured) && M.Cell == Cage)); } // at Achados e Perdidos
static bool Gone(int32 Status) { return Status == int32(ECrewStatus::Dead) || Status == int32(ECrewStatus::Extracted); }
static AMartRaccoon* Body(const UWorld* World, int32 Slot) {
    for (TActorIterator<AMartRaccoon> It(World); It; ++It) if (It->Slot == Slot) return *It;
    return nullptr;
}

AMartStage* AMartStage::Find(const UWorld* In) {
    for (TActorIterator<AMartStage> It(In); It; ++It) return *It;
    return nullptr;
}

const UAnimSequence* AMartStage::Clip(const FName& Name) const {
    const int32 i = ClipNames.IndexOfByKey(Name);
    return Clips.IsValidIndex(i) ? Clips[i].Get() : nullptr;
}

void AMartStage::Sound(USoundBase* What, const FVector& Where, float Volume, float Pitch) const {
    if (What) UGameplayStatics::PlaySoundAtLocation(this, What, Where, Volume, Pitch, 0, Near);
}

USoundBase* AMartStage::Noise(const TCHAR* Name, int32 Variants) const {
    const int32 i = NoiseNames.IndexOfByKey(Variants ? FName(*FString::Printf(TEXT("%s%d"), Name, FMath::RandRange(1, Variants))) : FName(Name));
    return Noises.IsValidIndex(i) ? Noises[i].Get() : nullptr;
}
void AMartStage::Hear2D(const TCHAR* Name, int32 Variants, float Volume) const {
    if (USoundBase* S = Noise(Name, Variants)) UGameplayStatics::PlaySound2D(this, S, Volume);
}

USoundBase* AMartStage::Spoken(int32 Who, const FString& Said) const {
    for (const auto& T : deubicho::Takes) if (T.who == Who && Said.Equals(UTF8_TO_TCHAR(T.text))) return Noise(UTF8_TO_TCHAR(T.sound));
    return nullptr;
}

// The store's own voice: hum, tension, far away noises that mean nothing, and announcements that sometimes lie.
void AMartStage::Mix(const AHappyMartState& State, float Dt) {
    const auto& V = State.View;
    const float Now = GetWorld()->GetTimeSeconds();
    if (V.bPowered != bLit) { bLit = V.bPowered; (bLit ? LitAt : DarkSince) = Now; Hear2D(bLit ? TEXT("LuzVolta") : TEXT("LuzCai"), 0, .8f); }
    const bool bHush = Now < Mute;
    if (Hum) Hum->SetVolumeMultiplier(bLit && !bHush ? .16f : .01f);
    if (Gloom) Gloom->SetVolumeMultiplier(FMath::FInterpTo(Gloom->VolumeMultiplier, bLit || bHush ? .01f : .8f, Dt, bLit || bHush ? 4 : .7f));
    const float Scared = FMath::Max(Fear, V.Alert == int32(EFiscalState::Chase) ? 1.f : V.Alert ? .5f : 0.f);
    const float Level[] = {FMath::Clamp(.12f + Scared, 0.f, .6f), FMath::Clamp(Scared * 1.2f - .35f, .01f, .55f), FMath::Clamp(Scared * 1.6f - 1, .01f, .5f)};
    for (int32 i = 0; i < 3; ++i) if (Beds[i]) Beds[i]->SetVolumeMultiplier(FMath::FInterpTo(Beds[i]->VolumeMultiplier, bHush ? .01f : Level[i], Dt, bHush ? 5 : .9f));
    const APlayerController* PC = GetWorld()->GetFirstPlayerController();
    // False alarms. Only when nothing is happening, never on a rhythm.
    if (Now > NextFar && PC && PC->GetPawn()) {
        const APawn* Me = PC->GetPawn();
        NextFar = Now + (bLit ? FMath::FRandRange(22.f, 70.f) : FMath::FRandRange(7.f, 24.f)); // the dark is never quiet
        if (!bLit && V.Alert == 0 && Fear < .45f && Now > DarkSince + 3 && FMath::FRand() < .75f) {
            struct FNoise { const TCHAR* Name; int32 Variants; float Nearest, Farthest, Volume; };
            static const FNoise All[] = {{TEXT("EscuroPasso"), 3, 450, 900, .9f}, {TEXT("EscuroUnha"), 2, 500, 1000, .8f}, {TEXT("EscuroLata"), 2, 400, 1100, .8f}, {TEXT("EscuroBatida"), 2, 500, 1200, .9f}, {TEXT("EscuroPorta"), 2, 900, 1700, 1}, {TEXT("EscuroRiso"), 2, 500, 1100, .6f}, {TEXT("EscuroRespira"), 2, 60, 110, .45f}, {TEXT("EscuroSussurro"), 3, 80, 260, .4f}};
            const int32 Bold = Now - DarkSince > 40 ? 8 : 6; // it only comes close to those who stay in the dark
            int32 Which = FMath::RandRange(0, Bold - 1);
            if (Which == LastFar) Which = (Which + 1) % Bold;
            LastFar = Which;
            const FNoise& N = All[Which];
            const FVector Behind = FRotator(0, PC->GetControlRotation().Yaw + 180 + FMath::FRandRange(-75.f, 75.f), 0).Vector(); // never where the torch points
            Hear(N.Name, N.Variants, Me->GetActorLocation() + Behind * FMath::FRandRange(N.Nearest, N.Farthest), N.Volume, FMath::FRandRange(.92f, 1.05f));
        } else if (V.Alert == 0 && Fear < .3f) {
            const bool bWhisper = FMath::FRand() < .12f;
            const FVector Off = FMath::VRand().GetSafeNormal2D() * (bWhisper ? 60 : FMath::FRandRange(700.f, 1500.f));
            if (bWhisper) Hear(TEXT("Longe8"), 0, PC->GetPawn()->GetActorLocation() + Off, .35f);
            else Hear(TEXT("Longe"), 7, PC->GetPawn()->GetActorLocation() + Off, 1, FMath::FRandRange(.9f, 1.06f));
        }
    }
    // Same line for everyone, worked out from the clock instead of sent.
    AdAge += Dt;
    const int32 Next = FMath::FloorToInt(V.Hour * 1.7f);
    if (Next == Slot) return;
    const bool bFirst = Slot < 0;
    Slot = Next;
    Ad = nullptr;
    Radio = nullptr;
    if (bFirst || V.Call || V.Outcome) return;
    const uint32 Roll = GetTypeHash(V.Night * 977 + Slot * 131);
    AdAge = 0;
    if (V.Night >= 3 && Slot % 3 == 1) { Radio = &deubicho::DomRadio[Roll % UE_ARRAY_COUNT(deubicho::DomRadio)]; Hear2D(TEXT("LanternaClique"), 0, .7f); return; }
    const int32 Most = FMath::Clamp(FMath::FloorToInt((V.Hour - 23) / 1.6f) + (V.Night > 3 ? 1 : 0), 0, 3);
    TArray<int32> Fit;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(deubicho::Loudspeaker)); ++i) if (deubicho::Loudspeaker[i].weight == Most) Fit.Add(i);
    Ad = &deubicho::Loudspeaker[Fit[Roll % Fit.Num()]];
    if (Most < 2) UGameplayStatics::PlaySound2D(this, Chime, .5f); else Hear2D(TEXT("ChamadaErrada"), 0, .5f);
}

AMartStage::AMartStage() {
    PrimaryActorTick.bCanEverTick = true;
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    Camera->SetupAttachment(RootComponent);
    Camera->FieldOfView = 62;
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Quad(TEXT("/Engine/BasicShapes/Plane.Plane")); // named here so a packed game carries them
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Glass4(TEXT("/Engine/EngineMaterials/Widget3DPassThrough_Opaque.Widget3DPassThrough_Opaque"));
    PaneMesh = Quad.Object;
    PaneMaterial = Glass4.Object;
}

UStaticMeshComponent* AMartStage::Prop(UStaticMesh* Mesh) {
    auto* C = NewObject<UStaticMeshComponent>(this);
    C->SetStaticMesh(Mesh);
    C->SetMobility(EComponentMobility::Movable);
    C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    C->SetupAttachment(RootComponent);
    C->RegisterComponent();
    return C;
}

UBoxComponent* AMartStage::Wall(const FVector& Centre, const FVector& Half, FName Tag, bool bCamera) {
    auto* C = NewObject<UBoxComponent>(this, *FString::Printf(TEXT("Parede%d"), Walls++));
    C->SetNetAddressable(); // friends stand on this floor too: both machines must call it by the same name
    C->SetBoxExtent(Half);
    C->SetCollisionProfileName(TEXT("BlockAll"));
    if (!bCamera) C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
    C->SetCanEverAffectNavigation(false);
    C->SetupAttachment(RootComponent);
    if (!Tag.IsNone()) C->ComponentTags.Add(Tag);
    C->RegisterComponent();
    C->SetWorldLocation(Centre);
    return C;
}

USkeletalMeshComponent* AMartStage::Monster(USkeletalMesh* Mesh, float Size, bool bOwnSkin) {
    auto* C = NewObject<USkeletalMeshComponent>(this);
    C->SetSkeletalMesh(Mesh);
    C->SetAnimInstanceClass(UMartAnim::StaticClass());
    C->SetRelativeScale3D(FVector(Size));
    C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    C->SetupAttachment(RootComponent);
    C->RegisterComponent();
    C->SetVisibility(false);
    if (Skin && !bOwnSkin) for (int32 m = 0; m < C->GetNumMaterials(); ++m) C->SetMaterial(m, Skin);
    return C;
}

// ---------------------------------------------------------------- the monsters by table
// Everything that makes one different from another, in the order of deubicho::Roster. His sounds are his name and what happens: VigiaAviso, VigiaSusto, VigiaPegar, VigiaPasso. The ones that do not exist are silence, or a thud for the step.
struct FBeastRow {
    const TCHAR* Folder; // /Game/Modelos/<Folder>
    float WalkPace, RunPace; // cm a second his clips were drawn for
    float Weight; // pitch of the step: the lower the heavier
    float Warning; // seconds: his Aviso is played in as much
    const TCHAR* Face; // the bone that turns to who he is after. Null: he looks at nobody
    int32 Many;
    bool bHides; // shines only once he has shown himself
    float Beam; // half of the angle of the light he sees with, 0 for none
    bool bDot; // his light falls on who he warns
    FLinearColor Glow;
    float Power, GlowUp; // what he carries that shines, and how high
};
static const FBeastRow Beasts[] = {
    {TEXT("Vigia"), 115, 360, .7f, deubicho::Watchman::Fix * .05f, TEXT("cabeca"), 1, false, float(deubicho::Watchman::Half * 57.3), false, {1, .72f, .4f}, 300, 182},
    {TEXT("Caixa"), 85, 310, .95f, deubicho::Till::Beep * .05f, TEXT("cabeca"), 1, false, 0, true, {1, .06f, .04f}, 350, 120},
    {TEXT("Carrinho"), 170, 420, 1.2f, deubicho::Cart::Shiver * .05f, nullptr, 1, true, 0, false, {1, .12f, .06f}, 260, 70},
    {TEXT("Faxineiro"), 80, 290, .8f, deubicho::Janitor::Raise * .05f, TEXT("rosto"), 1, false, 0, false, {.45f, .8f, 1}, 220, 60},
    {TEXT("Repositor"), 105, 330, .75f, deubicho::Stocker::Creak * .05f, TEXT("cabeca"), 1, true, 0, false, {1, .55f, .15f}, 250, 170},
    {TEXT("Ninhada"), 50, 140, 1.8f, deubicho::Brood::Crack * .05f, TEXT("cabeca"), 9, true, 0, false, {.9f, .95f, .4f}, 160, 25},
};
static_assert(UE_ARRAY_COUNT(Beasts) == AMartStage::Kinds);

void AMartStage::HireBeasts() {
    static const TCHAR* Moves[] = {TEXT("Parado"), TEXT("Andar"), TEXT("Correr"), TEXT("Aviso"), TEXT("Susto"), TEXT("Pegar"), TEXT("Procurar")}; // the order of BeastClip
    const auto Bulb = [&](const FLinearColor& Colour, float Reach) {
        auto* L = NewObject<UPointLightComponent>(this);
        L->SetMobility(EComponentMobility::Movable);
        L->SetIntensity(0);
        L->SetAttenuationRadius(Reach);
        L->SetLightColor(Colour);
        L->SetCastShadows(false);
        L->SetupAttachment(RootComponent);
        L->RegisterComponent();
        return L;
    };
    for (const FBeastRow& B : Beasts) {
        const FString Path = FString(TEXT("/Game/Modelos/")) + B.Folder;
        const auto All = [&](UClass* What) {
            TArray<FAssetData> Found;
            auto* Library = UObjectLibrary::CreateLibrary(What, false, false);
            Library->LoadAssetDataFromPath(Path);
            Library->GetAssetDataList(Found);
            return Found;
        };
        const TArray<FAssetData> Bodies = All(USkeletalMesh::StaticClass()), Takes4 = All(UAnimSequence::StaticClass());
        auto* Mesh = Bodies.Num() ? Cast<USkeletalMesh>(Bodies[0].GetAsset()) : nullptr;
        for (int32 n = 0; Mesh && n < B.Many; ++n) {
            auto* Body4 = BeastBody.Add_GetRef(Monster(Mesh, 1, true)).Get();
            BeastSeen[BeastLamp.Num()].Bodies.Add(Body4);
            if (auto* A = Cast<UMartAnim>(Body4->GetAnimInstance()); A && B.Face) A->Head = B.Face;
        }
        BeastLamp.Add(Bulb(B.Glow, 320));
        USpotLightComponent* Beam4 = nullptr;
        if (B.Beam > 0) {
            Beam4 = NewObject<USpotLightComponent>(this);
            Beam4->SetMobility(EComponentMobility::Movable);
            Beam4->SetIntensity(300000);
            Beam4->SetAttenuationRadius(1100);
            Beam4->SetInnerConeAngle(B.Beam * .8f);
            Beam4->SetOuterConeAngle(B.Beam); // what it lights is what he sees, so it has to be honest
            Beam4->SetLightColor(B.Glow);
            Beam4->SetVolumetricScatteringIntensity(1.5f);
            Beam4->SetVisibility(false);
            Beam4->SetupAttachment(RootComponent);
            Beam4->RegisterComponent();
        }
        BeastBeam.Add(Beam4);
        int32 Known = 0;
        for (const TCHAR* Move : Moves) {
            const FAssetData* Best = nullptr; // the shortest name that ends like it: the importer puts things in front
            for (const FAssetData& D : Takes4) if (const FString Name = D.AssetName.ToString(); Name.EndsWith(Move) && (!Best || Name.Len() < Best->AssetName.ToString().Len())) Best = &D;
            BeastClips.Add(Best ? Cast<UAnimSequence>(Best->GetAsset()) : nullptr);
            Known += BeastClips.Last() != nullptr;
        }
        UE_LOG(LogTemp, Display, TEXT("MONSTRO %s: modelo %s, clipes %d de 7"), B.Folder, Mesh ? *Mesh->GetName() : TEXT("ainda nao existe"), Known);
    }
    Backlight = Bulb(FLinearColor(1, .2f, .06f), 900);
    FaceLight = Bulb(FLinearColor(.72f, .84f, 1), 330);
    FaceLight->SetLightingChannels(false, true, false); // the shop and the fur never see it
    Guard->SetLightingChannels(true, true, false);
    for (int32 i = 0; i < 12 && Cloud && Water; ++i) { // as many as HappyMart::Puddles has
        auto* W = Prop(Cloud);
        W->SetMaterial(0, Water);
        W->SetWorldScale3D(FVector(1.5, 1.25, .01));
        W->SetCastShadow(false);
        W->SetVisibility(false);
        Mopped.Add(W);
    }
}

const UAnimSequence* AMartStage::BeastClip(int32 Kind, int32 Move) const {
    const int32 i = Kind * 7 + Move;
    return !BeastClips.IsValidIndex(i) ? nullptr : BeastClips[i] ? BeastClips[i].Get() : BeastClips[Kind * 7].Get();
}

void AMartStage::ShowBeasts(const AHappyMartState& State, float Dt) {
    enum { DoStill, DoWalk, DoRun, DoWarn, DoScare, DoGrab, DoSearch };
    const double T = GetWorld()->GetTimeSeconds();
    const auto& All = State.View;
    if (const int32 Fresh = All.ClockedIn & ~FMath::Max(Clocked, 0)) { // somebody has clocked in. Whoever arrives late is not told
        if (Clocked >= 0) {
            Arrived = int32(FMath::CountTrailingZeros(uint32(Fresh)));
            ArrivedAt = T;
            Hear2D(Noise(TEXT("Sirene")) ? TEXT("Sirene") : TEXT("CaminhaoRe"), 0, .5f);
        }
    }
    Clocked = All.ClockedIn;
    bool bHere[Kinds] = {};
    for (const FMartBeastView& V : All.Beasts) {
        if (V.Kind >= Kinds || !V.Act || bHere[V.Kind]) continue;
        bHere[V.Kind] = true;
        const FBeastRow& B = Beasts[V.Kind];
        FBeastSeen& Mine = BeastSeen[V.Kind];
        const auto Act = EBeastAct(V.Act), Before = EBeastAct(Mine.Act);
        const FVector Goal = World(V.At.X, V.At.Y);
        if (Before == EBeastAct::Away || Apart(Mine.Pos, Goal) > 600) { Mine.Pos = Goal; Mine.Yaw = V.Yaw; } // it only moves house where nobody can see
        const FVector Was = Mine.Pos;
        Mine.Pos = Haul(Was, Goal, Dt, 11);
        Mine.Yaw += FMath::FindDeltaAngleDegrees(Mine.Yaw, V.Yaw) * FMath::Min(1.f, Dt * 8);
        const float Speed = float(FVector::Dist(Was, Mine.Pos)) / FMath::Max(Dt, .001f);
        const FVector Chest4 = Mine.Pos + FVector(0, 0, B.GlowUp);
        const auto* Prey4 = V.Mark >= 0 ? Body(GetWorld(), V.Mark) : nullptr;
        // What has just happened, if anything: the sound and the clip have the same name.
        int32 Once4 = -1;
        if (Act != Before) {
            if (Act == EBeastAct::Warn) Once4 = DoWarn;
            if (Act == EBeastAct::Hunt && Before == EBeastAct::Warn) Once4 = DoScare; // the Janitor goes back and forth to a trail: that is no fright
            if (Act == EBeastAct::Hold || (Act == EBeastAct::Rest && (Before == EBeastAct::Warn || Before == EBeastAct::Hunt) && Prey(Mine.Pos, 260))) Once4 = DoGrab;
            static const TCHAR* Cries[] = {TEXT("Aviso"), TEXT("Susto"), TEXT("Pegar")};
            if (Once4 >= 0) Hear(*(FString(B.Folder) + Cries[Once4 - DoWarn]), 0, Chest4, 1.2f);
            Mine.Act = V.Act;
        }
        for (int32 n = 0; n < Mine.Bodies.Num(); ++n) {
            auto* Model = Mine.Bodies[n];
            FVector Spot = Mine.Pos;
            float Facing = Mine.Yaw;
            if (n) { // the rest of the litter: round the first one, and running they weave
                const double Turn = n * 2.4 + (Act == EBeastAct::Hunt ? T * (n % 2 ? .9 : -.7) : 0), Out = 26 * FMath::Sqrt(double(n)) * (Act == EBeastAct::Hunt ? 1.6 : 1);
                Spot += FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0) * Out;
                if (const int32 c = CellOf(Spot); c < 0 || !Dock::FFloor{}.Pass(CellOf(Mine.Pos), c)) if (c != CellOf(Mine.Pos)) Spot = FMath::Lerp(Mine.Pos, Spot, .25);
                Facing += Act == EBeastAct::Hunt ? 25 * FMath::Sin(T * 5 + n) : n * 97;
            }
            Model->SetWorldLocationAndRotation(Spot, FRotator(0, Facing - 90, 0)); // the model faces +Y
            if (!Model->IsVisible()) Model->SetVisibility(true);
            auto* A = Cast<UMartAnim>(Model->GetAnimInstance());
            if (!A) continue;
            if (Once4 >= 0) if (const auto* Clip4 = BeastClip(V.Kind, Once4)) A->Once(Clip4, Once4 == DoWarn ? FMath::Clamp(float(Clip4->GetPlayLength()) / B.Warning, .5f, 2.5f) : Once4 == DoScare ? 1.5f : 1, .08f);
            const FVector Eyes4 = Prey4 ? Prey4->GetActorLocation() + FVector(0, 0, 25) : FVector::ZeroVector;
            if (B.Face) A->Look(Prey4 ? &Eyes4 : nullptr, 60, Dt);
            if (A->Busy()) continue;
            const float Ease4 = .25f;
            if (Act == EBeastAct::Hold) A->Loop(BeastClip(V.Kind, DoGrab), 1, Ease4);
            else if (Act == EBeastAct::Hunt && Speed > 25) A->Loop(BeastClip(V.Kind, DoRun), FMath::Clamp(Speed / B.RunPace, .55f, 2.f), Ease4, true);
            else if (Speed > 25) A->Loop(BeastClip(V.Kind, DoWalk), FMath::Clamp(Speed / B.WalkPace, .5f, 2.f), Ease4, true);
            else if (Act != EBeastAct::Warn) A->Loop(BeastClip(V.Kind, Act == EBeastAct::Rest ? DoSearch : DoStill), 1, .4f); // warning, it stays in the last pose
            if (!n && A->Footfall()) { USoundBase* Own = Noise(*(FString(B.Folder) + TEXT("Passo"))); Sound(Own ? Own : Thud.Get(), Mine.Pos, .6f, Own ? 1 : B.Weight); }
        }
        const FVector Way = FRotator(0, Mine.Yaw, 0).Vector();
        const bool bOn4 = !B.bHides || (Act != EBeastAct::Roam && Act != EBeastAct::Rest);
        BeastLamp[V.Kind]->SetWorldLocation(B.bDot && Prey4 && Act == EBeastAct::Warn ? Prey4->GetActorLocation() + FVector(0, 0, 30) - Way * 25 : Chest4 + Way * 35);
        BeastLamp[V.Kind]->SetIntensity(FMath::FInterpTo(BeastLamp[V.Kind]->Intensity, bOn4 ? B.Power : 0.f, Dt, 3));
        if (auto* Beam4 = BeastBeam[V.Kind].Get()) {
            Beam4->SetVisibility(true);
            Beam4->SetWorldLocationAndRotation(Chest4 + Way * 26, FRotator(-10, Mine.Yaw, 0));
        }
    }
    for (int32 k = 0; k < Kinds; ++k) if (!bHere[k] && BeastSeen[k].Act) {
        BeastSeen[k].Act = 0;
        for (auto* Model : BeastSeen[k].Bodies) Model->SetVisibility(false);
        BeastLamp[k]->SetIntensity(0);
        if (BeastBeam[k]) BeastBeam[k]->SetVisibility(false);
    }
    for (int32 i = 0; i < Mopped.Num(); ++i) {
        const bool bWet = All.Puddles.IsValidIndex(i);
        if (Mopped[i]->IsVisible() != bWet) Mopped[i]->SetVisibility(bWet);
        if (bWet) Mopped[i]->SetWorldLocation(At(All.Puddles[i]) + FVector(0, 0, 1));
    }
    const float Since = float(T - ArrivedAt); // a light at his back: he comes in as a shape. One slow swing a second, steady for few flashes
    if (Arrived >= 0 && Arrived < Kinds && Since < 4 && BeastSeen[Arrived].Act) {
        Backlight->SetWorldLocation(BeastSeen[Arrived].Pos - FRotator(0, BeastSeen[Arrived].Yaw, 0).Vector() * 170 + FVector(0, 0, 200));
        Backlight->SetIntensity(9000 * FMath::Min(1.f, 4 - Since) * (Soft() ? .7f : .65f + .35f * FMath::Cos(Since * 2 * PI)));
    } else if (Backlight && Backlight->Intensity > 0) Backlight->SetIntensity(0);
}

// ---------------------------------------------------------------- being caught
FVector AMartStage::CatchFace(deubicho::ECatch How) const {
    using deubicho::ECatch;
    const USkeletalMeshComponent* Who = How == ECatch::Butcher ? Blind.Get() : How == ECatch::Promoter ? Lady.Get() : How == ECatch::Dangler ? Hang.Get() : How == ECatch::Mannequin ? Doll.Get() : nullptr;
    if (const int32 k = int32(How) - int32(ECatch::Watchman); k >= 0 && k < Kinds && BeastSeen[k].Bodies.Num()) Who = BeastSeen[k].Bodies[0];
    return Who && Who->IsVisible() ? Who->GetSocketLocation(TEXT("cabeca")) : GuardFace();
}
// His four ways have a sign and a sound each. The others bring their own, see ShowBeasts and the old four.
void AMartStage::ShowCatch(const AHappyMartState& State) {
    using deubicho::ECatch;
    const auto& V = State.View;
    const FVector Mouth4 = GuardPos + FVector(0, 0, 180);
    if (V.Coming != Omened) {
        Omened = V.Coming;
        switch (ECatch(V.Coming)) {
        case ECatch::Face: DimAt = GuardPos; DimEnd = GetWorld()->GetTimeSeconds() + .5; Hear(TEXT("ManequimEstala"), 4, Mouth4, 1, .7f); break; // the lamps give and his neck cracks
        case ECatch::Back: Mute = GetWorld()->GetTimeSeconds() + .6; break; // the steps behind you are gone
        case ECatch::Locker: Hear(TEXT("ManequimPara"), 0, Mouth4, .8f, .6f); break;
        case ECatch::Shelf: Hear(TEXT("EscuroLata"), 2, Mouth4, 1); break;
        default: break;
        }
    }
    if (V.CatchNo == CatchHeard) return;
    const bool bNews = CatchHeard != -2 && V.CatchNo >= 0;
    CatchHeard = V.CatchNo;
    const auto* Prize = bNews ? Body(GetWorld(), V.CatchOf) : nullptr;
    if (!Prize) return;
    const FVector There = Prize->GetActorLocation();
    switch (ECatch(V.Catch)) {
    case ECatch::Back: Hear(TEXT("FiscalFareja"), 0, There, 1); break;
    case ECatch::Locker: Hear(TEXT("ArmarioAbre"), 0, There, 1.3f, .7f); break;
    case ECatch::Shelf: Hear(TEXT("EscuroLata"), 2, There, 1.4f); break;
    case ECatch::Butcher: Sound(Clang, There, 1.2f, .7f); break;
    case ECatch::Mannequin: Hear(TEXT("ManequimEstala"), 4, There, 1.3f); break;
    default: break;
    }
    Sound(Thud, There, 1, .7f); // whoever it is, they are heavy
}

void AMartStage::BeginPlay() {
    Super::BeginPlay();
    // The walls come from the same grid the rules use, so art and gameplay cannot disagree.
    const Dock::FFloor Floor;
    constexpr double C = Dock::CellCm, H = 175;
    // One box for every rectangle of equal cells: three floors of them would be thousands of cells.
    const auto Tiled = [&](auto Wanted, const FVector& Middle, double Half, FName Tag) {
        TBitArray<> Used(false, Dock::Count);
        for (int32 c = 0; c < Dock::Count; ++c) {
            if (Used[c] || !Wanted(c)) continue;
            const int32 X = c % Dock::Width, Y = Dock::Row(c), F = Dock::Floor(c);
            const auto Fits = [&](int32 x, int32 y) { const int32 n = Dock::At(F, x, y); return n >= 0 && !Used[n] && Wanted(n); };
            int32 W4 = 1, H4 = 1;
            while (X + W4 < Dock::Width && Fits(X + W4, Y)) ++W4;
            for (bool bRow = true; bRow;) { for (int32 x = X; x < X + W4 && bRow; ++x) bRow = Fits(x, Y + H4); if (bRow) ++H4; }
            for (int32 y = Y; y < Y + H4; ++y) for (int32 x = X; x < X + W4; ++x) Used[Dock::At(F, x, y)] = true;
            Wall(At(c) + FVector((W4 - 1) * C / 2, (H4 - 1) * C / 2, 0) + Middle, FVector(W4 * C / 2, H4 * C / 2, Half), Tag);
        }
    };
    Tiled([&](int32 c) { // furniture, and the edge of what is outside: nobody reaches the rest
        if (Floor.Tile(c) != '#') return false;
        for (int32 dy = -1; dy <= 1; ++dy) for (int32 dx = -1; dx <= 1; ++dx) if (const int32 n = Dock::At(Dock::Floor(c), c % Dock::Width + dx, Dock::Row(c) + dy); n >= 0 && c % Dock::Width + dx >= 0 && c % Dock::Width + dx < Dock::Width && Floor.Tile(n) != '#') return true;
        return false;
    }, FVector(0, 0, H), H, TEXT("Shelf"));
    Tiled([&](int32 c) { return Floor.Tile(c) != '#'; }, FVector(0, 0, -20), 20, NAME_None);
    for (int32 c = 0; c < Dock::Count; ++c) {
        if (Floor.Tile(c) == 'H' && c != Dock::Planta::Cage) Wall(At(c) + FVector(0, 0, 91), FVector(100, 100, 7), NAME_None, false);
        for (const int32 Side : {int32(Dock::Right), int32(Dock::Down)}) { // thin walls, in runs
            const int32 On = Side == Dock::Right ? Dock::Down : Dock::Right;
            const auto Stands = [&](int32 a) { const int32 b = Dock::Neighbor(a, Side); return b >= 0 && Dock::FFloor::Walled(a, b) && (Floor.Tile(a) != '#' || Floor.Tile(b) != '#'); };
            if (!Stands(c) || Stands(Dock::Neighbor(c, On ^ 2))) continue; // ^2 turns round
            int32 Last = c;
            while (Stands(Dock::Neighbor(Last, On))) Last = Dock::Neighbor(Last, On);
            const FVector A = At(c), B = At(Last), Off = Side == Dock::Right ? FVector(100, 0, H) : FVector(0, 100, H), Half = (B - A) / 2;
            Wall((A + B) / 2 + Off, Side == Dock::Right ? FVector(6, Half.Y + 106, H) : FVector(Half.X + 106, 6, H));
        }
    }
    Wall(FVector(0, 0, -20), FVector(1800, 1400, 20)); // the old store stays for the films, and everybody starts standing on it
    { // the cage: open to the south, where the barred door swings
        const FVector Cell = At(Dock::Planta::Cage);
        Wall(Cell + FVector(97, 0, 120), FVector(3, 98, 120), NAME_None, false);
        Wall(Cell + FVector(-97, 0, 120), FVector(3, 98, 120), NAME_None, false);
        Wall(Cell + FVector(0, -97, 120), FVector(98, 3, 120), NAME_None, false);
    }
    if (Hides.Num() != 3) {
        Hides.Reset();
        for (const TCHAR* Name : {TEXT("M_HM_BichoTecido"), TEXT("M_HM_BichoBrilho"), TEXT("M_HM_BichoCouro")}) if (auto* M = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Materiais/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) Hides.Add(M);
        if (Hides.Num() != 3) { UE_LOG(LogTemp, Warning, TEXT("PELE: faltam materiais dos guaxinins, %d de 3"), Hides.Num()); Hides.Reset(); }
    }
    // The car park: floor, the van, the front of the store and the edges. Same list on every machine.
    for (const auto& B : deubicho::YardBlocks) Wall(AMartYard::Origin() + FVector(B.x, B.y, B.z), FVector(B.hx, B.hy, B.hz), NAME_None, B.camera)->SetWorldRotation(FRotator(0, B.yaw, 0));
    const bool bAcross = Floor.Tile(Dock::Neighbor(FMart::Door, Dock::Left)) == '#' || Dock::FFloor::Walled(Dock::Neighbor(FMart::Door, Dock::Left), FMart::Door);
    DoorWall = Wall(At(FMart::Door) + FVector(0, 0, 150), bAcross ? FVector(100, 9, 150) : FVector(9, 100, 150));

    KitView = Prop(Kit);
    FuseView = Prop(Fuse);
    DoorView = Prop(Door);
    for (UStaticMeshComponent* V : {KitView.Get(), FuseView.Get(), DoorView.Get()}) V->SetVisibility(false);
    DoorView->SetWorldLocationAndRotation(At(FMart::Door), FRotator(0, bAcross ? 0 : 90, 0));
    Bars = Prop(CageDoor);
    Bars->SetWorldLocationAndRotation(At(Dock::Planta::Cage) + FVector(-95, 95, 0), FRotator(0, 100, 0));
    static_assert(FMart::Lockers <= MostLockers && MostLockers == 24);
    for (int32& Who : Inside) Who = -1;
    for (int32 i = 0; i < FMart::Lockers; ++i) {
        const auto& L = FMart::LockerAt[i];
        const FVector P = World(L.x, L.y);
        const FRotator R(0, L.yaw - 90, 0); // the model faces +Y
        auto* Box = Prop(Locker);
        Box->SetWorldLocationAndRotation(P, R);
        Hinges[i] = Prop(LockerDoor);
        Hinges[i]->SetWorldLocationAndRotation(P + R.RotateVector(FVector(-31, 26, 8)), R);
        const bool bSide = FMath::Abs(FMath::Sin(FMath::DegreesToRadians(L.yaw))) < .5f;
        Wall(P + FVector(0, 0, 97), bSide ? FVector(27, 35, 97) : FVector(35, 27, 97), NAME_None, false);
    }
    HangCurtain();
    HangFront();
    Guard = Monster(Fiscal, 1.45f); // almost three metres: the crew reaches his knees
    for (int32 i = 0; i < 2 && Cloud && Shine; ++i) { // at the bottom of each socket, in the space the head was sculpted in
        Gleam[i] = Prop(Cloud);
        Gleam[i]->SetMaterial(0, Shine);
        Gleam[i]->SetCastShadow(false);
        Gleam[i]->AttachToComponent(Guard, FAttachmentTransformRules::KeepRelativeTransform, TEXT("cabeca"));
        Gleam[i]->SetRelativeLocation(FTransform(Guard->GetSkeletalMeshAsset()->GetComposedRefPoseMatrix(TEXT("cabeca"))).InverseTransformPosition(i ? FVector(-5.8, 58.2, 159.4) : FVector(5.6, 59.2, 157.6)));
        Gleam[i]->SetVisibility(false);
    }
    Blind = Monster(Butcher, 1.25f);
    if (Promoter) Lady = Monster(Promoter, 1.05f);
    if (Mannequin) Doll = Monster(Mannequin, 1);
    if (Dangler) Hang = Monster(Dangler, 1.3f);
    HireBeasts();
    for (int32 i = 0; i < 2 && Cloud && Shine; ++i) { Slit[i] = Prop(Cloud); Slit[i]->SetMaterial(0, Shine); Slit[i]->SetWorldScale3D(FVector(.02f, .06f, .034f)); Slit[i]->SetCastShadow(false); Slit[i]->SetVisibility(false); }
    for (auto& P : Pupil) if (Cloud && Shine) { P = Prop(Cloud); P->SetMaterial(0, Shine); P->SetCastShadow(false); P->SetVisibility(false); }
    const auto Bulb = [&](const FVector& Where, FLinearColor Colour, float Reach) {
        auto* L = NewObject<UPointLightComponent>(this);
        L->SetMobility(EComponentMobility::Movable);
        L->SetIntensity(0);
        L->SetAttenuationRadius(Reach);
        L->SetLightColor(Colour);
        L->SetCastShadows(false);
        L->SetupAttachment(RootComponent);
        L->RegisterComponent();
        L->SetWorldLocation(Where);
        return L;
    };
    for (const float X : {-1200.f, 0.f, 1200.f}) Sky.Add(Bulb(At(Dock::At(0, 30, 38)) + FVector(X * 1.6, 0, 500), FLinearColor(.55f, .7f, 1), 4200));
    Beacon = Bulb(FVector::ZeroVector, FLinearColor(1, .7f, .1f), 520);
    Pool = Prop(Slat);
    Pool->SetWorldScale3D(FVector(116, 72, .02)); // the shop floor
    if (Water) Pool->SetMaterial(0, Water);
    Pool->SetCastShadow(false);
    Pool->SetVisibility(false);
    for (auto* Slot2 : {&Double, &Stranger}) {
        *Slot2 = Monster(Raccoon, 1);
        for (int32 m = 0; Coat && m < (*Slot2)->GetNumMaterials(); ++m) (*Slot2)->SetMaterial(m, Coat);
    }
    for (int32 i = 0; i < 2 && Cloud && Shine; ++i) { Stare[i] = Prop(Cloud); Stare[i]->SetMaterial(0, Shine); Stare[i]->SetWorldScale3D(FVector(.022f)); Stare[i]->SetCastShadow(false); Stare[i]->SetVisibility(false); }
    Phantom = Monster(Fiscal, 1.45f);
    DecoyLens = Prop(Lantern);
    DecoyLens->SetVisibility(false);
    Decoy = NewObject<USpotLightComponent>(this);
    Decoy->SetMobility(EComponentMobility::Movable);
    Decoy->SetIntensity(60000);
    Decoy->SetAttenuationRadius(2200);
    Decoy->SetInnerConeAngle(8);
    Decoy->SetOuterConeAngle(24);
    Decoy->SetLightColor(FLinearColor(1, .9f, .72f));
    Decoy->SetCastShadows(false);
    Decoy->SetVisibility(false);
    Decoy->SetupAttachment(RootComponent);
    Decoy->RegisterComponent();
    // Solid for loose objects only: he wades through cartons and trips on carts.
    GuardBody = NewObject<UCapsuleComponent>(this);
    GuardBody->InitCapsuleSize(45, 135);
    GuardBody->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
    GuardBody->SetCollisionObjectType(ECC_WorldDynamic);
    GuardBody->SetCollisionResponseToAllChannels(ECR_Ignore);
    GuardBody->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Block);
    GuardBody->ComponentTags.Add(TEXT("Fiscal"));
    GuardBody->SetupAttachment(RootComponent);
    GuardBody->RegisterComponent();

    Near = NewObject<USoundAttenuation>(this);
    Near->Attenuation.AttenuationShapeExtents = FVector(180);
    Near->Attenuation.FalloffDistance = 1900;
    Near->Attenuation.bEnableOcclusion = true; // shelves muffle him
    Near->Attenuation.OcclusionLowPassFilterFrequency = 1100;
    Near->Attenuation.OcclusionVolumeAttenuation = .65f;
    Near->Attenuation.OcclusionInterpolationTime = .25f;
    if (Breath) UGameplayStatics::SpawnSoundAttached(Breath, Guard, NAME_None, FVector(0, 0, 170), EAttachLocation::KeepRelativeOffset, false, .8f, 1, 0, Near);
    if (Whistle) {
        WhistleVoice = UGameplayStatics::SpawnSoundAttached(Whistle, Blind, NAME_None, FVector(0, 0, 170), EAttachLocation::KeepRelativeOffset, false, .9f, 1, 0, Near, nullptr, false);
        if (WhistleVoice) WhistleVoice->Stop();
    }
    if (Ambience) Air = UGameplayStatics::SpawnSound2D(this, Ambience, .45f);
    if (USoundBase* S = Noise(TEXT("CamaEscuro"))) Gloom = UGameplayStatics::SpawnSound2D(this, S, .01f);
    if (USoundBase* S = Noise(TEXT("EstagiarioCantarola"))) Tune = UGameplayStatics::SpawnSoundAttached(S, Guard, NAME_None, FVector(0, 0, 170), EAttachLocation::KeepRelativeOffset, false, 1, 1, 0, Near, nullptr, false);
    if (USoundBase* S = Noise(TEXT("Zumbido"))) Hum = UGameplayStatics::SpawnSound2D(this, S, .16f);
    for (int32 i = 0; i < 3; ++i) if (USoundBase* S = Noise(*FString::Printf(TEXT("Tensao%d"), i + 1))) Beds[i] = UGameplayStatics::SpawnSound2D(this, S, .01f);
    if (USoundBase* S = Noise(TEXT("FiscalPerto"))) UGameplayStatics::SpawnSoundAttached(S, Guard, NAME_None, FVector(0, 0, 150), EAttachLocation::KeepRelativeOffset, false, .75f, 1, 0, Near);
    if (Chase) {
        ChaseVoice = UGameplayStatics::SpawnSound2D(this, Chase, .8f, 1, 0, nullptr, false, false);
        if (ChaseVoice) ChaseVoice->Stop();
    }
    static const FLinearColor Clothes[] = {{.75f, .05f, .06f}, {.05f, .3f, .42f}, {.28f, .12f, .42f}, {.85f, .55f, .05f}, {.25f, .6f, .1f}, {.9f, .3f, .4f}, {}, {.03f, .4f, .16f}}; // by deubicho::Who, then the extra
    for (TActorIterator<ASkeletalMeshActor> It(GetWorld()); It; ++It) {
        if (!It->ActorHasTag(TEXT("Elenco"))) continue;
        Troupe.Add(*It);
        auto* Model = It->GetSkeletalMeshComponent();
        const int32 Who = FMath::Clamp(FCString::Atoi(*It->Tags.Last().ToString()), 0, 7);
        const bool bDom = Who == deubicho::Who::Dom;
        Model->SetAnimInstanceClass(UMartAnim::StaticClass());
        Model->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
        for (int32 m = 0; m < Model->GetNumMaterials(); ++m) {
            Model->SetMaterial(m, bDom || !Coat ? Skin : Coat);
            if (!bDom) if (auto* D = Model->CreateDynamicMaterialInstance(m)) D->SetVectorParameterValue(TEXT("Tinta"), Clothes[Who]);
        }
        if (auto* A = Cast<UMartAnim>(Model->GetAnimInstance())) { A->Loop(Clip(bDom ? TEXT("D_Sentado") : TEXT("Parado")), FMath::FRandRange(.8f, 1.1f)); if (A->Layers.Num()) A->Layers[0].Time = FMath::FRandRange(0.f, 1.5f); }
    }
    for (TActorIterator<AActor> It(GetWorld()); It; ++It) {
        if (auto* L = It->FindComponentByClass<UPointLightComponent>(); L && !It->IsA<APawn>() && L->CastShadows) Casters.Add(L);
        if (It->ActorHasTag(TEXT("Rede"))) Mains.Add(*It);
        if (auto* L = It->FindComponentByClass<ULightComponent>(); L && It->ActorHasTag(TEXT("Marco")) && !L->LightingChannels.bChannel1 && It->GetActorLocation().Y < 8500) Landmarks.Add({L, L->Intensity, FLinearColor(L->LightColor), It->ActorHasTag(TEXT("Falha")) ? .45f : It->ActorHasTag(TEXT("Luar")) ? .4f : 0.f, It->ActorHasTag(TEXT("Falha"))});
        if (auto* L = It->FindComponentByClass<ULightComponent>(); L && It->ActorHasTag(TEXT("Bateria"))) Landmarks.Add({L, L->Intensity, FLinearColor(L->LightColor), 1.f, false, 0.f});
        if (auto* F = It->FindComponentByClass<ULocalFogVolumeComponent>(); F && It->ActorHasTag(TEXT("Bruma"))) Mists.Emplace(F, F->FogEmissive);
        if (It->ActorHasTag(TEXT("TituloLuz"))) Neon.Add(*It);
        for (int32 i = 0; i < 4; ++i) if (It->ActorHasTag(FName(*FString::Printf(TEXT("Heroi%d"), i)))) Stars[i] = *It;
        if (It->ActorHasTag(TEXT("TituloLanterna"))) { Beam = *It; BeamAt = It->GetActorRotation(); }
        if (It->ActorHasTag(TEXT("TituloFiscal"))) { Lurker = Cast<ASkeletalMeshActor>(*It); LurkAt = It->GetActorLocation(); LurkTurn = It->GetActorRotation(); }
        if (It->ActorHasTag(TEXT("TituloErvilha"))) Crumb = *It;
        if (It->ActorHasTag(TEXT("TituloLata"))) Tin = *It;
        if (It->ActorHasTag(TEXT("Doca"))) { Shutter = *It; ShutterAt = It->GetActorLocation(); }
        for (int32 i = 0; i < 2; ++i) if (It->ActorHasTag(FName(*FString::Printf(TEXT("PortaAut%d"), i)))) { Leaf[i] = *It; LeafAt[i] = It->GetActorLocation(); }
        if (It->ActorHasTag(TEXT("Vigia"))) { Eyes.Add(*It); It->GetRootComponent()->SetMobility(EComponentMobility::Movable); }
    }
    Rehearse();
}

// Every shadow redraws every furry body in reach of its lamp, six times. Thirteen lamps took 33 ms, four take their share.
void AMartStage::Economise(float Dt) {
    if ((Resort -= Dt) > 0) return;
    Resort = .4f;
    const auto* PC = GetWorld()->GetFirstPlayerController();
    if (!PC || !PC->PlayerCameraManager) return;
    const FVector Lens = PC->PlayerCameraManager->GetCameraLocation();
    Casters.RemoveAll([](const ULightComponent* L) { return !L; });
    Casters.Sort([&Lens](const ULightComponent& A, const ULightComponent& B) { return FVector::DistSquared(A.GetComponentLocation(), Lens) < FVector::DistSquared(B.GetComponentLocation(), Lens); });
    int32 Left = 2;
    for (ULightComponent* L : Casters) {
        const bool bCast = Left > 0 && !L->GetOwner()->IsHidden();
        if (bCast) --Left;
        if (bool(L->CastShadows) != bCast) L->SetCastShadows(bCast);
    }
}

void AMartStage::Lurk(bool bShow, const FVector& At, float Yaw, const TCHAR* Doing) {
    if (!Lurker) return;
    if (Lurker->IsHidden() == bShow) Lurker->SetActorHiddenInGame(!bShow);
    if (!bShow) { LurkDoing = NAME_None; return; }
    Lurker->SetActorLocationAndRotation(At, FRotator(0, Yaw, 0));
    if (LurkDoing != Doing) { LurkDoing = Doing; if (auto* C = Clip(LurkDoing)) if (auto* A = Cast<UMartAnim>(Lurker->GetSkeletalMeshComponent()->GetAnimInstance())) A->Loop(C, 1, .01f); }
}
void AMartStage::Poster(bool bShow) {
    for (AActor* Star : Stars) if (Star) {
        TArray<AActor*> Worn4;
        Star->GetAttachedActors(Worn4);
        Worn4.Add(Star);
        for (AActor* A : Worn4) A->SetActorHiddenInGame(!bShow);
    }
    if (Beam) Beam->SetActorHiddenInGame(!bShow);
    if (Lurker && !bShow) Lurker->SetActorHiddenInGame(true);
}

void AMartStage::OpenFront(float How) {
    for (int32 i = 0; i < 2; ++i) if (Leaf[i]) Leaf[i]->SetActorLocation(LeafAt[i] + Leaf[i]->GetActorForwardVector() * (i ? 88 : -88) * How); // each leaf slides along its own width
}

// The current goes and the store goes with it: lamps, fridges, signs, the glow of the walls and of the mist. What is left is one red battery lamp in some of the
// sectors, and the torch. It comes back in jerks. In the yard, before the doors lock, the place still looks open.
static int32 TryPower = -1;
static FAutoConsoleVariableRef CVarTryPower(TEXT("deu.Energia"), TryPower, TEXT("Teste: so a luz da loja, as regras nao mudam: -1 normal, 0 sem energia, 1 com energia."));
bool AMartStage::Powered(const FMartView& V) const { return TryPower >= 0 ? TryPower > 0 : V.bPowered; }
void AMartStage::Supply(const AHappyMartState& State, float Dt) {
    const bool bOn = Powered(State.View) || (TryPower < 0 && State.View.bWaiting);
    Current = FMath::FInterpConstantTo(Current, bOn ? 1.f : 0.f, Dt, bOn ? .9f : 2.6f);
    const float T = GetWorld()->GetTimeSeconds(), Jerk = Soft() || Current <= 0 || Current >= 1 ? Current : Current * (FMath::Frac(T * 9.3f) < .5f ? .25f : 1.f);
    if (!Mains4) Mains4 = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Materiais/MPC_Loja.MPC_Loja"));
    if (Mains4) UKismetMaterialLibrary::SetScalarParameterValue(this, Mains4, TEXT("Energia"), Jerk);
    for (auto& L : Landmarks) if (auto* Lamp = L.Lamp.Get()) {
        Lamp->SetIntensity(L.Force * FMath::Lerp(L.Left, L.On, Jerk));
        if (L.bRed) Lamp->SetLightColor(FMath::Lerp(FLinearColor(1, .07f, .03f), L.Tone, Jerk));
        const bool bSeen = L.On > 0 ? L.Left > 0 || Jerk > .01f : Jerk < .99f;
        if (Lamp->IsVisible() != bSeen) Lamp->SetVisibility(bSeen);
    }
    for (auto& M : Mists) if (auto* Fog = M.Key.Get()) Fog->SetFogEmissive(M.Value * FMath::Lerp(.04f, 1.f, Jerk));
}

void AMartStage::Tick(float Dt) {
    Super::Tick(Dt);
    Economise(Dt);
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (!State || State->View.Crew.IsEmpty()) { Haunt(Dt); return; }
    ShiftAge += State->View.bWaiting ? 0 : Dt;
    EndAge = State->View.Outcome ? EndAge + Dt : 0;
    if (Dressed != State->View.Hardness) Dress(State->View.Hardness);
    if (Aged != State->View.Night) { Age(State->View.Night); Etch(State->View.Scars); }
    Hurt = FMath::Max(0.f, Hurt - Dt * .9f);
    Mix(*State, Dt);
    Supply(*State, Dt);
    ShowGuard(*State, Dt);
    Trick(*State);
    ShowEvent(*State, Dt);
    if (!State->View.bWaiting) Fright(*State, Dt);
    ShowFront(*State, Dt);
    ShowVirus(*State, Dt);
    Rattle(*State, Dt);
    ShowButcher(*State, Dt);
    ShowDoll(*State, Dt);
    ShowLady(*State, Dt);
    ShowHang(*State, Dt);
    ShowBeasts(*State, Dt);
    ShowCatch(*State);
    ShowCurtain(Dt);
    ShowItems(*State, Dt);
    ShowLockers(*State, Dt);
    // The cameras follow whoever moves in front of them, until the tape is copied or the power goes.
    for (AActor* Eye : Eyes) {
        if (!Eye || !State->View.bCameras) continue;
        const FVector From = Eye->GetActorLocation();
        const AMartRaccoon* Seen = nullptr;
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It)
            if (!It->IsHidden() && Apart(From - FVector(0, 0, 200), It->GetActorLocation()) < 1300 && (!Seen || FVector::Dist2D(From, It->GetActorLocation()) < FVector::Dist2D(From, Seen->GetActorLocation()))) Seen = *It;
        FRotator Want = Eye->GetActorRotation();
        if (Seen) { const FRotator To = (Seen->GetActorLocation() - From).Rotation(); Want = FRotator(0, To.Yaw - 90, 0); }
        Eye->SetActorRotation(FMath::RInterpConstantTo(Eye->GetActorRotation(), Want, Dt, 34)); // slow enough to notice
    }
}

// The rules move him from floor to floor at once, after his time at the foot of the ladder. What is seen climbs it.
FVector AMartStage::Haul(const FVector& Was, const FVector& Goal, float Dt, float Rate) {
    const double Rise = Goal.Z - Was.Z;
    if (FMath::Abs(Rise) < 60) return FMath::VInterpTo(Was, Goal, Dt, Rate);
    if (FMath::Abs(Rise) > 1700) return Goal;
    return Was + FVector(0, 0, FMath::Clamp(Rise, -520. * Dt, 520. * Dt));
}
FVector AMartStage::GuardFace() const { return Guard->GetSocketLocation(TEXT("cabeca")); }
FVector AMartStage::Grip() const { return Guard->GetSocketLocation(TEXT("maoD")); }
const UPrimitiveComponent* AMartStage::Bulk() const { return GuardBody; }

// The door opens for whoever goes in or out, and shuts behind them.
void AMartStage::ShowLockers(const AHappyMartState& State, float Dt) {
    for (int32 i = 0; i < FMart::Lockers; ++i) {
        const int32 Who = State.View.Crew.IndexOfByPredicate([i](const FMartMemberView& M) { return M.Locker == i; });
        const FVector P = World(FMart::LockerAt[i].x, FMart::LockerAt[i].y);
        if (Who != Inside[i]) { Inside[i] = Who; Ajar[i] = .45f; Hear(TEXT("ArmarioAbre"), 0, P + FVector(0, 0, 90), .7f); }
        const bool bWas = Swing[i] > 4;
        Ajar[i] -= Dt;
        Swing[i] = FMath::FInterpTo(Swing[i], Ajar[i] > 0 ? 96.f : 0.f, Dt, Ajar[i] > 0 ? 13 : 9);
        if (bWas && Swing[i] <= 4) Hear(TEXT("ArmarioFecha"), 0, P + FVector(0, 0, 90), .8f);
        Hinges[i]->SetWorldRotation(FRotator(0, FMart::LockerAt[i].yaw - 90 + Swing[i], 0));
    }
}

constexpr float FaceGlow = 1500;
void AMartStage::ShowGuard(const AHappyMartState& State, float Dt) {
    const auto& V = State.View;
    const FVector Goal = World(V.GuardAt.X, V.GuardAt.Y);
    if (!bPlaced) { GuardPos = Goal; GuardYaw = V.GuardYaw; bPlaced = true; Guard->SetVisibility(true); }
    bNobody = V.bAlone;
    if (Guard->bHiddenInGame != bNobody) Guard->SetHiddenInGame(bNobody, true); // what he wears and carries goes with him
    const FVector Before = GuardPos;
    GuardPos = Haul(GuardPos, Goal, Dt, 11);
    GuardYaw += FMath::FindDeltaAngleDegrees(GuardYaw, V.GuardYaw) * FMath::Min(1.f, Dt * 9);
    GuardSpeed = FMath::FInterpTo(GuardSpeed, float(FVector::Dist(Before, GuardPos)) / FMath::Max(Dt, .001f), Dt, 10);
    Guard->SetWorldLocationAndRotation(GuardPos, FRotator(0, GuardYaw - 90, 0)); // the model faces +Y
    GuardBody->SetWorldLocation(GuardPos + FVector(0, 0, 137));
    auto* A = Cast<UMartAnim>(Guard->GetAnimInstance());
    const auto Act = EFiscalAct(V.GuardAct);
    if (A) {
        A->Look(V.Alert > 0 && Act != EFiscalAct::Drag && !A->Busy() ? Prey(GuardPos, 1400) : nullptr, 68, Dt);
        if (V.GuardAct != LastAct) {
            if (Act == EFiscalAct::Notice) A->Once(Clip(TEXT("F_Perceber")), 1, .06f);
            if (Act == EFiscalAct::Strike) A->Once(Clip(TEXT("F_Bote")), 1, .08f);
            if (Act == EFiscalAct::Dazzled) { A->Once(Clip(TEXT("F_ProtegerOlhos")), 1, .06f); Hear(TEXT("FiscalLuz"), 0, GuardPos + FVector(0, 0, 170), 1); NextGrunt = GetWorld()->GetTimeSeconds() + 4; }
            if (Act == EFiscalAct::Taunt) Hear(TEXT("FiscalFareja"), 0, GuardPos + FVector(0, 0, 170), .8f);
            if (Act == EFiscalAct::Slam) { // somebody had his hands on the lock
                A->Once(Clip(TEXT("F_BaterGrade")), 1, .08f);
                FTimerHandle Later;
                GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this] {
                    Hear(TEXT("GradeBate"), 2, Bars->GetComponentLocation() + FVector(0, 0, 140), 1);
                    const auto* Viewer = GetWorld()->GetFirstPlayerController();
                    if (auto* R = Viewer ? Viewer->GetPawn<AMartRaccoon>() : nullptr) R->Shake(FMath::Clamp(1.1f - float(FVector::Dist(R->GetActorLocation(), GuardPos)) / 700, 0.f, .8f)); // Drive drops it for a calm camera
                }), .4f, false);
            }
            if (Act == EFiscalAct::Strike) { // the arm whistles before it lands
                FTimerHandle Later;
                GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this] { Hear(TEXT("FiscalGolpe"), 0, GuardPos + FVector(0, 0, 80), 1); }), .18f, false);
            }
            if (Act == EFiscalAct::Drag) { A->Once(Clip(TEXT("F_Agarrar")), 1.1f, .1f); Hear(TEXT("FiscalAgarra"), 0, GuardPos + FVector(0, 0, 40), 1); }
            if (Act != EFiscalAct::Recover) bStruck = Act == EFiscalAct::Strike;
            const bool bCaged = V.Crew.ContainsByPredicate([&](const FMartMemberView& M) { return M.Status == int32(ECrewStatus::Captured) && M.Cell == V.Cage; });
            if (Act == EFiscalAct::Recover && LastAct != uint8(EFiscalAct::Strike) && !bCaged) A->Once(Clip(TEXT("F_Tropecar")), 1, .08f);
            if (Act == EFiscalAct::Look && V.Hardness == int32(deubicho::EMode::Audit)) Hear(TEXT("ContagemPrateleira"), 0, GuardPos + FVector(0, 0, 150), 1);
            if (Act == EFiscalAct::Look || Act == EFiscalAct::Roam) Idle = FMath::RandBool() ? TEXT("F_Espiar") : TEXT("F_Procurar");
            if (Act == EFiscalAct::Look && V.Alert == int32(EFiscalState::Search)) { Idle = TEXT("F_Debrucar"); Hear(TEXT("FiscalFareja"), 0, GuardPos + FVector(0, 0, 90), 1); } // where he lost somebody, and at each hiding place: nose to the floor
        }
        const bool bMoving = GuardSpeed > 25 && Act != EFiscalAct::Notice && Act != EFiscalAct::Strike;
        const bool bHauling = Act == EFiscalAct::Drag;
        const bool bShield = (V.GuardWary > 0 || V.bAnnoyed) && (Act == EFiscalAct::Roam || Act == EFiscalAct::Look); // an arm over his eyes: he cannot run on it
        // Upright while he looks for you. On all fours once he has found you.
        if (!A->Busy() || (bMoving && (Act == EFiscalAct::Roam || (bHauling && !A->Playing(Clip(TEXT("F_Agarrar"))))))) {
            if (Act == EFiscalAct::Taunt || Act == EFiscalAct::Slam) A->Loop(Clip(TEXT("F_Grade")), 1, .3f); // his face between the bars
            else if (bMoving && !bHauling && !bShield && V.Alert == int32(EFiscalState::Chase)) A->Loop(Clip(TEXT("F_Quadrupede")), GuardSpeed / 275, .28f, true);
            else if (bHauling) A->Loop(Clip(TEXT("F_Rebocar")), FMath::Clamp(GuardSpeed / 111, .5f, 2.2f), .3f, true);
            else if (bMoving) A->Loop(Clip(TEXT("F_Andar")), GuardSpeed / 196, .3f, true);
            else if (Act == EFiscalAct::Recover && bStruck) A->Loop(Clip(TEXT("F_Debrucar")), 1, .3f); // his face over yours
            else A->Loop(Clip(Idle), 1, .4f);
        }
        if (bShield) { A->Arms = Clip(V.GuardWary > 0 ? TEXT("F_ProtegerOlhos") : TEXT("F_Incomodo")); A->ArmsAt = V.GuardWary > 0 ? .8f : .3f; } // the frames where the hand is up
        A->ArmsWeight = FMath::FInterpTo(A->ArmsWeight, bShield ? 1.f : 0.f, Dt, 7);
        if (V.bAnnoyed && GetWorld()->GetTimeSeconds() > NextGrunt) { NextGrunt = GetWorld()->GetTimeSeconds() + 4; Hear(TEXT("FiscalLuz"), 0, GuardPos + FVector(0, 0, 170), .4f, 1.12f); }
        if (A->Footfall()) {
            Sound(Step, GuardPos, GuardSpeed > 245 ? 1.f : .5f, FMath::FRandRange(.5f, .6f));
            Hear(TEXT("CorrenteTilinta"), 4, GuardPos + FVector(0, 0, 90), .5f, FMath::FRandRange(.93f, 1.08f)); // the chain announces him
        }
    }
    if (Tune && Tune->IsPlaying() != V.bHumming) { if (V.bHumming) Tune->FadeIn(.8f); else Tune->Stop(); }
    if (V.GuardAct != LastAct && Act == EFiscalAct::Notice) Sound(Scream, GuardPos + FVector(0, 0, 170), 1);
    LastAct = V.GuardAct;
    if (V.Alert != LastAlert) {
        const bool bChase = V.Alert == int32(EFiscalState::Chase);
        if (ChaseVoice) { if (bChase) ChaseVoice->FadeIn(.8f); else ChaseVoice->FadeOut(2.5f, 0); }
        LastAlert = V.Alert;
        AlertAge = 0;
    } else AlertAge += Dt;
    // A blow stops both bodies for four frames. That is what makes it feel like it connected.
    Mood.SetNumZeroed(V.Crew.Num());
    for (int32 i = 0; i < V.Crew.Num(); ++i) {
        const int32 S = V.Crew[i].Status;
        if (S != Mood[i] && Act != EFiscalAct::Drag && (S == int32(ECrewStatus::Wounded) || S == int32(ECrewStatus::Downed))) {
            if (A) A->Freeze = .07f;
            if (auto* R = Body(GetWorld(), i)) {
                Hear(TEXT("GuaDor"), 2, R->GetActorLocation(), 1, FMath::FRandRange(.95f, 1.08f));
                if (auto* Theirs = Cast<UMartAnim>(R->GetMesh()->GetAnimInstance())) Theirs->Freeze = .05f;
            }
        }
        Mood[i] = S;
    }
    if (FaceLight) {
        const auto* Viewer4 = GetWorld()->GetFirstPlayerController() ? GetWorld()->GetFirstPlayerController()->PlayerCameraManager.Get() : nullptr;
        const FVector Head = Gleam[0] ? Gleam[0]->GetComponentLocation() : GuardPos + FVector(0, 0, 170), Way = Viewer4 ? (Viewer4->GetCameraLocation() - Head).GetSafeNormal() : FVector::UpVector;
        const float Gap = Viewer4 && !bNobody ? float(FVector::Dist(Viewer4->GetCameraLocation(), Head)) : 1000;
        FaceLight->SetWorldLocation(Head + Way * FMath::Min(110.f, Gap * .6f) + FVector(0, 0, 45));
        FaceLight->SetIntensity(FaceGlow * FMath::Clamp((420 - Gap) / 200, 0.f, 1.f));
    }
    // A torch on his face comes back as two points of light.
    if (Gleam[0]) {
        const FVector Orbs = Gleam[0]->GetComponentLocation(), Ahead = FRotator(0, GuardYaw, 0).Vector();
        bool bBack = false;
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It && !bBack; ++It) {
            const FVector To = It->GetActorLocation() + FVector(0, 0, 28) - Orbs;
            FHitResult Hit;
            bBack = It->Lights(Orbs) && FVector::DotProduct(To.GetSafeNormal2D(), Ahead) > .1f && !GetWorld()->LineTraceSingleByObjectType(Hit, Orbs, Orbs + To, FCollisionObjectQueryParams(ECC_WorldStatic));
        }
        Glint = FMath::FInterpTo(Glint, bBack ? 1.f : 0.f, Dt, bBack ? 14 : 6);
        const float Lens = GetWorld()->GetFirstPlayerController() && GetWorld()->GetFirstPlayerController()->PlayerCameraManager ? FVector::Dist(GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation(), Orbs) : 500;
        for (auto& G : Gleam) { G->SetVisibility(Glint > .05f); G->SetWorldScale3D(FVector(.024f * Glint * (1 + V.GuardGlare) * FMath::Clamp(Lens / 500, 1.f, 3.f))); } // still two points at the end of an aisle
    }
    // Lights fail around him: the first sign he is near.
    const float T = GetWorld()->GetTimeSeconds(), Pulse = Soft() ? .1f : 1; // few flashes: they go out and come back slowly
    int32 Players[4] = {-1, -1, -1, -1};
    for (int32 i = 0; i < V.Crew.Num() && i < 4; ++i) Players[i] = V.Crew[i].Cell;
    const float GloomZ = V.GloomAt >= 0 ? float(At(V.GloomAt).Z) : 0;
    for (int32 i = 0; i < Mains.Num(); ++i) {
        if (!Mains[i]) continue;
        const FVector Lamp = Mains[i]->GetActorLocation();
        const bool bNear = Lamp.Z > GuardPos.Z - 50 && Lamp.Z < GuardPos.Z + 840 && FVector::DistSquared2D(Lamp, GuardPos) < FMath::Square(620);
        const float Mine = FMath::Frac(FMath::Abs(Mains[i]->GetActorLocation().X * .0137f + Mains[i]->GetActorLocation().Y * .0071f)); // tubes wake one by one, blinking
        const bool bWaking = T < LitAt + .3f + Mine * 1.6f, bDying = V.bFading && FMath::PerlinNoise1D(T * 13 * Pulse + Mine * 90) > -.05f;
        const bool bOff = !Powered(V) || V.bDip || bDying || (bWaking && (T < LitAt + Mine * 1.6f || (!Soft() && FMath::Frac(T * 11) < .5f))) || (T < DimEnd && FVector::DistSquared2D(Mains[i]->GetActorLocation(), DimAt) < FMath::Square(760)) || (bNear && FMath::PerlinNoise1D(T * 9 * Pulse + FMath::RoundToInt(Mains[i]->GetActorLocation().X) * .37f) > .08f);
        // Where he lost somebody the aisle goes dark one tube after another, each once: the rules only ever raise Gloom while he hunts.
        const int32 Over = V.GloomAt >= 0 && Lamp.Z > GloomZ - 50 && Lamp.Z < GloomZ + 840 ? Dock::CellAt(float(Lamp.X), float(Lamp.Y), GloomZ + 20) : -1;
        const bool bGloom = Over >= 0 && deubicho::HappyMart::Gloom(Over, V.GloomAt, V.Gloom, Players, 4) > .2f + .7f * Mine;
        if (Mains[i]->IsHidden() != (bOff || bGloom)) Mains[i]->SetActorHiddenInGame(bOff || bGloom);
    }
    const APlayerController* PC = GetWorld()->GetFirstPlayerController();
    if (PC && PC->GetPawn()) Fear = FMath::FInterpTo(Fear, bNobody ? 0.f : FMath::Clamp(1.1f - float(Apart(GuardPos, PC->GetPawn()->GetActorLocation())) / 900, 0.f, 1.f), Dt, 2.5f); // nobody is afraid of a Fiscal who is not there yet
}

void AMartStage::ShowButcher(const AHappyMartState& State, float Dt) {
    const auto& V = State.View;
    const auto Act = EButcherAct(V.ButcherAct);
    if (Act == EButcherAct::Away) return;
    const FVector Goal = World(V.ButcherAt.X, V.ButcherAt.Y);
    if (!bButcher) { bButcher = true; ButcherPos = Goal; ButcherYaw = V.ButcherYaw; Blind->SetVisibility(true); }
    const FVector Before = ButcherPos;
    ButcherPos = Haul(ButcherPos, Goal, Dt, 11);
    ButcherYaw += FMath::FindDeltaAngleDegrees(ButcherYaw, V.ButcherYaw) * FMath::Min(1.f, Dt * 7);
    const float Speed = float(FVector::Dist(Before, ButcherPos)) / FMath::Max(Dt, .001f);
    Blind->SetWorldLocationAndRotation(ButcherPos, FRotator(0, ButcherYaw - 90, 0)); // the model faces +Y
    // The whistle is the whole warning. When it stops, he has heard something.
    const bool bSing = Act == EButcherAct::Work || Act == EButcherAct::Back;
    if (WhistleVoice && WhistleVoice->IsPlaying() != bSing) { if (bSing) WhistleVoice->FadeIn(1.2f); else WhistleVoice->Stop(); }
    auto* A = Cast<UMartAnim>(Blind->GetAnimInstance());
    if (!A) return;
    if (V.ButcherAct != LastButcher && Act == EButcherAct::Strike) A->Once(Clip(TEXT("A_Golpe")), 1, .08f);
    if (LastButcher == uint8(EButcherAct::Strike) && Act == EButcherAct::Feel) Sound(Clang, ButcherPos, 1, .55f); // the cleaver meets the floor
    LastButcher = V.ButcherAct;
    if (!A->Busy()) {
        if (Speed > 25 && (Act == EButcherAct::Go || Act == EButcherAct::Back)) A->Loop(Clip(TEXT("A_Andar")), FMath::Clamp(Speed / 190, .4f, 1.3f), .3f, true);
        else if (Act == EButcherAct::Listen) A->Loop(Clip(TEXT("A_Escutar")), 1, .12f);
        else if (Act == EButcherAct::Feel || Act == EButcherAct::Go) A->Loop(Clip(TEXT("A_Tatear")), 1, .35f);
        else A->Loop(Clip(TEXT("A_Trabalhar")), 1, .4f);
    }
    if (A->Footfall()) { // one boot lands, the other is dragged
        bDragFoot = !bDragFoot;
        Sound(bDragFoot ? Scrape : Thud, ButcherPos, bDragFoot ? .7f : .6f, FMath::FRandRange(.6f, .7f) * (bDragFoot ? 1.5f : 1.f));
    }
}

void AMartStage::ShowLady(const AHappyMartState& State, float Dt) {
    if (State.View.Burp != LastBurp) {
        LastBurp = State.View.Burp;
        if (const auto* R = LastBurp >= 0 ? Body(GetWorld(), LastBurp) : nullptr) Hear(TEXT("Arroto"), 3, R->GetActorLocation(), 1);
    }
    const auto& V = State.View;
    const auto Act = EPromoterAct(V.PromoAct);
    if (!Lady || Act == EPromoterAct::Away) return;
    const FVector Goal = World(V.PromoAt.X, V.PromoAt.Y);
    if (!Lady->IsVisible()) { Lady->SetVisibility(true); Lady->SetWorldLocation(Goal); }
    const FVector Was = Lady->GetComponentLocation(), Now = Haul(Was, Goal, Dt, 11);
    const float Speed = float(FVector::Dist(Was, Now)) / FMath::Max(Dt, .001f);
    Lady->SetWorldLocationAndRotation(Now, FMath::RInterpTo(Lady->GetComponentRotation(), FRotator(0, V.PromoYaw - 90, 0), Dt, 8));
    auto* A = Cast<UMartAnim>(Lady->GetAnimInstance());
    if (!A) return;
    const FVector Lips = Now + FVector(0, 0, 160);
    const double T = GetWorld()->GetTimeSeconds();
    if (V.PromoAct != LastLady) {
        LastLady = V.PromoAct;
        if (Act == EPromoterAct::Offer) Hear(TEXT("PromotoraOferta"), 3, Lips, 1);
        if (Act == EPromoterAct::Scream) { YellAt = T + .45; Hear(TEXT("PromotoraGrito"), 0, Lips, 1.5f); } // the breath comes before the jaw
    }
    if (YellAt > 0 && T > YellAt) {
        YellAt = 0;
        A->Once(Clip(TEXT("P_Gritar")), 1, .05f);
        if (auto* PC = GetWorld()->GetFirstPlayerController()) if (auto* R = PC->GetPawn<AMartRaccoon>()) R->Shake(FMath::Clamp(1.3f - float(FVector::Dist(R->GetActorLocation(), Now)) / 900, 0.f, 1.f));
    }
    A->Look(Act == EPromoterAct::Scream ? nullptr : Prey(Now, 900), 75, Dt); // smiling at you the whole way
    if (A->Busy()) return;
    if (Speed > 25) {
        A->Loop(Clip(TEXT("P_Andar")), FMath::Clamp(Speed / 95, .6f, 2.1f), .2f, true);
        if (A->Footfall()) Hear(TEXT("PromotoraSalto"), 2, Now, .7f);
    } else A->Loop(Clip(Act == EPromoterAct::Offer ? TEXT("P_Oferecer") : Act == EPromoterAct::Sated ? TEXT("P_Sorrir") : TEXT("P_Parada")), 1, .3f);
}

// Plastic strips wherever the cold room meets the store. The rules say nobody sees through them.
void AMartStage::HangCurtain() {
    if (!Slat || !Plastic) return;
    Curtain = NewObject<UInstancedStaticMeshComponent>(this);
    Curtain->SetStaticMesh(Slat);
    Curtain->SetMaterial(0, Plastic);
    Curtain->SetMobility(EComponentMobility::Movable);
    Curtain->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Curtain->SetupAttachment(RootComponent);
    Curtain->RegisterComponent();
    const Dock::FFloor Floor;
    for (int32 c = 0; c < Dock::Count; ++c) for (int32 d = 0; d < 4; ++d) {
        const int32 n = Dock::Neighbor(c, d);
        if (n < 0 || !Floor.Open(c) || !Floor.Open(n) || !deubicho::Frost::Cold(c) || deubicho::Frost::Cold(n)) continue;
        const FVector Out(Dock::DX[d], Dock::DY[d], 0), Along(-Out.Y, Out.X, 0);
        auto* Pane = Wall(At(c) + Out * 100 + FVector(0, 0, 135), Out.GetAbs() * 1 + Along.GetAbs() * 100 + FVector(0, 0, 135)); // keeps a camera that follows from behind on this side of the plastic
        Pane->SetCollisionResponseToAllChannels(ECR_Ignore);
        Pane->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
        for (int32 i = 0; i < 8; ++i) {
            Slats.Add({At(c) + Out * (100 + (i % 2 ? 1.5f : -1.5f)) + Along * (i * 25 - 87.5f) + FVector(0, 0, 256), float(Out.Rotation().Yaw)});
            Curtain->AddInstance(FTransform::Identity);
        }
    }
    ShowCurtain(-1);
}
// Each strip swings from the top, pushed away by whoever walks through. A negative Dt just hangs them.
void AMartStage::ShowCurtain(float Dt) {
    if (!Curtain) return;
    TArray<TPair<FVector, float>, TInlineAllocator<8>> Bodies; // where, how wide
    if (Dt > 0) {
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (!It->IsHidden()) Bodies.Emplace(It->GetActorLocation(), 30.f);
        for (const USkeletalMeshComponent* M : {Guard.Get(), Blind.Get(), Doll.Get(), Lady.Get()}) if (M && M->IsVisible()) Bodies.Emplace(M->GetComponentLocation(), 46.f);
    }
    bool bMoved = false;
    const float Lapse = FMath::Clamp(Dt, 0.f, .033f);
    for (int32 i = 0; i < Slats.Num(); ++i) {
        auto& L = Slats[i];
        const FVector Out = FRotator(0, L.Yaw, 0).Vector();
        float Push = 0;
        for (const auto& B : Bodies) {
            const FVector To = B.Key - L.Top;
            const float Through = float(To | Out), Side = FMath::Abs(float(To.X * Out.Y - To.Y * Out.X));
            if (Side > B.Value || FMath::Abs(Through) > B.Value) continue;
            const float Way = FMath::Abs(L.Bend) > 2 ? FMath::Sign(L.Bend) : Through < 0 ? 1.f : -1.f; // it stays on the side it was pushed to until he is past
            Push = Way * FMath::Min(55.f, (Way * Through + B.Value) * .8f);
        }
        if (!Push && Dt >= 0 && FMath::Abs(L.Bend) < .05f && FMath::Abs(L.Speed) < .5f) continue;
        const float Was = L.Bend;
        L.Speed += ((Push - L.Bend) * (Push ? 160 : 34) - L.Speed * (Push ? 16 : 2.6f)) * Lapse;
        L.Bend = FMath::Clamp(L.Bend + L.Speed * Lapse, -70.f, 70.f);
        if (Push && FMath::Abs(Was) < 6 && FMath::Abs(L.Bend) >= 6 && GetWorld()->GetTimeSeconds() > Flapped) { Flapped = GetWorld()->GetTimeSeconds() + .5; Hear(TEXT("Plastico"), 3, L.Top - FVector(0, 0, 120), .55f, FMath::FRandRange(.9f, 1.1f)); }
        const FRotator R(L.Bend, L.Yaw, 0);
        Curtain->UpdateInstanceTransform(i, FTransform(R, L.Top - R.RotateVector(FVector(0, 0, 125)), FVector(.006, .29, 2.5)), true, false, true);
        bMoved = true;
    }
    if (bMoved) Curtain->MarkRenderStateDirty();
}

// He holds the ceiling. The mesh is built around that plane, 3.36 m over its origin.
void AMartStage::ShowHang(const AHappyMartState& State, float Dt) {
    const auto& V = State.View;
    const auto Act = EDanglerAct(V.HangAct);
    if (!Hang || Act == EDanglerAct::Away) return;
    const FVector Goal = World(V.HangAt.X, V.HangAt.Y) + FVector(0, 0, Ceiling - 336 * 1.3);
    const bool bOver = Act == EDanglerAct::Lower || Act == EDanglerAct::Snatch;
    if (!Hang->IsVisible()) { Hang->SetVisibility(true); Hang->SetWorldLocation(Goal); }
    const FVector Was = Hang->GetComponentLocation(), Now = Haul(Was, Goal, Dt, bOver ? 4 : 11);
    const float Speed = float(FVector::Dist(Was, Now)) / FMath::Max(Dt, .001f);
    Hang->SetWorldLocationAndRotation(Now, FMath::RInterpTo(Hang->GetComponentRotation(), FRotator(0, V.HangYaw - 90, 0), Dt, 6));
    auto* A = Cast<UMartAnim>(Hang->GetAnimInstance());
    if (!A) return;
    const FVector Top(Now.X, Now.Y, Now.Z + 336 * 1.3 - 60);
    const double T = GetWorld()->GetTimeSeconds();
    if (V.HangAct != LastHang) {
        if (Act == EDanglerAct::Lower) { A->Once(Clip(TEXT("T_Descer")), 1, .25f); Hear(TEXT("PenduradoDesce"), 0, Top - FVector(0, 0, 140), 1.1f); }
        if (Act == EDanglerAct::Snatch) { A->Once(Clip(TEXT("T_Agarrar")), 1, .04f); Hear(TEXT("PenduradoPega"), 0, Now + FVector(0, 0, 120), 1.3f); }
        if (Act == EDanglerAct::Flee || (Act == EDanglerAct::Perch && LastHang == uint8(EDanglerAct::Lower))) { A->Layers.Reset(); A->Loop(Clip(TEXT("T_Andar")), 1.4f, .45f, true); }
        if (Act == EDanglerAct::Flee) Hear(TEXT("PenduradoFoge"), 0, Top, 1);
        LastHang = V.HangAct;
    }
    if (A->Busy() && Act != EDanglerAct::Flee) return;
    if (Speed > 25) {
        A->Loop(Clip(TEXT("T_Andar")), FMath::Clamp(Speed / 150, .6f, 2.6f), .25f, true);
        if (Act == EDanglerAct::Crawl && T > NextGrip) { NextGrip = T + FMath::FRandRange(.35, .8); Hear(TEXT("PenduradoTeto"), 4, Top, .75f); }
    } else A->Loop(Clip(TEXT("T_Parado")), 1, .5f);
}

bool AMartStage::Menace(const FVector& From, FVector& At) const {
    double Near2D = 1100;
    bool bAny = false;
    const auto Try = [&](const USkeletalMeshComponent* M) {
        if (!M || !M->IsVisible() || Apart(M->GetComponentLocation(), From) >= Near2D) return;
        Near2D = Apart(M->GetComponentLocation(), From);
        At = M->GetSocketLocation(TEXT("cabeca"));
        bAny = true;
    };
    Try(Guard); Try(Blind); Try(Lady); Try(Doll); Try(Hang); for (const auto& B : BeastSeen) if (B.Bodies.Num() && EBeastAct(B.Act) != EBeastAct::Roam) Try(B.Bodies[0]); // friends glancing at the ceiling are a warning
    return bAny;
}

const FVector* AMartStage::Prey(const FVector& From, float Reach) {
    double Near2D = Reach;
    bool bAny = false;
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) {
        const double Far = Apart(It->GetActorLocation(), From);
        if (It->IsHidden() || Far >= Near2D) continue;
        Near2D = Far;
        PreyAt = It->GetActorLocation() + FVector(0, 0, 25);
        bAny = true;
    }
    return bAny ? &PreyAt : nullptr;
}

void AMartStage::Perform(int32 Who) {
    const double T = GetWorld()->GetTimeSeconds();
    const float Step2 = GetWorld()->GetDeltaSeconds();
    FVector Voice = FVector::ZeroVector;
    for (ASkeletalMeshActor* Actor : Troupe) if (Actor && Actor->WasRecentlyRendered() && FCString::Atoi(*Actor->Tags.Last().ToString()) == Who) Voice = Actor->GetSkeletalMeshComponent()->GetSocketLocation(TEXT("cabeca"));
    for (ASkeletalMeshActor* Actor : Troupe) {
        auto* A = Actor ? Cast<UMartAnim>(Actor->GetSkeletalMeshComponent()->GetAnimInstance()) : nullptr;
        if (!A) continue;
        const bool bMe = FCString::Atoi(*Actor->Tags.Last().ToString()) == Who;
        A->Look(!bMe && !Voice.IsZero() ? &Voice : nullptr, 48, Step2);
        A->Mouth = bMe ? .25f + .6f * FMath::Abs(FMath::Sin(T * 9) * FMath::Sin(T * 3.7)) : 0;
        if (Actor->ActorHasTag(TEXT("DomGuaxin"))) A->Loop(Clip(!bMe ? TEXT("D_Sentado") : int32(T / 5) % 2 ? TEXT("D_Falar1") : TEXT("D_Falar2")), 1, .35f);
    }
}

// No blending while it is watched: it is wherever it is, in whatever pose, and it always was.
void AMartStage::ShowDoll(const AHappyMartState& State, float Dt) {
    if (!Doll) return;
    const auto& V = State.View;
    const auto Act = EMannequinAct(V.DollAct);
    const bool bHere = Act != EMannequinAct::Away && Act != EMannequinAct::Gone;
    if (Doll->IsVisible() != bHere) Doll->SetVisibility(bHere);
    if (!bHere) { LastDoll = V.DollAct; return; }
    const FVector Goal = World(V.DollAt.X, V.DollAt.Y), Was = Doll->GetComponentLocation();
    const bool bJump = Act == EMannequinAct::Pose || FVector::Dist(Goal, Was) > 200;
    Doll->SetWorldLocationAndRotation(bJump ? Goal : FMath::VInterpTo(Was, Goal, Dt, 13), FRotator(0, V.DollYaw - 90, 0));
    auto* A = Cast<UMartAnim>(Doll->GetAnimInstance());
    if (!A) return;
    const FVector Ear = Goal + FVector(0, 0, 130);
    if (V.DollAct != LastDoll || V.DollPose != LastPose) {
        if (Act == EMannequinAct::Pose) {
            A->Layers.Reset();
            A->Loop(Clip(*FString::Printf(TEXT("M_Pose%d"), V.DollPose)), 1, .01f);
            Hear(TEXT("ManequimPara"), 0, Ear, .8f);
        }
        if (Act == EMannequinAct::Loom) { A->Loop(Clip(TEXT("M_Assomar")), 1, .35f); Hear(TEXT("ManequimEstala"), 4, Ear, .5f); }
        if (Act == EMannequinAct::Strike) A->Once(Clip(TEXT("M_Golpe")), 1, .05f);
        LastDoll = V.DollAct;
        LastPose = V.DollPose;
    }
    if (Act == EMannequinAct::Stalk) {
        A->Loop(Clip(TEXT("M_Andar")), 1, .12f, true);
        if (A->Footfall()) Hear(TEXT("ManequimEstala"), 4, Ear, .45f);
    }
}

// Every night fewer lamps come on, always the same ones, and the air gets thicker.
void AMartStage::Age(int32 Night) {
    Aged = Night;
    const uint32 Dying = FMath::Min(4 * (Night - 1), 36);
    for (int32 i = Mains.Num() - 1; i >= 0; --i) if (Mains[i]) { // the tube and its light share a spot, so they die together
        const FVector P = Mains[i]->GetActorLocation();
        const uint32 Luck = GetTypeHash(FIntPoint(FMath::RoundToInt(P.X / 50), FMath::RoundToInt(P.Y / 50))) % 100;
        if (Luck >= Dying || P.Z < 300) continue;
        Mains[i]->SetActorHiddenInGame(true);
        Mains.RemoveAt(i);
    }
    for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It) It->GetComponent()->SetFogDensity(.03f + .005f * FMath::Min(Night - 1, 12));
}

// What happened on earlier nights is still on the floor, and he wrote down when.
void AMartStage::Etch(const TArray<int32>& Scars) {
    const auto All = UMartSave::Recall(Scars).scars;
    for (const auto& M : All) {
        const auto Kind = deubicho::EScar(M.kind);
        if (Kind == deubicho::EScar::Cart) continue;
        const FVector P = World(M.x, M.y);
        const float Turn = float(GetTypeHash(FIntPoint(M.x, M.y)) % 360);
        if (Kind == deubicho::EScar::Blood || Kind == deubicho::EScar::Fell) if (Stain) {
            auto* C = Prop(Stain);
            C->SetWorldLocationAndRotation(P + FVector(0, 0, .4f), FRotator(0, Turn, 0));
            C->SetWorldScale3D(FVector(Kind == deubicho::EScar::Fell ? 1.2f : .6f));
        }
        if (Kind == deubicho::EScar::Blood || Dock::FFloor::Den(deubicho::Walker::CellAt({double(M.x), double(M.y)}))) continue; // his own room needs no notes
        if (Kind == deubicho::EScar::Fell && Sign) Prop(Sign)->SetWorldLocationAndRotation(P + FRotator(0, Turn, 0).Vector() * 62, FRotator(0, Turn, 0));
        const auto Taken = [&](const deubicho::Scar& O) { return O.kind == int(deubicho::EScar::Taken) && FVector::Dist2D(P, World(O.x, O.y)) < 160; };
        if (Kind == deubicho::EScar::Fell && std::any_of(All.begin(), All.end(), Taken)) continue; // the later line says it all
        const FString Who = M.who < 6 ? FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + M.who])).ToUpper() : FString::Printf(TEXT("G%d"), M.who - 9);
        auto* T = NewObject<UTextRenderComponent>(this);
        T->SetupAttachment(RootComponent);
        T->RegisterComponent();
        T->SetWorldLocationAndRotation(P + FVector(0, 0, 2.6f), FRotator(90, M.y > 1000 ? -90 : 90, 0)); // flat on the floor, read from the middle of the store
        T->SetHorizontalAlignment(EHTA_Center);
        T->SetVerticalAlignment(EVRTA_TextCenter);
        T->SetWorldSize(17);
        T->SetTextRenderColor(FColor(225, 205, 170));
        T->SetText(FText::FromString((Kind == deubicho::EScar::Fell ? Who + TEXT(" CAIU AQUI") : Kind == deubicho::EScar::Taken ? TEXT("LEVEI ") + Who + TEXT(" DAQUI") : FString(TEXT("EU SEI DAQUI"))) + FString::Printf(TEXT("\nnoite %d"), M.night)));
    }
}

void AMartStage::Omen(uint8 What, const FVector& Where, uint8 Who) {
    const double T = GetWorld()->GetTimeSeconds();
    if (What == 2) {
        int32 Best = 0;
        for (int32 i = 1; i < FMart::Lockers; ++i) if (Apart(World(FMart::LockerAt[i].x, FMart::LockerAt[i].y), Where) < Apart(World(FMart::LockerAt[Best].x, FMart::LockerAt[Best].y), Where)) Best = i;
        if (Inside[Best] < 0) { Ajar[Best] = 3; Hear(TEXT("ArmarioAbre"), 0, World(FMart::LockerAt[Best].x, FMart::LockerAt[Best].y) + FVector(0, 0, 90), .9f, .7f); }
    }
    if (What == 3) { DimAt = Where; DimEnd = T + 2.6; Hear2D(TEXT("LuzCai"), 0, .5f); }
    if (What == 4) { GhostAt = Where; GhostWho = Who % 6; GhostLine = FMath::RandRange(0, 5); GhostEnd = T + 4; Hear(TEXT("GuaFeliz"), 2, Where, .9f, .72f); }
}

// A rope of points that only ever pulls, drawn as links. Cheap, and it cannot explode.
void AMartStage::Rattle(const AHappyMartState& State, float Dt) {
    if (!ChainLink) return;
    if (!Links) {
        Links = NewObject<UInstancedStaticMeshComponent>(this);
        Links->SetStaticMesh(ChainLink);
        Links->SetMobility(EComponentMobility::Movable);
        Links->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Links->SetupAttachment(RootComponent);
        Links->RegisterComponent();
        for (int32 i = 0; i < int32((Joints - 1) * 11 / Span); ++i) Links->AddInstance(FTransform::Identity);
        Cuff = Prop(Shackle);
        if (Coil && Guard->GetSkeletalMeshAsset()) { // slung over his shoulder all night, so everyone knows what it is for
            auto* C = NewObject<UStaticMeshComponent>(this);
            C->SetStaticMesh(Coil);
            C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            C->SetupAttachment(Guard, TEXT("peito"));
            C->SetRelativeTransform(FTransform(Guard->GetSkeletalMeshAsset()->GetComposedRefPoseMatrix(TEXT("peito"))).Inverse());
            C->RegisterComponent();
        }
        if (USoundBase* S = Noise(TEXT("CorrenteArrasta"))) Scraping = UGameplayStatics::SpawnSoundAttached(S, Guard, NAME_None, FVector(0, 0, 10), EAttachLocation::KeepRelativeOffset, false, .01f, 1, 0, Near);
    }
    const auto& V = State.View;
    const AMartRaccoon* Prize = nullptr;
    for (int32 i = 0; i < V.Crew.Num(); ++i) if (V.Crew[i].Status == int32(ECrewStatus::Captured) && V.Crew[i].Cell != V.Cage) Prize = Body(GetWorld(), i);
    if (bChained != (Prize != nullptr)) { bChained = Prize != nullptr; if (bChained) Hear(TEXT("CorrentePrende"), 0, GuardPos + FVector(0, 0, 40), 1); }
    const FVector Top = Prize ? Grip() : Guard->GetSocketLocation(TEXT("quadril")) + FRotator(0, GuardYaw, 0).RotateVector(FVector(-6, 24, 0));
    const float Each = Prize ? AMartRaccoon::Leash / (Joints - 1) : 11; // slack enough to scrape the floor behind him
    if (!bKnots || FVector::Dist(Knot[0], Top) > 400) { bKnots = true; for (int32 i = 0; i < Joints; ++i) Knot[i] = Knew[i] = Top - FVector(0, 0, FMath::Min(i * Each, Top.Z - 2)); }
    Dt = FMath::Clamp(Dt, .004f, .033f);
    for (int32 i = 1; i < Joints; ++i) {
        const FVector Go = (Knot[i] - Knew[i]) * (Knot[i].Z < 4 ? .8 : .985);
        Knew[i] = Knot[i];
        Knot[i] += Go - FVector(0, 0, 980 * Dt * Dt);
    }
    for (int32 n = 0; n < 12; ++n) {
        Knot[0] = Top;
        if (Prize) Knot[Joints - 1] = Prize->Shackled();
        for (int32 i = 1; i < Joints; ++i) {
            const FVector Gap = Knot[i] - Knot[i - 1];
            const double Long = Gap.Size();
            if (Long < Each || Long < .01) continue; // a chain does not push
            const FVector Fix = Gap * ((Long - Each) / Long);
            if (i == 1) Knot[i] -= Fix; else { Knot[i] -= Fix * .5; Knot[i - 1] += Fix * .5; }
        }
        for (int32 i = 1; i < Joints; ++i) Knot[i].Z = FMath::Max(Knot[i].Z, 1.6);
    }
    int32 At = 0;
    double Into = 0;
    for (int32 i = 0; i < Links->GetInstanceCount(); ++i) { // walk along the rope, one link every six centimetres
        while (At < Joints - 1 && Into >= FVector::Dist(Knot[At], Knot[At + 1])) { Into -= FVector::Dist(Knot[At], Knot[At + 1]); ++At; }
        if (At >= Joints - 1) { Links->UpdateInstanceTransform(i, FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), true, i + 1 == Links->GetInstanceCount(), true); continue; }
        const FVector Way = (Knot[At + 1] - Knot[At]).GetSafeNormal();
        Links->UpdateInstanceTransform(i, FTransform(FRotationMatrix::MakeFromX(Way).ToQuat() * FQuat(FVector::ForwardVector, i % 2 ? HALF_PI : 0), Knot[At] + Way * Into), true, i + 1 == Links->GetInstanceCount(), true);
        Into += Span;
    }
    Links->MarkRenderStateDirty();
    if (Cuff) {
        Cuff->SetVisibility(Prize != nullptr);
        if (Prize) Cuff->SetWorldLocationAndRotation(Knot[Joints - 1], (Knot[Joints - 2] - Knot[Joints - 1]).Rotation());
    }
    if (Scraping) Scraping->SetVolumeMultiplier(FMath::FInterpTo(Scraping->VolumeMultiplier, FMath::Clamp(GuardSpeed / 260, .01f, 1.f) * (Prize ? 1 : .55f), Dt, 6));
}

void AMartStage::ShowEvent(const AHappyMartState& State, float Dt) {
    using namespace deubicho;
    const auto& V = State.View;
    const auto What = EEvent(V.Event);
    const auto Part = EPhase(V.EventPhase);
    const double T = GetWorld()->GetTimeSeconds();
    const bool bLive = Part == EPhase::Live;
    EventAge += Dt;
    if (const int32 Now = V.Event * 4 + V.EventPhase; Now != LastEvent) {
        LastEvent = Now;
        EventAge = 0;
        if (Weather) { Weather->FadeOut(2.5f, 0); Weather = nullptr; }
        if (Jingle) { Jingle->FadeOut(.4f, 0); Jingle = nullptr; }
        const FVector Gate = At(FMart::Drop) + FVector(0, 0, 150);
        if (Part == EPhase::Omen) UGameplayStatics::PlaySound2D(this, Chime, .5f);
        if (What == EEvent::Flood && Part != EPhase::Leaving) Weather = UGameplayStatics::SpawnSound2D(this, Noise(TEXT("AguaSobe")), .5f);
        if (What == EEvent::Storm && Part != EPhase::Leaving) Weather = UGameplayStatics::SpawnSound2D(this, Noise(TEXT("ChuvaTelhado")), bLive ? .8f : .35f);
        if (What == EEvent::TorchesOut && bLive) Hear2D(TEXT("LanternaMorre"), 0, .8f);
        if (What == EEvent::ExitBlocked) Hear(Part == EPhase::Omen ? TEXT("CaminhaoRe") : TEXT("PortaoDesce"), 0, Gate, 1);
        if (What == EEvent::Stranger && Part == EPhase::Omen) Hear2D(TEXT("Psiu"), 0, .8f);
        if (What == EEvent::Contract && bLive) Hear2D(TEXT("ContratoCarimbo"), 0, .9f);
        if (What == EEvent::Impostor && Part == EPhase::Leaving && !DoublePos.IsZero()) { Hear(TEXT("ImpostorEstalo"), 0, DoublePos + FVector(0, 0, 60), 1); Sound(Scream, DoublePos + FVector(0, 0, 60), .8f, 1.6f); DimAt = DoublePos; DimEnd = T + 1.4; }
        if (What == EEvent::Promo && bLive && V.EventTarget >= 0) Jingle = UGameplayStatics::SpawnSoundAtLocation(this, Noise(TEXT("JingleOferta")), At(V.EventTarget) + FVector(0, 0, 130), FRotator::ZeroRotator, 1, 1, 0, Near);
    }
    const float Wet = What == EEvent::Flood ? V.EventPower : 0;
    Pool->SetVisibility(Wet > .01f);
    if (Wet > .01f) Pool->SetWorldLocation(At(Dock::At(0, 29, 18)) + FVector(0, 100, Wet * 34 + .6f * FMath::Sin(T * 1.3)));
    // Lightning: two strokes, then the thunder walks in.
    if (V.Flashes != LastFlash) { LastFlash = V.Flashes; FlashAt = T; ThunderAt = T + FMath::FRandRange(.25, 1.6); }
    const double Since = T - FlashAt;
    const float Stroke = What == EEvent::Storm && (Since < .09 || (Since > .16 && Since < .34)) ? 1 - float(Since) * 1.8f : 0;
    for (auto& L : Sky) L->SetIntensity(Soft() ? (What == EEvent::Storm ? 9000 * FMath::Exp(-float(Since) * 1.6f) : 0) : Stroke * 60000); // one slow glow for whoever asked for few flashes
    if (ThunderAt > 0 && T > ThunderAt) { ThunderAt = 0; Hear2D(TEXT("Trovao"), 3, 1); }
    // What blinks: the shelf on sale, the closed dock.
    const bool bSale = What == EEvent::Promo && bLive && V.EventTarget >= 0, bShut = What == EEvent::ExitBlocked && Part != EPhase::Leaving;
    Beacon->SetIntensity(bSale ? 1500 + 1100 * FMath::Sin(T * 7) : bShut ? 2600 * FMath::Max(0., FMath::Sin(T * 6)) : 0);
    if (bSale) { Beacon->SetWorldLocation(At(V.EventTarget) + FVector(0, 0, 150)); Beacon->SetLightColor(FLinearColor(1, .7f, .1f)); }
    if (bShut) { Beacon->SetWorldLocation(At(FMart::Drop) + FVector(0, 0, 300)); Beacon->SetLightColor(FLinearColor(1, .25f, .02f)); }
    // One raccoon too many.
    const bool bDouble = !V.DoubleAt.IsZero();
    if (bDouble) {
        if (!Double->IsVisible()) {
            DoublePos = V.DoubleAt;
            if (const auto* Real = Body(GetWorld(), V.EventTarget)) { // same animal, same hoodie, its own copy of the paint
                for (auto& B : Borrowed) if (B) B->DestroyComponent();
                Borrowed.Empty();
                AMartRaccoon::Tailor(Double, Real->Hero, this, &Borrowed);
            }
        }
        const FVector Was = DoublePos;
        DoublePos = Haul(DoublePos, V.DoubleAt, Dt, 9);
        const bool bWalks = FVector::Dist2D(Was, DoublePos) > 40 * Dt;
        Double->SetWorldLocationAndRotation(DoublePos, FRotator(0, V.DoubleYaw - 90, 0));
        if (auto* A = Cast<UMartAnim>(Double->GetAnimInstance())) { A->bAlive = false; A->Loop(Clip(bWalks ? TEXT("Andar") : TEXT("Parado")), bWalks ? .8f : .12f, .25f); } // it forgets to breathe, and to blink
    }
    Double->SetVisibility(bDouble, true);
    // Somebody behind the freezers, only eyes until a light finds him.
    const bool bThere = What == EEvent::Stranger && Part != EPhase::Quiet;
    if (bThere && !Stranger->IsVisible()) {
        Stranger->SetWorldLocationAndRotation(At(Dock::At(0, 32, 9)) + FVector(-60, 40, 0), FRotator(0, 130, 0));
        for (int32 m = 0; m < Stranger->GetNumMaterials(); ++m) if (auto* D = Stranger->CreateDynamicMaterialInstance(m)) D->SetVectorParameterValue(TEXT("Tinta"), FLinearColor(.01f, .01f, .012f));
        if (auto* A = Cast<UMartAnim>(Stranger->GetAnimInstance())) A->Loop(Clip(TEXT("FurtivoParado")), .6f);
    }
    Stranger->SetVisibility(bThere);
    for (int32 i = 0; i < 2; ++i) if (Stare[i]) {
        Stare[i]->SetVisibility(bThere && FMath::Frac(T * .23) > .04);
        if (bThere) Stare[i]->SetWorldLocation(Stranger->GetSocketLocation(TEXT("cabeca")) + Stranger->GetRightVector() * 13 + Stranger->GetForwardVector() * (i ? 3.6f : -3.6f) + FVector(0, 0, 7));
    }
}

// Two lies he tells. A friend's torch coming down a dark aisle, in his hand. And somebody standing there while the tubes blink awake.
void AMartStage::Trick(const AHappyMartState& State) {
    const auto& V = State.View;
    const float T = GetWorld()->GetTimeSeconds();
    int32 Now = 0;
    for (int32 i = 0; i < V.Crew.Num(); ++i) if (V.Crew[i].Status == int32(ECrewStatus::Captured) && V.Crew[i].Cell == V.Cage) {
        Now |= 1 << i;
        if (!(Jailed & 1 << i)) { Lost = i; LostAge = 0; UGameplayStatics::PlaySound2D(this, Chime, .5f); }
    }
    Jailed = Now;
    LostAge += GetWorld()->GetDeltaSeconds();
    const bool bLie = Now && !V.bPowered && V.Alert == int32(EFiscalState::Patrol) && V.GuardAct != uint8(EFiscalAct::Drag) && V.GuardAct != uint8(EFiscalAct::Taunt) && V.GuardAct != uint8(EFiscalAct::Slam); // both hands on the bars
    Decoy->SetVisibility(bLie);
    DecoyLens->SetVisibility(bLie);
    if (bLie) {
        const FRotator Way(-7 + 3 * FMath::Sin(T * 2.1f), GuardYaw + 9 * FMath::Sin(T * .8f), 0);
        const FVector At = GuardPos + FRotator(0, GuardYaw, 0).RotateVector(FVector(48, 20, 62)); // as low as a raccoon would carry it
        Decoy->SetWorldLocationAndRotation(At + Way.Vector() * 14, Way);
        DecoyLens->SetWorldLocationAndRotation(At, Way + FRotator(0, -90, 0));
    }
    const auto* PC = GetWorld()->GetFirstPlayerController();
    if (!Acting && V.bPowered && LitAt == T && ShiftAge > AHappyMartState::Opener && PC && PC->GetPawn() && PC->PlayerCameraManager && Apart(GuardPos, PC->GetPawn()->GetActorLocation()) > 1100 && FMath::FRand() < .6f) {
        const FVector From = PC->PlayerCameraManager->GetCameraLocation(), Ahead = PC->PlayerCameraManager->GetCameraRotation().Vector().GetSafeNormal2D();
        FHitResult Hit;
        const float Far = GetWorld()->LineTraceSingleByObjectType(Hit, From, From + Ahead * 1100, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.Distance - 70 : 1000;
        if (Far > 420) {
            Phantom->SetWorldLocationAndRotation((From + Ahead * Far) * FVector(1, 1, 0) + FVector(0, 0, Ground(PC->GetPawn()->GetActorLocation())), FRotator(0, Ahead.Rotation().Yaw + 90, 0)); // the model faces +Y
            if (auto* A = Cast<UMartAnim>(Phantom->GetAnimInstance())) A->Loop(Clip(TEXT("F_Espiar")), 1, .01f);
            PhantomEnd = T + 1.15f;
        }
    }
    if (!Acting) Phantom->SetVisibility(T < PhantomEnd && (Soft() || FMath::Frac(T * 5.5f) < .6f));
}

bool AMartStage::Soft() const { const auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController()); return PC && PC->bFewFlashes; }
// Sounds one after the other along a line: a chain passing, something walking over the ceiling.
void AMartStage::Along(const TCHAR* Name, int32 Variants, const FVector& From, const FVector& To, int32 Times, float Every, float Volume) {
    for (int32 i = 0; i < Times; ++i) {
        FTimerHandle Later;
        const FVector At = FMath::Lerp(From, To, i / float(FMath::Max(1, Times - 1)));
        GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this, Name, Variants, At, Volume] { Hear(Name, Variants, At, Volume, FMath::FRandRange(.92f, 1.06f)); }), .02f + i * Every, false);
    }
}

void AMartStage::Echoed(const deubicho::FTake& Take, const FVector& Where, float Loud, float Stop) {
    const auto Said = deubicho::FParrot::Ghost(Take.wave, Stop);
    if (Said.empty()) return;
    constexpr float Slower = .94f; // a little too low and a little too slow: him, and not him
    auto* W = NewObject<USoundWaveProcedural>(this);
    W->SetSampleRate(deubicho::FParrot::Rate);
    W->NumChannels = 1;
    W->Duration = float(Said.size()) / deubicho::FParrot::Rate;
    W->SoundGroup = SOUNDGROUP_Default;
    W->bLooping = false;
    W->QueueAudio(reinterpret_cast<const uint8*>(Said.data()), int32(Said.size() * sizeof(int16)));
    auto* Voice = UGameplayStatics::SpawnSoundAtLocation(this, W, Where, FRotator::ZeroRotator, Loud, Slower, 0, Near);
    if (!Voice) return;
    FTimerHandle Later; // a wave made by hand does not know that it has ended
    GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(Voice, [Voice] { Voice->Stop(); }), W->Duration / Slower + .4f, false);
}
// A friend on his feet and far enough for it to be true, or, when he plays alone, himself.
int32 AMartStage::Talker4(const AHappyMartState& State, int32 Me) const {
    const auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    const auto& Crew = State.View.Crew;
    const auto* Own = PC ? PC->GetPawn<AMartRaccoon>() : nullptr;
    if (!Own || !Crew.IsValidIndex(Me)) return -1;
    TArray<int32> Fit;
    bool bPeople = false;
    for (int32 i = 0; i < Crew.Num(); ++i) if (i != Me && Crew[i].bConnected && Crew[i].Bot < 0) {
        bPeople = true;
        const auto* Him = Body(GetWorld(), i);
        if (Him && Crew[i].Status < 2 && Apart(Him->GetActorLocation(), Own->GetActorLocation()) > 1500 && PC->Voice4(i, deubicho::ETake::Talk)) Fit.Add(i);
    }
    if (Fit.Num()) return Fit[FMath::RandRange(0, Fit.Num() - 1)];
    return !bPeople && PC->Voice4(Me, deubicho::ETake::Talk) ? Me : -1;
}
// Across the aisle in front of him, slack, as if somebody in the dark were hauling it in.
void AMartStage::Drag(float Age) {
    if (!Stray) return;
    const FVector Cross(-PrankWay.Y, PrankWay.X, 0);
    const int32 Many = Stray->GetInstanceCount();
    for (int32 i = 0; i < Many; ++i) {
        const float s = i * Span - 420 + FMath::Max(0.f, Age - 1.1f) * 190 * (1 + .5f * FMath::Sin(Age * 5)), Slack = 16 * FMath::Exp(-Age * .35f); // it lies there for a second, and then it goes taut
        const FVector Where = PrankAt + PrankWay * s + Cross * Slack * FMath::Sin(s * .021f + 1.3f) + FVector(0, 0, 2);
        const FVector Along4 = (PrankWay + Cross * Slack * .021f * FMath::Cos(s * .021f + 1.3f)).GetSafeNormal();
        Stray->UpdateInstanceTransform(i, FTransform(FRotationMatrix::MakeFromX(Along4).ToQuat() * FQuat(FVector::ForwardVector, i % 2 ? HALF_PI : 0), Where), true, i + 1 == Many, true);
    }
}

bool AMartStage::PhantomSeen(FVector& Where) const {
    if (!Phantom || !Phantom->IsVisible()) return false;
    Where = Phantom->GetComponentLocation();
    return true;
}

// Between one fright and the next the store is never empty: shoes that walk in the next aisle and stop, and eyes that were there.
void AMartStage::Haunt(const AHappyMartState& State, const AMartRaccoon& Me, const FVector& Eye, const FVector& Way, bool bQuiet) {
    const float T = GetWorld()->GetTimeSeconds();
    const FVector Here = Me.GetActorLocation(), Side(-Way.Y, Way.X, 0);
    for (int32 i = 0; i < Watchers; ++i) {
        auto& S = Stare[i];
        const FVector To = S.At - Eye, Flat(-To.GetSafeNormal().Y, To.GetSafeNormal().X, 0);
        const float Gap = float(To.Size()), Facing = float(To.GetSafeNormal() | Me.GetControlRotation().Vector());
        if (T < S.End - .12f && (Gap < 330 || Facing > (Me.bLamp ? .965f : .985f))) { S.Seen += GetWorld()->GetDeltaSeconds(); if (S.Seen > .22f) S.End = FMath::Min(S.End, T + .1f); } // caught: gone
        const float Age = T - S.From, Blink = FMath::Frac(Age * .37f + i * .4f) > .955f || Age < .05f ? .08f : 1.f, Shut = FMath::Clamp((S.End - T) / .1f, 0.f, 1.f);
        for (int32 k = 0; k < 2; ++k) if (auto* P = Pupil[i * 2 + k].Get()) {
            const bool bOn = T < S.End;
            if (P->IsVisible() != bOn) P->SetVisibility(bOn);
            if (!bOn) continue;
            const float Big = FMath::Clamp(Gap / 900, .8f, 1.8f);
            P->SetWorldLocationAndRotation(S.At + Flat * (k ? S.Wide : -S.Wide), (-To).Rotation());
            P->SetWorldScale3D(FVector(.012f, .045f, .038f * Blink * Shut + .001f) * Big);
        }
    }
    // Shut in a locker with him outside: he knocks, softly, as one does.
    const auto& Self = State.View.Crew[Me.Slot];
    if (Self.Locker >= 0 && !State.View.Outcome && T > NextKnock && Apart(GuardPos, Here) < 420) {
        NextKnock = T + FMath::FRandRange(25, 45);
        const FVector Door4 = Here + (GuardPos - Here).GetSafeNormal2D() * 45 + FVector(0, 0, 40);
        Along(TEXT("EscuroBatida"), 2, Door4, Door4, 3, .7f, .45f);
        FTimerHandle Later;
        GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this, Door4] { Hear(TEXT("EscuroRespira"), 2, Door4, .9f, .85f); }), 2.6f, false);
    }
    if (!bQuiet) { NextStare = FMath::Max(NextStare, T + 5); NextStroll = FMath::Max(NextStroll, T + 6); return; }
    if (T > NextStare) {
        NextStare = T + FMath::FRandRange(7, 16);
        for (int32 i = 0; i < 3; ++i) if (T > Stare[i].End) {
            for (int32 Try = 0; Try < 24; ++Try) { // beside what he is looking at, never on it, with nothing in between
                const float Turn = FMath::FRandRange(17, 38) * (FMath::RandBool() ? 1 : -1), Far = FMath::FRandRange(520, 1700);
                const FVector Spot4 = FVector(Here.X, Here.Y, 0) + Way.RotateAngleAxis(Turn, FVector::UpVector) * Far;
                const int32 c = CellOf(FVector(Spot4.X, Spot4.Y, Me.Feet().Z));
                if (c < 0 || Dock::Outside(c)) continue;
                const FVector Mark(Spot4.X, Spot4.Y, Ground(Here) + FMath::FRandRange(55, 215));
                FHitResult Hit;
                if (GetWorld()->LineTraceSingleByObjectType(Hit, Eye, Mark, FCollisionObjectQueryParams(ECC_WorldStatic))) continue;
                Stare[i] = {Mark, T, T + FMath::FRandRange(5, 10), 0, FMath::FRandRange(6, 10)};
                break;
            }
            break;
        }
    }
    if (T > NextStroll) { // never where he can see that there is nobody
        NextStroll = T + FMath::FRandRange(9, 20);
        const float Left = FMath::RandBool() ? 1 : -1, Aside = FMath::FRandRange(420, 900), Floor4 = Ground(Here);
        const FVector Lane = FVector(Here.X, Here.Y, Floor4) + Side * Left * Aside;
        switch (FMath::RandRange(0, 3)) {
        case 0: Along(TEXT("PassoPiso"), 4, Lane - Way * 700, Lane + Way * 300, 9, .56f, .75f); break;                                     // along with him, one aisle over
        case 1: Along(TEXT("PassoPiso"), 4, FVector(Here.X, Here.Y, Floor4) - Way * 1100, FVector(Here.X, Here.Y, Floor4) - Way * 330, 7, .62f, .8f); break; // from behind, and it stops
        case 2: Along(TEXT("PassoPiso"), 4, Lane + Way * 500, Lane - Way * 900, 13, .21f, .7f); break;                                      // it runs
        default: Along(TEXT("PassoPiso"), 4, Lane + FVector(0, 0, 380), Lane + FVector(0, 0, 380) - Side * Left * 2 * Aside, 8, .6f, .9f); break; // upstairs
        }
    }
}

void AMartStage::Fright(const AHappyMartState& State, float Dt) {
    const auto& V = State.View;
    const float T = GetWorld()->GetTimeSeconds();
    const auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    auto* Me = PC ? PC->GetPawn<AMartRaccoon>() : nullptr;
    const FVector Eye = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
    // What is already on stage goes on.
    if (Prank != deubicho::EScare::None) {
        if (!Me || !PC->PlayerCameraManager || V.Outcome || V.Alert == int32(EFiscalState::Chase)) EndPrank();
        else ShowPrank(*Me, Eye, PC->PlayerCameraManager->GetCameraRotation());
    }
    if (Acting) {
        const float Age = T - PhantomFrom;
        const FVector There = Phantom->GetComponentLocation();
        if (Acting == 4 && Me && Age > .4f && (Me->IsRunning() || Apart(There, Me->GetActorLocation()) < 170)) { // he only wanted to see who runs
            Acting = 5;
            PhantomEnd = T + .8f;
            Phantom->SetWorldRotation(FRotator(0, (Eye - There).Rotation().Yaw - 90, 0));
            if (auto* A = Cast<UMartAnim>(Phantom->GetAnimInstance())) A->Once(Clip(TEXT("F_Perceber")), 1.3f, .06f);
            Hear(TEXT("FiscalFareja"), 0, There + FVector(0, 0, 170), 1);
            Me->Startle(1);
        }
        if (Acting > 3 && T > PhantomEnd) Omen(3, There, 0); // the lamps dip, and the place is empty
        if (Acting == 2) Phantom->AddWorldOffset(PhantomGo * Dt);
        if (Acting == 3) Phantom->SetVisibility(Age > 1.25f && Age < 1.6f);
        if (Acting == 6) Phantom->SetVisibility(Age > .85f && Age < 1.34f);
        const bool bStared = Acting == 1 && Age > .5f && PC && FVector::DotProduct(PC->GetControlRotation().Vector().GetSafeNormal2D(), (Phantom->GetComponentLocation() - Eye).GetSafeNormal2D()) > .985f;
        if (bStared) PhantomEnd = FMath::Min(PhantomEnd, T + .7f); // the glass lets him stay a little // looked at, he is not there any more
        if (T > PhantomEnd || V.Alert == int32(EFiscalState::Chase)) { Phantom->SetVisibility(false); Acting = 0; }
    }
    for (int32 i = 0; i < 2; ++i) if (Slit[i]) Slit[i]->SetVisibility(T < SlitEnd && !(SlitEnd - T > .9f && SlitEnd - T < 1.02f)); // it blinks, once
    if (Me && V.Crew.IsValidIndex(PC->GetSlot())) Haunt(State, *Me, Eye, PC->GetControlRotation().Vector().GetSafeNormal2D(), !V.Outcome && V.Alert == 0 && !Acting && Prank == deubicho::EScare::None && V.Crew[PC->GetSlot()].Status < 2 && PC->GetViewTarget() == Me && (ShiftAge < AHappyMartState::Opener || Nerves.wait > 9)); // from the first minute
    if (!Me || V.Outcome || !V.Crew.IsValidIndex(PC->GetSlot()) || ShiftAge < AHappyMartState::Opener) return;
    if (Unnerved != V.Night) { Unnerved = V.Night; Nerves.Start(uint32(V.Night * 7919 + PC->GetSlot() * 131 + FMath::Rand()), V.Hardness); }
    const auto& Mine = V.Crew[PC->GetSlot()];
    const bool bBehindBars = Mine.Status == int32(ECrewStatus::Captured) && Mine.Cell == V.Cage;
    if (bBehindBars) FreedAt = T;
    static constexpr int32 Greens = Dock::Named("Hortifrúti"), Tills = Dock::Named("Caixa 07"), Watch4 = Dock::Named("Segurança");
    const int32 Stands = CellOf(Me->Feet()), Sector = Dock::SectorOf(Stands);
    deubicho::FScareNow N;
    N.calm = (Mine.Status < 2 || bBehindBars) && Mine.Locker < 0 && V.Alert == 0 && !Acting && Prank == deubicho::EScare::None && Virus < 0 && !V.Event && PC->GetViewTarget() == Me;
    N.running = Me->IsRunning();
    N.hiding = Mine.Locker >= 0 || Mine.bHidden;
    N.hunted = V.Alert == int32(EFiscalState::Chase);
    const auto Cue4 = [&](bool bIs, unsigned Bit) { if (bIs) N.at |= Bit; };
    Cue4(bBehindBars, deubicho::ECue::Caged);
    Cue4(!bBehindBars && T - FreedAt < 12, deubicho::ECue::Freed);
    Cue4(Me->GetVelocity().Size2D() > 60, deubicho::ECue::Moving);
    Cue4(Stands >= 0 && Dock::FFloor{}.Shelf(Stands) >= 0, deubicho::ECue::Shelf);
    Cue4(Me->bLamp && Me->GetMesh()->bOwnerNoSee && FRotator::NormalizeAxis(PC->GetControlRotation().Pitch) < -28, deubicho::ECue::LowTorch); // bOwnerNoSee: he looks out of his own eyes
    Cue4(Sector == Greens, deubicho::ECue::Fruit);
    Cue4(Sector == Tills, deubicho::ECue::Till);
    Cue4(Sector == Tills || Sector == Watch4, deubicho::ECue::Screen);
    N.dark = !V.bPowered;
    if (N.hunted) ChasedAt = T;
    Cue4(!N.hunted && T - ChasedAt > 20 && T - ChasedAt < 50, deubicho::ECue::Shaken);
    Cue4(Talker4(State, PC->GetSlot()) >= 0, deubicho::ECue::Voices);
    N.fiscal = Apart(GuardPos, Me->GetActorLocation()) / 100;
    N.hour = (V.Hour - 23) / 7;
    N.alone = true;
    for (int32 i = 0; i < V.Crew.Num(); ++i) if (i != PC->GetSlot() && V.Crew[i].Status < 2) {
        N.friends = true;
        if (const auto* Him = Body(GetWorld(), i)) N.alone &= Apart(Him->GetActorLocation(), Me->GetActorLocation()) > 800;
    }
    if (const auto What = Nerves.Step(N, Dt); What != deubicho::EScare::None && !Frighten(What, State)) Nerves.wait = 3;
}

bool AMartStage::Frighten(deubicho::EScare What, const AHappyMartState& State) {
    using deubicho::EScare;
    const auto& V = State.View;
    const float T = GetWorld()->GetTimeSeconds();
    const auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    auto* Me = PC ? PC->GetPawn<AMartRaccoon>() : nullptr;
    if (!Me || !PC->PlayerCameraManager) return false;
    if (Prank != EScare::None) EndPrank(); // only when forced from the console
    const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(), Here = Me->GetActorLocation(), Way = PC->GetControlRotation().Vector().GetSafeNormal2D(), Side(-Way.Y, Way.X, 0);
    const auto Clear = [&](const FVector& To) { FHitResult Hit; return !GetWorld()->LineTraceSingleByObjectType(Hit, Eye, To, FCollisionObjectQueryParams(ECC_WorldStatic)); };
    // An open tile he can see, somewhere ahead. -1 when the shelves are in the way.
    const auto Spot = [&](float Nearest, float Farthest, float Narrow) {
        TArray<int32> Fit;
        const Dock::FFloor Floor;
        for (int32 c = 0; c < Dock::Count; ++c) if (Floor.Open(c) && Floor.Tile(c) != 'H' && Dock::Floor(c) == Dock::Floor(CellOf(Me->Feet()))) {
            const FVector To = At(c) - Eye;
            if (To.Size2D() > Nearest && To.Size2D() < Farthest && (To.GetSafeNormal2D() | Way) > Narrow && Clear(At(c) + FVector(0, 0, 190))) Fit.Add(c);
        }
        return Fit.Num() ? Fit[FMath::RandRange(0, Fit.Num() - 1)] : -1;
    };
    const auto Enter = [&](int32 As, const FVector& Where, float Yaw, const TCHAR* Doing, float Long) {
        Acting = As;
        PhantomFrom = T;
        PhantomEnd = T + Long;
        Phantom->SetWorldLocationAndRotation(FVector(Where.X, Where.Y, Ground(Here)), FRotator(0, Yaw - 90, 0)); // the model faces +Y
        if (auto* A = Cast<UMartAnim>(Phantom->GetAnimInstance())) A->Loop(Clip(Doing), 1, .01f);
        Phantom->SetVisibility(As != 3);
    };
    const auto Whisper = [&](const FString& Said) { Murmur = Said; MurmurEnd = T + 2.6; };
    // The front of the closest shelf ahead: where the boxes really begin, and the way from there to his eyes.
    FVector Out = FVector::ZeroVector, Back = FVector::ZeroVector;
    const auto Front = [&](float Nearest, float Farthest, float Narrow, float Wide) {
        int32 Best = -1;
        for (int32 c = 0; c < Dock::Count; ++c) if (Dock::FFloor{}.Tile(c) == '#' && Dock::Floor(c) == Dock::Floor(CellOf(Me->Feet()))) {
            const FVector To = At(c) - Eye;
            const double Ahead = To.GetSafeNormal2D() | Way;
            if (To.Size2D() > Nearest && To.Size2D() < Farthest && Ahead > Narrow && Ahead < Wide && (Best < 0 || To.Size2D() < FVector::Dist2D(At(Best), Eye))) Best = c;
        }
        if (Best < 0) return false;
        FHitResult Hit;
        const FVector Mark = At(Best) + FVector(0, 0, 104);
        Out = GetWorld()->LineTraceSingleByObjectType(Hit, Eye, Mark, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.ImpactPoint : Mark;
        Back = (Eye - Out).GetSafeNormal();
        return true;
    };
    const auto Begin4 = [&](UStaticMesh* Mesh, float Long) {
        Prank = What;
        PrankFrom = T;
        PrankEnd = T + Long;
        PrankStep = 0;
        if (!Mesh) return;
        if (!PrankToy) PrankToy = Prop(Mesh);
        PrankToy->SetStaticMesh(Mesh);
        PrankToy->SetWorldScale3D(FVector(1));
        PrankToy->SetVisibility(false); // until ShowPrank has put it somewhere
    };
    const auto Hum4 = [&](const FVector& Where, float Volume, float Pitch) {
        if (USoundBase* S = Noise(TEXT("RodaCarrinho"))) PrankHum = UGameplayStatics::SpawnSoundAtLocation(this, S, Where, FRotator::ZeroRotator, Volume, Pitch, 0, Near);
        return PrankHum != nullptr;
    };
    float Shock = 0;
    switch (What) {
    case EScare::Peek: {
        const int32 c = Spot(1100, 2500, .86f);
        if (c < 0) return false;
        Enter(1, At(c), (Eye - At(c)).Rotation().Yaw, TEXT("F_Imovel"), 4);
        break;
    }
    case EScare::Crossing: {
        const int32 c = Spot(900, 2200, .93f);
        if (c < 0) return false;
        PhantomGo = Side * (FMath::RandBool() ? 620 : -620);
        Enter(2, At(c) - PhantomGo * .55f, PhantomGo.Rotation().Yaw, TEXT("F_Quadrupede"), 1.1f);
        Along(TEXT("PassoPiso"), 4, At(c) - PhantomGo * .5f, At(c) + PhantomGo * .6f, 7, .13f, 1);
        Shock = .6f;
        break;
    }
    case EScare::TorchDies: {
        if (!Me->bLamp) return false;
        const int32 c = Spot(520, 900, .93f);
        if (c < 0) return false;
        BlindFrom = T;
        BlindEnd = T + 1.25;
        Hear2D(TEXT("LanternaMorre"), 0, .9f);
        Enter(3, At(c), (Eye - At(c)).Rotation().Yaw, TEXT("F_Imovel"), 1.9f);
        Shock = 1;
        break;
    }
    case EScare::Face: { // black, and when the torch comes back he is on all fours with his nose on the lens
        if (!Me->bLamp || !Clear(Here + Way * 260) || !Clear(Here + Way * 260 + Side * 45) || !Clear(Here + Way * 260 - Side * 45)) return false;
        BlindFrom = T;
        BlindEnd = T + .9;
        Hear2D(TEXT("LanternaMorre"), 0, .9f);
        Enter(6, Here + Way * 185, (-Way).Rotation().Yaw, TEXT("F_Quadrupede"), 1.4f);
        Phantom->SetVisibility(false);
        FTimerHandle Later;
        GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this] {
            Hear2D(TEXT("FiscalAgarra"), 0, 1); Hear2D(TEXT("Baque"), 0, .8f);
            if (const auto* Mine4 = GetWorld()->GetFirstPlayerController()) if (auto* Him = Mine4->GetPawn<AMartRaccoon>()) Him->Startle(1);
        }), .87f, false);
        break;
    }
    case EScare::Borrowed: { // a friend's own voice, from where he is not. Alone in the store: his
        const int32 Whose = Talker4(State, PC->GetSlot());
        const auto* Take = PC->Voice4(Whose, FMath::RandRange(0, 2) ? deubicho::ETake::Talk : deubicho::ETake::Scream);
        if (!Take) return false;
        Echoed(*Take, Here - Way * FMath::RandRange(Whose == PC->GetSlot() ? 260 : 600, Whose == PC->GetSlot() ? 420 : 1100) + Side * FMath::RandRange(-500, 500) + FVector(0, 0, 40), Whose == PC->GetSlot() ? .6f : .95f);
        break;
    }
    case EScare::Cut: {
        PrankAt = Here + Side * (FMath::RandBool() ? 900 : -900) + Way * FMath::RandRange(-500, 300);
        const int32 Whose = Talker4(State, PC->GetSlot());
        const auto* Take = Whose >= 0 ? PC->Voice4(Whose, deubicho::ETake::Scream) : nullptr;
        if (Take) Echoed(*Take, PrankAt, 1, .55f);
        else {
            static const TCHAR* Pleas[] = {TEXT("FalaBandit27"), TEXT("FalaChonky20"), TEXT("FalaSneaky19"), TEXT("FalaSparky17")}; // ME AJUDA! See Rules/Voices.h
            USoundBase* S = Noise(Pleas[(Me->Hero + FMath::RandRange(1, 3)) % 4]);
            auto* Cry = S ? UGameplayStatics::SpawnSoundAtLocation(this, S, PrankAt, FRotator::ZeroRotator, 1, .97f, 0, Near) : nullptr;
            if (!Cry) return false;
            FTimerHandle Later;
            GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(Cry, [Cry] { Cry->FadeOut(.03f, 0); }), .52f, false);
        }
        Begin4(nullptr, 9);
        break;
    }
    case EScare::Double: { // somebody he knows, with his back to him
        const int32 c = Raccoon ? Spot(700, 1500, .8f) : -1;
        if (c < 0) return false;
        Stuff((Me->Hero + FMath::RandRange(1, 3)) % 4);
        PrankAt = At(c);
        PrankDoll->SetWorldLocationAndRotation(FVector(PrankAt.X, PrankAt.Y, Ground(Here)), FRotator(0, (PrankAt - Eye).Rotation().Yaw - 90, 0));
        if (auto* A = Cast<UMartAnim>(PrankDoll->GetAnimInstance())) { A->bAlive = false; A->Loop(Clip(TEXT("Parado")), .25f, .01f); }
        PrankDoll->SetVisibility(true, true);
        Begin4(nullptr, 14);
        break;
    }
    case EScare::FalseEscape: // heavy steps that go away. He did not
        Along(TEXT("PassoPiso"), 4, Here - Way * 500, Here - Way * 1900, 9, .58f, 1);
        Begin4(nullptr, 11);
        break;
    case EScare::LiveChain: {
        const int32 c = ChainLink ? Spot(380, 800, .9f) : -1;
        if (c < 0) return false;
        if (!Stray) {
            Stray = NewObject<UInstancedStaticMeshComponent>(this);
            Stray->SetStaticMesh(ChainLink);
            Stray->SetMobility(EComponentMobility::Movable);
            Stray->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Stray->SetupAttachment(RootComponent);
            Stray->RegisterComponent();
            for (int32 i = 0; i < int32(840 / Span); ++i) Stray->AddInstance(FTransform::Identity);
        }
        PrankAt = FVector(At(c).X, At(c).Y, Ground(Here));
        PrankWay = Side * (FMath::RandBool() ? 1 : -1);
        Begin4(nullptr, 7);
        if (USoundBase* S = Noise(TEXT("CorrenteArrasta"))) PrankHum = UGameplayStatics::SpawnSoundAtLocation(this, S, PrankAt, FRotator::ZeroRotator, .01f, 1, 0, Near);
        Drag(0);
        Stray->SetVisibility(true);
        break;
    }
    case EScare::Dread: // behind the bars: it comes, it runs the chain along them, it breathes, and there it is
        PrankAt = At(V.Cage);
        PrankAt.Z = Ground(Here);
        PrankWay = Way.GetAbs().X > Way.GetAbs().Y ? FVector(FMath::Sign(Way.X), 0, 0) : FVector(0, FMath::Sign(Way.Y), 0); // the side he is looking out of
        Along(TEXT("CorrenteTilinta"), 4, PrankAt + PrankWay * 1100, PrankAt + PrankWay * 190, 6, .62f, .9f);
        Begin4(nullptr, 12);
        break;
    case EScare::Called: {
        const int32 Sector4 = Dock::SectorOf(CellOf(Me->Feet()));
        if (Sector4 < 0) return false;
        Hear2D(TEXT("ChamadaErrada"), 0, .6f);
        Whisper(FString::Printf(TEXT("%s, %s. Obrigado por esperar."), UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[V.Crew[PC->GetSlot()].Hero % 4]]), UTF8_TO_TCHAR(Dock::Planta::Sectors[Sector4].name)));
        MurmurEnd = T + 5;
        break;
    }
    case EScare::Flock: { // every pair there is, at once, all round what he is looking at
        int32 Open4 = 0;
        for (auto& S : Stare) for (int32 Try = 0; Try < 30; ++Try) {
            const FVector Mark = FVector(Here.X, Here.Y, Ground(Here) + FMath::FRandRange(40, 260)) + Way.RotateAngleAxis(FMath::FRandRange(-34, 34), FVector::UpVector) * FMath::FRandRange(600, 1600);
            if (!Clear(Mark)) continue;
            S = {Mark, T + FMath::FRandRange(0, .5f), T + 3.1f, -99, FMath::FRandRange(6, 11)}; // -99: looking back does not close these
            ++Open4;
            break;
        }
        if (Open4 < 6) { for (auto& S : Stare) S.End = 0; return false; }
        Mute = T + 3;
        FTimerHandle Later;
        GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this, Here] { Omen(3, Here, 0); }), 3.05f, false);
        break;
    }
    case EScare::Shelf: {
        if (!Slit[0] || !Slit[1] || !Front(260, 900, .78f, .965f)) return false;
        for (int32 i = 0; i < 2; ++i) Slit[i]->SetWorldLocationAndRotation(Out + Back * 3 + Side * (i ? 8 : -8), Back.Rotation());
        SlitEnd = T + 2.3f;
        break;
    }
    case EScare::Locker: Omen(2, Here, 0); break;
    case EScare::ChainPass: Along(TEXT("CorrenteTilinta"), 4, Here - Way * 420 - Side * 700, Here - Way * 420 + Side * 700, 6, .55f, .9f); break;
    case EScare::Steps: Along(TEXT("PenduradoTeto"), 4, Here - Way * 500 + FVector(0, 0, 330), Here + Way * 700 + FVector(0, 0, 330), 5, .42f, 1); break;
    case EScare::Sniff: Hear(TEXT("FiscalFareja"), 0, Eye - Way * 55 + Side * 22, .8f); Shock = .3f; break;
    case EScare::Name: Hear(TEXT("EscuroSussurro"), 3, Eye - Way * 70 - Side * 40, .7f); Whisper(FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[V.Crew[PC->GetSlot()].Hero % 4]])).ToLower() + TEXT("...")); break;
    case EScare::Register: Hear(TEXT("CartaoPonto"), 0, At(Dock::At(0, 31, 32)) + FVector(0, 0, 100), 1); Whisper(TEXT("Caixa 3 livre. Próximo.")); break;
    case EScare::Silence: {
        Mute = T + 4.2;
        FTimerHandle Later;
        const FVector Behind = Here - Way * 520;
        GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this, Behind] { Hear(TEXT("Baque"), 0, Behind, 1, .8f); }), 3.7f, false);
        break;
    }
    case EScare::CanDrop: Hear(TEXT("EscuroLata"), 2, Here + Side * (FMath::RandBool() ? 460 : -460) + Way * 150, 1); break;
    case EScare::Friend: {
        TArray<int32> Others;
        for (int32 i = 0; i < V.Crew.Num(); ++i) if (i != PC->GetSlot() && V.Crew[i].Status < 2) Others.Add(deubicho::Heroes[V.Crew[i].Hero % 4]);
        if (Others.IsEmpty()) return false;
        Omen(4, Here - Way * 620 + Side * FMath::RandRange(-300, 300), uint8(Others[FMath::RandRange(0, Others.Num() - 1)]));
        break;
    }
    case EScare::Glass: { // outside, against the street lamps, looking in
        const FVector Door4 = At(Dock::At(0, 30, 37)); // the car park side of the tills
        const FVector Pane(FMath::Clamp(Here.X + Way.X * 300, Door4.X - 1500, Door4.X + 1500), Door4.Y, 0);
        if (Way.Y < .75f || Apart(Pane, Here) > 1600) return false;
        Enter(1, Pane, -90, TEXT("F_Grade"), 3.2f);
        break;
    }
    case EScare::Tv: Hear(TEXT("TvLiga"), 0, Here + Way * 600 + FVector(0, 0, 220), .7f); break;
    case EScare::Speaker: Hear2D(TEXT("ChamadaErrada"), 0, .6f); Whisper(TEXT("Atenção, clientes: tem um guaxinim na loja. Repito: um guaxinim.")); break;
    case EScare::Psst: Hear(TEXT("Psiu"), 0, Here + Side * (FMath::RandBool() ? 320 : -320), .8f); break;
    case EScare::Neck: Hear(TEXT("ManequimEstala"), 4, Eye - Way * 90, .7f); Shock = .3f; break;
    case EScare::CartBack: {
        FHitResult Hit;
        const FVector From = Here - Way * 60;
        const float Room = GetWorld()->LineTraceSingleByObjectType(Hit, From, From - Way * 900, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.Distance - 70 : 900;
        if (Room < 380 || !Cart || !Hum4(From - Way * Room, .9f, .9f)) return false;
        PrankWay = Way * Room;
        PrankAt = From - Way * 50; // half a cart from his back
        Begin4(Cart, 7);
        break;
    }
    case EScare::BentWheel:
        PrankWay = Side * (FMath::RandBool() ? 430 : -430);
        if (!Hum4(Here + PrankWay, .8f, 1.25f)) return false;
        Begin4(nullptr, 7);
        break;
    case EScare::Behind: Begin4(nullptr, 7); break;
    case EScare::Tug:
    case EScare::Gloves:
        if (!Paws.IsValidIndex(Me->Hero) || !Paws[Me->Hero] || !Front(60, 330, .7f, 1.1f)) return false;
        PrankAt = Out;
        PrankWay = Back.GetSafeNormal2D();
        if (What == EScare::Gloves) Begin4(nullptr, 2.6f);
        else {
            if (Food.IsEmpty()) return false;
            Begin4(Food[FMath::RandRange(0, Food.Num() - 1)], 1.3f);
            PrankToy->SetWorldScale3D(FVector(1.9f)); // as the loose ones, see AMartProp
            Hear(TEXT("ImpSaco"), 2, Out, .9f);
            Shock = .4f;
        }
        break;
    case EScare::ThirdPaw:
        if (!Paws.IsValidIndex(Me->Hero) || !Paws[Me->Hero]) return false;
        Begin4(nullptr, .14f);
        Shock = .3f;
        break;
    case EScare::Mirror: {
        if (Screens.IsEmpty()) WireScreens();
        int32 Best = -1;
        for (int32 i = 0; i < Panes.Num() && i < Screens.Num(); ++i) {
            const FVector P = Screens[i].GetLocation(), To = P - Eye, Face4 = Screens[i].GetRotation().GetForwardVector();
            if (FMath::Abs(To.Z) < 300 && To.Size() < 620 && (To.GetSafeNormal() | Face4) < -.35 && (To.GetSafeNormal2D() | Way) > .6 && Clear(P + Face4 * 8) && (Best < 0 || To.Size() < (Screens[Best].GetLocation() - Eye).Size())) Best = i;
        }
        if (Best < 0 || !Portrait || !Sitter || !Raccoon) return false;
        Stuff(Me->Hero);
        PrankDoll->SetWorldLocationAndRotation(Sitter->GetComponentLocation() + FVector(18, 75, 0), FRotator::ZeroRotator); // in front of him, both towards the lens
        if (auto* A = Cast<UMartAnim>(PrankDoll->GetAnimInstance())) { A->bAlive = true; A->Loop(Clip(TEXT("Parado")), 1, .01f); }
        Portrait->ShowOnlyComponent(PrankDoll);
        Portrait->FOVAngle = 46;
        PrankPane = Best;
        Begin4(nullptr, 3.6f);
        Hear(TEXT("TvLiga"), 0, Screens[Best].GetLocation(), .35f);
        break;
    }
    case EScare::Scale:
        if (!Front(120, 700, .7f, 1.1f)) return false;
        if (!PrankText) {
            PrankText = NewObject<UTextRenderComponent>(this);
            PrankText->SetupAttachment(RootComponent);
            PrankText->RegisterComponent();
            PrankText->SetHorizontalAlignment(EHTA_Center);
            PrankText->SetVerticalAlignment(EVRTA_TextCenter);
            PrankText->SetWorldSize(12);
            PrankText->SetTextRenderColor(FColor(255, 70, 40));
        }
        PrankText->SetWorldLocationAndRotation(Out + Back * 5, FRotator(0, Back.Rotation().Yaw, 0));
        Begin4(nullptr, 4.5f);
        break;
    case EScare::Belt: { // the belt of a till, found from the screen on the same model
        int32 Best = -1;
        if (Screens.IsEmpty()) WireScreens();
        for (int32 k = 0; k < Screens.Num(); ++k) {
            const FVector To = Screens[k].GetLocation() - Eye;
            if (FMath::Abs(To.Z) < 300 && To.Size2D() < 700 && (To.GetSafeNormal2D() | Way) > .55 && Clear(Screens[k].TransformPositionNoScale(FVector(23, -110, 25))) && (Best < 0 || To.Size2D() < FVector::Dist2D(Screens[Best].GetLocation(), Eye))) Best = k;
        }
        if (Best < 0 || !Wardrobe.IsValidIndex(0) || !Wardrobe[0]) return false;
        PrankAt = Screens[Best].TransformPositionNoScale(FVector(23, -178, -9));
        PrankWay = Screens[Best].TransformPositionNoScale(FVector(23, -38, -9)) - PrankAt;
        Hum4(PrankAt, .3f, .6f);
        Begin4(Wardrobe[0], 9);
        break;
    }
    case EScare::Padlock: {
        const FVector Cell4 = At(V.Cage >= 0 ? V.Cage : Dock::Planta::Cage);
        if (!Shackle || Apart(Cell4, Here) > 1400) return false;
        PrankAt = Cell4 + FVector(88, 99, 95); // where the door meets the bars, see ShowItems
        Begin4(Shackle, 7);
        PrankToy->SetWorldScale3D(FVector(2.2f));
        Hear(TEXT("GradeBate"), 2, PrankAt, .8f);
        Hear(TEXT("CorrentePrende"), 0, PrankAt, .9f);
        Shock = .3f;
        break;
    }
    case EScare::Plush: {
        if (!Raccoon) return false;
        FVector Seat4 = Here + Way * 85;
        if (CellOf(Me->Feet()) == V.Cage) { const FVector Cell4 = At(V.Cage); Seat4 = FVector(FMath::Clamp(Seat4.X, Cell4.X - 66, Cell4.X + 66), FMath::Clamp(Seat4.Y, Cell4.Y - 66, Cell4.Y + 66), 0); } // on his side of the bars
        Stuff((Me->Hero + FMath::RandRange(1, 3)) % 4);
        PrankDoll->SetRelativeScale3D(PrankDoll->GetRelativeScale3D() * .45f);
        PrankDoll->SetWorldLocationAndRotation(FVector(Seat4.X, Seat4.Y, Ground(Here) - 10), FRotator(0, (Here - Seat4).Rotation().Yaw - 90, 0)); // the clip sits on something: this puts the seat on the floor
        if (auto* A = Cast<UMartAnim>(PrankDoll->GetAnimInstance())) { A->bAlive = false; A->Loop(Clip(Clip(TEXT("Sentado")) ? TEXT("Sentado") : TEXT("FurtivoParado")), 0, .01f); }
        Begin4(nullptr, 9);
        Omen(3, Here, 0);
        BlindFrom = T;
        BlindEnd = T + .9;
        break;
    }
    case EScare::Waiting: {
        const int32 c = Spot(350, 1100, .55f);
        if (c < 0) return false;
        Enter(4, At(c), (At(c) - Eye).Rotation().Yaw, TEXT("F_Imovel"), 9);
        break;
    }
    default: return false;
    }
    if (Shock > 0) {
        Me->Startle(Shock);
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (*It != Me && Apart(It->GetActorLocation(), Here) < 600) It->Startle(Shock);
    }
    UE_LOG(LogTemp, Display, TEXT("SUSTO %s"), UTF8_TO_TCHAR(deubicho::ScareTable[int32(What)].name));
    return true;
}

void AMartStage::Stuff(int32 Who) {
    if (!PrankDoll) PrankDoll = Monster(Raccoon, 1);
    for (auto& H : PrankHats) if (H) H->DestroyComponent();
    PrankHats.Empty();
    AMartRaccoon::Tailor(PrankDoll, Who, this, &PrankHats);
    PrankDoll->SetVisibility(false, true); // the cap too
}
void AMartStage::Grope(const AMartRaccoon& Me, const FVector& From, const FQuat& Facing, const FVector& Left, const FVector& Right, float Shut, bool bOne) {
    USkeletalMesh* Own = Paws[Me.Hero];
    if (!PrankArms) {
        PrankArms = Monster(Own, 1, true);
        PrankArms->SetForcedLOD(1);
        PrankArms->SetCastShadow(false);
        PrankArms->BoundsScale = 4;
        PrankArms->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    }
    if (PrankArms->GetSkeletalMeshAsset() != Own) PrankArms->SetSkeletalMesh(Own);
    static const FVector Neck(0, 4, 84); // the same sums as AMartRaccoon::Peer
    const double Tall4 = Me.GetMesh()->GetRelativeScale3D().Z;
    const FQuat Turn = Facing * FRotator(0, -90, 0).Quaternion(); // the model looks along +Y
    PrankArms->SetWorldScale3D(FVector(Tall4));
    PrankArms->SetWorldLocationAndRotation(From - Turn.RotateVector(Neck) * Tall4, Turn);
    if (auto* A = Cast<UMartAnim>(PrankArms->GetAnimInstance())) {
        A->bPaws = true;
        A->bLone = bOne;
        for (int32 s = 0; s < 2; ++s) { // nobody ticks this one: the prank is the only hand in it
            auto& P = A->PawLife.out.paw[s];
            const FVector& Goal = s ? Right : Left;
            for (int32 i = 0; i < 3; ++i) P.pos[i] = float(Goal[i]);
            for (float& C : P.curl) C = Shut;
        }
    }
    PrankArms->SetVisibility(true);
}
void AMartStage::EndPrank() {
    Prank = deubicho::EScare::None;
    if (PrankToy) PrankToy->SetVisibility(false);
    if (PrankArms) PrankArms->SetVisibility(false);
    if (PrankDoll) PrankDoll->SetVisibility(false, true);
    if (PrankText) PrankText->SetVisibility(false);
    if (Flare) Flare->SetIntensity(0);
    if (Stray) Stray->SetVisibility(false);
    if (PrankHum) { PrankHum->FadeOut(.25f, 0); PrankHum = nullptr; }
    if (Portrait) Portrait->FOVAngle = 34;
    if (Panes.IsValidIndex(PrankPane) && Panes[PrankPane]) Panes[PrankPane]->SetVisibility(Possessed(deubicho::EVirus::RostoNasTVs));
    PrankPane = -1;
}
void AMartStage::ShowPrank(AMartRaccoon& Me, const FVector& Eye, const FRotator& View) {
    using deubicho::EScare;
    const float T = GetWorld()->GetTimeSeconds(), Age = T - PrankFrom;
    const FVector Here = Me.GetActorLocation(), Way = View.Vector();
    const bool bMoving = Me.GetVelocity().Size2D() > 60;
    const auto Whisper = [&](const FString& Said) { Murmur = Said; MurmurEnd = T + 2.6; };
    const auto Once4 = [&](int32 Step4, float When) { if (PrankStep != Step4 || Age < When) return false; ++PrankStep; return true; };
    const auto Watched = [&](const FVector& Where) { return ((Where - Eye).GetSafeNormal() | Way) > .35 && Apart(Where, Here) < 1200; };
    const auto Put = [&](const FVector& Where, const FRotator& Turn) { // stands on that point, whatever the middle of its model is
        const FBoxSphereBounds B = PrankToy->GetStaticMesh()->GetBounds();
        const FVector Foot = FVector(B.Origin.X, B.Origin.Y, B.Origin.Z - B.BoxExtent.Z) * PrankToy->GetComponentScale();
        PrankToy->SetWorldLocationAndRotation(Where - Turn.RotateVector(Foot), Turn);
        PrankToy->SetVisibility(true);
    };
    bool bLeft = false; // something of it is still in front of his eyes
    switch (Prank) {
    case EScare::CartBack: {
        const float Gone4 = FMath::Clamp(Age / 3.4f, 0.f, 1.f), Roll4 = 1 - FMath::Square(1 - Gone4);
        const FVector Where = PrankAt - PrankWay * (1 - Roll4);
        Put(FVector(Where.X, Where.Y, Ground(Where)), FRotator(0, PrankWay.Rotation().Yaw - 90, 0));
        if (PrankHum) { PrankHum->SetWorldLocation(Where); PrankHum->SetVolumeMultiplier(FMath::Max(.01f, .9f * (1 - Gone4))); }
        if (Once4(0, 3.3f)) { Sound(Clang, Where + FVector(0, 0, 60), .5f, .7f); if (Apart(Where, Here) < 260) Me.Startle(.5f); }
        if (Once4(1, 4.4f)) Whisper(TEXT("Era só o carrinho. Quem empurrou?"));
        bLeft = Watched(Where);
        break;
    }
    case EScare::BentWheel: // beside him, one aisle over. It walks when he walks
        if (PrankHum) { PrankHum->SetWorldLocation(Here + PrankWay); PrankHum->SetVolumeMultiplier(bMoving ? .8f : .01f); }
        break;
    case EScare::Behind: {
        const float Beat = Me.IsRunning() ? .27f : .42f;
        if (bMoving && Age > PrankStep * Beat) { PrankStep = FMath::FloorToInt(Age / Beat) + 1; Hear(TEXT("PassoPiso"), 4, Here - Me.GetVelocity().GetSafeNormal2D() * 210, .9f, .8f); }
        if (!bMoving && PrankStep > 0) { Along(TEXT("PassoPiso"), 4, Here - Way.GetSafeNormal2D() * 190, Here - Way.GetSafeNormal2D() * 130, 2, .4f, .8f); PrankEnd = 0; } // two more than his own
        break;
    }
    case EScare::Tug: {
        const float Reach4 = Age < .25f ? FMath::Lerp(2.f, 22.f, Age / .25f) : Age < 1 ? 22 + 2.5f * FMath::Sin(Age * 38) : FMath::Lerp(22.f, -14.f, FMath::Min(1.f, (Age - 1) / .2f));
        const FVector From = PrankAt - PrankWay * 6 + FVector(0, 0, 14);
        const FQuat Facing = PrankWay.Rotation().Quaternion();
        const FVector Paw4(Reach4, 0, -14);
        Grope(Me, From, Facing, Paw4, Paw4, .8f, true);
        Put(From + Facing.RotateVector(Paw4 * Me.GetMesh()->GetRelativeScale3D().Z + FVector(9, 0, -9)), FRotator(0, PrankWay.Rotation().Yaw, 0));
        if (Once4(0, 1)) Hear(TEXT("ImpSaco"), 2, PrankAt, 1, .8f);
        break;
    }
    case EScare::Gloves: {
        const float Out4 = FMath::Clamp(FMath::Min(Age / .5f, (2.6f - Age) / .25f), 0.f, 1.f);
        Grope(Me, PrankAt - PrankWay * 6 + FVector(0, 0, 14), PrankWay.Rotation().Quaternion(), FVector(18 * Out4, -9, -14), FVector(18 * Out4, 9, -14), FMath::Clamp((Age - .9f) / .3f, .05f, 1.f), false);
        if (Once4(0, .9f)) { Hear(TEXT("Plastico"), 3, PrankAt, .8f, 1.3f); Me.Startle(.3f); }
        break;
    }
    case EScare::ThirdPaw: Grope(Me, Eye, View.Quaternion(), FVector(19, 1, -15), FVector(19, 1, -15), .4f, true); break;
    case EScare::Mirror: {
        const FVector Glass4 = Screens[PrankPane].GetLocation();
        if (Age > .5f && ((Glass4 - Eye).GetSafeNormal2D() | Way.GetSafeNormal2D()) < .2) { PrankEnd = 0; break; } // he turned round. There is nobody there
        if (T > NextFrame) {
            NextFrame = T + .125;
            const FVector Booth4 = Sitter->GetComponentLocation(), Lens4 = Booth4 + FVector(0, 330, 165);
            PrankDoll->SetVisibility(true, true);
            Portrait->SetWorldLocationAndRotation(Lens4, (Booth4 + FVector(0, 0, 105) - Lens4).Rotation());
            Portrait->CaptureScene();
            Panes[PrankPane]->SetVisibility(true);
        }
        if (Once4(0, 1.2f)) Hear(TEXT("FiscalFareja"), 0, Here - Way.GetSafeNormal2D() * 90 + FVector(0, 0, 60), .5f);
        break;
    }
    case EScare::Scale: {
        static const TCHAR* Kilos[] = {TEXT("0,0 kg"), TEXT("62,4 kg"), TEXT("180,0 kg")};
        if (PrankStep < 3 && Once4(PrankStep, PrankStep * .5f)) { PrankText->SetText(FText::FromString(Kilos[PrankStep - 1])); PrankText->SetVisibility(true); Hear(TEXT("CalcBip"), 0, PrankText->GetComponentLocation(), .6f); }
        if (Once4(3, 1.6f)) Whisper(TEXT("A balança: 180 quilos. Não tem nada em cima."));
        break;
    }
    case EScare::Belt: {
        const FVector Where = PrankAt + PrankWay * FMath::Clamp(Age / 5, 0.f, 1.f);
        Put(Where, FRotator(0, PrankWay.Rotation().Yaw - 90, 0));
        if (Once4(0, 5)) { if (PrankHum) { PrankHum->FadeOut(.2f, 0); PrankHum = nullptr; } Whisper(Me.Hero == 1 ? TEXT("É o seu boné. Você está de boné.") : TEXT("Um boné. Ninguém perdeu um boné.")); }
        bLeft = Watched(Where);
        break;
    }
    case EScare::Cut:
        if (Once4(0, 3.6f)) { Hear(TEXT("EscuroSussurro"), 3, Eye - Way.GetSafeNormal2D() * 60, .8f, .8f); Whisper(TEXT("Agora ficou quietinho.")); }
        break;
    case EScare::Double: { // near, or looked at for too long: he gets up, and up, and is gone behind the shelf
        const FVector To4 = PrankDoll->GetComponentLocation() - Eye;
        if (!PrankStep && Age > .8f && (To4.Size2D() < 430 || Age > 7)) {
            PrankStep = 1;
            PrankPane = -1;
            PrankFrom = T;
            PrankEnd = T + 2.3f;
            Along(TEXT("ManequimEstala"), 4, PrankDoll->GetComponentLocation() + FVector(0, 0, 60), PrankDoll->GetComponentLocation() + FVector(0, 0, 190), 6, .15f, 1);
            Me.Startle(.6f);
        } else if (PrankStep) {
            const float Up = FMath::Clamp(Age / 1.1f, 0.f, 1.f), Jolt = FMath::FloorToFloat(Up * 6) / 6; // in six jerks, like something that has only seen it done
            const FVector Was4 = PrankDoll->GetRelativeScale3D();
            PrankDoll->SetRelativeScale3D(FVector(Was4.X, Was4.Y, Was4.X * (1 + .95f * Jolt)));
            PrankDoll->SetWorldRotation(FRotator(0, PrankDoll->GetComponentRotation().Yaw, 9 * FMath::Sin(Jolt * 19)));
            if (Age > 1.35f) PrankDoll->AddWorldOffset(FVector(-To4.GetSafeNormal2D().Y, To4.GetSafeNormal2D().X, 0) * 900 * GetWorld()->GetDeltaSeconds());
            if (Age > 2.1f) Omen(3, PrankDoll->GetComponentLocation(), 0);
        }
        break;
    }
    case EScare::FalseEscape:
        if (Age > 9.5f) { // and he never left
            EndPrank();
            if (const auto* State = GetWorld()->GetGameState<AHappyMartState>()) Frighten(EScare::Waiting, *State);
            return;
        }
        break;
    case EScare::LiveChain:
        Drag(Age);
        if (PrankHum) PrankHum->SetVolumeMultiplier(FMath::Clamp(Age - 1.1f, .01f, 1.f) * FMath::Clamp(7 - Age, .01f, 1.f));
        break;
    case EScare::Dread: {
        const FVector Across(-PrankWay.Y, PrankWay.X, 0), Grid4 = PrankAt + PrankWay * 118 + FVector(0, 0, 95);
        if (Once4(0, 4.4f)) Along(TEXT("CorrenteTilinta"), 4, Grid4 - Across * 95, Grid4 + Across * 95, 9, .2f, 1);
        if (Once4(1, 6.9f)) Hear(TEXT("EscuroRespira"), 2, Grid4, 1, .8f);
        if (Once4(2, 9.1f)) { // half a second of light, and his face is between two bars
            BlindFrom = T;
            BlindEnd = T + .25;
            Acting = 1;
            PhantomFrom = T;
            PhantomEnd = T + .55f;
            Phantom->SetWorldLocationAndRotation(PrankAt + PrankWay * 185, FRotator(0, (-PrankWay).Rotation().Yaw - 90, 0));
            if (auto* A = Cast<UMartAnim>(Phantom->GetAnimInstance())) A->Loop(Clip(TEXT("F_Grade")), 1, .01f);
            Phantom->SetVisibility(true);
            Hear(TEXT("FiscalFareja"), 0, Grid4, 1);
            Me.Startle(1);
        }
        if (!Flare) {
            Flare = NewObject<UPointLightComponent>(this);
            Flare->SetMobility(EComponentMobility::Movable);
            Flare->SetIntensity(0);
            Flare->SetAttenuationRadius(420);
            Flare->SetLightColor(FLinearColor(1, .82f, .66f));
            Flare->SetCastShadows(false);
            Flare->SetupAttachment(RootComponent);
            Flare->RegisterComponent();
        }
        Flare->SetWorldLocation(Grid4 + FVector(0, 0, 60));
        Flare->SetIntensity(Acting == 1 ? 1500 : 0);
        if (Once4(3, 9.9f)) Omen(3, PrankAt, 0);
        break;
    }
    case EScare::Padlock:
        Put(PrankAt, FRotator(0, 0, 24 * FMath::Sin(Age * 6) * FMath::Exp(-Age * .5f)));
        bLeft = Watched(PrankAt);
        break;
    case EScare::Plush:
        if (Once4(0, .7f)) { PrankDoll->SetVisibility(true, true); Hear(TEXT("Baque"), 0, PrankDoll->GetComponentLocation(), .35f, 1.5f); }
        if (Once4(1, 2.4f)) Whisper(TEXT("Uma pelúcia. Ela não estava aí."));
        bLeft = Watched(PrankDoll->GetComponentLocation());
        break;
    default: break;
    }
    if (T > PrankEnd + (bLeft ? 12 : 0)) EndPrank(); // nothing vanishes while he looks at it, up to a point
}

// Each mode hangs its own things around the store.
void AMartStage::Dress(int32 Hardness) {
    Dressed = Hardness;
    ShiftAge = 0;
    Clocked = -1;
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
        for (int32 i = 0; i < deubicho::Modes; ++i) if (It->ActorHasTag(FName(*FString::Printf(TEXT("Modo%d"), i)))) It->SetActorHiddenInGame(i != Hardness);
    Hear2D(Hardness == int32(deubicho::EMode::BlackFriday) ? TEXT("BlackFriday") : TEXT("CartaoPonto"), 0, .7f);
}

// Who and what stands on the title's stage. Whatever the map does not have is simply not played.
void AMartStage::Rehearse() {
    for (int32 i = 0; i < 5; ++i) {
        auto* Actor = i < 4 ? Cast<ASkeletalMeshActor>(Stars[i]) : Lurker.Get();
        auto* Model = Actor ? Actor->GetSkeletalMeshComponent() : nullptr;
        if (!Model) continue;
        UAnimSequence* Placed = Cast<UAnimSequence>(Model->AnimationData.AnimToPlay); // what titulo.py left playing
        const FString Name = i < 4 ? FString::Printf(TEXT("Menu%d"), i) : FString(TEXT("F_Menu"));
        const UAnimSequence* Ours = Clip(FName(*Name));
        Posing[i] = Ours ? const_cast<UAnimSequence*>(Ours) : i < 4 || (Placed && Placed->GetName().EndsWith(TEXT("Menu"))) ? Placed : nullptr;
        Model->SetAnimInstanceClass(UMartAnim::StaticClass());
        if (auto* A = Cast<UMartAnim>(Model->GetAnimInstance())) A->Loop(Posing[i], 1);
    }
    bActs = Clip(TEXT("F_MenuEspreita")) != nullptr;
    FVector Size;
    if (Crumb) {
        Crumb->GetRootComponent()->SetMobility(EComponentMobility::Movable);
        CrumbHome = Crumb->GetActorTransform();
        Crumb->GetActorBounds(false, CrumbMid, Size);
        CrumbThick = FMath::Max(.3f, float(Size.Z));
    }
    const auto* Body4 = Tin ? Tin->FindComponentByClass<UStaticMeshComponent>() : nullptr;
    if (!Body4 || !Body4->GetStaticMesh()) { Tin = nullptr; return; }
    Tin->GetRootComponent()->SetMobility(EComponentMobility::Movable);
    TinHome = Tin->GetActorTransform();
    Tin->GetActorBounds(false, TinMid, Size);
    const FVector E = Body4->GetStaticMesh()->GetBounds().BoxExtent * TinHome.GetScale3D().GetAbs();
    const double YZ = FMath::Abs(E.Y - E.Z), XZ = FMath::Abs(E.X - E.Z), XY = FMath::Abs(E.X - E.Y); // a tin is round about the odd one out
    TinAxis = TinHome.GetRotation().RotateVector(YZ <= XZ && YZ <= XY ? FVector::XAxisVector : XZ <= XY ? FVector::YAxisVector : FVector::ZAxisVector);
    TinThick = FMath::Max(1.f, float(YZ <= XZ && YZ <= XY ? E.Y : E.X));
    if (FMath::Abs(TinAxis.Z) > .5) Tin = nullptr; // standing up: it cannot roll
}

static void Tumble(AActor* What, const FTransform& Home, const FVector& Middle, const FVector& Shift, const FQuat& Turn) {
    What->SetActorLocationAndRotation(Middle + Shift + Turn.RotateVector(Home.GetLocation() - Middle), Turn * Home.GetRotation());
}

// ---------------------------------------------------------------- the front of the store
void AMartStage::HangFront() {
    for (TActorIterator<AActor> It(GetWorld()); It; ++It) {
        if (It->ActorHasTag(TEXT("PortaFachada"))) { // mercado.py leaves them open; Anda says how many cm along X shut each
            double Slide = 0;
            for (const FName& Tag : It->Tags) if (const FString S = Tag.ToString(); S.StartsWith(TEXT("Anda"))) Slide = FCString::Atof(*S + 4);
            const FVector Open4 = It->GetActorLocation();
            Leaves.Add(*It);
            Runs.Add({Open4, Open4 + FVector(Slide, 0, 0), It->ActorHasTag(TEXT("Porta1"))});
            if (!Runs.Last().bMiddle) It->SetActorLocation(Runs.Last().Shut);
        }
        if (auto* L = It->FindComponentByClass<UPointLightComponent>(); L && FVector::Dist(It->GetActorLocation(), Threshold() + FVector(0, 400, 660)) < 450) { Sign4 = L; SignPower = L->Intensity; }
    }
    if (Leaves.IsEmpty()) UE_LOG(LogTemp, Warning, TEXT("FACHADA: nenhum ator PortaFachada, as portas fecham sem folhas"));
    const Dock::FFloor Floor;
    const auto Way = [&](int32 x) { const int32 In = Dock::At(0, x, 36), Out = Dock::At(0, x, 37); return Out >= 0 && Floor.Open(In) && Floor.Open(Out) && !Dock::FFloor::Walled(In, Out); };
    for (int32 x = 0; x < Dock::Width; ++x) {
        if (!Way(x)) continue;
        const int32 First = x;
        while (Way(x + 1)) ++x;
        const FVector A = At(Dock::At(0, First, 37)) - FVector(100, 100, 0), B = At(Dock::At(0, x, 37)) + FVector(100, -100, 0); // the two posts
        auto* Lock = Wall((A + B) / 2 + FVector(0, 0, 150), FVector((B.X - A.X) / 2, 10, 150));
        Locks.Add(Lock);
        Mids.Add(Dock::Middle(Dock::At(0, First, 37)));
    }
    static const FLinearColor Hoods[] = {{1, .08f, .06f}, {.95f, .55f, .06f}, {.12f, .6f, .16f}, {.5f, .16f, .9f}};
    for (int32 i = 0; i < 4; ++i) {
        const FVector Spot = Threshold() + FVector((i - 1.5) * 130, 40, 0);
        Marks[i] = Prop(Cloud);
        if (Coat) if (Marks[i]->SetMaterial(0, Coat); auto* D = Marks[i]->CreateDynamicMaterialInstance(0)) D->SetVectorParameterValue(TEXT("Tinta"), Hoods[i]);
        Marks[i]->SetWorldLocation(Spot + FVector(0, 0, 1));
        Marks[i]->SetWorldScale3D(FVector(.62, .62, .012));
        Marks[i]->SetCastShadow(false);
        Marks[i]->SetVisibility(false);
        auto* L = NewObject<UPointLightComponent>(this);
        L->SetMobility(EComponentMobility::Movable);
        L->SetIntensity(0);
        L->SetAttenuationRadius(170);
        L->SetLightColor(Hoods[i]);
        L->SetCastShadows(false);
        L->SetupAttachment(RootComponent);
        L->RegisterComponent();
        L->SetWorldLocation(Spot + FVector(0, 0, 45));
        MarkLights[i] = L;
    }
}

void AMartStage::Quiet(bool bHeld) { for (auto* Bed : {Air.Get(), Hum.Get(), Gloom.Get()}) if (Bed) Bed->SetPaused(bHeld); }
void AMartStage::Stagehand(float Open) {
    Staged = Open;
    FrontWas = -1; // when the film gives the door back it is found as the rules have it
    for (int32 i = 0; i < Leaves.Num(); ++i) if (Runs[i].bMiddle && Leaves[i]) Leaves[i]->SetActorLocation(FMath::Lerp(Runs[i].Shut, Runs[i].Open, FMath::Clamp(Open, 0.f, 1.f)));
}

void AMartStage::ShowFront(const AHappyMartState& State, float Dt) {
    if (Staged >= 0) return;
    const auto& V = State.View;
    const double T = GetWorld()->GetTimeSeconds();
    using EGate = FMart::EGate;
    const int32 Now = V.Front == uint8(EGate::Shut) ? 2 : V.Front == uint8(EGate::Gather) ? 1 : 0; // shut for the night, not open yet, open
    if (Now != FrontWas) {
        const bool bFirst = FrontWas < 0, bWasShut = FrontWas > 0;
        FrontWas = Now;
        for (int32 i = 0; i < Locks.Num(); ++i) if (Mids[i]) Locks[i]->SetCollisionEnabled(Now ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); // at once, on every machine: nobody slips out under a leaf that is still moving
        if (bFirst) Closing = Now ? 1 : 0;
        else if (bWasShut != (Now > 0)) Hear(Now ? TEXT("PortaAutFecha") : TEXT("PortaAutAbre"), 0, Threshold() + FVector(0, 0, 150), 1);
        if (Now == 2 && !bFirst) for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if ((It->HasAuthority() || It->IsLocallyControlled()) && FMath::Abs(It->GetActorLocation().Y - (Threshold().Y - 100)) < 36 && Ground(It->Feet()) == 0) // standing in the way: inside is where he goes
            It->SetActorLocation(FVector(It->GetActorLocation().X, Threshold().Y - 160, It->GetActorLocation().Z), true);
    }
    const float Was = Closing;
    Closing = FMath::FInterpConstantTo(Closing, Now ? 1.f : 0.f, Dt, Now == 2 ? 1.5f : .9f);
    for (int32 i = 0; i < Leaves.Num(); ++i) if (Runs[i].bMiddle && Leaves[i]) Leaves[i]->SetActorLocation(FMath::Lerp(Runs[i].Open, Runs[i].Shut, Now == 2 ? Closing * Closing : FMath::SmoothStep(0.f, 1.f, Closing))); // the last time they come down hard
    if (Now == 2 && Was < 1 && Closing >= 1) {
        SealedAt = T;
        SignEnd = T + 2.4;
        Hear(TEXT("PortaBate"), 2, Threshold() + FVector(0, 0, 130), 1.2f);
        Hear2D(TEXT("LuzCai"), 0, .4f);
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (It->IsLocallyControlled() && Apart(It->GetActorLocation(), Threshold()) < 1800) It->Shake(.5f); // the calm camera does not shake
    }
    if (Sign4) { // twice off, slower than any strobe; one long dip for whoever asked for few flashes
        const float Left = float(SignEnd - T);
        const bool bOff = Left > 0 && FMath::Fmod(Left, .8f) > .4f;
        Sign4->SetIntensity(SignPower * (Left <= 0 ? 1 : Soft() ? 1 - .5f * FMath::Sin(PI * Left / 2.4f) : bOff ? .08f : 1));
    }
    for (int32 i = 0; i < 4; ++i) if (Marks[i]) {
        const bool bHere = Now == 1 && V.Crew.IsValidIndex(i) && V.Crew[i].bConnected;
        const int32 h = bHere ? V.Crew[i].Hero & 3 : i; // each mark is of a raccoon, not of a seat
        if (Now != 1) { Marks[i]->SetVisibility(false); MarkLights[i]->SetIntensity(FMath::FInterpTo(MarkLights[i]->Intensity, 0.f, Dt, 3)); continue; }
        if (!bHere) continue;
        Marks[h]->SetVisibility(true);
        MarkLights[h]->SetIntensity(FMath::FInterpTo(MarkLights[h]->Intensity, V.AtDoor >> i & 1 ? 900.f : 25.f, Dt, 5));
    }
}

// ---------------------------------------------------------------- the virus
// He gets into the machines. Everything here is drawn by the game on its own picture: it reads nothing and touches nothing outside it.
float AMartStage::Glitch() const {
    using deubicho::EVirus;
    return Virus < 0 || Soft() || (Sick != EVirus::Falha && Sick != EVirus::Possessao) ? 0 : VirusPower * FMath::Clamp(1 - Virus / VirusLong, 0.f, 1.f); // it fades, it never beats
}

void AMartStage::WireScreens() {
    for (TActorIterator<AActor> It(GetWorld()); It; ++It) {
        TInlineComponentArray<UStaticMeshComponent*> Parts;
        It->GetComponents(Parts);
        for (auto* P : Parts) {
            const FString Name = P->GetStaticMesh() ? P->GetStaticMesh()->GetName() : FString();
            const bool bWall = Name.EndsWith(TEXT("Monitores")), bTill = Name.EndsWith(TEXT("Registradora"));
            if (!bWall && !bTill) continue;
            TArray<FTransform> Where;
            if (const auto* Many = Cast<UInstancedStaticMeshComponent>(P)) for (int32 i = 0; i < Many->GetInstanceCount(); ++i) { FTransform At4; Many->GetInstanceTransform(i, At4, true); Where.Add(At4); }
            else Where.Add(P->GetComponentTransform());
            for (const FTransform& W : Where) { // pecas.py in metres, with its front turned to +Y
                if (bTill) Screens.Add(FTransform(FRotator(0, 180, 0), FVector(35, -68, 115), FVector(1, .28, .24)) * W);
                else for (int32 i = 0; i < 18; ++i) Screens.Add(FTransform(FRotator(0, 90, 0), FVector(-330 + 132 * (i % 6), -54.5, i < 6 ? 100 : i < 12 ? 175 : 245), FVector(1, .92, .54)) * W);
            }
        }
    }
    if (!PaneMesh || !PaneMaterial || Screens.IsEmpty()) { UE_LOG(LogTemp, Warning, TEXT("VIRUS: %d telas, malha %d, material %d"), Screens.Num(), PaneMesh != nullptr, PaneMaterial != nullptr); return; }
    const FVector Booth(0, 60000, 0); // nobody is ever here
    Sitter = Monster(Fiscal, 1);
    Sitter->SetWorldLocation(Booth);
    Sitter->SetVisibility(true);
    Sitter->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    if (auto* A = Cast<UMartAnim>(Sitter->GetAnimInstance())) A->Loop(Clip(TEXT("F_Espiar")), .5f);
    auto* L = NewObject<UPointLightComponent>(this);
    L->SetMobility(EComponentMobility::Movable);
    L->SetIntensity(900);
    L->SetAttenuationRadius(500);
    L->SetLightColor(FLinearColor(.6f, 1, .75f));
    L->SetCastShadows(false);
    L->SetupAttachment(RootComponent);
    L->RegisterComponent();
    L->SetWorldLocation(Booth + FVector(60, 190, 190));
    Film4 = NewObject<UTextureRenderTarget2D>(this);
    Film4->InitAutoFormat(192, 128);
    Portrait = NewObject<USceneCaptureComponent2D>(this);
    Portrait->SetupAttachment(RootComponent);
    Portrait->TextureTarget = Film4;
    Portrait->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
    Portrait->bCaptureEveryFrame = Portrait->bCaptureOnMovement = false;
    Portrait->FOVAngle = 34;
    Portrait->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
    Portrait->ShowOnlyComponent(Sitter);
    Portrait->RegisterComponent();
    auto* Face4 = UMaterialInstanceDynamic::Create(PaneMaterial, this);
    Face4->SetTextureParameterValue(TEXT("SlateUI"), Film4);
    for (const FTransform& W : Screens) {
        auto* P = Prop(PaneMesh);
        P->SetMaterial(0, Face4);
        P->SetCastShadow(false);
        // The plane lies flat, a metre square. Stood up, its face to +X of the screen and its top to the ceiling.
        P->SetWorldTransform(FTransform(W.GetRotation() * FRotationMatrix::MakeFromZX(FVector::ForwardVector, -FVector::UpVector).ToQuat(), W.GetLocation(), FVector(W.GetScale3D().Z, W.GetScale3D().Y, 1)));
        P->SetVisibility(false);
        Panes.Add(P);
    }
}

void AMartStage::ShowVirus(const AHappyMartState& State, float Dt) {
    using deubicho::EVirus;
    const auto& V = State.View;
    auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    auto* Me = PC ? PC->GetPawn<AMartRaccoon>() : nullptr;
    const EVirus Now = Me && V.VirusTarget == PC->GetSlot() && !V.Outcome && V.VirusKind < uint8(EVirus::Count) ? EVirus(V.VirusKind) : EVirus::None; // only one of them sees it
    if (Now != Sick) {
        Sick = Now;
        Virus = Now == EVirus::None ? -1 : 0;
        VirusLong = deubicho::Virus::Length[int32(Now)] * .05f;
        VirusPower = V.VirusPower;
        if (Me) Me->Camera->PostProcessSettings.SceneFringeIntensity = AMartRaccoon::Fringe;
        const bool bFace4 = Possessed(EVirus::RostoNasTVs);
        if (bFace4 && Screens.IsEmpty()) WireScreens();
        for (auto& P : Panes) P->SetVisibility(bFace4);
        if (Now != EVirus::None) Hear2D(bFace4 ? TEXT("TvLiga") : Now == EVirus::BateriaMente ? TEXT("CalcMorre") : TEXT("CalcBip"), 0, .5f);
    }
    if (Now == EVirus::None) return;
    Virus += Dt;
    if (Now == EVirus::Falha || Now == EVirus::Possessao) { // the colours come apart. Few flashes: a little, and it does not move
        Me->Camera->PostProcessSettings.SceneFringeIntensity = Soft() ? 1.2f : AMartRaccoon::Fringe + 6 * Glitch();
    }
    const double T = GetWorld()->GetTimeSeconds();
    if (Portrait && Sitter && Possessed(EVirus::RostoNasTVs) && T > NextFrame) { // eight pictures a second, like a bad camera
        NextFrame = T + .125;
        const FVector Head4 = Sitter->GetSocketLocation(TEXT("cabeca"));
        const FVector Lens4 = Head4 + FVector(0, 95, 4);
        Portrait->SetWorldLocationAndRotation(Lens4, (Head4 + FVector(0, 0, 8) - Lens4).Rotation());
        Portrait->CaptureScene();
    }
}

// Behind the title: twenty seconds that come round again. The camera hardly moves and the menu never waits for any of it.
void AMartStage::Haunt(float Dt) {
    namespace Show4 = deubicho::Title;
    const auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    AActor* Seat = PC ? PC->GetViewTarget() : nullptr;
    if (!Seat || !Seat->ActorHasTag(TEXT("Titulo"))) {
        if (Drizzle) { Drizzle->FadeOut(.6f, 0); Drizzle = nullptr; }
        return;
    }
    if (!Drizzle) if (USoundBase* S = Noise(TEXT("ChuvaLeve"))) Drizzle = UGameplayStatics::SpawnSound2D(this, S, .35f);
    if (!bSeated) { bSeated = true; SeatAt = Seat->GetActorLocation(); }
    const bool bCalm = PC->bCalmCamera;
    TitleAge += FMath::Min(Dt, .1f);
    if (TitleAge >= Show4::Loop) { TitleAge -= Show4::Loop; TitleWas = -1; ++TitleLap; }
    const float T = TitleAge, Round = 2 * PI * T / Show4::Loop;
    const FVector Across = Seat->GetActorRightVector().GetSafeNormal2D();
    Seat->SetActorLocation(SeatAt + (bCalm ? FVector::ZeroVector : Across * .9f * FMath::Sin(Round) + FVector(0, 0, .4f * FMath::Sin(2 * Round))));
    for (const auto& Q : Show4::Cues) if (Q.at > TitleWas && Q.at <= T) Hear2D(ANSI_TO_TCHAR(Q.sound), Q.variants, Q.volume * (bCalm ? .5f : 1.f));
    TitleWas = T;

    const auto Crumbs = [&](float When) { const auto P = Show4::Pea(When, TitleLap); return CrumbMid + Across * P.x + FVector(0, 0, P.z); };
    if (Crumb) Tumble(Crumb, CrumbHome, CrumbMid, Crumbs(T) - CrumbMid, FQuat(FVector::CrossProduct(FVector::UpVector, Across), Show4::Pea(T, TitleLap).x / CrumbThick));
    FVector TinNow = TinMid;
    if (Tin) { // towards the camera, where there is nothing in its way
        FVector Way = FVector::CrossProduct(TinAxis, FVector::UpVector).GetSafeNormal();
        if (FVector::DotProduct(Way, SeatAt - TinMid) < 0) Way = -Way;
        const float Gone4 = Show4::Can(T);
        TinNow = TinMid + Way * Gone4;
        Tumble(Tin, TinHome, TinMid, Way * Gone4, FQuat(FVector::CrossProduct(FVector::UpVector, Way), Gone4 / TinThick));
    }
    if (Beam) {
        const FQuat Lazy = (BeamAt + FRotator(FMath::Sin(4 * Round), 2.2f * FMath::Sin(2 * Round) + .8f * FMath::Sin(5 * Round), 0) * (bCalm ? .3f : 1.f)).Quaternion();
        const FQuat Sharp = (Crumbs(T - .1f) - Beam->GetActorLocation()).Rotation().Quaternion();
        Beam->SetActorRotation(FQuat::Slerp(Lazy, Sharp, Crumb ? Show4::Follow(T) * .85f : 0.f));
    }

    const auto Keep4 = [&](UMartAnim* A, UAnimSequence* What) { // twenty seconds of clip stay on the twenty seconds of the stage
        if (!A || !What) return;
        A->Loop(What, 1, .4f);
        if (const float Long = What->GetPlayLength(); Long > 15 && A->Layers.Num()) A->Layers.Last().Time = FMath::Fmod(T, Long);
    };
    if (Lurker) {
        auto* A = Cast<UMartAnim>(Lurker->GetSkeletalMeshComponent()->GetAnimInstance());
        if (!bActs && !Posing[4]) Pace();
        else {
            if (Lurker->IsHidden()) Lurker->SetActorHiddenInGame(false);
            Lurker->SetActorLocationAndRotation(LurkAt, LurkTurn);
            if (!bActs) Keep4(A, Posing[4]);
            else if (const int32 Part = Show4::Act(T); A && Part != LurkAct) {
                static const FName Parts4[] = {TEXT("F_MenuEspreita"), TEXT("F_MenuMao"), TEXT("F_MenuVira"), TEXT("F_MenuRecua")};
                LurkAct = Part;
                if (Part) A->Once(Clip(Parts4[Part]), 1, .4f); else A->Loop(Clip(Parts4[0]), 1, .6f);
            }
        }
    }
    const FVector Him = Lurker && !Lurker->IsHidden() ? Lurker->GetSkeletalMeshComponent()->GetSocketLocation(TEXT("cabeca")) : CrumbMid;
    for (int32 i = 0; i < 4; ++i) {
        auto* Star = Cast<ASkeletalMeshActor>(Stars[i]);
        auto* A = Star ? Cast<UMartAnim>(Star->GetSkeletalMeshComponent()->GetAnimInstance()) : nullptr;
        if (!A) continue;
        Keep4(A, Posing[i]);
        const float Late = Show4::Late[i] * (1 + .25f * FMath::Sin(TitleLap * 1.7f + i));
        const auto& B = Show4::Beat(i, FMath::Max(0.f, T - Late));
        A->Face(B.face, B.power * (.92f + .08f * FMath::Sin(TitleLap * 2.4f + i)));
        const FVector Where = B.look == Show4::ELook::Him ? Him : B.look == Show4::ELook::Can ? TinNow : Crumbs(T - Late);
        A->Look(Crumb || B.look == Show4::ELook::Him ? &Where : nullptr, 30, Dt); // the clip turns the head, this finishes it with the eyes
    }
}

// Every time the neon fails he is somewhere else.
void AMartStage::Pace() {
    const double T = GetWorld()->GetTimeSeconds();
    const int32 Visit = int32(T / 11) % 4; // pacing, pacing back, staring at the crew, gone
    const double Since = FMath::Fmod(T, 11.);
    const bool bOff = T > 11 && !Soft() && (Since < .28 || (Since > .4 && Since < .5));
    for (AActor* Light : Neon) if (Light && Light->IsHidden() != bOff) Light->SetActorHiddenInGame(bOff);
    if (Visit < 2) Lurker->SetActorLocationAndRotation(LurkAt + FVector((Visit ? 1 : -1) * (200 - 36 * Since), 0, 0), FRotator(0, Visit ? 90 : -90, 0)); // the model faces +Y
    if (Visit == Haunting) return;
    Haunting = Visit;
    Lurker->SetActorHiddenInGame(Visit == 3);
    const FVector Here = SeatAt - LurkAt;
    if (Visit == 2) Lurker->SetActorLocationAndRotation(LurkAt + Here.GetSafeNormal2D() * 160, FRotator(0, Here.Rotation().Yaw - 90, 0));
    if (auto* A = Cast<UMartAnim>(Lurker->GetSkeletalMeshComponent()->GetAnimInstance())) A->Loop(Clip(Visit == 2 ? TEXT("F_Espiar") : TEXT("F_Andar")), 1, .01f);
    if (T > 11) Hear2D(Visit == 2 ? TEXT("LuzCai") : TEXT("LuzVolta"), 0, .4f);
}

void AMartStage::Scare() {
    if (auto* A = Cast<UMartAnim>(Guard->GetAnimInstance())) A->Once(Clip(TEXT("F_Perceber")), 1.5f, .02f);
    if (Scream) UGameplayStatics::PlaySound2D(this, Scream);
}

// Stocked food leans over the edge of its shelf. Dropped food lies where it fell.
static FVector Rest(const FMartLootView& L) {
    if (L.Id != L.Cell || Dock::FFloor{}.Shelf(L.Cell) < 0) return AMartStage::At(L.Cell) + FVector(FMath::Cos(L.Id * 2.4f) * 38, FMath::Sin(L.Id * 2.4f) * 38, L.Id == FMart::Pallet ? 16 : .5f);
    const auto P = FMart::Spot(L.Cell);
    const Dock::FFloor Floor;
    const int32 Next = Dock::Neighbor(L.Cell, Floor.Shelf(L.Cell));
    const bool bRack = Next >= 0 && !Dock::FFloor::Walled(L.Cell, Next); // otherwise it is a cabinet along the wall
    return AMartStage::World(P.x, P.y) + FVector(0, 0, bRack ? 58 : 70);
}

void AMartStage::ShowItems(const AHappyMartState& State, float Dt) {
    const auto& V = State.View;
    while (Items.Num() < V.Loot.Num()) Items.Add(Prop(Food.IsEmpty() ? nullptr : Food[V.Loot[Items.Num()].Id % Food.Num()].Get()));
    for (int32 i = 0; i < V.Loot.Num(); ++i) {
        const auto& L = V.Loot[i];
        const auto* Holder = L.bHeavy && L.Owner >= 0 && !L.bDelivered ? Body(GetWorld(), L.Owner) : nullptr; // small food rides inside the pack
        Items[i]->SetVisibility(!L.bDelivered && (L.Cell >= 0 || Holder));
        Items[i]->SetWorldScale3D(FVector(L.bHeavy ? 3.4 : 2.1));
        if (Holder) Items[i]->SetWorldLocationAndRotation(Holder->GetActorLocation() + Holder->GetActorRotation().RotateVector(FVector(36, 0, -12)), Holder->GetActorRotation());
        else if (L.Cell >= 0) Items[i]->SetWorldLocationAndRotation(Rest(L), FRotator(0, L.Id * 70, 0));
        if (L.Cell >= 0) { Shown.Add(i, Items[i]->GetComponentLocation()); Flying.Remove(i); }
        else if (!Holder && Shown.Contains(i) && L.Owner >= 0) { // from the shelf into the backpack, in plain sight
            const auto* Taker = Body(GetWorld(), L.Owner);
            float& T = Flying.FindOrAdd(i);
            T += Dt / .55f;
            if (!Taker || T >= 1) { Shown.Remove(i); Flying.Remove(i); }
            else {
            const float K = FMath::Clamp((T - .3f) / .7f, 0.f, 1.f);
            const FVector Hand = Taker->GetActorLocation() + Taker->GetActorRotation().RotateVector(FVector(-16, 0, 22));
            Items[i]->SetVisibility(true);
            Items[i]->SetWorldLocation(FMath::Lerp(Shown[i], Hand, K * K * (3 - 2 * K)) + FVector(0, 0, 26 * FMath::Sin(K * PI)));
            Items[i]->SetWorldScale3D(FVector(2.1f * (1 - .55f * K)));
            }
        }
        if (!Holder && !Shown.Contains(i) && L.Owner >= 0 && !L.bDelivered) { // what is stolen sticks out of the pack, so friends see who is worth saving
            int32 Rank = 0;
            for (int32 j = 0; j < i; ++j) Rank += V.Loot[j].Owner == L.Owner && !V.Loot[j].bHeavy && !V.Loot[j].bDelivered;
            const auto* Thief = Body(GetWorld(), L.Owner);
            const auto* Mine = GetWorld()->GetFirstPlayerController();
            if (Thief && Rank < 5 && !Thief->IsHidden() && !(Mine && Mine->GetViewTarget() == Thief)) {
                const FTransform Back = Thief->GetMesh()->GetSocketTransform(TEXT("peito"));
                const FQuat Turn = Thief->GetMesh()->GetComponentQuat(); // the model looks along +Y
                Items[i]->SetVisibility(true);
                Items[i]->SetWorldScale3D(FVector(.95f));
                Items[i]->SetWorldLocationAndRotation(Back.GetLocation() + Turn.RotateVector(FVector((Rank % 3 - 1) * 7, -19 - Rank / 3 * 5, 13)), Turn * FRotator(0, Rank * 50, (Rank % 3 - 1) * 14).Quaternion());
            }
        }
        if (L.bDelivered) { // the haul piles up by the door
            int32 Rank = 0;
            for (int32 j = 0; j < i; ++j) Rank += V.Loot[j].bDelivered;
            Items[i]->SetVisibility(true);
            Items[i]->SetWorldLocationAndRotation(At(FMart::Drop) + FVector(70 + Rank % 3 * 26, -40 + Rank / 3 % 2 * 24, Rank / 6 * 34), FRotator(0, Rank * 37, 0));
        }
    }
    if (V.Call != LastCall) {
        if (V.Call && Chime) UGameplayStatics::PlaySound2D(this, Chime, .8f);
        LastCall = V.Call;
    }
    // The way out opens as the crew holds the dock.
    Lift = FMath::FInterpTo(Lift, V.Event == uint8(deubicho::EEvent::ExitBlocked) && V.EventPhase == uint8(deubicho::EPhase::Live) ? 0.f : V.Outcome > 0 && V.Outcome < 4 ? 1.f : FMath::Clamp(V.Hold, 0.f, 1.f), Dt, 1.6f);
    if (Shutter) Shutter->SetActorLocation(ShutterAt + FVector(0, 0, Lift * 255));
    const auto Show = [&](UStaticMeshComponent* C, int32 Cell) {
        C->SetVisibility(Cell >= 0);
        if (Cell >= 0) C->SetWorldLocationAndRotation(At(Cell) + FVector(30, 62, .5f), FRotator(0, 25, 0));
    };
    Show(KitView, V.Medical);
    Show(FuseView, V.Spare);
    DoorView->SetVisibility(V.bDoorClosed);
    const auto Solid = V.bDoorClosed ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision;
    if (DoorWall->GetCollisionEnabled() != Solid) DoorWall->SetCollisionEnabled(Solid);
    const bool bHeld = V.Crew.ContainsByPredicate([&](const FMartMemberView& M) { return M.Status == int32(ECrewStatus::Captured) && M.Cell == V.Cage; });
    const bool bAgain = Prank == deubicho::EScare::Padlock; // shut once more, for his eyes only
    BarsOpen = FMath::FInterpTo(BarsOpen, bHeld || bAgain ? 0.f : 100.f, Dt, bHeld || bAgain ? 30 : 3);
    Bars->SetWorldRotation(FRotator(0, BarsOpen, 0));
}

static int32 GPartners = -1; // testing, see Noite
static bool GSkipTitle = false; // the next night does not go through the title again
static bool GHome = false; // it goes through the burrow instead
static int32 GParty = 1; // people to wait for before the shift opens
static const TCHAR* Tape() { static const bool bGuest = FParse::Param(FCommandLine::Get(), TEXT("convidado")); return bGuest ? TEXT("FilmeC") : TEXT("Filme"); } // two copies, two films
static FString GNotice; // what to say at the title after a trip that failed
AMartController::AMartController() { bShouldPerformFullTickWhenPaused = true; }

void AMartController::BeginPlay() {
    Super::BeginPlay();
    if (!IsLocalController()) return;
    SetInputMode(FInputModeGameOnly());
    Stage = AMartStage::Find(GetWorld());
    if (!Stage) UE_LOG(LogTemp, Error, TEXT("DEU BICHO!: falta um MartStage no mapa. Rode py mapa.py."));
    SetControlRotation(FRotator(-10, -90, 0));
    if (Settled < 1) { Settled = 1; Buddies = 3; SaveConfig(); } // alone means three from the machine, also for who had played before
    Buddies = FMath::Clamp(GPartners >= 0 ? GPartners : Buddies, 0, 3);
    GPartners = -1;
    Hardness = FMath::Clamp(Hardness, 0, deubicho::Modes - 1);
    Hero = FMath::Clamp(Hero, 0, 3);
    if (!HasAuthority()) ServerHero(Hero);
    SetVolume();
    SetBright();
    Flip(GetNetMode() == NM_ListenServer ? EPage::Friends : EPage::Main); // a room just opened goes on where it was
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(), TEXT("demonstra")) && HasAuthority()) { // the game plays, films and closes itself
        GSkipTitle = true;
        FTimerHandle Start, Stop;
        GetWorldTimerManager().SetTimer(Start, FTimerDelegate::CreateWeakLambda(this, [this] { Scenes.Empty(); Open(); if (FParse::Param(FCommandLine::Get(), TEXT("filma"))) Filmar(); Piloto(); }), 6, false);
        static int32 Runs = 0;
        FParse::Value(FCommandLine::Get(), TEXT("amigos="), GParty);
        if (++Runs == 1 && FParse::Param(FCommandLine::Get(), TEXT("viagem"))) GetWorldTimerManager().SetTimer(Stop, FTimerDelegate::CreateWeakLambda(this, [this] { GSkipTitle = true; Again(); }), 90, false);
        else GetWorldTimerManager().SetTimer(Stop, FTimerDelegate::CreateWeakLambda(this, [] { FPlatformMisc::RequestExit(false); }), 150, false);
    }
#endif
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(), TEXT("convidado"))) {
        UE_LOG(LogTemp, Display, TEXT("CONVIDADO modo de rede %d, aviso \"%s\""), int32(GetNetMode()), *GNotice);
        if (GetNetMode() == NM_Client && FParse::Param(FCommandLine::Get(), TEXT("filma"))) Filmar();
        if (GetNetMode() == NM_Standalone && !GNotice.IsEmpty()) { FTimerHandle Bye; GetWorldTimerManager().SetTimer(Bye, FTimerDelegate::CreateWeakLambda(this, [] { FPlatformMisc::RequestExit(false); }), 4, false); }
    }
#endif
    if (GetNetMode() == NM_Client) GNotice = TEXT("A sala fechou.");
    if (GetNetMode() == NM_Standalone) GParty = 1;
    if (GHome && GSkipTitle && GetNetMode() == NM_Standalone) Arrive();
    else if (GSkipTitle || !HasAuthority()) { bReady = true; Tell(); }
    GSkipTitle = GHome = false;
    if (FVoiceModule::IsAvailable() && FVoiceModule::Get().IsVoiceEnabled()) {
        Mic = FVoiceModule::Get().CreateVoiceCapture(TEXT(""), 16000, 1);
        if (Mic.IsValid() && bMicOpen) Mic->Start();
    }
    if (bMicOpen && GetNetMode() != NM_Standalone) StartTalking();
}

// The story so far, before the shift.
void AMartController::Tell() {
    if (HasAuthority()) {
        auto* Save = UMartSave::Load(this);
        const int32 Count = UMartSave::Count(UMartSave::Open(Save->Book));
        if (Save->Story == 0) {
            Save->Story = 1;
            Save->Keep();
            Show(0);
        } else if (Count > 1) Show(7 + Count % UE_ARRAY_COUNT(deubicho::Family));
    }
}

// Everybody in the room sees the story, not only whoever opened it.
void AMartController::Show(uint8 What) {
    for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It) if (auto* PC = Cast<AMartController>(It->Get())) PC->ClientShow(What);
}
void AMartController::ClientShow_Implementation(uint8 What) {
    using namespace deubicho;
    const auto Play = [this](FName Where, TArrayView<const FLine> Lines) { Begin(Where, Lines.GetData(), Lines.Num()); };
    if (What == 0) Play(TEXT("Toca"), Opening);
    if (What == 1) Play(TEXT("Toca"), Homecoming);
    if (What == 2) Play(TEXT("Dom"), MeetDom);
    if (What == 3) Play(TEXT("Toca"), Freedom);
    if (What == 4) Play(TEXT("Toca"), Deal);
    if (What == 5) Play(TEXT("Toca"), Secret);
    if (What == 6) Play(TEXT("Toca"), Hidden);
    if (What >= 7) Begin(TEXT("Toca"), &Family[(What - 7) % UE_ARRAY_COUNT(Family)], 1);
}

// The next night. Alone the level just reloads. In a room everybody has to come along.
void AMartController::Again() {
    if (GetNetMode() == NM_Standalone) { RestartLevel(); return; }
    GParty = GetWorld()->GetNumPlayerControllers();
    GetWorld()->ServerTravel(TEXT("?Restart"));
}

FString AMartController::Addresses() {
    TArray<TSharedPtr<FInternetAddr>> All;
    ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->GetLocalAdapterAddresses(All);
    FString Out;
    for (const auto& A : All) if (const FString T = A->ToString(false); T.Contains(TEXT(".")) && !T.StartsWith(TEXT("127.")) && !T.StartsWith(TEXT("169.254."))) Out += (Out.IsEmpty() ? TEXT("") : TEXT("     ")) + T;
    return Out.IsEmpty() ? TEXT("sem rede") : Out;
}

void AMartController::SetVolume() {
    Volume = FMath::Clamp(Volume, 0, 10);
    if (FAudioDeviceHandle Ear = GetWorld()->GetAudioDevice()) Ear->SetTransientPrimaryVolume(Volume / 10.f);
}

void AMartController::SetBright() {
    Bright = FMath::Clamp(Bright, -2, 6);
    if (GEngine) GEngine->DisplayGamma = 2.2f + .13f * Bright; // the whole picture, films and menus too. The same thing as the console's gamma
}

static float Slack(float Stick) { return FMath::Abs(Stick) < .18f ? 0 : (Stick - .18f * FMath::Sign(Stick)) / .82f; } // no stick rests at zero
// A gamepad is a keyboard with fewer keys: every button becomes the key that already does the job.
bool AMartController::InputKey(const FInputKeyEventArgs& Params) {
    static const TMap<FKey, FKey> Pad = {{EKeys::Gamepad_FaceButton_Bottom, EKeys::SpaceBar}, {EKeys::Gamepad_FaceButton_Left, EKeys::E}, {EKeys::Gamepad_FaceButton_Right, EKeys::C}, {EKeys::Gamepad_FaceButton_Top, EKeys::F},
        {EKeys::Gamepad_LeftShoulder, EKeys::Q}, {EKeys::Gamepad_RightShoulder, EKeys::R}, {EKeys::Gamepad_LeftTrigger, EKeys::RightMouseButton}, {EKeys::Gamepad_RightTrigger, EKeys::LeftMouseButton}, {EKeys::Gamepad_LeftThumbstick, EKeys::LeftShift},
        {EKeys::Gamepad_RightThumbstick, EKeys::H}, {EKeys::Gamepad_Special_Right, EKeys::Escape}, {EKeys::Gamepad_Special_Left, EKeys::Tab},
        {EKeys::Gamepad_DPad_Up, EKeys::Up}, {EKeys::Gamepad_DPad_Down, EKeys::Down}, {EKeys::Gamepad_DPad_Left, EKeys::Left}, {EKeys::Gamepad_DPad_Right, EKeys::Right}};
    if (Params.Key.IsGamepadKey()) { if (!Params.Key.IsAnalog() || FMath::Abs(Params.AmountDepressed) > .4f) bPad = true; }
    else if (!Params.Key.IsAnalog() || FMath::Abs(Params.AmountDepressed) > 2) bPad = false;
    const FKey* As = Pad.Find(Params.Key);
    if (!As) return Super::InputKey(Params);
    FInputKeyEventArgs Copy = Params;
    Copy.Key = *As;
    if (*As == EKeys::E && Seen >= int32(ECrewStatus::Downed) && Seen <= int32(ECrewStatus::Captured)) Copy.Key = EKeys::X; // on the floor or on the chain the same button struggles
    return Super::InputKey(Copy);
}

// Every command there is. The pause menu prints this and Docs/COMANDOS.md says the same.
struct FBind { const TCHAR* Does; const TCHAR* Keys; const TCHAR* Pad; };
static const FBind GBinds[] = {
    {TEXT("andar  /  olhar"), TEXT("W A S D  /  mouse"), TEXT("analógicos")},
    {TEXT("correr   (segurar)"), TEXT("Shift"), TEXT("L3")},
    {TEXT("agachar   (segurar)"), TEXT("C ou Ctrl"), TEXT("B")},
    {TEXT("pular  /  soltar a escada"), TEXT("Espaço"), TEXT("A")},
    {TEXT("usar, pegar, entregar, agarrar a escada"), TEXT("E"), TEXT("X")},
    {TEXT("lanterna  /  levantar  /  abrir a jaula"), TEXT("F"), TEXT("Y")},
    {TEXT("fechar o facho   (segurar)"), TEXT("Botão direito"), TEXT("LT")},
    {TEXT("arremessar"), TEXT("Botão esquerdo"), TEXT("RT")},
    {TEXT("kit  /  debater-se  /  forçar a jaula"), TEXT("X"), TEXT("X")},
    {TEXT("gritar por ajuda"), TEXT("H"), TEXT("R3")},
    {TEXT("largar a comida ou o amigo"), TEXT("Q"), TEXT("LB")},
    {TEXT("carregar um amigo"), TEXT("G"), TEXT("direcional cima")},
    {TEXT("Achados e Perdidos"), TEXT("V"), TEXT("direcional baixo")},
    {TEXT("empurrar ou soltar o carrinho"), TEXT("R"), TEXT("RB")},
    {TEXT("entrar ou sair do carrinho  /  impulso"), TEXT("T  /  W"), TEXT("direcional esq.  /  analógico")},
    {TEXT("fuga de emergência"), TEXT("B"), TEXT("VOLTAR + cima")},
    {TEXT("ordens aos parceiros"), TEXT("0 a 6"), TEXT("direcional dir.")},
    {TEXT("gestos com a pata"), TEXT("Z, depois 1 a 5"), TEXT("só no teclado")},
    {TEXT("ver tudo   (segurar)"), TEXT("Tab"), TEXT("VOLTAR")},
    {TEXT("microfone"), TEXT("N"), TEXT("VOLTAR + baixo")},
    {TEXT("pausa"), TEXT("Esc ou P"), TEXT("MENU")},
    {TEXT("no estacionamento: gestos"), TEXT("5 a 0"), TEXT("direcional esq.")},
    {TEXT("mouse  /  visão  /  câmera calma"), TEXT("[ ]  /  - =  /  M"), TEXT("pela pausa")}};
FString AMartController::Key(const TCHAR* Which) const {
    if (!bPad) return Which;
    static const TMap<FString, FString> Names = {{TEXT("E"), TEXT("X")}, {TEXT("F"), TEXT("Y")}, {TEXT("C"), TEXT("B")}, {TEXT("Espaço"), TEXT("A")}, {TEXT("Q"), TEXT("LB")}, {TEXT("R"), TEXT("RB")}, {TEXT("H"), TEXT("R3")}, {TEXT("T"), TEXT("DIRECIONAL ESQ.")}, {TEXT("G"), TEXT("DIRECIONAL CIMA")}, {TEXT("V"), TEXT("DIRECIONAL BAIXO")}, {TEXT("B"), TEXT("VOLTAR + CIMA")}, {TEXT("Tab"), TEXT("VOLTAR")}, {TEXT("W"), TEXT("ANALÓGICO CIMA")}, {TEXT("W / S"), TEXT("ANALÓGICO")}, {TEXT("Enter"), TEXT("DIRECIONAL CIMA")}, {TEXT("1 a 4"), TEXT("DIRECIONAL DIR.")}, {TEXT("5 a 0"), TEXT("DIRECIONAL ESQ.")}};
    const FString* Found = Names.Find(FString(Which));
    return Found ? *Found : FString(Which);
}
// A friend on the chain, close enough to be pulled off it. -1 for nobody.
int32 AMartController::Tuggable() const {
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    const auto* P = GetPawn<AMartRaccoon>();
    if (!State || !P || State->View.TugLeft <= 0 || !P->Able()) return -1;
    for (int32 i = 0; i < State->View.Crew.Num(); ++i) if (i != Slot) if (const auto* Friend = Body(GetWorld(), i); Friend && Friend->Dragged() && AMartStage::Apart(P->GetActorLocation(), Friend->GetActorLocation()) < AHappyMartState::Arm) return i;
    return -1;
}
// Behind the bars: the tricks that are left tonight, or the one he is at.
FString AMartController::Caged(const FMartView& V, const FMartMemberView& Me) const {
    if (Me.bChained) return TEXT("na corrente: só um amigo solta      ") + Key(TEXT("X")) + TEXT("   sacudir as grades");
    if (!Me.bCanPick) return Key(TEXT("X")) + TEXT("   sacudir as grades");
    if (CagePick == int32(ECageTrick::Key)) return Me.Trick == uint8(ECageTrick::Key) && Me.TrickStep > 0 ? Key(TEXT("X")) + FString::Printf(TEXT("   puxar quando passar no meio   (%d de 3 erros)"), V.KeyErrors) : TEXT("A / D   mirar      ") + Key(TEXT("X")) + FString::Printf(TEXT("   jogar o laço   (%d de 3 erros)"), V.KeyErrors);
    if (CagePick == int32(ECageTrick::Squeeze)) return Me.bWedged ? TEXT("entalado! respira...") : TEXT("A  D  A  D   no ritmo da respiração   (o saque fica)");
    if (CagePick == int32(ECageTrick::Hinge)) return Key(TEXT("X")) + FString::Printf(TEXT("   girar com calma   (parafuso %d de 4)"), FMath::Min(Me.TrickStep + 1, 4));
    static const TCHAR* Names[] = {TEXT("1   pescar a chave      "), TEXT("2   se espremer      "), TEXT("3   soltar a dobradiça")};
    FString Left;
    for (int32 i = 0; i < 3; ++i) if (!(V.TricksUsed >> (i + 1) & 1)) Left += Names[i];
    return Left;
}
// What can be done where he stands, in the order the rules try it. The hint on the screen and the key read the same answer.
FString AMartController::Offer(bool& bLadder) const {
    bLadder = false;
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    const auto* P = GetPawn<AMartRaccoon>();
    if (!State || !P || !State->View.Crew.IsValidIndex(Slot)) return FString();
    const auto& V = State->View;
    const auto& Me = V.Crew[Slot];
    const auto On = [this](const TCHAR* Which, const TCHAR* Does) { return Key(Which) + TEXT("   ") + Does; };
    if (Fallen(Me.Status)) return Me.bKit ? On(TEXT("X"), TEXT("usar o kit")) : On(TEXT("H"), TEXT("gritar por ajuda"));
    if (Me.HeldBy >= 0) return On(TEXT("X"), TEXT("espernear"));
    if (Tuggable() >= 0) return On(TEXT("E"), *FString::Printf(TEXT("puxar de volta   %.0f"), FMath::CeilToFloat(V.TugLeft)));
    if (Me.Status == int32(ECrewStatus::Captured)) return P->Dragged() ? FString() : Caged(V, Me);
    if (Me.Status > int32(ECrewStatus::Wounded) && Me.Status != int32(ECrewStatus::Recovered)) return FString();
    if (P->Climbing()) return Me.Climb > 0 ? FString() : On(TEXT("W / S"), TEXT("subir e descer      ")) + On(TEXT("Espaço"), TEXT("soltar"));
    for (int32 i = 0; i < V.Crew.Num(); ++i) if (const auto& M = V.Crew[i]; i != Slot) {
        if (M.Helper == Slot) return TEXT("segura firme...");
        if (M.Helper >= 0) continue;
        if (M.Cell == Me.Cell && Fallen(M.Status)) return On(TEXT("F"), TEXT("levantar      ")) + On(TEXT("G"), TEXT("carregar"));
        if (M.Status == int32(ECrewStatus::Captured) && M.Cell == V.Cage && Dock::Manhattan(V.Cage, Me.Cell) <= 1) return On(TEXT("F"), V.CardHolder == Slot ? TEXT("abrir a jaula com o cartão") : TEXT("arrombar a jaula   (demora)"));
    }
    if (V.PromoMark == Slot) return On(TEXT("E"), TEXT("provar a amostra. sorria."));
    if (Me.Locker >= 0) return Me.bFound ? TEXT("ELE SABE.      ") + On(TEXT("E"), TEXT("sair")) : On(TEXT("E"), TEXT("sair"));
    if (P->Cart) return P->bRiding ? On(TEXT("W"), TEXT("impulso      ")) + On(TEXT("T"), TEXT("sair")) : On(TEXT("C"), TEXT("frear com os pés      ")) + On(TEXT("R"), TEXT("soltar o carrinho"));
    const FVector Here = P->Feet();
    const FVector2D At2 = AMartStage::Rules(Here);
    if (const int32 L = FMart::LockerNear({At2.X, At2.Y}); L >= 0 && FMart::LockerAt[L].cell == Me.Cell) return On(TEXT("E"), TEXT("entrar no armário"));
    if (Me.Cell == FMart::Drop && Me.PackValue > 0) return On(TEXT("E"), TEXT("entregar a comida"));
    if (Me.Cell == FMart::Exit && V.bEvidence && V.Delivered >= V.Required && !V.bPowered) return On(TEXT("B"), V.bEmergency ? TEXT("cancelar a fuga de emergência") : TEXT("fuga de emergência   (metade dos pontos)"));
    const bool bPrisoner = V.Crew.ContainsByPredicate([&](const FMartMemberView& M) { return M.Status == int32(ECrewStatus::Captured) && M.Cell == V.Cage; });
    if (Me.Cell == FMart::Card && V.CardHolder < 0) return On(TEXT("E"), TEXT("pegar o cartão da jaula"));
    if (Me.Cell == FMart::Panel && (bPrisoner || !V.bHatchOpen)) return On(TEXT("E"), bPrisoner ? TEXT("destravar a jaula pelo painel   (ele ouve)") : TEXT("abrir o atalho para a sala dele"));
    if (Me.Cell == FMart::Breaker && bPrisoner) return On(TEXT("E"), TEXT("desarmar a trava da jaula   (apaga a loja)"));
    if (Me.Cell == FMart::Security && !V.bEvidence && V.bCameras) return On(TEXT("E"), TEXT("copiar a fita"));
    if (Me.Cell == V.Medical && !Me.bKit) return On(TEXT("E"), TEXT("pegar o kit"));
    if (Me.Cell == V.Spare && !V.bFuse) return On(TEXT("E"), TEXT("pegar o fusível"));
    for (const auto& L : V.Loot) if (L.Cell == Me.Cell && !L.bDelivered && FVector::Dist2D(Rest(L), Here) < (L.Id == L.Cell ? FMart::Reach : 180)) return On(TEXT("E"), L.bHeavy ? TEXT("pegar   (pesado)") : TEXT("pegar"));
    if (Me.Cell == FMart::Switch) return On(TEXT("E"), V.bPowered ? TEXT("desligar a energia") : TEXT("religar a energia"));
    if (Me.Cell == FMart::Counter && V.bFuse && V.bPowered && V.Crew.ContainsByPredicate([&](const FMartMemberView& M) { return Claimable(M, V.Cage); })) return On(TEXT("V"), TEXT("trazer um parceiro de volta   (gasta o fusível)"));
    FVector Low, High, Out;
    if (P->Rung(Low, High, Out)) { bLadder = true; return On(TEXT("E"), Here.Z > (Low.Z + High.Z) / 2 ? TEXT("descer pela escada") : TEXT("subir a escada")); }
    if (P->CartNear() && !Me.bHidden) return On(TEXT("R"), TEXT("empurrar      ")) + On(TEXT("T"), TEXT("entrar no carrinho"));
    if (Me.bHidden) return Me.bStale ? TEXT("ele já conhece este esconderijo") : TEXT("escondido");
    if (!V.bPowered && !P->bLamp) return On(TEXT("F"), TEXT("lanterna"));
    return FString();
}

// Esc. Alone the store waits. In a room it does not.
bool AMartController::Menu() {
    if (!bDialing && !(OnTitle() && !bMenu && Page != EPage::Main) && (WasInputKeyJustPressed(EKeys::Escape) || WasInputKeyJustPressed(EKeys::P))) { // on the title Esc first closes the open page
        bMenu = !bMenu;
        Row = 0;
        if (GetNetMode() == NM_Standalone) SetPause(bMenu && !OnTitle());
        return true;
    }
    if (!bMenu) return false;
    FVector2D At, Size;
    const bool bMoved = Point(At, Size);
    const double K = FMath::Max(Size.Y / 1080, .55);
    const int32 Over = At.X > Size.X * .25 && At.X < Size.X * .75 ? FMath::FloorToInt32((At.Y - Size.Y * .24 + 6 * K) / (44 * K)) : -1;
    const bool bClick = Over >= 0 && Over < MenuRows && WasInputKeyJustPressed(EKeys::LeftMouseButton);
    if ((bMoved || bClick) && Over >= 0 && Over < MenuRows) Row = Over;
    if (WasInputKeyJustPressed(EKeys::S) || WasInputKeyJustPressed(EKeys::Down)) Row = (Row + 1) % MenuRows;
    if (WasInputKeyJustPressed(EKeys::W) || WasInputKeyJustPressed(EKeys::Up)) Row = (Row + MenuRows - 1) % MenuRows;
    const int32 Turn = int32(WasInputKeyJustPressed(EKeys::D) || WasInputKeyJustPressed(EKeys::Right)) - int32(WasInputKeyJustPressed(EKeys::A) || WasInputKeyJustPressed(EKeys::Left)) + (bClick ? (At.X < Size.X / 2 ? -1 : 1) : 0);
    const bool bGo = bClick || WasInputKeyJustPressed(EKeys::Enter) || WasInputKeyJustPressed(EKeys::SpaceBar);
    if (Turn) {
        if (Row == 1) { Volume += Turn; SetVolume(); }
        if (Row == 2) Sensitivity = FMath::Clamp(Sensitivity + Turn * .1f, .2f, 3.f);
        if (Row == 3) ViewAngle = FMath::Clamp(ViewAngle + Turn * 5, 65.f, 105.f);
        if (Row == 4) bCalmCamera = !bCalmCamera;
        if (Row == 5) bFewFlashes = !bFewFlashes;
        if (Row == 6) { Bright += Turn; SetBright(); }
        if (Row == 7) Captions = FMath::Clamp(Captions + Turn, 0, 2);
        if (Row == 8) if (auto* G = GEngine->GetGameUserSettings()) { G->SetOverallScalabilityLevel(FMath::Clamp(Quality() + Turn, 0, 3)); G->ApplySettings(false); }
        SaveConfig();
    }
    if (WasInputKeyJustPressed(EKeys::C) || (bGo && Row == 0)) { bMenu = false; SetPause(false); }
    if (Turn && Row == 11) Extra = (Extra + Turn + 5) % 5;
    if (bGo && !bClick && Row == 11 && UMartSave::Load(this)->Films >> Extra & 1 && (!bReady || bHome)) { // only what was already seen, and never in the middle of a shift
        bMenu = false;
        SetPause(false);
        AActor* Was = GetViewTarget();
        Roll({uint8(Extra)}, [this, Was] { if (IsValid(Was)) SetViewTarget(Was); });
    }
    if (bGo && Row == 12) { SetPause(false); GNotice.Empty(); GSkipTitle = false; UGameplayStatics::OpenLevel(this, FName(*GetWorld()->GetOutermost()->GetName())); }
    if (bGo && Row == 13) ConsoleCommand(TEXT("quit"));
    if ((Turn || (bGo && !bClick)) && Row == 14) { VoiceDeal = VoiceDeal == 1 ? 2 : 1; SaveConfig(); if (VoiceDeal == 2) { Parrot.Forget(); Outbox.Empty(); if (GetNetMode() != NM_Standalone) ServerLend(0, 0, 0, {}); } }
    return true;
}
int32 AMartController::Quality() {
    auto* G = GEngine->GetGameUserSettings();
    return G ? FMath::Clamp(G->GetOverallScalabilityLevel() < 0 ? 3 : G->GetOverallScalabilityLevel(), 0, 3) : 3;
}

bool AMartController::Dial() {
    if (!bDialing) return false;
    static const FKey Digits[] = {EKeys::Zero, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine};
    static const FKey Pad[] = {EKeys::NumPadZero, EKeys::NumPadOne, EKeys::NumPadTwo, EKeys::NumPadThree, EKeys::NumPadFour, EKeys::NumPadFive, EKeys::NumPadSix, EKeys::NumPadSeven, EKeys::NumPadEight, EKeys::NumPadNine};
    if (LastRoom.Len() < 15) {
        for (int32 i = 0; i < 10; ++i) if (WasInputKeyJustPressed(Digits[i]) || WasInputKeyJustPressed(Pad[i])) LastRoom.AppendInt(i);
        if (WasInputKeyJustPressed(EKeys::Period) || WasInputKeyJustPressed(EKeys::Comma) || WasInputKeyJustPressed(EKeys::Decimal)) LastRoom.AppendChar(TEXT('.'));
    }
    if (WasInputKeyJustPressed(EKeys::BackSpace)) LastRoom.LeftChopInline(1);
    if (WasInputKeyJustPressed(EKeys::Escape)) bDialing = false;
    if (WasInputKeyJustPressed(EKeys::Enter) && !LastRoom.IsEmpty()) {
        bDialing = false;
        SaveConfig();
        GNotice = TEXT("Não achei a sala ") + LastRoom + TEXT(". Confira o endereço e se o jogo do seu amigo está com a sala aberta.");
        Notice = TEXT("Procurando a sala ") + LastRoom + TEXT("...");
        ClientTravel(LastRoom, TRAVEL_Absolute);
    }
    return true;
}

bool AMartController::Point(FVector2D& Where, FVector2D& Screen) {
    int32 W = 0, H = 0;
    float X = -1, Y = -1;
    GetViewportSize(W, H);
    GetMousePosition(X, Y);
    Screen = FVector2D(W, H);
    Where = FVector2D(X, Y);
    const bool bMoved = !Where.Equals(Pointer, 1);
    if (bMoved) Pointer = Where;
    return bMoved;
}
FBox2D AMartController::RowBox(int32 Which, float H) {
    const float Top = H * (.36f + .053f * Which); // worked out from the height alone: the same list at the left of a wide screen
    return FBox2D(FVector2D(H * .022f, Top), FVector2D(H * .465f, Top + H * .053f));
}

FBox2D AMartController::CardBox(int32 Which, int32 Picked, float W, float H) {
    const float Room = W - Strip(H), Fit = FMath::Min(1.f, Room / (H * 1.14f)), Tall = Fit * H * (Which == Picked ? .3f : .22f), X = Strip(H) + Room / 2 + (Which - 1.5f) * Fit * H * .27f;
    return FBox2D(FVector2D(X - Tall * .4f, H * .47f - Tall / 2), FVector2D(X + Tall * .4f, H * .47f + Tall / 2));
}

bool AMartController::OnTitle() const { return !bReady && !bHome && !bParked && !Movie; }
void AMartController::Flip(EPage To) {
    const auto* Save = UMartSave::Load(this);
    Chapter = FMath::Max(1, UMartSave::Count(UMartSave::Open(Save->Book)));
    bSaved = Save->Story > 0 || Chapter > 1;
    FilmsSeen = Save->Films;
    Page = To;
    Button = 0;
}

TArray<AMartController::FTitleItem> AMartController::Items() const {
    const bool bRoom = GetNetMode() == NM_ListenServer;
    const auto* State = GetWorld()->GetGameState();
    const int32 People = State ? State->PlayerArray.Num() : 1, Bots = FMath::Clamp(Buddies, 0, FMath::Max(0, 4 - People));
    TArray<FTitleItem> All;
    const auto Add = [&All](EDoes Does, const FString& Name, const FString& Note = FString(), int32 Icon = -1, int32 Arg = 0, bool bDead = false) { All.Add(FTitleItem{Name, Note, Icon, Does, Arg, bDead}); };
    const auto Shift = [&] { // with whom, and how hard
        Add(EDoes::Partners, TEXT("PARCEIROS"), Bots ? FString::Printf(TEXT("<  %d do computador  >"), Bots) : bRoom ? FString(TEXT("<  só vocês e ele  >")) : FString(TEXT("<  ninguém vai te levantar  >")));
        Add(EDoes::Mode, TEXT("DIFICULDADE"), FString::Printf(TEXT("<  %s  >"), UTF8_TO_TCHAR(deubicho::ModeTable[FMath::Clamp(Hardness, 0, deubicho::Modes - 1)].name)));
    };
    const FString Night = FString::Printf(TEXT("noite %d"), Chapter);
    const EDoes Go = bSaved ? EDoes::Continue : EDoes::NewGame;
    switch (Page) {
    case EPage::Main:
        if (bSaved) Add(EDoes::Continue, TEXT("CONTINUAR"), Night, 0);
        Add(EDoes::NewGame, TEXT("NOVA CAMPANHA"), TEXT("do primeiro jantar"), 1);
        Add(EDoes::Friends, TEXT("JOGAR COM AMIGOS"), bRoom ? TEXT("a sala está aberta") : TEXT("até 4 na mesma rede"), 2);
        Add(EDoes::Alone, TEXT("JOGAR SOZINHO"), bRoom ? TEXT("feche a sala primeiro") : TEXT("parceiros e dificuldade"), 3, 0, bRoom);
        Add(EDoes::Looks, TEXT("PERSONALIZAÇÃO"), TEXT("quem você é no bando"), 4);
        Add(EDoes::Extras, TEXT("EXTRAS"), TEXT("rever os filmes"), 5);
        Add(EDoes::Settings, TEXT("CONFIGURAÇÕES"), TEXT("som, câmera, gráficos"), 6);
        Add(EDoes::Credits, TEXT("CRÉDITOS"), TEXT(""), 7);
        Add(EDoes::Quit, TEXT("SAIR"), TEXT("ele vai sentir sua falta"), 8);
        return All;
    case EPage::Friends:
        if (bRoom) { Add(Go, TEXT("COMEÇAR A NOITE"), Night); Shift(); Add(EDoes::LeaveRoom, TEXT("FECHAR A SALA")); }
        else { Add(EDoes::OpenRoom, TEXT("CRIAR SALA"), TEXT("H   até 4 na mesma rede")); Add(EDoes::JoinRoom, TEXT("ENTRAR EM SALA"), TEXT("J   de um amigo")); }
        break;
    case EPage::Alone: Add(Go, TEXT("COMEÇAR"), Night); Shift(); break;
    case EPage::Looks:
        for (int32 i = 0; i < 4; ++i) Add(EDoes::Hero, FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[i]])).ToUpper(), i == FMath::Clamp(Hero, 0, 3) ? TEXT("é você") : TEXT(""), -1, i);
        break;
    case EPage::Extras: {
        static const TCHAR* Films[] = {TEXT("EPISÓDIO ZERO"), TEXT("A ENTRADA"), TEXT("A FUGA"), TEXT("DE VOLTA PARA CASA"), TEXT("ALGUÉM ASSISTIA"), TEXT(""), TEXT(""), TEXT(""), TEXT("A ABERTURA")}; // in the order of AMartFilm::EReel
        for (const int32 i : {int32(AMartFilm::Video), 0, 1, 2, 3, 4}) { const bool bSeen = FilmsSeen >> i & 1; Add(EDoes::Film, Films[i], bSeen ? TEXT("") : TEXT("ainda não visto"), -1, i, !bSeen); }
        break;
    }
    case EPage::Fresh: Add(EDoes::Back, TEXT("NÃO, VOLTAR")); Add(EDoes::Wipe, TEXT("SIM, DO ZERO"), FString::Printf(TEXT("apaga a campanha da noite %d"), Chapter)); return All;
    default: break;
    }
    Add(EDoes::Back, TEXT("VOLTAR"));
    return All;
}

// ---------------------------------------------------------------- the burrow
struct FThing { FVector At; const TCHAR* Name; const TCHAR* Verb; };
static const FVector GBurrow(0, 6000, 0);
static const FThing GThings[] = {
    {FVector(0, -30, 46), TEXT("A família"), TEXT("E   ouvir")},
    {FVector(-22, -118, 84), TEXT("O quadro"), TEXT("E   olhar")},
    {FVector(84, -121, 70), TEXT("A despensa"), TEXT("E   contar")},
    {FVector(-110, -70, 24), TEXT("As roupas"), TEXT("E   trocar de guaxinim")},
    {FVector(-136, 6, 26), TEXT("O caixote dos planos"), TEXT("E   mudar o turno")},
    {FVector(140, -30, 26), TEXT("O caixote dos parceiros"), TEXT("E   chamar mais um")},
    {FVector(0, 262, 60), TEXT("A saída"), TEXT("E   ir para o HappyMart")}};

void AMartController::Arrive() {
    bHome = true;
    Tale = UMartSave::Count(UMartSave::Open(UMartSave::Load(this)->Book)) * 5;
    Feet = GBurrow + FVector(30, 150, 0);
    View4 = FRotator(-6, -94, 0);
    SetControlRotation(View4);
    Eyes = GetWorld()->SpawnActor<ACameraActor>(Feet + FVector(0, 0, 70), View4);
    Eyes->GetCameraComponent()->SetFieldOfView(ViewAngle);
    Eyes->GetCameraComponent()->SetConstraintAspectRatio(false);
    SetViewTarget(Eyes);
    if (USoundBase* S = Stage->Noise(TEXT("TemaToca"))) { Music = UGameplayStatics::SpawnSound2D(this, S, .6f); if (Music) Music->FadeIn(1.5f, .6f); }
}

void AMartController::Touch() {
    const auto C = UMartSave::Open(UMartSave::Load(this)->Book);
    const auto Tell4 = [&](const FString& Said, const FLinearColor& In = FLinearColor(1, .95f, .85f)) { Told = Said; ToldIn = In; ToldAt = GetWorld()->GetTimeSeconds(); };
    Stage->Hear2D(TEXT("LanternaClique"), 0, .5f);
    switch (Look4) {
    case 0: {
        const auto& L = deubicho::Family[Tale++ % UE_ARRAY_COUNT(deubicho::Family)];
        Tell4(FString(UTF8_TO_TCHAR(deubicho::WhoName[L.who])) + TEXT(": ") + UTF8_TO_TCHAR(L.text), FLinearColor(1, .8f, .5f));
        Stage->Hear2D(TEXT("GuaFeliz"), 2, .35f);
        break;
    }
    case 1: Tell4(C.chapter < 2 ? FString::Printf(TEXT("Noite %d. O desenho mostra seis. Na mesa, tem prato para sete."), UMartSave::Count(C)) : FString::Printf(TEXT("Noite %d. %d de 8 pistas do Beto pregadas com percevejo."), UMartSave::Count(C), C.ClueCount())); break;
    case 2: {
        const int32 Meal = FMath::Max(1, C.Meal());
        Tell4(C.pantry >= Meal * 2 ? FString::Printf(TEXT("%d de comida. Dá para dormir sem fazer conta."), C.pantry) : C.pantry >= Meal ? FString::Printf(TEXT("%d de comida. Uma noite ruim, e acaba."), C.pantry) : C.pantry ? FString::Printf(TEXT("%d de comida. Não dá um jantar."), C.pantry) : FString(TEXT("Vazia. Alguém deixou um bilhete: \"sem pressa, pai\".")));
        if (C.debt > 0) Told += FString::Printf(TEXT("   No fundo, o caderno do Dom: %d."), C.debt);
        break;
    }
    case 3: Hero = (Hero + 1) % 4; SaveConfig(); Tell4(UTF8_TO_TCHAR(deubicho::HeroLine[Hero])); Stage->Hear2D(TEXT("GuaFeliz"), 2, .6f); break;
    case 4: Hardness = (Hardness + 1) % deubicho::Modes; SaveConfig(); Tell4(FString(UTF8_TO_TCHAR(deubicho::ModeTable[Hardness].name)) + TEXT(". ") + UTF8_TO_TCHAR(deubicho::ModeTable[Hardness].line)); break;
    case 5: Buddies = (Buddies + 1) % 4; SaveConfig(); Tell4(Buddies ? FString::Printf(TEXT("%d parceiro(s) da máquina vão junto."), Buddies) : FString(TEXT("Vai sozinho. A vó não gostou."))); break;
    case 6:
        bHome = false;
        View4 = FRotator::ZeroRotator;
        Depart();
        break;
    default: break;
    }
}

bool AMartController::Home(float Dt) {
    if (!bHome) return false;
    float MX = 0, MY = 0;
    GetInputMouseDelta(MX, MY);
    View4.Yaw += (MX * 2.2f + Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightX)) * 130 * Dt) * Sensitivity;
    View4.Pitch = FMath::Clamp(View4.Pitch + (MY * 2.2f + Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightY)) * 90 * Dt) * Sensitivity, -60., 60.);
    const FVector Stick = FRotator(0, View4.Yaw, 0).RotateVector(FVector(int32(IsInputKeyDown(EKeys::W)) - int32(IsInputKeyDown(EKeys::S)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftY)), int32(IsInputKeyDown(EKeys::D)) - int32(IsInputKeyDown(EKeys::A)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftX)), 0)).GetClampedToMaxSize(1);
    FVector P = Feet - GBurrow + Stick * 105 * Dt;
    P.X = FMath::Clamp(P.X, -118., 118.);
    P.Y = FMath::Clamp(P.Y, 76., 215.); // the family has the rest of the room
    Feet = GBurrow + P;
    const float T = GetWorld()->GetTimeSeconds(), Bob = bCalmCamera ? 0 : FMath::Sin(T * 9) * 1.1f * Stick.Size();
    if (Eyes) Eyes->SetActorLocationAndRotation(Feet + FVector(0, 0, 70 + Bob + .5f * FMath::Sin(T * 1.6f)), View4);
    Stage->Perform(T - ToldAt < 3.5 && Look4 == 0 ? deubicho::Family[(Tale + UE_ARRAY_COUNT(deubicho::Family) - 1) % UE_ARRAY_COUNT(deubicho::Family)].who : -1);
    const int32 Before = Look4;
    double Best = .93;
    Look4 = -1;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(GThings)); ++i)
        if (const double Dot = FVector::DotProduct(View4.Vector(), (GBurrow + GThings[i].At - Feet - FVector(0, 0, 70)).GetSafeNormal()); Dot > Best) { Best = Dot; Look4 = i; }
    if (Before != Look4 && T - ToldAt > .5) ToldAt = FMath::Min(ToldAt, double(T) - 3); // looking away ends the talk soon
    if (Look4 >= 0 && (WasInputKeyJustPressed(EKeys::E) || WasInputKeyJustPressed(EKeys::LeftMouseButton) || WasInputKeyJustPressed(EKeys::SpaceBar))) Touch();
    return true;
}

// The films of Rules/Cinema.h, one after the other, and then whatever comes next.
void AMartController::Roll(TArray<uint8> Which, TFunction<void()> Then) {
    Programme = MoveTemp(Which);
    After = MoveTemp(Then);
    if (Music) { Music->FadeOut(.5f, 0); Music = nullptr; }
    NextReel();
}
void AMartController::ClientRoll_Implementation(const TArray<uint8>& Which) { Roll(Which, [this] { if (GetPawn()) SetViewTarget(GetPawn()); }); }
void AMartController::NextReel() {
    if (Movie) { Movie->Destroy(); Movie = nullptr; }
    if (Programme.IsEmpty()) {
        auto Then = MoveTemp(After);
        After = nullptr;
        if (Then) Then();
        return;
    }
    const uint8 Which = Programme[0];
    Programme.RemoveAt(0);
    int32 Crew = 0, Out = 0;
    bool bSeen = false;
    if (const auto* State = GetWorld()->GetGameState<AHappyMartState>()) {
        for (const auto& M : State->View.Crew) { Crew |= 1 << FMath::Clamp(M.Hero, 0, 3); if (M.Status == int32(ECrewStatus::Extracted)) Out |= 1 << FMath::Clamp(M.Hero, 0, 3); }
        bSeen = State->View.Alert != 0;
    }
    if (!Out) Crew = Out = 15; // from the menu: the good version
    Movie = AMartFilm::Roll(GetWorld(), Stage, Which, Out, bSeen, Crew);
    auto* Save = UMartSave::Load(this);
    if (Movie && !(Save->Films >> Which & 1)) { Save->Films |= 1 << Which; Save->Keep(); }
    if (!Movie) NextReel();
}
bool AMartController::Watching(float Dt) {
    if (!Movie) return false;
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (State && State->View.Crew.Num() && !State->View.bWaiting && !State->View.Outcome) { Programme.Empty(); Movie->Skip(); } // the shift has begun without us
    Stage->Mute = GetWorld()->GetTimeSeconds() + .5;
    const bool bHeld = IsInputKeyDown(EKeys::Enter) || IsInputKeyDown(EKeys::Escape) || IsInputKeyDown(EKeys::SpaceBar) || IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom);
    Movie->Holding = bHeld ? Movie->Holding + Dt : 0;
    if (Movie->Holding > .9f) Movie->Skip();
    if (Movie->Done()) NextReel();
    return true;
}
// To the car park: the first time, by way of the whole story.
void AMartController::Depart(bool bOpening) {
    auto* Save = UMartSave::Load(this);
    TArray<uint8> Reels;
    if (bOpening || !(Save->Films >> AMartFilm::Video & 1)) Reels.Add(AMartFilm::Video);
    if (Save->Story == 0) { Save->Story = 1; Save->Keep(); }
    for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It) if (auto* PC = Cast<AMartController>(It->Get()); PC && PC != this) PC->ClientRoll(Reels);
    bReady = GetNetMode() != NM_Standalone; // with friends the car park opens under his film: whoever skipped does not wait for him
    Roll(MoveTemp(Reels), [this] { // a straight cut to the car park, where the shift opens and waits, see AHappyMartState::Gather
        bReady = true;
        if (GetPawn()) SetViewTarget(GetPawn());
    });
}
// Everybody is ready: the walk to the door, the whole of it only once.
void AMartController::Enter() {
    TArray<uint8> Reels;
    Reels.Add(UMartSave::Load(this)->Films >> AMartFilm::Entrance & 1 ? AMartFilm::ShortEntrance : AMartFilm::Entrance);
    for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It) if (auto* PC = Cast<AMartController>(It->Get()); PC && PC != this) PC->ClientRoll(Reels);
    Roll(MoveTemp(Reels), [this] { bReady = true; if (GetPawn()) SetViewTarget(GetPawn()); });
}
bool AMartController::Park(float Dt) {
    auto* Yard = AMartYard::Find(GetWorld());
    auto* R = GetPawn<AMartRaccoon>();
    if (!Yard || !R || !R->Sit) { bParked = false; return Yard != nullptr; }
    if (!bParked) { // from behind, to see himself among the others
        bParked = true;
        ParkedAt = GetWorld()->GetTimeSeconds();
        SetViewTarget(R);
        SetControlRotation(FRotator(-8, -62, 0));
        R->Look(true);
    }
    float MX = 0, MY = 0;
    GetInputMouseDelta(MX, MY);
    FRotator Head = GetControlRotation().GetNormalized();
    Head.Yaw += (MX * 2.2f + Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightX)) * 136 * Dt) * Sensitivity;
    Head.Pitch = FMath::Clamp(Head.Pitch + (MY * 2.2f + Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightY)) * 88 * Dt) * Sensitivity, -78., 75.);
    SetControlRotation(Head);
    const FVector Stick = FRotator(0, Head.Yaw, 0).RotateVector(FVector(int32(IsInputKeyDown(EKeys::W)) - int32(IsInputKeyDown(EKeys::S)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftY)), int32(IsInputKeyDown(EKeys::D)) - int32(IsInputKeyDown(EKeys::A)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftX)), 0));
    R->Drive(Stick, IsInputKeyDown(EKeys::LeftShift), IsInputKeyDown(EKeys::C) || IsInputKeyDown(EKeys::LeftControl), ViewAngle, bCalmCamera, 0);
    if (WasInputKeyJustPressed(EKeys::SpaceBar) && R->Sit == 1) R->Jump(); else if (!IsInputKeyDown(EKeys::SpaceBar)) R->StopJumping();
    FVector Eye;
    FRotator Way;
    GetPlayerViewPoint(Eye, Way);
    const auto Toy = Yard->Reach(*R, Eye, Way.Vector());
    Before4 = Toy.Name;
    Verb4 = Toy.Verb;
    if (WasInputKeyJustPressed(EKeys::Enter) || WasInputKeyJustPressed(EKeys::Up)) { R->ServerYard(AMartYard::Ready); Stage->Hear2D(TEXT("LanternaClique"), 0, .7f); }
    if (WasInputKeyJustPressed(EKeys::E) && Toy.What >= 0) R->ServerYard(uint8(Toy.What));
    if (R->Sit > 1) {
        if (WasInputKeyJustPressed(EKeys::LeftMouseButton)) R->ServerYard(AMartYard::Horn);
        if (WasInputKeyJustPressed(EKeys::F)) R->ServerYard(AMartYard::Lights);
        if (WasInputKeyJustPressed(EKeys::R)) R->ServerYard(AMartYard::Radio);
        return true;
    }
    if (WasInputKeyJustPressed(EKeys::F)) { R->Look(!R->bLamp); Stage->Hear2D(TEXT("LanternaClique"), 0, .7f); }
    if (R->bRiding && (WasInputKeyJustPressed(EKeys::W) || WasInputKeyJustPressed(EKeys::Gamepad_LeftStick_Up))) R->ServerKick();
    else if (WasInputKeyJustPressed(EKeys::R)) R->ServerCart(false);
    else if (WasInputKeyJustPressed(EKeys::T) || WasInputKeyJustPressed(EKeys::Down)) R->ServerCart(true);
    if (WasInputKeyJustPressed(EKeys::Right)) { Hero = (Hero + 1) % 4; SaveConfig(); R->ServerYard(uint8(AMartYard::Dress + Hero)); }
    if (WasInputKeyJustPressed(EKeys::Left)) R->ServerYard(uint8(AMartYard::Gesture + FMath::RandRange(0, AMartYard::Gestures - 1)));
    static const FKey Digit[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero};
    for (int32 i = 0; i < 10; ++i) if (WasInputKeyJustPressed(Digit[i])) {
        if (i < 4) { Hero = i; SaveConfig(); }
        R->ServerYard(uint8(i < 4 ? AMartYard::Dress + i : AMartYard::Gesture + i - 4));
    }
    return true;
}
void AMartController::Cinema(int32 Which, float From) {
#if !UE_BUILD_SHIPPING
    if (Which < 0 || Which >= AMartFilm::Reels) return;
    AActor* Was = GetViewTarget();
    Roll({uint8(Which)}, [this, Was] { if (IsValid(Was)) SetViewTarget(Was); });
    if (Movie && From > 0) Movie->Jump(From);
#endif
}

// The title screen is the car park in front of the store.
bool AMartController::Choose() {
    if (bReady) return false;
    if (Notice.IsEmpty() && GetNetMode() == NM_Standalone) Swap(Notice, GNotice);
    if (!GetViewTarget() || !GetViewTarget()->ActorHasTag(TEXT("Titulo"))) for (TActorIterator<ACameraActor> It(GetWorld()); It; ++It) if (It->ActorHasTag(TEXT("Titulo"))) SetViewTarget(*It);
    if (Dial()) return true;
    const int32 Was = Buddies, Before = Button, Level = Hardness, Liked = Hero;
    const EPage Open4 = Page;
    TArray<FTitleItem> All = Items();
    Button = FMath::Clamp(Button, 0, All.Num() - 1);
    FVector2D At, Size;
    const bool bMoved = Point(At, Size), bPressed = WasInputKeyJustPressed(EKeys::LeftMouseButton);
    bool bClick = false;
    for (int32 i = 0; i < All.Num(); ++i) if (RowBox(i, Size.Y).IsInside(At)) { if (bMoved || bPressed) Button = i; bClick = bPressed; }
    const auto Hit = [this](const FKey& A, const FKey& B, const FKey& Stick) { return int32(WasInputKeyJustPressed(A) || WasInputKeyJustPressed(B) || WasInputKeyJustPressed(Stick)); };
    Button = (Button + Hit(EKeys::S, EKeys::Down, EKeys::Gamepad_LeftStick_Down) - Hit(EKeys::W, EKeys::Up, EKeys::Gamepad_LeftStick_Up) + All.Num()) % All.Num();
    const int32 Step = Hit(EKeys::D, EKeys::Right, EKeys::Gamepad_LeftStick_Right) - Hit(EKeys::A, EKeys::Left, EKeys::Gamepad_LeftStick_Left);
    const bool bGo = bClick || WasInputKeyJustPressed(EKeys::Enter) || WasInputKeyJustPressed(EKeys::SpaceBar);
    static const FKey Fingers[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four};
    const FTitleItem Chosen = All[Button];
    for (int32 i = 0; i < 4; ++i) { // point at who you want to be
        FVector2D Chest;
        if (WasInputKeyJustPressed(Fingers[i])) Hero = i;
        if (bPressed && At.X > Strip(Size.Y) && Chosen.Does != EDoes::Mode && Stage->Stars[i] && ProjectWorldLocationToScreen(Stage->Stars[i]->GetActorLocation() + FVector(0, 0, 45), Chest) && FVector2D::Distance(Chest, At) < Size.Y * .12) Hero = i;
    }
    if (Chosen.Does == EDoes::Partners) Buddies = bGo ? (Buddies + 1) % 4 : FMath::Clamp(Buddies + Step, 0, 3);
    if (Chosen.Does == EDoes::Mode) {
        for (int32 i = 0; i < deubicho::Modes; ++i) if (bPressed && CardBox(i, Hardness, Size.X, Size.Y).IsInside(At)) Hardness = i;
        if (Hardness == Level) Hardness = (Hardness + (bGo ? 1 : Step) + deubicho::Modes) % deubicho::Modes;
    }
    if (bGo && Chosen.Does == EDoes::Hero) Hero = Chosen.Arg;
    if (Liked != Hero) Stage->Hear2D(TEXT("GuaFeliz"), 2, .8f);
    if (Liked != Hero || Was != Buddies || Level != Hardness) SaveConfig();
    if (Page != EPage::Main && (WasInputKeyJustPressed(EKeys::Escape) || WasInputKeyJustPressed(EKeys::BackSpace) || WasInputKeyJustPressed(EKeys::C))) Flip(EPage::Main); // C is also the pad's B
    else if (GetNetMode() == NM_Standalone && (WasInputKeyJustPressed(EKeys::J) || (bGo && Chosen.Does == EDoes::JoinRoom))) { bDialing = true; Notice.Empty(); }
    else if (GetNetMode() == NM_Standalone && (WasInputKeyJustPressed(EKeys::H) || (bGo && Chosen.Does == EDoes::OpenRoom))) UGameplayStatics::OpenLevel(this, FName(*GetWorld()->GetOutermost()->GetName()), true, TEXT("listen"));
    else if (bGo && !Chosen.bDead) switch (Chosen.Does) {
    case EDoes::Continue:
        if (GetNetMode() == NM_Standalone && UMartSave::Load(this)->Story > 0) Arrive(); else Depart();
        return true;
    case EDoes::NewGame:
        if (bSaved) { Flip(EPage::Fresh); break; } // never without asking
        Depart(true);
        return true;
    case EDoes::Wipe: { // the films and the trophies stay
        auto* Save = UMartSave::Load(this);
        Save->Book = UMartSave::Close(deubicho::Campaign{});
        Save->Scars.Empty();
        Save->Story = 0;
        Save->Keep();
        Depart(true);
        return true;
    }
    case EDoes::Friends: Flip(EPage::Friends); break;
    case EDoes::Alone: Flip(EPage::Alone); break;
    case EDoes::Looks: Flip(EPage::Looks); Button = FMath::Clamp(Hero, 0, 3); break;
    case EDoes::Extras: Flip(EPage::Extras); break;
    case EDoes::Credits: Flip(EPage::Credits); break;
    case EDoes::Back: Flip(EPage::Main); break;
    case EDoes::Settings: bMenu = true; Row = 0; break; // nothing to pause: the stage goes on behind it
    case EDoes::Film: {
        AActor* Seat = GetViewTarget();
        Roll({uint8(Chosen.Arg)}, [this, Seat] { if (IsValid(Seat)) SetViewTarget(Seat); });
        return true;
    }
    case EDoes::LeaveRoom: GNotice.Empty(); GSkipTitle = false; UGameplayStatics::OpenLevel(this, FName(*GetWorld()->GetOutermost()->GetName())); break;
    case EDoes::Quit: ConsoleCommand(TEXT("quit")); break;
    default: break;
    }
    if (Level != Hardness || Was != Buddies || Before != Button || Open4 != Page) Stage->Hear2D(TEXT("LanternaClique"), 0, .8f);
    return true;
}

// Testing: jump to a night from the console.
void AMartController::Olhar(float Pitch, float Yaw) { SetControlRotation(FRotator(Pitch, Yaw, 0)); }
void AMartController::Evento(int32 Which) {
#if !UE_BUILD_SHIPPING
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>(); State && Which > 0 && Which <= deubicho::Events) State->Summon(Which);
#endif
}
void AMartController::Susto(int32 Which) {
#if !UE_BUILD_SHIPPING
    if (Which == 0) for (int32 i = 1; i < int32(deubicho::EScare::Count); ++i) UE_LOG(LogTemp, Display, TEXT("SUSTO %d = %s"), i, UTF8_TO_TCHAR(deubicho::ScareTable[i].name));
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>(); State && Stage && Which > 0 && Which < int32(deubicho::EScare::Count)) UE_LOG(LogTemp, Display, TEXT("SUSTO %d %s"), Which, Stage->Frighten(static_cast<deubicho::EScare>(Which), *State) ? TEXT("sim") : TEXT("sem lugar"));
#endif
}
void AMartController::Isca() {
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (APawn* P = GetPawn(); P && State) P->TeleportTo(AMartStage::World(State->View.GuardAt.X, State->View.GuardAt.Y) + FRotator(0, State->View.GuardYaw, 0).Vector() * 190 + FVector(0, 0, 50), FRotator::ZeroRotator);
}
void AMartController::Ir(int32 X, int32 Y) {
#if !UE_BUILD_SHIPPING
    if (HasAuthority() && GetPawn()) GetPawn()->TeleportTo(AMartStage::At(Dock::Index(X, Y)) + FVector(0, 0, 50), GetPawn()->GetActorRotation(), false, true);
#endif
}
void AMartController::Manequim() {
#if !UE_BUILD_SHIPPING
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>(); State && HasAuthority()) State->Bring(GetSlot());
#endif
}
void AMartController::Paz() {
#if !UE_BUILD_SHIPPING
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>()) State->Doze();
#endif
}
void AMartController::Roteiro(const FString& Nome) {
#if !UE_BUILD_SHIPPING
    TArray<FString> Lines;
    FFileHelper::LoadFileToStringArray(Lines, *(FPaths::ProjectSavedDir() / (Nome + TEXT(".txt"))));
    for (const FString& Row4 : Lines) {
        FString When, What;
        if (!Row4.Split(TEXT(" "), &When, &What)) continue;
        FTimerHandle Later;
        GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(this, [this, What] { ConsoleCommand(What); }), FMath::Max(.01f, FCString::Atof(*When)), false);
    }
#endif
}
void AMartController::Carrinho(int32 Itens, int32 Patas, float Segundos) {
#if !UE_BUILD_SHIPPING
    auto* R = GetPawn<AMartRaccoon>();
    if (!HasAuthority() || !R) return;
    R->LeaveCart();
    const FRotator Ahead(0, GetControlRotation().Yaw, 0);
    auto* C = AMartProp::Spawn(GetWorld(), AMartProp::Cart, FTransform(Ahead + FRotator(0, -90, 0), R->GetActorLocation() + Ahead.Vector() * 95 + FVector(0, 0, 8)));
    C->Fill(Itens);
    if (Patas < 1) { C->Hull()->SetPhysicsLinearVelocity(Ahead.Vector() * 380); return; }
    R->Haul(C, Segundos);
    AMartRaccoon* Mate = nullptr;
    if (Patas > 1) for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (*It != R && It->Able() && !It->Cart && (!Mate || FVector::DistSquared(It->GetActorLocation(), R->GetActorLocation()) < FVector::DistSquared(Mate->GetActorLocation(), R->GetActorLocation()))) Mate = *It;
    if (!Mate) return;
    Mate->TeleportTo(R->GetActorLocation(), Ahead, false, true);
    Mate->Haul(C, Segundos);
#endif
}
void AMartController::Noite(int32 Night, int32 Parceiros) {
#if !UE_BUILD_SHIPPING
    if (!HasAuthority()) return;
    auto* Save = NewObject<UMartSave>(this);
    if (Night > 1) Save->Scars = UMartSave::Load(this)->Scars;
    Save->Book = UMartSave::Close(UMartSave::Skip(Night));
    Save->Story = Night > 3 ? 2 : 1;
    Save->Keep();
    GPartners = Parceiros;
    GSkipTitle = true;
    Again();
#endif
}

void AMartController::Cena(int32 What) {
#if !UE_BUILD_SHIPPING
    if (HasAuthority()) Show(uint8(What));
#endif
}
// The empty store, from the air. The shift never opens, so nobody lives in it.
void AMartController::Planta() {
#if !UE_BUILD_SHIPPING
    if (!bSurvey && !OnTitle()) { UE_LOG(LogTemp, Warning, TEXT("PLANTA: so do titulo")); return; }
    bSurvey = !bSurvey;
    if (!bSurvey) { if (Eyes) Eyes->Destroy(); Eyes = nullptr; return; } // Choose goes back to the title's camera
    bMenu = false;
    Stage->Power(true);
    View4 = FRotator(-20, -90, 0);
    Eyes = GetWorld()->SpawnActor<ACameraActor>(AMartStage::At(FMart::Exit) + FVector(0, 0, 200), View4);
    Eyes->GetCameraComponent()->SetConstraintAspectRatio(false);
    Eyes->GetCameraComponent()->SetFieldOfView(ViewAngle);
    SetViewTarget(Eyes);
#endif
}
bool AMartController::Survey(float Dt) {
    if (!bSurvey || !Eyes) return false;
    float MX = 0, MY = 0;
    GetInputMouseDelta(MX, MY);
    View4.Yaw += (MX * 2.2f + Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightX)) * 130 * Dt) * Sensitivity;
    View4.Pitch = FMath::Clamp(View4.Pitch + (MY * 2.2f + Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightY)) * 90 * Dt) * Sensitivity, -89., 89.);
    const FVector Stick = View4.RotateVector(FVector(int32(IsInputKeyDown(EKeys::W)) - int32(IsInputKeyDown(EKeys::S)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftY)), int32(IsInputKeyDown(EKeys::D)) - int32(IsInputKeyDown(EKeys::A)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftX)), 0)) + FVector(0, 0, int32(IsInputKeyDown(EKeys::E)) - int32(IsInputKeyDown(EKeys::Q)));
    FVector Place = Eyes->GetActorLocation() + Stick * (IsInputKeyDown(EKeys::LeftShift) ? 2400 : 700) * Dt;
    static const FKey Digit[] = {EKeys::One, EKeys::Two, EKeys::Three};
    for (int32 i = 0; i < 3; ++i) if (WasInputKeyJustPressed(Digit[i])) Place.Z = Dock::Planta::FloorCm[i] + 80; // eye height on each floor
    Eyes->SetActorLocationAndRotation(Place, View4);
    if (WasInputKeyJustPressed(EKeys::Escape) || WasInputKeyJustPressed(EKeys::BackSpace)) Planta();
    return true;
}
void AMartController::Prova(const FString& Quem) {
#if !UE_BUILD_SHIPPING
    if (IsValid(Proof) || (Stage && !OnTitle())) { UE_LOG(LogTemp, Warning, TEXT("PROVA: so do titulo ou do mapa de testes, uma por vez")); return; }
    Proof = AMartProof::Begin(this, Quem);
    if (Proof && !bFilm) Filmar();
#endif
}
void AMartController::Filmar() {
#if !UE_BUILD_SHIPPING
    bFilm = !bFilm;
    if (bFilm) for (int32 i = 0; i < 9; ++i) IFileManager::Get().Delete(*(FPaths::ProjectSavedDir() / FString::Printf(TEXT("%s%d.mjpeg"), Tape(), i)));
    Reel = 0;
#endif
}
void AMartController::Film() {
#if !UE_BUILD_SHIPPING
    const double Now = FPlatformTime::Seconds();
    const auto Window = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWindow() : nullptr;
    if ((Now < FilmAt && !FApp::UseFixedTimeStep()) || FScreenshotRequest::IsScreenshotRequested() || (Window && Window->IsWindowMinimized())) return; // nothing to copy from a minimised window: the engine asserts
    FilmAt = FMath::Max(FilmAt + 1. / 15, Now - .2);
    if (!UGameViewportClient::OnScreenshotCaptured().IsBoundToObject(this)) UGameViewportClient::OnScreenshotCaptured().AddUObject(this, &AMartController::Keep);
    FScreenshotRequest::RequestScreenshot(false);
#endif
}
void AMartController::Keep(int32 Width, int32 Height, const TArray<FColor>& Shot) {
    if (!bFilm) return;
    TArray<FColor> Pixels = Shot;
    for (FColor& P : Pixels) P.A = 255;
    TArray64<uint8> Jpeg;
    FImageUtils::CompressImage(Jpeg, TEXT("jpg"), FImageView(Pixels.GetData(), Width, Height), 60);
    const FString Name = FPaths::ProjectSavedDir() / FString::Printf(TEXT("%s%d.mjpeg"), Tape(), int32((Reel += Jpeg.Num()) / 300000000) % 9); // parts small enough to copy around
    if (TUniquePtr<FArchive> File(IFileManager::Get().CreateFileWriter(*Name, FILEWRITE_Append)); File) File->Serialize(Jpeg.GetData(), Jpeg.Num());
}

// Reads the level only. The audio itself travels through the engine's voice chat.
void AMartController::Listen(float Dt) {
    if (WasInputKeyJustPressed(EKeys::N) || (IsInputKeyDown(EKeys::Tab) && WasInputKeyJustPressed(EKeys::Down))) {
        bMicOpen = !bMicOpen;
        SaveConfig();
        if (Mic.IsValid()) { if (bMicOpen) Mic->Start(); else Mic->Stop(); }
        if (GetNetMode() != NM_Standalone) { if (bMicOpen) StartTalking(); else StopTalking(); }
    }
    float Peak = 0;
    uint32 Ready = 0;
    if (Mic.IsValid() && bMicOpen && Mic->GetCaptureState(Ready) == EVoiceCaptureState::Ok && Ready > 1) {
        TArray<uint8> Bytes;
        Bytes.SetNumUninitialized(Ready);
        uint32 Got = 0;
        if (Mic->GetVoiceData(Bytes.GetData(), Ready, Got) == EVoiceCaptureState::Ok) {
            const int16* Wave = reinterpret_cast<const int16*>(Bytes.GetData());
            double Sum = 0;
            const int32 Count = int32(Got / 2);
            for (int32 i = 0; i < Count; ++i) Sum += double(Wave[i]) * Wave[i];
            // The night only, and only with his yes.
            if (const auto* Night4 = GetWorld()->GetGameState<AHappyMartState>(); VoiceDeal == 1 && Night4 && !Night4->View.bWaiting && !Night4->View.Outcome && Night4->View.Crew.IsValidIndex(Slot) && Parrot.Hear(Wave, Count, Night4->View.Crew[Slot].Status >= 2) && GetNetMode() != NM_Standalone && Posted < 8) {
                ++Posted;
                const auto Small = deubicho::FParrot::Pack(Parrot.Last().wave);
                const int32 Parts = (int32(Small.size()) + 899) / 900;
                for (int32 p = 0; p < Parts; ++p) { auto& Piece = Outbox.AddDefaulted_GetRef(); Piece = {uint8(Parrot.Last().kind), uint8(p), uint8(Parts)}; Piece.Append(Small.data() + p * 900, FMath::Min(900, int32(Small.size()) - p * 900)); }
            }
            if (Count) Peak = FMath::Clamp((FMath::Sqrt(float(Sum / Count)) - 250) / 4200, 0.f, 1.f); // below 250 is the room, not a voice
        }
        Loud = FMath::Max(Peak, Loud - Dt * 3);
    } else Loud = FMath::Max(0.f, Loud - Dt * 5);
    Lend();
    const uint8 Level = uint8(255 * FMath::Sqrt(Loud));
    auto* R = GetPawn<AMartRaccoon>();
    if (R) R->Voice = Level;
    const double Now = GetWorld()->GetTimeSeconds();
    if (Now < NextWord) return;
    NextWord = Now + .1;
    ServerSpeak(Level);
}

// Asked once, in the car park. Before and after the night nobody's voice is kept anywhere.
void AMartController::Consent() {
    const auto* Night4 = GetWorld()->GetGameState<AHappyMartState>();
    if (!Night4) return;
    if (AskVoice() && Night4->View.bWaiting && !bMenu) {
        if (WasInputKeyJustPressed(EKeys::Y)) { VoiceDeal = 1; SaveConfig(); }
        else if (WasInputKeyJustPressed(EKeys::U)) { VoiceDeal = 2; SaveConfig(); }
    }
    bool bAny = Parrot.Any() || Posted > 0;
    for (const auto& F : Flock4) bAny |= F.Any();
    if (bAny && (Night4->View.bWaiting || Night4->View.Outcome)) Hush();
}
void AMartController::Lend() {
    const double Now = GetWorld()->GetTimeSeconds();
    if (Outbox.IsEmpty() || Now < NextPost) return;
    NextPost = Now + .08; // eleven kilobytes a second: the night has more to say than this
    TArray<uint8> Piece = Outbox[0];
    Outbox.RemoveAt(0);
    const uint8 Kind = Piece[0], Part = Piece[1], Parts = Piece[2];
    Piece.RemoveAt(0, 3);
    ServerLend(Kind, Part, Parts, Piece);
}
// The slot is the one the server gave him, never one he names, and nobody makes it pass on more than a night is worth.
void AMartController::ServerLend_Implementation(uint8 Kind, uint8 Part, uint8 Parts, const TArray<uint8>& Bytes) {
    if (Slot < 0 || Slot > 3) return;
    if (Parts == 0) { for (TActorIterator<AMartController> It(GetWorld()); It; ++It) if (*It != this && It->Slot >= 0) It->ClientBorrow(uint8(Slot), 0, 0, 0, {}); return; } // he changed his mind: everybody forgets him
    if (Kind >= uint8(deubicho::ETake::Count) || Part >= Parts || Parts > 28 || Bytes.Num() > 900 || (Relayed += Bytes.Num()) > 200000) return;
    for (TActorIterator<AMartController> It(GetWorld()); It; ++It) if (*It != this && It->Slot >= 0) It->ClientBorrow(uint8(Slot), Kind, Part, Parts, Bytes);
}
void AMartController::ClientBorrow_Implementation(uint8 Who, uint8 Kind, uint8 Part, uint8 Parts, const TArray<uint8>& Bytes) {
    if (Who > 3 || Kind >= uint8(deubicho::ETake::Count) || Bytes.Num() > 900) return;
    if (Parts == 0) { Flock4[Who].Forget(); HalfTake[Who].Reset(); return; }
    auto& Half = HalfTake[Who];
    if (Part == 0) Half.Reset();
    Half.Append(Bytes);
    if (Half.Num() > deubicho::FParrot::Most / 2) { Half.Reset(); return; }
    if (Part + 1 == Parts) { Flock4[Who].Store({deubicho::FParrot::Unpack(Half.GetData(), Half.Num()), deubicho::ETake(Kind)}); Half.Reset(); }
}
void AMartController::Hush() {
    Parrot.Forget();
    for (auto& T : Flock4) T.Forget();
    for (auto& H : HalfTake) H.Empty();
    Outbox.Empty();
    Posted = 0;
}
const deubicho::FTake* AMartController::Voice4(int32 Who, deubicho::ETake Kind) const {
    return Who == Slot ? Parrot.Pick(Kind, FMath::Rand()) : Who >= 0 && Who < 4 ? Flock4[Who].Pick(Kind, FMath::Rand()) : nullptr;
}
void AMartController::Voz(int32 Kind) {
#if !UE_BUILD_SHIPPING
    const auto* Take = Voice4(Slot, deubicho::ETake(FMath::Clamp(Kind, 0, 2)));
    UE_LOG(LogTemp, Display, TEXT("VOZ %s"), Take ? *FString::Printf(TEXT("tipo %d, %.1f s"), int32(Take->kind), Take->wave.size() / 16000.f) : TEXT("nenhuma guardada"));
    if (Take && Stage && GetPawn()) Stage->Echoed(*Take, GetPawn()->GetActorLocation() - GetControlRotation().Vector() * 300, 1);
#endif
}

void AMartController::ServerSpeak_Implementation(uint8 Level) {
    auto* R = GetPawn<AMartRaccoon>();
    if (!R) return;
    R->Voice = Level;
    const double Now = GetWorld()->GetTimeSeconds();
    if (Level < 150 || Now < NextShout) return; // whispering is safe
    NextShout = Now + 1;
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>()) State->Clatter(R->GetActorLocation());
}

// What the change of state feels like to this player.
void AMartController::Watch(const FMartMemberView& Self, const FMartView& View) {
    auto* R = GetPawn<AMartRaccoon>();
    const double Now = GetWorld()->GetTimeSeconds();
    if (Self.Status != Seen) {
        const bool bHit = Self.Status == int32(ECrewStatus::Wounded) || Self.Status == int32(ECrewStatus::Downed);
        if (bHit) { Stage->Hurt = 1; if (R && !bCalmCamera) R->Jolt(AMartStage::World(View.GuardAt.X, View.GuardAt.Y)); if (Stage->Thud) UGameplayStatics::PlaySound2D(this, Stage->Thud); }
        if (Self.Status == int32(ECrewStatus::Captured) && Self.bSwept) { // nobody came: black, and he wakes behind the bars
            if (PlayerCameraManager) { PlayerCameraManager->StartCameraFade(1, 0, 1.8f, FLinearColor::Black); PlayerCameraManager->SetGameCameraCutThisFrame(); }
            Stage->Hear2D(TEXT("GradeBate"), 2, .7f);
        } else if (Self.Status == int32(ECrewStatus::Captured)) { Stage->Scare(); ScareEnds = Now + 1.1; }
        Seen = Self.Status;
    }
    if (View.CatchNo != CatchSeen) { // whoever has him, he is made to look at it for as long as it wants
        const bool bMine = CatchSeen != -2 && View.CatchNo >= 0 && View.CatchOf == Slot;
        CatchSeen = View.CatchNo;
        if (bMine) {
            ScareBy = View.Catch;
            ScareEnds = FMath::Max(ScareEnds, Now + deubicho::CatchTable[FMath::Min(int32(ScareBy), int32(deubicho::ECatch::Count) - 1)].hold);
            if (R) { R->Shake(.8f); if (!bCalmCamera) R->Jolt(Stage->CatchFace(deubicho::ECatch(ScareBy))); }
        }
    }
    if (Self.Locker != Shut) {
        Shut = Self.Locker;
        if (Shut >= 0) SetControlRotation(FRotator(0, FMart::LockerAt[Shut].yaw, 0));
    }
    if (Gone(Self.Status)) for (int32 i = 0; i < View.Crew.Num(); ++i)
        if (auto* Friend = Gone(View.Crew[i].Status) ? nullptr : Body(GetWorld(), i)) { if (GetViewTarget() != Friend) SetViewTarget(Friend); Friend->Peer(GetWorld()->GetDeltaSeconds(), ViewAngle, bCalmCamera, 0); return; } // through the eyes of whoever is left
    if (R && GetViewTarget() != R) SetViewTarget(R);
}

// ---------------------------------------------------------------- the table: what is left of the night, and who eats it
struct FOption { deubicho::EChoice What; const TCHAR* Text; };
static const FOption GOptions[] = {
    {deubicho::EChoice::Obey, TEXT("Fazer o que o Dom mandou, sem perguntar   (dívida -5)")},
    {deubicho::EChoice::Question, TEXT("Perguntar ao Dom quem foi Beto")},
    {deubicho::EChoice::Share, TEXT("Dividir 6 de comida com a toca vizinha")},
    {deubicho::EChoice::Plate, TEXT("Deixar o sétimo prato no mercado   (3 de comida)")},
    {deubicho::EChoice::Sell, TEXT("Vender o lote da fábrica para o Dom   (dívida -15)")},
    {deubicho::EChoice::Burn, TEXT("Queimar o lote da fábrica")},
    {deubicho::EChoice::Sign, TEXT("Assinar o contrato do Dom")},
    {deubicho::EChoice::Break, TEXT("Rasgar o caderno da dívida")},
    {deubicho::EChoice::Publish, TEXT("Tocar a fita para a loja cheia")},
    {deubicho::EChoice::Dinner, TEXT("Pôr a mesa no corredor sete e chamar o Beto")}};
TArray<deubicho::EChoice> AMartController::Options(const deubicho::Campaign& C) {
    TArray<deubicho::EChoice> Out;
    if (!C.Pending()) for (const auto& O : GOptions) if (C.CanChoose(O.What)) Out.Add(O.What);
    return Out;
}
void AMartController::Table(const FMartView& V) {
    auto* State = GetWorld()->GetGameState<AHappyMartState>();
    const auto C = UMartSave::Open(V.Book);
    const bool bGo = WasInputKeyJustPressed(EKeys::R) || WasInputKeyJustPressed(EKeys::Enter);
    if (C.Pending()) {
        if (WasInputKeyJustPressed(EKeys::D) || WasInputKeyJustPressed(EKeys::Right)) ++Cut;
        if (WasInputKeyJustPressed(EKeys::A) || WasInputKeyJustPressed(EKeys::Left)) --Cut;
        Cut = FMath::Clamp(Cut, 0, FMath::Min(C.haul, C.debt));
        if (bGo) State->Deal(Cut);
        return;
    }
    static const FKey Digits[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine};
    const auto All = Options(C);
    for (int32 i = 0; i < All.Num() && i < 9; ++i) if (WasInputKeyJustPressed(Digits[i])) { State->Decide(All[i]); return; }
    const int32 Lines = All.Num() + int32(C.cans > 0 && C.chapter > 1);
    if (Lines) {
        Choice = (FMath::Clamp(Choice, 0, Lines - 1) + int32(WasInputKeyJustPressed(EKeys::Down)) - int32(WasInputKeyJustPressed(EKeys::Up)) + Lines) % Lines;
        if (WasInputKeyJustPressed(EKeys::E)) { if (All.IsValidIndex(Choice)) State->Decide(All[Choice]); else State->HandCan(); return; }
    }
    if (WasInputKeyJustPressed(EKeys::L)) State->HandCan();
    if (!bGo || (C.Finale() && C.Ending() == deubicho::EEnding::None)) return; // the last question has no way around
    auto* Save = UMartSave::Load(this);
    if (Save->Story < 2 && C.chapter > 1) { // the first robbery was only dinner. This is what came with it
        Save->Story = 2;
        Save->Keep();
        Roll({AMartFilm::Home, AMartFilm::Hook}, [this] { Show(2); bLeave = true; });
    } else if (C.Ending() != deubicho::EEnding::None) {
        Save->Book = UMartSave::Close(deubicho::Campaign{});
        Save->Scars.Empty();
        Save->Story = 0;
        Save->Keep();
        Show(uint8(2 + int32(C.Ending())));
        bLeave = true;
    } else { GSkipTitle = GHome = true; Again(); }
}

// A scene is a set, a camera and lines. Any key moves on, Enter skips it all.
void AMartController::Begin(FName Where, const deubicho::FLine* Lines, int32 Count) {
    Scenes.Add({Where, Lines, Count});
    if (Scenes.Num() == 1) { Line = 0; LineAt = GetWorld()->GetTimeSeconds(); Open(); }
}
void AMartController::Open() {
    if (Music) Music->FadeOut(1, 0);
    Music = nullptr;
    if (Scenes.IsEmpty()) { if (GetPawn()) SetViewTarget(GetPawn()); return; }
    if (USoundBase* S = Stage ? Stage->Noise(Scenes[0].Where == TEXT("Dom") ? TEXT("TemaDom") : TEXT("TemaToca")) : nullptr) { Music = UGameplayStatics::SpawnSound2D(this, S, .7f); if (Music) Music->FadeIn(1.5f, .7f); }
    for (TActorIterator<ACameraActor> It(GetWorld()); It; ++It) if (It->ActorHasTag(Scenes[0].Where)) SetViewTarget(*It);
}
const deubicho::FLine* AMartController::Speaking() const { return Scenes.IsEmpty() ? nullptr : &Scenes[0].Lines[FMath::Min(Line, Scenes[0].Count - 1)]; }
bool AMartController::PlayScene() {
    if (Scenes.IsEmpty()) return false;
    Stage->Perform(GetWorld()->GetTimeSeconds() - LineAt < .5 + FCStringAnsi::Strlen(Scenes[0].Lines[Line].text) * .05 ? Scenes[0].Lines[Line].who : -1);
    const double Now = GetWorld()->GetTimeSeconds();
    const auto& S = Scenes[0];
    const float Read = 1.6f + FCStringAnsi::Strlen(S.Lines[Line].text) * .055f;
    const bool bNext = Now - LineAt > .25 && (WasInputKeyJustPressed(EKeys::SpaceBar) || WasInputKeyJustPressed(EKeys::LeftMouseButton) || WasInputKeyJustPressed(EKeys::E));
    const bool bSkip = WasInputKeyJustPressed(EKeys::Enter);
    if (bSkip || ((bNext || Now - LineAt > Read) && ++Line >= S.Count)) { Scenes.RemoveAt(0); Line = 0; LineAt = Now; Open(); }
    else if (bNext || Now - LineAt > Read) LineAt = Now;
    if (Scenes.IsEmpty() && bLeave) { GSkipTitle = GHome = UMartSave::Load(this)->Story > 0; Again(); }
    return true;
}

// Testing: a second copy of the game plays through the same inputs and packets a friend would use.
FVector AMartController::Robot(const FMartView& V, bool& bLow) {
    const auto& Me = V.Crew[Slot];
    const double Now = GetWorld()->GetTimeSeconds();
    int32 Bag = 0, Goal = -1, Best = 999;
    for (const auto& L : V.Loot) Bag += L.Owner == Slot && !L.bDelivered;
    Dock::FFloor Floor;
    Floor.ClosedDoor = V.bDoorClosed ? FMart::Door : -1;
    Floor.Doors = V.Front == uint8(FMart::EGate::Gather) || V.Front == uint8(FMart::EGate::Shut) ? Dock::EFront::Shut : Dock::EFront::Middle;
    if (V.bWaiting) Goal = V.Front == uint8(FMart::EGate::Gather) ? Dock::At(0, 28 + Slot, Dock::Front) : Dock::At(0, 28 + Slot, Dock::Front - 1);
    else if (Bag >= 3) Goal = FMart::Drop;
    else {
        const auto From = Floor.Route(Me.Cell);
        for (const auto& L : V.Loot) if (L.Cell >= 0 && L.Owner < 0 && !L.bDelivered && !L.bHeavy && From.Valid(L.Cell) && From.Distance[L.Cell] < Best) { Best = From.Distance[L.Cell]; Goal = L.Cell; }
    }
    if (Now > RobotAt) {
        RobotAt = Now + 3;
        UE_LOG(LogTemp, Display, TEXT("CONVIDADO vaga %d st%d cel%d->%d mochila%d entregue%d vel%.0f gente%d noite%d"), Slot, Me.Status, Me.Cell, Goal, Bag, V.Delivered, GetPawn()->GetVelocity().Size2D(), V.Crew.Num(), V.Night);
    }
    if (Goal < 0) return FVector::ZeroVector;
    if (Goal == Me.Cell) {
        if (V.bWaiting) return FVector::ZeroVector;
        if (Now > RobotUse) { RobotUse = Now + .6; ServerAct(EMartAction::Use, -1, 1); }
        return (AMartStage::At(Goal) - GetPawn()->GetActorLocation()).GetClampedToMaxSize2D(1) * FVector(1, 1, 0);
    }
    const int32 Next = Floor.Route(Goal).Step(Me.Cell);
    if (Next < 0) return FVector::ZeroVector;
    bLow = Floor.Tile(Next) == 'H' || Floor.Tile(Me.Cell) == 'H';
    if (auto* R4 = GetPawn<AMartRaccoon>(); R4 && (R4->Climbing() || Dock::Floor(Next) != Dock::Floor(Me.Cell))) {
        if (!R4->Climbing()) R4->Climb(true);
        return FVector(0, 0, AMartStage::At(Next).Z >= R4->Feet().Z - 5 ? 1 : -1);
    }
    const FVector To = (AMartStage::At(Next) - GetPawn()->GetActorLocation()) * FVector(1, 1, 0);
    SetControlRotation(FRotator(-5, To.Rotation().Yaw, 0));
    return To;
}

// Turns keys into movement and commands. The server validates every one, so nothing here is trusted.
void AMartController::PlayerTick(float Dt) {
    Super::PlayerTick(Dt);
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (bFilm) Film();
    if (IsValid(Proof)) return;
    if (!Stage || !State) return;
    if (const bool bMouse = bMenu || (!bReady && !bHome && !bParked && !Movie && !bSurvey); bShowMouseCursor != bMouse) {
        bShowMouseCursor = bMouse;
        if (bMouse) { FInputModeGameAndUI Mode; Mode.SetHideCursorDuringCapture(false); SetInputMode(Mode); } else SetInputMode(FInputModeGameOnly());
    }
    if (Watching(Dt)) return;
    if (!bSurvey && Menu()) return;
    if (Home(Dt)) return;
    if (Scenes.Num() && !HasAuthority() && State->View.Crew.Num() && State->View.Outcome == 0) { Scenes.Empty(); Open(); } // the shift does not wait for slow readers
    if (Park(Dt)) return;
    if (Survey(Dt)) return;
    if (Choose() || PlayScene()) return;
    float MX = 0, MY = 0;
    GetInputMouseDelta(MX, MY);
    MX += Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightX)) * 62 * Dt; // about 140 degrees a second, times the sensitivity
    MY += Slack(GetInputAnalogKeyState(EKeys::Gamepad_RightY)) * 40 * Dt;
    FRotator Look = GetControlRotation().GetNormalized();
    Look.Yaw += MX * 2.2f * Sensitivity;
    const auto* Mine = GetPawn<AMartRaccoon>();
    Look.Pitch = FMath::Clamp(Look.Pitch + MY * 2.2f * Sensitivity, -80., 78.);
    if (Shut >= 0) Look.Yaw = FMart::LockerAt[Shut].yaw + FMath::Clamp(FMath::FindDeltaAngleDegrees(FMart::LockerAt[Shut].yaw, Look.Yaw), -38., 38.);
    const FVector Mine4 = Mine ? Mine->EyeAt() : FVector::ZeroVector;
    if (Mine && GetWorld()->GetTimeSeconds() < ScareEnds) Look = FMath::RInterpTo(Look, (Stage->CatchFace(deubicho::ECatch(ScareBy)) - Mine4).Rotation(), Dt, bCalmCamera ? 5 : 13).GetNormalized(); // caught: he cannot look at anything else
    else if (Mine && Mine->Dragged() && FMath::Abs(MX) + FMath::Abs(MY) < .01f) { // on his back, past his own feet, at who is pulling
        const FRotator Him = (Stage->GuardStands() + FVector(0, 0, 150) - Mine->GetActorLocation()).Rotation();
        Look.Yaw += FMath::FindDeltaAngleDegrees(Look.Yaw, Him.Yaw) * FMath::Min(1.f, Dt * 2.4f);
        Look.Pitch = FMath::FInterpTo(Look.Pitch, FMath::Clamp(Him.Pitch, -20., 40.), Dt, 2.4f);
    }
    if (Mine && Mine->bLed && !Mine->Dragged() && Mine->GetVelocity().Size2D() > 40) {
        Look.Yaw += FMath::FindDeltaAngleDegrees(Look.Yaw, Mine->GetVelocity().Rotation().Yaw) * FMath::Min(1.f, Dt * 3);
        Look.Pitch = FMath::FInterpTo(Look.Pitch, -6, Dt, 2);
    }
    SetControlRotation(Look);
    Consent();
    Listen(Dt);
    const float Was = Sensitivity + ViewAngle + bCalmCamera;
    if (WasInputKeyJustPressed(EKeys::LeftBracket)) Sensitivity = FMath::Max(.2f, Sensitivity - .1f);
    if (WasInputKeyJustPressed(EKeys::RightBracket)) Sensitivity = FMath::Min(3.f, Sensitivity + .1f);
    if (WasInputKeyJustPressed(EKeys::Hyphen)) ViewAngle = FMath::Max(65.f, ViewAngle - 5);
    if (WasInputKeyJustPressed(EKeys::Equals)) ViewAngle = FMath::Min(105.f, ViewAngle + 5);
    if (WasInputKeyJustPressed(EKeys::M)) bCalmCamera = !bCalmCamera;
    if (Was != Sensitivity + ViewAngle + bCalmCamera) SaveConfig();
    const auto& V = State->View;
    if (!V.Crew.IsValidIndex(Slot)) return;
    Watch(V.Crew[Slot], V);
    if (V.Outcome != 0) {
        if (!bEscaped) { // whoever got out drives away. Nobody out, no van
            bEscaped = true;
            if (V.Crew.ContainsByPredicate([](const FMartMemberView& M) { return M.Status == int32(ECrewStatus::Extracted); })) { AActor* Seat = GetViewTarget(); Roll({AMartFilm::Escape}, [this, Seat] { if (IsValid(Seat)) SetViewTarget(Seat); }); return; }
        }
        if (!bRead && V.Report.Num()) bRead = WasInputKeyJustPressed(EKeys::R) || WasInputKeyJustPressed(EKeys::Enter) || WasInputKeyJustPressed(EKeys::SpaceBar) || WasInputKeyJustPressed(EKeys::LeftMouseButton);
        else if (HasAuthority()) Table(V);
        return;
    }
    auto* R = GetPawn<AMartRaccoon>();
    const FRotator Flat(0, Look.Yaw, 0);
    if (R) {
        FVector Stick = Flat.RotateVector(FVector(
            int32(IsInputKeyDown(EKeys::W)) - int32(IsInputKeyDown(EKeys::S)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftY)),
            int32(IsInputKeyDown(EKeys::D)) - int32(IsInputKeyDown(EKeys::A)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftX)), 0));
        bool bLow = IsInputKeyDown(EKeys::C) || IsInputKeyDown(EKeys::LeftControl);
#if !UE_BUILD_SHIPPING
        static const bool bRobot = FParse::Param(FCommandLine::Get(), TEXT("convidado"));
        if (bRobot) Stick = Robot(V, bLow);
#endif
        if (R->Climbing()) Stick = FVector(0, 0, FMath::Clamp(int32(IsInputKeyDown(EKeys::W)) - int32(IsInputKeyDown(EKeys::S)) + Slack(GetInputAnalogKeyState(EKeys::Gamepad_LeftY)), -1.f, 1.f));
#if !UE_BUILD_SHIPPING
        if (bRobot && R->Climbing()) Stick = Robot(V, bLow);
#endif
        if (const bool bTight = R->bLamp && IsInputKeyDown(EKeys::RightMouseButton); bTight != R->bNarrow) { R->Look(R->bLamp, bTight); Stage->Hear2D(TEXT("LanternaClique"), 0, .35f); }
        float Lens4 = ViewAngle;
        if (GetWorld()->GetTimeSeconds() < ScareEnds && ScareBy) { // his face comes up against the lens: the eye closes in on it instead of leaving the body
            const FVector Face4 = Stage->CatchFace(deubicho::ECatch(ScareBy)) - R->EyeAt();
            Lens4 = FMath::Clamp(2 * FMath::RadiansToDegrees(FMath::Atan2(20 + 2 * float(deubicho::CatchTable[ScareBy].close), float(Face4.Size()))), bCalmCamera ? 60.f : 26.f, ViewAngle);
        }
        R->Drive(Stick, IsInputKeyDown(EKeys::LeftShift), bLow, Lens4, bCalmCamera, Stage->Fear);
        if (WasInputKeyJustPressed(EKeys::SpaceBar)) {
            FVector Low, High, Out;
            const double Crown = R->Feet().Z + 94;
            if (!R->Climbing()) R->Jump();
            else if (!R->Rung(Low, High, Out) || Crown < High.Z - 54 || R->Feet().Z >= High.Z - 1) R->Climb(false); // not with his head inside the floor
        } else if (!IsInputKeyDown(EKeys::SpaceBar)) R->StopJumping();
    }
    const int32 Cell = V.Crew[Slot].Cell;
    if (!bFaced) { // the night starts looking at where to go, not at a shelf
        bFaced = true;
        const auto Way = Dock::FFloor{}.Route(FMart::Security);
        if (Way.Valid(Cell) && Way.Step(Cell) != Cell) SetControlRotation(FRotator(-6, (AMartStage::At(Way.Step(Cell)) - AMartStage::At(Cell)).Rotation().Yaw, 0));
    }
    const auto Act = [&](EMartAction Action, int32 Target) { ServerAct(Action, Target, 1); };
    const auto Mate = [&](auto Wanted) {
        for (int32 i = 0; i < V.Crew.Num(); ++i) if (i != Slot && Wanted(V.Crew[i])) return i;
        return int32(-1);
    };
    if (WasInputKeyJustPressed(EKeys::O)) if (auto* From4 = IConsoleManager::Get().FindConsoleVariable(TEXT("deu.Terceira"))) From4->Set(From4->GetInt() ? 0 : 1); // eyes, or over the shoulder
    if (V.bWaiting) { // the car park: nothing to use yet, but he can dance
        static const FKey Dances[] = {EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero};
        for (int32 i = 0; i < 6; ++i) if (WasInputKeyJustPressed(Dances[i])) ServerGesture(uint8(i));
        if (WasInputKeyJustPressed(EKeys::Left)) ServerGesture(uint8(FMath::RandRange(0, 5)));
        if (WasInputKeyJustPressed(EKeys::F) && R) { R->Look(!R->bLamp); Stage->Hear2D(TEXT("LanternaClique"), 0, .7f); }
        if (R && WasInputKeyJustPressed(EKeys::R)) R->ServerCart(false);
        if (R && WasInputKeyJustPressed(EKeys::T)) R->ServerCart(true);
        if (R && R->bRiding && (WasInputKeyJustPressed(EKeys::W) || WasInputKeyJustPressed(EKeys::Gamepad_LeftStick_Up))) R->ServerKick();
        return;
    }
    // His paw talks: Z brings the wheel out, a number says it. Anything else he does puts it away.
    if (WasInputKeyJustPressed(EKeys::Z)) { bSigns = !bSigns; SignsAt = GetWorld()->GetTimeSeconds(); }
    if (bSigns) {
        static const FKey Signs[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five};
        for (int32 i = 0; i < 5; ++i) if (R && WasInputKeyJustPressed(Signs[i])) { bSigns = false; R->ServerSign(uint8(i)); return; }
        static const FKey Others[] = {EKeys::E, EKeys::F, EKeys::G, EKeys::V, EKeys::R, EKeys::T, EKeys::Q, EKeys::X, EKeys::H, EKeys::B, EKeys::SpaceBar, EKeys::LeftMouseButton, EKeys::RightMouseButton, EKeys::Tab, EKeys::Zero, EKeys::Six};
        for (const FKey& K : Others) bSigns &= !WasInputKeyJustPressed(K);
        bSigns &= R && R->Able() && !R->Cart && !R->Climbing() && GetWorld()->GetTimeSeconds() - SignsAt < 6;
    }
    if (!V.Crew[Slot].bCanPick) CagePick = 0;
    else { // nobody is coming: 1, 2 and 3 (up on the pad) choose a trick, X and A / D work it. The orders wait
        static const FKey Choices[] = {EKeys::One, EKeys::Two, EKeys::Three};
        const auto Open4 = [&](int32 Which) { return !(V.TricksUsed >> Which & 1); };
        const int32 Had = CagePick;
        for (int32 i = 0; i < 3; ++i) if (WasInputKeyJustPressed(Choices[i])) CagePick = i + 1;
        if (WasInputKeyJustPressed(EKeys::Up)) for (int32 i = 0; i < 3; ++i) if (Open4((Had + i) % 3 + 1)) { CagePick = (Had + i) % 3 + 1; break; }
        if (CagePick && !Open4(CagePick)) CagePick = 0;
        if (CagePick != Had) CageAim = 0;
        const bool bLeft = WasInputKeyJustPressed(EKeys::A) || WasInputKeyJustPressed(EKeys::Left), bRight = WasInputKeyJustPressed(EKeys::D) || WasInputKeyJustPressed(EKeys::Right);
        CageAim = FMath::Clamp(CageAim + (int32(IsInputKeyDown(EKeys::D) || IsInputKeyDown(EKeys::Right)) - int32(IsInputKeyDown(EKeys::A) || IsInputKeyDown(EKeys::Left))) * 1.5f * Dt, -1.f, 1.f);
        const int32 Push = CagePick == int32(ECageTrick::Squeeze) ? (bLeft ? 0 : bRight ? 1 : -1) : CagePick && WasInputKeyJustPressed(EKeys::X) ? 0 : -1;
        if (Push >= 0) {
            ServerDeed(EMartDeed::Trick, deubicho::CageTricks::Pack(ECageTrick(CagePick), Push, CageAim));
            if (R) R->Stretch(FVector(27, Push ? 4 : -4, -6), .35f);
        }
        const bool bNumber = WasInputKeyJustPressed(EKeys::One) || WasInputKeyJustPressed(EKeys::Two) || WasInputKeyJustPressed(EKeys::Three); // one that is gone for tonight is not an order to anybody
        if ((CagePick || bNumber) && !WasInputKeyJustPressed(EKeys::H)) return;
    }
    static const FKey Orders[] = {EKeys::Zero, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six}; // EBuddyOrder
    // The pad has no letters: its cross, alone or with Tab (the back button) held, does the rest. Tab and down is the microphone, see Listen.
    const bool bAlt = IsInputKeyDown(EKeys::Tab);
    const auto Cross = [&](const FKey& Way, bool bWith) { return bAlt == bWith && WasInputKeyJustPressed(Way); };
    const int32 Next = Cross(EKeys::Right, false) ? (LastOrder + 1) % 7 : Cross(EKeys::Right, true) ? (LastOrder + 6) % 7 : Cross(EKeys::Left, true) ? 0 : -1;
    for (int32 i = 0; i < 7; ++i) if (i == Next || WasInputKeyJustPressed(Orders[i])) { ServerOrder(uint8(i)); LastOrder = i; OrderAt = GetWorld()->GetTimeSeconds(); }
    if (WasInputKeyJustPressed(EKeys::E)) {
        bool bLadder = false;
        Offer(bLadder);
        if (const int32 Towed4 = Tuggable(); Towed4 >= 0) { ServerDeed(EMartDeed::Tug, Towed4); if (R) R->Stretch(FVector(28, -2, -12), .25f); }
        else if (R && bLadder) R->Climb(true); // his own machine takes hold, the server works out the same climb
        else { Act(EMartAction::Use, -1); if (R && !R->Climbing()) R->Stretch(FVector(26, -3, -8), .6f, deubicho::EHold::Knob); }
    }
    else if (WasInputKeyJustPressed(EKeys::F)) {
        const int32 Hurt = Mate([&](const FMartMemberView& M) { return (M.Helper < 0 || M.Helper == Slot) && ((M.Cell == Cell && Fallen(M.Status)) || (M.Status == int32(ECrewStatus::Captured) && M.Cell == V.Cage && Dock::Manhattan(M.Cell, Cell) <= 1)); }); // his own patient still counts, or F would put the torch out halfway
        if (Hurt >= 0) Act(EMartAction::Aid, Hurt);
        else if (R) { R->Look(!R->bLamp); Stage->Hear2D(TEXT("LanternaClique"), 0, .7f); }
    }
    else if (WasInputKeyJustPressed(EKeys::G) || Cross(EKeys::Up, false)) Act(EMartAction::Carry, Mate([&](const FMartMemberView& M) { return M.Helper < 0 && M.Cell == Cell && Fallen(M.Status); }));
    else if (WasInputKeyJustPressed(EKeys::V) || Cross(EKeys::Down, false)) {
        const int32 Lost = Cell == FMart::Counter && V.bFuse && V.bPowered ? Mate([&](const FMartMemberView& M) { return Claimable(M, V.Cage); }) : -1;
        if (Lost >= 0) Act(EMartAction::ReturnAtCounter, Lost);
    }
    else if (R && WasInputKeyJustPressed(EKeys::R)) R->ServerCart(false);
    else if (R && (WasInputKeyJustPressed(EKeys::T) || Cross(EKeys::Left, false))) R->ServerCart(true);
    else if (R && R->bRiding && (WasInputKeyJustPressed(EKeys::W) || WasInputKeyJustPressed(EKeys::Gamepad_LeftStick_Up))) R->ServerKick();
    else if (WasInputKeyJustPressed(EKeys::Q)) Act(EMartAction::Release, -1);
    else if (const auto& Me4 = V.Crew[Slot]; WasInputKeyJustPressed(EKeys::X)) { // one thing in each state: the kit on the floor, his body on the chain, the lock behind the bars
        if (Fallen(Me4.Status) ? Me4.bKit : Me4.HeldBy >= 0 || Me4.Status == int32(ECrewStatus::Captured)) { Act(EMartAction::SelfAid, -1); if (R) R->Stretch(Fallen(Me4.Status) ? FVector(15, -2, -12) : FVector(27, -4, -6), Fallen(Me4.Status) ? .9f : .35f); }
    }
    else if (WasInputKeyJustPressed(EKeys::H)) Act(EMartAction::Help, -1);
    else if (WasInputKeyJustPressed(EKeys::B) || Cross(EKeys::Up, true)) Act(V.bEmergency ? EMartAction::CancelEmergency : EMartAction::Emergency, -1);
    else if (WasInputKeyJustPressed(EKeys::LeftMouseButton)) Act(EMartAction::Throw, -1);
}

void AMartHUD::DrawHUD() {
    Super::DrawHUD();
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    const auto* PC = Cast<AMartController>(PlayerOwner);
    if (!Canvas || !State || !PC || !PC->Stage || IsValid(PC->Proof)) return;
    const auto& V = State->View;
    const float W = Canvas->ClipX, H = Canvas->ClipY, K = FMath::Max(H / 1080, .55f), Now = GetWorld()->GetTimeSeconds();
    const auto Text = [&](const FString& S, float X, float Y, FLinearColor C, int32 Size, bool bCentre, bool bThin = false) {
        FCanvasTextItem Item(FVector2D(X, Y), FText::FromString(S), GEngine->GetLargeFont(), C);
        Item.SlateFontInfo = FCoreStyle::GetDefaultFontStyle(bThin ? "Regular" : "Black", FMath::RoundToInt(Size * K));
        Item.bCentreX = bCentre;
        if (C.R + C.G + C.B > .2f) Item.EnableShadow(FLinearColor(0, 0, 0, .9f * C.A), FVector2D(2 * K)); // black on yellow needs none
        Canvas->DrawItem(Item);
    };
    const FLinearColor White(1, .95f, .85f), Red(1, .1f, .06f), Gold(1, .72f, .12f), Mint(.35f, 1, .65f), Ink(.01f, .012f, .018f, .78f);
    // What the night is written on: black paper cut by hand behind every line, a yellow price tag for every key.
    // Sizes are in points of a 1080 screen: 18 is 2.2% of its height, 15 is 1.8%. Nothing to be read while playing goes below that.
    const int32 Spoken = 18 + 6 * FMath::Clamp(PC->Captions, 0, 2);
    const auto Breadth = [&](const FString& S, int32 Size, const ANSICHAR* Face) { return float(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, FCoreStyle::GetDefaultFontStyle(Face, FMath::RoundToInt(Size * K))).X); };
    const auto Slab = [&](float X, float Y, float Long, float Tall, FLinearColor C) { // the ends are never straight, and the cut is the same every frame
        static const float Cut[7] = {0, .8f, .25f, 1, .5f, .1f, .7f};
        const int32 N = FMath::Max(1, FMath::RoundToInt(Tall / (9 * K)));
        for (int32 i = 0; i < N; ++i) { // whole pixels: two translucent strips over the same row would show
            const float A = FMath::RoundToFloat(Y + Tall * i / N), B = FMath::RoundToFloat(Y + Tall * (i + 1) / N), L = Cut[i % 7] * 7 * K, R = Cut[(i * 3 + 2) % 7] * 7 * K;
            DrawRect(C, X - L, A, Long + L + R, B - A);
        }
    };
    const auto Gauge = [&](float X, float Y, float Long, float Tall, float Part, FLinearColor C) {
        DrawRect(FLinearColor(0, 0, 0, .75f), X - 2 * K, Y - 2 * K, Long + 4 * K, Tall + 4 * K);
        DrawRect(C, X, Y, Long * FMath::Clamp(Part, 0.f, 1.f), Tall);
    };
    const auto Folded = [&](const FString& S, float Room, int32 Size, const ANSICHAR* Face) {
        TArray<FString> Bits, Rows;
        S.ParseIntoArray(Bits, TEXT(" "));
        for (const FString& Bit : Bits) {
            if (Rows.Num() && Breadth(Rows.Last() + TEXT(" ") + Bit, Size, Face) <= Room) Rows.Last() += TEXT(" ") + Bit;
            else Rows.Add(Bit);
        }
        return Rows;
    };
    const auto Caption = [&](const FString& S, float X, float Foot, float Room, FLinearColor C, int32 Size, bool bThin) { // the last line ends at Foot, the others go up. Gives back its top
        const ANSICHAR* Face = bThin ? "Regular" : "Black";
        const TArray<FString> Rows = Folded(S, Room, Size, Face);
        if (!Rows.Num()) return Foot;
        const float Each = Size * 1.6f * K, Top = Foot - Rows.Num() * Each - 12 * K;
        float Long = 0;
        for (const FString& Row : Rows) Long = FMath::Max(Long, Breadth(Row, Size, Face));
        Slab(X - Long / 2 - 14 * K, Top, Long + 28 * K, Foot - Top, FLinearColor(.006f, .006f, .008f, .84f * C.A));
        for (int32 i = 0; i < Rows.Num(); ++i) Text(Rows[i], X, Top + 6 * K + i * Each, C, Size, true, bThin);
        return Top;
    };
    const auto Prompt = [&](const FString& S, float Foot, float Room, float A) { // "E   pegar      G   carregar": three spaces after a key, six between two of them
        struct FCue { FString Button, Does; float Tag = 0, Long = 0; };
        TArray<FString> Parts;
        TArray<FCue> Cues;
        TArray<int32> Firsts; // the cue that opens each row
        S.ParseIntoArray(Parts, TEXT("      "));
        float Sum = 0;
        for (const FString& Part : Parts) {
            FCue Cue;
            if (Part.Split(TEXT("   "), &Cue.Button, &Cue.Does)) { Cue.Button = PC->Key(*Cue.Button); Cue.Tag = FMath::Max(Breadth(Cue.Button, 20, "Black") + 18 * K, 38 * K); }
            else Cue.Does = Part;
            Cue.Long = Cue.Tag + (Cue.Tag > 0 ? 14 * K : 0.f) + Breadth(Cue.Does, 20, "Black");
            if (!Cues.Num() || Sum + Cue.Long > Room) { Firsts.Add(Cues.Num()); Sum = 0; }
            Sum += Cue.Long + 32 * K;
            Cues.Add(Cue);
        }
        const float Each = 50 * K, Top = Foot - Firsts.Num() * Each;
        for (int32 r = 0; r < Firsts.Num(); ++r) {
            const int32 End = r + 1 < Firsts.Num() ? Firsts[r + 1] : Cues.Num();
            const float Y = Top + r * Each;
            float Long = -32 * K;
            for (int32 i = Firsts[r]; i < End; ++i) Long += Cues[i].Long + 32 * K;
            float X = W / 2 - Long / 2;
            Slab(X - 14 * K, Y, Long + 28 * K, Each - 4 * K, FLinearColor(.006f, .006f, .008f, .84f * A));
            for (int32 i = Firsts[r]; i < End; ++i) {
                const FCue& Cue = Cues[i];
                if (Cue.Tag > 0) {
                    Slab(X, Y + 6 * K, Cue.Tag, Each - 16 * K, FLinearColor(1, .6f, .015f, A));
                    Text(Cue.Button, X + Cue.Tag / 2, Y + 7 * K, FLinearColor(.02f, .014f, .008f, A), 20, true);
                }
                Text(Cue.Does, X + Cue.Long - Breadth(Cue.Does, 20, "Black"), Y + 7 * K, FLinearColor(1, .95f, .85f, A), 20, false);
                X += Cue.Long + 32 * K;
            }
        }
        return Top;
    };
    if (PC->Movie) { // black bars, the line, the cards
        const auto* F = PC->Movie.Get();
        const auto Skip4 = [&] {
            Text(TEXT("Segure ENTER para pular"), W / 2, H * .95f, FLinearColor(1, 1, 1, F->Clock < 5 || F->Holding > 0 ? .5f : 0), 13, true, true);
            if (F->Holding > 0) DrawRect(Gold, W / 2 - 80 * K, H * .98f, 160 * K * FMath::Min(1.f, F->Holding / .9f), 3 * K);
        };
        if (UTexture* Shot = F->Picture()) { // the opening: whole, in the middle of any screen
            const float Wide = FMath::Min(W, H * 16 / 9), Tall = Wide * 9 / 16;
            DrawRect(FLinearColor::Black, 0, 0, W, H);
            if (F->Opened()) DrawTexture(Shot, (W - Wide) / 2, (H - Tall) / 2, Wide, Tall, 0, 0, 1, 1, FLinearColor::White, BLEND_Opaque);
            TArray<FString> Said;
            F->Caption().ParseIntoArrayLines(Said);
            const int32 Big4 = 24 + 5 * FMath::Clamp(PC->Captions, 0, 2);
            for (int32 i = 0; i < Said.Num(); ++i) Text(Said[i], W / 2, H * .86f - (Said.Num() - 1 - i) * Big4 * 1.5f * K, White, Big4, true, true);
            Skip4();
            return;
        }
        if (F->Dark()) DrawRect(FLinearColor::Black, 0, 0, W, H);
        DrawRect(FLinearColor::Black, 0, 0, W, H * .09f);
        DrawRect(FLinearColor::Black, 0, H * .91f, W, H * .09f);
        float Age = 0;
        if (const auto* C = F->Card(Age)) {
            const float A = FMath::Clamp(FMath::Min(Age, C->length - Age) * 2.5f, 0.f, 1.f), Y = F->Dark() ? H * .4f : H * .68f;
            const FString Big = UTF8_TO_TCHAR(C->big);
            if (Big == TEXT("DEU BICHO!") && PC->Stage->Logo) { const float Wide = H * .8f; auto* T = PC->Stage->Logo.Get(); DrawTexture(T, (W - Wide) / 2, H * .2f, Wide, Wide * T->GetSizeY() / T->GetSizeX(), 0, 0, 1, 1, FLinearColor(1, 1, 1, A), BLEND_Translucent); Text(UTF8_TO_TCHAR(C->small), W / 2, H * .8f, White.CopyWithNewOpacity(A), 26, true, true); }
            else { Text(Big, W / 2, Y, White.CopyWithNewOpacity(A), F->Dark() ? 62 : 48, true); Text(UTF8_TO_TCHAR(C->small), W / 2, Y + 84 * K, Gold.CopyWithNewOpacity(A), 22, true, true); }
        }
        if (const auto* S = F->Line(); S && *S->text) {
            static const TCHAR* Names[] = {TEXT("BANDIT"), TEXT("CHONKY"), TEXT("SNEAKY"), TEXT("SPARKY"), TEXT(""), TEXT("FILHOTE"), TEXT("LOCUTOR"), TEXT("DOM GUAXIN"), TEXT("TODOS")};
            static const FLinearColor Ink4[] = {{1, .35f, .28f}, {1, .75f, .25f}, {.45f, .9f, .5f}, {.78f, .55f, 1}, White, {1, .8f, .5f}, {.6f, .85f, 1}, {1, .1f, .06f}, White};
            const int32 Size = 24 + 5 * FMath::Clamp(PC->Captions, 0, 2), Who = FMath::Clamp(S->who, 0, 8);
            Text(Names[Who], W / 2, H * .82f - 24 * K, Ink4[Who], 15, true);
            Text(UTF8_TO_TCHAR(S->text), W / 2, H * .82f, White, Size, true, true);
        }
        Skip4();
        return;
    }
    if (PC->bMenu) {
        static const TCHAR* Levels[] = {TEXT("baixo"), TEXT("médio"), TEXT("alto"), TEXT("máximo")};
        static const TCHAR* Shown[] = {TEXT("episódio zero"), TEXT("a entrada"), TEXT("a fuga"), TEXT("de volta para casa"), TEXT("alguém assistia")};
        static const TCHAR* Sizes[] = {TEXT("pequenas"), TEXT("médias"), TEXT("grandes")};
        if (Trophies < 0) { const auto* Save = UMartSave::Load(this); Trophies = Save->Feats; FilmsGot = Save->Films; }
        const int32 Earned = FMath::CountBits(uint64(Trophies));
        const FString Rows[] = {PC->OnTitle() ? TEXT("Voltar") : TEXT("Continuar"), FString::Printf(TEXT("Volume   < %d >"), PC->Volume * 10), FString::Printf(TEXT("Sensibilidade do mouse   < %.1f >"), PC->Sensitivity), FString::Printf(TEXT("Campo de visão   < %.0f >"), PC->ViewAngle),
            FString::Printf(TEXT("Câmera calma   < %s >"), PC->bCalmCamera ? TEXT("sim") : TEXT("não")), FString::Printf(TEXT("Clarões e piscadas   < %s >"), PC->bFewFlashes ? TEXT("poucos") : TEXT("todos")), FString::Printf(TEXT("Brilho   < %+d >"), PC->Bright), FString::Printf(TEXT("Legendas   < %s >"), Sizes[FMath::Clamp(PC->Captions, 0, 2)]), FString::Printf(TEXT("Gráficos   < %s >"), Levels[AMartController::Quality()]), TEXT("Comandos"), FString::Printf(TEXT("Conquistas   %d de %d"), Earned, deubicho::Feats), FString::Printf(TEXT("Rever   < %s >"), FilmsGot >> PC->Extra & 1 ? Shown[PC->Extra] : TEXT("ainda não visto")), PC->GetNetMode() == NM_Standalone ? TEXT("Voltar ao título") : TEXT("Sair da sala"), TEXT("Fechar o jogo"),
            FString::Printf(TEXT("O monstro pode imitar a sua voz   < %s >"), PC->VoiceDeal == 1 ? TEXT("sim") : TEXT("não"))};
        DrawRect(FLinearColor(0, 0, 0, .84f), 0, 0, W, H);
        Text(PC->OnTitle() ? TEXT("CONFIGURAÇÕES") : PC->GetNetMode() == NM_Standalone ? TEXT("PAUSA") : TEXT("O MERCADO NÃO PARA"), W / 2, H * .1f, Red, 60, true);
        const bool bManual = PC->Row == AMartController::Manual; // the list needs the room
        for (int32 i = 0; i < AMartController::MenuRows; ++i) Text(Rows[i], bManual ? W * .2f : W / 2, H * .24f + i * 44 * K, i == PC->Row ? Gold : White, (i == PC->Row ? 28 : 24) - (bManual ? 6 : 0), true, i != PC->Row);
        if (bManual) for (int32 i = 0; i < int32(UE_ARRAY_COUNT(GBinds)); ++i) {
            const float Y = H * .225f + i * 27 * K;
            Text(GBinds[i].Does, W * .4f, Y, White, 15, false, true);
            Text(GBinds[i].Keys, W * .655f, Y, PC->bPad ? FLinearColor(1, .95f, .85f, .55f) : Gold, 15, false);
            Text(GBinds[i].Pad, W * .82f, Y, PC->bPad ? Gold : FLinearColor(1, .95f, .85f, .55f), 15, false);
        }
        if (PC->Row == 10) for (int32 f = 0; f < deubicho::Feats; ++f) {
            const bool bGot = Trophies >> f & 1;
            Text(UTF8_TO_TCHAR(deubicho::FeatText[f].name), W * .73f, H * .2f + f * 56 * K, bGot ? Mint : FLinearColor(1, 1, 1, .4f), 17, false);
            Text(bGot ? UTF8_TO_TCHAR(deubicho::FeatText[f].line) : TEXT("ainda não"), W * .73f, H * .2f + f * 56 * K + 25 * K, FLinearColor(1, 1, 1, bGot ? .7f : .3f), 12, false, true);
        }
        Text(PC->bPad ? TEXT("DIRECIONAL escolhe e muda     A confirma     B volta") : TEXT("W / S escolhe     A / D muda     ENTER confirma     ESC volta"), W / 2, H * .9f, FLinearColor(1, 1, 1, .5f), 16, true, true);
        return;
    }
    if (PC->bSurvey) {
        const FVector Lens = PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
        const int32 c = Dock::CellAt(float(Lens.X), float(Lens.Y), float(Lens.Z) - 60), s = Dock::SectorOf(c);
        Text(FString::Printf(TEXT("PLANTA     %s     andar %d     x %d  linha %d     célula %d"), s >= 0 ? UTF8_TO_TCHAR(Dock::Planta::Sectors[s].name) : TEXT("fora"), Dock::Floor(c), c < 0 ? -1 : c % Dock::Width, c < 0 ? -1 : Dock::Row(c), c), 34 * K, 26 * K, White, 18, false);
        Text(TEXT("WASD voa   Q / E desce e sobe   Shift rápido   1 2 3 andar   Esc sai"), 34 * K, 54 * K, Gold, 14, false, true);
        return;
    }
    Trophies = -1; // read again next time the menu opens
    if (const auto* L = PC->Speaking()) {
        const bool bSet = PC->GetViewTarget() != PC->GetPawn() && PC->GetViewTarget() != PC;
        if (!bSet) DrawRect(FLinearColor::Black, 0, 0, W, H);
        DrawRect(FLinearColor::Black, 0, 0, W, H * .1f);
        DrawRect(FLinearColor::Black, 0, H * .84f, W, H * .16f);
        const float Y = bSet ? H * .865f : H * .44f;
        Text(UTF8_TO_TCHAR(deubicho::WhoName[L->who]), W / 2, Y, L->who == deubicho::Who::Dom ? Red : Gold, 20, true);
        Text(UTF8_TO_TCHAR(L->text), W / 2, Y + 36 * K, White, 30, true, true);
        Text(TEXT("Espaço continua     Enter pula"), W / 2, H * .965f, FLinearColor(1, 1, 1, .35f), 13, true, true);
        return;
    }
    if (PC->bHome) { // nothing on screen but what they are looking at
        const float Age = Now - PC->ToldAt;
        float Low = H * .86f;
        if (Age < 7) Low = FMath::Min(Low, Caption(PC->Told, W / 2, H - 70 * K, W * .7f, PC->ToldIn.CopyWithNewOpacity(FMath::Clamp(7 - Age, 0.f, 1.f)), Spoken, true) - 10 * K);
        if (PC->Look4 >= 0) Caption(GThings[PC->Look4].Name, W / 2, Prompt(GThings[PC->Look4].Verb, Low, W * .7f, 1) - 4 * K, W * .7f, Gold, 20, false);
        else DrawRect(FLinearColor(1, 1, 1, .5f), W / 2 - 1.5f * K, H / 2 - 1.5f * K, 3 * K, 3 * K);
        const auto& Level = deubicho::ModeTable[FMath::Clamp(PC->Hardness, 0, deubicho::Modes - 1)];
        Text(FString::Printf(TEXT("%s     %s     %d parceiro(s)"), *FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[FMath::Clamp(PC->Hero, 0, 3)]])), UTF8_TO_TCHAR(Level.name), PC->Buddies), 34 * K, H - 48 * K, FLinearColor(1, .95f, .85f, .8f), 15, false, true);
        return;
    }
    if (PC->bParked) { // the car park: what is in reach, who is ready, what they say
        const auto* Yard = AMartYard::Find(GetWorld());
        const auto* Me = PC->GetPawn<AMartRaccoon>();
        if (!Yard || !Me) return;
        float Low = H - 26 * K, Y = 30 * K;
        if (const float Stay = Now - PC->ParkedAt; Stay < 14) Low = Prompt(PC->Key(TEXT("1 a 4")) + TEXT("   trocar de guaxinim      ") + PC->Key(TEXT("5 a 0")) + TEXT("   gestos      ") + PC->Key(TEXT("F")) + TEXT("   lanterna"), Low, W * .8f, FMath::Clamp(14 - Stay, 0.f, 1.f)) - 8 * K;
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (It->Sit && Now < It->WordsEnd) Low = Caption(FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[It->Hero & 3]])) + TEXT(": ") + It->Words, W / 2, Low, W * .7f, White, Spoken, true) - 6 * K;
        Low = FMath::Min(Low, H * .8f);
        if (*PC->Verb4) Caption(PC->Before4, W / 2, Prompt(PC->Verb4, Low, W * .8f, 1) - 4 * K, W * .7f, Gold, 20, false);
        else if (Me->CartNear() && !Me->Cart) Prompt(PC->Key(TEXT("R")) + TEXT("   empurrar      ") + (PC->bPad ? TEXT("DIRECIONAL BAIXO") : TEXT("T")) + TEXT("   entrar no carrinho"), Low, W * .8f, 1);
        const auto Listing = [&](const FString& S, const FLinearColor& C) { Slab(30 * K, Y, Breadth(S, 18, "Black") + 24 * K, 34 * K, FLinearColor(.006f, .006f, .008f, .8f)); Text(S, 42 * K, Y + 3 * K, C, 18, false); Y += 37 * K; };
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (It->Sit) Listing(FString::Printf(TEXT("%s   %s"), *FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[It->Hero & 3]])).ToUpper(), It->bSet ? TEXT("pronto") : TEXT("...")), It->bSet ? Mint : White);
        Listing(PC->Key(TEXT("Enter")).ToUpper() + (Me->bSet ? TEXT("   ainda não") : TEXT("   estou pronto")), Me->bSet ? White : Gold);
        if (Yard->Countdown > 0) Text(FString::FromInt(FMath::CeilToInt32(Yard->Countdown)), W / 2, H * .36f, Red, 110, true);
        return;
    }
    if (!PC->bReady) {
        const auto Picture = [&](UTexture2D* T, float X, float Y, float PW, FLinearColor C) { if (T) DrawTexture(T, X, Y, PW, PW * T->GetSizeY() / T->GetSizeX(), 0, 0, 1, 1, C, BLEND_Translucent); };
        using EPage = AMartController::EPage;
        using EDoes = AMartController::EDoes;
        const float Edge = AMartController::Strip(H), Mid = Edge + (W - Edge) / 2; // the list, and the middle of what is left
        const FLinearColor Ivory(1, .93f, .8f), Coal(.02f, .014f, .008f), Paint(1, .6f, .015f);
        DrawRect(FLinearColor(.004f, .005f, .008f, .8f), 0, 0, Edge * .86f, H);
        for (int32 i = 0; i < 8; ++i) DrawRect(FLinearColor(.004f, .005f, .008f, .8f * (1 - (i + 1) / 9.f)), Edge * (.86f + .03f * i), 0, Edge * .03f + 1, H);
        if (UTexture2D* T = PC->Stage->Logo) { // whatever its shape, inside the same corner
            const float Tall = FMath::Min(H * .28f, H * .41f * T->GetSizeY() / FMath::Max(1, T->GetSizeX())), Long = Tall * T->GetSizeX() / FMath::Max(1, T->GetSizeY());
            Picture(T, H * .232f - Long / 2, H * .17f - Tall / 2, Long, FLinearColor::White);
        } else Text(TEXT("DEU BICHO!"), H * .04f, H * .12f, Red, 46, false);
        static const TCHAR* Heads[] = {TEXT(""), TEXT("JOGAR COM AMIGOS"), TEXT("JOGAR SOZINHO"), TEXT("QUEM VOCÊ É"), TEXT("EXTRAS"), TEXT("CRÉDITOS"), TEXT("APAGAR A CAMPANHA?")};
        Text(Heads[int32(PC->Page)], H * .045f, H * .322f, Gold, 17, false);
        const auto Offers = PC->Items();
        const int32 Picked = FMath::Clamp(PC->Button, 0, Offers.Num() - 1);
        const bool bMain = PC->Page == EPage::Main;
        for (int32 i = 0; i < Offers.Num(); ++i) {
            const auto& O = Offers[i];
            const FBox2D B = AMartController::RowBox(i, H);
            const float Top = B.Min.Y, Tall = B.GetSize().Y;
            const bool bOn = i == Picked, bUnder = !bMain && !O.Note.IsEmpty();
            if (bOn) { // one stroke of a dry brush
                static const float Ragged[9][2] = {{.10f, .80f}, {.035f, .93f}, {.05f, .90f}, {0, .985f}, {.02f, .955f}, {.005f, 1}, {.045f, .94f}, {.03f, .97f}, {.12f, .86f}};
                const float Long = B.GetSize().X, Slat = Tall / 9;
                for (int32 r = 0; r < 9; ++r) DrawRect(Paint, B.Min.X + Long * Ragged[r][0], Top + r * Slat, Long * (Ragged[r][1] - Ragged[r][0]), Slat + 1);
                if (PC->Stage->MenuIcons.IsValidIndex(0) && O.Icon != 0) Picture(PC->Stage->MenuIcons[0], B.Max.X - H * .046f, Top + Tall * .22f, Tall * .56f, Coal); // the paw. Continuar already has it for an icon
            }
            const FLinearColor C = O.bDead ? (bOn ? FLinearColor(.02f, .014f, .008f, .5f) : FLinearColor(1, .93f, .8f, .35f)) : bOn ? Coal : Ivory;
            if (PC->Stage->MenuIcons.IsValidIndex(O.Icon)) Picture(PC->Stage->MenuIcons[O.Icon], H * .05f, Top + Tall * .16f, Tall * .68f, C);
            Text(O.Name, bMain ? H * .108f : H * .05f, Top + (bUnder ? 1 : 9) * K, C, bUnder ? 21 : 23, false);
            if (bUnder) Text(O.Note, H * .05f, Top + 32 * K, bOn ? Coal : FLinearColor(1, .93f, .8f, .7f), 13, false);
        }
        if (bMain) Text(Offers[Picked].Note, H * .05f, H * .85f, FLinearColor(1, .93f, .8f, .75f), 15, false, true);
        Text(TEXT("GATEON Games"), H * .045f, H * .9f, Ivory, 19, false);
        Text(TEXT("Criado por Gabriel Teodoro"), H * .045f, H * .93f, Ivory, 14, false, true);

        const bool bRoom = PC->GetNetMode() == NM_ListenServer, bLooks = PC->Page == EPage::Looks;
        if (PC->bDialing) {
            DrawRect(FLinearColor(0, 0, 0, .85f), Edge, H * .4f, W - Edge, H * .3f);
            Text(TEXT("ENDEREÇO DA SALA DO SEU AMIGO"), Mid, H * .43f, Gold, 26, true);
            Text(PC->LastRoom + (FMath::Fmod(Now, 1.f) < .5f ? TEXT("_") : TEXT(" ")), Mid, H * .49f, White, 54, true);
            Text(TEXT("ENTER   entrar          ESC   voltar"), Mid, H * .62f, Mint, 21, true);
            return;
        }
        if (Offers[Picked].Does == EDoes::Mode) {
            const auto& Level = deubicho::ModeTable[FMath::Clamp(PC->Hardness, 0, deubicho::Modes - 1)];
            DrawRect(FLinearColor(0, 0, 0, .78f), Edge, H * .3f, W - Edge, H * .55f);
            for (int32 i = 0; i < deubicho::Modes; ++i) {
                const FBox2D B = AMartController::CardBox(i, PC->Hardness, W, H);
                if (PC->Stage->Cards.IsValidIndex(i)) Picture(PC->Stage->Cards[i], B.Min.X, B.Min.Y, B.GetSize().X, i == PC->Hardness ? FLinearColor::White : FLinearColor(1, 1, 1, .38f));
            }
            Text(FString(UTF8_TO_TCHAR(Level.name)) + TEXT("   ") + UTF8_TO_TCHAR(Level.title), Mid, H * .628f, PC->Hardness == 3 ? FLinearColor(1, .85f, 0) : PC->Hardness == 2 ? Red : White, 32, true);
            Text(UTF8_TO_TCHAR(Level.line), Mid, H * .68f, Gold, 20, true, true);
            Text(UTF8_TO_TCHAR(Level.rule1), Mid, H * .722f, White, 16, true, true);
            Text(UTF8_TO_TCHAR(Level.rule2), Mid, H * .754f, White, 16, true, true);
            Text(UTF8_TO_TCHAR(Level.rule3), Mid, H * .786f, White, 16, true, true);
            Text(UTF8_TO_TCHAR(deubicho::Lineup[FMath::Clamp(PC->Hardness, 0, deubicho::Modes - 1)].how), Mid, H * .818f, Mint, 16, true, true);
        }
        if (bLooks) {
            for (int32 i = 0; i < 4; ++i) if (const auto* Star = PC->Stage->Stars[i].Get()) {
                const FVector Over = Project(Star->GetActorLocation() + FVector(0, 0, 100 * Star->GetActorScale3D().Z));
                if (Over.Z > 0) Text(FString::Printf(TEXT("%d  %s"), i + 1, *FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[i]])).ToUpper()), Over.X, Over.Y, i == PC->Hero ? Gold : FLinearColor(1, .95f, .85f, .7f), i == PC->Hero ? 26 : 18, true);
            }
            const int32 Shown = Offers[Picked].Does == EDoes::Hero ? Offers[Picked].Arg : FMath::Clamp(PC->Hero, 0, 3);
            DrawRect(Ink, Edge, H * .85f, W - Edge, 44 * K);
            Text(UTF8_TO_TCHAR(deubicho::HeroLine[Shown]), Mid, H * .85f + 8 * K, White, 18, true, true);
        }
        if (PC->Page == EPage::Credits) {
            DrawRect(FLinearColor(0, 0, 0, .8f), Edge, H * .26f, W - Edge, H * .46f);
            Text(TEXT("DEU BICHO!"), Mid, H * .3f, Red, 54, true);
            Text(TEXT("GATEON Games"), Mid, H * .42f, Ivory, 30, true);
            Text(TEXT("Criado por Gabriel Teodoro"), Mid, H * .49f, Gold, 26, true);
            Text(TEXT("Feito na Unreal Engine"), Mid, H * .6f, Ivory, 18, true, true);
        }
        if (!PC->Notice.IsEmpty() || bRoom) {
            DrawRect(Ink, Edge, H * .91f, W - Edge, H * .085f);
            if (!PC->Notice.IsEmpty()) Text(PC->Notice, Mid, H * .93f, Red, 17, true, true);
            else {
                Text(FString::Printf(TEXT("SALA ABERTA   %d de 4.   No jogo do seu amigo: ENTRAR EM SALA, e digite"), State->PlayerArray.Num()), Mid, H * .915f, Mint, 17, true, true);
                Text(AMartController::Addresses(), Mid, H * .95f, White, 20, true);
            }
        }
        return;
    }
    if (!V.Crew.IsValidIndex(PC->GetSlot()) && PC->GetNetMode() == NM_Client) {
        DrawRect(FLinearColor::Black, 0, 0, W, H);
        Text(V.Crew.Num() ? TEXT("ESTA NOITE JÁ ESTÁ CHEIA") : TEXT("VOCÊ ESTÁ NA SALA"), W / 2, H * .42f, White, 44, true);
        Text(V.Crew.Num() ? TEXT("Você entra na próxima.") : FString::Printf(TEXT("%d de 4.   Esperando quem abriu a sala começar."), State->PlayerArray.Num()), W / 2, H * .5f, Mint, 26, true);
        return;
    }
    if (!V.Crew.IsValidIndex(PC->GetSlot())) { DrawRect(FLinearColor::Black, 0, 0, W, H); Text(TEXT("SEIS BOCAS NA TOCA. DESPENSA QUASE VAZIA."), W / 2, H * .42f, White, 44, true); Text(TEXT("O mercado fechou às 23h. Você tem até as 6h."), W / 2, H * .5f, Red, 28, true); return; }
    const auto& Me = V.Crew[PC->GetSlot()];
    const bool bDragged = Me.Status == int32(ECrewStatus::Captured) && Me.Cell != V.Cage;
    if (V.Outcome != 0) {
        static const TCHAR* Ends[] = {TEXT(""), TEXT("FUGA PERFEITA"), TEXT("FUGA PARCIAL"), TEXT("FUGA DE EMERGÊNCIA"), TEXT("O DIA AMANHECEU"), TEXT("DEU BICHO!")};
        static const TCHAR* Notes[] = {TEXT(""), TEXT("Jantar para todo mundo. A caçula guardou um pedaço para você."), TEXT("Tem comida na mesa. E um lugar vazio."), TEXT("Saíram correndo. A comida ficou."), TEXT("Os clientes chegaram. Explique o guaxinim."), TEXT("O Fiscal agradece a preferência.")};
        const int32 E = FMath::Clamp(V.Outcome, 0, 5);
        if (!PC->bRead && V.Report.Num() >= V.Crew.Num() * 2) { // what happened, told by somebody who was not there. The numbers are real
            using namespace deubicho;
            static const TCHAR* Won[] = {TEXT("Roubo concluído. Dignidade não encontrada."), TEXT("O jantar está salvo. A reputação, não."), TEXT("Plano A falhou. Plano B também. O C era correr."), TEXT("Tudo sob controle, menos tudo.")};
            static const TCHAR* Fell[] = {TEXT("A comida continua na loja. Vocês também."), TEXT("Tecnicamente, foi um passeio noturno."), TEXT("O plano era bom. Faltou o resto."), TEXT("Dom Guaxin pediu para não comentar.")};
            static const FLinearColor Hoods[] = {FLinearColor(.75f, .05f, .04f), FLinearColor(.95f, .6f, .05f), FLinearColor(.12f, .5f, .16f), FLinearColor(.42f, .16f, .75f)};
            const float Age = PC->Stage->EndAge;
            DrawRect(FLinearColor(.012f, .01f, .012f, .94f), 0, 0, W, H);
            Text(TEXT("RELATÓRIO DO DESASTRE"), W / 2, H * .07f, (E > 3) ? Red : Gold, 62, true);
            Text(FString::Printf(TEXT("%s     noite %d     %s"), Ends[E], V.Night, ((E > 3) ? Fell : Won)[(V.Night + V.Score) % 4]), W / 2, H * .15f, White, 21, true, true);
            const int32 N = V.Crew.Num();
            const float CW = FMath::Min(W * .215f, 430 * K), Gap = 18 * K, X0 = W / 2 - (N * CW + (N - 1) * Gap) / 2, Y0 = H * .23f, CH = H * .4f;
            for (int32 i = 0; i < N; ++i) {
                if (Age < .35f + i * .45f) continue; // one at a time, like bad news
                const float Left = X0 + i * (CW + Gap), Pop = FMath::Max(0.f, 1 - (Age - .35f - i * .45f) * 5) * 14 * K;
                const auto& M = V.Crew[i];
                const auto& T = TitleText[FMath::Clamp(V.Report[i * 2], 0, 8)];
                const FLinearColor Hood = Hoods[M.Hero % 4];
                DrawRect(FLinearColor(.05f, .045f, .05f, 1), Left, Y0 + Pop, CW, CH);
                DrawRect(Hood, Left, Y0 + Pop, CW, 9 * K);
                Text(FString(UTF8_TO_TCHAR(WhoName[Who::Bandit + Heroes[M.Hero % 4]])).ToUpper(), Left + CW / 2, Y0 + 30 * K + Pop, White, 36, true);
                Text(i == PC->GetSlot() ? TEXT("você") : M.Bot >= 0 ? TEXT("da máquina") : TEXT("parceiro"), Left + CW / 2, Y0 + 80 * K + Pop, FLinearColor(1, 1, 1, .45f), 14, true, true);
                const auto Wrapped = [&](const FString& Said, float Y, const FLinearColor& Ink2, int32 Size, int32 Wide, bool bThin) {
                    TArray<FString> Bits;
                    Said.ParseIntoArray(Bits, TEXT(" "));
                    FString Row;
                    for (int32 b = 0; b <= Bits.Num(); ++b) {
                        if (b == Bits.Num() || (Row.Len() && Row.Len() + Bits[b].Len() >= Wide)) { Text(Row, Left + CW / 2, Y, Ink2, Size, true, bThin); Y += Size * 1.45f * K; Row.Reset(); }
                        if (b < Bits.Num()) Row += (Row.Len() ? TEXT(" ") : TEXT("")) + Bits[b];
                    }
                };
                Wrapped(UTF8_TO_TCHAR(T.name), Y0 + 150 * K + Pop, Gold, 27, 19, false);
                Wrapped(FString(UTF8_TO_TCHAR(T.line)).Replace(TEXT("%d"), *FString::FromInt(V.Report[i * 2 + 1])), Y0 + 270 * K + Pop, White, 18, 34, true);
            }
            float Y = H * .68f;
            if (Age > .6f + N * .45f) for (int32 f = 0, Shown = 0; f < Feats && Shown < 4; ++f) if (V.Feats >> f & 1) {
                Text(FString(TEXT("CONQUISTA   ")) + UTF8_TO_TCHAR(FeatText[f].name), W / 2, Y, Mint, 23, true);
                Text(UTF8_TO_TCHAR(FeatText[f].line), W / 2, Y + 31 * K, FLinearColor(1, .95f, .85f, .6f), 15, true, true);
                Y += 58 * K;
                ++Shown;
            }
            Text(TEXT("ENTER   continuar"), W / 2, H * .935f, White, 20, true);
            return;
        }
        const float Mid = E < 4 && PC->Stage->Badges.Num() ? W * .39f : W / 2; // the badge needs its side of the screen
        DrawRect(FLinearColor(0, 0, 0, .82f), 0, 0, W, H);
        DrawRect(E > 3 ? Red : Gold, Mid - W * .2f, H * .335f, W * .4f, 5 * K);
        Text(Ends[E], Mid, H * .355f, E > 3 ? Red : Gold, 92, true);
        const auto C = UMartSave::Open(V.Book);
        Text(Notes[E], Mid, H * .47f, White, 26, true, true);
        Text(FString::Printf(TEXT("comida %d de %d     %d pontos"), V.Delivered, V.Required, V.Score), Mid, H * .515f, White, 26, true);
        Text(FString::Printf(TEXT("despensa %d"), C.pantry) + (C.chapter > 1 ? FString::Printf(TEXT("     dívida %d jantares     latas %d"), C.debt, C.cans) : FString()), Mid, H * .56f, Gold, 22, true);
        static const TCHAR* Suppers[] = {TEXT(""), TEXT("Hoje todo mundo comeu."), TEXT("Faltou comida. A despensa cobriu."), TEXT("Faltou comida. A toca vizinha dividiu o que tinha."), TEXT("Faltou comida. Uma cesta apareceu na porta. A dívida subiu 6.")};
        if (V.Supper) Text(Suppers[FMath::Clamp(V.Supper, 0, 4)], Mid, H * .6f, V.Supper == 1 ? Mint : Red, 19, true, true);
        if (V.Clue) {
            static const TCHAR* Clues[] = {TEXT("um crachá: BETO, turno da noite, desde 1996"), TEXT("o caderno do Dom. 1996: \"Beto, uma porta\""), TEXT("a fita: dois guaxinins entram. Um sai"), TEXT("cartões de ponto com entrada e sem saída"),
                TEXT("um cartaz da rede: \"Funcionários que não vão embora\""), TEXT("a receita da Conserva 96"), TEXT("um contrato assinado: Domingos"), TEXT("a gravação da porta")};
            Text(FString(TEXT("NA FITA   ")) + Clues[FMath::Clamp(FMath::CountTrailingZeros(uint32(V.Clue)), 0u, 7u)], Mid, H * .635f, FLinearColor(.6f, .8f, 1), 18, true, true);
        }
        float Y = H * .69f;
        if (!PC->HasAuthority()) Text(TEXT("quem abriu a sala decide a mesa"), Mid, Y, FLinearColor(1, 1, 1, .5f), 18, true, true);
        else if (C.Pending()) {
            Text(FString::Printf(TEXT("<   família %d     Dom Guaxin %d   >"), C.haul - PC->Cut, PC->Cut), Mid, Y, Gold, 34, true);
            Text(C.haul - PC->Cut < C.table ? TEXT("A / D divide     ENTER fecha a mesa     assim falta comida em casa") : TEXT("A / D divide     ENTER fecha a mesa"), Mid, Y + 54 * K, White, 17, true, true);
        } else {
            const auto All = AMartController::Options(C);
            for (int32 i = 0; i < All.Num() && i < 9; ++i, Y += 30 * K) for (const auto& O : GOptions) if (O.What == All[i]) Text(FString::Printf(TEXT("%d   %s"), i + 1, O.Text), Mid, Y, PC->bPad && i == PC->Choice ? Gold : White, 18, true, true);
            if (C.cans > 0 && C.chapter > 1) { Text(FString::Printf(TEXT("L   entregar uma lata ao Dom   (dívida -%d)"), C.CanPrice()), Mid, Y, PC->bPad && PC->Choice == All.Num() ? Gold : White, 18, true, true); Y += 30 * K; }
            Text(C.Ending() != deubicho::EEnding::None ? TEXT("R   o fim") : C.Finale() ? TEXT("Às 6h, alguém precisa segurar a porta.") : E > 3 ? TEXT("R   tentar de novo") : TEXT("R   próxima noite"), Mid, Y + 8 * K, Mint, 28, true);
        }
        const auto& Badges = PC->Stage->Badges;
        if (E < 4 && Badges.Num()) { // surviving the night earns a look at the next badge
            UTexture2D* Badge = Badges[FMath::Clamp(V.Night - 1, 0, Badges.Num() - 1)];
            const float CH = H * .62f, CW = CH * .64f;
            if (Badge) DrawTexture(Badge, W * .985f - CW, H * .19f, CW, CH, 0, 0, 1, 1, FLinearColor::White, BLEND_Translucent);
        }
        return;
    }
    const float Dread = FMath::Max(PC->Stage->Hurt * .4f, 0.f);
    if (Dread > .01f) for (int32 i = 0; i < 7; ++i) { // blood at the edges, never over what he needs to see
        const float B = H * .028f, O = i * B;
        const FLinearColor C(.32f, 0, 0, Dread * 2 * (1 - i / 7.f));
        DrawRect(C, 0, O, W, B); DrawRect(C, 0, H - O - B, W, B); DrawRect(C, O, 0, B, H); DrawRect(C, W - O - B, 0, B, H);
    }
    const auto* Holder = PC->GetPawn<AMartRaccoon>();
    const bool bOnHim = Holder && Holder->Lights(PC->Stage->GuardStands() + FVector(0, 0, 205)), bWasted = V.bAnnoyed && V.GuardWary > 0;
    Scorch = FMath::FInterpTo(Scorch, !bOnHim ? 0.f : bWasted ? .6f : V.GuardGlare, GetWorld()->GetDeltaSeconds(), 8);
    if (Scorch > .02f) for (int32 i = 0; i < 5; ++i) { // the edges warm up while his face takes the light, and redden when he shields it
        const float B = H * .018f, O = i * B, A = Scorch * .2f * (1 - i / 5.f);
        const FLinearColor C = bWasted ? FLinearColor(.6f, .06f, .02f, A) : FLinearColor(1, .85f, .5f, A);
        DrawRect(C, 0, O, W, B); DrawRect(C, 0, H - O - B, W, B); DrawRect(C, O, 0, B, H); DrawRect(C, W - O - B, 0, B, H);
    }
    if (const auto* Mine = PC->GetPawn<AMartRaccoon>(); Mine && Mine->bLamp && Me.Charge < .99f) { // the lens running hot
        Gauge(W / 2 - 80 * K, H * .56f, 160 * K, 8 * K, FMath::Max(Me.Charge, .04f), Me.Charge > 0 ? FLinearColor(1, .8f, .35f, .95f) : FLinearColor(1, .15f, .08f, .6f + .4f * FMath::Sin(Now * 12)));
    }
    if (Me.Warmth < 99) for (int32 i = 0; i < 6; ++i) { // ice creeps in from the corners of the eye
        const float B = H * .022f, O = i * B;
        const FLinearColor C(.5f, .78f, 1, (1 - Me.Warmth / 100) * .34f * (1 - i / 6.f));
        DrawRect(C, 0, O, W, B); DrawRect(C, 0, H - O - B, W, B); DrawRect(C, O, 0, B, H); DrawRect(C, W - O - B, 0, B, H);
    }
    if (V.bWaiting) { // outside: who is missing, and what they say to each other. Nothing else
        int32 Away = 0;
        for (int32 i = 0; i < V.Crew.Num(); ++i) Away += V.Crew[i].bConnected && !(V.AtDoor >> i & 1);
        const bool bHere = V.AtDoor >> PC->GetSlot() & 1;
        const bool bGo = V.Front != uint8(FMart::EGate::Gather);
        if (PC->AskVoice()) { // asked once, before anything is kept
            Text(TEXT("O monstro pode aprender a sua voz para enganar vocês no escuro?"), W / 2, H * .16f, Gold, 24, true, true);
            Text(TEXT("Uns segundos dela ficam só na memória, passam só para quem está nesta partida e somem no fim da noite. Dá para desligar nas configurações."), W / 2, H * .16f + 38 * K, White, 16, true);
            Text(TEXT("Y   pode          U   não"), W / 2, H * .16f + 70 * K, White, 22, true, true);
        }
        float Low = H - 26 * K;
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (Now < It->WordsEnd) Low = Caption(FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[It->Hero & 3]])) + TEXT(": ") + It->Words, W / 2, Low, W * .7f, White, Spoken, true) - 6 * K;
        Caption(bGo && !bHere ? FString(TEXT("entra")) : bGo && Away ? (Away == 1 ? FString(TEXT("falta 1 entrar")) : FString::Printf(TEXT("faltam %d entrarem"), Away)) : V.bCounting ? FString::Printf(TEXT("%d"), FMath::CeilToInt32(V.FrontLeft))
            : !Away ? FString(TEXT("entrando...")) : !bHere ? FString(TEXT("a porta do meio")) : Away == 1 ? FString(TEXT("falta 1")) : FString::Printf(TEXT("faltam %d"), Away), W / 2, FMath::Min(Low, H * .84f), W * .7f, White, 20, false);
        return;
    }
    const float Ill = PC->Stage->Virus, Torn = PC->Stage->Glitch();
    if (Torn > 0) { // bands pushed out of place. The same ones for the whole burst: they fade, they do not strobe
        const int32 Burst = int32(Now - Ill);
        for (int32 i = 0; i < 6; ++i) {
            const float Y = FMath::Frac(FMath::Sin(Burst * 12.9f + i * 78.2f) * 437.5f), Tall = H * (.008f + .03f * FMath::Frac(Y * 17));
            const FLinearColor C = i % 3 == 0 ? FLinearColor(0, .8f, .9f, .22f * Torn) : i % 3 == 1 ? FLinearColor(.9f, .05f, .1f, .22f * Torn) : FLinearColor(0, 0, 0, .6f * Torn);
            DrawRect(C, W * (i % 2 ? .02f : -.02f), H * FMath::Abs(Y), W, Tall);
        }
    }
    using deubicho::EVirus;
    const float IllEnd = PC->Stage->VirusLong;
    if (PC->Stage->Possessed(EVirus::AvisoFalso)) { // the store's own till talks to him: red, cream and a paw, like everything of HappyMart
        const float In = FMath::SmoothStep(0.f, 1.f, FMath::Min(Ill, IllEnd - Ill) * 4), WW = 480 * K, WH = 190 * K, WX = W - (WW + 36 * K) * In, WY = H * .18f;
        DrawRect(FLinearColor(.02f, .005f, .005f, .5f), WX + 8 * K, WY + 8 * K, WW, WH);
        DrawRect(FLinearColor(.86f, .78f, .62f), WX, WY, WW, WH);
        DrawRect(FLinearColor(.55f, .02f, .02f), WX, WY, WW, 40 * K);
        if (PC->Stage->MenuIcons.IsValidIndex(0) && PC->Stage->MenuIcons[0]) DrawTexture(PC->Stage->MenuIcons[0], WX + 10 * K, WY + 7 * K, 26 * K, 26 * K, 0, 0, 1, 1, FLinearColor(1, .93f, .8f), BLEND_Translucent);
        Text(TEXT("HappyMart   CAIXA 07"), WX + 46 * K, WY + 5 * K, FLinearColor(1, .93f, .8f), 17, false);
        const FLinearColor Brown(.05f, .02f, .01f);
        Text(Ill < 1.8f ? TEXT("Cliente encontrado fora do horário.") : TEXT("Ele já sabe onde você está."), WX + 20 * K, WY + 58 * K, Brown, 17, false);
        Text(Ill < 1.8f ? TEXT("Deseja um saco para o corpo?") : TEXT("Obrigado pela preferência."), WX + 20 * K, WY + 90 * K, Brown, 17, false, true);
        DrawRect(FLinearColor(.55f, .02f, .02f), WX + WW - 150 * K, WY + WH - 48 * K, 130 * K, 32 * K);
        Text(Ill < 1.8f ? TEXT("NÃO") : TEXT("SIM"), WX + WW - 85 * K, WY + WH - 47 * K, FLinearColor(1, .93f, .8f), 16, true);
    }
    if (PC->Stage->Possessed(EVirus::BateriaMente)) if (const auto* Mine = PC->GetPawn<AMartRaccoon>(); Mine && Mine->bLamp) { // a lie: the torch has what it had
        const FLinearColor C = V.VirusLie < 25 ? Red : White;
        Gauge(W / 2 - 80 * K, H * .56f, 160 * K, 8 * K, V.VirusLie / 100.f, C);
        Caption(FString::Printf(TEXT("pilha %d%%"), V.VirusLie), W / 2, H * .57f + 46 * K, W * .3f, C, 18, false);
    }
    const FLinearColor Till(.7f, .66f, .55f), Pen(.02f, .016f, .012f), Stamp(.21f, .005f, .004f), Paint(1, .6f, .015f); // the pen is over 9:1 on the paper, the stamp over 7:1
    if (!V.Entry.IsEmpty()) { // the till prints who has clocked in
        FString Clock4 = V.Entry, Who4;
        V.Entry.Split(TEXT("  "), &Clock4, &Who4);
        const TArray<FString> Rows = Folded(Who4, 520 * K, 18, "Regular");
        const float SlipW = 560 * K, SlipY = H * .02f, SlipH = (62 + 31 * Rows.Num()) * K * FMath::Min(1.f, float(Now - PC->Stage->ArrivedAt) * 2.5f);
        Slab(W / 2 - SlipW / 2, SlipY, SlipW, SlipH, Till);
        if (SlipH > 50 * K) Text(Clock4, W / 2, SlipY + 6 * K, Pen, 26, true);
        for (int32 i = 0; i < Rows.Num(); ++i) if (SlipH > (81 + 31 * i) * K) Text(Rows[i], W / 2, SlipY + (50 + 31 * i) * K, Pen, 18, true, true);
    }
    // One voice at a time, in one place. Whoever matters most gets the line.
    static const FLinearColor Hoods[] = {FLinearColor(1, .32f, .27f), FLinearColor(1, .75f, .2f), FLinearColor(.42f, .9f, .45f), FLinearColor(.75f, .52f, 1)};
    const auto Named = [&](int32 Role4) { return FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + deubicho::Heroes[Role4 % 4]])); };
    const auto Tone = [&](int32 Which) { for (int32 i = 0; i < 4; ++i) if (deubicho::Heroes[i] == Which) return Hoods[i]; return White; };
    FString Heard;
    FLinearColor HeardIn = White;
    int32 Rank = 0;
    const auto Say = [&](int32 How, const FString& Said, const FLinearColor& In) { if (How > Rank && !Said.IsEmpty()) { Rank = How; Heard = Said; HeardIn = In; } };
    const FLinearColor Speaker(1, .8f, .35f), Cold(.6f, .85f, 1);

    // What there is to do. The markers only float while the receipt is out.
    const bool bTab = PC->IsInputKeyDown(EKeys::Tab), bOut = Unroll > .5f; // out of the way of what he sees: they come up when something changes, or when he asks
    struct FMarker { int32 Cell; const TCHAR* Name; };
    TArray<FMarker> Markers;
    const auto Pointer = [&](int32 Cell, const TCHAR* Name) { if (bOut) Markers.Add({Cell, Name}); };
    FString Goal, Tip; // one line, and what else there is to know about it
    int32 Stage4 = 0;
    if (!V.bPowered && !(V.bEmergency && V.bEvidence)) { Goal = TEXT("ligar o gerador"); Pointer(FMart::Switch, TEXT("GERADOR")); }
    else if (!V.bEvidence) { Stage4 = 1; Goal = TEXT("copiar a fita da segurança"); Pointer(FMart::Security, TEXT("SEGURANÇA")); }
    else if (V.Delivered < V.Required) { Stage4 = 2; Goal = Me.PackValue > 0 ? TEXT("levar comida à porta do meio") : TEXT("roubar comida"); if (Me.PackValue > 0) Pointer(FMart::Drop, TEXT("ENTREGA")); }
    else { Stage4 = 3; Goal = TEXT("todos na van. a porta abriu"); Pointer(FMart::Exit, TEXT("VAN")); }
    const bool bCaged = Me.Status == int32(ECrewStatus::Captured) && Me.Cell == V.Cage;
    int32 Locked = 0;
    for (const auto& M : V.Crew) Locked += M.Status == int32(ECrewStatus::Captured) && M.Cell == V.Cage;
    if (Locked && Me.Status < 2) { // somebody is in there: that comes first
        if (V.CardHolder >= 0) Goal = TEXT("abrir a jaula com o cartão");
        else { Goal = TEXT("soltar quem está na jaula"); Tip = TEXT("cartão, painel ou chave do gerador"); Pointer(FMart::Card, TEXT("CARTÃO")); }
        Pointer(V.Cage, TEXT("JAULA"));
        Pointer(FMart::Panel, TEXT("PAINEL"));
        Pointer(FMart::Breaker, TEXT("CHAVE DO GERADOR"));
    }
    if (V.Event == uint8(deubicho::EEvent::Promo) && V.EventPhase == uint8(deubicho::EPhase::Live) && V.EventTarget >= 0) Pointer(V.EventTarget, TEXT("OFERTA"));
    const bool bPrints = PC->Stage->Possessed(EVirus::ReciboReescrito) || PC->Stage->Possessed(EVirus::NomeDoJogador);
    if (bPrints) { // the receipt rewrites itself, a letter at a time. The name is the raccoon's: the one of the machine is nobody's business
        const FString Lie = PC->Stage->Sick == EVirus::NomeDoJogador ? Named(Me.Hero).ToLower() + TEXT(". eu sei que é você. o resto já está pago") : FString(TEXT("vocês não vão sair daqui. ele também não saiu"));
        const int32 Done = PC->Stage->Sick == EVirus::Possessao ? Lie.Len() : FMath::Min(Lie.Len(), int32(Ill * 14));
        Goal = Lie.Left(Done); // what was there goes at once: half of one over half of the other was not a word
        Tip.Reset();
    }
    const int32 News = Stage4 + V.Delivered * 8 + Locked * 1024 + (V.Event && V.EventPhase == uint8(deubicho::EPhase::Live) ? V.Event : 0) * 8192 + V.Night * 131072;
    if (News != Known) { Known = News; OutUntil = Now + 3.5; }
    Unroll = FMath::FInterpTo(Unroll, bTab || Now < OutUntil || bPrints ? 1.f : 0.f, GetWorld()->GetDeltaSeconds(), 9);

    // The receipt: straight, in the top corner. The hour, the food and what to do are always out; the rest is printed when something changes, or while he asks.
    const auto Print = [&](const FString& S, float X, float Y, int32 Size, const ANSICHAR* Face, bool bRight, const FLinearColor& C) {
        FCanvasTextItem Item(FVector2D(bRight ? X - Breadth(S, Size, Face) : X, Y), FText::FromString(S), GEngine->GetLargeFont(), C);
        Item.SlateFontInfo = FCoreStyle::GetDefaultFontStyle(Face, FMath::RoundToInt(Size * K));
        Canvas->DrawItem(Item);
    };
    struct FEntry { FString What, Much; bool bLoud; };
    TArray<FEntry> Lines;
    const auto Enter = [&](const FString& What, const FString& Much, bool bLoud = false) { Lines.Add({What, Much, bLoud}); };
    const auto& Shift4 = deubicho::ModeTable[FMath::Clamp(V.Hardness, 0, deubicho::Modes - 1)];
    Enter(TEXT("noite"), FString::FromInt(V.Night));
    Enter(TEXT("turno"), FText::FromString(UTF8_TO_TCHAR(Shift4.name)).ToLower().ToString()); // FString leaves the accents in capitals
    if (Me.Tosses > 0) Enter(TEXT("arremessos"), FString::FromInt(Me.Tosses));
    if (V.Fined > 0) Enter(TEXT("multa"), FString::Printf(TEXT("-%d"), V.Fined), true);
    if (const auto C = UMartSave::Open(V.Book); C.debt > 0) Enter(TEXT("dívida"), FString::FromInt(C.debt), true);
    if (V.Event && V.EventPhase == uint8(deubicho::EPhase::Live)) {
        static const TCHAR* Labels[] = {TEXT(""), TEXT("enchente"), TEXT("visitante"), TEXT("sem luz"), TEXT("oferta"), TEXT("portas"), TEXT("um a mais"), TEXT("doca fechada"), TEXT("tempestade"), TEXT("favor"), TEXT("")};
        if (const FString Tag = Labels[FMath::Min<int32>(V.Event, 10)]; !Tag.IsEmpty()) Enter(Tag, FString::Printf(TEXT("%.0fs"), V.EventLeft), true);
    }
    const float PW = 400 * K, PX = 24 * K, PY = 22 * K, In4 = PX + 20 * K, Out4 = PX + PW - 20 * K;
    const TArray<FString> Order = Folded(Goal, PW - 60 * K, 18, "Black"), Aside = Folded(Tip, PW - 40 * K, 16, "Regular");
    const int32 Two = FMath::Max(2, Order.Num()); // the box does not grow under his eyes
    const float Head = (120 + 31 * Two) * K, Rest4 = (52 + 27 * Aside.Num() + 28 * Lines.Num()) * K, PH = Head + Rest4 * Unroll;
    DrawRect(FLinearColor(0, 0, 0, .45f), PX + 6 * K, PY + 6 * K, PW, PH);
    DrawRect(Till, PX, PY, PW, PH);
    for (int32 i = 0; i < 40; ++i) DrawRect(Till, PX + PW * i / 40, PY + PH, PW / 40, (i % 2 ? 7 : 3) * K + 2 * K * FMath::Frac(FMath::Sin(i * 12.9f) * 437.5f)); // torn off by hand
    DrawRect(FLinearColor(.55f, .02f, .02f), PX, PY, PW, 8 * K);
    const int32 Minute = FMath::FloorToInt(V.Hour * 60);
    Print(FString::Printf(TEXT("%02d:%02d"), Minute / 60 % 24, Minute % 60 / 10 * 10), In4, PY + 10 * K, 40, "Black", false, V.Hour >= 29 ? Stamp : Pen);
    Print(FString::Printf(TEXT("%d/%d"), V.Delivered, V.Required), Out4, PY + 10 * K, 40, "Black", true, Pen);
    Print(TEXT("comida"), Out4, PY + 70 * K, 15, "Mono", true, Pen);
    if (Me.PackValue > 0) Print(FString::Printf(TEXT("+%d na mochila"), Me.PackValue), In4, PY + 68 * K, 18, "Black", false, Stamp);
    DrawRect(Paint, PX + 12 * K, PY + 103 * K, PW - 24 * K, (31 * Two + 7) * K);
    for (int32 i = 0; i < Order.Num(); ++i) Print(Order[i], PX + 24 * K, PY + (106 + 31 * i + 15.5f * (Two - Order.Num())) * K, 18, "Black", false, Pen);
    if (Unroll > .04f) {
        float Y = PY + Head + 4 * K;
        const auto Fits = [&](float Tall) { return Y + Tall <= PY + PH; }; // only what has already come out of the printer
        for (const FString& Row : Aside) { if (Fits(27 * K)) Print(Row, In4, Y, 16, "Regular", false, Pen); Y += 27 * K; }
        if (Fits(12 * K)) for (int32 i = 0; i < 24; ++i) DrawRect(Pen, In4 + (PW - 40 * K) * i / 24, Y + 5 * K, 8 * K, 2 * K);
        Y += 14 * K;
        for (const auto& L : Lines) {
            if (Fits(28 * K)) { Print(L.What, In4, Y, 16, "Mono", false, L.bLoud ? Stamp : Pen); Print(L.Much, Out4, Y, 16, "Mono", true, L.bLoud ? Stamp : Pen); }
            Y += 28 * K;
        }
        if (Fits(27 * K)) Print(TEXT("sem troca. sem nota."), In4, Y + 2 * K, 15, "Mono", false, Pen);
    }
    // The markers: to the right of the paper, under what is shouted, over the prompts, and never two in the same place.
    TArray<FBox2D> Taken;
    Taken.Add(FBox2D(FVector2D(W / 2 - 100 * K, H * .55f), FVector2D(W / 2 + 100 * K, H * .57f + 48 * K))); // the lens
    for (const FMarker& Mark : Markers) {
        const FVector To = AMartStage::At(Mark.Cell) + FVector(0, 0, 190), P = Project(To);
        const float Metres = float(FVector::Dist2D(PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : To, To)) / 100;
        if (P.Z <= 0 || Metres <= 3) continue;
        const int32 Rise = Dock::Floor(Mark.Cell) == Dock::Floor(Me.Cell) ? 0 : Dock::CentreZ(Mark.Cell) > Dock::CentreZ(Me.Cell) ? 1 : -1;
        const FString Tag = FString::Printf(TEXT("%s %.0f m%s"), Mark.Name, Metres, Rise > 0 ? TEXT("  acima") : Rise < 0 ? TEXT("  abaixo") : TEXT(""));
        const float Half = Breadth(Tag, 18, "Black") / 2 + 16 * K, Tall = 34 * K, X = FMath::Clamp(float(P.X), PX + PW + Half + 20 * K, W - Half - 24 * K);
        float Y = FMath::Clamp(float(P.Y), H * .38f, H * .72f);
        const bool bDown = Y < H * .55f;
        for (bool bHit = true; bHit;) { // always the same way, so it ends
            bHit = false;
            for (const FBox2D& T : Taken) if (T.Intersect(FBox2D(FVector2D(X - Half, Y), FVector2D(X + Half, Y + Tall)))) { Y = bDown ? float(T.Max.Y) + 6 * K : float(T.Min.Y) - Tall - 6 * K; bHit = true; }
        }
        Taken.Add(FBox2D(FVector2D(X - Half, Y), FVector2D(X + Half, Y + Tall)));
        Slab(X - Half + 6 * K, Y, 2 * Half - 12 * K, Tall, FLinearColor(.006f, .006f, .008f, .75f * Unroll));
        Text(Tag, X, Y + 3 * K, Gold.CopyWithNewOpacity(Unroll), 18, true);
    }

    // The crew, in the other corner: four faces in the colour of their hoods. Words only while something is wrong, one line for each.
    static const TCHAR* Names[] = {TEXT("inteiro"), TEXT("ferido"), TEXT("caído"), TEXT("sangrando"), TEXT("carregado"), TEXT("preso"), TEXT("levantando"), TEXT("morto"), TEXT("tonto"), TEXT("fugiu")};
    const float Base = H - 42 * K;
    float FX = 24 * K, WordY = Base - 82 * K, CrewTo = 24 * K;
    for (int32 i = 0; i < V.Crew.Num() && i < 4; ++i) {
        const auto& M = V.Crew[i];
        if (Faces[i] != M.Status) { Faces[i] = M.Status; FaceAt[i] = Now; }
        const bool bMine = i == PC->GetSlot(), bLow = Fallen(M.Status), bJail = M.Status == int32(ECrewStatus::Captured), bGone = M.Status == int32(ECrewStatus::Dead), bTired = bMine && M.Stamina < 99;
        const float Fresh = FMath::Clamp(1 - float(Now - FaceAt[i]) * 2.5f, 0.f, 1.f), S = (bMine ? 62 : 48) * K * (1 + .3f * Fresh), Beat = bLow ? .55f + .45f * FMath::Sin(Now * 9) : 1;
        const FLinearColor Hood = Hoods[M.Hero % 4], C = bGone ? FLinearColor(.2f, .2f, .2f, .5f) : bLow ? FLinearColor(1, .08f, .04f, Beat) : bJail ? FLinearColor(Hood.R * .4f, Hood.G * .4f, Hood.B * .4f, .9f) : FLinearColor(Hood.R, Hood.G, Hood.B, .92f);
        if (!bTab && !bLow && !bJail && Now - FaceAt[i] > 5 && !(bMine && (M.Stamina < 99 || M.Warmth < 99 || M.Status == int32(ECrewStatus::Wounded)))) continue; // a healthy face is no news
        const float Bar = bTired || (bMine && M.Warmth < 99) ? 120 * K : S;
        if (PC->Stage->Icons.Num() && PC->Stage->Icons[0]) DrawTexture(PC->Stage->Icons[0], FX, Base - S, S, S, 0, 0, 1, 1, C, BLEND_Translucent);
        if (bJail) for (int32 g = 0; g < 4; ++g) DrawRect(FLinearColor(.75f, .75f, .75f, .9f), FX + S * (.12f + .24f * g), Base - S * 1.05f, 3 * K, S * 1.05f);
        if (M.Status == int32(ECrewStatus::Wounded)) Gauge(FX, Base - S - 12 * K, S, 6 * K, .5f, Red); // half a life
        if (bTired) Gauge(FX, Base + 6 * K, Bar, 9 * K, M.Stamina / 100, M.bWinded ? Red : White);
        if (M.Warmth < 99) Gauge(FX, Base + 21 * K, Bar, 9 * K, M.Warmth / 100, FLinearColor(.25f, .7f, 1));
        const bool bCounts = bLow && M.SecondsLeft > 0;
        if (bTab || bCounts || (bMine && (bLow || bJail || M.Status == int32(ECrewStatus::Wounded))) || (Now - FaceAt[i] < 2.6 && M.Status && PC->Stage->ShiftAge > 3)) {
            const FString Word = Named(M.Hero) + TEXT("  ") + Names[FMath::Clamp(M.Status, 0, 9)] + (bCounts ? FString::Printf(TEXT("  %.0f s"), M.SecondsLeft) : FString());
            const float Long = Breadth(Word, 18, "Black") + 20 * K;
            WordY -= 36 * K;
            Slab(24 * K, WordY, Long, 34 * K, FLinearColor(.006f, .006f, .008f, .84f));
            Text(Word, 34 * K, WordY + 3 * K, Hood, 18, false);
            CrewTo = FMath::Max(CrewTo, 24 * K + Long);
        }
        FX += FMath::Max(S, Bar) + 14 * K;
    }
    CrewTo = FMath::Max(CrewTo, FX + 14 * K); // with the red light of the microphone

    // Voices.
    if (V.Hold > 0) Caption(FString::Printf(TEXT("SEGURA! %.0f%%"), V.Hold * 100), W / 2, H * .36f, W * .4f, Mint, 32, false);
    if (bCaged && Now - FaceAt[PC->GetSlot()] < 6) Say(6, TEXT("Aqui dentro ninguém te machuca. Mas sair sozinho é outra história."), White);
    if (deubicho::Frost::Cold(Me.Cell) && Me.Warmth > 90) Say(2, TEXT("Aqui ele não te enxerga. Mas o frio morde."), Cold);
    else if (Me.Warmth < deubicho::Frost::Shiver) Say(5, TEXT("Seus dentes estão batendo. Encoste em alguém."), Cold);
    if (Now - PC->Stage->SealedAt < 4) Say(6, TEXT("As portas travaram."), White);
    if (PC->Stage->ShiftAge < 4) Say(1, FString(UTF8_TO_TCHAR(deubicho::ModeTable[FMath::Clamp(V.Hardness, 0, deubicho::Modes - 1)].title)) + TEXT("."), Speaker); // a line like any other, not a sign over the picture
    if (V.Call) {
        const int32 Sector = Dock::SectorOf(V.CallCell);
        const FString Aisle = Sector >= 0 ? FString(UTF8_TO_TCHAR(Dock::Planta::Sectors[Sector].name)) : FString(TEXT("corredor zero"));
        Say(5, V.Call == uint8(ECall::Midnight) ? TEXT("Atenção, clientes: a luz acabou. Boas compras.")
            : V.Call == uint8(ECall::Overtime) ? TEXT("Senhor Fiscal, hora extra liberada.")
            : V.Call == uint8(ECall::Cut) ? TEXT("Economia de energia. Ordem do senhor Fiscal.")
            : V.Call == uint8(ECall::Truck) ? TEXT("Fiscal, favor receber o caminhão na Doca 07.")
            : *FString::Printf(TEXT("Limpeza: %s. Repetindo: %s."), *Aisle, *Aisle), Speaker);
    }
    if (V.Event && !V.EventLine.IsEmpty() && (V.EventPhase == uint8(deubicho::EPhase::Omen) || PC->Stage->EventAge < 6)) {
        const auto Who = deubicho::EventTable[V.Event].voice;
        Say(7, V.EventLine, Who == deubicho::EVoice::Dom ? Red : Who == deubicho::EVoice::Whisper ? Mint : Speaker);
    }
    if (PC->Stage->LostAge < 5 && V.Crew.IsValidIndex(PC->Stage->Lost) && PC->Stage->Lost != PC->GetSlot()) Say(4, FString::Printf(TEXT("Cliente %s: retirada na Sala do Fiscal. Traga documento."), *Named(V.Crew[PC->Stage->Lost].Hero)), Speaker);
    if (PC->Stage->AdAge < 6) {
        if (PC->Stage->Ad) Say(1, UTF8_TO_TCHAR(PC->Stage->Ad->text), Speaker);
        else if (PC->Stage->Radio) Say(2, FString(TEXT("Dom Guaxin: ")) + UTF8_TO_TCHAR(PC->Stage->Radio->text), Red);
    }
    const bool bFree = !Fallen(Me.Status) && Me.Status != int32(ECrewStatus::Captured);
    if ((V.ButcherAct == uint8(EButcherAct::Listen) || V.ButcherAct == uint8(EButcherAct::Go)) && PC->GetPawn() && AMartStage::Apart(AMartStage::World(V.ButcherAt.X, V.ButcherAt.Y), PC->GetPawn()->GetActorLocation()) < 1300) Say(6, TEXT("O assobio parou."), White);
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It)
        if (It->Kind >= 0 && Now < It->WordsEnd && PC->GetPawn() && FVector::Dist(It->GetActorLocation(), PC->GetPawn()->GetActorLocation()) < 1600)
            Say(3, FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + It->Kind % 6])) + TEXT(": ") + It->Words, Tone(It->Kind % 6));
    if (Now < PC->Stage->MurmurEnd) Say(4, PC->Stage->Murmur, FLinearColor(1, .95f, .85f, FMath::Clamp(float(PC->Stage->MurmurEnd - Now), 0.f, 1.f)));
    if (Now < PC->Stage->GhostEnd) { // same name, same colour, same place. Only the words are a little off
        static const TCHAR* Lure[] = {TEXT("Aqui. Vem cá."), TEXT("Achei comida! Vem sozinho."), TEXT("Me ajuda. Me ajuda. Me ajuda."), TEXT("Cadê você? Eu tô te vendo."), TEXT("Pode sair. Ele já foi."), TEXT("Tá quentinho aqui dentro.")};
        Say(4, FString(UTF8_TO_TCHAR(deubicho::WhoName[deubicho::Who::Bandit + PC->Stage->GhostWho])) + TEXT(": ") + Lure[PC->Stage->GhostLine], Tone(PC->Stage->GhostWho));
    }
    if (Now - PC->OrderAt < 2) {
        static const TCHAR* Told[] = {TEXT("Façam como acharem melhor."), TEXT("Comigo!"), TEXT("Esperem aqui."), TEXT("Todo mundo se esconde!"), TEXT("Procurem comida."), TEXT("Ajudem quem caiu!"), TEXT("Pra doca, agora!")};
        Say(8, FString(TEXT("Você: ")) + Told[FMath::Clamp(PC->LastOrder, 0, 6)], Mint);
    }
    // The bottom of the screen, from the last line up: who speaks, how far it has got, what the keys do. Each one stands on the one below.
    const float Lane = 2 * FMath::Min(W / 2 - CrewTo - 36 * K, W * .36f);
    float Low = H * .86f;
    if (Rank && !bTab) Low = FMath::Min(Low, Caption(Heard, W / 2, H - 26 * K, Lane, HeardIn, Spoken, true) - 10 * K);
    if (bTab) {
        Low = FMath::Min(Low, Caption(PC->bPad ? TEXT("todos os comandos: MENU, Comandos") : TEXT("todos os comandos: Esc, Comandos"), W / 2, H - 26 * K, Lane, White, 15, true) - 8 * K);
        if (V.Crew.ContainsByPredicate([](const FMartMemberView& M) { return M.Bot >= 0; })) Low = Prompt(PC->bPad ? TEXT("DIRECIONAL DIR.   mudar a ordem") : TEXT("1   comigo      2   esperem      3   escondam      4   comida      5   ajudem      6   doca      0   livres"), Low, Lane, 1) - 8 * K;
    }
    if (bCaged && Me.Picking > 0) { Gauge(W / 2 - 160 * K, Low - 12 * K, 320 * K, 10 * K, Me.Picking, Gold); Low -= 22 * K; }
    if (bCaged && PC->CagePick == int32(ECageTrick::Key)) { // the keys swing in gold, his aim is the pale mark
        const bool bPull = Me.Trick == uint8(ECageTrick::Key) && Me.TrickStep > 0;
        Gauge(W / 2 - 160 * K, Low - 14 * K, 320 * K, 12 * K, 0, Gold);
        DrawRect(White, W / 2 + (bPull ? 0 : PC->CageAim) * 150 * K - 3 * K, Low - 20 * K, 6 * K, 24 * K);
        DrawRect(Gold, W / 2 + V.KeySwing * 150 * K - 6 * K, Low - 16 * K, 12 * K, 16 * K);
        Low -= 30 * K;
    }
    bool bLadder = false;
    FString Hint = PC->Offer(bLadder);
    if (PC->GetPawn() && !Fallen(Me.Status)) for (const auto& L : V.Loot) { // a glint on what is worth stealing
        if (L.Cell < 0 || L.bDelivered) continue;
        const FVector To = Rest(L) + FVector(0, 0, 16), P = Project(To);
        const float D = FVector::Dist(To, PC->GetPawn()->GetActorLocation()), S = (3 + 2 * FMath::Abs(FMath::Sin(Now * 2.2f + L.Id))) * K;
        if (P.Z > 0 && D < 620) DrawRect(FLinearColor(1, .8f, .25f, FMath::Clamp(1.2f - D / 620, 0.f, .85f)), P.X - S, P.Y - S, 2 * S, 2 * S);
    }
    if (bDragged) {
        Gauge(W / 2 - 220 * K, Low - 14 * K, 440 * K, 12 * K, V.Wriggle, Gold);
        Low = Caption(TEXT("X X X DEBATA-SE!"), W / 2 + (PC->bCalmCamera ? 0 : 4) * K * FMath::Sin(Now * 31), Low - 24 * K, Lane, Red, 30, false) - 8 * K;
    }
    if (Hint.IsEmpty() && PC->Stage->ShiftAge > 5 && PC->Stage->ShiftAge < 14) Hint = PC->Key(TEXT("Tab")) + TEXT("   ver tudo");
    if (Hint != Hinted) { Hinted = Hint; HintAt = Now; }
    // A key and a word, under the eyes. It goes once read, and comes back when what it says changes.
    if (const float Show = bCaged ? 1.f : FMath::Clamp(4 - float(Now - HintAt), 0.f, 1.f); Show > 0 && !Hint.IsEmpty() && !bTab) Low = Prompt(Hint, Low, Lane, Show) - 8 * K;
    if (Me.Listed > 0) Caption(FString::Printf(TEXT("você está na lista %.0f s"), Me.Listed), W / 2, Low, Lane, Red, 18, false);
    if (PC->bSigns) { // five words for a paw, round a circle the size of a palm
        static const TCHAR* Signs[] = {TEXT("1  joinha"), TEXT("2  ali"), TEXT("3  oi"), TEXT("4  psiu"), TEXT("5  3, 2, 1")};
        for (int32 i = 0; i < 5; ++i) {
            const float Turn4 = 2 * PI * i / 5, Long4 = Breadth(Signs[i], 18, "Black") + 20 * K, X4 = W - 170 * K + 92 * K * FMath::Sin(Turn4), Y4 = H - 150 * K - 78 * K * FMath::Cos(Turn4);
            Slab(X4 - Long4 / 2, Y4 - 17 * K, Long4, 34 * K, FLinearColor(.006f, .006f, .008f, .84f));
            Text(Signs[i], X4, Y4 - 14 * K, Gold, 18, true);
        }
    }
    if (PC->GetPawn<AMartRaccoon>() && PC->GetPawn<AMartRaccoon>()->Voice > 150 && FMath::Frac(Now * 2) < .6f) DrawRect(Red, FX, H - 60 * K, 12 * K, 12 * K); // recording: he can hear you
}

AMartGameMode::AMartGameMode() {
    GameStateClass = AHappyMartState::StaticClass();
    PlayerControllerClass = AMartController::StaticClass();
    HUDClass = AMartHUD::StaticClass();
    DefaultPawnClass = AMartRaccoon::StaticClass();
}

void AMartGameMode::PostLogin(APlayerController* Player) {
    Super::PostLogin(Player);
    auto* State = GetGameState<AHappyMartState>();
    if (State && State->View.Crew.Num()) { State->Rejoin(Cast<AMartController>(Player)); return; }
    if (auto* Yard = AMartYard::Find(GetWorld())) Yard->Welcome(Player->GetPawn<AMartRaccoon>());
    GetWorldTimerManager().SetTimer(Opening, this, &AMartGameMode::OpenShift, 1.5f, false); // each arrival restarts the wait
}

void AMartGameMode::Logout(AController* Exiting) {
    if (auto* State = GetGameState<AHappyMartState>()) State->Leave(Cast<AMartController>(Exiting));
    Super::Logout(Exiting);
}

void AMartGameMode::OpenShift() {
    if (auto* Host = Cast<AMartController>(GetWorld()->GetFirstPlayerController()); Host && (!Host->bReady || Host->Speaking())) { // nobody clocks in during the story
        GetWorldTimerManager().SetTimer(Opening, this, &AMartGameMode::OpenShift, .3f, false);
        return;
    }
    if (GetNumPlayers() < GParty && GetWorld()->GetTimeSeconds() < 40) { // friends still loading
        GetWorldTimerManager().SetTimer(Opening, this, &AMartGameMode::OpenShift, .5f, false);
        return;
    }
    TArray<AMartController*> Players;
    for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
        if (auto* PC = Cast<AMartController>(It->Get()); PC && Players.Num() < 4) Players.Add(PC);
    const int32 Seed = FMath::Rand();
    // Loose things to shove, hide behind and trip over, against the shelves so no route starts blocked.
    const auto Put = [&](int32 Kind, int32 X, int32 Y, FVector Off, float Yaw) { AMartProp::Spawn(GetWorld(), Kind, FTransform(FRotator(0, Yaw, 0), AMartStage::At(Dock::Index(X, Y)) + Off)); };
    const FIntPoint Carts[] = {{12, 36}, {24, 36}, {31, 36}, {44, 36}, {22, 22}, {48, 21}};
    TArray<FVector> Parked; // where last night left them
    for (const auto& M : UMartSave::Recall(UMartSave::Load(this)->Scars).scars) if (M.kind == int(deubicho::EScar::Cart) && Dock::FFloor{}.Open(deubicho::Walker::CellAt({double(M.x), double(M.y)}))) Parked.Add(AMartStage::World(M.x, M.y) + FVector(0, 0, 56));
    for (int32 i = 0; i < UE_ARRAY_COUNT(Carts); ++i)
        if (Parked.IsValidIndex(i)) AMartProp::Spawn(GetWorld(), AMartProp::Cart, FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), Parked[i]));
        else Put(AMartProp::Cart, Carts[i].X, Carts[i].Y, FVector(FMath::FRandRange(-30.f, 30.f), 45, 56), FMath::FRandRange(0.f, 360.f));
    for (const int32 C : Dock::Piles) for (int32 i = 0; i < 3; ++i) Put(AMartProp::Carton, C % Dock::Width, Dock::Row(C), FVector(i < 2 ? i * 50 - 60 : -35, -62, i < 2 ? 23 : 68), FMath::FRandRange(-8.f, 8.f)); // each with a rack at its back; the rules route him round them
    const bool bOpen = GetGameState<AHappyMartState>()->BeginShift(Players, Seed, Players.Num() ? Players[0]->Buddies : 0, Players.Num() ? Players[0]->Hardness : 1);
    UE_LOG(LogTemp, Display, TEXT("DEU BICHO!: turno %s, %d jogador(es), semente %d"), bOpen ? TEXT("aberto") : TEXT("recusado"), Players.Num(), Seed);
}
