// A9ExpeditionHoist.cpp : sandık sahasının üstündeki portal ve zincirli vinç (sahibin 26 Aralık paftası 22; Tools/a9_mk_kit.py Vin).
// El zinciri çekildikçe kanca yavaşça kalkar (zincir oranı 1:30); bırakınca fren tutar. Kanca sandığın kapağındaki halkaya değince takılır, yük yere oturup zincir boşalınca çıkar.
// Yük omuzla itilir: araba rayda yürür, yük sarkaç gibi sallanır.

#include "Expedition/A9ExpeditionCargo.h"

#include "Components/StaticMeshComponent.h"
#include "Expedition/A9ExpeditionController.h"
#include "Gamepad/A9Gamepad.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Hoist, Log, All);

namespace
{
	const FVector GateAt(119.9, 134.9, 0.16);                                   // portalın ortası; ray X boyunca
	constexpr double RailUp = 2.95, RailHalf = 1.50, BodyLow = 0.51, HookDrop = 0.274, HookMin = 0.60, HookMax = 2.80;      // m; HookDrop: bağdan kancanın ağzına
	constexpr double PullSpeed = 0.055;                                         // kancanın hızı, m/s: el zinciri saniyede yaklaşık 1,6 m akar
	constexpr int32 LinkN = 11;
	struct FHoist { double X = -0.97, V = 0.0, Drop = 1.0, Swing = 0.0, SwingV = 0.0, Chain = 0.0; int32 Load = -1; bool bUp = false; float Held = 0.f; } Ho;
	FVector HoistUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	/** Kancanın ağzı, dünya (tünel) ekseninde. */
	FVector HookAt() { const double L = Ho.Drop + HookDrop; return GateAt + FVector(Ho.X + 0.074 + L * FMath::Sin(Ho.Swing), 0.0, RailUp - L * FMath::Cos(Ho.Swing)); }
}

bool A9Hoist::Hits(double X, double Y, double Grow)
{
	for (const double G : { -1.98, 1.98 }) { for (const double H : { -0.80, 0.80 }) { if (FMath::Abs(X - GateAt.X - G) < 0.09 + Grow && FMath::Abs(Y - GateAt.Y - H * 0.93) < 0.14 + Grow) { return true; } } }
	return false;
}

void AA9ExpeditionController::BuildHoist(USceneComponent* Base)
{
	HoistPart.Reset(); Ho = FHoist();
	auto Set = [this, Base](const TCHAR* Name, const FVector& At, bool bShadow)
	{
		UStaticMeshComponent* C = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_HV_Mk")) + Name, Base, FTransform(FRotator::ZeroRotator, HoistUe(At)), bShadow);
		if (!C) { UE_LOG(LogA9Hoist, Error, TEXT("[A9] EKSIK MODEL: SM_HV_Mk%s"), Name); }
		else { C->SetCullDistance(9000.f); C->SetCustomPrimitiveDataFloat(0, 0.8f); }
		HoistPart.Add(C);
	};
	Set(TEXT("Portal"), GateAt, true);
	Set(TEXT("Vinc"), GateAt, true);
	Set(TEXT("ElZincir"), GateAt, false);
	Set(TEXT("Kanca"), GateAt, false);
	for (int32 i = 0; i < LinkN; ++i) { Set(TEXT("Zincir"), GateAt, false); }
}

bool AA9ExpeditionController::NearHoist() const
{
	if (!bWalk || bDriving || !HoistPart.Num()) { return false; }
	const FVector At = InTunnelFrame(WalkAt);
	return FMath::Abs(At.X - GateAt.X - Ho.X) < 0.75 && At.Y - GateAt.Y > 0.25 && At.Y - GateAt.Y < 1.35;      // el zinciri portalın kuzey yanında
}

const TCHAR* AA9ExpeditionController::HoistHint() const { return Ho.bUp ? TEXT("Hold: pull the chain, hook up") : TEXT("Hold: pull the chain, hook down"); }

void AA9ExpeditionController::TickHoist(float Dt, bool bPull)
{
	if (!HoistPart.Num() || Dt <= 0.f) { return; }
	const FVector Me = InTunnelFrame(WalkAt);
	if (FVector::Dist2D(Me, GateAt) > 95.0) { return; }
	if (HoistTest > 0.f) { HoistTest -= Dt; bPull = true; }

	// Basılı tut: çeker. Kısa dokunuş: öbür zincire geçer (yön değişir).
	if (bPull) { Ho.Held += Dt; }
	else { if (Ho.Held > 0.f && Ho.Held < 0.22f) { Ho.bUp = !Ho.bUp; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.16f, 1.8f); } Ho.Held = 0.f; }
	const double Was = Ho.Drop;
	if (bPull && Ho.Held > 0.22f)
	{
		const double Rate = PullSpeed * (Ho.Load >= 0 && Ho.bUp ? 0.72 : 1.0) * (0.72 + 0.28 * FMath::Sin(Clock * 6.6));      // iki elle, bir o bir bu
		Ho.Drop = FMath::Clamp(Ho.Drop + (Ho.bUp ? -Rate : Rate) * Dt, HookMin, HookMax);
		const double Tooth = 0.0085;
		if (FMath::FloorToInt(Was / Tooth) != FMath::FloorToInt(Ho.Drop / Tooth)) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_%d"), FMath::RandRange(1, 3)), 0.09f, FMath::FRandRange(1.9f, 2.3f)); A9Gamepad::Kick(this, Ho.Load >= 0 ? 0.16f : 0.09f, 0.03f, false); }
		if (Ho.Drop <= HookMin && Ho.bUp) { Ho.bUp = false; }
		if (Ho.Drop >= HookMax && !Ho.bUp) { Ho.bUp = true; }
	}
	Ho.Chain = FMath::Fmod(Ho.Chain + (Ho.Drop - Was) * 30.0, 0.06);

	// Omuzla itme: yük ya da kanca bel hizasındaysa yürüyen onu iter.
	const double L = Ho.Drop + HookDrop + (Ho.Load >= 0 ? 0.5 : 0.0);
	double Shove = 0.0;
	if (bWalk && !bDriving)
	{
		const FVector P = HookAt(), D = P - Me;
		const double Reach = Ho.Load >= 0 ? 0.98 : 0.42, High = P.Z - GateAt.Z - (Ho.Load >= 0 ? 0.9 : 0.0);
		if (High < 1.7 && FMath::Abs(D.Y) < (Ho.Load >= 0 ? 0.80 : 0.35) && FMath::Abs(D.X) < Reach) { Shove = FMath::Sign(D.X) * (Reach - FMath::Abs(D.X)) * (Ho.Load >= 0 ? 9.0 : 16.0); }
	}
	// Sarkaç ve sürtünmeli araba: yük rayı ancak yeterince eğilince sürükler.
	const bool bDown = Ho.Load >= 0 && bHoistDown;
	Ho.SwingV += (-9.81 / L * FMath::Sin(Ho.Swing) - 0.22 * Ho.SwingV + (bDown ? 0.0 : Shove / L)) * Dt;
	if (bDown) { Ho.SwingV = 0.0; Ho.Swing = FMath::FInterpTo(Ho.Swing, 0.0, Dt, 6.0); }
	Ho.Swing = FMath::Clamp(Ho.Swing + Ho.SwingV * Dt, -0.5, 0.5);
	const double Drive = FMath::Max(FMath::Abs(FMath::Sin(Ho.Swing)) - 0.035, 0.0) * FMath::Sign(Ho.Swing) * 7.0;
	Ho.V = (Ho.V + Drive * Dt) * FMath::Exp(-1.5 * Dt);
	const double To = Ho.X + Ho.V * Dt;
	if (FMath::Abs(To) > RailHalf) { if (FMath::Abs(Ho.V) > 0.15) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.45f, 0.8f); } Ho.V *= -0.3; } else { Ho.X = To; }

	// Takma ve bırakma: tuşsuz.
	if (Ho.Load < 0 && !Ho.bUp && Ho.Drop != Was)
	{
		const FVector H = HookAt();
		if (const int32 N = A9Cargo::Under(H.X, H.Y, H.Z); N >= 0)
		{
			Ho.Load = N; Ho.bUp = true; bHoistDown = true; Ho.Held = 0.f;
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_3"), 0.5f, 0.9f); A9Gamepad::Kick(this, 0.4f, 0.08f);
			UE_LOG(LogA9Hoist, Display, TEXT("[A9] VINC takildi: sandik %d"), N);
		}
	}
	if (Ho.Load >= 0)
	{
		bool bGround = false;
		const bool bWas = bHoistDown;
		A9Cargo::Hang(Ho.Load, HookAt(), bGround);
		bHoistDown = bGround;
		if (bGround && !bWas) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Carpma"), 0.22f, 0.7f); A9Gamepad::Kick(this, 0.4f, 0.1f); }
		if (bGround && !Ho.bUp && HookAt().Z < A9Cargo::LidOf(Ho.Load) - 0.06)
		{
			UE_LOG(LogA9Hoist, Display, TEXT("[A9] VINC birakti: sandik %d, x %.2f"), Ho.Load, HookAt().X);
			A9Cargo::LetGo(Ho.Load); Ho.Load = -1; Ho.bUp = true; Ho.Held = 0.f;
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.4f, 1.1f);
		}
	}

	// Görünen parçalar. Kendi eksenleri: X ray, Z yukarı; salınım Y ekseninde.
	auto Put = [&](int32 i, const FVector& P, const FQuat& Q) { if (HoistPart.IsValidIndex(i) && HoistPart[i]) { HoistPart[i]->SetRelativeLocationAndRotation(HoistUe(P), Q); } };
	const FVector Car = GateAt + FVector(Ho.X, 0.0, RailUp);
	Put(1, Car, FQuat::Identity);
	Put(2, Car + FVector(0.0, 0.085, -0.36 - (bPull ? 0.012 * FMath::Sin(Clock * 6.6) : 0.0)), FQuat(FVector::ForwardVector, 0.02 * FMath::Sin(Clock * 1.7) * (bPull ? 2.5 : 0.4)));
	const FVector Pin = Car + FVector(0.074, 0.0, 0.0), Dir(FMath::Sin(Ho.Swing), 0.0, -FMath::Cos(Ho.Swing));
	const FQuat Q(FVector::RightVector, -Ho.Swing);                             // +Z'nin aşağısı +X'e gider
	Put(3, Pin + Dir * Ho.Drop, Q);
	for (int32 i = 0; i < LinkN; ++i)
	{
		const double From = Ho.Drop - 0.24 * (i + 1);                             // parça kancadan yukarı dizilir
		Put(4 + i, Pin + Dir * From, Q);
		if (HoistPart[4 + i]) { HoistPart[4 + i]->SetVisibility(From > BodyLow - 0.23); }
	}
}

FString AA9ExpeditionController::HoistText() const
{
	const FVector H = HookAt();
	return FString::Printf(TEXT("VINC araba %.2f, kanca %.2f %.2f %.2f, boy %.2f, yuk %d, yon %s, salinim %.3f, yakin %d"), Ho.X, H.X, H.Y, H.Z, Ho.Drop, Ho.Load, Ho.bUp ? TEXT("yukari") : TEXT("asagi"), Ho.Swing, NearHoist() ? 1 : 0);
}
