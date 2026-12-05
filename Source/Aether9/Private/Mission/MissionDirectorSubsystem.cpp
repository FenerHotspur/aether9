// MissionDirectorSubsystem.cpp

#include "Mission/MissionDirectorSubsystem.h"

#include "Audio/RadioComponent.h"
#include "Audio/SpacecraftAudioComponent.h"
#include "Camera/HullCameraDirectorComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/LevelStreamingDynamic.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Mission/LegacySaveGame.h"
#include "Mission/MissionDataAsset.h"
#include "Player/AstronautPawn.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"

// ---------------------------------------------------------------------------
// Tick altyapısı
// ---------------------------------------------------------------------------

TStatId UMissionDirectorSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UMissionDirectorSubsystem, STATGROUP_Tickables);
}

UWorld* UMissionDirectorSubsystem::GetTickableGameObjectWorld() const
{
	const UGameInstance* GameInstance = GetGameInstance();
	return GameInstance ? GameInstance->GetWorld() : nullptr;
}

void UMissionDirectorSubsystem::Tick(float DeltaTime)
{
	if (JumpStage != ETimeJumpStage::None)
	{
		TickTimeJump(DeltaTime);
	}

	if (Phase == EMissionPhase::Running && Spacecraft && ActiveMission)
	{
		MissionTime += DeltaTime;
		StepTime += DeltaTime;
		TickSteps(DeltaTime);
		TickLegacyRecord(DeltaTime);
	}
}

APlayerCameraManager* UMissionDirectorSubsystem::GetCameraManager() const
{
	const UGameInstance* GameInstance = GetGameInstance();
	APlayerController* PC = GameInstance ? GameInstance->GetFirstLocalPlayerController() : nullptr;
	return PC ? PC->PlayerCameraManager.Get() : nullptr;
}

// ---------------------------------------------------------------------------
// Görev başlatma
// ---------------------------------------------------------------------------

void UMissionDirectorSubsystem::StartMission(UMissionDataAsset* Mission, bool bResumeFromSnapshot)
{
	if (!Mission)
	{
		return;
	}

	ActiveMission = Mission;
	Phase = EMissionPhase::Loading;
	StepIndex = 0;
	MissionTime = 0.f;
	StepTime = 0.f;
	bResumePending = bResumeFromSnapshot;
	PendingActions.Reset();
	PendingEvents.Reset();
	FiredParallelSteps.Reset();
	bTouchdownFlag = false;
	bProceedFlag = false;
	bLegacyPending = false;

	// Görevin seviyesi (kalıcı seviyenin üstüne).
	StreamMissionLevel(Mission, /*bVisible*/ true);

	// Zaman sıçramasının hedefi şimdiden, gizli olarak yüklenir: geçiş anında bekleme olmaz.
	if (!Mission->TimeJumpTarget.IsNull())
	{
		if (const UMissionDataAsset* Next = Mission->TimeJumpTarget.LoadSynchronous())
		{
			StreamMissionLevel(Next, /*bVisible*/ false);
		}
	}

	// Araç zaten dünyadaysa (seviye doğrudan açıldıysa) beklemeden başla.
	if (Spacecraft)
	{
		BeginRunning();
	}
}

void UMissionDirectorSubsystem::RegisterSpacecraft(ASpacecraftActor* Craft)
{
	if (!Craft || Craft == Spacecraft)
	{
		return;
	}

	if (Spacecraft)
	{
		UnregisterSpacecraft(Spacecraft);
	}

	Spacecraft = Craft;
	Craft->OnTouchdown.AddUniqueDynamic(this, &UMissionDirectorSubsystem::HandleTouchdown);
	Craft->GetGuidanceComputer()->OnProceedPressed.AddUniqueDynamic(this, &UMissionDirectorSubsystem::HandleProceedPressed);

	if (Phase == EMissionPhase::Loading)
	{
		BeginRunning();
	}
}

void UMissionDirectorSubsystem::UnregisterSpacecraft(ASpacecraftActor* Craft)
{
	if (!Craft)
	{
		return;
	}

	Craft->OnTouchdown.RemoveDynamic(this, &UMissionDirectorSubsystem::HandleTouchdown);
	if (UGuidanceComputerComponent* Guidance = Craft->GetGuidanceComputer())
	{
		Guidance->OnProceedPressed.RemoveDynamic(this, &UMissionDirectorSubsystem::HandleProceedPressed);
	}

	if (Spacecraft == Craft)
	{
		Spacecraft = nullptr;
	}
}

void UMissionDirectorSubsystem::BeginRunning()
{
	if (!Spacecraft || !ActiveMission)
	{
		return;
	}

	// Pilotu şimdi oturt: ilk adımda kamera kesmesi olabilir ve kamera yönetmeni pilotu
	// bilmek zorunda. (Araç kendi Tick'inde de oturtur; bu, sırayı garantiye alır.)
	if (const UGameInstance* GameInstance = GetGameInstance())
	{
		if (APlayerController* PC = GameInstance->GetFirstLocalPlayerController())
		{
			if (AAstronautPawn* Pilot = Cast<AAstronautPawn>(PC->GetPawn()))
			{
				Spacecraft->SeatPilot(Pilot);
			}
		}
	}

	// Dönemin değerleri araca uygulanır (yerçekimi, kaynaklar, kontrol şeması, kamera sayısı...).
	Spacecraft->ApplyMissionProfile(ActiveMission);

	if (bResumePending)
	{
		if (const FMissionSnapshot* Snapshot = Snapshots.Find(ActiveMission->MissionId))
		{
			ApplySnapshot(*Snapshot);
		}
		bResumePending = false;
	}

	Phase = EMissionPhase::Running;
	StepTime = 0.f;
	OnMissionStarted.Broadcast(ActiveMission);
	OnStepChanged.Broadcast(GetCurrentStepId());

	// Zaman sıçramasından geliyorsak yeni dönem karanlıktan açılır.
	if (JumpStage == ETimeJumpStage::WaitingForLevel)
	{
		JumpTimer = ActiveMission->JumpFadeInSeconds;
		if (APlayerCameraManager* CameraManager = GetCameraManager())
		{
			CameraManager->StartCameraFade(1.f, 0.f, FMath::Max(JumpTimer, 0.01f), FLinearColor::Black, false, false);
		}
		SetJumpStage(ETimeJumpStage::FadingIn);
	}
}

FName UMissionDirectorSubsystem::GetCurrentStepId() const
{
	if (ActiveMission && ActiveMission->Steps.IsValidIndex(StepIndex))
	{
		return ActiveMission->Steps[StepIndex].StepId;
	}
	return NAME_None;
}

void UMissionDirectorSubsystem::NotifyEvent(FName EventName)
{
	if (!EventName.IsNone())
	{
		PendingEvents.Add(EventName);
	}
}

void UMissionDirectorSubsystem::CompleteMission()
{
	if (Phase != EMissionPhase::Running)
	{
		return;
	}
	Phase = EMissionPhase::Completed;
	OnMissionCompleted.Broadcast(ActiveMission);
}

// ---------------------------------------------------------------------------
// Durum makinesi
// ---------------------------------------------------------------------------

void UMissionDirectorSubsystem::TickSteps(float DeltaTime)
{
	// Gecikmeli eylemler
	for (int32 Index = PendingActions.Num() - 1; Index >= 0; --Index)
	{
		PendingActions[Index].Remaining -= DeltaTime;
		if (PendingActions[Index].Remaining <= 0.f)
		{
			const FMissionAction Action = PendingActions[Index].Action;
			PendingActions.RemoveAt(Index);
			ExecuteAction(Action);

			if (Phase != EMissionPhase::Running)
			{
				return; // Eylem görevi bitirdi ya da zaman sıçraması başlattı
			}
		}
	}

	// Sıradan bağımsız adımlar (kesme, yakıt uyarısı vb.) her zaman önce değerlendirilir.
	if (!TickParallelSteps())
	{
		return;
	}

	// Sıradaki adım(lar). Aynı karede zincirleme "Immediate" adımlar için küçük bir sınır.
	for (int32 Guard = 0; Guard < 8; ++Guard)
	{
		if (!ActiveMission->Steps.IsValidIndex(StepIndex))
		{
			return; // Senaryo bitti; görev CompleteMission eylemine kadar sürer
		}

		const FMissionStep& Step = ActiveMission->Steps[StepIndex];
		const bool bTimedOut = Step.TimeoutSeconds > 0.f && StepTime >= Step.TimeoutSeconds;

		if (!bTimedOut && !EvaluateTrigger(Step, StepTime))
		{
			return;
		}

		// Eylemleri kopyala: AdvanceStep dizinin başka bir elemanına geçecek.
		const TArray<FMissionAction> Actions = Step.Actions;
		AdvanceStep();
		RunStepActions(Actions);

		if (Phase != EMissionPhase::Running)
		{
			return;
		}
	}
}

bool UMissionDirectorSubsystem::TickParallelSteps()
{
	const TArray<FMissionStep>& Parallel = ActiveMission->ParallelSteps;
	for (int32 Index = 0; Index < Parallel.Num(); ++Index)
	{
		if (FiredParallelSteps.Contains(Index))
		{
			continue;
		}

		const FMissionStep& Step = Parallel[Index];
		const bool bTimedOut = Step.TimeoutSeconds > 0.f && MissionTime >= Step.TimeoutSeconds;

		// Paralel adımlarda "StepTime" görev saatidir.
		if (bTimedOut || EvaluateTrigger(Step, MissionTime))
		{
			FiredParallelSteps.Add(Index);
			RunStepActions(Step.Actions);

			if (Phase != EMissionPhase::Running)
			{
				return false;
			}
		}
	}
	return true;
}

void UMissionDirectorSubsystem::RunStepActions(const TArray<FMissionAction>& Actions)
{
	for (const FMissionAction& Action : Actions)
	{
		if (Action.Delay > 0.f)
		{
			FPendingAction Pending;
			Pending.Action = Action;
			Pending.Remaining = Action.Delay;
			PendingActions.Add(Pending);
		}
		else
		{
			ExecuteAction(Action);
			if (Phase != EMissionPhase::Running)
			{
				return;
			}
		}
	}
}

void UMissionDirectorSubsystem::AdvanceStep()
{
	++StepIndex;
	StepTime = 0.f;
	bProceedFlag = false;
	OnStepChanged.Broadcast(GetCurrentStepId());
}

bool UMissionDirectorSubsystem::EvaluateTrigger(const FMissionStep& Step, float ElapsedForStepTime)
{
	const FSpacecraftTelemetry& Telemetry = Spacecraft->GetTelemetryComponent()->GetTelemetry();
	const FShipSystemsState& Systems = Spacecraft->GetSystemsComponent()->GetState();

	switch (Step.Trigger)
	{
	case EMissionTrigger::Immediate:
		return true;

	case EMissionTrigger::StepTime:
		return ElapsedForStepTime >= Step.TriggerValue;

	case EMissionTrigger::MissionTime:
		return MissionTime >= Step.TriggerValue;

	case EMissionTrigger::AltitudeBelow:
	{
		// Radar şalterinden bağımsız gerçek mesafe (senaryo, radar kapalıyken de ilerlemeli).
		FVector Location, Normal;
		float AltitudeM = 0.f;
		return Spacecraft->GetTelemetryComponent()->GetSurfacePoint(Location, Normal, AltitudeM)
			&& AltitudeM <= Step.TriggerValue;
	}

	case EMissionTrigger::VerticalSpeedBelow:
		return Telemetry.VerticalSpeed <= Step.TriggerValue;

	case EMissionTrigger::FuelSecondsBelow:
		return Systems.FuelSecondsRemaining <= Step.TriggerValue;

	case EMissionTrigger::SwitchOn:
	case EMissionTrigger::SwitchOff:
	case EMissionTrigger::SwitchPositionEquals:
	{
		const ABaseCockpitSwitch* Switch = Spacecraft->FindSwitchById(Step.TriggerName);
		if (!Switch)
		{
			return false;
		}
		if (Step.Trigger == EMissionTrigger::SwitchOn)  { return Switch->GetPosition() > 0; }
		if (Step.Trigger == EMissionTrigger::SwitchOff) { return Switch->GetPosition() == 0; }
		return Switch->GetPosition() == FMath::RoundToInt(Step.TriggerValue);
	}

	case EMissionTrigger::ProgramEquals:
		return Spacecraft->GetGuidanceComputer()->GetProgram() == FMath::RoundToInt(Step.TriggerValue);

	case EMissionTrigger::WarningActive:
		return Spacecraft->GetCautionWarningComponent()->IsWarningActive(Step.TriggerName);

	case EMissionTrigger::WarningCleared:
		return !Spacecraft->GetCautionWarningComponent()->IsWarningActive(Step.TriggerName);

	case EMissionTrigger::Touchdown:
		return bTouchdownFlag || Spacecraft->HasLanded();

	case EMissionTrigger::ProceedPressed:
		return bProceedFlag;

	case EMissionTrigger::RadioIdle:
		return !Spacecraft->GetRadio()->IsBusy();

	case EMissionTrigger::NamedEvent:
		return PendingEvents.Remove(Step.TriggerName) > 0;
	}

	return false;
}

void UMissionDirectorSubsystem::ExecuteAction(const FMissionAction& Action)
{
	if (!Spacecraft)
	{
		return;
	}

	// Senaryoda gruplar 1..4 yazılır; kodda 0..3.
	const int32 QuadIndex = FMath::RoundToInt(Action.Value) - 1;

	switch (Action.Type)
	{
	case EMissionActionType::PlayRadioLine:
		Spacecraft->GetRadio()->PlayLine(Action.Name);
		break;

	case EMissionActionType::TriggerProgramAlarm:
		Spacecraft->GetGuidanceComputer()->TriggerProgramAlarm(FMath::RoundToInt(Action.Value));
		Spacecraft->GetAudio()->AddStressImpulse(0.3f);
		break;

	case EMissionActionType::FailRCSQuad:
		Spacecraft->GetSystemsComponent()->SetRCSQuadFailed(QuadIndex, true);
		break;

	case EMissionActionType::RestoreRCSQuad:
		Spacecraft->GetSystemsComponent()->SetRCSQuadFailed(QuadIndex, false);
		break;

	case EMissionActionType::LockSwitch:
	case EMissionActionType::UnlockSwitch:
		if (ABaseCockpitSwitch* Switch = Spacecraft->FindSwitchById(Action.Name))
		{
			Switch->SetLocked(Action.Type == EMissionActionType::LockSwitch);
		}
		break;

	case EMissionActionType::ShowHullCamera:
		Spacecraft->GetCameraDirector()->ShowCameraById(Action.Name);
		break;

	case EMissionActionType::ReturnToCockpit:
		Spacecraft->GetCameraDirector()->ReturnToCockpit();
		break;

	case EMissionActionType::SetWarning:
		Spacecraft->GetCautionWarningComponent()->SetWarning(Action.Name, true);
		break;

	case EMissionActionType::ClearWarning:
		Spacecraft->GetCautionWarningComponent()->SetWarning(Action.Name, false);
		break;

	case EMissionActionType::BroadcastEvent:
		OnMissionEvent.Broadcast(Action.Name);
		break;

	case EMissionActionType::StartTimeJump:
		StartTimeJump();
		break;

	case EMissionActionType::CompleteMission:
		CompleteMission();
		break;
	}
}

void UMissionDirectorSubsystem::HandleTouchdown(float VerticalSpeed, float HorizontalSpeed)
{
	bTouchdownFlag = true;

	if (ActiveMission && ActiveMission->bRecordsLegacyLanding && !bLegacyPending)
	{
		bLegacyPending = true;
		LegacyTimer = 0.f;
		LegacyVerticalSpeed = VerticalSpeed;
		LegacyHorizontalSpeed = HorizontalSpeed;
	}
}

void UMissionDirectorSubsystem::HandleProceedPressed()
{
	bProceedFlag = true;
}

// ---------------------------------------------------------------------------
// Zaman sıçraması
// ---------------------------------------------------------------------------

void UMissionDirectorSubsystem::StartTimeJump()
{
	if (Phase != EMissionPhase::Running || !ActiveMission || !Spacecraft)
	{
		return;
	}

	UMissionDataAsset* Next = ActiveMission->TimeJumpTarget.LoadSynchronous();
	if (!Next)
	{
		UE_LOG(LogTemp, Warning, TEXT("MissionDirector: '%s' görevinin Time Jump Target'ı boş."), *ActiveMission->MissionId.ToString());
		return;
	}

	// 1) O anki dünya durumunu dondur.
	SaveSnapshot();

	// 2) Sesi ve görüntüyü kes. Varsayılan 0.05 sn: fiilen sert kesme.
	Spacecraft->GetRadio()->StopAll();
	Spacecraft->GetAudio()->HardCutToSilence();
	Spacecraft->GetCameraDirector()->ReturnToCockpit();

	PendingNextMission = Next;
	Phase = EMissionPhase::TimeJump;
	PendingActions.Reset();

	JumpTimer = ActiveMission->JumpFadeOutSeconds;
	if (APlayerCameraManager* CameraManager = GetCameraManager())
	{
		CameraManager->StartCameraFade(0.f, 1.f, FMath::Max(JumpTimer, 0.01f), FLinearColor::Black,
			/*bShouldFadeAudio*/ false, /*bHoldWhenFinished*/ true);
	}
	SetJumpStage(ETimeJumpStage::FadingOut);
}

void UMissionDirectorSubsystem::SetJumpStage(ETimeJumpStage NewStage)
{
	if (JumpStage != NewStage)
	{
		JumpStage = NewStage;
		OnTimeJumpStageChanged.Broadcast(JumpStage);
	}
}

void UMissionDirectorSubsystem::TickTimeJump(float DeltaTime)
{
	switch (JumpStage)
	{
	case ETimeJumpStage::FadingOut:
		JumpTimer -= DeltaTime;
		if (JumpTimer <= 0.f)
		{
			JumpTimer = ActiveMission ? ActiveMission->JumpBlackHoldSeconds : 0.f;
			SetJumpStage(ETimeJumpStage::HoldingBlack);
		}
		break;

	case ETimeJumpStage::HoldingBlack:
		JumpTimer -= DeltaTime;
		if (JumpTimer <= 0.f)
		{
			SetJumpStage(ETimeJumpStage::WaitingForLevel);
			SwapToNextMission();
		}
		break;

	case ETimeJumpStage::WaitingForLevel:
		// Yeni seviyenin aracı kendini bildirince BeginRunning açılışı başlatır.
		break;

	case ETimeJumpStage::FadingIn:
		JumpTimer -= DeltaTime;
		if (JumpTimer <= 0.f)
		{
			SetJumpStage(ETimeJumpStage::None);
		}
		break;

	default:
		break;
	}
}

void UMissionDirectorSubsystem::SwapToNextMission()
{
	UMissionDataAsset* Previous = ActiveMission;
	UMissionDataAsset* Next = PendingNextMission;
	PendingNextMission = nullptr;

	if (!Next)
	{
		SetJumpStage(ETimeJumpStage::None);
		return;
	}

	// Pilot eski araca bağlı; araç yok olmadan önce ayır ve durumunu sıfırla.
	if (const UGameInstance* GameInstance = GetGameInstance())
	{
		if (APlayerController* PC = GameInstance->GetFirstLocalPlayerController())
		{
			if (AAstronautPawn* Pilot = Cast<AAstronautPawn>(PC->GetPawn()))
			{
				Pilot->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
				Pilot->SetPanelLocked(false);
				Pilot->SetEngineVibration(0.f);
				Pilot->SetStressLevel(0.f);
				Pilot->SetGForceVignette(0.f);
				Pilot->RecenterHead();
			}
		}
	}

	// Eski aracı bırak ve seviyesini boşalt.
	if (Spacecraft)
	{
		UnregisterSpacecraft(Spacecraft);
	}
	UnloadMissionLevel(Previous);

	// Yeni dönem: seviyesi zaten yüklü (gizli); görünür yapılır ve aracı beklenir.
	StartMission(Next, /*bResumeFromSnapshot*/ Snapshots.Contains(Next->MissionId));
}

bool UMissionDirectorSubsystem::GetSnapshot(FName MissionId, FMissionSnapshot& OutSnapshot) const
{
	if (const FMissionSnapshot* Found = Snapshots.Find(MissionId))
	{
		OutSnapshot = *Found;
		return true;
	}
	return false;
}

void UMissionDirectorSubsystem::SaveSnapshot()
{
	if (!Spacecraft || !ActiveMission)
	{
		return;
	}

	const FShipSystemsState& Systems = Spacecraft->GetSystemsComponent()->GetState();
	const FSpacecraftTelemetry& Telemetry = Spacecraft->GetTelemetryComponent()->GetTelemetry();

	FMissionSnapshot Snapshot;
	Snapshot.MissionId = ActiveMission->MissionId;
	Snapshot.MissionTime = MissionTime;
	Snapshot.StepIndex = StepIndex;

	// Seviye orijinine göre sakla: seviye ileride başka bir noktaya yüklense de geçerli kalır.
	FTransform CraftTransform = Spacecraft->GetActorTransform();
	CraftTransform.AddToTranslation(-ActiveMission->LevelOrigin);
	Snapshot.CraftTransform = CraftTransform;

	if (const UPrimitiveComponent* Body = Cast<UPrimitiveComponent>(Spacecraft->GetRootComponent()))
	{
		Snapshot.Velocity = Body->GetPhysicsLinearVelocity();
		Snapshot.AngularVelocityDeg = Body->GetPhysicsAngularVelocityInDegrees();
	}

	Snapshot.MainFuelKg = Systems.MainFuelKg;
	Snapshot.RCSFuelKg = Systems.RCSFuelKg;
	Snapshot.O2TankFraction = Systems.O2TankFraction;
	Snapshot.BatteryFraction = Systems.BatteryFraction;
	Snapshot.ThrottleLever = Spacecraft->GetThrottleLever();
	Snapshot.VerticalSpeed = Telemetry.VerticalSpeed;

	FVector Location, Normal;
	Spacecraft->GetTelemetryComponent()->GetSurfacePoint(Location, Normal, Snapshot.AltitudeMeters);

	Snapshots.Add(Snapshot.MissionId, Snapshot);
}

void UMissionDirectorSubsystem::ApplySnapshot(const FMissionSnapshot& Snapshot)
{
	if (!Spacecraft || !ActiveMission)
	{
		return;
	}

	FTransform CraftTransform = Snapshot.CraftTransform;
	CraftTransform.AddToTranslation(ActiveMission->LevelOrigin);
	Spacecraft->SetActorTransform(CraftTransform, false, nullptr, ETeleportType::TeleportPhysics);

	if (UPrimitiveComponent* Body = Cast<UPrimitiveComponent>(Spacecraft->GetRootComponent()))
	{
		Body->SetPhysicsLinearVelocity(Snapshot.Velocity);
		Body->SetPhysicsAngularVelocityInDegrees(Snapshot.AngularVelocityDeg);
	}

	// O2 ve batarya kesir olarak saklandı; -1 = görev başlangıç değerinde bırak.
	Spacecraft->GetSystemsComponent()->SetResourceLevels(Snapshot.MainFuelKg, Snapshot.RCSFuelKg, -1.f, -1.f);
	Spacecraft->SetThrottleLever(Snapshot.ThrottleLever);

	MissionTime = Snapshot.MissionTime;
	StepIndex = Snapshot.StepIndex;
}

// ---------------------------------------------------------------------------
// Seviye akışı
// ---------------------------------------------------------------------------

ULevelStreamingDynamic* UMissionDirectorSubsystem::StreamMissionLevel(const UMissionDataAsset* Mission, bool bVisible)
{
	if (!Mission || Mission->Level.IsNull())
	{
		return nullptr; // Seviyesi olmayan görev: mevcut dünyada oynanır (geliştirme / test)
	}

	if (const TObjectPtr<ULevelStreamingDynamic>* Existing = StreamedLevels.Find(Mission->MissionId))
	{
		if (*Existing)
		{
			(*Existing)->SetShouldBeLoaded(true);
			(*Existing)->SetShouldBeVisible(bVisible);
			return *Existing;
		}
	}

	UWorld* World = GetTickableGameObjectWorld();
	if (!World)
	{
		return nullptr;
	}

	bool bSuccess = false;
	ULevelStreamingDynamic* Streaming = ULevelStreamingDynamic::LoadLevelInstanceBySoftObjectPtr(
		World, Mission->Level, Mission->LevelOrigin, FRotator::ZeroRotator, bSuccess);

	if (!bSuccess || !Streaming)
	{
		UE_LOG(LogTemp, Warning, TEXT("MissionDirector: '%s' seviyesi yüklenemedi."), *Mission->MissionId.ToString());
		return nullptr;
	}

	Streaming->SetShouldBeVisible(bVisible); // Gizliyken de belleğe yüklenir
	StreamedLevels.Add(Mission->MissionId, Streaming);
	return Streaming;
}

void UMissionDirectorSubsystem::UnloadMissionLevel(const UMissionDataAsset* Mission)
{
	if (!Mission)
	{
		return;
	}

	TObjectPtr<ULevelStreamingDynamic> Streaming;
	if (StreamedLevels.RemoveAndCopyValue(Mission->MissionId, Streaming) && Streaming)
	{
		Streaming->SetShouldBeVisible(false);
		Streaming->SetShouldBeLoaded(false);
		Streaming->SetIsRequestingUnloadAndRemoval(true);
	}
}

// ---------------------------------------------------------------------------
// Kalıcı tarih
// ---------------------------------------------------------------------------

void UMissionDirectorSubsystem::TickLegacyRecord(float DeltaTime)
{
	if (!bLegacyPending)
	{
		return;
	}

	LegacyTimer += DeltaTime;

	// Araç durana kadar bekle (en çok 6 sn): kayıt, kaymanın bittiği yeri göstermeli.
	const double Speed = Spacecraft->GetVelocity().Size();
	if ((LegacyTimer > 1.5f && Speed < 8.0) || LegacyTimer > 6.f)
	{
		bLegacyPending = false;
		WriteLegacyRecord();
	}
}

void UMissionDirectorSubsystem::WriteLegacyRecord()
{
	UGameInstance* GameInstance = GetGameInstance();
	ULegacySubsystem* Legacy = GameInstance ? GameInstance->GetSubsystem<ULegacySubsystem>() : nullptr;
	UWorld* World = GetTickableGameObjectWorld();
	if (!Legacy || !World || !Spacecraft || !ActiveMission)
	{
		return;
	}

	const FShipSystemsState& Systems = Spacecraft->GetSystemsComponent()->GetState();
	const float TiltDeg = Spacecraft->GetTelemetryComponent()->GetTelemetry().TiltDeg;

	FLegacyLanderRecord Record;
	Record.MissionId = ActiveMission->MissionId;
	Record.Year = ActiveMission->Year;
	Record.CraftName = ActiveMission->CraftName;
	Record.MainFuelKg = Systems.MainFuelKg;
	Record.RCSFuelKg = Systems.RCSFuelKg;
	Record.TouchdownVerticalSpeed = LegacyVerticalSpeed;
	Record.TouchdownHorizontalSpeed = LegacyHorizontalSpeed;
	Record.RestTiltDeg = TiltDeg;
	Record.HullState = ULegacySubsystem::ClassifyHullState(LegacyVerticalSpeed, LegacyHorizontalSpeed, TiltDeg);
	Record.RecordedAt = FDateTime::UtcNow();

	// En yakın iniş bölgesi çapasına göre konum.
	const FTransform CraftTransform = Spacecraft->GetActorTransform();
	const ALegacySiteAnchor* BestAnchor = nullptr;
	double BestDistanceSq = TNumericLimits<double>::Max();

	for (TActorIterator<ALegacySiteAnchor> It(World); It; ++It)
	{
		const double DistanceSq = FVector::DistSquared(It->GetActorLocation(), CraftTransform.GetLocation());
		if (DistanceSq < BestDistanceSq)
		{
			BestDistanceSq = DistanceSq;
			BestAnchor = *It;
		}
	}

	if (BestAnchor)
	{
		Record.SiteId = BestAnchor->GetSiteId();
		Record.SiteRelativeTransform = CraftTransform.GetRelativeTransform(BestAnchor->GetActorTransform());
	}
	else
	{
		UE_LOG(LogTemp, Warning, TEXT("MissionDirector: seviyede LegacySiteAnchor yok; iniş kaydı bölgesiz yazıldı."));
		Record.SiteRelativeTransform = CraftTransform;
	}

	Legacy->RecordLanding(Record);
}
