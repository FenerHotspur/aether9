// A9ExpeditionMoto.cpp : 1968 motosikleti, oyuncunun ana aracı. Hareket A9MotoSim.h'dedir (saniyede 960 adım); burası zemini ve yağışı okur, modeli, elleri, gözü, sesi, farı ve titreşimi ona uydurur.
// Üs, kasaba, ev ve silo geçişleri bisikletinkiyle aynıdır: binildiğinde bBike de doğrudur ve BikeNow motosikletin yerini taşır; bisikletin kendi durumu CycleKept'te bekler.
// Model: Tools/a9_motosiklet.py. Eksen: tünel, metre, sağ elli; sıfır ön tekerin yere değdiği nokta, +X ön, +Y sol.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/SkeletalMesh.h"
#include "Gamepad/A9Gamepad.h"
#include "Materials/MaterialInterface.h"
#include "Player/A9HandSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Moto, Log, All);

namespace
{
	const FVector MotoParkAt(20.4, -5.2, 0.0);                // Kapı 3'ün çıkışındaki beton cep
	constexpr double MotoParkYaw = 14.0;
	const FVector YokeAt(-0.2949, 0.0, 0.8591), SteerAxis(-0.4915, 0.0, 0.8709), FrontAxle(0.0, 0.0, 0.3365), RearAxle(-1.63, 0.0, 0.323), SwingAt(-1.277, 0.0, 0.338), KickAt(-1.0534, -0.135, 0.2973), StandAt(-0.6385, 0.13, 0.1758);
	const FVector SpeedoAt(-0.6123, 0.0, 1.0002), GripsAt(-0.5462, 0.4239, 1.0727), LampAt(-0.2283, 0.0, 0.948), Rider(-1.10, 0.0, 1.47);
	constexpr double SpeedoTilt = -57.8;
	constexpr float Catch = 1.30f;                            // marştan sonra motorun tuttuğu an, s
	FVector Uf(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }
	FA9HandPose BarFist(float Brake)
	{
		FA9HandPose P;
		const float B[15] = { 58, 74, 42,  62, 78, 44,  64, 80, 44,  62, 78, 42,  20, 40, 36 };
		for (int32 i = 0; i < 15; ++i) { P.Bend[i] = B[i]; }
		if (Brake > 0.02f) { for (int32 i = 0; i < 6; ++i) { P.Bend[i] = FMath::Lerp(i % 3 == 0 ? 18.f : 34.f, B[i], Brake); } }
		P.Oppose = 26.f;
		return P;
	}
}

void AA9ExpeditionController::BuildMoto(USceneComponent* Parent)
{
	if (Moto.Frame || !Parent) { return; }
	auto Path = [](const TCHAR* N) { return FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_MT_")) + N; };
	Moto.Frame = AddMesh(Path(TEXT("Govde")), Parent);
	if (!Moto.Frame) { return; }
	Moto.Fork = AddMesh(Path(TEXT("Catal")), Moto.Frame, FTransform(Uf(YokeAt) * 100.0));
	Moto.Slider = AddMesh(Path(TEXT("Kizak")), Moto.Fork, FTransform(Uf(FrontAxle - YokeAt) * 100.0));
	Moto.Wheel[0] = AddMesh(Path(TEXT("OnTeker")), Moto.Slider);
	Moto.Swing = AddMesh(Path(TEXT("Salincak")), Moto.Frame, FTransform(Uf(SwingAt) * 100.0));
	Moto.Wheel[1] = AddMesh(Path(TEXT("ArkaTeker")), Moto.Swing, FTransform(Uf(RearAxle - SwingAt) * 100.0));
	Moto.Kick = AddMesh(Path(TEXT("Mars")), Moto.Frame, FTransform(Uf(KickAt) * 100.0));
	Moto.Stand = AddMesh(Path(TEXT("Ayak")), Moto.Frame, FTransform(Uf(StandAt) * 100.0));
	Moto.Needle = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Ibre"), Moto.Frame, FTransform(FRotator(SpeedoTilt, 0.0, 0.0), Uf(SpeedoAt) * 100.0, FVector(0.88)), false);
	MotoNow = A9Moto::FState();
	MotoNow.X = MotoParkAt.X; MotoNow.Y = MotoParkAt.Y; MotoNow.Yaw = FMath::DegreesToRadians(MotoParkYaw);
	PoseMoto(0.f);
}

void AA9ExpeditionController::ClearMoto()
{
	if (bMoto) { LeaveMoto(); }
	auto Drop = [](auto& C) { if (C) { C->DestroyComponent(); C = nullptr; } };
	Drop(Moto.Needle); Drop(Moto.Stand); Drop(Moto.Kick); Drop(Moto.Wheel[0]); Drop(Moto.Wheel[1]); Drop(Moto.Slider); Drop(Moto.Swing); Drop(Moto.Fork); Drop(Moto.Frame);
}

bool AA9ExpeditionController::AtMoto(const FVector& L) const
{
	if (!Moto.Frame || bBike) { return false; }
	const FVector D = FRotator(0.0, FMath::RadiansToDegrees(MotoNow.Yaw), 0.0).UnrotateVector(L - FVector(MotoNow.X, MotoNow.Y, L.Z));
	return D.X > -2.3 && D.X < 0.8 && FMath::Abs(D.Y) < 1.35;
}

void AA9ExpeditionController::EnterMoto()
{
	if (bBike || bDriving || bCrane || !Moto.Frame) { return; }
	if (MotoFall > 0.f)      // yerde yatıyor: önce kaldırılır
	{
		MotoFall = 0.f; MotoNow.bDown = false; MotoNow.Lean = 0.09; MotoNow.LeanRate = 0.0;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_1"), 0.6f, 0.8f); PoseMoto(0.f);
		UE_LOG(LogA9Moto, Display, TEXT("[A9] MOTOSIKLET kaldirildi"));
		return;
	}
	CycleKept = BikeNow;
	bBike = bMoto = true;
	const double X = MotoNow.X, Y = MotoNow.Y, Yaw = MotoNow.Yaw;
	MotoNow = A9Moto::FState(); MotoNow.X = X; MotoNow.Y = Y; MotoNow.Yaw = Yaw; MotoNow.Lean = 0.12;
	BikeNow = A9Bike::FState(); BikeNow.X = X; BikeNow.Y = Y; BikeNow.Yaw = Yaw; BikeNow.bReady = true;
	WalkSpeed = FVector::ZeroVector; WalkYaw = 0.f; WalkPitch = -15.f; BikeSince = 0.f; BikeTurn = 0.f; BikeKick = 0.f; BikeFov = 88.f; MotoManual = 0.f; MotoSteps = 0;
	for (int32 i = 0; i < BikeSounds; ++i)
	{
		static const TCHAR* const N[BikeSounds] = { TEXT("BK_Asfalt"), TEXT("BK_Cakil"), TEXT("BK_Cimen"), TEXT("BK_Ruzgar"), TEXT("DV_Lastik"), TEXT("DV_Islak"), TEXT("MT_Surt") };
		BikeMix[i] = 0.f;
		if (!BikeLoop[i]) { BikeLoop[i] = AddLoop(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_%s"), N[i])); }
	}
	for (int32 s = 0; s < 2; ++s)
	{
		if (BikeHand[s]) { continue; }
		const FString N = FString::Printf(TEXT("SK_HD_Ic_%s"), s ? TEXT("Sol") : TEXT("Sag"));
		USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Hands/Meshes/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Moto, Warning, TEXT("[A9] El modeli yok: %s"), *N); break; }
		UPoseableMeshComponent* C = NewObject<UPoseableMeshComponent>(this);
		C->SetupAttachment(Moto.Fork);
		C->SetSkinnedAssetAndUpdate(M);
		if (UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_HD_Surucu.M_HD_Surucu"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { for (int32 i = 0; i < C->GetNumMaterials(); ++i) { C->SetMaterial(i, Mat); } }
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetBoundsScale(2.f);
		C->RegisterComponent();
		BikeHand[s] = C;
		for (int32 i = 0; i < FA9HandRig::Bones; ++i) { BikeBones[s][i] = C->GetBoneTransformByName(FA9HandRig::BoneName(i), EBoneSpaces::ComponentSpace); }
	}
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_3"), 0.4f, 1.15f);
	UE_LOG(LogA9Moto, Display, TEXT("[A9] MOTOSIKLET bindi"));
}

void AA9ExpeditionController::LeaveMoto()
{
	if (!bMoto) { return; }
	const bool bFell = MotoFall > 0.f;
	bBike = bMoto = false; BikeTest = 0.f; MotoNow.U = MotoNow.W = MotoNow.R = 0.0; MotoNow.bRun = false; MotoNow.Rpm = 0.0;
	for (TObjectPtr<UAudioComponent>& C : BikeLoop) { if (C) { C->Stop(); C->DestroyComponent(); C = nullptr; } }
	for (TObjectPtr<UPoseableMeshComponent>& H : BikeHand) { if (H) { H->DestroyComponent(); H = nullptr; } }
	if (Moto.Beam) { Moto.Beam->DestroyComponent(); Moto.Beam = nullptr; }
	StopMotor(true);
	A9Gamepad::SetHum(this, 0.f);
	const FRotator Way(0.0, FMath::RadiansToDegrees(MotoNow.Yaw), 0.0);
	for (const FVector& Side : { FVector(-1.1, bFell ? 1.7 : 0.95, 0.0), FVector(-1.1, bFell ? -1.7 : -0.95, 0.0), FVector(-2.8, 0.0, 0.0), FVector(1.1, 0.0, 0.0) })
	{
		PutWalker(FVector(MotoNow.X, MotoNow.Y, 0.0) + Way.RotateVector(Side));
		if (WalkerFits()) { break; }
	}
	WalkYaw = FRotator::NormalizeAxis(260.0 - Way.Yaw + (bFell ? 0.0 : WalkYaw)); WalkPitch = bFell ? -20.f : 0.f;
	BikeNow = CycleKept; BikeNow.V = 0.0; BikeNow.bReady = false;
	PoseMoto(0.f);
	UE_LOG(LogA9Moto, Display, TEXT("[A9] MOTOSIKLET indi: %.1f %.1f%s"), MotoNow.X, MotoNow.Y, bFell ? TEXT(" (dustu)") : TEXT(""));
}

/** Gas, Brake, Rear 0-1; Shift: -1, 0, 1 (basıldığı kare). */
void AA9ExpeditionController::TickMoto(float Dt, float Gas, float Brake, float Rear, float Turn, int32 Shift)
{
	if (!bMoto || !Moto.Frame) { return; }
	BikeSince += Dt;
	if (BikeTest > 0.f) { BikeTest -= Dt; Gas = BikeTestIn.X; Turn = BikeTestIn.Y; Brake = BikeTestIn.Z; Rear = 0.f; }
	// Başka bir yere geçildi (ev yolu, kasaba, silo): yer oradan gelir, hız sürer.
	if (!BikeNow.bReady)
	{
		const double U = FMath::Clamp(MotoNow.U, 0.0, 14.0);
		MotoNow.X = BikeNow.X; MotoNow.Y = BikeNow.Y; MotoNow.Yaw = BikeNow.Yaw; MotoNow.U = U; MotoNow.W = MotoNow.R = MotoNow.Lean = MotoNow.LeanRate = MotoNow.Steer = MotoNow.SteerRate = MotoNow.Want = 0.0;
		MotoNow.F.Omega = MotoNow.B.Omega = U / A9Moto::WheelR; MotoNow.bReady = false; BikeNow.bReady = true;
	}
	// ---- marş: iki tekme; ilki boşa döner
	const float KickAtTime[2] = { 0.35f, 0.95f };
	if (BikeSince >= 0.30f && BikeSince - Dt < 0.30f) { StartMotor(5); }
	if (!MotoNow.bRun && BikeSince >= Catch && MotoFall <= 0.f) { MotoNow.bRun = true; MotoNow.Rpm = 1150.0; }

	A9Moto::FInput In;
	BikeTurn = FMath::FInterpConstantTo(BikeTurn, -Turn, Dt, FMath::Abs(Turn) > FMath::Abs(BikeTurn) ? 2.8f : 4.0f);      // tuş 0 ya da 1'dir; bilek arada gezer
	MotoGas = FMath::FInterpConstantTo(MotoGas, MotoNow.bRun ? Gas : 0.f, Dt, Gas > MotoGas ? 3.2f : 7.f);
	MotoStop = FMath::FInterpConstantTo(MotoStop, Brake, Dt, Brake > MotoStop ? 4.5f : 9.f);
	RoadWet = FMath::Clamp(RoadWet + Dt * (RainNow > 0.05f ? RainNow / 14.f : -1.f / 260.f), 0.f, 1.f);                    // yol çabuk ıslanır, yavaş kurur
	const bool bUnder = IsIndoors();
	In.Gas = MotoGas; In.BrakeF = MotoStop; In.BrakeR = FMath::Max(0.8f * MotoStop, Rear); In.Turn = BikeTurn; In.Wet = bUnder ? 0.0 : RoadWet;
	In.Help = Aether9CVars::IsEasyMode() ? 0.85 : 0.45;
	if (Shift) { MotoManual = 12.f; }
	MotoManual = FMath::Max(MotoManual - Dt, 0.f);
	In.bManual = MotoManual > 0.f; In.Shift = Shift;

	const int32 Gear = MotoNow.Gear;
	const double SubStep = 1.0 / 960.0;
	const int32 N = FMath::Clamp(FMath::RoundToInt32(Dt / SubStep), 1, 96);
	const double H = Dt / N;
	MotoNow.Hit = 0.0;
	bool bHit = false;
	for (int32 i = 0; i < N && !bHit && MotoFall <= 0.f; ++i)
	{
		const A9Moto::FState Was = MotoNow;
		A9Moto::Step(MotoNow, In, H, (MotoSteps++ & 3) == 0, A9Base::BikeRoad);
		In.Shift = 0;
		if (i % 4) { continue; }
		const FVector Way(FMath::Cos(MotoNow.Yaw), FMath::Sin(MotoNow.Yaw), 0.0), Across(-Way.Y, Way.X, 0.0), At(MotoNow.X, MotoNow.Y, 0.0);
		if (!BikeFits(At + Way * 0.36) || !BikeFits(At - Way * 1.95) || !BikeFits(At - Way * 0.62 + Across * 0.34) || !BikeFits(At - Way * 0.62 - Across * 0.34))
		{
			const double Hard = FMath::Abs(Was.U);
			MotoNow = Was; MotoNow.U = -0.12 * Hard; MotoNow.W = 0.0; MotoNow.R *= 0.2; bHit = true;
			if (Hard > 1.0) { MotoNow.Hit = 60.0 + 40.0 * Hard; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Carpma"), FMath::Clamp(static_cast<float>(Hard) / 9.f, 0.2f, 1.f), 1.12f); }
			if (Hard > 9.0) { MotoNow.bDown = true; }
			else if (Hard < 0.6) { MotoNow.U = 0.0; }
		}
	}
	// Dururken fren: sürücü ayaklarıyla geri iter.
	if (FMath::Abs(MotoNow.U) < 0.25 && Brake > 0.5f && BikeSince > Catch + 0.5f && MotoFall <= 0.f)
	{
		const FVector Way(FMath::Cos(MotoNow.Yaw), FMath::Sin(MotoNow.Yaw), 0.0), To = FVector(MotoNow.X, MotoNow.Y, 0.0) - Way * 0.45 * Dt;
		if (BikeFits(To - Way * 2.0)) { MotoNow.X = To.X; MotoNow.Y = To.Y; MotoNow.Yaw -= 0.30 * BikeTurn * Dt; MotoNow.F.Spin -= 0.45 * Dt / A9Moto::WheelR; MotoNow.B.Spin = MotoNow.F.Spin; MotoNow.U = 0.0; }
	}
	// ---- düşüş: motosiklet yan yatar, kayarak durur; görüntü kararır, sürücü yanında ayağa kalkar
	if (MotoNow.bDown && MotoFall <= 0.f)
	{
		MotoFall = 0.001f; MotoSlide = FMath::Max(MotoNow.U, 0.0); MotoNow.bRun = false; MotoNow.LeanRate = 0.0;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Carpma"), 0.8f, 0.9f); StopMotor(true);
		A9Gamepad::Kick(this, 1.f, 0.35f, true);
		UE_LOG(LogA9Moto, Display, TEXT("[A9] MOTOSIKLET dustu: hiz %.1f, yatma %.0f"), MotoNow.U, FMath::RadiansToDegrees(MotoNow.Lean));
	}
	if (MotoFall > 0.f)
	{
		MotoFall += Dt;
		const double Side = MotoNow.Lean < 0.0 ? -1.0 : 1.0;
		MotoNow.Lean = FMath::FInterpTo(static_cast<float>(MotoNow.Lean), static_cast<float>(Side * 1.36), Dt, 7.f);
		MotoSlide = FMath::Max(MotoSlide - 6.2 * Dt, 0.0);
		const FVector Way(FMath::Cos(MotoNow.Yaw), FMath::Sin(MotoNow.Yaw), 0.0), To = FVector(MotoNow.X, MotoNow.Y, 0.0) + Way * MotoSlide * Dt;
		if (BikeFits(To + Way * 0.36) && BikeFits(To - Way * 1.95)) { MotoNow.X = To.X; MotoNow.Y = To.Y; } else { MotoSlide = 0.0; }
		int32 Kind = 0; MotoNow.F.Z = MotoNow.F.Ground = A9Base::BikeRoad(MotoNow.X, MotoNow.Y, Kind); MotoNow.Heave = MotoNow.F.Z; MotoNow.Pitch = 0.0; MotoNow.B.Z = MotoNow.F.Z; MotoNow.U = MotoSlide;
		MotoNow.Scrape = MotoSlide > 0.5 ? 1.0 : 0.0;
		if (MotoFall > 1.3f && MotoFall - Dt <= 1.3f) { Fade(0.f, 1.f, 0.7f); }
		if (MotoFall > 2.2f) { LeaveMoto(); MotoFall = 1.f; Fade(1.f, 0.f, 1.2f); return; }
	}
	// Paylaşılan yer: müzik, hava, kapılar ve geçişler buradan okur.
	const float V = static_cast<float>(MotoNow.U);
	BikeNow.X = MotoNow.X; BikeNow.Y = MotoNow.Y; BikeNow.Yaw = MotoNow.Yaw; BikeNow.V = FMath::Max(V, 0.f); BikeNow.Lean = MotoNow.Lean; BikeNow.Kind = MotoNow.F.Kind; BikeNow.Buzz = MotoNow.Buzz;

	// ---- darbe
	const float Hit = static_cast<float>(MotoNow.Hit);
	BikeQuiet = FMath::Max(BikeQuiet - Dt, 0.f);
	if (Hit > 70.f && BikeQuiet <= 0.f && !bHit)
	{
		const float Hard = FMath::Clamp((Hit - 60.f) / 420.f, 0.f, 1.f);
		PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_%d"), FMath::RandRange(1, 3)), 0.18f + 0.75f * FMath::Sqrt(Hard), FMath::FRandRange(1.02f, 1.18f) - 0.15f * Hard);
		A9Gamepad::Kick(this, 0.2f + 0.8f * Hard, 0.07f + 0.15f * Hard, Hard > 0.2f);
		BikeKick = FMath::Max(BikeKick, Hard); BikeQuiet = 0.10f; ++BikeHits; BikeWorst = FMath::Max(BikeWorst, Hit);
	}
	BikeKick = FMath::FInterpTo(BikeKick, 0.f, Dt, 7.f);
	const float Rpm = static_cast<float>(MotoNow.Rpm), Slip = FMath::Clamp(FMath::Max(FMath::Abs(static_cast<float>(MotoNow.B.Slip)) - 0.14f, FMath::Abs(static_cast<float>(MotoNow.B.Side)) - 0.09f) * 4.f, 0.f, 1.f) * FMath::Clamp((FMath::Abs(V) + 2.f * MotoGas - 0.6f) / 2.f, 0.f, 1.f);
	A9Gamepad::SetHum(this, FMath::Clamp(static_cast<float>(MotoNow.Buzz) / 90.f + (MotoNow.bRun ? 0.045f + 0.10f * MotoGas : 0.f) + 0.25f * Slip, 0.f, 0.6f));

	// ---- sesler
	const int32 K = MotoNow.B.Kind;
	const bool bLoose = K == A9Bike::Gravel || K == A9Bike::Sand, bGrass = K == A9Bike::Grass, bHard = !bLoose && !bGrass;
	if (Gear != MotoNow.Gear) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Vites_%d"), FMath::RandRange(1, 3)), 0.50f, 1.18f); A9Gamepad::Kick(this, 0.16f, 0.05f, false); }
	TickMotor(BikeSince - 0.30f, Rpm, MotoGas, V, bHard, Dt);
	const float Roll = FMath::Clamp(FMath::Abs(V) / 16.f, 0.f, 1.4f), Wind = FMath::Clamp((V - 4.f) / 26.f, 0.f, 1.2f);
	auto Loop = [&](int32 i, float Volume, float Pitch) { if (BikeLoop[i]) { BikeMix[i] = FMath::FInterpTo(BikeMix[i], Volume, Dt, 10.f); BikeLoop[i]->SetVolumeMultiplier(FMath::Max(BikeMix[i], 0.001f)); BikeLoop[i]->SetPitchMultiplier(FMath::Clamp(Pitch, 0.3f, 2.2f)); } };
	Loop(0, bHard ? 0.45f * Roll : 0.f, 0.55f + 0.40f * Roll);
	Loop(1, bLoose ? 0.80f * FMath::Max(FMath::Sqrt(Roll), Slip * 0.8f) : 0.f, (K == A9Bike::Sand ? 0.55f : 0.72f) + 0.40f * Roll);
	Loop(2, bGrass ? 0.75f * FMath::Max(FMath::Sqrt(Roll), Slip * 0.6f) : 0.f, 0.62f + 0.38f * Roll);
	Loop(3, 0.95f * FMath::Pow(Wind, 1.5f), 0.70f + 0.55f * Wind);
	Loop(4, bHard ? Slip * (In.Wet > 0.4 ? 0.22f : 0.70f) : 0.f, 0.92f + 0.12f * Slip);
	Loop(5, bHard ? 0.70f * static_cast<float>(In.Wet) * FMath::Pow(Roll, 0.9f) : 0.f, 0.85f + 0.25f * Roll);
	Loop(6, 0.75f * static_cast<float>(MotoNow.Scrape), 0.9f + 0.2f * Roll);

	// ---- far: L ile, karanlıkta kendiliğinden
	if (!bHeadlightsAsked) { bHeadlights = Dawn > 0.35f; }
	Moto.Lit = FMath::FInterpTo(Moto.Lit, bHeadlights && MotoNow.bRun ? 1.f : 0.f, Dt, 9.f);
	if (Moto.Lit > 0.004f && !Moto.Beam) { Moto.Beam = AddBeam(Moto.Fork, FVector(LampAt.X - YokeAt.X + 0.14, 0.0, LampAt.Z - YokeAt.Z)); }
	if (Moto.Beam) { Moto.Beam->SetIntensity(BeamCandela() * 0.62f * Moto.Lit * Moto.Lit * (MotoNow.bRun ? FMath::Clamp(Rpm / 1400.f, 0.6f, 1.f) : 0.8f)); if (Moto.Lit < 0.004f) { Moto.Beam->DestroyComponent(); Moto.Beam = nullptr; } }      // 6 voltluk dinamo: rölantide sönük

	PoseMoto(MotoStop);
	if (Moto.Kick)
	{
		float Down = 0.f;
		for (const float T : KickAtTime) { const float A = (BikeSince - T) / 0.42f; if (A > 0.f && A < 1.f) { Down = A < 0.35f ? FMath::Square(A / 0.35f) : 1.f - (A - 0.35f) / 0.65f; } }
		Moto.Kick->SetRelativeRotation(FRotator(-92.f * Down, 0.f, 0.f));
	}

	// ---- göz: baş yatmanın bir kısmını düzeltir ve viraja bakar; çatalın dalışı, gazın itişi ve yolun titreşimi gelir
	WalkAt = AtTunnel(FVector(MotoNow.X, MotoNow.Y, 0.0));
	if (USceneComponent* Root9 = Moto.Frame->GetAttachParent())
	{
		const FTransform T = Root9->GetComponentTransform();
		const double Yaw = MotoNow.Yaw, Lean = MotoNow.Lean, Fall = MotoFall > 0.f ? FMath::SmoothStep(0.f, 0.55f, MotoFall) : 0.0;
		const FVector Fwd(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0), Left(-FMath::Sin(Yaw), FMath::Cos(Yaw), 0.0);
		const double Seat = MotoNow.Heave - 0.45 * MotoNow.Pitch, Settle = FMath::SmoothStep(0.f, 0.7f, BikeSince), Hop = 0.05 * FMath::Max(0.f, FMath::Sin(FMath::Clamp((BikeSince - 0.2f) / 1.15f, 0.f, 1.f) * 2.f * UE_PI)) * (MotoNow.bRun ? 0.0 : 1.0);      // marşa basarken gövde kalkar
		MotoHead = FMath::FInterpTo(MotoHead, static_cast<float>(Seat), Dt, 16.f);
		const double Slump = FMath::Clamp(-0.010 * MotoNow.Accel, -0.05, 0.09), High = FMath::Lerp(Rider.Z, 0.50, Fall);
		const FVector Eye = FVector(MotoNow.X, MotoNow.Y, 0.0) + Fwd * (Rider.X + Slump) + Left * FMath::Sin(Lean * 0.92) * High * (1.0 - 0.5 * Fall) + FVector(0.0, 0.0, 0.6 * MotoHead + 0.4 * Seat + High * FMath::Cos(Lean * (1.0 - Fall)) + 0.08 * (1.0 - Settle) + Hop);
		const double Buzz = FMath::Min(MotoNow.Buzz / 130.0, 0.6), Idle9 = MotoNow.bRun ? 0.055 * FMath::Clamp(1.6 - Rpm / 1500.0, 0.0, 1.0) : 0.0;
		const double Pitch = 0.55 * FMath::RadiansToDegrees(MotoNow.Pitch) - 1.8 * BikeKick + 0.40 * Buzz * FMath::PerlinNoise1D(Clock * 23.f) + Idle9 * FMath::Sin(Clock * 2.0 * UE_DOUBLE_PI * Rpm / 120.0);
		const FRotator Look(WalkPitch + Pitch, -FMath::RadiansToDegrees(Yaw) + WalkYaw - FMath::RadiansToDegrees(MotoNow.Lean) * 0.26, -FMath::RadiansToDegrees(Lean) * FMath::Lerp(0.55, 0.85, Fall) + 0.35 * Buzz * FMath::PerlinNoise1D(Clock * 17.f + 9.f));
		Camera->SetWorldLocationAndRotation(T.TransformPosition(Uf(Eye) * 100.0), T.TransformRotation(Look.Quaternion()));
		BikeFov = FMath::FInterpTo(BikeFov, 86.f + 12.f * FMath::Clamp((V - 8.f) / 26.f, 0.f, 1.f), Dt, 1.8f);
		Camera->SetFieldOfView(BikeFov);
	}
}

void AA9ExpeditionController::PoseMoto(float Brake)
{
	if (!Moto.Frame) { return; }
	int32 Kind = 0;
	const double C = FMath::Cos(MotoNow.Yaw), S = FMath::Sin(MotoNow.Yaw);
	if (!bMoto)
	{
		MotoNow.F.Z = A9Base::BikeRoad(MotoNow.X, MotoNow.Y, Kind); MotoNow.B.Z = A9Base::BikeRoad(MotoNow.X - A9Moto::Base * C, MotoNow.Y - A9Moto::Base * S, Kind);
		MotoNow.Pitch = FMath::Atan2(MotoNow.F.Z - MotoNow.B.Z, A9Moto::Base); MotoNow.Heave = MotoNow.F.Z - A9Moto::Fore * MotoNow.Pitch;
		if (MotoFall <= 0.f) { MotoNow.Lean = 0.17; MotoNow.Steer = 0.42; }                          // yan ayağa yaslı, gidon sola kırık
	}
	const double Zf = MotoNow.Heave + A9Moto::Fore * MotoNow.Pitch, Zb = MotoNow.Heave - A9Moto::Back * MotoNow.Pitch;
	const double Lie = FMath::Max(FMath::Abs(MotoNow.Lean) - 0.95, 0.0) * 0.42;                       // yerde yatarken basamak ve gidon üstünde durur
	const FQuat Way = FRotator(FMath::RadiansToDegrees(MotoNow.Pitch), -FMath::RadiansToDegrees(MotoNow.Yaw), 0.0).Quaternion() * FRotator(0.0, 0.0, -FMath::RadiansToDegrees(MotoNow.Lean)).Quaternion();
	Moto.Frame->SetRelativeLocationAndRotation(Uf(FVector(MotoNow.X, MotoNow.Y, Zf + Lie)) * 100.0, Way);
	const double Shake = FMath::Min(MotoNow.Buzz, 120.0) * 0.00012 * FMath::PerlinNoise1D(Clock * 27.f);
	const FVector Axis = Uf(SteerAxis).GetSafeNormal();
	Moto.Fork->SetRelativeRotation(FQuat(Axis, -(MotoNow.Steer + Shake)));
	const double Dive = FMath::Clamp(MotoNow.F.Z - Zf, -0.10, 0.15) / SteerAxis.Z, Sag = FMath::Clamp(MotoNow.B.Z - Zb, -0.09, 0.11);
	Moto.Slider->SetRelativeLocation((Uf(FrontAxle - YokeAt) + Uf(SteerAxis) * Dive) * 100.0);
	Moto.Swing->SetRelativeRotation(FRotator(-FMath::RadiansToDegrees(FMath::Asin(Sag / 0.353)), 0.0, 0.0));
	auto Turned = [](double Spin) { return FRotator(-FMath::RadiansToDegrees(FMath::Fmod(Spin, 2.0 * UE_DOUBLE_PI)), 0.0, 0.0); };
	Moto.Wheel[0]->SetRelativeRotation(Turned(MotoNow.F.Spin)); Moto.Wheel[1]->SetRelativeRotation(Turned(MotoNow.B.Spin));
	if (Moto.Stand) { Moto.Stand->SetRelativeRotation(FRotator(bMoto || MotoFall > 0.f ? 78.0 : 0.0, 0.0, 0.0)); }
	BikeNeedle = bMoto ? FMath::FInterpTo(BikeNeedle, static_cast<float>(-135.0 + 270.0 * FMath::Clamp(MotoNow.F.Omega * A9Moto::WheelR * 2.23694 / 120.0, 0.0, 1.0)) + static_cast<float>(FMath::Min(MotoNow.Buzz, 60.0) * 0.02 * FMath::PerlinNoise1D(Clock * 13.f)), 0.016f, 7.f) : -135.f;      // hızı ön tekerden okur
	if (Moto.Needle) { Moto.Needle->SetRelativeRotation(FQuat(FRotator(SpeedoTilt, 0.0, 0.0)) * FQuat(FRotator(0.0, 0.0, BikeNeedle))); }
	if (!bMoto) { return; }
	for (int32 s = 0; s < 2; ++s)
	{
		if (!BikeHand[s]) { continue; }
		const double Y = s ? -1.0 : 1.0;                                                             // Unreal'de sağ +Y
		FTransform D[FA9HandRig::Bones];
		FA9HandRig::Solve(BarFist(s ? static_cast<float>(1.0 - MotoNow.Clutch) * 0.6f : Brake), s == 1, D);      // sol el debriyaj, sağ el ön fren
		const FQuat Hand = FRotator(-24.0 - (s ? 0.0 : 16.0 * MotoGas), -40.0 * Y, 22.0 * Y).Quaternion();
		const FVector Grip((GripsAt.X - YokeAt.X) * 100.0, GripsAt.Y * 100.0 * Y, (GripsAt.Z - YokeAt.Z) * 100.0);
		BikeHand[s]->SetRelativeTransform(FTransform(Hand, Grip - Hand.RotateVector(FVector(8.6, 0.0, -3.1))));
		for (int32 i = 1; i < FA9HandRig::Bones; ++i) { BikeHand[s]->SetBoneTransformByName(FA9HandRig::BoneName(i), BikeBones[s][i] * D[i], EBoneSpaces::ComponentSpace); }
	}
}

FString AA9ExpeditionController::MotoText() const
{
	static const TCHAR* const K[] = { TEXT("asfalt"), TEXT("beton"), TEXT("cakil"), TEXT("kum"), TEXT("cimen") };
	return FString::Printf(TEXT("MOTO %d yer %.1f %.1f yon %.0f hiz %.1f m/s vites %d devir %.0f yatma %.1f gidon %.1f dalis %.3f %.3f kayma %.2f %.2f zemin %s islak %.2f darbe %d en sert %.0f dusme %.1f"), bMoto ? 1 : 0, MotoNow.X, MotoNow.Y, FMath::RadiansToDegrees(MotoNow.Yaw), MotoNow.U, MotoNow.Gear, MotoNow.Rpm, FMath::RadiansToDegrees(MotoNow.Lean), FMath::RadiansToDegrees(MotoNow.Steer), MotoNow.DiveF, MotoNow.DiveB, MotoNow.B.Slip, MotoNow.B.Side, K[FMath::Clamp(MotoNow.F.Kind, 0, 4)], RoadWet, BikeHits, BikeWorst, MotoFall);
}

FString AA9ExpeditionController::MotoTest(int32 A, float B, float C)
{
	if (A == 1) { EnterMoto(); }
	else if (A == 2) { LeaveMoto(); }
	else if (A == 3) { BikeTestIn = FVector(B, C, 0.0); BikeTest = 8.f; }
	else if (A == 4) { BikeTestIn = FVector(0.0, C, B); BikeTest = 8.f; }
	else if (A == 5) { RoadWet = B; }
	else if (A == 6) { MotoNow.X = B; MotoNow.Y = C; MotoNow.bReady = false; MotoNow.U = 0.0; BikeNow.X = B; BikeNow.Y = C; PoseMoto(0.f); }
	else if (A == 7) { MotoNow.Yaw = FMath::DegreesToRadians(B); MotoNow.bReady = false; BikeNow.Yaw = MotoNow.Yaw; if (C > 0.f) { MotoNow.U = C; MotoNow.F.Omega = MotoNow.B.Omega = C / A9Moto::WheelR; MotoNow.Gear = C > 20.f ? 4 : C > 13.f ? 3 : 2; } PoseMoto(0.f); }
	return MotoText();
}
