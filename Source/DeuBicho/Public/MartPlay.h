#pragma once
#include "CoreMinimal.h"
#include "DockFloor.h"
#include "Rules/Scares.h"
#include "Rules/Shifts.h"
#include "Rules/Virus.h"
#include "Rules/Grab.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "Rules/Parrot.h"
#include "MartPlay.generated.h"

namespace deubicho { struct FAnnouncement; struct FLine; }
class AHappyMartState;
class UAnimSequence;
class UAudioComponent;
class UBoxComponent;
class UCameraComponent;
class UCapsuleComponent;
class UMaterialInterface;
class USkeletalMesh;
class USkeletalMeshComponent;
class USoundAttenuation;
class USoundBase;
class UStaticMesh;
class UStaticMeshComponent;
class UTexture2D;

// Placed in the level by mapa.py, one copy per machine: art, sound, walls and the Fiscal's body. It never decides gameplay.
UCLASS()
class DEUBICHO_API AMartStage : public AActor {
    GENERATED_BODY()
public:
    AMartStage();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    static AMartStage* Find(const UWorld* In);
    static constexpr double Ceiling = 498;
    static constexpr int32 Kinds = deubicho::Beasts;
    int32 Arrived = -1; // which of Roster has just come in
    double ArrivedAt = -99;
    int32 Walls = 0;
    // Rules centimetres to level centimetres and back, floors included. Only through DockFloor.h.
    static FVector World(double X, double Y) { return FVector(Dock::WorldX(X), Dock::WorldY(Y), Dock::WorldZ(Y)); }
    static FVector2D Rules(const FVector& Feet) { return FVector2D(Dock::RuleX(float(Feet.X)), Dock::RuleY(float(Feet.Y), float(Feet.Z) + 20)); }
    static FVector At(int32 Cell) { return FVector(Dock::CentreX(Cell), Dock::CentreY(Cell), Dock::CentreZ(Cell)); }
    static int32 CellOf(const FVector& Feet) { return Dock::CellAt(float(Feet.X), float(Feet.Y), float(Feet.Z) + 20); }
    static double Ground(const FVector& Over) { const int32 c = CellOf(Over); return c < 0 ? 0 : Dock::CentreZ(c); }
    static double Apart(const FVector& A, const FVector& B) { return FVector::Dist2D(A, B) + (FMath::Abs(A.Z - B.Z) > 420 ? 1.e5 : 0); } // another floor is far, whatever is above
    static FVector Haul(const FVector& Was, const FVector& Goal, float Dt, float Rate); // a monster on his way there, by the ladder when it is another floor
    const UAnimSequence* Clip(const FName& Name) const;
    void Sound(USoundBase* What, const FVector& Where, float Volume, float Pitch = 1) const;
    FVector Grip() const; // his right fist
    const UPrimitiveComponent* Bulk() const;
    float AlertAge = 0; // seconds since his mood changed
    float GuardFacing() const { return GuardYaw; }
    FVector GuardStands() const { return GuardPos; }
    bool bNobody = false; // the opener: he is not in the store yet, and nothing may give away where he sleeps
    float Dread(const FVector& Where) const {
        if (bNobody) return 0;
        const double Near2D = FMath::Min(Apart(GuardPos, Where), bButcher ? Apart(ButcherPos, Where) : 1.e9);
        return bPlaced ? FMath::Clamp(1.1f - float(Near2D) / 900, 0.f, 1.f) : 0;
    }
    USoundAttenuation* GetNear() const { return Near; }
    // Synthesised by som_loja.py. A name ending in a number picks a variant.
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<USoundBase>> Noises;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<FName> NoiseNames;
    // Pieces only the films use, by the name in Rules/Cinema.h.
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UStaticMesh>> Pieces;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<FName> PieceNames;
    UStaticMesh* Set(FName Name) const { const int32 i = PieceNames.IndexOfByKey(Name); return Pieces.IsValidIndex(i) ? Pieces[i].Get() : nullptr; }
    void Lurk(bool bShow, const FVector& At = FVector::ZeroVector, float Yaw = 0, const TCHAR* Doing = nullptr); // the Fiscal of the title, borrowed by the car park
    void Neons(bool bOn) { for (AActor* L : Neon) if (L) L->SetActorHiddenInGame(!bOn); }
    void Poster(bool bShow); // the four who pose for the title
    void Power(bool bOn) { for (AActor* A : Mains) if (A) A->SetActorHiddenInGame(!bOn); }
    void OpenFront(float How); // the automatic door of the car park, 0 to 1
    static constexpr float RoadCm = 4800; // the street of the films repeats after this
    USoundBase* Noise(const TCHAR* Name, int32 Variants = 0) const;
    void Hear(const TCHAR* Name, int32 Variants, const FVector& Where, float Volume, float Pitch = 1) const { Sound(Noise(Name, Variants), Where, Volume, Pitch); }
    void Hear2D(const TCHAR* Name, int32 Variants, float Volume) const;
    USoundBase* Spoken(int32 Who, const FString& Said) const; // the author's recording of that line, by hero. Null when there is none
    const deubicho::FAnnouncement* Ad = nullptr; // what the loudspeaker is saying between orders
    const deubicho::FLine* Radio = nullptr;
    float AdAge = 0;
    void Omen(uint8 What, const FVector& Where, uint8 Who);
    FVector GhostAt = FVector::ZeroVector; // a voice with nobody under it
    int32 GhostWho = 0, GhostLine = 0;
    double GhostEnd = 0;
    bool Menace(const FVector& From, FVector& At) const; // the closest monster face within 11 m
    const FVector* Prey(const FVector& From, float Reach);
    FVector PreyAt = FVector::ZeroVector;
    void Perform(int32 Who); // story scenes: who is speaking, -1 for nobody
    void Scare(); // he has just been caught: the scream
    FVector GuardFace() const;
    FVector CatchFace(deubicho::ECatch How) const; // the face of whoever catches like that, the Fiscal's if it is not here

    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USkeletalMesh> Raccoon;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UObject>> Furs; // strands and their bindings, so the packaged game brings them
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<USkeletalMesh>> Paws; // forearms seen from his own eyes, fur in the mesh, one pair per raccoon
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Hair;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<USkeletalMesh>> Breeds; // by hero, all on the raccoon's skeleton
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USkeletalMesh> Fiscal;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USkeletalMesh> Butcher;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Whistle;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Scrape;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UAnimSequence>> Clips; // monsters carry a prefix in ClipNames: F_ Fiscal, A_ butcher
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<FName> ClipNames;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UStaticMesh>> Food;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Kit;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Fuse;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Door;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> CageDoor;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Torch; // the paw holding it, seen in first person
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Locker;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> LockerDoor;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Cart;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> CartWheel; // pecas.py roda_carro: one of the four, axle along X
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Carton;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Skin;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UMaterialInterface>> Hides; // cloth, shine and leather of the four. Empty: looked for by name when the level starts
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Coat; // the crew's, with a colour for the hoodie
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USkeletalMesh> Mannequin;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USkeletalMesh> Promoter;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USkeletalMesh> Dangler;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Ambience;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Chase;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Breath;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Scream;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Step;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Pick;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Thud;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Clang;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Chime;

    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Stain;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Sign; // wet floor
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Slat; // one strip of the cold room's curtain
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Plastic;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Cloud; // breath
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Mist;

    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UStaticMesh>> Grips; // mao.py: torch, button, lens, speck, four fists, four thumbs
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Lantern; // the torch alone, for other people's hands
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> ChainLink;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Shackle;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Coil;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UTexture2D> Paper; // the receipt
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Water;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Shine; // an animal's eye giving the light back
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UTexture2D> Logo;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UTexture2D> Studio;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UStaticMesh>> Wardrobe; // cap, glasses, headphones: heroes 1 to 3
    UPROPERTY() TObjectPtr<AActor> Stars[4]; // the four of them on the title
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UTexture2D>> Cards; // one per deubicho::EMode
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UTexture2D>> Icons; // the title's strip, in order
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UTexture2D>> MenuIcons; // MenuIc01 to 09, the title's list from Continuar to Sair
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UTexture2D>> Badges; // one per night, who he used to be

    float Fear = 0, Hurt = 0;
private:
    UPROPERTY() TObjectPtr<UCameraComponent> Camera;
    UPROPERTY() TObjectPtr<USoundAttenuation> Near;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Items;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> KitView;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> FuseView;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> DoorView;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Bars;
    static constexpr int32 MostLockers = 24;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Hinges[24]; // MostLockers, the header tool wants the number
    float Swing[MostLockers] = {}, Ajar[MostLockers] = {};
    int32 Inside[MostLockers];
    FVector ShutterAt = FVector::ZeroVector;
    UPROPERTY() TObjectPtr<UAudioComponent> Hum;
    UPROPERTY() TObjectPtr<UAudioComponent> Air;
    UPROPERTY() TObjectPtr<UAudioComponent> Gloom; // what is left when the power goes
    UPROPERTY() TObjectPtr<UAudioComponent> Tune; // the trainee sings
    int32 Dressed = -1;
    float LitAt = 0, DarkSince = 0;
    struct FLandmark { TWeakObjectPtr<class ULightComponent> Lamp; float Force = 0; FLinearColor Tone; float Left = 0; bool bRed = false; float On = 1; }; // Left and On: how much of it burns without and with power. bRed: the emergency battery
    TArray<FLandmark> Landmarks;
    TArray<TPair<TWeakObjectPtr<class ULocalFogVolumeComponent>, FLinearColor>> Mists;
    UPROPERTY() TObjectPtr<class UMaterialParameterCollection> Mains4; // MPC_Loja: what every material of the store reads
    float Current = 1; // 1 the store is on, 0 it is not
    void Supply(const AHappyMartState& State, float Dt);
    bool Powered(const struct FMartView& V) const;
    void Dress(int32 Hardness);
public:
    bool PhantomSeen(FVector& Where) const;
    void Echoed(const deubicho::FTake& Take, const FVector& Where, float Loud, float Stop = 1); // a real player's voice, from where he is not
    float Supplied() const { return Current; } // 1 the store is on, 0 it is not
    bool Soft() const; // the player asked for few flashes
    float EndAge = 0; // since the night was over
    float ShiftAge = 0; // since this shift opened here
    float Virus = -1; // seconds since it began, below 0 there is none
    float VirusLong = 1, VirusPower = 0;
    deubicho::EVirus Sick = deubicho::EVirus::None; // what this player's own screen is lying about
    bool Possessed(deubicho::EVirus What) const { return Virus >= 0 && (Sick == What || Sick == deubicho::EVirus::Possessao); }
    float Glitch() const; // 1 to 0, a single burst. 0 for whoever asked for few flashes
    float Staged = -1; // a film has the middle door: 0 shut, 1 open. Below 0 the rules have it
    bool bFilming = false; // nobody's torch shows in it
    void Stagehand(float Open); // for AMartFilm
    void Quiet(bool bHeld); // the opening brings its own sound
    double SealedAt = -99; // when the doors slammed
    static FVector Threshold() { return At(Dock::At(0, 30, 37)) - FVector(100, 0, 0); } // outside, in the middle of the central door
    bool Frighten(deubicho::EScare What, const AHappyMartState& State); // false when the place will not do
    double Mute = 0; // everything holds its breath until then
    double BlindFrom = -9, BlindEnd = -9; // this player's own torch
    FString Murmur;
    double MurmurEnd = 0;
    float EventAge = 0; // since this phase of it began
    int32 Lost = -1; // the last one taken to his room, for the loudspeaker
    float LostAge = 99;
private:
    UPROPERTY() TObjectPtr<UAudioComponent> Beds[3];
    float NextFar = 24;
    int32 LastFar = -1;
    int32 Slot = -1;
    bool bLit = true;
    void Mix(const AHappyMartState& State, float Dt);
    TArray<int32> Mood; // last status seen of each member
    bool bStruck = false;
    UPROPERTY() TObjectPtr<UBoxComponent> DoorWall;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Guard;
    UPROPERTY() TObjectPtr<UCapsuleComponent> GuardBody;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Gleam[2];
    float Glint = 0;
    UPROPERTY() TObjectPtr<UAudioComponent> ChaseVoice;
    UPROPERTY() TObjectPtr<AActor> Shutter; // the dock's roller door, tagged Doca by mapa.py
    UPROPERTY() TArray<TObjectPtr<AActor>> Eyes; // security cameras, tagged Vigia
    UPROPERTY() TObjectPtr<AActor> Leaf[2]; // PortaAut0 and PortaAut1
    FVector LeafAt[2];
    UPROPERTY() TArray<TObjectPtr<AActor>> Mains; // lights on the store's power
    FVector GuardPos = FVector::ZeroVector;
    float GuardYaw = 0, GuardSpeed = 0, BarsOpen = 100, Lift = 0;
    int32 LastAlert = 0;
    uint8 LastAct = 0, LastCall = 0;
    double NextGrunt = 0;
    FName Idle = TEXT("F_Procurar");
    TMap<int32, FVector> Shown; // where each item was last drawn, so a grab can be seen
    TMap<int32, float> Flying;
    bool bPlaced = false, bButcher = false, bDragFoot = false;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Blind;
    UPROPERTY() TObjectPtr<UAudioComponent> WhistleVoice;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Doll;
    uint8 LastDoll = 0, LastPose = 99;
    int32 Haunting = -1;
    UPROPERTY() TObjectPtr<class USpotLightComponent> Decoy; // he keeps the torch of whoever he locks up
    UPROPERTY() TObjectPtr<UStaticMeshComponent> DecoyLens;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Phantom; // seen between two flashes, never there
    float PhantomEnd = 0;
    // The small frights, see Rules/Scares.h. This player's alone.
    void Fright(const AHappyMartState& State, float Dt);
    void Along(const TCHAR* Name, int32 Variants, const FVector& From, const FVector& To, int32 Times, float Every, float Volume);
    deubicho::FScares Nerves;
    int32 Unnerved = -1; // the night Nerves was started for
    int32 Acting = 0; // what the phantom is doing: 0 nothing, 1 watching, 2 crossing, 3 between two failures of the torch, 4 with his back turned until somebody runs, 5 not any more
    float PhantomFrom = 0;
    FVector PhantomGo = FVector::ZeroVector;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Slit[2]; // eyes between the products
    float SlitEnd = 0;
    // Somebody is always looking: pairs of eyes in the black, at the edge of the picture. Looked at, or lit, they shut. On each machine its own.
    static constexpr int32 Watchers = 12; // three at most, and all of them once in a great many nights
    struct FStare { FVector At = FVector::ZeroVector; float From = 0, End = 0, Seen = 0, Wide = 9; };
    FStare Stare[Watchers];
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Pupil[Watchers * 2];
    float NextStare = 0, NextStroll = 0, NextKnock = 0;
    int32 Talker4(const AHappyMartState& State, int32 Me) const; // whose voice may be used on him now, by slot. -1: nobody's
    UPROPERTY() TObjectPtr<class UPointLightComponent> Flare; // what shows his face for half a second
    UPROPERTY() TObjectPtr<class UInstancedStaticMeshComponent> Stray; // a chain nobody is holding
    void Drag(float Age); // where it is now
    void Haunt(const AHappyMartState& State, const class AMartRaccoon& Me, const FVector& Eye, const FVector& Way, bool bQuiet);
    // The ones that go on for a few seconds: things that move by themselves, and paws where there should be none. One at a time.
    void ShowPrank(class AMartRaccoon& Me, const FVector& Eye, const FRotator& View);
    void EndPrank();
    void Grope(const class AMartRaccoon& Me, const FVector& From, const FQuat& Facing, const FVector& Left, const FVector& Right, float Shut, bool bOne); // his own two paws, held out by nobody whose eyes are at From
    void Stuff(int32 Who); // PrankDoll dressed as this one of the four
    deubicho::EScare Prank = deubicho::EScare::None;
    float PrankFrom = 0, PrankEnd = 0, FreedAt = -99, ChasedAt = -99; // FreedAt: the last moment he was behind bars
    int32 PrankStep = 0, PrankPane = -1;
    FVector PrankAt = FVector::ZeroVector, PrankWay = FVector::ForwardVector;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> PrankToy; // the cart, the product, the cap or the lock
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> PrankArms;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> PrankDoll;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> PrankHats;
    UPROPERTY() TObjectPtr<class UTextRenderComponent> PrankText;
    UPROPERTY() TObjectPtr<UAudioComponent> PrankHum;
    int32 Jailed = 0;
    void Trick(const AHappyMartState& State);
    // The night's events, as seen from here.
    void ShowEvent(const AHappyMartState& State, float Dt);
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Pool;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Double; // the impostor
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Borrowed; // and what it wears on its head
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Stranger;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Stare[2];
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Sky; // lightning through the glass
    UPROPERTY() TObjectPtr<class UPointLightComponent> Beacon; // a shelf on sale, or the dock closed
    UPROPERTY() TObjectPtr<UAudioComponent> Weather;
    UPROPERTY() TObjectPtr<UAudioComponent> Jingle;
    int32 LastEvent = -1, LastFlash = 0;
    double FlashAt = -9, ThunderAt = 0;
    FVector DoublePos = FVector::ZeroVector;
    // His chain: over the hip when he hunts, round an ankle when he has somebody.
    static constexpr int32 Joints = 15;
    static constexpr float Span = 6;
    UPROPERTY() TObjectPtr<class UInstancedStaticMeshComponent> Links;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Cuff;
    UPROPERTY() TObjectPtr<UAudioComponent> Scraping;
    FVector Knot[Joints], Knew[Joints];
    bool bChained = false, bKnots = false;
    void Rattle(const AHappyMartState& State, float Dt);
    UPROPERTY() TArray<TObjectPtr<AActor>> Neon; // TituloLuz
    UPROPERTY() TObjectPtr<class ASkeletalMeshActor> Lurker; // TituloFiscal
    UPROPERTY() TObjectPtr<AActor> Beam; // TituloLanterna
    FVector LurkAt = FVector::ZeroVector;
    FRotator LurkTurn = FRotator::ZeroRotator;
    // The title's twenty seconds, see Title in MartFace.h.
    UPROPERTY() TObjectPtr<UAnimSequence> Posing[5]; // the four and the Fiscal
    UPROPERTY() TObjectPtr<AActor> Crumb; // TituloErvilha
    UPROPERTY() TObjectPtr<AActor> Tin; // TituloLata
    FTransform CrumbHome, TinHome;
    FVector CrumbMid = FVector::ZeroVector, TinMid = FVector::ZeroVector, TinAxis = FVector::XAxisVector, SeatAt = FVector::ZeroVector;
    UPROPERTY() TObjectPtr<UAudioComponent> Drizzle; // rain, while the title is up
    float CrumbThick = 1, TinThick = 1, TitleAge = 0, TitleWas = -1;
    int32 TitleLap = 0, LurkAct = -1;
    bool bSeated = false, bActs = false;
    void Rehearse(); // finds who and what is on that stage
    void Pace(); // a map without the new clips: he walks in front of the glass
    FRotator BeamAt = FRotator::ZeroRotator;
    FVector DimAt = FVector::ZeroVector;
    double DimEnd = 0;
    FName LurkDoing;
    UPROPERTY() TArray<TObjectPtr<class ULightComponent>> Casters; // lamps that may throw shadows: only the closest few do
    float Resort = 0;
    UPROPERTY() TArray<TObjectPtr<class ASkeletalMeshActor>> Troupe; // actors standing in the story sets
    void Economise(float Dt);
    int32 Aged = -1;
    void Age(int32 Night);
    void Etch(const TArray<int32>& Scars);
    void ShowDoll(const AHappyMartState& State, float Dt);
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Lady;
    uint8 LastLady = 0;
    int32 LastBurp = -1;
    double YellAt = 0;
    void ShowLady(const AHappyMartState& State, float Dt);
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Hang;
    uint8 LastHang = 0;
    double NextGrip = 0;
    void ShowHang(const AHappyMartState& State, float Dt);
    UPROPERTY() TObjectPtr<class UInstancedStaticMeshComponent> Curtain;
    struct FSlat { FVector Top; float Yaw = 0, Bend = 0, Speed = 0; };
    TArray<FSlat> Slats;
    double Flapped = 0;
    void HangCurtain();
    void ShowCurtain(float Dt);
    void Haunt(float Dt);
    FVector ButcherPos = FVector::ZeroVector;
    float ButcherYaw = 0;
    uint8 LastButcher = 0;

    UStaticMeshComponent* Prop(UStaticMesh* Mesh);
    UBoxComponent* Wall(const FVector& Centre, const FVector& Half, FName Tag = NAME_None, bool bCamera = true);
    void ShowGuard(const AHappyMartState& State, float Dt);
    void ShowButcher(const AHappyMartState& State, float Dt);
    void ShowLockers(const AHappyMartState& State, float Dt);
    // The glass front: closed until the crew gathers, open while they go in, then shut for the night.
    void HangFront(); // finds the leaves mercado.py left open, and gives every opening a lock
    void ShowFront(const AHappyMartState& State, float Dt);
    struct FLeaf { FVector Open, Shut; bool bMiddle; };
    TArray<FLeaf> Runs;
    TArray<bool> Mids; // which of the locks are of the middle door, the only one that ever opens
    UPROPERTY() TArray<TObjectPtr<AActor>> Leaves; // PortaFachada, each with its glass
    UPROPERTY() TArray<TObjectPtr<UBoxComponent>> Locks;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Sign4; // the light of the sign over the door
    float SignPower = 0, Closing = 0;
    int32 FrontWas = -1; // -1: not seen yet, whoever arrives late finds it as it is
    double SignEnd = 0;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Marks[4]; // where each of them waits, lit once he is there
    UPROPERTY() TObjectPtr<class UPointLightComponent> MarkLights[4];
    // The virus: only pictures, inside this window.
    void ShowVirus(const AHappyMartState& State, float Dt);
    void WireScreens();
    TArray<FTransform> Screens; // every monitor the store has, facing +X
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Panes;
    UPROPERTY() TObjectPtr<class USceneCaptureComponent2D> Portrait;
    UPROPERTY() TObjectPtr<class UTextureRenderTarget2D> Film4;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Sitter; // his face, posing far away
    UPROPERTY() TObjectPtr<UStaticMesh> PaneMesh;
    UPROPERTY() TObjectPtr<UMaterialInterface> PaneMaterial;
    double NextFrame = 0;
    USkeletalMeshComponent* Monster(USkeletalMesh* Mesh, float Size, bool bOwnSkin = false); // bOwnSkin: keeps the materials of the model
    // The monsters by table: one row in Beasts says how each looks, moves and sounds. A model that is not in the project yet is only a light and its noises.
    void HireBeasts();
    void ShowBeasts(const AHappyMartState& State, float Dt);
    void ShowCatch(const AHappyMartState& State);
    uint8 Omened = 0; // the wind-up already heard
    int32 CatchHeard = -2;
    const UAnimSequence* BeastClip(int32 Kind, int32 Move) const; // 0 Parado to 6 Procurar
    struct FBeastSeen {
        TArray<USkeletalMeshComponent*> Bodies; // of BeastBody. Empty where there is no model
        FVector Pos = FVector::ZeroVector;
        float Yaw = 0;
        uint8 Act = 0;
    };
    FBeastSeen BeastSeen[Kinds];
    UPROPERTY() TArray<TObjectPtr<USkeletalMeshComponent>> BeastBody;
    UPROPERTY() TArray<TObjectPtr<UAnimSequence>> BeastClips; // seven for each
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> BeastLamp;
    UPROPERTY() TArray<TObjectPtr<class USpotLightComponent>> BeastBeam; // null for whoever has none
    UPROPERTY() TObjectPtr<class UPointLightComponent> Backlight; // behind whoever has just come in
    UPROPERTY() TObjectPtr<class UPointLightComponent> FaceLight; // on the Fiscal alone, when he is over you: his face, not a hole in the picture
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Mopped;
    int32 Clocked = -1; // Arrived, seen so far. -1: not looked yet
    void ShowItems(const AHappyMartState& State, float Dt);
};

UCLASS()
class DEUBICHO_API AMartHUD : public AHUD {
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
private:
    int32 Trophies = -1, FilmsGot = 0; // read from the save when the menu opens
    float Unroll = 0; // the receipt in the corner
    float Scorch = 0; // how much of this player's light his face is taking
    double OutUntil = 0, HintAt = 0, FaceAt[4] = {-9, -9, -9, -9};
    int32 Known = -1, Faces[4] = {0, 0, 0, 0};
    FString Hinted;
};

UCLASS()
class DEUBICHO_API AMartGameMode : public AGameModeBase {
    GENERATED_BODY()
public:
    AMartGameMode();
    virtual void PostLogin(APlayerController* Player) override;
    virtual void Logout(AController* Exiting) override;
private:
    FTimerHandle Opening;
    void OpenShift();
};
