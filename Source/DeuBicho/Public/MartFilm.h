#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rules/Cinema.h"
#include "Rules/Subtitles.h"
#include "MartFilm.generated.h"

class AMartStage;
class UAudioComponent;
class USkeletalMeshComponent;
class USpotLightComponent;
class UStaticMeshComponent;

// Plays one film of Rules/Cinema.h with the game's own models, on this machine only. It never touches the rules.
UCLASS(NotPlaceable, Transient)
class DEUBICHO_API AMartFilm : public AActor {
    GENERATED_BODY()
public:
    enum EReel { Zero, Entrance, Escape, Home, Hook, ShortEntrance, Overture, Inside, Video, Reels }; // Video is the opening, Content/Movies/Abertura.mp4. Overture and Inside play it with the models, only from the console: Overture stops in the car park, before the door. Inside is the rest of it: they go in and it locks
    AMartFilm();
    static AMartFilm* Roll(UWorld* World, AMartStage* InStage, int32 Which, int32 HomeMask = 15, bool bSeen = false, int32 Crew = 15);
    static UStaticMeshComponent* BuildVan(AActor* Owner, const AMartStage* From, TMap<FName, TObjectPtr<UStaticMeshComponent>>& Out); // hull, doors, hatch and wheels, by name
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Why) override;
    bool Done() const { return Player ? bOver : Clock >= Reel.Length(); }
    void Skip() { bOver = true; Clock = Reel.Length(); }
    void Jump(float To) { Clock = FMath::Clamp(To, 0.f, Reel.Length()); Last = Clock; } // testing
    // For the HUD.
    bool Dark() const;
    const deubicho::FCard* Card(float& Age) const;
    const deubicho::FSay* Line() const;
    class UMediaTexture* Picture() const; // null when it is not a video
    bool Opened() const { return Clock > 0; }
    FString Caption() const;
    float Clock = 0, Holding = 0; // Holding: how long the skip key has been down
private:
    bool Project(); // false: there is no file to show
    void Run(float Dt);
    UPROPERTY() TObjectPtr<class UMediaPlayer> Player;
    UPROPERTY() TObjectPtr<class UMediaTexture> Screen;
    UPROPERTY() TObjectPtr<class UMediaSoundComponent> Sound;
    std::vector<deubicho::FSub> Subs;
    float Stuck = 0; // seconds without a new picture
    bool bOver = false;
    deubicho::FFilm Reel;
    float Last = -1;
    int32 Shown = -1; // the cut on screen
    UPROPERTY() TObjectPtr<AMartStage> Stage;
    UPROPERTY() TObjectPtr<class ACameraActor> Lens;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Troupe[5]; // the four and the Fiscal
    UPROPERTY() TObjectPtr<USpotLightComponent> Torches[4];
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Grips[4];
    UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Props;
    UPROPERTY() TArray<TObjectPtr<AActor>> Hidden; // what the title had standing there
    UPROPERTY() TArray<TObjectPtr<AActor>> Road; // slides under the van
    TArray<double> RoadAt;
    UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Beds; // everything that loops, until the place changes
    UPROPERTY() TObjectPtr<UAudioComponent> Tune;
    int32 Doing[5] = {-1, -1, -1, -1, -1};
    bool bStill[5] = {};
    int32 Subject = -1; // the face this cut is about
    FVector Reframe = FVector::ZeroVector;
    FVector Eyes(int32 Who) const;
    static FVector Origin(deubicho::EPlace Place);
    static FVector To(const deubicho::FSpot& S) { return FVector(S.x, S.y, S.z); }
    static UStaticMeshComponent* Piece(AActor* Owner, const AMartStage* From, FName Name, USceneComponent* Parent);
    UStaticMeshComponent* Prop(FName Name);
    void Frame(const deubicho::FCut& Cut, float In);
    // The opening, Rules/V4.h: steps, deeds, faces and gazes come from its tables, the rest is the same film as any other.
    bool bV4 = false, bInside = false;
    void Move4(int32 Who, deubicho::EPlace Place, bool bCut, float Dt);
    void Arrange4(deubicho::EPlace Place);
    void Frame4(int32 Cut, float In);
    void Light4(deubicho::EPlace Place);
    void Drive4();
    bool bShop = true;
    FTransform InHand(int32 Who, FName Bone) const; // where that bone took what was held at rest, in the world
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Things; // one for each line of V4::Things, made when first seen
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Glows;
    void Move(int32 Who, deubicho::EPlace Place, float Dt);
    void Arrange(deubicho::EPlace Place);
    void Cues();
    void Hush();
};
