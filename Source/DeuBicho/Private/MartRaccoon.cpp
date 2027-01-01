#include "MartRaccoon.h"
#include "MartFur.h"
#include "GroomAsset.h"
#include "GroomComponent.h"
#include "Misc/PackageName.h"
#include "MartYard.h"
#include "HappyMartState.h"
#include "MartPlay.h"
#include "Rules/Bodies.h"
#include "Rules/Buddy.h"
#include "Rules/Script.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"
#include "Net/VoiceConfig.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "UObject/UObjectIterator.h"

using FMart = deubicho::HappyMart;
using EStatus = ECrewStatus;
static float Beam = 1000000;
static FAutoConsoleVariableRef CVarBeam(TEXT("deu.Facho"), Beam, TEXT("Força da lanterna."));
static float Bounce = 5000;
static FAutoConsoleVariableRef CVarBounce(TEXT("deu.Reflexo"), Bounce, TEXT("Luz da lanterna que volta para a propria mao."));
static float Outside = -1, TryFear = -1, TryTired = -1, TryHurt = -1; // testing, below 0 is off: his own body from outside, from that many degrees around him, and moods without the night's leave
static FAutoConsoleVariableRef CVarOutside(TEXT("deu.Fora"), Outside, TEXT("Teste: ve o proprio guaxinim de fora, deste angulo (0 tras, 90 lado, 180 frente)."));
static int32 Behind = 0;
static FAutoConsoleVariableRef CVarBehind(TEXT("deu.Terceira"), Behind, TEXT("1: joga em terceira pessoa, por cima do ombro. Tecla O."));
static float Bright = .7f, PeltLight = 4500, PawLight = 5000, StepBack = 1;
static FAutoConsoleVariableRef CVarLens(TEXT("deu.Longe"), StepBack, TEXT("Teste: quantas vezes mais longe fica a camera de deu.Fora."));
static FAutoConsoleVariableRef CVarFur(TEXT("deu.Pelo"), PeltLight, TEXT("Luz que so os guaxinins recebem, do lado de quem olha."));
static FAutoConsoleVariableRef CVarPalm(TEXT("deu.Palma"), PawLight, TEXT("Luz das proprias patas em primeira pessoa."));
static FAutoConsoleVariableRef CVarBright(TEXT("deu.Claro"), Bright, TEXT("Terceira pessoa: exposicao a mais."));
static bool Shown() { return Outside >= 0 || Behind != 0; } // whoever plays sees his own body
static int32 Whom = -1, TryFault = -1, TryLamp = -1;
static FAutoConsoleVariableRef CVarTryLamp(TEXT("deu.Lanterna"), TryLamp, TEXT("Teste: as lanternas: -1 normal, 0 apagadas, 1 acesas."));
static FAutoConsoleVariableRef CVarTryFault(TEXT("deu.Falha"), TryFault, TEXT("Teste: a lanterna falha agora: 0 pisca, 1 enfraquece, 2 morre e leva um tapa."));
static FAutoConsoleVariableRef CVarWhom(TEXT("deu.Quem"), Whom, TEXT("Teste: com deu.Fora, a camera acompanha este heroi (0 a 3)."));
static FAutoConsoleVariableRef CVarTryFear(TEXT("deu.Medo"), TryFear, TEXT("Teste: medo de 0 a 1."));
static FAutoConsoleVariableRef CVarTryTired(TEXT("deu.Cansaco"), TryTired, TEXT("Teste: cansaco de 0 a 1."));
static FAutoConsoleVariableRef CVarTryHurt(TEXT("deu.Ferido"), TryHurt, TEXT("Teste: manca de 0 a 1."));
static int32 TryMania = 0, TrySign = 0, TryFright = 0; // testing, 0 is off; each goes back to 0 once it has been done
static FAutoConsoleVariableRef CVarTryMania(TEXT("deu.Mania"), TryMania, TEXT("Teste: mania agora: 1 lava as patas, 2 conta e erra, 3 tamborila na lanterna, 4 arruma o bone, 5 a do personagem."));
static FAutoConsoleVariableRef CVarTrySign(TEXT("deu.Gesto"), TrySign, TEXT("Teste: gesto agora, pelo servidor: 1 joinha, 2 aponta, 3 acena, 4 psiu, 5 conta 3-2-1."));
static FAutoConsoleVariableRef CVarTryFright(TEXT("deu.Tapa"), TryFright, TEXT("Teste: 1: o susto das patas no rosto."));
static float PawSize = .6f, PawAhead = 9, PawDrop = 3; // they were half of the picture: smaller, and as far away as before, so smaller on the screen too
static FAutoConsoleVariableRef CVarPawSize(TEXT("deu.PataTamanho"), PawSize, TEXT("Patas em primeira pessoa: tamanho."));
static FAutoConsoleVariableRef CVarPawAhead(TEXT("deu.PataFrente"), PawAhead, TEXT("Patas em primeira pessoa: cm para a frente."));
static FAutoConsoleVariableRef CVarPawDrop(TEXT("deu.PataDesce"), PawDrop, TEXT("Patas em primeira pessoa: cm para baixo."));
static float GripX = 22, GripY = 13, GripZ = -12; // where the middle of the fist rests: centimetres from the eyes, forward, right, up
static FAutoConsoleVariableRef CVarGripX(TEXT("deu.MaoX"), GripX, TEXT("Mao da lanterna, para a frente (cm)."));
static FAutoConsoleVariableRef CVarGripY(TEXT("deu.MaoY"), GripY, TEXT("Mao da lanterna, para a direita (cm)."));
static FAutoConsoleVariableRef CVarGripZ(TEXT("deu.MaoZ"), GripZ, TEXT("Mao da lanterna, para cima (cm)."));
static bool Down(int32 S) { return S == int32(EStatus::Downed) || S == int32(EStatus::Bleeding); }
static bool Upright(int32 S) { return S == int32(EStatus::Healthy) || S == int32(EStatus::Wounded) || S == int32(EStatus::Recovered); }

// ---------------------------------------------------------------- animation
struct FMartAnimProxy : public FAnimInstanceProxy {
    explicit FMartAnimProxy(UAnimInstance* Owner) : FAnimInstanceProxy(Owner) {}
    TArray<UMartAnim::FLayer> Layers;
    float ArmsWeight = 0, ArmsAt = 0, Gaze = 0, GazeUp = 0;
    UMartAnim::FLively Lively;
    // The bones of a face, found once per model. E is his left.
    enum EPart { EyeE, EyeD, LidE, LidD, BrowE, BrowD, EarE, EarD, CornerE, CornerD, LipE, LipD, ArmE, ArmD, Hips, Phones, Pack, CordE, CordD, CordE2, CordD2, Parts };
    int32 Spot[Parts];
    FQuat Rest[Parts]; // how each stands in the bind pose, in the space of the body
    FTransform Above[Parts]; // and its parent
    float Half[Parts]; // which half of the face, by where the bone really is
    const void* Known = nullptr;
    int32 KnownBones = -1;
    float LidShut = 65;
    bool bFace = false;
    void Learn(const FBoneContainer& Container) {
        if (Known == Container.GetAsset() && KnownBones == Container.GetCompactPoseNumBones()) return;
        Known = Container.GetAsset();
        KnownBones = Container.GetCompactPoseNumBones();
        bFace = false;
        static const FName Names[Parts] = {TEXT("olhoE"), TEXT("olhoD"), TEXT("palpE"), TEXT("palpD"), TEXT("sobrE"), TEXT("sobrD"), TEXT("orelhaE"), TEXT("orelhaD"), TEXT("cantoE"), TEXT("cantoD"), TEXT("bocaE"), TEXT("bocaD"), TEXT("bracoE"), TEXT("bracoD"), TEXT("quadril"), TEXT("fones"), TEXT("mochila"), TEXT("cordaoE"), TEXT("cordaoD"), TEXT("cordaoE2"), TEXT("cordaoD2")};
        for (int32 i = 0; i < Parts; ++i) {
            Spot[i] = INDEX_NONE;
            const int32 Index = Container.GetPoseBoneIndexForBoneName(Names[i]);
            if (Index == INDEX_NONE) continue;
            const FCompactPoseBoneIndex B = Container.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
            if (B.GetInt() == INDEX_NONE) continue;
            Above[i] = FTransform::Identity;
            for (FCompactPoseBoneIndex P = Container.GetParentBoneIndex(B); P.GetInt() != INDEX_NONE; P = Container.GetParentBoneIndex(P)) Above[i] = Above[i] * Container.GetRefPoseTransform(P);
            const FTransform Whole = Container.GetRefPoseTransform(B) * Above[i];
            Rest[i] = Whole.GetRotation();
            Half[i] = Whole.GetLocation().X < 0 ? -1.f : 1.f;
            Spot[i] = B.GetInt();
            bFace = true;
        }
        static const FName Bones[Joints] = {TEXT("quadril"), TEXT("peito"), TEXT("cabeca"), TEXT("bracoE"), TEXT("antebracoE"), TEXT("maoE"), TEXT("bracoD"), TEXT("antebracoD"), TEXT("maoD"), TEXT("coxaE"), TEXT("canelaE"), TEXT("peE"), TEXT("coxaD"), TEXT("canelaD"), TEXT("peD"), TEXT("coluna"), TEXT("rabo1"), TEXT("rabo2"), TEXT("rabo3"), TEXT("rabo4")};
        bJoints = true;
        for (int32 i = 0; i < Joints; ++i) bJoints &= (Joint[i] = Locate(Container, Bones[i], Stand[i])) != INDEX_NONE;
        Digits(Container);
    }
    void Digits(const FBoneContainer& Container) {
        bFingers = true;
        for (int32 s = 0; s < 2; ++s) for (int32 i = 0; i < 10; ++i) {
            const TCHAR* Side = s ? TEXT("D") : TEXT("E");
            const FString Name = i < 8 ? FString::Printf(TEXT("dedo%d%s%d"), i / 2, Side, i % 2 + 1) : FString::Printf(TEXT("polegar%s%d"), Side, i - 7);
            bFingers &= (Finger[s][i] = Locate(Container, FName(*Name), Knuckle[s][i])) != INDEX_NONE;
        }
    }
    // Axes and distances of the body at rest: they turn with the head.
    void Twist(FPoseContext& Out, int32 Part, const FVector& Axis, float Degrees) const {
        if (Spot[Part] == INDEX_NONE || FMath::Abs(Degrees) < .05f) return;
        FTransform& T = Out.Pose[FCompactPoseBoneIndex(Spot[Part])];
        T.SetRotation(T.GetRotation() * FQuat(Rest[Part].UnrotateVector(Axis), FMath::DegreesToRadians(Degrees)));
    }
    void Slide(FPoseContext& Out, int32 Part, const FVector& By) const {
        if (Spot[Part] != INDEX_NONE && !By.IsZero()) Out.Pose[FCompactPoseBoneIndex(Spot[Part])].AddToTranslation(Above[Part].InverseTransformVector(By));
    }
    void Express(FPoseContext& Out) const {
        const auto& M = Lively.Mask;
        const FVector X = FVector::ForwardVector, Y = FVector::RightVector, Z = FVector::UpVector; // the model looks along +Y
        for (int32 s = 0; s < 2; ++s) {
            Twist(Out, EyeE + s, Z, Lively.EyeX);
            Twist(Out, EyeE + s, X, Lively.EyeY - M.down);
            Twist(Out, LidE + s, X, -LidShut * Lively.Lid[s]);
            Slide(Out, BrowE + s, Z * M.brow[s]);
            Twist(Out, BrowE + s, Y, M.tilt[s] * Half[BrowE + s]);
            Twist(Out, EarE + s, X, FMath::Clamp(M.ear[s] + Lively.Flop, -Lively.EarFront, Lively.EarBack));
            Slide(Out, CornerE + s, Z * M.corner[s] + X * ((FMath::Max(0.f, M.corner[s]) * .4f + .4f * Lively.Wide - 2.2f * Lively.Pucker) * Half[CornerE + s]) + Y * (.5f * Lively.Pucker));
            Slide(Out, LipE + s, X * (-1.2f * Lively.Pucker * Half[LipE + s]) + Y * (.8f * Lively.Pucker));
            Slide(Out, ArmE + s, Z * Lively.Shrug);
        }
        Slide(Out, Hips, Z * Lively.Rise);
        // What he wears hangs from him: strings swing off the chest, never into it; phones and backpack hop and settle.
        for (int32 s = 0; s < 4; ++s) {
            Twist(Out, CordE + s, X, FMath::Max(0.f, Lively.Hang.Y));
            Twist(Out, CordE + s, Y, Lively.Hang.X);
        }
        Slide(Out, Phones, Z * FMath::Max(0.f, Lively.Hang.Z) * .5f);
        Twist(Out, Phones, X, Lively.Hang.Z * 2);
        Slide(Out, Pack, Z * Lively.Hang.Z * .6f);
        Twist(Out, Pack, X, Lively.Hang.Z * 1.5f);
    }
    const UAnimSequence* Arms = nullptr;
    const UAnimSequence* ArmsWere = nullptr;
    float ArmsWereAt = 0, ArmsMix = 1, Since = 0;
    UMartAnim::FTouch Touch;
    int32 Build = INDEX_NONE;
    // The solid body: Rules/Limbs.h, fed with the bones as they stand.
    enum EJoint { Pelvis, Chest, Head, UpperE, ForeE, HandE, UpperD, ForeD, HandD, ThighE, ShinE, FootE, ThighD, ShinD, FootD, Spine, Tail1, Tail2, Tail3, Tail4, Joints };
    int32 Finger[2][10]; // dedos.py: index to little and the thumb, two bones each
    FTransform Knuckle[2][10];
    bool bFingers = false;
    int32 Joint[Joints];
    FTransform Stand[Joints];
    bool bJoints = false;
    deubicho::Limbs::FSpring Ease[2][3];
    deubicho::Limbs::FHold Hold;
    static int32 Locate(const FBoneContainer& Container, FName Name, FTransform& Whole) {
        const int32 Index = Container.GetPoseBoneIndexForBoneName(Name);
        if (Index == INDEX_NONE) return INDEX_NONE;
        const FCompactPoseBoneIndex B = Container.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
        if (B.GetInt() == INDEX_NONE) return INDEX_NONE;
        Whole = Container.GetRefPoseTransform(B);
        for (FCompactPoseBoneIndex P = Container.GetParentBoneIndex(B); P.GetInt() != INDEX_NONE; P = Container.GetParentBoneIndex(P)) Whole = Whole * Container.GetRefPoseTransform(P);
        return B.GetInt();
    }
    void Contain(FPoseContext& Out) {
        namespace L = deubicho::Limbs;
        const float Step = Since;
        Since = 0;
        if (!bJoints || Build < 0) return;
        const auto& Body = L::Bodies[Build];
        FCSPose<FCompactPose> World;
        World.InitPose(Out.Pose);
        FTransform Now[Joints];
        for (int32 i = 0; i < Joints; ++i) Now[i] = World.GetComponentSpaceTransform(FCompactPoseBoneIndex(Joint[i]));
        const auto In = [](const FVector& P) { return L::V{float(P.X), float(P.Y), float(P.Z)}; };
        const auto Back = [](const L::V& P) { return FVector(P.x, P.y, P.z); };
        const auto Frame = [&](int32 J) {
            const FTransform T = Stand[J].Inverse() * Now[J];
            return L::FFrame{In(T.TransformVectorNoScale(FVector::ForwardVector)), In(T.TransformVectorNoScale(FVector::RightVector)), In(T.TransformVectorNoScale(FVector::UpVector)), In(T.GetTranslation())};
        };
        L::FPose Pose;
        Pose.hips = Frame(Pelvis); Pose.chest = Frame(Chest); Pose.head = Frame(Head);
        for (int32 s = 0; s < 2; ++s) for (int32 i = 0; i < 3; ++i) Pose.leg[s][i] = In(Now[ThighE + 3 * s + i].GetTranslation());
        L::FArm Was[2], Arm[2];
        for (int32 s = 0; s < 2; ++s) {
            const int32 J = UpperE + 3 * s;
            const FVector Tip = (Stand[J + 2].Inverse() * Now[J + 2]).TransformPosition(FVector(s ? -Body.tip[0] : Body.tip[0], Body.tip[1], Body.tip[2]));
            Arm[s] = Was[s] = {In(Now[J].GetTranslation()), In(Now[J + 1].GetTranslation()), In(Now[J + 2].GetTranslation()), In(Tip)};
            // They follow the chest, a little late.
            const float Upper = L::Long(Arm[s].elbow - Arm[s].shoulder), Fore = L::Long(Arm[s].wrist - Arm[s].elbow), Hand = L::Long(Arm[s].tip - Arm[s].wrist);
            L::V* const Points[] = {&Arm[s].elbow, &Arm[s].wrist, &Arm[s].tip};
            for (int32 i = 0; i < 3; ++i) *Points[i] = Pose.chest.Out(Ease[s][i].Step(Pose.chest.In(*Points[i]), Step, 26));
            Arm[s].tip = Arm[s].wrist + L::Unit(Arm[s].tip - Arm[s].wrist) * Hand;
            L::Reach(Arm[s], Upper, Fore, Arm[s].elbow);
        }
        if (Touch.Power > .01f) {
            FTransform AtRest;
            const int32 On = Locate(Out.Pose.GetBoneContainer(), Touch.Bone, AtRest);
            if (On != INDEX_NONE) L::Touch(Arm[Touch.Hand & 1], In((AtRest.Inverse() * World.GetComponentSpaceTransform(FCompactPoseBoneIndex(On))).TransformPosition(AtRest.GetTranslation() + Touch.Offset)), Touch.Power);
        }
        const FQuat Trunk = Now[Chest].GetRotation() * Stand[Chest].GetRotation().Inverse();
        for (int32 s = 0; s < 2; ++s) if (Life.power[s] > .01f) { // what the paws are doing by themselves, on top of the walk
            const float Hand = L::Long(Arm[s].tip - Arm[s].wrist), Upper = L::Long(Arm[s].elbow - Arm[s].shoulder), Fore = L::Long(Arm[s].wrist - Arm[s].elbow);
            const L::V Way = L::Unit(Arm[s].tip - Arm[s].wrist) * (1 - Life.power[s]) + Pose.chest.Turn(In(Pointing(s))) * Life.power[s];
            Arm[s].wrist = Arm[s].wrist + (Pose.chest.Out(In(WristAt(s))) - Arm[s].wrist) * Life.power[s];
            Arm[s].tip = Arm[s].wrist + L::Unit(Way) * Hand;
            L::Reach(Arm[s], Upper, Fore, Arm[s].elbow);
        }
        Hold.Step(Body, Pose, Arm, Step);
        Settle(Out, World, Now, Was, Arm);
        for (int32 s = 0; s < 2; ++s) if (Life.power[s] > .01f) Swivel(Out, s, Trunk * Facing(s), Life.power[s]);
    }
    deubicho::FPawsOut Life; // Rules/Paws.h counts forward, right, up from the eyes; the model looks along +Y with his left on +X
    static FVector ToBody(const deubicho::Limbs::V& P) { return FVector(-P.y, P.x, P.z); }
    FVector WristAt(int32 s) const { const auto& P = Life.paw[s].pos; return UMartAnim::Neck() + FVector(-P[1], P[0], P[2]); }
    FVector Pointing(int32 s) const { deubicho::Limbs::V Along4, Palm4; deubicho::FPaws::Axes(s, Life.paw[s].rot, Along4, Palm4); return ToBody(Along4); }
    // The axes of a hand at rest: towards the thumb, along the fingers, out of the palm.
    void Rested(int32 s, FVector& Thumb4, FVector& Along4, FVector& Palm4) const {
        UMartAnim::Fist(Stand[HandE + 3 * s].GetLocation(), Knuckle[s][0].GetLocation(), Knuckle[s][6].GetLocation(), Thumb4, Along4, Palm4);
        if (!s) Palm4 = -Palm4; // Fist is the right one
    }
    FQuat Facing(int32 s) const {
        if (!bFingers) return Stand[HandE + 3 * s].GetRotation();
        deubicho::Limbs::V Along4, Palm4;
        deubicho::FPaws::Axes(s, Life.paw[s].rot, Along4, Palm4);
        FVector T, F, P;
        Rested(s, T, F, P);
        return FRotationMatrix::MakeFromXZ(ToBody(Along4), ToBody(Palm4)).ToQuat() * FRotationMatrix::MakeFromXZ(F, P).ToQuat().Inverse() * Stand[HandE + 3 * s].GetRotation();
    }
    // A hand to where it should face, in the space of the body.
    void Swivel(FPoseContext& Out, int32 s, const FQuat& Want, float How) const {
        if (!bFingers) return;
        FCSPose<FCompactPose> World;
        World.InitPose(Out.Pose);
        const FCompactPoseBoneIndex B(Joint[HandE + 3 * s]);
        const FQuat Now = World.GetComponentSpaceTransform(B).GetRotation(), Fore = World.GetComponentSpaceTransform(Out.Pose.GetParentBoneIndex(B)).GetRotation();
        Out.Pose[B].SetRotation((Fore.Inverse() * FQuat::Slerp(Now, Want, How)).GetNormalized());
    }
    // The bones follow where the arms went.
    void Settle(FPoseContext& Out, FCSPose<FCompactPose>& World, const FTransform (&Now)[Joints], const deubicho::Limbs::FArm (&Was)[2], const deubicho::Limbs::FArm (&Arm)[2]) const {
        const auto Back = [](const deubicho::Limbs::V& P) { return FVector(P.x, P.y, P.z); };
        for (int32 s = 0; s < 2; ++s) {
            const int32 J = UpperE + 3 * s;
            const FQuat A = FQuat::FindBetweenVectors(Back(Was[s].elbow - Was[s].shoulder), Back(Arm[s].elbow - Arm[s].shoulder)) * Now[J].GetRotation();
            const FQuat F = FQuat::FindBetweenVectors(Back(Was[s].wrist - Was[s].elbow), Back(Arm[s].wrist - Arm[s].elbow)) * Now[J + 1].GetRotation();
            const FQuat H = FQuat::FindBetweenVectors(Back(Was[s].tip - Was[s].wrist), Back(Arm[s].tip - Arm[s].wrist)) * Now[J + 2].GetRotation();
            const FCompactPoseBoneIndex Root(Joint[J]);
            const FQuat Parent = World.GetComponentSpaceTransform(Out.Pose.GetParentBoneIndex(Root)).GetRotation();
            Out.Pose[Root].SetRotation((Parent.Inverse() * A).GetNormalized());
            Out.Pose[FCompactPoseBoneIndex(Joint[J + 1])].SetRotation((A.Inverse() * F).GetNormalized());
            Out.Pose[FCompactPoseBoneIndex(Joint[J + 2])].SetRotation((F.Inverse() * H).GetNormalized());
        }
    }
    // First person: a second copy of his body hangs from the camera with no head on it, shoulders below the picture, and both wrists go where they are told.
    void Stretch(FPoseContext& Out) const {
        namespace L = deubicho::Limbs;
        FCSPose<FCompactPose> World;
        World.InitPose(Out.Pose);
        FTransform Now[Joints];
        for (int32 i = 0; i < Joints; ++i) Now[i] = World.GetComponentSpaceTransform(FCompactPoseBoneIndex(Joint[i]));
        const auto In = [](const FVector& P) { return L::V{float(P.X), float(P.Y), float(P.Z)}; };
        L::FArm Was[2], Arm[2];
        for (int32 s = 0; s < 2; ++s) {
            const int32 J = UpperE + 3 * s;
            Was[s] = {In(Now[J].GetTranslation()), In(Now[J + 1].GetTranslation()), In(Now[J + 2].GetTranslation()), {}};
            const float Upper = L::Long(Was[s].elbow - Was[s].shoulder), Fore = L::Long(Was[s].wrist - Was[s].elbow);
            Was[s].tip = Was[s].wrist + L::Unit(Was[s].wrist - Was[s].elbow) * 9;
            Arm[s] = Was[s];
            Arm[s].wrist = In(WristAt(s));
            L::Reach(Arm[s], Upper, Fore, Arm[s].shoulder + L::V{s ? -9.f : 9.f, 2, -20}); // elbows low and out
            Arm[s].tip = Arm[s].wrist + In(Pointing(s)) * 9;
        }
        Settle(Out, World, Now, Was, Arm);
        for (int32 s = 0; s < 2; ++s) Swivel(Out, s, Facing(s), 1);
        Out.Pose[FCompactPoseBoneIndex(Joint[Head])].SetScale3D(FVector::ZeroVector);
        if (bLone) Out.Pose[FCompactPoseBoneIndex(Joint[UpperE + 3])].SetScale3D(FVector::ZeroVector);
    }
    // A bone at rest, turned around the axes of the whole body: Z, then Y, then X, as in gira() of the models.
    static void Pose3(FPoseContext& Out, int32 Bone, const FTransform& AtRest, const FQuat& Turn) {
        const FCompactPoseBoneIndex B(Bone);
        const FQuat Q = AtRest.GetRotation();
        Out.Pose[B] = Out.Pose.GetBoneContainer().GetRefPoseTransform(B);
        Out.Pose[B].SetRotation((Out.Pose[B].GetRotation() * (Q.Inverse() * Turn * Q)).GetNormalized());
    }
    static FQuat Spin(float Z, float Y, float X) {
        return FQuat(FVector::UpVector, FMath::DegreesToRadians(Z)) * FQuat(FVector::RightVector, FMath::DegreesToRadians(Y)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(X));
    }
    deubicho::Gait::FOut Steps;
    float Walking = 0, Torso = 0, Lamp = 0;
    FVector LampAt = FVector::RightVector;
    // Rules/Gait.h on his bones. passo.py does the same sums on the same models.
    void Walk(FPoseContext& Out) const {
        if (!bJoints || Build < 0 || Walking < .005f) return;
        namespace L = deubicho::Limbs;
        const auto In = [](const FVector& P) { return L::V{float(P.X), float(P.Y), float(P.Z)}; };
        const auto Back = [](const L::V& P) { return FVector(P.x, P.y, P.z); };
        FPoseContext Next(Out);
        Next.Pose = Out.Pose;
        const auto& W = Steps;
        Pose3(Next, Joint[Pelvis], Stand[Pelvis], Spin(W.hip[0], W.hip[1], W.hip[2]));
        Next.Pose[FCompactPoseBoneIndex(Joint[Pelvis])].AddToTranslation(Above[Hips].InverseTransformVector(Back(W.hips)));
        Pose3(Next, Joint[Spine], Stand[Spine], Spin(W.spine[0], W.spine[1], W.spine[2]));
        Pose3(Next, Joint[Chest], Stand[Chest], Spin(W.chest[0], W.chest[1], W.chest[2]));
        Pose3(Next, Joint[Head], Stand[Head], Spin(W.head[0], W.head[1], W.head[2]));
        for (int32 i = 0; i < 4; ++i) Pose3(Next, Joint[Tail1 + i], Stand[Tail1 + i], Spin(W.tail * (.5f + .35f * i), 0, W.lift * .4f));
        for (int32 s = 0; s < 2; ++s) {
            const float Out4 = s ? 1.f : -1.f;
            const int32 J = UpperE + 3 * s;
            Pose3(Next, Joint[J], Stand[J], Spin(0, 0, W.arm[s][0]) * Spin(0, Out4 * W.arm[s][1], 0));
            Next.Pose[FCompactPoseBoneIndex(Joint[J])].AddToTranslation(Above[ArmE + s].InverseTransformVector(FVector(0, 0, W.shrug)));
            Pose3(Next, Joint[J + 1], Stand[J + 1], Spin(-Out4 * W.arm[s][3], 0, W.arm[s][2]));
            Pose3(Next, Joint[J + 2], Stand[J + 2], FQuat::Identity);
        }
        FCSPose<FCompactPose> World;
        World.InitPose(Next.Pose);
        if (W.hang) { // the bar is higher than his arms are long: he goes up to it, and his feet come off the floor
            FVector Short = FVector::ZeroVector;
            for (int32 s = 0; s < 2; ++s) {
                const int32 J = UpperE + 3 * s;
                const FVector Shoulder = World.GetComponentSpaceTransform(FCompactPoseBoneIndex(Joint[J])).GetTranslation(), Far = Back(W.hand[s]) - Shoulder;
                const double Long = FVector::Dist(Stand[J].GetTranslation(), Stand[J + 1].GetTranslation()) + FVector::Dist(Stand[J + 1].GetTranslation(), Stand[J + 2].GetTranslation());
                Short += Far.GetSafeNormal() * FMath::Max(0., Far.Size() - .96 * Long) / 2;
            }
            Next.Pose[FCompactPoseBoneIndex(Joint[Pelvis])].AddToTranslation(Above[Hips].InverseTransformVector(Short.GetClampedToMaxSize(60)));
            World.InitPose(Next.Pose);
        }
        if (W.grab) { // both paws on the rungs
            FTransform Now[Joints];
            for (int32 i = 0; i < Joints; ++i) Now[i] = World.GetComponentSpaceTransform(FCompactPoseBoneIndex(Joint[i]));
            L::FArm Was[2], Arm[2];
            for (int32 s = 0; s < 2; ++s) {
                const int32 J = UpperE + 3 * s;
                Was[s] = {In(Now[J].GetTranslation()), In(Now[J + 1].GetTranslation()), In(Now[J + 2].GetTranslation()), {}};
                Was[s].tip = Was[s].wrist + L::Unit(Was[s].wrist - Was[s].elbow) * 9;
                Arm[s] = Was[s];
                Arm[s].wrist = W.hand[s];
                L::Reach(Arm[s], L::Long(Was[s].elbow - Was[s].shoulder), L::Long(Was[s].wrist - Was[s].elbow), Arm[s].shoulder + L::V{s ? -14.f : 14.f, 2, -16});
                Arm[s].tip = Arm[s].wrist + (W.hang ? L::V{0, 8.6f, -2.6f} : L::V{0, 6.4f, 6.4f});
            }
            Settle(Next, World, Now, Was, Arm);
            World.InitPose(Next.Pose);
        }
        for (int32 s = 0; s < 2; ++s) {
            const int32 J = ThighE + 3 * s;
            const float Side = s ? -1.f : 1.f;
            const FVector Hip = World.GetComponentSpaceTransform(FCompactPoseBoneIndex(Joint[J])).GetLocation();
            const FQuat Loins = World.GetComponentSpaceTransform(FCompactPoseBoneIndex(Joint[Pelvis])).GetRotation() * Stand[Pelvis].GetRotation().Inverse();
            const FVector Upper4 = Stand[J + 1].GetLocation() - Stand[J].GetLocation(), Lower4 = Stand[J + 2].GetLocation() - Stand[J + 1].GetLocation();
            L::FArm Leg{In(Hip), {}, W.ankle[s], W.ankle[s]};
            const FVector Knee = Hip + FQuat(FVector::UpVector, FMath::DegreesToRadians(W.turn[s])).RotateVector(FVector(W.knee * Side, 1, 0)) * 20; // it bends over the toes
            L::Reach(Leg, float(Upper4.Size()), float(Lower4.Size()), In(Knee));
            const FQuat A = FQuat::FindBetweenVectors(Loins.RotateVector(Upper4), Back(Leg.elbow) - Hip) * Loins;
            const FQuat B = FQuat::FindBetweenVectors(A.RotateVector(Lower4), Back(Leg.wrist - Leg.elbow)) * A;
            const FQuat Thigh = A * Stand[J].GetRotation(), Shin = B * Stand[J + 1].GetRotation(), Sole = Spin(W.turn[s], 0, -W.foot[s]) * Stand[J + 2].GetRotation();
            const FCompactPoseBoneIndex Root(Joint[J]);
            const FQuat Parent = World.GetComponentSpaceTransform(Next.Pose.GetParentBoneIndex(Root)).GetRotation();
            Next.Pose[Root].SetRotation((Parent.Inverse() * Thigh).GetNormalized());
            Next.Pose[FCompactPoseBoneIndex(Joint[J + 1])].SetRotation((Thigh.Inverse() * Shin).GetNormalized());
            Next.Pose[FCompactPoseBoneIndex(Joint[J + 2])].SetRotation((Shin.Inverse() * Sole).GetNormalized());
        }
        for (int32 i = 0; i < Joints; ++i) {
            const FCompactPoseBoneIndex B(Joint[i]);
            const bool bLow = i == Pelvis || (i >= ThighE && i <= FootD) || i >= Tail1;
            Out.Pose[B].BlendWith(Next.Pose[B], FMath::SmoothStep(0.f, 1.f, Walking * (bLow ? 1.f : Torso)));
        }
    }
    // Five fingers, each with a mind of its own: Rules/Paws.h. A fist round the torch is one of its grips.
    void Grasp(FPoseContext& Out) const {
        if (!bJoints || !bFingers) return;
        for (int32 s = 0; s < 2; ++s) {
            const auto& P = Life.paw[s];
            const float Side = s ? -1.f : 1.f;
            const FVector Row = (Knuckle[s][6].GetLocation() - Knuckle[s][0].GetLocation()).GetSafeNormal() * Side;
            FVector T, F, Face;
            Rested(s, T, F, Face);
            for (int32 i = 0; i < 4; ++i) {
                const float Shut = 8 + 74 * P.curl[i];
                Pose3(Out, Finger[s][2 * i], Knuckle[s][2 * i], FQuat(Face, FMath::DegreesToRadians(P.fan * (i - 1.5f) * Side)) * FQuat(Row, -FMath::DegreesToRadians(Shut)));
                Pose3(Out, Finger[s][2 * i + 1], Knuckle[s][2 * i + 1], FQuat(Row, -FMath::DegreesToRadians(Shut * 1.1f)));
            }
            const float Shut = 4 + 42 * P.curl[4];
            for (int32 i = 8; i < 10; ++i) Pose3(Out, Finger[s][i], Knuckle[s][i], FQuat(Face, FMath::DegreesToRadians(i == 8 ? -1.6f * P.fan * Side : 0.f)) * FQuat(FVector::UpVector, FMath::DegreesToRadians(Shut * Side)) * FQuat(Row, -FMath::DegreesToRadians(Shut * .3f)));
        }
        const float How = Lamp * (1 - Life.power[1]);
        if (How < .01f) return;
        // The fist turns until the torch, which lies across it, points where he aims.
        FVector Thumb4, Along4, Palm4;
        Rested(1, Thumb4, Along4, Palm4);
        const FVector Aim4 = LampAt.GetSafeNormal(UE_SMALL_NUMBER, FVector::RightVector), Up4 = (FVector::UpVector - Aim4 * Aim4.Z).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);
        const FVector To = Aim4 * FMath::Cos(Slant) + Up4 * FMath::Sin(Slant), Side4 = FVector::ForwardVector - Aim4 * Aim4.X;
        const FQuat Hand = FRotationMatrix::MakeFromXZ(To, Side4).ToQuat() * FRotationMatrix::MakeFromXZ(Thumb4, Palm4).ToQuat().Inverse() * Stand[HandD].GetRotation();
        Swivel(Out, 1, Hand, How);
    }
    static constexpr float Slant = .5f; // a torch lies across a palm, not square to the fingers
    bool bPaws = false, bLone = false;
    FName Head4;
    // Bends a bone around an axis of the whole body, whatever the bone's own axes are.
    static void Bend(FPoseContext& Out, FCSPose<FCompactPose>& World, FName Name, const FVector& Axis, float Degrees) {
        const FBoneContainer& Container = Out.Pose.GetBoneContainer();
        const int32 Index = Container.GetPoseBoneIndexForBoneName(Name);
        if (Index == INDEX_NONE) return;
        const FCompactPoseBoneIndex B = Container.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
        if (B.GetInt() == INDEX_NONE) return;
        const FQuat Q = World.GetComponentSpaceTransform(B).GetRotation();
        Out.Pose[B].SetRotation(Out.Pose[B].GetRotation() * (Q.Inverse() * FQuat(Axis, FMath::DegreesToRadians(Degrees)) * Q));
    }
    virtual void PreUpdate(UAnimInstance* Owner, float Dt) override {
        FAnimInstanceProxy::PreUpdate(Owner, Dt);
        const auto* A = CastChecked<UMartAnim>(Owner);
        Layers = A->Layers;
        Lively = A->Lively;
        LidShut = A->LidShut;
        Gaze = A->Gaze;
        GazeUp = A->GazeUp;
        Arms = A->Arms;
        ArmsWeight = A->ArmsWeight;
        ArmsAt = A->ArmsAt;
        ArmsWere = A->ArmsWere;
        ArmsWereAt = A->ArmsWereAt;
        ArmsMix = A->ArmsMix;
        Touch = A->Touch;
        bPaws = A->bPaws;
        bLone = A->bLone;
        Head4 = A->Head;
        Life = A->PawLife.out;
        Build = A->Build;
        Steps = A->Gait.out;
        Walking = A->Walking;
        Torso = A->Torso;
        Lamp = A->Lamp;
        LampAt = A->LampAt;
        Since += Dt;
    }
    // The four share clips made on one body: they take the turns, and keep their own lengths and their own tail. Only the hips travel.
    void OwnBody(FCompactPose& Pose) const {
        if (!bFace) return;
        const FBoneContainer& Container = Pose.GetBoneContainer();
        for (const FCompactPoseBoneIndex B : Pose.ForEachBoneIndex()) if (B.GetInt() > 1) Pose[B].SetTranslation(Container.GetRefPoseTransform(B).GetTranslation()); // 0 raiz, 1 quadril
    }
    virtual bool Evaluate(FPoseContext& Out) override {
        Out.ResetToRefPose();
        Learn(Out.Pose.GetBoneContainer());
        if (bPaws) { if (bJoints) { Stretch(Out); Grasp(Out); } return true; }
        for (int32 i = 0; i < Layers.Num(); ++i) {
            const auto& L = Layers[i];
            FPoseContext Next(Out);
            Next.ResetToRefPose();
            FAnimationPoseData Data(Next);
            L.Clip->GetAnimationPose(Data, FAnimExtractContext(double(L.Time), false));
            OwnBody(Next.Pose);
            const float W = i ? FMath::SmoothStep(0.f, 1.f, L.Weight) : 1.f;
            for (const FCompactPoseBoneIndex B : Out.Pose.ForEachBoneIndex()) Out.Pose[B].BlendWith(Next.Pose[B], W);
        }
        Walk(Out);
        if (Arms && ArmsWeight > .01f) {
            FPoseContext Held(Out);
            Held.ResetToRefPose();
            FAnimationPoseData Data(Held);
            Arms->GetAnimationPose(Data, FAnimExtractContext(double(ArmsAt), false));
            OwnBody(Held.Pose);
            if (ArmsWere && ArmsMix < 1) {
                FPoseContext Old(Out);
                Old.ResetToRefPose();
                FAnimationPoseData Before(Old);
                ArmsWere->GetAnimationPose(Before, FAnimExtractContext(double(ArmsWereAt), false));
                OwnBody(Old.Pose);
                for (const FCompactPoseBoneIndex B : Held.Pose.ForEachBoneIndex()) Held.Pose[B].BlendWith(Old.Pose[B], 1 - ArmsMix);
            }
            const FBoneContainer& Container = Out.Pose.GetBoneContainer();
            for (const FCompactPoseBoneIndex B : Out.Pose.ForEachBoneIndex()) {
                const FString Name = Container.GetReferenceSkeleton().GetBoneName(Container.MakeMeshPoseIndex(B).GetInt()).ToString();
                if (Name.StartsWith(TEXT("braco")) || Name.StartsWith(TEXT("antebraco")) || Name.StartsWith(TEXT("mao"))) Out.Pose[B].BlendWith(Held.Pose[B], ArmsWeight);
            }
        }
        const float* Tail = Lively.Tail;
        const float* Lift = Lively.Lift;
        if (FMath::Abs(Tail[0]) + FMath::Abs(Tail[3]) + FMath::Abs(Lift[0]) + FMath::Abs(Lift[3]) > .1f || Lively.Jaw > .01f || FMath::Abs(Lively.Chest) > .05f || FMath::Abs(Gaze) + FMath::Abs(GazeUp) + FMath::Abs(Lively.Tip) + FMath::Abs(Lively.ChestTurn) + FMath::Abs(Lively.ChestNod) + FMath::Abs(Lively.HipsTurn) > .5f) {
            FCSPose<FCompactPose> World;
            World.InitPose(Out.Pose);
            Bend(Out, World, Head4, FVector::UpVector, Gaze); // the turn outside the nod, or a turned head would nod sideways
            Bend(Out, World, Head4, FVector::ForwardVector, GazeUp - Lively.Chest); // it stays level over a chest that breathes
            Bend(Out, World, Head4, FVector::RightVector, Lively.Tip);
            Bend(Out, World, TEXT("peito"), FVector::UpVector, Lively.ChestTurn);
            Bend(Out, World, TEXT("peito"), FVector::ForwardVector, Lively.Chest + Lively.ChestNod);
            Bend(Out, World, TEXT("quadril"), FVector::UpVector, Lively.HipsTurn);
            static const FName Tails[] = {TEXT("rabo1"), TEXT("rabo2"), TEXT("rabo3"), TEXT("rabo4")};
            for (int32 i = 0; i < 4; ++i) { Bend(Out, World, Tails[i], FVector::UpVector, Tail[i]); Bend(Out, World, Tails[i], FVector::ForwardVector, Lift[i]); }
            Bend(Out, World, TEXT("queixo"), FVector::ForwardVector, -26 * Lively.Jaw); // the model looks along +Y
        }
        if (bFace) Express(Out);
        Contain(Out);
        Grasp(Out);
        return true;
    }
};

FAnimInstanceProxy* UMartAnim::CreateAnimInstanceProxy() { return new FMartAnimProxy(this); }
void UMartAnim::Fist(const FVector& Wrist, const FVector& Index, const FVector& Little, FVector& Thumb, FVector& Along, FVector& Palm) {
    Thumb = (Index - Little).GetSafeNormal();
    Along = FVector::VectorPlaneProject((Index + Little) / 2 - Wrist, Thumb).GetSafeNormal();
    Palm = FVector::CrossProduct(Along, Thumb);
}
FTransform UMartAnim::Held(const USkeletalMesh* Body, float Spin) {
    const auto At = [Body](const TCHAR* Name) { return FTransform(Body->GetComposedRefPoseMatrix(FName(Name))); };
    if (!Body || Body->GetRefSkeleton().FindBoneIndex(TEXT("dedo0D1")) == INDEX_NONE) return FTransform::Identity;
    const FTransform Hand = At(TEXT("maoD"));
    const FVector Index = At(TEXT("dedo0D1")).GetLocation(), Little = At(TEXT("dedo3D1")).GetLocation();
    FVector T, F, P;
    Fist(Hand.GetLocation(), Index, Little, T, F, P);
    const float C = FMath::Cos(.5f), S = FMath::Sin(.5f); // Slant
    const FVector Ahead = T * C + F * S, Up = T * S - F * C;
    const FVector Lies = (Index + Little) / 2 + P * 3.4f - F * .6f, Hook = Index + P * 2 - F * .5f;
    const FQuat Turn(FVector::CrossProduct(Ahead, Up), FMath::DegreesToRadians(Spin));
    return FTransform(Turn * FRotationMatrix::MakeFromYZ(Ahead, Up).ToQuat(), Hook + Turn.RotateVector(Lies - Hook)).GetRelativeTransform(Hand); // the torch looks along its own +Y
}
float UMartAnim::End(const FLayer& L) { return L.Clip ? float(L.Clip->GetPlayLength()) : 0; }

void UMartAnim::Look(const FVector* At, float Most, float Dt) {
    float Turn = 0, Rise = 0;
    const auto* M = GetSkelMeshComponent();
    if (At && M) {
        const FVector To = M->GetComponentTransform().InverseTransformVectorNoScale(*At - M->GetSocketLocation(Head));
        Turn = FMath::RadiansToDegrees(FMath::Atan2(-To.X, To.Y)); // the models look along +Y
        Rise = FMath::RadiansToDegrees(FMath::Atan2(To.Z, To.Size2D()));
        const bool bBehind = FMath::Abs(Turn) > Most * 1.7f;
        if (bEyed && !bBehind) { // eyes must land on it: take off where the clip has already turned the head
            const FVector Nose = (M->GetSocketTransform(Head, RTS_Component).GetRotation() * HeadRest.Inverse()).RotateVector(FVector::RightVector);
            Turn = FMath::FindDeltaAngleDegrees(float(FMath::RadiansToDegrees(FMath::Atan2(-Nose.X, Nose.Y))) - Gaze, Turn);
            Rise -= float(FMath::RadiansToDegrees(FMath::Atan2(Nose.Z, Nose.Size2D()))) - GazeUp;
        }
        if (bBehind) Turn = Rise = 0;
        Turn = FMath::Clamp(Turn, -Most, Most);
        Rise = FMath::Clamp(Rise, -28.f, 32.f);
    }
    Sight.Step(Turn, Rise, At != nullptr, bEyed && bAlive, FMath::Min(Dt, .1f), Dice);
    Gaze = Sight.headX;
    GazeUp = Sight.headY;
}

void UMartAnim::Meet() {
    const auto* M = GetSkelMeshComponent();
    const USkeletalMesh* Asset = M ? M->GetSkeletalMeshAsset() : nullptr;
    if (Known == Asset) return;
    if (!Known) { Dice.s = (GetUniqueID() + 1) * 2654435761u | 1u; Blink.wait = 1 + 4 * Dice.Roll(); Beat = 6 * Dice.Roll(); PawLife = deubicho::FPaws(Dice.s); }
    Known = Asset;
    LidShut = Asset && Asset->GetName().Contains(TEXT("Sparky")) ? 85 : 65; // FECHA in bichos.py
    Build = INDEX_NONE;
    for (int32 i = 0; i < int32(UE_ARRAY_COUNT(deubicho::Limbs::Names)); ++i) if (Asset && Asset->GetName().Contains(ANSI_TO_TCHAR(deubicho::Limbs::Names[i]))) Build = i;
    Lively.EarBack = Asset && Asset->GetName().Contains(TEXT("Guaxinim")) ? 30 : 60; // Art/guaxinim/folgas.json: further than this and the ear goes into the cap
    Lively.EarFront = Lively.EarBack < 60 ? 27 : 60;
    bEyed = Asset && M->GetBoneIndex(TEXT("olhoE")) != INDEX_NONE;
    bFurry = Asset && M->GetBoneIndex(TEXT("rabo1")) != INDEX_NONE; // only raccoons breathe: the mannequin must not
    HeadRest = Asset && M->GetBoneIndex(Head) != INDEX_NONE ? FTransform(Asset->GetComposedRefPoseMatrix(Head)).GetRotation() : FQuat::Identity;
}

// A pendulum on the chest as it really moved, so a step, a jump and a sudden stop all reach the clothes.
void UMartAnim::Dangle(float Step) {
    const auto* M = GetSkelMeshComponent();
    const FVector Now = M->GetBoneLocation(TEXT("peito"));
    const bool bCut = !bHung || FVector::DistSquared(Now, ChestAt) > FMath::Square(150.f);
    const FVector Speed = bCut ? FVector::ZeroVector : M->GetComponentTransform().InverseTransformVectorNoScale((Now - ChestAt) / Step);
    const FVector Kick = bCut ? FVector::ZeroVector : (Speed - ChestSpeed).GetClampedToMaxSize(250);
    FVector& H = Lively.Hang;
    HangSpeed += FVector(Kick.X * 3, -Kick.Y * 3, -Kick.Z * .12f);
    for (float Left = Step; Left > 0; Left -= 1.f / 60) {
        const float D = FMath::Min(Left, 1.f / 60);
        HangSpeed += (FVector(-H.X * 110, -H.Y * 110, -H.Z * 260) - HangSpeed * FVector(5, 5, 14)) * D;
        H += HangSpeed * D;
        const FVector Kept(FMath::Clamp(H.X, -28., 28.), FMath::Clamp(H.Y, -4., 40.), FMath::Clamp(H.Z, -1., 1.6));
        for (int32 i = 0; i < 3; ++i) if (Kept[i] != H[i]) HangSpeed[i] *= -.25;
        H = Kept;
    }
    ChestAt = Now;
    ChestSpeed = Speed;
    bHung = true;
}

void UMartAnim::Liven(float Dt) {
    Meet();
    const auto* M = GetSkelMeshComponent();
    if (!M || Dt <= 0) return;
    if (bFurry) Dangle(FMath::Min(Dt, .1f));
    if (bScripted) return;
    using namespace deubicho;
    const float Step = FMath::Min(Dt, .1f);
    auto& L = Lively;
    L.Mask.Toward(Masks[FMath::Min(int32(Mien), int32(EFace::Count) - 1)], MienPower, Ease(8, Step));
    const float Shut = bAlive ? Blink.Step(Step, Dice) : 0;
    for (int32 s = 0; s < 2; ++s) L.Lid[s] = FMath::Lerp(L.Mask.lid[s], 1.f, s ? (bAlive ? Blink.Other() : 0.f) : Shut);
    L.EyeX = Sight.eyeX;
    L.EyeY = Sight.eyeY;
    // The mouth: how loud the recording is right now, against the loudest it has been.
    float Open = Mouth;
    FLips Want;
    if (Talk.IsValid() && Talk->IsPlaying() && Crest > .002f) {
        TalkAge += Step;
        // shortcut: the letters are spread evenly over the recording, good to a tenth of a second; time them one by one, as in Prova.h, for a close-up.
        if (const int32 Letters = Script.Len()) Want = Lips(int32(Script[FMath::Clamp(int32(TalkAge / TalkLong * Letters), 0, Letters - 1)]));
        Open = .9f * FMath::Clamp(Heard / Crest, 0.f, 1.f) * FMath::Min(1.f, Shape.open);
        Crest = FMath::Max(Crest * FMath::Exp(-.35f * Step), Heard);
    }
    Shape.Toward(Want, Ease(20, Step));
    L.Pucker = Shape.pucker;
    L.Wide = Shape.wide;
    L.Jaw = FMath::FInterpTo(L.Jaw, FMath::Max(Open, L.Mask.jaw), Step, 26);
    if (!bFurry) return;
    Beat = FMath::Fmod(Beat + Step * FMath::Lerp(1.6f, 7.5f, Effort), 2 * PI);
    L.Chest = bAlive ? FMath::Sin(Beat) * FMath::Lerp(1.f, 2.8f, Effort) : 0;
    // Weight: the tail and the ears arrive after the body.
    const FVector Now = M->GetComponentLocation(), Speed = (Now - WasAt) / Step;
    const float Facing = M->GetComponentRotation().Yaw;
    const bool bJump = !bPlaced || FVector::DistSquared(Now, WasAt) > FMath::Square(150.f); // a cut or a teleport throws nothing
    const float Turn = bJump ? 0 : FMath::Clamp(FMath::FindDeltaAngleDegrees(WasYaw, Facing) / Step, -500.f, 500.f), Drop = bJump ? 0 : FMath::Clamp(float(Speed.Z), -350.f, 350.f);
    Side.Step(Turn, Step);
    Up.Step(-Drop * .8f, Step); // falling, it trails above him
    const float Swept = bJump ? 0 : 9 * FMath::Min(1.f, float(Speed.Size2D()) / 340) + Drop * .02f; // running lays the ears back, stopping swings them forward
    for (float Left = Step; Left > 0; Left -= 1.f / 60) { const float H = FMath::Min(Left, 1.f / 60); FlopSpeed += ((Swept - L.Flop) * 240 - FlopSpeed * 11) * H; L.Flop = FMath::Clamp(L.Flop + FlopSpeed * H, -14.f, 18.f); }
    for (int32 i = 0; i < 4; ++i) { L.Tail[i] = Side.at[i]; L.Lift[i] = Up.at[i]; }
    WasAt = Now;
    WasYaw = Facing;
    bPlaced = true;
}

UAudioComponent* UMartAnim::Speak(USoundBase* What, float Volume, float Pitch, USoundAttenuation* Range, const FString& Said) {
    auto* M = GetSkelMeshComponent();
    if (!What || !M || !M->GetOwner()) return nullptr;
    if (Talk.IsValid()) Talk->Stop(); // one mouth, one line
    auto* C = NewObject<UAudioComponent>(M->GetOwner());
    C->bAutoActivate = false;
    C->bAutoDestroy = true;
    C->SetSound(What);
    C->SetVolumeMultiplier(Volume);
    C->SetPitchMultiplier(Pitch);
    C->bAllowSpatialization = Range != nullptr;
    C->AttenuationSettings = Range;
    C->SetupAttachment(M, TEXT("cabeca"));
    C->RegisterComponent();
    Heard = Crest = TalkAge = 0;
    Script = Said;
    TalkLong = FMath::Max(.1f, What->GetDuration() / FMath::Max(.1f, Pitch));
    C->OnAudioSingleEnvelopeValueNative.AddWeakLambda(this, [this](const UAudioComponent*, const USoundWave*, const float Level) { Heard = Level; Crest = FMath::Max(Crest, Level); }); // before Play, or the mixer does not measure
    C->Play();
    Talk = C;
    return C;
}

void UMartAnim::Loop(const UAnimSequence* Clip, float Rate, float Blend, bool bGait) {
    if (!Clip) return;
    if (Playing(Clip) && Layers.Last().bLoop) { Layers.Last().Rate = Rate; return; }
    FLayer L{Clip, 0, Layers.Num() ? 0.f : 1.f, Rate, Blend, true, bGait};
    if (bGait && Layers.Num() && Layers.Last().bGait) L.Time = Layers.Last().Time / End(Layers.Last()) * End(L);
    Layers.Add(L);
    if (Layers.Num() > 5) Layers.RemoveAt(0);
}

void UMartAnim::Once(const UAnimSequence* Clip, float Rate, float Blend) {
    if (!Clip) return;
    Layers.Add(FLayer{Clip, 0, Layers.Num() ? 0.f : 1.f, Rate, Blend, false, false});
    if (Layers.Num() > 5) Layers.RemoveAt(0);
}

void UMartAnim::NativeUpdateAnimation(float Dt) {
    Super::NativeUpdateAnimation(Dt);
    Liven(Dt);
    if (Freeze > 0) { Freeze -= Dt; return; }
    if (const auto* M = GetSkelMeshComponent(); M && Build >= 0) {
        if (bWalk && Walking <= 0) Gait.Reset(Place(*M, Dt));
        Walking = FMath::Clamp(Walking + (bWalk ? Dt : -Dt) / .16f, 0.f, 1.f);
        Torso = FMath::Clamp(Torso + (bTorso ? Dt : -Dt) / .14f, 0.f, 1.f);
        if (bWalk && Rungs >= 0) { Gait.Climb(Who, Place(*M, Dt), Rungs, 44); bStepped = false; }
        else if (bWalk) {
            const auto& Now = Gait.Step(Who, Place(*M, Dt));
            bStepped |= (Now.step[0] || Now.step[1]);
            if (Push.bOn) {
                const deubicho::Limbs::V Bar[2] = {{float(Push.At[0].X), float(Push.At[0].Y), float(Push.At[0].Z)}, {float(Push.At[1].X), float(Push.At[1].Y), float(Push.At[1].Z)}};
                deubicho::Trolley::Hold(Gait.out, Bar, Push.Lean, Push.Heel);
            }
        }
    }
    int32 Solid = 0;
    for (int32 i = 0; i < Layers.Num(); ++i) {
        auto& L = Layers[i];
        const float Length = End(L);
        L.Time = L.bLoop && Length > 0 ? FMath::Fmod(L.Time + Dt * L.Rate, Length) : FMath::Min(L.Time + Dt * L.Rate, Length);
        L.Weight = FMath::Min(1.f, L.Weight + Dt / FMath::Max(L.Blend, .01f));
        if (L.Weight >= 1) Solid = i;
    }
    if (Solid) Layers.RemoveAt(0, Solid);
}

const deubicho::Gait::FIn& UMartAnim::Place(const USkeletalMeshComponent& M, float Dt) {
    const FVector P = M.GetComponentLocation(), V = M.GetOwner() ? M.GetOwner()->GetVelocity() : FVector::ZeroVector;
    Legs.dt = Dt;
    Legs.at = {float(P.X), float(P.Y), float(P.Z)};
    Legs.speed = {float(V.X), float(V.Y), Rungs >= 0 ? float(V.Z) : 0.f};
    Legs.yaw = FMath::DegreesToRadians(M.GetComponentRotation().Yaw + 90); // the model looks along its +Y
    Legs.scale = FMath::Max(.1f, float(M.GetComponentScale().Z));
    return Legs;
}

bool UMartAnim::Footfall() {
    if (Walking > .5f) { const bool bNow = bStepped; bStepped = false; return bNow; }
    if (!Layers.Num() || !Layers.Last().bGait) return false;
    const int32 Foot = Layers.Last().Time < End(Layers.Last()) * .5f ? 0 : 1;
    return Foot != LastFoot && (LastFoot = Foot, true);
}

// ---------------------------------------------------------------- movement
class FMartSavedMove : public FSavedMove_Character {
public:
    bool bRun = false, bClimb = false;
    virtual void Clear() override { FSavedMove_Character::Clear(); bRun = bClimb = false; }
    virtual uint8 GetCompressedFlags() const override { return FSavedMove_Character::GetCompressedFlags() | (bRun ? FLAG_Custom_0 : 0) | (bClimb ? FLAG_Custom_1 : 0); }
    virtual bool CanCombineWith(const FSavedMovePtr& Next, ACharacter* C, float MaxDelta) const override {
        const auto* Then = static_cast<const FMartSavedMove*>(Next.Get());
        return bRun == Then->bRun && bClimb == Then->bClimb && FSavedMove_Character::CanCombineWith(Next, C, MaxDelta);
    }
    virtual void SetMoveFor(ACharacter* C, float Dt, FVector const& Accel, FNetworkPredictionData_Client_Character& Data) override {
        FSavedMove_Character::SetMoveFor(C, Dt, Accel, Data);
        const auto* M = CastChecked<UMartMovement>(C->GetCharacterMovement());
        bRun = M->bRun;
        bClimb = M->bClimb;
    }
    virtual void PrepMoveFor(ACharacter* C) override {
        FSavedMove_Character::PrepMoveFor(C);
        auto* M = CastChecked<UMartMovement>(C->GetCharacterMovement());
        M->bRun = bRun;
        M->bClimb = bClimb;
    }
};
class FMartPrediction : public FNetworkPredictionData_Client_Character {
public:
    explicit FMartPrediction(const UCharacterMovementComponent& M) : FNetworkPredictionData_Client_Character(M) {}
    virtual FSavedMovePtr AllocateNewMove() override { return FSavedMovePtr(new FMartSavedMove()); }
};
FNetworkPredictionData_Client* UMartMovement::GetPredictionData_Client() const {
    if (!ClientPredictionData) const_cast<UMartMovement*>(this)->ClientPredictionData = new FMartPrediction(*this);
    return ClientPredictionData;
}
void UMartMovement::UpdateFromCompressedFlags(uint8 Flags) {
    Super::UpdateFromCompressedFlags(Flags);
    bRun = (Flags & FSavedMove_Character::FLAG_Custom_0) != 0;
    bClimb = (Flags & FSavedMove_Character::FLAG_Custom_1) != 0;
}
// Ladders. The flag travels with the move and both ends work out the same climb: nobody sends a height.
void UMartMovement::UpdateCharacterStateBeforeMovement(float DeltaSeconds) {
    Super::UpdateCharacterStateBeforeMovement(DeltaSeconds);
    const auto* R = Cast<AMartRaccoon>(CharacterOwner);
    if (R && R->GetLocalRole() != ROLE_SimulatedProxy) { // both ends of the wire count the same
        Pinned = IsMovingOnGround() && !Acceleration.IsNearlyZero() && Velocity.Size2D() < 15 ? Pinned + DeltaSeconds : 0;
        if (Pinned > .4f) { Pinned = .2f; Unstick(); }
    }
    if (!R || R->GetLocalRole() == ROLE_SimulatedProxy || bClimb == (MovementMode == MOVE_Custom)) return;
    FVector Low, High, Out;
    if (bClimb) {
        if ((IsMovingOnGround() || IsFalling()) && R->Able() && !R->Cart && R->Rung(Low, High, Out)) SetMovementMode(MOVE_Custom);
        else bClimb = false;
    } else if (R->Rung(Low, High, Out) && FMath::Abs(R->Feet().Z - High.Z) < 45) { // a breath behind his own machine: let go where he let go
        MoveUpdatedComponent(Out + FVector(0, 0, 2) - R->Feet(), UpdatedComponent->GetComponentQuat(), false);
        SetMovementMode(MOVE_Walking);
    } else SetMovementMode(MOVE_Falling);
}
// Out of whatever he is in, and a shove to whatever loose thing is in his way. The way out is swept: a wall is still a wall.
void UMartMovement::Unstick() {
    const auto* Capsule = CharacterOwner->GetCapsuleComponent();
    const FCollisionShape Round = FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(), Capsule->GetScaledCapsuleHalfHeight());
    const FCollisionQueryParams Skip(TEXT("Unstick"), false, CharacterOwner);
    const FQuat Turn = UpdatedComponent->GetComponentQuat();
    for (int32 i = 0; i < 3; ++i) {
        const FVector P = UpdatedComponent->GetComponentLocation();
        FHitResult Inside;
        if (!GetWorld()->SweepSingleByChannel(Inside, P, P + FVector(0, 0, 1), Turn, ECC_Pawn, Round, Skip) || !Inside.bStartPenetrating) break;
        MoveUpdatedComponent(Inside.Normal * (FMath::Min(float(Inside.PenetrationDepth), 20.f) + 2), Turn, true);
    }
    if (!CharacterOwner->HasAuthority()) return;
    const FVector From = UpdatedComponent->GetComponentLocation(), Way = Acceleration.GetSafeNormal2D();
    FHitResult Front;
    if (GetWorld()->SweepSingleByChannel(Front, From, From + Way * 12, Turn, ECC_Pawn, Round, Skip) && Front.Component.IsValid() && Front.Component->IsSimulatingPhysics())
        Front.Component->AddImpulse(Way * 120 + FVector(0, 0, 40), NAME_None, true);
}
void UMartMovement::PhysCustom(float deltaTime, int32 Iterations) {
    if (deltaTime < MIN_TICK_TIME) return;
    const auto* R = Cast<AMartRaccoon>(CharacterOwner);
    FVector Low, High, Out;
    if (!R || !R->Able() || !R->Rung(Low, High, Out)) { // knocked off
        bClimb = false;
        SetMovementMode(MOVE_Falling);
        StartNewPhysics(deltaTime, Iterations);
        return;
    }
    const FVector Was = R->Feet();
    const float Want = FMath::Clamp(float(Acceleration.Z) / FMath::Max(1.f, GetMaxAcceleration()), -1.f, 1.f), Far = Rungs * FMath::Abs(Want) * deltaTime;
    const bool bOver = Was.Z >= High.Z - 1; // chest over the edge: the rest is a step to the side
    const FVector2D Side = bOver && Want > 0 ? FVector2D(Out) : FVector2D(Low);
    FVector To = Was;
    if (Want > 0 && !bOver) To.Z = FMath::Min(High.Z, Was.Z + Far);
    if (Want < 0 && (!bOver || FVector2D::Distance(FVector2D(Was), FVector2D(Low)) < 6)) To.Z = FMath::Max(Low.Z, Was.Z - Far);
    const FVector2D Slide = (Side - FVector2D(Was)).GetClampedToMaxSize((bOver ? FMath::Abs(Want) : 1.f) * 170 * deltaTime);
    To += FVector(Slide.X, Slide.Y, 0);
    Velocity = (To - Was) / deltaTime;
    MoveUpdatedComponent(To - Was, UpdatedComponent->GetComponentQuat(), false); // the slab between two floors has no hole: nothing sweeps here
    const bool bTop = Want > 0 && bOver && FVector2D::Distance(FVector2D(To), FVector2D(Out)) < 4;
    if (!bTop && !(Want < 0 && To.Z <= Low.Z + .5)) return;
    MoveUpdatedComponent(FVector(0, 0, 2), UpdatedComponent->GetComponentQuat(), false);
    bClimb = false;
    SetMovementMode(MOVE_Walking);
}
float UMartMovement::GetMaxSpeed() const {
    const auto* R = Cast<AMartRaccoon>(CharacterOwner);
    return R && MovementMode != MOVE_None ? R->Pace() : Super::GetMaxSpeed();
}
bool UMartMovement::CanAttemptJump() const {
    const auto* R = Cast<AMartRaccoon>(CharacterOwner);
    return R && R->Pace() > FMart::CrawlPace + 45 && Super::CanAttemptJump();
}

// ---------------------------------------------------------------- pawn
AMartRaccoon::AMartRaccoon(const FObjectInitializer& Init) : Super(Init.SetDefaultSubobjectClass<UMartMovement>(ACharacter::CharacterMovementComponentName)) {
    PrimaryActorTick.bCanEverTick = true;
    bUseControllerRotationYaw = false;
    GetCapsuleComponent()->InitCapsuleSize(22, 46);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); // friends never block a corridor
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
    GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetMesh()->SetRelativeLocationAndRotation(FVector(0, 0, -46), FRotator(0, -90, 0)); // the model faces +Y
    GetMesh()->SetRelativeScale3D(FVector(.85));
    GetMesh()->SetAnimInstanceClass(UMartAnim::StaticClass());
    GetMesh()->SetOwnerNoSee(true); // whoever looks through his eyes never sees him, in no state and for no frame. Everybody else does
    GetMesh()->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; // the chain and the shadow need his bones
    auto* M = GetCharacterMovement();
    M->bOrientRotationToMovement = true;
    M->RotationRate = FRotator(0, 620, 0);
    M->MaxAcceleration = 1150;
    M->BrakingDecelerationWalking = 950;
    M->GroundFriction = 5;
    M->bUseSeparateBrakingFriction = true;
    M->BrakingFriction = 1.2f; // a short skid when he stops from a sprint
    M->JumpZVelocity = 350;
    M->AirControl = .35f;
    M->MaxStepHeight = 35; // over what lies about. A shelf is 350 tall, a counter 98, and a carton 46: that one he shoves, or jumps on
    M->GetNavAgentPropertiesRef().bCanCrouch = true;
    M->SetCrouchedHalfHeight(33);
    M->bCanWalkOffLedgesWhenCrouching = true;
    M->InitialPushForceFactor = 90;
    M->PushForceFactor = 16000;
    Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
    Arm->SetupAttachment(GetCapsuleComponent());
    Arm->bUsePawnControlRotation = true;
    Arm->TargetArmLength = 0; // the neck: the camera is where the eyes are
    Arm->bDoCollisionTest = false;
    Arm->bEnableCameraLag = false;
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    Camera->SetupAttachment(Arm);
    // The night as he sees it, over what the map says (mapa.py: bias 6.1, vignette .7, grain .3). Manual exposure: the eye never gets used to the dark. What is dark loses its colour, what the torch finds keeps it.
    auto& Look4 = Camera->PostProcessSettings;
    Look4.bOverride_AutoExposureBias = Look4.bOverride_VignetteIntensity = Look4.bOverride_FilmGrainIntensity = Look4.bOverride_SceneFringeIntensity = true;
    Look4.bOverride_ColorSaturation = Look4.bOverride_ColorSaturationShadows = Look4.bOverride_ColorSaturationHighlights = Look4.bOverride_ColorContrastShadows = Look4.bOverride_FilmToe = true;
    Look4.AutoExposureBias = 6.35f;
    Look4.VignetteIntensity = .5f;
    Look4.FilmGrainIntensity = .2f;
    Look4.SceneFringeIntensity = Fringe;
    Look4.ColorSaturation = FVector4(.92, .92, .92, 1);
    Look4.ColorSaturationShadows = FVector4(.6, .64, .66, 1);
    Look4.ColorSaturationHighlights = FVector4(1.08, 1.06, 1.04, 1);
    Look4.ColorContrastShadows = FVector4(1, 1, 1, 1);
    Look4.FilmToe = .5f;
    Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow")); // keeps the hero readable in the dark
    Glow->SetupAttachment(Arm, USpringArmComponent::SocketName);
    Glow->SetIntensity(260);
    Glow->SetAttenuationRadius(520);
    Glow->SetLightColor(FLinearColor(.75f, .85f, 1));
    Glow->SetCastShadows(false);
    Glow->SetSpecularScale(.1f);
    Glow->SetVisibility(false);
    Torch = CreateDefaultSubobject<USpotLightComponent>(TEXT("Torch"));
    Torch->SetupAttachment(GetCapsuleComponent());
    Torch->SetIntensity(Beam);
    Torch->SetAttenuationRadius(2400);
    Torch->SetInnerConeAngle(11);
    Torch->SetOuterConeAngle(17);
    Torch->SetLightColor(FLinearColor(1, .88f, .70f));
    Torch->SetSourceRadius(2);
    Torch->SetSpecularScale(.18f); // or the lens shows as a white disc in every pane and wet tile
    Torch->SetVolumetricScatteringIntensity(1.5f);
    Torch->SetVisibility(false);
    Kin = CreateDefaultSubobject<USpotLightComponent>(TEXT("Kin"));
    Kin->SetupAttachment(Torch);
    Kin->SetAttenuationRadius(2400);
    Kin->SetInnerConeAngle(6);
    Kin->SetOuterConeAngle(24);
    Kin->SetLightColor(FLinearColor(1, .88f, .70f));
    Kin->SetCastShadows(false);
    Kin->SetIntensity(0);
    Kin->SetVolumetricScatteringIntensity(0);
    Kin->SetSpecularScale(.3f);
    Kin->SetVisibility(false);
    Spill = CreateDefaultSubobject<USpotLightComponent>(TEXT("Spill"));
    Spill->SetupAttachment(Torch);
    Spill->SetAttenuationRadius(1700);
    Spill->SetInnerConeAngle(14);
    Spill->SetOuterConeAngle(44);
    Spill->SetLightColor(FLinearColor(1, .84f, .64f));
    Spill->SetCastShadows(false);
    Spill->SetSpecularScale(0);
    Spill->SetVisibility(false);
    Paw = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Paw"));
    Hands = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Hands"));
    Hands->SetupAttachment(Camera);
    Hands->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Hands->SetCastShadow(false);
    Hands->SetOnlyOwnerSee(true);
    Hands->SetVisibility(false);
    Hands->SetAnimInstanceClass(UMartAnim::StaticClass());
    Hands->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Hands->BoundsScale = 4; // the arms leave the pose the bounds were made for
    Toy = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Toy"));
    Toy->SetupAttachment(Hands, TEXT("maoD"));
    Toy->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Toy->SetCastShadow(false);
    Toy->SetOnlyOwnerSee(true);
    Toy->SetVisibility(false);
    Paw->SetupAttachment(Camera);
    Paw->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Paw->SetCastShadow(false);
    Paw->SetOnlyOwnerSee(true);
    Paw->SetVisibility(false);
    const auto Part = [this](const TCHAR* Name) {
        auto* M = CreateDefaultSubobject<UStaticMeshComponent>(Name);
        M->SetupAttachment(Paw);
        M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        M->SetCastShadow(false);
        M->SetOnlyOwnerSee(true);
        M->SetVisibility(false);
        return M;
    };
    FistMesh = Part(TEXT("Fist"));
    Thumb = Part(TEXT("Thumb"));
    Knob = Part(TEXT("Knob"));
    LensMesh = Part(TEXT("Lens"));
    Thumb->SetRelativeLocation(FVector(-1.9, -3.4, 2.4)); // JUNTA and BOTAO of mao.py, whose front is -Y
    Knob->SetRelativeLocation(FVector(0, 5, 2.15));
    Leak = CreateDefaultSubobject<UPointLightComponent>(TEXT("Leak"));
    Leak->SetupAttachment(Paw);
    Leak->SetRelativeLocation(FVector(9, 21, 12)); // ahead and above, on the side of the eyes: it rims the fur
    Leak->SetAttenuationRadius(75);
    Leak->SetLightColor(FLinearColor(1, .72f, .42f));
    Leak->SetCastShadows(false);
    Leak->SetSourceRadius(3);
    Leak->SetVolumetricScatteringIntensity(0);
    Leak->SetVisibility(false);
    Dust = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Dust"));
    Dust->SetupAttachment(GetCapsuleComponent());
    Dust->SetUsingAbsoluteLocation(true);
    Dust->SetUsingAbsoluteRotation(true);
    Dust->SetUsingAbsoluteScale(true);
    Dust->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Dust->SetCastShadow(false);
    Dust->SetOnlyOwnerSee(true);
    Dust->SetVisibility(false);
    Held = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Held"));
    Held->SetupAttachment(GetMesh(), TEXT("maoD"));
    Held->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Held->SetCastShadow(false);
    Held->SetOwnerNoSee(true);
    Held->SetVisibility(false);
    HeldLens = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HeldLens"));
    HeldLens->SetupAttachment(Held);
    HeldLens->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    HeldLens->SetCastShadow(false);
    HeldLens->SetOwnerNoSee(true);
    HeldLens->SetVisibility(false);
}

void AMartRaccoon::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AMartRaccoon, Slot);
    DOREPLIFETIME(AMartRaccoon, Sit);
    DOREPLIFETIME(AMartRaccoon, bSet);
    DOREPLIFETIME(AMartRaccoon, Cart);
    DOREPLIFETIME(AMartRaccoon, Kind);
    DOREPLIFETIME(AMartRaccoon, Hero);
    DOREPLIFETIME(AMartRaccoon, bRiding);
    DOREPLIFETIME_CONDITION(AMartRaccoon, Voice, COND_SkipOwner);
    DOREPLIFETIME_CONDITION(AMartRaccoon, bLamp, COND_SkipOwner);
    DOREPLIFETIME_CONDITION(AMartRaccoon, bNarrow, COND_SkipOwner);
}

void AMartRaccoon::BeginPlay() {
    Super::BeginPlay();
    Stage = AMartStage::Find(GetWorld());
    if (!Stage) return;
    GetMesh()->SetSkeletalMesh(Stage->Raccoon);
    GetMesh()->bCastHiddenShadow = true; // his own shadow stays when his body is hidden from him
    const auto Piece4 = [this](int32 i) { return Stage->Grips.IsValidIndex(i) ? Stage->Grips[i].Get() : nullptr; };
    Paw->SetStaticMesh(Piece4(0) ? Piece4(0) : Stage->Lantern.Get());
    Held->SetStaticMesh(Piece4(0) ? Piece4(0) : Stage->Lantern.Get());
    Toy->SetStaticMesh(Held->GetStaticMesh());
    Knob->SetStaticMesh(Piece4(1));
    LensMesh->SetStaticMesh(Piece4(2));
    HeldLens->SetStaticMesh(Piece4(2));
    Dust->SetStaticMesh(Piece4(3));
    Hold = MakePimpl<deubicho::Grip>(GetTypeHash(GetFName()) + FPlatformTime::Cycles());
    GetMesh()->SetAnimInstanceClass(UMartAnim::StaticClass());
    if (Stage->Skin) for (int32 i = 0; i < GetMesh()->GetNumMaterials(); ++i) GetMesh()->SetMaterial(i, Stage->Coat ? Stage->Coat : Stage->Skin);
}

const FMartMemberView* AMartRaccoon::Self() const {
    const auto* State = GetWorld() ? GetWorld()->GetGameState<AHappyMartState>() : nullptr;
    return State && State->View.Crew.IsValidIndex(Slot) ? &State->View.Crew[Slot] : nullptr;
}

float AMartRaccoon::Pace() const {
    const auto* Me = Self();
    return OwnPace() * (Me ? Me->Gait : 1);
}
float AMartRaccoon::OwnPace() const {
    const auto* Me = Self();
    if (!Me) return Sit != 1 || (Cart && bRiding) ? 0 : FMart::Pace(bIsCrouched ? EStealthMove::Crouch : CastChecked<UMartMovement>(GetCharacterMovement())->bRun ? EStealthMove::Run : EStealthMove::Walk);
    if (Down(Me->Status)) return FMart::CrawlPace;
    if (!Upright(Me->Status) || Me->Locker >= 0) return 0;
    const auto& V = GetWorld()->GetGameState<AHappyMartState>()->View;
    for (const auto& M : V.Crew) if (M.Carrier == Slot) return FMart::CarryPace;
    if (bIsCrouched) return FMart::Pace(EStealthMove::Crouch);
    for (const auto& L : V.Loot) if (L.bHeavy && L.Owner == Slot && !L.bDelivered) return FMart::Pace(EStealthMove::Walk);
    if (Cart && bRiding) return 0;
    const bool bRun = CastChecked<UMartMovement>(GetCharacterMovement())->bRun && !Me->bWinded;
    return FMart::Pace(bRun ? EStealthMove::Run : EStealthMove::Walk) * FMart::Burden(Me->PackValue);
}

bool AMartRaccoon::Dragged() const {
    const auto* Me = Self();
    return Me && Me->Status == int32(EStatus::Captured) && Me->Cell != GetWorld()->GetGameState<AHappyMartState>()->View.Cage;
}

void AMartRaccoon::Enlist(int32 Personality) {
    Kind = Personality;
    bLed = true;
    Torch->SetCastShadows(false);
    GetCharacterMovement()->bRunPhysicsWithNoController = true;
}

void AMartRaccoon::Follow(const FBuddyMove& Move) {
    const bool bLow = Move.stance == EStealthMove::Crouch;
    if (bLow != bIsCrouched) { if (bLow) Crouch(); else UnCrouch(); }
    Go(AMartStage::World(Move.x, Move.y), Move.stance == EStealthMove::Run);
    bWalk = Move.move;
}
void AMartRaccoon::Go(const FVector& Where, bool bRun) {
    CastChecked<UMartMovement>(GetCharacterMovement())->bRun = bRun;
    Toward = Where;
    bWalk = true;
}

FVector AMartRaccoon::Feet() const { return GetActorLocation() - FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight()); }
bool AMartRaccoon::Climbing() const { const auto* Me = Self(); return GetCharacterMovement()->MovementMode == MOVE_Custom || (Me && Me->Climb > 0); }
void AMartRaccoon::Climb(bool bOn) { CastChecked<UMartMovement>(GetCharacterMovement())->bClimb = bOn; }
bool AMartRaccoon::Rung(FVector& Low, FVector& High, FVector& Out) const {
    if (Sit) return false;
    const FVector P = Feet();
    const int32 Here = Dock::CellAt(float(P.X), float(P.Y), float(P.Z) + 20), There = Dock::LinkOf(Here);
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (There < 0 || (State && !State->View.bHatchOpen && Dock::FFloor::Hatch(Here))) return false;
    Low = AMartStage::At(Here);
    High = AMartStage::At(There);
    int32 Top = There;
    if (Low.Z > High.Z) { Swap(Low, High); Top = Here; }
    Out = High;
    const Dock::FFloor Plan;
    for (int32 d = 0; d < 4; ++d) if (Plan.Pass(Top, Dock::Neighbor(Top, d))) { Out += FVector(Dock::DX[d], Dock::DY[d], 0) * 92; break; } // still in the same cell, clear of the hole
    return true;
}

void AMartRaccoon::Say_Implementation(uint8 What) {
    static const TCHAR* Short[] = {TEXT(""), TEXT("É ELE!"), TEXT("Tô escondido."), TEXT("Achei comida!"), TEXT("Mochila cheia."), TEXT("Não consigo chegar aí."), TEXT("Aguenta, tô indo te levantar!"),
        TEXT("Fica quieto... fica quieto..."), TEXT("Já vou!"), TEXT("Bora pra doca!"), TEXT("Deixa comigo."), TEXT("ME AJUDA!"), TEXT("Ninguém se mexe. É o açougueiro.")};
    if (What >= UE_ARRAY_COUNT(Short) || Kind < 0) return;
    // Calm moments get a line of his own.
    const bool bCalm = What == uint8(EBuddySay::Found) || What == uint8(EBuddySay::Coming) || What == uint8(EBuddySay::Hiding);
    Words = bCalm && FMath::FRand() < .35f ? FString(UTF8_TO_TCHAR(deubicho::Bots[Kind % 6][FMath::RandRange(0, 4)].text)) : FString(Short[What]);
    WordsEnd = GetWorld()->GetTimeSeconds() + 1.8 + Words.Len() * .05;
    const bool bBad = What == uint8(EBuddySay::SawHim) || What == uint8(EBuddySay::Scared) || What == uint8(EBuddySay::HelpMe);
    Utter(bBad ? TEXT("GuaSusto") : TEXT("GuaFeliz"), bBad ? 3 : 2, .8f, .85f + .07f * Kind);
}
void AMartRaccoon::Utter(const TCHAR* Throat, int32 Variants, float Volume, float Pitch) {
    if (!Stage) return;
    USoundBase* Take = Stage->Spoken(Hero, Words);
    if (auto* A = Cast<UMartAnim>(GetMesh()->GetAnimInstance()); A && Take) A->Speak(Take, 1, 1, Stage->GetNear(), Words);
    else if (Take) UGameplayStatics::SpawnSoundAttached(Take, GetMesh(), TEXT("cabeca"), FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, true, 1, 1, 0, Stage->GetNear());
    else Stage->Hear(Throat, Variants, GetMesh()->GetSocketLocation(TEXT("cabeca")), Volume, Pitch);
}

AMartProp* AMartRaccoon::CartNear() const {
    AMartProp* Best = nullptr;
    for (TActorIterator<AMartProp> It(GetWorld()); It; ++It)
        if (It->Kind == AMartProp::Cart && FVector::Dist2D(It->GetActorLocation(), GetActorLocation()) < 125 && It->GetActorUpVector().Z > .8f &&
            (!Best || FVector::Dist2D(It->GetActorLocation(), GetActorLocation()) < FVector::Dist2D(Best->GetActorLocation(), GetActorLocation()))) Best = *It;
    return Best;
}

bool AMartRaccoon::Able() const { const auto* Me = Self(); return Me ? Upright(Me->Status) && Me->Locker < 0 : Sit == 1; }
void AMartRaccoon::ServerYard_Implementation(uint8 What) { if (auto* Y = AMartYard::Find(GetWorld())) Y->Ask(this, What); }
void AMartRaccoon::ShowPose_Implementation(FName Clip) {
    const auto* C = Stage ? Stage->Clip(Clip) : nullptr;
    if (!C) return;
    Pose = Clip;
    if (USoundBase* Take = Clip == TEXT("Rir") ? Stage->Spoken(Hero, TEXT("(riso)")) : nullptr) if (auto* A = Cast<UMartAnim>(GetMesh()->GetAnimInstance())) A->Speak(Take, 1, 1, Stage->GetNear());
    PoseEnd = GetWorld()->GetTimeSeconds() + FMath::Max(3.f, float(C->GetPlayLength()) - .1f);
}

void AMartRaccoon::ServerCart_Implementation(bool bRide) {
    if (Cart) { LeaveCart(); return; }
    if (!Able() || bIsCrouched) return;
    auto* C = CartNear();
    if (!C) return;
    int32 Others = 0;
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) Others += *It != this && It->Cart == C && It->bRiding == bRide;
    if (Others >= (bRide ? 1 : 2)) return; // one inside, two pushing
    const FVector Place = C->Stand(0) + FVector(0, 0, 52);
    FHitResult Hit;
    if (!bRide && GetWorld()->SweepSingleByObjectType(Hit, Place, Place + FVector(0, 0, 1), FQuat::Identity, FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionShape::MakeCapsule(20, 40), FCollisionQueryParams(TEXT("Bar"), false, this))) {
        C->Hull()->SetPhysicsLinearVelocity(C->Nose() * 170); // its bar is against a shelf: a tug, and the next time there is room behind it
        return;
    }
    Hitch(C, bRide);
}
void AMartRaccoon::Hitch(AMartProp* C, bool bRide) {
    Cart = C;
    bRiding = bRide;
    Loose = Adrift = 0;
    GetCapsuleComponent()->IgnoreActorWhenMoving(C, true);
    C->Hull()->IgnoreActorWhenMoving(this, true);
    C->Hull()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->DisableMovement();
}
void AMartRaccoon::Haul(AMartProp* C, float Seconds) {
    Hitch(C, false);
    Urge = C->Nose().GetSafeNormal2D();
    UrgeHow = 1;
    HaulEnd = GetWorld()->GetTimeSeconds() + Seconds;
}
bool AMartRaccoon::Pushing() const { return Cart != nullptr && !bRiding; }
float AMartRaccoon::Kilos() const {
    const auto* Me = Self();
    if (!Me) return 0;
    const bool bHeavy = GetWorld()->GetGameState<AHappyMartState>()->View.Loot.ContainsByPredicate([this](const FMartLootView& L) { return L.bHeavy && L.Owner == Slot && !L.bDelivered; });
    return .8f * Me->PackValue + (bHeavy ? 12 : 0);
}
void AMartRaccoon::ServerPush_Implementation(FVector_NetQuantizeNormal Way, uint8 How) {
    const double Now = GetWorld()->GetTimeSeconds();
    if (Now < HaulEnd && Way.IsNearlyZero()) return;
    HaulEnd = -9;
    Urge = FVector(Way.X, Way.Y, 0).GetClampedToMaxSize(1);
    UrgeHow = How;
    UrgeAt = Now;
    CastChecked<UMartMovement>(GetCharacterMovement())->bRun = (How & 1) != 0;
}
bool AMartRaccoon::Urging(FVector& Way, uint8& How) const {
    const double Now = GetWorld()->GetTimeSeconds();
    if (Now > UrgeAt + .5 && Now > HaulEnd) return false; // his line went quiet: nobody pushes for ever
    const auto* Me = Self();
    Way = Urge;
    How = Me && Me->bWinded ? uint8(UrgeHow & ~1) : UrgeHow;
    return true;
}

void AMartRaccoon::EndPlay(const EEndPlayReason::Type Why) { // whoever drops out leaves a cart the others can still bump into
    if (HasAuthority() && IsValid(Cart)) {
        Cart->Hull()->IgnoreActorWhenMoving(this, false);
        Cart->Hull()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    }
    Super::EndPlay(Why);
}
void AMartRaccoon::LeaveCart() {
    if (!Cart) return;
    GetCapsuleComponent()->IgnoreActorWhenMoving(Cart, false);
    Cart->Hull()->IgnoreActorWhenMoving(this, false);
    Cart->Hull()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    const auto* Me = Self();
    HaulEnd = UrgeAt = -9;
    if (!(Me ? Upright(Me->Status) || Down(Me->Status) : Sit == 1)) {} // somebody has him: his feet are not his own
    else if (!bRiding) GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    else {
        TeleportTo(Cart->GetActorLocation() - Cart->Nose() * 85 + FVector(0, 0, 10), GetActorRotation(), false, true);
        GetCharacterMovement()->SetMovementMode(MOVE_Falling);
        LaunchCharacter(Cart->GetVelocity() * .7f + FVector(0, 0, 90), true, true);
    }
    Cart = nullptr;
    bRiding = false;
}

// Alone in the basket, he rows with one foot.
void AMartRaccoon::ServerKick_Implementation() {
    const double Now = GetWorld()->GetTimeSeconds();
    if (!Cart || !bRiding || Now < NextKick) return;
    NextKick = Now + .55;
    const FVector Way = GetControlRotation().Vector().GetSafeNormal2D();
    Cart->Hull()->SetPhysicsLinearVelocity((Cart->GetVelocity() + (Cart->Nose() * .7f + Way * .5f) * 135).GetClampedToMaxSize(520));
    const float Turn = FMath::FindDeltaAngleDegrees(Cart->Nose().Rotation().Yaw, Way.Rotation().Yaw);
    Cart->Hull()->SetPhysicsAngularVelocityInDegrees(FVector(0, 0, FMath::Clamp(Turn * 1.4f, -110.f, 110.f)));
}

void AMartRaccoon::Wheel(float Dt) {
    if (!Cart) return;
    const double Now = GetWorld()->GetTimeSeconds();
    if (HasAuthority() && (!Able() || Climbing() || Cart->GetActorUpVector().Z < .6f || (bLed && !bRiding && Now > HaulEnd))) { LeaveCart(); return; }
    if (bRiding) {
        SetActorLocation(Cart->GetActorLocation() + FVector(0, 0, 34));
        return;
    }
    // Every machine puts him at the bar; walls and shelves still stop him.
    Lane = 0;
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (*It != this && It->Cart == Cart && !It->bRiding) Lane = It->Hero > Hero ? 15 : -15;
    const FVector Rush = Cart->GetVelocity() * FVector(1, 1, 0), To = Cart->Stand(Lane) + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2);
    FHitResult Hit;
    SetActorLocation(GetActorLocation() + (To - GetActorLocation()).GetClampedToMaxSize((700 + Rush.Size()) * Dt), true, &Hit);
    if (Hit.bBlockingHit) SetActorLocation(GetActorLocation() + FVector::VectorPlaneProject(To - GetActorLocation(), Hit.ImpactNormal).GetClampedToMaxSize((700 + Rush.Size()) * Dt), true);
    SetActorRotation(FRotator(0, Cart->Nose().Rotation().Yaw, 0));
    Adrift = FVector::Dist2D(GetActorLocation(), To);
    GetCharacterMovement()->Velocity = Adrift < 30 ? Rush : FVector::ZeroVector; // his legs, his noise and his breath go by this
    if (!HasAuthority()) return;
    Loose = Adrift > 60 ? Loose + Dt : 0;
    if (Loose > .4f || Adrift > 210) LeaveCart(); // it got away from him, or a shelf has him: he is never tied to it
}

bool AMartRaccoon::FirstPerson() const {
    const auto* Me = Self();
    return Kind < 0 && (Me ? Me->Status != int32(EStatus::Dead) && Me->Status != int32(EStatus::Extracted) : Sit > 0);
}

void AMartRaccoon::ServerView_Implementation(bool bLight, bool bTight) { bLamp = bLight; bNarrow = bLight && bTight; }
bool AMartRaccoon::Lights(const FVector& Where) const {
    const FVector To = Where - Torch->GetComponentLocation();
    return Torch->IsVisible() && To.SizeSquared() < FMath::Square(FMath::Lerp(1500.f, 2600.f, Squeeze)) && FVector::DotProduct(To.GetSafeNormal(), Aim.Vector()) > FMath::Lerp(.9f, .975f, Squeeze);
}

void AMartRaccoon::Struck(const FVector& From) {
    const FVector Away = (GetActorLocation() - From).GetSafeNormal2D();
    LaunchCharacter(Away * 360 + FVector(0, 0, 150), true, true);
}

void AMartRaccoon::Jolt(const FVector& From) {
    const float Side = FVector::DotProduct((From - GetActorLocation()).GetSafeNormal2D(), GetControlRotation().RotateVector(FVector::RightVector));
    RollSpeed += (Side >= 0 ? -1 : 1) * 260;
    NodSpeed -= 190;
    Trauma = 1;
    if (Hold) Hold->Hit(1, Side >= 0 ? 1 : -1);
    Aim += FRotator(-35, Side >= 0 ? -70 : 70, 0); // the light flies off with the hand
}

bool AMartRaccoon::IsRunning() const {
    return !bIsCrouched && CastChecked<UMartMovement>(GetCharacterMovement())->bRun && GetVelocity().Size2D() > 200;
}

// Local player only.
void AMartRaccoon::Drive(const FVector& Stick, bool bRun, bool bCrouch, float FovBase, bool bCalm, float Fear) {
    if (Pushing()) {
        if (const double Now = GetWorld()->GetTimeSeconds(); Now > NextPush) { NextPush = Now + .033; ServerPush(Stick.GetSafeNormal2D(), uint8((bRun ? 1 : 0) | (bCrouch ? 2 : 0))); }
        bCrouch = false; // heels in, see Trolley::FIn::brake
    }
    if (!bLed) CastChecked<UMartMovement>(GetCharacterMovement())->bRun = bRun && !bCrouch;
    if (!bLed && bCrouch != bIsCrouched) { if (bCrouch) Crouch(); else UnCrouch(); }
    if (!Stick.IsNearlyZero()) AddMovementInput(Stick.GetSafeNormal());
    Peer(GetWorld()->GetDeltaSeconds(), FovBase, bCalm, Fear);
}

void AMartRaccoon::Stretch(const FVector& To, float Long, deubicho::EHold What) {
    ReachTo = To;
    ReachLong = Long;
    ReachKind = What;
    ReachEnd = GetWorld()->GetTimeSeconds() + Long;
}

void AMartRaccoon::Fidget(deubicho::EPaw What) {
    for (const USkeletalMeshComponent* C : {GetMesh(), Hands.Get()}) if (auto* A = Cast<UMartAnim>(C->GetAnimInstance())) A->PawLife.Start(What);
}
void AMartRaccoon::ServerSign_Implementation(uint8 Which) {
    const double Now = GetWorld()->GetTimeSeconds();
    if (Which >= deubicho::PawSigns || Now < NextSign || !Able() || Climbing() || Cart) return;
    NextSign = Now + .6;
    ShowSign(Which);
}
void AMartRaccoon::ShowSign_Implementation(uint8 Which) { if (Which < deubicho::PawSigns) Fidget(deubicho::EPaw(int32(deubicho::EPaw::Thumb) + Which)); }

// Two short feelers to his left at the height of a paw: one where the fingers would land, one by his shoulder. Only the second finds something: it ends in between, and he holds on to the edge.
void AMartRaccoon::Beside(deubicho::FPawsIn& In, const FVector& From, float Yaw, float Size) const {
    const FRotator Flat(0, Yaw, 0);
    const auto Feel = [&](float Ahead) {
        FHitResult Hit;
        const FVector Start = From + Flat.RotateVector(FVector(Ahead, 0, -8)) * Size;
        if (!GetWorld()->LineTraceSingleByObjectType(Hit, Start, Start - Flat.RotateVector(FVector(0, 32, 0)) * Size, FCollisionObjectQueryParams(ECC_WorldStatic)) || Hit.bStartPenetrating) return false;
        In.wall = Hit.Distance / Size;
        In.shelf = Hit.Component.IsValid() && Hit.Component->ComponentHasTag(TEXT("Shelf"));
        return true;
    };
    if (!Feel(24) && Feel(4)) In.corner = 17;
}

void AMartRaccoon::Peer(float Dt, float FovBase, bool bCalm, float Fear) {
    if (TryFear >= 0) Fear = TryFear;
    if (TryMania > 0) Fidget(deubicho::EPaw(FMath::Min(TryMania, deubicho::PawManias)));
    if (TrySign > 0) ServerSign(uint8(FMath::Min(TrySign, deubicho::PawSigns) - 1));
    if (TryFright > 0) Fidget(deubicho::EPaw::Fright);
    TryMania = TrySign = TryFright = 0;
    FearNow = Fear;
    const float Rush = IsRunning() ? 1 : 0;
    Trauma = FMath::Max(0.f, Trauma - Dt * 1.6f);
    const float T = GetWorld()->GetTimeSeconds(), S = bCalm ? 0 : Trauma * Trauma;
    PeerAt = T;
    Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, FovBase + (bCalm ? 0 : Rush * 7), Dt, 4));
    Camera->SetRelativeRotation(FRotator(3 * S * FMath::PerlinNoise1D(T * 17), 3 * S * FMath::PerlinNoise1D(T * 19 + 40), 4 * S * FMath::PerlinNoise1D(T * 15 + 80)));
    const auto* Me = Self();
    const bool bTowed = Dragged() && bPulled, bFlat = Me && Down(Me->Status), bUp = Climbing();
    const float Speed = GetVelocity().Size2D();
    Stride += Dt * Speed / (bIsCrouched ? 21 : 31);
    const float Bob = bCalm || bUp || GetCharacterMovement()->IsFalling() ? 0 : FMath::Clamp(Speed / 150, 0.f, 1.7f), Breath = bCalm ? 0 : FMath::Sin(T * (1.7f + Fear * 5)) * (.35f + Fear * .9f);
    // How tall he is decides how big the store looks. The height is taken from the floor, so a capsule that shrinks when he crouches does not jolt it.
    const float Goal = bFlat ? 19 : bIsCrouched ? EyeTall * .6f : EyeTall;
    EyeNow = EyeNow <= 0 ? Goal : FMath::FInterpTo(EyeNow, Goal, Dt, 11);
    FVector Place = Feet() + FVector(0, 0, EyeNow + (FMath::Abs(FMath::Sin(Stride)) * 2.1f * Bob + Breath) * EyeTall / 80) + FRotator(0, GetViewRotation().Yaw, 0).RotateVector(FVector(3, FMath::Sin(Stride) * 1.1f * Bob, 0)); // 3 cm: against a wall the near plane stays on this side of it
    if (bTowed) { // on his back behind the Fiscal, the head dragging on the tiles
        Place = Head + FVector(0, 0, 5);
        Place.Z = FMath::Max(Place.Z, AMartStage::Ground(Head) + 18);
        if (!EyeWas.IsZero() && FVector::Dist(EyeWas, Place) < 250) Place = FMath::VInterpTo(EyeWas, Place, Dt, bCalm ? 6 : 15);
    }
    if (bTowed != bWasPulled) { // caught, or let go: the same eyes, one movement
        bWasPulled = bTowed;
        EyeSlip = EyeWas.IsZero() || FVector::Dist(EyeWas, Place) > 250 ? FVector::ZeroVector : EyeWas - Place;
    }
    EyeSlip *= FMath::Exp(-7 * Dt);
    EyeWas = Place + EyeSlip;
    Arm->SetWorldLocation(EyeWas);
    RollSpeed += (((bFlat ? 21.f : bTowed ? 9.f : 0.f) - Roll) * 60 - RollSpeed * 8) * FMath::Min(Dt, .03f);
    Roll += RollSpeed * FMath::Min(Dt, .03f);
    NodSpeed += (-Nod * 70 - NodSpeed * 9) * FMath::Min(Dt, .03f);
    Nod += NodSpeed * FMath::Min(Dt, .03f);
    Camera->AddLocalRotation(FRotator(bCalm ? 0 : Nod, 0, (bCalm ? 0 : Roll) + FMath::Sin(Stride) * .45f * Bob));
    Glow->SetVisibility(true);
    Glow->SetLightingChannels(false, true, false); // the moon's: only his own paws and the bar of his cart are on it indoors
    Glow->SetWorldLocation(Camera->GetComponentLocation() + Camera->GetComponentQuat().RotateVector(FVector(-3, 0, 13)));
    Glow->SetIntensity(PawLight * (Torch->IsVisible() ? 1.f : FMath::Lerp(.3f, 1.f, AMartStage::Find(GetWorld()) ? AMartStage::Find(GetWorld())->Supplied() : 1.f))); // a hand's width of it, so that his own fist is never a black hole. At a metre it is nothing

    // His own two arms. Centimetres of a raccoon of one metre, from the eyes: forward, right, up.
    const bool bArms = Hands->GetSkeletalMeshAsset() && Hands->GetBoneIndex(TEXT("bracoE")) != INDEX_NONE;
    if (Hands->IsVisible() != bArms) Hands->SetVisibility(bArms);
    if (!bArms) { Paw->SetVisibility(false, true); Toy->SetVisibility(false); Leak->SetVisibility(false); return; }
    const auto* Tonight = GetWorld()->GetGameState<AHappyMartState>();
    const bool bHeavy = Me && Tonight->View.Loot.ContainsByPredicate([this](const FMartLootView& L) { return L.bHeavy && L.Owner == Slot && !L.bDelivered; });
    const bool bBoth = bUp || bTowed || bHeavy || (Cart && !bRiding) || Sit == 2;
    const bool bBusy = Me && ((Me->Status == int32(EStatus::Captured) && Me->Picking > 0 && !bTowed) || Tonight->View.Crew.ContainsByPredicate([this](const FMartMemberView& M) { return M.Helper == Slot; }));
    Hands->SetRelativeScale3D(FVector(GetMesh()->GetRelativeScale3D().Z * PawSize));
    const float Tall4 = FMath::Max(.1f, float(Hands->GetRelativeScale3D().Z));
    const FVector Shoulders(PawAhead, 0, -PawDrop);
    FVector Left = FVector::ZeroVector, Right = FVector::ZeroVector; // where they hold on, if they do
    if (const auto* Body4 = Cast<UMartAnim>(GetMesh()->GetAnimInstance()); bUp && Body4 && Body4->Gait.out.grab) { // the same two paws everybody else sees, on the same rungs
        for (int32 s = 0; s < 2; ++s) {
            const auto& H = Body4->Gait.out.hand[s];
            FVector To = Camera->GetComponentTransform().InverseTransformPositionNoScale(GetMesh()->GetComponentTransform().TransformPosition(FVector(H.x, H.y, H.z))) / Tall4;
            To -= Shoulders / Tall4;
            To = FVector(FMath::Clamp(To.X, 13., 30.), FMath::Clamp(To.Y, -20., 20.), FMath::Clamp(To.Z, -24., 16.));
            (s ? Right : Left) = To;
        }
    } else if (bUp) { const float Hand = float(Feet().Z) / 26; Left = FVector(24, -9, -3 + 9 * FMath::Sin(Hand)); Right = FVector(24, 9, -3 - 9 * FMath::Sin(Hand)); }
    else if (bTowed) { Left = FVector(20, -12, -6 + 7 * FMath::Sin(T * 9)); Right = FVector(20, 12, -6 + 7 * FMath::Cos(T * 8)); }
    else if (Pushing()) for (int32 s = 0; s < 2; ++s) { // on the bar, wherever it really is; one goes to his mouth when something fell
        const FVector To = (Camera->GetComponentTransform().InverseTransformPositionNoScale(Cart->Bar(Lane + (s ? -1 : 1) * (Lane != 0 ? 8 : 14))) - Shoulders) / Tall4;
        (s ? Right : Left) = !s && T < Guilt && T > Guilt - 1.9 ? FVector(14, -5, -10) : FVector(FMath::Clamp(To.X - 4, 12., 30.), FMath::Clamp(To.Y, -20., 20.), FMath::Clamp(To.Z, -24., 16.));
    }
    else if (bBoth) { Left = FVector(24, -11, -14); Right = FVector(24, 11, -14); }
    else if (bBusy) Left = FVector(26 + 1.5f * FMath::Sin(T * 17), -4 + 2 * FMath::Sin(T * 11), -9);
    else if (bFlat) Left = FVector(20 + 6 * FMath::Sin(Stride), -10, -12);
    FHitResult Wall; // no paws through a shelf
    const float Room = GetWorld()->LineTraceSingleByObjectType(Wall, EyeWas, EyeWas + Camera->GetForwardVector() * 42, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Wall.Distance / 42 : 1;
    auto* A = Cast<UMartAnim>(Hands->GetAnimInstance());
    const bool bAway = bBoth || (Me && Me->Status == int32(EStatus::Captured)) || Stage->bFilming;
    using deubicho::EHold;
    deubicho::FPawsIn In;
    In.dt = Dt;
    In.speed = Speed;
    In.stride = Stride;
    if (const FRotator Turned = (GetViewRotation() - LookWas).GetNormalized(); Dt > 0 && FMath::Abs(Turned.Yaw) < 90) { In.yawRate = Turned.Yaw / Dt; In.pitchRate = Turned.Pitch / Dt; }
    In.fear = Fear;
    In.room = Room;
    In.lens = FMath::Max(1.f, 10 - PawAhead) / Tall4; // the near plane, in his own centimetres
    if (T < ReachEnd) In.reach = FMath::Clamp(1 - float(ReachEnd - T) / ReachLong, 0.f, 1.f);
    In.grip = ReachKind;
    In.hold = bUp ? EHold::Rung : bTowed || bFlat ? EHold::Claw : bHeavy ? EHold::Box : bBoth ? EHold::Cart : bBusy ? EHold::Knob : EHold::Free;
    In.both = bBoth;
    if (In.reach >= 0 && !bBoth) { In.hold = EHold::Free; Left = ReachTo; }
    for (int32 k = 0; k < 3; ++k) { In.at[0][k] = float(Left[k]); In.at[1][k] = float(Right[k]); }
    In.who = FMath::Clamp(Hero, 0, 3);
    In.run = IsRunning();
    In.crouch = bIsCrouched;
    In.air = GetCharacterMovement()->IsFalling();
    In.calm = bCalm;
    In.lamp = !bAway && FistMesh->GetStaticMesh();
    In.rest = false; // in front of his eyes nothing fidgets
    In.one = true;
    if (In.hold == EHold::Free && Room > .6f) Beside(In, EyeWas, GetViewRotation().Yaw, Tall4);
    static const deubicho::FPawsOut Limp;
    const deubicho::FPawsOut& Life = A ? A->PawLife.Tick(In) : Limp;
    const FVector Neck = UMartAnim::Neck();
    if (A) A->bPaws = true;
    const FQuat Now = Camera->GetComponentQuat(); // the hands follow the eyes a moment late
    Sway = FQuat::Slerp(Sway, Now, FMath::Min(1.f, Dt * 13));
    const FQuat Turn = (bCalm ? FQuat::Identity : Now.Inverse() * Sway) * FRotator(0, -90, 0).Quaternion(); // the model looks along +Y
    Hands->SetRelativeLocationAndRotation(Shoulders - Turn.RotateVector(Neck) * Tall4, Turn);
    Carry(Dt, bCalm, Fear, Room, bAway || Life.hands, bFlat, Life);
    LookWas = GetViewRotation();
    if (A) A->bLone = Paw->IsVisible() || (!Life.bare && !bAway && !Life.hands);
    Toy->SetVisibility(Life.toy);
    if (Life.toy) Toy->SetRelativeTransform(UMartAnim::Held(Hands->GetSkeletalMeshAsset(), Life.spin));
    if (Shown() == bool(GetMesh()->bOwnerNoSee)) { GetMesh()->SetOwnerNoSee(!Shown()); Held->SetOwnerNoSee(!Shown()); HeldLens->SetOwnerNoSee(!Shown()); GetMesh()->SetHiddenInGame(false); Glow->SetRelativeLocation(FVector::ZeroVector); Camera->PostProcessSettings.AutoExposureBias = 6.35f; Camera->SetRelativeLocation(FVector::ZeroVector); ShotLong = 0; }
    if (Shown()) Trail(Dt, bCalm);
}

// Over his shoulder. A ball the size of the lens goes out from his head: it comes in at once when something is in the way and out again slowly, so no wall and no shelf ever stands between the two.
void AMartRaccoon::Trail(float Dt, bool bCalm) {
    const AMartRaccoon* On = this;
    if (Outside >= 0 && Whom >= 0) for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (It->Hero == Whom && !It->IsHidden()) On = *It;
    FRotator View = GetViewRotation();
    if (Outside >= 0) { ShotYaw = On == this ? float(View.Yaw) + Outside : ShotYaw + FMath::FindDeltaAngleDegrees(ShotYaw, float(On->GetActorRotation().Yaw) + Outside) * FMath::Min(1.f, Dt * 3); View = FRotator(-8, ShotYaw, 0); }
    View.Pitch = FMath::Clamp(FRotator::NormalizeAxis(View.Pitch), -65., 55.);
    const float Tall4 = On->EyeTall * (On->bIsCrouched ? .72f : 1.f), Speed = On->GetVelocity().Size2D();
    const FVector Want = On->Feet() + FVector(0, 0, Tall4 + 6);
    ShotAt = ShotLong <= 0 || FVector::DistSquared(ShotAt, Want) > FMath::Square(200.f) ? Want : FMath::VInterpTo(ShotAt, Want, Dt, 14); // his bouncing stays his
    const FVector Shoulder = ShotAt + FRotator(0, View.Yaw, 0).RotateVector(FVector(0, Outside >= 0 ? 0 : 24, 0));
    const float Far = (On->bIsCrouched ? 118 : FMath::Lerp(138.f, 172.f, FMath::Clamp(Speed / 420, 0.f, 1.f))) * (Outside >= 0 ? StepBack : 1);
    FCollisionQueryParams Skip(TEXT("Trail"), false, this);
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) Skip.AddIgnoredActor(*It);
    FHitResult Hit;
    const FCollisionShape Ball = FCollisionShape::MakeSphere(11);
    const bool bSide = GetWorld()->SweepSingleByChannel(Hit, ShotAt, Shoulder, FQuat::Identity, ECC_Camera, Ball, Skip);
    const FVector From = bSide ? Hit.Location : Shoulder;
    const float Room4 = GetWorld()->SweepSingleByChannel(Hit, From, From - View.Vector() * Far, FQuat::Identity, ECC_Camera, Ball, Skip) ? FMath::Max(8.f, Hit.Distance) : Far;
    ShotLong = ShotLong <= 0 || Room4 < ShotLong ? Room4 : FMath::FInterpTo(ShotLong, Room4, Dt, 3.2f);
    const float T = GetWorld()->GetTimeSeconds(), Live = bCalm ? 0 : .35f + .5f * FMath::Clamp(Speed / 420, 0.f, 1.f) + 3 * Trauma * Trauma; // somebody is holding it
    Camera->SetWorldLocationAndRotation(From - View.Vector() * ShotLong, View + FRotator(FMath::PerlinNoise1D(T * .7f), FMath::PerlinNoise1D(T * .6f + 40), 0) * Live);
    Glow->SetWorldLocation(ShotAt + FRotator(0, View.Yaw, 0).RotateVector(FVector(-46, -58, 62))); // high behind one shoulder: an edge on his fur, never on the walls
    Glow->SetLightingChannels(false, false, true);
    Glow->SetIntensity(PeltLight);
    Camera->PostProcessSettings.AutoExposureBias = 6.35f + Bright;
    if (On == this) { const bool bNear4 = ShotLong < 46; if (bool(GetMesh()->bHiddenInGame) != bNear4) { GetMesh()->SetHiddenInGame(bNear4); Held->SetHiddenInGame(bNear4, true); } } // against a wall he would fill the picture
    for (USceneComponent* C : {(USceneComponent*)Hands.Get(), (USceneComponent*)Paw.Get()}) C->SetVisibility(false, true);
    bTucked = false;
    Dust->SetVisibility(false);
    Leak->SetVisibility(false);
}

void AMartRaccoon::Carry(float Dt, bool bCalm, float Fear, float Room, bool bAway, bool bFlat, const deubicho::FPawsOut& Life) {
    if (!Hold || !FistMesh->GetStaticMesh()) return;
    const auto* Me = Self();
    const FRotator Eyes = GetViewRotation(), Turned = (Eyes - LookWas).GetNormalized();
    LookWas = Eyes;
    Winded4 = Fear > .6f ? 1 : FMath::Max(0.f, Winded4 - Dt / 6); // six seconds to get his breath back
    deubicho::FGripIn In;
    In.dt = Dt;
    In.speed = GetVelocity().Size2D();
    In.stride = Stride;
    if (Dt > 0 && FMath::Abs(Turned.Yaw) < 90) { In.yawRate = Turned.Yaw / Dt; In.pitchRate = Turned.Pitch / Dt; } // a jump that long is a teleport
    In.fear = Fear;
    In.room = Room;
    In.relief = Fear > .6f ? 0 : Winded4;
    In.run = IsRunning();
    In.crouch = bIsCrouched;
    In.air = GetCharacterMovement()->IsFalling();
    In.flat = bFlat;
    In.hidden = Me && Me->Locker >= 0;
    In.away = bAway;
    In.on = bLamp;
    In.calm = bCalm;
    In.fewFlashes = Stage->Soft();
    if (TryFault >= 0) { Hold->Fail(TryFault); TryFault = -1; }
    const deubicho::FGripOut Out = Hold->Tick(In);
    if (Out.knock) Stage->Hear2D(TEXT("LanternaBate"), 0, .7f);
    const FQuat Lag = Camera->GetComponentQuat().Inverse() * Aim.Quaternion(); // it points where the light goes
    FRotator Off = Lag.Rotator();
    Off.Pitch = FMath::Clamp(Off.Pitch, -30., 30.);
    Off.Yaw = FMath::Clamp(Off.Yaw, -30., 30.);
    Off.Roll = 0;
    // In the same small space as his arms, so that whoever plays with the lamp finds it. At rest it lies a little further out.
    const float Plays = FMath::Clamp(FMath::Sqrt(FMath::Square(Life.lamp[0]) + FMath::Square(Life.lamp[1]) + FMath::Square(Life.lamp[2])) / 6, 0.f, 1.f);
    const FVector Place = FVector(PawAhead, 0, -PawDrop) + FVector(GripX + Out.pos[0] + Life.lamp[0], GripY + Out.pos[1] + Life.lamp[1], GripZ + Out.pos[2] + Life.lamp[2]) * PawSize + FVector(0, 3.5, -2) * (1 - Plays);
    const FQuat Lies = Off.Quaternion() * FRotator(Out.rot[0] + Life.lean[0], Out.rot[1] + Life.lean[1], Out.rot[2] + Life.lean[2]).Quaternion() * FRotator(0, -90, 0).Quaternion();
    Paw->SetRelativeScale3D(FVector(PawSize));
    Paw->SetRelativeLocationAndRotation(Place + FVector(0, 0, Life.tuck), Lies);
    Thumb->SetRelativeRotation(FRotator(0, 0, Out.thumb));
    Knob->SetRelativeLocation(FVector(0, 5, 2.15 - .17 * Out.button));
    const bool bSeen = !Out.gone && !Life.bare;
    bTucked = !Out.gone && Life.bare;
    for (UStaticMeshComponent* M : {Paw.Get(), FistMesh.Get(), Thumb.Get(), Knob.Get()}) if (M->IsVisible() != bSeen) M->SetVisibility(bSeen);
    const bool bLit = !Out.gone && Torch->IsVisible() && Out.light > .08f, bBright = bSeen && bLit;
    if (LensMesh->IsVisible() != bBright) LensMesh->SetVisibility(bBright);
    if (Leak->IsVisible() != bBright) Leak->SetVisibility(bBright);
    Leak->SetIntensity(Bounce * Out.light);
    Glimmer = Out.light;
    Wobble = FRotator(Out.beam[0], Out.beam[1], 0);
    LensAt = Camera->GetComponentTransform().TransformPosition(Place + Lies.RotateVector(FVector(0, 15 * PawSize, 0))); // where the lens would be if his paw had nothing better to do: the light never plays along
    Motes(bLit && !bAway);
}

// Each speck has a place of its own in the store and falls slowly through it; the box of them goes along with him.
void AMartRaccoon::Motes(bool bOn) {
    static constexpr int32 Many = 110;
    static constexpr double Wide = 300;
    if (!Dust->GetStaticMesh()) return;
    if (Dust->IsVisible() != bOn) Dust->SetVisibility(bOn);
    if (!bOn) return;
    const FVector Middle = EyeWas + Aim.Vector() * 170;
    const double T = GetWorld()->GetTimeSeconds();
    TArray<FTransform> All;
    All.Reserve(Many);
    for (int32 i = 0; i < Many; ++i) {
        const double A = FMath::Frac(i * .7548776662), B = FMath::Frac(i * .5698402910), C = FMath::Frac(i * .4301597090);
        const FVector Own(A * Wide + 9 * FMath::Sin(T * .21 + i) + T * 1.3, B * Wide + 9 * FMath::Cos(T * .17 + i * 2.), C * Wide - T * (1.1 + A));
        FVector P;
        for (int32 k = 0; k < 3; ++k) P[k] = Middle[k] + (FMath::Frac((Own[k] - Middle[k]) / Wide) - .5) * Wide;
        All.Emplace(FRotator(i * 40, i * 75 + T * 20, 0), P, FVector(.7 + 1.1 * B));
    }
    if (Dust->GetInstanceCount() != Many) { Dust->ClearInstances(); Dust->AddInstances(All, false, true); }
    else Dust->BatchUpdateInstancesTransforms(0, All, true, true, true);
}

void AMartRaccoon::ShowOnce_Implementation(uint8 Move) {
    auto* A = Cast<UMartAnim>(GetMesh()->GetAnimInstance());
    if (A) A->PawLife.Stop();
    if (FirstPerson() && (Move == 0 || Move == 2)) Stretch(Move == 2 ? FVector(27, -3, -3) : FVector(25, -3, -15));
    if (FirstPerson() && Move == 1) Stretch(FVector(26, -7, 3), .4f);
    if (Move == 4) { // the cart hit something and something fell: a jolt, and then he looks about
        if (A) A->Gait.Trip();
        Trauma = FMath::Min(1.f, Trauma + .4f);
        NodSpeed -= 90;
        Guilt = GetWorld()->GetTimeSeconds() + 2.7;
        Words = TEXT("Ninguém viu, né?");
        WordsEnd = Guilt + .4;
        return;
    }
    if (Move == 3) {
        if (A) A->Gait.Trip();
        if (Hold) Hold->Hit(.7f, GetUniqueID() & 1 ? 1 : -1);
        Trauma = FMath::Min(1.f, Trauma + .45f);
        NodSpeed -= 60;
        if (Stage) Stage->Hear(TEXT("ImpSaco"), 2, GetActorLocation(), .45f, FMath::FRandRange(1.1f, 1.3f));
        return;
    }
    if (A && Stage) A->Once(Stage->Clip(Move == 2 ? TEXT("PegarPrateleira") : TEXT("Pegar")), Move == 1 ? 2.2f : 1.4f);
}

void AMartRaccoon::Throw() {
    const FRotator Toss(FMath::ClampAngle(GetControlRotation().Pitch + 14., -20., 50.), GetControlRotation().Yaw, 0);
    AMartProp::Spawn(GetWorld(), FMath::RandRange(0, 15), FTransform(Toss, GetActorLocation() + FVector(0, 0, 34) + Toss.Vector() * 38), Toss.Vector() * 950 + GetVelocity() * .5f);
    ShowOnce(1);
}
void AMartRaccoon::Lob(const FVector& Where) {
    const FVector From = GetActorLocation() + FVector(0, 0, 60), To = Where + FVector(0, 0, 15) - From;
    const double Air = .35 + To.Size2D() / 900;
    SetActorRotation(FRotator(0, To.Rotation().Yaw, 0));
    AMartProp::Spawn(GetWorld(), FMath::RandRange(0, 15), FTransform(From), FVector(To.X, To.Y, To.Z + 490 * Air * Air) / Air);
    ShowOnce(1);
}

// Sprinting into a shelf brings some of it down, and he hears it.
void AMartRaccoon::MoveBlockedBy(const FHitResult& Impact) {
    Super::MoveBlockedBy(Impact);
    if (!HasAuthority() || !Impact.Component.IsValid() || !Impact.Component->ComponentHasTag(TEXT("Shelf"))) return;
    const float Now = GetWorld()->GetTimeSeconds();
    if (Now < ShelfReady || !IsRunning() || (GetVelocity().GetSafeNormal2D() | Impact.ImpactNormal) > -.75f) return;
    ShelfReady = Now + 2.5f;
    const FVector Out = Impact.ImpactNormal, Side = FVector::CrossProduct(Out, FVector::UpVector);
    for (int32 i = 0; i < 6; ++i)
        AMartProp::Spawn(GetWorld(), FMath::RandRange(0, 15), FTransform(FRotator(FMath::FRandRange(-40.f, 40.f), FMath::FRandRange(0.f, 360.f), 0),
            Impact.ImpactPoint + Out * 14 + Side * FMath::FRandRange(-70.f, 70.f) + FVector(0, 0, FMath::FRandRange(20.f, 110.f))), Out * FMath::FRandRange(60.f, 190.f) + FVector(0, 0, 60));
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>()) {
        State->Clatter(GetActorLocation());
        State->Spill(GetActorLocation());
    }
    ShowOnce(3);
}

void AMartRaccoon::Tailor(USkeletalMeshComponent* Body, int32 Hero, const AMartStage* From, TArray<TObjectPtr<UStaticMeshComponent>>* Out) {
    static const FLinearColor Hood[] = {{1, .08f, .06f}, {.95f, .55f, .06f}, {.12f, .42f, .16f}, {.42f, .16f, .7f}};
    static const FVector Build[] = {{1.05, 1.02, 1.05}, {1.16, 1.18, .97}, {.97, .97, 1.06}, {.90, .90, .87}};
    const int32 h = FMath::Clamp(Hero, 0, 3);
    USkeletalMesh* Breed = From->Breeds.IsValidIndex(h) && From->Breeds[h] ? From->Breeds[h].Get() : From->Raccoon.Get();
    if (Breed && Body->GetSkeletalMeshAsset() != Breed) Body->SetSkeletalMesh(Breed); // four raccoons, four faces, the same bones
    if (Body->GetBoneIndex(TEXT("olhoE")) != INDEX_NONE) { // sculpted whole: his own shape, clothes and colours, and a coat of real strands
        static const float Tall[] = {.94f, .74f, .86f, .62f}; // 00_Escala.png: the leader, the round one, the lean one, the little one
        Body->SetRelativeScale3D(FVector(Tall[h]));
        Body->EmptyOverrideMaterials();
        Body->SetForcedLOD(1); // shortcut: the most detailed level always, the reduced ones came out white. Take it off when mapa.py makes levels that keep the vertex colours
        if (From->Hides.Num() == 3) { // cloth, shine, leather, by the name of the slot: the same rule as veste() in mapa.py, for a mesh that was saved without them
            const TArray<FName> Slots = Body->GetMaterialSlotNames();
            const auto Has = [](const FString& In, std::initializer_list<const TCHAR*> Any) { for (const TCHAR* W : Any) if (In.Contains(W)) return true; return false; };
            for (int32 i = 0; i < Slots.Num(); ++i) {
                const FString Name = Slots[i].ToString();
                const int32 Which = Has(Name, {TEXT("olho"), TEXT("nariz"), TEXT("dente"), TEXT("boca")}) ? 1 : Has(Name, {TEXT("couro"), TEXT("plastico"), TEXT("metal"), TEXT("lata")}) ? 2 : 0;
                if (From->Hides[Which]) Body->SetMaterial(i, From->Hides[Which]);
            }
        }
        const TArray<USceneComponent*> Children = Body->GetAttachChildren();
        for (USceneComponent* C : Children) if (auto* Old = Cast<UGroomComponent>(C)) Old->DestroyComponent();
        for (UObject* O : From->Furs) if (const auto* G = Cast<UGroomAsset>(O)) if (const FString Name = G->GetName().RightChop(2); Body->GetSkeletalMeshAsset()->GetPathName().Contains(Name)) { UMartFur::Wear(Body, FPackageName::GetLongPackagePath(G->GetOutermost()->GetName()), Name, From->Hair); break; }
        return;
    }
    Body->SetRelativeScale3D(Build[h] * .85);
    for (int32 i = 0; i < Body->GetNumMaterials(); ++i) {
        if (!Cast<UMaterialInstanceDynamic>(Body->GetMaterial(i)) && From->Coat) Body->SetMaterial(i, From->Coat);
        if (auto* M = Body->CreateDynamicMaterialInstance(i)) M->SetVectorParameterValue(TEXT("Tinta"), Hood[h]);
    }
    if (h == 0 || !From->Wardrobe.IsValidIndex(h - 1) || !From->Wardrobe[h - 1] || !Body->GetSkeletalMeshAsset()) return;
    auto* W = NewObject<UStaticMeshComponent>(Body->GetOwner()); // sculpted on the head at rest
    W->SetStaticMesh(From->Wardrobe[h - 1]);
    W->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    W->SetupAttachment(Body, TEXT("cabeca"));
    W->SetRelativeTransform(FTransform(Body->GetSkeletalMeshAsset()->GetComposedRefPoseMatrix(TEXT("cabeca"))).Inverse());
    W->RegisterComponent();
    if (Out) Out->Add(W);
}

void AMartRaccoon::Tick(float Dt) {
    Super::Tick(Dt);
    if (!Stage) return;
    const auto* Me = Self();
    const bool bFacing = FirstPerson() && Me && Upright(Me->Status);
    bUseControllerRotationYaw = bFacing && !Pushing(); // at the bar only his eyes are free
    GetCharacterMovement()->bOrientRotationToMovement = !bFacing;
    if (!Talker && !IsLocallyControlled() && GetPlayerState() && GetNetMode() != NM_DedicatedServer && GetNetMode() != NM_Standalone) {
        Talker = UVOIPTalker::CreateTalkerForPlayer(GetPlayerState()); // their voice comes from their mouth and fades with distance
        if (Talker) { Talker->Settings.ComponentToAttachTo = GetMesh(); Talker->Settings.AttenuationSettings = Stage->GetNear(); }
    }
    Wheel(Dt);
    if (Dressed != Hero) { // red and the plan, yellow, round and the cap, green, lean and glasses, purple, small and the headphones
        Dressed = Hero;
        for (auto& W : Worn) if (W) W->DestroyComponent();
        Worn.Empty();
        Tailor(GetMesh(), Hero, Stage, &Worn);
        USkeletalMesh* Own = Stage->Paws.IsValidIndex(Hero) ? Stage->Paws[Hero].Get() : nullptr;
        Hands->SetSkeletalMesh(Own ? Own : GetMesh()->GetSkeletalMeshAsset());
        Hands->SetRelativeScale3D(FVector(GetMesh()->GetRelativeScale3D().Z));
        Hands->SetForcedLOD(1);
        Hands->EmptyOverrideMaterials();
        const int32 h4 = FMath::Clamp(Hero, 0, 3);
        if (GetMesh()->GetBoneIndex(TEXT("dedo0D1")) != INDEX_NONE) Held->SetRelativeTransform(UMartAnim::Held(GetMesh()->GetSkeletalMeshAsset()));
        FistMesh->SetStaticMesh(Stage->Grips.IsValidIndex(4 + h4) ? Stage->Grips[4 + h4].Get() : nullptr);
        Thumb->SetStaticMesh(Stage->Grips.IsValidIndex(8 + h4) ? Stage->Grips[8 + h4].Get() : nullptr);
        if (!Own) for (int32 i = 0; i < Hands->GetNumMaterials(); ++i) Hands->SetMaterial(i, GetMesh()->GetMaterial(i));
        if (const auto* Asset = GetMesh()->GetSkeletalMeshAsset()) {
            const bool bOwnEyes = GetMesh()->GetBoneIndex(TEXT("olhoE")) != INDEX_NONE;
            EyeTall = FMath::Clamp(float(Asset->GetComposedRefPoseMatrix(bOwnEyes ? TEXT("olhoE") : TEXT("cabeca")).GetOrigin().Z + (bOwnEyes ? 0 : 17)) * float(GetMesh()->GetRelativeScale3D().Z), 40.f, 86.f); // a capsule is 92
        }
    }
    if (Hands->IsVisible() && GetWorld()->GetTimeSeconds() - PeerAt > .2) { Hands->SetVisibility(false, true); Paw->SetVisibility(false, true); Dust->SetVisibility(false); Glow->SetVisibility(false); } // nobody is in this head now
    for (auto& W : Worn) if (W) { W->SetOwnerNoSee(!Shown()); W->SetCastHiddenShadow(true); W->SetHiddenInGame(GetMesh()->bHiddenInGame); }
    for (USceneComponent* C : GetMesh()->GetAttachChildren()) if (auto* Strands = Cast<UGroomComponent>(C)) { Strands->SetOwnerNoSee(!Shown()); Strands->SetCastHiddenShadow(true); Strands->SetHiddenInGame(GetMesh()->bHiddenInGame); }
    if (Sit > 1) if (const auto* Y = AMartYard::Find(GetWorld())) { // both machines put him in the seat
        const FTransform At = Y->SeatAt(Sit - 2);
        SetActorLocationAndRotation(At.GetLocation() + FVector(0, 0, GetDefaultHalfHeight()), At.GetRotation());
    }
    if (Kind >= 0 || Sit) {
        const double T = GetWorld()->GetTimeSeconds();
        Voice = T < WordsEnd - 1 ? uint8(130 + 110 * FMath::Abs(FMath::Sin(T * 13))) : 0;
    }
    const FVector Off = (Toward - GetActorLocation()) * FVector(1, 1, 0);
    if (bLed && HasAuthority() && bWalk && bDriven) {
        auto* Legs = CastChecked<UMartMovement>(GetCharacterMovement());
        const double Rise = Toward.Z - Feet().Z;
        FVector Low, High, Out;
        if (Legs->MovementMode == MOVE_Custom) AddMovementInput(FVector::UpVector, Rise > -5 ? 1 : -1);
        else if (FMath::Abs(Rise) > 120 && Off.Size() < 95 && Rung(Low, High, Out)) Legs->bClimb = true;
        else if (Off.Size() > 8) AddMovementInput(Off.GetSafeNormal());
    }
    if (!IsLocallyControlled()) { // a friend standing on the camera must not fill the screen with fur
        const auto* Lens = GetWorld()->GetFirstPlayerController() ? GetWorld()->GetFirstPlayerController()->PlayerCameraManager.Get() : nullptr;
        const bool bClose = Lens && FVector::Dist(Lens->GetCameraLocation(), GetActorLocation() + FVector(0, 0, 20)) < 62;
        if (GetMesh()->bHiddenInGame != bClose) GetMesh()->SetHiddenInGame(bClose);
        const bool bShade = Lens && FVector::Dist(Lens->GetCameraLocation(), GetActorLocation()) < 750; // fur is dear to redraw for every lamp
        if (bool(GetMesh()->CastShadow) != bShade) GetMesh()->SetCastShadow(bShade);
    }
    if (!IsHidden()) Animate(Dt);
    if (Dragged()) Pull(Dt);
    else if (bPulled) { bPulled = false; GetMesh()->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight())); }
    Shine(Dt);
    if (IsLocallyControlled() && IsPlayerControlled()) Fill();
    Chill();
}

// Ice underfoot, teeth that will not stay quiet and breath that shows.
void AMartRaccoon::Chill() {
    const auto* Me = Self();
    const FVector P = Feet();
    const bool bCold = !Sit && deubicho::Frost::Cold(Dock::CellAt(float(P.X), float(P.Y), float(P.Z) + 20));
    auto* M = GetCharacterMovement(); // worked out from where he stands, so both machines slide the same
    M->GroundFriction = bCold ? 1.1f : 5;
    M->BrakingFriction = bCold ? .25f : 1.2f;
    M->BrakingDecelerationWalking = bCold ? 190 : 950;
    const double T = GetWorld()->GetTimeSeconds();
    if (Me && Me->Warmth < deubicho::Frost::Shiver && bCold && T > NextTeeth && !IsHidden()) {
        NextTeeth = T + FMath::FRandRange(1.5, 2.3);
        Stage->Hear(TEXT("Dentes"), 3, GetActorLocation() + FVector(0, 0, 25), Me->Warmth < deubicho::Frost::Numb ? .9f : .5f, FMath::FRandRange(.94f, 1.08f));
    }
    if (!Puff) {
        if (!bCold || !Stage->Cloud || !Stage->Mist) return;
        Puff = NewObject<UStaticMeshComponent>(this);
        Puff->SetStaticMesh(Stage->Cloud);
        Puff->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Puff->SetCastShadow(false);
        Puff->SetUsingAbsoluteLocation(true);
        Puff->SetUsingAbsoluteRotation(true);
        Puff->SetUsingAbsoluteScale(true);
        Puff->SetupAttachment(GetRootComponent());
        Puff->RegisterComponent();
        Haze = UMaterialInstanceDynamic::Create(Stage->Mist, this);
        Puff->SetMaterial(0, Haze);
    }
    const float Beat = Me && Me->Warmth < deubicho::Frost::Shiver ? 1.3f : 2.4f, Age = float(FMath::Fmod(T + GetUniqueID() % 7, double(Beat))) / Beat;
    const bool bOwn = IsLocallyControlled() && FirstPerson();
    if (Age < Exhale) { // a new one leaves the mouth
        const FVector Way = bOwn ? GetViewRotation().Vector() : GetActorForwardVector();
        Mouth = bOwn ? GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation() + Way * 42 - FVector(0, 0, 11) : GetMesh()->GetSocketLocation(TEXT("cabeca")) + Way * 22;
        Aim2D = Way;
    }
    Exhale = Age;
    const float Out = FMath::Min(1.f, Age * 1.7f);
    Puff->SetVisibility(bCold && Age < .75f && !IsHidden());
    Puff->SetWorldLocation(Mouth + Aim2D * 26 * FMath::Sqrt(Out) + FVector(0, 0, 9 * Out));
    Puff->SetWorldScale3D(FVector(.05f + .3f * FMath::Sqrt(Out)));
    Haze->SetScalarParameterValue(TEXT("Forca"), .34f * FMath::Square(FMath::Clamp(1 - Age / .75f, 0.f, 1.f)));
}

// He is on a chain: shackled by the right ankle, behind the Fiscal, on the floor. Two weights on a rope, the foot and the head; both swing wide, scrape and hit things.
bool AMartRaccoon::Weigh(FVector& At, FVector& Speed, const FVector& Anchor, float Length, float Dt) {
    constexpr float Thick = 13;
    const FVector Was = At;
    const double Tiles = AMartStage::Ground(At);
    Speed.Z -= 980 * Dt;
    if (At.Z < Tiles + Thick + 4) { Speed.X *= FMath::Exp(-3.5f * Dt); Speed.Y *= FMath::Exp(-3.5f * Dt); } // floor friction
    FVector To = At + Speed * Dt;
    for (int32 i = 0; i < 2; ++i) {
        To = Anchor + (To - Anchor).GetSafeNormal() * FMath::Min(Length, float(FVector::Dist(To, Anchor)));
        To.Z = FMath::Max(To.Z, Tiles + Thick);
    }
    FHitResult Hit;
    FCollisionQueryParams Skip(TEXT("Pull"), false, this);
    Skip.AddIgnoredComponent(Stage->Bulk());
    FCollisionObjectQueryParams What;
    What.AddObjectTypesToQuery(ECC_WorldStatic); What.AddObjectTypesToQuery(ECC_WorldDynamic); What.AddObjectTypesToQuery(ECC_PhysicsBody);
    bool bThud = false;
    if (GetWorld()->SweepSingleByObjectType(Hit, Was, To, FQuat::Identity, What, FCollisionShape::MakeSphere(Thick - 2), Skip) && !Hit.bStartPenetrating && Hit.ImpactNormal.Z < .6f) {
        const float Knock = -FVector::DotProduct(Speed, Hit.ImpactNormal), Now = GetWorld()->GetTimeSeconds();
        if (Hit.Component.IsValid() && Hit.Component->IsSimulatingPhysics()) Hit.Component->AddImpulseAtLocation((To - Was) / FMath::Max(Dt, .001f) * 5, Hit.ImpactPoint);
        To = Hit.Location + FVector::VectorPlaneProject(To - Hit.Location, Hit.ImpactNormal);
        if (FVector::Dist(To, Anchor) > Length * 1.35f) To = Anchor + (To - Anchor).GetSafeNormal() * Length; // round the corner rather than stretch
        if (Knock > 110 && Now > NextThud) {
            bThud = true;
            NextThud = Now + .35f;
            Stage->Sound(Stage->Thud, Hit.ImpactPoint, FMath::Clamp(Knock / 400, .25f, .9f), FMath::FRandRange(1.f, 1.25f));
            Trauma = FMath::Min(1.f, Trauma + FMath::Clamp(Knock / 700, .1f, .5f));
        }
    }
    Speed = ((To - Was) / FMath::Max(Dt, .001f)).GetClampedToMaxSize(900);
    At = To;
    return bThud;
}

void AMartRaccoon::Pull(float Dt) {
    auto* M = GetMesh();
    Dt = FMath::Min(Dt, .033f);
    if (!bPulled) { bPulled = true; Grab = 0; Head = M->GetSocketLocation(TEXT("cabeca")); Foot = M->GetSocketLocation(TEXT("peD")); HeadSpeed = FootSpeed = FVector::ZeroVector; }
    // Along the floor: he pulls from low behind him, never from the height of his fist, or the foot would hang in the air. Up a ladder there is no other way.
    FVector Fist = Stage->Grip();
    if (const double Tiles = AMartStage::Ground(Foot); Fist.Z - Tiles < 260) Fist.Z = FMath::Min(Fist.Z, Tiles + 30);
    if (const double Now = GetWorld()->GetTimeSeconds(); Now > NextBump && FootSpeed.Size2D() > 60) { // every join of the tiles is a bump for his back
        NextBump = Now + FMath::FRandRange(.35, .8);
        HeadSpeed.Z += FMath::FRandRange(110., 170.);
        Stage->Hear(TEXT("ImpSaco"), 2, Head, .5f, FMath::FRandRange(.9f, 1.15f));
        Trauma = FMath::Min(1.f, Trauma + .18f);
    }
    Weigh(Foot, FootSpeed, Fist, Leash, Dt);
    Weigh(Head, HeadSpeed, Foot, 64, Dt);
    const FVector Body = (Head - Foot).GetSafeNormal(), Belly = FMath::Abs(Body.Z) > .95f ? FRotator(0, Stage->GuardFacing(), 0).Vector() : -FVector::UpVector;
    const FQuat Turn = FRotationMatrix::MakeFromZY(Body, Belly).ToQuat();
    const FVector Mid = (Foot + Head) / 2;
    SetActorLocationAndRotation(FVector(Mid.X, Mid.Y, FMath::Max(Mid.Z, AMartStage::Ground(Mid) + GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2)), FRotator(0, Body.Rotation().Yaw, 0));
    const FVector Ankle = M->GetSocketTransform(TEXT("peD"), RTS_Component).GetLocation() * M->GetComponentScale();
    const FVector Origin = Foot - Turn.RotateVector(Ankle);
    Grab = FMath::Min(1.f, Grab + Dt / .24f);
    const float K = FMath::SmoothStep(0.f, 1.f, Grab);
    M->SetWorldLocationAndRotation(FMath::Lerp(M->GetComponentLocation(), Origin, K), FQuat::Slerp(M->GetComponentQuat(), Turn, K));
}

void AMartRaccoon::Startle(float Shock) {
    if (!Stage) return;
    static const TCHAR* Ways[] = {TEXT("Segurar"), TEXT("Tremer"), TEXT("Apanhar"), TEXT("Ofegar")}; // braces, shakes, leaps back, loses his breath
    static const float Voices[] = {.85f, .74f, 1.18f, 1.02f};
    const int32 h = FMath::Clamp(Hero, 0, 3);
    auto* A = Cast<UMartAnim>(GetMesh()->GetAnimInstance());
    if (A && !A->Busy()) A->Once(Stage->Clip(Ways[h]), 1.2f, .06f);
    Fidget(deubicho::EPaw::Fright);
    if (USoundBase* Take = A ? Stage->Spoken(h, TEXT("(susto)")) : nullptr) A->Speak(Take, .5f + .5f * Shock, 1, Stage->GetNear());
    else Stage->Hear(TEXT("GuaSusto"), 3, GetActorLocation(), .35f + .5f * Shock, Voices[h]);
}

// Channel 0 is the shop, channel 1 the moon, channel 2 the raccoons. Every light but their torches reaches both 0 and 2.
void AMartRaccoon::Channels() {
    if (GetWorld()->GetTimeSeconds() < ChannelsAt) return;
    ChannelsAt = GetWorld()->GetTimeSeconds() + 1; // bots, clothes and lamps arrive while the night is running
    TSet<const ULightComponent*> Torches; // everybody's: a friend's beam a step away burns fur as white as your own does
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) {
        Torches.Append({It->Torch.Get(), It->Spill.Get(), It->Kin.Get(), It->Glow.Get()});
        It->Torch->SetLightingChannels(true, false, false);
        It->Spill->SetLightingChannels(true, false, false);
        It->Kin->SetLightingChannels(false, false, true);
    }
    for (TObjectIterator<ULightComponent> L; L; ++L)
        if (L->GetWorld() == GetWorld() && !Torches.Contains(*L) && L->LightingChannels.bChannel0 && !L->LightingChannels.bChannel2) L->SetLightingChannels(true, L->LightingChannels.bChannel1, true);
    if (Cart) Cart->ForEachComponent<UPrimitiveComponent>(true, [](UPrimitiveComponent* C) { C->SetLightingChannels(true, true, false); }); // the bar in front of his nose, or a third of the picture is black
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) It->ForEachComponent<UPrimitiveComponent>(true, [](UPrimitiveComponent* C) {
        if (C->bOnlyOwnerSee) C->SetLightingChannels(true, true, false);
        else if (C->LightingChannels.bChannel0) C->SetLightingChannels(false, C->LightingChannels.bChannel1, true);
    });
}

// A little light on each of them that the shop never sees, from where the viewer stands: in the dark they are animals, not holes.
void AMartRaccoon::Fill() {
    const auto* PC = Cast<APlayerController>(GetController());
    if (!PC || !PC->PlayerCameraManager) return;
    const FVector Eye4 = PC->PlayerCameraManager->GetCameraLocation();
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) {
        const bool bSelf = *It == this && !Shown();
        if (bSelf) continue; // see Peer
        It->Glow->SetLightingChannels(false, false, true);
        const FVector At4 = It->GetActorLocation(), Way = (Eye4 - At4).GetSafeNormal2D();
        It->Glow->SetVisibility(!It->IsHidden());
        It->Glow->SetWorldLocation(At4 + Way * 95 + FVector(-Way.Y, Way.X, 0) * 70 + FVector(0, 0, 85));
        It->Glow->SetIntensity(PeltLight);
    }
}

void AMartRaccoon::Shine(float Dt) {
    const auto* Me = Self();
    const auto* Tonight = GetWorld()->GetGameState<AHappyMartState>();
    const bool bOn = (TryLamp >= 0 ? TryLamp > 0 : bLamp) && (Me ? !(Tonight && Tonight->View.bDead) && (Upright(Me->Status) || Down(Me->Status)) : Sit == 1) && !IsHidden() && !Stage->bFilming;
    if (Torch->IsVisible() != bOn) Torch->SetVisibility(bOn, true);
    Held->SetVisibility(bOn && !Climbing() && !Pushing() && !IsHidden(), true);
    if (!bOn) { Squeeze = 0; return; }
    // The beam lives in the hand: it arrives after the eyes, and it shakes when he is close.
    const float Scared = Stage->Dread(GetActorLocation()), Clock = GetWorld()->GetTimeSeconds() + GetUniqueID() % 31;
    Squeeze = FMath::FInterpTo(Squeeze, bNarrow && (!Me || Me->Charge > 0) ? 1.f : 0.f, Dt, 9);
    const FRotator Want = GetViewRotation();
    Aim = FMath::RInterpTo(Aim, Want + FRotator(FMath::PerlinNoise1D(Clock * 2.6f), FMath::PerlinNoise1D(Clock * 2.1f + 50), 0) * (.8f + 5 * Scared) * (1 - .6f * Squeeze), Dt, 10);
    if (GetMesh()->GetBoneIndex(TEXT("dedo0D1")) != INDEX_NONE) {} // it lies in his fist, see UMartAnim::Held
    else if (GetMesh()->GetBoneIndex(TEXT("antebracoD")) != INDEX_NONE && FistMesh->GetStaticMesh()) { // the model points along +Y and its middle belongs in the palm, not at the wrist
        const FVector Wrist4 = GetMesh()->GetSocketLocation(TEXT("maoD"));
        Held->SetWorldLocationAndRotation(Wrist4 + (Wrist4 - GetMesh()->GetSocketLocation(TEXT("antebracoD"))).GetSafeNormal() * 6 * GetMesh()->GetRelativeScale3D().Z, Aim + FRotator(0, -90, 0));
    } else Held->SetWorldRotation(Aim + FRotator(0, -90, 0));
    Torch->SetInnerConeAngle(FMath::Lerp(3.f, 2.f, Squeeze));
    Torch->SetOuterConeAngle(FMath::Lerp(21.f, 8.f, Squeeze));
    Torch->SetAttenuationRadius(FMath::Lerp(3200.f, 4600.f, Squeeze));
    const bool bFlat = Me && Down(Me->Status);
    const bool bOwn = FistMesh->GetStaticMesh() && (Paw->IsVisible() || bTucked) && GetWorld()->GetTimeSeconds() - PeerAt < .2; // seen from inside: the light comes out of the lens he is holding
    if (bOwn) Torch->SetWorldLocationAndRotation(LensAt + Aim.Vector() * 3, Aim + Wobble);
    else Torch->SetWorldLocationAndRotation(Feet() + FRotator(0, Want.Yaw, 0).RotateVector(FVector(20, 9, bFlat ? 22 : EyeTall * (bIsCrouched ? .6f : 1.f) - 5)) + Aim.Vector() * 26, Aim); // from in front of the lens, or his own paw burns white
    // It fails when he is close, the same way the ceiling lights do.
    const float N = FMath::PerlinNoise1D(GetWorld()->GetTimeSeconds() * 11), Clock2 = GetWorld()->GetTimeSeconds();
    const bool bCut = IsLocallyControlled() && IsPlayerControlled() && ((Clock2 > Stage->BlindFrom && Clock2 < Stage->BlindEnd) || (Clock2 > Stage->BlindEnd + .35 && Clock2 < Stage->BlindEnd + .6)); // dark, him, dark, nothing
    const bool bDying = Tonight && Tonight->View.Event == uint8(deubicho::EEvent::TorchesOut) && Tonight->View.EventPhase == uint8(deubicho::EPhase::Omen);
    constexpr float Reach5 = 1500; // the iris closes on what is under his nose, and the lens gathers the beam on what is far
    FHitResult Wall;
    const bool bNear = GetWorld()->LineTraceSingleByChannel(Wall, Torch->GetComponentLocation(), Torch->GetComponentLocation() + Aim.Vector() * Reach5, ECC_Visibility, FCollisionQueryParams(NAME_None, false, this));
    float Gap = bNear ? Wall.Distance : Reach5, Least = .0015f, Friend = 2400;
    if (const FVector To = Stage->GuardStands() - Torch->GetComponentLocation(); FVector::DotProduct(To.GetSafeNormal2D(), Aim.Vector().GetSafeNormal2D()) > .8f) Gap = FMath::Min(Gap, float(To.Size2D())); // pale skin burns out first
    if (FVector Ghost; Stage->PhantomSeen(Ghost)) { const FVector To = Ghost - Torch->GetComponentLocation(); if (FVector::DotProduct(To.GetSafeNormal2D(), Aim.Vector().GetSafeNormal2D()) > .8f) { Gap = FMath::Min(Gap, FMath::Max(60.f, float(To.Size2D()) - 60)); Iris = FMath::Min(Iris, FMath::Square(Gap / 520)); } }
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (const FVector To = It->GetActorLocation() - Torch->GetComponentLocation(); *It != this && !It->IsHidden() && FVector::DotProduct(To.GetSafeNormal2D(), Aim.Vector().GetSafeNormal2D()) > .93f) {
        FHitResult Between;
        const bool bHid = GetWorld()->LineTraceSingleByChannel(Between, Torch->GetComponentLocation(), It->GetActorLocation(), ECC_Visibility, FCollisionQueryParams(NAME_None, false, this)) && Between.GetActor() != *It;
        if (!bHid) Friend = FMath::Min(Friend, float(To.Size2D()));
    }
    const bool bEyes = IsLocallyControlled() && IsPlayerControlled(); // the bots are locally controlled too, on the host
    if (bEyes) Channels(); // friends have a light of their own
    const float Left = (Iris = FMath::FInterpTo(Iris, FMath::Max(Least, Gap < 520 ? FMath::Square(Gap / 520) * FMath::Lerp(.3f, 1.f, FMath::Min(1.f, Gap / 220)) : FMath::Pow(Gap / 520, 1.35f)), Dt, 7)) * (!Stage->Soft() && ((Scared > .35f && N > .74f - Scared * .3f) || (bDying && N > -.1f)) ? .3f : 1);
    const float Own4 = bOwn ? Glimmer : 1;
    Torch->SetIntensity(bCut ? 0 : Beam * FMath::Lerp(1.f, 2.6f, Squeeze) * Left * Own4);
    Spill->SetIntensity(bCut ? 0 : Beam * FMath::Lerp(.12f, .02f, Squeeze) * FMath::Min(1.f, Left * 2) * Own4);
    Torch->SetVolumetricScatteringIntensity(1.5f / FMath::Max(1.f, Left)); // the far beam, not a wall of fog in front of his nose
    Kin->SetIntensity(bCut || Friend >= 2400 ? 0 : Beam * Own4 * FMath::Clamp(FMath::Square(Friend / 850), .004f, 1.f) * FMath::Min(1.f, Left / FMath::Max(.01f, Iris))); // grows with the square: as bright at one metre as at five
}

void AMartRaccoon::Animate(float Dt) {
    auto* A = Cast<UMartAnim>(GetMesh()->GetAnimInstance());
    if (!A) return;
    const auto Clip = [this](const TCHAR* Name) { return Stage->Clip(Name); };
    const auto* Me = Self();
    const int32 Status = Me ? Me->Status : 0;
    const float Speed = GetVelocity().Size2D();
    const bool bTowed = Dragged() || (Me && Me->HeldBy >= 0), bFlat = Down(Status) || Status == int32(EStatus::Carried) || bTowed;
    if (Status != LastStatus || bFlat != bWasFlat) {
        if (bFlat && !bWasFlat) { if (!bTowed) A->Once(Clip(TEXT("Cair")), 1.5f, .05f); }
        else if (!bFlat && bWasFlat) A->Once(Clip(TEXT("Levantar")), 1, .25f);
        else if (Status == int32(EStatus::Wounded)) A->Once(Clip(TEXT("Apanhar")), 1, .06f);
        if (Upright(Status) && (Down(LastStatus) || LastStatus == int32(EStatus::Carried) || LastStatus == int32(EStatus::Captured) || LastStatus == int32(EStatus::Recovering))) Relief = GetWorld()->GetTimeSeconds() + 4;
        LastStatus = Status;
        bWasFlat = bFlat;
    }
    const bool bHeld = A->Busy() && !(Speed > 60 && (A->Playing(Clip(TEXT("Pegar"))) || A->Playing(Clip(TEXT("PegarPrateleira"))) || A->Playing(Clip(TEXT("Cocar")))));
    bool bWalks = false;
    if (!bHeld) {
        const bool bHurt = Status == int32(EStatus::Wounded) || Status == int32(EStatus::Recovered);
        if (Speed > 12 || bFlat) Pose = NAME_None;
        const float Quick = .85f / FMath::Max(.4f, float(GetMesh()->GetRelativeScale3D().Z)); // short legs take more steps
        if (Sit > 1) A->Loop(Clip(Sit == 2 ? TEXT("Dirigir") : TEXT("Sentado")), 1, .15f);
        else if (!Pose.IsNone() && GetWorld()->GetTimeSeconds() < PoseEnd) A->Loop(Stage->Clip(Pose), 1, .25f);
        else if (bTowed) A->Loop(Clip(TEXT("Puxado")), 1.5f, .2f); // kicking with the free leg, clawing at the floor
        else if (bFlat) A->Loop(Clip(Speed > 10 ? TEXT("Rastejar") : TEXT("Caido")), Speed > 10 ? Speed / FMart::CrawlPace : 1, .25f);
        else if (Climbing()) { bWalks = true; A->Loop(Clip(TEXT("Parado")), 1, .15f); } // both paws and both feet on the rungs, see Gait::Climb
        else if (Pushing() && A->Build >= 0) { bWalks = true; A->Loop(Clip(TEXT("Parado")), 1, .15f); } // both paws on the bar, see Trolley::Hold
        else if (!bRiding && GetCharacterMovement()->IsFalling()) A->Loop(Clip(TEXT("Ar")), 1, .12f);
        else if (bRiding) A->Loop(Clip(Cart && Cart->GetVelocity().Size2D() > 240 ? TEXT("Ar") : TEXT("FurtivoParado")), 1, .2f); // paws up when it gets fast
        else if (A->Build >= 0 && !(Me && Me->Warmth < deubicho::Frost::Shiver && Speed < 12)) { bWalks = true; A->Loop(Clip(TEXT("Parado")), 1, .2f); } // Rules/Gait.h does the rest
        else if (bIsCrouched) Speed > 12 ? A->Loop(Clip(TEXT("Furtivo")), FMath::Max(.5f, Speed / 80) * Quick, .22f, true) : A->Loop(Clip(TEXT("FurtivoParado")), 1, .25f);
        else if (Speed > 200) A->Loop(Clip(TEXT("Correr")), Speed / 340 * Quick, .18f, true);
        else if (Speed > 12) A->Loop(Clip(bHurt ? TEXT("Mancar") : TEXT("Andar")), FMath::Clamp(Speed / (bHurt ? 125 : 150), .45f, 1.5f) * Quick, .2f, true);
        else if (Me && Me->bWinded) A->Loop(Clip(TEXT("Ofegar")), 1, .35f);
        else if ((Me && Me->Warmth < deubicho::Frost::Shiver) || Stage->Dread(GetActorLocation()) > .45f) A->Loop(Clip(TEXT("Tremer")), 1, .4f);
        else A->Loop(Clip(TEXT("Parado")), 1, .25f);
        Still = Speed < 12 && !bIsCrouched && Fright < .2f && Weary < .3f && A->Playing(Clip(TEXT("Parado"))) && A->PawLife.out.act == deubicho::EPaw::None ? Still + Dt : 0;
        if (Still > 6) { A->Once(Clip(TEXT("Cocar")), 1, .3f); Still = FMath::FRandRange(-5.f, 0.f); }
    }
    // What his legs, his back and his fingers know: everybody works it out from what everybody already sees, so nothing of it is sent.
    const bool bAir = !bRiding && GetCharacterMovement()->IsFalling(), bOver = bHeld && !bFlat && !bAir && !Sit && !Climbing() && !bRiding && Speed > 25 && A->Build >= 0;
    A->Who = FMath::Clamp(Hero, 0, 3);
    A->bWalk = bWalks || bOver; // grabbing something on the way: the legs go on
    A->bTorso = !bOver;
    FVector Low = FVector::ZeroVector, High, Out;
    const bool bRungs = Climbing() && Rung(Low, High, Out);
    if (bRungs != (A->Rungs >= 0) && !bRungs) A->Walking = 0; // off it: his feet look for the floor again
    A->Rungs = bRungs ? FMath::Max(0.f, float(Feet().Z - Low.Z)) : -1.f;
    if (bAir) Fell = FMath::Max(Fell, -float(GetVelocity().Z));
    else if (bWasAir) { A->Gait.Land(FMath::Min(90.f, Fell * .28f)); Fell = 0; }
    bWasAir = bAir;
    FVector Danger;
    const bool bDanger = Stage->Menace(GetActorLocation(), Danger);
    Fright = FMath::FInterpTo(Fright, TryFear >= 0 ? TryFear : FMath::Min(1.f, Stage->Dread(GetActorLocation()) * 1.25f), Dt, 3.5f);
    Weary = FMath::FInterpTo(Weary, TryTired >= 0 ? TryTired : Me && Me->bWinded ? 1.f : FMath::Max(0.f, A->Effort - .45f), Dt, 1.2f);
    auto& Feel = A->Legs;
    Feel.low = bIsCrouched;
    Feel.fear = Fright;
    Feel.tired = Weary;
    Feel.hurt = TryHurt >= 0 ? TryHurt : Status == int32(EStatus::Wounded) ? 1.f : Status == int32(EStatus::Recovered) ? .45f : 0.f;
    if (bDanger) {
        const FVector To = GetActorRotation().UnrotateVector(Danger - GetActorLocation());
        Feel.threat = float(FMath::Atan2(-To.Y, To.X)); // to his left is +
        Feel.close = FMath::Clamp(1.2f - float(To.Size2D()) / 1100, 0.f, 1.f);
    } else Feel.close = FMath::Max(0.f, Feel.close - Dt);
    // Whoever talks moves, and whoever is close turns to him. Words is what everybody already hears.
    const double Said = GetWorld()->GetTimeSeconds();
    const AMartRaccoon *Voice4 = nullptr, *Near4 = nullptr;
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (*It != this && !It->IsHidden() && FVector::DistSquared(It->GetActorLocation(), GetActorLocation()) < FMath::Square(600)) {
        if (It->WordsEnd > Said) Voice4 = *It;
        if (!Near4 || FVector::DistSquared(It->GetActorLocation(), GetActorLocation()) < FVector::DistSquared(Near4->GetActorLocation(), GetActorLocation())) Near4 = *It;
    }
    const bool bTalks = WordsEnd > Said;
    Feel.talk = FMath::FInterpTo(Feel.talk, bTalks ? 1.f : 0.f, Dt, 7);
    const bool bIdles = Near4 && Speed < 12 && !bIsCrouched && Fright < .2f && FMath::Frac(Said / 9 + Hero * .31) < .6; // standing about together: he looks at the next one for a while, then away
    Feel.heed = FMath::FInterpTo(Feel.heed, bTalks || Voice4 ? 1.f : bIdles ? .6f : 0.f, Dt, 3);
    if (const AMartRaccoon* To4 = bTalks || !Voice4 ? Near4 : Voice4) {
        const FVector Side4 = GetActorRotation().UnrotateVector(To4->GetActorLocation() - GetActorLocation());
        Feel.toward = float(FMath::Atan2(-Side4.Y, Side4.X)); // to his left is +, like threat
    }
    const bool bGrips = Held->IsVisible() && !A->Busy() && !bFlat && A->ArmsWeight < .5f;
    A->Lamp = FMath::FInterpTo(A->Lamp, bGrips ? 1.f : 0.f, Dt, 9);
    Feel.lamp = A->Lamp;
    A->LampAt = FVector(-FMath::Sin(FMath::DegreesToRadians(FMath::Clamp(FMath::FindDeltaAngleDegrees(float(GetActorRotation().Yaw), float(Aim.Yaw)), -50.f, 50.f))), 0, FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(float(Aim.Pitch), -45.f, 45.f))));
    A->LampAt.Y = FMath::Sqrt(FMath::Max(.1f, 1 - float(FMath::Square(A->LampAt.X))));
    auto& Bar = A->Push;
    Bar.bOn = Pushing();
    if (Bar.bOn) {
        const float Fast = Cart->GetVelocity().Size2D();
        Bar.Heel = FMath::FInterpTo(Bar.Heel, Cart->bHeel && Fast > 15 ? 1.f : 0.f, Dt, 9);
        Bar.Lean = FMath::FInterpTo(Bar.Lean, deubicho::Trolley::Lean(Cart->Strain / 255.f, Bar.Heel), Dt, 7);
        for (int32 s = 0; s < 2; ++s) Bar.At[s] = GetMesh()->GetComponentTransform().InverseTransformPosition(Cart->Bar(Lane + (s ? -1 : 1) * (Lane != 0 ? 8 : 14))) - FVector(0, 6, 1); // the wrist is behind the palm
    }
    const double Shame = Guilt - GetWorld()->GetTimeSeconds();
    const bool bShy = Shame > 0 && Shame < 1.9 && !bFlat;
    if (bShy) { A->Touch.Bone = TEXT("queixo"); A->Touch.Hand = 0; A->Touch.Offset = FVector(3, 14, 0); }
    A->Touch.Power = FMath::FInterpTo(A->Touch.Power, bShy ? 1.f : 0.f, Dt, 8);
    const bool bGrate = Me && Dock::FFloor{}.Tile(Me->Cell) == 'M';
    if (A->Footfall()) Stage->Hear(bGrate ? TEXT("PassoGrade") : TEXT("PassoPiso"), bGrate ? 3 : 4, GetActorLocation(), bIsCrouched ? .08f : Speed > 235 ? .75f : .3f, FMath::FRandRange(.88f, 1.12f));
    const auto& V = GetWorld()->GetGameState<AHappyMartState>()->View;
    const bool bArmful = !bFlat && V.Loot.ContainsByPredicate([this](const FMartLootView& L) { return L.bHeavy && L.Owner == Slot && !L.bDelivered; });
    deubicho::FPawsIn In;
    In.dt = Dt;
    In.speed = Speed;
    In.stride = A->Gait.phase * 2 * PI;
    In.fear = Fright;
    In.who = A->Who;
    In.run = IsRunning();
    In.crouch = bIsCrouched;
    In.air = bAir;
    In.body = true;
    In.lamp = Held->IsVisible();
    In.hold = Climbing() ? deubicho::EHold::Rung : bTowed || bFlat ? deubicho::EHold::Claw : bArmful ? deubicho::EHold::Box : Cart ? deubicho::EHold::Cart : deubicho::EHold::Free;
    In.rest = Able() && !bHeld && Pose.IsNone();
    if (In.hold == deubicho::EHold::Free && !Sit && !bHeld) Beside(In, EyeAt(), GetActorRotation().Yaw, FMath::Max(.1f, float(GetMesh()->GetRelativeScale3D().Z)));
    const deubicho::FPawsOut& Life = A->PawLife.Tick(In);
    if (Spun != Life.spin && GetMesh()->GetBoneIndex(TEXT("dedo0D1")) != INDEX_NONE) Held->SetRelativeTransform(UMartAnim::Held(GetMesh()->GetSkeletalMeshAsset(), Spun = Life.spin));
    A->Arms = Clip(TEXT("Segurar"));
    A->ArmsWeight = FMath::FInterpTo(A->ArmsWeight, bArmful || Pushing() ? (Pushing() && A->Build >= 0 ? 0.f : 1.f) : 0.f, Dt, 9);
    A->Mouth = FMath::FInterpTo(A->Mouth, FMath::Max(deubicho::Jaw(Voice / 255.f), bTowed ? .6f + .4f * FMath::Sin(GetWorld()->GetTimeSeconds() * 11) : 0.f), Dt, 22);
    FVector Eye; // he cannot take his eyes off it
    if (bShy) Eye = GetActorLocation() + FRotator(0, GetActorRotation().Yaw + (Shame > .95 ? -58 : 58), 0).Vector() * 220 + FVector(0, 0, 30); // one side, then the other
    A->Look(bShy || (!bFlat && !A->Busy() && Stage->Menace(GetActorLocation(), Eye)) ? &Eye : nullptr, 62, Dt);
    // His face, from what everybody already knows.
    Rested = Speed < 12 && !bFlat ? Rested + Dt : 0;
    deubicho::FCues Cues;
    Cues.dread = Me && !bTowed ? Stage->Dread(GetActorLocation()) : 0;
    Cues.dragged = bTowed;
    Cues.caged = Status == int32(EStatus::Captured);
    Cues.down = bFlat;
    Cues.relieved = GetWorld()->GetTimeSeconds() < Relief;
    Cues.shouting = Voice > 200;
    Cues.eating = V.Burp >= 0 && V.Burp == Slot; // the sample
    Cues.hauling = bArmful || (Bar.bOn && Cart->Strain > 120) || (Me && Me->PackValue > 0);
    Cues.cold = Me && Me->Warmth < deubicho::Frost::Shiver;
    Cues.winded = Me && Me->bWinded;
    Cues.hurt = Status == int32(EStatus::Wounded);
    Cues.low = bIsCrouched;
    Cues.still = Rested;
    static const FName Merry[] = {TEXT("Comemorar"), TEXT("Rir"), TEXT("Dancar1"), TEXT("Dancar2")};
    Cues.won = (V.Outcome > 0 && V.Outcome < 4) || (GetWorld()->GetTimeSeconds() < PoseEnd && !Pose.IsNone() && MakeArrayView(Merry).Contains(Pose));
    const deubicho::FMien How = deubicho::Choose(Cues);
    A->Face(How.face, How.power);
    A->Effort = FMath::FInterpTo(A->Effort, Cues.winded ? .7f : FMath::Max(Speed > 200 ? .6f : 0.f, Cues.dread * .8f), Dt, Cues.winded || Speed > 200 ? 1.5f : .5f);
    if (bRungs) GetMesh()->SetWorldRotation(FRotator(0, 180, 0)); // every ladder of the store stands on the north side of its hole
    else if (!bTowed) GetMesh()->SetRelativeRotation(FRotator(0, -90, 0)); // the weight is in his bones, see Rules/Gait.h; a chain leaves him crooked
}

// ---------------------------------------------------------------- props
AMartProp::AMartProp() {
    PrimaryActorTick.bCanEverTick = true;
    bReplicates = true;
    bAlwaysRelevant = true;
    SetReplicateMovement(true);
    SetNetUpdateFrequency(20);
    Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Box"));
    RootComponent = Box;
    Box->SetCollisionProfileName(TEXT("PhysicsActor"));
    Box->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
    Box->SetNotifyRigidBodyCollision(true);
    Look = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Look"));
    Look->SetupAttachment(Box);
    Look->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void AMartProp::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME_CONDITION(AMartProp, Kind, COND_InitialOnly);
    DOREPLIFETIME(AMartProp, Goods);
    DOREPLIFETIME(AMartProp, Strain);
    DOREPLIFETIME(AMartProp, bHeel);
}

AMartProp* AMartProp::Spawn(UWorld* World, int32 What, const FTransform& At, const FVector& Velocity) {
    auto* P = World->SpawnActorDeferred<AMartProp>(StaticClass(), At, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    P->Kind = What;
    P->FinishSpawning(At);
    if (What >= 0) P->SetLifeSpan(75); // shortcut: loose groceries vanish, pool them if a shift ever needs hundreds
    if (!Velocity.IsZero()) {
        P->Box->SetPhysicsLinearVelocity(Velocity);
        P->Box->SetPhysicsAngularVelocityInDegrees(FMath::VRand() * 260);
    }
    return P;
}

void AMartProp::BeginPlay() {
    Super::BeginPlay();
    OnRep_Kind();
    if (HasAuthority()) Box->OnComponentHit.AddDynamic(this, &AMartProp::OnBump);
    if (HasAuthority() && Kind >= 0) Box->OnComponentBeginOverlap.AddDynamic(this, &AMartProp::OnKick);
    if (HasAuthority() && Kind == Cart && FMath::RandBool()) Fill(FMath::RandRange(5, 14)); // somebody left his shopping
}

void AMartProp::OnRep_Kind() {
    const auto* Stage = AMartStage::Find(GetWorld());
    if (!Stage || Kind < Carton || (Kind >= 0 && Stage->Food.IsEmpty())) return;
    UStaticMesh* Mesh = Kind == Cart ? Stage->Cart.Get() : Kind == Carton ? Stage->Carton.Get() : Stage->Food[Kind % Stage->Food.Num()].Get();
    if (!Mesh) return;
    const float Scale = Kind >= 0 ? 1.9f : Kind == Cart ? .72f : 1; // the bar at his chin: at his eyes it hid a third of the picture
    const FBoxSphereBounds B = Mesh->GetBounds();
    Look->SetStaticMesh(Mesh);
    Look->SetRelativeScale3D(FVector(Scale));
    Look->SetRelativeLocation(-B.Origin * Scale);
    Box->SetBoxExtent(B.BoxExtent * Scale);
    Box->SetSimulatePhysics(true);
    Box->SetMassOverrideInKg(NAME_None, Kind == Cart ? deubicho::Trolley::Bare : Kind == Carton ? 6 : .8f);
    if (Kind >= 0) { // a product never stops anybody, his foot sends it off: OnKick. Small and fast, so it is swept, or a thrown can would be through the wall between two pictures
        Box->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
        Box->SetGenerateOverlapEvents(true);
        Box->SetUseCCD(true);
    }
    Box->SetLinearDamping(Kind == Cart ? .5f : .15f);
    Box->SetAngularDamping(Kind == Cart ? 1.2f : .4f);
    if (Kind == Cart) {
        auto* Wheels = NewObject<UPhysicalMaterial>(this);
        Wheels->Friction = .04f;
        Wheels->bOverrideFrictionCombineMode = true;
        Wheels->FrictionCombineMode = EFrictionCombineMode::Min;
        Wheels->Restitution = .15f;
        Box->SetPhysMaterialOverride(Wheels);
        Box->SetLinearDamping(.05f);
    }
    if (Kind == Cart) Box->SetCenterOfMass(FVector(0, 0, -B.BoxExtent.Z * .55f)); // rolls before it tips
    if (Kind != Cart) return;
    OnRep_Goods();
    if (Stage->CartWheel && Tyres.IsEmpty()) for (int32 i = 0; i < 4; ++i) {
        auto* W = NewObject<UStaticMeshComponent>(this);
        W->SetStaticMesh(Stage->CartWheel);
        W->SetupAttachment(Look);
        W->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        W->SetRelativeLocation(FVector(i % 2 ? 21 : -21, i < 2 ? 38 : -36, 6.6)); // loja.py carrinho, whose y is the other way round
        W->RegisterComponent();
        Tyres.Add(W);
    }
}

// Wheels: it runs free along its nose and grips sideways. One of them is bent, so it drifts.
void AMartProp::Tick(float Dt) {
    Super::Tick(Dt);
    if (Kind != Cart) { SetActorTickEnabled(false); return; }
    if (!Rattle) if (const auto* Stage = AMartStage::Find(GetWorld())) if (USoundBase* S = Stage->Noise(TEXT("RodaCarrinho")))
        Rattle = UGameplayStatics::SpawnSoundAttached(S, Box, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false, .01f, 1, 0, Stage->GetNear());
    Rock(Dt);
    if (Rattle) {
        const float Fast = FMath::Clamp(float(GetVelocity().Size2D()) / 320, 0.f, 1.f);
        Rattle->SetVolumeMultiplier(FMath::Max(.01f, Fast * .7f + .5f * deubicho::Trolley::Noise(GetVelocity().Size2D())));
        Rattle->SetPitchMultiplier(.8f + .45f * Fast + .1f * Fast * FMath::Sin(Turned)); // the bent one complains once a turn
    }
    if (HasAuthority() && Box->IsSimulatingPhysics() && GetActorUpVector().Z > .7f) Roll(Dt);
}

// Every machine: what is in the basket swings, and the bent wheel shakes all of it.
void AMartProp::Rock(float Dt) {
    bool bHeld = false;
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It && !bHeld; ++It) bHeld = It->Cart == this;
    if (const auto Way = bHeld ? ECR_Overlap : ECR_Block; Box->GetCollisionResponseToChannel(ECC_Pawn) != Way) Box->SetCollisionResponseToChannel(ECC_Pawn, Way); // on both machines, or the friend's own copy of the cart kicks him off it
    const FVector V = GetVelocity(), N = Nose().GetSafeNormal2D();
    Sway.Step(Dt, {float(V.X), float(V.Y), 0}, FMath::Atan2(float(N.Y), float(N.X)));
    if (V.Size2D() < 3 && FMath::Abs(Sway.x) + FMath::Abs(Sway.y) < .1f) return;
    Turned = FMath::Fmod(Turned + float(V | N) / 6 * Dt, 2 * PI);
    const float Shake = deubicho::Trolley::Shimmy(V.Size2D()) * FMath::Sin(GetWorld()->GetTimeSeconds() * 44);
    const auto Tip = [](float Right, float Ahead) { return FQuat(FVector::RightVector, -FMath::DegreesToRadians(Right)) * FQuat(FVector::ForwardVector, -FMath::DegreesToRadians(Ahead)); }; // +Y is ahead and +X is left
    if (const UStaticMesh* Mesh = Look->GetStaticMesh()) {
        const FQuat Q = Tip(.12f * Sway.x + Shake, .12f * Sway.y);
        Look->SetRelativeLocationAndRotation(Q.RotateVector(-Mesh->GetBounds().Origin * Look->GetRelativeScale3D().X), Q);
    }
    const float Astray = V.Size2D() > 15 ? FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(N.Rotation().Yaw, V.Rotation().Yaw)) : 0; // the front pair are casters: they follow where it goes, not where it points
    Caster = FMath::FInterpTo(Caster, FMath::Abs(Astray) > HALF_PI ? 0.f : Astray, Dt, 9);
    for (int32 i = 0; i < Tyres.Num(); ++i) Tyres[i]->SetRelativeRotation(FQuat(FVector::UpVector, i > 1 ? 0.f : Caster + (i ? 9 * Shake * PI / 180 : 0.f)) * FQuat(-FVector::ForwardVector, Turned));
    for (int32 i = 0; i < Aboard.Num(); ++i) if (Aboard[i]) {
        const float High = 1 + .35f * (i / 6);
        Aboard[i]->SetRelativeRotation(Tip(Sway.x * High + 3 * Shake, Sway.y * High) * FRotator(0, i * 37, 0).Quaternion());
    }
}

// The server: everybody at the bar goes into the rule, and the body gets what comes out.
void AMartProp::Roll(float Dt) {
    namespace T = deubicho::Trolley;
    const double Now = GetWorld()->GetTimeSeconds();
    const FVector V = Box->GetPhysicsLinearVelocity(), N = Nose().GetSafeNormal2D(), E = Box->GetUnscaledBoxExtent();
    T::FIn In;
    In.load = T::Each * Goods.Num();
    FVector Urge = FVector::ZeroVector;
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) {
        if (It->Cart == this) {
            In.load += It->bRiding ? 20 : It->Kilos();
            if (It->bRiding) continue;
            ++In.paws;
            In.stuck |= It->Adrift > 14;
            FVector Way;
            uint8 How = 0;
            if (!It->Urging(Way, How)) continue;
            Urge += Way;
            In.run |= (How & 1) != 0;
            In.brake |= (How & 2) != 0;
        } else if (Now > NextShove && (V | N) > 110 && !It->Cart && It->Able()) { // whoever stands in front of it goes along
            const FVector P = GetActorTransform().InverseTransformPosition(It->GetActorLocation());
            if (P.Y < 0 || P.Y > E.Y + 32 || FMath::Abs(P.X) > E.X + 20 || FMath::Abs(P.Z) > 90) continue;
            NextShove = Now + .4;
            It->LaunchCharacter(N * (V | N) * 1.15 + GetActorForwardVector() * (P.X < 0 ? -90 : 90) + FVector(0, 0, 90), true, true);
            It->ShowOnce(3);
        }
    }
    const float Turning = FMath::DegreesToRadians(float(Box->GetPhysicsAngularVelocityInDegrees().Z));
    if (!In.paws && V.Size2D() < 6 && FMath::Abs(Turning) < .05f) { Weight = {}; Strain = 0; bHeel = false; return; } // let it sleep
    if (const float Mass = T::Bare + In.load; FMath::Abs(Mass - Loaded) > .5f) { Loaded = Mass; Box->SetMassOverrideInKg(NAME_None, Mass); }
    const auto* State = GetWorld()->GetGameState<AHappyMartState>();
    In.dt = Dt;
    In.push = In.paws ? FMath::Min(1.f, float(Urge.Size2D()) / In.paws) : 0.f; // two who disagree get nowhere
    In.way = FMath::Atan2(float(Urge.Y), float(Urge.X));
    In.yaw = FMath::Atan2(float(N.Y), float(N.X));
    In.spin = Turning;
    In.speed = {float(V.X), float(V.Y), 0};
    if (const float Up = float(Nose().Z); FMath::Abs(Up) > .03f) In.slope = -FMath::Asin(FMath::Clamp(Up, -1.f, 1.f));
    In.wet = State && State->Wet(GetActorLocation() - FVector(0, 0, E.Z));
    const auto& Do = Weight.Step(In);
    const FVector Spun = Box->GetPhysicsAngularVelocityInDegrees() * (In.paws ? .6 : 1.);
    Box->SetPhysicsLinearVelocity(FVector(Do.speed.x, Do.speed.y, V.Z));
    Box->SetPhysicsAngularVelocityInDegrees(FVector(Spun.X, Spun.Y, FMath::RadiansToDegrees(Do.spin)));
    Strain = uint8(FMath::RoundToInt32(Do.effort * 15) * 17); // sixteen steps: it only goes over the wire when it changes
    bHeel = In.brake;
    if (Do.bump > 0) Crash(Do.bump);
    if (FMath::Abs(Do.along) > 230 && Now > Hush) { // it rattles, and everything with ears knows
        Hush = Now + .8;
        if (auto* Mart = GetWorld()->GetGameState<AHappyMartState>()) Mart->Clatter(GetActorLocation());
        Bang(GetActorLocation(), .3f);
    }
}

// It has just lost that much speed: the top of the heap goes over the side, and whoever pushed looks innocent.
void AMartProp::Crash(float Lost) {
    const int32 Many = deubicho::Trolley::Falls(Lost, Goods.Num());
    const FVector E = Box->GetUnscaledBoxExtent();
    for (int32 i = 0; i < Many; ++i) {
        const int32 What = Goods.Pop();
        const float Side = i % 2 ? 1 : -1;
        auto* P = Spawn(GetWorld(), What, FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), GetActorTransform().TransformPosition(FVector(Side * E.X * .6f, FMath::FRandRange(-10.f, 25.f), E.Z + 14 + 8 * i))),
            GetActorRotation().RotateVector(FVector(Side * FMath::FRandRange(110.f, 170.f), FMath::FRandRange(20.f, 110.f), 170)));
        P->bSpilt = true;
    }
    if (Many) OnRep_Goods();
    if (Lost < 150) return;
    const double Now = GetWorld()->GetTimeSeconds();
    if (Now >= Quiet) {
        Quiet = Now + .5;
        if (auto* State = GetWorld()->GetGameState<AHappyMartState>()) State->Clatter(GetActorLocation());
        Bang(GetActorLocation() + Nose() * E.Y, FMath::Clamp(Lost / 400, .4f, 1.f));
    }
    for (TActorIterator<AMartRaccoon> It(GetWorld()); It; ++It) if (It->Cart == this && !It->bRiding) It->ShowOnce(4);
}

void AMartProp::Fill(int32 Many) {
    Goods.Reset();
    for (int32 i = 0; i < FMath::Clamp(Many, 0, deubicho::Trolley::Most); ++i) Goods.Add(uint8(FMath::RandRange(0, 15)));
    OnRep_Goods();
}
void AMartProp::OnRep_Goods() {
    const auto* Stage = AMartStage::Find(GetWorld());
    if (!Stage || Stage->Food.IsEmpty() || Kind != Cart) return;
    while (Aboard.Num() > Goods.Num()) if (auto Gone = Aboard.Pop()) Gone->DestroyComponent();
    for (int32 i = 0; i < Goods.Num(); ++i) {
        if (!Aboard.IsValidIndex(i)) {
            auto* C = NewObject<UStaticMeshComponent>(this);
            C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            C->SetupAttachment(Look);
            C->RegisterComponent();
            Aboard.Add(C);
        }
        UStaticMesh* Mesh = Stage->Food[Goods[i] % Stage->Food.Num()].Get();
        if (!Mesh) continue;
        const FBoxSphereBounds B = Mesh->GetBounds();
        Aboard[i]->SetStaticMesh(Mesh);
        Aboard[i]->SetRelativeScale3D(FVector(1.6));
        Aboard[i]->SetRelativeLocationAndRotation(FVector(i % 2 ? 12 : -12, -22 + 22 * (i / 2 % 3), 47 + 17 * (i / 6) - (B.Origin.Z - B.BoxExtent.Z) * 1.6), FRotator(0, i * 37, 0)); // the basket goes from 45 to 95: the third layer is a heap, and he cannot see over it
    }
}
FVector AMartProp::Bar(float X) const { // where it will be when this frame is drawn: the body still has to move
    const FVector E = Box->GetUnscaledBoxExtent();
    return GetActorTransform().TransformPosition(FVector(X, 2 - E.Y, E.Z - 2)) + GetVelocity() * GetWorld()->GetDeltaSeconds();
}
FVector AMartProp::Stand(float X) const {
    const FVector E = Box->GetUnscaledBoxExtent();
    return GetActorTransform().TransformPosition(FVector(X, -E.Y - 21, -E.Z)) + GetVelocity() * GetWorld()->GetDeltaSeconds();
}

// His foot. Creeping about he only nudges it; at a walk or a run it flies, and it is heard.
void AMartProp::OnKick(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent* Theirs, int32, bool, const FHitResult&) {
    const auto* R = Cast<AMartRaccoon>(Other);
    if (!R || Theirs != R->GetCapsuleComponent() || GetGameTimeSinceCreation() < .4f) return; // not the one leaving his own paw
    const FVector Run = R->GetVelocity() * FVector(1, 1, 0), Away = (GetActorLocation() - R->GetActorLocation()).GetSafeNormal2D();
    const float Fast = Run.Size();
    if (Fast < 40) return;
    Box->AddImpulse(Run * 1.15 + Away * 70 + FVector(0, 0, FMath::Min(140.f, Fast * .35f)), NAME_None, true);
    Box->AddAngularImpulseInDegrees(FMath::VRand() * Fast, NAME_None, true);
    const double Now = GetWorld()->GetTimeSeconds();
    if (Fast < 130 || Now < Quiet) return;
    Quiet = Now + .5;
    if (auto* State = GetWorld()->GetGameState<AHappyMartState>()) State->Clatter(GetActorLocation());
    Bang(GetActorLocation(), FMath::Clamp(Fast / 600, .2f, .8f));
}

void AMartProp::OnBump(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit) {
    const double Now = GetWorld()->GetTimeSeconds();
    const float Speed = Push.Size() / FMath::Max(1.f, Box->GetMass()); // change of speed in this contact
    auto* State = GetWorld()->GetGameState<AHappyMartState>();
    if (!State) return;
    if (Kind == Cart && Theirs && Theirs->ComponentHasTag(TEXT("Fiscal")) && Box->GetPhysicsLinearVelocity().Size() > 190) State->Trip();
    if (Kind == Cart) {
        if (auto* Loose = Cast<AMartProp>(Other); Loose && Loose->Kind >= 0 && !Loose->bSpilt && Goods.Num() < deubicho::Trolley::Most && GetActorTransform().InverseTransformPosition(Loose->GetActorLocation()).Z > Box->GetUnscaledBoxExtent().Z * .8f) { // it came down into the basket
            Goods.Add(uint8(Loose->Kind));
            OnRep_Goods();
            Loose->Destroy();
            return;
        }
        if (Theirs && Theirs->ComponentHasTag(TEXT("Shelf")) && Speed > 210 && Now > ShelfReady && Now > 4) { // into a shelf: it rains, and some of it falls in
            ShelfReady = Now + 2.5;
            const FVector Out = (GetActorLocation() - Hit.ImpactPoint).GetSafeNormal2D(), Along(-Out.Y, Out.X, 0);
            for (int32 i = 0; i < 4; ++i) Spawn(GetWorld(), FMath::RandRange(0, 15), FTransform(FRotator(0, FMath::FRandRange(0.f, 360.f), 0), FVector(Hit.ImpactPoint.X, Hit.ImpactPoint.Y, GetActorLocation().Z) + Out * 16 + Along * FMath::FRandRange(-34.f, 34.f) + FVector(0, 0, 75 + 14 * i)), Out * FMath::FRandRange(40.f, 110.f));
            State->Spill(GetActorLocation());
        }
    }
    if (Now < Quiet || Speed < 130 || GetGameTimeSinceCreation() < .1f || Now < 4) return;
    Quiet = Now + .5;
    // A nudge is only a nudge. A throw, a fall or a runaway cart is heard, unless he did it himself.
    if (Speed > (Kind >= 0 ? 330 : 240) && !(Theirs && Theirs->ComponentHasTag(TEXT("Fiscal")))) State->Clatter(GetActorLocation());
    Bang(Hit.ImpactPoint, FMath::Clamp(Speed / 600, .2f, 1.f));
}

void AMartProp::Bang_Implementation(FVector_NetQuantize Where, float Loud) {
    const auto* Stage = AMartStage::Find(GetWorld());
    if (!Stage) return;
    static const char Made[] = "SLLCCLCSVCSCLVSC"; // same order as the products: sack, can, carton, glass
    const char M = Kind == Cart ? 'K' : Kind == Carton ? 'C' : Made[FMath::Abs(Kind) % 16];
    const TCHAR* Name = M == 'K' ? TEXT("ImpCarrinho") : M == 'C' ? TEXT("ImpCaixa") : M == 'S' ? TEXT("ImpSaco") : M == 'V' ? TEXT("ImpVidro") : TEXT("ImpLata");
    Stage->Hear(Name, M == 'C' || M == 'L' ? 3 : 2, Where, Loud, FMath::FRandRange(.92f, 1.08f));
}
