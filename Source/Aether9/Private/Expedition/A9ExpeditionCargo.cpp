// A9ExpeditionCargo.cpp : sahibin 26 Aralık sandığı, paleti ve forklifti (Tools/a9_mk_kit.py San Fork).
// Yük düğmeyle "alınmaz": çatal paletin iki ayağının arasına girer, kalkınca yük biner; yere ya da başka bir sandığın üstüne değince iner. Sandık tek tuşla açılır: iki mandal, sonra kapak.

#include "Expedition/A9ExpeditionCargo.h"

#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Expedition/A9ExpeditionController.h"
#include "Gamepad/A9Gamepad.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cargo, Log, All);

namespace
{
	struct FCrate { FVector At; double Yaw; bool bOpen; float Latch, Lid; const TCHAR* Inside; };
	constexpr int32 Crates = 3, PartsEach = 6;                                  // palet, gövde, kapak, iki mandal, içindeki
	constexpr double PalletUp = 0.142, BoxUp = 0.79, LidUp = 0.06, CrateHigh = PalletUp + BoxUp + LidUp;
	constexpr double HalfX = 0.61, HalfY = 0.51;
	const FCrate CrateHome[Crates] = {
		{ FVector(120.6, 130.3, 0.16), 90.0, false, 0.f, 0.f, TEXT("SM_SL_Kupa") },
		{ FVector(120.5, 132.7, 0.16), 96.0, false, 0.f, 0.f, TEXT("SM_SL_Baret") },
		{ FVector(119.0, 134.9, 0.16), 72.0, false, 0.f, 0.f, TEXT("SM_SL_Fener") } };
	FCrate Crate[Crates] = { CrateHome[0], CrateHome[1], CrateHome[2] };
	int32 Carried = -1;
	FVector CarryOff = FVector::ZeroVector;
	double CarryYaw = 0.0;
	float ForkUp = 0.f;                                                        // çatalın yerden yüksekliği, m
	bool bForkReady = false, bSlung = false;
	int32 Slung = -1;                                                          // vincin tuttuğu sandık
	constexpr float ForkTop = 1.62f, ForkLift = 0.045f;                        // direğin boyu; çatalın kalınlığı
	FVector CargoUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	FVector Spun(const FVector& V, double Yaw) { return FRotator(0.0, Yaw, 0.0).RotateVector(V); }
	/** Altında ne var: yer ya da başka bir sandığın kapağı. */
	double Under(int32 Which, const FVector& At, double Floor)
	{
		double Z = Floor;
		for (int32 i = 0; i < Crates; ++i)
		{
			if (i != Which && !Crate[i].bOpen && FVector::Dist2D(Crate[i].At, At) < 0.42 && At.Z > Crate[i].At.Z + CrateHigh * 0.6) { Z = FMath::Max(Z, Crate[i].At.Z + CrateHigh); }
		}
		return Z;
	}
	bool Topped(int32 Which)
	{
		for (int32 i = 0; i < Crates; ++i) { if (i != Which && FVector::Dist2D(Crate[i].At, Crate[Which].At) < 0.5 && Crate[i].At.Z > Crate[Which].At.Z + 0.5) { return true; } }
		return false;
	}
}

namespace A9Cargo
{
	bool Hits(double X, double Y, double Grow)
	{
		for (int32 i = 0; i < Crates; ++i)
		{
			if (i == Carried || Crate[i].At.Z > 0.6) { continue; }
			const FVector V = FRotator(0.0, Crate[i].Yaw, 0.0).UnrotateVector(FVector(X, Y, 0.0) - FVector(Crate[i].At.X, Crate[i].At.Y, 0.0));
			if (FMath::Abs(V.X) < HalfX + Grow && FMath::Abs(V.Y) < HalfY + Grow) { return true; }
		}
		return false;
	}
	bool Blocked(const FVector& At)
	{
		if (Carried < 0) { return false; }
		for (int32 i = 0; i < Crates; ++i)
		{
			if (i == Carried) { continue; }
			const double Gap = FVector::Dist2D(Crate[i].At, At);
			if (Gap < 1.12 && Crate[Carried].At.Z < Crate[i].At.Z + CrateHigh - 0.01 && Crate[Carried].At.Z > Crate[i].At.Z - CrateHigh && Gap < FVector::Dist2D(Crate[i].At, Crate[Carried].At)) { return true; }
		}
		return false;
	}
	int32 Held() { return Carried; }
	FVector Offset() { return CarryOff; }
	bool Ready() { return bForkReady; }
	int32 Under(double X, double Y, double HookZ)
	{
		for (int32 i = 0; i < Crates; ++i) { if (i != Carried && !Crate[i].bOpen && !Topped(i) && FVector2D::Distance(FVector2D(X, Y), FVector2D(Crate[i].At)) < 0.22 && FMath::Abs(HookZ - Crate[i].At.Z - CrateHigh) < 0.05) { return i; } }
		return -1;
	}
	void Hang(int32 Which, const FVector& Lid, bool& bGrounded)
	{
		FCrate& C = Crate[Which];
		bSlung = true; Slung = Which;
		C.At.X = Lid.X; C.At.Y = Lid.Y;
		const double Low = ::Under(Which, FVector(Lid.X, Lid.Y, Lid.Z - CrateHigh + 0.02), 0.16);
		bGrounded = Lid.Z - CrateHigh <= Low + 0.002;
		C.At.Z = FMath::Max(Lid.Z - CrateHigh, Low);
	}
	double LidOf(int32 Which) { return Crate[Which].At.Z + CrateHigh; }
	void LetGo(int32 Which) { if (Slung == Which) { Slung = -1; bSlung = false; } }
	bool IsOpen(int32 Which) { return Which >= 0 && Which < Crates && Crate[Which].bOpen; }
}

void AA9ExpeditionController::BuildCargo(USceneComponent* Base, UStaticMeshComponent* Lifter)
{
	const FString Dir(TEXT("/Game/Aether9/EarthSide/Meshes/"));
	CargoPart.Reset(); Carried = -1; Slung = -1; bSlung = false; ForkUp = 0.f; bForkReady = false;
	for (int32 i = 0; i < Crates; ++i)
	{
		Crate[i] = CrateHome[i];
		for (const TCHAR* Name : { TEXT("SM_HV_MkPalet"), TEXT("SM_HV_MkSandik"), TEXT("SM_HV_MkKapak"), TEXT("SM_HV_MkMandal"), TEXT("SM_HV_MkMandal"), Crate[i].Inside })
		{
			UStaticMeshComponent* C = AddMesh(Dir + Name, Base, FTransform::Identity, false);
			if (!C) { UE_LOG(LogA9Cargo, Error, TEXT("[A9] EKSIK MODEL: %s"), Name); }
			else { C->SetCullDistance(9000.f); C->SetCustomPrimitiveDataFloat(0, 0.8f); C->SetCustomPrimitiveDataFloat(1, 0.f); }
			CargoPart.Add(C);
		}
	}
	ForkPart = Lifter ? AddMesh(Dir + TEXT("SM_HV_MkCatal"), Lifter, FTransform::Identity, false) : nullptr;
	if (!ForkPart) { UE_LOG(LogA9Cargo, Error, TEXT("[A9] EKSIK MODEL: SM_HV_MkCatal")); }
}

/** Mandallar sırayla atar, kapak yayının gücüyle kalkar ve durur. Yüksekliği taşınan yük verir. */
void AA9ExpeditionController::TickCargo(float Dt)
{
	if (CargoPart.Num() != Crates * PartsEach) { return; }
	for (int32 i = 0; i < Crates; ++i)
	{
		FCrate& C = Crate[i];
		const float WasL = C.Latch;
		C.Latch = FMath::FInterpConstantTo(C.Latch, C.bOpen ? 2.f : (C.Lid < 0.02f ? 0.f : C.Latch), Dt, 4.5f);
		for (const float At : { 0.15f, 1.15f }) { if ((WasL < At) != (C.Latch < At)) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_%d"), At < 1.f ? 1 : 3), 0.35f, 1.7f); A9Gamepad::Kick(this, 0.25f, 0.05f, false); } }
		const float WasO = C.Lid;
		C.Lid = FMath::FInterpTo(C.Lid, C.bOpen && C.Latch > 1.9f ? 1.f : 0.f, Dt, C.bOpen ? 3.2f : 5.5f);
		if (C.Lid < 0.004f) { C.Lid = 0.f; }
		if (WasO > 0.f && C.Lid == 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_KapakSon"), 0.4f, 1.5f); }
		if (WasO < 0.02f && C.Lid >= 0.02f && C.bOpen) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Gicirti"), 0.35f, 1.3f); }
		if (i == 0 && C.Lid > 0.85f && !bCrateSaid && NearCrate() == 0) { bCrateSaid = true; IndoorSay(TEXT("SW_LA_Tom_1"), TEXT("THOMAS"), TEXT("All that wood. One cup."), false); }
		if (FMath::IsNearlyEqual(WasL, C.Latch) && FMath::IsNearlyEqual(WasO, C.Lid) && i != Carried && i != Slung && CargoPart[i * PartsEach] && !CargoPart[i * PartsEach]->GetRelativeLocation().IsNearlyZero()) { continue; }
		auto Set = [&](int32 P, const FVector& Local, const FQuat& Turn)
		{
			if (UStaticMeshComponent* M = CargoPart[i * PartsEach + P]) { M->SetRelativeLocationAndRotation(CargoUe(C.At + Spun(Local, C.Yaw)), FQuat(FVector::UpVector, FMath::DegreesToRadians(-C.Yaw)) * Turn); }
		};
		const FQuat None = FQuat::Identity;
		Set(0, FVector::ZeroVector, None);
		Set(1, FVector(0.0, 0.0, PalletUp), None);
		// Kapağın menteşesi arkada (+Y); model +Y yerine Unreal'da -Y'ye bakar: öne eksi, arkaya artı döner.
		Set(2, FVector(0.0, 0.45, PalletUp + BoxUp), FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-104.0 * C.Lid)));
		for (int32 k = 0; k < 2; ++k)
		{
			const float L = FMath::Clamp(C.Latch - k, 0.f, 1.f);
			Set(3 + k, FVector(k ? 0.33 : -0.33, -0.452, PalletUp + BoxUp + 0.025 - 0.03 * L), FQuat(FVector::ForwardVector, FMath::DegreesToRadians(38.0 * L)));
		}
		Set(5, FVector(0.02, 0.03, PalletUp + 0.27), FQuat(FVector::UpVector, 0.7));
		if (UStaticMeshComponent* M = CargoPart[i * PartsEach + 5]) { M->SetVisibility(C.Lid > 0.f); }
	}
	if (ForkPart) { ForkPart->SetRelativeLocation(FVector(0.0, 0.0, ForkUp * 100.0)); }
	if (ForkHum && !bDriving) { ForkHum->SetVolumeMultiplier(0.001f); }
}

void AA9ExpeditionController::WorkFork(const A9Cargo::FForkIn& In, float Dt)
{
	const float Was = ForkUp;
	const float Rate = In.Lift > 0.f ? (Carried >= 0 ? 0.24f : 0.42f) : 0.36f;      // yüklü pompa yavaşlar
	double Floor = In.At.Z;
	float Low = 0.f;
	if (Carried >= 0)
	{
		FCrate& C = Crate[Carried];
		const FVector At = In.At + Spun(CarryOff, In.Yaw);
		C.At.X = At.X; C.At.Y = At.Y; C.Yaw = In.Yaw + CarryYaw;
		Low = static_cast<float>(Under(Carried, C.At, Floor) - Floor + PalletUp - 0.024 - ForkLift);
	}
	ForkUp = FMath::Clamp(ForkUp + In.Lift * Rate * Dt, 0.f, ForkTop);
	bForkReady = false;
	if (Carried >= 0)
	{
		FCrate& C = Crate[Carried];
		if (In.Lift < 0.f && ForkUp <= Low)
		{
			C.At.Z = Under(Carried, C.At, Floor);
			UE_LOG(LogA9Cargo, Display, TEXT("[A9] YUK birakildi %d: %.2f %.2f %.2f"), Carried, C.At.X, C.At.Y, C.At.Z);
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Carpma"), 0.28f, 0.7f);
			A9Gamepad::Kick(this, 0.45f, 0.12f);
			Carried = -1;
		}
		else { C.At.Z = Floor + ForkUp - PalletUp + 0.024 + ForkLift; }
	}
	else
	{
		for (int32 i = 0; i < Crates; ++i)
		{
			if (i == Slung) { continue; }
			const FCrate& C = Crate[i];
			const FVector L = FRotator(0.0, In.Yaw, 0.0).UnrotateVector(C.At - In.At);
			const double Skew = FMath::Abs(FMath::Abs(FMath::FindDeltaAngleDegrees(In.Yaw, C.Yaw)) - 90.0);      // çatal paletin uzun kenarından girer
			const double Lip = C.At.Z - Floor + PalletUp - 0.024 - ForkLift;                                        // çatal tahtaya bu yükseklikte değer
			if (L.X < 0.80 || L.X > 1.16 || FMath::Abs(L.Y) > 0.17 || Skew > 13.0 || Topped(i) || ForkUp > Lip + 0.05) { continue; }
			bForkReady = Was < Lip;
			if (In.Lift > 0.f && Was < Lip && ForkUp >= Lip)
			{
				Carried = i; CarryOff = FVector(L.X, L.Y, 0.0); CarryYaw = C.Yaw - In.Yaw; bForkReady = false;
				Crate[i].bOpen = false;
				PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Takirti"), 0.30f, 0.8f);
				A9Gamepad::Kick(this, 0.4f, 0.15f);
				UE_LOG(LogA9Cargo, Display, TEXT("[A9] YUK alindi %d: %.2f %.2f, sapma %.1f"), i, L.X, L.Y, Skew);
			}
			break;
		}
	}
	const bool bMoves = !FMath::IsNearlyEqual(Was, ForkUp);
	if (!ForkHum) { ForkHum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_BH_Asansor")); }
	if (ForkHum) { ForkHum->SetVolumeMultiplier(FMath::Max(0.001f, FMath::FInterpTo(ForkHum->VolumeMultiplier, bMoves ? 0.30f : 0.f, Dt, 9.f))); ForkHum->SetPitchMultiplier(In.Lift > 0.f ? (Carried >= 0 ? 1.25f : 1.45f) : 1.0f); }
	if (bMoves) { A9Gamepad::SetHum(this, 0.12f); }
}

int32 AA9ExpeditionController::NearCrate() const
{
	if (!bWalk || bDriving || !CargoPart.Num()) { return -1; }
	const FVector At = InTunnelFrame(WalkAt);
	int32 Best = -1;
	double Gap = 1.45;
	for (int32 i = 0; i < Crates; ++i)
	{
		if (i == Carried || i == Slung || Topped(i) || Crate[i].At.Z > 0.6) { continue; }
		if (const double D = FVector::Dist2D(At, Crate[i].At); D < Gap) { Gap = D; Best = i; }
	}
	return Best;
}

void AA9ExpeditionController::UseCrate()
{
	const int32 N = NearCrate();
	if (N < 0) { return; }
	Crate[N].bOpen = !Crate[N].bOpen;
	UE_LOG(LogA9Cargo, Display, TEXT("[A9] SANDIK %d %s"), N, Crate[N].bOpen ? TEXT("aciliyor") : TEXT("kapaniyor"));
}

FString AA9ExpeditionController::CargoText() const
{
	FString T = FString::Printf(TEXT("CATAL %.2f m, yuk %d, hazir %d"), ForkUp, Carried, bForkReady ? 1 : 0);
	for (const FCrate& C : Crate) { T += FString::Printf(TEXT(" | %.2f %.2f %.2f kapak %.2f"), C.At.X, C.At.Y, C.At.Z, C.Lid); }
	return T;
}
