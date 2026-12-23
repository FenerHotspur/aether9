// A9ExpeditionHorizon.cpp
// DARK HORIZON'un yörünge bölümleri: Dünya'nın Ay'ın arkasında batması, sessizlik, röle uydusunun bırakılması ve eve dönüşte Dünya'nın doğuşu.
// Denetleyicinin kendi yöntemleridir; işaret gücü benzetimin gerçek konumlarından hesaplanır (A9FarSide::EarthSignal).

#include "Expedition/A9ExpeditionController.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Horizon/A9FarSide.h"
#include "Horizon/A9HorizonSite.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9MissionProgram.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Semiotic/A9Semiotic.h"

namespace
{
	const FColor HzAmber = A9Semiotic::Color(EA9State::Caution);
	constexpr double LossDeg = 109.8;       // 110 km'de Dünya'nın Ay kenarında kaybolduğu açı
	double EarthAngle(const FA9TrajectorySimulation& S) { const FA9Vec2 M = S.MoonPos(S.Time); return FMath::Atan2(-M.Y, -M.X); }
	/** Dünya yönünden yörünge boyunca geçilen açı, 0..360. */
	double Passed(const FA9TrajectorySimulation& S)
	{
		const FA9Vec2 R = S.P - S.MoonPos(S.Time);
		const double D = FMath::RadiansToDegrees(EarthAngle(S) - FMath::Atan2(R.Y, R.X));
		return D - 360.0 * FMath::FloorToDouble(D / 360.0);
	}
	double Signal(const FA9TrajectorySimulation& S)
	{
		const FA9Vec2 M = S.MoonPos(S.Time), R = S.P - M, E = (M * -1.0).Unit();
		return A9FarSide::EarthSignal(FVector(R.X, R.Y, 0.0) * 0.001, FVector(E.X, E.Y, 0.0));
	}
}

double AA9ExpeditionController::GetEarthSignal() const
{
	return Phase == EA9ExPhase::LunarOrbit || Phase == EA9ExPhase::OrbitInsertion || Phase == EA9ExPhase::Docking || Phase == EA9ExPhase::HomeBurn ? Signal(Sim) : 1.0;
}

void AA9ExpeditionController::BeginHorizonOrbit()
{
	Sim.PlaceInLunarOrbit(FA9TrajectorySimulation::LunarOrbitM, EarthAngle(Sim) - FMath::DegreesToRadians(bGoingHome ? 241.0 : 66.0));
	AttError = FVector2D::ZeroVector;
	if (bGoingHome) { return; }
	Rec().FarSide = FA9FarSideRecord();
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	UE_LOG(LogTemp, Display, TEXT("[A9] DARK HORIZON başladı: uçuş %d, işaret %.0f%%"), M.Horizon.Flown + 1, Signal(Sim) * 100.0);
}

void AA9ExpeditionController::TickHorizonOrbit(float Dt, FLines& Out)
{
	const double Q = Signal(Sim), A = Passed(Sim), Rate = 360.0 / FMath::Max(Sim.MoonOrbit().PeriodS, 1000.0);
	const FString Earth = FString::Printf(TEXT("EARTH SIGNAL %.0f%%"), Q * 100.0);
	StepTime += Dt;
	if (bGoingHome)
	{
		Warp = Q >= 1.0 ? 1.0 : 14.0;
		Advance(Dt * Warp);
		Out.L1 = TEXT("COMING AROUND THE MOON");
		Out.L2 = Q > 0.0 ? Earth : FString(TEXT("NO SIGNAL FROM EARTH"));
		if (Q < 1.0) { StepTime = 0.f; return; }
		if (Step == 0) { Step = 1; Say(TEXT("DH_Earthrise")); UE_LOG(LogTemp, Display, TEXT("[A9] Dünya yeniden göründü (%.1f derece)"), A); }
		Out.L3 = TEXT("EARTH IS BACK");
		if (StepTime > 9.f) { Phase = EA9ExPhase::HomeBurn; FinishSegment(); }
		return;
	}
	Out.L1 = TEXT("OPERATION DARK HORIZON");
	switch (Step)
	{
	case 0:   // Dünya batıyor
	{
		const double Left = FMath::Max(0.0, (LossDeg - A) / Rate);
		Warp = Left > 24.0 * 9.0 ? (bHurry ? 60.0 : 24.0) : 20.0;
		Advance(Dt * Warp);
		if (!bSaidRange && Left < 20.0 * 9.0) { bSaidRange = true; Say(TEXT("DH_Los")); }
		Out.L2 = Earth;
		Out.L3 = Q >= 1.0 ? FString::Printf(TEXT("EARTH SETS IN %d:%02d"), static_cast<int32>(Left) / 60, static_cast<int32>(Left) % 60) : FString(TEXT("EARTH IS SETTING"));
		if (Q < 1.0) { Out.Color = HzAmber; }
		if (Q > 0.0) { return; }
		Step = 1; StepTime = 0.f;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Bip"), 0.35f, 0.7f);
		UE_LOG(LogTemp, Display, TEXT("[A9] Dünya kayboldu: %.1f derece, %.0f s"), A, PhaseTime);
		return;
	}
	case 1:   // bilerek sessiz: ne söz ne ses
		Warp = 6.0;
		Advance(Dt * Warp);
		Out.L1 = TEXT("BEHIND THE MOON");
		Out.L2 = TEXT("NO SIGNAL FROM EARTH");
		Out.Color = HzAmber;
		if (StepTime < 11.f) { return; }
		Out.L3 = TEXT("ENTER: RELEASE THE RELAY SATELLITE");
		if (ProceedPressed() || (TestPilot() && StepTime > 14.f))
		{
			Step = 2; StepTime = 0.f;
			Relay = AddMesh(TEXT("/Game/Aether9/DarkHorizon/Meshes/SM_DH_Role"), Root, FTransform::Identity);
			if (Relay) { Relay->SetUsingAbsoluteLocation(true); Relay->SetUsingAbsoluteRotation(true); Relay->SetWorldLocation(Stage + Stack->GetUpVector() * 250.0 + FVector(0, 260, 0)); }
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.8f);
			AutoShot(12.f);
		}
		return;
	case 2:   // röle uzaklaşır; kendi motoruyla L2 çevresindeki yoluna gider
	{
		Warp = 1.0;
		Advance(Dt);
		const float Got = FMath::Clamp((StepTime - 8.f) / 5.f, 0.f, 1.f);
		Out.L1 = TEXT("RELAY RELEASED");
		Out.L2 = Got > 0.f ? FString::Printf(TEXT("RELAY SIGNAL %.0f%%"), Got * 100.f) : FString(TEXT("IT SEES THE MOON AND THE EARTH"));
		if (Got < 1.f) { return; }
		Step = 3; StepTime = 0.f;
		Rec().FarSide.bRelay = true;
		Say(TEXT("DH_Relay"));
		UE_LOG(LogTemp, Display, TEXT("[A9] Röle uydusu çalışıyor"));
		return;
	}
	default:
		Warp = A < 200.0 ? 6.0 : 0.5;
		Advance(Dt * Warp);
		Out.L2 = TEXT("RELAY SIGNAL 100%");
		if (StepTime < 5.f) { Out.L3 = TEXT("PREPARING THE LANDER"); return; }
		Out.L3 = TEXT("ENTER: UNDOCK AND DESCEND");
		if (ProceedPressed() || (TestPilot() && StepTime > 8.f))
		{
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.8f);
			HandOffToLanding();
		}
		return;
	}
}

void AA9ExpeditionController::PoseRelay(float Dt)
{
	if (!Relay) { return; }
	Relay->SetVisibility(bCinematic && Phase == EA9ExPhase::LunarOrbit);
	Relay->AddWorldOffset(FVector(18.0, 74.0, 16.0) * Dt);
	Relay->AddWorldRotation(FRotator(0.0, 2.6 * Dt, 0.8 * Dt));
}

double AA9ExpeditionController::HorizonRows(TArray<TPair<FString, FString>>& Rows) const
{
	const FA9FarSideRecord& R = Rec().FarSide;
	const int32 Points = A9FarSide::Score(R);
	FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	++M.Horizon.Flown;
	M.Horizon.BestScience = FMath::Max(M.Horizon.BestScience, A9FarSide::Science(R.Loaded));
	A9LunarMemory::Save();
	FString Names;
	int32 Kits = 0;
	for (int32 i = 0; i < A9FarSide::Cargo().Num(); ++i) { if (R.Loaded & (1 << i)) { Names += (Names.IsEmpty() ? TEXT("") : TEXT(", ")) + FString(A9FarSide::Cargo()[i].Name).ToLower(); } }
	for (int32 b = 0; b < 7; ++b) { Kits += (R.Kits >> b) & 1; }
	if (Names.Len()) { Names[0] = FChar::ToUpper(Names[0]); }
	Rows.Emplace(TEXT("The beat"), R.bSource ? TEXT("Found. Sunlight cracks a buried slab of melt rock") : TEXT("Source not found"));
	Rows.Emplace(TEXT("Brought home"), FString::Printf(TEXT("%.0f of %.0f kg, science %d"), A9FarSide::LoadKg(R.Loaded), A9FarSide::CapacityKg, A9FarSide::Science(R.Loaded)));
	Rows.Emplace(TEXT("In the boxes"), Names.IsEmpty() ? FString(TEXT("Nothing")) : Names);
	Rows.Emplace(TEXT("Sent by relay"), FString::Printf(TEXT("%.0f MB"), R.SentMb));
	Rows.Emplace(TEXT("Left working"), FString::Printf(TEXT("%d of 7 instruments, %d seismometers"), Kits, R.Seismos.Num()));
	Rows.Emplace(TEXT("Contact"), FString::Printf(TEXT("%.2f m/s, %.2f m off center"), Dock.ContactSpeed, Dock.ContactOffset));
	UE_LOG(LogTemp, Display, TEXT("[A9] DARK HORIZON bitti: puan %d, bilim %d, uçuş %d"), Points, A9FarSide::Science(R.Loaded), M.Horizon.Flown);
	return Points;
}
