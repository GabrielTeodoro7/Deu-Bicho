#include "MartYard.h"
#include "HappyMartState.h"
#include "MartFilm.h"
#include "MartPlay.h"
#include "MartRaccoon.h"
#include "Rules/Buddy.h"
#include "Rules/Script.h"
#include "Animation/AnimSequence.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"

static const FVector GSeats[] = {{38, 52, 26.5}, {-38, 52, 26.5}, {38, -30, 26.5}, {-38, -30, 26.5}}; // see MEDIDAS.txt
static const FVector GDoor(828, -2063, 0), GIn(.87, -.49, 0), GAlong(.49, .87, 0);

AMartYard::AMartYard() {
    PrimaryActorTick.bCanEverTick = true;
    bReplicates = true;
    bAlwaysRelevant = true;
    SetNetUpdateFrequency(20);
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}
AMartYard* AMartYard::Find(const UWorld* In) {
    for (TActorIterator<AMartYard> It(In); It; ++It) if (!It->bGone && !It->IsActorBeingDestroyed()) return *It;
    return nullptr;
}
void AMartYard::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AMartYard, Parts);
    DOREPLIFETIME(AMartYard, Countdown);
    DOREPLIFETIME(AMartYard, Peeking);
}
FTransform AMartYard::Van() const { return FTransform(FRotator(0, -15, 0), Origin() + FVector(deubicho::VanX, deubicho::VanY, 0)); }
FTransform AMartYard::SeatAt(int32 Which) const { return FTransform(FRotator(0, 90, 0), GSeats[FMath::Clamp(Which, 0, 3)]) * Van(); }
FVector AMartYard::Glass() const { return Origin() + GDoor + GIn * 25; }
const TCHAR* AMartYard::GestureClip(int32 Which) {
    static const TCHAR* All[Gestures] = {TEXT("Acenar"), TEXT("Dancar1"), TEXT("Dancar2"), TEXT("Comemorar"), TEXT("Rir"), TEXT("CruzarBracos")};
    return All[FMath::Clamp(Which, 0, Gestures - 1)];
}

void AMartYard::BeginPlay() {
    Super::BeginPlay();
    Stage = AMartStage::Find(GetWorld());
    if (!Stage) return;
    auto* Hull = AMartFilm::BuildVan(this, Stage, Pieces);
    Hull->SetWorldTransform(Van());
    for (int32 i = 0; i < 2; ++i) {
        auto* L = NewObject<USpotLightComponent>(this);
        L->SetupAttachment(Hull);
        L->SetMobility(EComponentMobility::Movable);
        L->SetRelativeLocationAndRotation(FVector(i ? -44 : 44, 192, 73), FRotator(-5, 90, 0));
        L->SetIntensity(90000);
        L->SetAttenuationRadius(1700);
        L->SetInnerConeAngle(12);
        L->SetOuterConeAngle(34);
        L->SetLightColor(FLinearColor(1, .86f, .6f));
        L->SetCastShadows(i == 0);
        L->SetVisibility(false);
        L->RegisterComponent();
        Beams[i] = L;
    }
    Stage->Poster(false);
    if (!HasAuthority()) return;
    const unsigned Seed = unsigned(FMath::Rand());
    Talk.seed = Seed | 1u;
    Sign.Start(Seed);
    for (const FVector& P : {FVector(-150, -760, 56), FVector(600, -900, 56), FVector(40, -1500, 56)}) Carts.Add(AMartProp::Spawn(GetWorld(), AMartProp::Cart, FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), Origin() + P)));
    for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It) if (auto* PC = It->Get()) Welcome(PC->GetPawn<AMartRaccoon>());
    Fill();
}
void AMartYard::EndPlay(const EEndPlayReason::Type Why) {
    if (Stage) { Stage->Lurk(false); Stage->Neons(true); Stage->Poster(true); }
    if (Music) Music->Stop();
    Super::EndPlay(Why);
}

TArray<AMartRaccoon*> AMartYard::Everyone() const {
    TArray<AMartRaccoon*> All;
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (It->Sit) All.Add(*It);
    return All;
}

// Server only from here to Show.
void AMartYard::Welcome(AMartRaccoon* Who) {
    if (!HasAuthority() || !Who || Who->Sit) return;
    const auto* PC = Who->GetController<AMartController>();
    int32 Want = PC ? PC->Hero : 0;
    uint32 Taken = 0;
    for (const auto* R : Everyone()) if (R->Kind < 0) Taken |= 1 << R->Hero; // people first, the machine takes what is left
    for (int32 i = 0; i < 4 && (Taken >> Want & 1); ++i) Want = (Want + 1) % 4;
    Who->Hero = Want;
    const int32 n = Everyone().Num();
    Who->Sit = 1;
    Who->bSet = false;
    Who->TeleportTo(Origin() + FVector(-20 - n * 85, -800 + n * 45, Who->GetDefaultHalfHeight() + 4), FRotator(0, -70, 0), false, true);
    Who->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    if (Mates.Num()) Fill();
}
void AMartYard::Fill() {
    for (auto& M : Mates) if (M) M->Destroy();
    Mates.Empty();
    NextMove.Empty();
    Spot.Empty();
    uint32 Taken = 0;
    int32 People = 0;
    for (const auto* R : Everyone()) if (R->Kind < 0) { Taken |= 1 << R->Hero; ++People; }
    const auto* Host = Cast<AMartController>(GetWorld()->GetFirstPlayerController());
    int32 Left = FMath::Clamp(Host ? Host->Buddies : 0, 0, 4 - People);
    for (int32 h = 0; h < 4 && Left > 0; ++h) {
        if (Taken >> h & 1) continue;
        FActorSpawnParameters How;
        How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        const auto& S = deubicho::Strolls[h];
        auto* M = GetWorld()->SpawnActor<AMartRaccoon>(Origin() + FVector(S.x, S.y, 60), FRotator(0, FMath::FRandRange(0.f, 360.f), 0), How);
        if (!M) continue;
        M->Enlist(deubicho::Heroes[h]);
        M->Hero = h;
        M->Sit = 1;
        M->bSet = M->bDriven = true;
        M->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        Mates.Add(M);
        NextMove.Add(GetWorld()->GetTimeSeconds() + 2 + h * 1.7);
        Spot.Add(h);
        --Left;
    }
}
void AMartYard::Stroll(int32 i) {
    auto* M = Mates[i].Get();
    const double Now = GetWorld()->GetTimeSeconds();
    if (!M || Now < NextMove[i]) return;
    NextMove[i] = Now + FMath::FRandRange(6.f, 14.f);
    if (FMath::FRand() < .45f) {
        static const TCHAR* Own[] = {TEXT("AjustarMochila"), TEXT("Encantado"), TEXT("Alongar"), TEXT("VerLanterna")}; // as each of them passes the time
        M->ShowPose((Parts & Radio) && FMath::FRand() < .6f ? FName(GestureClip(1 + i % 2)) : FName(Own[M->Hero]));
        return;
    }
    const FVector P = M->GetActorLocation() - Origin();
    for (int32 Try = 0; Try < 8; ++Try) {
        const int32 k = FMath::RandRange(0, deubicho::StrollCount - 1);
        const auto& S = deubicho::Strolls[k];
        if (Spot.Contains(k) || !deubicho::ClearWalk({float(P.X), float(P.Y)}, S)) continue;
        Spot[i] = k;
        M->Go(Origin() + FVector(S.x, S.y, 0));
        return;
    }
}
void AMartYard::Tell(deubicho::ETopic What) { News = What; NewsAt = GetWorld()->GetTimeSeconds(); }

void AMartYard::Ask(AMartRaccoon* Who, uint8 What) {
    if (!HasAuthority() || bGone || !Who || !Who->Sit) return;
    const FVector P = Who->GetActorLocation();
    const bool bNear = FVector::Dist2D(P, Van().GetLocation()) < 420;
    if (What == Ready) { Who->bSet = !Who->bSet; if (Who->bSet) Tell(deubicho::ETopic::Ready); return; }
    if (What >= Gesture && What < Gesture + Gestures) { if (Who->Sit == 1) { Who->ShowPose(GestureClip(What - Gesture)); if (What == Gesture + 1 || What == Gesture + 2) Tell(deubicho::ETopic::Dance); } return; }
    if (What >= Dress && What < Dress + 4) {
        const int32 h = What - Dress, Was = Who->Hero;
        if (h == Was) return;
        for (auto* R : Everyone()) if (R != Who && R->Hero == h) {
            if (R->Kind < 0) return; // a friend got there first
            R->Hero = Was;
            R->Kind = deubicho::Heroes[Was];
        }
        Who->Hero = h;
        if (auto* PC = Who->GetController<AMartController>()) PC->Hero = h;
        return;
    }
    if (What == Leave) {
        if (Who->Sit < 2) return;
        const int32 s = Who->Sit - 2;
        const FVector Out = s < 2 ? FVector(s ? -165 : 165, 60, 0) : FVector(s == 2 ? 40 : -40, -270, 0);
        Who->Sit = 1;
        Who->TeleportTo(Van().TransformPosition(Out) + FVector(0, 0, Who->GetDefaultHalfHeight() + 4), Who->GetActorRotation(), false, true);
        Who->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        return;
    }
    if (!bNear) return; // everything else is on the van
    if (What >= Seat && What < Seat + 4) {
        const int32 s = What - Seat;
        if (Who->Sit != 1 || Who->Cart || !(Parts & (s == 0 ? DoorL : s == 1 ? DoorR : Hatch))) return;
        for (const auto* R : Everyone()) if (R->Sit == s + 2) return;
        Who->Sit = s + 2;
        Who->GetCharacterMovement()->StopMovementImmediately();
        Who->GetCharacterMovement()->DisableMovement();
        return;
    }
    if (What == Horn) { if (Who->Sit == 2) { Honk(); Tell(deubicho::ETopic::Horn); } return; }
    if (What == DoorL || What == DoorR || What == Hatch || What == Lights || What == Radio) {
        if (What == Lights && Who->Sit != 2) return;
        if (What == Radio && Who->Sit < 2) return;
        Parts ^= What;
        if (What == Radio && (Parts & Radio)) Tell(deubicho::ETopic::Radio);
        if (What == Hatch && (Parts & Hatch)) Tell(deubicho::ETopic::Hatch);
    }
}

void AMartYard::Serve(float Dt) {
    uint32 Here = 0, Set = 0, Cast4 = 0;
    bool bLooking = false;
    const FVector Him = Glass() + FVector(0, 0, 230);
    for (auto* R : Everyone()) {
        Cast4 |= 1 << R->Hero;
        if (R->Kind >= 0) continue;
        Here |= 1 << R->Hero;
        if (R->bSet) Set |= 1 << R->Hero;
        const FVector Eye = R->GetPawnViewLocation();
        bLooking |= FVector::DotProduct(R->GetBaseAimRotation().Vector(), (Him - Eye).GetSafeNormal()) > .985;
        if (R->Cart && R->bRiding && R->Cart->GetActorUpVector().Z < .6f) Tell(deubicho::ETopic::Tumble);
        if (R->GetActorLocation().Z < -300) { R->Sit = 0; Welcome(R); } // fell off the world
    }
    const auto State = Muster.Tick(Dt, Here, Set);
    Countdown = State == deubicho::EMuster::Counting ? float(Muster.left) : -1;
    if (State == deubicho::EMuster::Go) { Goodbye(); return; }
    for (int32 i = 0; i < Mates.Num(); ++i) Stroll(i);
    Talk.Age(Dt);
    const bool bNews = News != deubicho::ETopic::Any && GetWorld()->GetTimeSeconds() - NewsAt < 4 && GetWorld()->GetTimeSeconds() - NewsAt > .7;
    if (const int32 Said = Talk.Tick(Dt, Cast4, bNews ? News : deubicho::ETopic::Any); Said >= 0) { News = deubicho::ETopic::Any; Chat(uint8(Said)); }
    if (Sign.Tick(Dt, bLooking) && Sign.now != deubicho::ESign::Watcher) Tell(deubicho::ETopic::Omen); // about the watcher nobody says a word
    Peeking = uint8(Sign.now);
}
void AMartYard::Goodbye() {
    if (bGone) return;
    bGone = true;
    for (auto* R : Everyone()) { if (R->Cart) R->LeaveCart(); if (R->Kind < 0) { R->Sit = 0; R->bSet = false; R->GetCharacterMovement()->StopMovementImmediately(); } }
    for (auto& M : Mates) if (M) M->Destroy();
    for (auto& C : Carts) if (C) C->Destroy();
    if (auto* Host = Cast<AMartController>(GetWorld()->GetFirstPlayerController())) Host->Enter();
    Destroy();
}

void AMartYard::Honk_Implementation() { if (Stage) Stage->Hear(TEXT("VanBuzina"), 0, Van().GetLocation() + FVector(0, 0, 80), 1, FMath::FRandRange(.97f, 1.04f)); }
void AMartYard::Chat_Implementation(uint8 Which) { Converse(this, Which); }
void AMartYard::Converse(AActor* Host, uint8 Which) {
    if (Which >= deubicho::TalkCount || !Host) return;
    const auto Speak = [Host](int32 Who, const char* Text) {
        for (TActorIterator<AMartRaccoon> It(Host->GetWorld()); It; ++It) if (It->Hero == Who && !It->IsHidden()) {
            It->Words = UTF8_TO_TCHAR(Text);
            It->WordsEnd = Host->GetWorld()->GetTimeSeconds() + 1.6 + It->Words.Len() * .055;
            static const TCHAR* Throat[] = {TEXT("VozBandit"), TEXT("VozChonky"), TEXT("VozSneaky"), TEXT("VozSparky")};
            const int32 Kind4 = It->Words.EndsWith(TEXT("?")) ? 2 : It->Words.EndsWith(TEXT("!")) ? 3 : 1;
            It->Utter(*FString::Printf(TEXT("%s%d"), Throat[Who], Kind4), 0, .8f);
        }
    };
    const auto& T = deubicho::Talks[Which];
    Speak(T.who, T.line);
    if (T.other < 0) return;
    FTimerHandle Later;
    const int32 Other = T.other;
    const char* Answer = T.answer;
    const auto* Set4 = AMartStage::Find(Host->GetWorld());
    const USoundBase* Take = Set4 ? Set4->Spoken(T.who, UTF8_TO_TCHAR(T.line)) : nullptr; // nobody talks over a recording
    Host->GetWorldTimerManager().SetTimer(Later, FTimerDelegate::CreateWeakLambda(Host, [Speak, Other, Answer] { Speak(Other, Answer); }), Take ? Take->GetDuration() + .2f : 1.1f + .05f * FCStringAnsi::Strlen(T.line), false);
}

AMartYard::FReach AMartYard::Reach(const AMartRaccoon& Who, const FVector& Eye, const FVector& Way) const {
    if (Who.Sit >= 2) return {Leave, TEXT(""), Who.Sit == 2 ? TEXT("E   sair      CLIQUE   buzina      F   faróis      R   rádio") : TEXT("E   sair      R   rádio")};
    struct FToy { FVector At; int32 What; const TCHAR* Name; const TCHAR* Verb; bool bOn; };
    const bool bL = Parts & DoorL, bR = Parts & DoorR, bH = Parts & Hatch;
    const auto Free = [&](int32 s) { for (const auto* R : Everyone()) if (R->Sit == s + 2) return false; return true; };
    const FToy Toys[] = {
        {{92, 58, 82}, DoorL, TEXT("Porta do motorista"), bL ? TEXT("E   fechar") : TEXT("E   abrir"), true},
        {{-92, 58, 82}, DoorR, TEXT("Porta do carona"), bR ? TEXT("E   fechar") : TEXT("E   abrir"), true},
        {{0, -196, 105}, Hatch, TEXT("Porta-malas"), bH ? TEXT("E   fechar") : TEXT("E   abrir"), true},
        {{38, 48, 74}, Seat, TEXT("Banco do motorista"), TEXT("E   sentar"), bL && Free(0)},
        {{-38, 48, 74}, Seat + 1, TEXT("Banco do carona"), TEXT("E   sentar"), bR && Free(1)},
        {{38, -40, 74}, Seat + 2, TEXT("Banco de trás"), TEXT("E   sentar"), bH && Free(2)},
        {{-38, -40, 74}, Seat + 3, TEXT("Banco de trás"), TEXT("E   sentar"), bH && Free(3)}};
    FReach Best;
    double Most = .9;
    for (const auto& T : Toys) {
        const FVector At = Van().TransformPosition(T.At);
        const double Dot = FVector::DotProduct(Way, (At - Eye).GetSafeNormal());
        if (T.bOn && Dot > Most && FVector::Dist(At, Who.GetActorLocation()) < 210) { Most = Dot; Best = {T.What, T.Name, T.Verb}; }
    }
    if (Best.What < 0 && FVector::Dist2D(Origin() + GDoor, Who.GetActorLocation()) < 260) Best = {-1, TEXT("Porta do HappyMart"), TEXT("ENTER   quando estiver pronto")};
    return Best;
}

// Every machine: hinges, lamps, radio, and whatever is behind the glass.
void AMartYard::Show(float Dt) {
    static const uint8 Bit[] = {DoorL, DoorR, Hatch};
    static const TCHAR* Leaf[] = {TEXT("VanPortaE"), TEXT("VanPortaD"), TEXT("VanMala")};
    for (int32 i = 0; i < 3; ++i) {
        Open[i] = FMath::FInterpTo(Open[i], Parts & Bit[i] ? 1.f : 0.f, Dt, 7);
        if (auto* C = Pieces.FindRef(Leaf[i]).Get()) C->SetRelativeRotation(i == 2 ? FRotator(0, 0, 95 * Open[i]) : FRotator(0, (i ? -68 : 68) * Open[i], 0));
        if ((Parts ^ LastParts) & Bit[i]) Stage->Hear(i == 2 ? TEXT("VanMala") : TEXT("VanPorta"), 0, Van().GetLocation() + FVector(0, 0, 90), .8f);
    }
    for (auto& B : Beams) if (B) B->SetVisibility((Parts & Lights) != 0);
    if ((Parts & Radio) && !Music) Music = UGameplayStatics::SpawnSoundAttached(Stage->Noise(TEXT("VanRadio")), Pieces.FindRef(TEXT("VanCasco")), NAME_None, FVector(0, 60, 90), EAttachLocation::KeepRelativeOffset, false, .8f, 1, 0, Stage->GetNear());
    if (!(Parts & Radio) && Music) { Music->FadeOut(.15f, 0); Music = nullptr; }
    LastParts = Parts;
    using deubicho::ESign;
    const bool bNew = Peeking != LastPeek;
    PeekAge = bNew ? 0 : PeekAge + Dt;
    LastPeek = Peeking;
    const FVector Door = Origin() + GDoor + FVector(0, 0, 140);
    if (bNew) {
        if (Peeking == uint8(ESign::LightDies)) Stage->Hear2D(TEXT("LuzCai"), 0, .35f);
        if (Peeking == uint8(ESign::Chain)) Stage->Hear(TEXT("CorrenteTilinta"), 4, Door, .5f);
        if (Peeking == uint8(ESign::Speaker)) Stage->Hear(TEXT("ChamadaErrada"), 0, Door, .35f);
        if (!Peeking) { Stage->Lurk(false); Stage->Neons(true); }
    }
    if (Peeking == uint8(ESign::LightDies)) Stage->Neons(PeekAge > 1.4f || (!Stage->Soft() && PeekAge > .5f && PeekAge < .6f));
    if (Peeking == uint8(ESign::Shadow)) Stage->Lurk(true, Origin() + GDoor + GIn * 25 + GAlong * (130 - 87 * PeekAge), (-GAlong).Rotation().Yaw - 90, TEXT("F_Andar"));
    if (Peeking == uint8(ESign::Watcher)) if (const auto* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager)
        Stage->Lurk(true, Glass(), (PC->PlayerCameraManager->GetCameraLocation() - Glass()).Rotation().Yaw - 90, TEXT("F_Imovel"));
}

void AMartYard::Tick(float Dt) {
    Super::Tick(Dt);
    if (!Stage) return;
    Show(Dt);
    if (HasAuthority() && !bGone) Serve(Dt);
}
