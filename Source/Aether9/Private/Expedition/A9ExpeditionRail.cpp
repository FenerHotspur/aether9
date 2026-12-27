// A9ExpeditionRail.cpp : Halcyon East Coast hattı. Port Halcyon istasyonundan üssün yükleme sahasına 5 km tek hat (sahibin isteği, 26 Aralık 2026 22:10).
// Tarihteki karşılığı: 1963'te ana hattan uzay merkezine yapılan demiryolu kolu. Yürünür; tren durur, kalkar, hattaki insanı görünce fren yapar.
// Hat bir eğridir; 9,6 m'lik parçalar ve orman kümeleri yolcunun çevresinde dizilir. Eksen: tünel ekseni, metre; Y < -2500 ve X < 1000. Modeller: Tools/a9_dm_*.py

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9BikeSim.h"
#include "Expedition/A9ExpeditionRooms.h"
#include "Gamepad/A9Gamepad.h"
#include "Gamepad/A9PadGuide.h"
#include "InputCoreTypes.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Rail, Log, All);

namespace
{
	constexpr double RailLen = 5000.0, RailTileLen = 9.6, RailGrid = 5.0, RailRaise = 1.20, RailTop = 0.205, WoodLen = 24.0;      // m: hat, parça, eğri adımı, balastın üstü, ray üstü (balasttan), orman kümesi
	constexpr int32 RailNodes = 1160;                                            // 5800 m; ilk 400 m eksi tarafta
	constexpr double RailBack = 400.0;
	constexpr double StopTown = 158.0, StopBase = 4850.0;                        // m: lokomotifin durduğu yer
	const FVector2D RailBaseGate(121.0, -70.6);                                 // üssün güneydoğu köşesi: yükleme sahasına çıkan kapı
	// Port Halcyon istasyonu: peron S 55..160,6; hattın sağında (W < 0). Bina ortası S 107, iç duvarı W -8,6 (Tools/a9_dm_gar.py, a9_dm_peron.py)
	constexpr double StaA = 55.0, StaLen = 105.6, StaMid = 107.0, StaWall = 8.6, StaUp = 0.355;
	/** Peronda mı? Up: balastın üstünden yükseklik. */
	bool OnStation(double S, double W, double& Up)
	{
		if (W > -1.75 || W < -42.0 || S < StaA - 7.0 || S > StaA + StaLen + 7.0) { return false; }
		const double End = FMath::Min(FMath::Min((S - (StaA - 7.0)) / 7.0, (StaA + StaLen + 7.0 - S) / 7.0), (42.0 + W) / 6.0);
		Up = StaUp - 0.955 * (1.0 - FMath::Clamp(End, 0.0, 1.0));
		return true;
	}
	/** Binanın dolu yerleri: gövde, sokak girişi, sundurma ayakları. */
	bool HitsStation(double S, double W, double Grow)
	{
		const double X = S - StaMid, Y = -W - StaWall;                             // Y: iç duvardan sokağa
		if (FMath::Abs(X) < 10.40 + Grow && Y > -Grow && Y < 8.05 + Grow) { return true; }
		if (FMath::Abs(X) < 2.68 + Grow && Y > 0.0 && Y < 9.7 + Grow && !(FMath::Abs(X) < 1.40 - Grow && Y > 8.4 + Grow)) { return true; }
		if (Y > -2.77 - Grow && Y < -2.33 + Grow) { for (const double P : { -10.23, -7.43, -4.49, -1.54, 1.44, 4.40, 7.37, 10.16 }) { if (FMath::Abs(X + P) < 0.31 + Grow) { return true; } } }
		// Eşya (Tools/a9_dm_esya.py): merkez x, y (bina ekseni), yarı en ve boy
		static const double Box[][4] = { { -7.9, -0.55, 0.92, 0.33 }, { -1.4, -0.55, 0.92, 0.33 }, { 4.4, -0.55, 0.92, 0.33 }, { -22.0, -4.0, 0.92, 0.33 }, { -29.0, -4.0, 0.92, 0.33 }, { 22.0, -4.0, 0.92, 0.33 }, { 29.0, -4.0, 0.92, 0.33 }, { 9.1, -1.5, 1.1, 0.6 }, { 16.5, -4.6, 1.1, 0.8 }, { -13.0, -3.4, 1.05, 0.34 }, { 12.3, -0.9, 0.5, 0.5 }, { -10.9, -3.2, 0.25, 0.25 }, { 11.0, -3.25, 0.25, 0.25 }, { -9.55, -0.42, 0.4, 0.34 },
			{ -31.2, -4.55, 0.16, 0.16 }, { -25.6, -4.55, 0.16, 0.16 }, { -20.0, -4.55, 0.16, 0.16 }, { 20.0, -4.55, 0.16, 0.16 }, { 25.6, -4.55, 0.16, 0.16 }, { 31.2, -4.55, 0.16, 0.16 } };
		for (const double* B : Box) { if (FMath::Abs(-X - B[0]) < B[2] + Grow && FMath::Abs(Y - B[1]) < B[3] + Grow) { return true; } }
		return false;
	}
	struct FRailNode { double X, Y, H; };
	const TArray<FRailNode>& RailCurve()
	{
		static const TArray<FRailNode> Kept = []()
		{
			TArray<FRailNode> C;
			C.Reserve(RailNodes + 1);
			FRailNode N{ 200.0, -3000.0 + RailBack, 0.0 };
			for (int32 i = 0; i <= RailNodes; ++i)
			{
				const double S = i * RailGrid - RailBack, Calm = FMath::SmoothStep(420.0, 900.0, S) * (1.0 - FMath::SmoothStep(4300.0, 4650.0, S));
				N.H = -UE_DOUBLE_HALF_PI + Calm * (0.24 * FMath::Sin((S - 420.0) * 0.00236) + 0.10 * FMath::Sin((S - 420.0) * 0.0051));      // en dar kurp yarıçapı 1 km'nin üstünde
				C.Add(N);
				N.X += RailGrid * FMath::Cos(N.H); N.Y += RailGrid * FMath::Sin(N.H);
			}
			return C;
		}();
		return Kept;
	}
	void RailPoint(double S, FVector2D& P, double& H)
	{
		const TArray<FRailNode>& C = RailCurve();
		const double U = FMath::Clamp((S + RailBack) / RailGrid, 0.0, RailNodes - 0.001);
		const int32 I = FMath::FloorToInt32(U);
		const double F = U - I;
		P = FVector2D(FMath::Lerp(C[I].X, C[I + 1].X, F), FMath::Lerp(C[I].Y, C[I + 1].Y, F));
		H = FMath::Lerp(C[I].H, C[I + 1].H, F);
	}
	/** Noktanın hat boyundaki yeri ve ortasından uzaklığı (+ sol). Hat hep -Y'ye gider: Y tek anlamlıdır. */
	void RailFind(double X, double Y, double& S, double& W)
	{
		static thread_local double Last = 0.0;
		FVector2D P; double H;
		if (FMath::Abs(Last - (-3000.0 - Y)) > 400.0) { Last = -3000.0 - Y; }
		for (int32 i = 0; i < 6; ++i)
		{
			RailPoint(Last, P, H);
			const double D = FVector2D::DotProduct(FVector2D(X, Y) - P, FVector2D(FMath::Cos(H), FMath::Sin(H)));
			Last = FMath::Clamp(Last + D, -RailBack, RailLen + 390.0);
			if (FMath::Abs(D) < 0.002) { break; }
		}
		RailPoint(Last, P, H);
		S = Last;
		W = (Y - P.Y) * FMath::Cos(H) - (X - P.X) * FMath::Sin(H);
	}
	// Enine kesit, SM_HV_MkDmHat ile aynı sayılar
	const double RailCut[][2] = { { 0.0, 0.0 }, { 1.68, -0.03 }, { 2.62, -0.40 }, { 4.6, -0.47 }, { 7.6, -0.60 } };
	FVector RailUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	FTransform RailPlace(double S, double W, double Up, double Turn = 0.0)
	{
		FVector2D P; double H;
		RailPoint(S, P, H);
		return FTransform(FRotator(0.0, -(FMath::RadiansToDegrees(H) + Turn), 0.0), RailUe(FVector(P.X - W * FMath::Sin(H), P.Y + W * FMath::Cos(H), RailRaise + Up)));
	}

	// ---- tren: lokomotif, yolcu, yemek, yataklı, gözlem. Yer: lokomotifin ortası, hat boyunca.
	struct FCar { const TCHAR* Name; double Half, Bogie; };
	const FCar Consist[] = { { TEXT("E8"), 8.75, 5.4 }, { TEXT("Yolcu"), 13.0, 9.0 }, { TEXT("Yemek"), 13.0, 9.0 }, { TEXT("Yatak"), 13.0, 9.0 }, { TEXT("Gozlem"), 12.9, 9.0 } };
	constexpr int32 CarN = UE_ARRAY_COUNT(Consist);
	constexpr double RailCruise = 17.9, RailPull = 0.32, RailBrake = 0.62, RailPanic = 1.25;       // m/s (40 mil/saat), m/s²: yolcu treninin olağan ve imdat freni
	struct FTrain
	{
		double S = -340.0, V = 0.0, Wait = 20.0, Joint = 0.0, Horn = 0.0;
		int32 Way = 1, Stops = 0; bool bHalt = false, bOut = true;
	} Tr;
	double TrainLen() { double L = 0.0; for (const FCar& C : Consist) { L += 2.0 * C.Half; } return L; }
	float RailMove = 0.f;
	int32 RailGo = 0;                                                            // 1 üsten hatta, 2 hattan üsse, 3 kasabadan hatta, 4 hattan kasabaya
	int32 RailTile = -100000;
	int32 ClockHand[2] = { -1, -1 };
}

namespace A9Base
{
	bool InRail(double X, double Y) { return Y < -2500.0 && X < 1000.0; }
	double RailUp(double X, double Y)
	{
		double S, W;
		RailFind(X, Y, S, W);
		double Sta;
		if (OnStation(S, W, Sta)) { return RailRaise + Sta; }
		const double A = FMath::Abs(W);
		double Up = RailCut[4][1];
		for (int32 i = 1; i < 5; ++i) { if (A < RailCut[i][0]) { Up = FMath::Lerp(RailCut[i - 1][1], RailCut[i][1], (A - RailCut[i - 1][0]) / (RailCut[i][0] - RailCut[i - 1][0])); break; } }
		return RailRaise + Up + (A < 1.3 ? 0.045 : 0.0);
	}
	int RailKind(double X, double Y) { double S, W; RailFind(X, Y, S, W); double Up; if (OnStation(S, W, Up)) { return W < -18.0 ? A9Bike::Asphalt : A9Bike::Concrete; } return FMath::Abs(W) < 2.7 ? A9Bike::Gravel : FMath::Abs(W) < 5.2 ? A9Bike::Sand : A9Bike::Grass; }
	bool RailFree(double X, double Y, double Grow)
	{
		double S, W;
		RailFind(X, Y, S, W);
		double Up;
		const bool bSta = OnStation(S, W, Up);
		if (S < 0.5 || S > RailLen - 0.5 || (!bSta && FMath::Abs(W) > 6.8 - Grow) || W < -40.0) { return false; }
		if (bSta && HitsStation(S, W, Grow)) { return false; }
		// Trenin içinden geçilmez.
		if (!Tr.bOut && FMath::Abs(W) < 1.62 + Grow) { const double Head = Tr.S + Tr.Way * (Consist[0].Half + 0.4), Tail = Tr.S + Tr.Way * (Consist[0].Half - TrainLen()); if (S > FMath::Min(Head, Tail) - Grow && S < FMath::Max(Head, Tail) + Grow) { return false; } }
		return true;
	}
	double RailAlong(double X, double Y) { double S, W; RailFind(X, Y, S, W); return S; }
}

void AA9ExpeditionController::BuildRail()
{
	if (RailSet.Num() || !Tunnel) { return; }
	auto Many = [this](const FString& Path)
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Rail, Error, TEXT("[A9] EKSIK VARLIK: %s"), *Path); }
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetupAttachment(Tunnel);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->bReceivesDecals = false;
		C->RegisterComponent();
		RailSet.Add(C);
	};
	// Sıra LayRail ile aynıdır: 0 hat, 1-6 orman kümeleri, 7 direk, 8 tel
	Many(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_MkDmHat.SM_HV_MkDmHat"));
	for (const TCHAR* N : { TEXT("Kume0"), TEXT("Kume1"), TEXT("Kume2"), TEXT("Kume3"), TEXT("Kume4"), TEXT("Kume5"), TEXT("Direk"), TEXT("Tel") }) { Many(FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/SM_OY_%s.SM_OY_%s"), N, N)); }
	for (const FCar& C : Consist)
	{
		UStaticMeshComponent* M = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_MkDm")) + C.Name, Tunnel, FTransform::Identity, true);
		if (!M) { UE_LOG(LogA9Rail, Error, TEXT("[A9] EKSIK MODEL: SM_HV_MkDm%s"), C.Name); }
		else { M->SetVisibility(false); M->SetCustomPrimitiveDataFloat(0, 0.f); }
		RailCars.Add(M);
	}
	auto Put = [this](const TCHAR* Name, double S, double W, double Up, double Turn)
	{
		UStaticMeshComponent* M = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_MkDm")) + Name, Tunnel, RailPlace(S, W, Up, Turn), true);
		if (!M) { UE_LOG(LogA9Rail, Error, TEXT("[A9] EKSIK MODEL: SM_HV_MkDm%s"), Name); return; }
		M->SetCustomPrimitiveDataFloat(0, 0.f);
		RailHouse.Add(M);
	};
	Put(TEXT("Gar"), StaMid, -StaWall, StaUp, 180.0);
	Put(TEXT("Esya"), StaMid, -StaWall, StaUp, 180.0);
	// Saatin ibreleri: üssün saatiyle aynı (PoseTrain döndürür). Yeri: bina ekseninde (2,95, -3,62, 2,62)
	ClockHand[0] = RailHouse.Num(); Put(TEXT("Akrep"), StaMid - 2.95, -StaWall + 3.62, StaUp + 2.62, 180.0);
	ClockHand[1] = RailHouse.Num(); Put(TEXT("Yelk"), StaMid - 2.95, -StaWall + 3.62, StaUp + 2.62, 180.0);
	Put(TEXT("Meydan"), StaA, 0.0, StaUp, 0.0);
	for (int32 i = 0; i < 11; ++i) { Put(TEXT("Peron"), StaA + 9.6 * i, 0.0, StaUp, 0.0); }
	const TCHAR* const Loops[] = { TEXT("SW_DM_Motor"), TEXT("SW_DM_Teker"), TEXT("SW_DM_Fren"), TEXT("SW_OY_Bocek"), TEXT("SW_OY_Palm") };
	for (const TCHAR* N : Loops) { RailLoop.Add(AddLoop(*(FString(TEXT("/Game/Aether9/Expedition/Audio/")) + N))); }
	RailTile = -100000;
	Tr = FTrain();
	UE_LOG(LogA9Rail, Display, TEXT("[A9] DEMIRYOLU kuruldu: hat %.0f m, tren %.1f m, %d vagon"), RailLen, TrainLen(), CarN - 1);
}

void AA9ExpeditionController::ClearRail()
{
	for (UInstancedStaticMeshComponent* C : RailSet) { if (C) { C->DestroyComponent(); } }
	RailSet.Reset();
	for (UStaticMeshComponent* C : RailCars) { if (C) { C->DestroyComponent(); } }
	RailCars.Reset();
	for (UStaticMeshComponent* C : RailHouse) { if (C) { C->DestroyComponent(); } }
	RailHouse.Reset();
	ClockHand[0] = ClockHand[1] = -1;
	for (UAudioComponent* L : RailLoop) { if (L) { L->Stop(); L->DestroyComponent(); } }
	RailLoop.Reset();
}

void AA9ExpeditionController::LayRail(double S)
{
	const int32 Now = FMath::FloorToInt32(S / RailTileLen);
	if (FMath::Abs(Now - RailTile) < 3 || RailSet.Num() < 9) { return; }              // hızlı giderken her parçada yeniden dizmez
	RailTile = Now;
	TArray<FTransform> At[9];
	auto Chord = [](double A, double B, double W, double Up, double& Way) { FVector2D P0, P1; double H0, H1; RailPoint(A, P0, H0); RailPoint(B, P1, H1); P0 += FVector2D(-FMath::Sin(H0), FMath::Cos(H0)) * W; P1 += FVector2D(-FMath::Sin(H1), FMath::Cos(H1)) * W; Way = FMath::RadiansToDegrees(FMath::Atan2(P1.Y - P0.Y, P1.X - P0.X)); return RailUe(FVector(P0.X, P0.Y, RailRaise + Up)); };
	double Way = 0.0;
	for (int32 K = FMath::Max(Now - 30, -40); K <= FMath::Min(Now + 46, FMath::FloorToInt32((RailLen + 380.0) / RailTileLen)); ++K) { const FVector P = Chord(K * RailTileLen, (K + 1) * RailTileLen, 0.0, 0.0, Way); At[0].Add(FTransform(FRotator(0.0, -Way, 0.0), P)); }
	const int32 W0 = FMath::FloorToInt32(S / WoodLen);
	for (int32 K = FMath::Max(W0 - 8, -16); K <= FMath::Min(W0 + 14, FMath::FloorToInt32((RailLen + 370.0) / WoodLen)); ++K)
	{
		const uint32 Seed = GetTypeHash(K * 6151 + 29);
		const FVector L = Chord(K * WoodLen, (K + 1) * WoodLen, 0.0, -0.60, Way);
		At[1 + Seed % 6].Add(FTransform(FRotator(0.0, -Way, 0.0), L));
		double Back = 0.0;
		const FVector R = Chord((K + 1) * WoodLen, K * WoodLen, (K + 1) * WoodLen > StaA - 6.0 && K * WoodLen < StaA + StaLen + 6.0 ? -35.5 : 0.0, -0.60, Back);
		At[1 + (Seed / 6 + 1 + Seed % 6) % 6].Add(FTransform(FRotator(0.0, -Back, 0.0), R));
		if ((K & 1) == 0) { const FVector T = Chord(K * WoodLen, (K + 2) * WoodLen, 6.9, -0.60, Way); At[7].Add(FTransform(FRotator(0.0, -Way, 0.0), T)); At[8].Add(FTransform(FRotator(0.0, -Way, 0.0), T)); }
	}
	for (int32 i = 0; i < 9; ++i) { if (RailSet[i]) { RailSet[i]->ClearInstances(); if (At[i].Num()) { RailSet[i]->AddInstances(At[i], false); } } }
}

/** Bir vagon, iki bojisinin üstünde: kurpta hattın kirişi olur. Ön, trenin gittiği yöne bakar. */
void AA9ExpeditionController::PoseTrain()
{
	// İstasyon saati: ortası sabit, ibreler bina ekseninin x'i çevresinde
	const double Day = (Dawn < 0.5f ? 33600.0 : 20400.0) + WalkTime;
	for (int32 i = 0; i < 2; ++i) { if (RailHouse.IsValidIndex(ClockHand[i]) && RailHouse[ClockHand[i]]) { const FTransform T = RailPlace(StaMid - 2.95, -StaWall + 3.62, StaUp + 2.62, 180.0); RailHouse[ClockHand[i]]->SetRelativeTransform(FTransform(FQuat(FVector::ForwardVector, (i ? FMath::Frac(Day / 3600.0) : FMath::Frac(Day / 43200.0)) * -UE_DOUBLE_TWO_PI)) * T); } }
	double At = Tr.S;
	for (int32 i = 0; i < CarN && i < RailCars.Num(); ++i)
	{
		const FCar& C = Consist[i];
		if (i > 0) { At -= Tr.Way * (Consist[i - 1].Half + C.Half); }
		UStaticMeshComponent* M = RailCars[i];
		if (!M) { continue; }
		const bool bShow = !Tr.bOut && At > -RailBack + 12.0 && At < RailLen + 370.0;
		M->SetVisibility(bShow);
		if (!bShow) { continue; }
		FVector2D F, B; double H;
		RailPoint(At + Tr.Way * C.Bogie, F, H); RailPoint(At - Tr.Way * C.Bogie, B, H);
		double Yaw = FMath::RadiansToDegrees(FMath::Atan2(F.Y - B.Y, F.X - B.X));
		if (i == CarN - 1) { Yaw += 180.0; }                                       // gözlem vagonunun yuvarlak ucu arkadadır
		const FVector2D Mid = (F + B) * 0.5;
		const double Rock = FMath::Min(Tr.V / RailCruise, 1.0) * 0.22 * FMath::Sin(Clock * 2.3 + i * 1.9);      // derece
		M->SetRelativeLocationAndRotation(RailUe(FVector(Mid.X, Mid.Y, RailRaise + RailTop)), FRotator(0.0, -Yaw, Rock));
	}
}

void AA9ExpeditionController::TickRail(float Dt)
{
	const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	if (RailMove > 0.f)
	{
		RailMove -= Dt;
		if (RailMove <= 0.f)
		{
			RailMove = 0.f;
			if (RailGo == 1) { PutOnRail(RailLen - 8.0, 4.2, true); }
			else if (RailGo == 2) { ClearRail(); PutWalker(FVector(RailBaseGate.X, RailBaseGate.Y + 4.0, 0.0)); WalkYaw = 170.f; WalkSpeed = FVector::ZeroVector; }
			else if (RailGo == 3) { PutOnRail(8.0, 4.2, false); }
			else if (RailGo == 4) { ClearRail(); PutInTown(-156.0, 6.0); }
			Fade(1.f, 0.f, 1.4f);
		}
		return;
	}
	// Bekleme salonu: pencereden peron ve geçen tren görünür; dış cephe modeli o sırada gizlidir, vantilatörler döner.
	const bool bHall = A9Rooms::InStation();
	if (!bHall && RailFan.Num()) { RailFan.Reset(); }                                       // parçayı oda kendisi kaldırır
	if (bHall && !RailFan.Num())
	{
		for (const double X : { -2.05, 2.05 }) { RailFan.Add(AddRoomPart(TEXT("SM_IS_Kanat"), FVector(X, 0.0, 3.30), 0.0)); }
	}
	for (int32 i = 0; i < RailFan.Num(); ++i) { if (RailFan[i]) { RailFan[i]->SetRelativeRotation(FRotator(0.0, FMath::Fmod(Clock * (i ? 214.0 : 226.0), 360.0), 0.0)); } }
	if (bDriving || bCrane || bHeli || (IsIndoors() && !bHall)) { return; }
	auto Leave = [this](int32 Go) { if (bAboard) { BoardTrain(false); } RailGo = Go; RailMove = 0.75f; Fade(0.f, 1.f, 0.6f); };
	if (!A9Base::InRail(Me.X, Me.Y))
	{
		if (RailSet.Num()) { ClearRail(); }
		if (bBike) { return; }
		if (FMath::Abs(Me.X - RailBaseGate.X) < 3.0 && Me.Y < RailBaseGate.Y + 1.2 && Me.Y > RailBaseGate.Y - 4.0) { Leave(1); }
		else if (A9Base::InTown(Me.X, Me.Y)) { const FVector2D T = A9Base::TownIn(Me.X, Me.Y); if (T.X < -159.0 && FMath::Abs(T.Y - 6.5) < 2.2) { Leave(3); } }
		return;
	}
	if (!RailSet.Num()) { BuildRail(); }
	if (RailHouse.Num() && RailHouse[0] && RailHouse[0]->IsVisible() == bHall) { RailHouse[0]->SetVisibility(!bHall); }
	double S, W;
	RailFind(Me.X, Me.Y, S, W);
	LayRail(S);
	if (S < 3.0) { Leave(4); return; }
	if (S > RailLen - 3.0) { Leave(2); return; }

	// ---- tren: bekler, girer, istasyonda durur, geçer gider; sonraki ters yönden gelir
	if (Tr.bOut)
	{
		Tr.Wait -= Dt;
		if (Tr.Wait <= 0.0) { Tr.bOut = false; Tr.S = Tr.Way > 0 ? -RailBack + 14.0 : RailLen + 368.0; Tr.V = RailCruise; Tr.Stops = 0; UE_LOG(LogA9Rail, Display, TEXT("[A9] TREN geliyor, yon %d"), Tr.Way); }
	}
	else
	{
		const double Nose = Tr.S + Tr.Way * (Consist[0].Half + 0.6);
		// Durulacak yerler sırayla; hattaki insan her şeyden önce gelir.
		const double Stop = Tr.Way > 0 ? (Tr.Stops == 0 ? StopTown : StopBase) : (Tr.Stops == 0 ? StopBase - TrainLen() + 20.0 : StopTown - TrainLen() + 40.0);
		double Gap = Tr.Stops < 2 ? (Stop - Tr.S) * Tr.Way : 1.0e9;
		const double Ahead = (S - Nose) * Tr.Way;
		const bool bMan = FMath::Abs(W) < 2.3 && Ahead > -1.0 && Ahead < 420.0;
		if (Tr.Horn > 0.0) { Tr.Horn -= Dt; }
		if (bMan && Tr.V > 0.3 && Tr.Horn <= 0.0) { Tr.Horn = 4.5; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DM_Korna"), static_cast<float>(FMath::Clamp(60.0 / FMath::Max(Ahead, 30.0), 0.12, 1.0))); }
		if (bMan) { Gap = FMath::Min(Gap, Ahead - 9.0); }
		double Want = FMath::Min(RailCruise, FMath::Sqrt(FMath::Max(0.0, 2.0 * (bMan ? RailPanic * 0.85 : RailBrake * 0.9) * Gap)));
		if (Tr.Wait > 0.0) { Tr.Wait -= Dt; Want = 0.0; if (Tr.Wait <= 0.0 && A9Base::ClientStock(6) <= 0.0) { Tr.Wait = 6.0; } if (Tr.Wait <= 0.0) { ++Tr.Stops; } }      // mazotu bitmiş lokomotif kalkmaz
		const double Was = Tr.V;
		Tr.V = Want > Tr.V ? FMath::Min(Want, Tr.V + RailPull * (1.0 - 0.6 * Tr.V / RailCruise) * Dt) : FMath::Max(Want, Tr.V - (bMan ? RailPanic : RailBrake) * Dt);
		if (Tr.Wait <= 0.0 && Tr.Stops < 2 && !bMan && Tr.V < 0.06 && (Stop - Tr.S) * Tr.Way < 0.8) { Tr.V = 0.0; Tr.Wait = 45.0; UE_LOG(LogA9Rail, Display, TEXT("[A9] TREN durdu, yer %.1f, durak %d"), Tr.S, Tr.Stops); }
		Tr.bHalt = bMan && Tr.V < 0.05;
		Tr.S += Tr.Way * Tr.V * Dt;
		// Ray ekleri: 11,9 m'de bir, bojilerin ikişer tekeri
		const double Near = FMath::Clamp(S, FMath::Min(Tr.S, Tr.S - Tr.Way * TrainLen()), FMath::Max(Tr.S, Tr.S - Tr.Way * TrainLen()));
		const double Far = FMath::Sqrt(FMath::Square(S - Near) + W * W);
		Tr.Joint += Tr.V * Dt;
		if (Tr.Joint > 11.9) { Tr.Joint -= 11.9; if (Far < 90.0) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DM_Ek_%d"), FMath::RandRange(0, 2)), static_cast<float>((bAboard ? 0.34 : 0.8) / FMath::Max(1.0, Far / 5.0)), FMath::FRandRange(0.94f, 1.06f)); if (Far < 12.0) { A9Gamepad::Kick(this, 0.12f, 0.05f); } } }
		const double Load = FMath::Clamp((Tr.V - Was) / FMath::Max(Dt, 0.001f) / RailPull, 0.0, 1.0), Loco = FMath::Abs(S - Tr.S);
		auto Vol = [this](int32 i, double V, float Pitch) { if (bAboard) { V *= i == 0 ? 0.18 : 0.42; } if (RailLoop.IsValidIndex(i) && RailLoop[i]) { RailLoop[i]->SetVolumeMultiplier(FMath::Max(0.001f, FMath::FInterpTo(RailLoop[i]->VolumeMultiplier, static_cast<float>(V), GetWorld()->GetDeltaSeconds(), 3.f))); RailLoop[i]->SetPitchMultiplier(Pitch); } };
		Tr.Horn = FMath::Max(Tr.Horn, 0.0);
		RailNotch = FMath::FInterpTo(RailNotch, static_cast<float>(0.30 + 0.70 * FMath::Max(Load, Tr.V / RailCruise * 0.45)), Dt, 0.6f);      // devir ağır değişir
		Vol(0, 0.95 / FMath::Max(1.0, FMath::Sqrt(Loco * Loco + W * W) / 9.0), 0.72f + 0.95f * RailNotch);
		Vol(1, 0.7 * FMath::Min(Tr.V / 9.0, 1.0) / FMath::Max(1.0, Far / 6.0), static_cast<float>(0.7 + 0.35 * Tr.V / RailCruise));
		Vol(2, (Was - Tr.V > 0.2 * Dt && Tr.V > 0.4 && Tr.V < 7.0 ? 0.45 : 0.0) / FMath::Max(1.0, Far / 6.0), static_cast<float>(0.9 + 0.02 * Tr.V));
		if (Far < 14.0 && Tr.V > 2.0) { A9Gamepad::SetHum(this, static_cast<float>(0.10 * FMath::Min(Tr.V / RailCruise, 1.0) * (1.0 - Far / 14.0))); }
		const double Gone = Tr.Way > 0 ? Tr.S - TrainLen() - (RailLen + 360.0) : (-RailBack + 10.0) - (Tr.S + TrainLen());
		if (Gone > 0.0) { Tr.bOut = true; Tr.Way = -Tr.Way; Tr.Wait = 70.0; Tr.V = 0.0; }
	}
	if (Tr.bOut) { for (int32 i = 0; i < 3 && i < RailLoop.Num(); ++i) { if (RailLoop[i]) { RailLoop[i]->SetVolumeMultiplier(FMath::Max(0.001f, RailLoop[i]->VolumeMultiplier - Dt)); } } }
	const float Gust = 0.55f + 0.45f * FMath::PerlinNoise1D(Clock * 0.13f);
	if (RailLoop.IsValidIndex(4)) { if (RailLoop[3]) { RailLoop[3]->SetVolumeMultiplier(0.13f); } if (RailLoop[4]) { RailLoop[4]->SetVolumeMultiplier(FMath::Max(0.001f, 0.22f * Gust)); } }
	PoseTrain();
	TickCoachRide(Dt);
}

/** Sınama ve geçiş: hattın S. metresine koyar; bBack kasabaya doğru baktırır. */
void AA9ExpeditionController::PutOnRail(double S, double W, bool bBack)
{
	BuildRail();
	FVector2D P; double H;
	RailPoint(S, P, H);
	PutWalker(FVector(P.X - W * FMath::Sin(H), P.Y + W * FMath::Cos(H), 0.0));
	WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - FMath::RadiansToDegrees(H) + (bBack ? 180.0 : 0.0)));
	WalkPitch = 0.f; WalkSpeed = FVector::ZeroVector;
	RailTile = -100000;
	LayRail(S);
}

// ---------------------------------------------------------------------------
// Yolcu: pencere kenarı (iç model Tools/a9_dm_vagon_ic.py; koltuklar vagonun ekseninde, yüzü gidiş yönüne)
// ---------------------------------------------------------------------------
namespace
{
	const FVector RideEye(-1.40, 1.09, 2.44);                                     // m: koltuk -1,46; oturanın gözü
	double RideLookYaw = 0.0, RideLookPitch = -3.0, RideSide = 1.0, RideLean = 0.0, RideLeanV = 0.0, RideWas = 0.0;
	float RideIn = 0.f;
	double CoachS() { return Tr.S - Tr.Way * (Consist[0].Half + Consist[1].Half); }
	bool Standing() { return !Tr.bOut && Tr.V < 0.05 && Tr.Wait > 0.6; }
}

bool AA9ExpeditionController::NearCoach() const
{
	if (bAboard || !bWalk || LiftSide >= -1 || IsIndoors() || !RailSet.Num() || !Standing()) { return false; }
	const FVector Me = InTunnelFrame(WalkAt);
	if (!A9Base::InRail(Me.X, Me.Y)) { return false; }
	double S, W;
	RailFind(Me.X, Me.Y, S, W);
	return FMath::Abs(S - CoachS()) < Consist[1].Half && FMath::Abs(W) < 3.7;
}

void AA9ExpeditionController::BoardTrain(bool bOn)
{
	if (bOn == bAboard || (bOn && (!RailCars.IsValidIndex(1) || !RailCars[1] || !Standing()))) { return; }
	bAboard = bOn;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.45f, 0.8f);
	A9Gamepad::Kick(this, 0.2f, 0.08f, false);
	if (bOn)
	{
		RideShell = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_YV_Oda"), Tunnel, RailCars[1]->GetRelativeTransform(), true);
		if (!RideShell || !RideShell->GetStaticMesh()) { UE_LOG(LogA9Rail, Error, TEXT("[A9] EKSIK MODEL: SM_YV_Oda")); }
		else { RideShell->SetLightingChannels(false, true, false); RideShell->SetCastShadow(false); }
		RideLookYaw = 35.0 * -RideSide; RideLookPitch = -3.0; RideLean = RideLeanV = 0.0; RideWas = Tr.V; RideIn = 0.f;
	}
	else
	{
		if (RideShell) { RideShell->DestroyComponent(); RideShell = nullptr; }
		if (RailCars.IsValidIndex(1) && RailCars[1]) { RailCars[1]->SetVisibility(!Tr.bOut); }
		const double S = CoachS();
		double Up;
		const bool bSta = OnStation(S, -3.1, Up);
		FVector2D P; double H;
		RailPoint(FMath::Clamp(S, 6.0, RailLen - 6.0), P, H);
		const double W = bSta ? -3.1 : 3.6;
		PutWalker(FVector(P.X - W * FMath::Sin(H), P.Y + W * FMath::Cos(H), 0.0));
		WalkSpeed = FVector::ZeroVector;
		WalkPitch = 0.f;
	}
	UE_LOG(LogA9Rail, Display, TEXT("[A9] TREN %s, vagon %.1f m"), bOn ? TEXT("binildi") : TEXT("inildi"), CoachS());
}

void AA9ExpeditionController::TickCoachRide(float Dt)
{
	if (!bAboard) { return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!RailCars.IsValidIndex(1) || !RailCars[1] || !PC || !Camera) { return; }
	RailCars[1]->SetVisibility(false);
	const FTransform Car = RailCars[1]->GetRelativeTransform();
	if (RideShell) { RideShell->SetRelativeTransform(Car); }
	// Yolcu hattın üstündedir: çevresindeki orman ve ray onunla gelir.
	PutWalker(FVector(Car.GetLocation().X, -Car.GetLocation().Y, 0.0) * FVector(0.01, 0.01, 1.0));
	WalkSpeed = FVector::ZeroVector;

	const bool bFree = !IsMenuUp();
	auto Ax = [&](const FKey& K) { const float V = bFree ? PC->GetInputAnalogKeyState(K) : 0.f; return FMath::Abs(V) > 0.14f ? V : 0.f; };
	auto Hit = [&](const FKey& K) { return bFree && PC->WasInputKeyJustPressed(K); };
	float Mx = 0.f, My = 0.f;
	if (bFree) { PC->GetInputMouseDelta(Mx, My); }
	RideLookYaw = FMath::Clamp(RideLookYaw + Mx * 1.4 + 95.0 * Dt * Ax(EKeys::Gamepad_RightX), -165.0, 165.0);
	RideLookPitch = FMath::Clamp(RideLookPitch + My * 1.4 + 70.0 * Dt * Ax(EKeys::Gamepad_RightY), -60.0, 45.0);
	const double Want = Hit(EKeys::A) || Hit(EKeys::Left) || Hit(EKeys::Gamepad_LeftShoulder) ? 1.0 : Hit(EKeys::D) || Hit(EKeys::Right) || Hit(EKeys::Gamepad_RightShoulder) ? -1.0 : RideSide;
	if (Want != RideSide) { RideSide = Want; RideLookYaw = -35.0 * Want; RideIn = 0.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Gicirti"), 0.16f, 1.4f); }      // karşı pencereye geçer

	// Gövde trenin hızlanmasını duyar: kalkışta geriye, frende öne yaslanır.
	const double Acc = Dt > 0.f ? (Tr.V - RideWas) / Dt : 0.0;
	RideWas = Tr.V;
	RideLeanV += (-30.0 * RideLean - 7.0 * RideLeanV - Acc * 1.4) * Dt;
	RideLean = FMath::Clamp(RideLean + RideLeanV * Dt, -0.12, 0.12);
	RideIn = FMath::Min(1.f, RideIn + Dt * 1.6f);
	const FTransform Base = RailCars[1]->GetComponentTransform();
	const double Shake = FMath::Min(Tr.V / RailCruise, 1.0) * 0.004;
	const FVector Eye = Base.TransformPosition(FVector(RideEye.X + RideLean, -RideEye.Y * RideSide + Shake * FMath::Sin(Clock * 7.1), RideEye.Z + Shake * FMath::PerlinNoise1D(Clock * 5.0)) * 100.0);
	const FRotator Look = (Base.GetRotation() * FRotator(RideLookPitch + RideLean * 40.0, RideLookYaw, 0.0).Quaternion()).Rotator();
	const float K = FMath::SmoothStep(0.f, 1.f, RideIn);
	Camera->SetWorldLocationAndRotation(FMath::Lerp(Camera->GetComponentLocation(), Eye, FMath::Max(K, 0.08f)), FQuat::Slerp(Camera->GetComponentQuat(), Look.Quaternion(), FMath::Max(K, 0.08f)));
	WalkYaw = Look.Yaw; WalkPitch = Look.Pitch;
	const bool bStop = Standing();
	if (UA9PadGuide::Wants(this))
	{
		UA9PadGuide::Offer(this, TEXT("Train"), {
			{ { EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder }, TEXT("A / D"), TEXT("Other window") },
			{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), bStop ? TEXT("Get off") : TEXT(""), bStop } }, 2);
	}
	if (bStop && RideIn > 0.9f && (Hit(EKeys::E) || Hit(EKeys::Gamepad_FaceButton_Left) || Hit(EKeys::Gamepad_FaceButton_Bottom))) { BoardTrain(false); }
}

FString AA9ExpeditionController::RailText(float K)
{
	if (K > 0.f) { Tr.bOut = false; Tr.Way = 1; Tr.Stops = 0; Tr.Wait = 0.0; Tr.V = RailCruise; Tr.S = K <= 1.f ? -250.0 : K; }      // sınama: treni K. metreye koyar; 1 = kasabadan girer, istasyonda durur
	if (K < -1.f) { Tr.bOut = false; Tr.Way = -1; Tr.Stops = 1; Tr.Wait = 0.0; Tr.V = RailCruise; Tr.S = -K; }         // ters yönde: kasabaya girer
	else if (K < 0.f) { Tr.Wait = FMath::Min(Tr.Wait, 0.5); }                          // beklemeyi bitirir
	const FVector Me = InTunnelFrame(WalkAt);
	double S, W;
	RailFind(Me.X, Me.Y, S, W);
	return FString::Printf(TEXT("HAT oyuncu %.1f / %.1f m, tren %s yer %.1f hiz %.2f yon %d durak %d bekleme %.0f, insan icin durdu %d, parca %d"), S, W, Tr.bOut ? TEXT("yok") : TEXT("var"), Tr.S, Tr.V, Tr.Way, Tr.Stops, Tr.Wait, Tr.bHalt ? 1 : 0, RailSet.Num());
}
