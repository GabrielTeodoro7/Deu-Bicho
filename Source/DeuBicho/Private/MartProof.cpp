#include "MartProof.h"
#include "HappyMartState.h"
#include "MartFace.h"
#include "MartPlay.h"
#include "MartRaccoon.h"
#include "Rules/Prova.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/ObjectLibrary.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "Sound/SoundBase.h"

namespace Scene4 = deubicho::Prova;

AMartProof::AMartProof() {
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

AMartProof* AMartProof::Begin(AMartController* For) {
    auto* Host = For ? For->GetWorld() : nullptr;
    if (!Host) return nullptr;
    auto* P = Host->SpawnActor<AMartProof>();
    if (!P) return nullptr;
    P->Viewer = For;
    P->Was = For->GetViewTarget();
    const FTransform Mark(FRotator(0, Scene4::Facing, 0), FVector(Scene4::X, Scene4::Y, 0)); // where she stands in the script
    if (For->Stage) {
        auto* Model = NewObject<USkeletalMeshComponent>(P);
        Model->SetSkeletalMesh(For->Stage->Raccoon);
        Model->SetupAttachment(P->GetRootComponent());
        Model->RegisterComponent();
        AMartRaccoon::Tailor(Model, 2, For->Stage);
        const FVector Yard(0, -12000, 0);
        Model->SetWorldLocationAndRotation(Yard + Mark.GetLocation(), FRotator(0, Scene4::Facing - 90, 0)); // the model faces +Y
        P->Ground = FTransform(Yard);
        P->Her = Model;
    } else for (TActorIterator<ASkeletalMeshActor> It(Host); It; ++It) {
        auto* Model = It->GetSkeletalMeshComponent();
        if (!Model->GetSkeletalMeshAsset() || !Model->GetSkeletalMeshAsset()->GetPathName().Contains(TEXT("Sneaky"))) continue;
        P->Her = Model;
        const FTransform Here(FRotator(0, Model->GetComponentRotation().Yaw + 90, 0), Model->GetComponentLocation());
        P->Ground = Mark.Inverse() * Here; // the cameras keep their place around her
        break;
    }
    if (!P->Her) { UE_LOG(LogTemp, Warning, TEXT("PROVA: nenhuma Sneaky neste mapa")); P->Destroy(); return nullptr; }
    P->Her->SetAnimInstanceClass(UMartAnim::StaticClass());
    P->Her->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    P->Lens = Host->SpawnActor<ACameraActor>();
    P->Lens->GetCameraComponent()->SetConstraintAspectRatio(false);
    For->SetViewTarget(P->Lens);
    P->Shoot();
    UE_LOG(LogTemp, Display, TEXT("PROVA comeca: %s, ossos do rosto: %s"), *P->Her->GetSkeletalMeshAsset()->GetPathName(), P->Her->GetBoneIndex(TEXT("olhoE")) != INDEX_NONE ? TEXT("sim") : TEXT("nao"));
    return P;
}

// The stage has lists. A test map only has folders: the shortest name that ends like this one.
UObject* AMartProof::Find(UClass* Kind, const FString& Folder, const TCHAR* Name) {
    auto* Library = UObjectLibrary::CreateLibrary(Kind, false, GIsEditor);
    Library->LoadAssetDataFromPath(Folder);
    Library->LoadAssetsFromAssetData();
    TArray<UObject*> All;
    Library->GetObjects(All);
    UObject* Best = nullptr;
    for (UObject* O : All) if (O && O->GetName().EndsWith(Name) && (!Best || O->GetName().Len() < Best->GetName().Len())) Best = O;
    if (Best) Kept.Add(Best); else UE_LOG(LogTemp, Warning, TEXT("PROVA sem %s em %s"), Name, *Folder);
    return Best;
}

void AMartProof::Act() {
    auto* A = Cast<UMartAnim>(Her->GetAnimInstance());
    if (!A) return;
    const auto* Stage = Viewer ? Viewer->Stage.Get() : nullptr;
    int32 Now = 0;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Scene4::Gestures)); ++i) if (Scene4::Gestures[i].at <= Clock) Now = i;
    if (Now != Doing) {
        const auto& G = Scene4::Gestures[Now];
        const FString Name(ANSI_TO_TCHAR(G.clip));
        const auto* Clip = Stage ? Stage->Clip(FName(*Name)) : Cast<UAnimSequence>(Find(UAnimSequence::StaticClass(), FPackageName::GetLongPackagePath(Her->GetSkeletalMeshAsset()->GetOutermost()->GetName()), *Name));
        const float Blend = Doing < 0 ? .01f : G.once ? .1f : .4f;
        if (G.once) A->Once(Clip, 1, Blend); else A->Loop(Clip, 1, Blend);
        Doing = Now;
    }
    const auto At = [this](int32 Column) { return Scene4::At(Clock, Column); };
    A->bScripted = true;
    auto& L = A->Lively;
    for (int32 s = 0; s < 2; ++s) {
        L.Lid[s] = At(Scene4::palpE + s);
        L.Mask.brow[s] = At(Scene4::sobrE_cm + s);
        L.Mask.tilt[s] = At(Scene4::sobrE_gira + s);
        L.Mask.ear[s] = At(Scene4::orelhaE + s);
        L.Mask.corner[s] = At(Scene4::cantoE_cm + s);
    }
    L.Mask.down = L.Flop = L.Wide = 0;
    L.Jaw = At(Scene4::boca);
    L.Pucker = At(Scene4::bico);
    // The script turns to her left and leans forward; the bones turn to her right and lean back.
    const auto Tremor = deubicho::Drift(Clock);
    L.EyeX = -At(Scene4::olhos_giro) + Tremor.x;
    L.EyeY = At(Scene4::olhos_sobe) + Tremor.y;
    A->Gaze = -At(Scene4::cabeca_giro);
    A->GazeUp = -At(Scene4::cabeca_inclina);
    L.Tip = At(Scene4::cabeca_tomba);
    L.ChestTurn = -At(Scene4::peito_giro);
    L.ChestNod = -At(Scene4::peito_inclina);
    L.HipsTurn = -At(Scene4::quadril_giro);
    L.Chest = 3 * At(Scene4::respira);
    L.Rise = At(Scene4::raiz_cm);
    L.Shrug = At(Scene4::ombros_cm);
    for (int32 i = 0; i < 4; ++i) { L.Tail[i] = At(Scene4::rabo1_giro + 2 * i); L.Lift[i] = -At(Scene4::rabo1_sobe + 2 * i); }
}

void AMartProof::Shoot() {
    const auto* Shot = &Scene4::Shots[0];
    for (const auto& S : Scene4::Shots) if (S.at <= Clock) Shot = &S;
    const float K = deubicho::Smooth(Shot->still, Shot->until, Clock);
    const auto Mix = [&](const float (&From)[3], const float (&To)[3]) { return Ground.TransformPosition(FMath::Lerp(FVector(From[0], From[1], From[2]), FVector(To[0], To[1], To[2]), K)); };
    const FVector Place = Mix(Shot->from, Shot->to);
    Lens->SetActorLocationAndRotation(Place, (Mix(Shot->look, Shot->look2) - Place).Rotation());
    auto* C = Lens->GetCameraComponent();
    C->SetFieldOfView(Shot->fov);
    auto& Look = C->PostProcessSettings;
    Look.bOverride_DepthOfFieldFocalDistance = Look.bOverride_DepthOfFieldFstop = Look.bOverride_DepthOfFieldSensorWidth = true;
    const bool bEyed = Her->GetBoneIndex(TEXT("olhoE")) != INDEX_NONE;
    Look.DepthOfFieldFocalDistance = FMath::Max(10.f, float(FVector::Dist(Place, Her->GetSocketLocation(bEyed ? TEXT("olhoE") : TEXT("cabeca")))));
    Look.DepthOfFieldFstop = Shot->stop;
    Look.DepthOfFieldSensorWidth = 36;
    if (Shot->at > Last && Shot->at <= Clock && Viewer && Viewer->PlayerCameraManager) Viewer->PlayerCameraManager->SetGameCameraCutThisFrame();
}

void AMartProof::Tick(float Dt) {
    Super::Tick(Dt);
    if (!Her || !Lens) { Destroy(); return; }
    Clock += FMath::Min(Dt, .1f);
    if (Clock >= float(Scene4::Frames) / Scene4::Fps) { UE_LOG(LogTemp, Display, TEXT("PROVA acaba")); Destroy(); return; }
    Act();
    Shoot();
    const auto* Stage = Viewer ? Viewer->Stage.Get() : nullptr;
    for (const auto& S : Scene4::Sounds) if (S.at > Last && S.at <= Clock) {
        const FString Name(ANSI_TO_TCHAR(S.name));
        auto* What = Stage ? Stage->Noise(*Name) : Cast<USoundBase>(Find(USoundBase::StaticClass(), TEXT("/Game/Modelos/") + Name, *Name));
        if (What) Beds.Add(UGameplayStatics::SpawnSound2D(this, What, S.volume));
    }
    Last = Clock;
}

void AMartProof::EndPlay(const EEndPlayReason::Type Why) {
    for (auto& B : Beds) if (B) B->Stop();
    if (Her) if (auto* A = Cast<UMartAnim>(Her->GetAnimInstance())) { A->bScripted = false; A->Lively = {}; A->Gaze = A->GazeUp = 0; }
    if (Lens) Lens->Destroy();
    if (Viewer && Why == EEndPlayReason::Destroyed) {
        if (IsValid(Was)) Viewer->SetViewTarget(Was);
        if (Viewer->bFilm) Viewer->Filmar();
    }
    Super::EndPlay(Why);
}
