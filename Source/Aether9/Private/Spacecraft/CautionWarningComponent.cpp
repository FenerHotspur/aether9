// CautionWarningComponent.cpp

#include "Spacecraft/CautionWarningComponent.h"

#include "Cockpit/BaseCockpitSwitch.h"
#include "Components/AudioComponent.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Spacecraft/SpacecraftWarnings.h"

UCautionWarningComponent::UCautionWarningComponent()
{
	PrimaryComponentTick.bCanEverTick = false;

	// Temas ışığı bir arıza değil, bilgi ışığıdır.
	NonCriticalWarnings.Add(Aether9Warnings::Contact);
	// Radar verisi uyarısı DSKY ALT lambasıdır; ana alarm çaldırmaz.
	NonCriticalWarnings.Add(Aether9Warnings::RadarData);
}

void UCautionWarningComponent::BeginPlay()
{
	Super::BeginPlay();

	AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}

	Systems = Owner->FindComponentByClass<UShipSystemsComponent>();
	if (Systems)
	{
		Systems->OnWarningChanged.AddUniqueDynamic(this, &UCautionWarningComponent::HandleSystemsWarning);
		Systems->OnPowerStateChanged.AddUniqueDynamic(this, &UCautionWarningComponent::HandlePowerChanged);
	}

	if (USpacecraftTelemetryComponent* Telemetry = Owner->FindComponentByClass<USpacecraftTelemetryComponent>())
	{
		Telemetry->OnTelemetryDigitalTick.AddUniqueDynamic(this, &UCautionWarningComponent::HandleTelemetry);
	}

	if (UGuidanceComputerComponent* Guidance = Owner->FindComponentByClass<UGuidanceComputerComponent>())
	{
		Guidance->OnProgramAlarmChanged.AddUniqueDynamic(this, &UCautionWarningComponent::HandleProgramAlarm);
	}
}

void UCautionWarningComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (AlarmAudio)
	{
		AlarmAudio->Stop();
	}
	Super::EndPlay(EndPlayReason);
}

// ---------------------------------------------------------------------------
// Uyarılar
// ---------------------------------------------------------------------------

void UCautionWarningComponent::SetWarning(FName WarningId, bool bActive)
{
	if (WarningId.IsNone() || WarningId == Aether9Warnings::MasterAlarm)
	{
		return; // MASTER ALARM yalnızca mandal mantığıyla yönetilir.
	}

	const bool bWasActive = ActiveWarnings.Contains(WarningId);
	if (bActive == bWasActive)
	{
		return;
	}

	if (bActive)
	{
		ActiveWarnings.Add(WarningId);
	}
	else
	{
		ActiveWarnings.Remove(WarningId);
	}

	OnAnnunciatorChanged.Broadcast(WarningId, bActive);

	// Yeni yanan kritik uyarı MASTER ALARM'ı mandallar.
	if (bActive && !NonCriticalWarnings.Contains(WarningId))
	{
		SetMasterAlarm(true);
	}
}

void UCautionWarningComponent::AcknowledgeMasterAlarm()
{
	SetMasterAlarm(false);
}

void UCautionWarningComponent::SetMasterAlarm(bool bActive)
{
	if (bMasterAlarm == bActive)
	{
		return;
	}

	bMasterAlarm = bActive;
	OnAnnunciatorChanged.Broadcast(Aether9Warnings::MasterAlarm, bMasterAlarm);
	UpdateAlarmTone();
}

void UCautionWarningComponent::UpdateAlarmTone()
{
	// Ton yalnızca alarm mandallıyken VE Bara A enerjiliyken çalar.
	const bool bShouldPlay = bMasterAlarm && MasterAlarmSound && (!Systems || Systems->IsBusAPowered());

	if (bShouldPlay)
	{
		if (!AlarmAudio)
		{
			AlarmAudio = UGameplayStatics::SpawnSoundAttached(
				MasterAlarmSound,
				GetOwner()->GetRootComponent(),
				NAME_None,
				FVector::ZeroVector,
				EAttachLocation::KeepRelativeOffset,
				/*bStopWhenAttachedToDestroyed*/ true,
				1.f, 1.f, 0.f, nullptr, nullptr,
				/*bAutoDestroy*/ false);
		}
		else if (!AlarmAudio->IsPlaying())
		{
			AlarmAudio->Play();
		}
	}
	else if (AlarmAudio && AlarmAudio->IsPlaying())
	{
		AlarmAudio->Stop();
	}
}

// ---------------------------------------------------------------------------
// Kaynaklar
// ---------------------------------------------------------------------------

void UCautionWarningComponent::HandleSystemsWarning(FName WarningId, bool bActive)
{
	SetWarning(WarningId, bActive);
}

void UCautionWarningComponent::HandleTelemetry(const FSpacecraftTelemetry& Telemetry)
{
	const bool bCurrentlyActive = ActiveWarnings.Contains(Aether9Warnings::GimbalLock);
	const float Threshold = bCurrentlyActive ? GimbalLockTiltDeg - GimbalLockHysteresisDeg : GimbalLockTiltDeg;
	SetWarning(Aether9Warnings::GimbalLock, Telemetry.TiltDeg >= Threshold);
}

void UCautionWarningComponent::HandleProgramAlarm(int32 AlarmCode, bool bActive)
{
	SetWarning(Aether9Warnings::ProgramAlarm, bActive);
}

void UCautionWarningComponent::HandlePowerChanged(bool bPowered)
{
	UpdateAlarmTone();
}

void UCautionWarningComponent::RegisterSwitch(ABaseCockpitSwitch* Switch)
{
	if (Switch && Switch->GetSwitchId() == MasterAlarmSwitchId)
	{
		Switch->OnSwitchChanged.AddUniqueDynamic(this, &UCautionWarningComponent::HandleSwitchChanged);
	}
}

void UCautionWarningComponent::HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue)
{
	// Yaylı buton: basıldığı anda (konum > 0) sustur.
	if (NewPosition > 0)
	{
		AcknowledgeMasterAlarm();
	}
}
