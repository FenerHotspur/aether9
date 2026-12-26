// SpacecraftActor.cpp

#include "Spacecraft/SpacecraftActor.h"

#include "Mission/A9Coach.h"
#include "Gamepad/A9Gamepad.h"
#include "Audio/RadioComponent.h"
#include "Audio/SpacecraftAudioComponent.h"
#include "Camera/HullCameraDirectorComponent.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Cockpit/CockpitLightDriverComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Mission/MissionDataAsset.h"
#include "Mission/MissionDirectorSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Rendering/RenderBudgetDirectorComponent.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/FailureDirectorComponent.h"
#include "Spacecraft/RegolithDustComponent.h"
#include "Engine/Engine.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Spacecraft/SpacecraftWarnings.h"
#include "TimerManager.h"

ASpacecraftActor::ASpacecraftActor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;

	HullMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HullMesh"));
	SetRootComponent(HullMesh);
	HullMesh->SetSimulatePhysics(true);
	HullMesh->SetEnableGravity(false); // Yerçekimi uçuş bileşeninden gelir
	HullMesh->SetCollisionProfileName(TEXT("PhysicsActor"));
	// Pilot gövde çarpışma hacminin İÇİNDE oturur; bakış taraması (Visibility)
	// gövdeye takılmasın. Şalterler ve iç paneller kendi Visibility çarpışmasını taşır.
	HullMesh->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
	HullMesh->SetNotifyRigidBodyCollision(true); // Yere temas olayı
	HullMesh->BodyInstance.bUseCCD = true;       // Hızlı inişte zeminden geçmesin

	SeatSocket = CreateDefaultSubobject<USceneComponent>(TEXT("SeatSocket"));
	SeatSocket->SetupAttachment(HullMesh);

	FlightComponent = CreateDefaultSubobject<USpacecraftFlightComponent>(TEXT("FlightComponent"));
	SystemsComponent = CreateDefaultSubobject<UShipSystemsComponent>(TEXT("SystemsComponent"));
	TelemetryComponent = CreateDefaultSubobject<USpacecraftTelemetryComponent>(TEXT("TelemetryComponent"));
	GuidanceComputer = CreateDefaultSubobject<UGuidanceComputerComponent>(TEXT("GuidanceComputer"));
	FailureDirector = CreateDefaultSubobject<UFailureDirectorComponent>(TEXT("FailureDirector"));
	RegolithDust = CreateDefaultSubobject<URegolithDustComponent>(TEXT("RegolithDust"));
	CautionWarningComponent = CreateDefaultSubobject<UCautionWarningComponent>(TEXT("CautionWarningComponent"));
	CameraDirector = CreateDefaultSubobject<UHullCameraDirectorComponent>(TEXT("CameraDirector"));
	LightDriver = CreateDefaultSubobject<UCockpitLightDriverComponent>(TEXT("LightDriver"));
	Audio = CreateDefaultSubobject<USpacecraftAudioComponent>(TEXT("Audio"));
	Radio = CreateDefaultSubobject<URadioComponent>(TEXT("Radio"));
	RenderBudget = CreateDefaultSubobject<URenderBudgetDirectorComponent>(TEXT("RenderBudget"));
}

bool ASpacecraftActor::IsCockpitViewActive() const
{
	return !CameraDirector->IsExternalViewActive();
}

bool ASpacecraftActor::ShouldSwitchesCollide() const
{
	if (!bDisableSwitchCollisionInFlight)
	{
		return true;
	}
	// Pilot yokken (editör testi) açık kalsın.
	return !SeatedPilot || SeatedPilot->GetControlMode() == EAstronautControlMode::Panel;
}

void ASpacecraftActor::SetSwitchCollision(bool bActive)
{
	for (const TPair<FName, TWeakObjectPtr<ABaseCockpitSwitch>>& Pair : SwitchesById)
	{
		if (ABaseCockpitSwitch* Switch = Pair.Value.Get())
		{
			Switch->SetCollisionActive(bActive);
		}
	}
}

void ASpacecraftActor::HandlePilotModeChanged(EAstronautControlMode NewMode, bool bLocked)
{
	SetSwitchCollision(ShouldSwitchesCollide());
}

ASpacecraftActor* ASpacecraftActor::FindOwningSpacecraft(const AActor* CockpitActor)
{
	// Bağlanma zincirini yukarı izle (makul bir derinlik sınırıyla).
	const AActor* Current = CockpitActor;
	for (int32 Depth = 0; Current && Depth < 16; ++Depth)
	{
		if (const ASpacecraftActor* Craft = Cast<ASpacecraftActor>(Current))
		{
			return const_cast<ASpacecraftActor*>(Craft);
		}
		Current = Current->GetAttachParentActor();
	}
	return nullptr;
}

void ASpacecraftActor::BeginPlay()
{
	Super::BeginPlay();

	HullMesh->OnComponentHit.AddDynamic(this, &ASpacecraftActor::HandleHullHit);
	ThrottleLever = FMath::Clamp(InitialThrottleLever, 0.f, 1.f);

	// Şalterlerin kendi BeginPlay'i (başlangıç konumu) bitsin diye bir kare bekle.
	GetWorldTimerManager().SetTimerForNextTick(this, &ASpacecraftActor::RegisterCockpitSwitches);

	// Görev yöneticisine kendini bildir (görev bu aracı bekliyor olabilir).
	if (UGameInstance* GameInstance = GetGameInstance())
	{
		if (UMissionDirectorSubsystem* Director = GameInstance->GetSubsystem<UMissionDirectorSubsystem>())
		{
			Director->RegisterSpacecraft(this);
		}
	}
}

void ASpacecraftActor::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UGameInstance* GameInstance = GetGameInstance())
	{
		if (UMissionDirectorSubsystem* Director = GameInstance->GetSubsystem<UMissionDirectorSubsystem>())
		{
			Director->UnregisterSpacecraft(this);
		}
	}

	Super::EndPlay(EndPlayReason);
}

ABaseCockpitSwitch* ASpacecraftActor::FindSwitchById(FName SwitchId) const
{
	const TWeakObjectPtr<ABaseCockpitSwitch>* Found = SwitchesById.Find(SwitchId);
	return Found ? Found->Get() : nullptr;
}

void ASpacecraftActor::ApplyMissionProfile(const UMissionDataAsset* Mission)
{
	if (!Mission)
	{
		return;
	}

	// Ortam ve kontrol
	FlightComponent->SetGravity(Mission->GravityDirection, Mission->GravityAccel);
	ControlScheme = Mission->ControlScheme;
	CameraDirector->SetMaxCameras(Mission->NumHullCameras);
	CameraDirector->SetPlayerControlLocked(Mission->bCinematicCameraLock);

	// Kaynaklar ve elektronik
	SystemsComponent->SetResourceLevels(
		Mission->InitialMainFuelKg, Mission->InitialRCSFuelKg, Mission->InitialO2TankKg, Mission->InitialBatteryWh);
	SystemsComponent->SetElectronicsWarmupSeconds(Mission->ElectronicsWarmupSeconds);

	// Bilgisayarı olan dönemlerde başlangıç programı
	if (Mission->TechLevel != ECockpitTechLevel::VacuumTube)
	{
		GuidanceComputer->SetProgram(Mission->InitialProgram);
	}

	// Telsiz metinleri
	Radio->SetLineTable(Mission->RadioLines);

	// Hareket
	ThrottleLever = FMath::Clamp(Mission->InitialThrottleLever, 0.f, 1.f);
	HullMesh->SetPhysicsLinearVelocity(Mission->InitialVelocity);
	bHasLanded = false;
	FlightComponent->SetSurfaceContact(false);

	K2_OnMissionProfileApplied(Mission);
}

void ASpacecraftActor::RegisterCockpitSwitches()
{
	TArray<AActor*> Attached;
	GetAttachedActors(Attached, /*bResetArray*/ true, /*bRecursivelyIncludeAttachedActors*/ true);

	for (AActor* Actor : Attached)
	{
		if (ABaseCockpitSwitch* Switch = Cast<ABaseCockpitSwitch>(Actor))
		{
			RegisterSwitchWithSystems(Switch);
		}

		// Demo kokpit: araca kaynakli ek temas govdeleri (ör. iniş ayakları, "A9_Temas" etiketli).
		// Temas olayları gövdenin kendisi gibi işlenir. Etiket yoksa davranış değişmez (L_Test).
		if (Actor && Actor->ActorHasTag(TEXT("A9_Temas")))
		{
			TArray<UPrimitiveComponent*> Prims;
			Actor->GetComponents<UPrimitiveComponent>(Prims);
			for (UPrimitiveComponent* Prim : Prims)
			{
				Prim->SetNotifyRigidBodyCollision(true);
				Prim->OnComponentHit.AddUniqueDynamic(this, &ASpacecraftActor::HandleHullHit);
			}
		}
	}

	for (ABaseCockpitSwitch* Switch : ExtraSwitches)
	{
		RegisterSwitchWithSystems(Switch);
	}
}

void ASpacecraftActor::RegisterSwitchWithSystems(ABaseCockpitSwitch* Switch)
{
	if (!Switch)
	{
		return;
	}

	if (!Switch->GetSwitchId().IsNone())
	{
		SwitchesById.Add(Switch->GetSwitchId(), Switch);
	}
	Switch->SetCollisionActive(ShouldSwitchesCollide());

	// Her bileşen yalnızca kendi SwitchId'lerini dinler; ilgisiz şalterleri yok sayar.
	SystemsComponent->RegisterSwitch(Switch);
	GuidanceComputer->RegisterSwitch(Switch);
	CautionWarningComponent->RegisterSwitch(Switch);

	const FName Id = Switch->GetSwitchId();
	if (Id == EngineStopSwitchId || Id == AbortSwitchId)
	{
		Switch->OnSwitchChanged.AddUniqueDynamic(this, &ASpacecraftActor::HandleCockpitSwitch);
	}
}

void ASpacecraftActor::HandleCockpitSwitch(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue)
{
	if (!Switch || NewPosition <= 0)
	{
		return; // Yalnızca basış anı
	}

	const FName Id = Switch->GetSwitchId();
	if (Id == EngineStopSwitchId)
	{
		SetThrottleLever(0.f);
	}
	else if (Id == AbortSwitchId)
	{
		OnAbortRequested.Broadcast();
	}
}

void ASpacecraftActor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// Oyuncu pawn'ı bizden sonra doğmuş olabilir; oturana kadar dene.
	if (bAutoSeatPlayer && !SeatedPilot)
	{
		if (AAstronautPawn* Pilot = Cast<AAstronautPawn>(UGameplayStatics::GetPlayerPawn(this, 0)))
		{
			SeatPilot(Pilot);
		}
	}

	// Panel modu kokpit işidir: dış kameradayken panele geçilirse kokpite dön.
	// (Sinematik görevlerde kamera yalnızca senaryonundur.)
	if (SeatedPilot
		&& !CameraDirector->IsPlayerControlLocked()
		&& SeatedPilot->GetControlMode() == EAstronautControlMode::Panel
		&& CameraDirector->IsExternalViewActive())
	{
		CameraDirector->ReturnToCockpit();
	}

	// Kalkış: yüzeyden ayrılınca iniş durumu silinir, sonraki temas yeniden sayılır.
	if (bHasLanded)
	{
		const FSpacecraftTelemetry& Telemetry = TelemetryComponent->GetTelemetry();
		// Devrilme: eğimli zemine / kayaya inişte araç yan yatarsa
		if (!bTipOverReported && Telemetry.TiltDeg > TipOverTiltDeg && Telemetry.TrueAltitude < LiftoffResetAltitudeM)
		{
			bTipOverReported = true;
			UE_LOG(LogTemp, Warning, TEXT("Aether9: ARAÇ DEVRİLDİ (eğim %.0f°)"), Telemetry.TiltDeg);
			if (GEngine)
			{
				GEngine->AddOnScreenDebugMessage(-1, 12.f, FColor::Red, FString::Printf(TEXT("ARAÇ DEVRİLDİ - eğim %.0f° (görev başarısız)"), Telemetry.TiltDeg));
			}
			if (GuidanceComputer)
			{
				GuidanceComputer->TriggerProgramAlarm(1503);
			}
		}
		if (Telemetry.TrueAltitude > LiftoffResetAltitudeM)
		{
			bTipOverReported = false;
			bHasLanded = false;
			FlightComponent->SetSurfaceContact(false);
			CautionWarningComponent->SetWarning(Aether9Warnings::Contact, false);
		}
	}

	UpdatePilotInput(DeltaSeconds);
	UpdatePilotFeedback();
}

void ASpacecraftActor::SeatPilot(AAstronautPawn* Pilot)
{
	if (!Pilot || Pilot == SeatedPilot)
	{
		return;
	}

	SeatedPilot = Pilot;
	Pilot->AttachToComponent(SeatSocket, FAttachmentTransformRules::SnapToTargetNotIncludingScale);

	// Uçuş modunda şalter çarpışması kapanır, Panel modunda açılır.
	Pilot->OnControlModeChanged.AddUniqueDynamic(this, &ASpacecraftActor::HandlePilotModeChanged);
	SetSwitchCollision(ShouldSwitchesCollide());

	// Gövde kameraları: pilotun kamera istekleri yönetmene gider.
	CameraDirector->SetPilot(Pilot);
	Pilot->OnCycleExternalCameraRequested.AddUniqueDynamic(CameraDirector.Get(), &UHullCameraDirectorComponent::PlayerCycleCamera);
	Pilot->OnCockpitViewRequested.AddUniqueDynamic(CameraDirector.Get(), &UHullCameraDirectorComponent::PlayerReturnToCockpit);
}

// ---------------------------------------------------------------------------
// Pilot -> araç
// ---------------------------------------------------------------------------

void ASpacecraftActor::ResetLandingState()
{
	bHasLanded = false;
	FlightComponent->SetSurfaceContact(false);
	CautionWarningComponent->SetWarning(Aether9Warnings::Contact, false);
	if (GuidanceComputer)
	{
		GuidanceComputer->ResetDescent();
	}
}

void ASpacecraftActor::SetThrottleLever(float NewValue)
{
	ThrottleLever = FMath::Clamp(NewValue, 0.f, 1.f);
}

void ASpacecraftActor::UpdatePilotInput(float DeltaSeconds)
{
	// Panel modunda (basılı tutma ya da kilit) uçuş girdileri kilitlidir:
	// dönme komutu sıfır (RCS yönelimi tutar), gaz kolu OLDUĞU YERDE kalır.
	const bool bFlightMode = SeatedPilot && SeatedPilot->GetControlMode() == EAstronautControlMode::Flight;

	// Güdüm bilgisayarı gazı devralabilir: temas sondası motoru kestiyse sıfır, P66'da otomatik.
	const bool bEngineStopped = GuidanceComputer && GuidanceComputer->IsEngineStopLatched();
	const bool bAutoThrottle = !bEngineStopped && GuidanceComputer && GuidanceComputer->HasThrottleAuthority();

	if (!bFlightMode)
	{
		if (bEngineStopped)
		{
			ThrottleLever = 0.f;
		}
		else if (bAutoThrottle)
		{
			ThrottleLever = GuidanceComputer->UpdateAutoThrottle(DeltaSeconds);
		}
		FlightComponent->SetRotationInput(FVector::ZeroVector);
		FlightComponent->SetTranslationInput(FVector::ZeroVector);
		FlightComponent->SetMainThrottle(ControlScheme == ESpacecraftControlScheme::Landing && !FlightComponent->IsHeldFull() ? ThrottleLever : 0.f);
		return;
	}

	// Sefer gemiyi yerinde tutarken (kenetlenme, istasyon, dönüş) iniş aracının ana motoru yanmaz; tetikler yalnız küçük iticilerdir.
	if (FlightComponent->IsHeldFull())
	{
		ThrottleLever = 0.f;
		FlightComponent->SetMainThrottle(0.f);
		FlightComponent->SetTranslationInput(FVector::ZeroVector);
		// Çubuk burada sefer gemisini çevirir; duran iniş aracının iticileri buna karışmaz. Yoksa her kıpırdanışta gövdeye vuruş sesi ve kumandaya titreşim gidiyordu (sahibin 26 Aralık 20:11 bildirimi).
		FlightComponent->SetRotationInput(FVector::ZeroVector);
		return;
	}

	const FVector2D Stick = SeatedPilot->GetAttitudeInput();
	const float Yaw = SeatedPilot->GetYawInput();
	const float Increase = SeatedPilot->GetThrottleIncreaseInput();
	const float Decrease = SeatedPilot->GetThrottleDecreaseInput();

	// Easy Drive: gaz ve denge bilgisayarda. Oyuncunun çubuğu "nereye", tetikleri "yukarı / aşağı" demektir.
	UA9CoachSubsystem* Coach = GetWorld()->GetSubsystem<UA9CoachSubsystem>();
	FVector2D Tilt;
	float Lever = 0.f;
	const bool bDrive = ControlScheme == ESpacecraftControlScheme::Landing && !bEngineStopped && Coach && Coach->Drive(this, DeltaSeconds, Stick, Increase, Decrease, Tilt, Lever);
	FlightComponent->SetQuickTilt(bDrive);
	if (bDrive)
	{
		ThrottleLever = Lever;
		FlightComponent->SetMainThrottle(ThrottleLever);
		FlightComponent->SetRotationInput(FVector(Tilt.X, Tilt.Y, Yaw * 0.7f));
		FlightComponent->SetTranslationInput(FVector::ZeroVector);
		return;
	}
	if (ControlScheme == ESpacecraftControlScheme::Landing)
	{
		if (bEngineStopped)
		{
			ThrottleLever = 0.f;
		}
		else if (bAutoThrottle)
		{
			// P66: tetikler gazı değil hedef alçalma hızını değiştirir (ROD düğmesi gibi).
			GuidanceComputer->NudgeTargetSinkRate((Increase - Decrease) * RateOfDescentNudge * DeltaSeconds);
			ThrottleLever = GuidanceComputer->UpdateAutoThrottle(DeltaSeconds);
		}
		else
		{
			// Kalıcı gaz kolu: tetik ne kadar basılıysa kol o hızla hareket eder.
			ThrottleLever = FMath::Clamp(ThrottleLever + (Increase - Decrease) * ThrottleLeverRate * A9Gamepad::ThrottleScale() * DeltaSeconds, 0.f, 1.f);
		}

		FlightComponent->SetMainThrottle(ThrottleLever);
		FlightComponent->SetRotationInput(FVector(Stick.X, Stick.Y, Yaw)); // roll, pitch, yaw
		FlightComponent->SetTranslationInput(FVector::ZeroVector);
	}
	else
	{
		ThrottleLever = 0.f;
		FlightComponent->SetMainThrottle(0.f);
		FlightComponent->SetRotationInput(FVector(0.0, 0.0, Yaw));
		FlightComponent->SetTranslationInput(FVector(Increase - Decrease, Stick.X, Stick.Y)); // ileri, sağ, yukarı
	}
}

// ---------------------------------------------------------------------------
// Araç -> pilot
// ---------------------------------------------------------------------------

void ASpacecraftActor::UpdatePilotFeedback()
{
	if (!SeatedPilot)
	{
		return;
	}

	// Gövde titreşimi: ana motor baskın, RCS ince bir katkı.
	const float Vibration = FMath::Clamp(
		FlightComponent->GetActualThrottle() + FlightComponent->GetRCSActivity() * 0.12f, 0.f, 1.f);
	SmoothVibration = FMath::FInterpTo(SmoothVibration, Vibration, GetWorld()->GetDeltaSeconds(), Vibration > SmoothVibration ? 4.f : 2.5f);
	SeatedPilot->SetEngineVibration(SmoothVibration < 0.004f ? 0.f : SmoothVibration);

	// Stres tek kaynaktan gelir (ses bileşeni): oksijen, alçalma tehlikesi, alarmlar.
	// Aynı değer nefes sesini, vizör buğusunu ve kalp atışını birlikte sürer.
	SeatedPilot->SetStressLevel(Audio->GetStress());

	// Hipokside görüş kenarlardan kararır.
	SeatedPilot->SetGForceVignette(Audio->GetHypoxia() * 0.85f);
}

void ASpacecraftActor::HandleHullHit(UPrimitiveComponent* HitComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
	FVector NormalImpulse, const FHitResult& Hit)
{
	if (bHasLanded || !OtherActor || OtherActor == this || OtherActor == SeatedPilot || OtherActor->IsAttachedTo(this))
	{
		return;
	}

	bHasLanded = true;
	FlightComponent->SetSurfaceContact(true);

	// CONTACT LIGHT: iniş takımı yüzeye değdi. Motoru kesmek pilotun işidir.
	CautionWarningComponent->SetWarning(Aether9Warnings::Contact, true);

	const FSpacecraftTelemetry& Telemetry = TelemetryComponent->GetTelemetry();
	OnTouchdown.Broadcast(Telemetry.VerticalSpeed, Telemetry.HorizontalSpeed);

	if (SeatedPilot)
	{
		const float Scale = FMath::Clamp(
			FMath::Abs(Telemetry.VerticalSpeed) / FMath::Max(TouchdownShakeReferenceSpeed, 0.1f), 0.3f, 3.f);
		SeatedPilot->PlayImpactShake(Scale);
	}
}
