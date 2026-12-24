// BaseCockpitSwitch.cpp  (v2 — diegetic odak parlaması + koruma kapağı)

#include "Cockpit/BaseCockpitSwitch.h"

#include "Audio/A9AcousticsSubsystem.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Curves/CurveFloat.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"
#include "Engine/World.h"
#include "Semiotic/A9Semiotic.h"

namespace
{
	// BATCH 4 test sayaçları: 0 = şalter, 1 = röle, 2 = DSKY bip
	int32 GA9SoundCounts[3] = { 0, 0, 0 };

	USoundBase* LoadA9SwitchSound(const TCHAR* Name)
	{
		static TMap<FName, TWeakObjectPtr<USoundBase>> Cache;
		const FName Key(Name);
		if (const TWeakObjectPtr<USoundBase>* Found = Cache.Find(Key))
		{
			if (Found->IsValid()) { return Found->Get(); }
		}
		const FString Path = FString::Printf(TEXT("/Game/_Project/Audio/A9/%s.%s"), Name, Name);
		USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		Cache.Add(Key, S);
		return S;
	}

	void ConfigureQueryMesh(UStaticMeshComponent* Mesh)
	{
		Mesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		Mesh->SetCollisionResponseToAllChannels(ECR_Ignore);
		Mesh->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
		Mesh->SetGenerateOverlapEvents(false);
	}
}

ABaseCockpitSwitch::ABaseCockpitSwitch()
{
	// Tick yalnızca bir animasyon (hareket, kapak, parlama) sürerken açıktır.
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	SwitchRoot = CreateDefaultSubobject<USceneComponent>(TEXT("SwitchRoot"));
	SwitchRoot->SetMobility(EComponentMobility::Movable); // Araçla birlikte hareket eder
	SetRootComponent(SwitchRoot);

	HousingMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HousingMesh"));
	HousingMesh->SetupAttachment(SwitchRoot);
	ConfigureQueryMesh(HousingMesh);

	MovingMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MovingMesh"));
	MovingMesh->SetupAttachment(SwitchRoot);
	ConfigureQueryMesh(MovingMesh);
	MovingMesh->SetCastShadow(false); // Küçük hareketli parçalar: gölge maliyeti görünür katkı vermez

	LabelMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LabelMesh"));
	LabelMesh->SetupAttachment(SwitchRoot);
	ConfigureQueryMesh(LabelMesh);
	LabelMesh->SetCastShadow(false);

	GuardMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("GuardMesh"));
	GuardMesh->SetupAttachment(SwitchRoot);
	ConfigureQueryMesh(GuardMesh);
	GuardMesh->SetCastShadow(false);
}

void ABaseCockpitSwitch::BeginPlay()
{
	Super::BeginPlay();

	InitialRelativeLocation = MovingMesh->GetRelativeLocation();
	InitialRelativeQuat = MovingMesh->GetRelativeRotation().Quaternion();
	GuardInitialQuat = GuardMesh->GetRelativeRotation().Quaternion();

	// Kullanılmayan bileşenleri yok et: araç her kare hareket ettiği için boş bileşenler de
	// dönüşüm güncellemesi ödüyor. Yüzlerce şalterde bu fark edilir.
	if (LabelMesh && !LabelMesh->GetStaticMesh())
	{
		LabelMesh->DestroyComponent();
		LabelMesh = nullptr;
	}
	if (GuardMesh && (!bHasGuard || !GuardMesh->GetStaticMesh()))
	{
		GuardMesh->DestroyComponent();
		GuardMesh = nullptr;
		bHasGuard = false;
	}

	NumPositions = FMath::Max(NumPositions, 2);
	CurrentPosition = FMath::Clamp(InitialPosition, 0, NumPositions - 1);

	CurrentValue = ValueForPosition(CurrentPosition);
	AnimStartValue = CurrentValue;
	AnimTargetValue = CurrentValue;
	ApplyVisual(CurrentValue);

	LoadDefaultSounds();

	// Şalter açık konumda başlıyorsa kapağı da açık başlat.
	bGuardOpen = bHasGuard && CurrentPosition > 0;
	GuardAlpha = bGuardOpen ? 1.f : 0.f;
	ApplyGuardVisual();
}

void ABaseCockpitSwitch::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	bool bStillActive = false;

	// ---- Ana hareket ----
	if (bAnimating)
	{
		AnimElapsed += DeltaSeconds;
		const float Alpha = (AnimDuration > KINDA_SMALL_NUMBER)
			? FMath::Clamp(AnimElapsed / AnimDuration, 0.f, 1.f)
			: 1.f;

		const float Eased = AnimCurve
			? AnimCurve->GetFloatValue(Alpha)
			: FMath::InterpEaseOut(0.f, 1.f, Alpha, 2.f);

		CurrentValue = (Alpha >= 1.f) ? AnimTargetValue : FMath::Lerp(AnimStartValue, AnimTargetValue, Eased);
		ApplyVisual(CurrentValue);

		bAnimating = Alpha < 1.f;
		bStillActive |= bAnimating;
	}

	// ---- Koruma kapağı ----
	const float GuardTarget = bGuardOpen ? 1.f : 0.f;
	if (bHasGuard && !FMath::IsNearlyEqual(GuardAlpha, GuardTarget))
	{
		GuardAlpha = FMath::FInterpConstantTo(GuardAlpha, GuardTarget, DeltaSeconds, 1.f / FMath::Max(GuardAnimDuration, 0.01f));
		ApplyGuardVisual();
		bStillActive |= !FMath::IsNearlyEqual(GuardAlpha, GuardTarget);
	}

	// ---- Odak parlaması ----
	const float GlowTarget = bFocused ? 1.f : 0.f;
	if (!FMath::IsNearlyEqual(GlowAlpha, GlowTarget, 0.005f))
	{
		GlowAlpha = FMath::FInterpTo(GlowAlpha, GlowTarget, DeltaSeconds, FocusGlowInterpSpeed);
		if (FMath::IsNearlyEqual(GlowAlpha, GlowTarget, 0.005f))
		{
			GlowAlpha = GlowTarget;
		}
		ApplyFocusGlow();
		bStillActive |= GlowAlpha != GlowTarget;
	}

	if (!bStillActive)
	{
		SetActorTickEnabled(false);
	}
}

// ---------------------------------------------------------------------------
// Genel API
// ---------------------------------------------------------------------------

void ABaseCockpitSwitch::SetPosition(int32 NewPosition, bool bAnimate, bool bPlaySound)
{
	NewPosition = FMath::Clamp(NewPosition, 0, NumPositions - 1);
	if (NewPosition == CurrentPosition)
	{
		return;
	}

	const bool bMovingUp = NewPosition > CurrentPosition;
	CurrentPosition = NewPosition;

	AnimStartValue = CurrentValue; // Yarıda kesilen animasyon kaldığı yerden devam eder
	AnimTargetValue = ValueForPosition(CurrentPosition);
	AnimElapsed = 0.f;

	if (bAnimate && AnimDuration > KINDA_SMALL_NUMBER)
	{
		bAnimating = true;
		SetActorTickEnabled(true);
	}
	else
	{
		bAnimating = false;
		CurrentValue = AnimTargetValue;
		ApplyVisual(CurrentValue);
	}

	if (bPlaySound)
	{
		USoundBase* Sound = (bMovingUp || !ReleaseSound) ? ActuateSound.Get() : ReleaseSound.Get();
		PlaySwitchSound(Sound);
		if (Sound) { ++GA9SoundCounts[0]; }

		// Panel arkasındaki röle: kollu şalterde ~70 ms sonra, daha kalın ve boğuk.
		if (bRelayClick && SwitchType == ECockpitSwitchType::ToggleSwitch && RelaySound)
		{
			PlayDelayed(RelaySound, 0.07f, 0.32f, bMovingUp ? 0.62f : 0.56f, 1);
		}
		// DSKY: kabul edilen komutta kısa bilgisayar bip'i.
		if (bMovingUp && ConfirmBeepSound)
		{
			PlayDelayed(ConfirmBeepSound, 0.11f, 0.16f, 1.85f, 2);
		}
	}

	const float Normalized = GetNormalizedValue();
	OnSwitchChanged.Broadcast(this, CurrentPosition, Normalized);
	K2_OnPositionChanged(CurrentPosition, Normalized);
}

float ABaseCockpitSwitch::GetNormalizedValue() const
{
	return (NumPositions > 1)
		? static_cast<float>(CurrentPosition) / static_cast<float>(NumPositions - 1)
		: 0.f;
}

void ABaseCockpitSwitch::SetGuardOpen(bool bOpen, bool bPlaySound)
{
	if (!bHasGuard || bGuardOpen == bOpen)
	{
		return;
	}

	bGuardOpen = bOpen;
	SetActorTickEnabled(true);

	if (bPlaySound)
	{
		PlaySwitchSound(bOpen ? GuardOpenSound.Get() : GuardCloseSound.Get());
	}
}

// ---------------------------------------------------------------------------
// IInteractableInterface
// ---------------------------------------------------------------------------

void ABaseCockpitSwitch::OnFocusBegin_Implementation(APawn* Interactor)
{
	bFocused = true;
	SetActorTickEnabled(true);
	K2_OnFocusChanged(true);
}

void ABaseCockpitSwitch::OnFocusEnd_Implementation(APawn* Interactor)
{
	bFocused = false;
	DialAccumulator = 0.f;
	SetActorTickEnabled(true);

	// Güvenli konumdaki şalterin kapağı kendiliğinden kapanır.
	if (bHasGuard && bGuardOpen && bAutoCloseGuard && CurrentPosition == 0)
	{
		SetGuardOpen(false);
	}

	K2_OnFocusChanged(false);
}

void ABaseCockpitSwitch::OnInteractPressed_Implementation(APawn* Interactor)
{
	if (bLocked)
	{
		if (LockedSound) { PlaySwitchSound(LockedSound); } else { A9Semiotic::Play(this, EA9Tone::Refused, 0.7f); }   // "olmaz" sesi her yerde aynı
		return;
	}

	// Kapak kapalıysa bu basış yalnızca kapağı kaldırır.
	if (bHasGuard && !bGuardOpen)
	{
		SetGuardOpen(true);
		return;
	}

	const int32 LastPosition = NumPositions - 1;

	switch (SwitchType)
	{
	case ECockpitSwitchType::ToggleSwitch:
	case ECockpitSwitchType::PushButton:
		if (bMomentary)
		{
			SetPosition(LastPosition);
		}
		else
		{
			// Kalıcı (latching): sıradaki konuma geç, sondan başa sar.
			SetPosition((CurrentPosition + 1) % NumPositions);
		}
		break;

	case ECockpitSwitchType::RotaryDial:
		// Tuşla tek kademe ilerlet; sonda başa döner.
		SetPosition((CurrentPosition + 1) % NumPositions);
		break;
	}
}

void ABaseCockpitSwitch::OnInteractReleased_Implementation(APawn* Interactor)
{
	if (bLocked)
	{
		return;
	}

	if (bMomentary && SwitchType != ECockpitSwitchType::RotaryDial)
	{
		SetPosition(0);
	}
}

void ABaseCockpitSwitch::OnInteractAxis_Implementation(APawn* Interactor, float AxisValue)
{
	if (SwitchType != ECockpitSwitchType::RotaryDial || bLocked)
	{
		return;
	}

	const UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	// Analog girdiyi kademe adımlarına çevir.
	DialAccumulator += AxisValue * DialStepsPerSecond * World->GetDeltaSeconds();

	while (DialAccumulator >= 1.f)
	{
		DialAccumulator -= 1.f;
		StepDial(+1);
	}
	while (DialAccumulator <= -1.f)
	{
		DialAccumulator += 1.f;
		StepDial(-1);
	}
}

bool ABaseCockpitSwitch::CanInteract_Implementation(const APawn* Interactor) const
{
	// Kilitli kontroller de odaklanabilir (LockedSound geri bildirimi için).
	return !IsHidden();
}

FText ABaseCockpitSwitch::GetInteractionPrompt_Implementation() const
{
	return DisplayName;
}

// ---------------------------------------------------------------------------
// İç yardımcılar
// ---------------------------------------------------------------------------

float ABaseCockpitSwitch::ValueForPosition(int32 Position) const
{
	const float Alpha = (NumPositions > 1)
		? static_cast<float>(Position) / static_cast<float>(NumPositions - 1)
		: 0.f;
	return FMath::Lerp(RestValue, ActuatedValue, Alpha);
}

FVector ABaseCockpitSwitch::GetMotionAxisWorld() const
{
	const FVector Local = InitialRelativeQuat.RotateVector(MotionAxis.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector));
	return (MovingMesh && MovingMesh->GetAttachParent() ? MovingMesh->GetAttachParent()->GetComponentTransform() : GetActorTransform()).TransformVectorNoScale(Local).GetSafeNormal() * (ActuatedValue >= RestValue ? 1.0 : -1.0);
}

void ABaseCockpitSwitch::ApplyVisual(float Value)
{
	if (!MovingMesh)
	{
		return;
	}

	const FVector Axis = MotionAxis.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);

	if (SwitchType == ECockpitSwitchType::PushButton)
	{
		// Yerel eksen boyunca öteleme (cm). Eksen, parçanın başlangıç yönelimine göre.
		const FVector Offset = InitialRelativeQuat.RotateVector(Axis) * static_cast<double>(Value);
		MovingMesh->SetRelativeLocation(InitialRelativeLocation + Offset);
	}
	else
	{
		// Yerel eksen etrafında dönüş (derece).
		const FQuat Delta(Axis, FMath::DegreesToRadians(static_cast<double>(Value)));
		MovingMesh->SetRelativeRotation(InitialRelativeQuat * Delta);
	}
}

void ABaseCockpitSwitch::ApplyGuardVisual()
{
	if (!bHasGuard || !GuardMesh)
	{
		return;
	}

	// Hafif ease: kapak menteşede hızlanıp yavaşlar.
	const float Eased = FMath::InterpEaseInOut(0.f, 1.f, GuardAlpha, 2.f);
	const FVector Axis = GuardAxis.GetSafeNormal(UE_SMALL_NUMBER, FVector::RightVector);
	const FQuat Delta(Axis, FMath::DegreesToRadians(static_cast<double>(GuardOpenAngle * Eased)));
	GuardMesh->SetRelativeRotation(GuardInitialQuat * Delta);
}

void ABaseCockpitSwitch::ApplyFocusGlow()
{
	const float Value = GlowAlpha * FocusGlowIntensity;

	auto Apply = [this, Value](UStaticMeshComponent* Mesh)
	{
		if (!Mesh || !Mesh->GetStaticMesh())
		{
			return;
		}
		if (bFocusGlowViaCustomPrimitiveData)
		{
			// Materyal örneği yok: çizim birleştirme (instancing) bozulmaz.
			Mesh->SetCustomPrimitiveDataFloat(FocusGlowDataIndex, Value);
		}
		else
		{
			Mesh->SetScalarParameterValueOnMaterials(FocusGlowParameter, Value);
		}
	};

	Apply(LabelMesh);
	if (bGlowHousingToo)
	{
		Apply(HousingMesh);
	}
}

void ABaseCockpitSwitch::SetPressPreview(float Alpha01)
{
	if (SwitchType != ECockpitSwitchType::PushButton || bLocked || bAnimating || CurrentPosition != 0)
	{
		return;
	}
	const float Rest = ValueForPosition(0);
	const float Full = ValueForPosition(NumPositions - 1);
	const float Target = FMath::Lerp(Rest, Full, 0.45f * FMath::Clamp(Alpha01, 0.f, 1.f));
	if (!FMath::IsNearlyEqual(Target, CurrentValue, 1.e-4f))
	{
		CurrentValue = Target;
		ApplyVisual(CurrentValue);
	}
}

void ABaseCockpitSwitch::SetCollisionActive(bool bActive)
{
	const ECollisionEnabled::Type Mode = bActive ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision;
	for (UStaticMeshComponent* Mesh : { HousingMesh.Get(), MovingMesh.Get(), LabelMesh.Get(), GuardMesh.Get() })
	{
		if (Mesh)
		{
			Mesh->SetCollisionEnabled(Mode);
		}
	}
}

void ABaseCockpitSwitch::StepDial(int32 Direction)
{
	int32 NewPosition = CurrentPosition + Direction;

	if (bDialWraps)
	{
		NewPosition = ((NewPosition % NumPositions) + NumPositions) % NumPositions;
	}
	else
	{
		NewPosition = FMath::Clamp(NewPosition, 0, NumPositions - 1);
	}

	SetPosition(NewPosition);
}

FVector ABaseCockpitSwitch::GetDebugSoundCounts()
{
	return FVector(GA9SoundCounts[0], GA9SoundCounts[1], GA9SoundCounts[2]);
}

void ABaseCockpitSwitch::ResetDebugSoundCounts()
{
	GA9SoundCounts[0] = GA9SoundCounts[1] = GA9SoundCounts[2] = 0;
}

void ABaseCockpitSwitch::LoadDefaultSounds()
{
	if (!bUseDefaultA9Sounds)
	{
		return;
	}
	const bool bDSKY = SwitchId.ToString().StartsWith(TEXT("DSKY_"));
	const bool bPush = SwitchType == ECockpitSwitchType::PushButton;
	if (!ActuateSound)
	{
		ActuateSound = LoadA9SwitchSound((bPush || bDSKY) ? TEXT("SW_A9_DSKYTus") : TEXT("SW_A9_SalterKlik"));
	}
	if (!ReleaseSound && !bPush && !bDSKY)
	{
		ReleaseSound = LoadA9SwitchSound(TEXT("SW_A9_SalterBirak"));
	}
	if (!LockedSound)
	{
		LockedSound = LoadA9SwitchSound(TEXT("SW_A9_SalterBirak"));
	}
	if (bHasGuard)
	{
		if (!GuardOpenSound)  { GuardOpenSound = LoadA9SwitchSound(TEXT("SW_A9_KapakAc")); }
		if (!GuardCloseSound) { GuardCloseSound = LoadA9SwitchSound(TEXT("SW_A9_KapakKapa")); }
	}
	if (!RelaySound && SwitchType == ECockpitSwitchType::ToggleSwitch)
	{
		RelaySound = LoadA9SwitchSound(TEXT("SW_A9_SalterKlik"));
	}
	if (!ConfirmBeepSound && bDSKY)
	{
		const FString Id = SwitchId.ToString().ToUpper();
		if (Id.Contains(TEXT("ENTR")) || Id.Contains(TEXT("PRO")) || Id.Contains(TEXT("RSET")) || Id.Contains(TEXT("KEY")))
		{
			ConfirmBeepSound = LoadA9SwitchSound(TEXT("SW_A9_UyariTonu"));
		}
	}
}

void ABaseCockpitSwitch::PlayDelayed(USoundBase* Sound, float Delay, float Volume, float Pitch, int32 CounterSlot)
{
	UWorld* World = GetWorld();
	if (!Sound || !World)
	{
		return;
	}
	TWeakObjectPtr<ABaseCockpitSwitch> WeakThis(this);
	TWeakObjectPtr<USoundBase> WeakSound(Sound);
	FTimerHandle Handle;
	World->GetTimerManager().SetTimer(Handle, [WeakThis, WeakSound, Volume, Pitch, CounterSlot]()
	{
		if (WeakThis.IsValid() && WeakSound.IsValid())
		{
			WeakThis->PlaySwitchSound(WeakSound.Get(), Volume, Pitch);
			++GA9SoundCounts[FMath::Clamp(CounterSlot, 0, 2)];
		}
	}, Delay, false);
}

void ABaseCockpitSwitch::PlaySwitchSound(USoundBase* Sound, float Volume, float PitchScale) const
{
	if (!Sound)
	{
		return;
	}

	const float Pitch = PitchScale * (1.f + FMath::FRandRange(-PitchVariance, PitchVariance));
	UGameplayStatics::PlaySoundAtLocation(
		this,
		Sound,
		MovingMesh ? MovingMesh->GetComponentLocation() : GetActorLocation(),
		Volume,
		Pitch,
		0.f,
		SoundAttenuation ? SoundAttenuation.Get() : A9Acoustics::Near(this));
}
