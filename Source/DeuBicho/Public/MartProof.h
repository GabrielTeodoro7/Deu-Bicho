#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MartProof.generated.h"

class AMartController;
class USkeletalMeshComponent;

// Console, "Prova": ten seconds of Sneaky acting, frame by frame out of Rules/Prova.h, over the clips she already has.
// On a test map it borrows the Sneaky that stands there. In the HappyMart it brings its own to the car park.
UCLASS(NotPlaceable, Transient)
class DEUBICHO_API AMartProof : public AActor {
    GENERATED_BODY()
public:
    AMartProof();
    static AMartProof* Begin(AMartController* For); // null, and the log says why, when there is no Sneaky
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Why) override;
private:
    void Act();
    void Shoot();
    UPROPERTY() TObjectPtr<AMartController> Viewer;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Her;
    UPROPERTY() TObjectPtr<AActor> Was; // what the player was looking at
    UPROPERTY() TObjectPtr<class ACameraActor> Lens;
    UPROPERTY() TArray<TObjectPtr<UObject>> Kept; // clips and sounds found on disk
    UPROPERTY() TArray<TObjectPtr<class UAudioComponent>> Beds;
    FTransform Ground; // the frame of the script, in this map
    float Clock = 0, Last = -1;
    int32 Doing = -1;
    UObject* Find(UClass* Kind, const FString& Folder, const TCHAR* Name);
};
