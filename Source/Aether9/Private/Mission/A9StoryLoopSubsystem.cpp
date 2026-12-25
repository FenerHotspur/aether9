// A9StoryLoopSubsystem.cpp — bkz. A9StoryLoopSubsystem.h

#include "Mission/A9StoryLoopSubsystem.h"
#include "Horizon/A9FarTerrain.h"
#include "Audio/A9SoundscapeSubsystem.h"
#include "Radio/A9RadioSubsystem.h"
#include "Mission/A9FlightLog.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Mission/A9MissionProgram.h"
#include "Player/A9HelmetSubsystem.h"
#include "Player/AstronautPawn.h"

#include "Audio/SpacecraftAudioComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/HullCameraDirectorComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "InputCoreTypes.h"
#include "Components/AudioComponent.h"
#include "Core/Aether9CVars.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/Engine.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/TextureCube.h"
#include "Components/SkyLightComponent.h"
#include "Components/LightComponent.h"
#include "Components/LightComponentBase.h"
#include "Components/MeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "HAL/PlatformTime.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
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
#include "Spacecraft/SpacecraftWarnings.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Story, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarStoryAuto(
		TEXT("a9.Hikaye.Otomatik"), 1,
		TEXT("Hikâye döngüsü oyun başında kendiliğinden başlasın mı (1) / kapalı (0)."),
		ECVF_Default);

	// Ufuk küresi (arazinin ötesindeki zemin) alçak güneşte araziden çok daha koyu kalıyordu ("geçişten sonra karanlık yüzey").
	// Küre zemine dönüşürken taban ışığı araziye eşitlenir, güneş kazancı azaltılır: aksi halde sonuç, kürenin o an hangi
	// yüzünün (gölgeli / güneşli kabartma) denk geldiğine bağlıydı. Yörüngedeki Ay görünümü değişmez.
	TAutoConsoleVariable<FString> CVarHorizonLook(
		TEXT("a9.AyZemin"), TEXT("0.7 0.02"),
		TEXT("Ufuk kuresinin zemin hali: <gunes kazanci> <taban isigi>. Eski gorunum: 1 0.0004"),
		ECVF_Default);

	// Kürenin yüzü koyu denizler ve açık yaylalar içerir: inişe geçildiğinde hangi yüzü denk gelirse ufuk o parlaklıkta kalıyordu.
	// Zemine dönüşürken en kısa yoldan hep aynı, araziyle eşleşen yüze getirilir.
	TAutoConsoleVariable<float> CVarHorizonSpin(
		TEXT("a9.AyZeminDonus"), 204.f,
		TEXT("Ufuk kuresinin zemin halindeki sabit donus acisi (derece)."),
		ECVF_Default);

	TAutoConsoleVariable<int32> CVarOrbitStart(
		TEXT("a9.Yorunge.Baslangic"), 1,
		TEXT("NEW GAME Ay yörüngesinde başlasın (1) / doğrudan alçalma (0). Komut satırı: -A9Yorunge=0"),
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

	FAutoConsoleCommandWithWorldAndArgs CmdSky(TEXT("a9.Gok"), TEXT("Gök ışığı: durum | yenile (sahneyi yeniden yakalar)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			for (TActorIterator<ASkyLight> It(World); It; ++It)
			{
				USkyLightComponent* Sky = It->GetLightComponent();
				if (!Sky) { continue; }
				if (Args.Num() && Args[0] == TEXT("yenile")) { Sky->SetCaptureIsDirty(); }
				UE_LOG(LogTemp, Display, TEXT("[A9] GOK %s: şiddet %.3f, görünür %d, hareket %d, kaynak %d, sürekli %d, yer %s"), *It->GetName(), Sky->Intensity, Sky->IsVisible(), static_cast<int32>(Sky->Mobility), static_cast<int32>(Sky->SourceType), Sky->bRealTimeCapture, *It->GetActorLocation().ToCompactString());
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs CmdOrbit(
		TEXT("a9.Yorunge"),
		TEXT("Yörünge yaklaşması: a9.Yorunge 0 (kapalı) | 1 (açık, baştan) | atla (yüzeye geç) | zemin0 / zemin1 (uzak ufuk küresi) | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9StoryLoopSubsystem* S = FindStory(World);
			if (!S)
			{
				return;
			}
			const FString A = Args.Num() ? Args[0].ToLower() : TEXT("durum");
			if (A == TEXT("0")) { S->SetOrbitStartEnabled(false); S->AbortOrbit(); }
			else if (A == TEXT("zemin0")) { S->SetMoonBackdropEnabled(false); }
			else if (A == TEXT("zemin1")) { S->SetMoonBackdropEnabled(true); }
			else if (A == TEXT("1")) { S->SetOrbitStartEnabled(true); S->SetEnabled(true); S->RestartLoop(); }
			else if (A == TEXT("atla")) { S->SkipOrbit(); }
			const TArray<float> D = S->GetOrbitDebug();
			UE_LOG(LogA9Story, Display, TEXT("[A9] Yörünge: %s | aşama %s | irtifa %.0f m | yatay %.0f m/s | düşey %.1f m/s | ilerleme %.2f"),
				S->IsOrbitActive() ? TEXT("aktif") : TEXT("kapalı"), UA9StoryLoopSubsystem::PhaseName(S->GetPhase()),
				D.Num() > 3 ? D[0] : 0.f, D.Num() > 3 ? D[1] : 0.f, D.Num() > 3 ? D[2] : 0.f, D.Num() > 3 ? D[3] : 0.f);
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
	case EA9StoryPhase::Orbit:      return TEXT("0 Yörünge (gözlem)");
	case EA9StoryPhase::Deorbit:    return TEXT("0 Yörüngeden çıkış (fren)");
	case EA9StoryPhase::Handoff:    return TEXT("0 Yüzeye geçiş");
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
	// Şablon haritadan kalan gökyüzü küpü (21 MB): ışık sahneden yakalanıyorsa hiç kullanılmaz, bellekte tutulmaz.
	for (TActorIterator<ASkyLight> It(&InWorld); It; ++It)
	{
		USkyLightComponent* Sky = It->GetLightComponent();
		if (!Sky || !Sky->Cubemap) { continue; }
		UE_LOG(LogTemp, Display, TEXT("[A9] Gök ışığı küpü: %s, kaynak %d"), *GetNameSafe(Sky->Cubemap.Get()), static_cast<int32>(Sky->SourceType));
		if (Sky->SourceType == ESkyLightSourceType::SLS_CapturedScene) { Sky->Cubemap = nullptr; }
	}
	int32 CmdValue = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9Hikaye="), CmdValue))
	{
		CVarStoryAuto->Set(CmdValue, ECVF_SetByCommandline);
	}
	bEnabled = CVarStoryAuto.GetValueOnGameThread() != 0;
	int32 OrbitValue = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9Yorunge="), OrbitValue))
	{
		CVarOrbitStart->Set(OrbitValue, ECVF_SetByCommandline);
	}
	bOrbitStart = CVarOrbitStart.GetValueOnGameThread() != 0;
	LoadSounds();
	SetPhase(bEnabled ? EA9StoryPhase::Boot : EA9StoryPhase::Off);
}

void UA9StoryLoopSubsystem::Deinitialize()
{
	HiddenSurface.Reset();
	SkyBodies.Reset();
	MoonActor = nullptr;
	MoonMID = nullptr;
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
	SndBreath = LoadA9Sound(TEXT("SW_A9_Nefes"));
	SndQuindarOpen = LoadA9Sound(TEXT("SW_A9_QuindarAc"));
	SndQuindarClose = LoadA9Sound(TEXT("SW_A9_QuindarKapa"));
	SndZarya = LoadA9Sound(TEXT("SW_A9_ZaryaBip"));
	SndHeart = LoadA9Sound(TEXT("SW_A9_Kalp"));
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
		EndOrbit(false);   // O1: küre kalkar, yüzey geri gelir, araç gerçek fiziğe döner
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
	EndOrbit(true);
	bEnabled = true;
	bOrbitNextBoot = true;   // NEW GAME / a9.Hikaye 1: yörüngeden başla
	SetPhase(EA9StoryPhase::Boot);
}

void UA9StoryLoopSubsystem::RestartFromDescent()
{
	RestartLoop();
	bOrbitNextBoot = false;
}

void UA9StoryLoopSubsystem::PrepareLanded(const FTransform& Where)
{
	EndOrbit(true);
	bEnabled = true;
	bOrbitNextBoot = false;
	Phase = EA9StoryPhase::Boot;   // StartDescent'in sahte teması yok sayılsın
	StartDescent();
	if (ASpacecraftActor* C = ResolveCraft())
	{
		C->SetActorTransform(Where, false, nullptr, ETeleportType::TeleportPhysics);
		if (UPrimitiveComponent* R = Cast<UPrimitiveComponent>(C->GetRootComponent())) { R->SetPhysicsLinearVelocity(FVector::ZeroVector); R->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector); }
	}
	UpdateMoon(0.f, 1.f);
	PhaseTime = 0.f;
}

void UA9StoryLoopSubsystem::ForceFlashback()
{
	if (bOrbitActive)
	{
		return;   // yörüngede kırılma yok
	}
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
	UA9CinematicDirector* Cine = GetWorld()->GetSubsystem<UA9CinematicDirector>();
	const APlayerController* CinePC = GetWorld()->GetFirstPlayerController();
	AAstronautPawn* Pilot = CinePC ? Cast<AAstronautPawn>(CinePC->GetPawn()) : nullptr;
	if (Old == EA9StoryPhase::Crisis && Pilot) { Pilot->SetQuickFocusHeld(false); }
	if (Cine && Cine->IsBusy()) { Cine->Stop(TEXT("aşama değişti")); }
	if (Cine)
	{
		if (NewPhase == EA9StoryPhase::Orbit && !(GetWorld()->GetSubsystem<UA9MissionProgram>() && GetWorld()->GetSubsystem<UA9MissionProgram>()->IsPowerUpActive())) { Cine->Play(TEXT("Orbit"), 0.6f); }
		else if (NewPhase == EA9StoryPhase::Deorbit) { Cine->Play(TEXT("Ignition"), 0.5f); }
		else if (NewPhase == EA9StoryPhase::Descent && (Old == EA9StoryPhase::Orbit || Old == EA9StoryPhase::Deorbit)) { Cine->Play(TEXT("Surface"), 0.5f); }
	}
	switch (NewPhase)
	{
	case EA9StoryPhase::Boot:
		ResetVerdict();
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
		// Bakış alarm veren bilgisayara döner (var olan hızlı odak); kumanda ve alarm işleyişi değişmez.
		if (Pilot && UA9CinematicDirector::IsEnabled() && CinePC->GetViewTarget() == Pilot) { Pilot->SetQuickFocusHeld(true); }
		break;

	case EA9StoryPhase::Flashback:
	{
		UWorld* World = GetWorld();
		UGameplayStatics::SetGlobalTimeDilation(World, FlashbackTimeDilation);
		Calm = BreathHeld = 0.f;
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
		if (APlayerController* PC = World->GetFirstPlayerController(); PC && Pilot && PC->GetViewTarget() != Pilot)
		{
			PanicSavedView = PC->GetViewTarget();   // panik hep pilotun gözünden yaşanır
			PC->SetViewTargetWithBlend(Pilot, 0.f);
		}
		if (UHullCameraDirectorComponent* D = C ? C->FindComponentByClass<UHullCameraDirectorComponent>() : nullptr) { D->SetPlayerControlLocked(true); }
		// sınırsız (unbound) post-process hacmi: 1957 karelerinin pozu ve soğuk rengi
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (APostProcessVolume* V = World->SpawnActor<APostProcessVolume>(APostProcessVolume::StaticClass(), FTransform::Identity, SP))
		{
			V->bUnbound = true;
			V->Priority = 1000.f;
			V->BlendWeight = 1.f;
			FlashVolume = V;
		}
		break;
	}

	case EA9StoryPhase::Recovery:
		PlayOneShot(SndQuindarOpen, 0.7f);
		break;

	case EA9StoryPhase::Deorbit:
		// fren başladı: telsiz kanalı açılır, kısa nabız sıçraması
		PlayOneShot(SndQuindarOpen, 0.6f);
		if (C && C->GetAudio())
		{
			C->GetAudio()->AddStressImpulse(0.25f);
		}
		break;

	case EA9StoryPhase::Outcome:
	{
		if (Verdict == EA9LandingVerdict::Soft)      { PlayOneShot(SndSuccess, 0.8f); }
		else if (Verdict == EA9LandingVerdict::Hard) { PlayOneShot(SndCaution, 0.8f); }
		else                                        { ApplyFailureEffects(); }
		// Temas anında kısa sessizlik kokpitte yaşanır, sonra dışarıdan bakılır. Başarısız inişte sinematik yoktur.
		if (UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>(); Verdict == EA9LandingVerdict::Soft && Moon && Moon->StartQuietMoment(C, 2.2f)) {}
		else if (Cine && Verdict == EA9LandingVerdict::Soft) { Cine->Play(TEXT("SoftLanding"), 2.2f); }
		else if (Cine && Verdict == EA9LandingVerdict::Hard) { Cine->Play(TEXT("HardLanding"), 1.6f); }
		UE_LOG(LogA9Story, Display, TEXT("[A9] Sonuç: düşey %.2f, yatay %.2f m/s, eğim %.1f, yakıt %%%.0f -> %s (sebep %d)"),
			LastTouchdownVS, LastTouchdownHS, LastTouchdownTilt, LastTouchdownFuel * 100.f,
			Verdict == EA9LandingVerdict::Soft ? TEXT("YUMUŞAK İNİŞ") : (Verdict == EA9LandingVerdict::Hard ? TEXT("SERT İNİŞ") : TEXT("BAŞARISIZ")),
			static_cast<int32>(VerdictReason));
		FA9FlightLogEntry Entry;
		Entry.When = FDateTime::Now();
		Entry.Verdict = static_cast<uint8>(Verdict);
		Entry.Reason = static_cast<uint8>(VerdictReason);
		Entry.VerticalSpeed = LastTouchdownVS;
		Entry.HorizontalSpeed = LastTouchdownHS;
		Entry.TiltDeg = LastTouchdownTilt;
		Entry.FuelFraction = LastTouchdownFuel;
		Entry.bAssisted = Aether9CVars::IsEasyMode();
		A9FlightLog::Add(Entry);
		if (UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>()) { Program->OnLunarResult(Entry); }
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

FVector UA9StoryLoopSubsystem::HomeAbove(ASpacecraftActor* C, float AltitudeM, float CurrentAltM)
{
	FVector L = C->GetActorLocation();
	if (!bHomeKnown) { HomeBase = L; bHomeKnown = true; }
	if (UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()) { HomeLocation = Moon->PickHome(HomeBase); } else { HomeLocation = HomeBase; }
	if (FVector::Dist2D(L, HomeLocation) > 3000.0)
	{
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Home), true, C);
		TArray<AActor*> Attached;
		C->GetAttachedActors(Attached, true, true);
		Q.AddIgnoredActors(Attached);
		FHitResult H;
		if (GetWorld()->LineTraceSingleByChannel(H, FVector(HomeLocation.X, HomeLocation.Y, 1.0e6), FVector(HomeLocation.X, HomeLocation.Y, -1.0e6), ECC_Visibility, Q))
		{
			UE_LOG(LogA9Story, Display, TEXT("[A9] Araç başlangıç bölgesine alındı (%.0f m sürüklenmişti)"), FVector::Dist2D(L, HomeLocation) * 0.01);
			return FVector(HomeLocation.X, HomeLocation.Y, H.ImpactPoint.Z + C->GetTelemetryComponent()->GetFootpadOffsetCm() + AltitudeM * 100.0);
		}
	}
	L.Z += (AltitudeM - CurrentAltM) * 100.0;
	return L;
}

void UA9StoryLoopSubsystem::StartDescent()
{
	ASpacecraftActor* C = ResolveCraft();
	if (!C)
	{
		return;
	}
	const float CurrentAlt = FMath::Max(C->GetTelemetryComponent()->GetTelemetry().TrueAltitude, 0.f);
	const UA9MissionProgram* Plan = GetWorld()->GetSubsystem<UA9MissionProgram>();
	const bool bSchool = Plan && Plan->GetActive() && Plan->GetActive()->bSchool;
	const float FromM = bSchool ? 120.f : StartAltitudeM, FromVS = bSchool ? 0.f : StartVerticalSpeed;
	const FVector Location = HomeAbove(C, FromM, CurrentAlt);
	const FRotator Level(0.f, C->GetActorRotation().Yaw, 0.f);
	C->SetActorLocationAndRotation(Location, Level, false, nullptr, ETeleportType::TeleportPhysics);
	if (UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(C->GetRootComponent()))
	{
		Root->SetPhysicsLinearVelocity(FVector(0.f, 0.f, FromVS * 100.f));
		Root->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	C->ResetLandingState();
	ApplyEasyDifficulty();
	C->GetFailureDirector()->ClearAllFailures();
	C->GetSystemsComponent()->ResetBusTrips();   // önceki denemede atan sigorta yeni turu kilitlemesin
	// Döngü bağlantısı: önceki turun kilitli MASTER ALARM'ı, gaz kolu ve yakıt tüketimi yeni tura taşınmaz
	// (aksi halde 2. tur alarm lambası/sesi yanık ve eksik yakıtla başlar).
	if (UCautionWarningComponent* CW = C->GetCautionWarningComponent())
	{
		CW->SetWarning(Aether9Warnings::EngineThrust, false);
		CW->AcknowledgeMasterAlarm();
	}
	C->SetThrottleLever(0.f);
	if (LoopStartMainFuelKg >= 0.f && C->GetSystemsComponent())
	{
		C->GetSystemsComponent()->SetResourceLevels(LoopStartMainFuelKg, LoopStartRCSFuelKg, -1.f, -1.f);
	}
	if (UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>()) { Program->OnDescentStart(C, LoopStartMainFuelKg); }
	C->GetGuidanceComputer()->SetProgram(0);
	C->GetGuidanceComputer()->SetProgram(63);
	if (bSchool) { bFlashbackDone = true; }
	DescentStartTime = FPlatformTime::Seconds();
	// O1: uzak ufuk (Ay küresi arazinin altında dev zemin olarak durur; pencerede siyah boşluk yerine ufuk)
	if (bMoonBackdrop)
	{
		MoonGround = FVector(Location.X, Location.Y, Location.Z - FromM * 100.0 - 250.0);
		PushSkyBodies();
		SpawnMoon();
		UpdateMoon(0.f, 1.f);
	}
	UE_LOG(LogA9Story, Display, TEXT("[A9] Alçalma: %.0f m, %.1f m/s, P63"), FromM, FromVS);
}

void UA9StoryLoopSubsystem::HandleTouchdown(float VerticalSpeed, float HorizontalSpeed)
{
	// ışınlama anında yerdeki aracın verdiği sahte temas yok sayılır (uyanış ve alçalmanın ilk 3 sn'si)
	if (Phase == EA9StoryPhase::Boot || bOrbitActive || FPlatformTime::Seconds() - DescentStartTime < 3.0)
	{
		return;
	}
	PlayOneShot(SndContact, 1.f);
	if (bEnabled && Phase != EA9StoryPhase::Outcome && Phase != EA9StoryPhase::Restarting && Phase != EA9StoryPhase::Off)
	{
		if (Phase == EA9StoryPhase::Flashback)
		{
			EndFlashback();
		}
		RecordTouchdown(VerticalSpeed, HorizontalSpeed);
		Verdict = JudgeLanding(LastTouchdownVS, LastTouchdownHS, LastTouchdownTilt, VerdictReason);
		if (bFuelOut && Verdict == EA9LandingVerdict::Failed)
		{
			VerdictReason = EA9LandingReason::FuelOut;
		}
		SetPhase(EA9StoryPhase::Outcome);
	}
}

// ---------------------------------------------------------------------------
// İniş sonucu
// ---------------------------------------------------------------------------

EA9LandingVerdict UA9StoryLoopSubsystem::JudgeLanding(float VerticalSpeed, float HorizontalSpeed, float TiltDeg, EA9LandingReason& OutReason)
{
	// Sınırlar: yumuşak 3 / 1.5 m/s / 12 derece; iniş takımının dayanabildiği en fazla 5 / 3.5 m/s / 25 derece.
	const float V = FMath::Abs(VerticalSpeed);
	const float H = FMath::Abs(HorizontalSpeed);
	const float A = FMath::Abs(TiltDeg);
	OutReason = EA9LandingReason::None;
	if (V > 5.f)  { OutReason = EA9LandingReason::SinkRate; return EA9LandingVerdict::Failed; }
	if (H > 3.5f) { OutReason = EA9LandingReason::Drift;    return EA9LandingVerdict::Failed; }
	if (A > 25.f) { OutReason = EA9LandingReason::Tilt;     return EA9LandingVerdict::Failed; }
	if (V > 3.f)  { OutReason = EA9LandingReason::SinkRate; return EA9LandingVerdict::Hard; }
	if (H > 1.5f) { OutReason = EA9LandingReason::Drift;    return EA9LandingVerdict::Hard; }
	if (A > 12.f) { OutReason = EA9LandingReason::Tilt;     return EA9LandingVerdict::Hard; }
	return EA9LandingVerdict::Soft;
}

void UA9StoryLoopSubsystem::ApplyEasyDifficulty()
{
	// Kolay mod: rastgele arıza ve seyir hatası yok (Training). Normal modda projenin zorluk ayarı aynen kullanılır.
	UFailureDirectorComponent* FD = Craft.IsValid() ? Craft->GetFailureDirector() : nullptr;
	if (!FD)
	{
		return;
	}
	const bool bCalm = Aether9CVars::GetRealism() < 2;   // Guided ve Standard: rastgele arıza yok
	if (bCalm && !bEasyDifficultyApplied && FD->GetDifficulty() == EA9Difficulty::Standard)
	{
		FD->SetDifficulty(EA9Difficulty::Training);
		bEasyDifficultyApplied = true;
	}
	else if (!bCalm && bEasyDifficultyApplied)
	{
		FD->SetDifficulty(EA9Difficulty::Standard);
		bEasyDifficultyApplied = false;
	}
}

void UA9StoryLoopSubsystem::ResetVerdict()
{
	Verdict = EA9LandingVerdict::None;
	VerdictReason = EA9LandingReason::None;
	bFuelOut = false;
	FuelOutTime = 0.f;
}

void UA9StoryLoopSubsystem::RecordTouchdown(float VerticalSpeed, float HorizontalSpeed)
{
	LastTouchdownVS = VerticalSpeed;
	LastTouchdownHS = HorizontalSpeed;
	if (const ASpacecraftActor* C = Craft.Get())
	{
		LastTouchdownTilt = C->GetTelemetryComponent()->GetTelemetry().TiltDeg;
		LastTouchdownFuel = C->GetSystemsComponent()->GetState().MainFuelFraction;
	}
}

void UA9StoryLoopSubsystem::ApplyFailureEffects()
{
	// Kısa kararma darbesi, sonra karanlık kabinde MASTER ALARM: sonuç mesaj ünitesinden okunabilsin diye görüntü geri gelir.
	PlayOneShot(SndCrash, 1.f);
	Fade(1.f, 0.f, 2.2f, false);
	if (ASpacecraftActor* C = Craft.Get())
	{
		if (UCautionWarningComponent* CW = C->GetCautionWarningComponent())
		{
			CW->SetWarning(Aether9Warnings::EngineThrust, true);
		}
		if (USpacecraftAudioComponent* Au = C->GetAudio())
		{
			Au->AddStressImpulse(1.f);
		}
	}
}

bool UA9StoryLoopSubsystem::TickFuelExhaustion(float RealDt)
{
	ASpacecraftActor* C = Craft.Get();
	if (!C || bOrbitActive || C->HasLanded() || C->GetSystemsComponent()->GetState().TotalMassKg <= 0.f)
	{
		return false;
	}
	if (C->GetSystemsComponent()->GetState().MainFuelKg > 0.01f)
	{
		bFuelOut = false;
		FuelOutTime = 0.f;
		return false;
	}
	if (!bFuelOut)
	{
		bFuelOut = true;
		PlayOneShot(SndCaution, 1.f);
		UE_LOG(LogA9Story, Display, TEXT("[A9] Ana yakıt bitti: %.0f m"), C->GetTelemetryComponent()->GetTelemetry().TrueAltitude);
	}
	FuelOutTime += RealDt;
	const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
	// Alçaktaysa temas belirler (yumuşak düşerse hâlâ iniştir); yüksekteyse uzun düşüş beklenmez.
	if (FuelOutTime >= FuelOutVerdictDelay && T.TrueAltitude > 30.f)
	{
		RecordTouchdown(T.VerticalSpeed, T.HorizontalSpeed);
		Verdict = EA9LandingVerdict::Failed;
		VerdictReason = EA9LandingReason::FuelOut;
		SetPhase(EA9StoryPhase::Outcome);
		return true;
	}
	return false;
}

void UA9StoryLoopSubsystem::LeaveOutcome()
{
	// "Moon and Home": başarılı inişten sonra Dünya'ya dönüş gelir (bu döngüyü o kapatır); diğerlerinde yeni deneme.
	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (!Program || !Program->TryContinueHome()) { SetPhase(EA9StoryPhase::Restarting); }
}

void UA9StoryLoopSubsystem::RequestRetry()
{
	if (const UA9CinematicDirector* Cine = GetWorld()->GetSubsystem<UA9CinematicDirector>(); Cine && Cine->BlocksProceed()) { return; }
	if (const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>(); Moon && Moon->IsQuiet()) { return; }
	if (Phase == EA9StoryPhase::Outcome && PhaseTime > 2.5f)
	{
		LeaveOutcome();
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
	if (!BreathLoop) { BreathLoop = MakeLoop(SndBreath, 0.001f); }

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
		StaticLoop->SetVolumeMultiplier(FMath::Max(0.05f * (1.f - Panic), 0.001f));
	}
	if (CabinLoop)
	{
		CabinVol = bFlash ? 0.02f : (bExternal ? 0.001f : 0.20f);
		CabinLoop->SetVolumeMultiplier(FMath::Max(CabinVol * UA9RadioSubsystem::Ambient(this) * UA9SoundscapeSubsystem::Bed(this), 0.001f));
		CabinLoop->SetLowPassFilterEnabled(true);
		CabinLoop->SetLowPassFilterFrequency(CabinCutHz);
	}
	if (BreathLoop)
	{
		// Kask içi nefes: sakin yörüngede neredeyse duyulmaz, stres arttıkça (alçalma hızı, alarm, düşük O2) sıklaşır ve yaklaşır.
		const USpacecraftAudioComponent* Au = C ? C->GetAudio() : nullptr;
		const APlayerController* BreathPC = GetWorld()->GetFirstPlayerController();
		const AAstronautPawn* Pilot = BreathPC ? Cast<AAstronautPawn>(BreathPC->GetPawn()) : nullptr;
		const float S = Au ? FMath::Clamp(FMath::Max(Au->GetStress(), Pilot ? Pilot->GetStressLevel() : 0.f), 0.f, 1.f) : 0.f;
		// Kask takılıyken nefes camın içinde döner: daha yakın ve daha yüksek. Dış kamerada kısılır.
		const float Helmet = UA9HelmetSubsystem::IsHelmetOn() ? 1.9f : 1.f;
		const float Target = Panic > 0.02f ? (bMemory ? 0.05f : 0.10f + 0.34f * Panic) : (Au ? (0.035f + 0.16f * S) * Helmet * (bExternal ? 0.35f : 1.f) : 0.001f);
		BreathLoop->SetVolumeMultiplier(FMath::Max(FMath::FInterpTo(BreathLoop->VolumeMultiplier, Target * UA9RadioSubsystem::Breath(this), RealDt, Panic > 0.02f ? 7.f : 1.5f), 0.0001f));
		BreathLoop->SetPitchMultiplier(FMath::Lerp(0.9f, 1.75f, FMath::Max(S * 0.8f, Panic)));
	}
	AudioDebug = { EngineVol, RumbleVol, RCSVol, CabinVol, EngineCutHz, CabinCutHz, Th, bExternal ? 1.f : 0.f };
	// MASTER ALARM sesi uyarı bileşenine bağlı; geri dönüş sırasında bastırılır (zaman donmuş gibi)
	const bool bWantAlarm = bMaster && !bFlash;
	if (bWantAlarm != bAlarmLoopOn)
	{
		bAlarmLoopOn = bWantAlarm;
		if (bWantAlarm)
		{
			if (!AlarmLoop) { AlarmLoop = MakeLoop(SndAlarm, FMath::Max(0.001f, 0.55f * A9Sound::Alarm())); }
			else { AlarmLoop->SetVolumeMultiplier(FMath::Max(0.001f, 0.55f * A9Sound::Alarm())); AlarmLoop->Play(); }
		}
		else if (AlarmLoop)
		{
			AlarmLoop->Stop();
		}
	}
	if (ZaryaLoop)
	{
		ZaryaLoop->SetVolumeMultiplier(bMemory ? 0.75f : 0.001f);   // "bip" yalnız 1957'de duyulur
	}
}

void UA9StoryLoopSubsystem::ShowMemory(bool bShow, int32 View, float Seconds)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World->GetFirstPlayerController();
	UA9CinematicDirector* Cine = World->GetSubsystem<UA9CinematicDirector>();
	if (!PC || !PC->GetPawn() || !Cine) { return; }
	AActor* Set = bShow ? Cine->TickMemorySet(Seconds) : nullptr;
	if (!Set) { bShow = false; }
	if (bShow)
	{
		if (!MemoryCamera.IsValid())
		{
			FActorSpawnParameters SP;
			SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			ACameraActor* Cam = World->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), Set->GetActorTransform(), SP);
			if (!Cam) { return; }
			Cam->GetCameraComponent()->bConstrainAspectRatio = false;
			MemoryCamera = Cam;
		}
		// Zarya-1 koltuğundan üç bakış (cm, setin çerçevesi): osiloskop, yuvarlak pencere, şalterler
		static const FVector Eye[3] = { FVector(-14, -2, -14), FVector(-8, 14, 4), FVector(2, -26, -2) };
		static const FVector At[3] = { FVector(74, -1, -30), FVector(62, -49, 40), FVector(73, -35, -9) };
		const int32 V = FMath::Clamp(View, 0, 2);
		const float B = FMath::Sin(Seconds * 1.7f);   // nefesle oynayan omuzlar
		const FVector E = Eye[V] + FVector(Seconds * 0.7f, 0.5f * FMath::PerlinNoise1D(Seconds * 1.3f), 0.6f * B);
		FRotator R = (At[V] - E).Rotation();
		R.Pitch += 0.5f * B; R.Roll = 1.2f * FMath::PerlinNoise1D(Seconds * 0.9f + 5.f);
		MemoryCamera->SetActorTransform(FTransform(R, E) * Set->GetActorTransform());
		CastChecked<ACameraActor>(MemoryCamera.Get())->GetCameraComponent()->SetFieldOfView(58.f);
	}
	AActor* Want = bShow ? MemoryCamera.Get() : static_cast<AActor*>(PC->GetPawn());
	if (bShow != bMemory || (bShow && PC->GetViewTarget() != Want))
	{
		bMemory = bShow;
		// Gök ışığı kanal tanımaz: Ay zemininden gelen aydınlık 1957 kabinine de doluyordu. Anı sürerken kısılır.
		for (TActorIterator<ASkyLight> It(World); It; ++It)
		{
			USkyLightComponent* Sky = It->GetLightComponent();
			if (!Sky) { continue; }
			if (bShow) { SkySaved.Add(Sky, Sky->Intensity); Sky->SetIntensity(0.f); }
			else if (const float* Was = SkySaved.Find(Sky)) { Sky->SetIntensity(*Was); }
		}
		if (!bShow) { SkySaved.Reset(); }
		PC->SetViewTargetWithBlend(Want, 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	}
	if (APostProcessVolume* V = FlashVolume.Get())
	{
		// 1957: kırmızı yok, soğuk ve sessiz. Poz sete sabitlenir, geri dönünce sahnenin kendi pozu konuşur.
		FPostProcessSettings& PP = V->Settings;
		const float EV = Cine->GetSetExposure();
		PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = bShow;
		PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = EV;
		PP.AutoExposureBias = 0.f;
		PP.bOverride_ColorSaturation = PP.bOverride_ColorGain = PP.bOverride_VignetteIntensity = bShow;
		// Uzun bakışta gün doğar: soğuk renk yavaşça ısınır, rahatlama oradan gelir.
		const float Dawn = SmoothStep01((Seconds - 3.6f) / 2.6f), Sat = FMath::Lerp(0.50f, 0.95f, Dawn);
		PP.ColorSaturation = FVector4(Sat, Sat, Sat, 1.f);
		PP.ColorGain = FMath::Lerp(FVector4(0.86f, 0.98f, 1.12f, 1.f), FVector4(1.30f, 1.10f, 0.88f, 1.f), Dawn);
		PP.VignetteIntensity = 0.7f;
	}
}

void UA9StoryLoopSubsystem::TickPanic(float RealDt)
{
	UWorld* World = GetWorld();
	const bool bFlash = Phase == EA9StoryPhase::Flashback;
	// Şiddet: alarmla başlar, anıda doruğa çıkar, nefesle iner. İniş sürerken de kısa bir kuyruğu kalır.
	const float Want = Phase == EA9StoryPhase::Crisis ? 0.45f : (bFlash ? FMath::Lerp(FMath::Lerp(0.6f, 1.f, SmoothStep01(PhaseTime / 4.f)), 0.12f, SmoothStep01(Calm)) : 0.f);
	Panic = FMath::FInterpTo(Panic, Want, RealDt, Want > Panic ? 2.4f : 1.6f);
	if (Panic < 0.01f && Want <= 0.f)
	{
		Panic = 0.f;
		if (PanicMID) { PanicMID->SetScalarParameterValue(TEXT("Guc"), 0.f); }
		if (const APlayerController* PC = World->GetFirstPlayerController(); PC && PanicMID)
		{
			if (UCameraComponent* Cam = PC->GetPawn() ? PC->GetPawn()->FindComponentByClass<UCameraComponent>() : nullptr) { Cam->PostProcessSettings.RemoveBlendable(PanicMID.Get()); }
			PanicMID = nullptr;
		}
		return;
	}
	// Kalp: 95 -> 165 atım/dk. Kırmızı da bu atımla yumuşakça kabarır (saniyede 3'ten az, düşük genlik).
	const float Hz = FMath::Lerp(95.f, 165.f, Panic) / 60.f;
	HeartPhase += RealDt * Hz;
	HeartKick = FMath::Max(HeartKick - RealDt * 3.2f, 0.f);
	if (HeartPhase >= 1.f)
	{
		HeartPhase -= FMath::FloorToFloat(HeartPhase);
		HeartKick = 1.f;
		PlayOneShot(SndHeart, bMemory ? 0.25f : 0.35f + 0.65f * Panic, FMath::Lerp(0.95f, 1.08f, Panic));
	}
	const APlayerController* PC = World->GetFirstPlayerController();
	UCameraComponent* Cam = PC && PC->GetPawn() ? PC->GetPawn()->FindComponentByClass<UCameraComponent>() : nullptr;
	if (!Cam) { return; }
	if (!PanicMID)
	{
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Cinematics/M_A9_Panik.M_A9_Panik"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { PanicMID = UMaterialInstanceDynamic::Create(M, this); Cam->PostProcessSettings.AddBlendable(PanicMID.Get(), 1.f); }
	}
	if (PanicMID)
	{
		PanicMID->SetScalarParameterValue(TEXT("Guc"), Panic);
		PanicMID->SetScalarParameterValue(TEXT("Nabiz"), SmoothStep01(HeartKick));
		// Buğu nefesle gelir gider: hızlı ve sığ
		const float BreathHz = FMath::Lerp(0.28f, 0.95f, Panic);
		BreathHeld = FMath::Frac(BreathHeld + RealDt * BreathHz);
		PanicMID->SetScalarParameterValue(TEXT("Bugu"), Panic * (0.55f + 0.45f * FMath::Sin(BreathHeld * 2.f * UE_PI)));
	}
	if (bFlash && bPPSaved)
	{
		Cam->SetFieldOfView(SavedFOV * (1.f - 0.10f * Panic - 0.012f * SmoothStep01(HeartKick) * Panic));
	}
}

void UA9StoryLoopSubsystem::EndFlashback()
{
	ShowMemory(false, 0, 0.f);
	if (UA9CinematicDirector* Cine = GetWorld()->GetSubsystem<UA9CinematicDirector>()) { Cine->EndExternalZarya(); }
	if (AActor* A = MemoryCamera.Get()) { A->Destroy(); }
	MemoryCamera.Reset();
	if (ASpacecraftActor* C = ResolveCraft()) { if (UHullCameraDirectorComponent* D = C->FindComponentByClass<UHullCameraDirectorComponent>()) { D->SetPlayerControlLocked(false); } }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PanicSavedView.IsValid()) { PC->SetViewTargetWithBlend(PanicSavedView.Get(), 0.f); }
	PanicSavedView.Reset();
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
	if (Panic > 0.f || Phase == EA9StoryPhase::Crisis || Phase == EA9StoryPhase::Flashback) { TickPanic(RealDt); }

	ASpacecraftActor* C = ResolveCraft();
	if (bHeld)
	{
		if (EngineLoop) { EngineLoop->SetVolumeMultiplier(0.001f); }
		if (RumbleLoop) { RumbleLoop->SetVolumeMultiplier(0.001f); }
		if (RCSLoop) { RCSLoop->SetVolumeMultiplier(0.001f); }
		return;
	}
	TickAudio(RealDt);
	UpdateOrbitDebug();
	if (MoonActor && !bOrbitActive && C)
	{
		// a9.AyZemin canlı değişirse ufuk küresine uygula.
		static FString LastHorizonLook;
		const FString Look = CVarHorizonLook.GetValueOnGameThread() + FString::SanitizeFloat(CVarHorizonSpin.GetValueOnGameThread());
		if (Look != LastHorizonLook)
		{
			LastHorizonLook = Look;
			UpdateMoon(0.f, 1.f);
		}
	}
	if (!bEnabled || !C)
	{
		return;
	}
	TickLandingZone(RealDt);

	const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
	if ((Phase == EA9StoryPhase::Descent || Phase == EA9StoryPhase::Recovery) && TickFuelExhaustion(RealDt))
	{
		return;
	}
	switch (Phase)
	{
	case EA9StoryPhase::Boot:
		// 1.2 sn siyah: araç irtifaya alınır; sonra 3.5 sn'de açılır, telsiz kanalı açılır
		if (PhaseTime > 0.4f && PhaseTime - RealDt <= 0.4f)
		{
			if (bOrbitStart && bOrbitNextBoot)
			{
				StartOrbit();
				if (UA9MissionProgram* Program = World->GetSubsystem<UA9MissionProgram>()) { Program->OnOrbitStart(C); }
			}
			else { StartDescent(); }
			bOrbitNextBoot = false;   // sonuçtan sonraki otomatik tekrar doğrudan alçalmadan başlar (hızlı yeniden deneme)
		}
		if (PhaseTime > 1.2f && PhaseTime - RealDt <= 1.2f)
		{
			Fade(1.f, 0.f, 3.5f, false);
			PlayOneShot(SndQuindarOpen, 0.7f);
		}
		if (bOrbitActive)
		{
			TickOrbit(DeltaTime, false);
		}
		if (PhaseTime > 4.8f)
		{
			SetPhase(bOrbitActive ? EA9StoryPhase::Orbit : EA9StoryPhase::Descent);
		}
		break;

	case EA9StoryPhase::Orbit:
	case EA9StoryPhase::Deorbit:
		TickOrbit(DeltaTime, !(World->GetSubsystem<UA9MissionProgram>() && World->GetSubsystem<UA9MissionProgram>()->IsPowerUpActive()));
		break;

	case EA9StoryPhase::Handoff:
		FinishHandoff();   // (eski sürüm uyumu) geçiş artık kesintisiz, bu aşamada beklenmez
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
		// Anı kalp atışıyla gelir: önce bir an, sonra daha uzun. Araları saniyede 2'yi geçmez.
		struct FCut { float At, Long; int32 View; float Clock; };
		static const FCut Cuts[] = { { 1.30f, 0.10f, 0, 0.5f }, { 2.20f, 0.13f, 1, 0.9f }, { 3.00f, 0.18f, 2, 1.3f }, { 3.75f, 0.28f, 0, 1.7f }, { 4.50f, PanicMemoryEnd - 4.50f, 1, 2.2f } };
		const FCut* Now = nullptr;
		for (const FCut& K : Cuts) { if (PhaseTime >= K.At && PhaseTime < K.At + K.Long) { Now = &K; } }
		if (Now || bMemory) { ShowMemory(Now != nullptr, Now ? Now->View : 0, Now ? Now->Clock + PhaseTime - Now->At : 0.f); }
		if (PhaseTime > PanicMemoryEnd)
		{
			// Nefes: A (ya da boşluk) basılıyken 2,6 sn'de toparlanır; basılmazsa 7 sn'de kendiliğinden.
			const APlayerController* PC = World->GetFirstPlayerController();
			const bool bHold = PC && (PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom) || PC->IsInputKeyDown(EKeys::SpaceBar) || PC->IsInputKeyDown(EKeys::E));
			Calm = FMath::Min(Calm + RealDt / (bHold ? 2.6f : 7.f), 1.f);
		}
		if (Calm >= 1.f)
		{
			EndFlashback();
			PlayOneShot(SndQuindarOpen, 0.7f);
			SetPhase(EA9StoryPhase::Recovery);
		}
		break;
	}

	case EA9StoryPhase::Recovery:
		break;   // oyuncu RSET + P64/P66 ile iner; temas HandleTouchdown'da

	case EA9StoryPhase::Outcome:
		// Eğimli zemine inip sonradan devrilme: iniş başarısızlığa döner.
		if (Verdict != EA9LandingVerdict::Failed && C->HasLanded() && T.TiltDeg > TipOverVerdictTiltDeg)
		{
			Verdict = EA9LandingVerdict::Failed;
			VerdictReason = EA9LandingReason::TipOver;
			LastTouchdownTilt = T.TiltDeg;
			if (UA9CinematicDirector* Cine = World->GetSubsystem<UA9CinematicDirector>()) { Cine->Stop(TEXT("araç devrildi")); }
			ApplyFailureEffects();
			UE_LOG(LogA9Story, Display, TEXT("[A9] Sonuç değişti: araç devrildi (%.0f derece)"), T.TiltDeg);
		}
		if (PhaseTime > OutcomeHoldSeconds)
		{
			LeaveOutcome();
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

// ---------------------------------------------------------------------------
// O1: yörünge yaklaşması, Ay küresi, iniş bölgesi ipuçları
// ---------------------------------------------------------------------------

void UA9StoryLoopSubsystem::SetMoonBackdropEnabled(bool bEnable)
{
	bMoonBackdrop = bEnable;
	if (!bEnable && !bOrbitActive && MoonActor)
	{
		ShowApron(false);
		MoonActor->Destroy();
		MoonActor = nullptr;
		MoonMID = nullptr;
		RestoreSkyBodies();
	}
}

void UA9StoryLoopSubsystem::StartOrbit()
{
	ASpacecraftActor* C = ResolveCraft();
	UWorld* World = GetWorld();
	if (!C || !World)
	{
		return;
	}
	USpacecraftTelemetryComponent* Tel = C->GetTelemetryComponent();
	Tel->SetOrbitOverride(false);
	const float CurrentAlt = FMath::Max(Tel->GetTelemetry().TrueAltitude, 0.f);

	// Araç, yüzey sahnesinin devralacağı noktada (geçiş irtifasında) sabit tutulur: geçişte ışınlama yoktur.
	const FVector Location = HomeAbove(C, OrbitHandoffAltitudeM, CurrentAlt);
	const FRotator Level(0.f, C->GetActorRotation().Yaw, 0.f);
	C->SetActorLocationAndRotation(Location, Level, false, nullptr, ETeleportType::TeleportPhysics);
	if (UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(C->GetRootComponent()))
	{
		Root->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Root->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	C->ResetLandingState();
	ApplyEasyDifficulty();
	C->GetFailureDirector()->ClearAllFailures();
	C->GetSystemsComponent()->ResetBusTrips();   // önceki denemede atan sigorta yeni turu kilitlemesin
	if (UCautionWarningComponent* CW = C->GetCautionWarningComponent())
	{
		CW->SetWarning(Aether9Warnings::EngineThrust, false);
		CW->AcknowledgeMasterAlarm();
	}
	C->SetThrottleLever(0.f);

	if (UShipSystemsComponent* Sys = C->GetSystemsComponent())
	{
		if (LoopStartMainFuelKg < 0.f && Sys->GetState().MainFuelKg > 0.f)
		{
			LoopStartMainFuelKg = Sys->GetState().MainFuelKg;
			LoopStartRCSFuelKg = Sys->GetState().RCSFuelKg;
		}
		if (LoopStartMainFuelKg >= 0.f)
		{
			Sys->SetResourceLevels(LoopStartMainFuelKg + OrbitFuelBudgetKg, LoopStartRCSFuelKg, -1.f, -1.f);
		}
	}

	OrbitParkLocation = Location;
	MoonGround = FVector(Location.X, Location.Y, Location.Z - OrbitHandoffAltitudeM * 100.0 - 250.0);
	OrbitAltM = OrbitStartAltitudeM;
	OrbitVh = OrbitSpeedMs;
	OrbitVv = 0.f;
	OrbitProgress = 0.f;
	MoonSpinDeg = 0.f;
	MoonAngularRadiusDeg = static_cast<float>(FMath::RadiansToDegrees(FMath::Asin(MoonTrueRadiusM / (MoonTrueRadiusM + OrbitStartAltitudeM))));
	bMoonDirCaptured = false;
	bOrbitActive = true;
	LZState = -1;

	// P62: yörünge / fren hazırlığı. Ekran: V16 N60 (yatay hız, düşey hız, irtifa).
	C->GetGuidanceComputer()->SetProgram(0);
	C->GetGuidanceComputer()->SetProgram(62);
	C->GetGuidanceComputer()->ShowProgramDisplay(16, 60);
	Tel->SetOrbitOverride(true, OrbitAltM, OrbitVv, OrbitVh);

	PushSkyBodies();
	HideSurface(true);
	SpawnMoon();
	DescentStartTime = FPlatformTime::Seconds();
	UE_LOG(LogA9Story, Display, TEXT("[A9] Yörünge: %.0f m, %.0f m/s, P62 (gizlenen yüzey aktörü: %d)"), OrbitAltM, OrbitVh, HiddenSurface.Num());
}

void UA9StoryLoopSubsystem::TickOrbit(float GameDt, bool bAllowBraking)
{
	ASpacecraftActor* C = Craft.Get();
	if (!C || !bOrbitActive)
	{
		return;
	}
	// Araç sahnede sabit: her kare doğrusal hız sıfırlanır (dönme serbest: pilot Ay'a doğru döner / bakar).
	// Işınlama yalnız kayma 1 m'yi aşarsa yapılır; her kare ışınlamak RCS dönüşünü bozuyordu.
	if (UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(C->GetRootComponent()))
	{
		Root->SetPhysicsLinearVelocity(FVector::ZeroVector);
	}
	if (USpacecraftFlightComponent* F = C->GetFlightComponent()) { F->SetHold(USpacecraftFlightComponent::EHold::Position); }
	if (FVector::DistSquared(C->GetActorLocation(), OrbitParkLocation) > 100.0 * 100.0)
	{
		C->SetActorLocation(OrbitParkLocation, false, nullptr, ETeleportType::TeleportPhysics);
	}
	UGuidanceComputerComponent* GC = C->GetGuidanceComputer();
	if (GC->GetProgram() != 62 && GC->IsPoweredUp())
	{
		GC->SetProgram(62);   // fren bitene kadar yörünge programı kilitli
	}

	float Thrust = 0.f;
	float RCS = 0.f;
	if (const USpacecraftFlightComponent* F = C->GetFlightComponent())
	{
		Thrust = FMath::Clamp(F->GetActualThrottle() * F->GetThrustScale(), 0.f, 1.f);
		RCS = FMath::Clamp(F->GetRCSActivity(), 0.f, 1.f);
	}
	if (bAllowBraking)
	{
		if (Phase == EA9StoryPhase::Orbit && Thrust > 0.05f)
		{
			SetPhase(EA9StoryPhase::Deorbit);
		}
		const float Accel = OrbitBrakeAccel * Thrust + OrbitRCSBrakeAccel * FMath::Max(RCS - 0.2f, 0.f);
		OrbitVh = FMath::Max(OrbitVh - Accel * GameDt, 0.f);
	}
	OrbitProgress = 1.f - OrbitVh / FMath::Max(OrbitSpeedMs, 1.f);

	// İrtifa profili: fren ilerledikçe yumuşak S eğrisi; uçlarda küçük eğim (geçişte ~-25 m/s).
	const float K = 0.15f;
	const float S = K * OrbitProgress + (1.f - K) * SmoothStep01(OrbitProgress);
	const float TargetAlt = FMath::Lerp(OrbitStartAltitudeM, OrbitHandoffAltitudeM, S);
	const float NewAlt = FMath::FInterpTo(OrbitAltM, TargetAlt, GameDt, 2.f);
	if (GameDt > KINDA_SMALL_NUMBER)
	{
		OrbitVv = FMath::FInterpTo(OrbitVv, (NewAlt - OrbitAltM) / GameDt, GameDt, 3.f);
	}
	OrbitAltM = NewAlt;
	C->GetTelemetryComponent()->SetOrbitOverride(true, OrbitAltM, OrbitVv, OrbitVh);

	// Yakıt: fren bütçesi ilerlemeyle erir; fren bitince tank eski iniş başlangıç değerindedir.
	if (LoopStartMainFuelKg >= 0.f && C->GetSystemsComponent())
	{
		C->GetSystemsComponent()->SetResourceLevels(LoopStartMainFuelKg + OrbitFuelBudgetKg * (1.f - OrbitProgress), -1.f, -1.f, -1.f);
	}

	const float AltSpan = FMath::Max(OrbitStartAltitudeM - OrbitHandoffAltitudeM, 1.f);
	UpdateMoon(GameDt, FMath::Clamp(1.f - (OrbitAltM - OrbitHandoffAltitudeM) / AltSpan, 0.f, 1.f));

	// Yüzey aktörleri geçişten önce KARE BAŞINA BİR TANE geri açılır (frenin son %15'i): hepsini tek karede açmak
	// geçiş anında ~100 ms'lik bir takılma yapıyordu. Bu aşamada araziyi zaten büyümüş küre / kokpit tabanı örter.
	if (OrbitProgress > 0.85f && HiddenSurface.Num() > 0)
	{
		if (AActor* A = HiddenSurface.Pop(EAllowShrinking::No).Get())
		{
			A->SetActorHiddenInGame(false);
		}
	}

	if (bAllowBraking && OrbitProgress >= 0.995f)
	{
		FinishHandoff();
	}
}

void UA9StoryLoopSubsystem::FinishHandoff()
{
	ASpacecraftActor* C = Craft.Get();
	if (!bOrbitActive)
	{
		return;
	}
	// Kesintisiz geçiş: küre zaten arazinin altındaki dev zemin konumuna büyümüştür; yalnız yüzey aktörleri
	// görünür olur (aynı haritada yüklüler: akış / yükleme yok) ve araç gerçek fiziğe bırakılır.
	EndOrbit(true);
	if (C)
	{
		if (UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(C->GetRootComponent()))
		{
			Root->SetPhysicsLinearVelocity(FVector(0.f, 0.f, OrbitHandoffVerticalSpeed * 100.f));
		}
		C->ResetLandingState();
		C->GetFailureDirector()->ClearAllFailures();
		if (LoopStartMainFuelKg >= 0.f && C->GetSystemsComponent())
		{
			C->GetSystemsComponent()->SetResourceLevels(LoopStartMainFuelKg, -1.f, -1.f, -1.f);
		}
		if (UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>()) { Program->OnDescentStart(C, LoopStartMainFuelKg); }
		// Fren tam gazda biter: kol olduğu gibi kalırsa araç alçalmak yerine yükselir. Kolay modda gaz askı değerine çekilir.
		if (Aether9CVars::IsEasyMode())
		{
			C->SetThrottleLever(0.18f);     // askıya yakın: 8,4 t x 1,62 m/s2 = 13,6 kN, 45 kN motorda %30 itki
		}
		C->GetGuidanceComputer()->SetProgram(0);
		C->GetGuidanceComputer()->SetProgram(63);
	}
	DescentStartTime = FPlatformTime::Seconds();
	PlayOneShot(SndQuindarClose, 0.6f);
	UE_LOG(LogA9Story, Display, TEXT("[A9] Yüzeye geçiş: %.0f m, %.1f m/s, P63"), OrbitHandoffAltitudeM, OrbitHandoffVerticalSpeed);
	SetPhase(EA9StoryPhase::Descent);
}

void UA9StoryLoopSubsystem::EndOrbit(bool bKeepBackdrop)
{
	HideSurface(false);
	if (bOrbitActive)
	{
		if (ASpacecraftActor* C = Craft.Get())
		{
			if (USpacecraftFlightComponent* F = C->GetFlightComponent()) { F->SetHold(USpacecraftFlightComponent::EHold::None); }
			C->GetTelemetryComponent()->SetOrbitOverride(false);
		}
	}
	bOrbitActive = false;
	if (MoonActor && bKeepBackdrop && bMoonBackdrop)
	{
		UpdateMoon(0.f, 1.f);   // uzak ufuk konumu
	}
	else if (MoonActor)
	{
		ShowApron(false);
		MoonActor->Destroy();
		MoonActor = nullptr;
		MoonMID = nullptr;
		RestoreSkyBodies();
	}
}

void UA9StoryLoopSubsystem::SkipOrbit()
{
	if (bOrbitActive && (Phase == EA9StoryPhase::Orbit || Phase == EA9StoryPhase::Deorbit))
	{
		OrbitVh = 0.f;
		OrbitProgress = 1.f;
		OrbitAltM = OrbitHandoffAltitudeM;
		FinishHandoff();
	}
}

void UA9StoryLoopSubsystem::AbortOrbit()
{
	if (!bOrbitActive)
	{
		return;
	}
	const bool bWasOrbitPhase = Phase == EA9StoryPhase::Orbit || Phase == EA9StoryPhase::Deorbit || Phase == EA9StoryPhase::Handoff;
	EndOrbit(true);
	if (bWasOrbitPhase && bEnabled)
	{
		SetPhase(EA9StoryPhase::Descent);
	}
}

void UA9StoryLoopSubsystem::HideSurface(bool bHide)
{
	if (!bHide)
	{
		for (const TWeakObjectPtr<AActor>& W : HiddenSurface)
		{
			if (AActor* A = W.Get())
			{
				A->SetActorHiddenInGame(false);
			}
		}
		HiddenSurface.Reset();
		return;
	}
	UWorld* World = GetWorld();
	ASpacecraftActor* C = Craft.Get();
	if (!World || !C || HiddenSurface.Num() > 0)
	{
		return;
	}
	// Aracın en az 300 m altında kalan, araca bağlı olmayan tüm görünür mesh aktörleri = yüzey (arazi, kaya, krater).
	// Işıklar, gökyüzü ve yıldız küresi (sınırı aracın üstüne taşar) dokunulmaz. Çarpışma açık kalır (radar ışını için).
	const double LimitZ = C->GetActorLocation().Z - 30000.0;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		AActor* A = *It;
		if (!A || A == C || A == MoonActor.Get() || A == MoonApron.Get() || A->IsHidden() || A->IsAttachedTo(C) || A->FindComponentByClass<ULightComponentBase>())
		{
			continue;
		}
		if (!A->FindComponentByClass<UMeshComponent>() && !A->GetClass()->GetName().Contains(TEXT("Landscape")))
		{
			continue;
		}
		FVector Origin, Extent;
		A->GetActorBounds(false, Origin, Extent);
		if (Extent.IsNearlyZero() || Origin.Z + Extent.Z > LimitZ)
		{
			continue;
		}
		A->SetActorHiddenInGame(true);
		HiddenSurface.Add(A);
	}
}

void UA9StoryLoopSubsystem::PushSkyBodies()
{
	// Haritadaki gök cisimleri (ör. Dünya) birkaç km uzakta duran kürelerdir; siyah boşlukta sorun değildi ama
	// uzak ufuk küresi gelince yüksek irtifadan ufkun ÖNÜNDE görünürler. Yerden görünen yönleri ve açısal boyutları
	// korunarak 3000 km öteye itilirler (göz noktası etrafında ölçekleme): ufuk onları doğru keser, paralaks kalmaz.
	UWorld* World = GetWorld();
	ASpacecraftActor* C = Craft.Get();
	if (!World || !C || SkyBodies.Num() > 0)
	{
		return;
	}
	const FVector Eye = MoonGround + FVector(0.0, 0.0, 400.0);
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		AActor* A = *It;
		if (!A || A == C || A == MoonActor.Get() || A->IsHidden() || A->IsAttachedTo(C) || !A->GetRootComponent()
			|| !A->FindComponentByClass<UMeshComponent>() || A->FindComponentByClass<ULightComponentBase>())
		{
			continue;
		}
		FVector Origin, Extent;
		A->GetActorBounds(false, Origin, Extent);
		const double MaxE = Extent.GetMax();
		const double Dist = FVector::Dist(Origin, Eye);
		// büyük (>= 50 m), küremsi, yerden yukarıda asılı, gözden en az 1 km uzakta ve gözü içine almayan (yıldız kubbesi değil)
		if (MaxE < 5000.0 || Extent.GetMin() < 0.6 * MaxE || Dist < 100000.0 || Dist < MaxE * 1.5 || Dist > 1.0e8
			|| Origin.Z - Extent.Z < MoonGround.Z + 5000.0)
		{
			continue;
		}
		const double ElevDeg = FMath::RadiansToDegrees(FMath::Asin((Origin.Z - Eye.Z) / Dist));
		if (ElevDeg < 3.0)
		{
			continue;
		}
		if (A->GetRootComponent()->Mobility != EComponentMobility::Movable)
		{
			A->GetRootComponent()->SetMobility(EComponentMobility::Movable);
		}
		const double K = 3.0e8 / Dist;
		SkyBodies.Emplace(A, A->GetActorTransform());
		A->SetActorScale3D(A->GetActorScale3D() * K);
		A->SetActorLocation(Eye + (A->GetActorLocation() - Eye) * K, false, nullptr, ETeleportType::TeleportPhysics);
		UE_LOG(LogA9Story, Display, TEXT("[A9] Gök cismi uzağa itildi: %s (%.1f km -> 3000 km, yükseklik açısı %.1f°)"), *A->GetName(), Dist / 100000.0, ElevDeg);
	}
}

void UA9StoryLoopSubsystem::RestoreSkyBodies()
{
	for (const TPair<TWeakObjectPtr<AActor>, FTransform>& B : SkyBodies)
	{
		if (AActor* A = B.Key.Get())
		{
			A->SetActorTransform(B.Value, false, nullptr, ETeleportType::TeleportPhysics);
		}
	}
	SkyBodies.Reset();
}

void UA9StoryLoopSubsystem::SpawnMoon()
{
	UWorld* World = GetWorld();
	if (!World || MoonActor)
	{
		return;
	}
	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/_Project/Orbit/SM_A9_Ay_Kure.SM_A9_Ay_Kure"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	MoonMeshRadius = 100.f;
	if (!Mesh)
	{
		Mesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
		MoonMeshRadius = 50.f;
	}
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Orbit/M_A9_Ay_Yorunge.M_A9_Ay_Yorunge"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Mesh)
	{
		UE_LOG(LogA9Story, Warning, TEXT("[A9] Ay küresi mesh'i bulunamadı"));
		return;
	}
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AStaticMeshActor* A = World->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform::Identity, SP);
	if (!A)
	{
		return;
	}
	UStaticMeshComponent* SM = A->GetStaticMeshComponent();
	SM->SetMobility(EComponentMobility::Movable);
	SM->SetStaticMesh(Mesh);
	SM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SM->SetCastShadow(false);
	SM->bAffectDistanceFieldLighting = false;
	SM->SetGenerateOverlapEvents(false);
	if (Mat)
	{
		MoonMID = UMaterialInstanceDynamic::Create(Mat, this);
		SM->SetMaterial(0, MoonMID);
	}
	else
	{
		UE_LOG(LogA9Story, Warning, TEXT("[A9] Ay malzemesi yok: /Game/_Project/Orbit/M_A9_Ay_Yorunge (py Tools/a9_o1_ay_kur.py)"));
	}
	A->Tags.Add(TEXT("A9_Ay_Yorunge"));
	MoonActor = A;
	bMoonDirCaptured = false;
}

void UA9StoryLoopSubsystem::ShowApron(bool bShow)
{
	bApronShown = bShow;
	UWorld* World = GetWorld();
	if (!World) { return; }
	if (!bShow) { if (MoonApron) { MoonApron->SetActorHiddenInGame(true); } return; }
	const bool bFar = A9FarTerrain::IsFar(World);
	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, bFar ? TEXT("/Game/Aether9/DarkHorizon/Arazi/SM_A9_Ay_Etek/SM_A9_Ay_Etek/StaticMeshes/SM_A9_Ay_Etek.SM_A9_Ay_Etek")
		: TEXT("/Game/Meshes/Ay/SM_A9_Ay_Etek/SM_A9_Ay_Etek/StaticMeshes/SM_A9_Ay_Etek.SM_A9_Ay_Etek"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Mesh) { UE_LOG(LogA9Story, Error, TEXT("[A9] EKSIK VARLIK: arazinin eteği")); return; }
	if (!MoonApron)
	{
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		MoonApron = World->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform::Identity, SP);
		if (!MoonApron) { return; }
		UStaticMeshComponent* C = MoonApron->GetStaticMeshComponent();
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->bAffectDistanceFieldLighting = false;
		C->SetGenerateOverlapEvents(false);
		MoonApron->Tags.Add(TEXT("A9_Ay_Etek"));
	}
	MoonApron->GetStaticMeshComponent()->SetStaticMesh(Mesh);
	// Haritadaki arazi parçalarıyla aynı yer, yön ve ışık kanalı.
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		const UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (*It == MoonApron || !C || !C->GetStaticMesh() || !C->GetStaticMesh()->GetName().StartsWith(TEXT("SM_A9_Ay_H3_"))) { continue; }
		MoonApron->SetActorTransform(It->GetActorTransform());
		MoonApron->GetStaticMeshComponent()->LightingChannels = C->LightingChannels;
		MoonApron->GetStaticMeshComponent()->MarkRenderStateDirty();
		break;
	}
	MoonApron->SetActorHiddenInGame(false);
	UE_LOG(LogA9Story, Display, TEXT("[A9] Arazi eteği: %s"), bFar ? TEXT("uzak yüz") : TEXT("yakın yüz"));
}

void UA9StoryLoopSubsystem::UpdateMoon(float GameDt, float E)
{
	ASpacecraftActor* C = Craft.Get();
	UWorld* World = GetWorld();
	if (!MoonActor || !C || !World)
	{
		return;
	}
	FVector Down = FVector::DownVector;
	if (!bMoonDirCaptured)
	{
		// Ay, pilotun varsayılan bakış yönünde (pencerenin ortasında) başlar.
		FRotator View(-14.f, C->GetActorRotation().Yaw, 0.f);
		if (const APlayerCameraManager* PCM = UGameplayStatics::GetPlayerCameraManager(World, 0))
		{
			View = PCM->GetCameraRotation();
			View.Roll = 0.f;
		}
		MoonDirStart = FVector::DownVector;   // 15 km yukarıda Ay bir top değil, altındaki zemindir
		const FVector ForwardFlat = FRotator(0.f, View.Yaw, 0.f).Vector();
		MoonSpinAxis = -FVector::CrossProduct(FVector::UpVector, ForwardFlat).GetSafeNormal();
		MoonBaseRotation = FRotator(18.f, View.Yaw + 40.f, 6.f).Quaternion();

		// Güneş: sahnenin en parlak yönlü ışığı (zayıf dolgu ışıkları sayılmaz). Yörüngede Ay çok ince hilal
		// kalacaksa en az yarım evre görünecek kadar kaydırılır; yüzeye inildikçe gerçek güneş yönüne dönülür.
		FVector ToSun = FVector(-0.5, -0.6, 0.62).GetSafeNormal();
		float Lux = -1.f;
		for (TActorIterator<ADirectionalLight> It(World); It; ++It)
		{
			const ULightComponent* LC = It->GetLightComponent();
			if (LC && LC->IsVisible() && LC->Intensity > Lux)
			{
				Lux = LC->Intensity;
				ToSun = -It->GetActorForwardVector();
			}
		}
		if (Lux <= 0.f)
		{
			Lux = 10.f;
		}
		MoonToSunReal = ToSun;
		const float RawPhaseCos = static_cast<float>(FVector::DotProduct(ToSun, -MoonDirStart));
		if (RawPhaseCos < 0.08f)
		{
			ToSun = (ToSun + (-MoonDirStart) * 0.12).GetSafeNormal();   // güneş ufkun altında kalmasın
		}
		MoonSunLux = Lux;
		MoonToSun = ToSun;
		MoonPhaseCos = static_cast<float>(FVector::DotProduct(ToSun, -MoonDirStart));
		UE_LOG(LogA9Story, Display, TEXT("[A9] Ay küresi: güneş %.0f lux, evre cos %.2f (ham %.2f), yön %s"), Lux, MoonPhaseCos, RawPhaseCos, *MoonDirStart.ToCompactString());
		bMoonDirCaptured = true;
	}

	// E = 0: 15 km yörüngeden gerçek boyutuyla görünen zemin.  E = 1: arazinin altında dev zemin (uzak ufuk).  Arada tek bir sürekli büyüme:
	// yarıçap (log), açısal yarıçap ve merkez yönü birlikte ilerler; üst kenar pencere ortasının hep üstünde kalır.
	const float S = SmoothStep01(E);
	const FVector CraftLoc = bOrbitActive ? OrbitParkLocation : C->GetActorLocation();
	const double HeightCm = FMath::Max(CraftLoc.Z - MoonGround.Z, 100.0);
	const double EndDist = static_cast<double>(MoonBackdropRadiusCm) + static_cast<double>(MoonBackdropDepthCm) + HeightCm;
	const float EndAngular = FMath::RadiansToDegrees(FMath::Asin(static_cast<float>(MoonBackdropRadiusCm / EndDist)));
	const float TrueAngular = static_cast<float>(FMath::RadiansToDegrees(FMath::Asin(MoonTrueRadiusM / (MoonTrueRadiusM + FMath::Max(OrbitAltM, OrbitHandoffAltitudeM)))));
	MoonAngularRadiusDeg = FMath::Lerp(TrueAngular, EndAngular, S);
	const double Radius = FMath::Exp(FMath::Lerp(FMath::Loge(static_cast<double>(MoonRadiusCm)), FMath::Loge(static_cast<double>(MoonBackdropRadiusCm)), static_cast<double>(S)));
	FVector DirA = MoonDirStart;
	const FVector Dir = FVector::SlerpNormals(DirA, Down, static_cast<double>(S)).GetSafeNormal();
	const double Dist = (S >= 1.f) ? EndDist : Radius / FMath::Max(FMath::Sin(FMath::DegreesToRadians(static_cast<double>(MoonAngularRadiusDeg))), 0.05);
	MoonSpinDeg += MoonSpinDegPerSec * (bOrbitActive ? OrbitVh / FMath::Max(OrbitSpeedMs, 1.f) : 0.f) * GameDt;
	if (S <= 0.001f) { MoonSpinAtDescent = MoonSpinDeg; }
	const float SpinGoal = MoonSpinAtDescent + FMath::FindDeltaAngleDegrees(MoonSpinAtDescent, CVarHorizonSpin.GetValueOnGameThread());
	const FQuat Spin(MoonSpinAxis, static_cast<double>(FMath::DegreesToRadians(FMath::Lerp(MoonSpinDeg, SpinGoal, S))));
	MoonActor->SetActorScale3D(FVector(Radius / static_cast<double>(MoonMeshRadius)));
	// Yerdeyken küre araçla birlikte kaymaz: arazinin merkezine (0, 0) oturur, eteğin kenarı her yerde küreye değer.
	const FVector Ball = CraftLoc + Dir * Dist, Seat(FMath::Lerp(Ball.X, 0.0, static_cast<double>(S * S)), FMath::Lerp(Ball.Y, 0.0, static_cast<double>(S * S)), Ball.Z);
	MoonActor->SetActorLocationAndRotation(Seat, Spin * MoonBaseRotation, false, nullptr, ETeleportType::TeleportPhysics);

	if (MoonMID)
	{
		const FVector Sun = FMath::Lerp(MoonToSun, MoonToSunReal, static_cast<double>(S)).GetSafeNormal();
		MoonMID->SetVectorParameterValue(TEXT("SunDir"), FLinearColor(static_cast<float>(Sun.X), static_cast<float>(Sun.Y), static_cast<float>(Sun.Z), 0.f));
		float HorizonGain = 1.f;
		float HorizonAmbient = MoonAmbient;
		{
			TArray<FString> Parts;
			CVarHorizonLook.GetValueOnGameThread().ParseIntoArrayWS(Parts);
			if (Parts.Num() > 0) { HorizonGain = FMath::Clamp(FCString::Atof(*Parts[0]), 0.1f, 20.f); }
			if (Parts.Num() > 1) { HorizonAmbient = FMath::Clamp(FCString::Atof(*Parts[1]), 0.f, 1.f); }
		}
		const float Zemin = S * S;
		MoonMID->SetScalarParameterValue(TEXT("Brightness"), MoonBrightness * FMath::Lerp(1.f, HorizonGain, Zemin) * MoonSunLux / UE_PI);
		MoonMID->SetScalarParameterValue(TEXT("Ambient"), FMath::Lerp(MoonAmbient, HorizonAmbient, Zemin) * MoonSunLux / UE_PI);
		// Taban 60: en büyük üretilmiş krater ~30 km olur; daha büyüklerini gerçek harita (LROC + LOLA) gösterir.
		// ayrıntı dokusu: küre büyüdükçe döşeme sıklaşır (yakın zeminde krater ölçeği makul kalsın)
		// AYFIX: döşeme artık her kare kaymaz. Hedef sıklık aynı (5 -> 400) ama doku iki SABİT oktavdan örneklenir
		// (A = 5 * 2^k, B = 2A) ve yalnız karışım oranı değişir: desen yüzeye çakılı kalır (TSR bulanıklığı / kayma yok).
		const float TargetTiling = FMath::Lerp(200.f, 480.f, S * S);
		const float Octave = FMath::Max(FMath::Log2(TargetTiling / 60.f), 0.f);
		const float OctaveFloor = FMath::FloorToFloat(Octave);
		const float TilingA = 60.f * FMath::Pow(2.f, OctaveFloor);
		MoonMID->SetScalarParameterValue(TEXT("DetailTiling"), TilingA);
		MoonMID->SetScalarParameterValue(TEXT("DetailTilingB"), TilingA * 2.f);
		MoonMID->SetScalarParameterValue(TEXT("DetailBlend"), Octave - OctaveFloor);
		MoonMID->SetScalarParameterValue(TEXT("EgimGuc"), FMath::Lerp(0.70f, 1.f, S));      // uzaktan gerçek harita konuşur, yaklaşınca ince kraterler belirir
		// Yüzey sahnesi açıkken arazinin altındaki küre parçası çizilmez (arazi ±6144 m; kenarı küre yüzeyine iner).
		// Etek 13,5 km'ye kadar opaktır; kürenin deliği onun altında kalır. Etek yoksa eski delik (arazinin karesi).
		const bool bGround = HiddenSurface.Num() == 0 && !bOrbitActive;
		if (bGround != bApronShown) { ShowApron(bGround); }
		MoonMID->SetScalarParameterValue(TEXT("DelikCm"), !bGround ? 0.f : (MoonApron ? 1330000.f : 600000.f));
	}
}

void UA9StoryLoopSubsystem::TickLandingZone(float RealDt)
{
	ASpacecraftActor* C = Craft.Get();
	const bool bPhaseOk = Phase == EA9StoryPhase::Descent || Phase == EA9StoryPhase::Crisis || Phase == EA9StoryPhase::Recovery;
	if (!C || !bPhaseOk || bOrbitActive || C->HasLanded())
	{
		LZState = -1;
		return;
	}
	const FSpacecraftTelemetry& T = C->GetTelemetryComponent()->GetTelemetry();
	if (T.TrueAltitude <= 0.5f || T.TrueAltitude > LZCueAltitudeM)
	{
		LZState = -1;
		return;
	}
	const float Slope = C->GetGuidanceComputer()->GetSurfaceSlopeDeg();
	const int32 NewState = (Slope >= 0.f && Slope <= LZMaxSlopeDeg && T.HorizontalSpeed <= LZMaxHorizontalSpeed) ? 1 : 0;
	LZTimer -= RealDt;
	if (NewState != LZState)
	{
		LZState = NewState;
		LZTimer = 4.f;
		++LZCueCount;
		// güvenli bölge: kısa, yüksek perdeli tek ton; güvensiz (eğim / yatay kayma): alçak uyarı tonu
		if (NewState == 1) { PlayOneShot(SndQuindarOpen, 0.3f, 1.35f); }
		else               { PlayOneShot(SndCaution, 0.35f, 0.8f); }
	}
	else if (NewState == 0 && LZTimer <= 0.f)
	{
		LZTimer = 4.f;
		++LZCueCount;
		PlayOneShot(SndCaution, 0.28f, 0.8f);
	}
}

void UA9StoryLoopSubsystem::UpdateOrbitDebug()
{
	float Fuel = 0.f;
	float Slope = -1.f;
	if (ASpacecraftActor* C = Craft.Get())
	{
		if (C->GetSystemsComponent()) { Fuel = C->GetSystemsComponent()->GetState().MainFuelKg; }
		if (C->GetGuidanceComputer()) { Slope = C->GetGuidanceComputer()->GetSurfaceSlopeDeg(); }
	}
	OrbitDebug = { OrbitAltM, OrbitVh, OrbitVv, OrbitProgress, MoonAngularRadiusDeg, static_cast<float>(HiddenSurface.Num()), Fuel,
		static_cast<float>(LZState), Slope, bOrbitActive ? 1.f : 0.f, MoonActor ? 1.f : 0.f, static_cast<float>(LZCueCount),
		MoonSunLux, MoonPhaseCos, MoonMID ? 1.f : 0.f, static_cast<float>(SkyBodies.Num()) };
}
