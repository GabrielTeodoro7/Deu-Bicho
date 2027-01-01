#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "MartFur.generated.h"

class UGroomAsset;
class UGroomComponent;
class USkeletalMesh;
class USkeletalMeshComponent;

// Real strands from Modelos/<Name>.pelo (written by Art/guaxinim). Editor only: the game loads the assets it leaves behind.
UCLASS()
class UMartFur : public UBlueprintFunctionLibrary {
    GENERATED_BODY()
public:
    /** Makes <Folder>/G_<Name> and its binding GB_<Name> to Body. Returns null and says why in the log if the file is bad. */
    UFUNCTION(BlueprintCallable, Category = "DeuBicho")
    static UGroomAsset* Grow(const FString& File, const FString& Folder, const FString& Name, USkeletalMesh* Body);
    /** Hangs the coat of Folder/Name on a body already in the world. */
    UFUNCTION(BlueprintCallable, Category = "DeuBicho")
    static UGroomComponent* Wear(USkeletalMeshComponent* Body, const FString& Folder, const FString& Name, class UMaterialInterface* Hair);
};
