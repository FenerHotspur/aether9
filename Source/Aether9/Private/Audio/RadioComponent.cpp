// RadioComponent.cpp

#include "Audio/RadioComponent.h"

#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "TimerManager.h"

namespace
{
	const FName Param_Voice(TEXT("Voice"));
	const FName Param_SignalQuality(TEXT("SignalQuality"));
	const FName Param_GroundAmbience(TEXT("GroundAmbience"));
	const FName Param_StaticLevel(TEXT("Level"));
}

URadioComponent::URadioComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void URadioComponent::BeginPlay()
{
	Super::BeginPlay();

	AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}

	Systems = Owner->FindComponentByClass<UShipSystemsComponent>();

	// Kask içi kulaklık: konumsuz (2B) ses. Varlıklarda Spatialization kapalı olmalı.
	VoiceAudio = NewObject<UAudioComponent>(Owner, TEXT("RadioVoiceAudio"));
	VoiceAudio->bAutoActivate = false;
	VoiceAudio->bAutoDestroy = false;
	VoiceAudio->bAllowSpatialization = false;
	VoiceAudio->SetupAttachment(Owner->GetRootComponent());
	VoiceAudio->RegisterComponent();

	if (StaticLoop)
	{
		StaticAudio = NewObject<UAudioComponent>(Owner, TEXT("RadioStaticAudio"));
		StaticAudio->bAutoActivate = false;
		StaticAudio->bAutoDestroy = false;
		StaticAudio->bAllowSpatialization = false;
		StaticAudio->SetupAttachment(Owner->GetRootComponent());
		StaticAudio->RegisterComponent();
		StaticAudio->SetSound(StaticLoop);
	}
}

void URadioComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	StopAll();
	Super::EndPlay(EndPlayReason);
}

bool URadioComponent::IsPowered() const
{
	return !bRequiresPower || !Systems || Systems->IsBusAPowered();
}

// ---------------------------------------------------------------------------
// Kuyruk
// ---------------------------------------------------------------------------

bool URadioComponent::PlayLine(FName LineId)
{
	if (!LineTable || !LineTable->FindRow<FRadioLine>(LineId, TEXT("RadioComponent"), /*bWarnIfRowMissing*/ false))
	{
		UE_LOG(LogTemp, Warning, TEXT("RadioComponent: '%s' satırı tabloda yok."), *LineId.ToString());
		return false;
	}

	Queue.Add(LineId);
	if (!bTransmitting)
	{
		StartNextLine();
	}
	return true;
}

void URadioComponent::StopAll()
{
	Queue.Reset();
	bTransmitting = false;
	CurrentLineId = NAME_None;

	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(StageTimer);
	}
	if (VoiceAudio)
	{
		VoiceAudio->Stop();
	}
	SetStaticLevel(0.f);
}

void URadioComponent::StartNextLine()
{
	UWorld* World = GetWorld();
	if (!World || Queue.Num() == 0 || !LineTable)
	{
		bTransmitting = false;
		return;
	}

	CurrentLineId = Queue[0];
	Queue.RemoveAt(0);

	const FRadioLine* Row = LineTable->FindRow<FRadioLine>(CurrentLineId, TEXT("RadioComponent"), false);
	if (!Row)
	{
		StartNextLine();
		return;
	}

	CurrentLine = *Row;
	bTransmitting = true;
	bCurrentAudible = IsPowered();

	// Yer kontrol yayını: önce ton ve cızırtı, kısa bir aradan sonra ses.
	float Lead = CurrentLine.PreDelay;
	if (CurrentLine.bFromGround && bCurrentAudible)
	{
		Lead += OpenToneLead;
	}

	if (Lead > KINDA_SMALL_NUMBER)
	{
		// Ton, PreDelay bittikten sonra çalsın diye iki aşama yerine tek zamanlayıcı:
		// PreDelay kısa tutulduğunda fark duyulmaz.
		if (CurrentLine.bFromGround && bCurrentAudible && OpenTone)
		{
			UGameplayStatics::PlaySound2D(this, OpenTone);
			SetStaticLevel(1.f - CurrentLine.SignalQuality * 0.75f);
		}
		World->GetTimerManager().SetTimer(StageTimer, this, &URadioComponent::BeginVoice, Lead, false);
	}
	else
	{
		BeginVoice();
	}
}

void URadioComponent::BeginVoice()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	OnLineStarted.Broadcast(CurrentLineId, CurrentLine);

	// Süre: ses kaydı varsa onun süresi, yoksa metin uzunluğundan tahmin.
	float Duration = FMath::Max(CurrentLine.Text.ToString().Len() * SecondsPerCharacter, 1.2f);
	if (CurrentLine.Voice)
	{
		const float VoiceDuration = CurrentLine.Voice->GetDuration();
		if (VoiceDuration > 0.f && VoiceDuration < 600.f) // döngülü/prosedürel varlıklar "sonsuz" döner
		{
			Duration = VoiceDuration;
		}
	}

	if (bCurrentAudible && CurrentLine.Voice && VoiceAudio)
	{
		if (CurrentLine.bFromGround && RadioVoiceProcessor)
		{
			// Kayıt MetaSound telsiz işlemcisinden geçer (bant geçiren, kırpma, kesinti).
			VoiceAudio->SetSound(RadioVoiceProcessor);
			VoiceAudio->SetObjectParameter(Param_Voice, CurrentLine.Voice);
			VoiceAudio->SetFloatParameter(Param_SignalQuality, CurrentLine.SignalQuality);
			VoiceAudio->SetFloatParameter(Param_GroundAmbience, CurrentLine.GroundAmbience);
		}
		else
		{
			// Astronotun kendi sesi ya da işlemci yok: doğrudan çal.
			VoiceAudio->SetSound(CurrentLine.Voice);
		}
		VoiceAudio->Play();
	}

	World->GetTimerManager().SetTimer(StageTimer, this, &URadioComponent::FinishLine, Duration, false);
}

void URadioComponent::FinishLine()
{
	if (CurrentLine.bFromGround && bCurrentAudible && CloseTone)
	{
		UGameplayStatics::PlaySound2D(this, CloseTone);
	}
	SetStaticLevel(0.f);

	OnLineFinished.Broadcast(CurrentLineId, CurrentLine);
	CurrentLineId = NAME_None;

	UWorld* World = GetWorld();
	if (World && Queue.Num() > 0)
	{
		World->GetTimerManager().SetTimer(StageTimer, this, &URadioComponent::StartNextLine, FMath::Max(GapBetweenLines, 0.01f), false);
	}
	else
	{
		bTransmitting = false;
	}
}

void URadioComponent::SetStaticLevel(float Level)
{
	if (!StaticAudio)
	{
		return;
	}

	Level = FMath::Clamp(Level, 0.f, 1.f);
	if (Level > 0.f)
	{
		if (!StaticAudio->IsPlaying())
		{
			StaticAudio->Play();
		}
		StaticAudio->SetFloatParameter(Param_StaticLevel, Level);
	}
	else if (StaticAudio->IsPlaying())
	{
		// Squelch: taşıyıcı kesilince cızırtı kısa bir kuyrukla söner.
		StaticAudio->FadeOut(0.12f, 0.f);
	}
}
