// A9ExpeditionBike.cpp : üssün bisikleti. Oyuncu biner, pedal çevirir, yatar, sarsılır.
// Hareket A9BikeSim.h'dedir (saniyede 240 adım); burası zemini okur, modeli, elleri, gözü, sesi ve kumanda titreşimini ona uydurur.
// Model: Tools/a9_dv_bisiklet.py. Eksen: tünel, metre, sağ elli; bisikletin sıfırı ön tekerin yere değdiği nokta, +X ön, +Y sol.

#include "Expedition/A9ExpeditionController.h"
#include "Expedition/A9BikeSim.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Gamepad/A9Gamepad.h"
#include "Materials/MaterialInterface.h"
#include "Player/A9HandSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Bike, Log, All);

namespace
{
	const FVector BikeParkAt(20.6, -3.15, 0.0);              // Kapı 3'ün çıkışı, yolun sağ omuzu; burnu rampaya bakar
	constexpr double BikeParkYaw = 4.0;
	const FVector HeadPivot(-0.196, 0.0, 0.70);              // gidon ekseninin üstünde bir nokta
	const FVector HeadAxis(-0.342, 0.0, 0.940);              // 70 derece
	const FVector FrontHub(0.0, 0.0, A9Bike::WheelR), RearHub(-A9Bike::Base, 0.0, A9Bike::WheelR), CrankAt(-0.68, 0.0, 0.29);
	const FVector DialAt(-0.146, 0.034, 1.168), GripAt(-0.235, 0.0, 1.125);           // hız göstergesi; tutamakların ortası (y ayrı)
	constexpr double GripOut = 0.300, PedalR = 0.170, PedalOut = 0.135, DialTilt = -48.0;
	const FVector RiderEye(-0.74, 0.0, 1.56);
	FVector Ue(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }

	struct FPatch { double X0, X1, Y0, Y1; int Kind; double Up; };
	/** Yolların dışındaki döşemeler (Tools/a9_dv_yol.py, a9_dv_esya.py, a9_dv_hurda.py). İlk uyan geçer. */
	const FPatch Patches[] = {
		{ 10.5, 22.5, -6.3, -3.75, A9Bike::Concrete, 0.12 }, { 51.7, 53.4, 8.0, 46.0, A9Bike::Concrete, 0.112 }, { 51.7, 53.4, 83.2, 86.0, A9Bike::Concrete, 0.112 },
		{ 54.0, 96.0, 83.2, 85.0, A9Bike::Concrete, 0.112 }, { 79.6, 82.4, 85.0, 86.9, A9Bike::Concrete, 0.112 }, { 41.7, 42.8, 8.0, 40.0, A9Bike::Concrete, 0.112 },
		{ 53.4, 63.0, 26.6, 29.4, A9Bike::Concrete, 0.112 }, { 97.0, 122.0, 127.5, 133.5, A9Bike::Concrete, 0.022 }, { 57.0, 64.0, 165.0, 176.0, A9Bike::Concrete, 0.05 },
		{ 98.0, 126.0, 134.0, 156.0, A9Bike::Concrete, 0.02 }, { 54.0, 96.0, 46.0, 83.0, A9Bike::Asphalt, 0.024 }, { 51.6, 54.0, 53.5, 59.5, A9Bike::Asphalt, 0.022 }, { 51.6, 54.0, 70.5, 76.5, A9Bike::Asphalt, 0.022 },
		{ 4.0, 200.0, -2.6, 3.9, A9Bike::Asphalt, 0.02 }, { 44.0, 50.5, -74.0, 176.0, A9Bike::Asphalt, 0.02 }, { 50.5, 122.0, 121.5, 127.5, A9Bike::Asphalt, 0.02 },
		{ 96.0, 102.0, -52.0, -2.6, A9Bike::Asphalt, 0.02 }, { 50.5, 96.0, -52.0, -46.5, A9Bike::Asphalt, 0.02 },
		{ 56.0, 90.0, -32.0, -8.0, A9Bike::Gravel, 0.02 }, { 66.0, 72.0, -8.0, -3.8, A9Bike::Gravel, 0.018 },
		{ 42.8, 44.0, -74.0, 176.0, A9Bike::Sand, 0.012 }, { 50.5, 51.7, -74.0, 176.0, A9Bike::Sand, 0.012 }, { 30.0, 200.0, 3.9, 5.1, A9Bike::Sand, 0.012 }, { 30.0, 200.0, -3.8, -2.6, A9Bike::Sand, 0.012 } };
	struct FCurb { double X, Y0, Y1; };
	const FCurb Curbs[] = { { 43.88, 6.4, 118.0 }, { 43.88, -46.0, -5.2 }, { 50.62, 6.4, 53.4 }, { 50.62, 59.8, 70.4 }, { 50.62, 76.6, 121.2 }, { 50.62, -46.0, -5.2 } };

	int KindAt(double X, double Y, double& Up)
	{
		if (X < -90.0) { Up = 0.0; return A9Bike::Concrete; }       // SILO-4
		if (A9Base::InTrail(X, Y)) { Up = 0.0; return A9Base::TrailKind(X, Y); }
		if (A9Base::InRail(X, Y)) { Up = 0.0; return A9Base::RailKind(X, Y); }
		if (A9Base::InHome(X, Y)) { Up = 0.0; return A9Base::HomeKind(X, Y); }
		for (const FPatch& P : Patches) { if (X >= P.X0 && X <= P.X1 && Y >= P.Y0 && Y <= P.Y1) { Up = P.Up; return P.Kind; } }
		if (FMath::Square(X - 47.25) + FMath::Square(Y - 184.0) < 110.0 || FMath::Square(X - 128.3) + FMath::Square(Y - 124.5) < 74.0) { Up = 0.018; return A9Bike::Asphalt; }
		Up = 0.0;
		if (A9Base::ByLake(X, Y) && (A9Base::Shore(X, Y) < 4.0 || (X < 54.0 && Y > -104.0))) { return A9Bike::Sand; }   // göle inen kum patika
		return A9Bike::Grass;
	}
	/** Tekerleğin altındaki yükseklik: arazi, döşeme, bordür, hendek, çukur, taş ve pürüz. */
	double RoadAt(double X, double Y, int& Kind)
	{
		double Up = 0.0;
		Kind = KindAt(X, Y, Up);
		for (const FCurb& C : Curbs) { if (FMath::Abs(X - C.X) < 0.08 && Y > C.Y0 && Y < C.Y1) { Up = 0.12; Kind = A9Bike::Concrete; } }
		if (Kind == A9Bike::Grass && X > 52.5 && X < 144.0 && Y > 6.2 && Y < 10.2)      // yağmur hendeğinin iki sırtı
		{
			const double D = FMath::Abs(Y - 8.1);
			Up = D > 1.2 ? 0.22 * (2.0 - FMath::Min(D, 2.0)) / 0.8 : FMath::Lerp(0.02, 0.22, FMath::Clamp((D - 0.5) / 0.7, 0.0, 1.0));
		}
		Up += A9Base::PotholeDepth(X, Y);
		const int I = FMath::FloorToInt32(X / A9Bike::StoneCell), J = FMath::FloorToInt32(Y / A9Bike::StoneCell);
		double Sx, Sy, Size;
		if (A9Bike::Stone(I, J, Kind, Sx, Sy, Size)) { const double D = FMath::Square((X - Sx) / (Size * 2.2)) + FMath::Square((Y - Sy) / (Size * 2.2)); if (D < 1.0) { Up += Size * 1.3 * FMath::Sqrt(1.0 - D); } }
		return (A9Base::InField(X, Y) ? A9Base::FieldUp(X, Y) : A9Base::GroundUp(X, Y)) + Up + A9Bike::Texture(Kind, X, Y);
	}
	/** Tutamağı saran parmaklar. */
	FA9HandPose BarGrip(float Brake)
	{
		FA9HandPose P;
		const float B[15] = { 58, 72, 40,  62, 76, 42,  64, 78, 42,  62, 76, 40,  18, 38, 34 };
		for (int32 i = 0; i < 15; ++i) { P.Bend[i] = B[i]; }
		if (Brake > 0.02f) { for (int32 i = 0; i < 6; ++i) { P.Bend[i] = FMath::Lerp(i % 3 == 0 ? 18.f : 34.f, B[i], Brake); } }       // iki parmak kolu çeker
		P.Oppose = 26.f;
		return P;
	}
}

double A9Base::BikeRoad(double X, double Y, int32& Kind) { return RoadAt(X, Y, Kind); }

double A9Base::FloorUp(double X, double Y) { double Up = 0.0; KindAt(X, Y, Up); return GroundUp(X, Y) + Up; }

void AA9ExpeditionController::BuildBike(USceneComponent* Parent)
{
	if (Cycle.Frame || !Parent) { return; }
	auto Path = [](const TCHAR* N) { return FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_BK_")) + N; };
	Cycle.Frame = AddMesh(Path(TEXT("Kadro")), Parent);
	Cycle.Fork = AddMesh(Path(TEXT("Catal")), Cycle.Frame, FTransform(Ue(HeadPivot) * 100.0));
	Cycle.Wheel[0] = AddMesh(Path(TEXT("Teker")), Cycle.Fork, FTransform(Ue(FrontHub - HeadPivot) * 100.0));
	Cycle.Wheel[1] = AddMesh(Path(TEXT("Teker")), Cycle.Frame, FTransform(Ue(RearHub) * 100.0));
	Cycle.Crank = AddMesh(Path(TEXT("Krank")), Cycle.Frame, FTransform(Ue(CrankAt) * 100.0), false);
	for (int32 i = 0; i < 2; ++i) { Cycle.Pedal[i] = AddMesh(Path(TEXT("Pedal")), Cycle.Crank, FTransform::Identity, false); }
	Cycle.Needle = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Ibre"), Cycle.Fork, FTransform(FRotator(DialTilt, 0.0, 0.0), Ue(DialAt - HeadPivot) * 100.0, FVector(0.62)), false);
	// Yoldaki taşlar: fiziğin gördüğü taşların aynıları.
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(Path(TEXT("Tas")) + TEXT(".SM_BK_Tas")), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		Cycle.Stones = NewObject<UInstancedStaticMeshComponent>(this);
		Cycle.Stones->SetStaticMesh(M);
		Cycle.Stones->SetupAttachment(Parent);
		Cycle.Stones->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Cycle.Stones->SetCastShadow(false);
		Cycle.Stones->SetCullDistances(2500, 4500);
		Cycle.Stones->RegisterComponent();
		TArray<FTransform> At;
		for (int32 I = 3; I < 91; ++I) { for (int32 J = -49; J < 129; ++J)
		{
			double Up = 0.0, X, Y, Size;
			const int Kind = KindAt((I + 0.5) * A9Bike::StoneCell, (J + 0.5) * A9Bike::StoneCell, Up);
			if (!A9Bike::Stone(I, J, Kind, X, Y, Size) || KindAt(X, Y, Up) != Kind) { continue; }
			At.Add(FTransform(FRotator(0.0, 360.0 * A9Bike::Hash(I, J), 0.0), Ue(FVector(X, Y, A9Base::GroundUp(X, Y) + Up)) * 100.0, FVector(Size * 1.3)));   // model 1 m yarıçaplı
		} }
		Cycle.Stones->AddInstances(At, false);
		UE_LOG(LogA9Bike, Display, TEXT("[A9] BISIKLET %d tas"), At.Num());
	}
	BikeNow = A9Bike::FState();
	BikeNow.X = BikeParkAt.X; BikeNow.Y = BikeParkAt.Y; BikeNow.Yaw = FMath::DegreesToRadians(BikeParkYaw); BikeNow.Crank = 0.9;
	PoseBike(0.f);
}

void AA9ExpeditionController::ClearBike()
{
	if (bBike && !bMoto) { LeaveBike(); }
	auto Drop = [](auto& C) { if (C) { C->DestroyComponent(); C = nullptr; } };
	Drop(Cycle.Stones); Drop(Cycle.Needle); Drop(Cycle.Pedal[0]); Drop(Cycle.Pedal[1]); Drop(Cycle.Crank); Drop(Cycle.Wheel[0]); Drop(Cycle.Wheel[1]); Drop(Cycle.Fork); Drop(Cycle.Frame);
}

bool AA9ExpeditionController::AtBike(const FVector& L) const
{
	if (!Cycle.Frame || bBike) { return false; }
	const FVector D = FRotator(0.0, FMath::RadiansToDegrees(BikeNow.Yaw), 0.0).UnrotateVector(L - FVector(BikeNow.X, BikeNow.Y, L.Z));
	return D.X > -1.7 && D.X < 0.7 && FMath::Abs(D.Y) < 1.15;
}

void AA9ExpeditionController::EnterBike()
{
	if (bBike || bDriving || bCrane || !Cycle.Frame) { return; }
	bBike = true;
	WalkSpeed = FVector::ZeroVector; WalkYaw = 0.f; WalkPitch = -13.f; BikeSince = 0.f; BikeTurn = 0.f; BikeKick = 0.f;
	BikeNow.V = 0.0; BikeNow.bReady = false; BikeNow.LeanRate = BikeNow.SteerRate = 0.0;
	for (int32 i = 0; i < BikeSounds; ++i)
	{
		static const TCHAR* const N[BikeSounds] = { TEXT("Asfalt"), TEXT("Cakil"), TEXT("Cimen"), TEXT("Ruzgar"), TEXT("Zincir"), TEXT("Tikirti"), TEXT("Fren") };
		if (!BikeLoop[i]) { BikeLoop[i] = AddLoop(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_BK_%s"), N[i])); }
	}
	for (int32 s = 0; s < 2; ++s)
	{
		if (BikeHand[s]) { continue; }
		const FString N = FString::Printf(TEXT("SK_HD_Ic_%s"), s ? TEXT("Sol") : TEXT("Sag"));
		USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Hands/Meshes/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Bike, Warning, TEXT("[A9] El modeli yok: %s"), *N); break; }
		UPoseableMeshComponent* C = NewObject<UPoseableMeshComponent>(this);
		C->SetupAttachment(Cycle.Fork);
		C->SetSkinnedAssetAndUpdate(M);
		if (UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_HD_Surucu.M_HD_Surucu"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { for (int32 i = 0; i < C->GetNumMaterials(); ++i) { C->SetMaterial(i, Mat); } }
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetBoundsScale(2.f);
		C->RegisterComponent();
		BikeHand[s] = C;
		for (int32 i = 0; i < FA9HandRig::Bones; ++i) { BikeBones[s][i] = C->GetBoneTransformByName(FA9HandRig::BoneName(i), EBoneSpaces::ComponentSpace); }
	}
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_BK_Vur"), 0.22f, 1.3f);
	UE_LOG(LogA9Bike, Display, TEXT("[A9] BISIKLET bindi"));
}

void AA9ExpeditionController::LeaveBike()
{
	if (!bBike) { return; }
	bBike = false; BikeTest = 0.f; BikeNow.V = 0.0;
	for (TObjectPtr<UAudioComponent>& C : BikeLoop) { if (C) { C->Stop(); C->DestroyComponent(); C = nullptr; } }
	for (TObjectPtr<UPoseableMeshComponent>& H : BikeHand) { if (H) { H->DestroyComponent(); H = nullptr; } }
	A9Gamepad::SetHum(this, 0.f);
	const FRotator Way(0.0, FMath::RadiansToDegrees(BikeNow.Yaw), 0.0);
	for (const FVector& Side : { FVector(-0.6, 0.75, 0.0), FVector(-0.6, -0.75, 0.0), FVector(-2.1, 0.0, 0.0), FVector(0.9, 0.0, 0.0) })
	{
		PutWalker(FVector(BikeNow.X, BikeNow.Y, 0.0) + Way.RotateVector(Side));
		if (WalkerFits()) { break; }
	}
	WalkYaw = FRotator::NormalizeAxis(260.0 - Way.Yaw + WalkYaw); WalkPitch = 0.f;
	PoseBike(0.f);
	UE_LOG(LogA9Bike, Display, TEXT("[A9] BISIKLET indi: %.1f %.1f"), BikeNow.X, BikeNow.Y);
}

void AA9ExpeditionController::TickBike(float Dt, float Pedal, float Brake, float Turn, bool bSprint)
{
	if (!bBike) { return; }
	BikeSince += Dt;
	if (BikeTest > 0.f) { BikeTest -= Dt; Pedal = BikeTestIn.X; Turn = BikeTestIn.Y; Brake = BikeTestIn.Z; bSprint = false; }
	// Tuş 0 ya da 1'dir, çubuk aradadır: dönüş isteği bileğin hızıyla değişir.
	BikeTurn = FMath::FInterpConstantTo(BikeTurn, -Turn, Dt, FMath::Abs(Turn) > FMath::Abs(BikeTurn) ? 2.6f : 3.6f);
	A9Bike::FInput In;
	In.Pedal = Pedal; In.Brake = Brake; In.Turn = BikeTurn; In.bSprint = bSprint;
	const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Dt * 240.f), 1, 24);
	const double H = Dt / Steps;
	BikeNow.Hit = 0.0;
	bool bHit = false;
	for (int32 i = 0; i < Steps && !bHit; ++i)
	{
		const A9Bike::FState Was = BikeNow;
		A9Bike::Step(BikeNow, In, H, RoadAt);
		const FVector Way(FMath::Cos(BikeNow.Yaw), FMath::Sin(BikeNow.Yaw), 0.0), At(BikeNow.X, BikeNow.Y, 0.0);
		if (!BikeFits(At + Way * 0.36) || !BikeFits(At - Way * 0.9)) { const double Hard = Was.V; BikeNow = Was; BikeNow.V = 0.0; bHit = true; if (Hard > 0.6) { BikeNow.Hit = 40.0 + 45.0 * Hard; BikeNow.VfKick(-0.12 * Hard); } }
	}
	// Dururken fren: sürücü ayaklarıyla geri iter (duvara dayanınca kurtulur).
	if (BikeNow.V < 0.12 && Brake > 0.5f && BikeSince > 0.6f)
	{
		const FVector Way(FMath::Cos(BikeNow.Yaw), FMath::Sin(BikeNow.Yaw), 0.0), To = FVector(BikeNow.X, BikeNow.Y, 0.0) - Way * 0.55 * Dt;
		if (BikeFits(To - Way * 1.45)) { BikeNow.X = To.X; BikeNow.Y = To.Y; BikeNow.Yaw += 0.35 * BikeTurn * Dt * -1.0; BikeNow.Spin -= 0.55 * Dt / A9Bike::WheelR; }
	}

	// ---- darbe: ses, kumanda, gözün silkinmesi
	const float V = static_cast<float>(BikeNow.V), Hit = static_cast<float>(BikeNow.Hit);
	BikeQuiet = FMath::Max(BikeQuiet - Dt, 0.f);
	if (Hit > 17.f && BikeQuiet <= 0.f)
	{
		const float Hard = FMath::Clamp((Hit - 12.f) / 130.f, 0.f, 1.f);
		PlayOne(Hard > 0.12f ? TEXT("/Game/Aether9/Expedition/Audio/SW_BK_Vur") : TEXT("/Game/Aether9/Expedition/Audio/SW_BK_Tas"), 0.20f + 0.75f * FMath::Sqrt(Hard), FMath::FRandRange(0.92f, 1.08f) * (1.1f - 0.25f * Hard));
		A9Gamepad::Kick(this, 0.25f + 0.75f * Hard, 0.07f + 0.13f * Hard, Hard > 0.15f);
		BikeKick = FMath::Max(BikeKick, Hard); BikeQuiet = 0.09f;
		++BikeHits; BikeWorst = FMath::Max(BikeWorst, Hit);
	}
	BikeKick = FMath::FInterpTo(BikeKick, 0.f, Dt, 7.f);
	A9Gamepad::SetHum(this, FMath::Clamp(static_cast<float>(BikeNow.Buzz) / 26.f, 0.f, 0.55f));

	// ---- sesler: zemin, rüzgâr, zincir, boşta tıkırtı, fren
	const float Roll = FMath::Clamp(V / 7.f, 0.f, 1.4f), Wind = FMath::Clamp((V - 1.5f) / 8.f, 0.f, 1.2f);
	const bool bLoose = BikeNow.Kind == A9Bike::Gravel || BikeNow.Kind == A9Bike::Sand, bGrass = BikeNow.Kind == A9Bike::Grass;
	const float Go = FMath::Clamp(static_cast<float>(BikeNow.Effort) * 2.2f, 0.f, 1.f);
	auto Loop = [&](int32 i, float Volume, float Pitch) { if (BikeLoop[i]) { BikeMix[i] = FMath::FInterpTo(BikeMix[i], Volume, Dt, 9.f); BikeLoop[i]->SetVolumeMultiplier(FMath::Max(BikeMix[i], 0.001f)); BikeLoop[i]->SetPitchMultiplier(FMath::Clamp(Pitch, 0.3f, 2.2f)); } };
	Loop(0, bLoose || bGrass ? 0.f : 0.55f * Roll, 0.65f + 0.45f * Roll);
	Loop(1, bLoose ? (BikeNow.Kind == A9Bike::Sand ? 0.45f : 0.85f) * FMath::Min(Roll * 1.8f, 1.f) : 0.f, 0.7f + 0.5f * Roll);
	Loop(2, bGrass ? 0.60f * FMath::Min(Roll * 1.6f, 1.f) : 0.f, 0.75f + 0.45f * Roll);
	Loop(3, 0.75f * Wind * Wind, 0.75f + 0.5f * Wind);
	Loop(4, Go * 0.34f * FMath::Min(V, 1.f), FMath::Clamp(V / 5.f, 0.35f, 1.8f));
	Loop(5, BikeNow.bCoast && V > 0.5f ? 0.40f : 0.f, V / 4.2f);
	Loop(6, Brake > 0.1f && V > 0.4f ? 0.30f * Brake : 0.f, 0.85f + 0.05f * V);
	PoseBike(Brake);

	// ---- göz: baş yatmanın yarısını düzeltir, sele yayı darbeyi yumuşatır, her basışta gövde hafifçe yana gider
	WalkAt = AtTunnel(FVector(BikeNow.X, BikeNow.Y, 0.0));
	if (USceneComponent* Root9 = Cycle.Frame ? Cycle.Frame->GetAttachParent() : nullptr)
	{
		const FTransform T = Root9->GetComponentTransform();
		const double Yaw = BikeNow.Yaw, Sway = 0.013 * BikeNow.Effort * FMath::Sin(BikeNow.Crank) * (BikeNow.bCoast ? 0.0 : 1.0), Tilt = FMath::Sin(BikeNow.Lean * 0.86);
		const double Rise = BikeNow.Head + 0.35 * (0.5 * (BikeNow.Zf + BikeNow.Zr) - BikeNow.Head);
		const FVector Fore(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0), Left(-FMath::Sin(Yaw), FMath::Cos(Yaw), 0.0);
		const double Settle = FMath::SmoothStep(0.f, 0.7f, BikeSince);
		const FVector Eye = FVector(BikeNow.X, BikeNow.Y, 0.0) + Fore * (RiderEye.X + 0.012 * BikeNow.Accel) + Left * (Tilt * RiderEye.Z + Sway) + FVector(0.0, 0.0, Rise + RiderEye.Z * FMath::Cos(BikeNow.Lean) + 0.09 * (1.0 - Settle) + 0.004 * FMath::Cos(2.0 * BikeNow.Crank) * BikeNow.Effort);
		const double Pitch = FMath::RadiansToDegrees(FMath::Atan2(BikeNow.Zf - BikeNow.Zr, A9Bike::Base)) * 0.6 + 0.35 * BikeNow.Accel;
		const double Buzz = FMath::Min(BikeNow.Buzz / 40.0, 0.5);
		const FRotator Look(WalkPitch + Pitch - 1.6 * BikeKick + 0.35 * Buzz * FMath::PerlinNoise1D(Clock * 27.f), -FMath::RadiansToDegrees(Yaw) + WalkYaw - FMath::RadiansToDegrees(BikeNow.Want) * 0.35, -FMath::RadiansToDegrees(BikeNow.Lean) * 0.52 - Sway * 45.0 + 0.5 * BikeKick * FMath::PerlinNoise1D(Clock * 13.f + 5.f));
		Camera->SetWorldLocationAndRotation(T.TransformPosition(Ue(Eye) * 100.0), T.TransformRotation(Look.Quaternion()));
		BikeFov = FMath::FInterpTo(BikeFov, 88.f + 7.f * FMath::Clamp((V - 3.f) / 6.f, 0.f, 1.f), Dt, 1.6f);     // hız: görüş hafifçe açılır
		Camera->SetFieldOfView(BikeFov);
	}
}

void AA9ExpeditionController::PoseBike(float Brake)
{
	if (bMoto) { MotoNow.X = BikeNow.X; MotoNow.Y = BikeNow.Y; MotoNow.Yaw = BikeNow.Yaw; PoseMoto(Brake); return; }
	if (!Cycle.Frame) { return; }
	int Kind = 0;
	const double C = FMath::Cos(BikeNow.Yaw), N = FMath::Sin(BikeNow.Yaw);
	if (!bBike) { BikeNow.Zf = RoadAt(BikeNow.X, BikeNow.Y, Kind); BikeNow.Zr = RoadAt(BikeNow.X - A9Bike::Base * C, BikeNow.Y - A9Bike::Base * N, Kind); BikeNow.Lean = 0.085; BikeNow.Steer = 0.32; BikeNow.Buzz = 0.0; }       // ayaklığa yaslı
	const FQuat Way = FRotator(FMath::RadiansToDegrees(FMath::Atan2(BikeNow.Zf - BikeNow.Zr, A9Bike::Base)), -FMath::RadiansToDegrees(BikeNow.Yaw), 0.0).Quaternion() * FRotator(0.0, 0.0, -FMath::RadiansToDegrees(BikeNow.Lean)).Quaternion();
	Cycle.Frame->SetRelativeLocationAndRotation(Ue(FVector(BikeNow.X, BikeNow.Y, BikeNow.Zf)) * 100.0, Way);
	// Gidon kendi eğik ekseninde döner; çakılda titrer.
	const double Shake = FMath::Min(BikeNow.Buzz, 30.0) * 0.00035 * FMath::PerlinNoise1D(Clock * 31.f);
	Cycle.Fork->SetRelativeRotation(FQuat(Ue(HeadAxis).GetSafeNormal(), -(BikeNow.Steer + Shake)));
	const double Turn = FMath::RadiansToDegrees(FMath::Fmod(BikeNow.Spin, 2.0 * UE_DOUBLE_PI)), Foot = FMath::RadiansToDegrees(FMath::Fmod(BikeNow.Crank, 2.0 * UE_DOUBLE_PI));
	Cycle.Wheel[0]->SetRelativeRotation(FRotator(-Turn, 0.0, 0.0)); Cycle.Wheel[1]->SetRelativeRotation(FRotator(-Turn, 0.0, 0.0));
	Cycle.Crank->SetRelativeRotation(FRotator(-Foot, 0.0, 0.0));
	for (int32 i = 0; i < 2; ++i) { const double S = i ? -1.0 : 1.0; Cycle.Pedal[i]->SetRelativeLocationAndRotation(FVector(0.0, S * PedalOut, -S * PedalR) * 100.0, FRotator(Foot, 0.0, 0.0)); }
	BikeNeedle = FMath::FInterpTo(BikeNeedle, static_cast<float>(-135.0 + 270.0 * FMath::Min(BikeNow.V * 2.23694 / 30.0, 1.0)), 0.016f, 6.f);
	if (Cycle.Needle) { Cycle.Needle->SetRelativeRotation(FQuat(FRotator(DialTilt, 0.0, 0.0)) * FQuat(FRotator(0.0, 0.0, BikeNeedle))); }
	for (int32 s = 0; s < 2; ++s)
	{
		if (!BikeHand[s]) { continue; }
		const double S = s ? -1.0 : 1.0;                                                  // Unreal'de sağ +Y
		FTransform D[FA9HandRig::Bones];
		FA9HandRig::Solve(BarGrip(Brake), s == 1, D);
		const FQuat Turned = FRotator(-20.0, -14.0 * S, 10.0 * S).Quaternion();
		const FVector Grip(( GripAt.X - HeadPivot.X) * 100.0, GripOut * 100.0 * S, (GripAt.Z - HeadPivot.Z) * 100.0);
		BikeHand[s]->SetRelativeTransform(FTransform(Turned, Grip - Turned.RotateVector(FVector(8.6, 0.0, -3.1))));
		for (int32 i = 1; i < FA9HandRig::Bones; ++i) { BikeHand[s]->SetBoneTransformByName(FA9HandRig::BoneName(i), BikeBones[s][i] * D[i], EBoneSpaces::ComponentSpace); }
	}
}

FString AA9ExpeditionController::BikeText() const
{
	static const TCHAR* const K[] = { TEXT("asfalt"), TEXT("beton"), TEXT("cakil"), TEXT("kum"), TEXT("cimen") };
	return FString::Printf(TEXT("BISIKLET %d yer %.2f %.2f yön %.1f hız %.2f m/s yatma %.1f gidon %.1f zemin %s titreşim %.1f darbe %d en sert %.0f"), bBike ? 1 : 0, BikeNow.X, BikeNow.Y, FMath::RadiansToDegrees(BikeNow.Yaw), BikeNow.V, FMath::RadiansToDegrees(BikeNow.Lean), FMath::RadiansToDegrees(BikeNow.Steer), K[FMath::Clamp(BikeNow.Kind, 0, 4)], BikeNow.Buzz, BikeHits, BikeWorst);
}
