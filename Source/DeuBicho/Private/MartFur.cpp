#include "MartFur.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GroomAsset.h"
#include "GroomBindingAsset.h"
#include "GroomBlueprintLibrary.h"
#include "GroomComponent.h"
#include "Materials/MaterialInterface.h"
#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "HairAttributes.h"
#include "HairDescription.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogMartFur, Log, All);

UGroomAsset* UMartFur::Grow(const FString& File, const FString& Folder, const FString& Name, USkeletalMesh* Body) {
#if WITH_EDITOR
    TArray<uint8> Raw;
    if (!FFileHelper::LoadFileToArray(Raw, *File) || Raw.Num() < 16 || FMemory::Memcmp(Raw.GetData(), "PELO1\0\0\0", 8) != 0) {
        UE_LOG(LogMartFur, Error, TEXT("PELO %s: arquivo ausente ou de outro tipo"), *File);
        return nullptr;
    }
    int32 Strands = 0, Points = 0;
    FMemory::Memcpy(&Strands, Raw.GetData() + 8, 4);
    FMemory::Memcpy(&Points, Raw.GetData() + 12, 4);
    if (Strands <= 0 || Points <= 0 || int64(Raw.Num()) != 16 + int64(Strands) * 28 + int64(Points) * 16) {
        UE_LOG(LogMartFur, Error, TEXT("PELO %s: tamanho nao bate (%d fios, %d pontos, %d bytes)"), *File, Strands, Points, Raw.Num());
        return nullptr;
    }
    const auto Num = [&Raw](int64 At) { float F; FMemory::Memcpy(&F, Raw.GetData() + At, 4); return F; };
    const int64 Knots = 16 + int64(Strands) * 4, Dyes = Knots + int64(Points) * 16;

    FHairDescription Coat;
    Coat.InitializeStrands(Strands);
    Coat.InitializeVertices(Points);
    int32 Next = 0;
    for (int32 s = 0; s < Strands; ++s) {
        int32 Count = 0;
        FMemory::Memcpy(&Count, Raw.GetData() + 16 + int64(s) * 4, 4);
        if (Count < 2 || Count > Points - Next) {
            UE_LOG(LogMartFur, Error, TEXT("PELO %s: fio %d com %d pontos"), *File, s, Count);
            return nullptr;
        }
        SetHairStrandAttribute<int>(Coat, FStrandID(s), HairAttribute::Strand::VertexCount, Count);
        const int64 Dye = Dyes + int64(s) * 24;
        const FVector3f Root(Num(Dye), Num(Dye + 4), Num(Dye + 8)), Tip(Num(Dye + 12), Num(Dye + 16), Num(Dye + 20));
        for (int32 k = 0; k < Count; ++k, ++Next) {
            const int64 At = Knots + int64(Next) * 16;
            SetHairVertexAttribute<FVector3f>(Coat, FVertexID(Next), HairAttribute::Vertex::Position, FVector3f(Num(At), Num(At + 4), Num(At + 8)));
            SetHairVertexAttribute<float>(Coat, FVertexID(Next), HairAttribute::Vertex::Width, 2 * Num(At + 12));
            SetHairVertexAttribute<FVector3f>(Coat, FVertexID(Next), HairAttribute::Vertex::Color, FMath::Lerp(Root, Tip, float(k) / (Count - 1)));
        }
    }
    if (Next != Points) {
        UE_LOG(LogMartFur, Error, TEXT("PELO %s: sobraram %d pontos"), *File, Points - Next);
        return nullptr;
    }

    const FString Path = Folder / (TEXT("G_") + Name);
    UPackage* Box = CreatePackage(*Path);
    Box->FullyLoad();
    UGroomAsset* Groom = FindObject<UGroomAsset>(Box, *(TEXT("G_") + Name));
    const bool bNew = !Groom;
    if (bNew) Groom = NewObject<UGroomAsset>(Box, *(TEXT("G_") + Name), RF_Public | RF_Standalone);
    Groom->SetNumGroup(1);
    Groom->CommitHairDescription(MoveTemp(Coat), EHairDescriptionType::Source);
    if (!Groom->CacheDerivedDatas()) {
        UE_LOG(LogMartFur, Error, TEXT("PELO %s: a Unreal recusou os fios"), *Name);
        return nullptr;
    }
    if (bNew) FAssetRegistryModule::AssetCreated(Groom);
    Box->MarkPackageDirty();
    FSavePackageArgs Args;
    Args.TopLevelFlags = RF_Public | RF_Standalone;
    const bool bSaved = UPackage::SavePackage(Box, Groom, *FPackageName::LongPackageNameToFilename(Path, FPackageName::GetAssetPackageExtension()), Args);
    const UGroomBindingAsset* Bond = Body ? UGroomBlueprintLibrary::CreateNewGroomBindingAssetWithPath(Folder / (TEXT("GB_") + Name), Groom, Body) : nullptr;
    UE_LOG(LogMartFur, Log, TEXT("PELO %s: %d fios, %d pontos, salvo %d, preso %d"), *Name, Strands, Points, bSaved, Bond != nullptr);
    return Groom;
#else
    return nullptr;
#endif
}

UGroomComponent* UMartFur::Wear(USkeletalMeshComponent* Body, const FString& Folder, const FString& Name, UMaterialInterface* Hair) {
    const auto At = [&Folder](const FString& N) { return Folder / N + TEXT(".") + N; };
    auto* Groom = LoadObject<UGroomAsset>(nullptr, *At(TEXT("G_") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
    auto* Bond = LoadObject<UGroomBindingAsset>(nullptr, *At(TEXT("GB_") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
    if (!Body || !Body->GetOwner() || !Groom) return nullptr;
    auto* Coat = NewObject<UGroomComponent>(Body->GetOwner(), NAME_None, RF_Transactional);
    Coat->SetupAttachment(Body);
    Coat->SetGroomAsset(Groom, Bond);
    if (Hair) Coat->SetMaterial(0, Hair);
    Body->GetOwner()->AddInstanceComponent(Coat); // so the editor saves it with the level
    Coat->RegisterComponent();
    return Coat;
}
