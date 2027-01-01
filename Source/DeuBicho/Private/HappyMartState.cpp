#include "HappyMartState.h"
#include "Engine/World.h"
#include "MartPlay.h"
#include "MartRaccoon.h"
#include "MartYard.h"
#include "Rules/Script.h"
#include "Components/BoxComponent.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerState.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"
#include "TimerManager.h"

static deubicho::Point Rule(const FVector& Feet) { const FVector2D P=AMartStage::Rules(Feet); return {P.X,P.Y}; }

// ---------------------------------------------------------------- the family's book
static_assert(sizeof(deubicho::Campaign)%sizeof(int32)==0 && std::is_trivially_copyable_v<deubicho::Campaign>);
deubicho::Campaign UMartSave::Open(const TArray<int32>& Pages) {
    deubicho::Campaign C;
    if (Pages.Num()*sizeof(int32)!=sizeof(C)) return C;
    FMemory::Memcpy(&C,Pages.GetData(),sizeof(C));
    return C.Sane(); // the file sits on a player's disk
}
TArray<int32> UMartSave::Close(const deubicho::Campaign& C) {
    return TArray<int32>(reinterpret_cast<const int32*>(&C),sizeof(C)/sizeof(int32));
}
int32 UMartSave::Count(const deubicho::Campaign& C) {
    int32 N=C.night;
    for (int32 i=1;i<C.chapter;++i) N+=deubicho::Campaign::Nights(i);
    return N;
}
deubicho::Campaign UMartSave::Skip(int32 Nights) {
    deubicho::Campaign C;
    for (int32 i=1;i<Nights && !C.Finale();++i) { C.Night(12,10,true,false); C.Split(0); }
    return C;
}
UMartSave* UMartSave::Load(UObject* Owner) {
    auto* S=Cast<UMartSave>(UGameplayStatics::LoadGameFromSlot(TEXT("Toca"),0));
    if (!S) S=NewObject<UMartSave>(Owner);
    if (S->Book.IsEmpty()) S->Book=Close(Skip(FMath::Clamp(S->Night,1,3)));
    return S;
}
void UMartSave::Keep() {
    if (!UGameplayStatics::SaveGameToSlot(this,TEXT("Toca"),0)) UE_LOG(LogTemp,Error,TEXT("DEU BICHO!: nao consegui salvar a toca"));
}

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

void AMartController::ServerHero_Implementation(int32 Who) {
    Hero=FMath::Clamp(Who,0,3);
    if (auto* R=GetPawn<AMartRaccoon>(); R && R->Sit) if (auto* Yard=AMartYard::Find(GetWorld())) Yard->Ask(R,uint8(AMartYard::Dress+Hero)); // he was dressed before this arrived
}
bool AHappyMartState::BeginShift(const TArray<AMartController*>& Players,int32 Seed,int32 Buddies,int32 Hardness) {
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
    for (auto* PC:Players) { PC->Slot=Slots.Emplace(PC); PC->Relayed=0; }
    Save=UMartSave::Load(this);
    View.Book=Save->Book;
    View.Night=UMartSave::Count(UMartSave::Open(Save->Book));
    const int32 Total=Players.Num()+FMath::Clamp(Buddies,0,4-Players.Num());
    deubicho::Tuning How4;
    How4.lobby=true; // the night waits for them in the car park
    How4.opener=Opener; // the first two minutes only the virus frightens them, no monster about
    How4.lineup=true; // every monster every night, coming the way the mode says (Gabriel, 29/12)
    How4.dawn=28.6; // the front door stays shut until 04:36, so every escape takes 12 to 15 minutes (Gabriel's choice, 29/12)
    Mission.Start(static_cast<unsigned>(Seed),Total,How4,View.Night,deubicho::EMode(Hardness));
    View.Hardness=int32(Mission.Mode());
    View.Scars=Save->Scars;
    Tonight={};
    Ledger={};
    for (auto& P:Trail) P=FVector::ZeroVector;
    View.Report.Reset();
    View.Feats=0;
    for (const auto& S:UMartSave::Recall(Save->Scars).scars) if (S.kind==int(deubicho::EScar::Hideout)) Mission.Learn(deubicho::Walker::CellAt({double(S.x),double(S.y)}));
    // Everybody is one of the four, and there are never two of the same. First come, first served.
    TArray<int32> Free={0,1,2,3};
    for (int32 i=0;i<4;++i) {
        const int32 Want=Players.IsValidIndex(i) ? Players[i]->Hero : -1;
        Roles[i]=Free.Contains(Want) ? Want : Free[0];
        Free.Remove(Roles[i]);
        Mission.Cast(i,Roles[i]);
    }
    for (int32 i=Players.Num();i<Total;++i) {
        const int32 Kind=deubicho::Heroes[Roles[i]];
        Minds[i].Start(i,static_cast<EBuddyKind>(Kind),static_cast<unsigned>(Seed));
        const auto P=Mission.Stands(i);
        FActorSpawnParameters How;
        How.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        Bots[i]=GetWorld()->SpawnActor<AMartRaccoon>(AMartStage::World(P.x,P.y)+FVector(0,0,50),FRotator::ZeroRotator,How);
        if (Bots[i].IsValid()) Bots[i]->Enlist(Kind);
    }
    for (int32 i=0;i<Total;++i) Drive(i);
    WaitAge=0;
    Talk={};
    Talk.seed=unsigned(Seed)|1u;
    Quips={};
    Publish();
    return Mission.State().Running();
}

void AHappyMartState::Leave(AMartController* Player) {
    if (!HasAuthority() || !Player) return;
    for (int32 i=0;i<Slots.Num();++i) if (Slots[i].Get()==Player) {
        Slots[i].Reset();
        if (!Mission.Begun() && Mission.State().Crew[i].online && !Bots[i].IsValid()) { // dropped in the car park: a computer raccoon stands in until they are back (Gabriel, 26/12)
            const int32 Kind=deubicho::Heroes[Roles[i]];
            Minds[i].Start(i,static_cast<EBuddyKind>(Kind),Talk.seed+unsigned(i));
            const auto P=Mission.Stands(i);
            FActorSpawnParameters How;
            How.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
            Bots[i]=GetWorld()->SpawnActor<AMartRaccoon>(AMartStage::World(P.x,P.y)+FVector(0,0,50),FRotator::ZeroRotator,How);
            if (Bots[i].IsValid()) { Bots[i]->Enlist(Kind); Publish(); return; }
        }
        Mission.Connect(i,false);
        Publish();
        return;
    }
}

bool AHappyMartState::Rejoin(AMartController* Player) {
    if (!HasAuthority() || !IsValid(Player) || Player->GetWorld()!=GetWorld()) return false;
    const APlayerState* PS=Player->GetPlayerState<APlayerState>();
    if (!PS) return false;
    const FUniqueNetIdRepl Id=PS->GetUniqueId();
    int32 Index=Id.IsValid() ? Ids.Find(Id) : INDEX_NONE;
    if (auto* Old=Index!=INDEX_NONE ? Slots[Index].Get() : nullptr) { // the same person, back before the old line was given up for dead
        if (Old==Player) return false;
        Leave(Old);
        Old->Slot=-1;
        if (APawn* Left=Old->GetPawn()) Left->Destroy();
    }
    if (Index==INDEX_NONE) Index=Slots.IndexOfByPredicate([](const TWeakObjectPtr<AMartController>& P) { return !P.IsValid(); }); // somebody's empty place before a computer's
    if (Slots.IsValidIndex(Index) && Bots[Index].IsValid()) { // back from the car park: the stand-in hands the raccoon over
        Bots[Index]->Destroy();
        Bots[Index]=nullptr;
        Ids[Index]=Id;
    } else if (const int32 Seat=Slots.Num(); Index==INDEX_NONE && Seat<Mission.State().Humans && Bots[Seat].IsValid()) { // a friend arrives late: the computer hands over its raccoon
        Bots[Seat]->Destroy();
        Bots[Seat]=nullptr;
        Index=Slots.Emplace();
        Ids.Add(Id);
    } else {
        if (Index==INDEX_NONE || !Mission.Connect(Index,true)) return false;
        Ids[Index]=Id;
    }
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
        if (const auto* R=Sender->GetPawn<AMartRaccoon>(); (!Mission.Begun() || (R && R->Climbing())) && Action!=EMartAction::Help) return; // outside there is nothing to take; on a ladder both paws are busy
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

void AMartController::ServerDeed_Implementation(EMartDeed What,int32 Target) {
    if (auto* GS=GetWorld()->GetGameState<AHappyMartState>()) GS->Deed(this,What,Target);
}
// The client asks, and only that: who, where and when are worked out here.
void AHappyMartState::Deed(AMartController* Sender,EMartDeed What,int32 Target) {
    if (!HasAuthority() || !IsValid(Sender) || What>=EMartDeed::Count || !Mission.State().Running() || !Mission.Begun()) return;
    const int32 i=Sender->Slot;
    const auto& G=Mission.State();
    if (!Slots.IsValidIndex(i) || Slots[i].Get()!=Sender || !G.Valid(i)) return;
    if (What==EMartDeed::Trick) { if (Mission.Do(i,deubicho::HappyMart::Command::Trick,Target)) Publish(); return; } // from inside the cage: the rules check the rest
    if (!G.Crew[i].Standing()) return;
    const double Now=GetWorld()->GetTimeSeconds();
    if (What==EMartDeed::Tug) {
        const auto* Mine=Hero(i);
        const auto* Friend=Hero(Target);
        if (!Mine || !Friend || Target==i || Target!=Mission.Cargo() || TowAge>Grace || Now<NextTug[i] || AMartStage::Apart(Mine->GetActorLocation(),Friend->GetActorLocation())>Arm) return;
        NextTug[i]=Now+.25;
        using Cmd=deubicho::HappyMart::Command;
        for (int32 n=0;n<2 && Mission.Cargo()==Target;++n) if (!Mission.Do(Target,Cmd::Self)) TowAge=Grace+1; // each pull is worth two kicks. He only slips off that chain once a night
        if (Now>Loud[i]) { Loud[i]=Now+1; const auto P=Mission.Stands(i); Mission.Clatter(P.x,P.y); } // it costs: the whole aisle hears the tug of war
        Publish();
    }
}

void AHappyMartState::Tick(float DeltaSeconds) {
    Super::Tick(DeltaSeconds);
    if (!HasAuthority() || !Mission.State().Running()) return;
    for (int32 i=0;i<Slots.Num();++i)
        if (!Slots[i].IsValid() && !Bots[i].IsValid() && Mission.State().Crew[i].online) Mission.Connect(i,false);
    if (Parading>0) { // the rehearsal of Bicho
        Parading-=DeltaSeconds; // while it lasts Publish leaves the others out
        if (View.Beasts.Num()) View.Beasts[0].Act=Parading>0 ? uint8(FMath::Clamp(1+int32((20-Parading)/4),1,5)) : 0;
    }
    if (!Mission.Begun()) {
        Gather(DeltaSeconds);
        Mission.Tick(DeltaSeconds);
        Publish();
        return;
    }
    Glance();
    Haunt(DeltaSeconds);
    for (int32 i=0;i<Mission.State().Humans;++i) {
        if (Bots[i].IsValid() || (bPilot && i==0)) Lead(i);
        Drive(i);
    }
    for (int32 i=0;i<Mission.State().Humans;++i) {
        const FVector Now=Hero(i) ? Hero(i)->GetActorLocation() : FVector::ZeroVector;
        if (Mission.State().Crew[i].Standing() && !Trail[i].IsZero()) Ledger.Walk(i,FVector::Dist2D(Now,Trail[i]));
        Trail[i]=Now;
    }
    Mission.Tick(DeltaSeconds);
    if (const auto& N=Mission.Night(); Mission.Age()<Opener && N.phase==deubicho::EPhase::Omen && N.event!=deubicho::EEvent::Virus) Mission.Summon(deubicho::EEvent::Virus); // the director may start at 70 s, and one of its surprises lets a monster in
    TowAge=Mission.Cargo()==Towed ? TowAge+DeltaSeconds : 0;
    Towed=Mission.Cargo();
    Shadow(DeltaSeconds);
    Banter(DeltaSeconds);
    int32 Chased=-1;
    if (Mission.Alert()==EFiscalState::Chase) for (int32 i=0;i<Mission.State().Humans;++i) if (Mission.State().Crew[i].Standing()
        && (Chased<0 || deubicho::Walker::Gap(Mission.Stands(i),Mission.Body())<deubicho::Walker::Gap(Mission.Stands(Chased),Mission.Body()))) Chased=i;
    Ledger.Watch(Mission.State(),Chased,DeltaSeconds);
#if !UE_BUILD_SHIPPING
    if ((NextNote-=DeltaSeconds)<0) { NextNote=3; Note(); }
#endif
    if (!Mission.State().Running()) Settle();
    Publish();
}

// Outside. They walk about, chat and dance; the machine's ones wander until somebody goes to the door, and then the rules lead them.
void AHappyMartState::Gather(float Dt) {
    using EGate=deubicho::HappyMart::EGate;
    WaitAge+=Dt;
    const Dock::FFloor Floor;
    uint32 Cast4=0;
    bool bCalled=bPilot || Mission.Gate()!=EGate::Gather;
    for (int32 i=0;i<Mission.State().Humans;++i) {
        Drive(i);
        if (!Mission.State().Crew[i].online) continue;
        Cast4|=1u<<Roles[i];
        bCalled|=!Bots[i].IsValid() && Mission.AtDoor(i);
    }
    for (int32 i=0;i<Mission.State().Humans;++i) if (Bots[i].IsValid() || (bPilot && i==0)) if (auto* R=Hero(i)) {
        if (bCalled) { Whither[i]=-1; Lead(i); continue; }
        const int32 Here=AMartStage::CellOf(R->Feet());
        if (WaitAge>Restless[i]) {
            Restless[i]=WaitAge+FMath::FRandRange(6.f,13.f);
            if (FMath::FRand()<.4f) { R->ShowPose(AMartYard::GestureClip(FMath::RandRange(0,AMartYard::Gestures-1))); Whither[i]=-1; }
            else Whither[i]=Dock::At(0,FMath::RandRange(20,42),FMath::RandRange(Dock::Front,42));
        }
        const int32 Next=Whither[i]>=0 ? Floor.Route(Whither[i]).Step(Here) : -1;
        R->Go(Next<0 || !Dock::Outside(Next) ? R->Feet() : AMartStage::At(Next)); // never through the shut door
    }
    Talk.Age(Dt);
    if (const int32 Said=Talk.Tick(Dt,Cast4,Mission.Counting() ? deubicho::ETopic::Ready : deubicho::ETopic::Any); Said>=0) Chat(uint8(Said));
}
// Small troubles between them, said out loud. Only the machine's ones talk: people have their own mouths.
void AHappyMartState::Banter(float Dt) {
    using deubicho::ETopic;
    using W=deubicho::Walker;
    const auto& G=Mission.State();
    bool bDanger=Mission.Alert()==EFiscalState::Chase || Mission.Alert()==EFiscalState::Search || Mission.Cargo()>=0 || Mission.Blind().act==EButcherAct::Go;
    for (int32 k=0;k<deubicho::Beasts;++k) bDanger|=Mission.Of(k).Here() && Mission.Of(k).Hunting();
    ETopic What=ETopic::Any;
    int32 Speaker=-1, Partner=-1;
    if (!bDanger && Quips.wait<=0) for (int32 i=0;i<G.Humans;++i) for (int32 k=0;k<G.Humans;++k) {
        if (k==i || !Bots[i].IsValid() || !G.Crew[i].Standing() || Mission.Locker(i)>=0 || !G.Crew[k].online) continue;
        const double Gap=W::Gap(Mission.Stands(i),Mission.Stands(k));
        const int32 Goal=Minds[i].Task()==EBuddyTask::Loot ? Minds[i].Goal() : -1;
        ETopic Now=ETopic::Any; // in the order of ETopic: the later the better
        if (G.Caged(k) && G.Crew[k].helper==i && Dock::Manhattan(Mission.Guard(),G.Crew[k].cell)<=14) Now=ETopic::Bars;
        else if (Mission.Alert()!=EFiscalState::Patrol) continue;
        else if (Goal>=0 && G.Crew[k].Standing() && Dock::Manhattan(G.Crew[i].cell,Goal)<=2 && Dock::Manhattan(G.Crew[k].cell,Goal)<=1) Now=ETopic::Both;
        else if (Mission.Locker(k)>=0 && Gap<260) Now=ETopic::Packed;
        else if (Bots[k].IsValid() && G.Crew[k].Standing() && Gap<500) Now=ETopic::Hush;
        if (Now>What) { What=Now; Speaker=i; Partner=k; }
    }
    const uint32 First=Speaker>=0 ? 1u<<Roles[Speaker] : 0;
    const int32 Said=Quips.Step(Dt,bDanger,First,First|(Partner>=0 && Bots[Partner].IsValid() ? 1u<<Roles[Partner] : 0),What,Talk);
    if (Said<0) return;
    Chat(uint8(Said));
    if (What==ETopic::Packed) Bots[Speaker]->ShowOnce(0); // tries the door
    if (What!=ETopic::Hush) return;
    FTimerHandle Later; // and there goes the can. It is a real one: whoever has ears hears it
    const TWeakObjectPtr<AMartRaccoon> Who=Bots[Speaker];
    GetWorldTimerManager().SetTimer(Later,FTimerDelegate::CreateWeakLambda(this,[this,Who] {
        if (Who.IsValid()) AMartProp::Spawn(GetWorld(),FMath::RandRange(0,15),FTransform(Who->GetActorLocation()+Who->GetActorForwardVector()*48+FVector(0,0,55)),Who->GetActorForwardVector()*70);
    }),1.2f,false);
}
void AHappyMartState::Chat_Implementation(uint8 Which) {
    if (const auto* PC=Cast<AMartController>(GetWorld()->GetFirstPlayerController()); PC && PC->Movie) return; // he is still at the pictures
    AMartYard::Converse(this,Which);
}
void AMartController::ServerGesture_Implementation(uint8 Which) {
    const auto* GS=GetWorld()->GetGameState<AHappyMartState>();
    if (auto* R=GetPawn<AMartRaccoon>(); R && GS && GS->View.bWaiting && Which<AMartYard::Gestures) R->ShowPose(AMartYard::GestureClip(Which));
}

// The impostor. It wears one of them, comes to the others, stops a little too far away and does not blink. A torch held on it, or a hand, is enough.
void AHappyMartState::Shadow(float Dt) {
    const auto& N=Mission.Night();
    if (N.Flash()) ++View.Flashes;
    if (!N.On(deubicho::EEvent::Impostor)) { View.DoubleAt=FVector::ZeroVector; Lit=0; return; }
    const auto& G=Mission.State();
    if (!G.Valid(N.target) || G.Crew[N.target].state==ECrewStatus::Captured) { Mission.Unmask(); return; } // everybody knows where the real one is
    Dock::FFloor Floor;
    if (Mission.DoorClosed()) Floor.ClosedDoor=deubicho::HappyMart::Door;
    if (View.DoubleAt.IsZero()) { // from the far end of the store
        int32 Best=-1; double Far=0;
        for (int32 c=0;c<Dock::Count;++c) if (Floor.Tile(c)=='.' && !Dock::FFloor::Den(c)) {
            double Near=1e9;
            for (int32 i=0;i<G.Humans;++i) Near=FMath::Min(Near,deubicho::Walker::Gap(Mission.Stands(i),deubicho::Walker::Centre(c)));
            if (Near>Far) { Far=Near; Best=c; }
        }
        View.DoubleAt=AMartStage::At(Best);
    }
    int32 Prey=-1; double Near=1e9;
    for (int32 i=0;i<G.Humans;++i) if (i!=N.target && G.Crew[i].Standing()) {
        const auto P=Mission.Stands(i);
        if (const double D=AMartStage::Apart(View.DoubleAt,AMartStage::World(P.x,P.y)); D<Near) { Near=D; Prey=i; }
    }
    if (Prey<0) return;
    const auto P=Mission.Stands(Prey);
    const FVector Mark=AMartStage::World(P.x,P.y);
    View.DoubleYaw=(Mark-View.DoubleAt).Rotation().Yaw;
    const int32 Here=AMartStage::CellOf(View.DoubleAt);
    if (Near>330) {
        const int32 Next=Floor.Route(G.Crew[Prey].cell).Step(Here);
        if (Next>=0) {
            const FVector To=Next==Here ? Mark : AMartStage::At(Next);
            View.DoubleYaw=(To-View.DoubleAt).Rotation().Yaw;
            if (const double Rise=To.Z-View.DoubleAt.Z; FMath::Abs(Rise)>1) View.DoubleAt.Z+=FMath::Clamp(Rise,-230.*Dt,230.*Dt); // it uses the ladder too
            else View.DoubleAt+=(To-View.DoubleAt).GetSafeNormal2D()*FMath::Min(double(150*Dt),FVector::Dist2D(To,View.DoubleAt));
        }
    }
    bool bCaught=Near<120;
    bool bOn=false;
    for (int32 i=0;i<G.Humans;++i) if (const auto* R=Hero(i); R && i!=N.target && R->Lights(View.DoubleAt+FVector(0,0,60)) && FVector::Dist2D(R->GetActorLocation(),View.DoubleAt)<700) bOn=true;
    Lit=bOn ? Lit+Dt : 0;
    if (!bCaught && Lit<.9) return;
    const auto Cry=Rule(View.DoubleAt);
    Mission.Clatter(Cry.x,Cry.y); // it screams, and he hears
    Mission.Unmask();
}

// Runs once, when the shift ends.
void AHappyMartState::Settle() {
    const auto& G=Mission.State();
    auto C=UMartSave::Open(Save->Book);
    const bool bWon=G.Round.Result==EHeistResult::Won;
    bool bLeft=false;
    for (int32 i=0;i<G.Humans;++i) bLeft|=G.Crew[i].state==ECrewStatus::Dead || G.Crew[i].state==ECrewStatus::Captured;
    if (bWon && G.Evidence) for (int32 Bit=1;Bit<=int32(deubicho::EClue::Door);Bit<<=1) // every tape shows one more thing
        if (C.Find(static_cast<deubicho::EClue>(Bit))) { View.Clue=Bit; break; }
    Remember();
    Audit();
    Save->Feats|=View.Feats;
    C.Night(G.TotalDelivered(),G.Round.LootTarget,bWon,bLeft);
    if (bWon && C.debt>0) C.debt=std::max(0,C.debt+Mission.Favour()); // what the contract gave back
    if (C.debt==0) View.Supper=int32(C.Split(0)); // nobody to share with
    Write(C);
}
void AHappyMartState::Audit() {
    const auto& G=Mission.State();
    deubicho::FDisaster::FAward Awards[4];
    Ledger.Judge(G.Humans,Awards);
    View.Report.Reset();
    for (int32 i=0;i<G.Humans;++i) { View.Report.Add(int32(Awards[i].title)); View.Report.Add(Awards[i].value); }
    View.Feats=int32(Ledger.Earned(G,Mission.Hour()));
}
void AHappyMartState::Mark(int32 Index,deubicho::EScar What) {
    const auto P=Mission.Stands(Index);
    Tonight.Add({View.Night,int(What),deubicho::Heroes[Roles[Index]],int(P.x),int(P.y)});
}
void AHappyMartState::Remember() {
    auto All=UMartSave::Recall(Save->Scars);
    All.Forget(deubicho::EScar::Cart); // they are wherever they were left last
    for (const auto& S:Tonight.scars) All.Add(S);
    for (TActorIterator<AMartProp> It(GetWorld());It;++It) if (It->Kind==AMartProp::Cart) {
        const FVector2D P=AMartStage::Rules(It->GetActorLocation());
        All.Add({View.Night,int(deubicho::EScar::Cart),0,int(P.X),int(P.Y)});
    }
    for (int32 c=0;c<Dock::Count;++c) if (Mission.Habit(c)>=2) {
        const auto P=deubicho::Walker::Centre(c);
        All.Add({View.Night,int(deubicho::EScar::Hideout),0,int(P.x),int(P.y)});
    }
    const auto Pages=All.Write();
    Save->Scars=TArray<int32>(Pages.data(),int32(Pages.size()));
}
void AHappyMartState::Write(const deubicho::Campaign& C) {
    Save->Book=View.Book=UMartSave::Close(C); // View.Night stays on the night just played
    Save->Keep();
}
void AHappyMartState::Deal(int32 ToDon) {
    auto C=UMartSave::Open(View.Book);
    if (!HasAuthority() || !Save || !C.Pending()) return;
    View.Supper=int32(C.Split(ToDon));
    Write(C);
}
void AHappyMartState::Decide(deubicho::EChoice What) {
    auto C=UMartSave::Open(View.Book);
    if (HasAuthority() && Save && C.Choose(What)) Write(C);
}
void AHappyMartState::HandCan() {
    auto C=UMartSave::Open(View.Book);
    if (HasAuthority() && Save && C.HandCan()) Write(C);
}

AMartRaccoon* AHappyMartState::Hero(int32 Index) const {
    if (Slots.IsValidIndex(Index) && Slots[Index].IsValid()) return Slots[Index]->GetPawn<AMartRaccoon>();
    return Index>=0 && Index<4 ? Bots[Index].Get() : nullptr; // a computer's raccoon, or the stand-in of somebody who dropped in the car park
}

// A computer raccoon decides once per rules tick and asks for things like anybody else.
void AHappyMartState::Lead(int32 Index) {
    auto* R=Hero(Index);
    if (!R) return;
    FBuddyMove Next=Minds[Index].Think(Mission);
    // A table is only passed on all fours. The cage shares its tile but has room to stand.
    const auto Table=[](int32 Cell) { return Cell>=0 && Cell!=Dock::Planta::Cage && Dock::FFloor{}.Tile(Cell)=='H'; };
    if (Table(Mission.State().Crew[Index].cell) || Table(deubicho::HappyMart::CellAt({Next.x,Next.y}))) Next.stance=EStealthMove::Crouch;
    if (const auto& Up=Mission.Above(); Up.act==EDanglerAct::Lower && Up.Down()>.45) { // rope creaking overhead: even a computer steps aside
        const auto P=Mission.Stands(Index);
        const int32 Here=Mission.State().Crew[Index].cell;
        if (deubicho::Walker::Gap(P,Up.body)<deubicho::Dangler::Reach+30) for (int32 d=0;d<4;++d) if (const int32 n=Dock::Neighbor(Here,d); n>=0 && Dock::FFloor{}.Pass(Here,n) && deubicho::Walker::Gap(deubicho::Walker::Centre(n),Up.body)>deubicho::Dangler::Reach+20) { const auto C=deubicho::Walker::Centre(n); Next.x=C.x; Next.y=C.y; Next.move=true; Next.stance=EStealthMove::Walk; Next.command=-1; break; }
    }
    R->Follow(Next);
    R->bLamp=Next.lamp;
    if (Next.say!=EBuddySay::None) R->Say(uint8(Next.say));
    if (const auto& Lady=Mission.Promo(); View.PromoMark==Index && Lady.served && Lady.timer<deubicho::Promoter::Holding-20 && Mission.Do(Index,deubicho::HappyMart::Command::Use)) return; // he eats it, politely
    if (Next.command<0) return;
    const int32 Before=Mission.State().Bags[Index].Carried;
    const auto What=static_cast<deubicho::HappyMart::Command>(Next.command);
    if (!Mission.Do(Index,What,Next.target,Next.stance)) return;
    if (What==deubicho::HappyMart::Command::Throw) R->Lob(AMartStage::At(Next.target)); // the rules made the noise, this is the can everybody sees
    if (What!=deubicho::HappyMart::Command::Use) return;
    const int32 Side=Dock::FFloor{}.Shelf(Mission.State().Crew[Index].cell);
    const bool bShelf=Mission.State().Bags[Index].Carried>Before && Side>=0;
    if (bShelf) R->SetActorRotation(FVector(Dock::DX[Side],Dock::DY[Side],0).Rotation());
    R->ShowOnce(bShelf ? 2 : 0);
}

// The errands a person would run: light, tape, food, dock. Good for testing whole nights.
void AHappyMartState::Pilot() {
    bPilot=!bPilot;
    Errand=EBuddyOrder::Auto;
    Minds[0].Start(0,EBuddyKind::Smart,7);
    if (auto* R=Hero(0)) R->bLed=bPilot;
}

// The store plays with them. None of this is a monster, and that is the point.
void AHappyMartState::Haunt(float Dt) {
    if (bPilot) {
        const auto& G=Mission.State();
        const auto Next=!G.Evidence || !G.Power.powered(deubicho::PowerGrid::Circuit::Lights) ? EBuddyOrder::Help
            : G.TotalDelivered()<G.Round.LootTarget ? EBuddyOrder::Loot : EBuddyOrder::Leave;
        if (Errand!=Next) { Errand=Next; Minds[0].Order(Next); } // asking again would only start the reaction time over
    }
    if (Mission.Age()<Opener || Mission.Alert()==EFiscalState::Chase || (NextOmen-=Dt)>0) return;
    NextOmen=FMath::FRandRange(32.f,75.f)-FMath::Min(View.Night,10)*2;
    Portend(FMath::RandRange(0,View.Night>1 ? 4 : 3));
}

void AHappyMartState::Note() {
    static const TCHAR* Tasks[]={TEXT("Segue"),TEXT("Espera"),TEXT("Esconde"),TEXT("Procura"),TEXT("Entrega"),TEXT("Resgata"),TEXT("Luz"),TEXT("Fita"),TEXT("Sai"),TEXT("Fusivel"),TEXT("Devolve"),TEXT("Desvia"),TEXT("Foge"),TEXT("Congela"),TEXT("Caido")};
    FString Line=FString::Printf(TEXT("DIARIO %.1fh entregue %d fiscal act%d alerta%d em%d"),Mission.Hour(),Mission.State().TotalDelivered(),int32(Mission.Act()),int32(Mission.Alert()),Mission.Guard());
    for (int32 i=0;i<Mission.State().Humans;++i) if (Bots[i].IsValid() || (bPilot && i==0)) {
        const auto& M=Mission.State().Crew[i];
        const auto* R=Hero(i);
        Line+=FString::Printf(TEXT(" | %d %s st%d cel%d->%d mochila%d vel%.0f"),i,Tasks[FMath::Clamp(int32(Minds[i].Task()),0,14)],int32(M.state),M.cell,Minds[i].Goal(),Mission.State().Bags[i].Carried,R ? R->GetVelocity().Size2D() : 0.);
    }
    UE_LOG(LogTemp,Display,TEXT("%s"),*Line);
}

void AHappyMartState::Portend(int32 What) {
    if (What == 5) { Mission.Lure(0); return; }
    TArray<AMartRaccoon*> Alive;
    for (int32 i=0;i<Mission.State().Humans;++i) if (auto* R=Hero(i); R && Mission.State().Crew[i].Standing()) Alive.Add(R);
    if (Alive.IsEmpty() || !HasAuthority()) return;
    const auto* R=Alive[FMath::RandRange(0,Alive.Num()-1)];
    const FVector Me=R->GetActorLocation(), Behind=-R->GetViewRotation().Vector().GetSafeNormal2D();
    if (What==0) { // something falls off a shelf behind him
        int32 Best=-1;
        double Near=1.e9;
        for (int32 c=0;c<Dock::Count;++c) if (Dock::FFloor{}.Tile(c)=='#' && Dock::Floor(c)==Dock::Floor(AMartStage::CellOf(R->Feet()))) {
            const FVector To=AMartStage::At(c)-Me;
            if ((To.GetSafeNormal2D()|Behind)>.3 && To.Size2D()>220 && To.Size2D()<Near) { Near=To.Size2D(); Best=c; }
        }
        if (Best<0) return;
        const FVector From=AMartStage::At(Best)+FVector(0,0,205), Out=(Me-From).GetSafeNormal2D();
        for (int32 i=0;i<3;++i) AMartProp::Spawn(GetWorld(),FMath::RandRange(0,15),FTransform(FRotator(0,FMath::RandRange(0,359),0),From+Out*62+FVector(i*9,i*7,i*14)),Out*FMath::RandRange(40,90));
    }
    if (What==1) for (TActorIterator<AMartProp> It(GetWorld()); It; ++It) if (It->Kind==AMartProp::Cart) { // a cart comes rolling
        bool bHeld=false;
        for (const auto* Who:Alive) bHeld|=Who->Cart==*It;
        if (!bHeld) It->Hull()->AddImpulse(It->Nose()*(FMath::RandBool() ? 260 : -260),NAME_None,true);
    }
    if (What==2) Omen(2,Me,0); // a locker opens, and there is nobody inside
    if (What==3) Omen(3,Me,0); // the lamps over him give up for a moment
    if (What==4) { // a friend calls from where the friend is not
        for (int32 i=0;i<4;++i) if (Bots[i].IsValid() && Mission.State().Crew[i].Standing()) {
            const FVector Where=Me+FRotator(0,FMath::RandRange(0,359),0).Vector()*950;
            if (FVector::Dist2D(Where,Bots[i]->GetActorLocation())<600) continue;
            Omen(4,Where,uint8(Bots[i]->Kind));
            return;
        }
        Omen(3,Me,0);
    }
}

void AHappyMartState::Omen_Implementation(uint8 What,FVector_NetQuantize Where,uint8 Who) {
    if (auto* Stage=AMartStage::Find(GetWorld())) Stage->Omen(What,Where,Who);
}

void AHappyMartState::Finish(int32 Food) {
    if (!HasAuthority() || !Save || !Mission.State().Running()) return;
    const int32 Need=Mission.State().Round.LootTarget;
    const_cast<FHeistSession&>(Mission.State()).ExpireMission();
    Audit();
    Publish();
    auto C=UMartSave::Open(Save->Book);
    for (int32 Bit=1;Bit<=int32(deubicho::EClue::Door);Bit<<=1) if (C.Find(static_cast<deubicho::EClue>(Bit))) { View.Clue=Bit; break; }
    Remember();
    C.Night(Food,Need,true,false);
    if (C.debt==0) View.Supper=int32(C.Split(0));
    View.Delivered=Food;
    View.Outcome=Food>=Need ? 1 : 2;
    Write(C);
}

void AMartController::Mesa(int32 Food) {
#if !UE_BUILD_SHIPPING
    if (auto* GS=GetWorld()->GetGameState<AHappyMartState>(); GS && HasAuthority()) GS->Finish(Food);
#endif
}
void AMartController::Piloto() {
#if !UE_BUILD_SHIPPING
    if (auto* GS=GetWorld()->GetGameState<AHappyMartState>(); GS && HasAuthority()) GS->Pilot();
#endif
}
void AMartController::Bicho(int32 Which) {
#if !UE_BUILD_SHIPPING
    const auto* R=GetPawn<AMartRaccoon>();
    if (auto* GS=GetWorld()->GetGameState<AHappyMartState>(); GS && R && HasAuthority()) GS->Parade(Which,R->Feet()+GetControlRotation().Vector().GetSafeNormal2D()*450,GetControlRotation().Yaw+180);
#endif
}
void AHappyMartState::Parade(int32 Which,const FVector& Where,float Yaw) {
    if (!HasAuthority() || View.Crew.IsEmpty() || Which<1 || Which>AMartStage::Kinds) return;
    FMartBeastView B;
    B.Kind=uint8(Which-1);
    B.At=AMartStage::Rules(Where);
    B.Yaw=Yaw;
    View.Beasts={B}; // nobody there for one tick: then he comes in
    Parading=20;
}
void AMartController::Presagio(int32 What) {
#if !UE_BUILD_SHIPPING
    if (auto* GS=GetWorld()->GetGameState<AHappyMartState>(); GS && HasAuthority()) GS->Portend(What);
#endif
}

void AHappyMartState::Order(EBuddyOrder What) {
    if (HasAuthority()) for (int32 i=0;i<4;++i) if (Bots[i].IsValid()) Minds[i].Order(What);
}

void AMartController::ServerOrder_Implementation(uint8 What) {
    if (What<=uint8(EBuddyOrder::Leave)) if (auto* GS=GetWorld()->GetGameState<AHappyMartState>()) GS->Order(static_cast<EBuddyOrder>(What));
}

// The Mannequin stands still while somebody can see it: in front of their eyes, nothing in between, and lit.
void AHappyMartState::Glance() {
    const auto& Doll=Mission.Doll();
    bool bSeen=false;
    if (Doll.Here()) {
        const FVector At=AMartStage::World(Doll.body.x,Doll.body.y)+FVector(0,0,120);
        for (int32 i=0;i<Mission.State().Humans && !bSeen;++i) {
            const auto* R=Hero(i);
            const auto& M=Mission.State().Crew[i];
            if (!R || (!M.Standing() && !M.Fallen())) continue;
            const FVector Eye=R->EyeAt(), To=At-Eye;
            const double Far=To.Size();
            if (Far>(Mission.Narrow(i) ? 2000 : R->bLamp ? 1300 : 260)) continue;
            const double Wide=R->bLamp ? .82 : .5; // only the beam counts
            if (FVector::DotProduct(R->GetViewRotation().Vector(),To/FMath::Max(Far,1.))<Wide) continue;
            FHitResult Hit;
            bSeen=!GetWorld()->LineTraceSingleByObjectType(Hit,Eye,At,FCollisionObjectQueryParams(ECC_WorldStatic));
        }
    }
    Mission.Watch(bSeen);
    // The Fiscal's eyes: from the front, right on the face. The needle reaches nine metres, the open beam six and is a quarter as strong.
    int32 Shiner=-1;
    double Most=0;
    const auto B=Mission.Body();
    const FVector Face=AMartStage::World(B.x,B.y)+FVector(0,0,205);
    for (int32 i=0;i<Mission.State().Humans;++i) {
        const auto* R=Hero(i);
        const bool bTight=Mission.Narrow(i);
        if (!R || !R->bLamp || (!Mission.State().Crew[i].Standing() && !Mission.State().Crew[i].Fallen())) continue;
        const FVector Eye=R->EyeAt(), To=Face-Eye;
        const FVector Way=R->GetViewRotation().Vector();
        // He stoops and crawls, so any height of him will do.
        if (To.Size2D()>(bTight ? 900 : 600) || FMath::Abs(To.Z)>420 || FVector::DotProduct(Way.GetSafeNormal2D(),To.GetSafeNormal2D())<(bTight ? .985 : .96) || FMath::Abs(Eye.Z+Way.Z/FMath::Max(Way.Size2D(),.1)*To.Size2D()-(Face.Z-55))>110) continue;
        if (FVector::DotProduct(FRotator(0,FMath::RadiansToDegrees(Mission.Heading()),0).Vector(),-To.GetSafeNormal2D())<.2) continue;
        const double Gain=bTight ? FMath::Lerp(1.,.6,FMath::Clamp((To.Size2D()-450)/450,0.,1.)) : FMath::Lerp(.25,.1,FMath::Clamp((To.Size2D()-200)/400,0.,1.));
        FHitResult Hit;
        if (Gain>Most && !GetWorld()->LineTraceSingleByObjectType(Hit,Eye,Face,FCollisionObjectQueryParams(ECC_WorldStatic))) { Most=Gain; Shiner=i; }
    }
    Mission.Glare(Shiner,Most);
    // The one on the ceiling hates light: a torch straight at him.
    const auto& Up=Mission.Above();
    bool bShone=false;
    const bool bOver=Up.act==EDanglerAct::Lower || Up.act==EDanglerAct::Snatch;
    if (!bOver) Aside=FVector2D::ZeroVector;
    else if (Aside.IsZero()) { // comes down where the eyes are, unless there is a shelf in the way
        double Near=260,Yaw=0;
        for (int32 i=0;i<Mission.State().Humans;++i) if (const auto* R=Hero(i)) if (const double Far=deubicho::Walker::Gap(Up.body,Mission.Stands(i)); Far<Near) { Near=Far; Yaw=R->GetViewRotation().Yaw; }
        for (const double Turn : {0.,40.,-40.,90.,-90.,180.}) {
            Aside=FVector2D(1,0).GetRotated(Yaw+Turn)*122;
            if (Dock::FFloor{}.Open(deubicho::Walker::CellAt({Up.body.x+Aside.X*1.2,Up.body.y+Aside.Y*1.2}))) break;
        }
    }
    if (Up.Here()) {
        const FVector Head=AMartStage::World(Up.body.x+Aside.X,Up.body.y+Aside.Y)+FVector(0,0,FMath::Lerp(AMartStage::Ceiling-110.,120.,Up.Down()));
        for (int32 i=0;i<Mission.State().Humans && !bShone;++i) {
            const auto* R=Hero(i);
            if (!R || !Mission.State().Crew[i].Standing() || !R->bLamp) continue;
            const FVector Eye=R->EyeAt(), To=Head-Eye;
            if (To.Size()>1100 || FVector::DotProduct(R->GetViewRotation().Vector(),To.GetSafeNormal())<.93) continue;
            FHitResult Hit;
            bShone=!GetWorld()->LineTraceSingleByObjectType(Hit,Eye,Head,FCollisionObjectQueryParams(ECC_WorldStatic));
        }
    }
    Mission.Shine(bShone);
    for (int32 k=0;k<deubicho::Beasts;++k) if (const auto& Kind=Mission.Of(k); Kind.Here()) {
        const FVector Body=AMartStage::World(Kind.body.x,Kind.body.y)+FVector(0,0,30);
        bool bOn=false;
        for (int32 i=0;i<Mission.State().Humans && !bOn;++i) {
            const auto* R=Hero(i);
            FHitResult Hit;
            bOn=R && R->bLamp && R->Lights(Body) && FVector::Dist(R->EyeAt(),Body)<900 && !GetWorld()->LineTraceSingleByObjectType(Hit,R->EyeAt(),Body,FCollisionObjectQueryParams(ECC_WorldStatic));
        }
        Mission.ShineOn(k,bOn);
    }
}

// The pawn moves the crew member while it can walk. Otherwise the rules move the pawn.
void AHappyMartState::Drive(int32 Index) {
    auto* R=Hero(Index);
    if (!R) return;
    R->Slot=Index;
    R->Hero=Roles[Index];
    const auto& M=Mission.State().Crew[Index];
    const bool bGone=M.state==ECrewStatus::Dead || M.state==ECrewStatus::Extracted;
    if (R->IsHidden()!=bGone) R->SetActorHiddenInGame(bGone);
    const auto P=Mission.Stands(Index);
    const FVector Home=AMartStage::World(P.x,P.y)+FVector(0,0,R->GetDefaultHalfHeight()+2);
    const bool bCarried=M.state==ECrewStatus::Carried;
    if (Mission.HeldBy(Index)>=0) { // in the Cart's teeth: he goes where it goes
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->StopMovementImmediately(); R->GetCharacterMovement()->DisableMovement(); }
        R->SetActorLocation(Home);
        return;
    }
    if (Mission.Cargo()==Index && R->bDriven) Mark(Index,deubicho::EScar::Taken);
    if (Mission.Cargo()==Index) { // the Fiscal's body moves this one, see AMartRaccoon::Tick
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->DisableMovement(); }
        return;
    }
    Mission.Lamp(Index,R->bLamp,R->bNarrow);
    if (const bool bNow=Mission.Slipping(Index); bNow!=R->bSlid) { R->bSlid=bNow; if (bNow) R->ShowOnce(3); }
    if (int32(M.state)!=R->Felt) {
        const bool bHurt=M.state==ECrewStatus::Wounded, bDown=M.state==ECrewStatus::Downed || M.state==ECrewStatus::Bleeding;
        if (bHurt || (bDown && R->Felt!=int32(ECrewStatus::Downed) && R->Felt!=int32(ECrewStatus::Bleeding))) Mark(Index,bHurt ? deubicho::EScar::Blood : deubicho::EScar::Fell);
        R->Felt=int32(M.state);
        if (M.state==ECrewStatus::Wounded || M.state==ECrewStatus::Downed) {
            deubicho::Point By=Mission.Body(); // whoever is closest did it
            using W=deubicho::Walker;
            if (Mission.Blind().Here() && W::Gap(P,Mission.Blind().body)<W::Gap(P,By)) By=Mission.Blind().body;
            if (Mission.Doll().Here() && W::Gap(P,Mission.Doll().body)<W::Gap(P,By)) By=Mission.Doll().body;
            if (Mission.Above().act==EDanglerAct::Snatch && W::Gap(P,Mission.Above().body)<W::Gap(P,By)) By=Mission.Above().body;
            R->Struck(AMartStage::World(By.x,By.y));
        }
    }
    if (const double Up=Mission.Climbing(Index); Up>0) { // the rules take this one up or down: the computer's, or whoever pressed at the edge of the cell
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->StopMovementImmediately(); R->GetCharacterMovement()->DisableMovement(); }
        const int32 Next=Dock::LinkOf(M.cell);
        R->SetActorLocation(FMath::Lerp(AMartStage::At(M.cell),Next>=0 ? AMartStage::At(Next) : AMartStage::At(M.cell),Up)+FVector(0,0,R->GetDefaultHalfHeight()+2));
        return;
    }
    if (Mission.Locker(Index)>=0) {
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->StopMovementImmediately(); R->GetCharacterMovement()->DisableMovement(); }
        if (FVector::DistSquared2D(R->GetActorLocation(),Home)>1) R->SetActorLocation(Home);
        return;
    }
    if (!M.Standing() && !M.Fallen()) {
        if (R->bDriven) { R->bDriven=false; R->GetCharacterMovement()->DisableMovement(); }
        if (bCarried) R->SetActorLocation(Home+FVector(0,0,52));
        else if (FVector::DistSquared(R->GetActorLocation(),Home)>FMath::Square(130)) R->TeleportTo(Home,R->GetActorRotation(),false,true);
        return;
    }
    if (!R->bDriven) {
        R->bDriven=true;
        if (FVector::DistSquared(R->GetActorLocation(),Home)>FMath::Square(60)) R->TeleportTo(Home,R->GetActorRotation(),false,true);
        R->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    }
    const FVector2D At=AMartStage::Rules(R->Feet());
    const bool bRide=R->Cart && R->bRiding;
    const float Speed=bRide ? 0 : R->GetVelocity().Size2D(); // riding costs no breath, the cart makes its own noise
    Mission.Place(Index,At.X,At.Y,R->IsCrouched() ? EStealthMove::Crouch : R->IsRunning() ? EStealthMove::Run : EStealthMove::Walk,Speed>10);
}

void AHappyMartState::Clatter(const FVector& Where) {
    const auto P=Rule(Where);
    if (!HasAuthority() || View.Crew.IsEmpty()) return; // in the car park nobody listens
    Mission.Clatter(P.x,P.y);
    const double T=GetWorld()->GetTimeSeconds();
    for (int32 i=0;i<Mission.State().Humans;++i) if (const auto* R=Hero(i); R && T>Loud[i] && AMartStage::Apart(R->GetActorLocation(),Where)<220) { Ledger.Noise(i); Loud[i]=T+2; break; }
}
void AHappyMartState::Spill(const FVector& Where) {
    const auto P=Rule(Where);
    if (HasAuthority()) Mission.Spill(P.x,P.y);
}
bool AHappyMartState::Wet(const FVector& Where) const { return Mission.Wet(AMartStage::CellOf(Where)); }
void AHappyMartState::Trip() { if (HasAuthority() && Mission.Trip()) Ledger.cart=true; }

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
        V.Warmth=float(Mission.Warmth(i));
        V.Charge=float(Mission.Charge(i));
        V.Picking=float(Mission.Picking(i));
        V.bCanPick=Mission.CanPick(i);
        const auto& Cage4=Mission.Tricks();
        V.Trick=uint8(Cage4.Of(i).trick);
        V.TrickStep=Cage4.Of(i).step;
        V.TrickErrors=Cage4.Of(i).errors;
        V.bWedged=Cage4.Wedge(i);
        V.bChained=Cage4.Chained(i);
        V.bBare=Cage4.Bare(i);
        V.bHooded=Cage4.Hooded(i);
        V.bConnected=M.online;
        V.bKit=M.kit;
        V.bPick=M.pick;
        V.bHidden=Mission.Hidden(i);
        V.bWinded=Mission.Winded(i);
        V.bStale=Mission.Stale(i);
        V.Hero=Roles[i];
        V.Bot=Bots[i].IsValid() ? int32(Minds[i].Kind()) : -1;
        V.Locker=Mission.Locker(i);
        V.bFound=Mission.Found(i);
        V.Tosses=Mission.Tosses(i);
        V.Gait=float(Mission.Gait(i));
        V.bSwept=Mission.Swept(i);
        V.Climb=float(Mission.Climbing(i));
        V.HeldBy=Mission.HeldBy(i);
        V.Listed=float(Mission.Listed(i));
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
    View.GuardGlare=float(Mission.Exposure());
    View.GuardWary=float(Mission.Resist());
    View.bAnnoyed=Mission.Annoyed();
    View.Fined=Mission.Fined();
    const auto& B=Mission.Blind();
    View.ButcherAt=FVector2D(B.body.x,B.body.y);
    View.ButcherYaw=float(FMath::RadiansToDegrees(B.heading));
    View.ButcherAct=uint8(B.act);
    const auto& D=Mission.Doll();
    View.DollAt=FVector2D(D.body.x,D.body.y);
    View.DollYaw=float(FMath::RadiansToDegrees(D.heading));
    View.DollAct=uint8(D.act);
    View.DollPose=uint8(D.pose);
    const auto& Up=Mission.Above();
    View.HangAt=FVector2D(Up.body.x,Up.body.y)+Aside;
    View.HangYaw=Aside.IsZero() ? float(FMath::RadiansToDegrees(Up.heading)) : float(FMath::RadiansToDegrees(FMath::Atan2(-Aside.Y,-Aside.X)));
    View.HangAct=uint8(Up.act);
    const auto& Lady=Mission.Promo();
    View.PromoAt=FVector2D(Lady.body.x,Lady.body.y);
    View.PromoYaw=float(FMath::RadiansToDegrees(Lady.heading));
    View.PromoAct=uint8(Lady.act);
    View.PromoMark=Lady.act==EPromoterAct::Offer && Lady.gap<deubicho::Promoter::Taste ? Lady.mark : -1;
    View.bAlone=Mission.Age()<Opener;
    if (View.bAlone) View.ButcherAct=View.PromoAct=View.HangAct=View.DollAct=0; // the hardest mode has them in the store from the start, asleep: not on the screen either
    View.Burp=Mission.Burping();
    View.Catch=uint8(Mission.Caught().how);
    View.CatchOf=Mission.Caught().victim;
    View.CatchNo=Mission.Caught().tick;
    View.Coming=uint8(Mission.Coming());
    View.TugLeft=Mission.Cargo()>=0 ? FMath::Max(0.f,Grace-TowAge) : 0;
    if (Parading<=0) {
        View.Beasts.Reset();
        for (int32 k=0;k<deubicho::Beasts;++k) if (const auto& B4=Mission.Of(k); B4.Here()) {
            auto& V=View.Beasts.AddDefaulted_GetRef();
            V.Kind=uint8(k);
            V.Act=uint8(B4.act);
            V.At=FVector2D(B4.body.x,B4.body.y);
            V.Yaw=float(FMath::RadiansToDegrees(B4.heading));
            V.Mark=B4.mark;
        }
    }
    View.Puddles.Reset();
    for (const int c : Mission.Puddles()) if (c>=0) View.Puddles.Add(c);
    View.ClockedIn=uint8(Mission.ClockedIn());
    View.Entry=UTF8_TO_TCHAR(Mission.Entry());
    const auto& Sick=Mission.Glitched();
    View.VirusKind=Mission.Infected(Sick.target) ? uint8(Sick.kind) : 0;
    View.VirusTarget=Sick.target;
    View.VirusLie=uint8(Sick.lie);
    View.VirusPower=float(Sick.strength);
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
    const auto& N=Mission.Night();
    View.Event=uint8(N.event);
    View.EventPhase=uint8(N.phase);
    View.EventPower=float(N.Strength());
    View.EventLeft=float(N.Left());
    View.EventTarget=N.target;
    View.EventLine=UTF8_TO_TCHAR(N.Line());
    View.bDip=N.Dipping();
    View.bDead=Mission.Dead();
    View.bHumming=Mission.Humming();
    View.bFading=Mission.Fading();
    View.GloomAt=Mission.GloomAt();
    View.Gloom=float(Mission.GloomLevel());
    View.bCameras=G.Power.powered(deubicho::PowerGrid::Circuit::Cameras);
    View.bFuse=G.Fuse;
    View.bWaiting=!Mission.Begun();
    View.Front=uint8(Mission.Gate());
    View.FrontLeft=float(Mission.GateLeft());
    View.bCounting=Mission.Counting();
    View.AtDoor=0;
    if (View.bWaiting) for (int32 i=0;i<G.Humans;++i) if (Mission.Gate()==deubicho::HappyMart::EGate::Gather ? Mission.AtDoor(i) : !Dock::Outside(G.Crew[i].cell)) View.AtDoor|=1<<i;
    View.LockWays=uint8(Mission.LockWays());
    View.CardHolder=Mission.CardHolder();
    View.TricksUsed=Mission.Tricks().UsedBits();
    View.KeyErrors=Mission.Tricks().Errors();
    View.KeySwing=float(Mission.Tricks().Swing());
    View.bHatchOpen=Mission.HatchOpen();
}
