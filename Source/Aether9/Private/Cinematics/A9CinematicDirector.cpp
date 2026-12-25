// A9CinematicDirector.cpp

#include "Cinematics/A9CinematicDirector.h"

#include "Camera/HullCameraDirectorComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Camera/A9CameraManager.h"
#include "CineCameraActor.h"
#include "CineCameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Expedition/A9ExpeditionController.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "LevelSequence.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "MovieScene.h"
#include "MovieSceneObjectBindingID.h"
#include "Player/AstronautPawn.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cine, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarCinematics(TEXT("a9.Sinematik"), 1, TEXT("Oyun içi sinematikler: 0 = kapalı, 1 = açık."));

	FAutoConsoleCommandWithWorldAndArgs CmdPlay(TEXT("a9.SinematikOynat"), TEXT("Sekans oynatır: Orbit | Ignition | Surface | Zarya | SoftLanding | HardLanding | dur"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9CinematicDirector* D = World ? World->GetSubsystem<UA9CinematicDirector>() : nullptr;
			if (!D || Args.Num() == 0) { return; }
			if (Args[0] == TEXT("dur")) { D->Stop(TEXT("konsol")); } else { D->Play(Args[0]); }
		}));

	const TCHAR* Root = TEXT("/Game/Aether9/Cinematics/");
	constexpr double SetHeightCm = 3.0e6;
}

bool UA9CinematicDirector::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9CinematicDirector::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9CinematicDirector, STATGROUP_Tickables); }
bool UA9CinematicDirector::IsEnabled() { return CVarCinematics.GetValueOnGameThread() != 0; }

void UA9CinematicDirector::Deinitialize()
{
	Player = nullptr;
	Super::Deinitialize();
}

void UA9CinematicDirector::Play(const FString& Name, float DelaySeconds)
{
	if (!IsEnabled()) { return; }
	if (Player) { Stop(TEXT("yeni sekans")); }
	Pending = Name;
	Delay = FMath::Max(DelaySeconds, 0.f);
}

FTransform UA9CinematicDirector::CraftFrame(ASpacecraftActor* Craft) const
{
	// Çerçeve: araca bağlı görünür dış parçaların ortası, burun +X.
	FBox Box(ForceInit);
	TArray<AActor*> Parts;
	Craft->GetAttachedActors(Parts, true, true);
	for (const AActor* A : Parts)
	{
		if (!A || A->IsHidden() || A->IsA<APawn>()) { continue; }
		FVector O, E;
		A->GetActorBounds(true, O, E);
		if (E.Size() > 1.0 && E.Size() < 2000.0) { Box += FBox(O - E, O + E); }
	}
	return FTransform(Craft->GetActorQuat(), Box.IsValid ? Box.GetCenter() : Craft->GetActorLocation());
}

void UA9CinematicDirector::Begin()
{
	UWorld* World = GetWorld();
	const FString Name = Pending;
	Pending.Reset();
	Delay = -1.f;
	APlayerController* PC = World->GetFirstPlayerController();
	AAstronautPawn* Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	ASpacecraftActor* Craft = nullptr;
	for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; }
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	if (!PC || !Pilot || !Craft || !IsEnabled() || (Menu && Menu->IsMenuOpen()) || AA9ExpeditionController::IsExternalMission(World)) { return; }
	const UA9CameraManager* CamMode = World->GetSubsystem<UA9CameraManager>();
	if (PC->GetViewTarget() != Pilot && !(CamMode && CamMode->OwnsView()))
	{
		UE_LOG(LogA9Cine, Display, TEXT("[A9] Sinematik %s atlandı: oyuncu dış kamerada"), *Name);
		return;
	}
	const FString Path = FString::Printf(TEXT("%sSequences/LS_A9_%s.LS_A9_%s"), Root, *Name, *Name);
	ULevelSequence* Seq = LoadObject<ULevelSequence>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMovieScene* Scene = Seq ? Seq->GetMovieScene() : nullptr;
	if (!Scene) { UE_LOG(LogA9Cine, Warning, TEXT("[A9] Sinematik yok: %s"), *Path); return; }

	const bool bZarya = Name == TEXT("Zarya");
	AActor* Frame = nullptr;
	if (bZarya)
	{
		BuildZaryaSet();
		Frame = SetActor.Get();
	}
	else
	{
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		Frame = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP);
		if (Frame)
		{
			USceneComponent* R = NewObject<USceneComponent>(Frame);
			R->SetMobility(EComponentMobility::Movable);
			Frame->SetRootComponent(R);
			R->RegisterComponent();
			Frame->SetActorTransform(CraftFrame(Craft));
			Frame->AttachToActor(Craft, FAttachmentTransformRules::KeepWorldTransform);
		}
	}
	if (!Frame) { return; }
	FrameActor = Frame;

	FMovieSceneSequencePlaybackSettings Settings;
	Settings.bAutoPlay = false;
	// 1957 sahnesinde dünya yavaşlatılmıştır; sekans yine gerçek zamanda akar.
	Settings.PlayRate = 1.f / FMath::Max(UGameplayStatics::GetGlobalTimeDilation(World), 0.01f);
	ALevelSequenceActor* OutActor = nullptr;
	Player = ULevelSequencePlayer::CreateLevelSequencePlayer(World, Seq, Settings, OutActor);
	SequenceActor = OutActor;
	if (!Player || !OutActor) { Player = nullptr; Stop(TEXT("oynatıcı yok")); return; }

	// Sekanstaki her kamera yuvasına, çerçeveye bağlı bir Cine Camera verilir: kareler araçla birlikte akar, titremez.
	for (int32 i = 0; i < Scene->GetPossessableCount(); ++i)
	{
		const FMovieScenePossessable& P = Scene->GetPossessable(i);
		if (P.GetParent().IsValid()) { continue; }
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		ACineCameraActor* Cam = World->SpawnActor<ACineCameraActor>(ACineCameraActor::StaticClass(), Frame->GetActorTransform(), SP);
		if (!Cam) { continue; }
		Cam->AttachToActor(Frame, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		UCineCameraComponent* CC = Cam->GetCineCameraComponent();
		CC->bConstrainAspectRatio = false;
		CC->FocusSettings.FocusMethod = ECameraFocusMethod::Disable;
		CC->Filmback.SensorWidth = 36.f;
		CC->Filmback.SensorHeight = 20.25f;   // alan derinliği yok: RX 560X bütçesi
		CC->PostProcessSettings.bOverride_MotionBlurAmount = true;
		CC->PostProcessSettings.MotionBlurAmount = 0.f;
		Cameras.Add(Cam);
		OutActor->SetBinding(FMovieSceneObjectBindingID(UE::MovieScene::FRelativeObjectBindingID(P.GetGuid())), { Cam }, false);
	}
	SavedView = PC->GetViewTarget();
	if (UHullCameraDirectorComponent* D = Craft->FindComponentByClass<UHullCameraDirectorComponent>()) { D->SetPlayerControlLocked(true); }
	if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetExternalOverride(bZarya ? 0 : 1); }
	Current = Name;
	Elapsed = 0.f;
	Length = static_cast<float>(Player->GetDuration().AsSeconds());
	++PlayedCount;
	Player->Play();
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	UE_LOG(LogA9Cine, Display, TEXT("[A9] Sinematik başladı: %s, %.1f sn, %d kamera"), *Name, Length, Cameras.Num());
}

void UA9CinematicDirector::Stop(const TCHAR* Why)
{
	Delay = -1.f;
	Pending.Reset();
	UWorld* World = GetWorld();
	const bool bWas = !Current.IsEmpty();
	// Görüş hâlâ bizde mi: sekans sürerken başka bir sistem (dron, iniş, oda) kendi kamerasını açtıysa geri alınmaz.
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	AActor* Seen = PC ? PC->GetViewTarget() : nullptr;
	const bool bMine = !Seen || Seen == PC->GetPawn() || Seen == SavedView.Get() || Cameras.ContainsByPredicate([Seen](const ACineCameraActor* C) { return C == Seen; });
	if (Player) { Player->Stop(); }
	Player = nullptr;
	if (SequenceActor) { SequenceActor->Destroy(); SequenceActor = nullptr; }
	if (PC && bWas)
	{
		AActor* Back = !bMine ? Seen : SavedView.IsValid() ? SavedView.Get() : static_cast<AActor*>(PC->GetPawn());
		if (Back) { PC->SetViewTargetWithBlend(Back, 0.f); }
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
	}
	for (ACineCameraActor* C : Cameras) { if (C) { C->Destroy(); } }
	Cameras.Reset();
	DestroyZaryaSet();
	if (AActor* F = FrameActor.Get()) { F->Destroy(); }
	FrameActor.Reset();
	if (World && bWas)
	{
		for (TActorIterator<ASpacecraftActor> It(World); It; ++It)
		{
			if (UHullCameraDirectorComponent* D = It->FindComponentByClass<UHullCameraDirectorComponent>()) { D->SetPlayerControlLocked(false); }
			break;
		}
		if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetExternalOverride(-1); }
		UE_LOG(LogA9Cine, Display, TEXT("[A9] Sinematik bitti: %s (%s, %.1f sn), görüş %s"), *Current, Why, Elapsed, PC && PC->GetViewTarget() == PC->GetPawn() ? TEXT("pilotta") : (PC && SavedView.IsValid() && PC->GetViewTarget() == SavedView.Get() ? TEXT("önceki kamerada") : TEXT("DÖNMEDİ")));
	}
	Current.Reset();
}

void UA9CinematicDirector::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || !World->HasBegunPlay()) { return; }
	const float RealDt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	SkipGuard = FMath::Max(SkipGuard - RealDt, 0.f);
	const APlayerController* PC = World->GetFirstPlayerController();
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	if (IsBusy() && ((Menu && Menu->IsMenuOpen()) || !IsEnabled())) { Stop(TEXT("menü")); return; }
	if (Delay >= 0.f && !Player)
	{
		Delay -= RealDt;
		if (Delay < 0.f) { Begin(); }
		return;
	}
	if (!Player) { return; }
	Elapsed += RealDt;
	if (Elapsed > 0.4f && PC && (PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom)))
	{
		SkipGuard = 0.6f;
		Stop(TEXT("oyuncu atladı"));
		return;
	}
	TickZaryaSet(RealDt);
	if (Elapsed >= Length - 0.02f || !Player->IsPlaying()) { Stop(TEXT("tamamlandı")); }
}

// ---------------------------------------------------------------------------
// 1957: Zarya-1 kabini
// ---------------------------------------------------------------------------

void UA9CinematicDirector::BuildZaryaSet()
{
	DestroyZaryaSet();
	UWorld* World = GetWorld();
	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sMeshes/SM_ZR_Kabin.SM_ZR_Kabin"), Root), nullptr, LOAD_NoWarn | LOAD_Quiet);
	const APlayerController* PC = World->GetFirstPlayerController();
	if (!Mesh || !PC || !PC->GetPawn()) { UE_LOG(LogA9Cine, Warning, TEXT("[A9] SM_ZR_Kabin yok")); return; }
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AActor* A = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SP);
	if (!A) { return; }
	UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(A);
	M->SetMobility(EComponentMobility::Movable);
	A->SetRootComponent(M);
	M->SetStaticMesh(Mesh);
	M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	M->bCastDynamicShadow = true;
	M->SetLightingChannels(false, true, false);   // görev güneşi (75 000 lux) bu sete vurmaz; yalnız kendi ışıkları
	M->RegisterComponent();
	A->SetActorLocation(PC->GetPawn()->GetActorLocation() + FVector(0, 0, SetHeightCm));
	SetMIDs.Reset();
	for (int32 i = 0; i < M->GetNumMaterials(); ++i) { if (M->GetMaterial(i)) { SetMIDs.Add(M->CreateDynamicMaterialInstance(i)); } }
	auto Light = [A, M](const FVector& P, const FLinearColor& C, float Radius, float Source, bool bShadow)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(A);
		L->SetupAttachment(M);
		L->SetMobility(EComponentMobility::Movable);
		L->SetRelativeLocation(P);
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetLightColor(C);
		L->SetAttenuationRadius(Radius);
		L->SetSourceRadius(Source);
		L->SetCastShadows(bShadow);
		L->SetLightingChannels(false, true, false);
		L->SetIntensity(0.f);
		L->RegisterComponent();
		return L;
	};
	TubeLight = Light(FVector(50, 16, 20), FLinearColor(1.f, 0.52f, 0.20f), 240.f, 9.f, false);
	SunLight = Light(FVector(58, -44, 38), FLinearColor(1.f, 0.80f, 0.55f), 320.f, 8.f, false);
	SetActor = A;
}

void UA9CinematicDirector::TickZaryaSet(float RealDt)
{
	if (!SetActor.IsValid()) { return; }
	// Vakum tüpleri 2.5 sn'de ısınır (hafif titrer); gün doğumu 3. saniyeden sonra yuvarlak pencereden gelir.
	const float Warm = FMath::SmoothStep(0.2f, 2.6f, Elapsed) * (0.92f + 0.08f * FMath::PerlinNoise1D(Elapsed * 13.f));
	const float Sun = FMath::SmoothStep(2.6f, 7.0f, Elapsed);
	const float Beep = FMath::Fmod(Elapsed, 0.6f) < 0.3f ? 1.f : 0.f;   // "bip-bip" sinyali: gösterge aynı ritimde
	for (UMaterialInstanceDynamic* D : SetMIDs)
	{
		if (!D) { continue; }
		D->SetScalarParameterValue(TEXT("Isinma"), Warm);
		D->SetScalarParameterValue(TEXT("Gun"), Sun);
		D->SetScalarParameterValue(TEXT("Sinyal"), Beep);
		D->SetScalarParameterValue(TEXT("Saat"), Elapsed);
	}
	if (TubeLight) { TubeLight->SetIntensity(0.25f + 1.5f * Warm); }
	if (SunLight) { SunLight->SetIntensity(9.f * Sun * Sun); }
}

void UA9CinematicDirector::TickExternalZarya(const FVector& At, float Seconds)
{
	if (Player) { return; }
	if (!SetActor.IsValid()) { BuildZaryaSet(); if (AActor* A = SetActor.Get()) { A->SetActorLocation(At); } }
	Elapsed = Seconds;
	TickZaryaSet(0.f);
}

AActor* UA9CinematicDirector::TickMemorySet(float Seconds)
{
	if (Player) { return nullptr; }
	if (!SetActor.IsValid()) { BuildZaryaSet(); }
	Elapsed = Seconds;
	TickZaryaSet(0.f);
	return SetActor.Get();
}

void UA9CinematicDirector::EndExternalZarya() { if (!Player && SetActor.IsValid()) { DestroyZaryaSet(); } }

void UA9CinematicDirector::DestroyZaryaSet()
{
	if (AActor* A = SetActor.Get()) { A->Destroy(); }
	SetActor.Reset();
	SetMIDs.Reset();
	TubeLight = nullptr;
	SunLight = nullptr;
}
