// A9ExpeditionHeli.cpp : Huey, oyuncunun uçurduğu tek hava aracı (sahibin kararı, 26 Aralık 2026 18:42). Uçuş A9HeliSim.h'dedir (saniyede 240 adım);
// burası kumandayı, altındaki yüksekliği, kokpiti, sesi ve titreşimi ona uydurur. Model: Tools/a9_hv_huey.py. Eksen: tünel, metre, sağ elli; sıfır rotorun altında, kızak düzleminde.
// Yükseklikler Content/Data/A9_Engel.bin'den gelir: sahnedeki bütün modellerin üstten görünen en yüksek noktası, 1 m'lik göz (a9.Sefer huey 9 yazar). Bu yüzden bir çatıya da inilir.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/StaticMesh.h"
#include "Gamepad/A9Gamepad.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "StaticMeshResources.h"
#if WITH_EDITOR
#include "StaticMeshAttributes.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogA9Heli, Log, All);

namespace
{
	const FVector PadAt(112.0, 145.0, 0.0);      // helikopter pistinin H'si (SM_DV_Pist)
	constexpr double PadYaw = 180.0, RangeMost = 6600.0;
	const FVector HubAt(0.0, 0.0, 4.12), TailAt(-8.12, 0.36, 4.00), PilotEye(2.34, -0.60, 2.50);
	FVector Uh(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }

	constexpr int32 MapX = -300, MapY = -350, MapW = 900, MapH = 900;
	/** Kadranlar (Tools/a9_hy_ic.py, /tmp/t/hy_kadran.json): yer (sol, yukarı), yarıçap, açı aralığı (saat yönünde, 0 tepe), değer aralığı. */
	struct FDial { const TCHAR* Name; double Y, Z, R, A0, A1, V0, V1; };
	constexpr double DialX = 3.34;
	const FDial Dials[] = {
		{ TEXT("hiz"), 0.5432, 1.9797, 0.0633, 0, 330, 0, 140 }, { TEXT("irtifa"), 0.2226, 1.9797, 0.0633, 0, 360, 0, 1000 }, { TEXT("dusey"), 0.2226, 1.8147, 0.0633, -250, 70, -3000, 3000 }, { TEXT("ufuk"), 0.3839, 1.9797, 0.0633, 0, 360, 0, 360 }, { TEXT("yon"), 0.3839, 1.8147, 0.0633, 0, 360, 0, 360 },
		{ TEXT("hiz"), -0.2073, 1.9797, 0.0633, 0, 330, 0, 140 }, { TEXT("irtifa"), -0.5413, 1.9759, 0.0633, 0, 360, 0, 1000 }, { TEXT("dusey"), -0.5413, 1.8147, 0.0633, -250, 70, -3000, 3000 }, { TEXT("ufuk"), -0.3743, 1.9797, 0.0633, 0, 360, 0, 360 }, { TEXT("yon"), -0.3743, 1.7993, 0.0633, 0, 360, 0, 360 },
		{ TEXT("donus"), 0.5374, 1.8147, 0.0633, -60, 60, -6, 6 }, { TEXT("tork"), 0.0480, 1.9893, 0.0422, -135, 135, 0, 60 }, { TEXT("rotor"), -0.0614, 1.9893, 0.0422, -135, 135, 0, 400 }, { TEXT("n1"), 0.0480, 1.8818, 0.0422, -135, 135, 0, 110 }, { TEXT("egt"), -0.0614, 1.8818, 0.0422, -135, 135, 0, 1000 },
		{ TEXT("yagb"), 0.0480, 1.7743, 0.0422, -135, 135, 0, 100 }, { TEXT("yagi"), -0.0614, 1.7743, 0.0422, -135, 135, -50, 150 }, { TEXT("yakit"), 0.0480, 1.6688, 0.0422, -135, 135, 0, 1400 }, { TEXT("volt"), -0.0614, 1.6688, 0.0422, -135, 135, 0, 30 }, { TEXT("saat"), -0.3743, 1.6611, 0.0365, 0, 360, 0, 12 } };
	constexpr int32 HomingDial = 9;
	TArray<int16> Tops;      // cm
	bool bTops = false;
	double TopAt(double X, double Y)
	{
		if (!bTops)
		{
			bTops = true;
			TArray<uint8> Raw;
			if (FFileHelper::LoadFileToArray(Raw, *(FPaths::ProjectContentDir() / TEXT("Data/A9_Engel.bin")), FILEREAD_Silent) && Raw.Num() == MapW * MapH * 2) { Tops.SetNumUninitialized(MapW * MapH); FMemory::Memcpy(Tops.GetData(), Raw.GetData(), Raw.Num()); }
			else { UE_LOG(LogA9Heli, Warning, TEXT("[A9] A9_Engel.bin yok: catilar bilinmiyor")); }
		}
		const int32 I = FMath::FloorToInt32(X) - MapX, J = FMath::FloorToInt32(Y) - MapY;
		const double Ground = FMath::Max(A9Base::GroundUp(X, Y), 0.0);
		return Tops.Num() && I >= 0 && J >= 0 && I < MapW && J < MapH ? FMath::Max(Tops[J * MapW + I] * 0.01, -0.5) : Ground;
	}
}

void AA9ExpeditionController::BuildHeli(USceneComponent* Parent)
{
	if (Heli.Frame || !Parent) { return; }
	Heli.Frame = NewObject<USceneComponent>(this);
	Heli.Frame->SetMobility(EComponentMobility::Movable);
	Heli.Frame->SetupAttachment(Parent);
	Heli.Frame->RegisterComponent();
	auto Path = [](const TCHAR* N) { return FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_Huey")) + N; };
	Heli.Skin = AddMesh(Path(TEXT("")), Heli.Frame);
	if (!Heli.Skin) { Heli.Frame->DestroyComponent(); Heli.Frame = nullptr; return; }
	Heli.Rotor = AddMesh(Path(TEXT("Rotor")), Heli.Frame, FTransform(Uh(HubAt) * 100.0));
	Heli.Tail = AddMesh(Path(TEXT("Kuyruk")), Heli.Frame, FTransform(Uh(TailAt) * 100.0));
	HeliNow = A9Heli::FState();
	HeliNow.X = PadAt.X; HeliNow.Y = PadAt.Y; HeliNow.Z = TopAt(PadAt.X, PadAt.Y); HeliNow.Yaw = FMath::DegreesToRadians(PadYaw); HeliNow.Azimuth = 0.6;
	PoseHeli();
}

void AA9ExpeditionController::ClearHeli()
{
	if (bHeli) { LeaveHeli(true); }
	auto Drop = [](auto& C) { if (C) { C->DestroyComponent(); C = nullptr; } };
	ClearRescue();
	for (TObjectPtr<UStaticMeshComponent>& D : Heli.Dial) { Drop(D); }
	Heli.Dial.Reset(); Drop(Heli.Homing); for (int32 i = 0; i < 2; ++i) { Drop(Heli.Stick[i]); Drop(Heli.Lever[i]); }
	Drop(Heli.Door); Drop(Heli.Tail); Drop(Heli.Rotor); Drop(Heli.Cabin); Drop(Heli.Skin); Drop(Heli.Frame);
}

bool AA9ExpeditionController::AtHeli(const FVector& L) const
{
	if (!Heli.Frame || bBike || bHeli) { return false; }
	const FVector D = FRotator(0.0, FMath::RadiansToDegrees(HeliNow.Yaw), 0.0).UnrotateVector(L - FVector(HeliNow.X, HeliNow.Y, L.Z));
	return D.X > 0.6 && D.X < 4.2 && FMath::Abs(D.Y) < 2.7 && FMath::Abs(HeliNow.Z - A9Base::FloorUp(L.X, L.Y)) < 0.8;
}

void AA9ExpeditionController::EnterHeli()
{
	if (bHeli || bBike || bDriving || bCrane || !Heli.Frame) { return; }
	bHeli = true; HeliSince = 0.f; HeliDark = 0.f; HeliRest = 0.f; HeliHome = false; HeliNow.Worst = 0.0; HeliNow.bBroken = false; HeliNow.bRun = false;
	WalkSpeed = FVector::ZeroVector; WalkYaw = 0.f; WalkPitch = -8.f;
	BuildCabin();
	if (Heli.Cabin) { Heli.Skin->SetVisibility(false); }
	bHoist = false; StartRescue();
	if (!Heli.Loop[0]) { Heli.Loop[0] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_GK_Huey")); }
	if (!Heli.Loop[1]) { Heli.Loop[1] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_BK_Ruzgar")); }
	for (TObjectPtr<UAudioComponent>& L : Heli.Loop) { if (L) { L->SetVolumeMultiplier(0.001f); } }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_3"), 0.4f, 0.9f);
	UE_LOG(LogA9Heli, Display, TEXT("[A9] HUEY bindi"));
}

void AA9ExpeditionController::LeaveHeli(bool bForce)
{
	if (!bHeli) { return; }
	bHeli = false; bHoist = false; HeliNow.bRun = false; HeliTest = 0.f;
	if (Heli.Skin) { Heli.Skin->SetVisibility(true); }
	for (TObjectPtr<UAudioComponent>& L : Heli.Loop) { if (L) { L->Stop(); L->DestroyComponent(); L = nullptr; } }
	A9Gamepad::SetHum(this, 0.f);
	Camera->SetFieldOfView(90.f);
	const FRotator Way(0.0, FMath::RadiansToDegrees(HeliNow.Yaw), 0.0);
	for (const FVector& Side : { FVector(2.3, -2.1, 0.0), FVector(2.3, 2.1, 0.0), FVector(6.0, 0.0, 0.0) })
	{
		PutWalker(FVector(HeliNow.X, HeliNow.Y, 0.0) + Way.RotateVector(Side));
		if (WalkerFits()) { break; }
	}
	WalkYaw = FRotator::NormalizeAxis(260.0 - Way.Yaw + WalkYaw); WalkPitch = 0.f;
	UE_LOG(LogA9Heli, Display, TEXT("[A9] HUEY indi: %.1f %.1f, en sert %.2f m/s"), HeliNow.X, HeliNow.Y, HeliNow.Worst);
}

/** Kabinin içi: yalnız binilince kurulur. */
void AA9ExpeditionController::BuildCabin()
{
	if (Heli.Cabin || !Heli.Frame) { return; }
	auto Model = [&](const TCHAR* N, const FTransform& T = FTransform::Identity) { return AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Huey")) + N, Heli.Frame, T, false); };
	Heli.Cabin = Model(TEXT("Ic"));
	if (!Heli.Cabin) { UE_LOG(LogA9Heli, Error, TEXT("[A9] EKSIK MODEL: SM_DV_HueyIc")); return; }
	Heli.Cabin->SetCastShadow(true);
	Heli.Door = Model(TEXT("Kapi"));
	for (int32 i = 0; i < 2; ++i) { const double Y = i ? 0.60 : -0.60; Heli.Stick[i] = Model(TEXT("Cubuk"), FTransform(Uh(FVector(2.86, Y, 1.18)) * 100.0)); Heli.Lever[i] = Model(TEXT("Kol"), FTransform(Uh(FVector(2.02, Y + 0.30, 1.52)) * 100.0)); }
	for (const FDial& D : Dials)
	{
		const bool bCard = !FCString::Strcmp(D.Name, TEXT("yon")), bBall = !FCString::Strcmp(D.Name, TEXT("ufuk"));
		UStaticMeshComponent* C = Model(bCard ? TEXT("Kart") : bBall ? TEXT("Top") : TEXT("Ibre"), FTransform(FQuat::Identity, Uh(FVector(DialX + (bCard ? -0.001 : bBall ? 0.012 : 0.0), D.Y, D.Z)) * 100.0, bBall ? FVector(D.R * 0.55, D.R * 0.97, D.R * 0.97) : FVector(D.R * (bCard ? 0.98 : 1.0))));
		Heli.Dial.Add(C);
	}
	{ const FDial& D = Dials[HomingDial]; Heli.Homing = Model(TEXT("Ibre"), FTransform(FQuat::Identity, Uh(FVector(DialX - 0.004, D.Y, D.Z)) * 100.0, FVector(D.R * 0.8))); }
}

/** Göstergeler gerçek değeri gösterir; ibrelerin ağırlığı ve titremesi vardır. */
void AA9ExpeditionController::PoseDials()
{
	if (!Heli.Cabin || !Heli.Dial.Num()) { return; }
	const double Deg = 180.0 / UE_DOUBLE_PI, Rot = HeliNow.Rotor, N1 = HeliNow.bRun || HeliNow.Engine > 2e4 ? 42.0 + 55.0 * FMath::Clamp(HeliNow.Engine / A9Heli::PowerMax, 0.0, 1.0) : 40.0 * FMath::Min(Rot * 2.0, 1.0) * 0.2;
	const double Head = FRotator::ClampAxis(90.0 - HeliNow.Yaw * Deg), Shiver = 0.6 * HeliNow.Shake * FMath::PerlinNoise1D(Clock * 21.f);
	for (int32 i = 0; i < Heli.Dial.Num(); ++i)
	{
		UStaticMeshComponent* C = Heli.Dial[i]; if (!C) { continue; }
		const FDial& D = Dials[i]; const FString N(D.Name);
		if (N == TEXT("yon")) { C->SetRelativeRotation(FRotator(0.0, 0.0, -Head)); continue; }
		if (N == TEXT("ufuk")) { C->SetRelativeRotation(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(HeliNow.Roll * Deg)) * FQuat(FVector::RightVector, HeliNow.Pitch)); continue; }
		double V = 0.0;
		if (N == TEXT("hiz")) { V = FMath::Max(HeliNow.U * FMath::Cos(HeliNow.Yaw) + HeliNow.V * FMath::Sin(HeliNow.Yaw), 0.0) * 1.944; }
		else if (N == TEXT("irtifa")) { V = FMath::Fmod(FMath::Max(HeliNow.Z * 3.281, 0.0), 1000.0); }
		else if (N == TEXT("dusey")) { V = HeliNow.W * 196.85; }
		else if (N == TEXT("donus")) { V = -HeliNow.Yr * Deg; }
		else if (N == TEXT("tork")) { V = 50.0 * HeliNow.Torque; }
		else if (N == TEXT("rotor")) { V = 324.0 * Rot; }
		else if (N == TEXT("n1")) { V = N1; }
		else if (N == TEXT("egt")) { V = HeliNow.bRun ? 330.0 + 280.0 * FMath::Clamp(HeliNow.Engine / A9Heli::PowerMax, 0.0, 1.0) : 40.0; }
		else if (N == TEXT("yagb")) { V = 82.0 * FMath::Min(N1 / 60.0, 1.0); }
		else if (N == TEXT("yagi")) { V = 28.0 + 40.0 * FMath::Clamp(HeliSince / 240.0, 0.0, 1.0); }
		else if (N == TEXT("yakit")) { V = HeliNow.Fuel * 2.2046; }
		else if (N == TEXT("volt")) { V = HeliNow.bRun ? 28.0 : 24.0; }
		else { V = 9.33 + HeliSince / 3600.0; }
		const double A = D.A0 + (D.A1 - D.A0) * (FMath::Clamp(V, D.V0, D.V1) - D.V0) / (D.V1 - D.V0) + Shiver;
		C->SetRelativeRotation(FRotator(0.0, 0.0, A));
	}
	double Way = 0.0;
	if (Heli.Homing) { const bool bOn = RescueBearing(Way); Heli.Homing->SetVisibility(bOn); Heli.Homing->SetRelativeRotation(FRotator(0.0, 0.0, -Way * Deg)); }
	for (int32 i = 0; i < 2; ++i)
	{
		if (Heli.Stick[i]) { Heli.Stick[i]->SetRelativeRotation(FRotator(HeliNow.CycP * 11.0, 0.0, HeliNow.CycR * 11.0)); }
		if (Heli.Lever[i]) { Heli.Lever[i]->SetRelativeRotation(FRotator(-14.0 + 34.0 * HeliNow.Coll, 0.0, 0.0)); }
	}
}

void AA9ExpeditionController::PoseHeli()
{
	if (!Heli.Frame) { return; }
	const double Deg = 180.0 / UE_DOUBLE_PI;
	Heli.Frame->SetRelativeLocationAndRotation(Uh(FVector(HeliNow.X, HeliNow.Y, HeliNow.Z)) * 100.0, FRotator(HeliNow.Pitch * Deg, -HeliNow.Yaw * Deg, HeliNow.Roll * Deg));
	if (Heli.Rotor) { Heli.Rotor->SetRelativeRotation(FRotator(HeliNow.CycP * 2.0, -HeliNow.Azimuth * Deg, HeliNow.CycR * 2.0)); }
	PoseDials();
	if (Heli.Tail) { Heli.Tail->SetRelativeRotation(FRotator(FMath::Fmod(HeliNow.Azimuth * 5.105 * Deg, 360.0), 0.0, 0.0)); }
}

/** Lift: yüksel (1) alçal (-1); Fore ileri; Side sola; Turn burun sola. */
void AA9ExpeditionController::TickHeli(float Dt, float Lift, float Fore, float Side, float Turn)
{
	if (!bHeli || !Heli.Frame) { return; }
	HeliSince += Dt;
	if (HeliTest > 0.f) { HeliTest -= Dt; Lift = HeliTestIn.X; Fore = HeliTestIn.Y; Side = HeliTestIn.Z; Turn = HeliTestIn.W; }
	if (!HeliNow.bRun && !HeliNow.bBroken && HeliSince > 1.6f) { HeliNow.bRun = true; UE_LOG(LogA9Heli, Display, TEXT("[A9] HUEY turbin calisti")); }

	A9Heli::FInput In;
	In.Assist = Aether9CVars::IsEasyMode() ? 1.0 : Aether9CVars::GetRealism() >= 2 ? 0.0 : 0.5;
	In.Lift = HeliNow.Rotor > 0.9 ? Lift : 0.0; In.Fore = Fore; In.Side = Side; In.Turn = Turn;
	const double Breeze = 2.2 + 1.3 * FMath::PerlinNoise1D(Clock * 0.21f) + 5.0 * StormNow;      // denizden esinti, bora
	In.WindX = -0.4 * Breeze; In.WindY = 0.9 * Breeze;
	// Uçuş sahası kapalıdır: dışarı çıkınca kule geri çağırır, makine burnunu üsse çevirir.
	if (bHoist) { In.Assist = 1.0; In.Lift = In.Fore = In.Side = In.Turn = 0.0; }      // vinççiyken uçuran ötekidir: asılı kalır
	const FVector2D Away(HeliNow.X - 90.0, HeliNow.Y - 40.0);
	if (Away.Size() > RangeMost && !HeliHome) { HeliHome = true; IndoorSay(TEXT("SW_HY_Kule_0"), TEXT("CAPE TOWER"), TEXT("Two-oh-four, tower. The range is closed out there. Bring her home."), true); }
	if (HeliHome)
	{
		double E = FMath::Atan2(-Away.Y, -Away.X) - HeliNow.Yaw; E = FMath::UnwindRadians(E);
		In.Assist = 1.0; In.Fore = 0.55; In.Side = FMath::Clamp(E * 1.2, -1.0, 1.0); In.Turn = FMath::Clamp(E, -0.6, 0.6); In.Lift = HeliNow.Z < 45.0 ? 0.4 : 0.0;
		if (Away.Size() < RangeMost - 250.0) { HeliHome = false; }
	}
	const int32 N = FMath::Clamp(FMath::RoundToInt32(Dt * 240.f), 1, 24);
	const int32 SkidsWas = HeliNow.Skids;
	double Hit = 0.0;
	bool bStrike = false;
	for (int32 i = 0; i < N; ++i)
	{
		const double Cy = FMath::Cos(HeliNow.Yaw), Sy = FMath::Sin(HeliNow.Yaw);
		if (i % 4 == 0)
		{
			const bool bSea = Away.Size() > 2600.0; auto Floor = [&](double X, double Y) { return bSea ? FMath::Max(SeaFloor(X, Y), -40.0) : TopAt(X, Y); };
			double Top = -100.0;
			for (const FVector2D& K : { FVector2D(1.5, 1.27), FVector2D(1.5, -1.27), FVector2D(-1.5, 1.27), FVector2D(-1.5, -1.27) }) { Top = FMath::Max(Top, Floor(HeliNow.X + Cy * K.X - Sy * K.Y, HeliNow.Y + Sy * K.X + Cy * K.Y)); }
			if (Top < HeliNow.Z + 0.9) { HeliFloor = Top; }      // daha yükseği zemin değil, engeldir
			auto Struck = [&](double X, double Y, double Z) { return Floor(HeliNow.X + Cy * X - Sy * Y, HeliNow.Y + Sy * X + Cy * Y) > HeliNow.Z + Z; };
			bStrike |= Top > HeliNow.Z + 0.9 || Struck(4.2, 0.0, 0.7) || Struck(-7.6, 0.0, 2.6);
			for (int32 k = 0; k < 8 && HeliNow.Rotor > 0.25; ++k) { const double A = k * UE_DOUBLE_PI / 4.0; bStrike |= Struck(6.9 * FMath::Cos(A), 6.9 * FMath::Sin(A), 3.6 + 6.9 * (FMath::Cos(A) * HeliNow.Pitch + FMath::Sin(A) * HeliNow.Roll)); }
		}
		In.Ground = HeliFloor;
		A9Heli::Step(HeliNow, In, Dt / N);
		Hit = FMath::Max(Hit, HeliNow.Hit);
	}
	if (bStrike && !HeliNow.bBroken) { HeliNow.bBroken = true; HeliNow.bRun = false; HeliNow.U *= -0.15; HeliNow.V *= -0.15; HeliNow.W = FMath::Min(HeliNow.W, 0.0); UE_LOG(LogA9Heli, Display, TEXT("[A9] HUEY carpti: %.1f %.1f %.1f"), HeliNow.X, HeliNow.Y, HeliNow.Z); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Carpma"), 1.f, 0.7f); A9Gamepad::Kick(this, 1.f, 0.6f, true); }
	if (SkidsWas == 0 && HeliNow.Skids > 0)
	{
		const float Hard = FMath::Clamp(static_cast<float>(Hit) / 3.f, 0.05f, 1.f);
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_2"), 0.25f + 0.7f * Hard, 0.75f); A9Gamepad::Kick(this, 0.2f + 0.8f * Hard, 0.12f + 0.25f * Hard, Hard > 0.4f);
		UE_LOG(LogA9Heli, Display, TEXT("[A9] HUEY kondu: %.2f m/s, yer %.1f %.1f %.1f"), Hit, HeliNow.X, HeliNow.Y, HeliNow.Z);
	}
	if (HeliNow.bBroken)      // kimse ölmez: ekran kararır, helikopter pistte, pilot yanında
	{
		HeliDark += Dt;
		if (HeliDark > 1.4f && HeliDark - Dt <= 1.4f) { Fade(0.f, 1.f, 0.8f); }
		if (HeliDark > 2.6f)
		{
			HeliNow = A9Heli::FState(); HeliNow.X = PadAt.X; HeliNow.Y = PadAt.Y; HeliNow.Z = TopAt(PadAt.X, PadAt.Y); HeliNow.Yaw = FMath::DegreesToRadians(PadYaw);
			PoseHeli(); LeaveHeli(true); Fade(1.f, 0.f, 1.4f); return;
		}
	}
	PoseHeli();
	const float Rotor = static_cast<float>(HeliNow.Rotor), V = static_cast<float>(A9Heli::Air(HeliNow));
	const float Work = FMath::Clamp(static_cast<float>(HeliNow.Thrust / (A9Heli::Mass * A9Heli::G)), 0.f, 1.5f);
	if (Heli.Loop[0]) { Heli.Loop[0]->SetVolumeMultiplier(FMath::Max(FMath::Pow(Rotor, 1.6f) * (0.42f + 0.22f * Work + 0.35f * static_cast<float>(HeliNow.Ring)), 0.001f)); Heli.Loop[0]->SetPitchMultiplier(FMath::Clamp(Rotor, 0.12f, 1.1f)); Heli.Loop[0]->SetLowPassFilterEnabled(true); Heli.Loop[0]->SetLowPassFilterFrequency(2400.f + 2200.f * Work); }
	if (Heli.Loop[1]) { Heli.Loop[1]->SetVolumeMultiplier(FMath::Max(FMath::Pow(FMath::Clamp(V / 55.f, 0.f, 1.f), 1.4f) * 0.55f, 0.001f)); Heli.Loop[1]->SetPitchMultiplier(0.7f + V / 110.f); }
	const float Shake = static_cast<float>(HeliNow.Shake);
	A9Gamepad::SetHum(this, FMath::Clamp(0.06f * Rotor + 0.45f * Shake, 0.f, 0.6f));

	// ---- göz: koltukta; iki kanat geçişinde bir titrer (10,8 Hz)
	WalkAt = AtTunnel(FVector(HeliNow.X, HeliNow.Y, 0.0));
	const double Beat = FMath::Sin(HeliNow.Azimuth * 2.0) * (0.10 * Rotor * Rotor + 0.9 * Shake * 0.35);
	const FTransform T = Heli.Frame->GetComponentTransform();
	const FRotator Look(WalkPitch + 0.10 * Beat, WalkYaw, 0.06 * Beat);
	const FVector Eye = bHoist ? HoistEyeAt() : PilotEye;
	Camera->SetWorldLocationAndRotation(T.TransformPosition((Uh(Eye) + FVector(0.0, 0.0, 0.0022 * Beat)) * 100.0), T.TransformRotation(Look.Quaternion()));
	Camera->SetFieldOfView(90.f);
}

FString AA9ExpeditionController::HeliText() const
{
	const double Deg = 180.0 / UE_DOUBLE_PI;
	return FString::Printf(TEXT("HUEY %d yer %.1f %.1f %.1f zemin %.1f hiz %.1f dusey %.2f burun %.1f yatis %.1f yon %.0f devir %.3f guc %.0f kW kolektif %.2f halka %.2f kizak %d kirik %d"), bHeli ? 1 : 0, HeliNow.X, HeliNow.Y, HeliNow.Z, HeliFloor, A9Heli::Air(HeliNow), HeliNow.W, HeliNow.Pitch * Deg, HeliNow.Roll * Deg, HeliNow.Yaw * Deg, HeliNow.Rotor, HeliNow.Power / 1000.0, HeliNow.Coll, HeliNow.Ring, HeliNow.Skids, HeliNow.bBroken ? 1 : 0);
}

/** 1 bin, 2 in, 3 yüksel ileri (8 sn), 4 yana dön (8 sn), 6 x y, 7 z yön, 8 devir hazır, 9 yükseklik haritasını yaz. */
FString AA9ExpeditionController::HeliTest_(int32 A, float B, float C)
{
	if (A >= 11) { return RescueTest(A - 10, B, C); }
	if (A == 1) { EnterHeli(); }
	else if (A == 2) { LeaveHeli(true); }
	else if (A == 3) { HeliTestIn = FVector4(B, C, 0.0, 0.0); HeliTest = 8.f; }
	else if (A == 4) { HeliTestIn = FVector4(0.0, C, B, C > 0.f ? 0.f : B); HeliTest = 8.f; }
	else if (A == 6) { HeliNow.X = B; HeliNow.Y = C; HeliNow.bHoldXY = false; PoseHeli(); }
	else if (A == 7) { HeliNow.Z = B; HeliNow.Yaw = FMath::DegreesToRadians(C); HeliNow.U = HeliNow.V = HeliNow.W = 0.0; HeliNow.Coll = 0.37; HeliNow.Inflow = 9.0; HeliNow.bHoldXY = HeliNow.bHoldZ = HeliNow.bHoldYaw = false; PoseHeli(); }
	else if (A == 8) { HeliNow.Rotor = 1.0; HeliNow.bRun = true; HeliSince = 9.f; }
	else if (A == 9) { WriteTops(); }
	return HeliText();
}

/** Sahnedeki modellerin üst yüzeyi (yalnız editör: köşe verisi pakette okunmaz). Gök, su, duman ve ışık levhaları dışarıdadır. */
void AA9ExpeditionController::WriteTops()
{
#if WITH_EDITOR
	TArray<float> Top; Top.Init(-60.f, MapW * MapH);
	TArray<UStaticMeshComponent*> All; GetComponents(All);
	int32 Used = 0; int64 Tris = 0;
	auto Mark = [&](const FVector& A, const FVector& B, const FVector& C)
	{
		auto Put = [&](double X, double Y, double Z) { const int32 I = FMath::FloorToInt32(X) - MapX, J = FMath::FloorToInt32(Y) - MapY; if (I >= 0 && J >= 0 && I < MapW && J < MapH) { Top[J * MapW + I] = FMath::Max(Top[J * MapW + I], static_cast<float>(Z)); } };
		const double Most = FMath::Max3(FVector::Dist2D(A, B), FVector::Dist2D(B, C), FVector::Dist2D(C, A));
		if (Most > 600.0) { return; }
		const int32 N = FMath::Clamp(FMath::CeilToInt32(Most / 0.6), 1, 900);
		for (int32 i = 0; i <= N; ++i) { for (int32 j = 0; j <= N - i; ++j) { const double U = static_cast<double>(i) / N, V = static_cast<double>(j) / N; const FVector P = A + (B - A) * U + (C - A) * V; Put(P.X, P.Y, P.Z); } }
	};
	for (UStaticMeshComponent* M : All)
	{
		UStaticMesh* S = M ? M->GetStaticMesh() : nullptr;
		if (!S || !M->IsVisible()) { continue; }
		const FString N = S->GetName();
		static const TCHAR* const Skip[] = { TEXT("Gok"), TEXT("Bulut"), TEXT("Kubbe"), TEXT("Sis"), TEXT("Toz"), TEXT("Isik"), TEXT("Hale"), TEXT("Levha"), TEXT("GK_"), TEXT("HV_"), TEXT("Deniz"), TEXT("Ufuk"), TEXT("Duman"), TEXT("Buhar"), TEXT("Golge"), TEXT("Tel"), TEXT("MT_"), TEXT("Yagmur"), TEXT("Alev") };
		bool bSkip = false; for (const TCHAR* K : Skip) { bSkip |= N.Contains(K); }
		const FBoxSphereBounds Bo = M->Bounds;
		UE_LOG(LogA9Heli, Display, TEXT("[A9] ENGEL %s%s yari %.0f %.0f %.0f m"), bSkip ? TEXT("(atla) ") : TEXT(""), *N, Bo.BoxExtent.X / 100.0, Bo.BoxExtent.Y / 100.0, Bo.BoxExtent.Z / 100.0);
		if (bSkip) { continue; }
		const FMeshDescription* MD = S->GetMeshDescription(0);
		if (!MD) { UE_LOG(LogA9Heli, Display, TEXT("[A9] ENGEL kaynak yok: %s"), *N); continue; }
		const TVertexAttributesConstRef<FVector3f> Pos = FStaticMeshConstAttributes(*MD).GetVertexPositions();
		TArray<FTransform> At;
		if (const UInstancedStaticMeshComponent* I = Cast<UInstancedStaticMeshComponent>(M)) { for (int32 k = 0; k < I->GetInstanceCount(); ++k) { FTransform T; I->GetInstanceTransform(k, T, true); At.Add(T); } }
		else { At.Add(M->GetComponentTransform()); }
		++Used;
		for (const FTransform& T : At)
		{
			const FVector Mq = Tunnel->GetComponentTransform().InverseTransformPosition(T.TransformPosition(S->GetBounds().Origin)) / 100.0, Middle(Mq.X, -Mq.Y, Mq.Z); const double R = S->GetBounds().SphereRadius * T.GetMaximumAxisScale() / 100.0;
			if (Middle.X + R < MapX || Middle.X - R > MapX + MapW || Middle.Y + R < MapY || Middle.Y - R > MapY + MapH) { continue; }
			auto Local = [&](FVertexID V) { const FVector W = T.TransformPosition(FVector(Pos[V])); const FVector Q = Tunnel->GetComponentTransform().InverseTransformPosition(W) / 100.0; return FVector(Q.X, -Q.Y, Q.Z); };
			for (const FTriangleID Tri : MD->Triangles().GetElementIDs()) { const TArrayView<const FVertexID> K = MD->GetTriangleVertices(Tri); Mark(Local(K[0]), Local(K[1]), Local(K[2])); ++Tris; }
		}
	}
	TArray<int16> Out0; Out0.SetNumUninitialized(Top.Num()); int32 Empty = 0;
	for (int32 i = 0; i < Top.Num(); ++i) { if (Top[i] < -50.f) { Top[i] = 0.f; ++Empty; } Out0[i] = static_cast<int16>(FMath::Clamp(FMath::RoundToInt32(Top[i] * 100.f), -32000, 32000)); }
	TArray<uint8> Raw; Raw.SetNumUninitialized(Out0.Num() * 2); FMemory::Memcpy(Raw.GetData(), Out0.GetData(), Raw.Num());
	const FString File = FPaths::ProjectContentDir() / TEXT("Data/A9_Engel.bin");
	const bool bOk = FFileHelper::SaveArrayToFile(Raw, *File);
	bTops = false; Tops.Reset();
	UE_LOG(LogA9Heli, Display, TEXT("[A9] ENGEL HARITASI %s: %d model, %lld ucgen, bos goz %d"), bOk ? TEXT("yazildi") : TEXT("YAZILAMADI"), Used, Tris, Empty);
#endif
}
