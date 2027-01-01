#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerState.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SaveGame.h"
#include "HappyMart.h"
#include "Rules/Buddy.h"
#include "Rules/Campaign.h"
#include "Rules/Disaster.h"
#include "Rules/Lobby.h"
#include "Rules/Parrot.h"
#include "HappyMartState.generated.h"
namespace deubicho { struct FLine; }

UENUM(BlueprintType)
enum class EMartAction : uint8 {
    Right, Down, Left, Up, Use, Aid, Carry, Release, SelfAid, ReturnAtCounter,
    Help, Emergency, CancelEmergency, Throw
};

// The family's pantry between shifts. Lives on the host's machine.
UCLASS()
class DEUBICHO_API UMartSave : public USaveGame {
    GENERATED_BODY()
public:
    UPROPERTY() int32 Night = 1; // before the campaign: only read to convert old files
    UPROPERTY() TArray<int32> Book; // deubicho::Campaign, field by field
    UPROPERTY() TArray<int32> Scars; // deubicho::Memory, five numbers each
    UPROPERTY() int32 Feats = 0; // every EFeat ever earned
    UPROPERTY() int32 Films = 0; // one bit per AMartFilm::EReel seen to its end or skipped
    static deubicho::Memory Recall(const TArray<int32>& Marks) { return deubicho::Memory::Read(Marks.GetData(),Marks.Num()); }
    static deubicho::Campaign Open(const TArray<int32>& Pages);
    static TArray<int32> Close(const deubicho::Campaign& C);
    static deubicho::Campaign Skip(int32 Nights); // the campaign as it would be on that night
    static int32 Count(const deubicho::Campaign& C); // nights since the beginning, 1 to 16
    static UMartSave* Load(UObject* Owner);
    void Keep();
    UPROPERTY() int32 Story = 0; // 0 new, 1 opening seen, 2 met Dom Guaxin
    UPROPERTY() int32 Pantry = 4;
    UPROPERTY() int32 Best = 1;
};

USTRUCT(BlueprintType)
struct FMartMemberView {
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) int32 Cell = 0;
    UPROPERTY(BlueprintReadOnly) int32 Status = 0;
    UPROPERTY(BlueprintReadOnly) int32 PackValue = 0;
    UPROPERTY(BlueprintReadOnly) int32 Carrier = -1;
    UPROPERTY(BlueprintReadOnly) int32 Helper = -1;
    UPROPERTY(BlueprintReadOnly) int32 Ping = -1;
    UPROPERTY(BlueprintReadOnly) float SecondsLeft = 0;
    UPROPERTY(BlueprintReadOnly) float AidSeconds = 0;
    UPROPERTY(BlueprintReadOnly) float Stamina = 0;
    UPROPERTY(BlueprintReadOnly) float Picking = 0; // the cage lock from the inside, 0 to 1
    UPROPERTY(BlueprintReadOnly) bool bCanPick = false; // nobody else is coming, and a trick is left. See Rules/CageTricks.h
    UPROPERTY(BlueprintReadOnly) uint8 Trick = 0; // ECageTrick he is at
    UPROPERTY(BlueprintReadOnly) int32 TrickStep = 0; // pulls, breaths or screws done
    UPROPERTY(BlueprintReadOnly) int32 TrickErrors = 0; // his own, in this try
    UPROPERTY(BlueprintReadOnly) bool bWedged = false; // Chonky between two bars
    UPROPERTY(BlueprintReadOnly) bool bChained = false; // no trick works: a friend, the card, the panel or the breaker
    UPROPERTY(BlueprintReadOnly) bool bBare = false; // his sweatshirt stayed on the bars
    UPROPERTY(BlueprintReadOnly) bool bHooded = false; // no string in his hood
    UPROPERTY(BlueprintReadOnly) float Charge = 1; // of the narrow beam, 0 until it cools down
    UPROPERTY(BlueprintReadOnly) float Warmth = 100; // below 50 the teeth chatter
    UPROPERTY(BlueprintReadOnly) bool bConnected = false;
    UPROPERTY(BlueprintReadOnly) bool bKit = false;
    UPROPERTY(BlueprintReadOnly) bool bPick = false;
    UPROPERTY(BlueprintReadOnly) bool bHidden = false;
    UPROPERTY(BlueprintReadOnly) bool bWinded = false;
    UPROPERTY(BlueprintReadOnly) bool bStale = false; // he has learnt this hiding place
    UPROPERTY(BlueprintReadOnly) int32 Locker = -1; // shut inside this one
    UPROPERTY(BlueprintReadOnly) bool bFound = false; // and he knows it
    UPROPERTY(BlueprintReadOnly) int32 Hero = 0; // 0 Bandit, 1 Chonky, 2 Sneaky, 3 Sparky
    UPROPERTY(BlueprintReadOnly) int32 Bot = -1; // personality of a computer raccoon, -1 for people
    UPROPERTY(BlueprintReadOnly) int32 Tosses = 0;
    UPROPERTY(BlueprintReadOnly) float Gait = 1; // what water, load and who he is leave of his pace
    UPROPERTY(BlueprintReadOnly) float Climb = 0; // 0 to 1 on a ladder the rules are taking him up
    UPROPERTY(BlueprintReadOnly) int32 HeldBy = -1; // in the teeth of this one of Roster
    UPROPERTY(BlueprintReadOnly) float Listed = 0; // seconds left with the Till's mark
    UPROPERTY(BlueprintReadOnly) bool bSwept = false; // in the cage, and nobody saw him being dragged there
};

USTRUCT(BlueprintType)
struct FMartLootView {
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) int32 Id = -1;
    UPROPERTY(BlueprintReadOnly) int32 Cell = -1;
    UPROPERTY(BlueprintReadOnly) int32 Owner = -1;
    UPROPERTY(BlueprintReadOnly) int32 Value = 0;
    UPROPERTY(BlueprintReadOnly) bool bHeavy = false;
    UPROPERTY(BlueprintReadOnly) bool bDelivered = false;
};

// One of the monsters drawn by table, see Beasts in MartPlay.cpp.
USTRUCT(BlueprintType)
struct FMartBeastView {
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) uint8 Kind = 0;
    UPROPERTY(BlueprintReadOnly) uint8 Act = 0; // EBeastAct, 0 while it is not in the store
    UPROPERTY(BlueprintReadOnly) FVector2D At = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float Yaw = 0;
    UPROPERTY(BlueprintReadOnly) int32 Mark = -1; // who it is after
};

// What a raccoon asks of the night besides EMartAction.
UENUM(BlueprintType)
enum class EMartDeed : uint8 { Tug, Trick, Count }; // Tug: a friend on the Fiscal's chain, back. Trick: out of the cage alone, Target is CageTricks::Pack

USTRUCT(BlueprintType)
struct FMartView {
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) TArray<FMartMemberView> Crew;
    UPROPERTY(BlueprintReadOnly) TArray<FMartLootView> Loot;
    UPROPERTY(BlueprintReadOnly) int32 GuardCell = -1;
    UPROPERTY(BlueprintReadOnly) FVector2D GuardAt = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float GuardYaw = 0;
    UPROPERTY(BlueprintReadOnly) uint8 GuardAct = 0;
    UPROPERTY(BlueprintReadOnly) float GuardGlare = 0; // light gathered on his face, 1 blinds him
    UPROPERTY(BlueprintReadOnly) float GuardWary = 0; // above 0 he keeps an arm over his eyes
    UPROPERTY(BlueprintReadOnly) bool bAnnoyed = false; // squinting, slower, still coming
    UPROPERTY(BlueprintReadOnly) int32 Fined = 0; // items he took back from the dock tonight
    UPROPERTY(BlueprintReadOnly) FVector2D ButcherAt = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float ButcherYaw = 0;
    UPROPERTY(BlueprintReadOnly) uint8 ButcherAct = 0; // EButcherAct, 0 while he is not on shift
    UPROPERTY(BlueprintReadOnly) FVector2D DollAt = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float DollYaw = 0;
    UPROPERTY(BlueprintReadOnly) uint8 DollAct = 0; // EMannequinAct
    UPROPERTY(BlueprintReadOnly) uint8 DollPose = 0;
    UPROPERTY(BlueprintReadOnly) FVector2D HangAt = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float HangYaw = 0;
    UPROPERTY(BlueprintReadOnly) uint8 HangAct = 0; // EDanglerAct
    UPROPERTY(BlueprintReadOnly) FVector2D PromoAt = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly) float PromoYaw = 0;
    UPROPERTY(BlueprintReadOnly) uint8 PromoAct = 0; // EPromoterAct
    UPROPERTY(BlueprintReadOnly) int32 PromoMark = -1; // who may take the sample now
    UPROPERTY(BlueprintReadOnly) TArray<FMartBeastView> Beasts;
    // The last time somebody was caught, and the sign that it is about to happen: Rules/Grab.h.
    UPROPERTY(BlueprintReadOnly) uint8 Catch = 0; // ECatch
    UPROPERTY(BlueprintReadOnly) uint8 Coming = 0; // ECatch, while he winds up
    UPROPERTY(BlueprintReadOnly) int32 CatchOf = -1;
    UPROPERTY(BlueprintReadOnly) int32 CatchNo = -1; // the tick of it: another number, another catch
    UPROPERTY(BlueprintReadOnly) float TugLeft = 0; // seconds in which friends can still pull him back
    UPROPERTY(BlueprintReadOnly) TArray<int32> Puddles; // cells the Janitor has mopped
    UPROPERTY(BlueprintReadOnly) uint8 ClockedIn = 0; // bits of Roster, and the guest of five o'clock
    UPROPERTY(BlueprintReadOnly) FString Entry; // what the till prints while one of them comes in
    // The store in one player's screen: a lie, see Rules/Virus.h.
    UPROPERTY(BlueprintReadOnly) uint8 VirusKind = 0;
    UPROPERTY(BlueprintReadOnly) int32 VirusTarget = -1;
    UPROPERTY(BlueprintReadOnly) uint8 VirusLie = 0;
    UPROPERTY(BlueprintReadOnly) float VirusPower = 0;
    UPROPERTY(BlueprintReadOnly) int32 Burp = -1;
    UPROPERTY(BlueprintReadOnly) float Hour = 23;
    UPROPERTY(BlueprintReadOnly) uint8 Call = 0; // loudspeaker, see ECall
    UPROPERTY(BlueprintReadOnly) int32 CallCell = -1;
    UPROPERTY(BlueprintReadOnly) int32 Night = 1;
    UPROPERTY(BlueprintReadOnly) int32 Hardness = 1; // deubicho::EMode
    UPROPERTY(BlueprintReadOnly) TArray<int32> Report; // two numbers for each of them: title, count. Filled when the night ends, see Rules/Disaster.h
    UPROPERTY(BlueprintReadOnly) int32 Feats = 0; // earned tonight
    // Tonight's surprise, see Rules/Director.h.
    UPROPERTY(BlueprintReadOnly) uint8 Event = 0;
    UPROPERTY(BlueprintReadOnly) uint8 EventPhase = 0;
    UPROPERTY(BlueprintReadOnly) float EventPower = 0;
    UPROPERTY(BlueprintReadOnly) float EventLeft = 0;
    UPROPERTY(BlueprintReadOnly) int32 EventTarget = -1;
    UPROPERTY(BlueprintReadOnly) FString EventLine;
    UPROPERTY(BlueprintReadOnly) uint8 Flashes = 0; // lightning so far
    UPROPERTY(BlueprintReadOnly) bool bDip = false;
    UPROPERTY(BlueprintReadOnly) bool bDead = false; // no torch works
    UPROPERTY(BlueprintReadOnly) bool bAlone = false; // the opener: the Fiscal sleeps in the store and is not on the screen either
    UPROPERTY(BlueprintReadOnly) FVector DoubleAt = FVector::ZeroVector; // the impostor, zero when there is none
    UPROPERTY(BlueprintReadOnly) float DoubleYaw = 0;
    UPROPERTY(BlueprintReadOnly) bool bHumming = false; // the trainee, wherever he walks
    UPROPERTY(BlueprintReadOnly) bool bFading = false; // the generator is about to give up
    UPROPERTY(BlueprintReadOnly) int32 GloomAt = -1; // where the Fiscal lost somebody, -1: no aisle going dark
    UPROPERTY(BlueprintReadOnly) float Gloom = 0; // 0 to 1, only rises while he hunts there
    UPROPERTY() TArray<int32> Book; // the campaign, see UMartSave
    UPROPERTY() TArray<int32> Scars; // from earlier nights, see UMartSave
    UPROPERTY(BlueprintReadOnly) int32 Supper = 0; // ESupper
    UPROPERTY(BlueprintReadOnly) int32 Clue = 0; // found tonight
    UPROPERTY(BlueprintReadOnly) float Wriggle = 0; // how close the captive is to breaking free
    UPROPERTY(BlueprintReadOnly) int32 Alert = 0;
    UPROPERTY(BlueprintReadOnly) int32 Delivered = 0;
    UPROPERTY(BlueprintReadOnly) int32 Required = 0;
    UPROPERTY(BlueprintReadOnly) int32 Score = 0;
    UPROPERTY(BlueprintReadOnly) int32 Outcome = 0;
    UPROPERTY(BlueprintReadOnly) int32 Cage = -1;
    UPROPERTY(BlueprintReadOnly) int32 Medical = -1;
    UPROPERTY(BlueprintReadOnly) int32 Spare = -1;
    UPROPERTY(BlueprintReadOnly) float Hold = 0;
    UPROPERTY(BlueprintReadOnly) bool bEvidence = false;
    UPROPERTY(BlueprintReadOnly) bool bPowered = false;
    UPROPERTY(BlueprintReadOnly) bool bCameras = false;
    UPROPERTY(BlueprintReadOnly) bool bDoorClosed = false;
    UPROPERTY(BlueprintReadOnly) bool bEmergency = false;
    UPROPERTY(BlueprintReadOnly) bool bFuse = false;
    // The cage: any one of three ways opens it, see HappyMart::EWay.
    UPROPERTY(BlueprintReadOnly) bool bWaiting = false; // the night has not begun: in the car park, or on the way in
    UPROPERTY(BlueprintReadOnly) uint8 Front = 2; // HappyMart::EGate: what the doors do
    UPROPERTY(BlueprintReadOnly) uint8 AtDoor = 0; // one bit for each who is where he has to be: by the door, then inside
    UPROPERTY(BlueprintReadOnly) float FrontLeft = 0; // countdown, or how long they wait for the last one
    UPROPERTY(BlueprintReadOnly) bool bCounting = false;
    UPROPERTY(BlueprintReadOnly) uint8 LockWays = 0;
    UPROPERTY(BlueprintReadOnly) int32 TricksUsed = 0; // bits of ECageTrick, gone for tonight
    UPROPERTY(BlueprintReadOnly) int32 KeyErrors = 0; // of the whole crew, the third loses the keys
    UPROPERTY(BlueprintReadOnly) float KeySwing = 0; // where the keys hang now, -1 to 1
    UPROPERTY(BlueprintReadOnly) int32 CardHolder = -1; // -1: the card is still in the cold room
    UPROPERTY(BlueprintReadOnly) bool bHatchOpen = false; // the panel's shortcut into his office
};

UCLASS(Config=Game)
class DEUBICHO_API AMartController : public APlayerController {
    GENERATED_BODY()
public:
    UFUNCTION(Server, Reliable, BlueprintCallable, Category="HappyMart")
    void ServerAct(EMartAction Action, int32 Target, uint8 Stance);
    AMartController();
    virtual void BeginPlay() override;
    virtual void PlayerTick(float DeltaTime) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    int32 GetSlot() const { return Slot; }
    const deubicho::FLine* Speaking() const;
    UFUNCTION(Exec) void Noite(int32 Night, int32 Parceiros = -1); // Parceiros: 0 to 3 from the machine, for that night only
    UFUNCTION(Exec) void Ir(int32 X, int32 Y);
    UFUNCTION(Exec) void Evento(int32 Which); // 1 to 10, see EEvent
    UFUNCTION(Exec) void Susto(int32 Which); // 1 to 30, see EScare. 0 writes the list in the log
    UFUNCTION(Exec) void Isca(); // stand in front of the Fiscal
    UFUNCTION(Exec) void Olhar(float Pitch, float Yaw);
    UFUNCTION(Exec) void Filmar(); // testing: 15 pictures a second into Saved/Filme.mjpeg
    UFUNCTION(Exec) void Prova(const FString& Quem); // testing: ten seconds of one of the four out of Rules/Prova.h, filmed. No name takes whoever is on the map
    UPROPERTY() TObjectPtr<class AMartProof> Proof;
    UFUNCTION(Exec) void Cena(int32 What); // testing: 0 opening, 1 homecoming, 2 Dom Guaxin, 3 to 6 endings
    UFUNCTION(Exec) void Planta(); // testing: fly about the empty store. Only from the title
    UFUNCTION(Exec) void Mesa(int32 Food); // testing: end the night now with this much food
    UFUNCTION(Exec) void Voz(int32 Kind); // testing: what the monster has learnt of this player: 0 talk, 1 from the cage, 2 a scream
    UFUNCTION(Exec) void Manequim(); // testing: it stands ten metres away
    UFUNCTION(Exec) void Paz(); // testing: no Fiscal tonight
    UFUNCTION(Exec) void Roteiro(const FString& Nome); // testing: plays Saved/Nome.txt, one "seconds command" a line, counted from now
    UFUNCTION(Exec) void Piloto(); // testing: the computer plays this raccoon too
    UFUNCTION(Exec) void Presagio(int32 What); // testing: one omen now
    UFUNCTION(Exec) void Bicho(int32 Which); // testing: 1 to 6, one of the new monsters comes in and does everything it knows, three seconds each
    UFUNCTION(Exec) void Carrinho(int32 Itens, int32 Patas = 1, float Segundos = 6); // testing: a cart with that many products (0 to 18) in front of him goes off by itself: Patas 0 rolls alone, 1 he pushes it, 2 with the nearest friend
    UPROPERTY() TObjectPtr<class AMartStage> Stage;
private:
    friend class AHappyMartState;
    UPROPERTY(Replicated) int32 Slot = -1; // which crew member this player drives
    double NextInputTime = 0;
    bool Home(float Dt);
    bool Watching(float Dt);
    bool Survey(float Dt); // the flight of Planta
    void Roll(TArray<uint8> Which, TFunction<void()> Then = nullptr);
    void NextReel();
    void Depart(bool bOpening = false); // bOpening: a new campaign tells the story again
    bool Park(float Dt);
    TArray<uint8> Programme;
    TFunction<void()> After;
    bool bEscaped = false; // the van already left tonight
    void Arrive();
    void Touch();
    int32 Tale = 0;
    FVector Feet = FVector::ZeroVector;
    FRotator View4 = FRotator::ZeroRotator; // where the eyes point at home
    UPROPERTY() TObjectPtr<class ACameraActor> Eyes;
    void Watch(const struct FMartMemberView& Self, const struct FMartView& View);
    int32 Seen = 0, Shut = -1;
    struct FScene { FName Where; const deubicho::FLine* Lines; int32 Count; };
    TArray<FScene> Scenes;
    int32 Line = 0;
    double LineAt = 0, RobotAt = 0, RobotUse = 0;
    FVector Robot(const struct FMartView& V, bool& bLow);
    bool bLeave = false;
    UPROPERTY() TObjectPtr<class UAudioComponent> Music;
    void Begin(FName Where, const deubicho::FLine* Lines, int32 Count);
    void Open();
    bool PlayScene();
    bool Choose();
    void Tell();
    bool Dial();
    bool Point(FVector2D& Where, FVector2D& Screen); // true when the mouse moved
    FVector2D Pointer = FVector2D(-1);
    bool Menu();
    void SetVolume();
    void Again();
    void Show(uint8 What);
    UFUNCTION(Client, Reliable) void ClientShow(uint8 What); // 0 opening, 1 homecoming, 2 Dom, 3 to 6 endings, 7 on family
    int32 CatchSeen = -2; // -2: nothing seen yet
    uint8 ScareBy = 0; // ECatch: whose face he is made to look at until ScareEnds
    double ScareEnds = 0, NextWord = 0, NextShout = 0;
    TSharedPtr<class IVoiceCapture> Mic;
    float Loud = 0;
    void Listen(float Dt);
    UFUNCTION(Server, Unreliable) void ServerSpeak(uint8 Level);
    // The voices of whoever is playing, see Rules/Parrot.h. Only with his yes, only in memory, gone when the night ends.
    deubicho::FParrot Parrot, Flock4[4]; // Flock4: what the friends' machines lent, by slot
    TArray<TArray<uint8>> Outbox;
    double NextPost = 0;
    int32 Posted = 0, Relayed = 0; // takes sent tonight; on the server: bytes this player has made it pass on
    TArray<uint8> HalfTake[4]; // half of a take, by slot
    void Lend(); // one small piece at a time
    void Hush(); // forgets every voice
    void Consent();
    UFUNCTION(Server, Reliable) void ServerLend(uint8 Kind, uint8 Part, uint8 Parts, const TArray<uint8>& Bytes);
    UFUNCTION(Client, Reliable) void ClientBorrow(uint8 Who, uint8 Kind, uint8 Part, uint8 Parts, const TArray<uint8>& Bytes);
public:
    // Comfort settings, saved per machine.
    UPROPERTY(Config) float Sensitivity = 1;
    UPROPERTY(Config) float ViewAngle = 82;
    UPROPERTY(Config) bool bCalmCamera = false;
    UPROPERTY(Config) int32 Bright = 0; // -2 to 6, on top of the picture: for whoever cannot see in the dark
    void SetBright();
    UPROPERTY(Config) bool bFewFlashes = false; // no strobing: lightning, lamps, torch
    UPROPERTY(Config) int32 Captions = 0; // 0 small, 2 large
    void Enter(); // host: from the car park into the store
    bool bParked = false; // walking about the car park
    double ParkedAt = 0;
    const TCHAR* Before4 = TEXT(""); // the thing in reach there, and what E does to it
    const TCHAR* Verb4 = TEXT("");
    static constexpr int32 MenuRows = 15;
    static constexpr int32 Manual = 9; // Manual: the row that shows every command
    bool bPad = false; // the last thing touched was a gamepad
    FString Key(const TCHAR* Which) const; // what that key is called on what he is holding
    int32 Tuggable() const;
    FString Offer(bool& bLadder) const; // the one thing worth doing here, and whether it is taking hold of a ladder
    FString Caged(const FMartView& V, const FMartMemberView& Me) const; // the same, from inside the cage
    bool bSurvey = false;
    bool bSigns = false; // the little wheel of gestures is out, in the corner
    double SignsAt = 0;
    int32 Choice = 0; // the line under the cursor at the table, for who has no numbers
    int32 Extra = 0; // the film the menu offers
    // Films: the ones waiting, the one on screen, and what happens after the last.
    UPROPERTY() TObjectPtr<class AMartFilm> Movie;
    UFUNCTION(Client, Reliable) void ClientRoll(const TArray<uint8>& Which);
    UFUNCTION(Exec) void Cinema(int32 Which, float From = 0); // testing: 0 opening, 1 entrance, 2 escape, 3 home, 4 hook, 5 short entrance, 6 and 7 the opening with the models, 8 the opening
    virtual bool InputKey(const FInputKeyEventArgs& Params) override;
    UPROPERTY(Config) bool bMicOpen = true;
    UPROPERTY(Config) int32 VoiceDeal = 0; // may the monster learn his voice: 0 nobody asked yet, 1 yes, 2 no
    bool AskVoice() const { return VoiceDeal == 0 && bMicOpen && Mic.IsValid(); }
    const deubicho::FTake* Voice4(int32 Who, deubicho::ETake Kind) const; // Who: slot, his own too. Null: there is none
    UPROPERTY(Config) int32 Buddies = 3; // computer raccoons in a solo game, 0 to 3
    UPROPERTY(Config) int32 Settled = 0; // which defaults this machine has already been given
    UPROPERTY(Config) FString LastRoom; // the address typed last time
    UPROPERTY(Config) int32 Volume = 10;
    bool bMenu = false;
    int32 Row = 0;
    UPROPERTY(Config) int32 Hero = 0; // who this player likes to be
    bool bRead = false; // the disaster report comes before the table
    UFUNCTION(Server, Reliable) void ServerHero(int32 Who);
    UPROPERTY(Config) int32 Hardness = 1; // deubicho::EMode, the host's choice
    int32 Button = 0, Chapter = 1; // the row of the title's list, and the night waiting behind it
    enum class EPage : uint8 { Main, Friends, Alone, Looks, Extras, Credits, Fresh };
    enum class EDoes : uint8 { Continue, NewGame, Wipe, Friends, Alone, Looks, Extras, Settings, Credits, Quit, Back, OpenRoom, JoinRoom, LeaveRoom, Partners, Mode, Hero, Film };
    struct FTitleItem { FString Name, Note; int32 Icon = -1; EDoes Does = EDoes::Back; int32 Arg = 0; bool bDead = false; };
    TArray<FTitleItem> Items() const; // what the open page of the title offers
    EPage Page = EPage::Main;
    bool bSaved = false; // there is a night to go back to
    int32 FilmsSeen = 0;
    bool OnTitle() const;
    void Flip(EPage To);
    static float Strip(float H) { return H * .48f; } // the list lives in here, at the left of any screen
    static FBox2D RowBox(int32 Which, float H);
    static FBox2D CardBox(int32 Which, int32 Picked, float W, float H);
    static int32 Quality();
    FString Notice;
    bool bDialing = false;
    static FString Addresses();
    bool bReady = false; // left the title screen
    // Between nights they are at home: walk about, look at things, leave when ready.
    bool bHome = false;
    int32 Look4 = -1; // the thing in front of the eyes, see GThings
    FString Told; // what it answered
    FLinearColor ToldIn = FLinearColor::White;
    double ToldAt = -99;
    int32 LastOrder = 0, Cut = 0; // what goes to Dom Guaxin
    int32 CagePick = 0; // ECageTrick he has chosen, and where he aims the string: -1 to 1
    float CageAim = 0;
    static TArray<deubicho::EChoice> Options(const deubicho::Campaign& C);
    void Table(const struct FMartView& View);
    double OrderAt = -99, FilmAt = 0;
    bool bFilm = false, bFaced = false;
    int64 Reel = 0;
    void Film();
    void Keep(int32 Width, int32 Height, const TArray<FColor>& Shot);
    UFUNCTION(Server, Reliable) void ServerOrder(uint8 What);
    UFUNCTION(Server, Reliable) void ServerDeed(EMartDeed What, int32 Target);
    UFUNCTION(Server, Reliable) void ServerGesture(uint8 Which); // in the car park
};

UCLASS()
class DEUBICHO_API AHappyMartState : public AGameStateBase {
    GENERATED_BODY()
public:
    AHappyMartState();
    virtual void Tick(float DeltaSeconds) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="HappyMart")
    bool BeginShift(const TArray<AMartController*>& Players, int32 Seed, int32 Buddies = 0, int32 Hardness = 1);
    void Order(EBuddyOrder What);
    void Pilot();
    void Finish(int32 Food);
    void Portend(int32 What);
    void Parade(int32 Which, const FVector& Where, float Yaw);
    void Bring(int32 Slot) { if (HasAuthority()) Mission.Bring(Slot); } // testing
    void Doze() { if (HasAuthority()) Mission.Doze(); } // testing
    void Summon(int32 Event) { if (HasAuthority()) Mission.Summon(static_cast<deubicho::EEvent>(Event)); } // testing
    // Between nights, host only.
    void Deal(int32 ToDon);
    void Decide(deubicho::EChoice What);
    void HandCan();
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="HappyMart")
    bool Rejoin(AMartController* Player);
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="HappyMart")
    void Leave(AMartController* Player);
    UPROPERTY(BlueprintReadOnly, Replicated, Category="HappyMart")
    FMartView View;

    // Reported by physical props on the server.
    void Clatter(const FVector& Where);
    void Spill(const FVector& Where);
    void Shadow(float Dt);
    double Lit = 0, Bored = 0;
    void Trip();
    bool Wet(const FVector& Where) const; // server
    void Apply(AMartController* Sender, EMartAction Action, int32 Target, uint8 Stance);
    void Deed(AMartController* Sender, EMartDeed What, int32 Target);
    static constexpr float Opener = 120; // seconds with no monster about, on the screen either: only the virus
    static constexpr float Grace = 8; // seconds to pull a friend off the chain
    static constexpr float Arm = 230; // cm: how far a friend reaches for that
private:
    UPROPERTY() TObjectPtr<UMartSave> Save; // before the mission: a property more than 64 KB into the object does not fit the engine's tables
    deubicho::HappyMart Mission;
    TArray<TWeakObjectPtr<AMartController>> Slots;
    TArray<FUniqueNetIdRepl> Ids;
    void Publish();
    void Drive(int32 Index);
    class AMartRaccoon* Hero(int32 Index) const;
    void Lead(int32 Index);
    void Glance();
    FVector2D Aside = FVector2D::ZeroVector; // where the one on the ceiling really hangs while he is over somebody
    void Haunt(float Dt);
    // The car park. The rules say when the doors open; here the machine's ones pass the time.
    void Gather(float Dt);
    UFUNCTION(NetMulticast, Reliable) void Chat(uint8 Which); // deubicho::Talks
    deubicho::FSmallTalk Talk;
    deubicho::FBanter Quips;
    void Banter(float Dt); // the machine's ones, inside the store
    float WaitAge = 0, Parading = 0;
    double Restless[4] = {};
    int32 Whither[4] = {-1, -1, -1, -1};
    float NextOmen = 45, NextNote = 0;
    void Note(); // a diary of the computer raccoons, in the log
    UFUNCTION(NetMulticast, Reliable) void Omen(uint8 What, FVector_NetQuantize Where, uint8 Who);
    deubicho::Buddy Minds[4];
    int32 Roles[4] = {0, 1, 2, 3}; // which of the four each slot plays
    bool bPilot = false;
    EBuddyOrder Errand = EBuddyOrder::Auto;
    TWeakObjectPtr<class AMartRaccoon> Bots[4];
    void Settle();
    void Audit(); // the disaster report
    void Write(const deubicho::Campaign& C);
    deubicho::Memory Tonight;
    deubicho::FDisaster Ledger;
    FVector Trail[4]{};
    double Loud[4]{}; // one shout is one noise
    double NextTug[4]{};
    int32 Towed = -1; // who was on the chain last time, and for how long
    float TowAge = 0;
    void Mark(int32 Index, deubicho::EScar What);
    void Remember();
};
