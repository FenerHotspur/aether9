// A9StoryLoopSubsystem.cpp — bkz. A9StoryLoopSubsystem.h

#include "Mission/A9StoryLoopSubsystem.h"

#include "Audio/SpacecraftAudioComponent.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/Engine.h"
#include "Engine/PostProcessVolume.h"
#include "HAL/PlatformTime.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/FailureDirectorComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Story, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarStoryAuto(
		TEXT("a9.Hikaye.Otomatik"), 1,
		TEXT("Hikâye döngüsü oyun başında kendiliğinden başlasın mı (1) / kapalı (0)."),
		ECVF_Default);

	const TCHAR* AudioRoot = TEXT("/Game/_Project/Audio/A9/");

	USoundBase* LoadA9Sound(const TCHAR* Name)
	{
		const FString Path = FString::Printf(TEXT("%s%s.%s"), AudioRoot, Name, Name);
		USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!S)
		{
			UE_LOG(LogA9Story, Warning, TEXT("Ses bulunamadı: %s"), *Path);
		}
		return S;
	}

	float SmoothStep01(float X) { X = FMath::Clamp(X, 0.f, 1.f); return X * X * (3.f - 2.f * X); }

	UA9StoryLoopSubsystem* FindStory(UWorld* World)
	{
		return World ? World->GetSubsystem<UA9StoryLoopSubsystem>() : nullptr;
	}

	FAutoConsoleCommandWithWorldAndArgs CmdStory(
		TEXT("a9.Hikaye"),
		TEXT("Hikâye döngüsü: a9.Hikaye 0 (kapat) | 1 (aç) | yeniden | geridonus | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9StoryLoopSubsystem* S = FindStory(World);
			if (!S)
			{
				return;
			}
			const FString A = Args.Num() ? Args[0].ToLower() : TEXT("durum");
			if (A == TEXT("0")) { S->SetEnabled(false); }
			else if (A == TEXT("1")) { S->SetEnabled(true); S->RestartLoop(); }
			else if (A == TEXT("yeniden")) { S->RestartLoop(); }
			else if (A == TEXT("geridonus")) { S->ForceFlashback(); }
			UE_LOG(LogA9Story, Display, TEXT("[A9] Hikâye aşaması: %s"), UA9StoryLoopSubsystem::PhaseName(S->GetPhase()));
		}));
}

const TCHAR* UA9StoryLoopSubsystem::PhaseName(EA9StoryPhase P)
{
	switch (P)
	{
	case EA9StoryPhase::Off:        return TEXT("Kapalı");
	case EA9StoryPhase::Boot:       return TEXT("1 Uyanış");
	case EA9StoryPhase::Descent:    return TEXT("1 Alçalma");
	case EA9StoryPhase::Crisis:     return TEXT("2 Kırılma (1202)");
	case EA9StoryPhase::Flashback:  return TEXT("3 Geri dönüş (1957)");
	case EA9StoryPhase::Recovery:   return TEXT("2 Toparlanma");
	case EA9StoryPhase::Outcome:    return TEXT("4 Sonuç");
	case EA9StoryPhase::Restarting: return TEXT("4 Yeniden başlatma");
	default:                        return TEXT("?");
	}
}

bool UA9StoryLoopSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

void UA9StoryLoopSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	int32 CmdValue = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9Hikaye="), CmdValue))
	{
		CVarStoryAuto->Set(CmdValue, ECVF_SetByCommandline);
	}
	bEnabled = CVarStoryAuto.GetValueOnGameThread() != 0;
	LoadSounds();
	SetPhase(bEnabled ? EA9StoryPhase::Boot : EA9StoryPhase::Off);
}

void UA9StoryLoopSubsystem::Deinitialize()
{
	if (UWorld* World = GetWorld())
	{
		UGameplayStatics::SetGlobalTimeDilation(World, 1.f);
	}
	Super::Deinitialize();
}

TStatId UA9StoryLoopSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UA9StoryLoopSubsystem, STATGROUP_Tickables);
}

void UA9StoryLoopSubsystem::LoadSounds()
{
	SndCabin = LoadA9Sound(TEXT("SW_A9_KabinOrtam"));
	SndEngine = LoadA9Sound(TEXT("SW_A9_InisMotoru"));
	SndStatic = LoadA9Sound(TEXT("SW_A9_TelsizParazit"));
	SndAlarm = LoadA9Sound(TEXT("SW_A9_MasterAlarm"));
	SndQuindarOpen = LoadA9Sound(TEXT("SW_A9_QuindarAc"));
	SndQuindarClose = LoadA9Sound(TEXT("SW_A9_QuindarKapa"));
	SndZarya = LoadA9Sound(TEXT("SW_A9_ZaryaBip"));
	SndFlashIn = LoadA9Sound(TEXT("SW_A9_GeriDonusGiris"));
	SndFlashOut = LoadA9Sound(TEXT("SW_A9_GeriDonusCikis"));
	SndTubeWarm = LoadA9Sound(TEXT("SW_A9_TupIsinma"));
	SndContact = LoadA9Sound(TEXT("SW_A9_Temas"));
	SndSuccess = LoadA9Sound(TEXT("SW_A9_BasariTonu"));
	SndCrash = LoadA9Sound(TEXT("SW_A9_Kaza"));
	SndCaution = LoadA9Sound(TEXT("SW_A9_UyariTonu"));
}

void UA9StoryLoopSubsystem::SetEnabled(bool bEnable)
{
	bEnabled = bEnable;
	if (!bEnabled)
	{
		if (Phase == EA9StoryPhase::Flashback)
		{
			EndFlashback();
		}
		UGameplayStatics::SetGlobalTimeDilation(GetWorld(), 1.f);
		Fade(0.f, 0.f, 0.01f, false);   // olası karartmayı kaldır
		if (AlarmLoop) { AlarmLoop->Stop(); }
		bAlarmLoopOn = false;
		SetPhase(EA9StoryPhase::Off);
	}
}

void UA9StoryLoopSubsystem::RestartLoop()
{
	if (Phase == EA9StoryPhase::Flashback)
	{
		EndFlashback();
	}
	bEnabled = true;
	SetPhase(EA9StoryPhase::Boot);
}

void UA9StoryLoopSubsystem::ForceFlashback()
{
	if (Phase != EA9StoryPhase::Flashback && Phase != EA9StoryPhase::Off)
	{
		SetPhase(EA9StoryPhase::Flashback);
	}
}

void UA9StoryLoopSubsystem::SetPhase(EA9StoryPhase NewPhase)
{
	const EA9StoryPhase Old = Phase;
	Phase = NewPhase;
	PhaseTime = 0.f;
	UE_LOG(LogA9Story, Display, TEXT("[A9] Hikâye: %s -> %s (döngü %d)"), PhaseName(Old), PhaseName(NewPhase), LoopCount);

	ASpacecraftActor* C = ResolveCraft();
	switch (NewPhase)
	{
	case EA9StoryPhase::Boot:
		bFlashbackDone = false;
		++LoopCount;
		Fade(1.f, 1.f, 0.05f, true);   // siyahta başla
		if (C && C->GetSystemsComponent())
		{
			C->GetSystemsComponent()->SetElectronicsWarmupSeconds(4.5f);   // vakum tüpü ısınması
		}
		PlayOneShot(SndTubeWarm, 0.8f);
		break;

	case EA9StoryPhase::Descent:
		// ilk turun başlangıç yakıtı: sonraki turlar buna döner
		if (LoopStartMainFuelKg < 0.f && C && C->GetSystemsComponent())
		{
			const FShipSystemsState& St = C->GetSystemsComponent()->GetState();
			if (St.MainFuelKg > 0.f)
			{
				LoopStartMainFuelKg = St.MainFuelKg;
				LoopStartRCSFuelKg = St.RCSFuelKg;
			}
		}
		break;

	case EA9StoryPhase::Crisis:
		if (C)
		{
			C->GetFailureDirector()->TriggerFailure(EA9Failure::ProgramAlarm1202, -1.f, -1.f, TEXT("hikâye: yürütücü aşırı yükü"));
			if (USpacecraftAudioComponent* Au = C->GetAudio())
			{
				Au->AddStressImpulse(0.6f);
			}
		}
		PlayOneShot(SndCaution, 0.9f);
		break;

	case EA9StoryPhase::Flashback:
	{
		UWorld* World = GetWorld();
		UGameplayStatics::SetGlobalTimeDilation(World, FlashbackTimeDilation);
		PlayOneShot(SndFlashIn, 1.f);
		if (!ZaryaLoop)
		{
			ZaryaLoop = MakeLoop(SndZarya, 0.f);
		}
		if (UCameraComponent* Cam = ResolveViewCamera())
		{
			FlashCamera = Cam;
			SavedFOV = Cam->FieldOfView;
			bPPSaved = true;
		}
		// sınırsız (unbound) post-process hacmi: hangi kamera aktif olursa olsun 1957 film görüntüsü uygulanır
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (APostProcessVolume* V = World->SpawnActor<APostProcessVolume>(APostProcessVolume::StaticClass(), FTransform::Identity, SP))
		{
			V->bUnbound = true;
			V->Priority = 1000.f;
			V->BlendWeight = 1.f;
			FlashVolume = V;
		}
		Fade(0.f, 0.85f, 0.35f, false);   // kısa karartma darbesi: kesme hissi
		break;
	}

	case EA9StoryPhase::Recovery:
		PlayOneShot(SndQuindarOpen, 0.7f);
		break;

	case EA9StoryPhase::Outcome:
	{
		const float VS = FMath::Abs(LastTouchdownVS);
		if (VS <= 3.f)      { PlayOneShot(SndSuccess, 0.8f); }
		else if (VS <= 5.f) { PlayOneShot(SndCaution, 0.8f); }
		else                { PlayOneShot(SndCrash, 1.f); Fade(0.f, 1.f, 0.6f, true); }
		UE_LOG(LogA9Story, Display, TEXT("[A9] Sonuç: temas %.2f m/s -> %s"), VS,
			VS <= 3.f ? TEXT("YUMUŞAK İNİŞ") : (VS <= 5.f ? TEXT("SERT İNİŞ") : TEXT("KAYIP (kaza)")));
		break;
	}

	case EA9StoryPhase::Restarting:
		Fade(0.f, 1.f, 1.6f, true);
		PlayOneShot(SndQuindarClose, 0.7f);
		break;

	default:
		break;
	}
}

ASpacecraftActor* UA9StoryLoopSubsystem::ResolveCraft()
{
	if (!Craft.IsValid())
	{
		if (UWorld* World = GetWorld())
		{
			for (TActorIterator<ASpacecraftActor> It(World); It; ++It)
			{
				Craft = *It;
				break;
			}
		}
	}
	ASpacecraftActor* C = Craft.Get();
	if (C && !bTouchdownBound)
	{
		C->OnTouchdown.AddDynamic(this, &UA9StoryLoopSubsystem::HandleTouchdown);
		bTouchdownBound = true;
	}
	return C;
}

UCameraComponent* UA9StoryLoopSubsystem::ResolveViewCamera() const
{
	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	AActor* VT = PC ? PC->GetViewTarget() : nullptr;
	return VT ? VT->FindComponentByClass<UCameraComponent>() : nullptr;
}

void UA9StoryLoopSubsystem::StartDescent()
{
	ASpacecraftActor* C = ResolveCraft();
	if (!C)
	{
		return;
	}
	const float CurrentAlt = FMath::Max(C->GetTelemetryComponent()->GetTelemetry().TrueAltitude, 0.f);
	FVector Location = C->GetActorLocation();
	Location.Z += (StartAltitudeM - CurrentAlt) * 100.f;
	const FRotator Level(0.f, C->GetActorRotation().Yaw, 0.f);
	C->SetActorLocationAndRotation(Location, Level, false, nullptr, ETeleportType::TeleportPhysics);
	if (UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(C->GetRootComponent()))
	{
		Root->SetPhysicsLinearVelocity(FVector(0.f, 0.f, StartVerticalSpeed * 100.f));
		Root->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	C->ResetLandingState();
	C->GetFailureDirector()->ClearAllFailures();
	// Döngü bağlantısı: önceki turun kilitli MASTER ALARM'ı, gaz kolu ve yakıt tüketimi yeni tura taşınmaz
	// (aksi halde 2. tur alarm lambası/sesi yanık ve eksik yakıtla başlar).
	if (UCautionWarningComponent* CW = C->GetCautionWarningComponent())
	{
		CW->AcknowledgeMasterAlarm();
	}
	C->SetThrottleLever(0.f);
	if (LoopStartMainFuelKg >= 0.f && C->GetSystemsComponent())
	{
		C->GetSystemsComponent()->SetResourceLevels(LoopStartMainFuelKg, LoopStartRCSFuelKg, -1.f, -1.f);
	}
	C->GetGuidanceComputer()->SetProgram(0);
	C->GetGuidanceComputer()->SetProgram(63);
	DescentStartTime = FPlatformTime::Seconds();
	UE_LOG(LogA9Story, Display, TEXT("[A9] Alçalma: %.0f m, %.1f m/s, P63"), StartAltitudeM, StartVerticalSpeed);
}

void UA9StoryLoopSubsystem::HandleTouchdown(float VerticalSpeed, float HorizontalSpeed)
{
	// ışınlama anında yerdeki aracın verdiği sahte temas yok sayılır (uyanış ve alçalmanın ilk 3 sn'si)
	if (Phase == EA9StoryPhase::Boot || FPlatformTime::Seconds() - DescentStartTime < 3.0)
	{
		return;
	}
	LastTouchdownVS = VerticalSpeed;
	PlayOneShot(SndContact, 1.f);
	if (bEnabled && Phase != EA9StoryPhase::Outcome && Phase != EA9StoryPhase::Restarting && Phase != EA9StoryPhase::Off)
	{
		if (Phase == EA9StoryPhase::Flashback)
		{
			EndFlashback();
		}
		SetPhase(EA9StoryPhase::Outcome);
	}
}

void UA9StoryLoopSubsystem::Fade(float From, float To, float Seconds, bool bHold)
{
	UWorld* World = GetWorld();
	if (APlayerCameraManager* PCM = World ? UGameplayStatics::GetPlayerCameraManager(World, 0) : nullptr)
	{
		PCM->StartCameraFade(From, To, Seconds, FLinearColor::Black, false, bHold);
	}
}

void UA9StoryLoopSubsystem::PlayOneShot(USoundBase* Sound, float Volume, float Pitch)
{
	if (Sound && GetWorld())
	{
		UGameplayStatics::PlaySound2D(GetWorld(), Sound, Volume, Pitch);
	}
}

UAudioComponent* UA9StoryLoopSubsystem::MakeLoop(USoundBase* Sound, float Volume)
{
	if (!Sound || !GetWorld())
	{
		return nullptr;
	}
	UAudioComponent* A = UGameplayStatics::CreateSound2D(GetWorld(), Sound, 1.f, 1.f, 0.f, nullptr, false, false);
	if (A)
	{
		A->SetVolumeMultiplier(FMath::Max(Volume, 0.001f));
		A->Play();
	}
	return A;
}

void UA9StoryLoopSubsystem::TickAudio(float RealDt)
{
	ASpacecraftActor* C = Craft.Get();
	if (!CabinLoop) { CabinLoop = MakeLoop(SndCabin, 0.22f); }
	if (!EngineLoop) { EngineLoop = MakeLoop(SndEngine, 0.001f); }
	if (!StaticLoop) { StaticLoop = MakeLoop(SndStatic, 0.05f); }

	const bool bFlash = Phase == EA9StoryPhase::Flashback;
	float Throttle = 0.f;
	bool bFlying = false;
	bool bMaster = false;
	if (C)
	{
		const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
		Throttle = FMath::Clamp(T.MainThrottle, 0.f, 1.f);
		bFlying = !C->HasLanded() && T.TrueAltitude > 0.3f;
		bMaster = C->GetCautionWarningComponent() && C->GetCautionWarningComponent()->IsMasterAlarmActive();
	}
	// ---- BATCH 4: itki = gerçek gaz x itki ölçeği (motor tüyüyle aynı formül) ----
	float RCS = 0.f;
	float Muffle = 0.f;
	bool bExternal = false;
	if (C)
	{
		if (const USpacecraftFlightComponent* F = C->GetFlightComponent())
		{
			Throttle = FMath::Clamp(F->GetActualThrottle() * F->GetThrustScale(), 0.f, 1.f);
			RCS = FMath::Clamp(F->GetRCSActivity(), 0.f, 1.f);
		}
		if (const USpacecraftAudioComponent* Au = C->GetAudio())
		{
			Muffle = Au->GetMuffle();
			bExternal = Au->IsExternalView();
		}
	}
	if (ExternalOverride >= 0) { bExternal = ExternalOverride > 0; }
	SmoothedThrust = FMath::FInterpTo(SmoothedThrust, (bFlying && !bFlash) ? Throttle : 0.f, RealDt, 4.f);
	const float Th = SmoothedThrust;

	// Vakum: dışarıda hava yok. Kokpitte motor yalnızca yapıdan iletilir (alçak geçiren),
	// gövde kamerasında daha da boğuk ve kabin havası (havalandırma) hiç duyulmaz.
	const float EngineCutHz = bExternal ? 380.f : FMath::Lerp(1500.f, 2600.f, Th);
	const float CabinCutHz = FMath::Exp(FMath::Lerp(FMath::Loge(16000.f), FMath::Loge(900.f), Muffle));
	if (!RumbleLoop) { RumbleLoop = MakeLoop(SndEngine, 0.001f); if (RumbleLoop) { RumbleLoop->SetLowPassFilterEnabled(true); RumbleLoop->SetLowPassFilterFrequency(160.f); } }
	if (!RCSLoop) { RCSLoop = MakeLoop(SndEngine, 0.001f); if (RCSLoop) { RCSLoop->SetLowPassFilterEnabled(true); RCSLoop->SetLowPassFilterFrequency(3200.f); } }

	float EngineVol = 0.001f, RumbleVol = 0.001f, RCSVol = 0.001f, CabinVol = 0.001f;
	if (EngineLoop)
	{
		const float Target = (bFlying && !bFlash) ? (0.10f + 0.70f * Th) * (bExternal ? 0.55f : 1.f) : 0.001f;
		const float Cur = EngineLoop->VolumeMultiplier;
		EngineVol = FMath::Max(FMath::FInterpTo(Cur, Target, RealDt, 3.f), 0.001f);
		EngineLoop->SetVolumeMultiplier(EngineVol);
		EngineLoop->SetPitchMultiplier(0.88f + 0.28f * Th);
		EngineLoop->SetLowPassFilterEnabled(true);
		EngineLoop->SetLowPassFilterFrequency(EngineCutHz);
	}
	if (RumbleLoop)
	{
		// Gövde rezonansı: kalın, perdesi düşük, itkiyle karesel büyür; hafif nabız.
		const float Pulse = 1.f + 0.08f * FMath::Sin(PhaseTime * 9.3f) * Th;
		RumbleVol = FMath::Max((bFlying && !bFlash) ? 0.85f * Th * Th * Pulse : 0.f, 0.001f);
		RumbleLoop->SetVolumeMultiplier(RumbleVol);
		RumbleLoop->SetPitchMultiplier(0.5f + 0.1f * Th);
	}
	if (RCSLoop)
	{
		RCSVol = FMath::Max((!bFlash && RCS > 0.02f) ? 0.30f * RCS * (bExternal ? 0.4f : 1.f) : 0.f, 0.001f);
		RCSLoop->SetVolumeMultiplier(RCSVol);
		RCSLoop->SetPitchMultiplier(2.1f);
	}
	if (StaticLoop)
	{
		StaticLoop->SetVolumeMultiplier(bFlash ? 0.45f : 0.05f);
	}
	if (CabinLoop)
	{
		CabinVol = bFlash ? 0.06f : (bExternal ? 0.001f : 0.20f);
		CabinLoop->SetVolumeMultiplier(CabinVol);
		CabinLoop->SetLowPassFilterEnabled(true);
		CabinLoop->SetLowPassFilterFrequency(CabinCutHz);
	}
	AudioDebug = { EngineVol, RumbleVol, RCSVol, CabinVol, EngineCutHz, CabinCutHz, Th, bExternal ? 1.f : 0.f };
	// MASTER ALARM sesi uyarı bileşenine bağlı; geri dönüş sırasında bastırılır (zaman donmuş gibi)
	const bool bWantAlarm = bMaster && !bFlash;
	if (bWantAlarm != bAlarmLoopOn)
	{
		bAlarmLoopOn = bWantAlarm;
		if (bWantAlarm)
		{
			if (!AlarmLoop) { AlarmLoop = MakeLoop(SndAlarm, 0.55f); }
			else { AlarmLoop->SetVolumeMultiplier(0.55f); AlarmLoop->Play(); }
		}
		else if (AlarmLoop)
		{
			AlarmLoop->Stop();
		}
	}
	if (ZaryaLoop)
	{
		ZaryaLoop->SetVolumeMultiplier(bFlash ? FMath::Max(SmoothStep01(PhaseTime / 1.5f) * 0.7f, 0.001f) : 0.001f);
	}
}

void UA9StoryLoopSubsystem::TickFlashbackVisual(float Alpha)
{
	const float A = FMath::Clamp(Alpha, 0.f, 1.f);
	if (APostProcessVolume* V = FlashVolume.Get())
	{
		FPostProcessSettings& PP = V->Settings;
		// 1957 film negatifi: sepya, düşük doygunluk, kalın gren, ağır vinyet, hafif renk kayması
		PP.bOverride_ColorSaturation = true;
		PP.ColorSaturation = FMath::Lerp(FVector4(1, 1, 1, 1), FVector4(0.15f, 0.15f, 0.15f, 1.f), A);
		PP.bOverride_ColorGain = true;
		PP.ColorGain = FMath::Lerp(FVector4(1, 1, 1, 1), FVector4(1.55f, 1.3f, 0.92f, 1.f), A);
		PP.bOverride_ColorContrast = true;
		PP.ColorContrast = FMath::Lerp(FVector4(1, 1, 1, 1), FVector4(1.12f, 1.12f, 1.12f, 1.f), A);
		PP.bOverride_FilmGrainIntensity = true;
		PP.FilmGrainIntensity = FMath::Lerp(0.f, 0.9f, A);
		PP.bOverride_VignetteIntensity = true;
		PP.VignetteIntensity = FMath::Lerp(0.4f, 1.15f, A);
		PP.bOverride_SceneFringeIntensity = true;
		PP.SceneFringeIntensity = FMath::Lerp(0.f, 2.5f, A);
		// eski CRT/projeksiyon titremesi
		const float Flicker = 1.f + 0.12f * A - 0.09f * A * (0.5f + 0.5f * FMath::Sin(PhaseTime * 47.f) * FMath::Sin(PhaseTime * 13.f));
		PP.bOverride_ColorGamma = true;
		PP.ColorGamma = FVector4(Flicker, Flicker, Flicker, 1.f);
		V->BlendWeight = 1.f;
	}
	if (UCameraComponent* Cam = FlashCamera.Get())
	{
		Cam->SetFieldOfView(FMath::Lerp(SavedFOV, SavedFOV * 0.82f, A));
	}
}

void UA9StoryLoopSubsystem::EndFlashback()
{
	if (UCameraComponent* Cam = FlashCamera.Get())
	{
		if (bPPSaved)
		{
			Cam->SetFieldOfView(SavedFOV);
		}
	}
	if (APostProcessVolume* V = FlashVolume.Get())
	{
		V->Destroy();
	}
	FlashVolume.Reset();
	bPPSaved = false;
	FlashCamera.Reset();
	UGameplayStatics::SetGlobalTimeDilation(GetWorld(), 1.f);
	if (ZaryaLoop)
	{
		ZaryaLoop->SetVolumeMultiplier(0.001f);
	}
	bFlashbackDone = true;
}

void UA9StoryLoopSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || !World->HasBegunPlay())
	{
		return;
	}
	const float RealDt = FMath::Min(FApp::GetDeltaTime(), 0.1f);
	PhaseTime += RealDt;

	ASpacecraftActor* C = ResolveCraft();
	TickAudio(RealDt);
	if (!bEnabled || !C)
	{
		return;
	}

	const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
	switch (Phase)
	{
	case EA9StoryPhase::Boot:
		// 1.2 sn siyah: araç irtifaya alınır; sonra 3.5 sn'de açılır, telsiz kanalı açılır
		if (PhaseTime > 0.4f && PhaseTime - RealDt <= 0.4f)
		{
			StartDescent();
		}
		if (PhaseTime > 1.2f && PhaseTime - RealDt <= 1.2f)
		{
			Fade(1.f, 0.f, 3.5f, false);
			PlayOneShot(SndQuindarOpen, 0.7f);
		}
		if (PhaseTime > 4.8f)
		{
			SetPhase(EA9StoryPhase::Descent);
		}
		break;

	case EA9StoryPhase::Descent:
		if (!bFlashbackDone && T.TrueAltitude > 0.f && T.TrueAltitude < CrisisAltitudeM)
		{
			SetPhase(EA9StoryPhase::Crisis);
		}
		break;

	case EA9StoryPhase::Crisis:
		// alarm 1.6 sn çalar, sonra geri dönüş kırılması
		if (PhaseTime > 1.6f)
		{
			SetPhase(EA9StoryPhase::Flashback);
		}
		break;

	case EA9StoryPhase::Flashback:
	{
		const float In = SmoothStep01(PhaseTime / 1.2f);
		const float Out = SmoothStep01((FlashbackSeconds - PhaseTime) / 0.6f);
		TickFlashbackVisual(FMath::Min(In, Out));
		if (PhaseTime > 0.35f && PhaseTime - RealDt <= 0.35f)
		{
			Fade(0.85f, 0.f, 0.9f, false);
		}
		if (PhaseTime >= FlashbackSeconds)
		{
			EndFlashback();
			PlayOneShot(SndFlashOut, 1.f);
			Fade(1.f, 0.f, 0.45f, false);   // sert kesme: kokpite dönüş
			if (USpacecraftAudioComponent* Au = C->GetAudio())
			{
				Au->AddStressImpulse(0.8f);
			}
			SetPhase(EA9StoryPhase::Recovery);
		}
		break;
	}

	case EA9StoryPhase::Recovery:
		break;   // oyuncu RSET + P64/P66 ile iner; temas HandleTouchdown'da

	case EA9StoryPhase::Outcome:
		if (PhaseTime > OutcomeHoldSeconds)
		{
			SetPhase(EA9StoryPhase::Restarting);
		}
		break;

	case EA9StoryPhase::Restarting:
		if (PhaseTime > 2.0f)
		{
			SetPhase(EA9StoryPhase::Boot);
		}
		break;

	default:
		break;
	}
}
