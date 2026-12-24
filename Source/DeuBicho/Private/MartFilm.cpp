#include "MartFilm.h"
#include "MartPlay.h"
#include "HappyMartState.h"
#include "MartRaccoon.h"
#include "Rules/Script.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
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
    F->Reel = Which == Zero ? deubicho::EpisodeZero() : Which == Escape ? deubicho::TheEscape(HomeMask, bSeen, Crew) : Which == Home ? deubicho::TheReturn() : Which == Hook ? deubicho::TheHook() : deubicho::TheEntrance();
    if (Which == ShortEntrance) for (const auto& C : F->Reel.cuts) if (C.place == EPlace::Store) { F->Clock = F->Last = C.start; break; } // the walk was seen once already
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
        const bool bPoster = It->ActorHasTag(TEXT("TituloBicho")) || It->ActorHasTag(TEXT("TituloFiscal")) || It->ActorHasTag(TEXT("TituloLanterna"));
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

void AMartFilm::EndPlay(const EEndPlayReason::Type Why) {
    Hush();
    if (Tune) Tune->FadeOut(1, 0);
    for (AActor* A : Hidden) if (IsValid(A)) A->SetActorHiddenInGame(false);
    for (int32 i = 0; i < Road.Num(); ++i) if (IsValid(Road[i])) { FVector P = Road[i]->GetActorLocation(); P.Y = RoadAt[i]; Road[i]->SetActorLocation(P); }
    if (Stage) Stage->Power(true);
    if (IsValid(Lens)) Lens->Destroy();
    Super::EndPlay(Why);
}

UStaticMeshComponent* AMartFilm::Piece(AActor* Owner, const AMartStage* From, FName Name, USceneComponent* Parent) {
    auto* P = NewObject<UStaticMeshComponent>(Owner);
    P->SetupAttachment(Parent);
    P->SetMobility(EComponentMobility::Movable);
    if (UStaticMesh* Mesh = From->Set(Name)) P->SetStaticMesh(Mesh);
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
    constexpr double Speed = 900;
    for (int32 i = 0; i < Road.Num(); ++i) { // the van stands still and the city goes by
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
            if (!S) Hush();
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
    if (!Stage || !Lens || Done()) return;
    Clock = FMath::Min(Clock + FMath::Min(Dt, .1f), Reel.Length()); // a hitch does not eat a line
    const int32 C = Reel.At(Clock);
    if (C < 0 || Done()) return;
    auto* PC = GetWorld()->GetFirstPlayerController();
    if (PC && PC->GetViewTarget() != Lens) PC->SetViewTarget(Lens);
    const auto& Cut = Reel.cuts[C];
    const bool bFresh = C != Shown;
    if (bFresh) {
        if (Shown < 0 || Reel.cuts[Shown].place != Cut.place) { Hush(); Stage->Power(Cut.place != EPlace::Store); }
        Shown = C;
        if (PC && PC->PlayerCameraManager) PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    if (!Cut.dark) {
        for (int32 i = 0; i < 5; ++i) Move(i, Cut.place, Dt);
        Frame(Cut, bFresh ? 0 : FMath::Max(.001f, Clock - Cut.start));
        Arrange(Cut.place);
        if (Cut.place == EPlace::Burrow || Cut.place == EPlace::Office) { const FSay* S = Line(); Stage->Perform(!S ? -1 : S->who == deubicho::Role::Kid ? int32(deubicho::Who::Juca) : S->who == deubicho::Role::Dom ? int32(deubicho::Who::Dom) : -1); }
    }
    Cues();
    Last = Clock;
}
