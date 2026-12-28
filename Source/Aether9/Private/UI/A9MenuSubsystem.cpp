// A9MenuSubsystem.cpp

#include "UI/A9MenuSubsystem.h"

#include "Historic/A9HistoricFlights.h"
#include "Historic/A9SoyuzCabin.h"
#include "Operations/A9Operations.h"
#include "AudioDevice.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Core/A9Crossing.h"
#include "Core/Aether9CVars.h"
#include "Florida/A9Walker.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Cinematics/A9PrologueDirector.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Expedition/A9ExpeditionController.h"
#include "Environment/A9EarthSubsystem.h"
#include "Mission/A9FlightLog.h"
#include "Expedition/A9ExpeditionSave.h"
#include "Drone/A9MarsGround.h"
#include "Engine/Console.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Horizon/A9FarTerrain.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Moonbase/A9BaseSite.h"
#include "Photo/A9PhotoSubsystem.h"
#include "Player/A9HelmetSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Rendering/A9Upscale.h"
#include "Scalability.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Save/A9SaveStore.h"
#include "Save/A9SaveSubsystem.h"
#include "UI/A9MainMenuWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Menu, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarMenu(TEXT("a9.Menu"), 1,
		TEXT("Ana menü: 0 = gösterme, 1 = A9_Demo_Kokpit haritasında göster, 2 = her haritada göster."));
	// Pilot başının menü kadrajı (koltuğa göre): yaw pitch fov
	TAutoConsoleVariable<FString> CVarLook(TEXT("a9.MenuBakis"), TEXT("-16 0 62"), TEXT("Menü kadrajı: yaw pitch fov"));
	// Dünya: kadraj eksenine göre yaw pitch, görünür çap (derece), mesafe (m)
	TAutoConsoleVariable<int32> CVarWorld(TEXT("a9.MenuYer"), -1, TEXT("Ana ekranin dunyasi: -1 karakterin yeri, 0 Dunya, 1 Ay, 2 Mars (sinama)"));
	TAutoConsoleVariable<FString> CVarEarth(TEXT("a9.MenuDunya"), TEXT("18 6 5 3000"), TEXT("Dünya: yaw pitch cap_derece mesafe_m"));
	// Ön plan (kadraj uzayında cm): ileri sağ yukarı + araç yönüne göre yaw
	TAutoConsoleVariable<FString> CVarMug(TEXT("a9.MenuKupa"), TEXT("46 21 -15 0 90"), TEXT("Kupa: ileri sag yukari yaw duzeltme_roll"));
	TAutoConsoleVariable<FString> CVarBoard(TEXT("a9.MenuPano"), TEXT("42 -2 -13 -8 90"), TEXT("Pano: ileri sag yukari yaw kagit_yaw"));
	// Menüde göz (baş ekseni) kayması, koltuk ekseninde cm: ileri sağ yukarı
	TAutoConsoleVariable<FString> CVarEye(TEXT("a9.MenuGoz"), TEXT("-28 0 4"), TEXT("Menü göz kayması: ileri sag yukari (cm)"));
	TAutoConsoleVariable<float> CVarLight(TEXT("a9.MenuIsik"), 2.5f, TEXT("Menü sıcak dolgu ışığı (kandela)"));

	const TCHAR* MenuRoot = TEXT("/Game/_Project/Menu/");

	TArray<float> ParseFloats(const FString& S, int32 Count)
	{
		TArray<FString> Parts;
		S.ParseIntoArrayWS(Parts);
		TArray<float> Out;
		Out.Init(0.f, Count);
		for (int32 i = 0; i < Count && i < Parts.Num(); ++i) { Out[i] = FCString::Atof(*Parts[i]); }
		return Out;
	}

	template <typename T>
	T* LoadMenuAsset(const TCHAR* Name)
	{
		const FString Path = FString::Printf(TEXT("%s%s.%s"), MenuRoot, Name, Name);
		return LoadObject<T>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	}

	// Editörde (PIE) değiştirilen ayarları oturum sonunda geri yükle: editörün kendi ayarı bozulmasın.
	bool GEditorSettingsTouched = false;
	Scalability::FQualityLevels GOrigQuality;
	float GOrigFrameLimit = 0.f;
}

int32 UA9MenuSubsystem::VolumeStep = 10;
int32 UA9MenuSubsystem::FrameLimitIndex = -1;

bool UA9MenuSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9MenuSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UA9MenuSubsystem, STATGROUP_Tickables);
}

bool UA9MenuSubsystem::ShouldShowForWorld(const UWorld& World) const
{
	const int32 Mode = CVarMenu.GetValueOnGameThread();
	if (Mode <= 0) { return false; }
	if (Mode >= 2) { return true; }
	return World.GetMapName().Contains(TEXT("A9_Demo_Kokpit"));
}

void UA9MenuSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	int32 CmdValue = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9Menu="), CmdValue))
	{
		CVarMenu->Set(CmdValue, ECVF_SetByCommandline);
	}
	SndMove = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	SndConfirm = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_KapakKapa.SW_A9_KapakKapa"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	SndBack = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_SalterBirak.SW_A9_SalterBirak"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	SndHum = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_KabinOrtam.SW_A9_KabinOrtam"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	SndStatic = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_TelsizParazit.SW_A9_TelsizParazit"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	LoadGameplaySettings();
	// Motorun geliştirme uyarıları (ör. "REFLECTION CAPTURES NEED TO BE REBUILT") oyuncunun ekranında görünmesin.
	if (!GIsEditor) { GAreScreenMessagesEnabled = false; }
	const UA9Crossing* Crossing = UA9Crossing::Get(&InWorld);
	bPendingShow = ShouldShowForWorld(InWorld) || (Crossing && Crossing->HasThen());
	if (AA9FloridaMode::Is(&InWorld)) { bPendingShow = false; bSessionActive = true; }      // yeni Dünya haritası oyunun kendisidir: Esc duraklatır
	PendingTime = 0.f;
}

void UA9MenuSubsystem::Deinitialize()
{
	SetWorldRendering(true);
	if (GIsEditor && GEditorSettingsTouched)
	{
		Scalability::SetQualityLevels(GOrigQuality);
		if (UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr)
		{
			GS->SetFrameRateLimit(GOrigFrameLimit);
			GS->ApplyNonResolutionSettings();
		}
		GEditorSettingsTouched = false;
	}
	Super::Deinitialize();
}

bool UA9MenuSubsystem::IsMenuOpen() const
{
	return Widget && Widget->IsInViewport();
}

bool UA9MenuSubsystem::CanContinue() const
{
	return bSessionActive || A9Save::Has(EA9SaveCat::Career) || A9Save::Has(EA9SaveCat::History);
}

// ---------------------------------------------------------------------------
// Açma / kapama
// ---------------------------------------------------------------------------

void UA9MenuSubsystem::ShowMenu(bool bPauseGame)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC)
	{
		return;
	}
	if (!Craft.IsValid())
	{
		for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; }
	}

	if (AA9EarthReturnController* Return = AA9EarthReturnController::Find(World)) { Return->SetMenuOpen(true); }
	if (AA9ExpeditionController* Expedition = AA9ExpeditionController::Find(World)) { Expedition->SetMenuOpen(true); }
	if (bPauseGame)
	{
		UGameplayStatics::SetGamePaused(World, true);
	}
	else if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>())
	{
		Story->SetEnabled(false);   // menüde hikâye beklesin; kabin ortam sesi sürer
	}
	bPausedMenu = bPauseGame;

	if (Craft.IsValid() && !bEyeCaptured && PC->PlayerCameraManager)
	{
		EyeLocal = Craft->GetActorTransform().InverseTransformPosition(PC->PlayerCameraManager->GetCameraLocation());
		bEyeCaptured = true;
	}

	// Oyun içi (duraklatılmış) menü mevcut görüntünün üstüne açılır; pencere kadrajı ve ön plan
	// objeleri yalnızca açılış menüsünde (duraklatılmış karede kamera sıçraması hareket bulanıklığı bırakır).
	if (!bPauseGame)
	{
		ApplyLook();
		SpawnScene();
		UpdateScene();
	}

	if (!Widget)
	{
		Widget = CreateWidget<UA9MainMenuWidget>(PC, UA9MainMenuWidget::StaticClass());
		Widget->SetOwnerSubsystem(this);
		Widget->SetIsFocusable(true);
		Widget->SetVisibility(ESlateVisibility::Visible);
	}
	if (!Widget->IsInViewport())
	{
		Widget->AddToViewport(50);
	}
	Widget->ResetState(CanContinue());
	SetWorldRendering(false);   // menü tam ekranı kaplar: arkadaki kokpit çizilmez (GPU boşa çalışmasın)
	NextStatic = FMath::FRandRange(6.f, 14.f);

	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Widget->TakeWidget());
	Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
	PC->FlushPressedKeys();
	PC->SetInputMode(Mode);
	PC->SetShowMouseCursor(true);
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Ana menü açıldı (duraklatma=%d, devam=%d)"), bPauseGame ? 1 : 0, CanContinue() ? 1 : 0);
}

void UA9MenuSubsystem::ApplyLook()
{
	APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	const TArray<float> Look = ParseFloats(CVarLook.GetValueOnGameThread(), 3);
	if (AAstronautPawn* Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr)
	{
		const TArray<float> E = ParseFloats(CVarEye.GetValueOnGameThread(), 3);
		Pilot->SetMenuLook(true, Look[0], Look[1], Look[2] > 1.f ? Look[2] : 64.f, FVector(E[0], E[1], E[2]));
	}
}

void UA9MenuSubsystem::HideMenu()
{
	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	SetWorldRendering(true);
	if (UA9FilmSubsystem* Films = World ? World->GetSubsystem<UA9FilmSubsystem>() : nullptr) { Films->HideInset(); }
	if (Hum)
	{
		Hum->FadeOut(0.4f, 0.f);
		Hum = nullptr;
	}
	if (Widget)
	{
		Widget->RemoveFromParent();
	}
	if (PC)
	{
		PC->SetInputMode(FInputModeGameOnly());
		PC->SetShowMouseCursor(false);
		PC->FlushPressedKeys();
		AAstronautPawn* Pilot = Cast<AAstronautPawn>(PC->GetPawn());
		if (Pilot && Pilot->IsMenuLookActive())
		{
			Pilot->SetMenuLook(false, 0.f, 0.f, 0.f);
		}
	}
	DestroyProps();
	if (AA9EarthReturnController* Return = AA9EarthReturnController::Find(World)) { Return->SetMenuOpen(false); }
	if (AA9ExpeditionController* Expedition = AA9ExpeditionController::Find(World)) { Expedition->SetMenuOpen(false); }
	if (bPausedMenu && World)
	{
		UGameplayStatics::SetGamePaused(World, false);
	}
	bPausedMenu = false;
}

// ---------------------------------------------------------------------------
// Eylemler
// ---------------------------------------------------------------------------

void UA9MenuSubsystem::ActionContinue()
{
	if (!CanContinue())
	{
		return;
	}
	++ActionCounts[0];
	if (bPausedMenu)
	{
		HideMenu();     // oturuma kaldığı yerden dön
		return;
	}
	// İlk açılış + kayıt: yörünge daha önce uçuldu, motorlu alçalmadan devam edilir.
	if (UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>()) { Program->Select(UA9MissionProgram::Find(TEXT("Approach"))); }
	StartSession(false);
}

void UA9MenuSubsystem::ActionPhoto()
{
	if (!bPausedMenu) { return; }
	HideMenu();
	if (UA9PhotoSubsystem* Photo = GetWorld()->GetSubsystem<UA9PhotoSubsystem>()) { Photo->Open(); }
}

bool UA9MenuSubsystem::Cross(TFunction<void(UA9MenuSubsystem&)> Then)
{
	UA9Crossing* Crossing = UA9Crossing::Get(GetWorld());
	if (!Crossing || !AA9FloridaMode::Is(GetWorld())) { return false; }
	HideMenu();
	return Crossing->ToMain(MoveTemp(Then));
}

void UA9MenuSubsystem::ActionPlace(const FString& Pin)
{
	if (Cross([Pin](UA9MenuSubsystem& M) { M.ActionPlace(Pin); })) { return; }
	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (!Program) { return; }
	Program->Select(UA9MissionProgram::Find(TEXT("Expedition")));
	Program->Expedition() = FA9ExpeditionRecord();
	AA9ExpeditionController::ArriveAt = Pin;
	StartExpeditionAt(EA9ExPhase::Preflight);
}

void UA9MenuSubsystem::ActionContinueExpedition()
{
	if (Cross([](UA9MenuSubsystem& M) { M.ActionContinueExpedition(); })) { return; }
	FA9ExpeditionRecord R;
	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (!Program || !A9ExpeditionSave::Read(R)) { return; }
	++ActionCounts[1];
	Program->Select(UA9MissionProgram::Find(TEXT("Expedition")));
	if (R.bLanded && (R.Phase == EA9ExPhase::Surface || R.Phase == EA9ExPhase::LunarAscent))
	{
		// Kayıtlı yer zeminin altında ya da havada kaldıysa (arazi güncellenmiş olabilir) zemine oturtulur.
		const UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>();
		FVector At, N;
		if (Moon && Moon->GroundAt(R.LandingLocation, At, N))
		{
			const double Want = At.Z + 429.0;
			if (FMath::Abs(R.LandingLocation.Z - Want) > 400.0) { UE_LOG(LogA9Menu, Warning, TEXT("[A9] Kayıtlı iniş yüksekliği düzeltildi: %.0f cm"), Want - R.LandingLocation.Z); R.LandingLocation.Z = Want; R.LandingRotation = FRotator(0.0, R.LandingRotation.Yaw, 0.0); }
		}
		else { UE_LOG(LogA9Menu, Warning, TEXT("[A9] Kayıtlı iniş yerinde zemin yok: inişin başına dönülüyor")); R.bLanded = false; R.Phase = EA9ExPhase::Landing; }
	}
	Program->Expedition() = R;
	StartExpeditionAt(R.Phase);
}

void UA9MenuSubsystem::StartExpeditionAt(EA9ExPhase Phase)
{
	UWorld* World = GetWorld();
	UA9MissionProgram* Program = World->GetSubsystem<UA9MissionProgram>();
	UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	if (!Program || !Story) { return; }
	if (!Program->IsExpedition() && !Program->IsSegment()) { Program->Select(UA9MissionProgram::Find(TEXT("Expedition"))); }
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Sefer aşaması başlıyor: %s"), FA9ExpeditionRecord::PhaseTitle(Phase));
	if (Phase == EA9ExPhase::Landing) { StartSession(true); return; }
	if (AA9EarthReturnController* Return = AA9EarthReturnController::Find(World)) { Return->Destroy(); }
	if (AA9ExpeditionController* Old = AA9ExpeditionController::Find(World)) { Old->Destroy(); }
	A9FarTerrain::Set(World, Program->GetActive() && Program->GetActive()->bHorizon);
	HideMenu();
	if (Phase == EA9ExPhase::EarthReturn) { bSessionActive = AA9EarthReturnController::Launch(World) != nullptr; return; }
	if (Phase == EA9ExPhase::Surface || Phase == EA9ExPhase::LunarAscent)
	{
		const FA9ExpeditionRecord& R = Program->Expedition();
		FTransform Where(R.LandingRotation, R.LandingLocation);
		if (!R.bLanded)
		{
			// Kayıtsız (test) başlangıç: evin altındaki zemin.
			for (TActorIterator<ASpacecraftActor> It(World); It; ++It)
			{
				FCollisionQueryParams Q(SCENE_QUERY_STAT(A9ExGround), true, *It);
				TArray<AActor*> A; It->GetAttachedActors(A, true, true); Q.AddIgnoredActors(A);
				FHitResult H;
				const FVector P = It->GetActorLocation();
				if (World->LineTraceSingleByChannel(H, P, P - FVector(0, 0, 1.0e6), ECC_Visibility, Q)) { Where = FTransform(FRotator(0, It->GetActorRotation().Yaw, 0), FVector(H.ImpactPoint) + FVector(0, 0, 25.0)); }
				Program->Expedition().LandingLocation = Where.GetLocation(); Program->Expedition().LandingRotation = Where.Rotator(); Program->Expedition().bLanded = true; Program->Expedition().LandingVS = -1.2f; Program->Expedition().LandingTilt = 2.f; Program->Expedition().LandingFuel = 0.1f;
				break;
			}
		}
		Story->PrepareLanded(Where);
	}
	bSessionActive = AA9ExpeditionController::Launch(World, Phase) != nullptr;
}

void UA9MenuSubsystem::ActionMoonbase()
{
	if (Cross([](UA9MenuSubsystem& M) { M.ActionMoonbase(); })) { return; }
	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (!Program) { return; }
	Program->Select(UA9MissionProgram::Find(TEXT("Moonbase")));
	const FTransform Where = AA9BaseSite::FindGround(GetWorld());
	FA9ExpeditionRecord R;
	R.bLanded = true;
	R.LandingLocation = Where.GetLocation();
	R.LandingRotation = Where.Rotator();
	R.LandingVS = -1.f; R.LandingFuel = 0.1f; R.Samples = 31; R.Experiments = 15;
	R.bAssisted = Aether9CVars::IsEasyMode();
	Program->Expedition() = R;
	StartExpeditionAt(EA9ExPhase::Surface);
}

void UA9MenuSubsystem::ActionVisitSite(int32 SiteId)
{
	if (Cross([SiteId](UA9MenuSubsystem& M) { M.ActionVisitSite(SiteId); })) { return; }
	UWorld* World = GetWorld();
	UA9MissionProgram* Program = World->GetSubsystem<UA9MissionProgram>();
	const UA9LivingMoonSubsystem* Moon = World->GetSubsystem<UA9LivingMoonSubsystem>();
	FA9MoonSite* Site = A9LunarMemory::Find(SiteId);
	if (!Program || !Moon || !Site) { return; }
	if (Site->Mission == TEXT("Moonbase")) { ActionMoonbase(); return; }
	++Site->Visits;
	Program->Select(UA9MissionProgram::Find(TEXT("Visit")));
	FA9ExpeditionRecord R;
	// Eski yerin 38 m yanına, başka kalıntıdan uzak ve düz bir noktaya.
	FVector Best = Site->Location;
	double Score = 1.0e12;
	for (int32 i = 0; i < 12; ++i)
	{
		const FVector At = Site->Location + FRotator(0, i * 30.0, 0).Vector() * 3800.0;
		double Bad = 0.0, Lo = 1.0e12, Hi = -1.0e12;
		for (const FA9MoonSite& Other : A9LunarMemory::Get().Sites) { if (FVector::Dist2D(Other.Location, At) < 2200.0) { Bad += 1.0e6; } }
		for (int32 k = 0; k < 6; ++k) { FVector G, N; if (Moon->GroundAt(At + FRotator(0, k * 60.0, 0).Vector() * 500.0, G, N)) { Lo = FMath::Min(Lo, G.Z); Hi = FMath::Max(Hi, G.Z); } else { Bad += 1.0e6; } }
		Bad += Hi - Lo;
		if (Bad < Score) { Score = Bad; Best = FVector(At.X, At.Y, (Lo + Hi) * 0.5 + 429.0); }
	}
	R.bLanded = true;
	R.LandingLocation = Best;
	R.LandingRotation = FRotator(0, (Site->Location - Best).Rotation().Yaw, 0);
	R.LandingVS = -1.f; R.LandingFuel = 0.1f; R.Samples = 31; R.Experiments = 15;
	R.bAssisted = Aether9CVars::IsEasyMode();
	Program->Expedition() = R;
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Eski iniş yerine dönüş: %s, ziyaret %d"), *Site->Title(), Site->Visits);
	A9LunarMemory::Save();
	StartExpeditionAt(EA9ExPhase::Surface);
}

void UA9MenuSubsystem::StartSession(bool bFromOrbit)
{
	if (AA9ExpeditionController* Expedition = AA9ExpeditionController::Find(GetWorld())) { Expedition->Destroy(); }
	if (AA9EarthReturnController* Return = AA9EarthReturnController::Find(GetWorld())) { Return->Destroy(); }
	if (const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>()) { A9FarTerrain::Set(GetWorld(), Program->GetActive() && Program->GetActive()->bHorizon); }
	HideMenu();
	if (UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>())
	{
		Story->SetEnabled(true);
		if (bFromOrbit) { Story->RestartLoop(); }
		else { Story->RestartFromDescent(); }
	}
	bSessionActive = true;
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Görev başladı: %s"), bFromOrbit ? TEXT("yörünge") : TEXT("900 m alçalma"));
}

void UA9MenuSubsystem::ActionMission(int32 Index)
{
	if (!UA9MissionProgram::All().IsValidIndex(Index)) { return; }
	// Sefer evde başlar: yeni Dünya haritası (sahibin isteği, 27 Aralık 22:56).
	const bool bHome = UA9MissionProgram::LockReason(Index).IsEmpty() && UA9MissionProgram::All()[Index].Start == EA9MissionStart::Expedition && !UA9MissionProgram::All()[Index].bBase;
	if (AA9FloridaMode::Is(GetWorld()) && bHome) { HideMenu(); return; }      // zaten evdeyiz: roket beyaz haritadan (M) seçilir
	if (Cross([Index](UA9MenuSubsystem& M) { M.ActionMission(Index); })) { return; }
	if (UA9Crossing* Crossing = UA9Crossing::Get(GetWorld()); Crossing && bHome && UA9Crossing::Ready() && CVarMenu.GetValueOnGameThread() == 1) { ++ActionCounts[1]; if (Crossing->ToEarth(FString())) { return; } }
	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (!Program || !UA9MissionProgram::All().IsValidIndex(Index)) { return; }
	if (const FString Why = UA9MissionProgram::LockReason(Index); !Why.IsEmpty()) { UE_LOG(LogA9Menu, Display, TEXT("[A9] Görev kilitli: %s (%s)"), UA9MissionProgram::All()[Index].Id, *Why); return; }
	++ActionCounts[1];
	Program->Select(Index);
	if (UA9MissionProgram::All()[Index].bBase) { ActionMoonbase(); return; }
	const EA9MissionStart Start = UA9MissionProgram::All()[Index].Start;
	if (Start == EA9MissionStart::Expedition) { Program->Expedition() = FA9ExpeditionRecord(); StartExpeditionAt(EA9ExPhase::Preflight); return; }
	if (Start == EA9MissionStart::Segment) { Program->Expedition() = FA9ExpeditionRecord(); StartExpeditionAt(UA9MissionProgram::All()[Index].SegFrom); if (FCString::Strcmp(UA9MissionProgram::All()[Index].Id, TEXT("CFirstOrbit")) == 0) { UA9FilmSubsystem::PlayOnce(GetWorld(), 18); } return; }      // "First Fire"
	if (AA9ExpeditionController* Expedition = AA9ExpeditionController::Find(GetWorld())) { Expedition->Destroy(); }
	if (Start != EA9MissionStart::EarthReturn) { StartSession(Start == EA9MissionStart::Orbit); return; }
	HideMenu();
	bSessionActive = AA9EarthReturnController::Launch(GetWorld()) != nullptr;
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Görev başladı: Dünya'ya dönüş (%d)"), bSessionActive ? 1 : 0);
}

void UA9MenuSubsystem::ActionFinalApproach() { ActionMission(UA9MissionProgram::Find(TEXT("Approach"))); }
void UA9MenuSubsystem::ActionEarthReturn() { ActionMission(UA9MissionProgram::Find(TEXT("Return"))); }

void UA9MenuSubsystem::ActionHistoric(const FString& Id)
{
	if (Cross([Id](UA9MenuSubsystem& M) { M.ActionHistoric(Id); })) { return; }
	const A9Historic::FFlight* F = A9Historic::Find(Id);
	if (!F || !F->bBuilt) { return; }
	if (AA9ExpeditionController* Expedition = AA9ExpeditionController::Find(GetWorld())) { Expedition->Destroy(); }
	HideMenu();
	bSessionActive = AA9SoyuzCabin::Open(GetWorld(), F->Id) != nullptr;
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Görev başladı: tarihi uçuş %s (%d)"), *Id, bSessionActive ? 1 : 0);
	if (!bSessionActive) { ShowMenu(false); }
}

void UA9MenuSubsystem::ReturnFromEarthReturn()
{
	bSessionActive = false;
	// Sefer bitti: oyuncu evine döner.
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	if (UA9Crossing* Crossing = UA9Crossing::Get(GetWorld()); Crossing && Program && Program->IsExpedition() && UA9Crossing::Ready() && CVarMenu.GetValueOnGameThread() == 1 && Crossing->ToEarth(TEXT("ev"))) { return; }
	ShowMenu(false);
}

void UA9MenuSubsystem::ActionNewGame()
{
	ActionMission(UA9MissionProgram::Find(TEXT("Descent")));
}

void UA9MenuSubsystem::ActionWatchIntro()
{
	UA9PrologueDirector* Prologue = GetWorld() ? GetWorld()->GetSubsystem<UA9PrologueDirector>() : nullptr;
	if (!Prologue || !CanWatchIntro() || Prologue->IsPlaying()) { return; }
	HideMenu();
	if (!Prologue->Start(true)) { ShowMenu(false); }
}

void UA9MenuSubsystem::ActionFilm(int32 No)
{
	UA9FilmSubsystem* Films = GetWorld() ? GetWorld()->GetSubsystem<UA9FilmSubsystem>() : nullptr;
	if (!Films) { return; }
	if (Hum) { Hum->SetPaused(true); }
	TWeakObjectPtr<UA9MenuSubsystem> Me = this;
	auto Back = [Me]()
	{
		UA9MenuSubsystem* M = Me.Get();
		APlayerController* PC = M && M->GetWorld() ? M->GetWorld()->GetFirstPlayerController() : nullptr;
		if (!PC || !M->Widget) { return; }
		if (M->Hum) { M->Hum->SetPaused(false); }
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(M->Widget->TakeWidget());
		PC->SetInputMode(Mode);
		PC->SetShowMouseCursor(true);
	};
	if (!Films->PlayFilm(No, Back)) { Back(); }
}

void UA9MenuSubsystem::ActionQuit()
{
	++ActionCounts[2];
	UWorld* World = GetWorld();
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Çıkış"));
	UKismetSystemLibrary::QuitGame(World, World ? World->GetFirstPlayerController() : nullptr, EQuitPreference::Quit, false);
}

void UA9MenuSubsystem::PlayUISound(EA9UISound Which)
{
	switch (Which)
	{
	case EA9UISound::Focus:   if (SndMove) { UGameplayStatics::PlaySound2D(this, SndMove, 0.22f, FMath::FRandRange(1.28f, 1.36f)); } break;
	case EA9UISound::Confirm: if (SndConfirm) { UGameplayStatics::PlaySound2D(this, SndConfirm, 0.6f, 0.72f); } break;
	case EA9UISound::Back:    if (SndBack) { UGameplayStatics::PlaySound2D(this, SndBack, 0.3f, 0.95f); } break;
	}
}

void UA9MenuSubsystem::SetWorldRendering(bool bEnable)
{
	if (UGameViewportClient* V = GetWorld() ? GetWorld()->GetGameViewport() : nullptr) { V->bDisableWorldRendering = !bEnable; }
	if (bEnable) { CapMenuFrameRate(false); }
}

void UA9MenuSubsystem::CapMenuFrameRate(bool bMenu)
{
	// Menü çok hafif (GPU < 1 ms): sınırsız bırakılırsa yüzlerce FPS ile boşuna ısıtır.
	if (GIsEditor || !GEngine) { return; }
	const UGameUserSettings* GS = GEngine->GetGameUserSettings();
	const float User = GS ? GS->GetFrameRateLimit() : 0.f;
	const float Want = bMenu ? (User > 0.f ? FMath::Min(User, 60.f) : 60.f) : User;
	if (!FMath::IsNearlyEqual(GEngine->GetMaxFPS(), Want)) { GEngine->SetMaxFPS(Want); }
}

void UA9MenuSubsystem::KeepFocus()
{
	// Pencere açılışta etkin değilse ya da Alt+Tab yapılırsa Slate odağı menüden düşer; klavye ve kumanda o zaman ölür.
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const UGameViewportClient* V = GetWorld()->GetGameViewport();
	const bool bConsole = V && V->ViewportConsole && V->ViewportConsole->ConsoleActive();
	if (PC && Widget && !bConsole && !Widget->HasUserFocus(PC) && !Widget->HasUserFocusedDescendants(PC))
	{
		Widget->SetUserFocus(PC);
		if (!bFocusLogged)
		{
			bFocusLogged = true;
			UE_LOG(LogA9Menu, Display, TEXT("[A9] Menü odağı geri alındı: %d"), Widget->HasUserFocus(PC) ? 1 : 0);
		}
	}
}

void UA9MenuSubsystem::TickMenuAudio(float RealDt)
{
	// Havalandırma uğultusu: açılışta hikâye sisteminin kabin döngüsü zaten çalar; duraklatılmış oyunda dünya sesleri durur, menü kendi uğultusunu çalar.
	if (bPausedMenu && !Hum && SndHum)
	{
		Hum = UGameplayStatics::CreateSound2D(GetWorld(), SndHum, 0.2f, 0.92f, 0.f, nullptr, false, false);
		if (Hum) { Hum->bIsUISound = true; Hum->FadeIn(1.2f, 1.f); }
	}
	// Seyrek, uzak telsiz paraziti
	NextStatic -= RealDt;
	if (NextStatic <= 0.f && SndStatic)
	{
		NextStatic = FMath::FRandRange(16.f, 38.f);
		if (UAudioComponent* A = UGameplayStatics::CreateSound2D(GetWorld(), SndStatic, 0.09f, FMath::FRandRange(0.8f, 1.1f), FMath::FRandRange(0.f, 1.f), nullptr, false, true))
		{
			A->bIsUISound = true;
			A->SetLowPassFilterEnabled(true);
			A->SetLowPassFilterFrequency(1700.f);
			A->FadeIn(0.05f, 1.f);
			A->StopDelayed(FMath::FRandRange(0.35f, 1.3f));
		}
	}
}

// ---------------------------------------------------------------------------
// Ayarlar
// ---------------------------------------------------------------------------

FString UA9MenuSubsystem::GetQualityLabel() const
{
	static const TCHAR* Names[4] = { TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Ultra") };
	for (int32 V : Detail) { if (V >= 0) { return FString(Names[FMath::Clamp(QualityStep, 0, 3)]) + TEXT(" (custom)"); } }
	return Names[FMath::Clamp(QualityStep, 0, 3)];
}

namespace
{
	// Oyunun kendi dört düzeyi (Cinematic güçlü kartlar içindir; RX 560X hedefi Medium). Motorun hazır düzeyleri kullanılmaz: gölgeyi kapatır (güneş gövdeden sızar) ve
	// çözünürlüğü %50'ye indirir. Medium = ölçülen ve yayınlanan ayar (RX 560X, 1080p).
	struct FA9Quality { int32 View, AA, GI, Reflection, Post, Texture, Effects, Foliage, Shading; };   // iç çözünürlük: A9Upscale::PercentFor
	const FA9Quality Qualities[4] = {
		{ 2, 1, 1, 1, 0, 2, 1, 0, 2 },
		{ 3, 2, 2, 2, 1, 3, 2, 1, 3 },
		{ 3, 3, 2, 2, 2, 3, 3, 2, 3 },
		{ 3, 3, 3, 3, 3, 3, 3, 3, 3 } };
	const TCHAR* DetailKeys[5] = { TEXT("AntiAliasing"), TEXT("Textures"), TEXT("Shadows"), TEXT("Effects"), TEXT("PostProcess") };
}

int32 UA9MenuSubsystem::DetailValue(int32 Which) const
{
	if (Detail[Which] >= 0) { return Detail[Which]; }
	const FA9Quality& Q = Qualities[FMath::Clamp(QualityStep, 0, 3)];
	const int32 V[5] = { Q.AA, Q.Texture, QualityStep >= 3 ? 3 : 1, Q.Effects, Q.Post };
	return V[Which];
}

void UA9MenuSubsystem::ApplyQuality()
{
	UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!GS) { return; }
	const FA9Quality& Q = Qualities[FMath::Clamp(QualityStep, 0, 3)];
	GS->SetViewDistanceQuality(Q.View);
	GS->SetAntiAliasingQuality(DetailValue(0));
	GS->SetShadowQuality(FMath::Max(DetailValue(2), 1));   // hiçbir düzeyde kapanmaz: kapanırsa kokpit bembeyaz olur
	GS->SetGlobalIlluminationQuality(Q.GI);
	GS->SetReflectionQuality(Q.Reflection);
	GS->SetPostProcessingQuality(DetailValue(4));
	GS->SetTextureQuality(DetailValue(1));
	GS->SetVisualEffectQuality(DetailValue(3));
	GS->SetFoliageQuality(Q.Foliage);
	GS->SetShadingQuality(Q.Shading);
	const float Percent = A9Upscale::PercentFor(A9Upscale::Active(), QualityStep);
	GS->SetResolutionScaleValueEx(Percent);
	GS->ApplyNonResolutionSettings();
	A9Upscale::Apply(QualityStep);   // yöntem ve iç çözünürlük
	if (IConsoleVariable* VS = IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync"))) { VS->SetWithCurrentPriority(VSync); }
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Grafik düzeyi: %s (%%%.0f)"), *GetQualityLabel(), Percent);
}

void UA9MenuSubsystem::CycleQuality(int32 Direction)
{
	UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!GS) { return; }
	if (GIsEditor && !GEditorSettingsTouched)
	{
		GOrigQuality = Scalability::GetQualityLevels();
		GOrigFrameLimit = GS->GetFrameRateLimit();
		GEditorSettingsTouched = true;
	}
	QualityStep = (QualityStep + (Direction >= 0 ? 1 : -1) + 4) % 4;
	for (int32& V : Detail) { V = -1; }   // hazır düzey seçilince ayrıntılar ona döner
	ApplyQuality();
	if (!GIsEditor) { GS->SaveSettings(); }
	SaveGameplaySettings();
}

FString UA9MenuSubsystem::GetDetailLabel(int32 Which) const
{
	if (Which == 6) { return A9Upscale::Name(A9Upscale::Active()); }
	if (Which == 5) { return VSync ? TEXT("On") : TEXT("Off"); }
	static const TCHAR* Names[4] = { TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Ultra") };
	return Names[FMath::Clamp(DetailValue(Which), 0, 3)];
}

void UA9MenuSubsystem::CycleDetail(int32 Which, int32 Direction)
{
	if (Which == 5) { VSync = VSync ? 0 : 1; }
	else if (Which == 6) { A9Upscale::ForcePercent(0.f); A9Upscale::SetWanted(A9Upscale::Next(A9Upscale::Active(), Direction)); }
	else
	{
		const int32 Min = Which == 2 ? 1 : 0;   // gölge kapatılamaz: güneş gövdeden sızar
		const int32 Count = 4 - Min;
		Detail[Which] = Min + (DetailValue(Which) - Min + (Direction >= 0 ? 1 : -1) + Count) % Count;
	}
	ApplyQuality();
	if (!GIsEditor && GEngine && GEngine->GetGameUserSettings()) { GEngine->GetGameUserSettings()->SaveSettings(); }
	SaveGameplaySettings();
}

FString UA9MenuSubsystem::GetFrameLimitLabel() const
{
	UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	const float L = GS ? GS->GetFrameRateLimit() : 0.f;
	return L <= 0.f ? FString(TEXT("Off")) : FString::Printf(TEXT("%d FPS"), FMath::RoundToInt(L));
}

void UA9MenuSubsystem::CycleFrameLimit(int32 Direction)
{
	UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!GS) { return; }
	if (GIsEditor && !GEditorSettingsTouched)
	{
		GOrigQuality = Scalability::GetQualityLevels();
		GOrigFrameLimit = GS->GetFrameRateLimit();
		GEditorSettingsTouched = true;
	}
	static const float Values[3] = { 60.f, 30.f, 0.f };
	if (FrameLimitIndex < 0)
	{
		const float L = GS->GetFrameRateLimit();
		FrameLimitIndex = L <= 0.f ? 2 : (L <= 30.f ? 1 : 0);
	}
	FrameLimitIndex = (FrameLimitIndex + (Direction >= 0 ? 1 : -1) + 3) % 3;
	GS->SetFrameRateLimit(Values[FrameLimitIndex]);
	GS->ApplyNonResolutionSettings();
	if (!GIsEditor) { GS->SaveSettings(); }
}

FString UA9MenuSubsystem::GetVolumeLabel() const
{
	return FString::Printf(TEXT("%d%%"), VolumeStep * 10);
}

void UA9MenuSubsystem::ApplyVolume()
{
	if (UWorld* World = GetWorld())
	{
		FAudioDeviceHandle Device = World->GetAudioDevice();
		if (Device) { Device->SetTransientPrimaryVolume(VolumeStep / 10.f); }
	}
}

void UA9MenuSubsystem::CycleVolume(int32 Direction)
{
	// Kaydırıcı: uçlarda durur, başa sarmaz.
	SetVolume01((VolumeStep + (Direction >= 0 ? 1 : -1)) / 10.f);
}

void UA9MenuSubsystem::SetVolume01(float Value)
{
	const int32 Step = FMath::Clamp(FMath::RoundToInt(Value * 10.f), 0, 10);
	if (Step == VolumeStep) { return; }
	VolumeStep = Step;
	ApplyVolume();
	SaveGameplaySettings();
}

namespace
{
	const EWindowMode::Type WindowModes[3] = { EWindowMode::Fullscreen, EWindowMode::WindowedFullscreen, EWindowMode::Windowed };

	int32 CurrentWindowIndex(const UGameUserSettings* GS)
	{
		for (int32 i = 0; i < 3; ++i) { if (GS && GS->GetFullscreenMode() == WindowModes[i]) { return i; } }
		return 0;
	}

	/** Kenarlıksız pencere her zaman masaüstü çözünürlüğündedir. */
	FIntPoint EffectiveResolution(const UGameUserSettings* GS)
	{
		if (!GS) { return FIntPoint::ZeroValue; }
		return GS->GetFullscreenMode() == EWindowMode::WindowedFullscreen ? GS->GetDesktopResolution() : GS->GetScreenResolution();
	}

	TArray<FIntPoint> DisplayModes(const FIntPoint& Current)
	{
		TArray<FIntPoint> Out;
		UKismetSystemLibrary::GetSupportedFullscreenResolutions(Out);
		Out.RemoveAll([](const FIntPoint& P) { return P.Y < 720; });
		Out.AddUnique(Current);
		Out.Sort([](const FIntPoint& A, const FIntPoint& B) { return A.X != B.X ? A.X < B.X : A.Y < B.Y; });
		return Out;
	}
}

FString UA9MenuSubsystem::GetResolutionLabel() const
{
	const UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	const FIntPoint R = PendingRes.X > 0 ? PendingRes : EffectiveResolution(GS);
	return FString::Printf(TEXT("%d x %d%s"), R.X, R.Y, PendingRes.X > 0 ? TEXT(" *") : TEXT(""));
}

FString UA9MenuSubsystem::GetWindowModeLabel() const
{
	static const TCHAR* Names[3] = { TEXT("Full Screen"), TEXT("Borderless"), TEXT("Window") };
	const int32 I = PendingWindow >= 0 ? PendingWindow : CurrentWindowIndex(GEngine ? GEngine->GetGameUserSettings() : nullptr);
	return FString::Printf(TEXT("%s%s"), Names[I], PendingWindow >= 0 ? TEXT(" *") : TEXT(""));
}

void UA9MenuSubsystem::CycleResolution(int32 Direction)
{
	const UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!GS) { return; }
	const FIntPoint Now = EffectiveResolution(GS);
	const TArray<FIntPoint> Modes = DisplayModes(Now);
	const int32 I = Modes.IndexOfByKey(PendingRes.X > 0 ? PendingRes : Now);
	const FIntPoint Next = Modes[(FMath::Max(I, 0) + (Direction >= 0 ? 1 : -1) + Modes.Num()) % Modes.Num()];
	PendingRes = Next == Now ? FIntPoint::ZeroValue : Next;
}

void UA9MenuSubsystem::CycleWindowMode(int32 Direction)
{
	const int32 Now = CurrentWindowIndex(GEngine ? GEngine->GetGameUserSettings() : nullptr);
	const int32 Next = ((PendingWindow >= 0 ? PendingWindow : Now) + (Direction >= 0 ? 1 : -1) + 3) % 3;
	PendingWindow = Next == Now ? -1 : Next;
}

bool UA9MenuSubsystem::ApplyDisplay()
{
	UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!GS || (PendingRes.X <= 0 && PendingWindow < 0)) { return false; }
	if (PendingRes.X > 0) { GS->SetScreenResolution(PendingRes); }
	if (PendingWindow >= 0) { GS->SetFullscreenMode(WindowModes[PendingWindow]); }
	else if (PendingRes.X > 0 && GS->GetFullscreenMode() == EWindowMode::WindowedFullscreen) { GS->SetFullscreenMode(EWindowMode::Fullscreen); }
	PendingRes = FIntPoint::ZeroValue;
	PendingWindow = -1;
	if (!GIsEditor)
	{
		GS->ApplyResolutionSettings(false);
		GS->SaveSettings();
	}
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Görüntü: %s, %s"), *GetResolutionLabel(), *GetWindowModeLabel());
	return true;
}

void UA9MenuSubsystem::DiscardDisplay()
{
	PendingRes = FIntPoint::ZeroValue;
	PendingWindow = -1;
}

bool UA9MenuSubsystem::IsAssistOn() const
{
	const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Kolay"));
	return !V || V->GetInt() != 0;
}

namespace
{
	const TCHAR* A9SettingsSection = TEXT("Aether9.Settings");

	int32 ReadCVar(const TCHAR* Name, int32 Fallback)
	{
		const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name);
		return V ? V->GetInt() : Fallback;
	}

	void ToggleCVar(const TCHAR* Name)
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			V->Set(V->GetInt() != 0 ? 0 : 1, ECVF_SetByConsole);
		}
	}
}

FString UA9MenuSubsystem::GetAssistLabel() const { return Aether9CVars::IsSimpleMode() ? TEXT("Easy Drive") : ReadCVar(TEXT("a9.Kolay"), 1) != 0 ? TEXT("Guided") : (Aether9CVars::GetRealism() < 2 ? TEXT("Standard") : TEXT("Advanced")); }
int32 UA9MenuSubsystem::GetRealism() const { return Aether9CVars::GetRealism(); }
int32 UA9MenuSubsystem::GetFlightLevel() const { return Aether9CVars::IsSimpleMode() ? 0 : 1 + GetRealism(); }
void UA9MenuSubsystem::CycleRealism(int32 Direction)
{
	// 0 Easy Drive, 1 Guided, 2 Standard, 3 Advanced
	const int32 Next = (GetFlightLevel() + (Direction >= 0 ? 1 : -1) + 4) % 4;
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Kolay"))) { V->Set(Next == 0 ? 2 : (Next == 1 ? 1 : 0), ECVF_SetByConsole); }
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.RastgeleAriza"))) { V->Set(Next == 3 ? 1 : 0, ECVF_SetByConsole); }
	SaveGameplaySettings();
}

FString UA9MenuSubsystem::GetGuideLabel() const
{
	static const TCHAR* Names[3] = { TEXT("Off"), TEXT("Minimal"), TEXT("Full") };
	return Names[FMath::Clamp(ReadCVar(TEXT("a9.Rehber"), 1), 0, 2)];
}

void UA9MenuSubsystem::CycleGuide(int32 Direction)
{
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Rehber")))
	{
		V->Set((FMath::Clamp(V->GetInt(), 0, 2) + (Direction >= 0 ? 1 : -1) + 3) % 3, ECVF_SetByConsole);
	}
	SaveGameplaySettings();
}

namespace
{
	struct FA9CameraSetting { const TCHAR* CVar; const TCHAR* Key; int32 Count; const TCHAR* Names[4]; };
	const FA9CameraSetting CameraSettings[7] = {
		{ TEXT("a9.KameraTus"), TEXT("CameraKey"), 4, { TEXT("V"), TEXT("T"), TEXT("G"), TEXT("X") } },
		{ TEXT("a9.KameraPad"), TEXT("CameraPad"), 2, { TEXT("D-Pad Up"), TEXT("D-Pad Down") } },
		{ TEXT("a9.KameraHizi"), TEXT("CameraSpeed"), 0, {} },
		{ TEXT("a9.KameraMesafe"), TEXT("CameraDistance"), 3, { TEXT("Near"), TEXT("Normal"), TEXT("Far") } },
		{ TEXT("a9.KameraGecis"), TEXT("CameraBlend"), 2, { TEXT("Cut"), TEXT("Smooth") } },
		{ TEXT("a9.Nisangah"), TEXT("WindowSight"), 3, { TEXT("Off"), TEXT("By Flight Model"), TEXT("Full") } },
		{ TEXT("a9.HareketBulanik"), TEXT("MotionBlur"), 3, { TEXT("Off"), TEXT("Low"), TEXT("High") } } };
}

FString UA9MenuSubsystem::GetCameraLabel(int32 Which) const
{
	const FA9CameraSetting& S = CameraSettings[FMath::Clamp(Which, 0, 6)];
	const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.CVar);
	if (!V) { return TEXT("-"); }
	return S.Count == 0 ? FString::Printf(TEXT("%d%%"), FMath::RoundToInt(V->GetFloat() * 100.f)) : FString(S.Names[FMath::Clamp(V->GetInt(), 0, S.Count - 1)]);
}

void UA9MenuSubsystem::CycleCamera(int32 Which, int32 Direction)
{
	const FA9CameraSetting& S = CameraSettings[FMath::Clamp(Which, 0, 6)];
	const int32 Step = Direction >= 0 ? 1 : -1;
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.CVar))
	{
		if (S.Count == 0) { V->Set(FMath::Clamp(FMath::RoundToInt(V->GetFloat() * 4.f) + Step, 1, 10) / 4.f, ECVF_SetByConsole); }
		else { V->Set((FMath::Clamp(V->GetInt(), 0, S.Count - 1) + Step + S.Count) % S.Count, ECVF_SetByConsole); }
	}
	SaveGameplaySettings();
}

FString UA9MenuSubsystem::GetHelmetLabel(int32 Which) const
{
	if (Which == 0) { return UA9HelmetSubsystem::IsHelmetOn() ? TEXT("On") : TEXT("Off"); }
	if (Which == 3) { return ReadCVar(TEXT("a9.Sinematik"), 1) != 0 ? TEXT("On") : TEXT("Off"); }
	if (Which == 1)
	{
		static const TCHAR* Names[3] = { TEXT("Off"), TEXT("Low"), TEXT("High") };
		return Names[FMath::Clamp(ReadCVar(TEXT("a9.KaskYansima"), 1), 0, 2)];
	}
	const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.KaskEtki"));
	return FString::Printf(TEXT("%d%%"), FMath::RoundToInt((V ? V->GetFloat() : 0.75f) * 100.f));
}

void UA9MenuSubsystem::CycleHelmet(int32 Which, int32 Direction)
{
	const int32 Step = Direction >= 0 ? 1 : -1;
	if (Which == 0) { UA9HelmetSubsystem::SetHelmetOn(!UA9HelmetSubsystem::IsHelmetOn()); }
	else if (Which == 3) { ToggleCVar(TEXT("a9.Sinematik")); }
	else if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Which == 1 ? TEXT("a9.KaskYansima") : TEXT("a9.KaskEtki")))
	{
		if (Which == 1) { V->Set((FMath::Clamp(V->GetInt(), 0, 2) + Step + 3) % 3, ECVF_SetByConsole); }
		else { V->Set(((FMath::RoundToInt(V->GetFloat() * 4.f) + Step + 5) % 5) * 0.25f, ECVF_SetByConsole); }
	}
	SaveGameplaySettings();
}
FString UA9MenuSubsystem::GetCaptionsLabel() const { return ReadCVar(TEXT("a9.Altyazi"), 0) != 0 ? TEXT("On") : TEXT("Off"); }
FString UA9MenuSubsystem::GetInvertPitchLabel() const { return ReadCVar(TEXT("a9.EgimTers"), 0) != 0 ? TEXT("On") : TEXT("Off"); }
FString UA9MenuSubsystem::GetLookSpeedLabel() const
{
	const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.BakisHizi"));
	return FString::Printf(TEXT("%d%%"), FMath::RoundToInt((V ? V->GetFloat() : 1.f) * 100.f));
}
void UA9MenuSubsystem::ToggleCaptions() { ToggleCVar(TEXT("a9.Altyazi")); SaveGameplaySettings(); }
void UA9MenuSubsystem::ToggleInvertPitch() { ToggleCVar(TEXT("a9.EgimTers")); SaveGameplaySettings(); }
void UA9MenuSubsystem::CycleLookSpeed(int32 Direction)
{
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.BakisHizi")))
	{
		const int32 Step = FMath::Clamp(FMath::RoundToInt(V->GetFloat() * 4.f) + (Direction >= 0 ? 1 : -1), 2, 10);   // %50 - %250, %25 adım
		V->Set(Step / 4.f, ECVF_SetByConsole);
	}
	SaveGameplaySettings();
}

void UA9MenuSubsystem::LoadGameplaySettings()
{
	if (GIsEditor || !GConfig) { return; }
	int32 Value = 0;
	if (GConfig->GetInt(A9SettingsSection, TEXT("Assist"), Value, GGameUserSettingsIni))
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Kolay"))) { 
			// Easy Drive'dan önceki kayıtta 1 "en kolay" demekti: bir kez yeni en kolaya taşınır.
			int32 Known = 0;
			GConfig->GetInt(A9SettingsSection, TEXT("EasyDrive"), Known, GGameUserSettingsIni);
			V->Set(Known == 0 && Value == 1 ? 2 : FMath::Clamp(Value, 0, 2), ECVF_SetByGameSetting);
		}
	}
	if (GConfig->GetInt(A9SettingsSection, TEXT("Guide"), Value, GGameUserSettingsIni))
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Rehber"))) { V->Set(FMath::Clamp(Value, 0, 2), ECVF_SetByGameSetting); }
	}
	auto LoadInt = [](const TCHAR* Key, const TCHAR* CVar, float Scale)
	{
		int32 I = 0;
		IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(CVar);
		if (V && GConfig->GetInt(A9SettingsSection, Key, I, GGameUserSettingsIni)) { V->Set(I * Scale, ECVF_SetByGameSetting); }
	};
	LoadInt(TEXT("CaptionsShown"), TEXT("a9.Altyazi"), 1.f);      // yeni anahtar: eski kayıtta "kapalı" varsayılandı, seçim değildi (sahip, 28 Aralık 2026: her sahnede altyazı)
	LoadInt(TEXT("InvertPitch"), TEXT("a9.EgimTers"), 1.f);
	LoadInt(TEXT("LookSpeed"), TEXT("a9.BakisHizi"), 0.01f);
	LoadInt(TEXT("RandomFailures"), TEXT("a9.RastgeleAriza"), 1.f);
	LoadInt(TEXT("Helmet"), TEXT("a9.Kask"), 1.f);
	for (const FA9CameraSetting& S : CameraSettings) { LoadInt(S.Key, S.CVar, S.Count == 0 ? 0.01f : 1.f); }
	LoadInt(TEXT("Cinematics"), TEXT("a9.Sinematik"), 1.f);
	LoadInt(TEXT("VisorReflections"), TEXT("a9.KaskYansima"), 1.f);
	LoadInt(TEXT("HelmetEffects"), TEXT("a9.KaskEtki"), 0.01f);
	GConfig->GetInt(A9SettingsSection, TEXT("VSync"), VSync, GGameUserSettingsIni);
	for (int32 i = 0; i < 5; ++i) { if (GConfig->GetInt(A9SettingsSection, DetailKeys[i], Value, GGameUserSettingsIni)) { Detail[i] = FMath::Clamp(Value, -1, 3); } }
	if (GConfig->GetInt(A9SettingsSection, TEXT("Quality"), Value, GGameUserSettingsIni)) { QualityStep = FMath::Clamp(Value, 0, 3); }
	else if (!GIsEditor) { QualityStep = A9Upscale::SuggestStep(); }   // ilk açılış: karta göre başlar, oyuncu değiştirebilir
	if (GConfig->GetInt(A9SettingsSection, TEXT("Upscaler"), Value, GGameUserSettingsIni)) { A9Upscale::SetWanted(static_cast<A9Upscale::EMode>(FMath::Clamp(Value, 0, 2))); }
	if (!FParse::Param(FCommandLine::Get(), TEXT("A9HamAyar"))) { ApplyQuality(); }
	if (GConfig->GetInt(A9SettingsSection, TEXT("Volume"), Value, GGameUserSettingsIni))
	{
		VolumeStep = FMath::Clamp(Value, 0, 10);
		ApplyVolume();
	}
}

void UA9MenuSubsystem::SaveGameplaySettings() const
{
	if (GIsEditor || !GConfig) { return; }
	if (A9Save::IsTest()) { return; }      // denemeler oyuncunun ayarlarını değiştirmez
	GConfig->SetInt(A9SettingsSection, TEXT("Assist"), ReadCVar(TEXT("a9.Kolay"), 1), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("EasyDrive"), 1, GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("Guide"), ReadCVar(TEXT("a9.Rehber"), 1), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("Volume"), VolumeStep, GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("Quality"), QualityStep, GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("Upscaler"), static_cast<int32>(A9Upscale::Wanted()), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("RandomFailures"), ReadCVar(TEXT("a9.RastgeleAriza"), 1), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("Cinematics"), ReadCVar(TEXT("a9.Sinematik"), 1), GGameUserSettingsIni);
	for (const FA9CameraSetting& S : CameraSettings) { if (const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.CVar)) { GConfig->SetInt(A9SettingsSection, S.Key, S.Count == 0 ? FMath::RoundToInt(V->GetFloat() * 100.f) : V->GetInt(), GGameUserSettingsIni); } }
	GConfig->SetInt(A9SettingsSection, TEXT("Helmet"), ReadCVar(TEXT("a9.Kask"), 1), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("VisorReflections"), ReadCVar(TEXT("a9.KaskYansima"), 1), GGameUserSettingsIni);
	if (const IConsoleVariable* Fx = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.KaskEtki"))) { GConfig->SetInt(A9SettingsSection, TEXT("HelmetEffects"), FMath::RoundToInt(Fx->GetFloat() * 100.f), GGameUserSettingsIni); }
	GConfig->SetInt(A9SettingsSection, TEXT("VSync"), VSync, GGameUserSettingsIni);
	for (int32 i = 0; i < 5; ++i) { GConfig->SetInt(A9SettingsSection, DetailKeys[i], Detail[i], GGameUserSettingsIni); }
	GConfig->SetInt(A9SettingsSection, TEXT("CaptionsShown"), ReadCVar(TEXT("a9.Altyazi"), 0), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("InvertPitch"), ReadCVar(TEXT("a9.EgimTers"), 0), GGameUserSettingsIni);
	if (const IConsoleVariable* Look = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.BakisHizi")))
	{
		GConfig->SetInt(A9SettingsSection, TEXT("LookSpeed"), FMath::RoundToInt(Look->GetFloat() * 100.f), GGameUserSettingsIni);
	}
	GConfig->Flush(false, GGameUserSettingsIni);
}

// ---------------------------------------------------------------------------
// Sahne: Dünya, kupa, pano, sıcak ışık
// ---------------------------------------------------------------------------

AStaticMeshActor* UA9MenuSubsystem::SpawnMeshActor(UStaticMesh* Mesh, UMaterialInterface* Mat, bool bShadow)
{
	UWorld* World = GetWorld();
	if (!World || !Mesh)
	{
		return nullptr;
	}
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AStaticMeshActor* A = World->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform::Identity, P);
	if (!A)
	{
		return nullptr;
	}
	A->SetMobility(EComponentMobility::Movable);
	UStaticMeshComponent* C = A->GetStaticMeshComponent();
	C->SetStaticMesh(Mesh);
	if (Mat) { C->SetMaterial(0, Mat); }
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(bShadow);
	return A;
}

void UA9MenuSubsystem::SpawnScene()
{
	UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));

	UA9EarthSubsystem* RealEarth = GetWorld() ? GetWorld()->GetSubsystem<UA9EarthSubsystem>() : nullptr;
	if (!Earth && !(RealEarth && RealEarth->IsReady()))
	{
		Earth = SpawnMeshActor(Sphere, LoadMenuAsset<UMaterialInterface>(TEXT("MI_A9_Menu_Dunya")), false);
	}
	if (!Mug)
	{
		Mug = SpawnMeshActor(LoadMenuAsset<UStaticMesh>(TEXT("SM_A9_Kupa")), LoadMenuAsset<UMaterialInterface>(TEXT("MI_A9_Menu_Kupa")), true);
	}
	if (!Board)
	{
		Board = SpawnMeshActor(Cube, LoadMenuAsset<UMaterialInterface>(TEXT("MI_A9_Menu_Pano")), true);
		Paper = SpawnMeshActor(Plane, LoadMenuAsset<UMaterialInterface>(TEXT("MI_A9_Menu_Kagit")), false);
		Clip = SpawnMeshActor(Cube, LoadMenuAsset<UMaterialInterface>(TEXT("MI_A9_Menu_Metal")), true);
	}
	if (!WarmLight && GetWorld())
	{
		FActorSpawnParameters P;
		P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		WarmLight = GetWorld()->SpawnActor<APointLight>(APointLight::StaticClass(), FTransform::Identity, P);
		if (WarmLight)
		{
			WarmLight->SetMobility(EComponentMobility::Movable);
			UPointLightComponent* L = WarmLight->PointLightComponent;
			L->SetIntensityUnits(ELightUnits::Candelas);
			L->SetLightColor(FLinearColor(1.f, 0.66f, 0.38f));
			L->SetAttenuationRadius(160.f);
			L->SetSourceRadius(6.f);
			L->SetCastShadows(false);
		}
	}
}

void UA9MenuSubsystem::DestroyProps()
{
	// Dünya kalır (oyun sırasında da gökyüzünde); ön plan objeleri ve menü ışığı yalnızca menüye ait.
	for (AActor* A : { static_cast<AActor*>(Mug.Get()), static_cast<AActor*>(Board.Get()), static_cast<AActor*>(Paper.Get()),
	                   static_cast<AActor*>(Clip.Get()), static_cast<AActor*>(WarmLight.Get()) })
	{
		if (A) { A->Destroy(); }
	}
	Mug = nullptr;
	Board = nullptr;
	Paper = nullptr;
	Clip = nullptr;
	WarmLight = nullptr;
}

void UA9MenuSubsystem::UpdateScene()
{
	if (!Craft.IsValid())
	{
		return;
	}
	const FTransform CraftT = Craft->GetActorTransform();
	const FQuat CraftQ = CraftT.GetRotation();
	const TArray<float> Look = ParseFloats(CVarLook.GetValueOnGameThread(), 3);
	// Göz ve bakış: oyuncu kamerasının gerçek konumu/yönü (koltuk ekseni araçla aynı olmayabilir).
	FVector Eye = CraftT.TransformPosition(EyeLocal);
	FQuat CamQ = CraftQ * FRotator(Look[1], Look[0], 0.f).Quaternion();
	if (APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr)
	{
		if (PC->PlayerCameraManager)
		{
			Eye = PC->PlayerCameraManager->GetCameraLocation();
			CamQ = PC->PlayerCameraManager->GetCameraRotation().Quaternion();
		}
	}
	auto CamPoint = [&](float F, float R, float U) { return Eye + CamQ.RotateVector(FVector(F, R, U)); };

	if (UA9EarthSubsystem* RealEarth = GetWorld() ? GetWorld()->GetSubsystem<UA9EarthSubsystem>() : nullptr; RealEarth && !Earth)
	{
		const TArray<float> E = ParseFloats(CVarEarth.GetValueOnGameThread(), 4);
		RealEarth->SetMenuFraming(CamQ.RotateVector(FRotator(E[1], E[0], 0.f).Vector()), FMath::Max(E[2], 0.5f));
	}
	if (Earth)
	{
		const TArray<float> E = ParseFloats(CVarEarth.GetValueOnGameThread(), 4);
		const float DistCm = FMath::Max(E[3], 100.f) * 100.f;
		const FVector Dir = CamQ.RotateVector(FRotator(E[1], E[0], 0.f).Vector());
		const float DiameterCm = 2.f * DistCm * FMath::Tan(FMath::DegreesToRadians(FMath::Max(E[2], 0.5f) * 0.5f));
		Earth->SetActorLocationAndRotation(Eye + Dir * DistCm, (CraftQ * FRotator(0.f, 160.f, 23.f).Quaternion()));
		Earth->SetActorScale3D(FVector(DiameterCm / 100.f));
	}
	if (Mug)
	{
		// Kupa OBJ'den yan yatık geldi (yükseklik -Y): roll düzeltmesi ile dikilir.
		const TArray<float> M = ParseFloats(CVarMug.GetValueOnGameThread(), 5);
		Mug->SetActorLocationAndRotation(CamPoint(M[0], M[1], M[2]),
			CraftQ * FRotator(0.f, M[3], 0.f).Quaternion() * FRotator(0.f, 0.f, M[4]).Quaternion());
	}
	if (Board && Paper && Clip)
	{
		const TArray<float> B = ParseFloats(CVarBoard.GetValueOnGameThread(), 5);
		// Pano masaya yatık; uzun kenarı bakış yönünde (yerel X 32 cm, Y 23 cm, kalınlık 0.5 cm)
		const FQuat BoardQ = CraftQ * FRotator(0.f, Look[0] + B[3], 0.f).Quaternion();
		const FTransform BoardT(BoardQ, CamPoint(B[0], B[1], B[2]));
		Board->SetActorTransform(FTransform(BoardQ, BoardT.GetLocation(), FVector(0.32f, 0.23f, 0.005f)));
		const bool bSwap = FMath::Abs(FMath::Fmod(FMath::Abs(B[4]), 180.f) - 90.f) < 1.f;
		Paper->SetActorTransform(FTransform(BoardQ * FRotator(0.f, B[4], 0.f).Quaternion(), BoardT.TransformPosition(FVector(-1.f, 0.f, 0.32f)),
			bSwap ? FVector(0.21f, 0.29f, 1.f) : FVector(0.29f, 0.21f, 1.f)));
		Clip->SetActorTransform(FTransform(BoardQ, BoardT.TransformPosition(FVector(14.2f, 0.f, 0.85f)), FVector(0.03f, 0.10f, 0.012f)));
	}
	if (WarmLight)
	{
		WarmLight->SetActorLocation(CamPoint(48.f, 30.f, -14.f));
		WarmLight->PointLightComponent->SetIntensity(CVarLight.GetValueOnGameThread());
	}
}

// ---------------------------------------------------------------------------
// Tick
// ---------------------------------------------------------------------------

int32 UA9MenuSubsystem::PlayerWorld()
{
	if (const int32 Told = CVarWorld.GetValueOnGameThread(); Told >= 0) { return FMath::Min(Told, 2); }
	if (const float Kept = A9FlightLog::GetStat(TEXT("World")); Kept >= 1.f) { return FMath::Clamp(FMath::RoundToInt32(Kept) - 1, 0, 2); }
	FA9ExpeditionRecord Saved; if (!A9ExpeditionSave::Read(Saved)) { return 0; }      // oyun evde başlar
	return Saved.Phase >= EA9ExPhase::OrbitInsertion && Saved.Phase <= EA9ExPhase::Docking ? 1 : 0;
}

void UA9MenuSubsystem::NoteWorld() const
{
	const UWorld* World = GetWorld(); if (!World || !bSessionActive) { return; }
	int32 Here = 1;      // ana haritanın kokpiti ve Ay üssü
	if (AA9FloridaMode::Is(World)) { Here = 0; }
	else if (TActorIterator<AA9MarsGround> It(World); It) { Here = 2; }
	else if (const AA9ExpeditionController* E = AA9ExpeditionController::Find(World)) { const EA9ExPhase P = E->GetPhase(); Here = P >= EA9ExPhase::OrbitInsertion && P <= EA9ExPhase::Docking ? 1 : 0; }
	else if (AA9EarthReturnController::Find(World)) { Here = 0; }
	const float Kept = FMath::Max(0.f, A9FlightLog::GetStat(TEXT("World")));
	if (FMath::RoundToInt32(Kept) != Here + 1) { A9FlightLog::AddStat(TEXT("World"), static_cast<float>(Here + 1) - Kept); UE_LOG(LogA9Menu, Display, TEXT("[A9] ANA EKRAN dünyası: %d"), Here); }
}

void UA9MenuSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || !World->HasBegunPlay())
	{
		return;
	}
	if (bPendingShow)
	{
		PendingTime += DeltaTime;
		APlayerController* PC = World->GetFirstPlayerController();
		const UA9Crossing* Waits = UA9Crossing::Get(World);
		const bool bCame = Waits && Waits->HasThen();
		if (bCame && PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->SetManualCameraFade(1.f, FLinearColor::Black, true); }      // geçişte kokpit bir an görünmesin
		if (PendingTime > 0.5f && PC && PC->GetPawn())
		{
			bPendingShow = false;
			if (UA9Crossing* Crossing = UA9Crossing::Get(World); Crossing && Crossing->HasThen()) { Crossing->RunThen(*this); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.4f, FLinearColor::Black, true); return; }
			UA9PrologueDirector* Prologue = World->GetSubsystem<UA9PrologueDirector>();
			if (Prologue && UA9PrologueDirector::ShouldAutoPlay() && Prologue->Start(false)) { return; }   // bitince menüyü kendisi açar
			ShowMenu(false);
		}
		return;
	}
	if (const UA9FilmSubsystem* Films = World->GetSubsystem<UA9FilmSubsystem>(); Films && Films->IsPlaying()) { return; }   // odak filmde
	if (const UA9PhotoSubsystem* Photo = World->GetSubsystem<UA9PhotoSubsystem>(); Photo && Photo->IsActive()) { return; }   // Esc fotoğraf modunu kapatır
	if (IsMenuOpen())
	{
		KeepFocus();
		CapMenuFrameRate(true);
		TickMenuAudio(FMath::Min(FApp::GetDeltaTime(), 0.1));
		if (!bPausedMenu)
		{
			ApplyLook();     // a9.MenuBakis çalışırken de ayarlanabilsin
			UpdateScene();
		}
		return;
	}
	if (static_cast<int32>(World->GetTimeSeconds() * 0.25) != static_cast<int32>((World->GetTimeSeconds() - DeltaTime) * 0.25)) { NoteWorld(); }      // 4 saniyede bir
	if (bSessionActive)
	{
		APlayerController* PC = World->GetFirstPlayerController();
		if (PC && (PC->WasInputKeyJustPressed(EKeys::Escape) || (PC->WasInputKeyJustPressed(EKeys::M) && !AA9FloridaMode::Is(World) && !A9Ops::bKeyboardBusy && !(AA9ExpeditionController::Find(World) && AA9ExpeditionController::Find(World)->IsWalking()))
			|| PC->WasInputKeyJustPressed(EKeys::Gamepad_Special_Right)))
		{
			// Önce arayüzsüz bir kare: kariyer ekranındaki küçük resim. Menü iki kare sonra açılır.
			if (UA9SaveSubsystem* Save = UA9SaveSubsystem::Get(World)) { Save->TakePicture(); PauseIn = 2; }
			else { ShowMenu(true); }
		}
		else if (PauseIn > 0 && --PauseIn == 0) { ShowMenu(true); }
	}
}
