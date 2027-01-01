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
#include "Components/StaticMeshComponent.h"
#include "Engine/ObjectLibrary.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/PackageName.h"
#include "Sound/SoundBase.h"

namespace Scene4 = deubicho::Prova;

AMartProof::AMartProof() {
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

AMartProof* AMartProof::Begin(AMartController* For, const FString& Who) {
    auto* Host = For ? For->GetWorld() : nullptr;
    if (!Host) return nullptr;
    int32 Hero = INDEX_NONE;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Scene4::Scenes)); ++i) if (Who.Equals(ANSI_TO_TCHAR(Scene4::Scenes[i].who), ESearchCase::IgnoreCase)) Hero = i;
    if (!Who.IsEmpty() && Hero == INDEX_NONE) { UE_LOG(LogTemp, Warning, TEXT("PROVA: nao conheco %s"), *Who); return nullptr; }
    if (For->Stage && Hero == INDEX_NONE) Hero = 2; // Sneaky was the first
    auto* P = Host->SpawnActor<AMartProof>();
    if (!P) return nullptr;
    P->Viewer = For;
    P->Was = For->GetViewTarget();
    if (For->Stage) {
        P->Script = &Scene4::Scenes[Hero];
        auto* Model = NewObject<USkeletalMeshComponent>(P);
        Model->SetSkeletalMesh(For->Stage->Raccoon);
        Model->SetupAttachment(P->GetRootComponent());
        Model->RegisterComponent();
        AMartRaccoon::Tailor(Model, Hero, For->Stage);
        Model->SetWorldLocationAndRotation(FVector(P->Script->x, P->Script->y - 12000, 0), FRotator(0, P->Script->facing - 90, 0)); // the car park; the model faces +Y
        P->Her = Model;
    } else for (TActorIterator<ASkeletalMeshActor> It(Host); It && !P->Her; ++It) { // without a name, whoever of the four stands there
        auto* Model = It->GetSkeletalMeshComponent();
        if (!Model->GetSkeletalMeshAsset()) continue;
        const FString Path = Model->GetSkeletalMeshAsset()->GetPathName();
        for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Scene4::Scenes)); ++i) if ((Hero == INDEX_NONE || Hero == i) && (Path.Contains(ANSI_TO_TCHAR(Scene4::Scenes[i].who)) || (!i && Path.Contains(TEXT("Guaxinim"))))) { P->Script = &Scene4::Scenes[i]; P->Her = Model; break; }
    }
    if (!P->Her) { UE_LOG(LogTemp, Warning, TEXT("PROVA: %s nao esta neste mapa"), Who.IsEmpty() ? TEXT("nenhum dos quatro") : *Who); P->Destroy(); return nullptr; }
    const FTransform Mark(FRotator(0, P->Script->facing, 0), FVector(P->Script->x, P->Script->y, 0)); // where he stands in the script
    P->Ground = Mark.Inverse() * FTransform(FRotator(0, P->Her->GetComponentRotation().Yaw + 90, 0), P->Her->GetComponentLocation(), FVector(P->Her->GetComponentScale().Z)); // the cameras keep their place around him, whatever his size
    P->Her->SetAnimInstanceClass(UMartAnim::StaticClass());
    P->Her->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    if (auto* A = Cast<UMartAnim>(P->Her->GetAnimInstance())) A->Loop(P->Clip(TEXT("Parado")), 1, .01f);
    for (const auto& Held : P->Script->props) if (Held.mesh) {
        const FName Bone(Held.bone);
        auto* Mesh = For->Stage ? For->Stage->Set(FName(Held.mesh)) : Cast<UStaticMesh>(P->Find(UStaticMesh::StaticClass(), TEXT("/Game/Modelos/Titulo"), ANSI_TO_TCHAR(Held.mesh)));
        if (!Mesh || P->Her->GetBoneIndex(Bone) == INDEX_NONE) { UE_LOG(LogTemp, Warning, TEXT("PROVA sem a peca %s"), ANSI_TO_TCHAR(Held.mesh)); P->Props.Add(nullptr); continue; }
        auto* Piece = NewObject<UStaticMeshComponent>(P);
        Piece->SetStaticMesh(Mesh);
        Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Piece->SetupAttachment(P->Her, Bone);
        Piece->SetRelativeTransform(FTransform(P->Her->GetSkeletalMeshAsset()->GetComposedRefPoseMatrix(Bone)).Inverse()); // sculpted on the body at rest
        Piece->RegisterComponent();
        P->Props.Add(Piece);
    }
    P->Lens = Host->SpawnActor<ACameraActor>();
    P->Lens->GetCameraComponent()->SetConstraintAspectRatio(false);
    For->SetViewTarget(P->Lens);
    P->Shoot();
    FApp::SetFixedDeltaTime(1. / Scene4::Fps); // every picture of the film, however long each takes to draw
    FApp::SetUseFixedTimeStep(true);
    UE_LOG(LogTemp, Display, TEXT("PROVA comeca: %s, %s, ossos do rosto: %s"), ANSI_TO_TCHAR(P->Script->who), *P->Her->GetSkeletalMeshAsset()->GetPathName(), P->Her->GetBoneIndex(TEXT("olhoE")) != INDEX_NONE ? TEXT("sim") : TEXT("nao"));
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

// The four share the clips of the first: a breed's own file brings none.
const UAnimSequence* AMartProof::Clip(const TCHAR* Name) {
    if (const auto* Have = Clips.Find(Name)) return *Have;
    const auto* Stage = Viewer ? Viewer->Stage.Get() : nullptr;
    const UAnimSequence* Found = Stage ? Stage->Clip(FName(Name)) : Cast<UAnimSequence>(Find(UAnimSequence::StaticClass(), TEXT("/Game/Modelos/Guaxinim"), Name));
    return Clips.Add(Name, Found);
}

void AMartProof::Act() {
    auto* A = Cast<UMartAnim>(Her->GetAnimInstance());
    if (!A) return;
    // Only the arms: the turns of head and chest in a clip would add to the script's.
    const auto& All = Script->gestures;
    int32 Now = 0;
    for (int32 i = 0; i < All.count; ++i) if (All.first[i].at <= Clock) Now = i;
    const auto& G = All.first[Now];
    const auto Second = [this](const Scene4::FGesture& Q, const UAnimSequence* From) { // a held pose still breathes
        const float T = Q.rate > 0 ? Q.from + Q.rate * (Clock - Q.at) : FMath::Max(0.f, Q.from + .05f * FMath::Sin(2.1f * Clock)), Long = From ? float(From->GetPlayLength()) : 0;
        return Long <= 0 ? 0.f : Q.rate > 0 ? FMath::Fmod(T, Long) : FMath::Min(T, Long);
    };
    A->Arms = Clip(ANSI_TO_TCHAR(G.clip));
    A->ArmsAt = Second(G, A->Arms);
    A->ArmsWeight = 1;
    const float Mix = Now ? deubicho::Smooth(0, FMath::Max(G.blend, .28f), Clock - G.at) : 1;
    A->ArmsMix = Mix;
    A->ArmsWere = Now ? Clip(ANSI_TO_TCHAR(All.first[Now - 1].clip)) : nullptr;
    A->ArmsWereAt = Now ? Second(All.first[Now - 1], A->ArmsWere) : 0;
    const auto& On = G.bone ? G : All.first[FMath::Max(0, Now - 1)]; // reaching for it, or letting go of it
    A->Touch.Power = G.bone ? Mix : Now && On.bone ? 1 - Mix : 0;
    if (On.bone) { A->Touch.Bone = FName(On.bone); A->Touch.Hand = On.hand; A->Touch.Offset = FVector(On.x, On.y, On.z); }
    for (int32 i = 0; i < Props.Num(); ++i) if (Props[i]) Props[i]->SetVisibility(Clock >= Script->props.first[i].at && Clock < Script->props.first[i].until);
    const auto At = [this](int32 Column) { return Script->At(Clock, Column); };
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
    const auto* Shot = Script->shots.first;
    for (const auto& S : Script->shots) if (S.at <= Clock) Shot = &S;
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
    if (!Script || !Her || !Lens) { Destroy(); return; }
    Clock += FMath::Min(Dt, .1f);
    if (Clock >= float(Scene4::Frames) / Scene4::Fps) { UE_LOG(LogTemp, Display, TEXT("PROVA acaba")); Destroy(); return; }
    Act();
    Shoot();
    const auto* Stage = Viewer ? Viewer->Stage.Get() : nullptr;
    for (const auto& S : Script->sounds) if (S.at > Last && S.at <= Clock) {
        const FString Name(ANSI_TO_TCHAR(S.name));
        auto* What = Stage ? Stage->Noise(*Name) : Cast<USoundBase>(Find(USoundBase::StaticClass(), TEXT("/Game/Modelos/") + Name, *Name));
        if (What) Beds.Add(UGameplayStatics::SpawnSound2D(this, What, S.volume));
    }
    Last = Clock;
}

void AMartProof::EndPlay(const EEndPlayReason::Type Why) {
    FApp::SetUseFixedTimeStep(false);
    for (auto& B : Beds) if (B) B->Stop();
    if (Her) if (auto* A = Cast<UMartAnim>(Her->GetAnimInstance())) { A->bScripted = false; A->Lively = {}; A->Gaze = A->GazeUp = A->ArmsWeight = 0; A->ArmsMix = 1; A->Touch = {}; A->Arms = A->ArmsWere = nullptr; }
    if (Lens) Lens->Destroy();
    if (Viewer && Why == EEndPlayReason::Destroyed) {
        if (IsValid(Was)) Viewer->SetViewTarget(Was);
        if (Viewer->bFilm) Viewer->Filmar();
    }
    Super::EndPlay(Why);
}
