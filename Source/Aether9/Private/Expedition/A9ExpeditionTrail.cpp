// A9ExpeditionTrail.cpp : orman yolu. Üssün güney kapısından Ulumay Lagünü'ne 4 km: 3 km çatlak asfalt, 1 km toprak. Bisikletle ya da yürüyerek.
// Yol bir eğridir; 24 m'lik parçalar ve orman kümeleri yalnız yolcunun çevresinde dizilir, geride kalan öne taşınır (4 GB kart). Model: Tools/a9_oy_orman.py.
// Eksen: tünel ekseni, metre, sağ elli. Orman, üssün öbür yerleriyle karışmasın diye X > 1000'de durur.

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9BikeSim.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Paths.h"
#include "Sound/SoundAttenuation.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Trail, Log, All);

namespace
{
	constexpr double TrailTileLen = 24.0, TrailGrid = 4.0, TrailPaved = 3000.0, TrailOpen = 3936.0, TrailShore = 4010.0, TrailWade = 90.0;     // m: parça, eğri adımı, asfaltın sonu, ormanın sonu, su kıyısı, girilen sığlık
	constexpr int32 TrailNodes = 1080;                              // 4320 m
	constexpr double TrailRaise = 0.60;                             // ormanın zemini, m
	constexpr int32 TrailBehind = 3, TrailAhead = 13;                    // parça
	constexpr double TrailDeep = 28.0;                              // m: yolun ortasından ormanın içine
	const FVector2D TrailGate(47.25, -71.4);                    // üssün güney kapısı
	struct FTrailNode { double X, Y, H; };

	const TArray<FTrailNode>& TrailCurve()
	{
		static const TArray<FTrailNode> Kept = []()
		{
			TArray<FTrailNode> C;
			C.Reserve(TrailNodes + 1);
			FTrailNode N{ 2000.0, 0.0, 0.0 };
			for (int32 i = 0; i <= TrailNodes; ++i)
			{
				const double S = i * TrailGrid, Calm = FMath::SmoothStep(20.0, 160.0, S) * (1.0 - FMath::SmoothStep(3820.0, 3940.0, S));
				N.H = -UE_DOUBLE_HALF_PI + Calm * (0.55 * FMath::Sin(S * 0.0103) + 0.30 * FMath::Sin(S * 0.0270 + 1.1) + 0.22 * FMath::Sin(S * 0.0056 + 2.0));
				C.Add(N);
				N.X += TrailGrid * FMath::Cos(N.H); N.Y += TrailGrid * FMath::Sin(N.H);
			}
			return C;
		}();
		return Kept;
	}
	void TrailPoint(double S, FVector2D& P, double& H)
	{
		const TArray<FTrailNode>& C = TrailCurve();
		const double U = FMath::Clamp(S / TrailGrid, 0.0, TrailNodes - 0.001);
		const int32 I = FMath::FloorToInt32(U);
		const double F = U - I;
		P = FVector2D(FMath::Lerp(C[I].X, C[I + 1].X, F), FMath::Lerp(C[I].Y, C[I + 1].Y, F));
		H = FMath::Lerp(C[I].H, C[I + 1].H, F);
		if (S < 0.0) { P += FVector2D(FMath::Cos(H), FMath::Sin(H)) * S; }
	}
	/** Noktanın yol boyundaki yeri ve ortasından uzaklığı (+ sol). Son bulunan yerden başlar; uzaksa baştan arar. */
	void TrailFind(double X, double Y, double& S, double& W)
	{
		static thread_local double Last = 0.0;
		FVector2D P; double H;
		const FVector2D Q(X, Y);
		TrailPoint(Last, P, H);
		if (FVector2D::DistSquared(P, Q) > 900.0)
		{
			double Best = MAX_dbl;
			for (int32 i = 0; i <= TrailNodes; i += 2) { const FTrailNode& N = TrailCurve()[i]; const double D = FMath::Square(N.X - X) + FMath::Square(N.Y - Y); if (D < Best) { Best = D; Last = i * TrailGrid; } }
		}
		for (int32 i = 0; i < 4; ++i)
		{
			TrailPoint(Last, P, H);
			const FVector2D T(FMath::Cos(H), FMath::Sin(H));
			const double D = FVector2D::DotProduct(Q - P, T);
			Last = FMath::Clamp(Last + D, -20.0, (TrailNodes - 1) * TrailGrid);
			if (FMath::Abs(D) < 0.002) { break; }
		}
		TrailPoint(Last, P, H);
		S = Last;
		W = (Q.Y - P.Y) * FMath::Cos(H) - (Q.X - P.X) * FMath::Sin(H);
	}
	double TrailProfile(const double (*T)[2], int32 N, double W)
	{
		if (W <= T[0][0]) { return T[0][1]; }
		for (int32 i = 1; i < N; ++i) { if (W < T[i][0]) { return FMath::Lerp(T[i - 1][1], T[i][1], (W - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); } }
		return T[N - 1][1];
	}
	// Enine kesitler, SM_OY_Asfalt ve SM_OY_Toprak ile aynı sayılar
	const double TrailTar[][2] = { { 0.0, 0.12 }, { 3.2, 0.07 }, { 4.5, 0.02 }, { 7.5, 0.0 } };
	const double TrailDirt[][2] = { { 0.0, 0.07 }, { 0.35, 0.07 }, { 0.65, -0.02 }, { 0.95, -0.02 }, { 1.35, 0.05 }, { 3.0, 0.06 }, { 7.5, 0.0 } };
	FVector TrailUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
#include "A9TrailTrees.inl"
	FString TrailAsset(const FString& Path) { return Path + TEXT(".") + FPaths::GetCleanFilename(Path); }
	/** K. parçanın sol (Side 1) ya da sağ yanındaki küme; LayTrail ile aynı seçim. */
	int32 TrailKit(int32 K, bool bLeft) { const uint32 Seed = GetTypeHash(K * 7919 + 13); return static_cast<int32>(bLeft ? Seed % 6 : (Seed / 6 + 1 + Seed % 6) % 6); }
	FTransform TrailPlace(double S, double W, double Up, double Turn = 0.0, double Size = 1.0)
	{
		FVector2D P; double H;
		TrailPoint(S, P, H);
		return FTransform(FRotator(0.0, -(FMath::RadiansToDegrees(H) + Turn), 0.0), TrailUe(FVector(P.X - W * FMath::Sin(H), P.Y + W * FMath::Cos(H), TrailRaise + Up)), FVector(Size));
	}
	const TCHAR* const TrailWood = TEXT("/Game/Aether9/EarthSide/Meshes/SM_OY_");
	const TCHAR* const TrailSnd = TEXT("/Game/Aether9/Expedition/Audio/SW_OY_");
}

namespace A9Base
{
	bool InTrail(double X, double Y) { return X > 1000.0; }
	double TrailUp(double X, double Y)
	{
		double S, W;
		TrailFind(X, Y, S, W);
		const double A = FMath::Abs(W);
		if (S > TrailOpen) { return TrailRaise - 0.9 * FMath::SmoothStep(TrailOpen, TrailShore + 60.0, S); }      // kumsal suya iner, su kıyıdan sonra da sığdır
		return TrailRaise + (S < TrailPaved ? TrailProfile(TrailTar, UE_ARRAY_COUNT(TrailTar), A) : TrailProfile(TrailDirt, UE_ARRAY_COUNT(TrailDirt), A));
	}
	int TrailKind(double X, double Y)
	{
		double S, W;
		TrailFind(X, Y, S, W);
		const double A = FMath::Abs(W);
		if (S > TrailOpen) { return A9Bike::Sand; }
		if (S < TrailPaved) { return A < 3.35 ? A9Bike::Asphalt : A < 4.5 ? A9Bike::Gravel : A9Bike::Grass; }
		return A < 0.38 ? A9Bike::Sand : A < 1.25 ? A9Bike::Gravel : A < 1.9 ? A9Bike::Sand : A9Bike::Grass;      // gevşek kum sırtı, tekerlek izi, gevşek kenar
	}
	bool TrailFree(double X, double Y, double Grow)
	{
		double S, W;
		TrailFind(X, Y, S, W);
		if (S < 0.6) { return false; }
		if (S > TrailOpen) { return S < TrailShore + TrailWade && FMath::Abs(W) < 60.0 - Grow; }
		if (FMath::Abs(W) > TrailDeep - Grow) { return false; }                                         // ötesi çalı duvarı
		if (FMath::Abs(W) < 6.6 - Grow) { return true; }
		// Ormanın içi: gövdeler çarpar (sahibin isteği, 27 Aralık: görünmez duvar yok). Aynı kümeler, LayTrail ile aynı diziliş.
		if (S < 24.0) { return false; }                                                                 // üssün kapısı: tel örgü
		const int32 K0 = FMath::FloorToInt32(S / TrailTileLen);
		const FVector2D Me(X, Y);
		for (int32 K = FMath::Max(K0 - 1, 0); K <= K0 + 1; ++K)
		{
			FVector2D P0, P1; double H0, H1;
			TrailPoint(K * TrailTileLen, P0, H0); TrailPoint((K + 1) * TrailTileLen, P1, H1);
			const FVector2D T = (P1 - P0).GetSafeNormal(), N(-T.Y, T.X);
			const bool bLeft = W > 0.0;
			for (const FVector& G : TrailTrunks[TrailKit(K, bLeft)]) { const FVector2D At = bLeft ? P0 + T * G.X + N * G.Y : P1 - T * G.X - N * G.Y; if (FVector2D::DistSquared(At, Me) < FMath::Square(G.Z + Grow)) { return false; } }
		}
		return true;
	}
	double TrailAlong(double X, double Y) { double S, W; TrailFind(X, Y, S, W); return S; }
}

void AA9ExpeditionController::BuildTrail()
{
	if (Trail.Num() || !Tunnel) { return; }
	auto Many = [&](const TCHAR* Name, bool bShadow)
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *TrailAsset(FString(TrailWood) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Trail, Error, TEXT("[A9] EKSIK VARLIK: %s%s"), TrailWood, Name); }
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Tunnel);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(bShadow);
		C->bReceivesDecals = false;
		C->RegisterComponent();
		Trail.Add(C);
	};
	// Sıra LayTrail ile aynıdır: 0 asfalt, 1 toprak, 2-7 kümeler, 8 direk, 9 tel, 10 çit, 11 km taşı
	for (const TCHAR* N : { TEXT("Asfalt"), TEXT("Toprak"), TEXT("Kume0"), TEXT("Kume1"), TEXT("Kume2"), TEXT("Kume3"), TEXT("Kume4"), TEXT("Kume5"), TEXT("Direk"), TEXT("Tel"), TEXT("Cit"), TEXT("Tas") }) { Many(N, false); }
	auto One = [&](const TCHAR* N, const FTransform& T) { TrailSigns.Add(AddMesh(FString(TrailWood) + N, Tunnel, T, false)); };
	One(TEXT("LevhaUs"), TrailPlace(5.0, 4.9, 0.0, 180.0));
	One(TEXT("Bariyer"), TrailPlace(2.2, 0.0, 0.0));
	One(TEXT("LevhaGol"), TrailPlace(790.0, -5.0, 0.0));
	One(TEXT("LevhaSon"), TrailPlace(TrailPaved - 60.0, -5.0, 0.0));
	One(TEXT("Kutu"), TrailPlace(1496.0, -5.4, 0.0, 180.0));
	for (const TCHAR* N : { TEXT("GolKum"), TEXT("GolSu"), TEXT("GolKiyi") }) { One(N, TrailPlace(TrailShore, 0.0, 0.0)); }
	const TCHAR* const Loops[] = { TEXT("Cam"), TEXT("Palm"), TEXT("Bocek"), TEXT("Gol") };
	for (const TCHAR* N : Loops) { TrailLoop.Add(AddLoop(*(FString(TrailSnd) + N))); }
	for (int32 i = 0; i < 5; ++i) { UStaticMeshComponent* C = AddMesh(FString::Printf(TEXT("%sSincap%d"), TrailWood, i), Tunnel, FTransform::Identity, false); C->SetVisibility(false); TrailSigns.Add(C); Squirrel[i] = C; }
	for (int32 i = 0; i < UE_ARRAY_COUNT(TrailPuff); ++i)
	{
		UStaticMeshComponent* C = AddMesh(FString(TrailWood) + TEXT("Duman"), Tunnel, FTransform::Identity, false);
		if (C) { C->SetVisibility(false); C->SetBoundsScale(400.f); C->SetCastShadow(false); }
		TrailSigns.Add(C); TrailDust.Add(C); TrailPuff[i] = FTrailPuff();
	}
	SquirrelAt = 70.0; SquirrelDo = 0;
	TrailTile = -1000;
	TrailBird = 3.f;
	UE_LOG(LogA9Trail, Display, TEXT("[A9] ORMAN kuruldu, %d kalem"), Trail.Num());
}

void AA9ExpeditionController::ClearTrail()
{
	for (UInstancedStaticMeshComponent* C : Trail) { if (C) { C->DestroyComponent(); } }
	Trail.Reset();
	for (UStaticMeshComponent* C : TrailSigns) { if (C) { C->DestroyComponent(); } }
	TrailSigns.Reset();
	TrailDust.Reset();
	for (TObjectPtr<UStaticMeshComponent>& C : Squirrel) { C = nullptr; }
	for (UAudioComponent* L : TrailLoop) { if (L) { L->Stop(); L->DestroyComponent(); } }
	TrailLoop.Reset();
}

/** Yolcunun parçası değişince pencereyi yeniden dizer: 16 parça, iki yanda birer küme. */
void AA9ExpeditionController::LayTrail(double S)
{
	const int32 Now = FMath::FloorToInt32(S / TrailTileLen);
	if (Now == TrailTile || Trail.Num() < 12) { return; }
	TrailTile = Now;
	TArray<FTransform> At[12];
	const int32 First = FMath::Max(Now - TrailBehind, -2), Last = FMath::Min(Now + TrailAhead, FMath::FloorToInt32(TrailOpen / TrailTileLen) - 1);
	for (int32 K = First; K <= Last; ++K)
	{
		const double A = K * TrailTileLen;
		// Parça düzdür: iki ucu eğrinin üstünde durur.
		FVector2D P0, P1; double H0, H1;
		TrailPoint(A, P0, H0); TrailPoint(A + TrailTileLen, P1, H1);
		const double Way = FMath::RadiansToDegrees(FMath::Atan2(P1.Y - P0.Y, P1.X - P0.X));
		const FTransform L(FRotator(0.0, -Way, 0.0), TrailUe(FVector(P0.X, P0.Y, TrailRaise)));
		const FTransform R(FRotator(0.0, -(Way + 180.0), 0.0), TrailUe(FVector(P1.X, P1.Y, TrailRaise)));
		At[A + 1.0 < TrailPaved ? 0 : 1].Add(L);
		At[2 + TrailKit(K, true)].Add(L);
		At[2 + TrailKit(K, false)].Add(R);
		if (A < TrailPaved && (K & 1) == 0)
		{
			FVector2D Q0, Q1; double J;
			TrailPoint(A + 2.0, Q0, J); const FVector2D N0(-FMath::Sin(J), FMath::Cos(J)); Q0 += N0 * 6.9;
			TrailPoint(A + 50.0, Q1, J); const FVector2D N1(-FMath::Sin(J), FMath::Cos(J)); Q1 += N1 * 6.9;
			const double Line = FMath::RadiansToDegrees(FMath::Atan2(Q1.Y - Q0.Y, Q1.X - Q0.X));
			At[8].Add(FTransform(FRotator(0.0, -Line, 0.0), TrailUe(FVector(Q0.X, Q0.Y, TrailRaise))));
			if (A + 48.0 < TrailPaved) { At[9].Add(FTransform(FRotator(0.0, -Line, 0.0), TrailUe(FVector(Q0.X, Q0.Y, TrailRaise)), FVector((Q1 - Q0).Size() / 48.0, 1.0, 1.0))); }
		}
		if ((K >= 0 && K < 20) || (K > 52 && K < 71)) { FTransform F = R; F.AddToTranslation(R.GetRotation().RotateVector(FVector(0.0, -740.0, 0.0))); At[10].Add(F); }
		if (K > 0 && K % 67 == 0) { At[11].Add(TrailPlace(A, -4.8, 0.0, 180.0)); }                       // 1608 m = 1 mil
	}
	for (int32 i = 0; i < 12; ++i)
	{
		if (!Trail[i]) { continue; }
		Trail[i]->ClearInstances();
		if (At[i].Num()) { Trail[i]->AddInstances(At[i], false); }
	}
}

/** Üsten ormana, ormandan üsse. Aradaki kararmada kurulur ve silinir. */
void AA9ExpeditionController::PassTrail(bool bOut)
{
	if (bOut) { BuildTrail(); }
	FVector2D P; double H;
	TrailPoint(9.0, P, H);
	const FVector At = bOut ? FVector(P.X, P.Y, 0.0) : FVector(TrailGate.X, TrailGate.Y + 4.5, 0.0);
	const double Way = bOut ? H : UE_DOUBLE_HALF_PI;
	if (bBike)
	{
		BikeNow.X = At.X; BikeNow.Y = At.Y; BikeNow.Yaw = Way; BikeNow.Lean = BikeNow.Steer = BikeNow.LeanRate = BikeNow.SteerRate = 0.0; BikeNow.bReady = false;
		PoseBike(0.f);
	}
	else
	{
		PutWalker(At);
		WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - FMath::RadiansToDegrees(Way)));
		WalkPitch = 0.f;
		WalkSpeed = FVector::ZeroVector;
	}
	if (!bOut) { ClearTrail(); } else { LayTrail(9.0); }
	UE_LOG(LogA9Trail, Display, TEXT("[A9] ORMAN %s, bisiklet %d"), bOut ? TEXT("giris") : TEXT("cikis"), bBike ? 1 : 0);
}

void AA9ExpeditionController::TickTrail(float Dt)
{
	const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	if (TrailMove > 0.f)
	{
		TrailMove -= Dt;
		if (TrailMove <= 0.f) { TrailMove = 0.f; PassTrail(bTrailOut); Fade(1.f, 0.f, 1.6f); }
		return;
	}
	if (bDriving || bCrane) { return; }
	const bool bIn = A9Base::InTrail(Me.X, Me.Y);
	if (!bIn)
	{
		if (Trail.Num()) { ClearTrail(); }
		if (FMath::Abs(Me.X - TrailGate.X) < 3.4 && Me.Y < TrailGate.Y && Me.Y > TrailGate.Y - 4.0) { bTrailOut = true; TrailMove = 0.75f; Fade(0.f, 1.f, 0.6f); }
		return;
	}
	if (!Trail.Num()) { BuildTrail(); }
	double S, W;
	TrailFind(Me.X, Me.Y, S, W);
	LayTrail(S);
	if (S < 3.2) { bTrailOut = false; TrailMove = 0.75f; Fade(0.f, 1.f, 0.6f); return; }
	// Rüzgâr dalga dalga gelir: çam uğuldar, palmiye hışırdar, lagün açıldıkça su duyulur.
	const float Gust = 0.55f + 0.45f * FMath::PerlinNoise1D(Clock * 0.13f) + 0.20f * FMath::PerlinNoise1D(Clock * 0.41f + 7.f);
	const float Lake = static_cast<float>(FMath::SmoothStep(TrailOpen - 420.0, TrailShore, S)), Pine = 1.f - 0.8f * Lake;
	const float V = bBike ? static_cast<float>(BikeNow.V) : 0.f;
	const float Vol[] = { 0.34f * Gust * Pine, 0.22f * Gust * Gust * (0.4f + 0.6f * FMath::Clamp(0.5f + FMath::PerlinNoise1D(static_cast<float>(S) * 0.013f), 0.f, 1.f)), 0.15f * Pine * (1.f - 0.5f * FMath::Min(V / 6.f, 1.f)), 0.5f * Lake };
	for (int32 i = 0; i < TrailLoop.Num() && i < 4; ++i) { if (TrailLoop[i]) { TrailLoop[i]->SetVolumeMultiplier(FMath::Max(Vol[i], 0.001f)); } }
	TickSquirrel(Dt, S, FVector2D(Me.X, Me.Y));
	TickTrailDust(Dt, S);
	// Kuşlar: ağaçların içinden, bir yönden. Hızlı geçerken susar, durunca geri başlar.
	TrailBird -= Dt * (V > 5.5f ? 0.45f : 1.f);
	if (TrailBird <= 0.f && S < TrailOpen + 40.0)
	{
		TrailBird = FMath::FRandRange(2.2f, 8.5f);
		const double Side = FMath::RandBool() ? 1.0 : -1.0;
		const FTransform T = TrailPlace(S + FMath::FRandRange(-14.0, 55.0), Side * FMath::FRandRange(9.0, 22.0), FMath::FRandRange(3.0, 11.0));
		if (!TrailFar)
		{
			TrailFar = NewObject<USoundAttenuation>(this);
			TrailFar->Attenuation.bAttenuate = true;
			TrailFar->Attenuation.bSpatialize = true;
			TrailFar->Attenuation.AttenuationShapeExtents = FVector(700.0, 0.0, 0.0);
			TrailFar->Attenuation.FalloffDistance = 6500.f;
		}
		const FString Name = FString::Printf(TEXT("%sKus_%d"), TrailSnd, FMath::RandRange(1, 5));
		if (USoundBase* B = LoadObject<USoundBase>(nullptr, *TrailAsset(Name), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			UGameplayStatics::PlaySoundAtLocation(this, B, Tunnel->GetComponentTransform().TransformPosition(T.GetTranslation()), FMath::FRandRange(0.35f, 0.75f), FMath::FRandRange(0.94f, 1.06f), 0.f, TrailFar);
		}
	}
}

/** Kum yolda iki teker toz kaldırır: hızla artar, frende öne geçer, rüzgârla yana gider. Asfaltta toz yoktur. */
void AA9ExpeditionController::TickTrailDust(float Dt, double S)
{
	const double V = bBike ? BikeNow.V : 0.0;
	const FVector Fwd(FMath::Cos(BikeNow.Yaw), FMath::Sin(BikeNow.Yaw), 0.0);
	TrailPuffWait -= Dt;
	if (bBike && S > TrailPaved + 2.0 && V > 1.4 && TrailPuffWait <= 0.f)
	{
		TrailPuffWait = FMath::Clamp(0.42f / static_cast<float>(V), 0.05f, 0.22f);
		FTrailPuff& P = TrailPuff[TrailPuffNext];
		const bool bFront = TrailPuffNext % 3 == 0;
		TrailPuffNext = (TrailPuffNext + 1) % UE_ARRAY_COUNT(TrailPuff);
		P.At = FVector(BikeNow.X, BikeNow.Y, 0.0) + Fwd * (bFront ? 0.62 : -0.50) + FVector(-Fwd.Y, Fwd.X, 0.0) * FMath::FRandRange(-0.10, 0.10);
		P.At.Z = A9Base::TrailUp(P.At.X, P.At.Y) + 0.06;
		P.V = Fwd * (V * 0.22) + FVector(0.25, 0.45, 0.0) + FVector(0.0, 0.0, FMath::FRandRange(0.18, 0.42));
		P.Age = 0.f;
		P.Life = FMath::FRandRange(1.1f, 2.0f);
		P.Thick = FMath::Clamp(static_cast<float>(V - 1.0) / 6.f, 0.08f, 0.75f) * (bFront ? 0.6f : 1.f);
	}
	for (int32 i = 0; i < TrailDust.Num() && i < UE_ARRAY_COUNT(TrailPuff); ++i)
	{
		FTrailPuff& P = TrailPuff[i];
		UStaticMeshComponent* C = TrailDust[i];
		if (!C) { continue; }
		const bool bOn = P.Age < 1.f;
		C->SetVisibility(bOn);
		if (!bOn) { continue; }
		P.Age += Dt / P.Life;
		P.V *= FMath::Exp(-1.6 * Dt);
		P.At += P.V * Dt;
		C->SetRelativeLocation(TrailUe(P.At));
		C->SetCustomPrimitiveDataFloat(0, FMath::Min(P.Age, 1.f));
		C->SetCustomPrimitiveDataFloat(1, 0.07f * (i + 1));
		C->SetCustomPrimitiveDataFloat(2, P.Thick);
	}
}

/** Sincap: yol kenarında palamut kemirir; yaklaşanı görünce dikilir, sonra en yakın çama koşar, tırmanır ve gövdenin arkasına geçer. Biri gidince ileride bir başkası vardır. */
void AA9ExpeditionController::TickSquirrel(float Dt, double S, const FVector2D& Me)
{
	enum { Eat, Look, Run, Climb, Gone };
	SquirrelFor += Dt;
	auto Next = [&](int32 To) { SquirrelDo = To; SquirrelFor = 0.f; };
	if (SquirrelDo == Eat && SquirrelFor <= Dt * 1.5f)
	{
		const int32 K = FMath::Max(FMath::FloorToInt32(SquirrelAt / TrailTileLen), 0);
		const bool bLeft = (GetTypeHash(K * 31 + 7) & 1) != 0;
		FVector2D P0, P1; double H0, H1;
		TrailPoint(K * TrailTileLen, P0, H0); TrailPoint((K + 1) * TrailTileLen, P1, H1);
		const FVector2D T = (P1 - P0).GetSafeNormal(), N(-T.Y, T.X);
		const TArray<FVector2D>& Trees = TrailTrees[TrailKit(K, bLeft)];
		if (!Trees.Num()) { SquirrelAt += TrailTileLen; SquirrelFor = 0.f; return; }
		const FVector2D& Tree = Trees[K % Trees.Num()];
		SquirrelTree = bLeft ? P0 + T * Tree.X + N * Tree.Y : P1 - T * Tree.X - N * Tree.Y;
		double Ts, Tw;
		TrailFind(SquirrelTree.X, SquirrelTree.Y, Ts, Tw);
		FVector2D C; double H;
		TrailPoint(Ts - 2.5, C, H);
		SquirrelNow = FVector(C.X - (Tw > 0 ? 4.35 : -4.35) * FMath::Sin(H), C.Y + (Tw > 0 ? 4.35 : -4.35) * FMath::Cos(H), 0.0);
		TrailFind(Me.X, Me.Y, Ts, Tw);                                    // arama yeri yolcuya döner
	}
	const double Far = FVector2D::Distance(Me, FVector2D(SquirrelNow.X, SquirrelNow.Y));
	int32 Pose = -1;
	FVector2D Way = FVector2D(Me.X - SquirrelNow.X, Me.Y - SquirrelNow.Y).GetSafeNormal();
	double Up = 0.0;
	switch (SquirrelDo)
	{
	case Eat: Pose = 4; if (Far < 13.0) { Next(Look); } break;
	case Look: Pose = 1; if (Far < 7.5 || (SquirrelFor > 2.2f && Far < 11.0)) { Next(Run); } else if (Far > 17.0) { Next(Eat); SquirrelFor = 1.f; } break;
	case Run:
	{
		const FVector2D To = SquirrelTree - FVector2D(SquirrelNow.X, SquirrelNow.Y);
		Way = To.GetSafeNormal();
		const double Go = FMath::Min(4.8 * Dt, To.Size());
		SquirrelNow.X += Way.X * Go; SquirrelNow.Y += Way.Y * Go;
		const float Hop = FMath::Frac(SquirrelFor * 3.1f);
		Up = 0.11 * FMath::Sin(Hop * UE_PI); Pose = Hop < 0.7f ? 2 : 0;
		if (To.Size() < 0.22) { SquirrelNow.Z = 0.25; Next(Climb); }
		break;
	}
	case Climb:
		Pose = 3;
		if (FMath::Frac(SquirrelFor * 1.7f) < 0.62f) { SquirrelNow.Z += 2.3 * Dt; }                 // kesik kesik tırmanır
		if (SquirrelNow.Z > 3.4) { Next(Gone); }
		break;
	default:
		if (SquirrelFor > 14.f || S > SquirrelAt + 60.0) { SquirrelAt = FMath::Max(S, SquirrelAt) + 90.0 + 150.0 * FMath::FRand(); if (SquirrelAt < TrailOpen - 60.0) { Next(Eat); } else { SquirrelAt = 1.0e9; } }
		break;
	}
	if (SquirrelDo == Eat && S > SquirrelAt + 70.0) { Next(Gone); }
	const FVector2D Eye2 = (Me - FVector2D(SquirrelNow.X, SquirrelNow.Y)).GetSafeNormal();
	const double Face = FMath::RadiansToDegrees(FMath::Atan2(Eye2.Y, Eye2.X));
	const double Right = SquirrelDo == Run ? (Way.X * -Eye2.Y + Way.Y * Eye2.X) : 1.0;             // kartın sağı, bakana göre
	const FVector2D Out2 = SquirrelDo == Climb ? Eye2 * 0.17 : FVector2D::ZeroVector;
	const double Ground = Far < 90.0 ? A9Base::TrailUp(SquirrelNow.X, SquirrelNow.Y) : 0.0;
	for (int32 i = 0; i < 5; ++i)
	{
		if (!Squirrel[i]) { continue; }
		const bool bOn = i == Pose && SquirrelAt < 1.0e8 && Far < 90.0;
		Squirrel[i]->SetVisibility(bOn);
		if (bOn) { Squirrel[i]->SetRelativeTransform(FTransform(FRotator(0.0, -Face, 0.0), TrailUe(FVector(SquirrelNow.X + Out2.X, SquirrelNow.Y + Out2.Y, Ground + SquirrelNow.Z + Up)), FVector(1.0, Right >= 0.0 ? 1.0 : -1.0, 1.0))); }
	}
	TrailFind(Me.X, Me.Y, S, Way.X);
}

FString AA9ExpeditionController::TrailText() const
{
	const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	return FString::Printf(TEXT("ORMAN yol %.1f m, kalem %d, hiz %.2f, sincap %.0f m (%.1f m) durum %d"), A9Base::TrailAlong(Me.X, Me.Y), Trail.Num(), bBike ? BikeNow.V : 0.0, A9Base::TrailAlong(SquirrelNow.X, SquirrelNow.Y), FVector2D::Distance(FVector2D(Me.X, Me.Y), FVector2D(SquirrelNow.X, SquirrelNow.Y)), SquirrelDo);
}

/** Sınama: yolun S. metresine koyar (yönü yol boyunca). */
void AA9ExpeditionController::PutOnTrail(double S, double W)
{
	BuildTrail();
	if (S < SquirrelAt - 60.0 || S > SquirrelAt) { SquirrelAt = S + 32.0; SquirrelDo = 0; SquirrelFor = 0.f; }   // sincabın önündeysek yerinde kalsın
	FVector2D P; double H;
	TrailPoint(S, P, H);
	const FVector At(P.X - W * FMath::Sin(H), P.Y + W * FMath::Cos(H), 0.0);
	if (bBike) { BikeNow.X = At.X; BikeNow.Y = At.Y; BikeNow.Yaw = H; BikeNow.V = 0.0; BikeNow.bReady = false; PoseBike(0.f); }
	else { PutWalker(At); WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - FMath::RadiansToDegrees(H))); }
	LayTrail(S);
}
