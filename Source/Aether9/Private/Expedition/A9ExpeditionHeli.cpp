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

DEFINE_LOG_CATEGORY_STATIC(LogA9Heli, Log, All);

namespace
{
	const FVector PadAt(150.0, 150.0, 0.0);
	constexpr double PadYaw = 180.0, RangeMost = 1500.0;
	const FVector HubAt(0.0, 0.0, 4.12), TailAt(-8.12, 0.36, 4.00), PilotEye(2.42, -0.58, 2.26);
	FVector Uh(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }

	constexpr int32 MapX = -300, MapY = -350, MapW = 900, MapH = 900;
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
	Drop(Heli.Tail); Drop(Heli.Rotor); Drop(Heli.Cabin); Drop(Heli.Skin); Drop(Heli.Frame);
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
	bHeli = true; HeliSince = 0.f; HeliDark = 0.f; HeliHome = false; HeliNow.Worst = 0.0; HeliNow.bBroken = false; HeliNow.bRun = false;
	WalkSpeed = FVector::ZeroVector; WalkYaw = 0.f; WalkPitch = -8.f;
	Heli.Skin->SetVisibility(false);
	if (!Heli.Loop[0]) { Heli.Loop[0] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_GK_Huey")); }
	if (!Heli.Loop[1]) { Heli.Loop[1] = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_BK_Ruzgar")); }
	for (TObjectPtr<UAudioComponent>& L : Heli.Loop) { if (L) { L->SetVolumeMultiplier(0.001f); } }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Yay_3"), 0.4f, 0.9f);
	UE_LOG(LogA9Heli, Display, TEXT("[A9] HUEY bindi"));
}

void AA9ExpeditionController::LeaveHeli(bool bForce)
{
	if (!bHeli) { return; }
	bHeli = false; HeliNow.bRun = false; HeliTest = 0.f;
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

void AA9ExpeditionController::PoseHeli()
{
	if (!Heli.Frame) { return; }
	const double Deg = 180.0 / UE_DOUBLE_PI;
	Heli.Frame->SetRelativeLocationAndRotation(Uh(FVector(HeliNow.X, HeliNow.Y, HeliNow.Z)) * 100.0, FRotator(HeliNow.Pitch * Deg, -HeliNow.Yaw * Deg, HeliNow.Roll * Deg));
	if (Heli.Rotor) { Heli.Rotor->SetRelativeRotation(FRotator(HeliNow.CycP * 2.0, -HeliNow.Azimuth * Deg, HeliNow.CycR * 2.0)); }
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
			double Top = -100.0;
			for (const FVector2D& K : { FVector2D(1.5, 1.27), FVector2D(1.5, -1.27), FVector2D(-1.5, 1.27), FVector2D(-1.5, -1.27) }) { Top = FMath::Max(Top, TopAt(HeliNow.X + Cy * K.X - Sy * K.Y, HeliNow.Y + Sy * K.X + Cy * K.Y)); }
			if (Top < HeliNow.Z + 0.9) { HeliFloor = Top; }      // daha yükseği zemin değil, engeldir
			auto Struck = [&](double X, double Y, double Z) { return TopAt(HeliNow.X + Cy * X - Sy * Y, HeliNow.Y + Sy * X + Cy * Y) > HeliNow.Z + Z; };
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
	Camera->SetWorldLocationAndRotation(T.TransformPosition((Uh(PilotEye) + FVector(0.0, 0.0, 0.0022 * Beat)) * 100.0), T.TransformRotation(Look.Quaternion()));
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
		if (!S || !M->IsVisible() || !S->GetRenderData() || !S->GetRenderData()->LODResources.Num()) { continue; }
		const FString N = S->GetName();
		static const TCHAR* const Skip[] = { TEXT("Gok"), TEXT("Bulut"), TEXT("Kubbe"), TEXT("Sis"), TEXT("Toz"), TEXT("Isik"), TEXT("Hale"), TEXT("Levha"), TEXT("GK_"), TEXT("HV_"), TEXT("Deniz"), TEXT("Ufuk"), TEXT("Duman"), TEXT("Buhar"), TEXT("Golge"), TEXT("Tel"), TEXT("MT_"), TEXT("Yagmur"), TEXT("Alev") };
		bool bSkip = false; for (const TCHAR* K : Skip) { bSkip |= N.Contains(K); }
		const FBoxSphereBounds Bo = M->Bounds;
		UE_LOG(LogA9Heli, Display, TEXT("[A9] ENGEL %s%s yari %.0f %.0f %.0f m"), bSkip ? TEXT("(atla) ") : TEXT(""), *N, Bo.BoxExtent.X / 100.0, Bo.BoxExtent.Y / 100.0, Bo.BoxExtent.Z / 100.0);
		if (bSkip) { continue; }
		const FStaticMeshLODResources& L = S->GetRenderData()->LODResources[FMath::Min(1, S->GetRenderData()->LODResources.Num() - 1)];
		const FIndexArrayView Ix = L.IndexBuffer.GetArrayView();
		TArray<FTransform> At;
		if (const UInstancedStaticMeshComponent* I = Cast<UInstancedStaticMeshComponent>(M)) { for (int32 k = 0; k < I->GetInstanceCount(); ++k) { FTransform T; I->GetInstanceTransform(k, T, true); At.Add(T); } }
		else { At.Add(M->GetComponentTransform()); }
		++Used;
		for (const FTransform& T : At)
		{
			const FVector Mid = InTunnelFrame(T.TransformPosition(S->GetBounds().Origin)); const double R = S->GetBounds().SphereRadius * T.GetMaximumAxisScale() / 100.0;
			if (Mid.X + R < MapX || Mid.X - R > MapX + MapW || Mid.Y + R < MapY || Mid.Y - R > MapY + MapH) { continue; }
			TArray<FVector> P; P.SetNumUninitialized(L.GetNumVertices());
			for (int32 v = 0; v < P.Num(); ++v) { const FVector W = T.TransformPosition(FVector(L.VertexBuffers.PositionVertexBuffer.VertexPosition(v))); P[v] = InTunnelFrame(W); P[v].Z = (W.Z - Tunnel->GetComponentLocation().Z) / 100.0; }
			for (int32 k = 0; k + 2 < Ix.Num(); k += 3) { Mark(P[Ix[k]], P[Ix[k + 1]], P[Ix[k + 2]]); ++Tris; }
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
