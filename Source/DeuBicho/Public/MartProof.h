#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MartProof.generated.h"

class AMartController;
class UAnimSequence;
class UStaticMeshComponent;
namespace deubicho { namespace Prova { struct FScene; } }
class USkeletalMeshComponent;

// Console, "Prova Bandit": ten seconds of one of the four acting, frame by frame out of Rules/Prova.h, with the arms of the clips they share.
// On a test map it borrows whoever stands there. In the HappyMart it brings its own to the car park.
UCLASS(NotPlaceable, Transient)
class DEUBICHO_API AMartProof : public AActor {
    GENERATED_BODY()
public:
    AMartProof();
    static AMartProof* Begin(AMartController* For, const FString& Who = FString()); // null, and the log says why, when he is not there
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Why) override;
private:
    void Act();
    void Shoot();
    UPROPERTY() TObjectPtr<AMartController> Viewer;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Her;
    UPROPERTY() TObjectPtr<AActor> Was; // what the player was looking at
    UPROPERTY() TObjectPtr<class ACameraActor> Lens;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Props; // in the order of the script
    UPROPERTY() TArray<TObjectPtr<UObject>> Kept; // clips and sounds found on disk
    UPROPERTY() TArray<TObjectPtr<class UAudioComponent>> Beds;
    FTransform Ground; // the frame of the script, in this map
    float Clock = 0, Last = -1;
    const deubicho::Prova::FScene* Script = nullptr;
    TMap<FString, const UAnimSequence*> Clips; // Kept holds them
    const UAnimSequence* Clip(const TCHAR* Name);
    UObject* Find(UClass* Kind, const FString& Folder, const TCHAR* Name);
};
