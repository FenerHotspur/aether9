// A9ExpeditionPump.cpp : motor havuzunun benzin pompası (Tools/a9_dv_pompa.py). Aracı yanına çek, in, E'yi basılı tut: hortum depoya uzanır, saat döner, her galonda zil çalar.
// Akış dakikada 10 galon (37,9 L): o yılların pompası. Depolar gerçektir: göstergedeki ibre aynı litreyi okur (A9ExpeditionWalk.cpp Tank).

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Pump, Log, All);

namespace
{
	constexpr double PumpX = 72.0, PumpY = -45.6, PumpFace = -90.0, HoseReach = 3.9, Flow = 37.85 / 60.0, Gallon = 3.785;
	constexpr int32 HoseN = 16;
	/** Pompa ekseninden tünel ekseninin UE yerine (cm). */
	FVector PumpUe(const FVector& L) { const double A = FMath::DegreesToRadians(PumpFace); return FVector(PumpX + L.X * FMath::Cos(A) - L.Y * FMath::Sin(A), -(PumpY + L.X * FMath::Sin(A) + L.Y * FMath::Cos(A)), L.Z + A9Base::GroundUp(PumpX, PumpY)) * 100.0; }
	const FVector HookAt(0.02, -0.34, 1.06), HoseFrom(0.20, -0.30, 0.10);
}

bool AA9ExpeditionController::NearPump() const
{
	if (!bWalk || bDriving || bBike || IsIndoors() || LiftSide >= -1) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	FVector Cap;
	const FVector2D To = FVector2D(PumpX, PumpY) - FVector2D(L);
	const FVector Look = Camera && Tunnel ? Tunnel->GetComponentTransform().InverseTransformVectorNoScale(Camera->GetForwardVector()) : FVector::ForwardVector;
	return To.Size() < 2.6 && FVector2D::DotProduct(To.GetSafeNormal(), FVector2D(Look.X, -Look.Y).GetSafeNormal()) > 0.55 && A9Base::RideBy(PumpX, PumpY, HoseReach, Cap) >= 0;
}

void AA9ExpeditionController::ClearPump()
{
	for (UStaticMeshComponent* C : PumpParts) { if (C) { C->DestroyComponent(); } }
	PumpParts.Reset();
	if (PumpHose) { PumpHose->DestroyComponent(); PumpHose = nullptr; }
	if (PumpSound) { PumpSound->Stop(); PumpSound->DestroyComponent(); PumpSound = nullptr; }
	bPumping = false;
}

void AA9ExpeditionController::TickPump(float Dt)
{
	if (!Tunnel) { return; }
	const FVector Me = InTunnelFrame(WalkAt);
	const double Far = FVector2D::Distance(FVector2D(Me), FVector2D(PumpX, PumpY));
	if (!PumpParts.Num())
	{
		if (Far > 150.0) { return; }
		for (const TCHAR* N : { TEXT("Pompa"), TEXT("Tabanca"), TEXT("PompaIbre") })
		{
			UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_")) + N, Tunnel, FTransform::Identity, true);
			if (!C) { UE_LOG(LogA9Pump, Error, TEXT("[A9] EKSIK MODEL: SM_DV_%s"), N); }
			PumpParts.Add(C);
		}
		if (PumpParts[0]) { PumpParts[0]->SetRelativeLocationAndRotation(PumpUe(FVector::ZeroVector), FRotator(0.0, -PumpFace, 0.0)); }
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	FVector Cap = FVector::ZeroVector;
	const int32 Ride = NearPump() ? A9Base::RideBy(PumpX, PumpY, HoseReach, Cap) : -1;
	double Full = 1.0;
	const double Has = A9Base::RideTank(Ride, 0.0, &Full);
	const bool bHold = PumpTest > 0 || (PC && !IsMenuUp() && (PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom)));
	const bool bWant = Ride >= 0 && bHold && Has < Full - 0.02 && A9Base::ClientStock(5) > 0.05;      // pompanın altındaki depoyu MAY doldurur
	if (bWant != bPumping)
	{
		bPumping = bWant;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_PM_Tetik"), 0.8f, bWant ? 1.f : 0.85f);
		if (bWant)
		{
			PumpGallons = 0.0;
			if (!PumpHose)
			{
				if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Hortum.SM_DV_Hortum"), nullptr, LOAD_NoWarn | LOAD_Quiet))
				{
					PumpHose = NewObject<UInstancedStaticMeshComponent>(this);
					PumpHose->SetMobility(EComponentMobility::Movable);
					PumpHose->SetStaticMesh(M);
					PumpHose->SetupAttachment(Tunnel);
					PumpHose->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					PumpHose->SetCastShadow(false);
					PumpHose->RegisterComponent();
				}
				else { UE_LOG(LogA9Pump, Error, TEXT("[A9] EKSIK MODEL: SM_DV_Hortum")); }
			}
			if (PumpHose)
			{
				// Hortum iki ucundan sarkar, ortası yere yatar.
				PumpHose->ClearInstances();
				const FVector A = PumpUe(HoseFrom), B = FVector(Cap.X, -Cap.Y, Cap.Z) * 100.0;
				const double Floor = A9Base::GroundUp(PumpX, PumpY) * 100.0 + 3.0;
				auto At = [&](double T) { FVector P = FMath::Lerp(A, B, T); P.Z = FMath::Max(P.Z - 150.0 * 4.0 * T * (1.0 - T), Floor); P += FVector(B.Y - A.Y, A.X - B.X, 0.0).GetSafeNormal() * 34.0 * FMath::Sin(UE_DOUBLE_PI * T); return P; };
				for (int32 i = 0; i < HoseN; ++i)
				{
					const FVector P = At(static_cast<double>(i) / HoseN), Q = At((i + 1.0) / HoseN);
					PumpHose->AddInstance(FTransform((Q - P).Rotation(), P, FVector((Q - P).Size() / 100.0 + 0.004, 1.0, 1.0)));
				}
			}
			if (!PumpSound)
			{
				if (USoundWave* S = LoadObject<USoundWave>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_PM_Akis.SW_PM_Akis"), nullptr, LOAD_NoWarn | LOAD_Quiet))
				{
					S->bLooping = true;
					PumpSound = NewObject<UAudioComponent>(this);
					PumpSound->bAutoDestroy = false; PumpSound->bAllowSpatialization = true; PumpSound->bOverrideAttenuation = true;
					FSoundAttenuationSettings& T = PumpSound->AttenuationOverrides;
					T.bAttenuate = true; T.bSpatialize = true; T.AttenuationShapeExtents = FVector(140.f); T.FalloffDistance = 2200.f;
					T.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; T.dBAttenuationAtMax = -40.f;
					PumpSound->SetupAttachment(Tunnel);
					PumpSound->SetRelativeLocation(PumpUe(FVector(0.0, 0.0, 0.9)));
					PumpSound->SetSound(S);
					PumpSound->RegisterComponent();
				}
				else { UE_LOG(LogA9Pump, Error, TEXT("[A9] EKSIK SES: SW_PM_Akis")); }
			}
			if (PumpSound) { PumpSound->SetVolumeMultiplier(0.8f); PumpSound->Play(); }
		}
		else
		{
			if (PumpHose) { PumpHose->ClearInstances(); }
			if (PumpSound) { PumpSound->FadeOut(0.25f, 0.f); }
		}
		UE_LOG(LogA9Pump, Display, TEXT("[A9] POMPA %s, %s"), bWant ? TEXT("akiyor") : TEXT("durdu"), *PumpText());
	}
	if (bPumping)
	{
		const double Was = PumpGallons;
		const double Went = A9Base::RideTank(Ride, Flow * Dt) - Has;
		A9Base::ClientStock(5, -Went); PumpGallons += Went / Gallon;
		if (FMath::FloorToInt(PumpGallons) > FMath::FloorToInt(Was)) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_PM_Zil"), 0.6f); }
	}
	if (PumpParts[1])
	{
		// Tabanca: yuvasında ya da deponun ağzında, burnu araca.
		if (bPumping) { const FVector At = FVector(Cap.X, -Cap.Y, Cap.Z) * 100.0, To = (At - PumpUe(FVector::ZeroVector)).GetSafeNormal2D(); PumpParts[1]->SetRelativeLocationAndRotation(At - To * 16.0, To.Rotation() + FRotator(-12.0, 0.0, 0.0)); }
		else { PumpParts[1]->SetRelativeLocationAndRotation(PumpUe(HookAt), FRotator(-60.0, -PumpFace + 90.0, 0.0)); }
	}
	if (PumpParts[2]) { PumpParts[2]->SetRelativeLocationAndRotation(PumpUe(FVector(0.238, 0.0, 1.335)), FRotator(0.0, -PumpFace, -36.0 * FMath::Fmod(PumpGallons, 10.0))); }
}

FString AA9ExpeditionController::PumpText() const
{
	FVector Cap;
	const int32 Ride = A9Base::RideBy(PumpX, PumpY, HoseReach, Cap);
	double Full = 0.0;
	const double Has = A9Base::RideTank(Ride, 0.0, &Full);
	return FString::Printf(TEXT("POMPA arac %d depo %.1f / %.0f L, saat %.2f galon, akiyor %d, yakin %d"), Ride, Has, Full, PumpGallons, bPumping ? 1 : 0, NearPump() ? 1 : 0);
}
