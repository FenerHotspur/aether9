// A9PadSyncSubsystem.cpp

#include "Cockpit/A9PadSyncSubsystem.h"

#include "Cockpit/BaseCockpitSwitch.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Interaction/InteractableInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Player/AstronautPawn.h"
#include "Sound/SoundBase.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9PadSync, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarA9PadSync(
		TEXT("a9.PadSync"), 1,
		TEXT("Kumanda <-> fiziksel kokpit eslemesi. 0 = kapali (parcalar dinlenme konumuna doner), 1 = acik."));

	const TCHAR* MeshAca = TEXT("SM_A9_KE_ACA_CDR_Tutamak");
	const TCHAR* MeshThrottle = TEXT("SM_A9_KE_TTCA_CDR_T_Kol");
	const TCHAR* MeshAlarm = TEXT("SM_A9_KE_Ana_Alarm_CDR");
	// Buton dis normali kokpit cercevesinde (-0.951, 0, 0.309): basis yonu bunun tersi.
	const FVector AlarmPressDir(0.951, 0.0, -0.309);

	const TCHAR* MacroPages[3][7] = {
		{ TEXT("DSKY_VERB"), TEXT("DSKY_1"), TEXT("DSKY_6"), TEXT("DSKY_NOUN"), TEXT("DSKY_6"), TEXT("DSKY_0"), TEXT("DSKY_ENTR") },
		{ TEXT("DSKY_VERB"), TEXT("DSKY_1"), TEXT("DSKY_6"), TEXT("DSKY_NOUN"), TEXT("DSKY_6"), TEXT("DSKY_1"), TEXT("DSKY_ENTR") },
		{ TEXT("DSKY_VERB"), TEXT("DSKY_1"), TEXT("DSKY_6"), TEXT("DSKY_NOUN"), TEXT("DSKY_6"), TEXT("DSKY_7"), TEXT("DSKY_ENTR") },
	};

	USceneComponent* FindPartByMesh(UWorld* World, const TCHAR* MeshName)
	{
		for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
		{
			const UStaticMeshComponent* C = It->GetStaticMeshComponent();
			if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetName() == MeshName)
			{
				USceneComponent* Root = It->GetRootComponent();
				if (Root && Root->Mobility != EComponentMobility::Movable)
				{
					Root->SetMobility(EComponentMobility::Movable);
				}
				return Root;
			}
		}
		return nullptr;
	}

	// Herhangi bir aktorun statik mesh bileseninden ara (eski kokpitten kalan, sinifli parcalar icin).
	USceneComponent* FindPartByMeshAnyActor(UWorld* World, const TCHAR* MeshName)
	{
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			TArray<UStaticMeshComponent*> Parts;
			It->GetComponents<UStaticMeshComponent>(Parts);
			for (const UStaticMeshComponent* C : Parts)
			{
				if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetName() == MeshName && !It->IsHidden())
				{
					USceneComponent* Root = It->GetRootComponent();
					if (Root && Root->Mobility != EComponentMobility::Movable)
					{
						Root->SetMobility(EComponentMobility::Movable);
					}
					return Root;
				}
			}
		}
		return nullptr;
	}
}

bool UA9PadSyncSubsystem::Resolve(AAstronautPawn* Pawn)
{
	UWorld* World = GetWorld();
	Craft = ASpacecraftActor::FindOwningSpacecraft(Pawn);
	if (!World || !Craft.IsValid())
	{
		return false;
	}
	AcaComp = FindPartByMesh(World, MeshAca);
	ThrottleComp = FindPartByMesh(World, MeshThrottle);
	AlarmComp = FindPartByMesh(World, MeshAlarm);
	if (!AlarmComp.IsValid())
	{
		// Demo kokpitinde CDR ana alarm butonu, o konuma tasinmis eski alarm lensidir.
		AlarmComp = FindPartByMeshAnyActor(World, TEXT("SM_A9_Alarm_Lens"));
	}
	if (AcaComp.IsValid()) { AcaBaseRot = AcaComp->GetRelativeRotation().Quaternion(); }
	if (ThrottleComp.IsValid()) { ThrottleBaseRot = ThrottleComp->GetRelativeRotation().Quaternion(); }
	if (AlarmComp.IsValid()) { AlarmBaseLoc = AlarmComp->GetRelativeLocation(); }
	ClickSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UE_LOG(LogA9PadSync, Display, TEXT("[A9] PadSync: ACA %d | gaz kolu %d | ana alarm %d | arac %s"),
		AcaComp.IsValid() ? 1 : 0, ThrottleComp.IsValid() ? 1 : 0, AlarmComp.IsValid() ? 1 : 0, *Craft->GetName());
	return true;
}

void UA9PadSyncSubsystem::Rumble(APlayerController* PC, float Intensity, float Duration) const
{
	if (PC)
	{
		PC->PlayDynamicForceFeedback(Intensity, Duration, false, true, false, true);
	}
}

void UA9PadSyncSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	AAstronautPawn* Pawn = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	if (!Pawn)
	{
		return;
	}
	if (!bResolved || !Craft.IsValid())
	{
		ResolveRetry -= DeltaTime;
		if (ResolveRetry > 0.f) { return; }
		ResolveRetry = 1.f;
		bResolved = Resolve(Pawn);
		if (!bResolved) { return; }
	}

	const bool bEnabled = CVarA9PadSync.GetValueOnGameThread() != 0;
	const bool bMenu = Pawn->IsMenuLookActive();
	const bool bFlight = bEnabled && !bMenu && Pawn->GetControlMode() == EAstronautControlMode::Flight;
	const bool bPanel = bEnabled && !bMenu && Pawn->GetControlMode() == EAstronautControlMode::Panel;

	// El kumandasi ve gaz kolu her modda surulur: girdi sifirsa yumusakca merkeze doner.
	UpdateHandControllers(DeltaTime, bEnabled ? Pawn : nullptr);

	if (bFlight)
	{
		if (Pawn->InputEnabled()) { UpdateFlightButtons(DeltaTime, PC, Pawn); }
	}
	else
	{
		bFlightArmed = false;
		bAlarmHeld = false;
		if (HeldKeys.Num() > 0 || MacroQueue.Num() > 0) { ReleaseAll(Pawn); }
	}
	UpdateMacro(DeltaTime, Pawn);

	// Ana alarm butonu: basiliyken iner, birakilinca geri gelir.
	AlarmMinHold = FMath::Max(0.f, AlarmMinHold - DeltaTime);
	const float AlarmTarget = (bAlarmHeld || AlarmMinHold > 0.f) ? 1.f : 0.f;
	if (!FMath::IsNearlyEqual(AlarmAlpha, AlarmTarget))
	{
		AlarmAlpha = FMath::FInterpConstantTo(AlarmAlpha, AlarmTarget, DeltaTime, 1.f / FMath::Max(AlarmPressTime, 0.01f));
		if (USceneComponent* C = AlarmComp.Get())
		{
			C->SetRelativeLocation(AlarmBaseLoc + AlarmPressDir * (AlarmDepthCm * AlarmAlpha));
		}
	}

	if (bPanel)
	{
		UpdatePanel(DeltaTime, PC, Pawn);
	}
	else
	{
		if (ABaseCockpitSwitch* Prev = PreviewSwitch.Get()) { Prev->SetPressPreview(0.f); }
		PreviewSwitch.Reset();
		LastPreview = 0.f;
		bJumpArmed = true;
		JumpCooldown = 0.f;
		JumpFrames = 0;
	}
}

void UA9PadSyncSubsystem::UpdateHandControllers(float Dt, const AAstronautPawn* Pawn)
{
	FVector AcaTarget = FVector::ZeroVector;
	float ThrottleTarget = 0.f;
	if (Pawn)
	{
		const FVector2D Att = Pawn->GetAttitudeInput();   // X = roll (sag +), Y = pitch (ileri +)
		AcaTarget.X = -FMath::Clamp(static_cast<float>(Att.Y), -1.f, 1.f) * AcaTiltDeg;  // ileri: tutamak ucu +X'e
		AcaTarget.Y = FMath::Clamp(static_cast<float>(Att.X), -1.f, 1.f) * AcaTiltDeg;   // saga: tutamak ucu +Y'ye
		AcaTarget.Z = FMath::Clamp(Pawn->GetYawInput(), -1.f, 1.f) * AcaTwistDeg;        // B: saat yonu
	}
	if (const ASpacecraftActor* C = Craft.Get())
	{
		const float Lever = C->GetThrottleLever(); // gercek (yapiskan) gaz kolu; P66'da otomatik gazi da gosterir
		const float Press = Pawn ? (Pawn->GetThrottleIncreaseInput() - Pawn->GetThrottleDecreaseInput()) : 0.f;
		ThrottleTarget = FMath::Lerp(-ThrottleTravelDeg, ThrottleTravelDeg, FMath::Clamp(Lever, 0.f, 1.f))
			+ FMath::Clamp(Press, -1.f, 1.f) * ThrottlePressDeg;
	}

	AcaCur.X = FMath::FInterpTo(AcaCur.X, AcaTarget.X, Dt, AcaInterpSpeed);
	AcaCur.Y = FMath::FInterpTo(AcaCur.Y, AcaTarget.Y, Dt, AcaInterpSpeed);
	AcaCur.Z = FMath::FInterpTo(AcaCur.Z, AcaTarget.Z, Dt, AcaInterpSpeed);
	ThrottleCurDeg = FMath::FInterpTo(ThrottleCurDeg, ThrottleTarget, Dt, ThrottleInterpSpeed);

	if (USceneComponent* A = AcaComp.Get())
	{
		A->SetRelativeRotation(AcaBaseRot * FRotator(AcaCur.X, AcaCur.Z, AcaCur.Y).Quaternion());
	}
	if (USceneComponent* T = ThrottleComp.Get())
	{
		// Kol Y ekseni etrafinda doner; gaz artinca ucu ileri (+X) gider.
		T->SetRelativeRotation(ThrottleBaseRot * FRotator(-ThrottleCurDeg, 0.f, 0.f).Quaternion());
	}
}

void UA9PadSyncSubsystem::PressKey(int32 Slot, FName SwitchId, AAstronautPawn* Pawn)
{
	ABaseCockpitSwitch* Sw = Craft.IsValid() ? Craft->FindSwitchById(SwitchId) : nullptr;
	HeldKeys.Add(Slot, Sw);
	if (Sw)
	{
		IInteractableInterface::Execute_OnInteractPressed(Sw, Pawn);
	}
}

void UA9PadSyncSubsystem::ReleaseKey(int32 Slot, AAstronautPawn* Pawn)
{
	if (const TWeakObjectPtr<ABaseCockpitSwitch>* Found = HeldKeys.Find(Slot))
	{
		if (ABaseCockpitSwitch* Sw = Found->Get())
		{
			IInteractableInterface::Execute_OnInteractReleased(Sw, Pawn);
		}
		HeldKeys.Remove(Slot);
	}
}

void UA9PadSyncSubsystem::ReleaseAll(AAstronautPawn* Pawn)
{
	TArray<int32> Slots;
	HeldKeys.GetKeys(Slots);
	for (int32 S : Slots) { ReleaseKey(S, Pawn); }
	MacroQueue.Reset();
	bMacroKeyDown = false;
	MacroTimer = 0.f;
}

void UA9PadSyncSubsystem::UpdateFlightButtons(float Dt, APlayerController* PC, AAstronautPawn* Pawn)
{
	// Kenetlenme, istasyon ve yolculukta A ile yön tuşu seferindir: iniş aracının alarm düğmesi ve DSKY tuşları aynı basışa karşılık vermez.
	if (const USpacecraftFlightComponent* Flight = Craft.IsValid() ? Craft->GetFlightComponent() : nullptr; Flight && Flight->IsHeldFull())
	{
		const UCautionWarningComponent* Warn = Craft->GetCautionWarningComponent();
		if (!Warn || !Warn->IsMasterAlarmActive()) { bFlightArmed = false; bAlarmHeld = false; if (HeldKeys.Num() > 0 || MacroQueue.Num() > 0) { ReleaseAll(Pawn); } return; }
	}
	const bool bA = PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom);
	const bool bLeft = PC->IsInputKeyDown(EKeys::Gamepad_DPad_Left);
	const bool bRight = PC->IsInputKeyDown(EKeys::Gamepad_DPad_Right);
	const bool bView = PC->IsInputKeyDown(EKeys::Gamepad_Special_Left);

	// Menuden / panel modundan donuste basili kalan tus yeni basis sayilmaz.
	if (!bFlightArmed)
	{
		if (!bA && !bLeft && !bRight && !bView) { bFlightArmed = true; }
		return;
	}

	// ---- A: MASTER ALARM ----
	if (bA && !bAlarmHeld)
	{
		bAlarmHeld = true;
		AlarmMinHold = MinPressTime;
		++NumAlarmPresses;
		if (UCautionWarningComponent* CW = Craft.IsValid() ? Craft->GetCautionWarningComponent() : nullptr)
		{
			if (CW->IsMasterAlarmActive()) { ++NumAlarmAcks; }
			CW->AcknowledgeMasterAlarm();
		}
		if (ClickSound && AlarmComp.IsValid())
		{
			UGameplayStatics::PlaySoundAtLocation(this, ClickSound, AlarmComp->GetComponentLocation(), 0.8f, 0.9f);
		}
		Rumble(PC, 0.55f, 0.07f);
		UE_LOG(LogA9PadSync, Display, TEXT("[A9] PadSync: MASTER ALARM butonu basildi"));
	}
	else if (!bA && bAlarmHeld)
	{
		bAlarmHeld = false;
		++NumAlarmReleases;
	}

	// ---- D-pad sol / sag: DSKY RSET / PRO ----
	if (MacroQueue.Num() == 0 && !bMacroKeyDown)
	{
		if (bLeft && !HeldKeys.Contains(0)) { PressKey(0, TEXT("DSKY_RSET"), Pawn); KeyMinHold[0] = MinPressTime; ++NumRset; Rumble(PC, 0.35f, 0.05f); }
		if (bRight && !HeldKeys.Contains(1)) { PressKey(1, TEXT("DSKY_PRO"), Pawn); KeyMinHold[1] = MinPressTime; ++NumPro; Rumble(PC, 0.35f, 0.05f); }
	}
	KeyMinHold[0] = FMath::Max(0.f, KeyMinHold[0] - Dt);
	KeyMinHold[1] = FMath::Max(0.f, KeyMinHold[1] - Dt);
	if (!bLeft && KeyMinHold[0] <= 0.f && HeldKeys.Contains(0)) { ReleaseKey(0, Pawn); }
	if (!bRight && KeyMinHold[1] <= 0.f && HeldKeys.Contains(1)) { ReleaseKey(1, Pawn); }

	// ---- View: DSKY okuma sayfasi (tuslar sirayla fiziksel basilir) ----
	// RB basılıyken (DSKY'ye bakarken) kısa View. RB'siz kısa View görev tabletidir, uzun View radyodur.
	const bool bTap = !bView && ViewDown > 0.f && ViewDown < 0.45f && PC->IsInputKeyDown(EKeys::Gamepad_RightShoulder);
	ViewDown = bView ? ViewDown + Dt : 0.f;
	if (bTap && MacroQueue.Num() == 0 && !bMacroKeyDown && !HeldKeys.Contains(0) && !HeldKeys.Contains(1))
	{
		MacroPage = (MacroPage + 1) % 3;
		for (const TCHAR* Id : MacroPages[MacroPage]) { MacroQueue.Add(FName(Id)); }
		MacroTimer = 0.f;
		++NumMacros;
		Rumble(PC, 0.3f, 0.05f);
	}
}

void UA9PadSyncSubsystem::UpdateMacro(float Dt, AAstronautPawn* Pawn)
{
	if (MacroQueue.Num() == 0 && !bMacroKeyDown)
	{
		return;
	}
	MacroTimer -= Dt;
	if (MacroTimer > 0.f)
	{
		return;
	}
	if (bMacroKeyDown)
	{
		ReleaseKey(2, Pawn);
		bMacroKeyDown = false;
		MacroTimer = MacroKeyGap;
	}
	else if (MacroQueue.Num() > 0)
	{
		const FName Id = MacroQueue[0];
		MacroQueue.RemoveAt(0);
		PressKey(2, Id, Pawn);
		bMacroKeyDown = true;
		MacroTimer = MacroKeyDown;
	}
}

FVector UA9PadSyncSubsystem::SwitchAimPoint(const ABaseCockpitSwitch* Sw)
{
	FBox Box(ForceInit);
	TArray<UStaticMeshComponent*> Parts;
	Sw->GetComponents<UStaticMeshComponent>(Parts);
	for (const UStaticMeshComponent* P : Parts)
	{
		if (P && P->IsVisible() && P->GetStaticMesh())
		{
			Box += P->Bounds.GetBox();
		}
	}
	return Box.IsValid ? Box.GetCenter() : Sw->GetActorLocation();
}

void UA9PadSyncSubsystem::JumpFocus(AAstronautPawn* Pawn, const FVector2D& Dir)
{
	// Baslangic: odaktaki kontrolun acisi (varsa), yoksa basin su anki acisi.
	FVector2D From = Pawn->GetHeadAngles();
	const ABaseCockpitSwitch* Current = Cast<ABaseCockpitSwitch>(Pawn->GetFocusedInteractable());
	if (Current)
	{
		float Y = 0.f, P = 0.f;
		if (Pawn->GetHeadAnglesTo(SwitchAimPoint(Current), Y, P)) { From = FVector2D(Y, P); }
	}

	const ABaseCockpitSwitch* Best = nullptr;
	FVector2D BestAngles = FVector2D::ZeroVector;
	float BestScore = TNumericLimits<float>::Max();
	for (TActorIterator<ABaseCockpitSwitch> It(GetWorld()); It; ++It)
	{
		const ABaseCockpitSwitch* Sw = *It;
		if (Sw == Current || Sw->IsHidden() || !Sw->GetActorEnableCollision())
		{
			continue;
		}
		float Y = 0.f, P = 0.f;
		if (!Pawn->GetHeadAnglesTo(SwitchAimPoint(Sw), Y, P))
		{
			continue;
		}
		const FVector2D Delta(Y - From.X, P - From.Y);
		const float Dist = Delta.Size();
		if (Dist < 0.25f || Dist > 60.f)
		{
			continue;
		}
		const float Dot = FVector2D::DotProduct(Delta / Dist, Dir);
		if (Dot < 0.2f) // cubuk yonunun yaklasik +-78 derecesi; yone yakin olan belirgin bicimde one gecer
		{
			continue;
		}
		const float Score = Dist * (1.f + 3.f * (1.f - Dot));
		if (Score < BestScore)
		{
			BestScore = Score; Best = Sw; BestAngles = FVector2D(Y, P);
		}
	}
	if (Best)
	{
		Pawn->SnapHeadTo(BestAngles.X, BestAngles.Y);
		JumpTarget = Best;
		JumpFrames = 5;
		LastJumpId = Best->GetSwitchId();
		++NumJumps;
		Rumble(Cast<APlayerController>(Pawn->GetController()), 0.2f, 0.03f);
	}
}

void UA9PadSyncSubsystem::UpdatePanel(float Dt, APlayerController* PC, AAstronautPawn* Pawn)
{
	// ---- Sol cubuk: komsu kontrole atla ----
	const FVector2D Stick(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
	const float Mag = Stick.Size();
	JumpCooldown = FMath::Max(0.f, JumpCooldown - Dt);
	if (Mag < 0.3f)
	{
		bJumpArmed = true;
		JumpCooldown = 0.f;
	}
	else if (Mag >= JumpThreshold && (bJumpArmed || JumpCooldown <= 0.f))
	{
		bJumpArmed = false;
		JumpCooldown = JumpRepeat;
		JumpFocus(Pawn, Stick / Mag); // X: saga +, Y: yukari +  (bas yaw saga +, pitch yukari +)
	}

	// Atlama nisani: kamera bas eksenine gore one kayik oldugundan acilar birkac kare yeniden hesaplanir.
	if (JumpFrames > 0)
	{
		--JumpFrames;
		const ABaseCockpitSwitch* T = JumpTarget.Get();
		float Y = 0.f, P = 0.f;
		if (T && Pawn->GetHeadAnglesTo(SwitchAimPoint(T), Y, P))
		{
			Pawn->SnapHeadTo(Y, P);
		}
		else
		{
			JumpFrames = 0;
		}
	}

	ABaseCockpitSwitch* Focused = Cast<ABaseCockpitSwitch>(Pawn->GetFocusedInteractable());

	// ---- X: emniyet kapagi ----
	if (Focused && PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Left))
	{
		const bool bWasOpen = Focused->IsGuardOpen();
		Focused->SetGuardOpen(!bWasOpen);
		if (Focused->IsGuardOpen() != bWasOpen) { ++NumGuard; Rumble(PC, 0.3f, 0.05f); }
	}

	// ---- RT analog: basmali tus tetikle birlikte kismen iner ----
	if (PreviewSwitch.Get() != Focused)
	{
		if (ABaseCockpitSwitch* Prev = PreviewSwitch.Get()) { Prev->SetPressPreview(0.f); }
		PreviewSwitch = Focused;
	}
	LastPreview = 0.f;
	if (Focused)
	{
		const float RT = PC->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis);
		LastPreview = FMath::Clamp(RT / 0.5f, 0.f, 1.f);
		Focused->SetPressPreview(LastPreview);
	}
}

FString UA9PadSyncSubsystem::GetDebugState() const
{
	const ABaseCockpitSwitch* Prev = PreviewSwitch.Get();
	return FString::Printf(
		TEXT("{\"parca\":[%d,%d,%d],\"aca\":[%.2f,%.2f,%.2f],\"gaz_derece\":%.2f,\"gaz_kolu\":%.3f,\"alarm_alfa\":%.2f,\"alarm_birak\":%d,\"alarm_bas\":%d,\"alarm_sus\":%d,")
		TEXT("\"rset\":%d,\"pro\":%d,\"makro\":%d,\"makro_sayfa\":%d,\"makro_kalan\":%d,\"atlama\":%d,\"son_atlama\":\"%s\",\"kapak\":%d,\"onizleme\":%.2f,\"onizleme_deger\":%.3f}"),
		AcaComp.IsValid() ? 1 : 0, ThrottleComp.IsValid() ? 1 : 0, AlarmComp.IsValid() ? 1 : 0,
		AcaCur.X, AcaCur.Y, AcaCur.Z, ThrottleCurDeg, Craft.IsValid() ? Craft->GetThrottleLever() : -1.f, AlarmAlpha, NumAlarmReleases,
		NumAlarmPresses, NumAlarmAcks, NumRset, NumPro, NumMacros, MacroPage, MacroQueue.Num(), NumJumps, *LastJumpId.ToString(), NumGuard,
		LastPreview, Prev ? Prev->GetVisualValue() : 0.f);
}
