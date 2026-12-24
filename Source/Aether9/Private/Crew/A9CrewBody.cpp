// A9CrewBody.cpp

#include "Crew/A9CrewBody.h"

#include "Components/PoseableMeshComponent.h"
#include "Animation/Skeleton.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Body, Log, All);

namespace
{
	FString BodyPath(int32 Person) { return FString::Printf(TEXT("/Game/Aether9/Crew/Meshes/SK_A9_%02d"), Person); }
	// Model ekseni: sol +X, ön +Y, yukarı +Z (cm).
	const FVector Left(1, 0, 0), Front(0, 1, 0), Up(0, 0, 1);
	FQuat Swing(const FVector& From, const FVector& To) { return FQuat::FindBetweenNormals(From.GetSafeNormal(), To.GetSafeNormal()); }
	/** Önden aşağı (artı) yatırma ve sola (artı) çevirme. */
	FQuat NodQ(double Deg) { const double A = FMath::DegreesToRadians(Deg); return Swing(Front, Front * FMath::Cos(A) - Up * FMath::Sin(A)); }
	FQuat TurnQ(double Deg) { const double A = FMath::DegreesToRadians(Deg); return Swing(Front, Front * FMath::Cos(A) + Left * FMath::Sin(A)); }
	double Wave(double T, double Phase) { return FMath::Sin(T + Phase) * 0.6 + FMath::Sin(T * 0.43 + Phase * 2.1) * 0.4; }
}

AA9CrewBody::AA9CrewBody()
{
	Body = CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Body"));
	SetRootComponent(Body);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Body->SetCastShadow(false);
	Body->SetReceivesDecals(false);
	Body->BoundsScale = 1.4f;
}

bool AA9CrewBody::Has(int32 Person) { return Person >= 0 && Person < 100 && FPackageName::DoesPackageExist(BodyPath(Person)); }

bool AA9CrewBody::Init(int32 InPerson)
{
	Person = InPerson;
	const FString P = BodyPath(Person);
	USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *(P + TEXT(".") + FPackageName::GetShortName(P)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { return false; }
	// Beden ayrı MetaHuman projesinden gelir, iskelet varlığı yanında gelmez: motor iskeletsiz modeli çizerken durur. Kemik ağacı modelin kendisinden kurulur.
	if (!M->GetSkeleton())
	{
		USkeleton* K = NewObject<USkeleton>(M, NAME_None, RF_Transient);
		if (!K->MergeAllBonesToBoneTree(M)) { UE_LOG(LogA9Body, Error, TEXT("[A9] Beden %02d: iskelet kurulamadı, beden gösterilmiyor"), Person); return false; }
		M->SetSkeleton(K);
		UE_LOG(LogA9Body, Display, TEXT("[A9] Beden %02d: iskelet modelden kuruldu, %d kemik"), Person, K->GetReferenceSkeleton().GetNum());
	}
	Body->SetSkinnedAssetAndUpdate(M);
	Seed = static_cast<float>(Person) * 1.731f + 0.4f;
	const FReferenceSkeleton& R = M->GetRefSkeleton();
	Nodes.SetNum(R.GetNum());
	for (int32 i = 0; i < Nodes.Num(); ++i)
	{
		FNode& N = Nodes[i];
		N.Parent = R.GetParentIndex(i);
		N.Ref = N.Parent >= 0 ? R.GetRefBonePose()[i] * Nodes[N.Parent].Ref : R.GetRefBonePose()[i];
		N.Joint = N.Ref.GetLocation();
		Index.Add(R.GetBoneName(i).ToString(), i);
	}
	for (int32 i = 0; i < Body->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Body->CreateAndSetMaterialInstanceDynamic(i)) { Skins.Add(D); } }
	UE_LOG(LogA9Body, Display, TEXT("[A9] Beden %02d: %d kemik, %d malzeme, kalça %s, sol el %s, baş %s"), Person, Nodes.Num(), Skins.Num(), Bone(TEXT("pelvis")) >= 0 ? *Nodes[Bone(TEXT("pelvis"))].Joint.ToCompactString() : TEXT("-"),
		Bone(TEXT("hand_l")) >= 0 ? *Nodes[Bone(TEXT("hand_l"))].Joint.ToCompactString() : TEXT("-"), Bone(TEXT("head")) >= 0 ? *Nodes[Bone(TEXT("head"))].Joint.ToCompactString() : TEXT("-"));
	return Bone(TEXT("pelvis")) >= 0 && Bone(TEXT("head")) >= 0;
}

void AA9CrewBody::Place(const FTransform& Room, const FVector& Pelvis, float FacingYaw)
{
	Home = FTransform(FRotator(0.0, FacingYaw - 90.0, 0.0), Pelvis) * Room;      // modelin önü +Y
	const FVector U = Room.GetUnitAxis(EAxis::Z);
	for (UMaterialInstanceDynamic* D : Skins) { D->SetVectorParameterValue(TEXT("Yuk"), FLinearColor(static_cast<float>(U.X), static_cast<float>(U.Y), static_cast<float>(U.Z), 0.f)); }
}

void AA9CrewBody::Step(float Dt, const FVector& LookAt, bool bTalking, const FVector2D& Mouth)
{
	if (Nodes.Num() == 0) { return; }
	Clock += Dt;
	const double T = Clock;
	Talk = FMath::FInterpTo(Talk, bTalking ? 1.f : 0.f, Dt, 3.f);
	Lips = FMath::Vector2DInterpTo(Lips, bTalking ? Mouth : FVector2D::ZeroVector, Dt, 22.f);

	// ---- Gövde yerinde yavaşça süzülür: birkaç santimetre, birkaç derece.
	const FVector Drift(Wave(T * 0.31, Seed) * 2.6, Wave(T * 0.27, Seed + 2.0) * 2.2, Wave(T * 0.36, Seed + 4.0) * 3.0);
	const FRotator Lean(Wave(T * 0.23, Seed + 1.0) * 2.2, Wave(T * 0.19, Seed + 3.0) * 4.0, Wave(T * 0.21, Seed + 5.0) * 2.0);
	const FVector PelvisRef = Nodes[Bone(TEXT("pelvis"))].Joint;
	const FTransform World = FTransform(-PelvisRef) * FTransform(Lean, Drift) * Home;
	SetActorTransform(World);

	// ---- Bakış: önce göz, sonra baş. Arada kısa süre başka yere bakılır.
	const int32 Head = Bone(TEXT("head"));
	GlanceIn -= Dt;
	if (GlanceIn <= 0.f)
	{
		const bool bAway = FMath::FRand() < (Talk > 0.5f ? 0.35f : 0.25f);
		Glance = bAway ? FVector2D(FMath::FRandRange(-16.f, 16.f), FMath::FRandRange(-9.f, 7.f)) : FVector2D(FMath::FRandRange(-1.2f, 1.2f), FMath::FRandRange(-0.8f, 0.8f));
		GlanceIn = bAway ? FMath::FRandRange(0.5f, 1.4f) : FMath::FRandRange(1.2f, 4.f);
	}
	const FVector Aim = (World.InverseTransformPosition(LookAt) - (Nodes[Head].Joint + FVector(0, 9, 8))).GetSafeNormal();
	const double WantYaw = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Aim.X, Aim.Y)), -78.0, 78.0), WantNod = FMath::Clamp(-FMath::RadiansToDegrees(FMath::Asin(Aim.Z)), -35.0, 40.0);
	const bool bBehind = FMath::Abs(FMath::Atan2(Aim.X, Aim.Y)) > 1.9;
	const FVector2D Want = bBehind ? FVector2D(0.0, 6.0) : FVector2D(WantYaw, WantNod);
	HeadAim = FMath::Vector2DInterpTo(HeadAim, Want * 0.82, Dt, 2.6f);
	EyeAim = FMath::Vector2DInterpTo(EyeAim, FVector2D(FMath::Clamp(Want.X - HeadAim.X + Glance.X, -24.0, 24.0), FMath::Clamp(Want.Y - HeadAim.Y + Glance.Y, -14.0, 16.0)), Dt, 16.f);
	Nod = FMath::FInterpTo(Nod, Talk * static_cast<float>(Wave(T * 2.7, Seed) * 2.6 + Lips.X * 2.0), Dt, 6.f);

	// ---- Göz kırpma: 2-6 sn arayla, 0,2 sn sürer.
	BlinkIn -= Dt;
	if (BlinkIn <= 0.f) { BlinkIn = FMath::FRandRange(2.f, 6.2f); Blink = 0.22f; }
	Blink = FMath::Max(0.f, Blink - Dt);
	const double Shut = Blink > 0.f ? FMath::Sin(UE_DOUBLE_PI * (1.0 - Blink / 0.22)) : 0.0;

	// ---- Kemikler: ana kemikten uca doğru. Acc: dinlenme duruşundaki noktayı bugünkü yerine taşır.
	const double Breath = FMath::Sin(T * 1.45 + Seed), Hand = Talk * Wave(T * 2.1, Seed + 1.3), Hand2 = Talk * Wave(T * 1.7, Seed + 4.2);
	TArray<FTransform> Acc;
	Acc.SetNum(Nodes.Num());
	TArray<FQuat> Own;
	Own.Init(FQuat::Identity, Nodes.Num());
	TMap<int32, FVector> Point;      // kemiğin gideceği yön (model ekseni) ve uç kemiği
	auto Dir = [&](const TCHAR* Name, const FVector& To) { const int32 I = Bone(Name); if (I >= 0) { Point.Add(I, To.GetSafeNormal()); } };
	auto Turn = [&](const TCHAR* Name, const FQuat& Q) { const int32 I = Bone(Name); if (I >= 0) { Own[I] = Q; } };
	Turn(TEXT("spine_01"), NodQ(4.0)); Turn(TEXT("spine_02"), NodQ(3.0)); Turn(TEXT("spine_03"), NodQ(3.0 + Breath * 0.5)); Turn(TEXT("spine_04"), NodQ(-1.0 - Breath * 1.1)); Turn(TEXT("spine_05"), NodQ(-1.0));
	const FQuat Look = TurnQ(HeadAim.X) * NodQ(HeadAim.Y + Nod - 6.0);
	Turn(TEXT("neck_01"), FQuat::Slerp(FQuat::Identity, Look, 0.28)); Turn(TEXT("neck_02"), FQuat::Slerp(FQuat::Identity, Look, 0.22)); Turn(TEXT("head"), FQuat::Slerp(FQuat::Identity, Look, 0.50));
	for (const double S : { 1.0, -1.0 })
	{
		const FVector Side = Left * S;
		const double H = S > 0.0 ? Hand : Hand2, W = Wave(T * 0.5, Seed + S * 2.0) * 0.05;
		const TCHAR* L = S > 0.0 ? TEXT("_l") : TEXT("_r");
		auto N = [L](const TCHAR* B) { return FString(B) + L; };
		Dir(*N(TEXT("upperarm")), Side * 0.42 + Front * (0.46 + W + H * 0.10) - Up * (0.78 - H * 0.12));
		Dir(*N(TEXT("lowerarm")), Side * (-0.20 + H * 0.16) + Front * 0.88 + Up * (0.22 + W + H * 0.30));
		Dir(*N(TEXT("hand")), Side * -0.22 + Front * 0.95 + Up * (0.02 + H * 0.25));
		Dir(*N(TEXT("thigh")), Side * 0.16 + Front * (0.62 + W) - Up * 0.78);
		Dir(*N(TEXT("calf")), Side * 0.02 - Front * (0.52 - W) - Up * 0.85);
		Dir(*N(TEXT("foot")), Side * 0.06 + Front * 0.45 - Up * 0.89);
	}
	const double Lid = Shut * 27.0 + FMath::Clamp(EyeAim.Y, -8.0, 14.0) * 0.55;
	for (const TCHAR* E : { TEXT("L"), TEXT("R") })
	{
		Turn(*(FString(TEXT("Goz_")) + E), TurnQ(EyeAim.X) * NodQ(EyeAim.Y));
		Turn(*(FString(TEXT("UstKapak_")) + E), NodQ(Lid));
		Turn(*(FString(TEXT("AltKapak_")) + E), NodQ(-Shut * 3.5));
	}
	Turn(TEXT("Cene"), NodQ(Lips.X * 11.0));
	static const TMap<FString, FString> Tip = { { TEXT("upperarm_l"), TEXT("lowerarm_l") }, { TEXT("lowerarm_l"), TEXT("hand_l") }, { TEXT("hand_l"), TEXT("middle_01_l") }, { TEXT("thigh_l"), TEXT("calf_l") }, { TEXT("calf_l"), TEXT("foot_l") }, { TEXT("foot_l"), TEXT("ball_l") },
		{ TEXT("upperarm_r"), TEXT("lowerarm_r") }, { TEXT("lowerarm_r"), TEXT("hand_r") }, { TEXT("hand_r"), TEXT("middle_01_r") }, { TEXT("thigh_r"), TEXT("calf_r") }, { TEXT("calf_r"), TEXT("foot_r") }, { TEXT("foot_r"), TEXT("ball_r") } };
	for (const TPair<FString, FString>& X : Tip)
	{
		const int32 A = Bone(*X.Key), B = Bone(*X.Value);
		if (A < 0 || B < 0) { continue; }
		const FVector* To = Point.Find(A);
		if (!To) { continue; }
		// Üst kemiklerin toplam dönüşü: hedef yön dünyada (model ekseninde) istenir, dönüş dinlenme ekseninde uygulanır.
		FQuat Above = FQuat::Identity;
		TArray<int32, TInlineAllocator<24>> Chain;
		for (int32 P = Nodes[A].Parent; P >= 0; P = Nodes[P].Parent) { Chain.Add(P); }
		for (int32 c = Chain.Num() - 1; c >= 0; --c) { Above = Above * Own[Chain[c]]; }
		Own[A] = Swing(Nodes[B].Joint - Nodes[A].Joint, Above.UnrotateVector(*To));
	}
	auto Slide = [&](const TCHAR* Name) { return Bone(Name); };
	TMap<int32, FVector> Move;
	for (const double S : { 1.0, -1.0 })
	{
		const TCHAR* E = S > 0.0 ? TEXT("_L") : TEXT("_R");
		if (const int32 I = Slide(*(FString(TEXT("Dudak")) + E)); I >= 0) { Move.Add(I, Left * S * (Lips.Y * 0.35 - Lips.X * 0.12) - Up * Lips.X * 0.38 + Up * Lips.Y * 0.10); }
		if (const int32 I = Slide(*(FString(TEXT("Kas")) + E)); I >= 0) { Move.Add(I, Up * (Talk * 0.16 * FMath::Max(0.0, Wave(T * 1.1, Seed)) + Lips.X * 0.06 - Shut * 0.05)); }
		if (const int32 I = Slide(*(FString(TEXT("Yanak")) + E)); I >= 0) { Move.Add(I, Up * (Lips.Y * 0.10 + Shut * 0.03)); }
	}
	TArray<FTransform> Now;
	Now.SetNum(Nodes.Num());
	for (int32 i = 0; i < Nodes.Num(); ++i)
	{
		const FNode& N = Nodes[i];
		const FVector* Shift = Move.Find(i);
		const FTransform Mine(Own[i], N.Joint - Own[i].RotateVector(N.Joint) + (Shift ? *Shift : FVector::ZeroVector));
		Acc[i] = N.Parent >= 0 ? Mine * Acc[N.Parent] : Mine;
		Now[i] = N.Ref * Acc[i];
	}
	if (Body->BoneSpaceTransforms.Num() != Nodes.Num()) { return; }
	for (int32 i = 0; i < Nodes.Num(); ++i) { Body->BoneSpaceTransforms[i] = Nodes[i].Parent >= 0 ? Now[i].GetRelativeTransform(Now[Nodes[i].Parent]) : Now[i]; }
	Body->RefreshBoneTransforms();
	Body->MarkRenderDynamicDataDirty();
}

FString AA9CrewBody::Report() const
{
	return FString::Printf(TEXT("beden %02d yer %s bas %.0f %.0f goz %.0f %.0f soz %.2f agiz %.2f %.2f"), Person, *GetActorLocation().ToCompactString(), HeadAim.X, HeadAim.Y, EyeAim.X, EyeAim.Y, Talk, Lips.X, Lips.Y);
}
