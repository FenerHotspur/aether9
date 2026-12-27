// A9ExpeditionScene.cpp : sahne, gökyüzü, duman, kamera ve ses. Kurallar: A9ExpeditionController.cpp
//
// Yerel çerçeve = dünya eksenleri: X ilerleme yönü, Z en yakın gök cisminden yukarı. Sahne iniş haritasının 50 km üstünde kurulur.

#include "Expedition/A9ExpeditionController.h"

#include "Misc/PackageName.h"
#include "Expedition/A9ChaseHud.h"
#include "InputCoreTypes.h"
#include "UI/A9MenuSubsystem.h"

#include "Camera/CameraComponent.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Cockpit/CockpitAnnunciatorPanel.h"
#include "Components/AudioComponent.h"
#include "ContentStreaming.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/AssetManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/StreamableManager.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "UObject/UObjectIterator.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Misc/Paths.h"
#include "Environment/A9CabinSubsystem.h"
#include "Player/A9RideShake.h"
#include "Player/AstronautPawn.h"
#include "Sound/SoundWave.h"
#include "Spacecraft/A9LandingGear.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Station/A9OrbitalStation.h"

using FSim = FA9TrajectorySimulation;

namespace
{
	const TCHAR* ExRoot = TEXT("/Game/Aether9/Expedition/");
	const TCHAR* EdMesh = TEXT("/Game/Aether9/EarthSide/Meshes/");
	TAutoConsoleVariable<FString> CVarFrame(TEXT("a9.SeferKadraj"), TEXT(""), TEXT("Test: rampa karesi, metre: x y z bakX bakY bakZ fov (boş = kapalı)"));
	TAutoConsoleVariable<float> CVarVistaKm(TEXT("a9.VistaKm"), 0.f, TEXT("Test: yörünge altındaki yeri kaydırır (km, Kennedy'den doğuya 0..40030)."));
	TAutoConsoleVariable<float> CVarVistaSun(TEXT("a9.VistaGunes"), -99.f, TEXT("Test: yörünge altındaki Dünya'da güneşin yüksekliği, derece (-99 = kapalı)."));
	TAutoConsoleVariable<float> CVarBaseSun(TEXT("a9.UsGunes"), 38.f, TEXT("Cape Halcyon'da güneşin yüksekliği, derece (0 = haritanın 12 derecesi)."));
	TAutoConsoleVariable<float> CVarAurora(TEXT("a9.Kutup"), 0.f, TEXT("Kutup ışığı 0-1 (1 = G5 jeomanyetik fırtına)."));
	TAutoConsoleVariable<float> CVarMood(TEXT("a9.DunyaHava"), -1.f, TEXT("Dünya'nın havası: -1 kendiliğinden değişir, 0 açık (onaylı görünüm), 1 fırtınalı."));
	constexpr double DeckM = 28.8;              // roketin tabanı, saha sıfırından
	/** Yenilenen araç modelleri (Tools/a9_av_mesh.py). 1 = karşılaştırma için eski modeller. */
	TAutoConsoleVariable<int32> CVarBlur(TEXT("a9.HareketBulanik"), 1, TEXT("Dış uçuş kamerasında hareket bulanıklığı: 0 kapalı, 1 az, 2 çok."));
	const TCHAR* const AvMesh = TEXT("/Game/Aether9/Vehicles/Meshes/SM_AV_");
	TAutoConsoleVariable<int32> CVarOldVehicles(TEXT("a9.AracEski"), 0, TEXT("1 = roket ve kapsülün eski modelleri (önce / sonra karşılaştırması). Sahne kurulmadan önce ayarlanır."));
	constexpr double PivotM = 50.0;             // roketin dönme noktası, tabandan
	constexpr double MoonDist = 3.0e6;          // cm: Ay küresinin kameraya uzaklığı
	constexpr int32 MaxPuffs = 120, MaxIce = 96;
	const double PartZ[6] = { 0.0, 42.57, 73.14, 88.12, 94.93, 98.17 };

	FString Asset(const FString& Path) { return Path + TEXT(".") + FPaths::GetBaseFilename(Path); }
	double Dip(double AltM, double R) { return FMath::RadiansToDegrees(FMath::Acos(R / (R + FMath::Max(AltM, 1.0)))); }
	FVector Inertial(const FA9Vec2& V) { return FVector(V.X, V.Y, 0.0); }
}

/** Dünya'nın havası: açık (onaylı görünüm) ile fırtınalı arasında yaklaşık beş saatte bir yumuşakça gidip gelir. a9.DunyaHava ile sabitlenir. */
float A9EarthMood(double Seconds)
{
	static const double Start = FMath::FRand() * 3.0;
	if (CVarMood.GetValueOnGameThread() >= 0.f) { return FMath::Min(CVarMood.GetValueOnGameThread(), 1.f); }
	const double Wave = 0.5 - 0.5 * FMath::Cos((Seconds / 17600.0 + Start) * UE_TWO_PI);
	return static_cast<float>(FMath::SmoothStep(0.35, 1.0, Wave));
}

AA9ExpeditionController::AA9ExpeditionController()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	Site = CreateDefaultSubobject<USceneComponent>(TEXT("Site"));
	Site->SetupAttachment(Root);
	Stack = CreateDefaultSubobject<USceneComponent>(TEXT("Stack"));
	Stack->SetupAttachment(Root);
	TargetShip = CreateDefaultSubobject<USceneComponent>(TEXT("TargetShip"));
	TargetShip->SetupAttachment(Root);
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("CinematicCamera"));
	Camera->SetupAttachment(Root);
	Camera->SetUsingAbsoluteLocation(true);
	Camera->SetUsingAbsoluteRotation(true);
}

FVector AA9ExpeditionController::SetFire(UMaterialInstanceDynamic* M, double Radius, double Length, double Thin, float Hydrogen, float Power) const
{
	// Kutu, alevin en geniş hâlini kapsar (metre); genişleme M_EX_AlevHacim ile aynı formüldür.
	const double Z = Length * 1.12, R = Radius * 0.92 + Z * FMath::Lerp(0.040, 0.30, Thin) + Thin * Radius * 2.0, W = R * 2.9;
	const FVector Box(W, W, Z);
	if (M)
	{
		M->SetVectorParameterValue(TEXT("Boy"), FLinearColor(W, W, Z));
		M->SetVectorParameterValue(TEXT("Mot"), FLinearColor(Radius, Length, Thin));
		M->SetScalarParameterValue(TEXT("Hid"), Hydrogen);
		M->SetScalarParameterValue(TEXT("Saat"), FMath::Fmod(Clock, 600.f));
		M->SetScalarParameterValue(TEXT("Guc"), Power);
	}
	return Box;
}

UStaticMeshComponent* AA9ExpeditionController::AddMesh(const FString& Path, USceneComponent* Parent, const FTransform& T, bool bShadow)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Asset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK VARLIK: %s"), *Path); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Parent);
	C->SetRelativeTransform(T);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(bShadow);
	C->bReceivesDecals = false;
	C->SetLightingChannels(true, true, false);
	C->RegisterComponent();
	return C;
}

UAudioComponent* AA9ExpeditionController::AddLoop(const TCHAR* Path)
{
	USoundWave* W = LoadObject<USoundWave>(nullptr, *Asset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!W) { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK SES: %s"), Path); }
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

void AA9ExpeditionController::DropVista()
{
	const UMaterialInterface* Base = DomeMID ? DomeMID->Parent.Get() : nullptr;
	for (int32 i = 0; i < 2; ++i)
	{
		UTexture* Plain = nullptr;
		const TCHAR* Name = i ? TEXT("Vista1") : TEXT("Vista0");
		if (Base && Base->GetTextureParameterValue(FMaterialParameterInfo(Name), Plain) && Plain) { DomeMID->SetTextureParameterValue(Name, Plain); }
		VistaIn[i] = VistaAsked[i] = -9;
	}
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Vista bırakıldı"));
}

void AA9ExpeditionController::TickVista(double RangeKm, double AltKm)
{
	if (!DomeMID || AltKm < 60.0 || AltKm > 6000.0) { return; }
	const double X = RangeKm / 40030.0 * 4.0;
	const int32 Here = FMath::Clamp(FMath::FloorToInt32(X), 0, 3), Next = (Here + (X - Here > 0.5 ? 1 : 3)) % 4;
	// Çift çeyrekler birinci, tekler ikinci yuvada: yer değişirken yalnız biri yüklenir.
	const int32 Want[2] = { Here % 2 ? Next : Here, Here % 2 ? Here : Next };
	for (int32 i = 0; i < 2; ++i)
	{
		if (VistaAsked[i] == Want[i]) { continue; }
		VistaAsked[i] = Want[i];
		const int32 Q = Want[i];
		const FSoftObjectPath Path(FString::Printf(TEXT("/Game/Aether9/Expedition/Vista/T_A9_Vista_%d.T_A9_Vista_%d"), Q, Q));
		TWeakObjectPtr<AA9ExpeditionController> Self(this);
		UAssetManager::GetStreamableManager().RequestAsyncLoad(Path, FStreamableDelegate::CreateLambda([Self, Path, i, Q]()
		{
			AA9ExpeditionController* C = Self.Get();
			UTexture2D* T = Cast<UTexture2D>(Path.ResolveObject());
			if (!C || !C->DomeMID || C->VistaAsked[i] != Q) { return; }
			if (!T) { UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Vista yok: %s"), *Path.ToString()); return; }
			C->DomeMID->SetTextureParameterValue(i ? TEXT("Vista1") : TEXT("Vista0"), T);
			C->DomeMID->SetScalarParameterValue(i ? TEXT("Ceyrek1") : TEXT("Ceyrek0"), static_cast<float>(Q));
			C->VistaIn[i] = Q;
			UE_LOG(LogA9Expedition, Display, TEXT("[A9] Vista: çeyrek %d yuva %d (%d x %d)"), Q, i, T->GetSizeX(), T->GetSizeY());
		}));
	}
}

void AA9ExpeditionController::PlayOne(const TCHAR* Path, float Volume, float Pitch) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *Asset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		// Odadayken ses odanın yankısına da gider; açık havada ve uçuşta kuru kalır.
		if (WalkRoom() != A9Acoustics::ERoom::None && Camera) { UGameplayStatics::PlaySoundAtLocation(this, S, Camera->GetComponentLocation(), FRotator::ZeroRotator, Volume, Pitch, 0.f, A9Acoustics::Around(this)); }
		else { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); }
	}
	else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK SES: %s"), Path); }
}

void AA9ExpeditionController::SetParam(FName N, float V) const { if (Params) { UKismetMaterialLibrary::SetScalarParameterValue(const_cast<AA9ExpeditionController*>(this), Params, N, V); } }
void AA9ExpeditionController::SetParam(FName N, const FLinearColor& V) const { if (Params) { UKismetMaterialLibrary::SetVectorParameterValue(const_cast<AA9ExpeditionController*>(this), Params, N, V); } }

void AA9ExpeditionController::Fade(float From, float To, float Seconds) const
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager) { return; }
	CurtainOpen = 0.f;
	if (From >= 0.99f && To <= 0.f)      // siyahtan açılış: önce dokular
	{
		CurtainOpen = FMath::Max(Seconds, 0.05f);
		CurtainWait = 0.f;
		CurtainSeen = 0;
		PC->PlayerCameraManager->StartCameraFade(1.f, 1.f, 0.05f, FLinearColor::Black, false, true);
		return;
	}
	PC->PlayerCameraManager->StartCameraFade(From, To, Seconds, FLinearColor::Black, false, To > 0.f);
}

void AA9ExpeditionController::TickCurtain(float Dt)
{
	if (CurtainOpen <= 0.f) { return; }
	CurtainWait += Dt;
	IStreamingManager& Stream = IStreamingManager::Get();
	const int32 Want = Stream.GetNumWantingResources();
	CurtainSeen = Want > 0 ? 0 : CurtainSeen + 1;      // art arda kaç karedir bekleyen doku yok (motorun sayaç kimliği bazı açılışlarda hiç artmıyor, perde boşuna sonuna dek kalıyordu)
	if (CurtainWait < 1.5f && (CurtainWait < 0.45f || CurtainSeen < 12)) { return; }
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Perde: %.2f sn beklendi, bekleyen doku %d"), CurtainWait, Want);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, CurtainOpen, FLinearColor::Black, false, false); }
	CurtainOpen = 0.f;
}

void AA9ExpeditionController::AutoShot(float Seconds)
{
	if (!UA9CinematicDirector::IsEnabled() || (bCinematic && !bShotAuto)) { return; }
	ShotUntil = Clock + Seconds;
	if (!bShotAuto) { bShotAuto = true; SetCinematicView(true); }
}

// ---------------------------------------------------------------------------
// Kurulum
// ---------------------------------------------------------------------------

/** Sınama: sahnedeki bütün yönlü ışıkların ve en büyük gölge düşürenlerin hâli (a9.GunesDurum). */
static FAutoConsoleCommandWithWorld CmdSunState(TEXT("a9.GunesDurum"), TEXT("Yönlü ışıkları ve gölge düşüren dev parçaları yazar."), FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
{
	for (TObjectIterator<UDirectionalLightComponent> It; It; ++It)
	{
		if (It->GetWorld() != World) { continue; }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] GUNES %s gorunur %d siddet %.0f golge %d dinamik %d hareketli %d kademe %d uzaklik %.0f yon %s kanal %d%d temas %.3f egim %.2f"), *It->GetPathName(), It->IsVisible() ? 1 : 0, It->Intensity, It->CastShadows ? 1 : 0, It->CastDynamicShadows ? 1 : 0, It->Mobility == EComponentMobility::Movable ? 1 : 0, static_cast<int32>(It->DynamicShadowCascades), It->DynamicShadowDistanceMovableLight, *It->GetForwardVector().ToString(), It->LightingChannels.bChannel0 ? 1 : 0, It->LightingChannels.bChannel1 ? 1 : 0, It->ContactShadowLength, It->ShadowBias);
	}
	for (TObjectIterator<UPrimitiveComponent> It; It; ++It)
	{
		if (It->GetWorld() != World || !It->IsRegistered() || !It->IsVisible() || !It->CastShadow || It->Bounds.SphereRadius < 40000.0) { continue; }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] DEV GOLGE %s yaricap %.0f m yer %s"), *It->GetPathName(), It->Bounds.SphereRadius * 0.01, *It->Bounds.Origin.ToString());
	}
}));

/** Sınama: güneşin gölge ayarını tek tek değiştirir (a9.GolgeSina 0 geri, 1 uzak 400 m, 2 tek kademe, 3 düz dağılım, 4 bütün kanallar, 5 yakın 40 m). */
static FAutoConsoleCommandWithWorldAndArgs CmdSunTest(TEXT("a9.GolgeSina"), TEXT("Güneşin gölge ayarını sınar."), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	const int32 K = Args.Num() ? FCString::Atoi(*Args[0]) : 0;
	const APlayerCameraManager* Eye = World->GetFirstPlayerController() ? World->GetFirstPlayerController()->PlayerCameraManager : nullptr;
	if (K == 6)                                       // haritanın güneşi yerine aynı yönde, varsayılan ayarlı yepyeni bir güneş
	{
		FTransform T;
		for (TObjectIterator<UDirectionalLightComponent> It; It; ++It) { if (It->GetWorld() == World && It->CastShadows) { T = It->GetComponentTransform(); It->SetVisibility(false); } }
		if (ADirectionalLight* L = World->SpawnActor<ADirectionalLight>(T.GetLocation(), T.Rotator())) { L->SetMobility(EComponentMobility::Movable); L->GetLightComponent()->SetIntensity(75000.f); L->GetLightComponent()->SetLightingChannels(true, true, true); }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] GOLGE SINAMA 6: yeni güneş"));
		return;
	}
	if (K == 7 && Eye)                                // bakılan yerde motorun kendi küpü: gölge düşürüyor mu?
	{
		FVector F = Eye->GetCameraRotation().Vector(); F.Z = 0.0;
		for (int32 i = 0; i < 2; ++i)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(const_cast<APlayerCameraManager*>(Eye));
			C->SetMobility(EComponentMobility::Movable);
			C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, i ? TEXT("/Engine/BasicShapes/Plane") : TEXT("/Engine/BasicShapes/Cube")));
			C->SetLightingChannels(true, true, true);
			C->RegisterComponentWithWorld(World);
			C->SetWorldTransform(FTransform(FQuat::Identity, Eye->GetCameraLocation() + F.GetSafeNormal() * 600.0 - FVector(0.0, 0.0, i ? 140.0 : 60.0), i ? FVector(8.0) : FVector(1.0)));
		}
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] GOLGE SINAMA 7: küp ve düzlem"));
		return;
	}
	for (TObjectIterator<UDirectionalLightComponent> It; It; ++It)
	{
		if (It->GetWorld() != World || !It->CastShadows) { continue; }
		It->DynamicShadowDistanceMovableLight = K == 1 ? 40000.f : K == 5 ? 4000.f : 11000.f;
		It->DynamicShadowCascades = K == 2 ? 1 : 3;
		It->CascadeDistributionExponent = K == 3 ? 1.f : 3.f;
		It->SetLightingChannels(true, K == 4, K == 4);
		It->MarkRenderStateDirty();
	}
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] GOLGE SINAMA %d"), K);
}));

// Haritanın güneşi Ay için 12 derecede durur. Üste bu açı zemini neredeyse hiç aydınlatmaz, bu yüzden hiçbir şeyin yerde gölgesi görünmezdi.
// Rampada güneş gerçek bir sabah yüksekliğindedir; tırmanış sırasında yavaşça uzaydaki yerine döner (gökteki güneş, ışık ve gölge hep aynı yöndedir).
void AA9ExpeditionController::AimSun()
{
	UDirectionalLightComponent* Sun = Cast<UDirectionalLightComponent>(SunLight.Get());
	if (!Sun) { return; }
	const float Aim = (AtHome() || AtTown()) && CVarBaseSun.GetValueOnGameThread() > 0.f ? TownNoon() ? 56.f : FMath::Lerp(11.f, 1.5f, HomeHour()) : CVarBaseSun.GetValueOnGameThread();      // evde akşamdır: güneş alçakta
	// Bölgeler bitişik olduğu için güneş zıplamaz: yeni yerine bir dakikada kayar.
	SunHigh = SunHigh < 0.f || Phase > EA9ExPhase::Preflight || SunHighSet <= 0 ? Aim : FMath::FInterpConstantTo(SunHigh, Aim, GetWorld()->GetDeltaSeconds(), 0.8f);
	SunHighSet = bWalk ? 1 : 0;
	const float High = SunHigh;
	const double Low = Phase <= EA9ExPhase::Ascent && High > 0.f ? 1.0 - FMath::SmoothStep(3000.0, 90000.0, Sim.EarthAltitude()) : 0.0;
	const FVector Pad = FRotator(High, SunHome.Rotation().Yaw, 0.0).Vector();
	const FVector New = FMath::Lerp(SunHome, Pad, Low).GetSafeNormal();
	if (!New.Equals(SunL, 1.e-4)) { SunL = New; }
	if (AActor* Lamp = Sun->GetOwner(); Lamp && FVector::DotProduct(Lamp->GetActorForwardVector(), -SunL) < 1.0 - 1.e-7) { Lamp->SetActorRotation((-SunL).Rotation()); }
	const bool bFoot = Low > 0.99 && bWalk;
	if (bFoot != bSunNear)      // yürürken gölge haritası yakına toplanır: ayak, tekerlek ve korkuluk gölgesi keskin
	{
		bSunNear = bFoot;
		Sun->SetDynamicShadowDistanceMovableLight(bFoot ? 11000.f : SunShadowFar);
		Sun->ContactShadowLength = bFoot ? 0.035f : SunContact;
		Sun->MarkRenderStateDirty();
	}
}

void AA9ExpeditionController::BuildStage()
{
	Params = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Aether9/EarthReturn/Data/MPC_EarthReturn.MPC_EarthReturn"));
	double Best = -1.0;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		const ULightComponent* L = It->GetLightComponent();
		if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; SunL = -L->GetForwardVector(); SunLight = It->GetLightComponent(); }
	}
	FPostProcessSettings& PP = Camera->PostProcessSettings;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.22f;
	Camera->PostProcessBlendWeight = 1.f;
	RocketLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Roket"));
	CabinRocketLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_RoketKabin"));
	EngineLoop = AddLoop(TEXT("/Game/_Project/Audio/A9/SW_A9_InisMotoru"));
	ShoreLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kiyi"));
	SunHome = SunL;
	if (SunLight.IsValid()) { if (const UDirectionalLightComponent* D = Cast<UDirectionalLightComponent>(SunLight.Get())) { SunShadowFar = D->DynamicShadowDistanceMovableLight; SunContact = D->ContactShadowLength; } SunFull = SunLight->Intensity; SunTint = SunLight->GetLightColor(); }
	RattleLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Takirti"));
	AirLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Hava"));
	PogoLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Yaylanma"));
	VentLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Buhar"));
	RainLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Yagmur"));
	Rain = AddMesh(TEXT("/Engine/BasicShapes/Sphere"), Root, FTransform::Identity, false);
	Rain->SetUsingAbsoluteLocation(true); Rain->SetUsingAbsoluteRotation(true); Rain->SetUsingAbsoluteScale(true);
	Rain->SetWorldScale3D(FVector(1.2));
	Rain->SetTranslucentSortPriority(20);
	Rain->SetVisibility(false);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *Asset(FString(ExRoot) + TEXT("Materials/M_EX_Yagis")), nullptr, LOAD_NoWarn | LOAD_Quiet)) { RainMID = UMaterialInstanceDynamic::Create(M, this); Rain->SetMaterial(0, RainMID); }
	Pane = AddMesh(TEXT("/Engine/BasicShapes/Plane"), Root, FTransform::Identity, false);
	Pane->SetUsingAbsoluteLocation(true); Pane->SetUsingAbsoluteRotation(true); Pane->SetUsingAbsoluteScale(true);
	Pane->SetVisibility(false);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *Asset(FString(ExRoot) + TEXT("Materials/M_EX_CamIzi")), nullptr, LOAD_NoWarn | LOAD_Quiet)) { PaneMID = UMaterialInstanceDynamic::Create(M, this); Pane->SetMaterial(0, PaneMID); }
	bSnow = FMath::FRand() < 0.4f;
	bCharged = !bSnow && FMath::FRand() < 0.35f;
	Wet = FMath::FRandRange(0.75f, 1.f);
	for (int32 i = 0; i < 3; ++i)
	{
		UStaticMeshComponent* K = AddMesh(TEXT("/Engine/BasicShapes/Plane"), Root, FTransform::Identity, false);
		K->SetUsingAbsoluteLocation(true); K->SetUsingAbsoluteRotation(true); K->SetUsingAbsoluteScale(true);
		K->SetVisibility(false);
		UMaterialInstanceDynamic* M = nullptr;
		if (UMaterialInterface* B = LoadObject<UMaterialInterface>(nullptr, *Asset(FString(ExRoot) + TEXT("Materials/M_EX_AlevKart")), nullptr, LOAD_NoWarn | LOAD_Quiet)) { M = UMaterialInstanceDynamic::Create(B, this); M->SetScalarParameterValue(TEXT("Tur"), static_cast<float>(i)); K->SetMaterial(0, M); }
		Cards.Add(K); CardMIDs.Add(M);
	}
	// Alev bir küpün içinde ışın yürütmeyle çizilir (M_EX_AlevHacim): kenarı, düz kesiği yoktur.
	UMaterialInterface* Fire = LoadObject<UMaterialInterface>(nullptr, *Asset(FString(ExRoot) + TEXT("Materials/M_EX_AlevHacim")), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Fire) { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK VARLIK: M_EX_AlevHacim")); }
	Flame = AddMesh(TEXT("/Engine/BasicShapes/Cube"), Stack, FTransform::Identity, false);
	Plume = AddMesh(TEXT("/Engine/BasicShapes/Cube"), Stack, FTransform::Identity, false);
	FlameMID = Fire ? Flame->CreateDynamicMaterialInstance(0, Fire) : nullptr;      // malzeme yoksa kutu gösterilmez
	PlumeMID = Fire ? Plume->CreateDynamicMaterialInstance(0, Fire) : nullptr;
	Flame->SetVisibility(false);
	Plume->SetVisibility(false);
	Stack->SetWorldLocation(Stage);
}

void AA9ExpeditionController::EnterSpace()
{
	if (bSpace) { return; }
	bSpace = true;
	// Kalkıştan geçerken araç evine döner; kabin orada kalır, dışarısı bu sahnedir.
	if (UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetHeld(false); Story->SetEnabled(false); }
	if (Craft.IsValid()) { Craft->SetActorTransform(CraftHome, false, nullptr, ETeleportType::TeleportPhysics); }
	Dome = AddMesh(TEXT("/Engine/BasicShapes/Sphere"), Root, FTransform::Identity, false);
	Dome->SetUsingAbsoluteLocation(true); Dome->SetUsingAbsoluteRotation(true); Dome->SetUsingAbsoluteScale(true);
	Dome->SetWorldScale3D(FVector(80000.0));
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthReturn/Materials/Master/M_ER_AtmosphereDome.M_ER_AtmosphereDome"))) { DomeMID = UMaterialInstanceDynamic::Create(M, this); Dome->SetMaterial(0, DomeMID); }
	Moon = AddMesh(TEXT("/Game/_Project/Orbit/SM_A9_Ay_Kure"), Root, FTransform::Identity, false);
	Moon->SetUsingAbsoluteLocation(true); Moon->SetUsingAbsoluteRotation(true); Moon->SetUsingAbsoluteScale(true);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Orbit/M_A9_Ay_Yorunge.M_A9_Ay_Yorunge"))) { MoonMID = UMaterialInstanceDynamic::Create(M, this); Moon->SetMaterial(0, MoonMID); }
	FPostProcessSettings& PP = Camera->PostProcessSettings;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 14.2f;
	PP.bOverride_AutoExposureBias = true; PP.AutoExposureBias = 0.f;
	for (const TCHAR* N : { TEXT("Plasma"), TEXT("Dark"), TEXT("Downwash") }) { SetParam(N, 0.f); }
	SetParam(TEXT("SplashTime"), -1.f);
	HideWorld(true);
	if (Phase == EA9ExPhase::LunarAscent) { BuildCruise(false); }
}

void AA9ExpeditionController::HideWorld(bool bHide)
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

void AA9ExpeditionController::HoldCraft()
{
	ASpacecraftActor* C = Craft.Get();
	if (!C) { return; }
	C->SetThrottleLever(0.f);
	if (USpacecraftFlightComponent* Fl = C->GetFlightComponent()) { Fl->SetHold(USpacecraftFlightComponent::EHold::Full); }
	if (UPrimitiveComponent* R = Cast<UPrimitiveComponent>(C->GetRootComponent()))
	{
		R->SetPhysicsLinearVelocity(FVector::ZeroVector);
		R->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	if (Phase == EA9ExPhase::LunarAscent && bBurning && !bSpace)
	{
		// Gerçek arazinin üstünde yükselir: kabin, pencere ve dış görünüm aynı araçtır.
		const FVector Fwd = FRotator(0.0, CraftHome.Rotator().Yaw, 0.0).Vector();
		const FVector P = CraftHome.GetLocation() + Fwd * Lunar.DownrangeM * 100.0 + FVector(0, 0, Lunar.AltitudeM * 100.0);
		const double Tilt = 90.0 - FMath::RadiansToDegrees(Lunar.Pitch);
		const FQuat Over(FVector::CrossProduct(FVector::UpVector, Fwd), FMath::DegreesToRadians(Tilt * FMath::Clamp((Lunar.Time - 10.0) / 6.0, 0.0, 1.0)));
		C->SetActorLocationAndRotation(P, Over * CraftHome.GetRotation(), false, nullptr, ETeleportType::TeleportPhysics);
		return;
	}
	if (FVector::DistSquared(C->GetActorLocation(), CraftHome.GetLocation()) > 2500.0 || C->GetActorQuat().AngularDistance(CraftHome.GetRotation()) > 0.03f)
	{
		C->SetActorTransform(CraftHome, false, nullptr, ETeleportType::TeleportPhysics);
	}
}

// Cape Halcyon, 9 numaralı fırlatma alanı (Tools/a9_hal_mesh.py). Kurgusal yer; ölçüler metre, merkez rampa.
void AA9ExpeditionController::BuildHalcyon()
{
	auto Mesh = [](const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *Asset(FString(EdMesh) + TEXT("SM_US_") + N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	auto Put = [&](const TCHAR* N, double X, double Y, double Z, double Yaw = 0.0, bool bShadow = false) -> UStaticMeshComponent*
	{
		return Mesh(N) ? AddMesh(FString(EdMesh) + TEXT("SM_US_") + N, Site, FTransform(FRotator(0.0, Yaw, 0.0), FVector(X, Y, Z) * 100.0), bShadow) : nullptr;
	};
	Put(TEXT("KuleEk"), 0, 0, 0, 0, true);
	Umbilicals = Put(TEXT("Kollar"), 16.5, 0, 0, 0, true);
	Put(TEXT("TankLox"), 0, 0, 0); Put(TEXT("TankLh2"), 0, 0, 0);
	Put(TEXT("Trafo"), -360, -190, 0, 90); Put(TEXT("Siginak"), -365, 185, 0, -27); Put(TEXT("Siginak"), 150, -400, 0, 111);
	Put(TEXT("MontajYazi"), -5400, 330, 0, 90);
	// Çevre çiti 440 m'de. Taşıyıcı yolu (|y| < 22) ve ana yol (y = 0,35x + 60) açık kalır.
	constexpr double Fence = 440.0, GateY = 60.0 - 0.35 * Fence;
	Put(TEXT("Kapi"), -Fence, GateY, 0);
	auto Many = [&](const TCHAR* N, const TArray<FTransform>& T, float Far)
	{
		UStaticMesh* M = Mesh(N);
		if (!M) { return; }
		UHierarchicalInstancedStaticMeshComponent* H = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
		H->SetMobility(EComponentMobility::Movable);
		H->SetStaticMesh(M);
		H->SetupAttachment(Site);
		H->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		H->SetCastShadow(false);
		H->SetCullDistances(static_cast<int32>(Far * 80.f), static_cast<int32>(Far * 100.f));
		H->RegisterComponent();
		H->AddInstances(T, false);
	};
	TArray<FTransform> T;
	for (int32 Side = 0; Side < 4; ++Side)
	{
		const FRotator R(0.0, Side * 90.0, 0.0);
		for (double A = -Fence + 6.0; A < Fence; A += 12.0)
		{
			const FVector P = R.RotateVector(FVector(A, Fence, 0.0));
			if (P.X < -Fence + 1.0 && (FMath::Abs(P.Y) < 28.0 || FMath::Abs(P.Y - GateY) < 12.5)) { continue; }
			// Kasaba ve ev yolu rampa çitinin eski yerinden geçer (tek parça Dünya): üssün kuzey kapısından ötede çit yoktur.
			const FVector2D InBase = (FVector2D(P.X, P.Y) - FVector2D(57.0, 325.0)).GetRotated(-260.0);
			if (-InBase.Y > 186.0) { continue; }
			T.Add(FTransform(R, P * 100.0));
		}
	}
	Many(TEXT("Cit"), T, 700.f);
	T.Reset();
	for (int32 i = 0; i < 4; ++i)
	{
		const double Sx = i & 1 ? 1 : -1, Sy = i & 2 ? 1 : -1;
		T.Add(FTransform(FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(-Sy, -Sx)), 0.0), FVector(Sx * 98, Sy * 92, 12) * 100.0));
	}
	Many(TEXT("Isik"), T, 9000.f);
	T.Reset();
	const FVector Road = FVector(-1.0, -0.35, 0.0).GetSafeNormal();
	for (int32 i = 0; i < 22; ++i) { T.Add(FTransform(FRotator(0.0, Road.Rotation().Yaw, 0.0), (FVector(-Fence - 12.0, GateY + 14.0, 0.0) + Road * 45.0 * i) * 100.0)); }
	Many(TEXT("Direk"), T, 2500.f);
}

namespace
{
#include "A9PadGround.inl"
	/** Rampanın çevresindeki arazinin yüksekliği, m (saha ekseni). Izgaranın dışı düzdür. */
	double PadUp(double X, double Y)
	{
		const double U = X / PadGroundStep + PadGroundN / 2, W = Y / PadGroundStep + PadGroundN / 2;
		if (U < 0.0 || W < 0.0 || U >= PadGroundN - 1.001 || W >= PadGroundN - 1.001) { return 0.0; }
		const int32 i = static_cast<int32>(U), j = static_cast<int32>(W);
		return FMath::BiLerp<double>(PadGround[j][i], PadGround[j][i + 1], PadGround[j + 1][i], PadGround[j + 1][i + 1], U - i, W - j);
	}
}

void AA9ExpeditionController::BuildSite()
{
	auto Put = [this](const TCHAR* N, double X, double Y, double Z, double Yaw = 0.0, bool bShadow = true, double Scale = 1.0)
	{
		const bool bNew = CVarOldVehicles.GetValueOnGameThread() == 0 && FCString::Strcmp(N, TEXT("Minibus")) == 0;
		return AddMesh((bNew ? FString(AvMesh) : FString(EdMesh) + TEXT("SM_ED_")) + N, Site, FTransform(FRotator(0.0, Yaw, 0.0), FVector(X, Y, Z) * 100.0, FVector(Scale)), bShadow);
	};
	UStaticMeshComponent* Land = Put(TEXT("Zemin"), 0, 0, 0, 0, false);
	// Göl gerçek bir çukurdur: arazinin göl dikdörtgeni kesilmiş hali (Tools/a9_dv_gol.py). Yoksa asıl arazi durur.
	if (UStaticMesh* Cut = LoadObject<UStaticMesh>(nullptr, *Asset(FString(EdMesh) + TEXT("SM_ED_ZeminGol")), nullptr, LOAD_NoWarn | LOAD_Quiet)) { if (Land) { Land->SetStaticMesh(Cut); } }
	// Kol kapsül kapağının hizasındadır (önceden 6,4 m yukarıda, kaçış kulesinin yanında duruyordu).
	const FVector Hinge(0.245 * 5600.0, 0.12 * 5600.0, 12380.0);      // Y: modelin sağ elli çerçevesi Unreal'de aynalanır
	auto Near = [this](const TCHAR* N, USceneComponent* To, const FVector& At) -> UStaticMeshComponent*
	{
		const FString Path = FString(EdMesh) + TEXT("SM_KS_") + N;
		return LoadObject<UStaticMesh>(nullptr, *Asset(Path), nullptr, LOAD_NoWarn | LOAD_Quiet) ? AddMesh(Path, To, FTransform(At)) : nullptr;
	};
	// Kule: kolun girişindeki çaprazlar kaldırılmış, levha korkulukları boruya çevrilmiş hali (Tools/a9_kule_kapi.py). Yoksa asıl kule.
	if (!Near(TEXT("Kule"), Site, FVector(0.0, 0.0, 1200.0))) { Put(TEXT("Kule"), 0, 0, 12); }
	Arm = Near(TEXT("KolDis"), Site, Hinge);
	if (!Arm) { Arm = Put(TEXT("Kol"), Hinge.X * 0.01, Hinge.Y * 0.01, Hinge.Z * 0.01); }
	WalkParts[0] = Near(TEXT("Rampa"), Site, FVector::ZeroVector);
	WalkParts[1] = Near(TEXT("Kabin"), Site, FVector(1350.0, 1220.0, 2850.0));
	WalkParts[2] = Near(TEXT("Kol"), Arm, FVector::ZeroVector);
	Put(TEXT("Montaj"), -5400, 330, 0, 90, false);
	Put(TEXT("Kontrol"), -5150, -260, 0, 0, false);
	Put(TEXT("Paletli"), -900, 0, 0);
	Put(TEXT("SuKulesi"), -150, -230, 0);
	BuildHalcyon();
	// Geri çekilmiş yer araçları: kalkışta rampada kimse kalmaz, araçlar çevre yolundadır.
	Put(TEXT("Itfaiye"), -285, 96, 0, 70); Put(TEXT("Itfaiye"), -291, 76, 0, 75); Put(TEXT("Tanker"), 212, -214, 0, 130); Put(TEXT("Tanker"), 246, 262, 0, -140);
	Put(TEXT("Minibus"), -297, 40, 0, 88); Put(TEXT("Minibus"), -240, -180, 0, 40); Put(TEXT("Vinc"), -205, -222, 0, 45); Put(TEXT("Vinc"), 120, 276, 0, 200); Put(TEXT("Minibus"), -520, 34, 0, 0); Put(TEXT("Tanker"), -640, -33, 0, 180);

	// Bitki örtüsü: Florida kıyısı (saban palmiyesi, çam, saz). Rampanın yakınında ağaç durmaz; ağaçlar çevre yolunun dışındadır.
	FRandomStream Rng(39);
	struct FPlant { const TCHAR* Name; int32 Count; double Near, Span; float Small, Large; bool bTree; };
	static const FPlant Plants[] = {
		{ TEXT("Sabal1"), 170, 205, 620, 0.8f, 1.25f, false }, { TEXT("Sabal2"), 210, 205, 620, 0.8f, 1.3f, false }, { TEXT("Sabal3"), 210, 205, 620, 0.8f, 1.4f, false },
		{ TEXT("Cali1"), 230, 205, 560, 0.8f, 1.4f, false }, { TEXT("Cali2"), 230, 205, 560, 0.8f, 1.4f, false }, { TEXT("Cali3"), 230, 205, 560, 0.8f, 1.4f, false }, { TEXT("Cali4"), 210, 215, 560, 0.8f, 1.4f, false }, { TEXT("Cali5"), 210, 215, 560, 0.8f, 1.4f, false }, { TEXT("Cicek1"), 90, 205, 300, 0.8f, 1.3f, false }, { TEXT("Cicek2"), 80, 205, 300, 0.8f, 1.2f, false }, { TEXT("Ot1"), 260, 205, 330, 0.8f, 1.4f, false }, { TEXT("Ot2"), 260, 205, 330, 0.8f, 1.4f, false },
		{ TEXT("Yulaf1"), 190, 205, 420, 0.8f, 1.2f, false }, { TEXT("Yulaf2"), 220, 205, 420, 0.8f, 1.2f, false }, { TEXT("Yulaf3"), 220, 205, 420, 0.8f, 1.3f, false }, { TEXT("Yulaf4"), 260, 205, 420, 0.8f, 1.5f, false },
		{ TEXT("Cam1"), 70, 470, 700, 0.8f, 1.15f, true }, { TEXT("Cam2"), 80, 450, 700, 0.8f, 1.2f, true }, { TEXT("Cam3"), 60, 440, 700, 0.8f, 1.2f, true }, { TEXT("Cam4"), 40, 420, 600, 0.8f, 1.2f, true },
		{ TEXT("Palm1"), 60, 430, 700, 0.8f, 1.15f, true }, { TEXT("Palm2"), 50, 430, 700, 0.8f, 1.15f, true }, { TEXT("Palm3"), 50, 420, 600, 0.8f, 1.2f, true }, { TEXT("Palm4"), 60, 400, 600, 0.8f, 1.3f, true } };
	// Tünel ağzının çevresinde elle dikilenler (tünel ekseni, metre): x çıkış yönü, y sol.
	struct FSpot { const TCHAR* Name; double X, Y; float Size; };
	static const FSpot Spots[] = {
		{ TEXT("Palm1"), 27.5, 14.5, 0.95f }, { TEXT("Palm2"), 31.0, 18.5, 1.0f }, { TEXT("Palm3"), 22.0, 13.5, 0.9f }, { TEXT("Cam2"), 40.0, -34.0, 1.0f }, { TEXT("Cam1"), 53.6, -38.0, 1.0f }, { TEXT("Cam4"), 29.0, -18.5, 1.0f }, { TEXT("Palm4"), 8.0, -8.5, 0.9f },
		{ TEXT("Palm1"), 58, 87.4, 0.80f },
		{ TEXT("Palm2"), 64, 87.4, 0.85f },
		{ TEXT("Palm3"), 70, 87.4, 0.80f },
		{ TEXT("Palm2"), 54.5, 14, 0.95f },
		{ TEXT("Palm1"), 54.6, 38, 0.95f },
		{ TEXT("Palm3"), 41.0, 74.5, 0.90f },
		{ TEXT("Palm1"), 41.2, 96.2, 0.90f },
		{ TEXT("Palm2"), 41.0, 116.4, 0.95f },
		{ TEXT("Palm3"), 41.2, 136.3, 0.90f },
		{ TEXT("Palm1"), 53.6, 126, 0.95f },
		{ TEXT("Palm2"), 53.4, 164, 1.00f },
		{ TEXT("Palm3"), 41.6, 166, 0.95f },
		{ TEXT("Cali1"), 33.5, 73.6, 0.80f },
		{ TEXT("Cali3"), 38.2, 77.0, 0.60f },
		{ TEXT("Cali2"), 38.0, 86.5, 0.55f },
		{ TEXT("Cicek1"), 38.4, 80.2, 0.70f },
		{ TEXT("Cicek2"), 38.2, 99.2, 0.70f },
		{ TEXT("Cali3"), 38.1, 106.4, 0.55f },
		{ TEXT("Cicek1"), 38.3, 120.6, 0.70f },
		{ TEXT("Cali2"), 38.2, 127.0, 0.55f },
		{ TEXT("Cali1"), 38.0, 139.4, 0.55f },
		{ TEXT("Cicek2"), 38.4, 146.0, 0.70f },
		{ TEXT("Sabal1"), 54.5, 24, 0.90f },
		{ TEXT("Sabal2"), 55.5, 34, 0.90f },
		{ TEXT("Cicek2"), 57.5, 30.5, 0.80f },
		{ TEXT("Cali3"), 87.5, 85.4, 0.50f },
		{ TEXT("Cali2"), 72.0, 86.4, 0.50f },
		{ TEXT("Cali1"), 98.5, 50, 0.90f },
		{ TEXT("Cali4"), 98.6, 62, 0.90f },
		{ TEXT("Cali2"), 98.4, 75, 0.90f },
		{ TEXT("Cam3"), 100.5, 40, 0.90f },
		{ TEXT("Cam2"), 101, 94, 0.95f },
		{ TEXT("Yulaf1"), 56, 7.4, 0.70f },
		{ TEXT("Yulaf3"), 66, 8.0, 0.70f },
		{ TEXT("Yulaf2"), 79, 7.6, 0.70f },
		{ TEXT("Ot2"), 92, 8.2, 0.90f },
		{ TEXT("Ot1"), 105, 7.8, 0.90f },
		{ TEXT("Yulaf4"), 114, 8.0, 0.80f },
		{ TEXT("Ot2"), 59, -33.6, 0.90f },
		{ TEXT("Yulaf2"), 79, -33.8, 0.80f },
		{ TEXT("Sabal3"), 55, -9.5, 0.80f },
		{ TEXT("Cali5"), 90.8, -9.4, 0.80f },
		{ TEXT("Palm2"), 39.5, -10.5, 0.90f },
		{ TEXT("Sabal1"), 31.5, 8.6, 0.90f },
		{ TEXT("Cali3"), 37.5, 9.2, 0.80f },
		{ TEXT("Yulaf1"), 41.5, 8.0, 0.70f },
		{ TEXT("Cicek2"), 8.2, 5.6, 0.9f }, { TEXT("Cicek1"), 11.6, 7.0, 0.9f }, { TEXT("Cicek2"), 9.6, -6.6, 0.8f }, { TEXT("Cicek1"), 24.0, -7.4, 1.0f }, { TEXT("Cicek1"), 13.6, 9.4, 1.0f }, { TEXT("Cali1"), 26.5, 13.0, 1.0f }, { TEXT("Cali3"), 27.6, -13.0, 1.0f }, { TEXT("Cali2"), 4.2, 9.2, 0.9f }, { TEXT("Cali4"), 31.0, -16.0, 1.0f }, { TEXT("Cali5"), 15.5, 11.6, 0.9f }, { TEXT("Cali2"), 17.0, -8.6, 0.9f }, { TEXT("Cali4"), 38.5, 14.0, 1.0f }, { TEXT("Ot1"), 12.4, 5.9, 0.9f }, { TEXT("Ot2"), 18.0, -7.0, 0.9f }, { TEXT("Ot2"), 6.6, 6.0, 0.9f }, { TEXT("Ot1"), 28.0, 5.6, 1.0f }, { TEXT("Ot2"), 30.0, -5.8, 1.0f },
		{ TEXT("Sabal1"), 10.5, 9.5, 0.9f }, { TEXT("Sabal2"), 6.5, 7.6, 0.9f }, { TEXT("Sabal3"), 13.5, -7.2, 1.0f }, { TEXT("Sabal2"), 23.6, -9.0, 1.0f }, { TEXT("Sabal1"), 27.0, 10.8, 1.0f }, { TEXT("Yulaf1"), 5.0, -6.4, 0.9f }, { TEXT("Yulaf2"), 17.5, -6.0, 0.9f }, { TEXT("Yulaf1"), 23.8, 5.9, 0.8f }, { TEXT("Yulaf3"), 11.0, -5.4, 0.9f }, { TEXT("Yulaf3"), 9.0, 6.2, 0.9f }, { TEXT("Yulaf4"), 20.5, -5.2, 1.0f }, { TEXT("Yulaf4"), 7.0, -5.0, 1.0f }, { TEXT("Yulaf2"), 26.8, -6.6, 1.0f } };
	const FVector2D MouthAt(57.0, 325.0);
	{
		// A-9 montaj hangarı: çevre yolunun dışında, büyük kapısı tünele ve rampaya bakar.
		const FVector2D At = MouthAt + FVector2D(520.0, -300.0).GetRotated(260.0), Face = MouthAt - At;
		AddMesh(FString(EdMesh) + TEXT("SM_DV_Hangar"), Site, FTransform(FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(Face.Y, Face.X)), 0.0), FVector(At, 0.0) * 100.0), false);
	}
	{
		// Uzak yapılar (tünel ekseninden yer): su kulesi, trafo sahası, izleme çanağı.
		auto Place = [&](const TCHAR* Name, double X, double Y, double Z, double Yaw)
		{
			const FVector2D P = MouthAt + FVector2D(X, -Y).GetRotated(260.0);
			const FString Flat(Name);
			const bool bFlat = Flat == TEXT("Cayir") || Flat == TEXT("Yollar") || Flat == TEXT("Kir") || Flat.StartsWith(TEXT("Gol"));      // zemin gölge düşürmez, gölge alır
			return AddMesh(FString(EdMesh) + TEXT("SM_DV_") + Name, Site, FTransform(FRotator(0.0, 260.0 + Yaw, 0.0), FVector(P.X, P.Y, Z + A9Base::GroundUp(X, Y)) * 100.0), !bFlat);
		};
		// Üs mahalle mahalle kurulur; her yapı bir yola bağlıdır (Tools/a9_dv_yol.py). Z = 0,12: tünel yolunun zemini.
		Place(TEXT("Cayir"), 0.0, 0.0, 0.12, 0.0);
		Place(TEXT("Yollar"), 0.0, 0.0, 0.12, 0.0);
		Place(TEXT("Kir"), 0.0, 0.0, 0.12, 0.0);                                          // yağ, lastik izi, yaprak (Tools/a9_dv_kir.py)
		for (const TCHAR* N : { TEXT("GolZemin"), TEXT("GolIz"), TEXT("GolSu"), TEXT("GolEsya"), TEXT("GolBitki") }) { Place(N, 0.0, 0.0, 0.12, 0.0); }   // göl: caddenin güney ucu
		AddMesh(FString(EdMesh) + TEXT("SM_KB_SiloKapi"), Site, FTransform(FRotator(0.0, 350.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(150.0, -96.0).GetRotated(260.0)), 0.12 + A9Base::GroundUp(150.0, 96.0)) * 100.0), false);   // SILO-4'ün kapısı, yamaçta
		{
			// HANGAR B, araçların bakım hangarı: içi önceden hesaplı ışıkla görünür (kanal 1, güneş girmez), dışı üssün ışığındadır. +X ekseni tünelin +Y'sine bakar.
			const FTransform T(FRotator(0.0, 170.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(120.0, -34.0).GetRotated(260.0)), 0.12 + A9Base::GroundUp(120.0, 34.0)) * 100.0);
			for (const TCHAR* N : { TEXT("Kabuk"), TEXT("Demir"), TEXT("Huzme") }) { if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_BH_") + N, Site, T, false)) { C->SetLightingChannels(false, true, false); C->SetCastShadow(false); } }
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_BH_Dis"), Site, T, false)) { C->SetCastShadow(true); }
			AddMesh(FString(EdMesh) + TEXT("SM_BH_Arazi"), Site, FTransform(FRotator(0.0, 260.0, 0.0), FVector(MouthAt, 0.12) * 100.0), false);
			Place(TEXT("Vagon"), 125.5, 38.0, 0.13, -90.0);                     // bakımdaki iki araç; burnu kapıda ve burnu içeride
			const FVector2D VanSpot = MouthAt + FVector2D(116.6, -44.0).GetRotated(260.0);
			AddMesh(FString(EdMesh) + TEXT("SM_TN_Van"), Site, FTransform(FRotator(0.0, 350.0, 0.0), FVector(VanSpot, 0.13 + A9Base::GroundUp(116.6, 44.0)) * 100.0), true);
		}
		{
			// MOTOR HAVUZU GARAJI (Tools/a9_mh_garaj.py): güney bağlantı yolunun kenarı. İçi önceden hesaplı ışıkla görünür (kanal 1), kabuğu üssün ışığındadır ve gölgeyi o düşürür. Kapısı yoktur: araçla girilir.
			const FTransform T(FRotator(0.0, 260.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(A9Base::GarageX, -A9Base::GarageY).GetRotated(260.0)), 0.15) * 100.0);
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_MH_Oda"), Site, T, false)) { C->SetLightingChannels(false, true, false); C->SetCastShadow(false); C->SetCullDistance(14000.f); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_MH_Oda")); }
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_MH_Dis"), Site, T, false)) { C->SetCastShadow(true); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_MH_Dis")); }
		}
		{
			// Sahibin tabela paketi (Tools/a9_dv_tabela.py, a9_dv_tabela2.py): her levha gösterdiği yerde durur. Yaw 0: yüzü -Y'ye bakar; asılı olanların kolu +X'e uzar.
			struct FBoard { const TCHAR* Name; double X, Y, Z, Yaw; };
			const FBoard Boards[] = {
				{ TEXT("TbGarage"), 74.36, -38.75, 3.30, 90.0 }, { TEXT("TbNoSmoke"), 74.37, -42.60, 1.75, 90.0 }, { TEXT("TbFuel"), 74.37, -43.90, 3.15, 180.0 },   // garajın pompaya bakan yüzü
				{ TEXT("TbService"), 93.64, -38.75, 2.35, -90.0 },
				{ TEXT("TbStorage"), 110.0, 54.20, 3.20, 180.0 }, { TEXT("TbLoading"), 130.0, 54.20, 2.20, 180.0 }, { TEXT("TbDepot"), 105.80, 44.0, 2.90, 90.0 },   // Hangar B
				{ TEXT("TbOpen"), 36.03, 69.10, 2.75, 0.0 }, { TEXT("TbCoffee"), 36.03, 58.0, 2.80, 0.0 },               // yemekhane
				{ TEXT("TbLake"), 52.2, -76.0, 0.10, 0.0 } };                                                                                                             // göl yolu
			for (const FBoard& B : Boards)
			{
				if (UStaticMeshComponent* C = Place(B.Name, B.X, B.Y, B.Z, B.Yaw)) { C->SetCullDistance(11000.f); C->SetCastShadow(false); }
				else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_DV_%s"), B.Name); }
			}
		}
		if (UStaticMeshComponent* C = Place(TEXT("Cesme"), 101.0, 100.0, 0.10, 0.0)) { C->SetCullDistance(26000.f); }          // meydan fıskiyesi, görev kontrolün doğusunda (Tools/a9_dv_cesme.py)
		if (UStaticMeshComponent* C = Place(TEXT("CesmeSu"), 101.0, 100.0, 0.10, 0.0)) { C->SetCastShadow(false); C->SetCullDistance(16000.f); }
		Place(TEXT("Bahce"), 107.0, 74.0, 0.12, 0.0);                         // mola bahçesi: hangar kapısından ilk görülen renk (Tools/a9_dv_renk.py)
		Place(TEXT("Borular"), 109.0, 90.0, 0.12, 0.0);
		Place(TEXT("Durak"), 38.9, 50.0, 0.12, -90.0);                       // servis otobüsünün durağı (Tools/a9_dv_otobus.py)
		Place(TEXT("Hurda"), 60.5, 170.5, 0.10, 0.0);                       // şantiyenin söküntüsü, lojmanın arkasında
		{
			// Arşiv ofisinin cephesi (Tools/a9_of_dis.py): batı yüzünde, caddeye bakar; oda A9ExpeditionIndoor.cpp 3
			const FTransform T(FRotator(0.0, 260.0 - 180.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(58.9, -104.0).GetRotated(260.0)), 0.13) * 100.0);
			ArchiveFront = AddMesh(FString(EdMesh) + TEXT("SM_OF_Dis"), Site, T, false);
			if (ArchiveFront) { ArchiveFront->SetCastShadow(true); } else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_OF_Dis")); }
		}
		{
			// MAY'IN GARAJI (Tools/a9_mg_may_garaj.py): içi dışı tek parça, ışığı birlikte hesaplanmıştır. Kapısı helikopter pistine bakar.
			const FTransform T(FRotator(0.0, 80.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(A9Base::MayX, -A9Base::MayY).GetRotated(260.0)), 0.17) * 100.0);
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_MG_Oda"), Site, T, true)) { C->SetLightingChannels(false, true, false); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_MG_Oda")); }
		}
		ControlHouse = Place(TEXT("Kontrol"), 75.0, 104.0, 0.12, 0.0);                      // 2. görev kontrol: otoparkın karşısında
		Place(TEXT("Bayrak"), 88.5, 87.0, 12.0, -20.0);
		Place(TEXT("Iskele"), 72.0, 24.0, 0.10, 90.0);
		Place(TEXT("Trafo"), 68.0, -62.0, 0.08, 0.0);                        // 4. izleme istasyonu
		Place(TEXT("CanakTaban"), 92.0, -62.0, 0.0, 175.0);
		TrackNeck[0] = Place(TEXT("CanakBoyun"), 92.0, -62.0, 7.35, 0.0);
		TrackHead[0] = AddMesh(FString(EdMesh) + TEXT("SM_DV_Canak"), TrackNeck[0], FTransform(FVector(0.0, 0.0, 500.0)), false);
		Place(TEXT("OptikTaban"), 62.0, -42.0, 0.08, 20.0);
		TrackNeck[1] = Place(TEXT("OptikBoyun"), 62.0, -42.0, 4.20, 0.0);
		TrackHead[1] = AddMesh(FString(EdMesh) + TEXT("SM_DV_OptikBas"), TrackNeck[1], FTransform(FVector(0.0, 0.0, 115.0)), false);
		Place(TEXT("Romork"), 140.5, -33.0, 0.15, 90.0);                     // 5. yakıt sahası
		Place(TEXT("SuKulesi"), 170.0, -105.0, 0.0, 150.0);
		Place(TEXT("Paletli"), 275.0, 54.0, 0.0, 17.0);                      // rampa düzlüğü: çakıl yolu düz zemin ister
		UStaticMeshComponent* Pad = Place(TEXT("Pist"), 112.0, 145.0, 0.10, 0.0);   // 6. hava alanı
		WindSock = AddMesh(FString(EdMesh) + TEXT("SM_DV_Tulum"), Pad, FTransform(FVector(-1300.0, -1100.0, 630.0)), false);
		if (Pad)      // sahibin 26 Aralık kiti (Tools/a9_mk_kit.py): projektör direkleri ortaya bakar, yer ekipmanı kenarda bekler
		{
			AddMesh(FString(EdMesh) + TEXT("SM_HV_MkProjektor"), Pad, FTransform(FRotator(0.0, -43.0, 0.0), FVector(-17.0, -18.0, 0.05) * 100.0));
			AddMesh(FString(EdMesh) + TEXT("SM_HV_MkProjektor"), Pad, FTransform(FRotator(0.0, -249.0, 0.0), FVector(24.0, 9.0, 0.05) * 100.0));
			AddMesh(FString(EdMesh) + TEXT("SM_HV_MkPist"), Pad, FTransform(FRotator(0.0, 0.0, 0.0), FVector(-7.0, -14.5, 0.06) * 100.0));
			// bakım merdiveni; çekici ile azot arabası sürülür (A9ExpeditionWalk.cpp Rides 6)
			AddMesh(FString(EdMesh) + TEXT("SM_HV_MkMerdiven"), Pad, FTransform(FRotator(0.0, -65.0, 0.0), FVector(-14.5, 5.0, 0.06) * 100.0));
			// saha kiti (a9_mk_kit.py Cev): hoparlör direği, yolu kesen iki bariyer, park yeri taşları
			AddMesh(FString(EdMesh) + TEXT("SM_HV_MkSiren"), Pad, FTransform(FRotator(0.0, 25.0, 0.0), FVector(-17.5, 11.5, 0.02) * 100.0));
			AddMesh(FString(EdMesh) + TEXT("SM_HV_MkBariyer"), Pad, FTransform(FRotator(0.0, 80.0, 0.0), FVector(20.6, 3.4, 0.06) * 100.0));
			AddMesh(FString(EdMesh) + TEXT("SM_HV_MkBariyer"), Pad, FTransform(FRotator(0.0, 97.0, 0.0), FVector(20.9, 1.2, 0.06) * 100.0));
			for (int32 i = 0; i < 3; ++i) { AddMesh(FString(EdMesh) + TEXT("SM_HV_MkBeton"), Pad, FTransform(FRotator(0.0, 102.0, 0.0), FVector(19.2 + 0.1 * i, 7.6 + 2.6 * i, 0.06) * 100.0)); }
		}
		for (const double X : { 112.4, 127.6 })      // Hangar B'nin araç kapısı: iki sarı duba
		{
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_HV_MkDuba"), Site, FTransform(FRotator(0.0, 260.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(X, -55.2).GetRotated(260.0)), 0.12) * 100.0))) { C->SetCullDistance(16000.f); }
		}
		MessHouse = Place(TEXT("Postane"), 36.0, 62.0, 0.12, -90.0);                     // 7. kasaba
		Place(TEXT("Bayrak"), 38.4, 51.3, 9.0, -20.0);
		// Dört ev, dört boya ve kapı (Tools/a9_dv_mahalle.py, sahibin mimari paketi). Model yoksa eski ev durur.
		const TCHAR* Homes[] = { TEXT("EvA"), TEXT("EvC"), TEXT("EvB"), TEXT("EvD") };
		for (int32 i = 0; i < 4; ++i) { if (!Place(Homes[i], 36.2, 84.0 + 20.0 * i, 0.12, -90.0)) { Place(TEXT("Ev"), 36.2, 84.0 + 20.0 * i, 0.12, -90.0); } }
		// Evlerin önü: begonvil, çiçek tarhı, şemsiye ya da çamaşır ipi, bisikletler (Tools/a9_dv_evbahce.py). Uzaktan görülmez, çizilmez.
		for (int32 i = 0; i < 4; ++i) { if (UStaticMeshComponent* G = Place(i < 2 ? TEXT("EvBahceA") : TEXT("EvBahceB"), 36.2, 84.0 + 20.0 * i, 0.12, -90.0)) { G->SetCullDistance(13000.f); } }
		for (const FVector2D& R : { FVector2D(55.0, 137.0), FVector2D(97.7, 68.5) }) { if (UStaticMeshComponent* G = Place(TEXT("BisikletRaf"), R.X, R.Y, 0.12, 90.0)) { G->SetCullDistance(9000.f); } }
		DormHouse = Place(TEXT("Blok"), 57.0, 145.0, 0.12, 90.0);
		if (!DormHouse) { DormHouse = Place(TEXT("Lojman"), 57.0, 145.0, 0.12, 90.0); }
		{
			// Bar tabelası (Tools/a9_br_bar.py): lojmanın sokak yüzündeki kapının üstünde; oda A9ExpeditionIndoor.cpp 5
			const FTransform T(FRotator(0.0, 260.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(57.0, -156.49).GetRotated(260.0)), 0.12) * 100.0);
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_BA_Tabela"), Site, T, false)) { C->SetCullDistance(12000.f); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_BA_Tabela")); }
			// Elektrik atölyesinin kapısı (Tools/a9_el_parca.py): Hangar B'nin batı yüzü; oda A9ExpeditionIndoor.cpp 9
			const FTransform E(FRotator(0.0, 260.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(105.98, -47.0).GetRotated(260.0)), 0.12) * 100.0);
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_EL_Kapi"), Site, E, true)) { C->SetCullDistance(16000.f); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_EL_Kapi")); }
			// Bilgisayar odasının yangın kapısı (Tools/a9_bi_parca.py): kontrol binasının doğu yüzü; oda A9ExpeditionIndoor.cpp 10
			const FTransform B(FRotator(0.0, 80.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(93.20, -104.0).GetRotated(260.0)), 0.12) * 100.0);
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_BI_Kapi"), Site, B, true)) { C->SetCullDistance(16000.f); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_BI_Kapi")); }
			// Laboratuvarın kapısı (Tools/a9_la_parca.py): kontrol binasının kuzey yüzü; oda A9ExpeditionIndoor.cpp 11
			const FTransform N(FRotator(0.0, -10.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(80.0, -116.20).GetRotated(260.0)), 0.12) * 100.0);
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_LA_Kapi"), Site, N, true)) { C->SetCullDistance(16000.f); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_LA_Kapi")); }
			// Görev kontrol merkezinin kapısı (Tools/a9_gm_parca.py): kuzey yüzün batı ucu; oda A9ExpeditionIndoor.cpp 12
			const FTransform G(FRotator(0.0, -10.0, 0.0), FVector(FVector2D(MouthAt + FVector2D(68.0, -116.20).GetRotated(260.0)), 0.12) * 100.0);
			if (UStaticMeshComponent* C = AddMesh(FString(EdMesh) + TEXT("SM_GM_Kapi"), Site, G, true)) { C->SetCullDistance(16000.f); }
			else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] EKSIK MODEL: SM_GM_Kapi")); }
		}
		StopPassing();
		for (TObjectPtr<UStaticMeshComponent>& C : PassLamp) { if (C) { C->DestroyComponent(); C = nullptr; } }
		if (PassBeam) { PassBeam->DestroyComponent(); PassBeam = nullptr; }
		Patrol = Place(TEXT("Vagon"), 45.6, 120.0, 0.145, 90.0);
		if (UStaticMesh* CarMesh = LoadObject<UStaticMesh>(nullptr, *Asset(FString(EdMesh) + TEXT("SM_DV_Ahsap")), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			UHierarchicalInstancedStaticMeshComponent* Lot = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
			Lot->SetMobility(EComponentMobility::Movable);
			Lot->SetStaticMesh(CarMesh);
			Lot->SetNumCustomDataFloats(1);
			Lot->SetupAttachment(Site);
			Lot->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Lot->SetCastShadow(true);
			Lot->RegisterComponent();
			for (const A9Base::FCar& Car : A9Base::Cars())
			{
				const FVector2D P = MouthAt + FVector2D(Car.X, -Car.Y).GetRotated(260.0);
				const int32 At = Lot->AddInstance(FTransform(FRotator(0.0, 260.0 - Car.Yaw, 0.0), FVector(P.X, P.Y, 0.15) * 100.0));
				Lot->SetCustomDataValue(At, 0, static_cast<float>(Car.Paint), true);
			}
			const A9Base::FCar& Mine = A9Base::MarlowCar();
			const FVector2D MineAt = MouthAt + FVector2D(Mine.X, -Mine.Y).GetRotated(260.0);
			if (UStaticMeshComponent* Slip = AddMesh(FString(EdMesh) + TEXT("SM_DV_Not"), Site, FTransform(FRotator(0.0, 260.0 - Mine.Yaw, 0.0), FVector(MineAt, 0.15) * 100.0), false)) { Slip->SetCullDistance(2500.f); }
		}
		Cumulus = AddMesh(FString(EdMesh) + TEXT("SM_DV_Bulut"), Site, FTransform::Identity, false);
		if (Cumulus) { Cumulus->SetVisibility(false); }
		for (int32 i = 0; i < 11; ++i)
		{
			UStaticMeshComponent* Gull = AddMesh(FString(EdMesh) + TEXT("SM_DV_Marti"), Site, FTransform::Identity, false);
			Gull->SetCustomPrimitiveDataFloat(0, i * 0.37f);
			Gull->SetVisibility(false);
			Gulls.Add(Gull);
		}
	}
	for (const FPlant& Plant : Plants)
	{
		UStaticMesh* PlantMesh = LoadObject<UStaticMesh>(nullptr, *Asset(FString(EdMesh) + TEXT("SM_DV_") + Plant.Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!PlantMesh) { continue; }
		UHierarchicalInstancedStaticMeshComponent* H = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
		H->SetMobility(EComponentMobility::Movable);
		H->SetStaticMesh(PlantMesh);
		H->SetupAttachment(Site);
		H->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		H->SetCastShadow(Plant.bTree);
		if (!Plant.bTree) { H->SetCullDistances(45000, 80000); }
		H->RegisterComponent();
		TArray<FTransform> T;
		for (int32 i = 0; i < Plant.Count; ++i)
		{
			const double A = Rng.FRand() * UE_TWO_PI, D = Plant.Near + Plant.Span * FMath::Square(Rng.FRand());
			const double Yaw = Rng.FRand() * 360.0; const float Size = Rng.FRandRange(Plant.Small, Plant.Large);
			const FVector2D P(FMath::Cos(A) * D, FMath::Sin(A) * D);
			if (FMath::Abs(D - 300.0) < 9.0 || (P.X < 0.0 && FMath::Abs(P.Y) < (Plant.bTree ? 45.0 : 26.0))) { continue; }
			const FVector2D Q = (P - MouthAt).GetRotated(-260.0);      // çıkış tünelinin yeri
			if (Q.X > -62.0 && Q.X < 110.0 && FMath::Abs(Q.Y) < (Plant.bTree ? 50.0 : 26.0)) { continue; }
			if (FMath::Abs(Q.X - A9Base::MayX) < (Plant.bTree ? 9.0 : 5.6) && -Q.Y > A9Base::MayY - 13.5 && -Q.Y < A9Base::MayY + 6.0) { continue; }      // MAY'ın garajının yeri
{
				// Üssün içi bakımlıdır: ağaç ve yaban otu yolların, yapıların, otoparkın dışında kalır.
				const double X = Q.X, Y = -Q.Y, M = Plant.bTree ? 5.0 : 1.5;
				if (Y > 186.0 && X > -170.0 && X < 265.0) { continue; }                 // kasaba, ev yolu ve tarlalar burada
				auto Box = [&](double X0, double X1, double Y0, double Y1) { return X > X0 - M && X < X1 + M && Y > Y0 - M && Y < Y1 + M; };
				if (Box(141.0, 162.0, 88.0, 104.0) || Box(100.0, 140.0, 10.0, 60.0) || Box(42.5, 52.0, -75.0, 196.0) || Box(36.0, 132.0, -142.0, -70.0) || Box(52.0, 97.0, 4.0, 120.0) || Box(52.0, 98.0, -70.0, -2.0) || Box(95.0, 146.0, 119.0, 172.0) || Box(50.0, 138.0, 119.0, 134.0) || Box(94.0, 104.0, -54.0, 6.0) || Box(20.0, 43.0, 50.0, 158.0) || Box(52.0, 70.0, 128.0, 162.0) || Box(130.0, 168.0, -50.0, 0.0) || Box(-64.0, 200.0, -6.0, 8.0)) { continue; }
			}
			T.Add(FTransform(FRotator(0, Yaw, 0), FVector(P.X, P.Y, PadUp(P.X, P.Y)) * 100.0, FVector(Size)));   // x < -90: SILO-4 aşağıdadır, ağaç yüzeyde kalır
		}
		for (const FSpot& Spot : Spots)
		{
			if (FCString::Strcmp(Spot.Name, Plant.Name) != 0) { continue; }
			const FVector2D P = MouthAt + FVector2D(Spot.X, -Spot.Y).GetRotated(260.0);
			T.Add(FTransform(FRotator(0, Spot.X * 47.0, 0), FVector(P.X, P.Y, 0.08 + A9Base::GroundUp(Spot.X, Spot.Y)) * 100.0, FVector(Spot.Size)));
		}
		H->AddInstances(T, false);
	}

	Smoke = NewObject<UInstancedStaticMeshComponent>(this);
	Smoke->SetMobility(EComponentMobility::Movable);
	Smoke->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
	Smoke->SetNumCustomDataFloats(4);
	Smoke->SetupAttachment(Root);
	Smoke->SetUsingAbsoluteLocation(true); Smoke->SetUsingAbsoluteRotation(true);
	Smoke->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Smoke->SetCastShadow(false);
	Smoke->SetTranslucentSortPriority(5);
	SmokeMID = UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr, *Asset(FString(ExRoot) + TEXT("Materials/M_EX_Duman"))), this);
	SmokeMID->SetVectorParameterValue(TEXT("IsikYon"), FLinearColor(0.35f, 0.6f, 0.55f));
	Smoke->SetMaterial(0, SmokeMID);
	Smoke->RegisterComponent();
	Smoke->SetWorldLocation(Stage);
	Puffs.SetNum(MaxPuffs);
	for (int32 i = 0; i < MaxPuffs; ++i) { Smoke->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector(0.0001)), true); }

	Ice = NewObject<UInstancedStaticMeshComponent>(this);
	Ice->SetMobility(EComponentMobility::Movable);
	Ice->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
	Ice->SetupAttachment(Root);
	Ice->SetUsingAbsoluteLocation(true); Ice->SetUsingAbsoluteRotation(true);
	Ice->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Ice->SetCastShadow(false);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *Asset(TEXT("/Game/Aether9/EarthSide/Materials/M_ED_Buz")), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Ice->SetMaterial(0, M); }
	Ice->RegisterComponent();
	Ice->SetWorldLocation(Stage);
	Ices.SetNum(MaxIce);
	for (int32 i = 0; i < MaxIce; ++i) { Ice->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector(0.0001)), true); }
}

void AA9ExpeditionController::BuildRocket()
{
	if (RocketParts.Num() > 0) { return; }
	static const TCHAR* N[] = { TEXT("Kademe1"), TEXT("Kademe2"), TEXT("Kademe3"), TEXT("Adaptor"), TEXT("Gemi"), TEXT("KacisKulesi") };
	const bool bNew = CVarOldVehicles.GetValueOnGameThread() == 0;
	for (int32 i = 0; i < 6; ++i) { RocketParts.Add(AddMesh(bNew ? FString(AvMesh) + N[i] : FString(EdMesh) + TEXT("SM_ED_") + N[i], Stack, FTransform(FVector(0, 0, (PartZ[i] - PivotM) * 100.0)))); }
}

void AA9ExpeditionController::BuildCruise(bool bLander)
{
	for (UStaticMeshComponent* C : RocketParts) { if (C) { C->SetVisibility(false); } }
	if (CruiseParts.Num() == 0)
	{
		CruiseParts.Add(AddMesh(TEXT("/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_Kapsul"), Stack));
		{
			// Panelli yeni servis modülü (Tools/a9_sv_servis.py); a9.AracEski 1 iken ya da model yoksa eskisi.
			const TCHAR* New = TEXT("/Game/Aether9/Vehicles/Meshes/SM_SV_Servis");
			const bool bNewSm = CVarOldVehicles.GetValueOnGameThread() == 0 && FPackageName::DoesPackageExist(New);
			CruiseParts.Add(AddMesh(bNewSm ? New : TEXT("/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_ServisModulu"), Stack));
		}
		if (CVarOldVehicles.GetValueOnGameThread() == 0) { AddMesh(FString(AvMesh) + TEXT("KapsulEk"), CruiseParts[0], FTransform::Identity); }
	}
	if (LanderParts.Num() == 0)
	{
		LanderParts.Add(AddMesh(FString(ExRoot) + TEXT("Meshes/SM_EX_LM_Cikis"), Stack));
		LanderParts.Add(AddMesh(FString(ExRoot) + TEXT("Meshes/SM_EX_LM_Alt"), Stack));
		for (const TCHAR* L : { TEXT("On"), TEXT("Arka"), TEXT("Sol"), TEXT("Sag") }) { LanderParts.Add(AddMesh(FString(TEXT("/Game/_Project/Exterior/LM/SM_A9_LM_Bacak_")) + L, Stack)); }
	}
	// Kapsülün ucu iniş aracının tepesine kenetli: iniş aracı ters durur.
	const bool bSelfAscent = Phase == EA9ExPhase::LunarAscent || Phase == EA9ExPhase::Docking;
	const FTransform Docked(FRotator(0, 0, 180), FVector(0, 0, 995.0));
	for (int32 i = 0; i < LanderParts.Num(); ++i)
	{
		LanderParts[i]->SetVisibility(bSelfAscent ? i == 0 : bLander);
		LanderParts[i]->SetRelativeTransform(bSelfAscent ? FTransform(FVector(0, 0, -450.0)) : Docked);
	}
	USceneComponent* Parent = Phase == EA9ExPhase::Docking ? TargetShip : Stack;
	for (UStaticMeshComponent* C : CruiseParts)
	{
		C->AttachToComponent(Parent, FAttachmentTransformRules::KeepRelativeTransform);
		C->SetRelativeTransform(FTransform::Identity);
		C->SetVisibility(Phase != EA9ExPhase::LunarAscent, true);
	}
}

void AA9ExpeditionController::DropPart(UStaticMeshComponent* C, const FVector& Vel, const FRotator& Spin)
{
	if (!C || !C->IsVisible()) { return; }
	C->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	FDebris D;
	D.Mesh = C;
	D.Vel = Stack->GetComponentQuat().RotateVector(Vel);
	D.Spin = Spin;
	Debris.Add(D);
}

// ---------------------------------------------------------------------------
// Kare
// ---------------------------------------------------------------------------

FQuat AA9ExpeditionController::LocalFrame(bool& bMoon) const
{
	bMoon = Phase == EA9ExPhase::LunarAscent || Phase == EA9ExPhase::Docking || Sim.MoonRange() < 6.6e7;
	const FA9Vec2 Up = (bMoon ? Sim.P - Sim.MoonPos(Sim.Time) : Sim.P).Unit();
	const FA9Vec2 Vel = bMoon ? Sim.V - Sim.MoonVel(Sim.Time) : Sim.V;
	const FA9Vec2 Along = Up.Perp() * (Vel.Dot(Up.Perp()) >= 0.0 ? 1.0 : -1.0);
	return FRotationMatrix::MakeFromXZ(Inertial(Along), Inertial(Up)).ToQuat();
}

void AA9ExpeditionController::TickScene(float Dt)
{
	if (Phase == EA9ExPhase::LunarAscent && bSpace) { Sim.PlaceInLunarOrbit(FMath::Max(Lunar.AltitudeM, 1500.0), 1.0 - Lunar.DownrangeM / FSim::MoonR); }
	if (Phase == EA9ExPhase::Docking) { Sim.PlaceInLunarOrbit(FSim::LunarOrbitM, 1.0 - PhaseTime * 0.0009); }

	for (FDebris& D : Debris)
	{
		UStaticMeshComponent* C = D.Mesh.Get();
		if (!C) { continue; }
		D.Age += Dt;
		if (Sim.Throttle > 0.0 && Phase == EA9ExPhase::Ascent) { D.Vel -= Stack->GetUpVector() * Sim.Accel() * 100.0 * Dt; }   // roket ivmelenip uzaklaşır
		C->AddWorldOffset(D.Vel * Dt);
		C->AddWorldRotation(D.Spin * Dt);
		if (D.Age > 22.f) { C->SetVisibility(false); }
	}

	// Yığının yönü: itki / hareket yönü yerel çerçevede.
	if (bSpace)
	{
		bool bMoon = false;
		const FQuat L = LocalFrame(bMoon);
		FVector Nose = FVector::UpVector;
		if (Phase <= EA9ExPhase::Ascent && !(Sim.Stage >= 2 && Sim.Throttle <= 0.0)) { Nose = FVector(FMath::Cos(Sim.Pitch), 0.0, FMath::Sin(Sim.Pitch)); }
		else if (Phase == EA9ExPhase::LunarAscent) { Nose = FVector(FMath::Cos(Lunar.Pitch), 0.0, FMath::Sin(Lunar.Pitch)); }
		else if (Phase == EA9ExPhase::Docking || Phase == EA9ExPhase::Station) { Nose = FRotator(NoseSeen.Y, NoseSeen.X, 0.0).Vector(); }
		else
		{
			const FA9Vec2 V = bMoon ? Sim.V - Sim.MoonVel(Sim.Time) : Sim.V;
			Nose = L.UnrotateVector(Inertial(V)).GetSafeNormal();
			if (Phase == EA9ExPhase::OrbitInsertion) { Nose = -Nose; }
			Nose = FRotator(AttError.Y, AttError.X, 0.0).RotateVector(Nose);
		}
		const FVector Side = FMath::Abs(Nose.Y) > 0.9 ? FVector::UpVector : FVector::RightVector;
		const FQuat Want = FRotationMatrix::MakeFromZY(Nose.GetSafeNormal(), Side).ToQuat();
		Stack->SetWorldRotation(PhaseTime < 0.1f ? Want : FQuat::Slerp(Stack->GetComponentQuat(), Want, 1.f - FMath::Exp(-Dt * 5.f)));
		const bool bRocket = OnRocket(Phase);
		Stack->SetWorldLocation(bRocket ? Stage + FVector(0, 0, PivotM * 100.0) : Stage);
		if (Arm) { Arm->SetRelativeRotation(FRotator(0.0, -ArmAngle, 0.0)); }
		if (Umbilicals) { Umbilicals->SetRelativeRotation(FRotator(0.0, -UmbilicalAngle, 0.0)); }

		const double AltCm = Phase <= EA9ExPhase::Ascent ? FMath::Max(Sim.EarthAltitude(), 0.0) * 100.0 : 1.0e9;
		if (Phase >= EA9ExPhase::Ascent && OnRocket(Phase)) { RangeM += (Sim.EarthOrbit().HorizontalSpeed - 408.0) * Dt * Warp; }
		const bool bSiteOn = AltCm < 1.0e6;
		if (bSiteOn) { Site->SetWorldLocation(Stage - FVector(RangeM * 100.0, 0.0, DeckM * 100.0 + AltCm)); }
		else if (Site->IsVisible()) { Site->SetVisibility(false, true); }

		// Alev
		const bool bFirst = Phase <= EA9ExPhase::Ascent && Sim.Stage == 0;
		const float Power = static_cast<float>(Phase == EA9ExPhase::LunarAscent ? Lunar.Throttle : (Phase == EA9ExPhase::Docking ? 0.0 : Sim.Throttle));
		const float Flick = 0.94f + 0.06f * FMath::PerlinNoise1D(Clock * 23.f);
		Flame->SetVisibility(FlameMID && bFirst && Power > 0.02f);
		Plume->SetVisibility(PlumeMID && !bFirst && Power > 0.02f);
		if (bFirst)
		{
			const double Thin = FMath::Clamp(Sim.EarthAltitude() / 45000.0, 0.0, 1.0);   // ince havada alev genişler
			const FVector Box = SetFire(FlameMID, 5.0, (150.0 + 90.0 * Thin) * (0.30 + 0.70 * Power), Thin, 0.f, Flick * FMath::Min(Power * 1.6f, 1.f));
			Flame->SetRelativeLocation(FVector(0, 0, (-PivotM - 0.8 - Box.Z * 0.5) * 100.0));
			Flame->SetRelativeScale3D(Box);
		}
		else
		{
			double Z = -6.6, Bell = 1.0, Long = 22.0; float Glow = 0.45f;   // servis modülü memesi
			if (OnRocket(Phase)) { Z = PartZ[FMath::Clamp(Sim.Stage, 1, 2)] - PivotM - 1.7; Bell = Sim.Stage == 1 ? 4.2 : 1.7; Long = Sim.Stage == 1 ? 80.0 : 45.0; Glow = 0.8f; }
			else if (Phase == EA9ExPhase::LunarAscent) { Z = -2.0; Bell = 0.5; Long = 14.0; }
			const FVector Box = SetFire(PlumeMID, Bell, Long, 1.0, 1.f, Power * Glow * Flick);
			Plume->SetRelativeLocation(FVector(0, 0, (Z - Box.Z * 0.5) * 100.0));
			Plume->SetRelativeScale3D(Box);
		}

		if (Phase == EA9ExPhase::Docking && Craft.IsValid() && Pilot.IsValid())
		{
			// Hedef gemi: dışarıda sahnede, kabinden bakınca gerçek pencerenin önünde; uzaklık benzetimindir.
			const bool bIn = !bCinematic;
			const FVector X = bIn ? FRotator(-3.0, CraftHome.Rotator().Yaw, 0.0).Vector() : FVector::ForwardVector;
			const FVector Y = FVector::CrossProduct(FVector::UpVector, X).GetSafeNormal(), Z = FVector::CrossProduct(X, Y);
			const FVector Port = bIn ? Pilot->GetViewCamera()->GetComponentLocation() + X * 190.0 : Stage + FVector(250.0, 0, 0);
			FVector At = Port + (X * (Dock.Range() + 2.95) - Y * Dock.Y - Z * Dock.Z) * 100.0;
			FQuat Turn = FRotationMatrix::MakeFromZY(-X, Y).ToQuat();
			if (bIn) { TurnTarget(Port - X * 190.0, X, Z, At, Turn); }
			TargetShip->SetWorldLocationAndRotation(At, Turn);
		}
		if (Phase == EA9ExPhase::Station) { PoseStation(); }
		PoseRelay(Dt);
		TickSmoke(Dt);
		TickIce(Dt);
		TickCards();
	}
	else if (Phase == EA9ExPhase::LunarAscent && Craft.IsValid())
	{
		// Alt kademe yerinde kalır: gövde ağı iki yarıya ayrılmış kopyalarla değiştirilir.
		if (bBurning && LeftBehind.Num() == 0)
		{
			TArray<AActor*> All;
			Craft->GetAttachedActors(All, true, true);
			All.Add(Craft.Get());
			for (AActor* A : All)
			{
				TInlineComponentArray<UStaticMeshComponent*> Cs(A);
				bool bHull = false;
				for (UStaticMeshComponent* C : Cs)
				{
					const UStaticMesh* M = C->GetStaticMesh();
					if (!M || !C->IsVisible()) { continue; }
					const FString N = M->GetName();
					if (N == TEXT("SM_A9_LM_Govde"))
					{
						bHull = true;
						LeftBehind.Add(AddMesh(FString(ExRoot) + TEXT("Meshes/SM_EX_LM_Alt"), Root));
						LeftBehind.Last()->SetWorldTransform(C->GetComponentTransform());
						UStaticMeshComponent* Up = AddMesh(FString(ExRoot) + TEXT("Meshes/SM_EX_LM_Cikis"), Root);
						Up->SetWorldTransform(C->GetComponentTransform());
						Up->AttachToComponent(Craft->GetRootComponent(), FAttachmentTransformRules::KeepWorldTransform);
						LanderParts.Add(Up);
						HullBase = C->GetComponentLocation();
					}
					else if (N.StartsWith(TEXT("SM_A9_LM_Bacak")))
					{
						bHull = true;
						LeftBehind.Add(AddMesh(M->GetPathName().Left(M->GetPathName().Find(TEXT("."))), Root));
						LeftBehind.Last()->SetWorldTransform(C->GetComponentTransform());
					}
				}
				if (bHull && A != Craft.Get()) { A->SetActorHiddenInGame(true); HiddenHull.Add(A); }
			}
			UE_LOG(LogA9Expedition, Display, TEXT("[A9] Kademe ayrımı: yüzeyde kalan parça %d, gizlenen gövde aktörü %d"), LeftBehind.Num(), HiddenHull.Num());
		}
		Plume->SetVisibility(PlumeMID && Lunar.Throttle > 0.0);
		const FVector Box = SetFire(PlumeMID, 0.5, 14.0, 1.0, 1.f, 0.45f);
		Plume->SetWorldLocationAndRotation(Craft->GetActorTransform().TransformPosition(CraftHome.InverseTransformPosition(HullBase)) + Craft->GetActorQuat().GetUpVector() * (250.0 - Box.Z * 50.0), Craft->GetActorQuat());
		Plume->SetWorldScale3D(Box);
	}
	TickCamera(Dt);
	if (bSpace) { TickSky(Dt); }
	TickSound(Dt);
	TickRide(Dt);
	TickFx(Dt);
	TickHud();

	if (ASpacecraftActor* C = Craft.Get(); C && Phase != EA9ExPhase::Surface)
	{
		float Alt = 0.f, Vs = 0.f, Hs = 0.f;
		if (Phase == EA9ExPhase::LunarAscent) { Alt = Lunar.AltitudeM; Vs = Lunar.VerticalSpeed; Hs = Lunar.HorizontalSpeed; }
		else { bool bMoon = false; LocalFrame(bMoon); const FA9Orbit O = bMoon ? Sim.MoonOrbit() : Sim.EarthOrbit(); Alt = O.AltitudeM; Vs = O.VerticalSpeed; Hs = O.HorizontalSpeed; }
		C->GetTelemetryComponent()->SetOrbitOverride(true, Alt, Vs, Hs);
	}
}

void AA9ExpeditionController::TickFx(float Dt)
{
	const int32 Level = FMath::Clamp(CVarBlur.GetValueOnGameThread(), 0, 2);
	const bool bOut = bCinematic && bChase && !bShotAuto && CanChase() && !IsMenuUp();
	RushFx = FMath::FInterpTo(RushFx, bOut && bHurryNow ? 1.f : 0.f, Dt, bHurryNow ? 2.6f : 4.5f);
	FPostProcessSettings& PP = Camera->PostProcessSettings;
	PP.MotionBlurAmount = bOut ? 0.45f * Level : 0.f;
	PP.bOverride_MotionBlurMax = true; PP.MotionBlurMax = 3.5f;
	if (!RushMID && !bRushTried)
	{
		bRushTried = true;
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_HizBulanik.M_EX_HizBulanik"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { RushMID = UMaterialInstanceDynamic::Create(M, this); Camera->PostProcessSettings.AddBlendable(RushMID.Get(), 0.f); }
		else { UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Hız bulanıklığı malzemesi yok")); }
	}
	if (RushMID)
	{
		const float K = Level == 0 ? 0.f : RushFx * (Level == 2 ? 1.f : 0.6f);
		Camera->PostProcessSettings.AddBlendable(RushMID.Get(), K > 0.01f ? 1.f : 0.f);      // 0 iken geçiş hiç çizilmez
		RushMID->SetScalarParameterValue(TEXT("Guc"), K);
	}

	// İtici püskürmeleri: gazın çıktığı yön, geminin itildiği yönün tersi. Üçüncü kademenin iki yan itici yuvası.
	const bool bStack = Phase == EA9ExPhase::Station && Step == 1 && bOut;
	if (bStack && Jets.Num() == 0)
	{
		for (int32 i = 0; i < 2; ++i)
		{
			const double A = 1.7 + UE_DOUBLE_PI * i;
			Jets.Add(AddMesh(FString(ExRoot) + TEXT("Meshes/SM_EX_AlevVakum"), Stack, FTransform(FVector(FMath::Cos(A) * 410.0, FMath::Sin(A) * 410.0, (PartZ[2] - PivotM + 0.95) * 100.0)), false));
		}
		JetMID = Jets[0]->CreateDynamicMaterialInstance(0);
		Jets[1]->SetMaterial(0, JetMID);
	}
	JetFx = FMath::FInterpTo(JetFx, bStack && JetWant.GetAbsMax() > 0.35 ? 1.f : 0.f, Dt, 9.f);
	for (UStaticMeshComponent* J : Jets)
	{
		J->SetVisibility(bStack && JetFx > 0.03f);
		if (JetFx <= 0.03f || JetWant.IsNearlyZero()) { continue; }
		const FVector Fwd = Stack->GetUpVector(), Right = FVector::CrossProduct(FVector::UpVector, Fwd).GetSafeNormal(), Up = FVector::CrossProduct(Fwd, Right);
		const FVector Out = -(Fwd * JetWant.X + Right * JetWant.Y + Up * JetWant.Z).GetSafeNormal();
		J->SetWorldRotation(FRotationMatrix::MakeFromZ(-Out).ToQuat());        // model aşağı doğru genişler
		J->SetWorldScale3D(FVector(0.10, 0.10, 0.16) * (0.85 + 0.15 * FMath::PerlinNoise1D(Clock * 31.f)));
	}
	if (JetMID) { JetMID->SetScalarParameterValue(TEXT("Saat"), Clock); JetMID->SetScalarParameterValue(TEXT("Guc"), 0.55f * JetFx); }
	JetWant = FVector::ZeroVector;
}

void AA9ExpeditionController::TickHud()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const bool bShow = bCinematic && bChase && !bShotAuto && CanChase() && !IsMenuUp();
	if (!Hud)
	{
		if (!bShow || !PC) { return; }
		Hud = CreateWidget<UA9ChaseHud>(PC, UA9ChaseHud::StaticClass());
		if (!Hud) { return; }
		Hud->SetVisibility(ESlateVisibility::HitTestInvisible);
		Hud->AddToViewport(6);
	}
	FA9ChaseInfo& I = Hud->Info;
	I.bOn = bShow;
	if (!bShow) { return; }
	const FVector Ship = Stack->GetComponentLocation(), Ahead = Stack->GetUpVector();
	I.Nose = Ship + Ahead * 60000.0;
	I.bHurry = bHurryNow;
	I.Want = -1.0;
	I.bDocking = false;
	if (Phase == EA9ExPhase::Docking || (Phase == EA9ExPhase::Station && Step == 1))
	{
		I.bTarget = true; I.bLocked = true;
		I.bDocking = bAssist;
		I.Target = Meridian && Phase == EA9ExPhase::Station ? Meridian->GetActorLocation() : TargetShip->GetComponentLocation();
		I.TargetRadius = Phase == EA9ExPhase::Station ? 1500.0 : 520.0;
		I.Name = Phase == EA9ExPhase::Station ? TEXT("MERIDIAN STATION") : TEXT("THE COMMAND SHIP");
		I.Range = Dock.Range(); I.RangeFull = Phase == EA9ExPhase::Station ? 420.0 : 230.0;
		I.RangeText = FString::Printf(TEXT("%.0f m"), I.Range);
		I.Speed = FVector(Dock.VX, Dock.VY, Dock.VZ).Size(); I.SpeedFull = 7.0;
		I.SpeedText = FString::Printf(TEXT("%.1f m/s"), I.Speed);
		if (!bAssist) { I.Want = SetSpeed * FMath::Min(7.0, FMath::Sqrt(2.0 * 0.085 * 0.55 * FMath::Max(I.Range - 10.0, 0.0)) + 0.3); }
		I.Hint = bAssist ? TEXT("THE SHIP DOCKS BY ITSELF") : TEXT("E: DOCK      D-PAD UP: COCKPIT");
		I.Title.Reset();
		I.Note = !bAssist && StepTime < 12.f ? FString(TEXT("LEFT STICK: STEER   RT / LT: SPEED")) : FString();
		return;
	}
	bool bMoonFrame = false;
	const FQuat L = LocalFrame(bMoonFrame);
	const bool bToMoon = Phase == EA9ExPhase::TransLunarBurn || Phase == EA9ExPhase::Outbound || Phase == EA9ExPhase::OrbitInsertion;
	const FVector Dir = L.UnrotateVector(Inertial(bToMoon ? (Sim.MoonPos(Sim.Time) - Sim.P).Unit() : Sim.P.Unit() * -1.0));
	I.bTarget = Phase != EA9ExPhase::EarthOrbit && Phase != EA9ExPhase::LunarOrbit;
	I.bLocked = true;
	I.Target = Camera->GetComponentLocation() + Dir * 1.0e7;
	I.Range = bToMoon ? Sim.MoonAltitude() : Sim.EarthAltitude(); I.RangeFull = 3.9e8;
	I.TargetRadius = 1.0e7 * FMath::Clamp((bToMoon ? FSim::MoonR : FSim::EarthR) / FMath::Max(I.Range + (bToMoon ? FSim::MoonR : FSim::EarthR), 1.0), 0.0, 0.5);
	I.Name = bToMoon ? TEXT("THE MOON") : TEXT("EARTH");
	I.RangeText = FString::Printf(TEXT("%s km"), *FString::FormatAsNumber(FMath::RoundToInt32(I.Range / 1000.0)));
	I.Speed = (bMoonFrame ? Sim.V - Sim.MoonVel(Sim.Time) : Sim.V).Len(); I.SpeedFull = 11200.0;
	I.SpeedText = FString::Printf(TEXT("%.2f km/s"), I.Speed / 1000.0);
	I.Title = HudTitle; I.Note = HudNote;
	I.Hint = HudAsk.IsEmpty() ? FString(TEXT("D-PAD UP: COCKPIT")) : HudAsk + TEXT("      D-PAD UP: COCKPIT");
}

void AA9ExpeditionController::TickSky(float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager || !Dome) { return; }
	const FVector Cam = bCinematic ? Camera->GetComponentLocation() : PC->PlayerCameraManager->GetCameraLocation();
	Dome->SetWorldLocation(Cam);

	bool bMoon = false;
	const FQuat L = LocalFrame(bMoon);
	if (bWindowValid && bMoon != bLastMoonFrame) { WindowBasis = L.Inverse() * LastFrame * WindowBasis; Shot = -1; }   // çerçeve değişti, pencere aynı yıldızlara bakar
	bLastMoonFrame = bMoon;
	LastFrame = L;
	const FQuat E = FRotationMatrix::MakeFromXZ(Inertial(Sim.P.Unit().Perp()), Inertial(Sim.P.Unit())).ToQuat();
	const FVector ToMoon = L.UnrotateVector(Inertial((Sim.MoonPos(Sim.Time) - Sim.P).Unit()));
	const FVector ToEarth = L.UnrotateVector(Inertial(Sim.P.Unit() * -1.0));
	const double Alt = bMoon ? Sim.MoonAltitude() : FMath::Max(Sim.EarthAltitude(), 0.0);
	const double D = Dip(Alt, bMoon ? FSim::MoonR : FSim::EarthR);

	FQuat Q = FQuat::Identity;
	const bool bInStation = Meridian && Meridian->IsInside();   // istasyonda pencere gerçek yöne bakar
	if (!bCinematic && !bInStation && Craft.IsValid())
	{
		FVector F = FVector::ForwardVector, Hint = FVector::UpVector;
		if (Phase <= EA9ExPhase::Countdown) { F = FRotator(34.0, 8.0, 0.0).Vector(); }
		else if (Phase == EA9ExPhase::Ascent) { F = FRotator(FMath::Lerp(34.0, 7.0 - D, FMath::Clamp(Alt / 140000.0, 0.0, 1.0)), 8.0, 0.0).Vector(); }
		else if (Phase == EA9ExPhase::Outbound || Phase == EA9ExPhase::Inbound)
		{
			// Yolda: önce geride kalan, sonra yaklaşan gök cismi pencerededir.
			const bool bLookMoon = (Phase == EA9ExPhase::Outbound) == (Sim.EarthAltitude() > 1.9e8);
			F = bLookMoon ? ToMoon : ToEarth;
			Hint = FVector::RightVector;
			F = (F + FVector::CrossProduct(F, Hint) * 0.10).GetSafeNormal();
		}
		else if (Phase == EA9ExPhase::LunarAscent) { F = FRotator(-FMath::Clamp(D + 24.0, 0.0, 70.0), 0.0, 0.0).Vector(); }
		else if (bHorizon && Phase == EA9ExPhase::LunarOrbit && (bGoingHome || Step <= 1))
		{
			// Pencere Dünya'yı ufka kadar izler; battıktan sonra boş ufka bakmaya devam eder.
			const FRotator At = ToEarth.Rotation();
			F = FRotator(FMath::Max(At.Pitch - 7.0, -D + 1.5), At.Yaw, 0.0).Vector();
		}
		else { F = FRotator((Phase == EA9ExPhase::OrbitInsertion ? 3.0 : 7.0) - D, 6.0, 0.0).Vector(); }
		const FQuat Trim = FRotator(-AttError.Y, -AttError.X, 0.0).Quaternion();
		const FQuat Want = FRotationMatrix::MakeFromXZ(F, Hint).ToQuat() * Trim;
		WindowBasis = bWindowValid ? FQuat::Slerp(WindowBasis, Want, 1.f - FMath::Exp(-Dt * (AttitudeError() > 0.5 ? 6.f : 0.9f))) : Want;
		bWindowValid = true;
		Q = WindowBasis * CraftHome.GetRotation().Inverse();
	}

	const double CamAlt = FMath::Max(Sim.EarthAltitude() + (bCinematic && Phase <= EA9ExPhase::Ascent ? (Cam.Z - Stage.Z) * 0.01 + DeckM : (Phase <= EA9ExPhase::Countdown ? 120.0 : 0.0)), 1.5);
	SetParam(TEXT("AltKm"), static_cast<float>(CamAlt * 0.001));
	const double TestKm = CVarVistaKm.GetValueOnGameThread();        // eksi değer: yer sabit
	const double TrackKm = TestKm < 0.0 ? -TestKm : FMath::Fmod((OnRocket(Phase) ? RangeM : RangeM + Sim.Time * 7400.0) * 0.001 + TestKm, 40030.0);   // büyük çemberin tamamı
	SetParam(TEXT("RangeKm"), static_cast<float>(TrackKm));
	TickVista(TrackKm, CamAlt * 0.001);
	SetParam(TEXT("Kara"), OnRocket(Phase) ? 1.f : 0.f);   // kalkış ve Dünya yörüngesi: gerçek kıyılar
	SetParam(TEXT("Clock"), Clock);
	SetParam(TEXT("Nit"), bCinematic ? 17000.f : 1500.f);
	SetParam(TEXT("Cockpit"), bCinematic ? 0.f : 1.f);
	auto ToSky = [&](const FVector& W) { return E.UnrotateVector(L.RotateVector(Q.RotateVector(W))); };
	const FVector X = ToSky(FVector::ForwardVector), Y = ToSky(FVector::RightVector), Z = ToSky(FVector::UpVector);
	SetParam(TEXT("BasisX"), FLinearColor(X.X, X.Y, X.Z)); SetParam(TEXT("BasisY"), FLinearColor(Y.X, Y.Y, Y.Z)); SetParam(TEXT("BasisZ"), FLinearColor(Z.X, Z.Y, Z.Z));
	AimSun();
	FVector SunE = E.UnrotateVector(L.RotateVector(SunL));
	if (CVarVistaSun.GetValueOnGameThread() > -90.f) { SunE = FRotator(CVarVistaSun.GetValueOnGameThread(), 205.0, 0.0).Vector(); }
	SetParam(TEXT("SunDir"), FLinearColor(SunE.X, SunE.Y, SunE.Z));
	SetParam(TEXT("DunyaHava"), A9EarthMood(Sim.Time));
	SetParam(TEXT("Kutup"), FMath::Clamp(CVarAurora.GetValueOnGameThread(), 0.f, 1.f));
	TickDawn();
	TickGrounds(GetWorld()->GetDeltaSeconds());

	// Ay: gerçek açısal büyüklük ve yön.
	if (Moon)
	{
		const double Range = FMath::Max(Sim.MoonRange(), FSim::MoonR * 1.0006);
		const double R = MoonDist * FMath::Min(FSim::MoonR / Range, 0.9994);
		const FVector Dir = Q.UnrotateVector(ToMoon);
		const FQuat Body = FQuat(FVector::UpVector, Sim.MoonAngle0 + FSim::MoonRate * Sim.Time) * FRotator(18.0, 40.0, 96.0).Quaternion();
		Moon->SetWorldLocationAndRotation(Cam + Dir * MoonDist, Q.Inverse() * L.Inverse() * Body);
		Moon->SetWorldScale3D(FVector(R / 100.0));
		Moon->SetVisibility(!(Phase <= EA9ExPhase::Ascent && Sim.EarthAltitude() < 60000.0));
		if (MoonMID)
		{
			FVector S = SunL;
			if (FVector::DotProduct(S, -ToMoon) < 0.3) { S = (S - ToMoon * 0.9).GetSafeNormal(); }   // Ay hilale düşmesin (yörünge sahnesiyle aynı kural)
			S = Q.UnrotateVector(S);
			MoonMID->SetVectorParameterValue(TEXT("SunDir"), FLinearColor(S.X, S.Y, S.Z, 0.f));
			const float Bright = bCinematic ? 5200.f : 460.f;
			MoonMID->SetScalarParameterValue(TEXT("Brightness"), Bright);
			MoonMID->SetScalarParameterValue(TEXT("Ambient"), Bright * 0.005f);
			const double Near = 1.0 - FMath::Clamp(Sim.MoonAltitude() / 400000.0, 0.0, 1.0);
			const float Oct = FMath::Log2(FMath::Lerp(60.0, 480.0, Near * Near * Near) / 60.0), Fl = FMath::FloorToFloat(Oct), T = 60.f * FMath::Pow(2.f, Fl);
			MoonMID->SetScalarParameterValue(TEXT("DetailTiling"), T);
			MoonMID->SetScalarParameterValue(TEXT("DetailTilingB"), T * 2.f);
			MoonMID->SetScalarParameterValue(TEXT("DetailBlend"), Oct - Fl);
			MoonMID->SetScalarParameterValue(TEXT("DelikCm"), 0.f);
		}
	}
}

// ---------------------------------------------------------------------------
// Duman, buhar, su
// ---------------------------------------------------------------------------

void AA9ExpeditionController::Puff(const FVector& P, const FVector& V, float Life, float R0, float R1, float Alpha, float Heat, bool bSite, float Cell)
{
	if (Puffs.Num() == 0) { return; }
	FPuff& N = Puffs[NextPuff];
	NextPuff = (NextPuff + 1) % Puffs.Num();
	N.P = P; N.V = V; N.Age = 0.f; N.Life = Life; N.R0 = R0; N.R1 = R1; N.Alpha = Alpha; N.Heat = Heat; N.bSite = bSite; N.Seed = FMath::FRand(); N.Cell = Cell;
}

void AA9ExpeditionController::TickSmoke(float Dt)
{
	if (!Smoke) { return; }
	const double Alt = Sim.EarthAltitude();
	const bool bOn = Phase <= EA9ExPhase::Ascent && Alt < 30000.0;
	Smoke->SetVisibility(bOn && bCinematic);
	if (!bOn) { return; }
	PuffClock += Dt;
	const float T = Phase == EA9ExPhase::Countdown ? PhaseTime - 20.f : (Phase == EA9ExPhase::Ascent ? PhaseTime : -100.f);
	const FVector Base(0, 0, DeckM * 100.0);
	// Konumlar saha çerçevesindedir (cm). Yayım: buhar, su perdesi, alev kanalı, iz.
	if (T < -3.f && PuffClock > 0.13f)
	{
		PuffClock = 0.f;
		// Sıvı oksijen depolarının boşaltma ağızları: soğuk buhar havadan ağırdır, gövde boyunca aşağı süzülür, rüzgârla yana kayar.
		static const FVector Vent[] = { FVector(-3.6, -4.2, 24.6), FVector(3.9, 4.0, 45.4), FVector(-3.1, -2.4, 75.6), FVector(4.9, -2.4, 40.6) };
		const FVector& W = Vent[NextPuff & 3];
		const FVector Outward = FVector(W.X, W.Y, 0.0).GetSafeNormal();
		if (NextPuff % 7 == 6)
		{
			// Rampanın üstünde sürünen sis
			const double A = FMath::FRand() * UE_TWO_PI;
			Puff(Base + FVector(FMath::Cos(A) * 1150.0, FMath::Sin(A) * 1150.0, 60.0), FVector(FMath::Cos(A) * 150.0 + 60.0, FMath::Sin(A) * 150.0 + 40.0, -34.0), 9.f, 260.f, 820.f, 0.26f, 0.f, true, 3.f);
		}
		else { Puff(Base + W * 100.0 + Outward * 90.0, Outward * (210.0 + 120.0 * FMath::FRand()) + FVector(50.0, 35.0, -190.0 - 90.0 * FMath::FRand()), 6.5f, 90.f, 780.f, 0.60f, 0.f, true, 1.f); }
		if (T > -8.f) { for (int32 i = 0; i < 3; ++i) { const double B = FMath::FRand() * UE_TWO_PI; Puff(Base + FVector(FMath::Cos(B) * 900.0, FMath::Sin(B) * 900.0, -300.0), FVector(FMath::Cos(B) * 700.0, FMath::Sin(B) * 700.0, 250.0), 2.6f, 260.f, 1100.f, 0.55f, 0.f, true, 3.f); } }
	}
	else if (T >= -3.f && T < 7.f && PuffClock > 0.085f)
	{
		PuffClock = 0.f;
		// Kanaldan iki yana kabaran bulut; ilk anlarda alevle aydınlanır.
		const double Side = NextPuff & 1 ? 1.0 : -1.0, J = FMath::FRandRange(-0.45f, 0.45f);
		Puff(FVector(J * 1500.0, Side * 1500.0, 1700.0), FVector(J * 3600.0, Side * FMath::FRandRange(2600.f, 5200.f), FMath::FRandRange(300.f, 1300.f)), 15.f, 900.f, FMath::FRandRange(4200.f, 7000.f), 0.96f, 0.9f, true, NextPuff % 3 == 0 ? 2.f : 0.f);
	}
	else if (T >= 7.f && PuffClock > 0.16f)
	{
		PuffClock = 0.f;
		const FVector Tail = Stack->GetComponentLocation() - Stack->GetUpVector() * (PivotM * 100.0 + 7600.0) - Site->GetComponentLocation();
		Puff(Tail, FVector(FMath::FRandRange(-300.f, 300.f), FMath::FRandRange(-300.f, 300.f), -500.0), 9.f, 900.f, 3600.f, 0.62f * static_cast<float>(FMath::Clamp(1.4 - Alt / 22000.0, 0.0, 1.0)), 0.35f, true, Alt > 9000.0 ? 3.f : 0.f);
	}
	if (!bCinematic) { return; }
	const FVector Eye = Camera->GetComponentLocation(), Origin = Site->GetComponentLocation(), Zero = Smoke->GetComponentLocation();
	for (int32 i = 0; i < Puffs.Num(); ++i)
	{
		FPuff& P = Puffs[i];
		P.Age += Dt;
		FTransform X(FQuat::Identity, FVector::ZeroVector, FVector(0.0001));
		float Al = 0.f, He = 0.f;
		if (P.Age < P.Life)
		{
			const float K = P.Age / P.Life;
			P.V *= FMath::Exp(-Dt * 0.55f);
			P.P += (P.V + FVector(90.0, 60.0, 130.0) * K) * Dt;
			const FVector W = Origin + P.P;
			const FVector N = (Eye - W).GetSafeNormal();
			const float R = FMath::Lerp(P.R0, P.R1, 1.f - FMath::Square(1.f - K));
			X = FTransform(FRotationMatrix::MakeFromZX(N, FVector::UpVector).ToQuat(), W - Zero, FVector(R * 2.0 / 100.0));
			Al = P.Alpha * FMath::Min(P.Age * 5.f, 1.f) * FMath::Square(1.f - K);
			He = P.Heat * FMath::Exp(-P.Age * 0.75f);
		}
		Smoke->UpdateInstanceTransform(i, X, false, false, true);
		Smoke->SetCustomDataValue(i, 0, P.Seed); Smoke->SetCustomDataValue(i, 1, Al); Smoke->SetCustomDataValue(i, 2, He); Smoke->SetCustomDataValue(i, 3, P.Cell);
	}
	Smoke->MarkRenderStateDirty();
	SmokeMID->SetScalarParameterValue(TEXT("Saat"), Clock);
}

// ---------------------------------------------------------------------------
// Kamera
// ---------------------------------------------------------------------------

void AA9ExpeditionController::SetCinematicView(bool bEnable)
{
	if (Phase == EA9ExPhase::Surface && Astronaut) { bEnable = false; }
	bCinematic = bEnable;
	Shot = -1;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	AActor* Target = Phase == EA9ExPhase::Surface && Astronaut ? static_cast<AActor*>(Astronaut) : (bEnable ? static_cast<AActor*>(this) : (Meridian && Meridian->IsInside() ? static_cast<AActor*>(Meridian) : static_cast<AActor*>(Pilot.Get())));
	if (Target) { PC->SetViewTargetWithBlend(Target, 0.f); }
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
}

void AA9ExpeditionController::SetMenuOpen(bool bOpen)
{
	if (Clock <= 0.f) { return; }
	if (bOpen) { bCinematicBeforeMenu = bCinematic; }
	SetCinematicView(!bOpen && bCinematicBeforeMenu);
	if (Dome) { Dome->SetVisibility(!bOpen); }
	if (Moon) { Moon->SetVisibility(!bOpen); }
}

void AA9ExpeditionController::TickCamera(float Dt)
{
	if (!bCinematic || bWalk) { return; }
	const FVector C = Stack->GetComponentLocation();
	const FVector S0 = Site->GetComponentLocation();
	FVector Pos = C, Look = C;
	float Fov = 50.f, Shake = 0.06f;
	int32 Want = 0;
	const double Alt = Sim.EarthAltitude();
	switch (Phase)
	{
	case EA9ExPhase::Preflight: Want = static_cast<int32>(PhaseTime / 14.f) % 3; break;
	case EA9ExPhase::Countdown: Want = PhaseTime < 10.5f ? 1 : (PhaseTime < 16.6f ? 0 : 3); break;
	case EA9ExPhase::Ascent: Want = PhaseTime < 2.2f ? 3 : (PhaseTime < 13.f ? 4 : (StageCoast >= 0.f || Step == 2 ? 6 : (Alt < 9000.0 ? 5 : 7))); break;
	case EA9ExPhase::EarthOrbit: case EA9ExPhase::TransLunarBurn: Want = 8; break;
	case EA9ExPhase::LunarAscent: Want = bSpace ? 10 : 9; break;
	case EA9ExPhase::Docking: Want = 11; break;
	case EA9ExPhase::Station: Want = Step == 0 ? 8 : (Step == 1 ? (Dock.Range() > 60.0 ? 13 : 14) : (Step >= 5 ? 13 : 15 + static_cast<int32>(PhaseTime / 9.f) % 3)); break;
	default: Want = 12; break;
	}
	{
		TArray<FString> V;
		if (CVarFrame.GetValueOnGameThread().TrimQuotes().ParseIntoArray(V, TEXT(" ")) >= 7)
		{
			auto N = [&V](int32 i) { return FCString::Atod(*V[i]) * 100.0; };
			Pos = S0 + FVector(N(0), N(1), N(2)); Look = S0 + FVector(N(3), N(4), N(5)); Fov = static_cast<float>(N(6) * 0.01); Shake = 0.f;
		}
	}
	if (bChase && !bShotAuto && CanChase()) { Want = 20; }
	const bool bCut = Want != Shot;
	if (bCut) { Shot = Want; ShotTime = 0.f; }
	ShotTime += Dt;
	auto Around = [&](const FVector& Center, double Yaw, double Pitch, double DistM) { Look = Center; Pos = Center - FRotator(Pitch, Yaw, 0.0).Vector() * DistM * 100.0; };
	const FVector Mid = Stack->GetComponentLocation() + Stack->GetUpVector() * (Sim.Stage == 0 ? 0.0 : (Sim.Stage == 1 ? 2200.0 : 3700.0));
	switch (Shot)
	{
	case 0: Pos = S0 + FVector(23000.0 - ShotTime * 90.0, -17500.0, 1500.0); Look = S0 + FVector(0, 0, 8200.0); Fov = 48.f; break;                                       // geniş, alçak
	case 1: Pos = S0 + FVector(-2900.0, 5600.0 - ShotTime * 40.0, 13300.0); Look = S0 + FVector(150.0, 0.0, 12350.0); Fov = 42.f; break;                                // erişim kolu
	case 2: Pos = S0 + FVector(-29500.0, 11800.0 - ShotTime * 60.0, 420.0); Look = S0 + FVector(-6000.0, 3000.0, 5200.0); Fov = 38.f; break;                              // yer araçları, arkada roket
	case 3: Pos = S0 + FVector(9500.0, -7600.0, 3300.0); Look = S0 + FVector(0, 0, 3600.0); Fov = 56.f; Shake = 0.9f * static_cast<float>(Sim.Throttle); break;           // ateşleme
	case 4: Pos = S0 + FVector(40500.0, -30500.0, 500.0); Look = Mid; Fov = FMath::Lerp(40.f, 22.f, FMath::Clamp(ShotTime / 11.f, 0.f, 1.f)); Shake = 0.35f; break;      // sahadan izleme
	case 5: Around(Mid, 38.0 + ShotTime * 0.8, 26.0, 185.0); Fov = 50.f; Shake = 0.25f; break;
	case 6: Around(Mid - Stack->GetUpVector() * 1500.0, 64.0 + ShotTime * 1.2, 2.0, Sim.Stage == 0 ? 120.0 : 95.0); Fov = 52.f; Shake = 0.12f; break;                      // kademe ayrılması
	case 7: Around(Mid, 72.0 + ShotTime * 0.7, -6.0, Sim.Stage == 0 ? 190.0 : 100.0); Fov = 50.f; Shake = 0.12f; break;
	case 8: Around(Mid + FVector(0, 0, 400.0), 128.0 + ShotTime * 1.1, -9.0, 62.0); Fov = 52.f; break;
	case 9:
	{
		const FVector H = CraftHome.GetLocation(), F = FRotator(0, CraftHome.Rotator().Yaw, 0).Vector(), R = FVector::CrossProduct(FVector::UpVector, F);
		Pos = H - F * 1500.0 - R * 2600.0 + FVector(0, 0, 180.0);
		Look = Craft.IsValid() ? Craft->GetActorLocation() + FVector(0, 0, 150.0) : H;
		Fov = 46.f; Shake = 0.2f;
		break;
	}
	case 10: Around(C, 118.0 + ShotTime * 1.0, -16.0, 17.0); Fov = 50.f; break;
	case 11: { const double D = Dock.Range() * 100.0 + 900.0; Look = Stage + FVector(D * 0.45, 0, 0); Pos = Look + FVector(-D * 0.35 - 700.0, -D * 0.55 - 1100.0, D * 0.16 + 260.0); Fov = 46.f; break; }
	// Istasyon: yanaşma, kapı, ve üç denetim kamerası
	case 13: { const FVector M = Meridian ? Meridian->GetActorLocation() : C; Pos = M + FVector(2600.0, -4200.0 - ShotTime * 40.0, 1700.0); Look = M + FVector(-900.0, 0, 0); Fov = 55.f; break; }
	case 14: { const FVector N = C + FVector(4830.0, 0, 0); Pos = N + FVector(-500.0, -1300.0, 420.0 - ShotTime * 12.0); Look = N + FVector(420.0, 0, 0); Fov = 46.f; break; }
	case 15: { const FVector M = Meridian ? Meridian->GetActorLocation() : C; Pos = M + FVector(2900.0, 2700.0 - ShotTime * 60.0, 1500.0); Look = M + FVector(400.0, 0, 0); Fov = 50.f; break; }
	case 16: { const FVector M = Meridian ? Meridian->GetActorLocation() : C; Pos = M + FVector(500.0 + ShotTime * 50.0, -1900.0, -900.0); Look = M + FVector(300.0, 0, 0); Fov = 58.f; break; }
	case 17: { const FVector M = Meridian ? Meridian->GetActorLocation() : C; Pos = M + FVector(-1500.0, -900.0, 1500.0 + ShotTime * 20.0); Look = M + FVector(500.0, 300.0, -100.0); Fov = 62.f; break; }
	case 20:
	{
		// Takip: geminin arkasında ve üstünde; burnu yumuşak izler, bırakılınca arkaya döner.
		if (const APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && !IsMenuUp())
		{
			const FVector2D In(PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX), PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY));
			float MX = 0.f, MY = 0.f;
			PC->GetInputMouseDelta(MX, MY);
			if (In.Size() > 0.12) { Orbit += FVector2D(In.X * 120.0, In.Y * 80.0) * Dt; } else if (FMath::Abs(MX) + FMath::Abs(MY) > 0.01f) { Orbit += FVector2D(MX * 1.6, MY * 1.6); } else if (Phase == EA9ExPhase::Docking || Phase == EA9ExPhase::Station) { Orbit = FMath::Vector2DInterpTo(Orbit, FVector2D::ZeroVector, Dt, 0.7f); }
			Orbit.X = FRotator::NormalizeAxis(Orbit.X); Orbit.Y = FMath::Clamp(Orbit.Y, -70.0, 70.0);
		}
		const FRotator Fly = Stack->GetUpVector().Rotation();
		ChaseAim = bCut ? FVector2D(Fly.Yaw, Fly.Pitch) : FVector2D(ChaseAim.X + FRotator::NormalizeAxis(Fly.Yaw - ChaseAim.X) * (1.f - FMath::Exp(-Dt * 2.6f)), ChaseAim.Y + (Fly.Pitch - ChaseAim.Y) * (1.f - FMath::Exp(-Dt * 2.6f)));
		const bool bLong = OnRocket(Phase) || Phase == EA9ExPhase::Station;
		const FVector Ship = bLong ? Mid + (Phase == EA9ExPhase::Station ? Stack->GetUpVector() * 600.0 : FVector::ZeroVector) : C + Stack->GetUpVector() * 150.0;
		const double D = bLong ? 5200.0 : 2100.0;
		const FVector Dir = FRotator(FMath::Clamp(ChaseAim.Y - 13.0 + Orbit.Y, -85.0, 85.0), ChaseAim.X + Orbit.X, 0.0).Vector();
		Pos = Ship - Dir * D;
		Look = Ship + Dir * D * 0.8 + FVector(0, 0, D * 0.10);
		Fov = 62.f + 13.f * RushFx; Shake = 0.03f + 0.25f * ThrustShake + 0.10f * RushFx;
		break;
	}
	default: Around(C + Stack->GetUpVector() * 250.0, 132.0 + ShotTime * 0.9, -12.0, 27.0); Fov = 50.f; break;
	}
	// Kamera yerin altına inmez: roket dikken takip kamerası zeminin altında kalıyor, ağaçlar havada asılı görünüyordu (sahip, 27 Aralık 01:54).
	if (Phase <= EA9ExPhase::Ascent && Site->IsVisible())
	{
		const double Low = Site->GetComponentLocation().Z + 260.0;
		if (Pos.Z < Low)
		{
			const FVector From = Stack->GetComponentLocation();
			const double Far = FVector::Dist(Pos, From), Up = From.Z - Low;
			FVector Flat = (Pos - From) * FVector(1.0, 1.0, 0.0);
			Flat = Flat.IsNearlyZero(100.0) ? FVector(-1.0, 0.0, 0.0) : Flat.GetSafeNormal();
			const FVector Side = From + Flat * FMath::Max(FMath::Sqrt(FMath::Max(Far * Far - Up * Up, 0.0)), 7000.0);
			Pos = FVector(Side.X, Side.Y, Low);
			Look.Z = FMath::Max(Look.Z, From.Z);
			if (FVector::Dist2D(Look, Pos) < 1000.0 || Look.Z - Pos.Z > FVector::Dist2D(Look, Pos) * 3.0) { Look = From; }
		}
	}
	FRotator R = (Look - Pos).Rotation();
	const float F = 2.f + 9.f * Shake;
	R += FRotator(FMath::PerlinNoise1D(Clock * F) * Shake, FMath::PerlinNoise1D(Clock * F + 50.f) * Shake, FMath::PerlinNoise1D(Clock * F + 95.f) * Shake * 0.5f);
	Camera->SetWorldLocationAndRotation(Pos, R);
	Camera->SetFieldOfView(Fov);
	if (bCut) { if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } }
}

// ---------------------------------------------------------------------------
// Ses ve titreşim
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickSound(float Dt)
{
	auto Set = [Dt](UAudioComponent* C, float V, float Pitch, float Rate = 5.f)
	{
		if (!C) { return; }
		C->SetVolumeMultiplier(FMath::Max(FMath::FInterpTo(C->VolumeMultiplier, V, Dt, Rate), 0.001f));
		C->SetPitchMultiplier(Pitch);
	};
	const double Alt = Sim.EarthAltitude();
	float P = static_cast<float>(Phase == EA9ExPhase::LunarAscent ? Lunar.Throttle : (Phase == EA9ExPhase::Docking ? 0.0 : Sim.Throttle));
	// Önce ışık, sonra ses: dış kamerada gürültü uzaklık / 343 m/s kadar geç gelir.
	if (P <= 0.02f) { LitAt = -1.f; } else if (LitAt < 0.f) { LitAt = Clock; }
	if (bCinematic && P > 0.02f && Phase <= EA9ExPhase::Ascent && Clock - LitAt < FVector::Dist(Camera->GetComponentLocation(), Stack->GetComponentLocation()) / 34300.0) { P = 0.f; }
	const bool bRocket = OnRocket(Phase);
	const float Air = Phase <= EA9ExPhase::Ascent ? static_cast<float>(FMath::Clamp(FSim::Density(Alt) / 1.225, 0.0, 1.0)) : 0.f;   // dışarıda yalnız hava varken ses
	const float First = Phase <= EA9ExPhase::Ascent && Sim.Stage == 0 ? 1.f : 0.f;
	Set(RocketLoop, bCinematic ? P * First * FMath::Sqrt(Air) * (Shot == 4 ? 0.85f : 1.f) : 0.f, 1.f);
	Set(CabinRocketLoop, bCinematic ? 0.f : P * (First > 0.f ? 0.95f : (bRocket ? 0.42f : 0.f)), First > 0.f ? 1.f : 0.86f);
	Set(EngineLoop, !bRocket || First == 0.f ? P * (bCinematic ? 0.20f * FMath::Sqrt(Air) : 0.55f) : 0.f, Phase == EA9ExPhase::LunarAscent ? 1.08f : 0.92f);
	Set(ShoreLoop, Phase <= EA9ExPhase::Countdown ? (bCinematic ? 0.8f : 0.05f) : 0.f, 1.f);

	ThrustShake = FMath::Max(0.f, ThrustShake - Dt * 1.6f);
	if (AAstronautPawn* A = Pilot.Get(); A && Phase != EA9ExPhase::Surface)
	{
		const float G = Phase == EA9ExPhase::Ascent ? static_cast<float>(Sim.GLoad) : 0.f;
		const float Q = Phase == EA9ExPhase::Ascent ? static_cast<float>(Sim.DynamicQ / 55000.0) : 0.f;
		A->SetEngineVibration(FMath::Clamp(P * (First > 0.f ? 0.42f : 0.13f) + Q * 0.30f + ThrustShake, 0.f, 0.85f));
		A->SetGForceVignette(FMath::Clamp((G - 3.f) / 5.f, 0.f, 0.5f));
		A->SetStressLevel(FMath::Clamp(G / 8.f + (Phase == EA9ExPhase::Countdown ? 0.10f + 0.20f * PhaseTime / 20.f : 0.f) + Q * 0.30f + (bBusFault ? 0.35f : 0.f) + (Phase == EA9ExPhase::Failed ? 0.8f : 0.f), 0.f, 1.f));
	}
}

// ---------------------------------------------------------------------------
// Kalkış sabahı
// ---------------------------------------------------------------------------

namespace
{
	TAutoConsoleVariable<int32> CVarSky(TEXT("a9.RampaHava"), 0, TEXT("Kalkış günü: 0 kendiliğinden (yağmur ya da kar), 1 yağmur, 2 kar, 3 kuru."));
	TAutoConsoleVariable<float> CVarDawn(TEXT("a9.Safak"), -1.f, TEXT("Kalkış sabahı: -1 kendiliğinden, 0 gündüz, 1 güneş doğmadan önce."));
}

double AA9ExpeditionController::CountdownClock() const
{
	if (Phase == EA9ExPhase::Ascent) { return Sim.Time; }
	if (Phase == EA9ExPhase::Countdown) { return PhaseTime - 20.0; }
	return bWalk ? WalkTime - (LiftSide < -1 ? 10800.0 : 9300.0) : -20.0;
}

void AA9ExpeditionController::TickGrounds(float Dt)
{
	if (Phase > EA9ExPhase::Ascent) { return; }
	if (Phase < EA9ExPhase::Ascent) { TickTraffic(Dt); } else if (Pass[0]) { StopPassing(); }
	if (UStaticMeshComponent* const Dial = FiringClock ? FiringClock.Get() : CountClock.Get())
	{
		const double T = CountdownClock();
		const int32 Whole = FMath::FloorToInt32(T);
		if (Whole != CountShown)
		{
			// Üs hoparlörü geri sayımla aynı saate bağlıdır; yalnız açık alanda duyulur, içeride boğuk gelir.
			static const int32 Calls[] = { -10740, -10620, -10500, -10350, -10200, -10080 };
			for (int32 i = 0; i < UE_ARRAY_COUNT(Calls); ++i)
			{
				if (Whole >= Calls[i] && Whole <= Calls[i] + 2 && CountShown < Calls[i]) { PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_Anons_%d"), i + 1), InTunnel() > 0.5f ? 0.12f : (bDriving ? 0.26f : 0.42f)); }
			}
			CountShown = Whole;
			const int32 S = FMath::Min(T < 0.0 ? -Whole : Whole, 359999), Digits[6] = { S / 36000, S / 3600 % 10, S / 600 % 6, S / 60 % 10, S / 10 % 6, S % 10 };
			for (int32 i = 0; i < 6; ++i) { Dial->SetCustomPrimitiveDataFloat(i, Digits[i]); }
			Dial->SetCustomPrimitiveDataFloat(6, T < 0.0 ? 1.f : 0.f);
		}
	}
	// İzleme çanağı ve kamera roketin ortasına döner; gerçekleri gibi hızları sınırlıdır: çanak saniyede 4, kamera 30 derece.
	for (int32 i = 0; i < 2; ++i)
	{
		UStaticMeshComponent* Neck = TrackNeck[i];
		if (!Neck || !TrackHead[i]) { continue; }
		if (i == 0 && Op.Step == EOpen::Dish) { Neck->SetRelativeRotation(FRotator(0.0, TrackYaw[0], 0.0)); TrackHead[0]->SetRelativeRotation(FRotator(TrackPitch[0], 0.0, 0.0)); continue; }      // açılış: çanağı oyuncu çevirir
		const FVector Pivot = Neck->GetRelativeLocation() + FVector(0.0, 0.0, TrackHead[i]->GetRelativeLocation().Z);
		const FRotator Aim = (Site->GetComponentTransform().InverseTransformPosition(Stack->GetComponentLocation()) - Pivot).Rotation();
		const float Rate = i ? 30.f : 4.f;
		TrackYaw[i] += FMath::Clamp(FMath::FindDeltaAngleDegrees(TrackYaw[i], static_cast<float>(Aim.Yaw)), -Rate * Dt, Rate * Dt);
		TrackPitch[i] = FMath::FInterpConstantTo(TrackPitch[i], FMath::Clamp(static_cast<float>(Aim.Pitch), i ? -5.f : 5.f, 88.f), Dt, Rate);
		Neck->SetRelativeRotation(FRotator(0.0, TrackYaw[i], 0.0));
		TrackHead[i]->SetRelativeRotation(FRotator(TrackPitch[i], 0.0, 0.0));
	}
	if (WindSock) { WindSock->SetRelativeRotation(FRotator(3.0 * FMath::Sin(Clock * 0.9) + 2.0 * FMath::Sin(Clock * 2.3), 9.0 * FMath::Sin(Clock * 0.21) + 5.0 * FMath::Sin(Clock * 0.67 + 1.0), 0.0)); }
	const double Alt = Sim.EarthAltitude();
	if (Cumulus)
	{
		const float Seen = bFairDay && !bEvening ? 1.f - static_cast<float>(FMath::SmoothStep(250.0, 900.0, Alt)) : 0.f;       // roket yükselirken resim olduğu anlaşılmadan söner
		Cumulus->SetVisibility(Seen > 0.01f);
		Cumulus->SetCustomPrimitiveDataFloat(0, Seen);
	}
	// Martılar: süzülür, ara sıra çırpar; motorlar yanınca kaçar.
	GullFear = Phase == EA9ExPhase::Ascent ? GullFear + Dt * 13.f : 0.f;
	const bool bFly = bFairDay && GullFear < 400.f && Alt < 600.0;
	for (int32 i = 0; i < Gulls.Num(); ++i)
	{
		UStaticMeshComponent* Gull = Gulls[i];
		if (!Gull) { continue; }
		Gull->SetVisibility(bFly);
		if (!bFly) { continue; }
		const double Turn = i % 3 == 0 ? -1.0 : 1.0, R = 34.0 + 7.5 * i + 6.0 * FMath::Sin(Clock * 0.11 + i) + GullFear, A = Turn * (Clock * 8.5 / R) + i * 1.9;
		const FVector2D Mid = FVector2D(57.0, 325.0) + FVector2D(62.0 + 5.0 * (i % 4), 14.0 - 9.0 * (i % 5)).GetRotated(260.0);
		const FVector Where(Mid.X + FMath::Cos(A) * R, Mid.Y + FMath::Sin(A) * R, 17.0 + 3.1 * i + 2.2 * FMath::Sin(Clock * 0.23 + i * 2.1) + GullFear * 0.3);
		Gull->SetRelativeLocationAndRotation(Where * 100.0, FRotator(3.0 * FMath::Cos(Clock * 0.23 + i * 2.1), FMath::RadiansToDegrees(A) + 90.0 * Turn, 17.0 * Turn));
		const float Flap = GullFear > 0.f ? 1.f : static_cast<float>(FMath::SmoothStep(0.15, 0.55, FMath::Sin(Clock * 0.45 + i * 1.7)));
		Gull->SetCustomPrimitiveDataFloat(1, Flap);
	}
}

void AA9ExpeditionController::TickDawn()
{
	TickEveningSky(GetWorld()->GetDeltaSeconds());
	const double Alt = Sim.EarthAltitude();
	// Rampada güneş ufkun altındadır. Roket yükseldikçe Dünya'nın gölgesinden çıkar: 9 km'de gün ışığı.
	float Want = 0.f;
	if (Phase == EA9ExPhase::Preflight) { Want = 1.f; }
	else if (Phase == EA9ExPhase::Countdown) { Want = 1.f - 0.10f * FMath::Clamp(PhaseTime / 20.f, 0.f, 1.f); }
	else if (Phase == EA9ExPhase::Ascent) { Want = 0.90f * (1.f - static_cast<float>(FMath::SmoothStep(500.0, 9000.0, Alt))); }
	if (CVarDawn.GetValueOnGameThread() >= 0.f && Phase <= EA9ExPhase::Ascent) { Want = FMath::Min(CVarDawn.GetValueOnGameThread(), 1.f); }
	// İlk kalkış güneşli, açık bir sabahtır (sahibin kararı, 25 Aralık); sonrakiler sırayla yağışlı şafak ve açık gündüz.
	if (Morning < 0) { static int32 Seen = 0; Morning = (Seen++ + 1) % 2; UE_LOG(LogA9Expedition, Display, TEXT("[A9] Kalkış sabahı: %s"), Morning ? TEXT("gündüz") : TEXT("şafak")); }
	const bool bDayTime = Morning == 1 && !bClearDawn && CVarDawn.GetValueOnGameThread() < 0.f && CVarSky.GetValueOnGameThread() == 0;
	if (bDayTime && Phase <= EA9ExPhase::Ascent) { Want = 0.f; }
	if ((AtHome() || AtTown()) && CVarDawn.GetValueOnGameThread() < 0.f) { Want = FMath::Lerp(0.20f, 1.f, FMath::SmoothStep(0.25f, 1.f, HomeHour())); Want = FMath::Max(Want, 0.62f * StormNow); }
	const bool bNoon = TownNoon() && CVarDawn.GetValueOnGameThread() < 0.f;
	if (bNoon) { Want = 0.f; }
	Dawn = Want;
	bFairDay = bDayTime && Phase <= EA9ExPhase::Ascent;
	SetParam(TEXT("Safak"), Dawn);
	const bool bPad = Phase <= EA9ExPhase::Ascent;
	const int32 Sky = bDayTime || bClearDawn ? 3 : CVarSky.GetValueOnGameThread();
	const bool bFlakes = !bEvening && (Sky == 2 || (Sky == 0 && bSnow));
	const float Falling = bEvening ? 0.85f * StormNow : !bPad || Sky == 3 ? 0.f : Wet * (1.f - static_cast<float>(FMath::SmoothStep(1700.0, 2300.0, Alt)));      // bulut tabanı 2,2 km
	SetParam(TEXT("Yagis"), Falling); RainNow = Falling;
	SetParam(TEXT("Karli"), bFlakes ? 1.f : 0.f);
	if (Rain && RainMID)
	{
		const bool bSeen = Falling > 0.01f && bCinematic && !UnderRoof();
		Rain->SetVisibility(bSeen);
		if (bSeen) { Rain->SetWorldLocation(Camera->GetComponentLocation()); RainMID->SetScalarParameterValue(TEXT("Ortu"), 1.f - static_cast<float>(FMath::Clamp(Sim.EarthOrbit().VerticalSpeed / 60.0, 0.0, 0.8))); }
	}
	if (Pane && PaneMID)
	{
		// Pencerenin dışı: karda kenarda kırağı, yağmurda damla. Kalkışta G damlaları aşağı çeker, hızlanan hava cam yüzünü siler.
		const UA9CabinSubsystem* Cabin = GetWorld()->GetSubsystem<UA9CabinSubsystem>();
		const float Gone = Phase == EA9ExPhase::Ascent ? 1.f - FMath::Clamp((PhaseTime - 6.f) / 22.f, 0.f, 1.f) : 1.f;
		const float Drops = bPad && Sky != 3 && !bFlakes ? Wet * Gone : 0.f, Rime = bPad && Sky != 3 && bFlakes ? Wet * Gone : 0.f;
		const bool bSeen = !bCinematic && Cabin && Cabin->IsBuilt() && Drops + Rime > 0.01f;
		Pane->SetVisibility(bSeen);
		if (bSeen)
		{
			PaneSlide += GetWorld()->GetDeltaSeconds() * (Phase == EA9ExPhase::Ascent ? 0.10f * static_cast<float>(Sim.GLoad) : 0.004f);
			const FTransform F = Cabin->GetFrame();
			Pane->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXY(FVector::RightVector, FVector::DownVector).ToQuat(), FVector(137.5, 0.0, 503.0), FVector(1.44, 0.58, 1.0)) * F);
			PaneMID->SetScalarParameterValue(TEXT("Damla"), Drops); PaneMID->SetScalarParameterValue(TEXT("Kiragi"), Rime); PaneMID->SetScalarParameterValue(TEXT("Kay"), PaneSlide);
		}
	}
	if (RainLoop)
	{
		const float V = bFlakes ? 0.f : Falling * (bCinematic ? (UnderRoof() ? 0.34f : 0.62f - 0.44f * InTunnel()) : (Phase <= EA9ExPhase::Countdown ? 0.16f : 0.f));
		RainLoop->SetVolumeMultiplier(FMath::Max(FMath::FInterpTo(RainLoop->VolumeMultiplier, V, GetWorld()->GetDeltaSeconds(), 3.f), 0.001f));
		RainLoop->SetPitchMultiplier(UnderRoof() || !bCinematic ? 0.8f : 1.f);
	}
	SetParam(TEXT("Buzlu"), Phase < EA9ExPhase::Ascent ? 1.f : (Phase == EA9ExPhase::Ascent ? 1.f - FMath::Clamp(PhaseTime / 26.f, 0.f, 1.f) : 0.f));
	const float Fire = bPad && Sim.Stage == 0 ? static_cast<float>(Sim.Throttle) * (0.93f + 0.07f * FMath::PerlinNoise1D(Clock * 21.f)) : 0.f;
	SetParam(TEXT("AlevGuc"), Fire);
	if (bPad)
	{
		const FVector O = Site->GetComponentLocation(), F = Stack->GetComponentLocation() - Stack->GetUpVector() * (PivotM + 16.0) * 100.0;
		SetParam(TEXT("Saha"), FLinearColor(O.X, O.Y, O.Z));
		SetParam(TEXT("Alev"), FLinearColor(F.X, F.Y, F.Z));
	}
	if (ULightComponent* L = SunLight.Get(); L && !FMath::IsNearlyEqual(DawnSet, Dawn + (bNoon ? 5.f : (AtHome() || AtTown()) ? 2.f + HomeHour() : 0.f), 0.002f))
	{
		DawnSet = Dawn + (bNoon ? 5.f : (AtHome() || AtTown()) ? 2.f + HomeHour() : 0.f);
		const float K = FMath::Pow(1.f - Dawn, 1.5f);
		L->SetIntensity(SunFull * K);
		// Sabah güneşi hava içinden geçer: Dünya'da ışık Ay'dakinden sıcaktır, gölge gökten mavi kalır.
		L->SetLightColor(FMath::Lerp(SunTint * FLinearColor(1.f, 0.94f, 0.83f), FLinearColor(1.f, 0.52f, 0.22f), FMath::Min(FMath::Max(Dawn * 1.3f, bNoon ? 0.f : (AtHome() || AtTown()) ? 0.42f + 0.4f * HomeHour() : 0.f), 1.f)));
		if (UA9CabinSubsystem* Cabin = GetWorld()->GetSubsystem<UA9CabinSubsystem>()) { Cabin->SetSunScale(K); }
	}
}

// ---------------------------------------------------------------------------
// Buz
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickIce(float Dt)
{
	if (!Ice) { return; }
	const bool bOn = Phase <= EA9ExPhase::Ascent && Sim.EarthAltitude() < 2500.0;
	Ice->SetVisibility(bOn && bCinematic);
	if (!bOn) { return; }
	const float T = Phase == EA9ExPhase::Countdown ? PhaseTime - 20.f : (Phase == EA9ExPhase::Ascent ? PhaseTime : -100.f);
	const FVector Rocket = Stack->GetComponentLocation() - Site->GetComponentLocation() - FVector(0, 0, PivotM * 100.0);
	const float Rise = Phase == EA9ExPhase::Ascent ? static_cast<float>(Sim.EarthOrbit().VerticalSpeed) * 100.f : 0.f;
	auto Drop = [&](float Size)
	{
		FIce& N = Ices[NextIce];
		NextIce = (NextIce + 1) % Ices.Num();
		const double A = FMath::FRand() * UE_TWO_PI, Z = FMath::FRand() < 0.6f ? FMath::FRandRange(20.0, 26.5) : FMath::FRandRange(46.0, 52.0);
		N.P = Rocket + FVector(FMath::Cos(A) * 548.0, FMath::Sin(A) * 548.0, Z * 100.0);
		N.V = FVector(FMath::Cos(A) * FMath::FRandRange(20.0, 130.0), FMath::Sin(A) * FMath::FRandRange(20.0, 130.0), Rise);
		N.R = FRotator(FMath::FRand() * 360.0, FMath::FRand() * 360.0, 0.0);
		N.Spin = FRotator(FMath::FRandRange(-260.0, 260.0), FMath::FRandRange(-180.0, 180.0), FMath::FRandRange(-260.0, 260.0));
		N.Size = Size; N.Age = 0.f;
	};
	IceWait -= Dt;
	if (IceWait <= 0.f)
	{
		if (T < -3.f) { IceWait = FMath::FRandRange(0.7f, 2.6f); Drop(FMath::FRandRange(0.10f, 0.30f)); }
		else if (T < 9.f) { IceWait = 0.05f; for (int32 i = 0; i < 2; ++i) { Drop(FMath::FRandRange(0.10f, 0.85f)); } }
		else { IceWait = 1.f; }
	}
	const FVector To = Site->GetComponentLocation() - Ice->GetComponentLocation();
	for (int32 i = 0; i < Ices.Num(); ++i)
	{
		FIce& N = Ices[i];
		const bool bLive = N.Age < 7.f && N.P.Z > DeckM * 100.0;
		if (bLive) { N.Age += Dt; N.V.Z -= 980.665 * Dt; N.P += N.V * Dt; N.R += N.Spin * Dt; }
		Ice->UpdateInstanceTransform(i, bLive ? FTransform(N.R, To + N.P, FVector(N.Size, N.Size * 0.72, FMath::Max(N.Size * 0.09, 0.02))) : FTransform(FQuat::Identity, FVector::ZeroVector, FVector(0.0001)), false, false, true);
	}
	Ice->MarkRenderStateDirty();
}

// ---------------------------------------------------------------------------
// Alev, buhar konisi, kıvılcım
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickCards()
{
	if (Cards.Num() < 3) { return; }
	const FVector Up = Stack->GetUpVector(), Eye = Camera->GetComponentLocation();
	const double Alt = Sim.EarthAltitude();
	const FA9Orbit O = Sim.EarthOrbit();
	const float P = static_cast<float>(Sim.Throttle);
	// Kart, ekseni roket boyunca duran ve o eksende kameraya dönen bir levhadır. Düzlem 1 m, +Y aşağı.
	auto Lay = [&](int32 i, bool bOn, const FVector& Mid, double Wide, double Long, float Power)
	{
		if (!Cards[i] || !CardMIDs[i]) { return; }
		Cards[i]->SetVisibility(bOn);
		if (!bOn) { return; }
		const FVector N = FVector::VectorPlaneProject(Eye - Mid, Up).GetSafeNormal();
		if (N.IsNearlyZero()) { Cards[i]->SetVisibility(false); return; }
		Cards[i]->SetWorldLocationAndRotation(Mid, FRotationMatrix::MakeFromZY(N, -Up).ToQuat());
		Cards[i]->SetWorldScale3D(FVector(Wide, Long, 1.0));
		CardMIDs[i]->SetScalarParameterValue(TEXT("Guc"), Power);
		CardMIDs[i]->SetScalarParameterValue(TEXT("Saat"), Clock);
	};
	const FVector Tail = Stack->GetComponentLocation() - Up * PivotM * 100.0;
	const bool bFirst = bCinematic && Phase <= EA9ExPhase::Ascent && Sim.Stage == 0;
	// Ses hızı geçişi: genişleyen havada su buharı yoğuşur, omuzda bir an koni belirir.
	const double Speed = FMath::Sqrt(FMath::Square(O.HorizontalSpeed - 408.0) + FMath::Square(O.VerticalSpeed)), Mach = Speed / FMath::Max(340.0 - 0.0041 * Alt, 295.0);
	const float Cone = static_cast<float>(FMath::Exp(-FMath::Square((Mach - 1.0) / 0.075)) * FMath::Clamp((12000.0 - Alt) / 3000.0, 0.0, 1.0));
	Lay(1, bFirst && Phase == EA9ExPhase::Ascent && Cone > 0.03f, Tail + Up * 6900.0, 27.0, 27.0, Cone * 0.40f * (0.85f + 0.15f * FMath::PerlinNoise1D(Clock * 9.f)));
	const float Spark = Phase == EA9ExPhase::Countdown ? PhaseTime - 17.f : -1.f;
	if (CardMIDs[2]) { CardMIDs[2]->SetScalarParameterValue(TEXT("Buyu"), FMath::Clamp(Spark * 1.6f, 0.05f, 1.f)); }
	Lay(2, bFirst && Spark > 0.f && Spark < 0.9f, Tail - Up * 500.0, 26.0, 26.0, 1.2f * FMath::Clamp(1.f - Spark / 0.9f, 0.f, 1.f));
}

// ---------------------------------------------------------------------------
// Beden: sarsıntı, göz, kabin sesleri, kalp
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickRide(float Dt)
{
	auto Set = [Dt](UAudioComponent* C, float V, float Pitch) { if (C) { C->SetVolumeMultiplier(FMath::Max(FMath::FInterpTo(C->VolumeMultiplier, V, Dt, 4.f), 0.001f)); C->SetPitchMultiplier(Pitch); } };
	const bool bClimb = Phase == EA9ExPhase::Ascent, bLaunch = bClimb || Phase == EA9ExPhase::Countdown, bPad = Phase <= EA9ExPhase::Countdown;
	// Geri sayımda lamba denemesi: bütün uyarı kutucukları üç saniye yanar (Apollo'daki gibi: yanmayan lamba arızalıdır).
	const bool bLamps = Phase == EA9ExPhase::Countdown && PhaseTime > 3.f && PhaseTime < 6.f;
	if (bLamps != bLampTest)
	{
		bLampTest = bLamps;
		for (TActorIterator<ACockpitAnnunciatorPanel> It(GetWorld()); It; ++It) { It->SetLampTest(bLamps); }
	}
	const double Alt = Sim.EarthAltitude();
	const float P = static_cast<float>(Sim.Throttle);
	float Rumble = 0.f, Buffet = 0.f, Pogo = 0.f, Whip = 0.f;
	if (bLaunch)
	{
		const bool bFirst = Sim.Stage == 0;
		const FA9Orbit O = Sim.EarthOrbit();
		const double Speed = FMath::Sqrt(FMath::Square(O.HorizontalSpeed - 408.0) + FMath::Square(O.VerticalSpeed)), Mach = Speed / FMath::Max(340.0 - 0.0041 * Alt, 295.0);
		// Gürleme en güçlü rampadadır: ses yerden geri döner. Yükseldikçe azalır.
		Rumble = P * (bFirst ? FMath::Lerp(0.42f, 1.f, static_cast<float>(FMath::Exp(-Alt / 1400.0))) : 0.20f);
		if (bClimb && bFirst)
		{
			const float Q = static_cast<float>(Sim.DynamicQ / 33000.0);
			Buffet = Q * (0.50f + 0.80f * static_cast<float>(FMath::Exp(-FMath::Square((Mach - 1.08) / 0.38))));
			const double Left = P > 0.05f ? Sim.Prop / (Sim.ThrustNow() / (283.0 * FSim::G0)) : 1000.0;
			Pogo = 0.62f * static_cast<float>(FMath::Clamp((34.0 - Left) / 8.0, 0.0, 1.0) * FMath::Clamp(Left / 1.5, 0.0, 1.0));
			Whip = FMath::Exp(-PhaseTime / 6.5f);
		}
	}
	const float G = bClimb ? static_cast<float>(Sim.GLoad) : 1.f;
	if (UA9RideShake* Ride = UA9RideShake::Get(GetWorld()->GetFirstPlayerController()); Ride && (bLaunch || Phase == EA9ExPhase::Failed))
	{
		const float Out = bCinematic ? 0.f : 1.f;      // dış kameranın kendi sarsıntısı vardır
		if (Phase != EA9ExPhase::Failed) { Ride->Drive(Rumble * Out, Buffet * Out, Pogo * Out, Whip * Out, bCinematic ? 1.f : G); Ride->Strain(G, Dt * static_cast<float>(Warp)); }
	}
	const float In = bCinematic ? 0.f : 1.f;
	Set(RattleLoop, In * FMath::Min(Buffet * 0.75f + Rumble * 0.34f + Pogo * 0.55f + Whip * 0.25f, 1.f), 1.f + 0.08f * Buffet);
	Set(AirLoop, In * FMath::Min(Buffet, 1.f) * 0.95f, 0.92f + 0.14f * Buffet);
	Set(PogoLoop, In * Pogo * 0.9f, 1.f);
	Set(VentLoop, bPad && bCinematic ? 0.32f : 0.f, 1.f);

	// Soğuyan deponun inlemesi: yakıtlı roket hiç susmaz.
	if (bPad && (CreakWait -= Dt) <= 0.f)
	{
		CreakWait = FMath::FRandRange(6.f, 15.f);
		PlayOne(*FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_%d"), FMath::RandRange(1, 3)), bCinematic ? 0.34f : 0.13f, FMath::FRandRange(0.82f, 1.08f));
	}
	// Kalp: Apollo 11 kalkışında ölçülen değerler 88-110 atım/dk (NASA). Sarsıntı ve G ile hızlanır.
	const float Fear = Phase == EA9ExPhase::Countdown ? 0.25f + 0.55f * PhaseTime / 20.f : (bClimb ? FMath::Clamp(0.45f + 0.5f * Buffet + (G - 1.f) * 0.10f, 0.f, 1.f) : 0.f);
	if (Fear > 0.2f && !bCinematic && (BeatWait -= Dt) <= 0.f)
	{
		BeatWait = 60.f / FMath::Lerp(84.f, 132.f, Fear);
		PlayOne(TEXT("/Game/_Project/Audio/A9/SW_A9_Kalp"), 0.10f + 0.42f * Fear, FMath::Lerp(0.95f, 1.06f, Fear));
	}
}
