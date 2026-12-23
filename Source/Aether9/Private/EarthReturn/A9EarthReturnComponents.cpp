// A9EarthReturnComponents.cpp

#include "EarthReturn/A9EarthReturnComponents.h"

#include "HAL/IConsoleManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NiagaraComponent.h"

namespace
{
	UMaterialInstanceDynamic* MakeMID(UStaticMeshComponent* Mesh, int32 Slot, const TCHAR* Material)
	{
		UMaterialInterface* M = Material ? Cast<UMaterialInterface>(AA9EarthReturnController::LoadPack(Material)) : nullptr;
		return Mesh ? Mesh->CreateDynamicMaterialInstance(Slot, M ? M : Mesh->GetMaterial(Slot)) : nullptr;
	}
	float Ease(float X) { X = FMath::Clamp(X, 0.f, 1.f); return X * X * (3.f - 2.f * X); }
}

// ---------------------------------------------------------------- Isı kalkanı

void UA9HeatShieldController::Build(AA9EarthReturnController* InOwner)
{
	Super::Build(InOwner);
	Shield = Owner->AddMesh(TEXT("SM_ER_IsiKalkani"), Owner->GetCapsule());
	ShieldMID = MakeMID(Shield, 0, TEXT("Materials/HeatShield/MI_HeatShield_PreEntry"));
	BodyMID = MakeMID(Owner->GetCapsuleBody(), 0, nullptr);
	Plasma = Owner->AddMesh(TEXT("SM_ER_Plazma"), Owner->GetCapsule(), false);
	Plasma->SetUsingAbsoluteRotation(true);
	Plasma->SetVisibility(false);
	Plasma->SetRelativeScale3D(FVector(0.86));
	PlasmaFx = Owner->AddFx(TEXT("NS_ReEntryPlasma"), Plasma);
}

void UA9HeatShieldController::Step(float Dt)
{
	const FA9ReentrySimulation& S = Owner->GetSim();
	const bool bWet = S.Fate == EA9ReentryFate::Splashed;
	const float Rate = bWet ? 0.f : static_cast<float>(S.HeatRate);
	// Yüzey ısınması gaz akısından biraz geç gelir, geç soğur.
	const float Target = FMath::Clamp(FMath::Pow(Rate / FullGlowHeatRate, 0.6f), 0.f, 1.f);
	HeatProgress = FMath::FInterpTo(HeatProgress, Target, Dt, Target > HeatProgress ? 1.6f : 0.30f);
	AblationAmount = FMath::Clamp(static_cast<float>(S.HeatLoad) / FullAblationLoad, 0.f, 1.f);
	if (ShieldMID)
	{
		ShieldMID->SetScalarParameterValue(TEXT("HeatProgress"), HeatProgress);
		ShieldMID->SetScalarParameterValue(TEXT("EmissiveIntensity"), EmissiveIntensity);
		ShieldMID->SetVectorParameterValue(TEXT("ThermalColor"), ThermalColor);
		ShieldMID->SetScalarParameterValue(TEXT("AblationAmount"), AblationAmount);
		ShieldMID->SetScalarParameterValue(TEXT("SurfaceRoughness"), SurfaceRoughness);
		ShieldMID->SetScalarParameterValue(TEXT("HeatDistortionIntensity"), HeatDistortionIntensity);
	}
	if (BodyMID)
	{
		BodyMID->SetScalarParameterValue(TEXT("Scorch"), AblationAmount);
		BodyMID->SetScalarParameterValue(TEXT("Glow"), HeatProgress);
	}
	const float Gas = FMath::Clamp(FMath::Pow(Rate / FullGlowHeatRate, 0.7f), 0.f, 1.2f);
	Owner->SetParam(TEXT("Plasma"), Gas);
	const bool bOn = Gas > 0.02f;
	Plasma->SetVisibility(bOn);
	Plasma->SetWorldRotation(FRotationMatrix::MakeFromZ(Owner->GetFlowUp()).ToQuat());
	if (PlasmaFx && bOn != bFxOn)
	{
		bFxOn = bOn;
		if (bOn) { PlasmaFx->Activate(true); } else { PlasmaFx->Deactivate(); }
	}
}

// ---------------------------------------------------------------- Paraşütler

UA9ParachuteController::FCanopy UA9ParachuteController::MakeCanopy(const TCHAR* Material, const TCHAR* RopeMaterial, float RadiusScale, float LengthScale, float Phase)
{
	FCanopy C;
	C.Mesh = Owner->AddMesh(TEXT("SM_ER_Parasut"), Owner->GetCapsule());
	C.Mesh->SetUsingAbsoluteRotation(true);
	C.Mesh->SetBoundsScale(1.6f);
	C.Mesh->SetVisibility(false);
	C.Cloth = MakeMID(C.Mesh, 0, Material);
	C.Rope = MakeMID(C.Mesh, 1, RopeMaterial);
	C.Phase = Phase;
	for (UMaterialInstanceDynamic* M : { C.Cloth.Get(), C.Rope.Get() })
	{
		if (!M) { continue; }
		M->SetScalarParameterValue(TEXT("RadiusCm"), 860.f * RadiusScale);
		M->SetScalarParameterValue(TEXT("LineCm"), 3000.f * LengthScale);
		M->SetScalarParameterValue(TEXT("Phase"), Phase);
		KeepAlive.Add(M);
	}
	KeepAlive.Add(C.Mesh);
	return C;
}

void UA9ParachuteController::Build(AA9EarthReturnController* InOwner)
{
	Super::Build(InOwner);
	for (int32 i = 0; i < 2; ++i) { Drogues.Add(MakeCanopy(TEXT("Materials/Fabric/MI_Parachute_Drogue"), TEXT("Materials/Fabric/MI_Suspension_Line"), 0.25f, 0.62f, i * 2.1f)); }
	for (int32 i = 0; i < 3; ++i) { Mains.Add(MakeCanopy(TEXT("Materials/Fabric/MI_Parachute_Main"), TEXT("Materials/Fabric/MI_Suspension_Line"), 1.f, 1.f, i * 1.7f + 0.6f)); }
}

void UA9ParachuteController::Shape(FCanopy& C, float Stream, float Fill, float Flutter)
{
	for (UMaterialInstanceDynamic* M : { C.Cloth.Get(), C.Rope.Get() })
	{
		if (!M) { continue; }
		M->SetScalarParameterValue(TEXT("Stream"), Stream);
		M->SetScalarParameterValue(TEXT("Fill"), Fill);
		M->SetScalarParameterValue(TEXT("Flutter"), Flutter * FlutterAmount);
	}
}

void UA9ParachuteController::ReleaseMains()
{
	if (ReleaseTime < 0.f) { ReleaseTime = 0.f; }
}

void UA9ParachuteController::Step(float Dt)
{
	const FA9ReentrySimulation& S = Owner->GetSim();
	const float T = Owner->GetClock();
	const FVector Up = Owner->GetFlowUp();
	const FVector Side = FVector::CrossProduct(Up, FVector(0.2, 1.0, 0.1)).GetSafeNormal();
	const FVector Side2 = FVector::CrossProduct(Up, Side);
	const FVector Hatch = Owner->GetCapsule()->GetUpVector() * 315.0;

	// Frenleme paraşütleri: ip çıkışı 0.7 s, dolma benzetimden; ana paraşüt açılınca kopup geride kalırlar.
	const bool bDrogue = S.DrogueTime >= 0.0;
	if (bDrogue && S.MainTime >= 0.0) { DrogueGone = DrogueGone < 0.f ? 0.f : DrogueGone + Dt; }
	for (int32 i = 0; i < Drogues.Num(); ++i)
	{
		FCanopy& C = Drogues[i];
		const bool bShow = bDrogue && DrogueGone < 6.f;
		C.Mesh->SetVisibility(bShow);
		if (!bShow) { continue; }
		const float Out = Ease(static_cast<float>(S.DrogueTime) / 0.7f);
		const float Fill = S.bDrogueTorn ? 0.05f : Ease((static_cast<float>(S.DrogueTime) - 0.5f) / 1.5f);
		const float Lean = (i ? 1.f : -1.f) * 7.f;
		const FVector Dir = (Up + Side * FMath::Tan(FMath::DegreesToRadians(Lean + 1.6f * FMath::Sin(T * 2.1f + C.Phase))) + Side2 * 0.03 * FMath::Sin(T * 1.7f + C.Phase)).GetSafeNormal();
		C.Mesh->SetRelativeLocation(FVector(0, 0, 315));
		const double Gone = DrogueGone > 0.f ? 2500.0 * DrogueGone * (1.0 + DrogueGone) : 0.0;
		C.Mesh->SetWorldLocationAndRotation(Owner->GetCapsule()->GetComponentLocation() + Hatch + Up * Gone, FRotationMatrix::MakeFromZX(Dir, Side).ToQuat());
		Shape(C, Out, Fill * (DrogueGone > 0.f ? 0.7f : 1.f), S.bDrogueTorn ? 4.f : 1.4f);
	}

	const bool bMain = S.MainTime >= 0.0;
	if (ReleaseTime >= 0.f) { ReleaseTime += Dt; }
	for (int32 i = 0; i < Mains.Num(); ++i)
	{
		FCanopy& C = Mains[i];
		const bool bShow = bMain && ReleaseTime < 11.f;
		C.Mesh->SetVisibility(bShow);
		if (!bShow) { continue; }
		const float Mt = static_cast<float>(S.MainTime);
		const float Out = Ease((Mt - 0.15f * i) / 1.1f);
		const bool bGood = i < S.GoodMains;
		// Benzetimdeki sürükleme alanı oranı -> yarıçap oranı (alan ~ r^2).
		const float Fill = bGood ? FMath::Sqrt(static_cast<float>(S.MainFill())) * Ease((Mt - 0.6f) / 1.2f) : 0.05f;
		const float Az = i * 2.f * PI / 3.f + 0.5f;
		float LeanDeg = FMath::Lerp(5.f, 17.f, Fill) + 1.3f * FMath::Sin(T * 0.9f + C.Phase);
		FVector Out3 = Side * FMath::Cos(Az) + Side2 * FMath::Sin(Az);
		FVector Base = Owner->GetCapsule()->GetComponentLocation() + Hatch;
		float Collapse = 1.f;
		if (ReleaseTime >= 0.f)
		{
			// Bırakıldı: rüzgârla yana sürüklenir, söner ve suya serilir.
			const float K = Ease(ReleaseTime / 7.f);
			LeanDeg = FMath::Lerp(LeanDeg, 84.f, K);
			Out3 = FMath::Lerp(Out3, FVector(-0.3, 1.0, 0.0), K).GetSafeNormal();
			Base += FVector(-0.3, 1.0, 0.0) * 900.0 * K;
			Base.Z = FMath::Lerp(Base.Z, Owner->GetWaterZ() + 30.0, static_cast<double>(K));
			Collapse = FMath::Lerp(1.f, 0.42f, K);
		}
		const FVector Wind = FVector(0, 1, 0) * FMath::Tan(FMath::DegreesToRadians(WindDeg)) * (S.AltitudeM < 3000.0 ? 1.0 : 0.3);
		const FVector Dir = (Up + Out3 * FMath::Tan(FMath::DegreesToRadians(LeanDeg)) + Wind).GetSafeNormal();
		C.Mesh->SetWorldLocationAndRotation(Base, FRotationMatrix::MakeFromZX(Dir, Side).ToQuat());
		Shape(C, Out, Fill * Collapse, bGood ? FMath::Lerp(2.f, 0.6f, Fill) : 5.f);
	}
}

// ---------------------------------------------------------------- Suya iniş

float UA9SplashdownController::WaveHeight(const FVector2D& P, float T)
{
	// M_Ocean_Base ile AYNI katsayılar.
	return 34.f * FMath::Sin(P.X * 0.00150f + P.Y * 0.00060f + T * 0.95f)
		+ 20.f * FMath::Sin(-P.X * 0.00110f + P.Y * 0.00290f + T * 1.30f)
		+ 9.f * FMath::Sin(P.X * 0.00520f + P.Y * 0.00410f + T * 1.90f);
}

void UA9SplashdownController::Build(AA9EarthReturnController* InOwner)
{
	Super::Build(InOwner);
	SplashFx = Owner->AddFx(TEXT("NS_Splashdown"), Owner->GetRootComponent());
	RingFx = Owner->AddFx(TEXT("NS_SplashdownRing"), Owner->GetRootComponent());
	for (UNiagaraComponent* F : { SplashFx.Get(), RingFx.Get() }) { if (F) { F->SetUsingAbsoluteLocation(true); F->SetUsingAbsoluteRotation(true); } }
}

void UA9SplashdownController::Impact(float SpeedMs)
{
	Since = 0.f;
	ImpactSpeed = SpeedMs;
	Owner->PlayOne(TEXT("SW_ER_Suya_Inis"), 1.f);
	for (UNiagaraComponent* F : { SplashFx.Get(), RingFx.Get() })
	{
		if (!F) { continue; }
		F->SetWorldLocation(FVector(Owner->GetStage().X, Owner->GetStage().Y, Owner->GetWaterZ()));
		F->Activate(true);
	}
}

void UA9SplashdownController::Step(float Dt)
{
	if (Since < 0.f) { return; }
	const float Before = Since;
	Since += Dt;
	if (Before < 0.5f && Since >= 0.5f)
	{
		// Su sütunu yarım saniyede atılır; havadaki damlalar düşmeyi sürdürür.
		for (UNiagaraComponent* F : { SplashFx.Get(), RingFx.Get() }) { if (F) { F->Deactivate(); } }
	}
	Owner->SetParam(TEXT("SplashTime"), Since);

	// Kapsül önce batar, sonra yüzeye çıkar ve dalgayla yalpalar (sönümlü yaylanma + dalga eğimi).
	const float T = Owner->GetClock();
	const float H = WaveHeight(FVector2D::ZeroVector, T);
	const float D = 60.f;
	const FVector2D Slope((WaveHeight(FVector2D(D, 0), T) - H) / D, (WaveHeight(FVector2D(0, D), T) - H) / D);
	const float Plunge = -ImpactSpeed * 16.f * FMath::Exp(-Since * 0.75f) * FMath::Sin(FMath::Min(Since * 2.1f, 60.f));
	const float Rock = 13.f * FMath::Exp(-Since * 0.28f) * FMath::Sin(Since * 1.9f);
	const FVector Loc(Owner->GetStage().X, Owner->GetStage().Y, Owner->GetWaterZ() - 62.0 + H + Plunge);
	const FVector Up = FVector(-Slope.X * 1.6f + FMath::Sin(FMath::DegreesToRadians(Rock)), -Slope.Y * 1.6f + 0.35f * FMath::Sin(FMath::DegreesToRadians(Rock)), 1.0).GetSafeNormal();
	const FQuat Want = FQuat::FindBetweenNormals(FVector::UpVector, Up);
	USceneComponent* C = Owner->GetCapsule();
	const float K = 1.f - FMath::Exp(-Dt * 5.f);
	C->SetWorldLocationAndRotation(FMath::Lerp(C->GetComponentLocation(), Loc, static_cast<double>(Since < 0.3f ? 1.f : K)), FQuat::Slerp(C->GetComponentQuat(), Want, K));
}

// ---------------------------------------------------------------- Kurtarma

void UA9RecoveryController::Build(AA9EarthReturnController* InOwner)
{
	Super::Build(InOwner);
	Balls = Owner->AddMesh(TEXT("SM_ER_Toplar"), Owner->GetCapsule());
	Collar = Owner->AddMesh(TEXT("SM_ER_Yaka"), Owner->GetCapsule());
	Collar->SetRelativeLocation(FVector(0, 0, 48));
	Raft = Owner->AddMesh(TEXT("SM_ER_Sal"), Owner->GetRootComponent());
	// Yenilenen araçlar; a9.AracEski 1 = eski yer tutucular.
	const IConsoleVariable* Old = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.AracEski"));
	const bool bNew = !Old || Old->GetInt() == 0;
	Heli = Owner->AddMesh(bNew ? TEXT("/Game/Aether9/Vehicles/Meshes/SM_AV_Helikopter.SM_AV_Helikopter") : TEXT("SM_ER_Helikopter"), Owner->GetRootComponent());
	Rotor = Owner->AddMesh(bNew ? TEXT("/Game/Aether9/Vehicles/Meshes/SM_AV_Rotor.SM_AV_Rotor") : TEXT("SM_ER_Rotor"), Heli, false);
	Rotor->SetRelativeLocation(FVector(60, 0, 292));
	Ship = Owner->AddMesh(bNew ? TEXT("/Game/Aether9/Vehicles/Meshes/SM_AV_KurtarmaGemisi.SM_AV_KurtarmaGemisi") : TEXT("SM_ER_Gemi"), Owner->GetRootComponent(), false);
	Spray = Owner->AddFx(TEXT("NS_RotorWash"), Owner->GetRootComponent());
	for (UStaticMeshComponent* M : { Balls.Get(), Collar.Get(), Raft.Get(), Heli.Get(), Rotor.Get(), Ship.Get() }) { M->SetVisibility(false); }
}

void UA9RecoveryController::BeginCollar()
{
	if (CollarTime >= 0.f) { return; }
	CollarTime = 0.f;
	Owner->PlayOne(TEXT("SW_ER_Sisirme"), 0.9f);
}

void UA9RecoveryController::BeginHelicopter()
{
	if (HeliTime >= 0.f) { return; }
	HeliTime = 0.f;
	HeliSound = Owner->AddLoop(TEXT("SW_ER_Helikopter"));
}

FVector UA9RecoveryController::GetHelicopterLocation() const { return Heli->GetComponentLocation(); }

void UA9RecoveryController::Step(float Dt)
{
	const FVector Sea(Owner->GetStage().X, Owner->GetStage().Y, Owner->GetWaterZ());
	const float T = Owner->GetClock();
	if (BallTime >= 0.f)
	{
		BallTime += Dt;
		Balls->SetVisibility(true);
		const float K = FMath::Max(Ease(BallTime / 3.5f), 0.05f);
		// Balonlar kapsül tepesinde büyür (ölçek tepe noktasına göre).
		Balls->SetRelativeScale3D(FVector(K));
		Balls->SetRelativeLocation(FVector(0, 0, 300.f * (1.f - K)));
		Ship->SetVisibility(true);
		Ship->SetWorldLocationAndRotation(Sea + FVector(150000, 62000, -300), FRotator(0, 200, 0));
	}
	if (CollarTime >= 0.f)
	{
		CollarTime += Dt;
		const float K = Ease(CollarTime / 5.f);
		Collar->SetVisibility(true);
		// Önce gövdeye sarılı dar şerit, sonra hava dolar: dışa ve yukarı büyür.
		Collar->SetRelativeScale3D(FVector(FMath::Lerp(0.90f, 1.f, K), FMath::Lerp(0.90f, 1.f, K), FMath::Lerp(0.12f, 1.f, K)));
		Raft->SetVisibility(true);
		const FVector2D P(-620.f + 160.f * FMath::Exp(-CollarTime * 0.3f), 260.f);
		const float H = UA9SplashdownController::WaveHeight(P, T);
		const float Hx = UA9SplashdownController::WaveHeight(P + FVector2D(80, 0), T);
		const float Hy = UA9SplashdownController::WaveHeight(P + FVector2D(0, 80), T);
		const FQuat Q = FQuat::FindBetweenNormals(FVector::UpVector, FVector(-(Hx - H) / 80.f, -(Hy - H) / 80.f, 1.f).GetSafeNormal());
		Raft->SetWorldLocationAndRotation(Sea + FVector(P.X, P.Y, H + 6.f), Q * FRotator(0, 28, 0).Quaternion());
	}
	if (HeliTime >= 0.f)
	{
		HeliTime += Dt;
		const float K = FMath::Clamp(HeliTime / ApproachSeconds, 0.f, 1.f);
		const float S = 1.f - FMath::Pow(1.f - K, 2.2f);
		const FVector From(52000, 21000, 9000), To(900, 1500, 1250);
		const FVector Bob(35.f * FMath::Sin(T * 0.7f), 45.f * FMath::Sin(T * 0.5f + 1.f), 22.f * FMath::Sin(T * 0.9f));
		const FVector Loc = Sea + FMath::Lerp(From, To, static_cast<double>(S)) + Bob * S;
		const float Flare = 13.f * FMath::Sin(PI * FMath::Pow(K, 2.5f));   // yaklaşma sonunda burun kalkar
		Heli->SetVisibility(true); Rotor->SetVisibility(true);
		Heli->SetWorldLocationAndRotation(Loc, FRotator(-5.f * (1.f - K) + Flare, 200.f + 14.f * S, 2.f * FMath::Sin(T * 0.6f)));
		// 203 dev/dk; ekranda titreme yapmasın diye dönüş karesi sınırlı.
		Spin = FMath::Fmod(Spin + Dt * 1218.f, 360.f);
		Rotor->SetRelativeRotation(FRotator(0, Spin, 0));
		if (HeliSound)
		{
			const FVector Ear = Owner->GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation();
			const float Dist = FMath::Min(FVector::Dist(Ear, Loc), FVector::Dist(Sea, Loc) + 800.0) * 0.01f;
			HeliSound->SetVolumeMultiplier(FMath::Clamp(26.f / FMath::Max(Dist, 26.f), 0.f, 1.f) * 0.85f);
		}
		Owner->SetParam(TEXT("Downwash"), FMath::Clamp((K - 0.75f) * 4.f, 0.f, 1.f));
		if (Spray && K > 0.85f && !Spray->IsActive()) { Spray->SetWorldLocation(Sea + FVector(To.X, To.Y, 40)); Spray->Activate(true); }
	}
}
