// A9ExpeditionLawn.cpp
// Oyuncunun ayağının dibindeki çimen: 0,8 m'lik öbeklerden bir ızgara oyuncuyla birlikte yürür. Öbek yalnız gerçekten çimen olan yere konur (yol, beton, kum, ev içi boş kalır).
// Izgara dönerek dolar: adım atınca yalnız yeni giren sıra hesaplanır, geri kalanı yerinde durur. Uzakta boyu malzemede sıfıra iner (Tools/a9_ot_kur.py).
// CVar: a9.Cimen 0|1

#include "Expedition/A9ExpeditionController.h"
#include "Expedition/A9BikeSim.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Lawn, Log, All);

namespace
{
	constexpr int32 LawnSide = 25, LawnAll = LawnSide * LawnSide, LawnBudget = 90;
	constexpr double LawnCell = 0.8;
	TAutoConsoleVariable<int32> CVarLawn(TEXT("a9.Cimen"), 1, TEXT("Oyuncunun çevresindeki canlı çimen"));
	int32 Around(int32 V) { const int32 M = V % LawnSide; return M < 0 ? M + LawnSide : M; }
	uint32 Mix(int32 I, int32 J) { uint32 H = static_cast<uint32>(I) * 374761393u + static_cast<uint32>(J) * 668265263u; H = (H ^ (H >> 13)) * 1274126177u; return H ^ (H >> 16); }
	/** Yerin kaba biçilme yüksekliği: 1 biçilmiş bahçe, 2'den çok yol kenarı ve boş tarla. */
	double Tall(double X, double Y)
	{
		const double Wave = 0.5 + 0.5 * FMath::Sin(X * 0.21 + 1.3 * FMath::Sin(Y * 0.17)) * FMath::Sin(Y * 0.26 + 0.8);
		if (A9Base::InTown(X, Y))
		{
			const FVector2D T = A9Base::TownIn(X, Y);
			const bool bYard = T.X > -108.0 && T.X < 160.0 && FMath::Abs(T.Y) < 34.0;
			return bYard ? 0.80 + 0.45 * Wave : 1.5 + 1.3 * Wave;
		}
		if (A9Base::InHome(X, Y)) { return 1.2 + 1.3 * Wave; }
		return 0.85 + 0.55 * Wave;
	}
	bool Grows(double X, double Y, double& Up)
	{
		int32 Kind = 0;
		Up = A9Base::BikeRoad(X, Y, Kind);
		return Kind == A9Bike::Grass && A9Base::WalkOpen(X, Y) && !A9Base::FutureRoof(X, Y) && !A9Base::InMayGarage(X, Y);      // döşemeden çimen çıkmaz
	}
}

void AA9ExpeditionController::BuildLawn()
{
	if (Lawn || bLawnFailed || !Tunnel) { return; }
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_OT_Cim.SM_OT_Cim"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { bLawnFailed = true; UE_LOG(LogA9Lawn, Error, TEXT("[A9] EKSIK MODEL: SM_OT_Cim")); return; }
	Lawn = NewObject<UInstancedStaticMeshComponent>(this);
	Lawn->SetMobility(EComponentMobility::Movable);
	Lawn->SetStaticMesh(M);
	Lawn->SetNumCustomDataFloats(2);
	Lawn->SetupAttachment(Tunnel);
	Lawn->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Lawn->SetGenerateOverlapEvents(false);
	Lawn->SetCastShadow(false);
	Lawn->bReceivesDecals = false;
	Lawn->SetBoundsScale(1.2f);
	Lawn->RegisterComponent();
	TArray<FTransform> None; None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), LawnAll);
	Lawn->AddInstances(None, false);
	LawnHas.Init(FIntPoint(MAX_int32, MAX_int32), LawnAll);
}

void AA9ExpeditionController::ClearLawn()
{
	if (Lawn) { Lawn->DestroyComponent(); Lawn = nullptr; }
	LawnHas.Reset();
}

void AA9ExpeditionController::TickLawn()
{
	const bool bWant = CVarLawn.GetValueOnGameThread() != 0 && !IsIndoors() && LiftSide < -1 && !bDriving;      // direksiyonda hızla giderken 10 m önde bitmesi göze batıyordu; yol kenarının kendi otu vardır
	if (!bWant) { if (Lawn && Lawn->IsVisible()) { Lawn->SetVisibility(false); } return; }
	BuildLawn();
	if (!Lawn) { return; }
	if (!Lawn->IsVisible()) { Lawn->SetVisibility(true); }
	const FVector Me = bDriving ? A9Base::CarAt() : bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	const int32 CX = FMath::RoundToInt32(Me.X / LawnCell), CY = FMath::RoundToInt32(Me.Y / LawnCell), Half = LawnSide / 2;
	int32 Left = LawnBudget; bool bMoved = false;
	for (int32 a = -Half; a <= Half && Left > 0; ++a)
	{
		for (int32 b = -Half; b <= Half && Left > 0; ++b)
		{
			const FIntPoint At(CX + a, CY + b);
			const int32 Id = Around(At.X) * LawnSide + Around(At.Y);
			if (LawnHas[Id] == At) { continue; }
			LawnHas[Id] = At; --Left; bMoved = true;
			const double X = At.X * LawnCell, Y = At.Y * LawnCell;
			double Up = 0.0, Corner = 0.0;
			bool bGrass = Grows(X, Y, Up);
			for (int32 k = 0; k < 4 && bGrass; ++k) { bGrass = Grows(X + (k & 1 ? 0.36 : -0.36), Y + (k & 2 ? 0.36 : -0.36), Corner) && FMath::Abs(Corner - Up) < 0.09; }
			const uint32 H = Mix(At.X, At.Y);
			LawnFull += bGrass ? 1 : 0;
			const double High = bGrass ? Tall(X, Y) * (0.88 + 0.24 * ((H >> 8) & 255) / 255.0) : 0.0;
			const FTransform T(FRotator(0.0, 90.0 * (H & 3), 0.0), FVector(X, -Y, Up - 0.004) * 100.0, bGrass ? FVector(1.04, 1.04, High) : FVector::ZeroVector);
			Lawn->UpdateInstanceTransform(Id, T, false, false, true);
			Lawn->SetCustomDataValue(Id, 0, static_cast<float>(High), false);
			Lawn->SetCustomDataValue(Id, 1, static_cast<float>(((H >> 16) & 255) / 255.0), false);
		}
	}
	if (!bMoved) { return; }
	Lawn->UpdateBounds();      // öbekler sıfır boyla kurulur: sınır burada yenilenmezse ekran kartı bütün çimeni eler
	Lawn->MarkRenderStateDirty();
	if (Left > 0 && !bLawnSaid) { bLawnSaid = true; UE_LOG(LogA9Lawn, Display, TEXT("[A9] CIMEN yer %.1f %.1f, dolu obek %d / %d"), Me.X, Me.Y, LawnFull, LawnAll); }
}
