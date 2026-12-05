// SpacecraftAudioComponent.cpp

#include "Audio/SpacecraftAudioComponent.h"

#include "Camera/HullCameraDirectorComponent.h"
#include "Components/AudioComponent.h"
#include "GameFramework/Actor.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Spacecraft/SpacecraftWarnings.h"

namespace
{
	// MetaSound giriş adları (grafiklerdeki Input adlarıyla birebir aynı olmalı)
	const FName P_HeartRate(TEXT("HeartRate"));       // atım/dk
	const FName P_BreathRate(TEXT("BreathRate"));     // nefes/dk
	const FName P_Stress(TEXT("Stress"));             // 0..1
	const FName P_Hypoxia(TEXT("Hypoxia"));           // 0..1
	const FName P_Throttle(TEXT("Throttle"));         // 0..1
	const FName P_RCS(TEXT("RCS"));                   // 0..1
	const FName P_External(TEXT("External"));         // 0 kokpit, 1 gövde kamerası
	const FName P_Power(TEXT("Power"));               // 0..1 (Bara A parlaklığı)
	const FName P_Pump(TEXT("Pump"));                 // 0 / 1
	const FName P_CutoffHz(TEXT("CutoffHz"));         // Hz
}

USpacecraftAudioComponent::USpacecraftAudioComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void USpacecraftAudioComponent::BeginPlay()
{
	Super::BeginPlay();

	AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}

	Systems = Owner->FindComponentByClass<UShipSystemsComponent>();
	Flight = Owner->FindComponentByClass<USpacecraftFlightComponent>();
	Telemetry = Owner->FindComponentByClass<USpacecraftTelemetryComponent>();
	Warnings = Owner->FindComponentByClass<UCautionWarningComponent>();

	if (UHullCameraDirectorComponent* Director = Owner->FindComponentByClass<UHullCameraDirectorComponent>())
	{
		Director->OnViewChanged.AddUniqueDynamic(this, &USpacecraftAudioComponent::HandleViewChanged);
	}

	HelmetAudio = SpawnLoop(HelmetPhysiologySound, TEXT("HelmetAudio"));
	HullAudio = SpawnLoop(HullResonanceSound, TEXT("HullAudio"));
	CabinAudio = SpawnLoop(CabinAmbienceSound, TEXT("CabinAudio"));
}

void USpacecraftAudioComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	for (UAudioComponent* Audio : { HelmetAudio.Get(), HullAudio.Get(), CabinAudio.Get() })
	{
		if (Audio)
		{
			Audio->Stop();
		}
	}
	Super::EndPlay(EndPlayReason);
}

UAudioComponent* USpacecraftAudioComponent::SpawnLoop(USoundBase* Sound, FName Name)
{
	AActor* Owner = GetOwner();
	if (!Sound || !Owner)
	{
		return nullptr;
	}

	// Kask içi / gövdeden iletilen ses: konumsuz (2B).
	UAudioComponent* Audio = NewObject<UAudioComponent>(Owner, Name);
	Audio->bAutoActivate = false;
	Audio->bAutoDestroy = false;
	Audio->bAllowSpatialization = false;
	Audio->SetupAttachment(Owner->GetRootComponent());
	Audio->RegisterComponent();
	Audio->SetSound(Sound);
	Audio->Play();
	return Audio;
}

void USpacecraftAudioComponent::HandleViewChanged(bool bExternalView, FName CameraId)
{
	bExternal = bExternalView;
}

void USpacecraftAudioComponent::AddStressImpulse(float Amount)
{
	StressImpulse = FMath::Clamp(StressImpulse + Amount, 0.f, 1.f);
}

void USpacecraftAudioComponent::HardCutToSilence()
{
	bSilenced = true;
	for (UAudioComponent* Audio : { HelmetAudio.Get(), HullAudio.Get(), CabinAudio.Get() })
	{
		if (Audio)
		{
			Audio->Stop(); // Sönümleme yok: 2001 tarzı sert kesme
		}
	}
}

// ---------------------------------------------------------------------------
// Stres
// ---------------------------------------------------------------------------

float USpacecraftAudioComponent::ComputeStressTarget() const
{
	float Target = 0.f;

	// Oksijen
	if (Systems)
	{
		const float O2 = Systems->GetState().CabinO2Level;
		const float O2Stress = static_cast<float>(FMath::GetMappedRangeValueClamped(O2StressRange, FVector2D(0.0, 1.0), O2));
		Target = FMath::Max(Target, O2Stress);
	}

	// Alçalma tehlikesi: irtifaya göre izin verilen hızın ne kadar üstündeyiz?
	if (Telemetry && Flight && Flight->HasGravity())
	{
		FVector Location, Normal;
		float AltitudeM = 0.f;
		if (Telemetry->GetSurfacePoint(Location, Normal, AltitudeM))
		{
			const float SinkRate = FMath::Max(-Telemetry->GetTelemetry().VerticalSpeed, 0.f);
			const float Allowed = FMath::Min(SafeDescentBase + SafeDescentPerMeter * AltitudeM, SafeDescentMax);

			// İzin verilenin %60'ında endişe başlar, %120'sinde tam stres.
			const float Danger = static_cast<float>(FMath::GetMappedRangeValueClamped(
				FVector2D(Allowed * 0.6f, Allowed * 1.2f), FVector2D(0.0, 1.0), SinkRate));
			Target = FMath::Max(Target, Danger);
		}
	}

	// Alarmlar tabanı yükseltir
	if (Warnings)
	{
		if (Warnings->IsMasterAlarmActive())                              { Target += 0.2f; }
		if (Warnings->IsWarningActive(Aether9Warnings::LowFuel))          { Target += 0.2f; }
		if (Warnings->IsWarningActive(Aether9Warnings::ProgramAlarm))     { Target += 0.15f; }
	}

	return FMath::Clamp(Target + StressImpulse, 0.f, 1.f);
}

void USpacecraftAudioComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// ---- Fizyoloji ----
	const float Target = ComputeStressTarget();
	const float Speed = (Target > Stress) ? StressRiseSpeed : StressFallSpeed;
	Stress = FMath::FInterpConstantTo(Stress, Target, DeltaTime, Speed);
	StressImpulse = FMath::FInterpConstantTo(StressImpulse, 0.f, DeltaTime, 0.05f);

	const float O2 = Systems ? Systems->GetState().CabinO2Level : 1.f;
	Hypoxia = static_cast<float>(FMath::GetMappedRangeValueClamped(HypoxiaRange, FVector2D(0.0, 1.0), O2));

	HeartRateBPM = FMath::Lerp(static_cast<float>(HeartRateRange.X), static_cast<float>(HeartRateRange.Y), Stress);
	BreathsPerMinute = FMath::Lerp(static_cast<float>(BreathRateRange.X), static_cast<float>(BreathRateRange.Y), Stress);

	// ---- Boğuklaşma: yüksek stres ya da hipoksi dış dünyayı uzaklaştırır ----
	const float StressMuffle = static_cast<float>(FMath::GetMappedRangeValueClamped(
		FVector2D(MuffleStressStart, 1.0), FVector2D(0.0, 1.0), Stress));
	Muffle = FMath::Max(StressMuffle, Hypoxia);

	// Algısal olarak doğrusal olsun diye frekansı logaritmik ara değerle hesapla.
	const float LogOpen = FMath::Loge(FMath::Max(static_cast<float>(CutoffRangeHz.X), 20.f));
	const float LogShut = FMath::Loge(FMath::Max(static_cast<float>(CutoffRangeHz.Y), 20.f));
	const float CutoffHz = FMath::Exp(FMath::Lerp(LogOpen, LogShut, Muffle));

	if (!bSilenced)
	{
		const float Throttle = Flight ? Flight->GetActualThrottle() : 0.f;
		const float RCS = Flight ? Flight->GetRCSActivity() : 0.f;
		const float External = bExternal ? 1.f : 0.f;

		if (HelmetAudio)
		{
			HelmetAudio->SetFloatParameter(P_HeartRate, HeartRateBPM);
			HelmetAudio->SetFloatParameter(P_BreathRate, BreathsPerMinute);
			HelmetAudio->SetFloatParameter(P_Stress, Stress);
			HelmetAudio->SetFloatParameter(P_Hypoxia, Hypoxia);
		}
		if (HullAudio)
		{
			HullAudio->SetFloatParameter(P_Throttle, Throttle);
			HullAudio->SetFloatParameter(P_RCS, RCS);
			HullAudio->SetFloatParameter(P_External, External);
		}
		if (CabinAudio)
		{
			CabinAudio->SetFloatParameter(P_Power, Systems ? Systems->GetBusAGlow() : 1.f);
			CabinAudio->SetFloatParameter(P_Pump, (Systems && Systems->GetState().bO2PumpRunning) ? 1.f : 0.f);
			CabinAudio->SetFloatParameter(P_CutoffHz, CutoffHz);
			CabinAudio->SetFloatParameter(P_External, External);
		}
	}

	BroadcastAccumulator += DeltaTime;
	if (BroadcastAccumulator >= 0.1f)
	{
		BroadcastAccumulator = 0.f;
		OnAudioStateUpdated.Broadcast(Stress, Muffle, bExternal);
	}
}
