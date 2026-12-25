// A9ExpeditionSilo.cpp : SILO-4, üssün yeraltındaki uzay aracı deposu. Yamaçtaki kapıdan yürüyerek ya da bisikletle girilir; raylı tünel kubbeye çıkar.
// Yalnız oyuncu içindeyken vardır: kapıda ekran kararırken kurulur, çıkarken silinir (4 GB kart). Kabuğun ışığı önceden hesaplıdır (Tools/a9_sl_pisir.py).
// Eksen: silonun kendisi, metre, sağ elli; sıfır kubbenin altı, +X tünel. Model: Tools/a9_sl_silo.py, örtüler: a9_sl_ortu.py.

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Silo, Log, All);

namespace
{
	const FVector SiloAt(-190.0, 150.0, A9Base::SiloFloor);                    // tünel ekseninde kubbenin ortası
	const FVector GateAt(150.0, 96.0, 0.0);                                    // yamaçtaki ağız, -X'e bakar
	constexpr double TubeX = 24.67, TubeLong = 70.0;                           // rayların başladığı yer ve tünelin boyu
	const FVector LanderAt(-1.8, 4.0, 1.15), CapsuleAt(-1.8, -5.2, 1.21);
	constexpr double LanderYaw = 200.0;
	FVector SiloUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	struct FRound { double X, Y, R; };
	/** Yolu kesen yuvarlaklar: araç gövdesi ve ayakları, kapsül, arabalar, variller. */
	const FRound Rounds[] = { { -1.8, 4.0, 2.5 }, { -6.6, 2.3, 0.6 }, { 0.0, -0.8, 0.6 }, { 3.0, 5.7, 0.6 }, { -3.5, 8.8, 0.6 }, { -1.8, -5.2, 2.1 }, { -5.4, 1.1, 0.8 }, { 1.6, 6.9, 0.8 }, { -0.2, -1.1, 0.8 },
		{ -13.0, -9.2, 0.6 }, { -9.5, 14.2, 0.6 }, { -3.0, -15.8, 0.6 }, { 9.5, -14.6, 0.6 }, { -16.6, 8.6, 0.6 }, { -13.6, 7.6, 0.85 }, { -18.3, 8.6, 0.8 }, { -18.9, -6.4, 0.4 }, { 12.9, 14.3, 0.8 }, { 13.0, -12.8, 1.2 } };
}

namespace A9Base
{
	bool InSilo(double X, double Y) { const double L = X - SiloAt.X, W = Y - SiloAt.Y; return L > -23.0 && L < TubeX + TubeLong + 2.0 && FMath::Abs(W) < 23.0; }
	double SiloUp(double X, double Y)
	{
		const double L = X - SiloAt.X, W = FMath::Abs(Y - SiloAt.Y);
		double Up = 0.0;
		if (L > -8.2 && L < 4.6 && W < 9.0) { Up = 1.15; }
		else if (L >= 4.6 && L < 6.35 && W < 0.8) { Up = 1.15 * (1.0 - (L - 4.6) / 1.75); }
		return SiloFloor + Up;
	}
	bool SiloFree(double X, double Y, double Grow)
	{
		const double L = X - SiloAt.X, W = Y - SiloAt.Y, A = FMath::Abs(W);
		if (L > TubeX - 0.2) { return L < TubeX + TubeLong - 0.2 && A < 2.75 - Grow; }
		if (L > 20.6 && A < 3.55 - Grow) { return true; }                            // kapı boğazı
		if (L * L + W * W > FMath::Square(20.9 - Grow)) { return false; }
		const bool bDeck = L > -8.0 + Grow && L < 4.4 - Grow && A < 8.8 - Grow, bSteps = L >= 4.4 - Grow && L < 6.5 && A < 0.75 - 0.5 * Grow;
		if (!bDeck && !bSteps && L > -9.0 - Grow && L < 5.5 + Grow && A < 9.8 + Grow) { return false; }       // çukur
		if (!bSteps && L >= 5.4 && L < 6.4 + Grow && A < 0.85 + Grow) { return false; }                       // basamağın yanı
		for (const FRound& R : Rounds) { if (FMath::Square(L - R.X) + FMath::Square(W - R.Y) < FMath::Square(R.R + Grow)) { return false; } }
		return true;
	}
}

void AA9ExpeditionController::BuildSilo()
{
	if (Silo.Num() || !Tunnel) { return; }
	auto Add = [&](const FString& Path, const FVector& At, double Yaw)
	{
		UStaticMeshComponent* C = AddMesh(Path, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), SiloUe(SiloAt + At)), false);
		Silo.Add(C);
		return C;
	};
	const FString Dir = TEXT("/Game/Aether9/EarthSide/Meshes/");
	Add(Dir + TEXT("SM_SL_Kabuk"), FVector::ZeroVector, 0.0);
	Add(Dir + TEXT("SM_SL_Demir"), FVector::ZeroVector, 0.0);
	for (int32 i = 0; i < 5; ++i) { Add(Dir + TEXT("SM_SL_Tunel"), FVector(TubeX + 14.0 * i, 0.0, 0.0), 0.0); }
	Add(Dir + TEXT("SM_SL_Son"), FVector(TubeX + TubeLong, 0.0, 0.0), 0.0);
	// Depodaki araçlar oyunun gerçek araçlarıdır; onları yalnız kendi kanalındaki iki lamba aydınlatır, dışarının güneşi girmez.
	TArray<UStaticMeshComponent*> Craft2;
	Craft2.Add(Add(TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_LM_Cikis"), LanderAt, LanderYaw));
	Craft2.Add(Add(TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_LM_Alt"), LanderAt, LanderYaw));
	for (const TCHAR* L : { TEXT("On"), TEXT("Arka"), TEXT("Sol"), TEXT("Sag") }) { Craft2.Add(Add(FString(TEXT("/Game/_Project/Exterior/LM/SM_A9_LM_Bacak_")) + L, LanderAt, LanderYaw)); }
	Craft2.Add(Add(TEXT("/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_Kapsul"), CapsuleAt, 0.0));
	for (UStaticMeshComponent* C : Craft2) { C->SetLightingChannels(false, false, true); C->SetCastShadow(true); }
	const FVector Lamp[] = { FVector(-6.5, 7.2, 11.1), FVector(-6.5, -7.2, 11.1), FVector(5.4, 5.6, 11.9), FVector(5.4, -5.6, 11.9), FVector(-14.5, 0.0, 12.3) };
	for (int32 i = 0; i < UE_ARRAY_COUNT(Lamp); ++i)
	{
		USpotLightComponent* L = NewObject<USpotLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Tunnel);
		L->SetRelativeLocationAndRotation(SiloUe(SiloAt + Lamp[i]), FRotator(-90.0, 0.0, 0.0));
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(62000.f);
		L->SetLightColor(FLinearColor(1.f, 0.78f, 0.52f));
		L->SetAttenuationRadius(2200.f);
		L->SetOuterConeAngle(78.f);
		L->SetInnerConeAngle(30.f);
		L->SetSourceRadius(30.f);
		L->SetCastShadows(i < 2);
		L->LightingChannels.bChannel0 = false;
		L->LightingChannels.bChannel2 = true;
		L->RegisterComponent();
		SiloLamp.Add(L);
	}
	if (!SiloLoop) { SiloLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kubbe")); }
	UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO kuruldu, %d parça"), Silo.Num());
}

void AA9ExpeditionController::ClearSilo()
{
	for (UStaticMeshComponent* C : Silo) { if (C) { C->DestroyComponent(); } }
	Silo.Reset();
	for (USpotLightComponent* L : SiloLamp) { if (L) { L->DestroyComponent(); } }
	SiloLamp.Reset();
	if (SiloLoop) { SiloLoop->Stop(); SiloLoop->DestroyComponent(); SiloLoop = nullptr; }
	SiloMove = 0.f;
}

/** Kapıdan geçiş: kararır, silo kurulur ya da silinir, oyuncu (bisikletteyse bisikletiyle) öbür tarafta belirir. */
void AA9ExpeditionController::PassSilo(bool bDown)
{
	if (bDown) { BuildSilo(); } else { ClearSilo(); }
	const FVector At = bDown ? SiloAt + FVector(TubeX + TubeLong - 2.6, 0.0, 0.0) : GateAt + FVector(-3.4, 0.0, 0.0);
	if (bBike)
	{
		BikeNow.X = At.X + (bDown ? -1.2 : -0.9); BikeNow.Y = At.Y; BikeNow.Yaw = UE_DOUBLE_PI; BikeNow.Lean = BikeNow.Steer = BikeNow.LeanRate = BikeNow.SteerRate = 0.0; BikeNow.bReady = false;
		PoseBike(0.f);
	}
	else
	{
		PutWalker(At);
		WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - 180.0));
		WalkPitch = 0.f;
		WalkSpeed = FVector::ZeroVector;
	}
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Kapi"), 0.55f, bDown ? 1.f : 1.12f);
	UE_LOG(LogA9Silo, Display, TEXT("[A9] SILO %s, bisiklet %d"), bDown ? TEXT("içeri") : TEXT("dışarı"), bBike ? 1 : 0);
}

void AA9ExpeditionController::TickSilo(float Dt)
{
	if (SiloLoop) { SiloLoop->SetVolumeMultiplier(0.55f); }
	const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	if (SiloMove > 0.f)
	{
		SiloMove -= Dt;
		if (SiloMove <= 0.f) { SiloMove = 0.f; PassSilo(bSiloDown); Fade(1.f, 0.f, 1.4f); }
		return;
	}
	if (bDriving || bCrane) { return; }
	const bool bGate = FMath::Abs(Me.Y - GateAt.Y) < 1.6 && Me.X > GateAt.X + 0.35 && Me.X < GateAt.X + 2.4;
	const bool bEnd = A9Base::InSilo(Me.X, Me.Y) && Me.X - SiloAt.X > TubeX + TubeLong - 1.15;
	if (!bGate && !bEnd) { return; }
	bSiloDown = bGate;
	SiloMove = 0.75f;
	Fade(0.f, 1.f, 0.6f);
}
