// A9ExpeditionTown.cpp : Port Halcyon, üsle Thomas'ın evi arasındaki kurgu kasaba (Documentation/SEHIR_PLANI.md). Şimdilik ana cadde: yedi tür binadan dokuz yapı.
// Ev gibi ayrı bölgedir: girilince kurulur, çıkılınca kaldırılır. Modeller: Tools/a9_kb_bina.py, a9_kb_sokak.py; ağaçlar Tools/a9_ev_tarla.py.
// Kasabanın ekseni, metre, sağ elli: +X üsten eve doğru, +Y sol, cadde y = 0. Tünel ekseninde Y > 10000'de durur (InHome bölgesinin içinde).

#include "Expedition/A9ExpeditionController.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9BikeSim.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Town, Log, All);

namespace
{
	const FVector2D TownC(200.0, 12000.0);
	const TCHAR* const TownDir = TEXT("/Game/Aether9/EarthSide/Meshes/");
	FTransform TownPlace(double X, double Y, double Turn = 0.0, double Up = 0.0)
	{
		const FVector P = A9Base::TownOut(X, Y, Up);
		return FTransform(FRotator(0.0, -(90.0 + Turn), 0.0), FVector(P.X, -P.Y, P.Z) * 100.0);
	}
	struct FTownPiece { const TCHAR* Mesh; double X, Y, Z, Turn; bool bShadow; float Cull; };
	// Binanın ön yüzü y = 0'da ve -Y'ye bakar: soldakiler olduğu gibi, sağdakiler 180 derece dönük
	const FTownPiece TownPieces[] = {
		{ TEXT("SM_KB_Yol"), 0.0, 0.0, 0.0, 0.0, false, 0.f }, { TEXT("SM_KB_Esya"), 0.0, 0.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_EV_Kasaba"), 0.0, 0.0, 0.0, 0.0, false, 0.f }, { TEXT("SM_KB_Kir"), 0.0, 0.0, 0.0, 0.0, false, 0.f },
		{ TEXT("SM_KB_Bakkal"), 20.0, 13.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_DukA"), 36.0, 10.45, 0.01, 0.0, true, 0.f }, { TEXT("SM_KB_DukB"), 48.0, 10.45, 0.01, 0.0, true, 0.f },
		{ TEXT("SM_KB_Lokanta"), 67.0, 14.0, 0.0, 0.0, true, 0.f }, { TEXT("SM_KB_Motel"), 93.0, 19.0, 0.0, 0.0, true, 0.f },
		{ TEXT("SM_KB_Tamir"), 28.0, -14.0, 0.0, 180.0, true, 0.f }, { TEXT("SM_KB_Benzin"), 48.0, -21.0, 0.0, 180.0, true, 0.f },
		{ TEXT("SM_KB_DukB"), 72.0, -10.45, 0.01, 180.0, true, 0.f }, { TEXT("SM_KB_DukA"), 83.5, -10.45, 0.01, 180.0, true, 0.f },
		{ TEXT("SM_DV_TbGeneral"), 20.0, 12.98, 4.72, 0.0, false, 16000.f }, { TEXT("SM_DV_TbHardware"), 36.0, 10.42, 3.68, 0.0, false, 16000.f }, { TEXT("SM_DV_TbBait"), 48.0, 10.42, 3.92, 0.0, false, 16000.f },
		{ TEXT("SM_DV_TbDiner"), 67.0, 14.35, 4.36, 0.0, false, 16000.f }, { TEXT("SM_DV_TbMotel"), 79.6, 13.2, 0.0, 0.0, true, 26000.f }, { TEXT("SM_DV_TbAuto"), 28.0, -13.96, 5.62, 180.0, false, 16000.f },
		{ TEXT("SM_TN_Van"), 24.5, -17.6, 0.02, 90.0, true, 12000.f } };
	struct FTownBlock { double X0, X1, Y0, Y1; };
	const FTownBlock TownSolid[] = {
		{ 15.9, 24.1, 10.4, 23.2 }, { 31.2, 40.8, 10.45, 19.5 }, { 44.0, 52.0, 10.45, 19.5 }, { 61.3, 72.7, 13.95, 20.6 }, { 80.9, 105.2, 18.95, 24.3 },
		{ 21.5, 34.5, -24.1, -18.9 }, { 26.8, 29.2, -19.0, -13.9 }, { 21.4, 23.1, -19.0, -13.9 }, { 33.0, 34.6, -19.0, -13.9 }, { 44.3, 51.7, -26.6, -20.95 }, { 68.0, 76.0, -19.5, -10.45 }, { 78.7, 88.3, -19.5, -10.45 },
		{ 53.9, 54.9, 9.4, 10.4 }, { 46.2, 47.0, -15.8, -15.0 }, { 49.0, 49.8, -15.8, -15.0 }, { 44.3, 44.5, -15.5, -15.3 }, { 51.5, 51.7, -15.5, -15.3 }, { 76.8, 82.4, 13.0, 14.4 }, { 41.3, 41.9, 8.0, 8.6 }, { 22.6, 26.4, -20.6, -15.0 } };
	// Park etmiş arabalar: yer, yön (0 = eve doğru), boya
	struct FTownCar { double X, Y, Yaw; int32 Paint; };
	const FTownCar TownParked[] = { { 13.0, 6.1, 180.0, 2 }, { 39.0, 6.1, 180.0, 5 }, { 57.5, 6.1, 180.0, 0 }, { 74.0, -6.1, 0.0, 3 }, { 92.0, -6.1, 0.0, 1 }, { 62.6, 11.4, 90.0, 4 }, { 73.6, 12.6, 95.0, 6 }, { 85.0, 14.6, 90.0, 1 }, { 97.0, 14.4, 88.0, 2 }, { 101.2, 14.7, 91.0, 5 }, { 40.6, -24.0, 70.0, 7 } };
	const double TownPole[][3] = { { 2.0, 5.7, 0.0 }, { 42.4, 5.7, 0.0 }, { 64.0, 5.7, 0.0 }, { 96.0, 5.7, 0.0 }, { 16.0, -5.7, 0.0 }, { 49.0, -5.7, 0.0 }, { 80.0, -5.7, 0.0 }, { 110.0, -5.7, 0.0 } };
}

namespace A9Base
{
	bool InTown(double X, double Y) { return Y > 10000.0; }
	FVector TownOut(double X, double Y, double Up) { return FVector(TownC.X - Y, TownC.Y + X, Up); }
	FVector2D TownIn(double X, double Y) { return FVector2D(Y - TownC.Y, TownC.X - X); }
	double TownUp(double X, double Y)
	{
		const FVector2D T = TownIn(X, Y);
		const double A = FMath::Abs(T.Y);
		if (A < 4.5) { return A < 3.2 ? FMath::Lerp(0.10, 0.05, A / 3.2) : FMath::Lerp(0.05, 0.02, (A - 3.2) / 1.3); }
		if (T.X > -6.0 && T.X < 126.0) { return A < 7.6 ? 0.02 : (A < 7.9 ? FMath::Lerp(0.02, 0.12, (A - 7.6) / 0.3) : (A < 10.3 ? 0.12 : 0.0)); }
		return FMath::Lerp(0.02, -0.03, FMath::Clamp((A - 4.5) / 5.8, 0.0, 1.0));
	}
	bool TownFree(double X, double Y, double Grow)
	{
		const FVector2D T = TownIn(X, Y);
		if (T.X < -162.0 || T.X > 268.0 || FMath::Abs(T.Y) > (T.X > -10.0 && T.X < 130.0 ? 34.0 : 9.0) - Grow) { return false; }
		for (const FTownBlock& B : TownSolid) { if (T.X > B.X0 - Grow && T.X < B.X1 + Grow && T.Y > B.Y0 - Grow && T.Y < B.Y1 + Grow) { return false; } }
		for (const FTownCar& C : TownParked)
		{
			const FVector2D L = (T - FVector2D(C.X, C.Y)).GetRotated(-C.Yaw);
			if (L.X > -4.6 - Grow && L.X < 1.3 + Grow && FMath::Abs(L.Y) < 0.95 + Grow) { return false; }
		}
		for (const double (&P)[3] : TownPole) { if (FMath::Abs(T.X - P[0]) < 0.17 + Grow && FMath::Abs(T.Y - FMath::Sign(P[1]) * 8.25) < 0.17 + Grow) { return false; } }
		return true;
	}
	int TownKind(double X, double Y)
	{
		const FVector2D T = TownIn(X, Y);
		const double A = FMath::Abs(T.Y);
		if (A < 4.5 || (T.X > -6.0 && T.X < 126.0 && A < 10.3)) { return A9Bike::Asphalt; }
		return T.X > 9.0 && T.X < 121.0 && A < 33.0 ? A9Bike::Gravel : A9Bike::Grass;
	}
	bool TownRoadAt(double X, double Y) { const FVector2D T = TownIn(X, Y); return FMath::Abs(T.Y) < (T.X > -6.0 && T.X < 126.0 ? 7.6 : 4.5); }
}

bool AA9ExpeditionController::AtTown() const { return TownPart.Num() > 0; }

void AA9ExpeditionController::BuildTown()
{
	if (TownPart.Num() || !Tunnel) { return; }
	for (const FTownPiece& P : TownPieces)
	{
		UStaticMeshComponent* C = AddMesh(FString(TownDir) + P.Mesh, Tunnel, TownPlace(P.X, P.Y, P.Turn, P.Z), P.bShadow);
		if (!C) { UE_LOG(LogA9Town, Error, TEXT("[A9] EKSIK MODEL: %s"), P.Mesh); continue; }
		if (P.Cull > 0.f) { C->SetCullDistance(P.Cull); }
		TownPart.Add(C);
	}
	if (UStaticMesh* CarMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Vagon.SM_DV_Vagon"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		TownCars = NewObject<UInstancedStaticMeshComponent>(this);
		TownCars->SetMobility(EComponentMobility::Movable);
		TownCars->SetStaticMesh(CarMesh);
		TownCars->SetNumCustomDataFloats(1);
		TownCars->SetupAttachment(Tunnel);
		TownCars->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		TownCars->SetCastShadow(true);
		TownCars->RegisterComponent();
		for (const FTownCar& C : TownParked) { TownCars->SetCustomDataValue(TownCars->AddInstance(TownPlace(C.X, C.Y, C.Yaw, 0.03)), 0, static_cast<float>(C.Paint), true); }
	}
	// Sokak lambaları: gölgesiz, yalnız karanlıkta yanar
	for (const double (&P)[3] : TownPole)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Tunnel);
		L->SetRelativeLocation(TownPlace(P[0], P[1], 0.0, 7.0).GetLocation());
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(0.f);
		L->SetLightColor(FLinearColor(1.f, 0.70f, 0.40f));
		L->SetAttenuationRadius(1700.f);
		L->SetSourceRadius(14.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		TownLamp.Add(L);
	}
	UE_LOG(LogA9Town, Display, TEXT("[A9] KASABA kuruldu, %d parca"), TownPart.Num());
}

void AA9ExpeditionController::ClearTown()
{
	for (UStaticMeshComponent* C : TownPart) { if (C) { C->DestroyComponent(); } }
	TownPart.Reset();
	for (UPointLightComponent* L : TownLamp) { if (L) { L->DestroyComponent(); } }
	TownLamp.Reset();
	if (TownCars) { TownCars->DestroyComponent(); TownCars = nullptr; }
}

void AA9ExpeditionController::TickTown(float Dt)
{
	const float Glow = FMath::SmoothStep(0.30f, 0.60f, Dawn);
	for (UPointLightComponent* L : TownLamp) { if (L) { L->SetIntensity(Glow * 70000.f); } }
}

FString AA9ExpeditionController::TownText() const
{
	const FVector Me = bDriving ? A9Base::CarAt() : bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	const FVector2D T = A9Base::TownIn(Me.X, Me.Y);
	return FString::Printf(TEXT("KASABA %d yer %.2f %.2f zemin %.2f serbest %d arac %d"), AtTown() ? 1 : 0, T.X, T.Y, A9Base::GroundUp(Me.X, Me.Y), A9Base::TownFree(Me.X, Me.Y, 0.28) ? 1 : 0, bDriving ? 1 : 0);
}

/** Sınama: kasabada bir yere koyar; yüzü eve dönük. */
void AA9ExpeditionController::PutInTown(double X, double Y)
{
	BuildTown();
	const FVector At = A9Base::TownOut(X, Y);
	if (bDriving) { A9Base::CarAt() = FVector(At.X, At.Y, 0.0); A9Base::CarYaw() = 90.0; DriveV = 0.0; WalkAt = A9Base::FromBase(A9Base::CarAt()); }
	else { PutWalker(FVector(At.X, At.Y, 0.0)); WalkYaw = 170.f; WalkPitch = 0.f; }
}
