#include "MartFilm.h"
#include "MartPlay.h"
#include "HappyMartState.h"
#include "MartRaccoon.h"
#include "Rules/Script.h"
#include "Rules/V4.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MediaPlayer.h"
#include "MediaSoundComponent.h"
#include "MediaTexture.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"

using deubicho::EPlace; using deubicho::FCut; using deubicho::FPut; using deubicho::FSay; using deubicho::FCard; using deubicho::FSpot;

AMartFilm::AMartFilm() {
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

FVector AMartFilm::Origin(EPlace Place) {
    static const FVector Where[] = {{6000, 6000, 0}, {12000, 6000, 0}, {0, -12000, 0}, {0, 0, 0}, {0, 6000, 0}, {3000, 6000, 0}};
    return Where[int32(Place)];
}

AMartFilm* AMartFilm::Roll(UWorld* World, AMartStage* InStage, int32 Which, int32 HomeMask, bool bSeen, int32 Crew) {
    auto* F = World && InStage ? World->SpawnActor<AMartFilm>() : nullptr;
    if (!F) return nullptr;
    F->Stage = InStage;
    if (Which == Video) {
        if (F->Project()) return F;
        F->Destroy();
        return nullptr;
    }
    F->bInside = Which == Inside;
    F->bV4 = Which == Overture || F->bInside;
    F->Reel = F->bV4 ? deubicho::V4::Film() : Which == Zero ? deubicho::EpisodeZero() : Which == Escape ? deubicho::TheEscape(HomeMask, bSeen, Crew) : Which == Home ? deubicho::TheReturn() : Which == Hook ? deubicho::TheHook() : deubicho::TheEntrance();
    if (Which == ShortEntrance) for (const auto& C : F->Reel.cuts) if (C.place == EPlace::Store) { F->Clock = F->Last = C.start; break; } // the walk was seen once already
    if (F->bInside) F->Clock = F->Last = deubicho::V4::Split - .001f;
    else if (F->bV4) while (F->Reel.cuts.back().start > deubicho::V4::Split - .01f) F->Reel.cuts.pop_back();
    InStage->bFilming = F->bV4;
    F->Lens = World->SpawnActor<ACameraActor>();
    F->Lens->GetCameraComponent()->SetConstraintAspectRatio(false);
    for (int32 i = 0; i < 5; ++i) {
        auto* Model = NewObject<USkeletalMeshComponent>(F);
        Model->SetupAttachment(F->GetRootComponent());
        Model->SetSkeletalMesh(i < 4 ? InStage->Raccoon : InStage->Fiscal);
        Model->SetAnimInstanceClass(UMartAnim::StaticClass());
        Model->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Model->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        Model->RegisterComponent();
        F->Troupe[i] = Model;
        if (i == 4) { for (int32 m = 0; m < Model->GetNumMaterials(); ++m) Model->SetMaterial(m, InStage->Skin); Model->SetRelativeScale3D(FVector(1.6)); }
        else {
            AMartRaccoon::Tailor(Model, i, InStage);
            auto* Hand = NewObject<UStaticMeshComponent>(F);
            Hand->SetStaticMesh(InStage->Lantern);
            Hand->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Hand->SetupAttachment(Model, TEXT("maoD"));
            Hand->RegisterComponent();
            F->Grips[i] = Hand;
            auto* Light = NewObject<USpotLightComponent>(F);
            Light->SetupAttachment(F->GetRootComponent());
            Light->SetMobility(EComponentMobility::Movable);
            Light->SetIntensity(60000);
            Light->SetAttenuationRadius(2000);
            Light->SetInnerConeAngle(9);
            Light->SetOuterConeAngle(22);
            Light->SetLightColor(FLinearColor(1, .9f, .72f));
            Light->SetVolumetricScatteringIntensity(1.5f);
            Light->SetVisibility(false);
            Light->RegisterComponent();
            F->Torches[i] = Light;
        }
        Model->SetHiddenInGame(true, true);
    }
    for (TActorIterator<AActor> It(World); It; ++It) {
        if (It->ActorHasTag(TEXT("RuaAnda"))) { F->Road.Add(*It); F->RoadAt.Add(It->GetActorLocation().Y); }
        const bool bPoster = It->ActorHasTag(TEXT("TituloBicho")) || It->ActorHasTag(TEXT("TituloFiscal")) || It->ActorHasTag(TEXT("TituloLanterna")) || (F->bV4 && It->ActorHasTag(TEXT("VanMercado"))); // the van of the film drives in
        const auto* Extra = It->ActorHasTag(TEXT("Elenco")) ? Cast<ASkeletalMeshActor>(*It) : nullptr;
        const int32 Part = Extra ? FCString::Atoi(*It->Tags.Last().ToString()) : -1;
        if ((!bPoster && Part != 0 && Part != 1 && Part != 7) || It->IsHidden()) continue; // the ones the puppets stand in for
        TArray<AActor*> Worn;
        It->GetAttachedActors(Worn);
        Worn.Add(*It);
        for (AActor* A : Worn) { A->SetActorHiddenInGame(true); F->Hidden.Add(A); }
    }
    return F;
}

// The opening is the author's own film. Player, texture and sound are made here: there is no asset to import.
bool AMartFilm::Project() {
    const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectContentDir() / TEXT("Movies")), Path = Folder / TEXT("Abertura.mp4");
    if (!FPaths::FileExists(Path)) { UE_LOG(LogTemp, Warning, TEXT("ABERTURA: falta %s, direto para o patio"), *Path); return false; }
    TArray<uint8> Bytes;
    if (FFileHelper::LoadFileToArray(Bytes, *(Folder / TEXT("Abertura.srt")), FILEREAD_Silent)) Subs = deubicho::ReadSrt(std::string(reinterpret_cast<const char*>(Bytes.GetData()), Bytes.Num()));
    Player = NewObject<UMediaPlayer>(this);
    Player->PlayOnOpen = true;
    Player->SetLooping(false);
    Screen = NewObject<UMediaTexture>(this);
    Screen->AutoClear = true;
    Screen->ClearColor = FLinearColor::Black;
    Screen->SetMediaPlayer(Player);
    Screen->UpdateResource();
    Sound = NewObject<UMediaSoundComponent>(this); // the volume of the game is of the whole device, so this one obeys it too
    Sound->bAllowSpatialization = false;
    Sound->SetMediaPlayer(Player);
    Sound->SetupAttachment(GetRootComponent());
    Sound->RegisterComponent();
    if (!Sound->IsPlaying()) Sound->Start();
    Stage->Quiet(true);
    if (Player->OpenFile(Path)) return true;
    UE_LOG(LogTemp, Warning, TEXT("ABERTURA: o video nao abre, direto para o patio"));
    return false;
}

void AMartFilm::Run(float Dt) {
    if (bOver) return;
    if (auto* PC = GetWorld()->GetFirstPlayerController(); PC && PC->GetPawn() && PC->GetViewTarget() != PC->GetPawn()) PC->SetViewTarget(PC->GetPawn()); // the car park is ready under the picture
    const float At = float(Player->GetTime().GetTotalSeconds());
    if (At > Clock) { Clock = At; Stuck = 0; } else Stuck += FMath::Min(Dt, .1f);
    const float Whole = float(Player->GetDuration().GetTotalSeconds());
    if (Clock > 0 && ((Whole > 0 && Clock >= Whole - .05f) || (!Player->IsPlaying() && !Player->IsBuffering()))) { bOver = true; return; } // it came to its end
    if (!Player->HasError() && Stuck < 3) return;
    UE_LOG(LogTemp, Warning, TEXT("ABERTURA: o video parou em %.1f s, direto para o patio"), Clock);
    bOver = true;
}

UMediaTexture* AMartFilm::Picture() const { return Screen; }
FString AMartFilm::Caption() const {
    for (const auto& S : Subs) if (Clock >= S.from && Clock < S.until) return UTF8_TO_TCHAR(S.text.c_str());
    return FString();
}

void AMartFilm::EndPlay(const EEndPlayReason::Type Why) {
    if (Player) { // it touched nothing of the stage
        Player->Close();
        if (Stage) Stage->Quiet(false);
        Super::EndPlay(Why);
        return;
    }
    Hush();
    if (Tune) Tune->FadeOut(1, 0);
    for (AActor* A : Hidden) if (IsValid(A)) A->SetActorHiddenInGame(false);
    for (int32 i = 0; i < Road.Num(); ++i) if (IsValid(Road[i])) { FVector P = Road[i]->GetActorLocation(); P.Y = RoadAt[i]; Road[i]->SetActorLocation(P); }
    if (Stage) { Stage->Power(true); Stage->Staged = -1; Stage->bFilming = false; }
    if (auto* PC = GetWorld()->GetFirstPlayerController()) PC->HiddenActors.Empty();
    if (IsValid(Lens)) Lens->Destroy();
    Super::EndPlay(Why);
}

UStaticMeshComponent* AMartFilm::Piece(AActor* Owner, const AMartStage* From, FName Name, USceneComponent* Parent) {
    auto* P = NewObject<UStaticMeshComponent>(Owner);
    P->SetupAttachment(Parent);
    P->SetMobility(EComponentMobility::Movable);
    UStaticMesh* Mesh = From->Set(Name);
    if (!Mesh) Mesh = Name == TEXT("Carrinho") ? From->Cart.Get() : Name == TEXT("LanternaMao") ? From->Lantern.Get() : Name == TEXT("CaixaPapelao") ? From->Carton.Get() : nullptr;
    if (Mesh) P->SetStaticMesh(Mesh);
    else UE_LOG(LogTemp, Warning, TEXT("FILME sem a peca %s"), *Name.ToString());
    P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    P->RegisterComponent();
    return P;
}

UStaticMeshComponent* AMartFilm::BuildVan(AActor* Owner, const AMartStage* From, TMap<FName, TObjectPtr<UStaticMeshComponent>>& Out) {
        auto* Hull = Piece(Owner, From, TEXT("VanCasco"), Owner->GetRootComponent());
        Out.Add(TEXT("VanCasco"), Hull);
        const auto Part = [&](const TCHAR* Key, const TCHAR* Mesh, FVector At, FRotator Turn = FRotator::ZeroRotator) {
            auto* P = Piece(Owner, From, Mesh, Hull);
            P->SetRelativeLocationAndRotation(At, Turn);
            Out.Add(Key, P);
        };
        Part(TEXT("VanVidros"), TEXT("VanVidros"), FVector::ZeroVector); // metres of MEDIDAS.txt: x, -y, z
        Part(TEXT("VanPortaE"), TEXT("VanPortaE"), {83.4, 92, 36});
        Part(TEXT("VanPortaD"), TEXT("VanPortaD"), {-83.4, 92, 36});
        Part(TEXT("VanMala"), TEXT("VanMala"), {0, -180, 162});
        Part(TEXT("VanVolante"), TEXT("VanVolante"), {38, 86, 84.5});
        Part(TEXT("Roda0"), TEXT("VanRoda"), {70, 130, 29});
        Part(TEXT("Roda1"), TEXT("VanRoda"), {-70, 130, 29}, {0, 180, 0});
        Part(TEXT("Roda2"), TEXT("VanRoda"), {70, -112, 29});
        Part(TEXT("Roda3"), TEXT("VanRoda"), {-70, -112, 29}, {0, 180, 0});
        return Hull;
}

// The van and the automatic door are several pieces that answer to one name.
UStaticMeshComponent* AMartFilm::Prop(FName Name) {
    if (auto* Have = Props.Find(Name)) return *Have;
    if (Name == TEXT("Van")) { auto* Hull = BuildVan(this, Stage, Props); Props.Add(Name, Hull); return Hull; }
    if (Name == TEXT("VanMala")) { Prop(TEXT("Van")); return Props.FindRef(Name); }
    if (Name == TEXT("PortaAut")) return nullptr; // Stage opens it
    auto* P = Piece(this, Stage, Name == TEXT("Compras") ? FName(TEXT("Biscoito")) : Name, GetRootComponent());
    if (Name == TEXT("Compras")) for (int32 i = 0; i < FMath::Min(6, Stage->Food.Num()); ++i) {
        auto* Extra = NewObject<UStaticMeshComponent>(this);
        Extra->SetStaticMesh(Stage->Food[i]);
        Extra->SetupAttachment(P);
        Extra->SetRelativeLocation(FVector(i % 3 * 15 - 17, i / 3 * -11, i % 2 ? 0 : -38));
        Extra->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Extra->RegisterComponent();
    }
    Props.Add(Name, P);
    return P;
}

void AMartFilm::Frame(const FCut& Cut, float In) {
    const float K = FMath::Clamp(In / Cut.length, 0.f, 1.f), Soft = K * K * (3 - 2 * K), T = Clock;
    const auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    const float Shake = PC && PC->bCalmCamera ? 0 : Cut.shake;
    const FVector Hand(.35 * FMath::Sin(T * .9) + Shake * 1.1 * FMath::Sin(T * 17), .3 * FMath::Sin(T * 1.3 + 2) + Shake * .8 * FMath::Sin(T * 13 + 1), .3 * FMath::Sin(T * 1.1 + 4) + Shake * 1.5 * FMath::Sin(T * 21));
    FVector At = FMath::Lerp(To(Cut.from), To(Cut.to), Soft) + Hand, Aim = FMath::Lerp(To(Cut.look), To(Cut.look2), Soft) + Hand * .4;
    // Whoever the cut was aimed at may be bending, kneeling or shorter than drawn: a close shot goes to where the eyes are.
    if (In <= 0) { Subject = -1; Reframe = FVector::ZeroVector; }
    float Near = 34;
    if (In <= 0 && Cut.fov <= 46 && Cut.look.z > 58) for (int32 i = 0; i < 4; ++i) {
        if (Troupe[i]->bHiddenInGame) continue;
        Troupe[i]->TickAnimation(.02f, false);
        Troupe[i]->RefreshBoneTransforms(); // this cut's pose, not the last one's
        const float D = FVector::Dist2D(Eyes(i) - Origin(Cut.place), To(Cut.look));
        if (D < Near) { Near = D; Subject = i; }
    }
    if (Subject >= 0) {
        const FVector Off = Eyes(Subject) - Origin(Cut.place) - FVector(0, 0, 3) - To(Cut.look);
        const FVector Want(FMath::Clamp(Off.X, -30., 30.), FMath::Clamp(Off.Y, -30., 30.), FMath::Clamp(Off.Z, -45., 20.));
        Reframe = In <= 0 ? Want : FMath::VInterpTo(Reframe, Want, GetWorld()->GetDeltaSeconds(), 1.6f);
        Aim += Reframe;
        At.Z = FMath::Max(12., At.Z + Reframe.Z * (Cut.bolted ? 0 : .85));
    }
    FRotator Turn = (Aim - At).Rotation();
    Turn.Roll = Cut.roll;
    Lens->SetActorLocationAndRotation(Origin(Cut.place) + At, Turn);
    Lens->GetCameraComponent()->SetFieldOfView(FMath::Lerp(Cut.fov, Cut.fov2, Soft));
}

FVector AMartFilm::Eyes(int32 Who) const { // 17 cm over the head bone and in front of it, in the model's own size
    return Troupe[Who]->GetSocketLocation(TEXT("cabeca")) + (FVector(0, 0, 17) + Troupe[Who]->GetRightVector() * 9) * Troupe[Who]->GetComponentScale().Z;
}

void AMartFilm::Move(int32 Who, EPlace Place, float Dt) {
    auto* Model = Troupe[Who].Get();
    auto* A = Cast<UMartAnim>(Model->GetAnimInstance());
    int32 Now = -1;
    for (int32 i = 0; i < int32(Reel.acts.size()); ++i) if (Reel.acts[i].who == Who && Reel.acts[i].at <= Clock && (Now < 0 || Reel.acts[i].at >= Reel.acts[Now].at)) Now = i;
    const bool bHere = Now >= 0 && Reel.cuts[FMath::Max(0, Reel.At(Reel.acts[Now].at + .001f))].place == Place;
    if (Model->bHiddenInGame == bHere) Model->SetHiddenInGame(!bHere, true);
    if (Who < 4) {
        bool bLit = false, bOut = false; // the torch stays in the bag until its first use
        for (const auto& L : Reel.lamps) if (L.who == Who && L.at <= Clock) { bLit = L.on; bOut = Place != EPlace::Street; }
        Grips[Who]->SetVisibility(bOut);
        const FVector Hand = Model->GetSocketLocation(TEXT("maoD")), Nose = Model->GetRightVector();
        Torches[Who]->SetWorldLocationAndRotation(Hand + Nose * 14 + FVector(0, 0, 4), (Nose + FVector(0, 0, -.12)).Rotation() + FRotator(1.5 * FMath::Sin(Clock * 1.7 + Who), 2.5 * FMath::Sin(Clock * 1.1 + Who * 2), 0));
        Torches[Who]->SetVisibility(bLit && bHere);
    }
    if (!bHere) { Doing[Who] = -1; return; }
    const auto& Act = Reel.acts[Now];
    const float Age = Clock - Act.at, K = Act.over > 0 ? FMath::Min(1.f, Age / Act.over) : 0;
    Model->SetWorldLocationAndRotation(Origin(Place) + FVector(FMath::Lerp(Act.x, Act.x2, K), FMath::Lerp(Act.y, Act.y2, K), Act.z + (Place == EPlace::Street ? 26.5f : 0.f)), FRotator(0, Act.face - 90, 0));
    const bool bWalked = Act.over > 0 && K >= 1;
    if (A && (Doing[Who] != Now || bStill[Who] != bWalked)) {
        const bool bCut = Doing[Who] < 0 || FMath::Abs(Act.at - Reel.cuts[Reel.At(Clock)].start) < .02f;
        const UAnimSequence* Clip = Stage->Clip(bWalked ? (Who == deubicho::Role::Fiscal ? FName(TEXT("F_Imovel")) : FName(TEXT("Parado"))) : FName(Act.clip));
        if (!Clip) { UE_LOG(LogTemp, Warning, TEXT("FILME sem o clipe %hs"), Act.clip); Clip = Stage->Clip(Who == deubicho::Role::Fiscal ? TEXT("F_Imovel") : TEXT("Parado")); }
        // A pace that matches the ground covered: Andar was drawn for 150 cm/s, Correr for 420.
        const float Speed = Act.over > 0 && !bWalked ? FVector2D::Distance({Act.x, Act.y}, {Act.x2, Act.y2}) / Act.over : 0;
        const bool bRun = FCStringAnsi::Strstr(Act.clip, "Correr") != nullptr;
        if (bCut) A->Layers.Empty(); // a cut hides the change
        static const TCHAR* Whole[] = {TEXT("Joelhos"), TEXT("Congelar"), TEXT("OlharTras"), TEXT("AbrirPorta"), TEXT("MaoCentro"), TEXT("Acenar"), TEXT("AjustarMochila"), TEXT("Alongar"), TEXT("Apontar"), TEXT("BaterLanterna"), TEXT("Beliscar"), TEXT("Comemorar"), TEXT("EmpurrarMala"), TEXT("Espiar"), TEXT("LevantarMao"), TEXT("Negar"), TEXT("Sacolejo")}; // UMAVEZ in MEDIDAS.txt: these hold their last pose
        bool bOnce = false;
        for (const TCHAR* W : Whole) bOnce |= !bWalked && FCString::Strcmp(W, UTF8_TO_TCHAR(Act.clip)) == 0;
        if (bOnce) A->Once(Clip, 1, bCut ? .01f : .25f);
        else if (Speed > 0 && FCStringAnsi::Strcmp(Act.clip, "PassoDramatico") == 0) A->Loop(Clip, Speed / 28.5f, bCut ? .01f : .3f);
        else A->Loop(Clip, Speed > 0 ? FMath::Clamp(Speed / (bRun ? 420.f : Who == deubicho::Role::Fiscal ? 170.f : 150.f), .5f, 1.6f) : .94f + .04f * Who, bCut ? .01f : .3f);
        Doing[Who] = Now;
        bStill[Who] = bWalked;
    }
    if (!A) return;
    const FSay* S = Line();
    const bool bMe = S && S->who == Who;
    A->Mouth = bMe && Who >= 4 ? .25f + .6f * FMath::Abs(FMath::Sin(Clock * 9) * FMath::Sin(Clock * 3.7f)) : 0;
    const auto Mood = deubicho::FaceOf(bMe ? int32(S->mood) : 0);
    A->Face(Mood.face, Mood.power);
    const FVector Other = S && S->who < 4 && !bMe && !Troupe[S->who]->bHiddenInGame ? Troupe[S->who]->GetSocketLocation(TEXT("cabeca")) : FVector::ZeroVector;
    A->Look(Other.IsZero() || Who == deubicho::Role::Fiscal ? nullptr : &Other, 40, Dt);
}

void AMartFilm::Arrange(EPlace Place) {
    TMap<FName, const FPut*> Now;
    TSet<FName> Elsewhere;
    for (const auto& P : Reel.puts) if (P.at <= Clock) {
        const FName Name(P.prop);
        const bool bHere = Reel.cuts[FMath::Max(0, Reel.At(P.at + .001f))].place == Place && !P.gone;
        if (bHere) Now.Add(Name, &P); else Now.Remove(Name);
        Elsewhere.Add(Name);
    }
    for (const FName& Name : Elsewhere) if (!Now.Contains(Name) && Name != TEXT("VanMala")) if (auto* Have = Props.Find(Name)) (*Have)->SetHiddenInGame(true, true);
    float Door = 0;
    for (const auto& [Name, P] : Now) {
        const float K = P->over > 0 ? FMath::Clamp((Clock - P->at) / P->over, 0.f, 1.f) : 1, Yaw = FMath::Lerp(P->yaw, P->yaw2, K);
        if (Name == TEXT("PortaAut")) { Door = Yaw; continue; }
        auto* C = Prop(Name);
        if (!C) continue;
        if (Name == TEXT("VanMala")) { C->SetRelativeRotation(FRotator(0, 0, Yaw)); continue; }
        C->SetHiddenInGame(false, true);
        FRotator Turn(0, Yaw, 0);
        if (Name == TEXT("Ervilha")) Turn = FRotator(Yaw, 0, 0); // it rolls
        if (Name == TEXT("Plano")) Turn = FRotator(0, Yaw, -90 * K); // unrolled standing, laid on the table
        if (Name == TEXT("PlanoVerso")) Turn = FRotator(0, 180 + Yaw, 90);
        C->SetWorldLocationAndRotation(Origin(Place) + FMath::Lerp(To(P->from), To(P->to), K) + FVector(0, 0, P->arc * 4 * K * (1 - K)), Turn);
    }
    Stage->OpenFront(Door);
    if (Place != EPlace::Street) return;
    Drive4();
}

// ---------------------------------------------------------------- the opening
namespace Film4 = deubicho::V4;
static float Brake(float U, bool bBrakes) { U = FMath::Clamp(U, 0.f, 1.f); return bBrakes ? 1 - (1 - U) * (1 - U) : U; }

FTransform AMartFilm::InHand(int32 Who, FName Bone) const {
    const auto* Model = Troupe[Who].Get();
    if (!Model->GetSkeletalMeshAsset() || Model->GetBoneIndex(Bone) == INDEX_NONE) return FTransform::Identity;
    const FTransform Rest(Model->GetSkeletalMeshAsset()->GetComposedRefPoseMatrix(Bone)), Now = Model->GetSocketTransform(Bone, RTS_Component);
    const FQuat Turn = Model->GetComponentQuat() * Now.GetRotation() * Rest.GetRotation().Inverse(); // from the body at rest to the hand
    return FTransform(Turn, Model->GetSocketLocation(Bone));
}

void AMartFilm::Move4(int32 Who, EPlace Place, bool bCut, float Dt) {
    auto* Model = Troupe[Who].Get();
    auto* A = Cast<UMartAnim>(Model->GetAnimInstance());
    const Film4::FStep* Step = nullptr;
    for (const auto& S : Film4::Steps) if (S.who == Who && S.at <= Clock && Clock < S.until) Step = &S;
    if (Model->bHiddenInGame == (Step != nullptr)) Model->SetHiddenInGame(!Step, true);
    if (Who < 4) { Torches[Who]->SetVisibility(false); Grips[Who]->SetVisibility(false); }
    if (!Step) { Doing[Who] = -1; return; }
    const float K = Step->over > 0 ? Brake((Clock - Step->at) / Step->over, Step->brakes) : 1;
    FVector P = FMath::Lerp(To(Step->from), To(Step->to), K);
    P.Z += Step->arc * 4 * K * (1 - K) + (Place == EPlace::Street ? 26.5f : 0.f);
    Model->SetWorldLocationAndRotation(Origin(Place) + P, FRotator(0, Step->face - 90, 0));
    if (!A) return;
    int32 Deed = -1, Face4 = -1, Gaze4 = -1;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Film4::Deeds)); ++i) if (Film4::Deeds[i].who == Who && Film4::Deeds[i].at <= Clock) Deed = i;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Film4::Looks)); ++i) if (Film4::Looks[i].who == Who && Film4::Looks[i].at <= Clock) Face4 = i;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Film4::Gazes)); ++i) if (Film4::Gazes[i].who == Who && Film4::Gazes[i].at <= Clock) Gaze4 = i;
    if (Deed >= 0 && Deed != Doing[Who]) {
        const auto& D = Film4::Deeds[Deed];
        const auto* Clip = Stage->Clip(FName(D.clip));
        if (!Clip) { UE_LOG(LogTemp, Warning, TEXT("FILME sem o clipe %hs"), D.clip); Clip = Stage->Clip(Who == deubicho::Role::Fiscal ? TEXT("F_Imovel") : TEXT("Parado")); }
        const bool bSame = bCut && Doing[Who] >= 0 && !D.once && D.from <= 0 && A->Playing(Clip); // the same thing from another side goes on, it does not start again
        if (!bSame) {
            if (bCut || Doing[Who] < 0) A->Layers.Empty();
            const float Blend = bCut ? .01f : .25f;
            if (D.once) A->Once(Clip, D.rate, Blend); else A->Loop(Clip, D.rate, Blend);
            if (D.from > 0 && A->Layers.Num()) A->Layers.Last().Time = D.from;
        }
        Doing[Who] = Deed;
    }
    if (Face4 >= 0) A->Face(Film4::Looks[Face4].face, Film4::Looks[Face4].power);
    FVector At4 = FVector::ZeroVector;
    if (Gaze4 >= 0) {
        const auto& G = Film4::Gazes[Gaze4];
        if (G.at_who >= 0 && !Troupe[G.at_who]->bHiddenInGame) At4 = Eyes(G.at_who);
        if (G.at_who == -2) At4 = Origin(Place) + To(G.at_spot);
    }
    A->Look(At4.IsZero() || Who == deubicho::Role::Fiscal ? nullptr : &At4, 55, Dt);
}

void AMartFilm::Arrange4(EPlace Place) {
    Things.SetNum(UE_ARRAY_COUNT(Film4::Things));
    TSet<UStaticMeshComponent*> Out;
    for (int32 i = 0; i < Things.Num(); ++i) {
        const auto& T = Film4::Things[i];
        const FName Name(T.prop);
        if (T.at > Clock || Clock >= T.until) continue;
        auto* C = Things[i].Get();
        if (!C) { C = Prop(Name); Things[i] = C; } // one of each is enough: they never appear twice at once
        if (!C) continue;
        Out.Add(C);
        if (C->bHiddenInGame) C->SetHiddenInGame(false, true);
        if (T.who >= 0) { // cm off the hand: side, up, front of the body at rest. Its own turn is told in the axes of the model file, up and front the other way round
            const FTransform Hand = InHand(T.who, FName(T.bone));
            const FQuat Own = FQuat(FVector::XAxisVector, FMath::DegreesToRadians(-T.turn.x)) * FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(-T.turn.y)) * FQuat(FVector::YAxisVector, FMath::DegreesToRadians(-T.turn.z));
            C->SetWorldLocationAndRotation(Hand.TransformPosition(FVector(T.from.x, T.from.z, T.from.y)), Hand.GetRotation() * Own);
            continue;
        }
        const float K = T.over > 0 ? Brake((Clock - T.at) / T.over, T.brakes) : 1;
        const FQuat Turn = FRotator(0, FMath::Lerp(T.yaw, T.yaw2, K), 0).Quaternion() * FQuat(FVector::XAxisVector, FMath::DegreesToRadians(-FMath::Lerp(T.lay, T.lay2, K)));
        C->SetWorldLocationAndRotation(Origin(Place) + FMath::Lerp(To(T.from), To(T.to), K) + FVector(0, 0, T.arc * 4 * K * (1 - K)), Turn);
    }
    for (const auto& [Name, C] : Props) if (C && C->GetAttachParent() == GetRootComponent() && !Out.Contains(C) && !C->bHiddenInGame) C->SetHiddenInGame(true, true); // what hangs from the van goes with it
    if (Place == EPlace::Street) Drive4();
    if (Place == EPlace::Store) Stage->Stagehand(Film4::Level(Film4::Door, Clock));
    if (auto* PC = GetWorld()->GetFirstPlayerController()) { // the ones who play stand in the same car park
        PC->HiddenActors.Reset();
        for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) PC->HiddenActors.Add(*It);
    }
}

void AMartFilm::Light4(EPlace Place) {
    // The shop's lamps have two states here, on and off; the script never swings them more than three times in a second, and not at all for whoever asked for few flashes.
    float Shop = Film4::Level(Film4::Shop, Clock);
    if (Stage->Soft()) for (const auto& L : Film4::Shop) if (L.at > Clock && L.at < Clock + .8f) Shop = FMath::Min(Shop, L.value);
    if (const bool bOn = Place != EPlace::Store || Shop > .35f; bOn != bShop) { bShop = bOn; Stage->Power(bOn); }
    auto& Look4 = Lens->GetCameraComponent()->PostProcessSettings;
    const float Gain = FMath::Sqrt(Film4::Level(Film4::Gain, Clock)); // the animatic's exposure is of another tone curve: half of it, in stops
    Look4.bOverride_ColorGain = true;
    Look4.ColorGain = FVector4(Gain, Gain, Gain, 1);
    int32 Used = 0;
    for (const auto& G : Film4::Glows) if (G.at <= Clock && Clock < G.until) {
        if (Used >= Glows.Num()) {
            auto* L = NewObject<UPointLightComponent>(this);
            L->SetupAttachment(GetRootComponent());
            L->SetMobility(EComponentMobility::Movable);
            L->SetCastShadows(false);
            L->RegisterComponent();
            Glows.Add(L);
        }
        auto* L = Glows[Used++].Get();
        const float Most = FMath::Max3(G.colour.x, G.colour.y, G.colour.z);
        L->SetWorldLocation(Origin(Place) + To(G.spot));
        L->SetLightColor(FLinearColor(G.colour.x / Most, G.colour.y / Most, G.colour.z / Most));
        L->SetIntensity(700 * Most);
        L->SetAttenuationRadius(G.reach * 3);
        L->SetVisibility(true);
    }
    for (int32 i = Used; i < Glows.Num(); ++i) Glows[i]->SetVisibility(false);
}

// Either where the script put it, or on somebody: az degrees round them, d away from their eyes, up over them, aimed low so the head has air, side of them.
void AMartFilm::Frame4(int32 Cut, float In) {
    const auto& C = Film4::Cuts[Cut];
    const auto& Z = Film4::Focus[Cut];
    const float K = FMath::Clamp(In / C.length, 0.f, 1.f), Soft = C.soft ? K * K * (3 - 2 * K) : K;
    const auto* PC = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    const float Shake = PC && PC->bCalmCamera ? 0 : C.shake;
    FVector At = Origin(C.place) + FMath::Lerp(To(C.from), To(C.to), Soft), Aim = Origin(C.place) + FMath::Lerp(To(C.look), To(C.look2), Soft);
    if (Z.who) {
        FVector Sum = FVector::ZeroVector;
        int32 Many = 0;
        for (int32 i = 0; i < 4; ++i) if (Z.who >> i & 1 && !Troupe[i]->bHiddenInGame) {
            if (In <= 0) { Troupe[i]->TickAnimation(.02f, false); Troupe[i]->RefreshBoneTransforms(); } // this cut's pose, not the last one's
            Sum += Eyes(i);
            ++Many;
        }
        if (Many) {
            const FVector Now = Sum / Many;
            Reframe = In <= 0 ? Now : FMath::VInterpTo(Reframe, Now, GetWorld()->GetDeltaSeconds(), 2.2f); // it breathes with them, it does not nod with them
            const FVector Off = FRotator(0, FMath::Lerp(Z.az, Z.az2, Soft), 0).Vector();
            At = Reframe + Off * FMath::Lerp(Z.d, Z.d2, Soft) + FVector(0, 0, Z.up);
            Aim = Reframe + FVector(Off.Y, -Off.X, 0) * Z.side - FVector(0, 0, Z.low);
        }
    }
    const float T = Clock;
    const FVector Hand(.35 * FMath::Sin(T * .9), .3 * FMath::Sin(T * 1.3 + 2), .3 * FMath::Sin(T * 1.1 + 4));
    At += Hand;
    Aim += Hand * .4 + FVector(FMath::Sin(T * 17), 0, FMath::Sin(T * 21)) * 1.2 * Shake;
    At.Z = FMath::Max(At.Z, Origin(C.place).Z + 10);
    Lens->SetActorLocationAndRotation(At, (Aim - At).Rotation());
    Lens->GetCameraComponent()->SetFieldOfView(FMath::Lerp(C.fov, C.fov2, Soft));
}

// The van stands still and the city goes by.
void AMartFilm::Drive4() {
    constexpr double Speed = 900;
    for (int32 i = 0; i < Road.Num(); ++i) {
        FVector P = Road[i]->GetActorLocation();
        P.Y = 6000 + FMath::Wrap(RoadAt[i] - 6000 - Clock * Speed, -double(AMartStage::RoadCm) / 2, double(AMartStage::RoadCm) / 2);
        Road[i]->SetActorLocation(P);
    }
    for (int32 i = 0; i < 4; ++i) if (auto* Wheel = Props.FindRef(*FString::Printf(TEXT("Roda%d"), i)).Get()) Wheel->SetRelativeRotation(FQuat(FRotator(0, i % 2 ? 180 : 0, 0)) * FQuat(FVector::XAxisVector, (i % 2 ? 1 : -1) * FMath::Fmod(Clock * Speed / 29, 2 * PI)));
}

void AMartFilm::Hush() {
    for (auto& B : Beds) if (B) B->FadeOut(.12f, 0);
    Beds.Empty();
}

void AMartFilm::Cues() {
    for (const auto& Q : Reel.cues) {
        if (Q.at <= Last || Q.at > Clock) continue;
        USoundBase* S = *Q.name ? Stage->Noise(UTF8_TO_TCHAR(Q.name)) : nullptr;
        if (Q.music || (S && S->IsLooping())) {
            auto* C = S ? UGameplayStatics::SpawnSound2D(this, S, Q.volume) : nullptr;
            if (!Q.music) { Beds.Add(C); continue; }
            if (Tune) Tune->FadeOut(S ? .8f : .08f, 0);
            if (!S && !bV4) Hush(); // the opening says music and means music: the rain goes on
            Tune = C;
        } else if (S) UGameplayStatics::PlaySound2D(this, S, Q.volume);
        else UE_LOG(LogTemp, Warning, TEXT("FILME sem o som %hs"), Q.name);
    }
    for (const auto& S : Reel.says) {
        if (S.at <= Last || S.at > Clock) continue;
        static const TCHAR* Throat[] = {TEXT("VozBandit"), TEXT("VozChonky"), TEXT("VozSneaky"), TEXT("VozSparky"), nullptr, TEXT("GuaFeliz"), TEXT("VozLocutor"), TEXT("VozDom")};
        if (S.who >= 8 || !Throat[S.who] ) continue;
        if (USoundBase* Own = Stage->Spoken(S.who, UTF8_TO_TCHAR(S.text))) { // his own recording, from his own mouth
            auto* A = S.who < 4 ? Cast<UMartAnim>(Troupe[S.who]->GetAnimInstance()) : nullptr;
            if (!A || !A->Speak(Own, 1, 1, nullptr, UTF8_TO_TCHAR(S.text))) UGameplayStatics::PlaySound2D(this, Own, 1);
            continue;
        }
        const int32 Kind = S.who < 4 ? int32(S.mood) + 1 : 1 + int32(S.at) % 2;
        Stage->Hear2D(*FString::Printf(TEXT("%s%d"), Throat[S.who], Kind), 0, .8f);
    }
}

bool AMartFilm::Dark() const { const int32 C = Reel.At(Clock); return C < 0 || Done() || Reel.cuts[C].dark; }
const FCard* AMartFilm::Card(float& Age) const {
    for (const auto& C : Reel.cards) if (Clock >= C.at && Clock < C.at + C.length) { Age = Clock - C.at; return &C; }
    return nullptr;
}
const FSay* AMartFilm::Line() const {
    const FSay* S = nullptr;
    for (const auto& L : Reel.says) if (L.at <= Clock) S = &L;
    return S && Clock - S->at < .9f + FCStringAnsi::Strlen(S->text) * .05f ? S : nullptr;
}

void AMartFilm::Tick(float Dt) {
    Super::Tick(Dt);
    if (Player) { Run(Dt); return; }
    if (!Stage || !Lens || Done()) return;
    Clock = FMath::Min(Clock + FMath::Min(Dt, .1f), Reel.Length()); // a hitch does not eat a line
    const int32 C = Reel.At(Clock);
    if (C < 0 || Done()) return;
    auto* PC = GetWorld()->GetFirstPlayerController();
    if (PC && PC->GetViewTarget() != Lens) PC->SetViewTarget(Lens);
    const auto& Cut = Reel.cuts[C];
    const bool bFresh = C != Shown;
    if (bFresh) {
        if (Shown < 0 || Reel.cuts[Shown].place != Cut.place) { Hush(); if (!bV4) Stage->Power(Cut.place != EPlace::Store); if (bInside) if (USoundBase* Rain = Stage->Noise(TEXT("ChuvaLeve"))) Beds.Add(UGameplayStatics::SpawnSound2D(this, Rain, .4f)); }
        Shown = C;
        if (PC && PC->PlayerCameraManager) PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    if (!Cut.dark && bV4) {
        for (int32 i = 0; i < 5; ++i) Move4(i, Cut.place, bFresh, Dt);
        Frame4(C, bFresh ? 0 : FMath::Max(.001f, Clock - Cut.start));
        Arrange4(Cut.place);
        Light4(Cut.place);
    } else if (!Cut.dark) {
        for (int32 i = 0; i < 5; ++i) Move(i, Cut.place, Dt);
        Frame(Cut, bFresh ? 0 : FMath::Max(.001f, Clock - Cut.start));
        Arrange(Cut.place);
        if (Cut.place == EPlace::Burrow || Cut.place == EPlace::Office) { const FSay* S = Line(); Stage->Perform(!S ? -1 : S->who == deubicho::Role::Kid ? int32(deubicho::Who::Juca) : S->who == deubicho::Role::Dom ? int32(deubicho::Who::Dom) : -1); }
    }
    Cues();
    Last = Clock;
}
