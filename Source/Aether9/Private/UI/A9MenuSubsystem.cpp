// A9MenuSubsystem.cpp

#include "UI/A9MenuSubsystem.h"

#include "AudioDevice.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Scalability.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MainMenuWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Menu, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarMenu(TEXT("a9.Menu"), 1,
		TEXT("Ana menü: 0 = gösterme, 1 = A9_Demo_Kokpit haritasında göster, 2 = her haritada göster."));
	// Pilot başının menü kadrajı (koltuğa göre): yaw pitch fov
	TAutoConsoleVariable<FString> CVarLook(TEXT("a9.MenuBakis"), TEXT("-16 0 62"), TEXT("Menü kadrajı: yaw pitch fov"));
	// Dünya: kadraj eksenine göre yaw pitch, görünür çap (derece), mesafe (m)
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
	SndConfirm = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_DSKYTus.SW_A9_DSKYTus"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	LoadGameplaySettings();
	bPendingShow = ShouldShowForWorld(InWorld);
	PendingTime = 0.f;
}

void UA9MenuSubsystem::Deinitialize()
{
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
	return bSessionActive || UGameplayStatics::DoesSaveGameExist(TEXT("Aether9_Legacy"), 0);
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
	// İlk açılış + kalıcı kayıt: görev döngüsü kaydedilmiş tarihin üstüne devam eder.
	HideMenu();
	if (UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>())
	{
		Story->SetEnabled(true);
		Story->RestartLoop();
	}
	bSessionActive = true;
}

void UA9MenuSubsystem::ActionNewGame()
{
	++ActionCounts[1];
	HideMenu();
	if (UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>())
	{
		Story->SetEnabled(true);
		Story->RestartLoop();
	}
	bSessionActive = true;
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Yeni oyun: hikâye döngüsü başladı"));
}

void UA9MenuSubsystem::ActionQuit()
{
	++ActionCounts[2];
	UWorld* World = GetWorld();
	UE_LOG(LogA9Menu, Display, TEXT("[A9] Çıkış"));
	UKismetSystemLibrary::QuitGame(World, World ? World->GetFirstPlayerController() : nullptr, EQuitPreference::Quit, false);
}

void UA9MenuSubsystem::NotifyUISound(bool bConfirm)
{
	if (USoundBase* S = bConfirm ? SndConfirm.Get() : SndMove.Get())
	{
		UGameplayStatics::PlaySound2D(this, S, bConfirm ? 0.55f : 0.28f, bConfirm ? 1.f : 1.45f);
	}
}

// ---------------------------------------------------------------------------
// Ayarlar
// ---------------------------------------------------------------------------

FString UA9MenuSubsystem::GetQualityLabel() const
{
	UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	switch (GS ? GS->GetOverallScalabilityLevel() : -1)
	{
	case 0: return TEXT("LOW");
	case 1: return TEXT("MEDIUM");
	case 2: return TEXT("HIGH");
	case 3: return TEXT("EPIC");
	default: return TEXT("CUSTOM");
	}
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
	// RX 560X: en fazla HIGH (EPIC bütçeyi aşar).
	const int32 Cur = GS->GetOverallScalabilityLevel() < 0 ? 1 : FMath::Min(GS->GetOverallScalabilityLevel(), 2);
	const int32 Next = (Cur + (Direction >= 0 ? 1 : -1) + 3) % 3;
	GS->SetOverallScalabilityLevel(Next);
	// Gölge hiçbir düzeyde kapanmaz: kapanırsa güneş gövdeden sızar ve kokpit bembeyaz olur.
	GS->SetShadowQuality(1);
	GS->ApplyNonResolutionSettings();
	if (!GIsEditor) { GS->SaveSettings(); }
}

FString UA9MenuSubsystem::GetFrameLimitLabel() const
{
	UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	const float L = GS ? GS->GetFrameRateLimit() : 0.f;
	return L <= 0.f ? FString(TEXT("OFF")) : FString::Printf(TEXT("%d FPS"), FMath::RoundToInt(L));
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

void UA9MenuSubsystem::CycleVolume(int32 Direction)
{
	VolumeStep = (VolumeStep + (Direction >= 0 ? 1 : -1) + 11) % 11;
	if (UWorld* World = GetWorld())
	{
		FAudioDeviceHandle Device = World->GetAudioDevice();
		if (Device)
		{
			Device->SetTransientPrimaryVolume(VolumeStep / 10.f);
		}
	}
	SaveGameplaySettings();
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

FString UA9MenuSubsystem::GetAssistLabel() const { return ReadCVar(TEXT("a9.Kolay"), 1) != 0 ? TEXT("ASSISTED") : TEXT("FULL SIMULATION"); }
FString UA9MenuSubsystem::GetGuideLabel() const { return ReadCVar(TEXT("a9.Rehber"), 1) != 0 ? TEXT("ON") : TEXT("OFF"); }
void UA9MenuSubsystem::ToggleAssist() { ToggleCVar(TEXT("a9.Kolay")); SaveGameplaySettings(); }
void UA9MenuSubsystem::ToggleGuide() { ToggleCVar(TEXT("a9.Rehber")); SaveGameplaySettings(); }

void UA9MenuSubsystem::LoadGameplaySettings()
{
	if (GIsEditor || !GConfig) { return; }
	int32 Value = 0;
	if (GConfig->GetInt(A9SettingsSection, TEXT("Assist"), Value, GGameUserSettingsIni))
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Kolay"))) { V->Set(Value != 0 ? 1 : 0, ECVF_SetByGameSetting); }
	}
	if (GConfig->GetInt(A9SettingsSection, TEXT("Guide"), Value, GGameUserSettingsIni))
	{
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Rehber"))) { V->Set(Value != 0 ? 1 : 0, ECVF_SetByGameSetting); }
	}
	if (GConfig->GetInt(A9SettingsSection, TEXT("Volume"), Value, GGameUserSettingsIni))
	{
		VolumeStep = FMath::Clamp(Value, 0, 10);
		if (UWorld* World = GetWorld())
		{
			FAudioDeviceHandle Device = World->GetAudioDevice();
			if (Device) { Device->SetTransientPrimaryVolume(VolumeStep / 10.f); }
		}
	}
}

void UA9MenuSubsystem::SaveGameplaySettings() const
{
	if (GIsEditor || !GConfig) { return; }
	GConfig->SetInt(A9SettingsSection, TEXT("Assist"), ReadCVar(TEXT("a9.Kolay"), 1), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("Guide"), ReadCVar(TEXT("a9.Rehber"), 1), GGameUserSettingsIni);
	GConfig->SetInt(A9SettingsSection, TEXT("Volume"), VolumeStep, GGameUserSettingsIni);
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

	if (!Earth)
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
		if (PendingTime > 0.5f && PC && PC->GetPawn())
		{
			bPendingShow = false;
			ShowMenu(false);
		}
		return;
	}
	if (IsMenuOpen())
	{
		if (!bPausedMenu)
		{
			ApplyLook();     // a9.MenuBakis çalışırken de ayarlanabilsin
			UpdateScene();
		}
		return;
	}
	if (bSessionActive)
	{
		APlayerController* PC = World->GetFirstPlayerController();
		if (PC && (PC->WasInputKeyJustPressed(EKeys::Escape) || PC->WasInputKeyJustPressed(EKeys::M)
			|| PC->WasInputKeyJustPressed(EKeys::Gamepad_Special_Right)))
		{
			ShowMenu(true);
		}
	}
}
