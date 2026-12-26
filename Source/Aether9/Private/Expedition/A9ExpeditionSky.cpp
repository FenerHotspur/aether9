// A9ExpeditionSky.cpp : yaşayan gök. Oyuncu hiçbir şey yapmasa da uzay programı sürer: pelikanlar geçer, eğitim jetleri uçar, yüksekten yolcu uçağı iz bırakır, helikopter işine gider,
// uzaktaki başka bir rampadan roket kalkar, denize üç paraşütle bir kapsül iner ve kurtarma helikopteri ona yönelir (Documentation/gorev_yasayan_dunya_2026-12-26.txt).
// Her şey gerçek yerinde ve gerçek hızındadır; sahne küçültmesi yoktur. Ses, kaynağın sesin çıktığı andaki yerinden gelir: gecikme, Doppler ve havanın tizleri yutması aynı hesaptandır.
// Mekik yoktur (1969) ve denize inmez: dönemin aracı kapsüldür. Modeller Tools/a9_gk_gok.py, sesler Tools/a9_gk_ses.py. Eksen: dünya ekseni, metre; sıfır, olay başladığında oyuncunun yeridir.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Sky, Log, All);

namespace
{
	constexpr double SoundSpeed = 343.0;
	constexpr int32 SmokeMost = 72;
	enum ESky { SkyBirds, SkyJets, SkyLiner, SkyHeli, SkyLaunch, SkySplash, SkyField, SkyBlack, SkyWhite, SkyKinds };
	const TCHAR* const SkyName[SkyKinds] = { TEXT("pelikan"), TEXT("jet"), TEXT("yolcu ucagi"), TEXT("helikopter"), TEXT("roket"), TEXT("kapsul"), TEXT("inen ya da kalkan yolcu ucagi"), TEXT("siyah jet"), TEXT("beyaz delta") };
	// ilk bekleme (en az, en çok) ve sonraki bekleme, saniye
	const float SkyFirst[SkyKinds][2] = { { 12.f, 45.f }, { 60.f, 190.f }, { 25.f, 150.f }, { 90.f, 260.f }, { 260.f, 620.f }, { 420.f, 1000.f }, { 40.f, 130.f }, { 200.f, 520.f }, { 330.f, 800.f } };
	const float SkyNext[SkyKinds][2] = { { 45.f, 140.f }, { 210.f, 560.f }, { 260.f, 640.f }, { 240.f, 620.f }, { 1300.f, 2700.f }, { 1700.f, 3400.f }, { 170.f, 420.f }, { 700.f, 1500.f }, { 900.f, 2000.f } };
	const FVector2D ToSea(0.10, -0.995), ToPads(0.86, -0.51);      // deniz ve kuzeydeki rampalar: tünel ağzından kendi rampamıza ve onun ötesine

	/** Uzak roketin yolu: itkiyle dikey kalkar, on beşinci saniyeden sonra denize doğru yatar. Saniyede bir nokta (aşağı yol, yükseklik, açı). */
	const TArray<FVector>& Ascent()
	{
		static TArray<FVector> T;
		if (T.Num() == 0)
		{
			double X = 0.0, Z = 17.0, V = 0.0;
			for (int32 i = 0; i <= 200; ++i)
			{
				const double G = 90.0 - 66.0 * FMath::SmoothStep(14.0, 150.0, static_cast<double>(i));
				T.Add(FVector(X, Z, G));
				const double A = i < 132 ? 3.4 + 0.115 * i : 7.0;
				V += A; X += V * FMath::Cos(FMath::DegreesToRadians(G)); Z += V * FMath::Sin(FMath::DegreesToRadians(G));
			}
		}
		return T;
	}
	constexpr double LaunchEnds = 168.0, SplashFrom = 2500.0, SplashRate = 9.7;
	/** Bir olayın T anındaki yeri ve duruşu (K: kaçıncı parça). */
	FVector SkyPlace(const FA9SkyShow& S, double T, int32 K, FRotator& R)
	{
		const FVector Go = S.V.GetSafeNormal();
		const double Yaw = FMath::RadiansToDegrees(FMath::Atan2(Go.Y, Go.X));
		const FVector Left(Go.Y, -Go.X, 0.0);
		switch (S.Kind)
		{
		case SkyBirds:
		{
			const double Lag = T - K * 0.42;
			R = FRotator(2.5 * FMath::Cos(Lag * 0.7 + S.Seed * 6.0), Yaw + 3.0 * FMath::Sin(Lag * 0.23 + S.Seed * 9.0), 4.0 * FMath::Sin(Lag * 0.31 + S.Seed));
			return S.A + S.V * T - Go * (K * 2.7) + Left * (K * 1.15) + FVector(0.0, 0.0, 2.2 * FMath::Sin(Lag * 0.7 + S.Seed * 6.0)) + Left * (7.0 * FMath::Sin(Lag * 0.23 + S.Seed * 9.0));
		}
		case SkyJets:
			R = FRotator(1.5, Yaw, 1.2 * FMath::Sin(T * 0.9 + K * 2.0));
			return S.A + S.V * T - Go * (K * 24.0) + Left * (K * 17.0 + 0.8 * FMath::Sin(T * 0.7 + K)) + FVector(0.0, 0.0, -2.0 * K + 0.6 * FMath::Sin(T * 0.9 + K * 2.0));
		case SkyHeli:
			R = FRotator(-4.5 + 0.8 * FMath::Sin(T * 0.8), Yaw + 1.2 * FMath::Sin(T * 0.4), 1.5 * FMath::Sin(T * 0.55));
			return S.A + S.V * T + FVector(0.0, 0.0, 3.0 * FMath::Sin(T * 0.21 + S.Seed));
		case SkyLaunch:
		{
			const TArray<FVector>& P = Ascent();
			const double U = FMath::Clamp(T, 0.0, static_cast<double>(P.Num() - 2)); const int32 i = static_cast<int32>(U);
			const FVector Q = FMath::Lerp(P[i], P[i + 1], U - i);
			R = FRotator(Q.Z, Yaw, 0.0);
			return S.A + Go * Q.X + FVector(0.0, 0.0, Q.Y);
		}
		case SkySplash:
			R = FRotator(3.2 * FMath::Sin(T * 0.62), S.Seed * 360.0 + T * 1.5, 2.6 * FMath::Sin(T * 0.51 + 1.0));
			return S.A + S.V * T + FVector(0.0, 0.0, FMath::Max(SplashFrom - SplashRate * T, 1.0));
		default:
			R = FRotator(S.Kind == SkyField ? (S.V.Z > 0.0 ? 11.0 : 3.0) : 1.0, Yaw, S.Kind == SkyLiner ? 0.0 : 0.8 * FMath::Sin(T * 0.37 + S.Seed * 6.0));
			return S.A + S.V * T;
		}
	}
}

UStaticMeshComponent* AA9ExpeditionController::SkyMesh(const TCHAR* Name)
{
	UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_")) + (FCString::Strncmp(Name, TEXT("HV_"), 3) == 0 ? TEXT("") : TEXT("GK_")) + Name, Root, FTransform::Identity, false);
	if (!C) { UE_LOG(LogA9Sky, Error, TEXT("[A9] EKSIK MODEL: SM_GK_%s"), Name); return nullptr; }
	C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
	return C;
}

void AA9ExpeditionController::EndSky(FA9SkyShow& S)
{
	for (TObjectPtr<UStaticMeshComponent>& C : S.Part) { if (C) { C->DestroyComponent(); } }
	S.Part.Reset();
	if (S.Sound) { S.Sound->Stop(); S.Sound->DestroyComponent(); S.Sound = nullptr; }
	UE_LOG(LogA9Sky, Display, TEXT("[A9] GOK bitti: %s"), SkyName[S.Kind]);
}

void AA9ExpeditionController::ClearSky()
{
	for (FA9SkyShow& S : SkyShows) { EndSky(S); }
	SkyShows.Reset();
	if (SkySmoke) { SkySmoke->DestroyComponent(); SkySmoke = nullptr; }
}

/** Bir olayı başlatır. Toward: helikopterin gideceği yer (olayın kendi ekseninde), yoksa sıfır. */
void AA9ExpeditionController::StartSky(int32 Kind, const FVector& Toward)
{
	if (!Camera || !Tunnel || Kind < 0 || Kind >= SkyKinds) { return; }
	FA9SkyShow& S = SkyShows.AddDefaulted_GetRef();
	S.Kind = Kind; S.Seed = FMath::FRand();
	const FVector Cam = Camera->GetComponentLocation() / 100.0;
	S.Origin = FVector(Cam.X, Cam.Y, Tunnel->GetComponentLocation().Z / 100.0);
	const double Side = FMath::RandBool() ? 1.0 : -1.0, Way = FMath::FRandRange(0.0, UE_TWO_PI);
	auto Cross = [&](double Speed, double Half, double Beside, double Height, double Angle)      // oyuncunun yanından Pass metre uzakta geçen doğru yol
	{
		const FVector Go(FMath::Cos(Angle), FMath::Sin(Angle), 0.0), Aside(-Go.Y, Go.X, 0.0);
		S.V = Go * Speed; S.A = Aside * Beside * Side - Go * Half + FVector(0.0, 0.0, Height); S.Life = 2.0 * Half / Speed;
	};
	const TCHAR* Loop = nullptr;
	switch (Kind)
	{
	case SkyBirds:
		Cross(FMath::FRandRange(10.5, 12.5), 420.0, FMath::FRandRange(18.0, 95.0), FMath::FRandRange(15.0, 32.0), FMath::Atan2(ToSea.Y, ToSea.X) + UE_HALF_PI + FMath::FRandRange(-0.5, 0.5) + (FMath::RandBool() ? UE_PI : 0.0));      // kıyı boyunca
		for (int32 i = 0, N = FMath::RandRange(4, 8); i < N; ++i) { S.Part.Add(SkyMesh(TEXT("Pelikan"))); }
		break;
	case SkyJets:
		Cross(FMath::FRandRange(155.0, 205.0), 9500.0, FMath::FRandRange(350.0, 2200.0), FMath::FRandRange(420.0, 1100.0), Way);
		for (int32 i = 0, N = FMath::RandBool() ? 2 : 1; i < N; ++i) { S.Part.Add(SkyMesh(TEXT("HV_Avci"))); }
		Loop = TEXT("SW_GK_Jet"); S.Power = 620.f;
		break;
	case SkyLiner:
		Cross(235.0, 24000.0, FMath::FRandRange(1500.0, 7500.0), 8800.0, Way);
		S.Part.Add(SkyMesh(TEXT("HV_Yolcu")));
		Loop = TEXT("SW_GK_Jet"); S.Power = 900.f;
		break;
	case SkyHeli:
		if (Toward.IsNearlyZero()) { Cross(FMath::FRandRange(46.0, 56.0), 5200.0, FMath::FRandRange(90.0, 700.0), FMath::FRandRange(80.0, 190.0), Way); }
		else
		{
			const FVector Go = FVector(Toward.X, Toward.Y, 0.0).GetSafeNormal(), Aside(-Go.Y, Go.X, 0.0);
			S.V = Go * 57.0; S.A = Aside * 220.0 * Side - Go * 3200.0 + FVector(0.0, 0.0, 130.0); S.Life = (3200.0 + FVector2D(Toward.X, Toward.Y).Size()) / 57.0;
		}
		S.Part.Add(SkyMesh(TEXT("HV_Huey"))); S.Part.Add(SkyMesh(TEXT("HV_HueyRotor"))); S.Part.Add(SkyMesh(TEXT("HV_HueyKuyruk")));
		Loop = TEXT("SW_GK_Huey"); S.Power = 190.f;
		break;
	case SkyLaunch:
	{
		const double Far = FMath::FRandRange(8200.0, 11500.0); const FVector2D D = ToPads.GetRotated(FMath::FRandRange(-9.0, 9.0));
		S.A = FVector(D * Far, 0.0); S.V = FVector(ToSea.GetRotated(FMath::FRandRange(8.0, 28.0)), 0.0); S.Life = LaunchEnds + 70.0;      // duman roketten sonra da kalır
		S.Part.Add(SkyMesh(TEXT("Roket"))); S.Part.Add(SkyMesh(TEXT("Alev")));
		Loop = TEXT("SW_GK_Roket"); S.Power = 5200.f;
		break;
	}
	case SkySplash:
	{
		const FVector2D D = ToSea.GetRotated(FMath::FRandRange(-22.0, 22.0)) * FMath::FRandRange(3600.0, 5200.0);
		S.V = FVector(2.6, 1.1, 0.0); S.Life = SplashFrom / SplashRate; S.A = FVector(D, 0.0) - S.V * S.Life;
		S.Part.Add(SkyMesh(TEXT("Kapsul")));
		break;
	}
	case SkyField:
	{
		// Kıyının kuzeyindeki hava alanı: uçak üç derecelik yolla iner ya da sekiz dereceyle tırmanır; oyuncunun birkaç yüz metre yanından geçer.
		const double Coast = FMath::Atan2(ToSea.Y, ToSea.X) + UE_HALF_PI;
		FVector Go(FMath::Cos(Coast), FMath::Sin(Coast), 0.0);
		if (FVector2D::DotProduct(FVector2D(Go), ToPads) < 0.0) { Go = -Go; }
		const FVector Field = Go * 7200.0 + FVector(-Go.Y, Go.X, 0.0) * FMath::FRandRange(260.0, 900.0) * Side;
		if (FMath::RandBool()) { S.V = Go * 71.0 - FVector(0.0, 0.0, 3.72); S.Life = 215.0; S.A = Field - S.V * S.Life; }
		else { S.V = -Go * 86.0 + FVector(0.0, 0.0, 11.5); S.Life = 190.0; S.A = Field; }
		S.Part.Add(SkyMesh(TEXT("HV_Yolcu"))); S.Part.Add(SkyMesh(TEXT("HV_YolcuTakim")));
		Loop = TEXT("SW_GK_Jet"); S.Power = 330.f;
		break;
	}
	case SkyBlack:
		Cross(FMath::FRandRange(225.0, 265.0), 15000.0, FMath::FRandRange(500.0, 1900.0), FMath::FRandRange(700.0, 1700.0), Way);
		S.Part.Add(SkyMesh(TEXT("HV_Siyah")));
		Loop = TEXT("SW_GK_Jet"); S.Power = 1100.f;
		break;
	case SkyWhite:
		Cross(FMath::FRandRange(165.0, 195.0), 13000.0, FMath::FRandRange(600.0, 1800.0), FMath::FRandRange(600.0, 1400.0), Way);
		S.Part.Add(SkyMesh(TEXT("HV_Delta")));
		Loop = TEXT("SW_GK_Jet"); S.Power = 1300.f;
		break;
	default: break;
	}
	S.Part.RemoveAll([](const TObjectPtr<UStaticMeshComponent>& C) { return C == nullptr; });
	if (Loop)
	{
		USoundWave* W = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/%s.%s"), Loop, Loop), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!W) { UE_LOG(LogA9Sky, Error, TEXT("[A9] EKSIK SES: %s"), Loop); }
		else
		{
			W->bLooping = true;
			UAudioComponent* A = S.Sound = NewObject<UAudioComponent>(this);
			A->SetSound(W); A->SetupAttachment(Root); A->SetUsingAbsoluteLocation(true);
			A->bAllowSpatialization = true; A->bOverrideAttenuation = true; A->bAutoDestroy = false; A->bAutoActivate = false;
			A->AttenuationOverrides.bAttenuate = false; A->AttenuationOverrides.bSpatialize = true;
			A->RegisterComponent();
			A->SetVolumeMultiplier(0.001f);
			A->Play(FMath::FRandRange(0.f, 4.f));
		}
	}
	UE_LOG(LogA9Sky, Display, TEXT("[A9] GOK basladi: %s, sure %.0f sn, basladigi yer %.0f %.0f %.0f"), SkyName[Kind], S.Life, S.A.X, S.A.Y, S.A.Z);
}

void AA9ExpeditionController::TickSkyShow(float Dt)
{
	if (!Camera || !Tunnel || Dt <= 0.f) { return; }
	const FVector Cam = Camera->GetComponentLocation() / 100.0;
	// Bölge değişince (üs, kasaba, ev) eski olaylar geride kalır.
	if (FVector::Dist2D(Cam, SkyWas) > 1500.0) { ClearSky(); if (SkyWait.Num() != SkyKinds) { SkyWait.SetNum(SkyKinds); for (int32 k = 0; k < SkyKinds; ++k) { SkyWait[k] = FMath::FRandRange(SkyFirst[k][0], SkyFirst[k][1]); } } }
	SkyWas = Cam;
	const bool bStorm = StormNow > 0.f && AtHome() + AtTown() > 0;
	int32 Big = 0;
	for (const FA9SkyShow& S : SkyShows) { Big += S.Kind != SkyBirds && S.Kind != SkyLiner && S.Kind != SkyField ? 1 : 0; }
	for (int32 k = 0; k < SkyWait.Num(); ++k)
	{
		SkyWait[k] -= Dt;
		if (SkyWait[k] > 0.f) { continue; }
		const bool bBusy = (k != SkyBirds && k != SkyLiner && k != SkyField && Big >= 2) || (bStorm && k != SkyHeli) || (k == SkyBirds && Dawn > 0.75f) || SkyShows.ContainsByPredicate([k](const FA9SkyShow& S) { return S.Kind == k; });
		if (bBusy) { SkyWait[k] = FMath::FRandRange(15.f, 50.f); continue; }
		SkyWait[k] = FMath::FRandRange(SkyNext[k][0], SkyNext[k][1]);
		StartSky(k, FVector::ZeroVector);
	}
	if (SkyShows.Num() == 0) { if (SkySmoke) { SkySmoke->DestroyComponent(); SkySmoke = nullptr; } return; }

	const bool bEveningPlace = AtHome() || AtTown();
	const FLinearColor Haze = FMath::Lerp(bEveningPlace ? FLinearColor(0.74f, 0.62f, 0.50f) : FLinearColor(0.52f, 0.63f, 0.76f), FLinearColor(0.030f, 0.040f, 0.070f), FMath::Clamp(Dawn, 0.f, 1.f));
	const bool bRoof = UnderRoof();
	int32 Puff = 0;
	bool bSmoke = false;
	for (const FA9SkyShow& S : SkyShows) { bSmoke |= S.Kind == SkyLaunch || S.Kind == SkyLiner; }
	if (bSmoke && !SkySmoke)
	{
		if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_GK_Levha.SM_GK_Levha"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			SkySmoke = NewObject<UInstancedStaticMeshComponent>(this);
			SkySmoke->SetMobility(EComponentMobility::Movable);
			SkySmoke->SetStaticMesh(M); SkySmoke->SetNumCustomDataFloats(5);
			SkySmoke->SetupAttachment(Root);
			SkySmoke->SetUsingAbsoluteLocation(true); SkySmoke->SetUsingAbsoluteRotation(true); SkySmoke->SetUsingAbsoluteScale(true);
			SkySmoke->SetCollisionEnabled(ECollisionEnabled::NoCollision); SkySmoke->SetCastShadow(false);
			SkySmoke->RegisterComponent();
			SkySmoke->SetWorldTransform(FTransform(Camera->GetComponentLocation()));
			for (int32 i = 0; i < SmokeMost; ++i) { SkySmoke->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector)); }
		}
	}
	const FVector SmokeAt = SkySmoke ? SkySmoke->GetComponentLocation() : FVector::ZeroVector;
	// Kameraya dönük levha: öbek (kare) ya da iki nokta arasındaki şerit.
	auto Quad = [&](const FVector& P0, const FVector& P1, double Wide, float Cover, float Warm, float Seed, bool bBand)
	{
		if (!SkySmoke || Puff >= SmokeMost || Cover <= 0.004f) { return; }
		const FVector Mid = (P0 + P1) * 0.5, See = (Cam - Mid).GetSafeNormal();
		FVector X = bBand ? (P1 - P0).GetSafeNormal() : FVector::CrossProduct(FVector::UpVector, See).GetSafeNormal();
		const FVector Y = FVector::CrossProduct(See, X).GetSafeNormal(); X = FVector::CrossProduct(Y, See);
		const double Long = bBand ? FMath::Max(FVector::VectorPlaneProject(P1 - P0, See).Size() * 1.35, Wide * 0.8) : Wide;
		SkySmoke->UpdateInstanceTransform(Puff, FTransform(FMatrix(X, Y, See, FVector::ZeroVector).ToQuat(), Mid * 100.0 - SmokeAt, FVector(Long, Wide, 1.0)), false, false, true);
		const float D[5] = { Cover, Warm, Seed, bBand ? 1.f : 0.f, static_cast<float>(1.0 - FMath::Exp(-FVector::Dist(Cam, Mid) / 26000.0)) };
		SkySmoke->SetCustomData(Puff++, MakeArrayView(D, 5), false);
	};
	TArray<FVector> Calls;      // indiği yere helikopter çağıran kapsüller
	for (FA9SkyShow& S : SkyShows)
	{
		S.T += Dt;
		FRotator R;
		for (int32 i = 0; i < S.Part.Num(); ++i)
		{
			UStaticMeshComponent* C = S.Part[i];
			const bool bOne = S.Kind == SkyBirds || S.Kind == SkyJets;
			const FVector P = S.Origin + SkyPlace(S, S.T, bOne ? i : 0, R);
			FTransform At(R, P * 100.0);
			bool bShow = true;
			if (S.Kind == SkyHeli && i > 0)      // Huey: ana rotor 324, kuyruk 1654 devir/dakika
			{
				const FTransform Spin = i == 1 ? FTransform(FRotator(0.0, FMath::Fmod(S.T * 1944.0, 360.0), 0.0), FVector(0.0, 0.0, 412.0)) : FTransform(FRotator(FMath::Fmod(S.T * 9924.0, 360.0), 0.0, 0.0), FVector(-812.0, -36.0, 400.0));
				At = Spin * At;
			}
			if (S.Kind == SkyLaunch)
			{
				bShow = S.T < LaunchEnds;
				if (i == 1)
				{
					const double Thin = FMath::SmoothStep(35.0, 120.0, S.T);      // hava seyreldikçe alev açılır ve solar
					At = FTransform(FRotator::ZeroRotator, FVector(-1620.0, 0.0, 0.0), FVector((1.0 + 0.35 * Thin) * (0.93 + 0.07 * FMath::Sin(S.T * 41.0)), 1.0 + 2.4 * Thin, 1.0 + 2.4 * Thin)) * At;
					bShow = S.T < 131.0;
					C->SetCustomPrimitiveDataFloat(6, static_cast<float>((1.0 - 0.75 * Thin) * 2.2));
				}
			}
			if (S.Kind == SkyField && i == 1) { bShow = S.V.Z < 0.0 ? S.T > 60.0 : S.T < 9.0; }      // iniş takımı inişe yakın açılır, kalkıştan sonra kapanır
			C->SetWorldTransform(At);
			C->SetVisibility(bShow);
			const double Far = FVector::Dist(P, Cam);
			C->SetCustomPrimitiveDataFloat(0, static_cast<float>(1.0 - FMath::Exp(-Far / (P.Z - Cam.Z > 3000.0 ? 30000.0 : 13000.0))));
			C->SetCustomPrimitiveDataFloat(1, Haze.R); C->SetCustomPrimitiveDataFloat(2, Haze.G); C->SetCustomPrimitiveDataFloat(3, Haze.B);
			if (S.Kind == SkyBirds)      // öndeki çırpar, arkadakiler sırayla ona uyar; arada uzun uzun süzülürler
			{
				const double Beat = FMath::Fmod(S.T - i * 0.42 + S.Seed * 7.0 + 90.0, 7.6);
				C->SetCustomPrimitiveDataFloat(4, static_cast<float>(FMath::SmoothStep(0.0, 0.5, Beat) * (1.0 - FMath::SmoothStep(2.3, 3.0, Beat))));
				C->SetCustomPrimitiveDataFloat(5, i * 0.13f + S.Seed);
			}
		}
		// ---- Duman ve iz
		if (S.Kind == SkyLaunch)
		{
			constexpr int32 Bands = 34;
			const double Last = FMath::Min(S.T, 118.0);
			for (int32 i = 0; i < Bands && Last > 0.5; ++i)
			{
				const double T0 = Last * FMath::Pow(static_cast<double>(i) / Bands, 0.8), T1 = Last * FMath::Pow((i + 1.0) / Bands, 0.8), Age = S.T - (T0 + T1) * 0.5;
				FRotator Q; FVector P0 = S.Origin + SkyPlace(S, T0, 0, Q), P1 = S.Origin + SkyPlace(S, T1, 0, Q);
				const FVector Wind = FVector(3.8, 1.6, 0.0) * Age * (0.5 + 0.5 * FMath::Sin(P0.Z * 0.0009 + S.Seed * 6.0));      // yükseklere göre değişen rüzgâr izi büker
				Quad(P0 + Wind, P1 + Wind, 15.0 + 9.5 * FMath::Sqrt(FMath::Max(Age, 0.0)) + P0.Z * 0.004, static_cast<float>(0.92 * FMath::SmoothStep(0.0, 1.0, Age) * (1.0 - FMath::SmoothStep(60.0, 190.0, Age))), Age < 1.5 ? 0.55f : 0.f, S.Seed + i * 0.071f, true);
			}
			for (int32 i = 0; i < 9; ++i)      // rampanın dibinde iki yana yayılan buhar
			{
				const double A = i * 2.4 + S.Seed * 6.0, Age = S.T - i * 0.7; if (Age < 0.0) { continue; }
				const double Spread = 26.0 * FMath::Sqrt(Age) * (0.5 + 0.06 * i); const FVector P = S.Origin + S.A + FVector(FMath::Cos(A) * Spread + 3.0 * Age, FMath::Sin(A) * Spread, 12.0 + 3.2 * FMath::Sqrt(Age));
				Quad(P, P, 46.0 + 24.0 * FMath::Sqrt(Age), static_cast<float>(0.85 * FMath::SmoothStep(0.0, 2.5, Age) * (1.0 - FMath::SmoothStep(70.0, 200.0, Age))), S.T < 9.0 ? 0.35f : 0.f, S.Seed + i * 0.13f, false);
			}
		}
		if (S.Kind == SkyLiner)
		{
			const FVector Go = S.V.GetSafeNormal(); FRotator Q; const FVector P = S.Origin + SkyPlace(S, S.T, 0, Q);
			double From = 55.0;
			for (int32 i = 0; i < 13; ++i) { const double To = From + 120.0 + 95.0 * i * i * 0.35 + 160.0 * i; Quad(P - Go * From, P - Go * To, 26.0 + From * 0.012, static_cast<float>(0.80 * FMath::Exp(-From / 7500.0)), 0.f, S.Seed + i * 0.09f, true); From = To * 0.985; }
		}
		// ---- Ses: kaynağın sesi çıkardığı an ve yer (birkaç adımda bulunur)
		if (S.Sound)
		{
			double Ago = S.Ago > 0.0 ? S.Ago : FVector::Dist(S.Origin + SkyPlace(S, S.T, 0, R), Cam) / SoundSpeed;
			FVector From = Cam;
			for (int32 i = 0; i < 5; ++i) { From = S.Origin + SkyPlace(S, S.T - Ago, 0, R); Ago = FVector::Dist(From, Cam) / SoundSpeed; }
			const double Then = S.T - Ago, Far = Ago * SoundSpeed;
			const double Rate = S.Ago > 0.0 ? FMath::Clamp((Ago - S.Ago) / Dt, -0.75, 0.75) : 0.0; S.Ago = Ago;      // gecikmenin değişimi: Doppler
			float Loud = Then > 0.0 ? static_cast<float>(FMath::Min(1.0, S.Power / FMath::Max(Far, 1.0))) : 0.f;
			if (S.Kind == SkyLaunch) { Loud *= static_cast<float>(FMath::SmoothStep(0.0, 6.0, Then) * (1.0 - FMath::SmoothStep(112.0, 131.0, Then))) * 0.95f; }
			else if (S.Kind == SkyLiner) { Loud *= 0.45f; }
			else { Loud *= static_cast<float>(FMath::Clamp(Then / 4.0, 0.0, 1.0)); }
			S.Quiet = FMath::FInterpTo(S.Quiet, bRoof ? 0.16f : bDriving ? 0.45f : 1.f, Dt, 3.f);
			const FVector Dir = (From - Cam).GetSafeNormal();
			S.Sound->SetWorldLocation((Cam + Dir * FMath::Min(Far, 80.0)) * 100.0);
			S.Sound->SetVolumeMultiplier(FMath::Max(Loud * S.Quiet, 0.001f));
			S.Sound->SetPitchMultiplier(FMath::Clamp(static_cast<float>(1.0 - Rate) * (S.Kind == SkyLiner ? 0.62f : 1.f), 0.35f, 2.f));
			S.Sound->SetLowPassFilterEnabled(true);
			S.Sound->SetLowPassFilterFrequency(FMath::Clamp(static_cast<float>(16000.0 * FMath::Exp(-Far / 1900.0)) + 260.f, 120.f, bRoof ? 420.f : 16000.f));
			if ((S.Say -= Dt) <= 0.f) { S.Say = 10.f; UE_LOG(LogA9Sky, Display, TEXT("[A9] GOK %s %.0f sn, uzaklik %.0f m, ses gecikmesi %.1f sn, siddet %.3f, doppler %.3f"), SkyName[S.Kind], S.T, FVector::Dist(S.Origin + SkyPlace(S, S.T, 0, R), Cam), Ago, Loud, 1.0 - Rate); }
		}
		if (S.Kind == SkySplash && !S.bCalled && S.T > S.Life - 75.0) { S.bCalled = true; Calls.Add(S.A + S.V * S.Life); }
	}
	if (SkySmoke)
	{
		for (int32 i = Puff; i < SmokeWas; ++i) { SkySmoke->UpdateInstanceTransform(i, FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), false, false, true); }
		SmokeWas = Puff;
		SkySmoke->MarkRenderStateDirty();
	}
	for (int32 i = SkyShows.Num() - 1; i >= 0; --i) { if (SkyShows[i].T > SkyShows[i].Life + (SkyShows[i].Sound ? FMath::Min(SkyShows[i].Ago, 30.0) : 0.0)) { EndSky(SkyShows[i]); SkyShows.RemoveAt(i); } }
	for (const FVector& C : Calls) { StartSky(SkyHeli, C); }
}

FString AA9ExpeditionController::SkyTest(int32 Kind)
{
	if (Kind >= 1 && Kind <= SkyKinds) { StartSky(Kind - 1, FVector::ZeroVector); }
	FString T = FString::Printf(TEXT("GOK olay %d, duman %d;"), SkyShows.Num(), SmokeWas);
	for (int32 k = 0; k < SkyWait.Num(); ++k) { T += FString::Printf(TEXT(" %s %.0f sn"), SkyName[k], SkyWait[k]); }
	return T;
}
