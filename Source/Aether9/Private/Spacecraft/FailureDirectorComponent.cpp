// FailureDirectorComponent.cpp

#include "Spacecraft/FailureDirectorComponent.h"

#include "GameFramework/Actor.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"

UFailureDirectorComponent::UFailureDirectorComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UFailureDirectorComponent::BeginPlay()
{
	Super::BeginPlay();

	if (AActor* Owner = GetOwner())
	{
		Guidance = Owner->FindComponentByClass<UGuidanceComputerComponent>();
		Systems = Owner->FindComponentByClass<UShipSystemsComponent>();
		Flight = Owner->FindComponentByClass<USpacecraftFlightComponent>();
		Telemetry = Owner->FindComponentByClass<USpacecraftTelemetryComponent>();
	}
	Rng.Initialize(Seed != 0 ? Seed : FMath::Rand());

	// Komut satırı: Aether9.exe -A9Zorluk=0|1|2
	int32 CmdDifficulty = -1;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9Zorluk="), CmdDifficulty))
	{
		Difficulty = static_cast<EA9Difficulty>(FMath::Clamp(CmdDifficulty, 0, 2));
	}
	ApplyDifficultyToNavigation();
}

void UFailureDirectorComponent::SetDifficulty(EA9Difficulty NewDifficulty)
{
	Difficulty = NewDifficulty;
	ApplyDifficultyToNavigation();
	if (bScenarioActive)
	{
		ArmScenario(); // planı yeni zorlukla yeniden kur
	}
}

void UFailureDirectorComponent::ApplyDifficultyToNavigation()
{
	if (!Guidance)
	{
		return;
	}
	switch (Difficulty)
	{
	case EA9Difficulty::Training: Guidance->SetNavigationErrors(0.f, 0.f); break;
	case EA9Difficulty::Standard: Guidance->SetNavigationErrors(0.06f, 0.25f); break;
	case EA9Difficulty::Apollo:   Guidance->SetNavigationErrors(0.10f, 0.45f); break;
	}
}

// ---------------------------------------------------------------------------
// Plan
// ---------------------------------------------------------------------------

void UFailureDirectorComponent::ArmScenario()
{
	Plan.Reset();
	EventLog.Reset();
	ScenarioTime = 0.f;
	bScenarioActive = true;
	StartAltitude = Guidance ? Guidance->GetAgcAltitude() : 0.f;
	if (Telemetry && Telemetry->GetTelemetry().TrueAltitude > 0.f)
	{
		StartAltitude = Telemetry->GetTelemetry().TrueAltitude;
	}

	if (!bRandomFailures || Difficulty == EA9Difficulty::Training)
	{
		return;
	}

	TArray<EA9Failure> Pool = { EA9Failure::RadarDropout, EA9Failure::RadarBias, EA9Failure::RadarNoise,
		EA9Failure::PartialThrustLoss, EA9Failure::ProgramAlarm1202 };
	int32 Count = 1;
	if (Difficulty == EA9Difficulty::Apollo)
	{
		Pool.Append({ EA9Failure::RadarLoss, EA9Failure::BusATrip, EA9Failure::BusBTrip });
		Count = Rng.RandRange(2, 3);
	}

	const float HighGate = Guidance ? Guidance->GetHighGateAltitude() : 500.f;
	const float LowGate = Guidance ? Guidance->GetLowGateAltitude() : 150.f;
	for (int32 Index = 0; Index < Count && Pool.Num() > 0; ++Index)
	{
		const int32 Pick = Rng.RandRange(0, Pool.Num() - 1);
		FPlannedFailure Planned;
		Planned.Type = Pool[Pick];
		Pool.RemoveAt(Pick);

		// Yarısı P63'te (başlangıç ile yüksek kapı arası), yarısı P64'te (yüksek ile alçak kapı arası).
		const bool bP63 = Rng.FRand() < 0.5f && StartAltitude > HighGate + 30.f;
		Planned.Program = bP63 ? 63 : 64;
		Planned.TriggerAltitude = bP63
			? Rng.FRandRange(HighGate + 10.f, FMath::Max(HighGate + 20.f, StartAltitude - 20.f))
			: Rng.FRandRange(LowGate + 20.f, FMath::Max(LowGate + 30.f, HighGate - 20.f));
		Plan.Add(Planned);
	}
	UE_LOG(LogTemp, Log, TEXT("Aether9 arıza planı: %s"), *DescribePlan());
}

FString UFailureDirectorComponent::DescribePlan() const
{
	FString Out;
	const UEnum* Enum = StaticEnum<EA9Failure>();
	for (const FPlannedFailure& Planned : Plan)
	{
		Out += FString::Printf(TEXT("%s@P%d<%.0fm%s; "), *Enum->GetNameStringByValue(static_cast<int64>(Planned.Type)),
			Planned.Program, Planned.TriggerAltitude, Planned.bFired ? TEXT(" (oldu)") : TEXT(""));
	}
	return Out.IsEmpty() ? TEXT("-") : Out;
}

bool UFailureDirectorComponent::HasFired(EA9Failure Failure) const
{
	return EventLog.ContainsByPredicate([Failure](const FA9FailureEvent& Event) { return Event.Type == Failure; });
}

// ---------------------------------------------------------------------------
// Tetikleme
// ---------------------------------------------------------------------------

void UFailureDirectorComponent::TriggerFailure(EA9Failure Failure, float Magnitude, float DurationSeconds, const FString& Cause)
{
	switch (Failure)
	{
	case EA9Failure::RadarDropout:
		if (Telemetry) { Telemetry->SetRadarFault(ERadarFault::Dropout, 0.f, DurationSeconds >= 0.f ? DurationSeconds : Rng.FRandRange(20.f, 40.f)); }
		break;
	case EA9Failure::RadarBias:
	{
		const float Sign = Rng.FRand() < 0.5f ? -1.f : 1.f;
		if (Telemetry) { Telemetry->SetRadarFault(ERadarFault::Bias, Magnitude >= 0.f ? Magnitude : Sign * Rng.FRandRange(0.2f, 0.35f), DurationSeconds >= 0.f ? DurationSeconds : 0.f); }
		break;
	}
	case EA9Failure::RadarNoise:
		if (Telemetry) { Telemetry->SetRadarFault(ERadarFault::Noise, Magnitude >= 0.f ? Magnitude : 0.5f, DurationSeconds >= 0.f ? DurationSeconds : Rng.FRandRange(20.f, 35.f)); }
		break;
	case EA9Failure::RadarLoss:
		if (Telemetry) { Telemetry->SetRadarFault(ERadarFault::Loss, 0.f, DurationSeconds >= 0.f ? DurationSeconds : Rng.FRandRange(12.f, 25.f)); }
		break;
	case EA9Failure::BusATrip:
		if (Systems) { Systems->TripBus(0, false); }
		break;
	case EA9Failure::BusBTrip:
		// Sigorta kendi kendine atmaz: oksijen pompasının yatağı bozulur, motor üç kat akım çeker, termik sigorta aşırı yükten atar.
		if (Systems) { Systems->WearPump(Magnitude >= 1.f ? Magnitude : 3.f); }
		break;
	case EA9Failure::PartialThrustLoss:
		if (Flight) { Flight->SetThrustScale(Magnitude >= 0.f ? Magnitude : Rng.FRandRange(0.70f, 0.82f)); }
		break;
	case EA9Failure::ProgramAlarm1202:
		if (Guidance) { Guidance->TriggerProgramAlarm(1202); }
		break;
	default:
		return;
	}

	FA9FailureEvent Event;
	Event.Type = Failure;
	Event.Time = ScenarioTime;
	Event.Program = Guidance ? Guidance->GetProgram() : 0;
	Event.Altitude = Telemetry ? Telemetry->GetTelemetry().TrueAltitude : 0.f;
	Event.Cause = Cause;
	EventLog.Add(Event);

	UE_LOG(LogTemp, Warning, TEXT("Aether9 ARIZA: %s (%s) P%d, %.0f m"),
		*StaticEnum<EA9Failure>()->GetNameStringByValue(static_cast<int64>(Failure)), *Cause, Event.Program, Event.Altitude);
	OnFailureTriggered.Broadcast(Failure, Cause);
}

void UFailureDirectorComponent::ClearAllFailures()
{
	Plan.Reset();
	bScenarioActive = false;
	if (Telemetry) { Telemetry->ClearRadarFault(); }
	if (Flight) { Flight->SetThrustScale(1.f); }
}

void UFailureDirectorComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!Guidance)
	{
		return;
	}

	const int32 Program = Guidance->GetProgram();
	// Senaryo, araç gerçekten uçarken P63'te kurulur (yerde başlayan P63 sayılmaz).
	if (!bScenarioActive && (Program == 63 || Program == 64) && Guidance->IsNavigationValid())
	{
		ArmScenario();
	}
	else if (bScenarioActive && Program != 63 && Program != 64 && Program != 66)
	{
		bScenarioActive = false; // P68 / P00: iniş bitti ya da iptal
	}
	LastProgram = Program;

	const bool bDescending = Program == 63 || Program == 64;
	if (!bScenarioActive || !bDescending || DeltaTime <= 0.f)
	{
		PrevThrottle = 0.f;
		return;
	}
	ScenarioTime += DeltaTime;

	// ---- Zamanlanmış arızalar: bilgisayarın irtifası kapıyı geçince ----
	const float AgcAlt = Guidance->GetAgcAltitude();
	for (FPlannedFailure& Planned : Plan)
	{
		if (!Planned.bFired && Program >= Planned.Program && Guidance->IsNavigationValid() && AgcAlt < Planned.TriggerAltitude)
		{
			Planned.bFired = true;
			TriggerFailure(Planned.Type, -1.f, -1.f, TEXT("planlı"));
		}
	}

	if (!bConditionalFailures || Difficulty == EA9Difficulty::Training)
	{
		return;
	}

	// ---- Koşullu: sert gaz -> yanma kararsızlığı ----
	const ASpacecraftActor* Craft = Cast<ASpacecraftActor>(GetOwner());
	const float Throttle = Craft ? Craft->GetThrottleLever() : 0.f;
	const float ThrottleRate = FMath::Abs(Throttle - PrevThrottle) / DeltaTime;
	PrevThrottle = Throttle;
	if (Flight && Flight->GetThrustScale() >= 0.99f && ThrottleRate > HardThrottleRate
		&& Rng.FRand() < HardThrottleFailureChancePerSecond * DeltaTime * (ThrottleRate / HardThrottleRate))
	{
		TriggerFailure(EA9Failure::PartialThrustLoss, -1.f, -1.f, TEXT("sert gaz: yanma kararsızlığı"));
	}

	// ---- Koşullu: P64'te radar katılırken ağır izleme -> 1202 ----
	const int32 Monitored = Guidance->GetMonitoredNoun();
	if (Program == 64 && Guidance->IsRadarIncorporationEnabled() && (Monitored == 66 || Monitored == 68)
		&& !Guidance->IsProgramAlarmActive() && !HasFired(EA9Failure::ProgramAlarm1202)
		&& Rng.FRand() < ExecutiveOverloadChancePerSecond * DeltaTime)
	{
		TriggerFailure(EA9Failure::ProgramAlarm1202, -1.f, -1.f, TEXT("yürütücü aşırı yükü (radar + izleme)"));
	}

	// ---- Koşullu: alçakta arazi yansıması ----
	if (Telemetry && Telemetry->GetRadarFault() == ERadarFault::None && !HasFired(EA9Failure::RadarDropout))
	{
		const float TrueAlt = Telemetry->GetTelemetry().TrueAltitude;
		if (TrueAlt > 0.f && TrueAlt < TerrainMultipathAltitudeM && Rng.FRand() < TerrainMultipathChancePerSecond * DeltaTime)
		{
			TriggerFailure(EA9Failure::RadarDropout, -1.f, Rng.FRandRange(6.f, 14.f), TEXT("arazi yansıması"));
		}
	}
}
