// A9EarthReturnController.cpp

#include "EarthReturn/A9EarthReturnController.h"

#include "Media/A9MediaSet.h"

#include "Misc/PackageName.h"
#include "Camera/CameraComponent.h"
#include "Camera/HullCameraDirectorComponent.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "EarthReturn/A9EarthReturnComponents.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "Player/A9HelmetSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Sound/SoundWave.h"
#include "Spacecraft/A9LandingGear.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Subtitle.h"
#include "Expedition/A9ExpeditionController.h"
#include "Language/A9Language.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Return, Log, All);

namespace
{
	/** ELDEN ELE (Documentation/ELDEN_ELE.md): suya inen kapsülden kurtarma helikopterine geçiş. 0: eski, izlenen kurtarma. */
	TAutoConsoleVariable<int32> CVarRelay(TEXT("a9.EldenEle"), 1, TEXT("Kapsül suya inince oyuncu kurtarma helikopterini uçurur: 0 kapalı, 1 açık."));
	const TCHAR* PackRoot = TEXT("/Game/Aether9/EarthReturn/");
	constexpr double StageHeightCm = 5.0e6;
	constexpr double OceanVisibleM = 2600.0;
	constexpr double EarthRadiusM = 6.371e6;
	constexpr double SafeSplash = 11.0;
	constexpr double HardSplash = 15.0;

	struct FShot { float Yaw; float Pitch; float Dist; float Fov; float LookUp; float YawRate; bool bHorizon; };
	// Yaw: bakış yönü (0 = uçuş yönüne). bHorizon: Pitch, Dünya ufkunun yönüne eklenir.
	const FShot Shots[] = {
		/*0 yolculuk*/        { 24.f,   9.f, 17.f, 55.f, -1.5f, 0.5f, true },
		/*1 ayrılma*/         { 74.f,  10.f, 23.f, 52.f, -2.6f, 0.9f, true },
		/*2 döndürme*/        { 118.f,  7.f, 12.f, 50.f, 0.8f, 1.6f, true },
		/*3 geniş Dünya*/     { 158.f, 10.f, 15.f, 60.f, 0.f, 0.8f, true },
		/*4 plazma yandan*/   { 78.f,   3.f, 17.f, 52.f, 0.f, 1.2f, false },
		/*5 kalkan yakın*/    { 148.f,  8.f, 10.f, 48.f, -0.4f, 1.0f, false },
		/*6 arkadan*/         { 30.f,   5.f, 21.f, 55.f, 1.f, 0.8f, false },
		/*7 yavaşlama*/       { 62.f,  -7.f, 15.f, 52.f, 0.5f, 0.6f, false },
		/*8 frenleme geniş*/  { 100.f, -2.f, 56.f, 58.f, 12.5f, 0.9f, false },
		/*9 frenleme alttan*/ { 60.f,  34.f, 20.f, 74.f, 12.f, 1.2f, false },
		/*10 reef*/           { 84.f,  -3.f, 74.f, 60.f, 18.f, 0.8f, false },
		/*11 ana açık*/       { 58.f, -9.f, 78.f, 60.f, 17.f, 1.1f, false },
		/*12 yukarıdan*/      { 20.f, -44.f, 76.f, 62.f, 12.f, 1.4f, false },
		/*13 suya yaklaşma*/  { 40.f,   0.f, 44.f, 52.f, 6.f, 0.f, false },
		/*14 iniş*/           { 34.f,   0.f, 21.f, 52.f, 1.5f, 0.f, false },
		/*15 yaka*/           { 25.f, -11.f, 12.5f, 50.f, 1.2f, 1.4f, false },
		/*16 helikopter*/     { 52.f,  0.f, 19.f, 66.f, 3.f, 0.f, false },
	};
	bool IsWaterShot(int32 S) { return S == 13 || S == 14 || S == 16; }

	const TCHAR* Photos[] = {
		TEXT("Textures/Spacecraft/A9_REENTRY_ServiceModuleSep_01"), TEXT("Textures/Plasma/A9_REENTRY_Plasma_01"),
		TEXT("Textures/Parachutes/A9_REENTRY_MainParachute_Scene_01"), TEXT("Textures/Ocean/A9_REENTRY_OceanLanding_01"),
		TEXT("Textures/Recovery/A9_RECOVERY_NavyShip_01"), TEXT("Textures/Recovery/A9_RECOVERY_CarrierDeck_01"),
		TEXT("Textures/Ocean/A9_REENTRY_OceanLanding_Sunset_01") };

	double HorizonDipDeg(double AltM) { return FMath::RadiansToDegrees(FMath::Acos(EarthRadiusM / (EarthRadiusM + FMath::Max(AltM, 1.0)))); }

	FAutoConsoleCommandWithWorldAndArgs GEarthReturnCmd(TEXT("a9.EarthReturn"),
		TEXT("Dünya'ya dönüş: basla | bitir | kokpit | sinema | birak | <durum adı/no> | ariza sek|g|yan|parasut|ana1"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const FString A = Args.Num() ? Args[0] : TEXT("basla");
			AA9EarthReturnController* C = AA9EarthReturnController::Find(World);
			if (A == TEXT("basla"))
			{
				if (UA9MenuSubsystem* M = World->GetSubsystem<UA9MenuSubsystem>()) { M->ActionEarthReturn(); }
				return;
			}
			if (!C) { UE_LOG(LogA9Return, Warning, TEXT("[A9] EarthReturn etkin değil")); return; }
			if (A == TEXT("bitir")) { C->Destroy(); }
			else if (A == TEXT("kokpit")) { C->SetCinematicView(false); }
			else if (A == TEXT("sinema")) { C->SetCinematicView(true); }
			else if (A == TEXT("birak")) { C->Proceed(); }
			else if (A == TEXT("ariza")) { C->InjectFault(Args.IsValidIndex(1) ? Args[1] : FString()); }
			else
			{
				int32 Index = A.IsNumeric() ? FCString::Atoi(*A) : -1;
				for (int32 i = 0; Index < 0 && i <= static_cast<int32>(EA9EarthReturnState::MissionComplete); ++i)
				{
					if (A.Equals(AA9EarthReturnController::StateName(static_cast<EA9EarthReturnState>(i)), ESearchCase::IgnoreCase)) { Index = i; }
				}
				if (Index >= 0 && Index <= static_cast<int32>(EA9EarthReturnState::MissionComplete)) { C->JumpToState(static_cast<EA9EarthReturnState>(Index)); }
				else { UE_LOG(LogA9Return, Warning, TEXT("[A9] EarthReturn: bilinmeyen '%s'"), *A); }
			}
		}));
}

const TCHAR* AA9EarthReturnController::StateName(EA9EarthReturnState S)
{
	static const TCHAR* N[] = { TEXT("ServiceModuleSep"), TEXT("AtmosphericInterface"), TEXT("ReEntry_Plasma"), TEXT("PeakHeating"), TEXT("ReEntry_Deceleration"),
		TEXT("Drogue"), TEXT("Main_Reefed"), TEXT("Main_Full"), TEXT("Ocean_Approach"), TEXT("Splashdown"), TEXT("FlotationCollar"), TEXT("Helicopter_Recovery"), TEXT("MissionComplete"), TEXT("Failed") };
	return N[static_cast<int32>(S)];
}

AA9EarthReturnController::AA9EarthReturnController()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Capsule = CreateDefaultSubobject<USceneComponent>(TEXT("Capsule"));
	Capsule->SetupAttachment(Root);
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("CinematicCamera"));
	Camera->SetupAttachment(Root);
	Camera->SetUsingAbsoluteLocation(true);
	Camera->SetUsingAbsoluteRotation(true);
}

UObject* AA9EarthReturnController::LoadPack(const TCHAR* RelativePath)
{
	const FString Path = FString(PackRoot) + RelativePath;
	UObject* O = LoadObject<UObject>(nullptr, *FString::Printf(TEXT("%s.%s"), *Path, *FPaths::GetBaseFilename(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!O) { UE_LOG(LogA9Return, Error, TEXT("[A9] EKSIK VARLIK: %s"), *Path); }
	return O;
}

AA9EarthReturnController* AA9EarthReturnController::Find(const UWorld* World)
{
	if (!World) { return nullptr; }
	for (TActorIterator<AA9EarthReturnController> It(World); It; ++It) { if (IsValid(*It)) { return *It; } }
	return nullptr;
}

AA9EarthReturnController* AA9EarthReturnController::Launch(UWorld* World)
{
	if (!World) { return nullptr; }
	if (AA9EarthReturnController* Old = Find(World)) { Old->Destroy(); }
	UClass* Class = LoadClass<AA9EarthReturnController>(nullptr, *(FString(PackRoot) + TEXT("Blueprints/BP_EarthReturnController.BP_EarthReturnController_C")), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Class) { UE_LOG(LogA9Return, Error, TEXT("[A9] BP_EarthReturnController yok; C++ sınıfı kullanılıyor")); Class = StaticClass(); }
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	return World->SpawnActor<AA9EarthReturnController>(Class, FTransform::Identity, SP);
}

UStaticMeshComponent* AA9EarthReturnController::AddMesh(const TCHAR* Asset, USceneComponent* Parent, bool bShadow)
{
	UStaticMesh* M = FCString::Strchr(Asset, TEXT('/')) ? LoadObject<UStaticMesh>(nullptr, Asset) : Cast<UStaticMesh>(LoadPack(*FString::Printf(TEXT("Environments/Meshes/%s"), Asset)));
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Parent);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(bShadow);
	C->bReceivesDecals = false;
	C->SetLightingChannels(true, true, false);
	C->RegisterComponent();
	return C;
}

UNiagaraComponent* AA9EarthReturnController::AddFx(const TCHAR* Asset, USceneComponent* Parent)
{
	UNiagaraSystem* S = Cast<UNiagaraSystem>(LoadPack(*FString::Printf(TEXT("Niagara/%s"), Asset)));
	UNiagaraComponent* C = NewObject<UNiagaraComponent>(this);
	C->SetAutoActivate(false);
	C->SetAsset(S);
	C->SetupAttachment(Parent);
	C->RegisterComponent();
	return C;
}

UAudioComponent* AA9EarthReturnController::AddLoop(const TCHAR* Asset)
{
	USoundWave* W = Cast<USoundWave>(LoadPack(*FString::Printf(TEXT("Audio/%s"), Asset)));
	UAudioComponent* C = NewObject<UAudioComponent>(this);
	C->bAllowSpatialization = false;
	C->bAutoDestroy = false;
	if (W) { W->bLooping = true; C->SetSound(W); }
	C->SetupAttachment(Root);
	C->RegisterComponent();
	C->SetVolumeMultiplier(0.001f);
	C->Play();
	return C;
}

void AA9EarthReturnController::PlayOne(const TCHAR* Asset, float Volume)
{
	if (USoundBase* S = Cast<USoundBase>(LoadPack(*FString::Printf(TEXT("Audio/%s"), Asset)))) { UGameplayStatics::PlaySound2D(this, S, Volume); }
}

void AA9EarthReturnController::SetParam(FName Name, float Value) const { if (Params) { UKismetMaterialLibrary::SetScalarParameterValue(const_cast<AA9EarthReturnController*>(this), Params, Name, Value); } }
void AA9EarthReturnController::SetParam(FName Name, const FLinearColor& Value) const { if (Params) { UKismetMaterialLibrary::SetVectorParameterValue(const_cast<AA9EarthReturnController*>(this), Params, Name, Value); } }
bool AA9EarthReturnController::IsAssisted() const { return Aether9CVars::IsEasyMode(); }

void AA9EarthReturnController::Say(const TCHAR* Line, bool bUrgent) const
{
	if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, bUrgent); }
}

void AA9EarthReturnController::Fade(float From, float To, float Seconds) const
{
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(From, To, Seconds, FLinearColor::Black, false, To > 0.f);
	}
}

// ---------------------------------------------------------------------------
// Kurulum ve geri verme
// ---------------------------------------------------------------------------

void AA9EarthReturnController::BeginPlay()
{
	Super::BeginPlay();
	UWorld* World = GetWorld();
	if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetEnabled(false); }
	for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; }
	APlayerController* PC = World->GetFirstPlayerController();
	Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	CraftHome = Craft.IsValid() ? Craft->GetActorTransform() : FTransform::Identity;
	Stage = CraftHome.GetLocation() + FVector(0, 0, StageHeightCm);
	SetActorLocation(Stage);
	WaterZ = Stage.Z - 1.0e6;

	if (!Config) { Config = Cast<UA9EarthReturnConfig>(LoadPack(TEXT("Data/DA_EarthReturn"))); }
	if (!Config) { Config = NewObject<UA9EarthReturnConfig>(this); }
	Params = Cast<UMaterialParameterCollection>(LoadPack(TEXT("Data/MPC_EarthReturn")));

	Body = AddMesh(TEXT("SM_ER_Kapsul"), Capsule);
	const bool bNewSm = FPackageName::DoesPackageExist(TEXT("/Game/Aether9/Vehicles/Meshes/SM_SV_Servis"));      // panelli yeni model; yoksa eskisi
	ServiceModule = AddMesh(bNewSm ? TEXT("/Game/Aether9/Vehicles/Meshes/SM_SV_Servis.SM_SV_Servis") : TEXT("SM_ER_ServisModulu"), Capsule);
	// Kapsülün pencereleri, kapağı, iticileri (yenilenen araçlar). a9.AracEski 1 = eski görünüm.
	if (const IConsoleVariable* Old = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.AracEski")); !Old || Old->GetInt() == 0) { AddMesh(TEXT("/Game/Aether9/Vehicles/Meshes/SM_AV_KapsulEk.SM_AV_KapsulEk"), Body); }
	Dome = AddMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"), Root, false);
	Dome->SetUsingAbsoluteLocation(true); Dome->SetUsingAbsoluteRotation(true); Dome->SetUsingAbsoluteScale(true);
	Dome->SetWorldScale3D(FVector(80000.0));   // 40 km yarıçap
	Dome->SetMaterial(0, Cast<UMaterialInterface>(LoadPack(TEXT("Materials/Master/M_ER_AtmosphereDome"))));
	Dome->SetReceivesDecals(false);
	Ocean = AddMesh(TEXT("SM_ER_Okyanus"), Root, false);
	Ocean->SetUsingAbsoluteLocation(true);
	Ocean->SetVisibility(false);
	Photo = AddMesh(TEXT("/Engine/BasicShapes/Plane.Plane"), Camera, false);
	Photo->SetVisibility(false);

	auto Part = [this](const TCHAR* Name, UClass* Fallback) -> UA9EarthReturnPart*
	{
		UClass* C = LoadClass<UA9EarthReturnPart>(nullptr, *FString::Printf(TEXT("%sBlueprints/%s.%s_C"), PackRoot, Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!C) { UE_LOG(LogA9Return, Error, TEXT("[A9] %s yok; C++ sınıfı kullanılıyor"), Name); }
		UA9EarthReturnPart* P = NewObject<UA9EarthReturnPart>(this, C ? C : Fallback);
		P->RegisterComponent();
		P->Build(this);
		return P;
	};
	HeatShield = Cast<UA9HeatShieldController>(Part(TEXT("BP_HeatShieldController"), UA9HeatShieldController::StaticClass()));
	Parachutes = Cast<UA9ParachuteController>(Part(TEXT("BP_ParachuteController"), UA9ParachuteController::StaticClass()));
	Splashdown = Cast<UA9SplashdownController>(Part(TEXT("BP_SplashdownController"), UA9SplashdownController::StaticClass()));
	Recovery = Cast<UA9RecoveryController>(Part(TEXT("BP_RecoveryController"), UA9RecoveryController::StaticClass()));

	for (int32 i = 0; i < 4; ++i)
	{
		const float Az = i * 90.f + 45.f;
		UNiagaraComponent* Fx = AddFx(TEXT("NS_RCSPlume"), Capsule);
		const FVector Out = FRotator(0, Az, 0).Vector();
		Fx->SetRelativeLocationAndRotation(Out * 178.0 + FVector(0, 0, 45), FRotationMatrix::MakeFromX(Out).ToQuat());
		RcsFx.Add(Fx);
	}
	AirFx = AddFx(TEXT("NS_AtmosphericParticles"), Capsule);
	PlasmaLoop = AddLoop(TEXT("SW_ER_Plazma"));
	WindLoop = AddLoop(TEXT("SW_ER_Ruzgar"));
	SeaLoop = AddLoop(TEXT("SW_ER_Okyanus"));

	// Dış kamera: güneşte parlak gövdeye göre sabit poz.
	FPostProcessSettings& PP = Camera->PostProcessSettings;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = Config->ExteriorExposureEV;
	PP.bOverride_AutoExposureBias = true; PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.22f;
	Camera->PostProcessBlendWeight = 1.f;

	FVector Sun(0.8, 0.56, 0.2);
	double Best = -1.0;
	for (TActorIterator<ADirectionalLight> It(World); It; ++It)
	{
		const ULightComponent* L = It->GetLightComponent();
		if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; Sun = -L->GetForwardVector(); }
	}
	SetParam(TEXT("SunDir"), FLinearColor(Sun.X, Sun.Y, Sun.Z, 1.f));
	SetParam(TEXT("SplashTime"), -1.f);
	SetParam(TEXT("Downwash"), 0.f);
	SetParam(TEXT("Dark"), 0.f);

	HideWorld(true);
	if (Craft.IsValid())
	{
		Craft->SetThrottleLever(0.f);
		if (UHullCameraDirectorComponent* D = Craft->FindComponentByClass<UHullCameraDirectorComponent>()) { D->ReturnToCockpit(); D->SetPlayerControlLocked(true); }
	}
	if (AAstronautPawn* P = Pilot.Get())
	{
		P->OnCycleExternalCameraRequested.AddUniqueDynamic(this, &AA9EarthReturnController::HandleCinematicRequest);
		P->OnCockpitViewRequested.AddUniqueDynamic(this, &AA9EarthReturnController::HandleCockpitRequest);
	}

	const UA9MissionProgram* Program = World->GetSubsystem<UA9MissionProgram>();
	Sim.EntryAngleDeg = Program ? Program->GetEntryAngle(Config->EntryAngleDeg) : Config->EntryAngleDeg;
	Sim.Reset(Config->StartAltitudeKm * 1000.0);
	Sim.AttitudeErrorDeg = AttitudeDeg;
	if (Program && Program->GetActive() && Program->GetActive()->Start == EA9MissionStart::EarthReturn && FCString::Strlen(Program->GetActive()->Fault) > 0) { InjectFault(Program->GetActive()->Fault); }
	PlasmaLight = NewObject<UPointLightComponent>(this);
	PlasmaLight->SetupAttachment(Root);
	PlasmaLight->SetUsingAbsoluteLocation(true);
	PlasmaLight->SetMobility(EComponentMobility::Movable);
	PlasmaLight->SetIntensityUnits(ELightUnits::Candelas);
	PlasmaLight->SetAttenuationRadius(260.f);
	PlasmaLight->SetSourceRadius(22.f);
	PlasmaLight->SetCastShadows(false);
	PlasmaLight->SetIntensity(0.f);
	PlasmaLight->RegisterComponent();
	SetCinematicView(false);
	Fade(1.f, 0.f, 2.f);
	UE_LOG(LogA9Return, Display, TEXT("[A9] EarthReturn başladı: %.0f km, %.0f m/s, giriş açısı %.1f, %s, gizlenen aktör %d, parametre koleksiyonu %d"),
		Sim.AltitudeM / 1000.0, Sim.Speed, Sim.EntryAngleDeg, IsAssisted() ? TEXT("Assisted") : TEXT("Full Simulation"), HiddenActors.Num(), Params ? 1 : 0);
	Say(TEXT("ER_Coast"));
}

void AA9EarthReturnController::HideWorld(bool bHide)
{
	if (!bHide)
	{
		for (const TWeakObjectPtr<AActor>& W : HiddenActors) { if (AActor* A = W.Get()) { A->SetActorHiddenInGame(false); } }
		HiddenActors.Reset();
		return;
	}
	const ASpacecraftActor* C = Craft.Get();
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* A = *It;
		if (!A || A == this || A == C || A->IsHidden() || (C && A->IsAttachedTo(C)) || !A->FindComponentByClass<UMeshComponent>()) { continue; }
		A->SetActorHiddenInGame(true);
		HiddenActors.Add(A);
	}
}

void AA9EarthReturnController::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Reason == EEndPlayReason::Destroyed)
	{
		HideWorld(false);
		UWorld* World = GetWorld();
		if (AAstronautPawn* P = Pilot.Get())
		{
			P->OnCycleExternalCameraRequested.RemoveDynamic(this, &AA9EarthReturnController::HandleCinematicRequest);
			P->OnCockpitViewRequested.RemoveDynamic(this, &AA9EarthReturnController::HandleCockpitRequest);
			P->SetGForceVignette(0.f); P->SetStressLevel(0.f); P->SetEngineVibration(0.f);
			if (APlayerController* PC = World->GetFirstPlayerController()) { PC->SetViewTargetWithBlend(P, 0.f); }
		}
		if (ASpacecraftActor* C = Craft.Get())
		{
			C->SetActorTransform(CraftHome, false, nullptr, ETeleportType::TeleportPhysics);
			if (USpacecraftFlightComponent* Fl = C->GetFlightComponent()) { Fl->SetHold(USpacecraftFlightComponent::EHold::None); }
			C->GetTelemetryComponent()->SetOrbitOverride(false);
			if (UHullCameraDirectorComponent* D = C->FindComponentByClass<UHullCameraDirectorComponent>()) { D->SetPlayerControlLocked(false); }
		}
		if (UA9LandingGuideSubsystem* G = World->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ClearExternal(); }
		if (UA9HelmetSubsystem* H = World->GetSubsystem<UA9HelmetSubsystem>()) { H->SetOutsideGlow(FLinearColor::Black); }
		Fade(0.f, 0.f, 0.01f);
		UE_LOG(LogA9Return, Display, TEXT("[A9] EarthReturn kapandı (%s)"), StateName(State));
	}
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------------------
// Döngü
// ---------------------------------------------------------------------------

void AA9EarthReturnController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	StateTime += Dt;
	HoldCraft();
	TickInput(Dt);
	TickSim(Dt);
	TickStates(Dt);
	TickCapsule(Dt);
	for (UA9EarthReturnPart* P : { static_cast<UA9EarthReturnPart*>(HeatShield), static_cast<UA9EarthReturnPart*>(Splashdown), static_cast<UA9EarthReturnPart*>(Parachutes), static_cast<UA9EarthReturnPart*>(Recovery) })
	{
		if (P) { P->Step(Dt); }
	}
	TickCamera(Dt);
	TickEnvironment(Dt);
	TickCockpit(Dt);
	TickAudio(Dt);
}

void AA9EarthReturnController::HoldCraft()
{
	ASpacecraftActor* C = Craft.Get();
	if (!C) { return; }
	if (USpacecraftFlightComponent* Fl = C->GetFlightComponent()) { Fl->SetHold(USpacecraftFlightComponent::EHold::Full); }
	if (UPrimitiveComponent* R = Cast<UPrimitiveComponent>(C->GetRootComponent()))
	{
		R->SetPhysicsLinearVelocity(FVector::ZeroVector);
		R->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	if (FVector::DistSquared(C->GetActorLocation(), CraftHome.GetLocation()) > 2500.0 || C->GetActorQuat().AngularDistance(CraftHome.GetRotation()) > 0.03f)
	{
		C->SetActorTransform(CraftHome, false, nullptr, ETeleportType::TeleportPhysics);
	}
}

void AA9EarthReturnController::TickInput(float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (PC && (PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom))) { Proceed(); }
	Sim.bAutoBank = IsAssisted();
	if (IsAssisted() || !Pilot.IsValid() || Sim.Fate != EA9ReentryFate::Flying) { return; }
	const FVector2D In = Pilot->GetAttitudeInput();   // X yatış, Y yunuslama
	Sim.BankCommandDeg = FMath::Clamp(Sim.BankCommandDeg + In.X * 20.0 * Dt, -180.0, 180.0);
	if (State <= EA9EarthReturnState::AtmosphericInterface && bSeparated && FMath::Abs(In.Y) > 0.15)
	{
		AttitudeDeg = FMath::Clamp(AttitudeDeg - In.Y * 16.0 * Dt, 0.0, 180.0);
		FireRCS(0.12f);
	}
	else if (FMath::Abs(In.X) > 0.3 && Sim.AltitudeM > 60000.0) { FireRCS(0.12f); }
}

double AA9EarthReturnController::Warp() const
{
	const double Vs = -Sim.VerticalSpeed();
	auto Reach = [this, Vs](double TargetM, double Seconds)
	{
		// İrtifa üstel azalsın: Dünya penceredeki boyutunu düzgün büyütür.
		return Vs > 1.0 && Sim.AltitudeM > TargetM ? FMath::Clamp(Sim.AltitudeM * FMath::Loge(Sim.AltitudeM / TargetM) / FMath::Max(Seconds, 0.6) / Vs, 1.0, 900.0) : 1.0;
	};
	switch (State)
	{
	case EA9EarthReturnState::ServiceModuleSep:
		if (!bSeparated) { return Sim.AltitudeM > Config->SeparationAltitudeKm * 1000.0 ? FMath::Max(Reach(Config->SeparationAltitudeKm * 990.0, Config->CoastSeconds - StateTime), 8.0) : 8.0; }
		return SeparationTime < 7.f ? 8.0 : Reach(495000.0, 11.0 - SeparationTime);
	case EA9EarthReturnState::AtmosphericInterface:
		return Sim.AltitudeM > FA9ReentrySimulation::EntryInterfaceM ? Reach(118000.0, (IsAssisted() ? 14.0 : 18.0) - StateTime) : 2.0;
	case EA9EarthReturnState::ReEntry_Plasma: return 1.6;
	case EA9EarthReturnState::PeakHeating: return 2.0;
	case EA9EarthReturnState::ReEntry_Deceleration:
		if (Sim.AltitudeM < 9500.0) { return 2.0; }
		return Sim.GLoad > 3.0 ? 4.0 : 9.0;
	case EA9EarthReturnState::Drogue: return StateTime < 8.f || Sim.AltitudeM < 3500.0 ? 1.0 : 4.0;
	case EA9EarthReturnState::Main_Reefed: return 1.0;
	case EA9EarthReturnState::Main_Full: return StateTime < 7.f ? 1.0 : FMath::Clamp((Sim.AltitudeM - 400.0) / 45.0, 2.0, 14.0);
	case EA9EarthReturnState::Ocean_Approach: return Sim.AltitudeM > 130.0 ? 2.5 : 1.0;
	default: return 1.0;
	}
}

void AA9EarthReturnController::TickSim(float Dt)
{
	Sim.AttitudeErrorDeg = AttitudeDeg;
	Sim.Advance(Dt * Warp());
}

void AA9EarthReturnController::SetState(EA9EarthReturnState NewState)
{
	const EA9EarthReturnState Old = State;
	State = NewState;
	StateTime = 0.f;
	UE_LOG(LogA9Return, Display, TEXT("[A9] EarthReturn: %s -> %s | t=%.0f s, oyun %.1f s | irtifa %.2f km, hiz %.0f m/s, aci %.1f, %.2f g, isi %.0f W/cm2, yuk %.0f J/cm2, yatis %.0f"),
		StateName(Old), StateName(NewState), Sim.SimTime, Clock, Sim.AltitudeM / 1000.0, Sim.Speed, FMath::RadiansToDegrees(Sim.Gamma), Sim.GLoad, Sim.HeatRate, Sim.HeatLoad, Sim.BankDeg);
	switch (NewState)
	{
	case EA9EarthReturnState::AtmosphericInterface: Say(TEXT("ER_Align")); break;
	case EA9EarthReturnState::ReEntry_Plasma: Say(TEXT("ER_Blackout")); break;
	case EA9EarthReturnState::ReEntry_Deceleration: Say(TEXT("ER_Reacquire")); Say(TEXT("ER_ReadCrew")); break;
	case EA9EarthReturnState::Drogue: PlayOne(TEXT("SW_ER_Pyro"), 0.9f); PlayOne(TEXT("SW_ER_Parasut"), 0.7f); Say(TEXT("ER_Drogue")); break;
	case EA9EarthReturnState::Main_Reefed: PlayOne(TEXT("SW_ER_Pyro"), 0.7f); PlayOne(TEXT("SW_ER_Parasut"), 1.f); Say(TEXT("ER_MainsCrew")); break;
	case EA9EarthReturnState::Main_Full: PlayOne(TEXT("SW_ER_Parasut"), 0.6f); if (Sim.GoodMains == 3) { Say(TEXT("ER_Mains")); } break;
	case EA9EarthReturnState::Ocean_Approach: if (Sim.MainTime >= 0.0) { Say(TEXT("ER_Ocean")); } break;
	case EA9EarthReturnState::Splashdown: Say(TEXT("ER_Splash"), true); break;
	case EA9EarthReturnState::FlotationCollar: Recovery->BeginCollar(); Say(TEXT("ER_Collar")); break;
	case EA9EarthReturnState::Helicopter_Recovery: Recovery->BeginHelicopter(); Say(TEXT("ER_Heli")); break;
	case EA9EarthReturnState::MissionComplete: Finish(true); A9Media::Tell(9); break;      // radyo: kapsül bulundu
	case EA9EarthReturnState::Failed: Finish(false); break;
	default: break;
	}
	OnStateChanged(Old, NewState);
}

void AA9EarthReturnController::TickStates(float Dt)
{
	using S = EA9EarthReturnState;
	if (State != S::Failed && Sim.Fate != EA9ReentryFate::Flying && Sim.Fate != EA9ReentryFate::Splashed) { SetState(S::Failed); return; }
	if (Sim.Fate == EA9ReentryFate::Splashed && !Splashdown->HasImpacted())
	{
		WaterZ = Stage.Z;
		Splashdown->Impact(static_cast<float>(Sim.SplashSpeed));
		if (Pilot.IsValid()) { Pilot->PlayImpactShake(1.4f); }
		SetState(Sim.SplashSpeed <= HardSplash ? S::Splashdown : S::Failed);
		return;
	}
	if (SeparationTime >= 0.f) { SeparationTime += Dt; }

	switch (State)
	{
	case S::ServiceModuleSep:
		if (!bSeparated)
		{
			const bool bReady = Sim.AltitudeM <= Config->SeparationAltitudeKm * 1000.0;
			if (bReady && !bLowSaid) { bLowSaid = true; ShotTime = 0.f; Say(TEXT("ER_Sep")); }
			// Assisted: otomatik. Full Simulation: pilotu bekler, 900 km'de yedek zamanlayıcı ayırır.
			if (bReady && ((IsAssisted() && Sim.AltitudeM < Config->SeparationAltitudeKm * 1000.0 - 280000.0) || Sim.AltitudeM < 900000.0)) { Separate(); }
		}
		else if (Sim.AltitudeM < 500000.0) { bLowSaid = false; SetState(S::AtmosphericInterface); }
		break;
	case S::AtmosphericInterface:
		if (!bLowSaid && Sim.AltitudeM < 330000.0) { bLowSaid = true; Say(TEXT("ER_Interface")); }
		if (Sim.HeatRate > 8.0) { SetState(S::ReEntry_Plasma); }
		break;
	case S::ReEntry_Plasma:
		if (Sim.HeatRate > 100.0) { SetState(S::PeakHeating); }
		else if (Sim.PeakHeat > 20.0 && Sim.HeatRate < Sim.PeakHeat * 0.5) { SetState(S::ReEntry_Deceleration); }
		break;
	case S::PeakHeating:
		if (Sim.HeatRate < 60.0) { SetState(S::ReEntry_Deceleration); }
		break;
	case S::ReEntry_Deceleration:
	case S::Drogue:
		if (Sim.DrogueTime < 0.0 && IsAssisted() && Sim.AltitudeM < FA9ReentrySimulation::DrogueAltitudeM) { Sim.DeployDrogue(); }
		if (Sim.MainTime < 0.0 && IsAssisted() && Sim.AltitudeM < FA9ReentrySimulation::MainAltitudeM) { Sim.DeployMains(); }
		if (!IsAssisted() && Sim.DrogueTime < 0.0 && Sim.AltitudeM < 7600.0) { Say(TEXT("ER_DrogueCall")); }
		if (Sim.MainTime >= 0.0) { SetState(S::Main_Reefed); }
		else if (State != S::Drogue && Sim.DrogueTime >= 0.0) { SetState(S::Drogue); }
		else if (Sim.AltitudeM < 450.0) { SetState(S::Ocean_Approach); }
		break;
	case S::Main_Reefed:
		if (!Sim.IsReefed()) { SetState(S::Main_Full); }
		else if (Sim.AltitudeM < 450.0) { SetState(S::Ocean_Approach); }
		break;
	case S::Main_Full:
		if (Sim.AltitudeM < 450.0) { SetState(S::Ocean_Approach); }
		break;
	case S::Splashdown:
		if (Splashdown->TimeSinceImpact() > 1.2f) { Parachutes->ReleaseMains(); }
		if (Splashdown->TimeSinceImpact() > 5.f) { Recovery->BeginBalls(); }
		if (RelayAt < 0.f && StateTime > 9.f && CVarRelay.GetValueOnGameThread() != 0 && !AA9ExpeditionController::IsTestPilot())
		{
			// Dalgada sallanırken telsizden helikopterin sesi gelir; cümle bitmeden görüş kararır, açıldığında o sesin sahibisin.
			RelayAt = 0.f;
			SetCinematicView(false);
			USoundBase* Voice = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_HY_Devir.SW_HY_Devir"), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (Voice) { UGameplayStatics::PlaySound2D(this, Voice, 0.95f); } else { UE_LOG(LogA9Return, Error, TEXT("[A9] EKSIK SES: SW_HY_Devir")); }
			RelayLong = Voice ? Voice->GetDuration() : 6.f;
			const int32 T = A9Language::Subtitles();
			UA9SubtitleSubsystem::Say(this, TEXT("devir"), A9Subs::EVoice::Radio, A9Language::In(TEXT("RECOVERY ONE"), T), A9Language::In(TEXT("Halcyon Nine, this is Recovery One. I can see you. You look very small. Stay where you are."), T), RelayLong);
		}
		if (RelayAt >= 0.f)
		{
			const float Before = RelayAt;
			RelayAt += Dt;
			if (Before < RelayLong - 1.3f && RelayAt >= RelayLong - 1.3f) { Fade(0.f, 1.f, 1.1f); }
			if (RelayAt >= RelayLong) { HandOver(); return; }
			break;
		}
		if (StateTime > 12.f) { SetState(S::FlotationCollar); }
		break;
	case S::FlotationCollar:
		Parachutes->ReleaseMains(); Recovery->BeginBalls();
		if (Recovery->IsCollarInflated() && StateTime > 10.f) { SetState(S::Helicopter_Recovery); }
		break;
	case S::Helicopter_Recovery:
		if (Recovery->IsHelicopterOnStation() && StateTime > Recovery->ApproachSeconds + 9.f) { SetState(S::MissionComplete); }
		break;
	case S::MissionComplete:
	{
		const int32 Want = StateTime < 4.f ? -1 : static_cast<int32>((StateTime - 4.f) / 4.f);
		if (Want != PhotoIndex && Want < UE_ARRAY_COUNT(Photos)) { ShowPhoto(Want); }
		if (StateTime > 4.f + 4.f * UE_ARRAY_COUNT(Photos)) { Proceed(); }
		break;
	}
	case S::Failed:
		if (FailTime >= 0.f)
		{
			const float Before = FailTime;
			FailTime += Dt;
			if (Before < 1.2f && FailTime >= 1.2f) { Fade(0.f, 1.f, 1.8f); }
			if (Before < 4.5f && FailTime >= 4.5f) { SetParam(TEXT("Dark"), 1.f); SetCinematicView(false); Fade(1.f, 0.f, 1.5f); }
		}
		break;
	default: break;
	}
	if (State >= S::ReEntry_Plasma && State <= S::ReEntry_Deceleration && Sim.DrogueTime < 0.0)
	{
		if (!bHighGSaid && Sim.GLoad > 8.0) { bHighGSaid = true; Say(TEXT("ER_HighG"), true); }
		if (Sim.VerticalSpeed() > 60.0 && Sim.Speed > 7600.0 && Sim.AltitudeM > 70000.0) { Say(TEXT("ER_Skip")); }
	}
}

void AA9EarthReturnController::Separate()
{
	if (bSeparated) { return; }
	bSeparated = true;
	SeparationTime = 0.f;
	ServiceModule->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	PlayOne(TEXT("SW_ER_Pyro"), 1.f);
	Say(TEXT("ER_SepCrew"));
	FireRCS(1.6f);
	if (Pilot.IsValid()) { Pilot->PlayImpactShake(0.7f); }
	UE_LOG(LogA9Return, Display, TEXT("[A9] EarthReturn: servis modülü ayrıldı, irtifa %.0f km"), Sim.AltitudeM / 1000.0);
}

void AA9EarthReturnController::FireRCS(float Seconds)
{
	if (RcsTime <= 0.f)
	{
		PlayOne(TEXT("SW_ER_RCS"), 0.5f);
		for (UNiagaraComponent* F : RcsFx) { if (F) { F->Activate(true); } }
	}
	RcsTime = FMath::Max(RcsTime, Seconds);
}

void AA9EarthReturnController::Proceed()
{
	using S = EA9EarthReturnState;
	if (Clock < 1.f) { return; }
	if (State == S::ServiceModuleSep && !bSeparated && Sim.AltitudeM <= Config->SeparationAltitudeKm * 1000.0) { Separate(); }
	else if ((State == S::ReEntry_Deceleration || State == S::Drogue) && Sim.AltitudeM < 24000.0)
	{
		// Elle açma: yanlış hız benzetimde paraşütü yırtar.
		if (Sim.DrogueTime < 0.0) { Sim.DeployDrogue(); } else { Sim.DeployMains(); }
	}
	else if (State == S::Failed && FailTime > 5.f)
	{
		// Seferde kötü bir koridor yeniden denemeyle düzelmez: yolculuktaki düzeltme noktasına dönülür.
		UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
		UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
		if (Program && Menu && Program->IsExpedition() && FMath::Abs(Program->Expedition().EntryAngle + 6.5f) > 0.6f) { Program->Expedition().EntryAngle = 0.f; Menu->StartExpeditionAt(EA9ExPhase::Inbound); }
		else { Launch(GetWorld()); }
	}
	else if (State == S::MissionComplete && StateTime > 2.f)
	{
		UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
		Destroy();
		if (M) { M->ReturnFromEarthReturn(); }
	}
}

/** Uçuşun sonucu önce yazılır, sonra görüş helikoptere geçer: oyuncu kurtarmanın ortasında çıkarsa inişi kaybolmaz. */
void AA9EarthReturnController::HandOver()
{
	UWorld* World = GetWorld();
	bRelay = true;
	Finish(true);
	UE_LOG(LogA9Return, Display, TEXT("[A9] ELDEN ELE: kapsul -> helikopter"));
	Destroy();
	AA9ExpeditionController::TakeOver(World);
}

void AA9EarthReturnController::Finish(bool bSuccess)
{
	FA9FlightLogEntry E;
	E.When = FDateTime::Now();
	E.Mission = 1;
	E.VerticalSpeed = -static_cast<float>(Sim.SplashSpeed);
	E.HorizontalSpeed = static_cast<float>(Sim.PeakG);
	E.bAssisted = IsAssisted();
	E.Verdict = !bSuccess ? 3 : (Sim.SplashSpeed <= SafeSplash ? 1 : 2);
	E.Reason = static_cast<uint8>(Sim.Fate);
	A9FlightLog::Add(E);
	if (UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>()) { Program->OnReturnResult(E, bSuccess, !bRelay); }
	UE_LOG(LogA9Return, Display, TEXT("[A9] EarthReturn SONUC: %s | karar %d, kader %d (%s) | suya %.1f m/s, tepe %.1f g, tepe isi %.0f W/cm2"),
		bSuccess ? TEXT("TAMAMLANDI") : TEXT("BASARISIZ"), E.Verdict, E.Reason, *FailureText(), Sim.SplashSpeed, Sim.PeakG, Sim.PeakHeat);
	if (bRelay) { return; }
	if (bSuccess) { Say(TEXT("ER_Home")); return; }
	FailTime = 0.f;
	if (Pilot.IsValid()) { Pilot->PlayImpactShake(2.f); }
	Say(TEXT("ER_Lost"), true);
}

FString AA9EarthReturnController::FailureText() const
{
	switch (Sim.Fate)
	{
	case EA9ReentryFate::SkippedOut: return TEXT("SKIPPED OUT OF ATMOSPHERE");
	case EA9ReentryFate::Overload: return TEXT("G LIMIT EXCEEDED");
	case EA9ReentryFate::BurnedThrough: return TEXT("HEAT SHIELD NOT FORWARD");
	case EA9ReentryFate::ChutesTorn: return TEXT("CHUTES OPENED TOO FAST");
	case EA9ReentryFate::Splashed: return Sim.SplashSpeed > HardSplash ? TEXT("WATER IMPACT TOO FAST") : TEXT("SPLASHDOWN");
	default: return TEXT("-");
	}
}

void AA9EarthReturnController::ShowPhoto(int32 Index)
{
	PhotoIndex = Index;
	Photo->SetVisibility(Index >= 0);
	if (Index < 0) { return; }
	SetCinematicView(true);
	UTexture* T = Cast<UTexture>(LoadPack(Photos[Index]));
	if (UMaterialInstanceDynamic* M = Photo->CreateDynamicMaterialInstance(0, Cast<UMaterialInterface>(LoadPack(TEXT("Materials/Master/M_ER_Photo")))))
	{
		if (T) { M->SetTextureParameterValue(TEXT("Photo"), T); }
	}
}

// ---------------------------------------------------------------------------
// Sahne
// ---------------------------------------------------------------------------

void AA9EarthReturnController::TickCapsule(float Dt)
{
	const FVector Vel(FMath::Cos(Sim.Gamma), 0.0, FMath::Sin(Sim.Gamma));
	const bool bChutes = Sim.DrogueTime >= 0.0 || Sim.MainTime >= 0.0;
	if (Sim.Fate == EA9ReentryFate::Flying) { FlowUp = -Vel; }

	// Isı kalkanını öne çevir
	if (bForcedAttitudeFault) { AttitudeDeg = 115.0; }
	else if (IsAssisted() && bSeparated && SeparationTime > 6.f && AttitudeDeg > 0.0)
	{
		if (AttitudeDeg > 179.0) { FireRCS(0.5f); }
		const double Before = AttitudeDeg;
		AttitudeDeg = FMath::Max(0.0, AttitudeDeg - Dt * FMath::Clamp(AttitudeDeg * 0.9, 1.5, 17.0));
		if (Before > 25.0 && AttitudeDeg <= 25.0) { FireRCS(0.4f); }
	}
	else if (!IsAssisted() && Sim.GLoad > 0.05 && AttitudeDeg < 80.0) { AttitudeDeg = FMath::Max(0.0, AttitudeDeg - Dt * 12.0); }   // aerodinamik kararlılık

	if (RcsTime > 0.f)
	{
		RcsTime -= Dt;
		if (RcsTime <= 0.f) { for (UNiagaraComponent* F : RcsFx) { if (F) { F->Deactivate(); } } }
	}

	if (!Splashdown->HasImpacted())
	{
		// Aerodinamik denge açısı: kaldırma yönüne göre ~18 derece; paraşütte kaybolur ve hafif salınım kalır.
		const float Aero = bChutes ? 0.f : FMath::Clamp(static_cast<float>(Sim.GLoad) * 4.f, 0.f, 1.f);
		const FVector LiftUp = FVector(-Vel.Z, 0, Vel.X);
		const FVector RightAxis = FVector::CrossProduct(Vel, LiftUp);
		const double B = FMath::DegreesToRadians(Sim.BankDeg);
		const FVector LiftDir = LiftUp * FMath::Cos(B) - RightAxis * FMath::Sin(B);
		FVector Apex = (FlowUp + LiftDir * FMath::Tan(FMath::DegreesToRadians(18.0)) * -Aero).GetSafeNormal();
		Apex = FQuat(FVector::RightVector, FMath::DegreesToRadians(AttitudeDeg)).RotateVector(Apex);
		if (bChutes)
		{
			const double Age = Sim.MainTime >= 0.0 ? Sim.MainTime : Sim.DrogueTime;
			const double Swing = FMath::DegreesToRadians(2.2 + 9.0 * FMath::Exp(-Age * 0.22));
			Apex = (Apex + FVector::RightVector * Swing * FMath::Sin(Clock * 1.35) + FVector::ForwardVector * Swing * 0.7 * FMath::Sin(Clock * 1.1 + 0.8)).GetSafeNormal();
		}
		const float Buffet = static_cast<float>(FMath::Clamp(Sim.GLoad / 7.0, 0.0, 1.0)) * (bChutes ? 0.f : 1.f);
		const FVector Shake(FMath::PerlinNoise1D(Clock * 9.f), FMath::PerlinNoise1D(Clock * 11.f + 40.f), FMath::PerlinNoise1D(Clock * 10.f + 90.f));
		const FQuat Want = FRotationMatrix::MakeFromZY((Apex + Shake * 0.012 * Buffet).GetSafeNormal(), FVector::RightVector).ToQuat();
		Capsule->SetWorldLocationAndRotation(Stage + Shake * 5.0 * Buffet, FQuat::Slerp(Capsule->GetComponentQuat(), Want, Clock < 0.2f ? 1.f : 1.f - FMath::Exp(-Dt * 8.f)));
	}

	if (bSeparated && ServiceModule->IsVisible())
	{
		const double T = SeparationTime;
		const FVector Away = -Vel;   // ayrılma anında burun önde: modül geride kalır
		ServiceModule->SetWorldLocation(Stage + Away * (55.0 * T + 6.0 * T * T) + FVector(0, 0, 9.0 * T));
		ServiceModule->AddWorldRotation(FRotator(1.4f * Dt, 0.f, 3.1f * Dt));
		if (T > 30.0 || Sim.AltitudeM < 200000.0) { ServiceModule->SetVisibility(false); }
	}
}

void AA9EarthReturnController::TickEnvironment(float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager) { return; }
	Dome->SetWorldLocation(bCinematic ? Camera->GetComponentLocation() : PC->PlayerCameraManager->GetCameraLocation());

	if (Sim.Fate != EA9ReentryFate::Splashed) { WaterZ = Stage.Z - Sim.AltitudeM * 100.0; }
	const bool bSea = Sim.AltitudeM < OceanVisibleM;
	Ocean->SetVisibility(bSea && bCinematic);
	Ocean->SetWorldLocation(FVector(Stage.X, Stage.Y, WaterZ));

	const double CamAlt = bCinematic ? FMath::Max(Sim.AltitudeM + (Camera->GetComponentLocation().Z - Stage.Z) * 0.01, 1.0) : FMath::Max(Sim.AltitudeM, 7.0);
	SetParam(TEXT("AltKm"), static_cast<float>(CamAlt * 0.001));
	SetParam(TEXT("RangeKm"), static_cast<float>(Sim.RangeM * 0.001));
	SetParam(TEXT("Clock"), Clock);
	SetParam(TEXT("Nit"), bCinematic ? Config->ExteriorNit : Config->CockpitNit);
	SetParam(TEXT("Cockpit"), bCinematic ? 0.f : 1.f);

	FQuat Q = FQuat::Identity;
	if (!bCinematic && Craft.IsValid())
	{
		// Kapsülün pencereleri: yolculukta Dünya'ya bakar; girişte iz yönünde (geri) ufku görür; paraşütte ufka bakar.
		const double Dip = HorizonDipDeg(Sim.AltitudeM);
		const float ToBack = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(SeparationTime / 14.f, 0.f, 1.f));
		const FVector Earth = FRotator(-FMath::Clamp(Dip + 6.0, 0.0, 84.0), 20.0, 0.0).Vector();
		const FVector Back = FRotator(-Dip * 0.75 + 4.0, 176.0, 0.0).Vector();
		const FVector Fwd = FMath::Lerp(Earth, Back + FVector(0, 0.35 * FMath::Sin(ToBack * PI), 0), static_cast<double>(ToBack)).GetSafeNormal();
		FVector Up = FVector::UpVector;
		const float BankShow = Sim.DrogueTime < 0.0 ? static_cast<float>(Sim.BankDeg) * 0.35f : 0.f;
		Up = FQuat(Fwd, FMath::DegreesToRadians(BankShow)).RotateVector(Up);
		const FQuat Want = FRotationMatrix::MakeFromXZ(Fwd, Up).ToQuat();
		CockpitBasis = bCockpitBasisValid ? FQuat::Slerp(CockpitBasis, Want, 1.f - FMath::Exp(-Dt * 1.8f)) : Want;
		bCockpitBasisValid = true;
		Q = CockpitBasis * CraftHome.GetRotation().Inverse();
		if (Splashdown->HasImpacted())
		{
			// Denizde: pencere dalgayla sallanır.
			const FQuat C = Capsule->GetComponentQuat();
			Q = C * Q;
		}
	}
	const FVector X = Q.RotateVector(FVector::ForwardVector), Y = Q.RotateVector(FVector::RightVector), Z = Q.RotateVector(FVector::UpVector);
	SetParam(TEXT("BasisX"), FLinearColor(X.X, X.Y, X.Z)); SetParam(TEXT("BasisY"), FLinearColor(Y.X, Y.Y, Y.Z)); SetParam(TEXT("BasisZ"), FLinearColor(Z.X, Z.Y, Z.Z));
	SetParam(TEXT("WakeDir"), FLinearColor(FlowUp.X, FlowUp.Y, FlowUp.Z));

	const bool bClouds = Sim.AltitudeM < 2750.0 && Sim.AltitudeM > 1950.0 && Sim.DrogueTime >= 0.0;
	if (AirFx && bClouds != AirFx->IsActive()) { if (bClouds) { AirFx->Activate(true); } else { AirFx->Deactivate(); } }
}

void AA9EarthReturnController::SetCinematicView(bool bEnable)
{
	bCinematic = bEnable;
	Shot = -1;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	AActor* Target = bEnable ? static_cast<AActor*>(this) : static_cast<AActor*>(Pilot.Get());
	if (Target) { PC->SetViewTargetWithBlend(Target, 0.f); }
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
}

void AA9EarthReturnController::SetMenuOpen(bool bOpen)
{
	if (Clock <= 0.f) { return; }
	if (bOpen) { bCinematicBeforeMenu = bCinematic; }
	SetCinematicView(!bOpen && bCinematicBeforeMenu);
	Dome->SetVisibility(!bOpen);
}

void AA9EarthReturnController::TickCamera(float Dt)
{
	using S = EA9EarthReturnState;
	int32 Want = 0;
	switch (State)
	{
	case S::ServiceModuleSep: Want = bSeparated || bLowSaid ? 1 : 0; break;
	case S::AtmosphericInterface: Want = StateTime < 9.f ? 2 : 3; break;
	case S::ReEntry_Plasma: Want = StateTime < 5.f ? 3 : 4; break;
	case S::PeakHeating: Want = FMath::Fmod(StateTime, 16.f) < 8.f ? 5 : 6; break;
	case S::ReEntry_Deceleration: Want = FMath::Fmod(StateTime, 24.f) < 14.f ? 7 : 6; break;
	case S::Drogue: Want = FMath::Fmod(StateTime, 16.f) < 9.f ? 8 : 9; break;
	case S::Main_Reefed: Want = 10; break;
	case S::Main_Full: Want = StateTime < 9.f ? 11 : (StateTime < 16.f ? 12 : 11); break;
	case S::Ocean_Approach: Want = Sim.AltitudeM > 95.0 ? 11 : 13; break;
	case S::Splashdown: Want = 14; break;
	case S::FlotationCollar: Want = 15; break;
	case S::Helicopter_Recovery: Want = 16; break;
	case S::MissionComplete: Want = 15; break;
	case S::Failed: Want = Shot >= 0 ? Shot : 4; break;
	}
	if (State == S::Ocean_Approach && Want == 13 && Sim.MainTime < 0.0) { Want = 14; }
	const bool bCut = Want != Shot;
	if (bCut) { Shot = Want; ShotTime = 0.f; }
	ShotTime += Dt;
	const FShot& C = Shots[Shot];
	const float Pitch = C.bHorizon ? FMath::Clamp(static_cast<float>(-HorizonDipDeg(Sim.AltitudeM)) + C.Pitch, -80.f, 20.f) : C.Pitch;
	const float Yaw = C.Yaw + C.YawRate * ShotTime;
	const FVector Center = Capsule->GetComponentLocation() + FVector(0, 0, C.LookUp * 100.f + 100.f);
	FVector Pos = Center - FRotator(Pitch, Yaw, 0).Vector() * C.Dist * 100.0;
	FVector Look = Center;
	const FVector Sea(Stage.X, Stage.Y, WaterZ);
	if (IsWaterShot(Shot))
	{
		// Su seviyesinde sabit kamera (kurtarma botundan çekim gibi).
		const FVector2D P(FRotator(0, Yaw, 0).Vector() * -C.Dist * 100.0);
		Pos = Sea + FVector(P.X, P.Y, 190.0 + UA9SplashdownController::WaveHeight(P, Clock) * 0.8);
		if (Shot == 16) { Look = FMath::Lerp(Center, Recovery->GetHelicopterLocation(), static_cast<double>(0.34f * FMath::Clamp((StateTime - 7.f) / 7.f, 0.f, 1.f))); }
	}
	else if (Sim.AltitudeM < 200.0) { Pos.Z = FMath::Max(Pos.Z, WaterZ + 130.0); }

	const float Buffet = static_cast<float>(FMath::Clamp(Sim.GLoad / 7.0, 0.0, 1.0)) * (Sim.DrogueTime < 0.0 ? 1.f : 0.15f) * (Sim.Fate == EA9ReentryFate::Flying ? 1.f : 0.f);
	const float Hit = Splashdown->HasImpacted() ? FMath::Exp(-Splashdown->TimeSinceImpact() * 1.6f) : 0.f;
	const float Amp = Buffet * 0.45f + Hit * 0.9f + 0.06f;
	const float K = bCut ? 1.f : 1.f - FMath::Exp(-Dt * 6.f);
	CamPos = Pos;
	CamLook = FMath::Lerp(CamLook, Look, static_cast<double>(K));
	FRotator R = (CamLook - CamPos).Rotation();
	const float F = 1.2f + Buffet * 9.f + Hit * 9.f;
	R += FRotator(FMath::PerlinNoise1D(Clock * F) * Amp, FMath::PerlinNoise1D(Clock * F + 50.f) * Amp, FMath::PerlinNoise1D(Clock * F + 95.f) * Amp * 0.6f);
	Camera->SetWorldLocationAndRotation(CamPos, R);
	Camera->SetFieldOfView(C.Fov);
	if (bCut && bCinematic) { if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } }
	if (Photo->IsVisible())
	{
		// Baskı fotoğraf: kameranın önünde siyah zeminde, yavaşça yaklaşır.
		const double Z = 60.0, HalfW = Z * FMath::Tan(FMath::DegreesToRadians(C.Fov * 0.5)) * 1.02;
		Photo->SetRelativeLocationAndRotation(FVector(Z, 0, 0), FRotationMatrix::MakeFromXZ(FVector(0, 1, 0), FVector(-1, 0, 0)).ToQuat());
		Photo->SetRelativeScale3D(FVector(HalfW * 0.02));
	}
}

void AA9EarthReturnController::TickCockpit(float Dt)
{
	using S = EA9EarthReturnState;
	const bool bFlying = Sim.Fate == EA9ReentryFate::Flying;
	const float G = bFlying ? static_cast<float>(Sim.GLoad) : 0.f;
	if (AAstronautPawn* P = Pilot.Get())
	{
		P->SetGForceVignette(FMath::Clamp((G - 3.f) / 5.f, 0.f, 0.85f));
		P->SetStressLevel(FMath::Clamp(G / 7.f, 0.f, 1.f));
		P->SetEngineVibration(FMath::Clamp(G / 9.f + (RcsTime > 0.f ? 0.15f : 0.f), 0.f, 0.8f));
	}
	if (ASpacecraftActor* C = Craft.Get())
	{
		C->GetTelemetryComponent()->SetOrbitOverride(true, static_cast<float>(Sim.AltitudeM), bFlying ? static_cast<float>(Sim.VerticalSpeed()) : 0.f, bFlying ? static_cast<float>(Sim.Speed * FMath::Cos(Sim.Gamma)) : 0.f);
	}

	// Plazma ışığı pencereden kabine vurur: ısı akısıyla artar, akışla titrer. Kask camı da aynı ışığı yansıtır.
	const float Heat = bFlying ? FMath::Clamp(static_cast<float>(Sim.HeatRate) / 170.f, 0.f, 1.2f) : 0.f;
	const float Flicker = 0.82f + 0.18f * FMath::PerlinNoise1D(Clock * 11.f) + 0.10f * FMath::PerlinNoise1D(Clock * 27.f + 9.f);
	const FLinearColor Glow = FMath::Lerp(FLinearColor(1.f, 0.30f, 0.10f), FLinearColor(1.f, 0.62f, 0.44f), FMath::Clamp(Heat, 0.f, 1.f));
	if (PlasmaLight && Pilot.IsValid() && Pilot->GetViewCamera())
	{
		const FQuat Seat = Pilot->GetActorQuat();
		PlasmaLight->SetWorldLocation(Pilot->GetViewCamera()->GetComponentLocation() + Seat.RotateVector(FVector(78.0, 8.0, 10.0)));
		PlasmaLight->SetLightColor(Glow);
		PlasmaLight->SetIntensity(bCinematic ? 0.f : 9.f * Heat * Flicker);
	}
	if (UA9HelmetSubsystem* Helmet = GetWorld()->GetSubsystem<UA9HelmetSubsystem>()) { Helmet->SetOutsideGlow(Glow * (Heat * Flicker)); }

	static const TCHAR* Titles[] = { TEXT("SM SEPARATION"), TEXT("ENTRY INTERFACE"), TEXT("ENTRY"), TEXT("PEAK HEATING"), TEXT("DECELERATION"), TEXT("DROGUE CHUTES"), TEXT("MAINS REEFED"),
		TEXT("MAINS FULL"), TEXT("OCEAN APPROACH"), TEXT("SPLASHDOWN"), TEXT("FLOTATION COLLAR"), TEXT("HELICOPTER RECOVERY"), TEXT("MISSION COMPLETE"), TEXT("CAPSULE LOST") };
	FString L1 = Titles[static_cast<int32>(State)], L2, L3;
	FColor Color(110, 255, 140);
	const double W = Warp();
	if (State == S::ServiceModuleSep && !bSeparated && Sim.AltitudeM > Config->SeparationAltitudeKm * 1000.0) { L1 = TEXT("EARTH RETURN"); }
	if (W > 1.05 && bFlying) { L1 += FString::Printf(TEXT("   TIME X%.0f"), FMath::Max(W, 2.0)); }
	const FString Alt = Sim.AltitudeM > 10000.0 ? FString::Printf(TEXT("%.0f KM"), Sim.AltitudeM / 1000.0) : FString::Printf(TEXT("%.0f M"), Sim.AltitudeM);
	const FString Vel = Sim.Speed > 1000.0 ? FString::Printf(TEXT("%.1f KM/S"), Sim.Speed / 1000.0) : FString::Printf(TEXT("%.0f M/S"), Sim.Speed);
	L2 = Alt + TEXT("   ") + Vel;
	const bool bAuto = IsAssisted();
	switch (State)
	{
	case S::ServiceModuleSep: L3 = bSeparated ? TEXT("SEPARATION CONFIRMED") : (Sim.AltitudeM <= Config->SeparationAltitudeKm * 1000.0 ? TEXT("ENTER: SEPARATE") : TEXT("ON CORRIDOR")); break;
	case S::AtmosphericInterface: L3 = AttitudeDeg > 10.0 ? (bAuto ? TEXT("TURNING HEAT SHIELD FORWARD") : TEXT("HOLD W: HEAT SHIELD FORWARD")) : TEXT("HEAT SHIELD FORWARD"); break;
	case S::ReEntry_Plasma: case S::PeakHeating: case S::ReEntry_Deceleration:
		L3 = FString::Printf(TEXT("%.1f G   ROLL %.0f%s"), Sim.GLoad, Sim.BankDeg, bAuto ? TEXT("  AUTO") : TEXT("  A / D"));
		if (Sim.GLoad > 8.0) { Color = FColor(255, 170, 60); }
		if (!bAuto && State == S::ReEntry_Deceleration && Sim.AltitudeM < 7600.0) { L3 = TEXT("ENTER: DEPLOY DROGUES"); Color = FColor(255, 170, 60); }
		break;
	case S::Drogue: L3 = !bAuto && Sim.AltitudeM < 3600.0 ? TEXT("ENTER: DEPLOY MAINS") : TEXT("DROGUES GOOD"); break;
	case S::Main_Reefed: L3 = FString::Printf(TEXT("DISREEF IN %.0f"), FMath::Max(0.0, FA9ReentrySimulation::ReefSeconds - Sim.MainTime)); break;
	case S::Main_Full: case S::Ocean_Approach: L3 = Sim.MainTime < 0.0 ? TEXT("NO CHUTES") : (Sim.GoodMains == 3 ? TEXT("THREE GOOD MAINS") : TEXT("TWO MAINS ONLY")); if (Sim.GoodMains < 3 || Sim.MainTime < 0.0) { Color = FColor(255, 170, 60); } break;
	case S::Splashdown: L2 = FString::Printf(TEXT("IMPACT %.1f M/S"), Sim.SplashSpeed); L3 = TEXT("MAINS RELEASED"); break;
	case S::FlotationCollar: L2 = TEXT("SWIMMERS IN THE WATER"); L3 = TEXT("STAND BY"); break;
	case S::Helicopter_Recovery: L2 = TEXT("RECOVERY ONE INBOUND"); L3 = TEXT("STAND BY"); break;
	case S::MissionComplete: L2 = FString::Printf(TEXT("PEAK %.1f G   IMPACT %.1f M/S"), Sim.PeakG, Sim.SplashSpeed); L3 = TEXT("ENTER: MENU"); break;
	case S::Failed: L2 = FailureText(); L3 = FailTime > 5.f ? TEXT("ENTER: TRY AGAIN") : TEXT(""); Color = FColor(255, 70, 50); break;
	}
	if (UA9LandingGuideSubsystem* Guide = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) 
	{
		FString Arrow;
		if (!bAuto && bFlying)
		{
			if (State == S::AtmosphericInterface && AttitudeDeg > 10.0) { Arrow = TEXT("^"); }
			else if (State >= S::ReEntry_Plasma && State <= S::ReEntry_Deceleration)
			{
				// Yatış oku: otomatik uçuşun aynı kuralıyla hesaplanan hedef yatış.
				const double Off = Sim.AutoBankTarget() - Sim.BankCommandDeg;
				if (FMath::Abs(Off) > 12.0) { Arrow = Off > 0.0 ? TEXT("> > >") : TEXT("< < <"); }
			}
		}
		Guide->SetExternal(L1, L2, L3, Color, Arrow);
	}
}

void AA9EarthReturnController::TickAudio(float Dt)
{
	const bool bFlying = Sim.Fate == EA9ReentryFate::Flying;
	const double Rho = FA9ReentrySimulation::Density(Sim.AltitudeM);
	const double Q = 0.5 * Rho * Sim.Speed * Sim.Speed;
	const float Gas = bFlying ? FMath::Clamp(static_cast<float>(Sim.HeatRate) / 140.f, 0.f, 1.f) : 0.f;
	const float Air = bFlying ? FMath::Clamp(static_cast<float>(Q) / 6000.f, 0.f, 1.f) : 0.f;
	const float Inside = bCinematic ? 1.f : 0.75f;
	auto Set = [Dt](UAudioComponent* C, float V, float Pitch)
	{
		if (!C) { return; }
		C->SetVolumeMultiplier(FMath::Max(FMath::FInterpTo(C->VolumeMultiplier, V, Dt, 3.f), 0.001f));
		C->SetPitchMultiplier(Pitch);
	};
	Set(PlasmaLoop, FMath::Sqrt(Gas) * 0.95f * Inside, 0.85f + 0.25f * Gas);
	Set(WindLoop, FMath::Max(FMath::Sqrt(Air) * 0.7f, Sim.DrogueTime >= 0.0 && bFlying ? 0.3f : 0.f) * Inside, 0.8f + 0.5f * Air);
	Set(SeaLoop, Sim.AltitudeM < 160.0 ? 0.6f * (1.f - static_cast<float>(Sim.AltitudeM) / 160.f) * Inside : 0.f, 1.f);
	if (State == EA9EarthReturnState::Failed && FailTime > 1.f) { Set(PlasmaLoop, 0.f, 0.7f); Set(WindLoop, 0.f, 0.8f); }
}

// ---------------------------------------------------------------------------
// Hata ayıklama
// ---------------------------------------------------------------------------

void AA9EarthReturnController::JumpToState(EA9EarthReturnState Target)
{
	using S = EA9EarthReturnState;
	if (Splashdown->HasImpacted() || State == S::Failed) { UE_LOG(LogA9Return, Warning, TEXT("[A9] EarthReturn: iniş bitti; önce 'basla'")); return; }
	if (Target == S::ServiceModuleSep) { return; }
	const bool bAuto = Sim.bAutoBank;
	bSeparated = true; SeparationTime = 60.f; ServiceModule->SetVisibility(false);
	AttitudeDeg = Target == S::AtmosphericInterface ? 180.0 : 0.0;
	Sim.bAutoBank = true; Sim.AttitudeErrorDeg = 0.0;
	Sim.Reset(Target == S::AtmosphericInterface ? 499000.0 : FA9ReentrySimulation::EntryInterfaceM);
	auto Reached = [this, Target]()
	{
		switch (Target)
		{
		case S::AtmosphericInterface: return true;
		case S::ReEntry_Plasma: return Sim.HeatRate > 8.0;
		case S::PeakHeating: return Sim.HeatRate > 100.0;
		case S::ReEntry_Deceleration: return Sim.PeakHeat > 100.0 && Sim.HeatRate < 60.0;
		case S::Drogue: return Sim.AltitudeM < FA9ReentrySimulation::DrogueAltitudeM + 60.0;
		case S::Main_Reefed: return Sim.AltitudeM < FA9ReentrySimulation::MainAltitudeM + 40.0;
		case S::Main_Full: return Sim.MainTime > FA9ReentrySimulation::ReefSeconds - 0.3;
		case S::Ocean_Approach: return Sim.AltitudeM < 455.0;
		default: return Sim.AltitudeM < 25.0;
		}
	};
	while (Sim.Fate == EA9ReentryFate::Flying && !Reached())
	{
		Sim.Advance(0.04);
		if (Sim.AltitudeM < FA9ReentrySimulation::DrogueAltitudeM) { Sim.DeployDrogue(); }
		if (Sim.AltitudeM < FA9ReentrySimulation::MainAltitudeM) { Sim.DeployMains(); }
	}
	Sim.bAutoBank = bAuto;
	// Bir önceki durumdan devam: hedef duruma gerçek koşul sağlanınca geçilir.
	State = Target <= S::Splashdown ? static_cast<S>(static_cast<int32>(Target) - 1) : S::Ocean_Approach;
	if (Target == S::AtmosphericInterface) { State = S::ServiceModuleSep; SeparationTime = 5.f; }
	StateTime = 0.f; Shot = -1; bLowSaid = false;
	UE_LOG(LogA9Return, Display, TEXT("[A9] EarthReturn atla: %s (irtifa %.2f km, hiz %.0f m/s)"), StateName(Target), Sim.AltitudeM / 1000.0, Sim.Speed);
}

void AA9EarthReturnController::InjectFault(const FString& Name)
{
	if (Name == TEXT("sek")) { Sim.EntryAngleDeg = -4.5; JumpToState(EA9EarthReturnState::ReEntry_Plasma); }
	else if (Name == TEXT("g")) { Sim.EntryAngleDeg = -9.5; JumpToState(EA9EarthReturnState::ReEntry_Plasma); }
	else if (Name == TEXT("yan")) { bForcedAttitudeFault = true; }
	else if (Name == TEXT("parasut")) { Sim.DeployDrogue(); }
	else if (Name == TEXT("ana1")) { Sim.GoodMains = 2; }
	UE_LOG(LogA9Return, Display, TEXT("[A9] EarthReturn ariza: %s"), *Name);
}
