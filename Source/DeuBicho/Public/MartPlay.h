#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "MartPlay.generated.h"

class AHappyMartState;
class UAnimSequence;
class UAudioComponent;
class UCameraComponent;
class UMaterialInterface;
class USkeletalMesh;
class USkeletalMeshComponent;
class USoundBase;
class USpringArmComponent;
class UStaticMesh;
class UStaticMeshComponent;

// Smooths the server's grid cells into continuous motion. Presentation only.
struct FCellMover {
    FVector Pos = FVector::ZeroVector;
    int32 Cell = -1;
    double Since = 0;
    float Speed = 300, Yaw = 180, Phase = 0; // backs to the starting camera
    bool bMoving = false;
    void Tick(int32 Goal, double Now, float Dt);
};

// Placed in the level by mapa.py, one local copy per machine. It never decides gameplay.
UCLASS()
class DEUBICHO_API AMartStage : public AActor {
    GENERATED_BODY()
public:
    AMartStage();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    static FVector At(int32 Cell);

    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UStaticMesh>> Raccoon;
    UPROPERTY(EditAnywhere, Category="HappyMart") TArray<TObjectPtr<UStaticMesh>> Food;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Kit;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Fuse;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UStaticMesh> Door;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USkeletalMesh> Fiscal;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UAnimSequence> Walk;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UAnimSequence> Run;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<UMaterialInterface> Skin;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Ambience;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Chase;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Scream;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Step;
    UPROPERTY(EditAnywhere, Category="HappyMart") TObjectPtr<USoundBase> Pick;

    FRotator Look = FRotator(-14, -90, 0);
    int32 Me = -1;
    bool bCrouch = false;
    float Hurt = 0, Fear = 0;
private:
    UPROPERTY() TObjectPtr<USpringArmComponent> Arm;
    UPROPERTY() TObjectPtr<UCameraComponent> Camera;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Bodies;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Items;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> KitView;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> FuseView;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> DoorView;
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Guard;
    UPROPERTY() TObjectPtr<UAudioComponent> ChaseVoice;
    FCellMover Crew[4], GuardMove;
    const UAnimSequence* Playing = nullptr;
    int32 LastAlert = 0, LastStatus = 0, LastPack = 0;
    bool bLastPower = true;

    UStaticMeshComponent* Prop(UStaticMesh* Mesh, USceneComponent* Parent);
    void ShowCrew(const AHappyMartState& State, float Dt);
    void ShowGuard(const AHappyMartState& State, float Dt);
    void ShowItems(const AHappyMartState& State);
};

UCLASS()
class DEUBICHO_API AMartHUD : public AHUD {
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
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
