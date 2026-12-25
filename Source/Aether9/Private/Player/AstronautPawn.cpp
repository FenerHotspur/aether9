// AstronautPawn.cpp  (v2 — hibrit Flight / Panel modu, kalıcı gaz kolu girdileri)

#include "Player/AstronautPawn.h"

#include "Photo/A9PhotoSubsystem.h"
#include "Gamepad/A9Gamepad.h"
#include "Core/Aether9CVars.h"
#include "Gamepad/A9PadGuide.h"
#include "InputModifiers.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraShakeBase.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InputComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/ForceFeedbackEffect.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "Interaction/InteractableInterface.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "HAL/IConsoleManager.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "InputCoreTypes.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/OutputDeviceRedirector.h"
#include "Engine/OverlapResult.h"

namespace
{
	TAutoConsoleVariable<float> CVarLookSpeed(TEXT("a9.BakisHizi"), 1.f, TEXT("Bakış hızı çarpanı (0.25 - 3). Menü: Options > Controls."));
	TAutoConsoleVariable<int32> CVarInvertPitch(TEXT("a9.EgimTers"), 0, TEXT("Yunuslama ekseni: 0 = normal, 1 = ters. Menü: Options > Controls."));
}

AAstronautPawn::AAstronautPawn()
{
	PrimaryActorTick.bCanEverTick = true;

	// Kafa dönüşünü biz yönetiyoruz; controller rotasyonu kullanılmaz.
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	SeatRoot = CreateDefaultSubobject<USceneComponent>(TEXT("SeatRoot"));
	SetRootComponent(SeatRoot);

	// Boyun ekseni: koltuk referansından yaklaşık göz hizası altı.
	HeadPivot = CreateDefaultSubobject<USceneComponent>(TEXT("HeadPivot"));
	HeadPivot->SetupAttachment(SeatRoot);
	HeadPivot->SetRelativeLocation(FVector(0.0, 0.0, 70.0));

	// Gözler boyun ekseninin önünde/üstünde: kafa dönünce hafif paralaks oluşur.
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(HeadPivot);
	Camera->SetRelativeLocation(FVector(9.0, 0.0, 11.0));
	Camera->bUsePawnControlRotation = false;
	Camera->SetFieldOfView(DefaultFOV);

	VisorMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("VisorMesh"));
	VisorMesh->SetupAttachment(Camera);
	VisorMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	VisorMesh->SetGenerateOverlapEvents(false);
	VisorMesh->SetCastShadow(false);
}

void AAstronautPawn::BeginPlay()
{
	Super::BeginPlay();

	bPanelLocked = bStartWithPanelLocked;
	HeadPitch = FMath::Clamp(RestHeadPitch, MinHeadPitch, MaxHeadPitch);
	ControlMode = bPanelLocked ? EAstronautControlMode::Panel : EAstronautControlMode::Flight;
	Camera->SetFieldOfView(DefaultFOV);

	// Test yardimi: paket surumde bakisi DSKY'ye cevirerek baslat (oyunu degistirmez; yalnizca komut satiriyla).
	bTestBakisBekliyor = FParse::Param(FCommandLine::Get(), TEXT("A9BakisOdak"));
	// Not: FParse::Value virgulde durur; bu yuzden iki ayri sayi parametresi.
	float EkYaw = 0.f, EkPitch = 0.f;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9BakisYaw="), EkYaw)) { bTestBakisBekliyor = true; }
	if (FParse::Value(FCommandLine::Get(), TEXT("A9BakisPitch="), EkPitch)) { bTestBakisBekliyor = true; }
	TestBakisEk = FVector2D(EkYaw, EkPitch);
	FString SiraStr;
	if (FParse::Value(FCommandLine::Get(), TEXT("A9BakisSira="), SiraStr))
	{
		SiraStr.ParseIntoArray(TestSira, TEXT("+"), true);
		TestSiraIdx = 0;
		TestSiraBekle = 2.0f;
		bTestBakisBekliyor = false;
	}

	// Vizör: post-process MID
	if (VisorPostProcessMaterial)
	{
		VisorPostProcessMID = UMaterialInstanceDynamic::Create(VisorPostProcessMaterial, this);
		Camera->AddOrUpdateBlendable(VisorPostProcessMID, 1.f);
	}

	// Vizör: mesh MID (mesh ve materyal atanmışsa)
	if (VisorMesh->GetStaticMesh() && VisorMesh->GetMaterial(0))
	{
		VisorMeshMID = VisorMesh->CreateDynamicMaterialInstance(0);
	}
}

void AAstronautPawn::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	WatchAway();
	UpdateModeSwitchGuards(DeltaSeconds);
	UpdateDskyKeyboard();
	if (UA9PadGuide::Wants(this)) { GuideTips(); }
	if (bInteractDeferred)
	{
		const APlayerController* TrigPC = Cast<APlayerController>(GetController());
		if (!bInteractHeld || !TrigPC || ControlMode != EAstronautControlMode::Panel)
		{
			bInteractDeferred = false;
		}
		else if (TrigPC->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis) >= 0.5f)
		{
			HandleInteractStarted(FInputActionValue(true)); // tetik yarıyı geçti: ertelenen basışı şimdi uygula
		}
	}
	if (bTestBakisBekliyor)
	{
		TestBakisZaman += DeltaSeconds;
		if (TestBakisZaman > 1.5f)
		{
			bTestBakisBekliyor = false;
			float Y = 0.f, P = RestHeadPitch;
			if (AActor* T = FindQuickFocusTarget())
			{
				FVector O, E;
				T->GetActorBounds(false, O, E);
				ComputeHeadAnglesTo(O, Y, P);
			}
			HeadYaw = FMath::Clamp(Y + static_cast<float>(TestBakisEk.X), -MaxHeadYaw, MaxHeadYaw);
			HeadPitch = FMath::Clamp(P + static_cast<float>(TestBakisEk.Y), MinHeadPitch, MaxHeadPitch);
			bRecentering = false;
			UE_LOG(LogTemp, Display, TEXT("[A9] Test bakisi: yaw %.1f pitch %.1f (ek %.1f, %.1f)"), HeadYaw, HeadPitch, TestBakisEk.X, TestBakisEk.Y);
		}
	}
	if (TestNisanKare > 0 && TestHedef.IsValid())
	{
		--TestNisanKare;
		float Y = 0.f, P = 0.f;
		if (ComputeHeadAnglesTo(TestHedefNokta, Y, P))
		{
			HeadYaw = Y; HeadPitch = P; bRecentering = false; SmoothedLook = FVector2D::ZeroVector;
		}
		if (TestNisanKare == 0)
		{
			UE_LOG(LogTemp, Display, TEXT("[A9] Test nisani tamam: %s yaw %.1f pitch %.1f"), *TestHedef->GetName(), HeadYaw, HeadPitch);
			GLog->Flush();
		}
	}
	if (TestSiraBekle >= 0.f)
	{
		TestSiraBekle -= DeltaSeconds;
		if (TestSiraBekle < 0.f)
		{
			TestSiraHedefeBak();
		}
	}
	UpdateHeadLook(DeltaSeconds);
	UpdateFloating(DeltaSeconds);
	UpdateZoom(DeltaSeconds);
	UpdateVisor(DeltaSeconds);

	if (IsLocallyControlled())
	{
		UpdateFocusTrace();
	}
}

// ---------------------------------------------------------------------------
// Girdi kurulumu
// ---------------------------------------------------------------------------

void AAstronautPawn::PawnClientRestart()
{
	Super::PawnClientRestart();

	UEnhancedInputLocalPlayerSubsystem* Subsystem = GetInputSubsystem();
	if (!Subsystem)
	{
		return;
	}

	// Ölü bölge ve tepki eğrisi artık tek yerde (Gamepad/A9Gamepad): varlıklardaki eski değiştiriciler etkisizleştirilir, yoksa ikisi üst üste biner.
	for (const UInputMappingContext* Ctx : { BaseMappingContext.Get(), FlightMappingContext.Get(), PanelMappingContext.Get() })
	{
		if (!Ctx) { continue; }
		for (const FEnhancedActionKeyMapping& M : Ctx->GetMappings())
		{
			if (M.Key != EKeys::Gamepad_Left2D && M.Key != EKeys::Gamepad_Right2D && M.Key != EKeys::Gamepad_RightTriggerAxis && M.Key != EKeys::Gamepad_LeftTriggerAxis) { continue; }
			for (const TObjectPtr<UInputModifier>& Mod : M.Modifiers)
			{
				if (UInputModifierDeadZone* Dz = Cast<UInputModifierDeadZone>(Mod.Get())) { Dz->LowerThreshold = 0.f; Dz->UpperThreshold = 1.f; }
				if (UInputModifierResponseCurveExponential* Cv = Cast<UInputModifierResponseCurveExponential>(Mod.Get())) { Cv->CurveExponent = FVector::OneVector; }
			}
		}
	}

	// Taban bağlamı yalnızca burada eklenir ve oyun boyunca kalır (öncelik 0).
	if (BaseMappingContext)
	{
		Subsystem->RemoveMappingContext(BaseMappingContext);
		Subsystem->AddMappingContext(BaseMappingContext, 0);
	}

	ApplyModeContext();
}

void AAstronautPawn::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!ensureMsgf(EIC, TEXT("AstronautPawn: Project Settings > Input > Default Input Component Class = EnhancedInputComponent olmalı.")))
	{
		return;
	}

	// ---- Taban ----
	if (LookAction)
	{
		EIC->BindAction(LookAction, ETriggerEvent::Triggered, this, &AAstronautPawn::HandleLook);
		EIC->BindAction(LookAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleLook);
	}
	if (InteractAction)
	{
		EIC->BindAction(InteractAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleInteractStarted);
		EIC->BindAction(InteractAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleInteractCompleted);
		EIC->BindAction(InteractAction, ETriggerEvent::Canceled, this, &AAstronautPawn::HandleInteractCompleted);
	}
	if (HoldPanelAction)
	{
		EIC->BindAction(HoldPanelAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleHoldPanelStarted);
		EIC->BindAction(HoldPanelAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleHoldPanelCompleted);
		EIC->BindAction(HoldPanelAction, ETriggerEvent::Canceled, this, &AAstronautPawn::HandleHoldPanelCompleted);
	}
	if (TogglePanelLockAction)
	{
		EIC->BindAction(TogglePanelLockAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleTogglePanelLock);
	}
	if (RecenterHeadAction)
	{
		EIC->BindAction(RecenterHeadAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleRecenterHead);
	}
	if (CycleExternalCameraAction)
	{
		EIC->BindAction(CycleExternalCameraAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleCycleExternalCamera);
	}
	if (CockpitViewAction)
	{
		EIC->BindAction(CockpitViewAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleCockpitView);
	}

	// ---- Panel ----
	if (DialAdjustAction)
	{
		EIC->BindAction(DialAdjustAction, ETriggerEvent::Triggered, this, &AAstronautPawn::HandleDialAdjust);
	}
	if (QuickFocusAction)
	{
		EIC->BindAction(QuickFocusAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleQuickFocusStarted);
		EIC->BindAction(QuickFocusAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleQuickFocusCompleted);
		EIC->BindAction(QuickFocusAction, ETriggerEvent::Canceled, this, &AAstronautPawn::HandleQuickFocusCompleted);
	}
	if (FocusZoomAction)
	{
		EIC->BindAction(FocusZoomAction, ETriggerEvent::Started, this, &AAstronautPawn::HandleZoomStarted);
		EIC->BindAction(FocusZoomAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleZoomCompleted);
		EIC->BindAction(FocusZoomAction, ETriggerEvent::Canceled, this, &AAstronautPawn::HandleZoomCompleted);
	}

	// ---- Uçuş ----
	if (AttitudeAction)
	{
		EIC->BindAction(AttitudeAction, ETriggerEvent::Triggered, this, &AAstronautPawn::HandleAttitude);
		EIC->BindAction(AttitudeAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleAttitude);
	}
	if (YawAction)
	{
		EIC->BindAction(YawAction, ETriggerEvent::Triggered, this, &AAstronautPawn::HandleYaw);
		EIC->BindAction(YawAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleYaw);
	}
	if (ThrottleIncreaseAction)
	{
		EIC->BindAction(ThrottleIncreaseAction, ETriggerEvent::Triggered, this, &AAstronautPawn::HandleThrottleIncrease);
		EIC->BindAction(ThrottleIncreaseAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleThrottleIncrease);
	}
	if (ThrottleDecreaseAction)
	{
		EIC->BindAction(ThrottleDecreaseAction, ETriggerEvent::Triggered, this, &AAstronautPawn::HandleThrottleDecrease);
		EIC->BindAction(ThrottleDecreaseAction, ETriggerEvent::Completed, this, &AAstronautPawn::HandleThrottleDecrease);
	}
}

UEnhancedInputLocalPlayerSubsystem* AAstronautPawn::GetInputSubsystem() const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC)
	{
		return nullptr;
	}
	return ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
}

APlayerCameraManager* AAstronautPawn::GetCameraManager() const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	return PC ? PC->PlayerCameraManager.Get() : nullptr;
}

// ---------------------------------------------------------------------------
// Kontrol modu
// ---------------------------------------------------------------------------

void AAstronautPawn::ApplyModeContext()
{
	UEnhancedInputLocalPlayerSubsystem* Subsystem = GetInputSubsystem();
	if (!Subsystem)
	{
		return;
	}

	// Basılı tuşlar yok SAYILMAZ: "Hold Panel" tuşu bu değişim sırasında basılıdır ve
	// bırakıldığını görebilmemiz gerekir. Tetiklerin çift anlam kazanmasını ise
	// aşağıdaki korumalar (bSuppressThrottle / bSuppressInteract) engeller.
	FModifyContextOptions Options;
	Options.bIgnoreAllPressedKeysUntilRelease = false;

	if (FlightMappingContext) { Subsystem->RemoveMappingContext(FlightMappingContext, Options); }
	if (PanelMappingContext)  { Subsystem->RemoveMappingContext(PanelMappingContext, Options); }

	UInputMappingContext* ModeContext = (ControlMode == EAstronautControlMode::Panel)
		? PanelMappingContext.Get()
		: FlightMappingContext.Get();

	if (ModeContext)
	{
		Subsystem->AddMappingContext(ModeContext, 1, Options); // Tabanın üstünde
	}
}

void AAstronautPawn::RefreshControlMode()
{
	const EAstronautControlMode NewMode = (bPanelLocked || bPanelHeld)
		? EAstronautControlMode::Panel
		: EAstronautControlMode::Flight;

	if (NewMode == ControlMode)
	{
		// Mod aynı ama kilit durumu değişmiş olabilir (ör. basılı tutarken Y).
		OnControlModeChanged.Broadcast(ControlMode, bPanelLocked);
		return;
	}

	// Değişim anındaki tetik durumlarını yakala.
	const bool bThrottleTriggerHeld = ThrottleIncreaseRaw > KINDA_SMALL_NUMBER;
	const bool bWasInteractHeld = bInteractHeld;

	// Basılı kalan şalter bırakılmış sayılır; bağlam kalkınca "Completed" gelmeyebilir.
	ReleasePressedInteractable();
	bInteractHeld = false;
	bZoomHeld = false;
	ResetFlightInputs();

	ControlMode = NewMode;

	if (ControlMode == EAstronautControlMode::Panel)
	{
		// RT gaz verirken panele geçildiyse, aynı basış şaltere basmasın.
		bSuppressInteract = bThrottleTriggerHeld;
		InteractGuardRemaining = ModeSwitchGuardTime;
	}
	else
	{
		// RT ile şaltere basarken uçuşa dönüldüyse, aynı basış gazı artırmasın.
		bSuppressThrottle = bWasInteractHeld;
		ThrottleGuardRemaining = ModeSwitchGuardTime;
	}

	ApplyModeContext();
	OnControlModeChanged.Broadcast(ControlMode, bPanelLocked);
}

void AAstronautPawn::UpdateModeSwitchGuards(float DeltaSeconds)
{
	// Koruma, süre dolduktan SONRA ilgili tetik bırakılmışsa kalkar.
	if (bSuppressThrottle)
	{
		ThrottleGuardRemaining -= DeltaSeconds;
		const bool bTriggersReleased = ThrottleIncreaseRaw <= KINDA_SMALL_NUMBER && ThrottleDecreaseRaw <= KINDA_SMALL_NUMBER;
		if (ThrottleGuardRemaining <= 0.f && bTriggersReleased)
		{
			bSuppressThrottle = false;
		}
	}

	if (bSuppressInteract)
	{
		InteractGuardRemaining -= DeltaSeconds;
		if (InteractGuardRemaining <= 0.f && !bInteractHeld)
		{
			bSuppressInteract = false;
		}
	}
}

void AAstronautPawn::SetPanelLocked(bool bLocked)
{
	if (bPanelLocked == bLocked)
	{
		return;
	}
	bPanelLocked = bLocked;
	RefreshControlMode();
}

const FName AAstronautPawn::AwayTag(TEXT("A9Uzakta"));

bool AAstronautPawn::IsAway(const UWorld* World)
{
	const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	const AActor* View = PC ? PC->GetViewTarget() : nullptr;
	const UA9PhotoSubsystem* Photo = World ? World->GetSubsystem<UA9PhotoSubsystem>() : nullptr;
	return (View && View->ActorHasTag(AwayTag)) || (Photo && Photo->IsActive());
}

void AAstronautPawn::DisableInput(APlayerController* PlayerController)
{
	Super::DisableInput(PlayerController);
	ResetFlightInputs();
	LookInput = FVector2D::ZeroVector;
	if (bInteractHeld) { HandleInteractCompleted(FInputActionValue(false)); }
	HandleHoldPanelCompleted(FInputActionValue(false));
}

void AAstronautPawn::WatchAway()
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	const AActor* View = PC ? PC->GetViewTarget() : nullptr;
	const bool bAway = View && View != this && View->ActorHasTag(AwayTag);
	if (bAway && InputEnabled()) { DisableInput(PC); bAwayOff = true; }
	else if (!bAway && bAwayOff) { bAwayOff = false; EnableInput(PC); }
}

void AAstronautPawn::ResetFlightInputs()
{
	AttitudeInput = FVector2D::ZeroVector;
	YawInput = 0.f;
	ThrottleIncreaseRaw = 0.f;
	ThrottleDecreaseRaw = 0.f;
}

// ---------------------------------------------------------------------------
// Girdi işleyicileri
// ---------------------------------------------------------------------------

/** Kokpit tuşları: ad ve yer, şu an etkin olan giriş eşlemesinden okunur. Eşleme değişirse rehber de değişir. */
void AAstronautPawn::GuideTips()
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	const UEnhancedInputLocalPlayerSubsystem* In = GetInputSubsystem();
	if (!PC || !In || PC->GetViewTarget() != this) { return; }
	TArray<FA9Tip> L;
	auto Add = [&](const UInputAction* Action, const TCHAR* Board, const TCHAR* Do, bool bHot = false)
	{
		if (!Action) { return; }
		FA9Tip T;
		T.Board = Board; T.Do = Do; T.bHot = bHot;
		for (const FKey& K : In->QueryKeysMappedToAction(Action)) { if (K.IsGamepadKey() && !UA9PadGuide::NameOf(K, false).IsEmpty()) { T.Pad.AddUnique(K); } }
		if (T.Pad.Num() || !A9Gamepad::IsPadActive()) { L.Add(T); }
	};
	const bool bFocus = FocusedActor.IsValid();
	if (Aether9CVars::IsSimpleMode())
	{
		// Easy Drive: gemiyi bilgisayar uçurur; iki tuş yeter.
		L.Add({ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("E"), TEXT("Do what the screen says"), true });
		Add(AttitudeAction, TEXT("W A S D"), TEXT("Go"));
		Add(ThrottleIncreaseAction, TEXT("SHIFT"), TEXT("Up"));
		Add(ThrottleDecreaseAction, TEXT("CTRL"), TEXT("Down"));
		Add(LookAction, TEXT("MOUSE"), TEXT("Look around"));
	}
	else if (ControlMode == EAstronautControlMode::Panel)
	{
		Add(LookAction, TEXT("MOUSE"), TEXT("Look at a switch"), !bFocus);
		Add(InteractAction, TEXT("LMB"), TEXT("Use it"), bFocus);
		Add(DialAdjustAction, TEXT("Wheel"), bFocus ? TEXT("Turn the knob") : TEXT(""));
		Add(FocusZoomAction, TEXT("RMB"), TEXT("Look closer"));
		Add(TogglePanelLockAction, TEXT("TAB"), TEXT("Back to flying"));
	}
	else
	{
		Add(AttitudeAction, TEXT("W A S D"), TEXT("Tilt the ship"));
		Add(ThrottleIncreaseAction, TEXT("SHIFT"), TEXT("More thrust"));
		Add(ThrottleDecreaseAction, TEXT("CTRL"), TEXT("Less thrust"));
		Add(YawAction, TEXT("Q / E"), TEXT("Turn left / right"));
		Add(LookAction, TEXT("MOUSE"), TEXT("Look around"));
		Add(HoldPanelAction, TEXT("SPACE"), TEXT("Hold: use the switches"));
		Add(QuickFocusAction, TEXT("RMB"), TEXT("Look at the computer"));
		Add(CycleExternalCameraAction, TEXT("V"), TEXT("Change view"));
	}
	UA9PadGuide::Offer(this, ControlMode == EAstronautControlMode::Panel ? TEXT("Panel") : TEXT("Cockpit"), MoveTemp(L), 0);
}

void AAstronautPawn::HandleLook(const FInputActionValue& Value)
{
	LookInput = Value.Get<FVector2D>() * FMath::Clamp(CVarLookSpeed.GetValueOnGameThread(), 0.25f, 3.f); // Completed'da sıfır gelir
	if (!LookInput.IsNearlyZero())
	{
		bRecentering = false; // Oyuncu kontrolü geri aldı
	}
}

void AAstronautPawn::HandleInteractStarted(const FInputActionValue& Value)
{
	bInteractHeld = true;

	if (bSuppressInteract)
	{
		return; // Bu basış mod değişiminden taşan tetik; bırakılana kadar yok say.
	}

	// Analog tetik: panel modunda RT yarıdan az çekilmişken gelen basış ertelenir (tuş yalnızca kısmen iner, PadSync ön-izlemesi).
	// Tetik %50'yi geçince Tick basışı uygular. A tuşu ve fare bu kuraldan etkilenmez.
	if (ControlMode == EAstronautControlMode::Panel)
	{
		if (const APlayerController* TrigPC = Cast<APlayerController>(GetController()))
		{
			const float RT = TrigPC->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis);
			const bool bOtherSource = TrigPC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom) || TrigPC->IsInputKeyDown(EKeys::LeftMouseButton);
			if (!bOtherSource && RT > KINDA_SMALL_NUMBER && RT < 0.5f)
			{
				bInteractDeferred = true;
				return;
			}
		}
	}
	bInteractDeferred = false;

	AActor* Target = FocusedActor.Get();
	if (!Target)
	{
		UE_LOG(LogTemp, Display, TEXT("[A9] Etkilesim: tik, odakta hedef yok (mod %d)"), static_cast<int32>(ControlMode));
		GLog->Flush();
		return;
	}

	{
		const ABaseCockpitSwitch* Sw = Cast<ABaseCockpitSwitch>(Target);
		UE_LOG(LogTemp, Display, TEXT("[A9] Etkilesim: basildi -> %s [%s]"), *Target->GetName(), Sw ? *Sw->GetSwitchId().ToString() : TEXT(""));
		GLog->Flush();
	}
	PressedActor = Target;
	IInteractableInterface::Execute_OnInteractPressed(Target, this);

	if (InteractForceFeedback)
	{
		if (APlayerController* PC = Cast<APlayerController>(GetController()))
		{
			PC->ClientPlayForceFeedback(InteractForceFeedback);
		}
	}
}

void AAstronautPawn::TestSiraHedefeBak()
{
	if (!TestSira.IsValidIndex(TestSiraIdx))
	{
		UE_LOG(LogTemp, Display, TEXT("[A9] Test sirasi bitti"));
		return;
	}
	const FName Id(*TestSira[TestSiraIdx]);
	for (TActorIterator<ABaseCockpitSwitch> It(GetWorld()); It; ++It)
	{
		if (It->GetSwitchId() == Id)
		{
			FVector O, E;
			It->GetActorBounds(true, O, E);
			// Gorunen parcalarin sinir kutusu merkezi (aktor pivotu tusun gorunen merkezinde olmayabilir).
			FBox Kutu(ForceInit);
			TArray<UStaticMeshComponent*> Parcalar;
			It->GetComponents<UStaticMeshComponent>(Parcalar);
			for (UStaticMeshComponent* Pc : Parcalar)
			{
				if (Pc && Pc->IsVisible() && Pc->GetStaticMesh())
				{
					Kutu += Pc->Bounds.GetBox();
				}
			}
			const FVector L = Kutu.IsValid ? Kutu.GetCenter() : It->GetActorLocation();
			TestHedefNokta = L;
			UE_LOG(LogTemp, Display, TEXT("[A9] Test hedefi konum %s | sinir merkezi %s (yaricap %.1f) | kamera %s"), *L.ToString(), *O.ToString(), E.Size(), *Camera->GetComponentLocation().ToString());
			float Y = 0.f, P = 0.f;
			TestHedef = *It;
			TestNisanKare = 6;
			if (ComputeHeadAnglesTo(L, Y, P))
			{
				HeadYaw = Y;
				HeadPitch = P;
				bRecentering = false;
				SmoothedLook = FVector2D::ZeroVector;
			}
			UE_LOG(LogTemp, Display, TEXT("[A9] Test hedefi %d: %s (%s) yaw %.1f pitch %.1f"), TestSiraIdx, *Id.ToString(), *It->GetName(), HeadYaw, HeadPitch);
			return;
		}
	}
	UE_LOG(LogTemp, Warning, TEXT("[A9] Test hedefi bulunamadi: %s"), *Id.ToString());
}

void AAstronautPawn::HandleInteractCompleted(const FInputActionValue& Value)
{
	if (TestSiraIdx >= 0 && TestSira.IsValidIndex(TestSiraIdx))
	{
		++TestSiraIdx;
		TestSiraBekle = 0.6f;
	}
	bInteractHeld = false;
	bInteractDeferred = false;
	bSuppressInteract = false;
	ReleasePressedInteractable();
}

void AAstronautPawn::ReleasePressedInteractable()
{
	if (AActor* Target = PressedActor.Get())
	{
		IInteractableInterface::Execute_OnInteractReleased(Target, this);
	}
	PressedActor.Reset();
}

void AAstronautPawn::HandleDialAdjust(const FInputActionValue& Value)
{
	if (AActor* Target = FocusedActor.Get())
	{
		IInteractableInterface::Execute_OnInteractAxis(Target, this, Value.Get<float>());
	}
}

void AAstronautPawn::HandleZoomStarted(const FInputActionValue& Value)
{
	bZoomHeld = true;
}

void AAstronautPawn::HandleZoomCompleted(const FInputActionValue& Value)
{
	bZoomHeld = false;
}

void AAstronautPawn::HandleQuickFocusStarted(const FInputActionValue& Value)
{
	SetQuickFocusHeld(true);
}

void AAstronautPawn::HandleQuickFocusCompleted(const FInputActionValue& Value)
{
	SetQuickFocusHeld(false);
}

void AAstronautPawn::SetQuickFocusHeld(bool bHeld)
{
	if (bHeld == bQuickFocusHeld)
	{
		return;
	}

	if (bHeld)
	{
		AActor* Target = FindQuickFocusTarget();
		if (!Target)
		{
			return;
		}
		QuickFocusTarget = Target;
		// Geri dönüş yarıda kesildiyse ilk kaydedilen bakış korunur.
		if (!bQuickFocusReturning)
		{
			SavedHeadYaw = HeadYaw;
			SavedHeadPitch = HeadPitch;
		}
		bQuickFocusHeld = true;
		bQuickFocusAiming = true;
		bQuickFocusReturning = false;
		bRecentering = false;
	}
	else
	{
		bQuickFocusHeld = false;
		bQuickFocusAiming = false;
		bQuickFocusReturning = true;
	}
}

AActor* AAstronautPawn::FindQuickFocusTarget() const
{
	if (QuickFocusTarget.IsValid())
	{
		return QuickFocusTarget.Get();
	}

	// Koltuğun bağlı olduğu aracın en üst aktörü; aygıtlar ona bağlıdır.
	AActor* Root = GetAttachParentActor();
	while (Root && Root->GetAttachParentActor())
	{
		Root = Root->GetAttachParentActor();
	}
	if (!Root)
	{
		return nullptr;
	}

	TArray<AActor*> Attached;
	Root->GetAttachedActors(Attached, /*bResetArray*/ true, /*bRecursivelyIncludeAttachedActors*/ true);
	for (AActor* Actor : Attached)
	{
		if (Actor && Actor->ActorHasTag(QuickFocusTag))
		{
			return Actor;
		}
	}
	return nullptr;
}

bool AAstronautPawn::ComputeHeadAnglesTo(const FVector& WorldPoint, float& OutYaw, float& OutPitch) const
{
	const USceneComponent* Parent = HeadPivot->GetAttachParent();
	const FTransform ParentTransform = Parent ? Parent->GetComponentTransform() : GetActorTransform();
	const FVector Local = ParentTransform.InverseTransformVectorNoScale(WorldPoint - Camera->GetComponentLocation());
	if (Local.IsNearlyZero())
	{
		return false;
	}
	OutYaw = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Local.Y, Local.X)), -MaxHeadYaw, MaxHeadYaw);
	OutPitch = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Local.Z, FVector2D(Local.X, Local.Y).Size())), MinHeadPitch, MaxHeadPitch);
	return true;
}

void AAstronautPawn::HandleHoldPanelStarted(const FInputActionValue& Value)
{
	bPanelHeld = true;
	RefreshControlMode();
}

void AAstronautPawn::HandleHoldPanelCompleted(const FInputActionValue& Value)
{
	bPanelHeld = false;
	RefreshControlMode();
}

bool AAstronautPawn::AimHeadAt(const FVector& WorldPoint)
{
	float Y = 0.f, P = 0.f;
	if (!ComputeHeadAnglesTo(WorldPoint, Y, P)) { return false; }
	HeadYaw = Y; HeadPitch = P; bRecentering = false; SmoothedLook = FVector2D::ZeroVector;
	return true;
}

void AAstronautPawn::HandleTogglePanelLock(const FInputActionValue& Value)
{
	SetPanelLocked(!bPanelLocked);
}

void AAstronautPawn::HandleRecenterHead(const FInputActionValue& Value)
{
	RecenterHead();
}

void AAstronautPawn::HandleCycleExternalCamera(const FInputActionValue& Value)
{
	// Panel modu kokpit işidir (araç zaten kokpite geri döndürür); klavyede V burada DSKY VERB tuşudur.
	if (ControlMode == EAstronautControlMode::Panel)
	{
		return;
	}
	OnCycleExternalCameraRequested.Broadcast();
}

void AAstronautPawn::HandleCockpitView(const FInputActionValue& Value)
{
	OnCockpitViewRequested.Broadcast();
}

void AAstronautPawn::HandleAttitude(const FInputActionValue& Value)
{
	AttitudeInput = Value.Get<FVector2D>();
	if (CVarInvertPitch.GetValueOnGameThread() != 0) { AttitudeInput.Y = -AttitudeInput.Y; }
}

void AAstronautPawn::HandleYaw(const FInputActionValue& Value)
{
	YawInput = FMath::Clamp(Value.Get<float>(), -1.f, 1.f);
}

void AAstronautPawn::HandleThrottleIncrease(const FInputActionValue& Value)
{
	ThrottleIncreaseRaw = FMath::Clamp(Value.Get<float>(), 0.f, 1.f);
}

void AAstronautPawn::HandleThrottleDecrease(const FInputActionValue& Value)
{
	ThrottleDecreaseRaw = FMath::Clamp(Value.Get<float>(), 0.f, 1.f);
}

// ---------------------------------------------------------------------------
// Kafa hareketi ve yakın bakış
// ---------------------------------------------------------------------------

void AAstronautPawn::RecenterHead()
{
	bRecentering = true;
}

void AAstronautPawn::ResetHead() { SnapHeadTo(0.f, RestHeadPitch); }

void AAstronautPawn::SnapHeadTo(float Yaw, float Pitch)
{
	if (bMenuLook || bQuickFocusAiming || bQuickFocusReturning)
	{
		return; // menu bakisi / hizli odak donusu surerken bas kilitli
	}
	HeadYaw = FMath::Clamp(Yaw, -MaxHeadYaw, MaxHeadYaw);
	HeadPitch = FMath::Clamp(Pitch, MinHeadPitch, MaxHeadPitch);
	bRecentering = false;
	SmoothedLook = FVector2D::ZeroVector;
}

void AAstronautPawn::SetMenuLook(bool bActive, float Yaw, float Pitch, float FOV, FVector EyeOffset)
{
	if (!bActive)
	{
		if (bMenuLook)
		{
			HeadPivot->SetRelativeLocation(MenuPivotSaved);   // göz konumunu koltuğa geri al
		}
		bMenuLook = false;
		RecenterHead();
		return;
	}
	if (!bMenuLook)
	{
		MenuPivotSaved = HeadPivot->GetRelativeLocation();
	}
	bMenuLook = true;
	// Menü kadrajı için göz koltukta geriye/yana kayabilir (ön plan objelerine derinlik).
	HeadPivot->SetRelativeLocation(MenuPivotSaved + EyeOffset);
	MenuYaw = FMath::Clamp(Yaw, -MaxHeadYaw, MaxHeadYaw);
	MenuPitch = FMath::Clamp(Pitch, -89.f, 89.f);
	MenuFOV = FMath::Clamp(FOV, 20.f, 120.f);
	bRecentering = false;
	bQuickFocusAiming = false;
	bQuickFocusReturning = false;
	// Oyun duraklatılmışsa (oyun içi menü) Tick çalışmaz: kadrajı hemen uygula.
	if (GetWorld() && GetWorld()->IsPaused())
	{
		HeadYaw = MenuYaw;
		HeadPitch = MenuPitch;
		HeadPivot->SetRelativeRotation(FRotator(HeadPitch, HeadYaw, 0.f));
		Camera->SetFieldOfView(MenuFOV);
	}
}

void AAstronautPawn::UpdateHeadLook(float DeltaSeconds)
{
	if (bMenuLook)
	{
		HeadYaw = FMath::FInterpTo(HeadYaw, MenuYaw, DeltaSeconds, 2.5f);
		HeadPitch = FMath::FInterpTo(HeadPitch, MenuPitch, DeltaSeconds, 2.5f);
		SmoothedLook = FVector2D::ZeroVector;
		HeadPivot->SetRelativeRotation(FRotator(HeadPitch, HeadYaw, 0.f));
		return;
	}

	// Hızlı odak: hedefe dönüş ya da önceki bakışa geri dönüş otomatik.
	if (bQuickFocusAiming || bQuickFocusReturning)
	{
		float TargetYaw = SavedHeadYaw;
		float TargetPitch = SavedHeadPitch;
		bool bValid = true;
		if (bQuickFocusAiming)
		{
			FVector Origin, Extent;
			AActor* Target = QuickFocusTarget.Get();
			bValid = Target != nullptr;
			if (bValid)
			{
				Target->GetActorBounds(false, Origin, Extent);
				bValid = ComputeHeadAnglesTo(Origin, TargetYaw, TargetPitch);
			}
		}

		if (bValid)
		{
			HeadYaw = FMath::FInterpTo(HeadYaw, TargetYaw, DeltaSeconds, QuickFocusTurnSpeed);
			HeadPitch = FMath::FInterpTo(HeadPitch, TargetPitch, DeltaSeconds, QuickFocusTurnSpeed);
			SmoothedLook = FVector2D::ZeroVector;
			if (FMath::IsNearlyEqual(HeadYaw, TargetYaw, 0.5f) && FMath::IsNearlyEqual(HeadPitch, TargetPitch, 0.5f))
			{
				bQuickFocusAiming = false;      // vardı: ince bakış serbest
				bQuickFocusReturning = false;
			}
			HeadPivot->SetRelativeRotation(FRotator(HeadPitch, HeadYaw, 0.f));
			return;
		}
		bQuickFocusAiming = false;
		bQuickFocusReturning = false;
	}

	if (bRecentering)
	{
		HeadYaw = FMath::FInterpTo(HeadYaw, 0.f, DeltaSeconds, RecenterSpeed);
		HeadPitch = FMath::FInterpTo(HeadPitch, RestHeadPitch, DeltaSeconds, RecenterSpeed);
		SmoothedLook = FVector2D::ZeroVector;

		if (FMath::IsNearlyZero(HeadYaw, 0.1f) && FMath::IsNearlyEqual(HeadPitch, RestHeadPitch, 0.1f))
		{
			bRecentering = false;
		}
	}
	else
	{
		SmoothedLook = FMath::Vector2DInterpTo(SmoothedLook, bOutsideLook ? FVector2D::ZeroVector : LookInput, DeltaSeconds, LookSmoothing);

		// K2: yavaşlatmalar çarpılmaz, en güçlüsü uygulanır. Hızlı odak + odaklı tuş birlikte
		// 0.3 x 0.55 = 0.165'e düşüp başı yanlış (komşu) tuşa "yapıştırıyordu".
		float Slow = 1.f;
		// Nişan yardımı yalnızca Panel modunda; uçarken bakış hızı sabit kalsın.
		if (ControlMode == EAstronautControlMode::Panel && FocusedActor.IsValid())
		{
			Slow = FMath::Min(Slow, FocusLookSlowdown);
		}
		if (bZoomHeld)
		{
			Slow = FMath::Min(Slow, ZoomLookSlowdown);
		}
		if (bQuickFocusHeld)
		{
			Slow = FMath::Min(Slow, QuickFocusLookSlowdown);
		}
		const float Speed = HeadTurnSpeed * Slow;

		HeadYaw = FMath::Clamp(HeadYaw + static_cast<float>(SmoothedLook.X) * Speed * DeltaSeconds, -MaxHeadYaw, MaxHeadYaw);
		HeadPitch = FMath::Clamp(HeadPitch + static_cast<float>(SmoothedLook.Y) * Speed * DeltaSeconds, MinHeadPitch, MaxHeadPitch);
	}

	// Koltuğa göreli dönüş: araç dünya uzayında nasıl dönerse dönsün geçerli.
	HeadPivot->SetRelativeRotation(FRotator(HeadPitch, HeadYaw, 0.f));
}

static TAutoConsoleVariable<float> CVarFloating(TEXT("a9.KokpitSuzulme"), 1.f, TEXT("Kokpitte ağırlıksız süzülme: 0 = yok, 1 = olağan (Meridian ile aynı his), 2 = belirgin."));

void AAstronautPawn::UpdateFloating(float DeltaSeconds)
{
	// Meridian'daki hareketin kemerli hâli. Serbest düşüşte tam, motor çalışırken neredeyse yok, yere değince durur.
	float Goal = 0.f;
	const ASpacecraftActor* Craft = Cast<ASpacecraftActor>(GetAttachParentActor());
	if (const USpacecraftFlightComponent* Flight = Craft ? Craft->FindComponentByClass<USpacecraftFlightComponent>() : nullptr)
	{
		const float Throttle = Flight->GetActualThrottle() * Flight->GetThrustScale();
		const bool bResting = Craft->HasLanded() && Throttle < 0.02f;
		Goal = bResting ? 0.f : FMath::Lerp(1.f, 0.12f, FMath::Clamp(Throttle * 8.f, 0.f, 1.f));
	}
	// Şalter seçerken ve yakından bakarken el ile göz ayrılmasın.
	if (ControlMode == EAstronautControlMode::Panel || bQuickFocusHeld || bZoomHeld) { Goal *= 0.25f; }
	if (bMenuLook) { Goal = 0.f; }
	FloatLevel = FMath::FInterpTo(FloatLevel, Goal * FMath::Clamp(CVarFloating.GetValueOnGameThread(), 0.f, 3.f), DeltaSeconds, 0.9f);
	FloatClock += DeltaSeconds;
	const float T = FloatClock;
	const FVector Drift(FMath::PerlinNoise1D(T * 0.23f) * 1.1, FMath::PerlinNoise1D(T * 0.19f + 20.f) * 1.4, FMath::PerlinNoise1D(T * 0.27f + 40.f) * 1.5);
	const FRotator Tilt(FMath::PerlinNoise1D(T * 0.21f + 9.f) * 0.5f, 0.f, FMath::PerlinNoise1D(T * 0.17f + 3.f) * 1.0f);
	Camera->SetRelativeLocationAndRotation(FVector(9.0, 0.0, 11.0) + Drift * FloatLevel, Tilt * FloatLevel);
}

void AAstronautPawn::UpdateZoom(float DeltaSeconds)
{
	const float TargetFOV = bMenuLook ? MenuFOV : (bQuickFocusHeld ? QuickFocusFOV : (bZoomHeld ? ZoomedFOV : DefaultFOV));
	const float NewFOV = FMath::FInterpTo(Camera->FieldOfView, TargetFOV, DeltaSeconds, ZoomInterpSpeed);
	Camera->SetFieldOfView(NewFOV);
}

// ---------------------------------------------------------------------------
// Etkileşim odağı
// ---------------------------------------------------------------------------

void AAstronautPawn::UpdateFocusTrace()
{
	// Uçuş modunda odak yok: etiket parlamaz, kumanda titremez.
	if (bOutsideLook || (bFocusOnlyInPanelMode && ControlMode != EAstronautControlMode::Panel))
	{
		SetFocusedActor(nullptr);
		return;
	}

	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	// FVector UE5'te çift duyarlıklıdır (LWC); dünya konumlarında float kullanılmaz.
	const FVector Start = Camera->GetComponentLocation();
	const FVector End = Start + Camera->GetForwardVector() * static_cast<double>(InteractionRange);

	FCollisionQueryParams Params(SCENE_QUERY_STAT(CockpitFocusTrace), /*bTraceComplex*/ false, this);

	auto IsUsable = [this](AActor* A)
	{
		return A && A->Implements<UInteractableInterface>() && IInteractableInterface::Execute_CanInteract(A, this);
	};

	// 1) Once tam nisan cizgisi: kucuk ve sik DSKY tuslarinda komsu tusun odagi calmasini onler.
	AActor* NewFocus = nullptr;
	FHitResult Hit;
	const bool bLineHit = World->LineTraceSingleByChannel(Hit, Start, End, InteractionTraceChannel, Params);
	if (bLineHit && IsUsable(Hit.GetActor()))
	{
		NewFocus = Hit.GetActor();
	}
	else
	{
		// 2) Nisan yardimi (K2). Hizli odak / yakin bakista yaricap kuculur. Cizgi bir yuzeye (panel,
		//    tus arasi bosluk) degdiyse, o noktanin cevresindeki etkilesimli parcalardan MERKEZI nisan
		//    cizgisine EN YAKIN olani secilir: tarama yolunda ilk degen komsu tus artik kazanmaz.
		const float Radius = InteractionTraceRadius * ((bQuickFocusHeld || bZoomHeld) ? PrecisionTraceRadiusScale : 1.f);
		const FVector Dir = Camera->GetForwardVector();
		FVector Probe = FVector::ZeroVector;
		bool bHaveProbe = false;
		if (bLineHit)
		{
			Probe = Hit.ImpactPoint;
			bHaveProbe = true;
		}
		else
		{
			FHitResult SweepHit;
			if (World->SweepSingleByChannel(SweepHit, Start, End, FQuat::Identity, InteractionTraceChannel,
				FCollisionShape::MakeSphere(Radius), Params))
			{
				Probe = SweepHit.ImpactPoint;
				bHaveProbe = true;
			}
		}
		if (bHaveProbe)
		{
			TArray<FOverlapResult> Overlaps;
			World->OverlapMultiByChannel(Overlaps, Probe, FQuat::Identity, InteractionTraceChannel,
				FCollisionShape::MakeSphere(Radius), Params);
			double BestDist = TNumericLimits<double>::Max();
			for (const FOverlapResult& O : Overlaps)
			{
				AActor* A = O.GetActor();
				if (!IsUsable(A)) { continue; }
				const FVector C = O.Component.IsValid() ? O.Component->Bounds.Origin : A->GetActorLocation();
				const double D = FMath::PointDistToLine(C, Dir, Start);
				if (D < BestDist)
				{
					BestDist = D;
					NewFocus = A;
				}
			}
		}
	}

	SetFocusedActor(NewFocus);
}

void AAstronautPawn::SetFocusedActor(AActor* NewFocus)
{
	AActor* OldFocus = FocusedActor.Get();
	if (OldFocus == NewFocus)
	{
		return;
	}

	if (OldFocus)
	{
		IInteractableInterface::Execute_OnFocusEnd(OldFocus, this);
	}

	FocusedActor = NewFocus;
	{
		const ABaseCockpitSwitch* Sw = Cast<ABaseCockpitSwitch>(NewFocus);
		UE_LOG(LogTemp, Display, TEXT("[A9] Odak: %s [%s]"), NewFocus ? *NewFocus->GetName() : TEXT("-"), Sw ? *Sw->GetSwitchId().ToString() : TEXT(""));
		GLog->Flush();
	}

	FText Prompt;
	if (NewFocus)
	{
		IInteractableInterface::Execute_OnFocusBegin(NewFocus, this);
		Prompt = IInteractableInterface::Execute_GetInteractionPrompt(NewFocus);

		// Diegetic odak: kısa dokunsal darbe.
		if (FocusForceFeedback)
		{
			if (APlayerController* PC = Cast<APlayerController>(GetController()))
			{
				PC->ClientPlayForceFeedback(FocusForceFeedback);
			}
		}
	}

	OnFocusedInteractableChanged.Broadcast(NewFocus, Prompt);
}

// ---------------------------------------------------------------------------
// Kamera sarsıntısı
// ---------------------------------------------------------------------------

void AAstronautPawn::SetEngineVibration(float Intensity)
{
	APlayerCameraManager* CameraManager = GetCameraManager();
	if (!CameraManager)
	{
		return;
	}

	Intensity = FMath::Clamp(Intensity, 0.f, 1.f);

	if (Intensity <= KINDA_SMALL_NUMBER)
	{
		if (EngineShakeInstance)
		{
			CameraManager->StopCameraShake(EngineShakeInstance, /*bImmediately*/ false);
			EngineShakeInstance = nullptr;
		}
		return;
	}

	if (!EngineVibrationShake)
	{
		return;
	}

	if (!EngineShakeInstance || EngineShakeInstance->IsFinished())
	{
		EngineShakeInstance = CameraManager->StartCameraShake(EngineVibrationShake, 1.f);
	}

	if (EngineShakeInstance)
	{
		EngineShakeInstance->ShakeScale = Intensity * EngineVibrationMaxScale;
	}
}

void AAstronautPawn::PlayImpactShake(float Scale)
{
	if (!ImpactShake)
	{
		return;
	}

	if (APlayerCameraManager* CameraManager = GetCameraManager())
	{
		CameraManager->StartCameraShake(ImpactShake, Scale);
	}
}

// ---------------------------------------------------------------------------
// Vizör
// ---------------------------------------------------------------------------

void AAstronautPawn::SetStressLevel(float NewStress)
{
	StressLevel = FMath::Clamp(NewStress, 0.f, 1.f);
}

void AAstronautPawn::SetGForceVignette(float NewAmount)
{
	GForceVignette = FMath::Clamp(NewAmount, 0.f, 1.f);
}

void AAstronautPawn::UpdateVisor(float DeltaSeconds)
{
	if (!VisorPostProcessMID && !VisorMeshMID)
	{
		return;
	}

	// Nefes döngüsü: stres arttıkça hızlanır ve buğu artar.
	const float BreathRate = FMath::Lerp(
		static_cast<float>(BreathRateRange.X),
		static_cast<float>(BreathRateRange.Y),
		StressLevel);

	BreathPhase = FMath::Fmod(BreathPhase + DeltaSeconds * BreathRate * UE_TWO_PI, UE_TWO_PI);

	const float BreathPulse = 0.5f + 0.5f * FMath::Sin(BreathPhase); // 0..1
	const float Fog = FMath::Clamp(BaseFog + MaxBreathFog * StressLevel * BreathPulse, 0.f, 1.f);

	// Vizöre kazınmış nişan: yalnızca Panel modunda, çok soluk.
	float ReticleTarget = 0.f;
	if (ControlMode == EAstronautControlMode::Panel)
	{
		ReticleTarget = ReticleOpacity * (FocusedActor.IsValid() ? ReticleFocusBoost : 1.f);
	}
	CurrentReticleOpacity = FMath::FInterpTo(CurrentReticleOpacity, FMath::Clamp(ReticleTarget, 0.f, 1.f), DeltaSeconds, ReticleInterpSpeed);
	if (VisorPostProcessMID)
	{
		VisorPostProcessMID->SetScalarParameterValue(ReticleParameterName, CurrentReticleOpacity);
	}

	for (UMaterialInstanceDynamic* MID : { VisorPostProcessMID.Get(), VisorMeshMID.Get() })
	{
		if (MID)
		{
			MID->SetScalarParameterValue(FogParameterName, Fog);
			MID->SetScalarParameterValue(VignetteParameterName, GForceVignette);
		}
	}
}

// ---------------------------------------------------------------------------
// Klavyeden DSKY girişi (Panel modu)
// ---------------------------------------------------------------------------

namespace
{
	struct FA9DskyKeyRow
	{
		FKey Key;
		FKey AltKey;
		const TCHAR* SwitchId;
	};

	const TArray<FA9DskyKeyRow>& GetA9DskyKeyRows()
	{
		static const TArray<FA9DskyKeyRow> Rows = {
			{ EKeys::Zero,      EKeys::NumPadZero,  TEXT("DSKY_0") },
			{ EKeys::One,       EKeys::NumPadOne,   TEXT("DSKY_1") },
			{ EKeys::Two,       EKeys::NumPadTwo,   TEXT("DSKY_2") },
			{ EKeys::Three,     EKeys::NumPadThree, TEXT("DSKY_3") },
			{ EKeys::Four,      EKeys::NumPadFour,  TEXT("DSKY_4") },
			{ EKeys::Five,      EKeys::NumPadFive,  TEXT("DSKY_5") },
			{ EKeys::Six,       EKeys::NumPadSix,   TEXT("DSKY_6") },
			{ EKeys::Seven,     EKeys::NumPadSeven, TEXT("DSKY_7") },
			{ EKeys::Eight,     EKeys::NumPadEight, TEXT("DSKY_8") },
			{ EKeys::Nine,      EKeys::NumPadNine,  TEXT("DSKY_9") },
			{ EKeys::V,         EKeys::Invalid,     TEXT("DSKY_VERB") },
			{ EKeys::N,         EKeys::Invalid,     TEXT("DSKY_NOUN") },
			{ EKeys::Enter,     EKeys::Invalid,     TEXT("DSKY_ENTR") },
			{ EKeys::BackSpace, EKeys::Delete,      TEXT("DSKY_CLR") },
			{ EKeys::R,         EKeys::Invalid,     TEXT("DSKY_RSET") },
			{ EKeys::P,         EKeys::Invalid,     TEXT("DSKY_PRO") },
			{ EKeys::K,         EKeys::Invalid,     TEXT("DSKY_KEYREL") },
			{ EKeys::Add,       EKeys::Equals,      TEXT("DSKY_PLUS") },
			{ EKeys::Subtract,  EKeys::Hyphen,      TEXT("DSKY_MINUS") },
		};
		return Rows;
	}
}

void AAstronautPawn::ReleaseDskyKeyboardKeys()
{
	for (const TPair<int32, TWeakObjectPtr<AActor>>& Pair : DskyKeyboardHeld)
	{
		if (AActor* Target = Pair.Value.Get())
		{
			IInteractableInterface::Execute_OnInteractReleased(Target, this);
		}
	}
	DskyKeyboardHeld.Reset();
}

void AAstronautPawn::UpdateDskyKeyboard()
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !IsLocallyControlled() || ControlMode != EAstronautControlMode::Panel || bMenuLook)
	{
		// Mod değişti / menü açıldı: basılı kalan tuş takılı kalmasın.
		if (DskyKeyboardHeld.Num() > 0)
		{
			ReleaseDskyKeyboardKeys();
		}
		return;
	}

	const ASpacecraftActor* Craft = nullptr;
	const TArray<FA9DskyKeyRow>& Rows = GetA9DskyKeyRows();
	for (int32 Index = 0; Index < Rows.Num(); ++Index)
	{
		const FA9DskyKeyRow& Row = Rows[Index];
		const bool bDown = PC->IsInputKeyDown(Row.Key) || (Row.AltKey.IsValid() && PC->IsInputKeyDown(Row.AltKey));
		// Düşük kare hızında kısa bir dokunuş aynı kare içinde basılıp bırakılabilir; "az önce basıldı"
		// olay sayacı bunu kaçırmaz. Tuş en az bir kare basılı görünür, sonraki karede bırakılır.
		const bool bJustPressed = PC->WasInputKeyJustPressed(Row.Key) || (Row.AltKey.IsValid() && PC->WasInputKeyJustPressed(Row.AltKey));
		const bool bHeld = DskyKeyboardHeld.Contains(Index);

		if ((bDown || bJustPressed) && !bHeld)
		{
			if (!Craft)
			{
				Craft = ASpacecraftActor::FindOwningSpacecraft(this);
				if (!Craft)
				{
					return; // Koltukta değil: DSKY yok.
				}
			}
			ABaseCockpitSwitch* Switch = Craft->FindSwitchById(FName(Row.SwitchId));
			// Tuş bulunamasa da "basılı" kaydı tutulur ki her karede yeniden aranmasın.
			DskyKeyboardHeld.Add(Index, Switch);
			if (Switch)
			{
				UE_LOG(LogTemp, Display, TEXT("[A9] DSKY klavye: %s"), Row.SwitchId);
				IInteractableInterface::Execute_OnInteractPressed(Switch, this);
			}
		}
		else if (!bDown && bHeld)
		{
			if (AActor* Target = DskyKeyboardHeld[Index].Get())
			{
				IInteractableInterface::Execute_OnInteractReleased(Target, this);
			}
			DskyKeyboardHeld.Remove(Index);
		}
	}
}
