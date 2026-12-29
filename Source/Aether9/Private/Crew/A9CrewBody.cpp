// A9CrewBody.cpp

#include "Crew/A9CrewBody.h"

#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Animation/Skeleton.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Body, Log, All);

namespace
{
	FString BodyPath(int32 Person) { return FString::Printf(TEXT("/Game/Aether9/Crew/Meshes/SK_A9_%02d"), Person); }
	// Model ekseni: sol +X, ön +Y, yukarı +Z (cm).
	const FVector Left(1, 0, 0), Front(0, 1, 0), Up(0, 0, 1);
	constexpr double SoleCm = 0.7;      // botun tabanı
	FQuat Swing(const FVector& From, const FVector& To) { return FQuat::FindBetweenNormals(From.GetSafeNormal(), To.GetSafeNormal()); }
	/** Önden aşağı (artı) yatırma ve sola (artı) çevirme. */
	FQuat NodQ(double Deg) { const double A = FMath::DegreesToRadians(Deg); return Swing(Front, Front * FMath::Cos(A) - Up * FMath::Sin(A)); }
	FQuat TurnQ(double Deg) { const double A = FMath::DegreesToRadians(Deg); return Swing(Front, Front * FMath::Cos(A) + Left * FMath::Sin(A)); }
	/** Bir kemiği yönü (D) ve eklem ekseniyle (H) birlikte çevirir: dirsek ve diz yalnız kendi ekseninde katlanır, kemik kendi çevresinde başıboş dönmez. */
	FQuat Frame(const FVector& D, const FVector& H) { const FVector X = D.GetSafeNormal(), Y = (H - X * FVector::DotProduct(H, X)).GetSafeNormal(); return FMatrix(X, Y, FVector::CrossProduct(X, Y), FVector::ZeroVector).ToQuat(); }
	FQuat Bring(const FVector& D0, const FVector& H0, const FVector& D1, const FVector& H1) { return Frame(D1, H1) * Frame(D0, H0).Inverse(); }
	double Twist(const FQuat& Q, const FVector& Axis) { return FMath::UnwindRadians(Q.GetTwistAngle(Axis.GetSafeNormal())); }
	/** İnsan kayıtları: Content/Data/A9_Hareket.bin. Dosya yoksa beden eski hesapla durur. */
	struct FTakes
	{
		struct FTake { int32 Kind = 0, Frames = 0; TArray<FQuat4f> Q; };
		TArray<FString> Bones;
		TArray<FVector> Joints;
		TArray<FTake> All;
		int32 Walk = -1;      // tür 4: tek yürüyüş turu
		FA9Gait Gait;
		explicit FTakes(const TCHAR* File)
		{
			TArray<uint8> Raw;
			if (!FFileHelper::LoadFileToArray(Raw, *(FPaths::ProjectContentDir() / File), FILEREAD_Silent) || Raw.Num() < 12 || FMemory::Memcmp(Raw.GetData(), "A9HR", 4) != 0) { UE_LOG(LogA9Body, Warning, TEXT("[A9] İnsan hareketi dosyası yok; bedenler hesapla durur")); return; }
			int64 At = 4;
			auto Get = [&](void* To, int64 N) { if (At + N > Raw.Num()) { return false; } FMemory::Memcpy(To, Raw.GetData() + At, N); At += N; return true; };
			uint32 NB = 0, NT = 0;
			if (!Get(&NB, 4) || !Get(&NT, 4) || NB > 200 || NT > 200) { return; }
			for (uint32 b = 0; b < NB; ++b) { char Name[25] = {}; if (!Get(Name, 24)) { Bones.Reset(); return; } Bones.Add(UTF8_TO_TCHAR(Name)); }
			for (uint32 b = 0; b < NB; ++b) { float V[3]; if (!Get(V, 12)) { Bones.Reset(); return; } Joints.Emplace(V[0], V[1], V[2]); }
			for (uint32 t = 0; t < NT; ++t)
			{
				uint32 Kind = 0, N = 0;
				if (!Get(&Kind, 4) || !Get(&N, 4) || N < 2 || N > 20000) { return; }
				TArray<int16> V;
				V.SetNumUninitialized(static_cast<int32>(N * NB * 4));
				if (!Get(V.GetData(), static_cast<int64>(V.Num()) * 2)) { return; }
				FTake& K = All.AddDefaulted_GetRef();
				K.Kind = static_cast<int32>(Kind); K.Frames = static_cast<int32>(N);
				K.Q.SetNumUninitialized(static_cast<int32>(N * NB));
				for (int32 i = 0; i < K.Q.Num(); ++i) { K.Q[i] = FQuat4f(V[i * 4] / 32767.f, V[i * 4 + 1] / 32767.f, V[i * 4 + 2] / 32767.f, V[i * 4 + 3] / 32767.f).GetNormalized(); }
			}
			for (int32 i = 0; i < All.Num(); ++i) { if (All[i].Kind == 4) { Walk = i; } }
			char Tag[4] = {};
			uint32 NG = 0;
			float V[3];
			if (Get(Tag, 4) && FMemory::Memcmp(Tag, "A9YR", 4) == 0 && Get(&NG, 4) && NG > 2 && NG < 400 && Get(V, 12))
			{
				Gait.Stride = V[0]; Gait.Off = V[1]; Gait.Leg = V[2];
				Gait.Curve.SetNum(static_cast<int32>(NG));
				static_assert(sizeof(FA9Gait::FAt) == 24, "A9YR");
				if (!Get(Gait.Curve.GetData(), static_cast<int64>(NG) * 24)) { Gait.Curve.Reset(); }
			}
			UE_LOG(LogA9Body, Display, TEXT("[A9] İnsan hareketi: %d kayıt, %d kemik, yürüyüş turu %.0f cm"), All.Num(), Bones.Num(), Gait.Stride);
		}
		FQuat At(int32 T, int32 B, double Sec) const
		{
			const FTake& K = All[T];
			const double F = FMath::Clamp(Sec * 30.0, 0.0, K.Frames - 1.001);
			const int32 I = static_cast<int32>(F);
			return FQuat(FQuat4f::Slerp(K.Q[I * Bones.Num() + B], K.Q[(I + 1) * Bones.Num() + B], static_cast<float>(F - I)));
		}
	};
	const FTakes& Takes() { static const FTakes T(TEXT("Data/A9_Hareket.bin")); return T; }
	/** Florida'nın insanları (Eddie ve ondan türeyenler, 60 ve üstü) sahibin yürüyüş paketinden gelen kayıtlarla hareket eder; dosya yoksa ortak kayıtlarla. Ay üssünün kadrosu hep ortak kayıtlardadır. */
	const FTakes& Takes(int32 Who) { if (Who < 60) { return Takes(); } static const FTakes T(TEXT("Data/A9_Hareket_FL.bin")); return T.All.Num() ? T : Takes(); }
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

FA9Gait::FAt FA9Gait::Sample(double Phase) const
{
	const double F = (Phase - FMath::FloorToDouble(Phase)) * (Curve.Num() - 1);
	const int32 I = FMath::Clamp(static_cast<int32>(F), 0, Curve.Num() - 2);
	const float K = static_cast<float>(F - I);
	const FAt &A = Curve[I], &B = Curve[I + 1];
	FAt O;
	O.On = FMath::Lerp(A.On, B.On, K); O.Tilt = FMath::Lerp(A.Tilt, B.Tilt, K); O.Lift = FMath::Lerp(A.Lift, B.Lift, K);
	O.HipUp = FMath::Lerp(A.HipUp, B.HipUp, K); O.HipLeft = FMath::Lerp(A.HipLeft, B.HipLeft, K); O.HipOn = FMath::Lerp(A.HipOn, B.HipOn, K);
	return O;
}

const FA9Gait& AA9CrewBody::Gait() { return Takes().Gait; }
const FA9Gait& AA9CrewBody::MyGait() const { return Takes(Person).Gait; }

double AA9CrewBody::LegCm() const
{
	const int32 *T = Index.Find(TEXT("thigh_l")), *K = Index.Find(TEXT("calf_l")), *F = Index.Find(TEXT("foot_l"));
	return T && K && F ? (Nodes[*K].Joint - Nodes[*T].Joint).Size() + (Nodes[*F].Joint - Nodes[*K].Joint).Size() : 85.0;
}

double AA9CrewBody::FootCm() const
{
	const int32 *F = Index.Find(TEXT("foot_l")), *B = Index.Find(TEXT("ball_l"));
	return F && B ? FVector::Dist2D(Nodes[*F].Joint, Nodes[*B].Joint) : 14.0;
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
	FitTake();
	return Bone(TEXT("pelvis")) >= 0 && Bone(TEXT("head")) >= 0;
}

/** Kayıttaki kişi T duruşunda, bizimki A duruşunda durur. Fit, her kemiği kendi duruşundan kaydın duruşuna taşır: yön ve eklem ekseni birlikte. */
void AA9CrewBody::FitTake()
{
	const FTakes& K = Takes(Person);
	TakeBone.Init(-1, Nodes.Num());
	Fit.Init(FQuat::Identity, Nodes.Num());
	if (K.All.Num() == 0) { return; }
	TMap<FString, FVector> JT;
	for (int32 b = 0; b < K.Bones.Num(); ++b) { JT.Add(K.Bones[b], K.Joints[b]); }
	auto Mine = [&](const FString& A, const FString& B) { const int32 X = Bone(*A), Y = Bone(*B); return X >= 0 && Y >= 0 ? Nodes[Y].Joint - Nodes[X].Joint : FVector::ZeroVector; };
	auto His = [&](const FString& A, const FString& B) { return JT.FindRef(B) - JT.FindRef(A); };
	for (int32 b = 0; b < K.Bones.Num(); ++b)
	{
		const FString& Name = K.Bones[b];
		const int32 I = Bone(*Name);
		if (I < 0) { continue; }
		TakeBone[I] = b;
		if (!Name.EndsWith(TEXT("_l")) && !Name.EndsWith(TEXT("_r"))) { continue; }
		const FString L = Name.Right(2), Root = Name.LeftChop(2);
		const double S = L == TEXT("_l") ? 1.0 : -1.0;
		auto N = [&L](const TCHAR* B) { return FString(B) + L; };
		if (Root == TEXT("clavicle")) { Fit[I] = Swing(Mine(Name, N(TEXT("upperarm"))), His(Name, N(TEXT("upperarm")))); }
		else if (Root == TEXT("upperarm") || Root == TEXT("lowerarm"))
		{
			const FVector U0 = Mine(N(TEXT("upperarm")), N(TEXT("lowerarm"))), L0 = Mine(N(TEXT("lowerarm")), N(TEXT("hand"))), H0 = FVector::CrossProduct(U0, L0);
			const bool bUp = Root == TEXT("upperarm");
			const FVector T0 = bUp ? His(N(TEXT("upperarm")), N(TEXT("lowerarm"))) : His(N(TEXT("lowerarm")), N(TEXT("hand")));
			// T duruşunda dirsek öne katlanır: eksen, kol yönü x ön.
			Fit[I] = Bring(bUp ? U0 : L0, H0, T0, FVector::CrossProduct(Left * S, Front));
		}
		else if (Root == TEXT("thigh")) { Fit[I] = Bring(Mine(Name, N(TEXT("calf"))), Left, His(Name, N(TEXT("calf"))), Left); }
		else if (Root == TEXT("calf")) { Fit[I] = Bring(Mine(Name, N(TEXT("foot"))), Left, His(Name, N(TEXT("foot"))), Left); }
		else if (Root == TEXT("foot") || Root == TEXT("ball")) { Fit[I] = Bring(Mine(N(TEXT("foot")), N(TEXT("ball"))), Left, His(N(TEXT("foot")), N(TEXT("ball"))), Left); }
		else
		{
			FVector P0 = FVector::CrossProduct(Mine(N(TEXT("hand")), N(TEXT("index_01"))), Mine(N(TEXT("hand")), N(TEXT("pinky_01"))));
			if (FVector::DotProduct(P0, -Left * S - Up) < 0.0) { P0 = -P0; }
			FQuat C = Bring(Mine(N(TEXT("hand")), N(TEXT("middle_01"))), P0, His(N(TEXT("hand")), N(TEXT("middle_01"))), -Up);
			int32 J = 0;
			FString Finger;
			if (Root != TEXT("hand") && !Root.EndsWith(TEXT("_metacarpal")) && Root.Split(TEXT("_"), &Finger, nullptr)) { J = FCString::Atoi(*Root.Right(2)); }
			if (J > 0)
			{
				const FString A = N(*FString::Printf(TEXT("%s_%02d"), *Finger, FMath::Min(J, 2))), B = N(*FString::Printf(TEXT("%s_%02d"), *Finger, FMath::Min(J, 2) + 1));
				C = Swing(C.RotateVector(Mine(A, B)), His(A, B)) * C;
			}
			Fit[I] = C;
		}
	}
}

/** Kayıt seçimi: ayakta bekleme, oturma ya da konuşma. Bir kayıt bitince ya da durum değişince ötekine yumuşak geçilir. */
void AA9CrewBody::TickTake(float Dt, bool bTalking)
{
	const FTakes& K = Takes(Person);
	if (K.All.Num() == 0) { return; }
	const float Sw = Now.Gait > 0.3f ? 0.f : FMath::Max(FMath::Abs(Now.Swing[0]), FMath::Abs(Now.Swing[1]));
	Walking = FMath::FInterpTo(Walking, Sw > 0.05f ? 1.f : 0.f, Dt, Sw > 0.05f ? 5.f : 2.2f);
	TakeW = FMath::FInterpTo(TakeW, FMath::Max(Now.Stand * (1.f - Walking), Now.Sit), Dt, 3.f);
	const bool bFree = Now.Use[0] < 0.2f && Now.Use[1] < 0.2f;
	const int32 Want = Now.Sit > 0.5f ? (bTalking && bFree && K.All.ContainsByPredicate([](const FTakes::FTake& X) { return X.Kind == 5; }) ? 5 : 1) : (bTalking && bFree ? 3 : 0);
	TakeT += Dt; OldT += Dt;
	TakeMix = FMath::Min(1.f, TakeMix + Dt / 0.9f);
	const bool bEnd = Take < 0 || TakeT > K.All[Take].Frames / 30.f - 1.0f;
	if (TakeMix >= 1.f && (bEnd || K.All[Take].Kind != Want))
	{
		TArray<int32> Same;
		for (int32 i = 0; i < K.All.Num(); ++i) { if (K.All[i].Kind == Want && (i != Take || Same.Num() == 0)) { Same.Add(i); } }
		if (Same.Num() > 1) { Same.Remove(Take); }
		if (Same.Num() == 0) { return; }
		OldTake = Take; OldT = TakeT;
		Take = Same[FMath::RandRange(0, Same.Num() - 1)];
		TakeT = 0.f;
		TakeMix = OldTake < 0 ? 1.f : 0.f;
	}
}

bool AA9CrewBody::TakeAt(int32 I, FQuat& Out) const
{
	if (Take < 0 || !TakeBone.IsValidIndex(I) || TakeBone[I] < 0) { return false; }
	const FTakes& K = Takes(Person);
	FQuat Q = K.At(Take, TakeBone[I], TakeT);
	if (TakeMix < 1.f && OldTake >= 0) { Q = FQuat::Slerp(K.At(OldTake, TakeBone[I], OldT), Q, FMath::SmoothStep(0.f, 1.f, TakeMix)); }
	if (Now.Gait > 0.001f && K.Walk >= 0) { Q = FQuat::Slerp(Q, K.At(K.Walk, TakeBone[I], Now.Phase * (K.All[K.Walk].Frames - 1) / 30.0), Now.Gait); }
	Out = Q * Fit[I];
	return true;
}

void AA9CrewBody::Place(const FTransform& Room, const FVector& Pelvis, float FacingYaw)
{
	Place(Room, Pelvis, FRotator(0.0, FacingYaw, 0.0).Quaternion());
}

void AA9CrewBody::Place(const FTransform& Room, const FVector& Pelvis, const FQuat& Turn)
{
	RoomNow = Room;
	Home = FTransform(Turn * FRotator(0.0, -90.0, 0.0).Quaternion(), Pelvis) * Room;      // modelin önü +Y
	const FVector U = Room.GetUnitAxis(EAxis::Z);
	for (UMaterialInstanceDynamic* D : Skins) { D->SetVectorParameterValue(TEXT("Yuk"), FLinearColor(static_cast<float>(U.X), static_cast<float>(U.Y), static_cast<float>(U.Z), 0.f)); }
}

void AA9CrewBody::Step(float Dt, const FVector& LookAt, bool bTalking, const FVector2D& Mouth, const FA9BodyAct& Act)
{
	if (Nodes.Num() == 0) { return; }
	Clock += Dt;
	const double T = Clock;
	Talk = FMath::FInterpTo(Talk, bTalking ? 1.f : 0.f, Dt, 3.f);
	Lips = FMath::Vector2DInterpTo(Lips, bTalking ? Mouth : FVector2D::ZeroVector, Dt, 22.f);

	// ---- İş değişince el, bacak ve yüz birden sıçramaz.
	const float Quick = bFirst ? 1.f : 1.f - FMath::Exp(-Dt * 3.2f), Swift = bFirst ? 1.f : 1.f - FMath::Exp(-Dt * 7.f);
	for (int32 k = 0; k < 2; ++k)
	{
		if (Act.Use[k] > 0.01f) { Now.Hand[k] = Now.Use[k] < 0.03f ? Act.Hand[k] : FMath::Lerp(Now.Hand[k], Act.Hand[k], static_cast<double>(Swift)); }
		Now.Use[k] = FMath::Lerp(Now.Use[k], Act.Use[k], Quick);
		Now.Curl[k] = FMath::Lerp(Now.Curl[k], Act.Curl[k], Swift);
	}
	Now.Sit = FMath::Lerp(Now.Sit, Act.Sit, Quick); Now.Long = FMath::Lerp(Now.Long, Act.Long, Quick); Now.Bend = FMath::Lerp(Now.Bend, Act.Bend, Quick);
	Now.Still = FMath::Lerp(Now.Still, Act.Still, Quick); Now.Smile = FMath::Lerp(Now.Smile, Act.Smile, Quick); Now.Brow = FMath::Lerp(Now.Brow, Act.Brow, Quick);
	Now.Stand = FMath::Lerp(Now.Stand, Act.Stand, bFirst ? 1.f : Quick);
	for (int32 k = 0; k < 2; ++k) { Now.Foot[k] = Act.Foot[k]; Now.Heel[k] = Act.Heel[k]; Now.Swing[k] = FMath::Lerp(Now.Swing[k], Act.Swing[k], Swift); }
	Now.Phase = Act.Phase; Now.Gait = Act.Gait;      // yumuşatması yürütendedir: ayaklarla aynı evrede kalmalı
	const double Grip = 1.0 - Now.Stand;
	TickTake(Dt, bTalking);
	bFirst = false;

	// ---- Gövde yerinde yavaşça süzülür: birkaç santimetre, birkaç derece.
	const FVector Drift(Wave(T * 0.31, Seed) * 2.6, Wave(T * 0.27, Seed + 2.0) * 2.2, Wave(T * 0.36, Seed + 4.0) * 3.0);
	const FRotator Lean(Wave(T * 0.23, Seed + 1.0) * 2.2, Wave(T * 0.19, Seed + 3.0) * 4.0, Wave(T * 0.21, Seed + 5.0) * 2.0);
	const FVector PelvisRef = Nodes[Bone(TEXT("pelvis"))].Joint;
	const FTransform World = FTransform(-PelvisRef) * FTransform(Lean * (1.0 - 0.85 * Now.Still) * Grip, Drift * (1.0 - 0.85 * Now.Still) * (0.12 + 0.88 * Grip)) * Home;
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
	const double Shut = Act.bShut ? 1.0 : Blink > 0.f ? FMath::Sin(UE_DOUBLE_PI * (1.0 - Blink / 0.22)) : 0.0;

	// ---- Kemikler: ana kemikten uca doğru. Acc: dinlenme duruşundaki noktayı bugünkü yerine taşır.
	const double Breath = FMath::Sin(T * 1.45 + Seed), Hand = Talk * Wave(T * 2.1, Seed + 1.3), Hand2 = Talk * Wave(T * 1.7, Seed + 4.2);
	TArray<FTransform> Acc;
	Acc.SetNum(Nodes.Num());
	TArray<FQuat> Own;
	Own.Init(FQuat::Identity, Nodes.Num());
	auto Turn = [&](const TCHAR* Name, const FQuat& Q) { const int32 I = Bone(Name); if (I >= 0) { Own[I] = Q; } };
	const double Fold = Now.Bend;
	Turn(TEXT("spine_01"), NodQ(4.0 + Fold * 0.34)); Turn(TEXT("spine_02"), NodQ(3.0 + Fold * 0.33)); Turn(TEXT("spine_03"), NodQ(3.0 + Fold * 0.33 + Breath * 0.5)); Turn(TEXT("spine_04"), NodQ(-1.0 - Breath * 1.1)); Turn(TEXT("spine_05"), NodQ(-1.0));
	// Eklemin şimdiki yeri: üst kemiklerin dönüşü sırayla uygulanır.
	auto Where = [&](int32 I) { FVector X = Nodes[I].Joint; for (int32 Q = Nodes[I].Parent; Q >= 0; Q = Nodes[Q].Parent) { X = Own[Q].RotateVector(X - Nodes[Q].Joint) + Nodes[Q].Joint; } return X; };
	auto AboveOf = [&](int32 I) { FQuat A = FQuat::Identity; TArray<int32, TInlineAllocator<24>> C; for (int32 Q = Nodes[I].Parent; Q >= 0; Q = Nodes[Q].Parent) { C.Add(Q); } for (int32 c = C.Num() - 1; c >= 0; --c) { A = A * Own[C[c]]; } return A; };
	// Gövde: insan kaydı ne kadar geçerliyse o kadar. Eğilme işin kendisindendir, üstüne eklenir.
	const double Tw0 = TakeW;
	auto Blend = [&](int32 I, double W) { FQuat Q; if (I >= 0 && W > 0.001 && TakeAt(I, Q)) { Own[I] = FQuat::Slerp(Own[I], AboveOf(I).Inverse() * Q, W); } };
	if (Now.Gait > 0.001f) { Blend(Bone(TEXT("pelvis")), Now.Gait); }      // yürürken kalça döner ve yatar
	if (Tw0 > 0.001)
	{
		for (const TCHAR* B : { TEXT("spine_01"), TEXT("spine_02"), TEXT("spine_03"), TEXT("spine_04"), TEXT("spine_05") }) { Blend(Bone(B), Tw0); }
		for (const TCHAR* B : { TEXT("spine_01"), TEXT("spine_02"), TEXT("spine_03") }) { if (const int32 I = Bone(B); I >= 0) { Own[I] = FQuat::Slerp(FQuat::Identity, NodQ(Fold * 0.33), Tw0) * Own[I]; } }
	}
	// Baş: gövde ne kadar eğilirse eğilsin bakış hedefte kalır.
	const int32 Nk = Bone(TEXT("neck_01"));
	const FQuat Look = FQuat::Slerp(FQuat::Identity, AboveOf(Nk >= 0 ? Nk : Head).Inverse(), 0.8) * TurnQ(HeadAim.X) * NodQ(HeadAim.Y + Nod);
	Turn(TEXT("neck_01"), FQuat::Slerp(FQuat::Identity, Look, 0.28)); Turn(TEXT("neck_02"), FQuat::Slerp(FQuat::Identity, Look, 0.22)); Turn(TEXT("head"), FQuat::Slerp(FQuat::Identity, Look, 0.50));
	// Burulma kemikleri: et, kemiğin döndüğü kadar değil eklemden uzaklığı kadar döner; omuz ve bilek bez gibi büzülmez.
	auto Spread = [&](const FString& Name, const TCHAR* L, int32 From, const FVector& Bone0, double Turned, bool bFromStart)
	{
		for (const TCHAR* K : { TEXT("_twist_01"), TEXT("_twist_02") })
		{
			const int32 I = Bone(*(Name + K + L));
			if (I < 0) { continue; }
			const double F = FMath::Clamp(FVector::DotProduct(Nodes[I].Joint - Nodes[From].Joint, Bone0) / Bone0.SizeSquared(), 0.0, 1.0);
			Own[I] = FQuat(Bone0.GetSafeNormal(), bFromStart ? Turned * F : -Turned * (1.0 - F));
		}
	};
	FVector PalmN[2] = { FVector::ZeroVector, FVector::ZeroVector };
	for (const double S : { 1.0, -1.0 })
	{
		const FVector Side = Left * S;
		const double H = S > 0.0 ? Hand : Hand2, W = Wave(T * 0.5, Seed + S * 2.0) * 0.05;
		const TCHAR* L = S > 0.0 ? TEXT("_l") : TEXT("_r");
		auto N = [L](const TCHAR* B) { return FString(B) + L; };
		FVector UpperTo = (Side * 0.42 + Front * (0.46 + W + H * 0.10) - Up * (0.78 - H * 0.12)).GetSafeNormal();
		FVector LowerTo = (Side * (-0.20 + H * 0.16) + Front * 0.88 + Up * (0.22 + W + H * 0.30)).GetSafeNormal();
		FVector HandTo = (Side * -0.22 + Front * 0.95 + Up * (0.02 + H * 0.25)).GetSafeNormal();
		if (Now.Stand > 0.01f)
		{
			// Ay'da ayakta: kollar yanda, gevşek, biraz önde; yürürken karşı bacakla salınır.
			const double Sw = Now.Swing[S > 0.0 ? 0 : 1];
			UpperTo = FMath::Lerp(UpperTo, Side * 0.17 + Front * (0.10 + 0.34 * Sw + H * 0.12) - Up * 0.97, static_cast<double>(Now.Stand)).GetSafeNormal();
			LowerTo = FMath::Lerp(LowerTo, Side * (-0.02 + H * 0.12) + Front * (0.42 + 0.26 * Sw + H * 0.35) - Up * (0.88 - H * 0.5), static_cast<double>(Now.Stand)).GetSafeNormal();
			HandTo = FMath::Lerp(HandTo, Side * -0.05 + Front * (0.36 + 0.20 * Sw + H * 0.3) - Up * (0.92 - H * 0.5), static_cast<double>(Now.Stand)).GetSafeNormal();
		}
		// El hedefe gider: önce köprücük, sonra iki kemikli çözüm; dirsek aşağı ve dışarı. Uzanamıyorsa kol o yöne açılır.
		const int32 k = S > 0.0 ? 0 : 1, Ua = Bone(*N(TEXT("upperarm"))), La = Bone(*N(TEXT("lowerarm"))), Ha = Bone(*N(TEXT("hand"))), Mi = Bone(*N(TEXT("middle_01"))), In = Bone(*N(TEXT("index_01"))), Pi = Bone(*N(TEXT("pinky_01"))), Cl = Bone(*N(TEXT("clavicle")));
		if (Ua >= 0 && La >= 0 && Ha >= 0 && Mi >= 0 && In >= 0 && Pi >= 0 && Cl >= 0)
		{
			const FVector U0 = Nodes[La].Joint - Nodes[Ua].Joint, L0 = Nodes[Ha].Joint - Nodes[La].Joint, G0 = Nodes[Mi].Joint - Nodes[Ha].Joint, H0 = FVector::CrossProduct(U0, L0).GetSafeNormal();
			const double A = U0.Size(), B = L0.Size();
			FVector PalmTo = Side * -0.80 - Up * 0.45, Hinge = AboveOf(Ua).RotateVector(H0), Pw = FVector::CrossProduct(Nodes[In].Joint - Nodes[Ha].Joint, Nodes[Pi].Joint - Nodes[Ha].Joint).GetSafeNormal();
			if (FVector::DotProduct(Pw, -Side - Up) < 0.0) { Pw = -Pw; }
			// Kolun boş hali insan kaydındandır; elin işi varsa aşağıda üstüne yazılır.
			FQuat Qu, Ql, Qh;
			if (Tw0 > 0.001 && TakeAt(Ua, Qu) && TakeAt(La, Ql) && TakeAt(Ha, Qh))
			{
				Blend(Cl, Tw0);
				UpperTo = FMath::Lerp(UpperTo, Qu.RotateVector(U0.GetSafeNormal()), Tw0).GetSafeNormal();
				LowerTo = FMath::Lerp(LowerTo, Ql.RotateVector(L0.GetSafeNormal()), Tw0).GetSafeNormal();
				HandTo = FMath::Lerp(HandTo, Qh.RotateVector(G0.GetSafeNormal()), Tw0).GetSafeNormal();
				PalmTo = FMath::Lerp(PalmTo, Qh.RotateVector(Pw), Tw0 * (1.0 - Now.Use[k]));
				Hinge = FMath::Lerp(Hinge, Qu.RotateVector(H0), Tw0);
				// Tulumun kalınlığı: ayakta inen kol kalçaya girmesin diye biraz açılır.
				const double Clear = Tw0 * Now.Stand * FMath::Clamp(-UpperTo.Z * 1.6 - 0.6, 0.0, 1.0);
				UpperTo = (UpperTo + Side * 0.15 * Clear).GetSafeNormal(); LowerTo = (LowerTo + Side * 0.10 * Clear + Front * 0.06 * Clear).GetSafeNormal(); HandTo = (HandTo + Side * 0.05 * Clear + Front * 0.05 * Clear).GetSafeNormal();
			}
			if (Now.Use[k] > 0.02f)
			{
				const double Mix = Now.Use[k];
				const FVector Goal = World.InverseTransformPosition(RoomNow.TransformPosition(Now.Hand[k]));
				const FVector Ist = Goal - Where(Ua), Om = Nodes[Ua].Joint - Nodes[Cl].Joint;
				const double Far0 = FMath::Clamp((Ist.Size() - (A + B) * 0.72) / 16.0, 0.0, 1.0);
				const FQuat Ab = AboveOf(Cl);
				Own[Cl] = FQuat::Slerp(Own[Cl], Swing(Om, Ab.UnrotateVector(Ab.RotateVector(Om.GetSafeNormal()) + Ist.GetSafeNormal() * 0.55)), Mix * (0.25 + 0.60 * Far0));
				const FVector Sh = Where(Ua), Face = Where(Head) + Front * 9.0;
				FVector Reach = ((Goal - Sh).GetSafeNormal() * 0.75 + Front * 0.45).GetSafeNormal();
				// Ağza giden el yandan gelir, avuç yüze bakar.
				const double Mouthward = FMath::Clamp((24.0 - (Goal - Face).Size()) / 8.0, 0.0, 1.0);
				Reach = FMath::Lerp(Reach, (Side * -0.60 + Front * 0.35 + Up * 0.70).GetSafeNormal(), Mouthward).GetSafeNormal();
				PalmTo = FMath::Lerp(PalmTo, Side * -0.40 - Front * 0.90, Mouthward * Mix);
				const FVector To = Goal - Reach * (G0.Size() * 1.05) - Sh;
				const double Far = To.Size(), D = FMath::Clamp(Far, FMath::Abs(A - B) + 4.0, A + B - 1.2);
				const FVector Line = To.GetSafeNormal(), Pole = Side * 0.55 - Up * 0.85 - Front * 0.25, Out = (Pole - Line * FVector::DotProduct(Pole, Line)).GetSafeNormal();
				const double Ca = FMath::Clamp((A * A + D * D - B * B) / (2.0 * A * D), -1.0, 1.0);
				const FVector ElbowDir = Line * Ca + Out * FMath::Sqrt(1.0 - Ca * Ca);
				UpperTo = FMath::Lerp(UpperTo, ElbowDir, Mix).GetSafeNormal();
				LowerTo = FMath::Lerp(LowerTo, (Line * D - ElbowDir * A).GetSafeNormal(), Mix).GetSafeNormal();
				HandTo = FMath::Lerp(HandTo, Reach, Mix).GetSafeNormal();
				Missed[k] = static_cast<float>(FMath::Max(0.0, Far - D));
			}
			FVector H1 = FVector::CrossProduct(UpperTo, LowerTo);
			if (H1.Size() < 0.30) { H1 += Hinge * (0.30 - H1.Size()); }      // düz kolda eksen belirsizdir
			FQuat Inv = AboveOf(Ua).Inverse();
			Own[Ua] = Bring(U0, H0, Inv.RotateVector(UpperTo), Inv.RotateVector(H1));
			Spread(TEXT("upperarm"), L, Ua, U0, Twist(Swing(U0, Inv.RotateVector(UpperTo)).Inverse() * Own[Ua], U0), false);
			Inv = AboveOf(La).Inverse();
			Own[La] = Bring(L0, H0, Inv.RotateVector(LowerTo), Inv.RotateVector(H1));
			// Bilek en çok 50 derece kırılır; avuç istenen yöne bakar, dönüşü ön kol taşır (en çok 80 derece).
			const double Bent = FMath::Acos(FMath::Clamp(FVector::DotProduct(LowerTo, HandTo), -1.0, 1.0));
			if (Bent > 0.87) { HandTo = FMath::Lerp(LowerTo, HandTo, 0.87 / Bent).GetSafeNormal(); }
			FVector P0 = FVector::CrossProduct(Nodes[In].Joint - Nodes[Ha].Joint, Nodes[Pi].Joint - Nodes[Ha].Joint).GetSafeNormal();
			if (FVector::DotProduct(P0, -Side - Up) < 0.0) { P0 = -P0; }
			Inv = AboveOf(Ha).Inverse();
			FQuat Hq = Bring(G0, P0, Inv.RotateVector(HandTo), Inv.RotateVector(PalmTo));
			const double Tw = Twist(Hq, L0), Ok = FMath::Clamp(Tw, -1.40, 1.40);
			if (!FMath::IsNearlyEqual(Tw, Ok, 0.001)) { Hq = FQuat(L0.GetSafeNormal(), Ok - Tw) * Hq; }
			Own[Ha] = Hq;
			Spread(TEXT("lowerarm"), L, La, L0, Ok, true);
		}
		FVector Thigh = (Side * 0.16 + Front * (0.62 + W) - Up * 0.78).GetSafeNormal(), Calf = (Side * 0.02 - Front * (0.52 - W) - Up * 0.85).GetSafeNormal(), Foot = (Side * 0.06 + Front * 0.45 - Up * 0.89).GetSafeNormal();
		Thigh = FMath::Lerp(FMath::Lerp(Thigh, Side * 0.12 + Front * 0.99 + Up * 0.06, static_cast<double>(Now.Sit)), Side * (0.07 + W) + Front * 0.12 - Up * 0.99, static_cast<double>(Now.Long));
		Calf = FMath::Lerp(FMath::Lerp(Calf, Front * 0.16 - Up * 0.98, static_cast<double>(Now.Sit)), Front * (-0.12 + W) - Up * 0.99, static_cast<double>(Now.Long));
		Foot = FMath::Lerp(FMath::Lerp(Foot, Front * 0.94 - Up * 0.34, static_cast<double>(Now.Sit)), Front * 0.40 - Up * 0.91, static_cast<double>(Now.Long));
		const int32 Th = Bone(*N(TEXT("thigh"))), Ca2 = Bone(*N(TEXT("calf"))), Fo = Bone(*N(TEXT("foot"))), Ba = Bone(*N(TEXT("ball")));
		if (Now.Stand > 0.01f && Th >= 0 && Ca2 >= 0 && Fo >= 0 && Ba >= 0)
		{
			// Ayak yerde durur, diz öne bükülür: iki kemikli çözüm. Topuk kalkınca bilek parmak ucunun çevresinde yükselir.
			const FVector Flat = Nodes[Ba].Joint - Nodes[Fo].Joint, Toe = NodQ(Now.Heel[k]).RotateVector(Flat);
			const FVector Sole = World.InverseTransformPosition(RoomNow.TransformPosition(Now.Foot[k])), HipJ = Where(Th);
			// Eksi eğim topuk basışıdır: parmaklar havada, ayak topuğun çevresinde döner (yoksa topuk yere gömülür).
			const double AnkleCm = Nodes[Fo].Joint.Z + SoleCm;
			const FVector HeelP = FVector(-Flat.X, -Flat.Y, 0.0).GetSafeNormal() * 5.0 - FVector(0, 0, AnkleCm);
			const FVector Shift = Now.Heel[k] < 0.f ? HeelP - NodQ(Now.Heel[k]).RotateVector(HeelP) : Flat - Toe;
			const FVector Goal = Sole + FVector(0, 0, AnkleCm) + Shift;
			const double A = (Nodes[Ca2].Joint - Nodes[Th].Joint).Size(), B = (Nodes[Fo].Joint - Nodes[Ca2].Joint).Size();
			const FVector To = Goal - HipJ, Line = To.GetSafeNormal();
			const double D = FMath::Clamp(To.Size(), FMath::Abs(A - B) + 3.0, A + B - 0.4);
			const FVector Pole = Front * 0.95 + Side * 0.10 + Up * 0.25, Out = (Pole - Line * FVector::DotProduct(Pole, Line)).GetSafeNormal();
			const double Co = FMath::Clamp((A * A + D * D - B * B) / (2.0 * A * D), -1.0, 1.0);
			const FVector Knee = Line * Co + Out * FMath::Sqrt(1.0 - Co * Co);
			const double Mix = Now.Stand;
			Thigh = FMath::Lerp(Thigh.GetSafeNormal(), Knee, Mix); Calf = FMath::Lerp(Calf.GetSafeNormal(), (Line * D - Knee * A).GetSafeNormal(), Mix); Foot = FMath::Lerp(Foot.GetSafeNormal(), Toe.GetSafeNormal(), Mix);
		}
		if (Th >= 0 && Ca2 >= 0 && Fo >= 0 && Ba >= 0)
		{
			// Diz yana dönmez: katlanma ekseni gövdenin sol-sağ çizgisidir.
			const FVector T0 = Nodes[Ca2].Joint - Nodes[Th].Joint, T1 = Thigh.GetSafeNormal(), Knee1 = Left - T1 * FVector::DotProduct(Left, T1);
			const FVector C0 = Nodes[Fo].Joint - Nodes[Ca2].Joint, F0 = Nodes[Ba].Joint - Nodes[Fo].Joint;
			FQuat Inv = AboveOf(Th).Inverse();
			Own[Th] = Bring(T0, Left, Inv.RotateVector(T1), Inv.RotateVector(Knee1));
			Spread(TEXT("thigh"), L, Th, T0, Twist(Swing(T0, Inv.RotateVector(T1)).Inverse() * Own[Th], T0), false);
			Inv = AboveOf(Ca2).Inverse();
			Own[Ca2] = Bring(C0, Left, Inv.RotateVector(Calf), Inv.RotateVector(Knee1));
			Inv = AboveOf(Fo).Inverse();
			Own[Fo] = Bring(F0, Left, Inv.RotateVector(Foot), Inv.RotateVector(Knee1));
		}
		// Parmaklar avuca doğru kapanır.
		if (Ha >= 0 && In >= 0 && Pi >= 0)
		{
			FVector Pn = FVector::CrossProduct(Nodes[In].Joint - Nodes[Ha].Joint, Nodes[Pi].Joint - Nodes[Ha].Joint).GetSafeNormal();
			if (FVector::DotProduct(Pn, -Side - Up) < 0.0) { Pn = -Pn; }
			PalmN[k] = Pn;
			int32 Fi = 0;
			for (const TCHAR* F : { TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky"), TEXT("thumb") })
			{
				for (int32 j = 1; j < 4; ++j)
				{
					const int32 I = Bone(*N(*FString::Printf(TEXT("%s_%02d"), F, j)));
					const int32 Next = j < 3 ? Bone(*N(*FString::Printf(TEXT("%s_%02d"), F, j + 1))) : Bone(*N(*FString::Printf(TEXT("%s_%02d"), F, 2)));
					if (I < 0 || Next < 0) { continue; }
					const FVector Along = (j < 3 ? Nodes[Next].Joint - Nodes[I].Joint : Nodes[I].Joint - Nodes[Next].Joint).GetSafeNormal();
					const double Deg = FMath::Max(0.26, static_cast<double>(Now.Curl[k])) * (Fi == 4 ? 26.0 : (j == 1 ? 52.0 : j == 2 ? 70.0 : 42.0) * (1.0 + 0.12 * Fi)) * (1.0 + 0.08 * FMath::Sin(T * 0.7 + Fi * 1.3 + S)), R0 = FMath::DegreesToRadians(Deg);
					FVector Close = Pn;
					if (Fi == 4 && Mi >= 0) { Close = (Nodes[Mi].Joint - Nodes[Bone(*N(TEXT("thumb_01")))].Joint).GetSafeNormal() * 0.6 + Pn * 0.8; Close = (Close - Along * FVector::DotProduct(Close, Along)).GetSafeNormal(); }
					Own[I] = Swing(Along, Along * FMath::Cos(R0) + Close * FMath::Sin(R0));
					Blend(I, Tw0 * (1.0 - Now.Use[k]));
				}
				++Fi;
			}
		}
	}
	const double Lid = Shut * 27.0 + FMath::Clamp(EyeAim.Y, -8.0, 14.0) * 0.55;
	for (const TCHAR* E : { TEXT("L"), TEXT("R") })
	{
		Turn(*(FString(TEXT("Goz_")) + E), TurnQ(EyeAim.X) * NodQ(EyeAim.Y));
		Turn(*(FString(TEXT("UstKapak_")) + E), NodQ(Lid));
		Turn(*(FString(TEXT("AltKapak_")) + E), NodQ(-Shut * 3.5));
	}
	Turn(TEXT("Cene"), NodQ(Lips.X * 11.0));
	auto Slide = [&](const TCHAR* Name) { return Bone(Name); };
	TMap<int32, FVector> Move;
	for (const double S : { 1.0, -1.0 })
	{
		const TCHAR* E = S > 0.0 ? TEXT("_L") : TEXT("_R");
		if (const int32 I = Slide(*(FString(TEXT("Dudak")) + E)); I >= 0) { Move.Add(I, Left * S * (Lips.Y * 0.35 - Lips.X * 0.12) - Up * Lips.X * 0.38 + Up * Lips.Y * 0.10 + (Left * S * 0.20 + Up * 0.26) * Now.Smile); }
		if (const int32 I = Slide(*(FString(TEXT("Kas")) + E)); I >= 0) { Move.Add(I, Up * (Talk * 0.16 * FMath::Max(0.0, Wave(T * 1.1, Seed)) + Lips.X * 0.06 - Shut * 0.05 + Now.Brow * 0.20)); }
		if (const int32 I = Slide(*(FString(TEXT("Yanak")) + E)); I >= 0) { Move.Add(I, Up * (Lips.Y * 0.10 + Shut * 0.03 + Now.Smile * 0.14)); }
	}
	TArray<FTransform> Posed;
	Posed.SetNum(Nodes.Num());
	for (int32 i = 0; i < Nodes.Num(); ++i)
	{
		const FNode& N = Nodes[i];
		const FVector* Shift = Move.Find(i);
		const FTransform Mine(Own[i], N.Joint - Own[i].RotateVector(N.Joint) + (Shift ? *Shift : FVector::ZeroVector));
		Acc[i] = N.Parent >= 0 ? Mine * Acc[N.Parent] : Mine;
		Posed[i] = N.Ref * Acc[i];
	}
	for (int32 k = 0; k < 2; ++k)
	{
		const int32 Ha = Bone(k == 0 ? TEXT("hand_l") : TEXT("hand_r")), Mi = Bone(k == 0 ? TEXT("middle_01_l") : TEXT("middle_01_r"));
		if (Ha >= 0 && Mi >= 0) { PalmAt[k] = World.TransformPosition(FMath::Lerp(Posed[Ha].GetLocation(), Posed[Mi].GetLocation(), 0.85) + Acc[Ha].TransformVectorNoScale(PalmN[k]) * 3.6); }
	}
	if (Body->BoneSpaceTransforms.Num() != Nodes.Num()) { return; }
	for (int32 i = 0; i < Nodes.Num(); ++i) { Body->BoneSpaceTransforms[i] = Nodes[i].Parent >= 0 ? Posed[i].GetRelativeTransform(Posed[Nodes[i].Parent]) : Posed[i]; }
	Body->RefreshBoneTransforms();
	Body->MarkRenderDynamicDataDirty();
}

void AA9CrewBody::SetPower(float Power) { for (UMaterialInstanceDynamic* D : Skins) { D->SetScalarParameterValue(TEXT("Guc"), Power); } }

void AA9CrewBody::Ground(const FTransform& Room, const FVector& Feet, float FacingYaw)
{
	if (!Under)
	{
		UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
		UMaterialInterface* Soft = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_TN_Temas.M_TN_Temas"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Plane || !Soft) { return; }
		Under = NewObject<UStaticMeshComponent>(this);
		Under->SetMobility(EComponentMobility::Movable); Under->SetStaticMesh(Plane); Under->SetMaterial(0, Soft);
		Under->SetCollisionEnabled(ECollisionEnabled::NoCollision); Under->SetCastShadow(false); Under->SetUsingAbsoluteLocation(true); Under->SetUsingAbsoluteRotation(true); Under->SetUsingAbsoluteScale(true);
		Under->SetupAttachment(GetRootComponent()); Under->RegisterComponent();
	}
	Under->SetWorldTransform(FTransform(FRotator(0.0, FacingYaw, 0.0), Feet + FRotator(0.0, FacingYaw, 0.0).RotateVector(FVector(6.0, 0.0, 0.9)), FVector(0.62, 0.84, 1.0)) * Room);
}

double AA9CrewBody::HipUp() const { const int32* I = Index.Find(TEXT("pelvis")); return (I ? Nodes[*I].Joint.Z : 92.0) + SoleCm; }

FString AA9CrewBody::Report() const
{
	return FString::Printf(TEXT("beden %02d yer %s bas %.0f %.0f goz %.0f %.0f soz %.2f agiz %.2f %.2f"), Person, *GetActorLocation().ToCompactString(), HeadAim.X, HeadAim.Y, EyeAim.X, EyeAim.Y, Talk, Lips.X, Lips.Y);
}
