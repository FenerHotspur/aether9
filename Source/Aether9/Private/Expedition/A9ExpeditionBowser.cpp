// A9ExpeditionBowser.cpp : MAY'ın asıl işi. Helikopterin yanına çek, in, dolabın önünde bir kez E: toprak kablosu takılır, hortum makaradan çözülür, vana açılır, JP-4 akar.
// Dolunca ağız kendiliğinden atar; istediğin an E ile kesersin, hortum makaraya sarılır. Araç ya da helikopter yerinden oynarsa akış durur.
// Akış dakikada 60 galon (3,79 L/s): basınçsız tabanca ile dönemin tankeri. JP-4 0,77 kg/L. Alınan litre MAY'ın deposundan düşer, helikopterin göstergesi aynı kilogramı okur.

#include "Expedition/A9ExpeditionController.h"

#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Bowser, Log, All);

namespace
{
	constexpr double LoadFull = 5300.0, Litres = 3.785, Jp4 = 0.77, HoseMost = 11.0, FuelFull = 640.0, Unroll = 3.2, ClipFor = 0.7;
	constexpr int32 Links = 36;
	const FVector ReelAt(-2.80, 1.18, 0.93), FillAt(-1.15, -1.22, 1.72);      // MAY ekseninde makara (iki yanda); helikopter ekseninde sağ arka dolum ağzı
	struct FBowser { double Load = LoadFull, Given = 0.0, Out = 0.0, Since = 0.0, Side = 1.0; bool bOn = false, bFlow = false; FVector May = FVector::ZeroVector, Heli = FVector::ZeroVector; } Bw;
	FVector MayPoint(const FVector& L) { const FVector T = A9Base::MayAt(); return T + FRotator(0.0, A9Base::MayFacing(), 0.0).RotateVector(L); }
}

/** Dolum ağzı, tünel ekseninde (m). */
FVector AA9ExpeditionController::FuelMouth() const
{
	return FVector(HeliNow.X, HeliNow.Y, HeliNow.Z) + FRotator(0.0, FMath::RadiansToDegrees(HeliNow.Yaw), 0.0).RotateVector(FillAt);
}

/** Oyuncu MAY'ın pompa dolabının önünde mi, helikopter hortumun yettiği yerde mi? */
bool AA9ExpeditionController::NearBowser() const
{
	if (!bWalk || bDriving || bBike || bHeli || !Heli.Frame || IsIndoors() || LiftSide >= -1) { return false; }
	const FVector Me = InTunnelFrame(WalkAt);
	const FVector L = FRotator(0.0, A9Base::MayFacing(), 0.0).UnrotateVector(Me - A9Base::MayAt());
	if (L.X < -3.7 || L.X > -1.5 || FMath::Abs(L.Y) < 1.15 || FMath::Abs(L.Y) > 2.9) { return false; }
	if (Bw.bOn) { return true; }
	const double Side = L.Y > 0.0 ? 1.0 : -1.0;
	return !HeliNow.bRun && HeliNow.Rotor < 0.05 && HeliNow.Fuel < FuelFull - 4.0 && Bw.Load > 1.0 && FVector::Dist(MayPoint(FVector(ReelAt.X, ReelAt.Y * Side, ReelAt.Z)), FuelMouth()) < HoseMost;
}

FString AA9ExpeditionController::BowserUse() const { return NearBowser() ? FString(Bw.bOn ? TEXT("Close the valve") : TEXT("Fuel the helicopter")) : FString(); }

bool AA9ExpeditionController::UseBowser()
{
	if (!NearBowser()) { return false; }
	if (Bw.bOn) { StopBowser(TEXT("elle")); return true; }
	const FVector L = FRotator(0.0, A9Base::MayFacing(), 0.0).UnrotateVector(InTunnelFrame(WalkAt) - A9Base::MayAt());
	Bw.bOn = true; Bw.bFlow = false; Bw.Since = 0.0; Bw.Given = 0.0; Bw.Side = L.Y > 0.0 ? 1.0 : -1.0;
	Bw.May = A9Base::MayAt(); Bw.Heli = FVector(HeliNow.X, HeliNow.Y, HeliNow.Z);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.35f, 1.5f);      // toprak kablosu: yakıttan önce statik boşalır
	UE_LOG(LogA9Bowser, Display, TEXT("[A9] MAY hortum acildi, %s"), *BowserText());
	return true;
}

void AA9ExpeditionController::StopBowser(const TCHAR* Why)
{
	if (!Bw.bOn) { return; }
	Bw.bOn = Bw.bFlow = false;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Vana"), 0.6f, 0.92f);
	UE_LOG(LogA9Bowser, Display, TEXT("[A9] MAY vana kapandi (%s), %s"), Why, *BowserText());
}

void AA9ExpeditionController::TickBowser(float Dt)
{
	if (!Tunnel) { return; }
	const FVector Me = bDriving ? A9Base::CarAt() : InTunnelFrame(WalkAt);
	const double Far = FVector::Dist2D(Me, A9Base::MayAt());
	if (Bw.bOn)
	{
		Bw.Since += Dt;
		if (!Heli.Frame || bHeli || HeliNow.bRun) { StopBowser(TEXT("helikopter")); }
		else if (FVector::Dist2D(Bw.May, A9Base::MayAt()) > 0.25 || FVector::Dist2D(Bw.Heli, FVector(HeliNow.X, HeliNow.Y, 0.0)) > 0.25) { StopBowser(TEXT("yerinden oynadi")); }
		else if (Bw.Since > ClipFor)
		{
			Bw.Out = FMath::Min(Bw.Out + Dt / Unroll, 1.0);
			if (Bw.Out >= 1.0 && !Bw.bFlow) { Bw.bFlow = true; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Vana"), 0.7f); }
		}
	}
	else if (Bw.Out > 0.0) { Bw.Out = FMath::Max(Bw.Out - Dt / Unroll, 0.0); }
	if (Bw.bFlow)
	{
		const double Give = FMath::Min3(Litres * Dt, Bw.Load, (FuelFull - HeliNow.Fuel) / Jp4);
		Bw.Load -= Give; Bw.Given += Give; HeliNow.Fuel += Give * Jp4;
		if (HeliNow.Fuel >= FuelFull - 0.01) { StopBowser(TEXT("dolu")); }
		else if (Bw.Load <= 0.01) { StopBowser(TEXT("tanker bos")); }
	}

	// ---- hortum: makaradan dolum ağzına; ortası yere yatar
	if (Bw.Out <= 0.0 && !BowserHose) { return; }
	if (!BowserHose)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Hortum.SM_DV_Hortum"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Bowser, Error, TEXT("[A9] EKSIK MODEL: SM_DV_Hortum")); Bw.bOn = Bw.bFlow = false; Bw.Out = 0.0; return; }
		BowserHose = NewObject<UInstancedStaticMeshComponent>(this);
		BowserHose->SetMobility(EComponentMobility::Movable);
		BowserHose->SetStaticMesh(M);
		BowserHose->SetupAttachment(Tunnel);
		BowserHose->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		BowserHose->RegisterComponent();
		BowserNozzle = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Tabanca"), Tunnel, FTransform::Identity, true);
		if (!BowserNozzle) { UE_LOG(LogA9Bowser, Error, TEXT("[A9] EKSIK MODEL: SM_DV_Tabanca")); }
		BowserLoop[0] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Makara"));
		BowserLoop[1] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_MY_Pompa"));
		BowserDrawn = -1.0;
	}
	if (!FMath::IsNearlyEqual(BowserDrawn, Bw.Out, 1e-4))
	{
		BowserDrawn = Bw.Out;
		const FVector A = MayPoint(FVector(ReelAt.X, ReelAt.Y * Bw.Side, ReelAt.Z)), Mouth = FuelMouth();
		const FVector Side = FVector(Mouth.Y - A.Y, A.X - Mouth.X, 0.0).GetSafeNormal();
		auto At = [&](double T)
		{
			FVector P = FMath::Lerp(A, Mouth, T) + Side * 0.55 * FMath::Sin(UE_DOUBLE_PI * T);
			const double Bare = A9Base::GroundUp(P.X, P.Y), Ground = (FMath::Abs(HeliNow.Z - Bare) < 0.6 ? FMath::Max(Bare, HeliNow.Z) : Bare) + 0.045;      // pistin betonu çimden yüksektir
			// Uçlarda dik iner, arada yerde yatar.
			const double Down = FMath::SmoothStep(-0.04, 0.24, T) * (1.0 - FMath::SmoothStep(0.70, 1.05, T));
			P.Z = FMath::Max(FMath::Lerp(P.Z, Ground, Down), Ground);
			return FVector(P.X, -P.Y, P.Z) * 100.0;
		};
		TArray<FTransform> All;
		for (int32 i = 0; i < Links; ++i)
		{
			const double T0 = static_cast<double>(i) / Links, T1 = FMath::Min((i + 1.0) / Links, Bw.Out);
			if (T0 >= Bw.Out) { break; }
			const FVector P = At(T0), Q = At(T1);
			All.Emplace((Q - P).Rotation(), P, FVector((Q - P).Size() / 100.0 + 0.004, 1.7, 1.7));
		}
		BowserHose->ClearInstances();
		if (All.Num()) { BowserHose->AddInstances(All, false); }
		if (BowserNozzle)
		{
			BowserNozzle->SetVisibility(Bw.Out > 0.02);
			const FVector End = At(Bw.Out), To = (FVector(HeliNow.X, -HeliNow.Y, 0.0) * 100.0 - End).GetSafeNormal2D();
			BowserNozzle->SetRelativeLocationAndRotation(End - To * 12.0, To.Rotation() + FRotator(-10.0, 0.0, 0.0));
		}
	}
	const float Near = !bWalk || WhichRoom() >= 0 ? 0.f : static_cast<float>(1.0 / (1.0 + Far * Far / 40.0));
	const bool bReel = Bw.Out > 0.0 && Bw.Out < 1.0;
	if (BowserLoop[0]) { BowserLoop[0]->SetVolumeMultiplier(FMath::Max(bReel ? 0.55f * Near : 0.f, 0.001f)); BowserLoop[0]->SetPitchMultiplier(Bw.bOn ? 1.f : 1.12f); }
	BowserPump = FMath::FInterpTo(BowserPump, Bw.bFlow ? 1.f : 0.f, Dt, Bw.bFlow ? 1.6f : 2.6f);
	if (BowserLoop[1]) { BowserLoop[1]->SetVolumeMultiplier(FMath::Max(0.6f * Near * BowserPump, 0.001f)); BowserLoop[1]->SetPitchMultiplier(0.55f + 0.45f * BowserPump); }
	if (Bw.Out <= 0.0 && !Bw.bOn && BowserPump < 0.02f) { ClearBowser(); }
}

void AA9ExpeditionController::ClearBowser()
{
	if (BowserHose) { BowserHose->DestroyComponent(); BowserHose = nullptr; }
	if (BowserNozzle) { BowserNozzle->DestroyComponent(); BowserNozzle = nullptr; }
	for (TObjectPtr<UAudioComponent>& L : BowserLoop) { if (L) { L->Stop(); L->DestroyComponent(); L = nullptr; } }
	Bw.bOn = Bw.bFlow = false; Bw.Out = 0.0; BowserPump = 0.f;
}

/** a9.Sefer yakit [kg]: sınama için helikopterin yakıtını düşürür ve durumu yazar. */
FString AA9ExpeditionController::BowserText(float Kg)
{
	if (Kg > 0.f) { HeliNow.Fuel = FMath::Clamp(static_cast<double>(Kg), 1.0, FuelFull); }
	return FString::Printf(TEXT("YAKIT helikopter %.1f kg, MAY %.0f L, verilen %.1f L, hortum %.2f, akis %d, yakin %d, uzaklik %.1f m"), HeliNow.Fuel, Bw.Load, Bw.Given, Bw.Out, Bw.bFlow ? 1 : 0, NearBowser() ? 1 : 0,
		FMath::Min(FVector::Dist(MayPoint(ReelAt), FuelMouth()), FVector::Dist(MayPoint(FVector(ReelAt.X, -ReelAt.Y, ReelAt.Z)), FuelMouth())));
}
