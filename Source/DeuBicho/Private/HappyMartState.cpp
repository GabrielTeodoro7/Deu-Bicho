#include "HappyMartState.h"
#include "Engine/World.h"
#include "MartPlay.h"
#include "MartRaccoon.h"
#include "GameFramework/PlayerState.h"
#include "Kismet/GameplayStatics.h"
#include "Rules/Burrow.h"
#include "Net/UnrealNetwork.h"

AHappyMartState::AHappyMartState() {
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickInterval=.05f;
    bReplicates=true;
    SetNetUpdateFrequency(20);
}

void AHappyMartState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AHappyMartState,View);
}

void AMartController::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME_CONDITION(AMartController,Slot,COND_OwnerOnly);
}

bool AHappyMartState::BeginShift(const TArray<AMartController*>& Players,int32 Seed) {
    if (!HasAuthority() || Slots.Num() || Players.Num()<1 || Players.Num()>4) return false;
    TArray<FUniqueNetIdRepl> Incoming;
    for (int32 i=0;i<Players.Num();i++) {
        AMartController* PC=Players[i];
        if (!IsValid(PC) || PC->GetWorld()!=GetWorld() || Players.Find(PC)!=i) return false;
        const APlayerState* PS=PC->GetPlayerState<APlayerState>();
        if (!PS) return false;
        const FUniqueNetIdRepl Id=PS->GetUniqueId();
        if (Id.IsValid() && Incoming.Contains(Id)) return false;
        Incoming.Add(Id);
    }
    Ids=MoveTemp(Incoming);
    for (auto* PC:Players) PC->Slot=Slots.Emplace(PC);
    Save=Cast<UMartSave>(UGameplayStatics::LoadGameFromSlot(TEXT("Toca"),0));
    if (!Save) Save=NewObject<UMartSave>(this);
    Save->Night=FMath::Clamp(Save->Night,1,999); // the file sits on a player's disk
    Save->Pantry=FMath::Clamp(Save->Pantry,0,deubicho::Burrow::Shelf);
    View.Night=Save->Night;
    View.Pantry=Save->Pantry;
    View.Best=Save->Best;
    Mission.Start(static_cast<unsigned>(Seed),Players.Num(),{},Save->Night);
    for (int32 i=0;i<Slots.Num();++i) Drive(i);
    Publish();
    return Mission.State().Running();
}

void AHappyMartState::Leave(AMartController* Player) {
    if (!HasAuthority() || !Player) return;
    for (int32 i=0;i<Slots.Num();++i) if (Slots[i].Get()==Player) {
        Slots[i].Reset();
        Mission.Connect(i,false);
        Publish();
        return;
    }
}

bool AHappyMartState::Rejoin(AMartController* Player) {
    if (!HasAuthority() || !IsValid(Player) || Player->GetWorld()!=GetWorld()) return false;
    const APlayerState* PS=Player->GetPlayerState<APlayerState>();
    if (!PS || !PS->GetUniqueId().IsValid()) return false;
    const int32 Index=Ids.Find(PS->GetUniqueId());
    if (Index==INDEX_NONE || Slots[Index].IsValid() || !Mission.Connect(Index,true)) return false;
    Slots[Index]=Player;
    Player->Slot=Index;
    Drive(Index);
    Publish();
    return true;
}

void AMartController::ServerAct_Implementation(EMartAction Action,int32 Target,uint8 Stance) {
    const double Now=GetWorld()->GetTimeSeconds();
    if (Now<NextInputTime) return;
    NextInputTime=Now+.05;
    if (auto* GS=GetWorld()->GetGameState<AHappyMartState>()) GS->Apply(this,Action,Target,Stance);
}

void AHappyMartState::Apply(AMartController* Sender,EMartAction Action,int32 Target,uint8 Stance) {
    if (!HasAuthority() || !IsValid(Sender) || Action>EMartAction::Throw || Stance>2) return;
    using Cmd=deubicho::HappyMart::Command;
    static_assert(uint8(EMartAction::Throw)==uint8(Cmd::Throw));
    for (int32 i=0;i<Slots.Num();++i) if (Slots[i].Get()==Sender) {
        const auto& Me=Mission.State().Crew[i];
        const int32 Before=Mission.State().Bags[i].Carried;
        if (Action==EMartAction::Throw) {
            if (auto* R=Sender->GetPawn<AMartRaccoon>(); R && Mission.Toss(i)) R->Throw();
            return;
        }
        if (Mission.Do(i,static_cast<Cmd>(Action),Target,static_cast<EStealthMove>(Stance))) {
            if (auto* R=Sender->GetPawn<AMartRaccoon>(); R && Action==EMartAction::Use) {
                const int32 Side=Dock::FFloor{}.Shelf(Me.cell);
                const bool bShelf=Mission.State().Bags[i].Carried>Before && Side>=0;
                if (bShelf) R->SetActorRotation(FVector(Dock::DX[Side],Dock::DY[Side],0).Rotation());
                R->ShowOnce(bShelf ? 2 : 0);
            }
            Publish();
        }
        return;
    }
}

void AHappyMartState::Tick(float DeltaSeconds) {
    Super::Tick(DeltaSeconds);
    if (!HasAuthority() || !Mission.State().Running()) return;
    for (int32 i=0;i<Slots.Num();++i)
        if (!Slots[i].IsValid() && Mission.State().Crew[i].online) Mission.Connect(i,false);
    for (int32 i=0;i<Slots.Num();++i) Drive(i);
    Mission.Tick(DeltaSeconds);
    if (!Mission.State().Running()) Settle();
    Publish();
}

// Runs once, when the shift ends.
void AHappyMartState::Settle() {
    const auto& G=Mission.State();
    deubicho::Burrow D;
    D.night=Save->Night;
    D.pantry=Save->Pantry;
    D.best=Save->Best;
    View.bHungry=!D.Settle(G.TotalDelivered(),G.Round.LootTarget,G.Round.Result==EHeistResult::Won);
    Save->Night=D.night;
    Save->Pantry=D.pantry;
    Save->Best=D.best;
    View.Pantry=D.pantry; // View.Night stays on the night just played
    View.Best=D.best;
    if (!UGameplayStatics::SaveGameToSlot(Save,TEXT("Toca"),0)) UE_LOG(LogTemp,Error,TEXT("DEU BICHO!: nao consegui salvar a toca"));
}

// The pawn moves the crew member while it can walk. Otherwise the rules move the pawn.
void AHappyMartState::Drive(int32 Index) {
    auto* R=Slots[Index].IsValid() ? Slots[Index]->GetPawn<AMartRaccoon>() : nullptr;
    if (!R) return;
    R->Slot=Index;
    const auto& M=Mission.State().Crew[Index];
    const bool bGone=M.state==ECrewStatus::Dead || M.state==ECrewStatus::Extracted;
    if (R->IsHidden()!=bGone) R->SetActorHiddenInGame(bGone);
    const auto P=Mission.Stands(Index);
    const FVector Home=AMartStage::World(P.x,P.y)+FVector(0,0,R->GetDefaultHalfHeight()+2);
    const bool bCarried=M.state==ECrewStatus::Carried;
    if (Mission.Cargo()==Index) { // the Fiscal's body moves this one, see AMartRaccoon::Tick
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->DisableMovement(); }
        return;
    }
    Mission.Lamp(Index,R->bLamp);
    if (int32(M.state)!=R->Felt) {
        R->Felt=int32(M.state);
        if (M.state==ECrewStatus::Wounded || M.state==ECrewStatus::Downed) R->Struck(AMartStage::World(Mission.Body().x,Mission.Body().y));
    }
    if (Mission.Locker(Index)>=0) {
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->StopMovementImmediately(); R->GetCharacterMovement()->DisableMovement(); }
        if (FVector::DistSquared2D(R->GetActorLocation(),Home)>1) R->SetActorLocation(Home);
        return;
    }
    if (!M.Standing() && !M.Fallen()) {
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->DisableMovement(); }
        if (bCarried) R->SetActorLocation(Home+FVector(0,0,52));
        else if (FVector::DistSquared2D(R->GetActorLocation(),Home)>FMath::Square(120)) R->TeleportTo(Home,R->GetActorRotation(),false,true);
        return;
    }
    if (!R->bDriven) {
        R->bDriven=true;
        if (FVector::DistSquared(R->GetActorLocation(),Home)>FMath::Square(60)) R->TeleportTo(Home,R->GetActorRotation(),false,true);
        R->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    }
    const FVector At=R->GetActorLocation()-AMartStage::World(0,0);
    const bool bRide=R->Cart && R->bRiding;
    const float Speed=bRide ? 0 : R->GetVelocity().Size2D(); // riding costs no breath, the cart makes its own noise
    Mission.Place(Index,At.X,At.Y,R->IsCrouched() ? EStealthMove::Crouch : R->IsRunning() ? EStealthMove::Run : EStealthMove::Walk,Speed>10);
}

void AHappyMartState::Clatter(const FVector& Where) {
    const FVector P=Where-AMartStage::World(0,0);
    if (HasAuthority()) Mission.Clatter(P.X,P.Y);
}
void AHappyMartState::Spill(const FVector& Where) {
    const FVector P=Where-AMartStage::World(0,0);
    if (HasAuthority()) Mission.Spill(P.X,P.Y);
}
void AHappyMartState::Trip() { if (HasAuthority()) Mission.Trip(); }

void AHappyMartState::Publish() {
    const auto& G=Mission.State();
    View.Crew.Reset();
    for (int i=0;i<G.Humans;++i) {
        const auto& M=G.Crew[i];
        auto& V=View.Crew.AddDefaulted_GetRef();
        V.Cell=M.cell;
        V.Status=int32(M.state);
        V.PackValue=G.Bags[i].Carried;
        V.Carrier=M.carrier;
        V.Helper=M.helper;
        V.Ping=M.pingLife>0 ? int32(M.ping) : -1;
        V.SecondsLeft=float(FMath::Max(0.,M.expiry));
        V.AidSeconds=float(M.progress);
        V.Stamina=float(M.stamina.energy());
        V.bConnected=M.online;
        V.bKit=M.kit;
        V.bPick=M.pick;
        V.bHidden=Mission.Hidden(i);
        V.bWinded=Mission.Winded(i);
        V.bStale=Mission.Stale(i);
        V.Locker=Mission.Locker(i);
        V.bFound=Mission.Found(i);
        V.Tosses=Mission.Tosses(i);
    }
    View.Loot.Reset();
    for (int i=0;i<G.Loot.Count;++i) {
        const auto& Item=G.Loot.Items[i];
        auto& V=View.Loot.AddDefaulted_GetRef();
        V.Id=Item.Id;
        V.Cell=Item.Cell;
        V.Owner=Item.Owner;
        V.Value=Item.Value;
        V.bHeavy=Item.bHeavy;
        V.bDelivered=Item.State==ELootState::Delivered;
    }
    View.GuardCell=Mission.Guard();
    View.GuardAt=FVector2D(Mission.Body().x,Mission.Body().y);
    View.GuardYaw=float(FMath::RadiansToDegrees(Mission.Heading()));
    View.GuardAct=uint8(Mission.Act());
    const auto& B=Mission.Blind();
    View.ButcherAt=FVector2D(B.body.x,B.body.y);
    View.ButcherYaw=float(FMath::RadiansToDegrees(B.heading));
    View.ButcherAct=uint8(B.act);
    View.Hour=float(Mission.Hour());
    View.Call=uint8(Mission.Call());
    View.CallCell=Mission.CallCell();
    View.Wriggle=float(Mission.Wriggle());
    View.Alert=int32(Mission.Alert());
    View.Delivered=G.TotalDelivered();
    View.Required=G.Round.LootTarget;
    View.Score=G.Score;
    View.Outcome=int32(G.Outcome);
    View.Cage=Mission.Cage();
    View.Medical=Mission.Medical();
    View.Spare=Mission.Spare();
    View.Hold=float(G.Progress());
    View.bEvidence=G.Evidence;
    View.bDoorClosed=Mission.DoorClosed();
    View.bEmergency=G.Emergency;
    View.bPowered=G.Power.powered(deubicho::PowerGrid::Circuit::Lights);
    View.bCameras=G.Power.powered(deubicho::PowerGrid::Circuit::Cameras);
    View.bFuse=G.Fuse;
}
