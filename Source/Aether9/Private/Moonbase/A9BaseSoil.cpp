// A9BaseSoil.cpp
// Ay üssünün toprağı: duvara yaslanan setler, kazı tepeleri, saçılmış kaya ve malzeme.
// Dayanak: regolit örtü ışınıma ve küçük göktaşına karşı NASA'nın incelediği korumadır; gevşek regolitin yatma açısı 30-37 derece ölçüldü
// (Apollo toprak örnekleri), burada 33. Set, duvarın gerçek dış yüzünden (A9BaseWalls.inl) başlar ve arazinin ölçülen yüksekliğine iner.

#include "Moonbase/A9BaseSite.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Living/A9LivingMoon.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "Moonbase/A9BaseSim.h"
#include "PhysicsEngine/BodySetup.h"
#include "StaticMeshAttributes.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Soil, Log, All);

#include "A9BaseWalls.inl"

namespace
{
	constexpr double Repose = 0.65;          // tan 33
	constexpr int32 WallRows = 14;
	constexpr double WallStep = 40.0;
	const TCHAR* const LooseMesh[] = {
		TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Kaya_1"), TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Kaya_2"), TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Kaya_3"), TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_Kaya_4"),
		TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Torba"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Boru"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Makara"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Tup"),
		TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Varil"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Kirik"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Sandik"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Ortu"),
		TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Kurek"), TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Ds_Levha") };
	constexpr int32 Stones = 4, Goods = UE_ARRAY_COUNT(LooseMesh) - Stones;

	/** Duvarın dış yüzü, motor yerelinde açı (radyan) ve yükseklik (cm). 0 = açıklık. Model +Y'si motorda -Y'dir. */
	double WallAt(int32 I, double Angle, double Z)
	{
		const double A = FMath::Frac(-Angle / UE_DOUBLE_TWO_PI + 2.0) * 96.0, K = FMath::Clamp(Z / WallStep, 0.0, WallRows - 1.001);
		const int32 A0 = FMath::FloorToInt32(A) % 96, A1 = (A0 + 1) % 96, K0 = FMath::FloorToInt32(K);
		const double Fa = A - FMath::FloorToDouble(A), Fk = K - K0;
		auto R = [&](int32 a, int32 k) { return static_cast<double>(BaseWalls[I][a][k]); };
		if (R(A0, K0) < 1.0 || R(A1, K0) < 1.0) { return 0.0; }
		auto Up = [&](int32 a) { return FMath::Lerp(R(a, K0), R(a, K0 + 1) < 1.0 ? R(a, K0) : R(a, K0 + 1), Fk); };
		return FMath::Lerp(Up(A0), Up(A1), Fa);
	}
	double WallTop(int32 I, double Angle)
	{
		const int32 A = FMath::RoundToInt32(FMath::Frac(-Angle / UE_DOUBLE_TWO_PI + 2.0) * 96.0) % 96;
		int32 K = 0;
		while (K < WallRows && BaseWalls[I][A][K] > 0) { ++K; }
		return K * WallStep;
	}
	/** A > B verilirse ters eğri: FMath::SmoothStep ters aralıkta hep 0 döner. */
	double Soft(double A, double B, double X) { return A <= B ? FMath::SmoothStep(A, B, X) : 1.0 - FMath::SmoothStep(B, A, X); }
	/** Kürekle ve buldozerle atılmış toprağın kabarığı: iri topak, akma dili, ince döküntü. -1..1 dolayı. */
	double Lumps(const FVector& W, double Seed)
	{
		const FVector Q = W * 0.01 + FVector(Seed * 13.7, Seed * 7.1, Seed * 3.3);
		const double Big = FMath::PerlinNoise3D(Q * 0.33), Mid = FMath::PerlinNoise3D(Q * 0.95 + FVector(9.0)), Small = FMath::PerlinNoise3D(Q * 2.7 + FVector(21.0));
		const double Ridge = 1.0 - 2.0 * FMath::Abs(FMath::PerlinNoise3D(Q * 0.62 + FVector(33.0)));
		return Big * 0.9 + Ridge * 0.28 + Mid * 0.42 + Small * 0.16;
	}
}

bool AA9BaseSite::BareGround(const FVector& At, FVector& P) const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Soil), true, this);
	for (TActorIterator<APawn> It(GetWorld()); It; ++It) { Q.AddIgnoredActor(*It); }
	FHitResult H;
	if (!GetWorld()->LineTraceSingleByChannel(H, FVector(At.X, At.Y, Centre.Z + 30000.0), FVector(At.X, At.Y, Centre.Z - 60000.0), ECC_Visibility, Q)) { return false; }
	P = H.ImpactPoint;
	return true;
}

/** Kapı yolu, servis paneli, komşu duvar, güneş dizisi ve iniş aracına kalan boş yer, cm (0 ve altı: dolu). */
double AA9BaseSite::Clearance(const FVector& W, int32 Own) const
{
	double Best = 5000.0;
	for (int32 k = 0; k < A9Base::N; ++k)
	{
		const FA9BaseBuilding& B = Rec().Buildings[k];
		if (!B.State) { continue; }
		const FVector O = Place(k).InverseTransformPosition(W);
		const double Reach = A9Base::Buildings()[k].RadiusM * 100.0;
		if (k == static_cast<int32>(EA9Building::Landing)) { Best = FMath::Min(Best, O.Size2D() - Reach - 200.0); if (O.X > 0.0) { Best = FMath::Min(Best, FMath::Max(O.Size2D() - Reach - 1200.0, FMath::Abs(O.Y) - 350.0)); } continue; }
		const bool bWide = k == static_cast<int32>(EA9Building::Garage) || k == static_cast<int32>(EA9Building::Storage);
		if (O.X > 0.0 && O.X < Reach + 900.0) { Best = FMath::Min(Best, FMath::Abs(O.Y) - (bWide ? 470.0 : 165.0)); }
		Best = FMath::Min(Best, FVector::Dist2D(O, Service(k)) - 150.0);
		if (k != Own) { const double A = FMath::Atan2(O.Y, O.X), R = FMath::Max(WallAt(k, A, 0.0), 250.0); Best = FMath::Min(Best, O.Size2D() - R - 60.0); }
	}
	for (const TObjectPtr<UStaticMeshComponent>& A : Arrays) { if (A) { Best = FMath::Min(Best, FVector::Dist2D(W, A->GetComponentLocation()) - 230.0); } }
	return FMath::Min(Best, FVector::Dist2D(W, Lander) - 620.0);
}

void AA9BaseSite::SetSoil(const TArray<FVector3f>& V, int32 Around, int32 Out, const FVector& Origin)
{
	// Kapalı halka ağ: Around yön, Out halka. Düğümler ortak, normal komşu üçgenlerden.
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Moonbase/Materials/M_MB_Set.M_MB_Set"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	auto At = [&](int32 a, int32 r) { return ((a % Around) + Around) % Around * Out + r; };
	TArray<FVector3f> N;
	N.SetNumZeroed(V.Num());
	TArray<FIntVector> Tris;
	Tris.Reserve(Around * Out * 2);
	for (int32 a = 0; a < Around; ++a)
	{
		for (int32 r = 0; r < Out - 1; ++r)
		{
			const int32 A = At(a, r), B = At(a + 1, r), C = At(a + 1, r + 1), D = At(a, r + 1);
			Tris.Emplace(A, B, C); Tris.Emplace(A, C, D);
		}
	}
	// Yüz yukarı baksın: ilk geniş üçgenin yönüne göre sıra çevrilir.
	double Up = 0.0;
	for (const FIntVector& T : Tris) { Up += FVector3f::CrossProduct(V[T.Z] - V[T.X], V[T.Y] - V[T.X]).Z; }
	for (FIntVector& T : Tris)
	{
		if (Up < 0.0) { Swap(T.Y, T.Z); }
		const FVector3f F = FVector3f::CrossProduct(V[T.Z] - V[T.X], V[T.Y] - V[T.X]);
		N[T.X] += F; N[T.Y] += F; N[T.Z] += F;
	}
	FMeshDescription D;
	FStaticMeshAttributes S(D);
	S.Register();
	TVertexAttributesRef<FVector3f> Pos = S.GetVertexPositions();
	TVertexInstanceAttributesRef<FVector3f> Nor = S.GetVertexInstanceNormals(), Tan = S.GetVertexInstanceTangents();
	TVertexInstanceAttributesRef<float> Sign = S.GetVertexInstanceBinormalSigns();
	TVertexInstanceAttributesRef<FVector2f> Uv = S.GetVertexInstanceUVs();
	Uv.SetNumChannels(1);
	const FPolygonGroupID G = D.CreatePolygonGroup();
	S.GetPolygonGroupMaterialSlotNames()[G] = TEXT("Soil");
	TArray<FVertexInstanceID> Ids;
	Ids.Reserve(V.Num());
	for (int32 i = 0; i < V.Num(); ++i)
	{
		const FVertexID Vi = D.CreateVertex();
		Pos[Vi] = V[i];
		const FVertexInstanceID K = D.CreateVertexInstance(Vi);
		const FVector3f Nn = N[i].GetSafeNormal(UE_SMALL_NUMBER, FVector3f::UpVector);
		Nor[K] = Nn; Tan[K] = FVector3f::CrossProduct(FVector3f::YAxisVector, Nn).GetSafeNormal(UE_SMALL_NUMBER, FVector3f::XAxisVector); Sign[K] = 1.f;
		Uv.Set(K, 0, FVector2f(V[i].X, V[i].Y) * 0.01f);
		Ids.Add(K);
	}
	for (const FIntVector& T : Tris) { if (T.X != T.Y && T.Y != T.Z && T.X != T.Z) { D.CreateTriangle(G, { Ids[T.X], Ids[T.Y], Ids[T.Z] }); } }
	UStaticMesh* M = NewObject<UStaticMesh>(this, NAME_None, RF_Transient);
	M->GetStaticMaterials().Add(FStaticMaterial(Mat, TEXT("Soil")));
	M->bAllowCPUAccess = true;
	UStaticMesh::FBuildMeshDescriptionsParams Bp;
	Bp.bFastBuild = true;
	Bp.bAllowCpuAccess = true;
	Bp.bBuildSimpleCollision = false;
	TArray<const FMeshDescription*> List = { &D };
	M->BuildFromMeshDescriptions(List, Bp);
	// Doku akışı bu veriyi ister; yoksa paketli oyunda yarım saniyelik bir takılma olur.
	for (FStaticMaterial& X : M->GetStaticMaterials()) { X.UVChannelData = FMeshUVChannelInfo(1.f); }
	if (!M->GetBodySetup()) { M->CreateBodySetup(); }
	if (UBodySetup* Bs = M->GetBodySetup()) { Bs->CollisionTraceFlag = CTF_UseComplexAsSimple; Bs->InvalidatePhysicsData(); Bs->CreatePhysicsMeshes(); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Root);
	// Zemin ışını toprağı da görür: yürüyen setin üstüne çıkar, içinden geçmez.
	C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	C->SetCollisionObjectType(ECC_WorldDynamic);
	C->SetCollisionResponseToAllChannels(ECR_Ignore);
	C->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	C->SetLightingChannels(true, true, false);
	C->SetCastShadow(true);
	C->RegisterComponent();
	C->SetWorldLocationAndRotation(Origin, FQuat::Identity);
	Banks.Add(C);
}

void AA9BaseSite::Drop(int32 Kind, const FVector& W, double Yaw, double Size, double Sink)
{
	if (Scatter.Num() == 0)
	{
		for (const TCHAR* Path : LooseMesh)
		{
			const FString Name = FPaths::GetBaseFilename(Path);
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Path) + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!M) { UE_LOG(LogA9Soil, Error, TEXT("[A9] EKSIK VARLIK: %s"), Path); }
			UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
			C->SetMobility(EComponentMobility::Movable);
			C->SetStaticMesh(M);
			C->SetupAttachment(Root);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetLightingChannels(true, true, false);
			C->SetCastShadow(true);
			C->RegisterComponent();
			Scatter.Add(C);
		}
	}
	FVector P, N;
	if (!Ground(W, P, N)) { return; }   // set ve tepe üstüne de oturur
	const FQuat Slope = FQuat::Slerp(FQuat::Identity, FQuat::FindBetweenNormals(FVector::UpVector, N), 0.85);
	Scatter[Kind]->AddInstance(FTransform(Slope * FRotator(0.0, Yaw, 0.0).Quaternion(), P - FVector(0, 0, Sink), FVector(Size)), true);
}

void AA9BaseSite::BankSoil(int32 I)
{
	if (Banked & (1 << I)) { return; }
	Banked |= 1 << I;
	if (I == static_cast<int32>(EA9Building::Landing)) { return; }
	const double T0 = FPlatformTime::Seconds();
	const FTransform T = Place(I);
	FRandomStream Rng(7000 + I * 131);
	const double Seed = I * 1.37 + 0.6;
	constexpr int32 Around = 176, Out = 26;

	// Set yüksekliği: duvarın yarısı ile dörtte üçü arası, dalgalı; engele yaklaşınca yumuşakça iner.
	TArray<double> Tall, Smooth;
	Tall.SetNumZeroed(Around); Smooth.SetNumZeroed(Around);
	for (int32 a = 0; a < Around; ++a)
	{
		const double A = UE_DOUBLE_TWO_PI * a / Around, Rim = WallAt(I, A, 0.0);
		if (Rim < 1.0) { continue; }
		const FVector Dir(FMath::Cos(A), FMath::Sin(A), 0.0);
		const double Wave = 0.5 + 0.5 * FMath::PerlinNoise3D(FVector(Dir.X * 1.6, Dir.Y * 1.6, Seed)) + 0.35 * FMath::PerlinNoise3D(FVector(Dir.X * 4.1, Dir.Y * 4.1, Seed + 5.0));
		const double Room = FMath::Min(Clearance(T.TransformPosition(Dir * (Rim + 60.0)), I), Clearance(T.TransformPosition(Dir * (Rim + 260.0)), I) + 60.0);
		Tall[a] = WallTop(I, A) * FMath::Lerp(0.48, 0.86, FMath::Clamp(Wave, 0.0, 1.0)) * Soft(0.0, 330.0, Room);
	}
	for (int32 Pass = 0; Pass < 2; ++Pass)
	{
		for (int32 a = 0; a < Around; ++a) { double S = 0.0; for (int32 d = -2; d <= 2; ++d) { S += Tall[(a + d + Around) % Around]; } Smooth[a] = S / 5.0; }
		for (int32 a = 0; a < Around; ++a) { Tall[a] = FMath::Min(Smooth[a], Tall[a] + 25.0); }
	}
	TArray<FVector3f> V;
	V.SetNumUninitialized(Around * Out);
	double Highest = 0.0;
	for (int32 a = 0; a < Around; ++a)
	{
		const double A = UE_DOUBLE_TWO_PI * a / Around;
		const FVector Dir(FMath::Cos(A), FMath::Sin(A), 0.0);
		double Ht = Tall[a];
		double Rim = WallAt(I, A, Ht);
		if (Rim < 1.0) { Ht = 0.0; Rim = FMath::Max(WallAt(I, A, 0.0), 260.0); }
		Highest = FMath::Max(Highest, Ht);
		const double Foot = FMath::Max(WallAt(I, A, 0.0), Rim);
		// Etek: yatma açısıyla iner, dibe doğru yayvanlaşır.
		const double Len = Ht / Repose * 1.22 + (Foot - Rim) + 40.0;
		for (int32 r = 0; r < Out; ++r)
		{
			const double U = static_cast<double>(r) / (Out - 1), R = Rim - 16.0 + Len * U;
			const FVector W = T.TransformPosition(Dir * R);
			FVector P(W.X, W.Y, T.GetLocation().Z);
			BareGround(W, P);
			const double Fall = FMath::Pow(FMath::Max(0.0, 1.0 - U), 1.22);
			double H = Ht * Fall;
			H += Lumps(FVector(W.X, W.Y, H), Seed) * FMath::Min(34.0, H * 0.32) * Soft(0.0, 0.12, U);
			H += Lumps(FVector(W.X, W.Y, 0.0) * 3.1, Seed + 2.0) * 5.0 * Soft(4.0, 40.0, H);
			const double Edge = Soft(0.0, 14.0, H);
			V[a * Out + r] = FVector3f(FVector(P.X, P.Y, P.Z + FMath::Max(H, 0.0) - 16.0 * (1.0 - Edge)) - T.GetLocation());
		}
	}
	SetSoil(V, Around, Out, T.GetLocation());

	// Etekte yuvarlanmış kayalar: çok küçük, az iri. Duvardan uzaklaştıkça seyrelir.
	int32 Rocks = 0, Things = 0;
	for (int32 k = 0; k < 90; ++k)
	{
		const double A = Rng.FRandRange(0.0, UE_DOUBLE_TWO_PI), Rim = FMath::Max(WallAt(I, A, 0.0), 260.0), Size = 0.10 + 1.15 * FMath::Pow(Rng.FRand(), 4.5);
		const FVector W = T.TransformPosition(FVector(FMath::Cos(A), FMath::Sin(A), 0.0) * (Rim + 90.0 + 900.0 * FMath::Pow(Rng.FRand(), 1.7)));
		if (Clearance(W, I) < 60.0 + Size * 60.0) { continue; }
		Drop(Rng.RandHelper(Stones), W, Rng.FRandRange(0.0, 360.0), Size, 15.0 * Size);
		++Rocks;
	}
	// Malzeme: kapı yanına ve setin önüne, ikili üçlü öbekler.
	TArray<FVector> Taken;
	for (int32 k = 0; k < 60 && Things < 9; ++k)
	{
		const double A = Rng.FRandRange(0.0, UE_DOUBLE_TWO_PI), Rim = FMath::Max(WallAt(I, A, 0.0), 260.0);
		const int32 Slot = FMath::RoundToInt32(A / UE_DOUBLE_TWO_PI * Around) % Around;
		const FVector W = T.TransformPosition(FVector(FMath::Cos(A), FMath::Sin(A), 0.0) * (Rim + 130.0 + Tall[Slot] / Repose * 1.15 + Rng.FRandRange(0.f, 260.f)));
		if (Clearance(W, I) < 90.0 || Taken.ContainsByPredicate([&W](const FVector& Q) { return FVector::Dist2D(Q, W) < 210.0; })) { continue; }
		Taken.Add(W);
		Drop(Stones + (Things + I * 3 + Rng.RandHelper(3)) % Goods, W, Rng.FRandRange(0.0, 360.0), 1.0, 4.0);
		++Things;
	}
	SetOut(I);
	if (Hills.Num() == 0) { RaiseHills(); }
	UE_LOG(LogA9Soil, Display, TEXT("[A9] Toprak %s: en yüksek %.1f m, %d kaya, %d malzeme, %.0f ms"), A9Base::Buildings()[I].Code, Highest * 0.01, Rocks, Things, (FPlatformTime::Seconds() - T0) * 1000.0);
}

/** Yapının dışındaki büyük eşya: yakıt binasının oksijen tankı ve ikmal ünitesi, güç binasının sigorta kutusu (sahibin tasarımı, Tools/a9_alet5_mesh.py). */
void AA9BaseSite::SetOut(int32 I)
{
	auto Put = [this](const TCHAR* Name, const FTransform& W)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Soil, Error, TEXT("[A9] EKSIK VARLIK: %s"), Name); return; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Root);
		C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		C->SetLightingChannels(true, true, false);
		C->RegisterComponent();
		C->SetWorldTransform(W);
		Weather(C, W.GetLocation().Z);
		Banks.Add(C);
	};
	const FTransform T = Place(I);
	if (I == static_cast<int32>(EA9Building::Power)) { Put(TEXT("SM_AL_Sigorta"), FTransform(FRotator(0.0, 180.0, 0.0), FVector(244.0, 150.0, 92.0)) * T); return; }
	if (I != static_cast<int32>(EA9Building::Isru)) { return; }
	// Tank: duvara en yakın boş ve düz yer; önü kapı yoluna bakar. Ünite iki metre yanında, hortumu tanka doğru.
	for (double Far = 780.0; Far < 1700.0; Far += 60.0)
	{
		for (int32 a = 0; a < 24; ++a)
		{
			const double A = ((a & 1) ? -1.0 : 1.0) * (45.0 + (a / 2) * 11.0);
			const FVector W = T.TransformPosition(FRotator(0.0, A, 0.0).Vector() * Far);
			FVector P, E[4];
			if (Clearance(W, I) < 330.0 || !BareGround(W, P)) { continue; }
			double Low = P.Z, High = P.Z;
			bool bOk = true;
			for (int32 q = 0; q < 4; ++q) { bOk &= BareGround(W + FRotator(0.0, q * 90.0 + 45.0, 0.0).Vector() * 170.0, E[q]); Low = FMath::Min(Low, E[q].Z); High = FMath::Max(High, E[q].Z); }
			if (!bOk || High - Low > 45.0) { continue; }
			const FVector Door = T.TransformPosition(FVector(700.0, 0.0, 0.0));
			const double Yaw = (Door - W).Rotation().Yaw + 180.0;
			Put(TEXT("SM_AL_Kure"), FTransform(FRotator(0.0, Yaw, 0.0), FVector(P.X, P.Y, Low - 3.0)));
			const FVector Side = FRotator(0.0, Yaw + 180.0, 0.0).RotateVector(FVector(250.0, 60.0, 0.0));
			FVector G;
			if (BareGround(W + Side, G)) { Put(TEXT("SM_AL_Ikmal"), FTransform(FRotator(0.0, Yaw, 0.0), G - FVector(0, 0, 3.0))); }
			UE_LOG(LogA9Soil, Display, TEXT("[A9] Oksijen tankı: ISRU'dan %.0f m, eğim %.0f cm"), Far * 0.01, High - Low);
			return;
		}
	}
	UE_LOG(LogA9Soil, Warning, TEXT("[A9] Oksijen tankına yer bulunamadı"));
}

void AA9BaseSite::RaiseHills()
{
	// Kazıcının yıllarca taşıdığı toprak: üssün kenarında iki üç başlı tepeler. Boş yer yoksa tepe de yoktur.
	const double T0 = FPlatformTime::Seconds();
	FRandomStream Rng(4242);
	constexpr int32 Around = 120, Out = 30;
	for (int32 Try = 0; Try < 260 && Hills.Num() < 9; ++Try)
	{
		const bool bGiant = Hills.Num() < 3 && Try < 90;                       // önce ufku kapatan üç büyük tepe, sonra yapıların arasına küçükler
		const double R = bGiant ? Rng.FRandRange(1500.0, 2300.0) : Rng.FRandRange(750.0, 1200.0);
		const FVector At = Centre + FRotator(0.0, Rng.FRandRange(0.0, 360.0), 0.0).Vector() * (bGiant ? Rng.FRandRange(4200.0, 6800.0) : Rng.FRandRange(1700.0, 5000.0));
		bool bFree = Clearance(At, -1) > R + 250.0;
		for (int32 q = 0; q < 8 && bFree; ++q) { bFree = Clearance(At + FRotator(0.0, q * 45.0, 0.0).Vector() * R, -1) > 200.0; }
		for (const TPair<FVector, double>& H : Hills) { bFree &= FVector::Dist2D(H.Key, At) > (H.Value + R) * 0.85; }
		// Yazıcının, kasaların ve kazıcının yolları (A9BaseSite: 200, 150, 165 ve 215 derece).
		for (const TPair<double, double>& W : { TPair<double, double>(150.0, 2100.0), TPair<double, double>(165.0, 1500.0), TPair<double, double>(200.0, 1500.0), TPair<double, double>(215.0, 3300.0), TPair<double, double>(215.0, 6200.0) }) { bFree &= FVector::Dist2D(At, Centre + FRotator(0.0, W.Key, 0.0).Vector() * W.Value) > R + 900.0; }
		FVector Base;
		if (!bFree || !BareGround(At, Base)) { continue; }
		const double Seed = 40.0 + Try * 0.83, Top = R * Repose * 0.86;
		// Baş tepeler: ortadaki en yüksek, yanındakiler sonradan dökülmüş.
		TArray<TPair<FVector2D, double>> Heads = { { FVector2D::ZeroVector, 1.0 } };
		for (int32 q = 0; q < 3; ++q) { const double A = Rng.FRandRange(0.0, UE_DOUBLE_TWO_PI); Heads.Emplace(FVector2D(FMath::Cos(A), FMath::Sin(A)) * R * Rng.FRandRange(0.28, 0.48), Rng.FRandRange(0.45, 0.80)); }
		TArray<FVector3f> V;
		V.SetNumUninitialized(Around * Out);
		for (int32 a = 0; a < Around; ++a)
		{
			const double A = UE_DOUBLE_TWO_PI * a / Around, Reach = R * (1.10 + 0.16 * FMath::PerlinNoise3D(FVector(FMath::Cos(A) * 1.7, FMath::Sin(A) * 1.7, Seed)));
			for (int32 r = 0; r < Out; ++r)
			{
				const double U = static_cast<double>(r) / (Out - 1);
				const FVector2D L = FVector2D(FMath::Cos(A), FMath::Sin(A)) * Reach * U;
				double H = 0.0;
				for (const TPair<FVector2D, double>& Q : Heads) { H = FMath::Max(H, Top * Q.Value - FMath::Max(0.0, FVector2D::Distance(L, Q.Key) - 45.0) * Repose); }
				H *= Soft(1.0, 0.72, U) * 0.35 + 0.65;
				const FVector W = At + FVector(L.X, L.Y, 0.0);
				H += Lumps(FVector(W.X, W.Y, H) * 0.8, Seed) * FMath::Min(62.0, H * 0.26);
				H += Lumps(FVector(W.X, W.Y, 0.0) * 2.9, Seed + 3.0) * 8.0 * Soft(5.0, 60.0, H);
				H *= Soft(1.0, 0.88, U);
				FVector P(W.X, W.Y, Base.Z);
				BareGround(W, P);
				V[a * Out + r] = FVector3f(FVector(P.X, P.Y, P.Z + FMath::Max(H, 0.0) - 18.0 * (1.0 - Soft(0.0, 16.0, H))) - Base);
			}
		}
		SetSoil(V, Around, Out, Base);
		Hills.Emplace(At, R);
		for (int32 k = 0; k < 34; ++k)
		{
			const FVector W = At + FRotator(0.0, Rng.FRandRange(0.0, 360.0), 0.0).Vector() * R * Rng.FRandRange(0.55, 1.5);
			const double Size = 0.14 + 1.9 * FMath::Pow(Rng.FRand(), 4.0);
			if (Clearance(W, -1) > 80.0) { Drop(Rng.RandHelper(Stones), W, Rng.FRandRange(0.0, 360.0), Size, 16.0 * Size); }
		}
	}
	UE_LOG(LogA9Soil, Display, TEXT("[A9] Kazı tepeleri: %d adet, %.0f ms"), Hills.Num(), (FPlatformTime::Seconds() - T0) * 1000.0);
	for (const TPair<FVector, double>& H : Hills) { const FVector D = H.Key - Centre; UE_LOG(LogA9Soil, Display, TEXT("[A9]   tepe: %.0f m, yön %.0f, yarıçap %.0f m"), D.Size2D() * 0.01, D.Rotation().Yaw, H.Value * 0.01); }
}
