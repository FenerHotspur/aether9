// A9ExpeditionTownCars.cpp : Port Halcyon'un trafiği. Sedanlar caddede gerçekten sürülür: şeridinden gider, hız sınırına uyar (40 km/s), yolunda biri ya da bir araç varsa durur, uzun süre tutulursa korna çalar.
// Gövde ve tekerler iki örnek kümesidir (iki çizim). Ses yalnız yakındaki arabada açılır; akşam farlar ve arka lambalar yanar, gerçek ışık yalnız en yakın arabadadır (4 GB kart).
// Eksen: kasaba, metre, sağ elli; +X eve doğru, +Y sol. Sağdan akar: eve gidenler y < 0, üsse dönenler y > 0. Model: Tools/a9_dv_sedan.py (ön dingil x = 0).

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9TownCar, Log, All);

namespace
{
	constexpr double WheelBase = -2.95, WheelRadius = 0.34, WheelSide = 0.80;
	constexpr double RoadA = -158.0, RoadB = 264.0, LaneY = 1.95, Limit = 11.1;      // 25 mil/saat
	constexpr int32 MoverMost = 4, CopCar = 3;
	FTransform CarFrame(const FVector2D& P, double Turn, double Up)
	{
		const FVector W = A9Base::TownOut(P.X, P.Y, Up);
		return FTransform(FRotator(0.0, -(90.0 + Turn), 0.0), FVector(W.X, -W.Y, W.Z) * 100.0);
	}
	void WheelsOf(const FTransform& Body, double Roll, FTransform (&Out)[4])
	{
		int32 n = 0;
		for (const double X : { 0.0, WheelBase })
		{
			for (const double S : { 1.0, -1.0 })
			{
				const FQuat Spin = FRotator(-FMath::RadiansToDegrees(Roll), 0.0, 0.0).Quaternion(), Face = FRotator(0.0, S > 0.0 ? 0.0 : 180.0, 0.0).Quaternion();
				Out[n++] = FTransform(Spin * Face, FVector(X, -S * WheelSide, WheelRadius) * 100.0) * Body;
			}
		}
	}
	UInstancedStaticMeshComponent* Pool(UObject* Owner, USceneComponent* On, const TCHAR* Name)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9TownCar, Error, TEXT("[A9] EKSIK MODEL: %s"), Name); return nullptr; }
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(Owner);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(M);
		C->SetNumCustomDataFloats(1);
		C->SetupAttachment(On);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(true);
		C->RegisterComponent();
		return C;
	}
}

/** Bir sedan ekler; dönen değer gövdenin örnek numarasıdır, tekerler dört katındadır. */
int32 AA9ExpeditionController::AddSedan(double X, double Y, double Turn, int32 Paint)
{
	if (!SedanBody || !SedanWheel) { return INDEX_NONE; }
	const FTransform B = CarFrame(FVector2D(X, Y), Turn, 0.03);
	const int32 I = SedanBody->AddInstance(B);
	SedanBody->SetCustomDataValue(I, 0, static_cast<float>(Paint), true);
	FTransform W[4]; WheelsOf(B, X * 1.7, W);
	for (const FTransform& T : W) { SedanWheel->AddInstance(T); }
	return I;
}

void AA9ExpeditionController::BuildTownCars()
{
	SedanBody = Pool(this, Tunnel, TEXT("SM_DV_Sedan"));
	SedanWheel = Pool(this, Tunnel, TEXT("SM_DV_SedanTeker"));
	CopTop = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_BL_Polis"), Tunnel, FTransform::Identity, false);
	if (!CopTop) { UE_LOG(LogA9TownCar, Error, TEXT("[A9] EKSIK MODEL: SM_BL_Polis")); }
	TownMove.Reset();
	if (!SedanBody || !SedanWheel) { return; }
	const int32 Paint[MoverMost] = { 1, 0, 2, 7 };      // 7: devriye arabası
	const double Start[MoverMost] = { -60.0, 150.0, 210.0, 40.0 };
	for (int32 i = 0; i < MoverMost; ++i)
	{
		FA9TownCar& C = TownMove.AddDefaulted_GetRef();
		C.bHome = i == 0 || i == 2; C.X = Start[i]; C.V = Limit * 0.8f;
		C.Id = AddSedan(C.X, C.bHome ? -LaneY : LaneY, C.bHome ? 0.0 : 180.0, Paint[i]);
	}
}

void AA9ExpeditionController::QuietTownCar(FA9TownCar& C)
{
	for (TObjectPtr<UAudioComponent>& A : C.Sound) { if (A) { A->Stop(); A->DestroyComponent(); A = nullptr; } }
	C.Was = -1.0;
}

void AA9ExpeditionController::ClearTownCars()
{
	for (FA9TownCar& C : TownMove)
	{
		QuietTownCar(C);
		for (TObjectPtr<UStaticMeshComponent>& L : C.Lamp) { if (L) { L->DestroyComponent(); L = nullptr; } }
	}
	TownMove.Reset();
	if (CopTop) { CopTop->DestroyComponent(); CopTop = nullptr; }
	if (TownBeam) { TownBeam->DestroyComponent(); TownBeam = nullptr; }
	if (TownNose) { TownNose->DestroyComponent(); TownNose = nullptr; }
	if (SedanBody) { SedanBody->DestroyComponent(); SedanBody = nullptr; }
	if (SedanWheel) { SedanWheel->DestroyComponent(); SedanWheel = nullptr; }
}

FString AA9ExpeditionController::MeetPatrol(float Ahead, float Aside)
{
	// Sınama: devriye arabasının önüne (Ahead m) ve şeridin dışına (Aside m) geçer, ona bakar.
	if (!TownMove.IsValidIndex(CopCar) || TownMove[CopCar].Id == INDEX_NONE) { return TEXT("polis: araba yok"); }
	FA9TownCar& C = TownMove[CopCar];
	if (C.Rest > 0.f) { C.Rest = 0.f; C.X = 60.0; C.V = static_cast<float>(Limit); }
	const double Way = C.bHome ? 1.0 : -1.0, Lane = C.bHome ? -LaneY : LaneY;
	if (C.Rest <= 0.f)
	{
		PutInTown(static_cast<float>(C.X + Way * Ahead), static_cast<float>(Lane + (Lane > 0.0 ? 1.0 : -1.0) * Aside));
		WalkYaw = static_cast<float>(170.0 - FMath::RadiansToDegrees(FMath::Atan2(-(Lane > 0.0 ? 1.0 : -1.0) * Aside, -Way * Ahead)));
	}
	return FString::Printf(TEXT("polis x %.1f y %.1f hiz %.1f yon %d bekleme %.0f"), C.X, Lane, C.V, C.bHome ? 1 : -1, C.Rest);
}

/** Yoldaki sedanın gövdesi (ön dingilden 1,05 m ileri, 4,3 m geri). Trafik hayalet değildir: içinden geçilmez (sahip, 27 Aralık 02:14). */
int32 AA9ExpeditionController::TrafficAt(const FVector& L, double Grow) const
{
	if (!TownMove.Num() || !A9Base::InHome(L.X, L.Y)) { return INDEX_NONE; }
	const FVector2D T = A9Base::TownIn(L.X, L.Y);
	for (int32 i = 0; i < TownMove.Num(); ++i)
	{
		const FA9TownCar& C = TownMove[i];
		if (C.Id == INDEX_NONE || C.Rest > 0.f) { continue; }
		const double F = (T.X - C.X) * (C.bHome ? 1.0 : -1.0), S = FMath::Abs(T.Y - (C.bHome ? -LaneY : LaneY));
		if (F > -4.3 - Grow && F < 1.05 + Grow && S < 0.94 + Grow) { return i; }
	}
	return INDEX_NONE;
}

/** Oyuncunun aracı bir sedana girer mi: iki gövdenin de kenarları öbüründe aranır. */
int32 AA9ExpeditionController::TrafficHit(const FVector& At, double Yaw, double Nose, double Tail, double Half) const
{
	if (!TownMove.Num() || !A9Base::InHome(At.X, At.Y)) { return INDEX_NONE; }
	const FRotator R(0.0, Yaw, 0.0);
	for (int32 k = 0; k <= 4; ++k) { for (const double S : { -Half, 0.0, Half }) { const int32 i = TrafficAt(At + R.RotateVector(FVector(FMath::Lerp(-Tail, Nose, k / 4.0), S, 0.0)), 0.0); if (i != INDEX_NONE) { return i; } } }
	for (int32 i = 0; i < TownMove.Num(); ++i)
	{
		const FA9TownCar& C = TownMove[i];
		if (C.Id == INDEX_NONE || C.Rest > 0.f) { continue; }
		const double Way = C.bHome ? 1.0 : -1.0, Lane = C.bHome ? -LaneY : LaneY;
		for (int32 k = 0; k <= 4; ++k)
		{
			for (const double S : { -0.94, 0.94 })
			{
				const FVector L = R.UnrotateVector(A9Base::TownOut(C.X + Way * FMath::Lerp(-4.3, 1.05, k / 4.0), Lane + S) - FVector(At.X, At.Y, 0.0));
				if (L.X > -Tail && L.X < Nose && FMath::Abs(L.Y) < Half) { return i; }
			}
		}
	}
	return INDEX_NONE;
}

/** Çarpılan sedan durur; sürücüsü az sonra kornaya basar. */
void AA9ExpeditionController::BumpTraffic(int32 Which, double Speed)
{
	if (!TownMove.IsValidIndex(Which)) { return; }
	FA9TownCar& C = TownMove[Which];
	C.V = 0.f;
	if (Speed < 0.5) { return; }      // dayanıp gaza basmak yeni bir çarpma değildir
	C.Dive = -FMath::Clamp(static_cast<float>(Speed) * 0.25f, 0.f, 1.6f); C.Held = FMath::Max(C.Held, 3.2f);
	UE_LOG(LogA9TownCar, Display, TEXT("[A9] CARPISMA sedan %d, %.1f m/s"), Which, Speed);
}

void AA9ExpeditionController::TickTownCars(float Dt)
{
	if (!SedanBody || !SedanWheel || !Camera || Dt <= 0.f) { return; }
	const FVector Me3 = bDriving ? A9Base::CarAt() : bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	const FVector2D Me = A9Base::TownIn(Me3.X, Me3.Y);
	const FVector Ear = Camera->GetComponentLocation();
	const bool bDark = Dawn > 0.35f;
	int32 Nearest = INDEX_NONE; double Best = 130.0;
	for (int32 i = 0; i < TownMove.Num(); ++i)
	{
		FA9TownCar& C = TownMove[i];
		if (C.Id == INDEX_NONE) { continue; }
		const double Way = C.bHome ? 1.0 : -1.0, Lane = C.bHome ? -LaneY : LaneY;
		if (C.Rest > 0.f)      // yolun sonunda gözden kayboldu; bir süre sonra karşı şeritten döner
		{
			C.Rest -= Dt;
			if (C.Rest > 0.f) { continue; }
			C.bHome = !C.bHome; C.X = C.bHome ? RoadA : RoadB; C.V = static_cast<float>(Limit);
			continue;
		}
		// ---- Hız: sınır, öndeki araç, yoldaki insan. Duruş uzaklığı frenden hesaplanır (3,2 m/s²).
		double Want = Limit;
		bool bHeld = false;
		auto Yield = [&](const FVector2D& P, double Wide, double Gap)
		{
			const double F = (P.X - C.X) * Way, S = FMath::Abs(P.Y - Lane);
			if (F > -4.0 && F < 34.0 && S < Wide) { Want = FMath::Min(Want, FMath::Sqrt(FMath::Max(0.0, 2.0 * 3.2 * (F - 0.95 - Gap)))); bHeld |= Want < 1.0; }
		};
		if (bDriving) { Yield(Me, 1.9, 4.5); } else { Yield(Me, 1.55, 2.2); }
		for (int32 t = 0; t < 3; ++t)      // şirketin tankeri: şeridimizde duruyor, dönüyor ya da taşıyorsa beklenir (ön, orta, arka)
		{
			double Ty = 0.0; const FVector Tp = A9Base::RidePlace(9 + t, &Ty);
			if (!A9Base::InTown(Tp.X, Tp.Y)) { continue; }
			for (const double Along : { 0.6, -2.4, -5.8 }) { const FVector E = Tp + FRotator(0.0, Ty, 0.0).RotateVector(FVector(Along, 0.0, 0.0)); Yield(A9Base::TownIn(E.X, E.Y), 2.3, 3.0); }
		}
		for (const FA9TownCar& O : TownMove) { if (&O != &C && O.Rest <= 0.f && O.bHome == C.bHome) { const double F = (O.X - C.X) * Way; if (F > 0.0) { Yield(FVector2D(O.X, Lane), 1.0, 7.0); } } }
		if (bDriving && Me.X > -170.0) { const FVector2D N = Me; const double F = (N.X - C.X) * Way; if (F > -4.0 && F < 9.0 && FMath::Abs(N.Y - Lane) < 3.4) { Yield(FVector2D(N.X, Lane), 2.0, 3.0); } }      // şeridine taşan aracı bekler
		const float Before = C.V;
		C.V = FMath::FInterpConstantTo(C.V, static_cast<float>(Want), Dt, Want < C.V ? (C.V * C.V > 2.0 * 3.2 * 34.0 ? 5.5f : 4.2f) : 1.5f);
		const double Go = C.V * Dt;
		C.X += Way * Go; C.Roll = FMath::Fmod(C.Roll + Go / WheelRadius, 2.0 * PI);
		const FVector2D P(C.X, Lane);
		const FVector T = A9Base::TownOut(P.X, P.Y);
		const double Up = A9Base::TownUp(T.X, T.Y);
		// Fren burnu bastırır, gaz kaldırır.
		C.Dive = FMath::FInterpTo(C.Dive, FMath::Clamp((C.V - Before) / Dt * 0.22f, -1.1f, 0.5f), Dt, 5.f);
		const bool bEnd = C.bHome ? C.X > RoadB : C.X < RoadA;
		FTransform Flat = CarFrame(P, C.bHome ? 0.0 : 180.0, Up), Body = Flat;
		Body.SetRotation(Flat.GetRotation() * FRotator(C.Dive, 0.0, 0.0).Quaternion());
		FTransform W[4]; WheelsOf(Flat, C.Roll, W);
		if (bEnd) { C.Rest = 5.f + 4.f * i; const FTransform None(FQuat::Identity, Flat.GetLocation(), FVector::ZeroVector); Body = None; for (FTransform& X : W) { X = None; } QuietTownCar(C); }
		if (i == CopCar && CopTop) { CopTop->SetRelativeTransform(Body); CopTop->SetVisibility(!bEnd); }
		SedanBody->UpdateInstanceTransform(C.Id, Body, false, i == TownMove.Num() - 1, true);
		for (int32 k = 0; k < 4; ++k) { SedanWheel->UpdateInstanceTransform(C.Id * 4 + k, W[k], false, i == TownMove.Num() - 1 && k == 3, true); }
		const double Far = FVector2D::Distance(P, Me);
		// ---- Farlar ve arka lambalar
		const bool bLamps = bDark && !bEnd && Far < 160.0;
		for (int32 k = 0; k < 4; ++k)
		{
			const bool bRear = k > 1; const double Side = k % 2 ? 0.66 : -0.66;
			if (bLamps && !C.Lamp[k]) { C.Lamp[k] = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Pilot"), Tunnel, FTransform::Identity, false); if (C.Lamp[k]) { C.Lamp[k]->SetCustomPrimitiveDataFloat(0, 1.f); } }
			if (!C.Lamp[k]) { continue; }
			if (!bLamps) { C.Lamp[k]->DestroyComponent(); C.Lamp[k] = nullptr; continue; }
			C.Lamp[k]->SetRelativeTransform(FTransform(FRotator(0.0, bRear ? 90.0 : -90.0, 0.0), FVector(bRear ? -4.18 : 0.825, -Side, bRear ? 0.785 : 0.68) * 100.0, FVector(bRear ? 1.8 : 2.6)) * Body);
			const bool bStop = C.V < Before - 0.2f * Dt || C.V < 0.3f;
			const FLinearColor K = bRear ? (bStop ? FLinearColor(5.5f, 0.20f, 0.05f) : FLinearColor(1.1f, 0.04f, 0.02f)) : FLinearColor(9.f, 7.2f, 4.6f);
			C.Lamp[k]->SetCustomPrimitiveDataFloat(1, K.R); C.Lamp[k]->SetCustomPrimitiveDataFloat(2, K.G); C.Lamp[k]->SetCustomPrimitiveDataFloat(3, K.B);
		}
		if (bLamps && Far < Best) { Best = Far; Nearest = i; }
		// ---- Ses: motor (iki yük), lastik; korna yalnız uzun tutulunca
		if (bEnd || Far > 115.0) { if (C.Sound[0]) { QuietTownCar(C); } continue; }
		static const TCHAR* const Names[4] = { TEXT("M0_1_B"), TEXT("M0_1_Y"), TEXT("Asfalt"), TEXT("Korna_0") };
		if (!C.Sound[0])
		{
			if (Far > 95.0) { continue; }
			for (int32 k = 0; k < 4; ++k)
			{
				USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_%s.SW_DV_%s"), Names[k], Names[k]), nullptr, LOAD_NoWarn | LOAD_Quiet);
				if (!S) { UE_LOG(LogA9TownCar, Error, TEXT("[A9] EKSIK SES: SW_DV_%s"), Names[k]); }
				UAudioComponent* A = C.Sound[k] = NewObject<UAudioComponent>(this);
				if (S) { if (k < 3) { S->bLooping = true; } A->SetSound(S); }
				A->SetupAttachment(Tunnel);
				A->bAllowSpatialization = true; A->bOverrideAttenuation = true; A->bAutoDestroy = false; A->bAutoActivate = false;
				A->AttenuationOverrides.bAttenuate = false; A->AttenuationOverrides.bSpatialize = true;
				A->RegisterComponent();
				A->SetVolumeMultiplier(0.001f);
				if (k < 3) { A->Play(0.37f * i); }
			}
			C.Was = -1.0;
		}
		const FVector At = Flat.TransformPosition(FVector(-60.0, 0.0, 60.0));
		const double Dist = FVector::Dist(Ear, Tunnel->GetComponentTransform().TransformPosition(At)) / 100.0;
		double Closing = C.Was < 0.0 ? 0.0 : (C.Was - Dist) / Dt; C.Was = Dist;
		if (FMath::Abs(Closing) > 45.0) { Closing = 0.0; }
		const float Shift = static_cast<float>(A9Base::Doppler(Closing)), Acc = (C.V - Before) / Dt;
		if (C.Gear == 1 && C.V > 5.2f) { C.Gear = 2; } else if (C.Gear == 2 && C.V < 3.6f) { C.Gear = 1; } else if (C.Gear == 2 && C.V > 9.6f) { C.Gear = 3; } else if (C.Gear == 3 && C.V < 7.6f) { C.Gear = 2; }
		C.Rpm = FMath::FInterpTo(C.Rpm, FMath::Max(700.f, C.V * (C.Gear == 1 ? 430.f : C.Gear == 2 ? 255.f : 165.f)), Dt, 5.f);
		C.Load = FMath::FInterpTo(C.Load, FMath::Clamp(0.25f + Acc * 0.55f, 0.f, 1.f), Dt, 5.f);
		const float Near = static_cast<float>(FMath::Min(1.0, 3.5 / FMath::Max(Dist, 0.1)) * (1.0 - FMath::SmoothStep(75.0, 110.0, Dist))) * (IsIndoors() ? 0.22f : bDriving ? 0.45f : 1.f);
		const float Dull = IsIndoors() ? 420.f : bDriving ? 1500.f : FMath::GetMappedRangeValueClamped(FVector2f(6.f, 90.f), FVector2f(16000.f, 3000.f), static_cast<float>(Dist)), Roll = FMath::Clamp(C.V / 13.f, 0.f, 1.2f);
		const float Loud[4] = { 0.62f * (1.f - C.Load), 0.62f * C.Load, FMath::Pow(Roll, 1.2f) * 0.90f, 0.75f }, Tone[4] = { C.Rpm / 1300.f, C.Rpm / 1300.f, 0.80f + 0.35f * Roll, 0.90f + 0.07f * i };
		for (int32 k = 0; k < 4; ++k)
		{
			if (!C.Sound[k]) { continue; }
			C.Sound[k]->SetRelativeLocation(At);
			C.Sound[k]->SetVolumeMultiplier(FMath::Max(Loud[k] * Near, 0.001f));
			C.Sound[k]->SetPitchMultiplier(FMath::Clamp(Tone[k] * Shift, 0.2f, 3.f));
			C.Sound[k]->SetLowPassFilterEnabled(true); C.Sound[k]->SetLowPassFilterFrequency(Dull);
		}
		C.Held = bHeld && C.V < 0.4f ? C.Held + Dt : 0.f;
		if (C.Held <= 0.f) { C.Horns = 0; }
		else if (C.Held > 4.f + 9.f * C.Horns && C.Sound[3]) { ++C.Horns; C.Sound[3]->Play(); UE_LOG(LogA9TownCar, Display, TEXT("[A9] KASABA ARABASI %d korna, uzaklık %.1f m"), i, Far); }
		if ((C.Say -= Dt) <= 0.f && Far < 45.0) { C.Say = 1.f; UE_LOG(LogA9TownCar, Display, TEXT("[A9] KASABA ARABASI %d x %.1f hız %.1f vites %d devir %.0f uzaklık %.1f tutuldu %.1f"), i, C.X, C.V, C.Gear, C.Rpm, Far, C.Held); }
	}
	// ---- Tek gerçek far: en yakındaki
	if (Nearest == INDEX_NONE) { if (TownBeam) { TownBeam->SetIntensity(0.f); } return; }
	if (!TownNose) { TownNose = NewObject<USceneComponent>(this); TownNose->SetupAttachment(Tunnel); TownNose->RegisterComponent(); TownBeam = AddBeam(TownNose, FVector(0.95, 0.0, 0.70)); }
	const FA9TownCar& N = TownMove[Nearest];
	TownNose->SetRelativeTransform(CarFrame(FVector2D(N.X, N.bHome ? -LaneY : LaneY), N.bHome ? 0.0 : 180.0, 0.05));
	if (TownBeam) { TownBeam->SetIntensity(BeamCandela() * static_cast<float>(1.0 - FMath::SmoothStep(90.0, 128.0, Best))); }
}
