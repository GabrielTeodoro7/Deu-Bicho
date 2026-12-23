#include "MartPlay.h"
#include "HappyMartState.h"
#include "Rules/CellSteer.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"

using FMart = deubicho::HappyMart;
static bool Fallen(int32 Status) { return Status == int32(ECrewStatus::Downed) || Status == int32(ECrewStatus::Bleeding); }
static bool Gone(int32 Status) { return Status == int32(ECrewStatus::Dead) || Status == int32(ECrewStatus::Extracted); }

FVector AMartStage::At(int32 Cell) {
    return FVector((Cell % Dock::Width) * Dock::CellCm - 1600, (Cell / Dock::Width) * Dock::CellCm - 1000, 0);
}

void FCellMover::Tick(int32 Goal, double Now, float Dt) {
    if (Goal < 0) return;
    const FVector To = AMartStage::At(Goal);
    if (Cell < 0 || FVector::DistSquared(Pos, To) > FMath::Square(3 * Dock::CellCm)) { Pos = To; Cell = Goal; Since = Now; }
    if (Goal != Cell) {
        const double Gap = Now - Since;
        Speed = Dock::CellCm / float(Gap > 1.8 ? .6 : FMath::Clamp(Gap, .3, 1.8));
        Cell = Goal;
        Since = Now;
    }
    const FVector Way = To - Pos;
    bMoving = Way.SizeSquared() > 4;
    if (bMoving) {
        const float Goal2 = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)) - 90; // the models face +Y
        Yaw += FMath::FindDeltaAngleDegrees(Yaw, Goal2) * FMath::Min(1.f, Dt * 11);
        Phase += Speed * Dt;
    }
    Pos = FMath::VInterpConstantTo(Pos, To, Dt, Speed);
}

AMartStage::AMartStage() {
    PrimaryActorTick.bCanEverTick = true;
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
    Arm->SetupAttachment(RootComponent);
    Arm->TargetArmLength = 270;
    Arm->SocketOffset = FVector(0, 38, 26);
    Arm->bEnableCameraLag = true;
    Arm->CameraLagSpeed = 14;
    Arm->SetUsingAbsoluteRotation(true);
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    Camera->SetupAttachment(Arm);
    Camera->FieldOfView = 82;
}

UStaticMeshComponent* AMartStage::Prop(UStaticMesh* Mesh, USceneComponent* Parent) {
    auto* C = NewObject<UStaticMeshComponent>(this);
    C->SetStaticMesh(Mesh);
    C->SetMobility(EComponentMobility::Movable);
    C->SetCollisionEnabled(ECollisionEnabled::NoCollision); // the server grid owns blocking
    C->SetupAttachment(Parent);
    C->RegisterComponent();
    return C;
}

void AMartStage::BeginPlay() {
    Super::BeginPlay();
    for (int32 i = 0; i < 4; ++i) {
        auto* Body = NewObject<USceneComponent>(this);
        Body->SetupAttachment(RootComponent);
        Body->RegisterComponent();
        Body->SetVisibility(false, true);
        for (UStaticMesh* Mesh : Raccoon) {
            auto* C = Prop(Mesh, Body);
            if (Skin) for (int32 m = 0; m < C->GetNumMaterials(); ++m) C->SetMaterial(m, Skin);
            C->SetVisibility(false);
        }
        Bodies.Add(Body);
    }
    KitView = Prop(Kit, RootComponent);
    FuseView = Prop(Fuse, RootComponent);
    DoorView = Prop(Door, RootComponent);
    for (UStaticMeshComponent* C : {KitView.Get(), FuseView.Get(), DoorView.Get()}) C->SetVisibility(false);
    DoorView->SetWorldLocation(At(FMart::Door));
    Guard = NewObject<USkeletalMeshComponent>(this);
    Guard->SetSkeletalMesh(Fiscal);
    Guard->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Guard->SetupAttachment(RootComponent);
    Guard->RegisterComponent();
    Guard->SetVisibility(false);
    if (Skin) for (int32 m = 0; m < Guard->GetNumMaterials(); ++m) Guard->SetMaterial(m, Skin);
    if (Ambience) UGameplayStatics::SpawnSound2D(this, Ambience, .55f);
    if (Chase) {
        ChaseVoice = UGameplayStatics::SpawnSound2D(this, Chase, 1, 1, 0, nullptr, false, false);
        if (ChaseVoice) ChaseVoice->Stop();
    }
}

void AMartStage::Tick(float Dt) {
    Super::Tick(Dt);
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (!State || State->View.Crew.IsEmpty()) return;
    Hurt = FMath::Max(0.f, Hurt - Dt * 1.1f);
    ShowCrew(*State, Dt);
    ShowGuard(*State, Dt);
    ShowItems(*State);
    if (State->View.bPowered != bLastPower) {
        bLastPower = State->View.bPowered;
        for (TActorIterator<AActor> It(GetWorld()); It; ++It) if (It->ActorHasTag(TEXT("Rede"))) It->SetActorHiddenInGame(!bLastPower);
    }
}

void AMartStage::ShowCrew(const AHappyMartState& State, float Dt) {
    const double Now = GetWorld()->GetTimeSeconds();
    const auto& Team = State.View.Crew;
    for (int32 i = 0; i < Bodies.Num(); ++i) {
        const bool bShown = Team.IsValidIndex(i) && !Gone(Team[i].Status);
        if (Bodies[i]->IsVisible() != bShown) Bodies[i]->SetVisibility(bShown, true);
        if (!bShown) continue;
        auto& M = Crew[i];
        const float Before = FMath::Sin(M.Phase * .045f);
        M.Tick(Team[i].Cell, Now, Dt);
        const float Swing = M.bMoving ? FMath::Sin(M.Phase * .045f) : 0;
        FVector Pos = M.Pos + FVector(0, 0, FMath::Abs(Swing) * 5);
        FRotator Rot(0, M.Yaw, 0);
        const bool bDown = Fallen(Team[i].Status) || Team[i].Status == int32(ECrewStatus::Carried);
        if (bDown) { Rot = FRotator(0, M.Yaw, 88); Pos.Z = Team[i].Carrier >= 0 ? 85 : 18; }
        else Rot.Pitch = Swing * 5; // the models face +Y, so pitch rolls them side to side
        Bodies[i]->SetWorldLocationAndRotation(Pos, Rot);
        Bodies[i]->SetWorldScale3D(i == Me && bCrouch && !bDown ? FVector(1.05, 1.05, .72) : FVector::OneVector);
        if (M.bMoving && Step && Before * Swing < 0)
            UGameplayStatics::PlaySoundAtLocation(this, Step, M.Pos, FMath::Clamp(M.Speed / 600, .15f, 1.f), FMath::FRandRange(.85f, 1.15f));
    }
    if (!Team.IsValidIndex(Me)) return;
    const auto& Self = Team[Me];
    if (Self.Status != LastStatus) {
        const bool bWorse = Self.Status == int32(ECrewStatus::Wounded) || Self.Status == int32(ECrewStatus::Downed) || Self.Status == int32(ECrewStatus::Captured);
        if (bWorse) { Hurt = 1; if (Scream) UGameplayStatics::PlaySound2D(this, Scream); }
        LastStatus = Self.Status;
    }
    if (Self.PackValue > LastPack && Pick) UGameplayStatics::PlaySound2D(this, Pick);
    LastPack = Self.PackValue;
    int32 Focus = Me;
    if (Gone(Self.Status)) for (int32 i = 0; i < Team.Num(); ++i) if (!Gone(Team[i].Status)) Focus = i;
    const float Shake = Hurt * 9 + Fear * 1.6f;
    Arm->SetWorldLocation(Crew[Focus].Pos + FVector(0, 0, bCrouch ? 70 : 105) + FMath::VRand() * Shake);
    Arm->SetWorldRotation(Look);
}

void AMartStage::ShowGuard(const AHappyMartState& State, float Dt) {
    const auto& V = State.View;
    GuardMove.Tick(V.GuardCell, GetWorld()->GetTimeSeconds(), Dt);
    Guard->SetVisibility(true);
    Guard->SetWorldLocationAndRotation(GuardMove.Pos, FRotator(0, GuardMove.Yaw, 0));
    const bool bChase = V.Alert == int32(EFiscalState::Chase);
    UAnimSequence* Clip = bChase ? Run : Walk;
    if (Clip && Clip != Playing) { Guard->PlayAnimation(Clip, true); Playing = Clip; }
    Guard->SetPlayRate(GuardMove.bMoving ? GuardMove.Speed / (bChase ? 400.f : 200.f) : .3f);
    if (V.Alert != LastAlert) {
        if (bChase && Scream) UGameplayStatics::PlaySoundAtLocation(this, Scream, GuardMove.Pos + FVector(0, 0, 160), 1);
        if (ChaseVoice) { if (bChase) ChaseVoice->FadeIn(.4f); else ChaseVoice->FadeOut(2.5f, 0); }
        LastAlert = V.Alert;
    }
    if (V.Crew.IsValidIndex(Me)) Fear = FMath::FInterpTo(Fear, FMath::Clamp(1 - float(FVector::Dist(GuardMove.Pos, Crew[Me].Pos)) / 900, 0.f, 1.f), Dt, 3);
}

void AMartStage::ShowItems(const AHappyMartState& State) {
    const auto& V = State.View;
    const float T = GetWorld()->GetTimeSeconds();
    while (Items.Num() < V.Loot.Num()) Items.Add(Prop(Food.IsEmpty() ? nullptr : Food[V.Loot[Items.Num()].Id % Food.Num()].Get(), RootComponent));
    for (int32 i = 0; i < V.Loot.Num(); ++i) {
        const auto& L = V.Loot[i];
        const bool bHands = L.bHeavy && L.Owner >= 0 && L.Owner < 4; // small food rides inside the pack
        Items[i]->SetVisibility(!L.bDelivered && (L.Cell >= 0 || bHands));
        Items[i]->SetWorldScale3D(FVector(L.bHeavy ? 3.4 : 2.1));
        if (bHands) Items[i]->SetWorldLocationAndRotation(Crew[L.Owner].Pos + FRotator(0, Crew[L.Owner].Yaw, 0).RotateVector(FVector(0, 38, 42)), FRotator(0, Crew[L.Owner].Yaw, 0));
        else if (L.Cell >= 0) Items[i]->SetWorldLocationAndRotation(At(L.Cell) + FVector(FMath::Cos(i * 2.4f) * 38, FMath::Sin(i * 2.4f) * 38, 6 + 4 * FMath::Sin(T * 2 + i)), FRotator(0, T * 40 + i * 70, 0));
    }
    const auto Show = [&](UStaticMeshComponent* C, int32 Cell) {
        C->SetVisibility(Cell >= 0);
        if (Cell >= 0) C->SetWorldLocationAndRotation(At(Cell) + FVector(30, 30, 8 + 4 * FMath::Sin(T * 2)), FRotator(0, T * 40, 0));
    };
    Show(KitView, V.Medical);
    Show(FuseView, V.Spare);
    DoorView->SetVisibility(V.bDoorClosed);
}

AMartController::AMartController() {
    bAutoManageActiveCameraTarget = false; // the stage carries the camera, there is no pawn
}

void AMartController::BeginPlay() {
    Super::BeginPlay();
    if (!IsLocalController()) return;
    SetInputMode(FInputModeGameOnly());
    for (TActorIterator<AMartStage> It(GetWorld()); It; ++It) Stage = *It;
    if (!Stage) UE_LOG(LogTemp, Error, TEXT("DEU BICHO!: falta um MartStage no mapa. Rode py mapa.py."));
}

// Turns keys into commands. The server validates every one, so nothing here is trusted.
void AMartController::PlayerTick(float Dt) {
    Super::PlayerTick(Dt);
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (!Stage || !State) return;
    if (GetViewTarget() != Stage) SetViewTarget(Stage);
    Stage->Me = Slot;
    float MX = 0, MY = 0;
    GetInputMouseDelta(MX, MY);
    Stage->Look.Yaw += MX * 2.5f;
    Stage->Look.Pitch = FMath::Clamp(Stage->Look.Pitch + MY * 2.5f, -55.f, 25.f);
    const auto& V = State->View;
    if (!V.Crew.IsValidIndex(Slot)) return;
    if (V.Outcome != 0) {
        if (HasAuthority() && WasInputKeyJustPressed(EKeys::R)) RestartLevel();
        return;
    }
    const int32 Cell = V.Crew[Slot].Cell;
    const FRotator Flat(0, Stage->Look.Yaw, 0);
    const auto Queue = [&](EMartAction Action, int32 Target) { Pending = Action; PendingTarget = Target; bPending = true; };
    const auto Mate = [&](auto Wanted) {
        for (int32 i = 0; i < V.Crew.Num(); ++i) if (i != Slot && Wanted(V.Crew[i])) return i;
        return int32(-1);
    };
    if (WasInputKeyJustPressed(EKeys::E)) Queue(EMartAction::Use, -1);
    if (WasInputKeyJustPressed(EKeys::F)) Queue(EMartAction::Aid, Mate([&](const FMartMemberView& M) { return M.Cell == Cell && (Fallen(M.Status) || M.Status == int32(ECrewStatus::Captured)); }));
    if (WasInputKeyJustPressed(EKeys::G)) Queue(EMartAction::Carry, Mate([&](const FMartMemberView& M) { return M.Cell == Cell && Fallen(M.Status); }));
    if (WasInputKeyJustPressed(EKeys::V)) Queue(EMartAction::ReturnAtCounter, Mate([](const FMartMemberView& M) { return M.Status == int32(ECrewStatus::Dead); }));
    if (WasInputKeyJustPressed(EKeys::Q)) Queue(EMartAction::Release, -1);
    if (WasInputKeyJustPressed(EKeys::X)) Queue(EMartAction::SelfAid, -1);
    if (WasInputKeyJustPressed(EKeys::H)) Queue(EMartAction::Help, -1);
    if (WasInputKeyJustPressed(EKeys::B)) Queue(V.bEmergency ? EMartAction::CancelEmergency : EMartAction::Emergency, -1);
    Dock::FFloor Floor;
    if (V.bDoorClosed) Floor.ClosedDoor = FMart::Door;
    if (WasInputKeyJustPressed(EKeys::LeftMouseButton)) {
        const FVector Aim = Flat.Vector();
        int32 Far = -1, Next = Cell;
        for (int32 n = 0; n < 4; ++n) {
            Next = Dock::Neighbor(Next, Dock::Steer(Floor, Next, FMath::Abs(Aim.X) >= FMath::Abs(Aim.Y) ? Aim.X : 0, FMath::Abs(Aim.X) >= FMath::Abs(Aim.Y) ? 0 : Aim.Y));
            if (Next < 0) break;
            Far = Next;
        }
        Queue(EMartAction::Throw, Far);
    }
    Stage->bCrouch = IsInputKeyDown(EKeys::C) || IsInputKeyDown(EKeys::LeftControl);
    const EStealthMove Stance = Stage->bCrouch ? EStealthMove::Crouch : IsInputKeyDown(EKeys::LeftShift) ? EStealthMove::Run : EStealthMove::Walk;
    const double Now = GetWorld()->GetTimeSeconds();
    if (Now < NextSend) return;
    if (bPending) {
        ServerAct(Pending, PendingTarget, uint8(Stance));
        bPending = false;
        NextSend = Now + .07; // above the server's 50 ms gate
        return;
    }
    const FVector Stick = Flat.RotateVector(FVector(
        int32(IsInputKeyDown(EKeys::W)) - int32(IsInputKeyDown(EKeys::S)),
        int32(IsInputKeyDown(EKeys::D)) - int32(IsInputKeyDown(EKeys::A)), 0));
    const int Dir = Dock::Steer(Floor, Cell, Stick.X, Stick.Y);
    if (Dir < 0) return;
    ServerAct(EMartAction(Dir), -1, uint8(Stance));
    NextSend = Now + .07;
}

void AMartHUD::DrawHUD() {
    Super::DrawHUD();
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    const auto* PC = Cast<AMartController>(PlayerOwner);
    if (!Canvas || !State || !PC || !PC->Stage) return;
    const auto& V = State->View;
    const float W = Canvas->ClipX, H = Canvas->ClipY, K = FMath::Max(H / 900, .8f); // stays readable in a small editor viewport
    const auto Text = [&](const FString& S, float X, float Y, FLinearColor C, float Size, bool bCentre) {
        UFont* Font = GEngine->GetLargeFont();
        float TW = 0, TH = 0;
        GetTextSize(S, TW, TH, Font, Size * K);
        if (bCentre) X -= TW / 2;
        DrawText(S, FLinearColor(0, 0, 0, .8f), X + 2 * K, Y + 2 * K, Font, Size * K);
        DrawText(S, C, X, Y, Font, Size * K);
    };
    const FLinearColor White(1, .95f, .85f), Red(1, .12f, .08f), Gold(1, .75f, .2f), Mint(.4f, 1, .7f);
    if (!V.Crew.IsValidIndex(PC->GetSlot())) { Text(TEXT("O turno já vai começar..."), W / 2, H * .5f, White, 1.4f, true); return; }
    const auto& Me = V.Crew[PC->GetSlot()];
    const float Dread = FMath::Max(PC->Stage->Hurt * .55f, PC->Stage->Fear * .16f);
    if (Dread > .01f) DrawRect(FLinearColor(.45f, 0, 0, Dread), 0, 0, W, H);
    if (V.Outcome != 0) {
        static const TCHAR* Ends[] = {TEXT(""), TEXT("FUGA PERFEITA"), TEXT("FUGA PARCIAL"), TEXT("FUGA DE EMERGÊNCIA"), TEXT("O DIA AMANHECEU"), TEXT("DEU BICHO!")};
        DrawRect(FLinearColor(0, 0, 0, .72f), 0, 0, W, H);
        Text(Ends[FMath::Clamp(V.Outcome, 0, 5)], W / 2, H * .36f, V.Outcome > 3 ? Red : Gold, 3.4f, true);
        Text(FString::Printf(TEXT("Pontos: %d"), V.Score), W / 2, H * .53f, White, 1.6f, true);
        if (PC->HasAuthority()) Text(TEXT("R  jogar de novo"), W / 2, H * .62f, White, 1.2f, true);
        return;
    }
    const auto Pointer = [&](int32 Cell, const TCHAR* Name) {
        const FVector To = AMartStage::At(Cell) + FVector(0, 0, 130);
        const FVector P = Project(To);
        const float Metres = FVector::Dist(AMartStage::At(Me.Cell), AMartStage::At(Cell)) / 100;
        if (P.Z > 0) Text(FString::Printf(TEXT("%s  %.0f m"), Name, Metres), FMath::Clamp(float(P.X), W * .08f, W * .92f), FMath::Clamp(float(P.Y), H * .16f, H * .8f), Gold, 1, true);
    };
    FString Goal;
    if (!V.bPowered && !(V.bEmergency && V.bEvidence)) { Goal = TEXT("Sem energia: religue o GERADOR"); Pointer(FMart::Switch, TEXT("GERADOR")); }
    else if (!V.bEvidence) { Goal = TEXT("Copie a fita na SEGURANÇA"); Pointer(FMart::Security, TEXT("SEGURANÇA")); }
    else if (V.Delivered < V.Required) {
        Goal = Me.PackValue > 0 ? TEXT("Leve a comida para a DOCA 07") : TEXT("Roube comida pela loja");
        if (Me.PackValue > 0) Pointer(FMart::Exit, TEXT("DOCA 07"));
    } else { Goal = TEXT("Todo mundo na DOCA 07 até a porta abrir"); Pointer(FMart::Exit, TEXT("DOCA 07")); }
    Text(Goal, W / 2, H * .04f, White, 1.35f, true);
    Text(FString::Printf(TEXT("Comida %d/%d   Mochila %d"), V.Delivered, V.Required, Me.PackValue), W / 2, H * .085f, Gold, 1.05f, true);
    if (V.Hold > 0) Text(FString::Printf(TEXT("SEGURA! %.1f s"), V.Hold), W / 2, H * .3f, Mint, 2, true);
    static const TCHAR* Moods[] = {TEXT(""), TEXT("ele ouviu alguma coisa..."), TEXT("CORRE!"), TEXT("ele está te procurando")};
    if (V.Alert > 0 && V.Alert < 4) Text(Moods[V.Alert], W / 2, H * .135f, Red, V.Alert == 2 ? 2.2f : 1.2f, true);
    static const TCHAR* Names[] = {TEXT("Inteiro"), TEXT("Ferido"), TEXT("Caído"), TEXT("Sangrando"), TEXT("Carregado"), TEXT("Preso"), TEXT("Levantando"), TEXT("Morto"), TEXT("Tonto"), TEXT("Fugiu")};
    for (int32 i = 0; i < V.Crew.Num(); ++i) {
        const auto& M = V.Crew[i];
        FString Line = FString::Printf(TEXT("Guaxinim %d%s: %s"), i + 1, i == PC->GetSlot() ? TEXT(" (você)") : TEXT(""), Names[FMath::Clamp(M.Status, 0, 9)]);
        if (M.SecondsLeft > 0) Line += FString::Printf(TEXT("  %.0f s"), M.SecondsLeft);
        Text(Line, W * .025f, H * (.8f - .035f * (V.Crew.Num() - 1 - i)), M.Status == 0 ? White : Red, .95f, false);
    }
    DrawRect(FLinearColor(0, 0, 0, .55f), W * .025f, H * .85f, 220 * K, 12 * K);
    DrawRect(Me.Stamina < 30 ? Red : Mint, W * .025f, H * .85f, 2.2f * K * Me.Stamina, 12 * K);
    FString Hint;
    if (Fallen(Me.Status)) Hint = Me.bKit ? TEXT("X  usar o kit") : TEXT("H  pedir ajuda");
    else if (Me.Status == int32(ECrewStatus::Captured)) Hint = Me.bPick ? TEXT("X  abrir a jaula") : TEXT("H  pedir ajuda");
    else if (Me.Cell == FMart::Exit && Me.PackValue > 0) Hint = TEXT("E  entregar a comida");
    else if (Me.Cell == FMart::Exit && V.bEvidence && V.Delivered >= V.Required && !V.bPowered) Hint = TEXT("B  fuga de emergência (metade dos pontos)");
    else if (Me.Cell == FMart::Switch) Hint = V.bPowered ? TEXT("E  desligar a energia") : TEXT("E  religar a energia");
    else if (Me.Cell == V.Medical && !Me.bKit) Hint = TEXT("E  pegar o kit");
    else if (Me.Cell == V.Spare && !V.bFuse) Hint = TEXT("E  pegar o fusível");
    else if (Me.Cell == FMart::Security && !V.bEvidence) Hint = TEXT("E  copiar a fita");
    else if (Me.bHidden) Hint = TEXT("escondido");
    else for (const auto& L : V.Loot) if (L.Cell == Me.Cell && !L.bDelivered) Hint = L.bHeavy ? TEXT("E  pegar (pesado)") : TEXT("E  pegar");
    for (int32 i = 0; i < V.Crew.Num(); ++i) if (i != PC->GetSlot() && V.Crew[i].Cell == Me.Cell && Fallen(V.Crew[i].Status)) Hint = TEXT("F  levantar     G  carregar");
    if (!Hint.IsEmpty()) Text(Hint, W / 2, H * .72f, Mint, 1.5f, true);
    Text(TEXT("WASD andar   Shift correr   C agachar   E usar   Clique arremessar   Q largar"), W / 2, H * .95f, FLinearColor(1, 1, 1, .5f), .8f, true);
}

AMartGameMode::AMartGameMode() {
    GameStateClass = AHappyMartState::StaticClass();
    PlayerControllerClass = AMartController::StaticClass();
    HUDClass = AMartHUD::StaticClass();
    DefaultPawnClass = nullptr;
}

void AMartGameMode::PostLogin(APlayerController* Player) {
    Super::PostLogin(Player);
    auto* State = GetGameState<AHappyMartState>();
    if (State && State->View.Crew.Num()) { State->Rejoin(Cast<AMartController>(Player)); return; }
    GetWorldTimerManager().SetTimer(Opening, this, &AMartGameMode::OpenShift, 1.5f, false); // each arrival restarts the wait
}

void AMartGameMode::Logout(AController* Exiting) {
    if (auto* State = GetGameState<AHappyMartState>()) State->Leave(Cast<AMartController>(Exiting));
    Super::Logout(Exiting);
}

void AMartGameMode::OpenShift() {
    TArray<AMartController*> Players;
    for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
        if (auto* PC = Cast<AMartController>(It->Get()); PC && Players.Num() < 4) Players.Add(PC);
    const int32 Seed = FMath::Rand();
    const bool bOpen = GetGameState<AHappyMartState>()->BeginShift(Players, Seed);
    UE_LOG(LogTemp, Display, TEXT("DEU BICHO!: turno %s, %d jogador(es), semente %d"), bOpen ? TEXT("aberto") : TEXT("recusado"), Players.Num(), Seed);
}
