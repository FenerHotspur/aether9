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
	EventLog.Reset();
	ScenarioTime = 0.f;
	bScenarioActive = true;
	RadarWas = A9Wear::ERadar::Fine;
	bTiltFault = false;
	const uint8 Keep = bForced ? Wear.Weak : 0;
	const float WarmC = Wear.RadarC;
	Wear = A9Wear::FLander();
	Wear.RadarC = WarmC;
	Wear.Weak = Keep;
	if (bForced || Difficulty == EA9Difficulty::Training) { return; }

	TArray<uint8> Parts = { A9Wear::RadarSet, A9Wear::Injector, A9Wear::RadarLink };
	if (Difficulty == EA9Difficulty::Apollo) { Parts.Add(A9Wear::Pump); }
	for (int32 n = Difficulty == EA9Difficulty::Apollo ? 2 : 1; n > 0; --n)
	{
		const int32 Pick = Rng.RandRange(0, Parts.Num() - 1);
		Wear.Weak |= Parts[Pick];
		Parts.RemoveAt(Pick);
	}
	UE_LOG(LogTemp, Log, TEXT("Aether9 aracın durumu: %s"), *DescribePlan());
}

FString UFailureDirectorComponent::DescribePlan() const
{
	return FString::Printf(TEXT("zayıf:%s%s%s%s%s | radar %.0f C, bilgisayar yükü %.2f, püskürtücü %.1f"),
		(Wear.Weak & A9Wear::RadarSet) ? TEXT(" radar") : TEXT(""), (Wear.Weak & A9Wear::Injector) ? TEXT(" püskürtücü") : TEXT(""),
		(Wear.Weak & A9Wear::RadarLink) ? TEXT(" radar arayüzü") : TEXT(""), (Wear.Weak & A9Wear::Pump) ? TEXT(" pompa") : TEXT(""), Wear.Weak ? TEXT("") : TEXT(" yok"),
		Wear.RadarC, Load, Wear.Rough);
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
	bScenarioActive = false;
	bForced = bTiltFault = false;
	Wear = A9Wear::FLander();
	RadarWas = A9Wear::ERadar::Fine;
	Load = 0.f;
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

	const bool bDescending = Program == 63 || Program == 64 || Program == 66;
	if (!bScenarioActive || !bDescending || DeltaTime <= 0.f)
	{
		PrevThrottle = 0.f;
		return;
	}
	ScenarioTime += DeltaTime;

	if (Difficulty == EA9Difficulty::Training && !bForced) { return; }

	const ASpacecraftActor* Craft = Cast<ASpacecraftActor>(GetOwner());
	const float Throttle = Craft ? Craft->GetThrottleLever() : 0.f;
	const float ThrottleRate = FMath::Abs(Throttle - PrevThrottle) / DeltaTime;
	PrevThrottle = Throttle;

	// ---- Püskürtücü: sert ve sık gaz yıpratır ----
	if (Flight && Flight->GetThrustScale() >= 0.99f && A9Wear::StepInjector(Wear, DeltaTime, ThrottleRate, HardThrottleRate) >= 1.f)
	{
		Wear.Rough = 0.f;
		TriggerFailure(EA9Failure::PartialThrustLoss, -1.f, -1.f, TEXT("sert gaz püskürtücüyü yıprattı"));
	}

	// ---- Bilgisayar: çalınan zaman + ek ekran = 1202 ----
	const int32 Shown = Guidance->GetMonitoredNoun();
	const bool bRadarUsed = Guidance->IsRadarIncorporationEnabled() && Telemetry && Telemetry->GetTelemetry().bRadarLock;
	Load = A9Wear::ComputerLoad(Wear, Program, bRadarUsed, Shown == 66 || Shown == 68);
	if (A9Wear::StepComputer(Wear, DeltaTime, Load) && !Guidance->IsProgramAlarmActive())
	{
		TriggerFailure(EA9Failure::ProgramAlarm1202, -1.f, -1.f, TEXT("bilgisayar aşırı yükü: radar arayüzü zaman çalıyor, ek ekran açık"));
	}

	// ---- Pompa yatağı: bir süre çalışınca akımı artar ----
	if ((Wear.Weak & A9Wear::Pump) && Systems && Systems->GetState().bO2PumpRunning)
	{
		const float Was = Wear.PumpTime;
		Wear.PumpTime += DeltaTime;
		if (Was < A9Wear::PumpSeconds && Wear.PumpTime >= A9Wear::PumpSeconds) { TriggerFailure(EA9Failure::BusBTrip, -1.f, -1.f, TEXT("pompa yatağı aşındı")); }
	}

	// ---- Radar: ısı ve eğim. Görevin kendi radar arızasına dokunmaz ----
	if (!Telemetry || !Systems) { return; }
	const FSpacecraftTelemetry& T = Telemetry->GetTelemetry();
	const A9Wear::ERadar Now = A9Wear::StepRadar(Wear, DeltaTime, Telemetry->IsRadarPowered(), Systems->GetState().HullTempC);
	const bool bTilt = A9Wear::StepTilt(Wear, DeltaTime, FMath::Max(FMath::Abs(T.PitchDeg), FMath::Abs(T.RollDeg)), T.TrueAltitude, TerrainMultipathAltitudeM);
	if (Now == RadarWas && bTilt == bTiltFault) { return; }
	const bool bMine = RadarWas != A9Wear::ERadar::Fine || bTiltFault || Telemetry->GetRadarFault() == ERadarFault::None;
	const A9Wear::ERadar Before = RadarWas;
	RadarWas = Now;
	bTiltFault = bTilt;
	if (!bMine) { return; }
	if (Now == A9Wear::ERadar::Cut) { TriggerFailure(EA9Failure::RadarLoss, 0.f, 0.f, TEXT("radar vericisi aşırı ısındı, koruma kesti")); }
	else if (bTilt) { TriggerFailure(EA9Failure::RadarDropout, 0.f, 0.f, TEXT("yatık uçuş: huzme tepelere bakıyor")); }
	else if (Now == A9Wear::ERadar::Noisy) { TriggerFailure(EA9Failure::RadarNoise, 0.5f, 0.f, TEXT("radar vericisi ısınıyor")); }
	else { Telemetry->ClearRadarFault(); UE_LOG(LogTemp, Display, TEXT("[A9] Radar düzeldi: %.0f C (önceki durum %d)"), Wear.RadarC, static_cast<int32>(Before)); }
}
