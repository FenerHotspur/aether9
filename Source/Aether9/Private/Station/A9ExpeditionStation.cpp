// A9ExpeditionStation.cpp
// Seferin istasyon aşaması: tırmanış, yanaşma, kenetlenme, içeri geçiş, ayrılma. Denetleyicinin kendi yöntemleridir.
//
// Neden yakıt gerekir: üçüncü kademe yalnız bir kez daha ateşlenebilir ve o yanma Ay içindir. İstasyona geminin kendi motoru tırmanır;
// harcanan kütle Hohmann aktarmasından ve yığının gerçek kütlesinden hesaplanır.

#include "Expedition/A9ExpeditionController.h"

#include "Living/A9LivingMoon.h"
#include "Core/Aether9CVars.h"

#include "Gamepad/A9Gamepad.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9MissionProgram.h"
#include "Player/AstronautPawn.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Station/A9OrbitalStation.h"
#include "Station/A9StationSim.h"
#include "Semiotic/A9Semiotic.h"

namespace
{
	const FColor StAmber = A9Semiotic::Color(EA9State::Caution);
	constexpr double NoseM = 48.3;          // yığının dönme noktasından geminin burnuna
	constexpr float FullTank = static_cast<float>(FA9TrajectorySimulation::CruisePropKg);
	/** Ay yörüngesine giriş ve eve dönüş için gereken en az yakıt (seferin kendi değerleri). */
	constexpr float NeedKg = 17200.f;
}

void AA9ExpeditionController::BeginStation(bool bFresh)
{
	if (bFresh || Sim.Stage != 2)
	{
		Sim.ShipProp = Rec().ShipTank > 0.f ? Rec().ShipTank : FullTank;
		Sim.PlaceInParkingOrbit();
		BuildRocket();
		for (int32 i = 0; i < 2; ++i) { RocketParts[i]->SetVisibility(false); }
		RocketParts[5]->SetVisibility(false);
	}
	Sim.Throttle = 0.0;
	AttError = FVector2D::ZeroVector;
	Checkpoint(EA9ExPhase::Station);        // yarıda kesilirse tırmanıştan önceye dönülür
	const double Dv = A9Station::TransferDv(Sim.EarthAltitude(), A9Station::OrbitM);
	ClimbKg = A9Station::BurnKg(Sim.Mass, Dv, FA9TrajectorySimulation::CruiseIsp);
	ShipTank = static_cast<float>(FMath::Max(0.0, Sim.ShipProp - ClimbKg));
	bAssist = false;
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Istasyona tırmanış: %.1f m/s, yığın %.0f kg, harcanan %.0f kg, gemide kalan %.0f kg"), Dv, Sim.Mass, ClimbKg, ShipTank);
	Meridian = GetWorld()->SpawnActor<AA9OrbitalStation>();
	if (Meridian) { Meridian->Refresh(); Meridian->SetActorHiddenInGame(true); A9MoonMaps::Hold(false); }
	Say(TEXT("IS_Go"));
	AutoShot(8.f);
}

void AA9ExpeditionController::EndStation()
{
	if (Meridian) { Meridian->Destroy(); Meridian = nullptr; }
}

void AA9ExpeditionController::PoseStation()
{
	if (!Meridian || !Pilot.IsValid()) { return; }
	const bool bIn = !bCinematic && !Meridian->IsInside();
	const FVector X = bIn ? FRotator(-3.0, CraftHome.Rotator().Yaw, 0.0).Vector() : FVector::ForwardVector;
	const FVector Y = FVector::CrossProduct(FVector::UpVector, X).GetSafeNormal(), Z = FVector::CrossProduct(X, Y);
	const FVector Port = bIn ? Pilot->GetViewCamera()->GetComponentLocation() + X * 190.0 : Stack->GetComponentLocation() + X * NoseM * 100.0;
	FVector At = Port + X * (Dock.Range() * 100.0 + AA9OrbitalStation::PortX) - (Y * Dock.Y + Z * Dock.Z) * 100.0;
	FQuat Turn = FRotationMatrix::MakeFromXZ(-X, Z).ToQuat();
	if (bIn && Step == 1) { TurnTarget(Port - X * 190.0, X, Z, At, Turn); }
	Meridian->SetActorLocationAndRotation(At, Turn);
	Meridian->SetSun(SunL);
}

void AA9ExpeditionController::TickStation(float Dt, FLines& Out)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!Meridian) { SetPhase(EA9ExPhase::EarthOrbit); return; }
	StepTime += Dt;
	auto Next = [this]() { ++Step; StepTime = 0.f; };
	switch (Step)
	{
	case 0:   // tırmanış: iki yanma ve yarım tur; zaman hızlandırılır
	{
		Warp = 420.0;
		Advance(Dt * Warp);
		Out.L1 = TEXT("CLIMB TO MERIDIAN STATION");
		Out.L2 = FString::Printf(TEXT("SHIP ENGINE USED %.0f KG   TANK %.0f%%"), ClimbKg, ShipTank / FullTank * 100.f);
		Out.L3 = TEXT("185 KM TO 400 KM");
		if (StepTime < 7.f) { return; }
		Sim.Mass -= ClimbKg;
		Sim.ShipProp = ShipTank;
		Sim.RaiseOrbit(A9Station::OrbitM);
		A9Station::Arrive(AA9OrbitalStation::Rec());
		A9LunarMemory::Save();
		Meridian->Refresh();
		Meridian->SetActorHiddenInGame(false);
		Dock = FA9DockingSimulation();
		Dock.VX = 1.4;
		ResetSteer();
		SaidFastAt = -100.0; bSaidRange = false;
		Fade(1.f, 0.f, 1.2f);
		Say(TEXT("IS_Range"));
		if (!Aether9CVars::IsSimpleMode()) { AutoShot(9.f); }
		Next();
		return;
	}
	case 1:   // yanaşma
	{
		if (PC && (PC->WasInputKeyJustPressed(EKeys::P) || PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Right))) { bAssist = !bAssist; }
		if (!SteerDock(Dt, Out, TEXT("MERIDIAN STATION")))
		{
		double F = 0.0, R = 0.0, U = 0.0;
		const bool bAuto = Auto() || bAssist;
		Warp = bAuto && bHurry ? 5.0 : 1.0;
		if (!bAuto && Pilot.IsValid()) { const double K = A9Gamepad::TranslationScale(); F = (Pilot->GetThrottleIncreaseInput() - Pilot->GetThrottleDecreaseInput()) * K; R = Stick().X * K; U = Stick().Y * K; }
		for (double Left = Dt * Warp; Left > 0.0; Left -= 0.05) { if (bAuto) { Dock.AutoInput(F, R, U); } Dock.Advance(FMath::Min(Left, 0.05), F, R, U); }
		if (FMath::Abs(F) + FMath::Abs(R) + FMath::Abs(U) > 0.25) { ThrustShake = FMath::Max(ThrustShake, 0.16f); }
		const double Range = Dock.Range(), V = Dock.VX, Off = FMath::Sqrt(Dock.Y * Dock.Y + Dock.Z * Dock.Z);
		Out.L1 = bAssist ? TEXT("MERIDIAN   PORT 1   AUTOPILOT") : TEXT("MERIDIAN   PORT 1");
		Out.L2 = FString::Printf(TEXT("RANGE %.*f M   CLOSING %.2f M/S"), Range < 10.0 ? 1 : 0, Range, V);
		const double Limit = Range > 60.0 ? 7.0 : FMath::Max(0.40, Range / 16.0);
		if (V > Limit) { Out.Color = StAmber; Out.L3 = TEXT("TOO FAST   CTRL: SLOW DOWN"); if (Clock - SaidFastAt > 9.0) { SaidFastAt = Clock; Say(TEXT("EX_Fast")); } }
		else if (Off > 0.4) { Out.L3 = FString::Printf(TEXT("OFF CENTER %.1f M%s"), Off, bAuto ? TEXT("") : TEXT("   P: AUTOPILOT")); }
		else { Out.L3 = V < 0.1 ? TEXT("SHIFT: MOVE CLOSER") : TEXT("CENTERED   HOLD THIS SPEED"); }
		if (Off > FMath::Max(0.4, Range * 0.01)) { Out.Arrow = FMath::Abs(Dock.Y) > FMath::Abs(Dock.Z) ? (Dock.Y > 0.0 ? TEXT("< < <") : TEXT("> > >")) : (Dock.Z > 0.0 ? TEXT("v") : TEXT("^")); }
		}
		Advance(Dt * Warp);
		const double Range = Dock.Range(), V = Dock.VX;
		if (!bSaidRange && Range < 60.0 && !Aether9CVars::IsSimpleMode()) { bSaidRange = true; AutoShot(9.f); }
		if (Dock.bCollision) { Fail(TEXT("HIT THE STATION"), TEXT("STAY UNDER 0.45 M/S AT CONTACT")); return; }
		if (Dock.PropKg <= 0.0 && !Dock.bDocked && Range > 5.0 && V < 0.1) { Fail(TEXT("THRUSTER FUEL GONE"), TEXT("USE SHORT BURSTS")); return; }
		if (!Dock.bDocked) { return; }
		Rec().DockingSpeed = static_cast<float>(Dock.ContactSpeed);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Istasyona kenetlendi: %.2f m/s, sapma %.2f m"), Dock.ContactSpeed, Dock.ContactOffset);
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 1.f);
		A9Gamepad::Kick(this, FMath::Clamp(0.35f + static_cast<float>(Dock.ContactSpeed), 0.f, 1.f), 0.3f);
		if (Pilot.IsValid()) { Pilot->PlayImpactShake(0.8f); }
		Say(TEXT("IS_Docked"));
		Next();
		return;
	}
	case 2:   // kenetli: kapı
		Warp = 1.0;
		Advance(Dt);
		Dock.X = Dock.Y = Dock.Z = 0.0;
		Out.L1 = TEXT("DOCKED AT MERIDIAN");
		Out.L2 = FString::Printf(TEXT("SHIP TANK %.0f KG   %.0f%%"), ShipTank, ShipTank / FullTank * 100.f);
		Out.L3 = StepTime > 2.f ? TEXT("ENTER: GO THROUGH THE HATCH") : TEXT("LATCHES CLOSED");
		if (StepTime > 2.f && (ProceedPressed() || (TestPilot() && StepTime > 3.f)))
		{
			bShotAuto = false;
			bCinematic = false;
			Fade(1.f, 0.f, 1.2f);
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.5f, 0.8f);
			PoseStation();
			Meridian->Enter(&ShipTank, FullTank, SunL);
			Next();
		}
		return;
	case 3:   // içeride
		Warp = 1.0;
		Advance(Dt);
		if (!Meridian->WantsShip()) { return; }
		Meridian->Leave();
		Sim.Mass += ShipTank - Sim.ShipProp;
		Sim.ShipProp = ShipTank;
		SetCinematicView(false);
		Fade(1.f, 0.f, 1.2f);
		Next();
		return;
	case 4:   // gemide: ayrılmaya hazır
		Warp = 1.0;
		Advance(Dt);
		Out.L1 = TEXT("BACK ABOARD   HATCH CLOSED");
		Out.L2 = FString::Printf(TEXT("SHIP TANK %.0f KG   %.0f%%"), ShipTank, ShipTank / FullTank * 100.f);
		Out.L3 = TEXT("ENTER: UNDOCK");
		if (ShipTank < NeedKg) { Out.Color = StAmber; Out.L1 = TEXT("NOT ENOUGH FUEL FOR THE MOON"); Out.L3 = TEXT("ENTER: UNDOCK   E: GO BACK INSIDE"); }
		if (ShipTank < NeedKg && PC && (PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Right))) { Step = 2; StepTime = 2.5f; bProceed = true; return; }
		if (StepTime > 1.5f && (ProceedPressed() || (TestPilot() && StepTime > 3.f)))
		{
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.8f, 0.9f);
			if (Pilot.IsValid()) { Pilot->PlayImpactShake(0.5f); }
			Say(TEXT("IS_Undock"));
			AutoShot(12.f);
			Next();
		}
		return;
	default:   // uzaklaşma
	{
		Warp = 1.0;
		Advance(Dt);
		const double Speed = FMath::Min(0.25 + StepTime * 0.30, 4.0);
		Dock.X -= Speed * Dt;
		Out.L1 = TEXT("LEAVING MERIDIAN");
		Out.L2 = FString::Printf(TEXT("RANGE %.0f M   OPENING %.2f M/S"), Dock.Range(), Speed);
		Out.L3 = FString::Printf(TEXT("SHIP TANK %.0f%%"), ShipTank / FullTank * 100.f);
		if (Dock.Range() < 45.0) { return; }
		// Ay üssüne giden kasalar üssün kaydına geçer: bir sonraki kargo aracıyla iner.
		FA9LunarMemoryRecord& M = A9LunarMemory::Get();
		if (M.Station.ShipLoad > 0) { M.Base.Freight += M.Station.ShipLoad; A9Station::Note(M.Station, FString::Printf(TEXT("%d crates on their way to the Moon base"), M.Station.ShipLoad)); M.Station.ShipLoad = 0; }
		A9LunarMemory::Save();
		Rec().ShipTank = ShipTank;
		Rec().bStation = true;
		SetPhase(EA9ExPhase::EarthOrbit);
		return;
	}
	}
}
