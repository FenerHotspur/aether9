// A9ExpeditionHoist.cpp : yük asansörü. Hangar B'nin arka duvarından SILO-4'ün yan odasına 30 metre iner; ekran hiç kararmaz.
// Kabin iki uçta birebir aynıdır: kapı kapalıyken, yolun ortasında oyuncu ve kabin öbür uca geçer, silo o sırada kurulur ya da silinir (4 GB kart).
// Model: Tools/a9_bh_asansor.py, ses: Tools/a9_bh_ses.py. Eksen: kat kapısının düzleminde yerin ortası sıfır, +X dışarı, metre, sağ elli.

#include "Expedition/A9ExpeditionController.h"

#include "Components/StaticMeshComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Hoist, Log, All);

namespace
{
	const FVector HoistDoorAt[2] = { FVector(111.6, 14.0, 0.55), FVector(-190.0 + 21.95 * -0.4694716, 150.0 + 21.95 * 0.8829476, A9Base::SiloFloor) };
	const double HoistDoorYaw[2] = { 90.0, 298.0 };
	constexpr float HoistDoorTime = 2.0f, HoistRide = 13.0f;
	constexpr double HoistRise = 30.55;
	FVector HoistUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	FTransform HoistFrame(int32 End) { return FTransform(FRotator(0.0, -HoistDoorYaw[End], 0.0), HoistUe(HoistDoorAt[End])); }
	/** Yolun payı: yumuşak kalkış ve duruş. */
	float HoistShare(float T) { const float X = FMath::Clamp(T / HoistRide, 0.f, 1.f); return X * X * (3.f - 2.f * X); }
	const TCHAR* const HoistDir = TEXT("/Game/Aether9/EarthSide/Meshes/SM_BH_");
	const TCHAR* const HoistSnd = TEXT("/Game/Aether9/Expedition/Audio/SW_BH_");
	bool HoistInside(const FVector& L) { return L.X < -0.35 && L.X > -3.2 && FMath::Abs(L.Y) < 1.7; }
}

FVector A9Base::HoistLocal(int32 End, const FVector& P) { return FRotator(0.0, -HoistDoorYaw[End], 0.0).RotateVector(P - HoistDoorAt[End]); }

void AA9ExpeditionController::BuildHoistEnd(int32 End)
{
	if (!Tunnel) { return; }
	auto Add = [&](const TCHAR* Name, USceneComponent* Parent, const FTransform& T)
	{
		UStaticMeshComponent* C = AddMesh(FString(HoistDir) + Name, Parent, T, false);
		if (C) { C->SetLightingChannels(false, true, false); C->SetCastShadow(false); (End == 1 ? Silo : HoistParts).Add(C); }
		return C;
	};
	const FTransform F = HoistFrame(End);
	Add(TEXT("Sove"), Tunnel, F);
	HoistLeaf[End * 2] = Add(TEXT("KapiUst"), Tunnel, F);
	HoistLeaf[End * 2 + 1] = Add(TEXT("KapiAlt"), Tunnel, F);
	if (End == 0 && !HoistCar)
	{
		HoistCar = Add(TEXT("Kabin"), Tunnel, F);
		HoistShaft = Add(TEXT("Kuyu"), Tunnel, F);
		if (HoistCar)
		{
			const FTransform Dial(FRotator(0.0, 90.0, 0.0), HoistUe(FVector(-1.35, 1.50, 1.95)));      // yan duvarda, düğmelerin yanında
			Add(TEXT("Kadran"), HoistCar, Dial);
			HoistNeedle = Add(TEXT("Ibre"), HoistCar, Dial);
		}
	}
}

void AA9ExpeditionController::ClearHoist()
{
	for (UStaticMeshComponent* C : HoistParts) { if (C) { C->DestroyComponent(); } }
	HoistParts.Reset();
	for (TObjectPtr<UStaticMeshComponent>& C : HoistLeaf) { C = nullptr; }
	HoistCar = HoistShaft = HoistNeedle = nullptr;
	HoistGo = HoistEnd = 0; bHoistRider = false;
}

void AA9ExpeditionController::TickHoist(float Dt)
{
	if (!HoistCar) { if (!Tunnel) { return; } HoistEnd = 0; HoistGo = 0; HoistOpen = 1.f; BuildHoistEnd(0); if (!HoistCar) { return; } }
	const float Was = HoistFor;
	HoistFor += Dt;
	auto Next = [this](int32 To) { HoistGo = To; HoistFor = 0.f; };
	switch (HoistGo)
	{
	case 1:
		HoistOpen = FMath::Clamp(1.f - HoistFor / HoistDoorTime, 0.f, 1.f);
		if (HoistOpen <= 0.f) { Next(2); PlayOne(*(FString(HoistSnd) + TEXT("Asansor")), 0.8f); }
		break;
	case 2:
		if (Was < HoistRide * 0.5f && HoistFor >= HoistRide * 0.5f)
		{
			const int32 To = 1 - HoistEnd;
			if (bHoistRider)
			{
				// Kabin iki uçta aynıdır: yolcu kabindeki yeriyle ve bakışıyla birlikte geçer.
				const FVector In = A9Base::HoistLocal(HoistEnd, InTunnelFrame(WalkAt));
				if (To == 1) { BuildSilo(); }
				const FVector At = HoistDoorAt[To] + FRotator(0.0, HoistDoorYaw[To], 0.0).RotateVector(FVector(In.X, In.Y, 0.0));
				PutWalker(At);
				WalkYaw = static_cast<float>(FRotator::NormalizeAxis(WalkYaw - (HoistDoorYaw[To] - HoistDoorYaw[HoistEnd])));
				WalkSpeed = FVector::ZeroVector;
				if (To == 0) { ClearSilo(); }
			}
			HoistEnd = To;
			const FTransform F = HoistFrame(To);
			HoistCar->SetRelativeTransform(F);
			if (HoistShaft) { HoistShaft->SetRelativeTransform(F); }
			UE_LOG(LogA9Hoist, Display, TEXT("[A9] ASANSOR gecis, uc %d, yolcu %d"), To, bHoistRider ? 1 : 0);
		}
		if (HoistFor >= HoistRide) { Next(3); PlayOne(*(FString(HoistSnd) + TEXT("Zil")), 0.5f); PlayOne(*(FString(HoistSnd) + TEXT("Kapi")), 0.7f, 0.96f); }
		break;
	case 3:
		HoistOpen = FMath::Clamp(HoistFor / HoistDoorTime, 0.f, 1.f);
		if (HoistOpen >= 1.f) { Next(0); bHoistRider = false; }
		break;
	default: break;
	}
	// Yükseklik: 0 silonun zemini, HoistRise hangar. Yolun ilk yarısında kabin hâlâ kalktığı uçtadır.
	double Up = HoistEnd == 0 ? HoistRise : 0.0;
	if (HoistGo == 2) { const float X = HoistShare(HoistFor); const bool bDown = HoistFor < HoistRide * 0.5f ? HoistEnd == 0 : HoistEnd == 1; Up = HoistRise * (bDown ? 1.f - X : X); }
	if (HoistShaft) { HoistShaft->SetCustomPrimitiveDataFloat(0, static_cast<float>(Up)); }
	if (HoistNeedle) { HoistNeedle->SetRelativeRotation(FQuat(FRotator(0.0, 90.0, 0.0)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-62.0 + 124.0 * Up / HoistRise))); }
	const float Slide = FMath::SmoothStep(0.f, 1.f, HoistOpen);
	for (int32 End = 0; End < 2; ++End)
	{
		const double Way = HoistEnd == End ? Slide : 0.0;
		const FVector Base = HoistUe(HoistDoorAt[End]);
		if (HoistLeaf[End * 2]) { HoistLeaf[End * 2]->SetRelativeLocation(Base + FVector(0.0, 0.0, 153.0 * Way)); }
		if (HoistLeaf[End * 2 + 1]) { HoistLeaf[End * 2 + 1]->SetRelativeLocation(Base - FVector(0.0, 0.0, 156.0 * Way)); }
	}
}

bool AA9ExpeditionController::HoistBlocks(const FVector& To) const
{
	for (int32 End = 0; End < 2; ++End)
	{
		const FVector L = A9Base::HoistLocal(End, To);
		if (FMath::Abs(L.Y) > 1.9 || L.X > 0.35 || L.X < -3.4 || FMath::Abs(To.X - HoistDoorAt[End].X) > 8.0) { continue; }
		const bool bHere = HoistEnd == End && HoistCar;
		if (L.X > -0.55 && !(bHere && HoistOpen > 0.9f)) { return true; }                     // kapalı kapı
		if (L.X > -0.75 && FMath::Abs(L.Y) > 1.32) { return true; }                          // söve
		if (FMath::Abs(L.Y) > 1.36 || L.X < -2.78) { return true; }                          // kabinin duvarları
	}
	return false;
}

bool AA9ExpeditionController::PressHoist()
{
	if (!HoistCar || HoistGo != 0 || bBike || bDriving) { return false; }
	const FVector Me = InTunnelFrame(WalkAt);
	const FVector In = A9Base::HoistLocal(HoistEnd, Me);
	const FString Snd = HoistSnd;
	if (HoistInside(In))
	{
		if (In.X > -0.8) { PutWalker(HoistDoorAt[HoistEnd] + FRotator(0.0, HoistDoorYaw[HoistEnd], 0.0).RotateVector(FVector(-0.85, In.Y, 0.0))); }     // kapıdan uzaklaşır
		bHoistRider = true;
	}
	else
	{
		const FVector Out = A9Base::HoistLocal(1 - HoistEnd, Me);
		if (Out.X < 0.0 || Out.X > 2.4 || FMath::Abs(Out.Y) > 2.8) { return false; }
		bHoistRider = false;
	}
	PlayOne(*(Snd + TEXT("Dugme")), 0.6f);
	PlayOne(*(Snd + TEXT("Kapi")), bHoistRider ? 0.7f : 0.2f);
	HoistGo = 1; HoistFor = 0.f;
	UE_LOG(LogA9Hoist, Display, TEXT("[A9] ASANSOR %s, uc %d"), bHoistRider ? TEXT("yolcu bindi") : TEXT("cagrildi"), HoistEnd);
	return true;
}

const TCHAR* AA9ExpeditionController::HoistHint() const
{
	if (!HoistCar || HoistGo != 0 || bBike || bDriving || !bWalk) { return nullptr; }
	const FVector Me = InTunnelFrame(WalkAt);
	if (HoistInside(A9Base::HoistLocal(HoistEnd, Me))) { return HoistEnd == 0 ? TEXT("E: DOWN TO SILO-4") : TEXT("E: UP TO HANGAR B"); }
	const FVector Out = A9Base::HoistLocal(1 - HoistEnd, Me);
	return Out.X > 0.0 && Out.X < 2.4 && FMath::Abs(Out.Y) < 2.8 ? TEXT("E: CALL THE LIFT") : nullptr;
}

FString AA9ExpeditionController::HoistText() const
{
	const FVector Me = InTunnelFrame(WalkAt), In = A9Base::HoistLocal(HoistEnd, Me);
	return FString::Printf(TEXT("ASANSOR uc %d durum %d sure %.1f kapi %.2f yolcu %d, sen %.2f %.2f (kabinde %.2f %.2f)"), HoistEnd, HoistGo, HoistFor, HoistOpen, bHoistRider ? 1 : 0, Me.X, Me.Y, In.X, In.Y);
}
