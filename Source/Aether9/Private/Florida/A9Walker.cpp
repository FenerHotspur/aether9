// A9Walker.cpp : bkz. A9Walker.h. Yürüyüş motorun karakter hareketidir (kapsül, basamak, eğim, zıplama); girdiler Enhanced Input ile okunur, klavye ve kumanda aynı eylemleri kullanır.

#include "Florida/A9Walker.h"
#include "Misc/CoreDelegates.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Sound/SoundWave.h"
#include "Florida/A9Loose.h"
#include "Florida/A9Paper.h"
#include "Florida/A9Compass.h"
#include "Florida/A9Notebook.h"
#include "Florida/A9PaperMap.h"
#include "Florida/A9Recovery.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Tracks.h"
#include "Florida/A9RoadLink.h"

#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/OverlapResult.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Language/A9Language.h"
#include "Subsystems/WorldSubsystem.h"
#include "UObject/UObjectHash.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInterface.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EngineUtils.h"
#include "Components/AudioComponent.h"
#include "Florida/A9Car.h"
#include "Florida/A9TwoWheel.h"
#include "Core/A9Crossing.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerStart.h"
#include "UI/A9MapTable.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Subtitle.h"
#include "Florida/A9FloridaSave.h"
#include "Florida/A9House.h"
#include "Florida/A9IceCream.h"
#include "Florida/A9Sky.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Florida, Log, All);

AA9Walker::AA9Walker()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(28.f, 88.f);
	bUseControllerRotationYaw = true;
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Goz"));
	Eye->SetupAttachment(GetCapsuleComponent());
	Eye->SetRelativeLocation(FVector(0.0, 0.0, 76.0));
	Eye->bUsePawnControlRotation = true;
	Eye->SetFieldOfView(78.f);
	FPostProcessSettings& PP = Eye->PostProcessSettings;      // pozlama eski dünyanınkiyle aynıdır: pişmiş yüzeyler ona göre ayarlı
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 14.2f;
	PP.bOverride_AutoExposureBias = true; PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.22f;
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->MaxWalkSpeed = 220.f; M->MaxWalkSpeedCrouched = 110.f;
	M->MaxAcceleration = 2600.f; M->BrakingDecelerationWalking = 2600.f; M->GroundFriction = 9.f; M->BrakingFrictionFactor = 1.f;
	M->JumpZVelocity = 400.f; M->AirControl = 0.35f; M->GravityScale = 1.f;
	M->MaxStepHeight = 42.f; M->SetWalkableFloorAngle(47.f); M->PerchRadiusThreshold = 10.f; M->bUseFlatBaseForFloorChecks = true;      // basamak ve iskele kenarında ayak yavaş yavaş batmaz
	M->SetCrouchedHalfHeight(56.f); M->NavAgentProps.bCanCrouch = true; M->bCanWalkOffLedgesWhenCrouching = true;
	M->bPushForceScaledToMass = true; M->PushForceFactor = 6000.f;      // sandık itilir, araç itilmez
}

UInputAction* AA9Walker::Make(const TCHAR* Name, bool bAxis)
{
	UInputAction* A = NewObject<UInputAction>(this, Name);
	A->ValueType = bAxis ? EInputActionValueType::Axis2D : EInputActionValueType::Boolean;
	Acts.Add(A);
	return A;
}

void AA9Walker::SetupPlayerInputComponent(UInputComponent* Input)
{
	Super::SetupPlayerInputComponent(Input);
	UEnhancedInputComponent* E = Cast<UEnhancedInputComponent>(Input);
	if (!E) { UE_LOG(LogA9Florida, Error, TEXT("[A9] FLORIDA: Enhanced Input yok, oyuncu yürüyemez")); return; }
	if (!Keys)
	{
		Keys = NewObject<UInputMappingContext>(this, TEXT("Tuslar"));
		UInputAction* Move = Make(TEXT("Yuru"), true);
		auto Axis = [this, Move](const FKey& K, bool bY, bool bNeg)
		{
			FEnhancedActionKeyMapping& Q = Keys->MapKey(Move, K);
			if (bY) { Q.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(this)); }
			if (bNeg) { Q.Modifiers.Add(NewObject<UInputModifierNegate>(this)); }
		};
		Axis(EKeys::W, true, false); Axis(EKeys::Up, true, false); Axis(EKeys::S, true, true); Axis(EKeys::Down, true, true);
		Axis(EKeys::D, false, false); Axis(EKeys::Right, false, false); Axis(EKeys::A, false, true); Axis(EKeys::Left, false, true);
		for (const FKey& K : { EKeys::Gamepad_Left2D }) { UInputModifierDeadZone* D = NewObject<UInputModifierDeadZone>(this); D->LowerThreshold = 0.02f; Keys->MapKey(Move, K).Modifiers.Add(D); }
		UInputAction* Mouse = Make(TEXT("Fare"), true); if (!FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { Keys->MapKey(Mouse, EKeys::Mouse2D); }
		UInputAction* St = Make(TEXT("Cubuk"), true); { UInputModifierDeadZone* D = NewObject<UInputModifierDeadZone>(this); D->LowerThreshold = 0.02f; Keys->MapKey(St, EKeys::Gamepad_Right2D).Modifiers.Add(D); }
		UInputAction* Jump_ = Make(TEXT("Zipla"), false); Keys->MapKey(Jump_, EKeys::SpaceBar); Keys->MapKey(Jump_, EKeys::Gamepad_FaceButton_Bottom);
		UInputAction* Run_ = Make(TEXT("Kos"), false); Keys->MapKey(Run_, EKeys::LeftShift);
		UInputAction* RunT = Make(TEXT("KosDegis"), false); Keys->MapKey(RunT, EKeys::Gamepad_LeftThumbstick);
		UInputAction* Duck = Make(TEXT("Egil"), false); Keys->MapKey(Duck, EKeys::C); Keys->MapKey(Duck, EKeys::LeftControl); Keys->MapKey(Duck, EKeys::Gamepad_FaceButton_Right);
		UInputAction* Use_ = Make(TEXT("Kullan"), false); Keys->MapKey(Use_, EKeys::E); Keys->MapKey(Use_, EKeys::Gamepad_FaceButton_Left);
	}
	E->BindAction(Acts[0], ETriggerEvent::Triggered, this, &AA9Walker::OnMove);
	E->BindAction(Acts[1], ETriggerEvent::Triggered, this, &AA9Walker::OnLook);
	E->BindAction(Acts[2], ETriggerEvent::Triggered, this, &AA9Walker::OnStick);
	E->BindAction(Acts[3], ETriggerEvent::Started, this, &AA9Walker::OnJump);
	E->BindAction(Acts[4], ETriggerEvent::Started, this, &AA9Walker::OnRun);
	E->BindAction(Acts[4], ETriggerEvent::Completed, this, &AA9Walker::OnRunStop);
	E->BindAction(Acts[5], ETriggerEvent::Started, this, &AA9Walker::OnRunToggle);
	E->BindAction(Acts[6], ETriggerEvent::Started, this, &AA9Walker::OnDuck);
	E->BindAction(Acts[7], ETriggerEvent::Started, this, &AA9Walker::OnUse);
	E->BindAction(Acts[7], ETriggerEvent::Completed, this, &AA9Walker::OnUseEnd);
	E->BindAction(Acts[7], ETriggerEvent::Canceled, this, &AA9Walker::OnUseEnd);
}

void AA9Walker::PawnClientRestart()
{
	Super::PawnClientRestart();
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (UEnhancedInputLocalPlayerSubsystem* S = PC ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()) : nullptr) { S->ClearAllMappings(); if (Keys) { S->AddMappingContext(Keys, 0); } }
}

void AA9Walker::OnMove(const FInputActionValue& V)
{
	const FVector2D D = V.Get<FVector2D>().GetClampedToMaxSize(1.0);
	if (Seat != 0) { if (D.Size() > 0.6 && Seat < 3) { Rise(); } return; }
	const FRotator Yaw(0.0, GetControlRotation().Yaw, 0.0);
	AddMovementInput(Yaw.Vector(), D.Y); AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y), D.X);
	if (!bRunHeld && D.Size() < 0.5) { bRun = false; }
}
void AA9Walker::OnLook(const FInputActionValue& V)
{
	const FVector2D D = V.Get<FVector2D>();
	if (Closer() && InHand.IsValid()) { InHand->Spin(D.X * 1.4, D.Y * 1.4, GetControlRotation()); return; }      // incelerken bakış değil eşya döner
	AddControllerYawInput(static_cast<float>(D.X) * 0.56f); AddControllerPitchInput(static_cast<float>(-D.Y) * 0.56f);      // eski dünyanın fare hızıyla aynı his
}
void AA9Walker::OnStick(const FInputActionValue& V) { Stick = V.Get<FVector2D>(); }
void AA9Walker::OnJump() { if (IsCrouched()) { UnCrouch(); } else { Jump(); } }
void AA9Walker::OnRun(const FInputActionValue&) { bRun = bRunHeld = true; if (IsCrouched()) { UnCrouch(); } }
void AA9Walker::OnRunStop(const FInputActionValue&) { bRun = bRunHeld = false; }
void AA9Walker::OnRunToggle() { bRun = !bRun; if (bRun && IsCrouched()) { UnCrouch(); } }
void AA9Walker::OnDuck() { if (IsCrouched()) { UnCrouch(); } else { Crouch(); } }
void AA9Walker::OnUse()
{
	// Elde eşya varken bakılan kapı ya da çekmece öteki elle açılır; boşa basılırsa eşya bırakılır, basılı tutulursa göze yaklaşır.
	if (InHand.IsValid() && !(Home.IsValid() && HomePart >= 0)) { Press = 0.f; return; }
	Use();
}
void AA9Walker::OnUseEnd()
{
	const float P = Press; Press = -1.f;
	if (InHand.IsValid() && P >= 0.f && P < 0.28f) { InHand->Drop(); InHand = nullptr; }
}

void AA9Walker::Rest(const FVector& EyeAt, float Yaw, bool bBed)
{
	if (Seat != 0) { return; }
	Seat = bBed ? 2 : 1; SeatEye = EyeAt; SeatFrom = Eye->GetComponentLocation(); SeatYaw = Yaw; SeatAt = 0.f; Asleep = 0.f;
	GetCharacterMovement()->StopMovementImmediately(); GetCharacterMovement()->DisableMovement();
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Florida/Ses/SW_YE_Cekmece_Kapa.SW_YE_Cekmece_Kapa"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySoundAtLocation(this, S, EyeAt, 0.12f, 0.45f); }
	UE_LOG(LogA9Florida, Display, TEXT("[A9] OYUNCU %s"), bBed ? TEXT("uzandi") : TEXT("oturdu"));
}

void AA9Walker::Wake(const FVector& EyeAt, float Yaw, float Pitch)
{
	Seat = 1; SeatEye = SeatFrom = EyeAt; SeatYaw = Yaw; SeatAt = 1.f; Asleep = 0.f; GetCharacterMovement()->StopMovementImmediately(); GetCharacterMovement()->DisableMovement(); Eye->SetWorldLocation(EyeAt);
	if (APlayerController* PC = Cast<APlayerController>(GetController())) { PC->SetControlRotation(FRotator(Pitch, Yaw, 0.0)); if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 3.4f, FLinearColor::Black, true, false); } }
	UE_LOG(LogA9Florida, Display, TEXT("[A9] OYUNCU uyandi"));
}

void AA9Walker::Rise()
{
	RiseFrom = Eye->GetComponentLocation(); RiseT = 0.f; RiseLong = FMath::Abs(RiseFrom.Z - GetActorLocation().Z - 76.0) > 60.0 ? 2.6f : 1.15f; Seat = 0; GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	SettleT = 0.f; SettleN = 0; SettleAt = GetActorLocation(); UE_LOG(LogA9Florida, Display, TEXT("[A9] OYUNCU kalkti, ayak %.2f m"), (GetActorLocation().Z - 88.0) * 0.01);
}

void AA9Walker::Stir()
{
	Seat = 0; RiseT = 1.f; Eye->SetRelativeLocation(FVector(0.0, 0.0, 76.0)); GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	if (APlayerController* PC = Cast<APlayerController>(GetController()); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StopCameraFade(); }
}

void AA9Walker::Settle()
{
	if (APlayerController* PC = Cast<APlayerController>(GetController())) { PC->FlushPressedKeys(); }      // direksiyonu tutan parmak inen adamı yürütmesin: basılı tuş ve itili çubuk sıfırlanır
	UCharacterMovementComponent* M = GetCharacterMovement(); M->StopMovementImmediately(); M->ClearAccumulatedForces(); M->SetBase(static_cast<UPrimitiveComponent*>(nullptr)); ConsumeMovementInputVector(); M->Velocity = FVector::ZeroVector;
	if (IsCrouched()) { UnCrouch(); } Stick = FVector2D::ZeroVector; bRun = bRunHeld = false; M->SetMovementMode(MOVE_Walking); M->bForceNextFloorCheck = true; SettleT = 0.f; SettleN = 0; SettleAt = GetActorLocation();
}

void AA9Walker::Use()
{
	UE_LOG(LogA9Florida, Display, TEXT("[A9] KULLAN: oturus %d, ev parcasi %d, bakilan %s"), Seat, Home.IsValid() ? HomePart : -1, Look.IsValid() ? *Look->GetName() : TEXT("-"));
	if (!Look.IsValid() && !Home.IsValid() && Seat == 0)      // eli boşa giden deneme: çevrede tutulacak ne vardı
	{
		const FVector A = Eye->GetComponentLocation(), D = GetControlRotation().Vector();
		for (TActorIterator<AA9Handy> It(GetWorld()); It; ++It) { const FVector To = It->GetActorLocation() - A; if (To.Size() < 500.0) { UE_LOG(LogA9Florida, Display, TEXT("[A9] KULLAN yakinda: %s %.0f cm, %.2f, carpisma %d"), *It->GetName(), To.Size(), FVector::DotProduct(To.GetSafeNormal(), D), It->Box ? static_cast<int32>(It->Box->GetCollisionEnabled()) : -1); } }
	}
	if (Seat != 0) { if (Seat < 3 && SeatAt > 0.6f) { Rise(); } return; }
	if (Home.IsValid() && HomePart >= 0) { Home->Use(HomePart, this); }
	else if (AA9Loose* L = Cast<AA9Loose>(Look.Get())) { if (!InHand.IsValid()) { InHand = L; Press = -1.f; L->Grab(Eye->GetComponentLocation(), GetControlRotation()); } }
	else if (AA9Handy* G = Cast<AA9Handy>(Look.Get())) { G->Take(this); }
	else if (AA9Paper* K = Cast<AA9Paper>(Look.Get())) { K->Use(this); }
	else if (AA9Door* D = Cast<AA9Door>(Look.Get())) { D->Use(this); }
	else if (AA9Car* C = Cast<AA9Car>(Look.Get())) { if (!C->Touch(this, Eye->GetComponentLocation(), Eye->GetForwardVector())) { C->Enter(this); } }
	else if (AA9TwoWheel* T = Cast<AA9TwoWheel>(Look.Get())) { T->Enter(this); }
	else if (AA9Treat* Ice = AA9Treat::InHand(this)) { Ice->Bite(); }      // önünde iş yoksa elindeki dondurmadan ısırır
}

void AA9Walker::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);
	DipV = FMath::Min(static_cast<float>(-GetCharacterMovement()->Velocity.Z) * 0.12f, 110.f);
	Walked = 1000.f;
}

void AA9Walker::Tick(float Dt)
{
	Super::Tick(Dt);
	if (Press >= 0.f) { Press += Dt; }
	if (SettleT < 6.f) { SettleT += Dt; if (SettleT > SettleN + 1.f) { ++SettleN; UE_LOG(LogA9Florida, Display, TEXT("[A9] OYUNCU indikten %d sn sonra: yer degisimi %.0f cm, hiz %.0f, kip %d, zemin %d"), SettleN, FVector::Dist(SettleAt, GetActorLocation()), GetVelocity().Size(), static_cast<int32>(GetCharacterMovement()->MovementMode), GetCharacterMovement()->CurrentFloor.IsWalkableFloor()); } }
	if (InHand.IsValid() && !GetController()) { InHand->Drop(); InHand = nullptr; Press = -1.f; }      // başka insana geçildi: el boşalır
	if (Closer() && InHand.IsValid() && !Stick.IsNearlyZero()) { InHand->Spin(Stick.X * 170.0 * Dt, Stick.Y * 170.0 * Dt, GetControlRotation()); Stick = FVector2D::ZeroVector; }
	if (!Stick.IsNearlyZero())
	{
		// Yarım çubuk ince ayar, tam çubuk hızlı dönüş.
		if (APlayerController* PC = Cast<APlayerController>(GetController()))
		{
			FRotator C = PC->GetControlRotation();
			C.Yaw += Stick.X * (75.0 + 95.0 * FMath::Abs(Stick.X)) * Dt;
			C.Pitch = FMath::Clamp(FRotator::NormalizeAxis(C.Pitch + Stick.Y * (55.0 + 55.0 * FMath::Abs(Stick.Y)) * Dt), -80.0, 80.0);
			PC->SetControlRotation(C);
		}
		Stick = FVector2D::ZeroVector;
	}
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->MaxWalkSpeed = FMath::FInterpConstantTo(M->MaxWalkSpeed, (bRun ? 540.f : 220.f) * Tread, Dt, 1600.f);
	// İniş ve adım: baş çok az oynar; mide bulandırmaz.
	DipV += (-Dip * 210.f - DipV * 22.f) * Dt; Dip = FMath::Clamp(Dip + DipV * Dt, -3.f, 12.f);
	const float V = static_cast<float>(GetVelocity().Size2D());
	const float High = (IsCrouched() ? 46.f : 76.f) - Dip + 0.9f * FMath::Sin(Bob * UE_TWO_PI) * FMath::Clamp(V / 540.f, 0.f, 1.f);
	Eye->SetRelativeLocation(FVector(0.0, 0.0, FMath::FInterpTo(static_cast<float>(Eye->GetRelativeLocation().Z), High, Dt, IsCrouched() ? 10.f : 16.f)));
	if (Seat == 0 && RiseT < 1.f)      // kalkış: göz yastıktan ya da koltuktan ayağa bir saniyede gelir, sıçramaz
	{
		// Yataktan: önce doğrulur, yatağın kenarında oturur, sonra ayağa kalkar. Koltuktan tek harekettir.
		RiseT = FMath::Min(1.f, RiseT + Dt / RiseLong); Eye->SetRelativeLocation(FVector(0.0, 0.0, High)); const FVector Up = Eye->GetComponentLocation(); FVector E;      // hedef her karede gövdeden okunur; gözün kendi yerinden okununca hedef onunla birlikte döşemenin altına iniyordu (28 Aralık 21:36)
		if (RiseLong > 2.f)
		{
			const FVector Sit(FMath::Lerp(RiseFrom.X, Up.X, 0.55), FMath::Lerp(RiseFrom.Y, Up.Y, 0.62), Up.Z - 43.0);
			E = RiseT < 0.5f ? FMath::Lerp(RiseFrom, Sit, static_cast<double>(FMath::SmoothStep(0.f, 0.44f, RiseT))) : FMath::Lerp(Sit, Up, static_cast<double>(FMath::SmoothStep(0.56f, 1.f, RiseT)));
		}
		else { const float K = FMath::SmoothStep(0.f, 1.f, RiseT); E = FMath::Lerp(RiseFrom, Up, static_cast<double>(K)); E.Z -= 7.0 * FMath::Sin(UE_DOUBLE_PI * K) * (1.0 - K); }
		Eye->SetWorldLocation(E);
		// Doğrulurken bakış da tavandan odaya iner; inmeyince ayakta tavana bakar kalıyordu (28 Aralık 22:07 karesi). Yalnız yukarı bakışı indirir, oyuncunun yönüne karışmaz.
		if (APlayerController* PC = Cast<APlayerController>(GetController())) { FRotator C = PC->GetControlRotation(); C.Pitch = FRotator::NormalizeAxis(C.Pitch); if (C.Pitch > -3.0) { C.Pitch = FMath::FInterpTo(static_cast<float>(C.Pitch), -4.f, Dt, 3.2f); C.Roll = 0.0; PC->SetControlRotation(C); } }
	}
	if (Seat != 0)
	{
		SeatAt = FMath::Min(1.f, SeatAt + Dt / (Seat == 2 ? 1.6f : 0.9f));
		Eye->SetWorldLocation(FMath::Lerp(SeatFrom, SeatEye, FMath::SmoothStep(0.f, 1.f, SeatAt)));
		APlayerController* PC = Cast<APlayerController>(GetController());
		if (PC && SeatAt < 1.f) { PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(), FRotator(Seat == 1 ? -4.0 : 38.0, SeatYaw, 0.0), Dt, 4.f)); }
		AA9Sky* Sky = AA9Sky::Get(GetWorld());
		if (Seat == 2 && SeatAt >= 1.f && Sky && PC && PC->PlayerCameraManager)
		{
			// Göz ağır ağır kapanır. Gece uyuyan 06.45'te, gündüz uzanan bir saat sonra uyanır.
			if (Asleep == 0.f) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 2.2f, FLinearColor::Black, true, true); }
			Asleep += Dt;
			if (Asleep > 2.5f) { const double H = Sky->Hour; SleepLeft = H >= 19.5 ? 30.75 - H : H < 5.5 ? 6.75 - H : 1.0; Seat = 3; }
		}
		else if (Seat == 3 && Sky)
		{
			const double Step = FMath::Min(SleepLeft, 3.2 * Dt); Sky->Pass(Step); SleepLeft -= Step;      // kapalı gözün ardında saat akar; sabahın sesi gelir
			if (SleepLeft <= 0.0) { Seat = 4; Asleep = 0.f; if (PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 3.0f, FLinearColor::Black, true, false); } }
		}
		else if (Seat == 4) { Asleep += Dt; if (Asleep > 2.2f) { Seat = 1; } }
		return;
	}
	Swim(Dt);
	if (M->IsMovingOnGround()) { Step(Dt); }
	if (AA9Loose* L = InHand.Get()) { L->Follow(Eye->GetComponentLocation(), GetControlRotation(), Closer(), Dt); if (L->Slipped()) { L->Drop(); InHand = nullptr; Press = -1.f; } }

	// Bakılan nesne: gözün önünde 2,4 m; geniş bir top süpürülür, tam nişan gerekmez.
	Look = nullptr;
	TArray<FHitResult> Hits;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Bak), false, this); if (InHand.IsValid()) { Q.AddIgnoredActor(InHand.Get()); }
	const FVector A = Eye->GetComponentLocation(), B = A + GetControlRotation().Vector() * 240.0;
	GetWorld()->SweepMultiByChannel(Hits, A, B, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(16.f), Q);
	// Evin parçaları: önce tam bakılan, sonra yakınından geçilen; duvarın arkasındaki alınmaz.
	AA9House* Was = Home.Get(); Home = nullptr; HomePart = -1;
	{
		FHitResult W; FCollisionQueryParams Qc(SCENE_QUERY_STAT(A9BakEv), true, this); if (InHand.IsValid()) { Qc.AddIgnoredActor(InHand.Get()); }
		const bool bHit = GetWorld()->LineTraceSingleByChannel(W, A, A + (B - A) * 0.9, ECC_Visibility, Qc);
		if (AA9House* E = bHit ? Cast<AA9House>(W.GetActor()) : nullptr) { HomePart = E->PartOf(W.GetComponent()); if (HomePart >= 0) { Home = E; } }
		if (HomePart < 0)
		{
			TArray<FHitResult> Close; const FVector End = bHit ? W.ImpactPoint : A + (B - A) * 0.9;
			GetWorld()->SweepMultiByObjectType(Close, A, End, FQuat::Identity, FCollisionObjectQueryParams(ECC_WorldDynamic), FCollisionShape::MakeSphere(9.f), Qc);
			float Best = 1.0e6f;
			for (const FHitResult& H : Close)
			{
				AA9House* E = Cast<AA9House>(H.GetActor()); const int32 k = E ? E->PartOf(H.GetComponent()) : -1;
				const float Off = k >= 0 ? static_cast<float>(FMath::PointDistToLine(H.ImpactPoint, (B - A).GetSafeNormal(), A)) : 1.0e6f;
				if (Off < Best) { Best = Off; Home = E; HomePart = k; }
			}
		}
		// Küçük eşya: tam bakılan ya da bakışa çok yakın olan, kapaktan ve çekmeceden önce gelir. Eller doluyken aranmaz.
		if (!InHand.IsValid())
		{
			double Best = 0.985; AA9Loose* Mine = bHit ? Cast<AA9Loose>(W.GetActor()) : nullptr;
			if (!Mine) { for (const FHitResult& H : Hits) { if (AA9Loose* L = Cast<AA9Loose>(H.GetActor())) { const FVector To = L->Mesh->Bounds.Origin - A; const double Near = FVector::DotProduct(To.GetSafeNormal(), (B - A).GetSafeNormal()); if (Near > Best && (!bHit || To.Size() < W.Distance + 25.0)) { Best = Near; Mine = L; } } } }
			if (Mine) { Look = Mine; Home = nullptr; HomePart = -1; }
		}
		if (Was && Was != Home.Get()) { Was->Focus(-1); }
		if (Home.IsValid()) { Home->Focus(HomePart); }
		if (Look.IsValid()) { return; }
	}
	// Elle tutulan yer (zincir, takoz, kelepçe) aracın üstündedir: araçtan önce sorulur, bakışa en yakın olan alınır.
	{ double Best = 0.90; for (const FHitResult& H : Hits) { if (AA9Handy* G = Cast<AA9Handy>(H.GetActor())) { const double Near = FVector::DotProduct((G->GetActorLocation() - A).GetSafeNormal(), (B - A).GetSafeNormal()); if (Near > Best) { Best = Near; Look = G; } } } if (Look.IsValid()) { return; } }
	// Fizik sorgusu bu kutuları kaçırıyor (dondurma levhası, posta kutusu, yemlik: 29 Aralık, is4: 95 cm önde, bakışın tam üstünde, yine de boş). Hesap kendi geometrimizle: bakış çizgisi kutudan geçiyor mu, geçmiyorsa ne kadar yakın. Önündeki duvarın arkası alınmaz.
	{
		const FVector Ray = (B - A).GetSafeNormal(); double Best = 1.0e9;
		for (TActorIterator<AA9Handy> It(GetWorld()); It; ++It)
		{
			if (!It->Box || It->Box->GetCollisionEnabled() == ECollisionEnabled::NoCollision) { continue; }
			const FVector To = It->GetActorLocation() - A; const double Along = FVector::DotProduct(To, Ray); if (Along < 8.0 || To.SizeSquared() > 90000.0) { continue; }
			const FTransform X = It->Box->GetComponentTransform(); const FVector E = It->Box->GetUnscaledBoxExtent(), L = X.InverseTransformPosition(A + Ray * Along);      // bakışın kutuya en yakın noktası, kutunun ekseninde
			const FVector Out(FMath::Max(FMath::Abs(L.X) - E.X, 0.0), FMath::Max(FMath::Abs(L.Y) - E.Y, 0.0), FMath::Max(FMath::Abs(L.Z) - E.Z, 0.0)); const double Miss = Out.Size(), Near = FMath::Max(Along - E.GetMax(), 0.0);
			if (Miss > 4.0 + 0.06 * Along || Near > 230.0) { continue; }
			// Arada gerçek bir duvar var mı: ince çizgi, modelin kendi üçgenleriyle. Kümesin çiti kutu olarak çarpıyordu, arasından uzanılamıyordu (cv7, 05:48).
			{ FHitResult Mid; FCollisionQueryParams Qm(SCENE_QUERY_STAT(A9Uzan), true, this); if (GetWorld()->LineTraceSingleByChannel(Mid, A, It->GetActorLocation(), ECC_Visibility, Qm) && Mid.GetActor() != *It && Mid.Distance < To.Size() - E.GetMax() - 40.0) { continue; } }
			const double Rank = Miss * 4.0 + FVector::Dist(To, Ray * Along) + Along * 0.05; if (Rank < Best) { Best = Rank; Look = *It; }
		}
		if (Look.IsValid()) { return; }
	}
	for (const FHitResult& H : Hits) { if (H.GetActor() && (H.GetActor()->IsA<AA9Paper>() || H.GetActor()->IsA<AA9Door>() || H.GetActor()->IsA<AA9Car>() || H.GetActor()->IsA<AA9TwoWheel>())) { Look = H.GetActor(); break; } }
	if (!Look.IsValid()) { TArray<FOverlapResult> O; if (GetWorld()->OverlapMultiByObjectType(O, A + (B - A) * 0.5, FQuat::Identity, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), FCollisionShape::MakeSphere(70.f), Q)) { for (const FOverlapResult& H : O) { if (H.GetActor() && (H.GetActor()->IsA<AA9Paper>() || H.GetActor()->IsA<AA9Door>() || H.GetActor()->IsA<AA9TwoWheel>() || H.GetActor()->IsA<AA9Car>())) { Look = H.GetActor(); break; } } } }
}

/** Su gerçek bir engeldir ama duvar değildir: göğse kadar yürünür, sonra yüzülür. Deniz ve lagün -1,20 m'dedir. */
void AA9Walker::Swim(float Dt)
{
	constexpr double Sea = -120.0;
	UCharacterMovementComponent* M = GetCharacterMovement();
	const double Z = GetActorLocation().Z, Feet = Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	if (M->MovementMode != MOVE_Flying)
	{
		if (Feet > Sea - 135.0) { if (Feet < Sea - 15.0) { const float Deep = FMath::SmoothStep(15.f, 125.f, static_cast<float>(Sea - Feet)); M->MaxWalkSpeed = FMath::Min(M->MaxWalkSpeed, FMath::Lerp(300.f, 85.f, Deep)); } return; }      // bilekte su koşuyu, belde su yürüyüşü keser; ara basamak yok
		if (IsCrouched()) { UnCrouch(); }
		M->SetMovementMode(MOVE_Flying); M->BrakingDecelerationFlying = 220.f;
	}
	M->MaxFlySpeed = bRun ? 170.f : 110.f;
	M->Velocity.Z = FMath::Clamp((Sea - 58.0 + 4.0 * FMath::Sin(GetWorld()->GetTimeSeconds() * 1.4) - Z) * 2.4, -160.0, 160.0);
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Yuz), false, this);
	if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), GetActorLocation() - FVector(0.0, 0.0, 135.0), ECC_Visibility, Q) && H.ImpactPoint.Z > Sea - 116.0) { M->SetMovementMode(MOVE_Falling); }      // 19 cm pay: dalgalı dipte yüzme ile yürüme arasında gidip gelmez
}

void AA9Walker::Step(float Dt)
{
	const float V = static_cast<float>(GetVelocity().Size2D()) * 0.01f;
	if (V < 0.3f) { Walked = FMath::Min(Walked, 0.4f); return; }
	const float Stride = 0.62f + 0.21f * FMath::Min(V, 4.5f);
	Walked += V * Dt; Bob += V * Dt / (2.f * Stride);
	if (Walked < Stride) { return; }
	Walked = 0.f;
	LastFoot = (LastFoot + FMath::RandRange(1, 4)) % 5;
	// Basılan yer: altındaki modelin adı söyler.
	const TCHAR* Floor = TEXT("Cim");
	FVector2f Earth = FVector2f::ZeroVector;
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Adim), true, this);
	if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), GetActorLocation() - FVector(0.0, 0.0, 130.0), ECC_Visibility, Q))
	{
		const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(H.GetComponent());
		const FString N = C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
		if (const AA9House* E = Cast<AA9House>(H.GetActor())) { Floor = E->FloorAt(H.ImpactPoint); }
		else if (N.Contains(TEXT("_Oda")) || N.Contains(TEXT("SM_EV_Ev")) || N.Contains(TEXT("Iskele")) || N.Contains(TEXT("Merdiven"))) { Floor = TEXT("Tahta"); }
		else if (N.Contains(TEXT("Avlu")) || N.Contains(TEXT("Cakil"))) { Floor = TEXT("Cakil"); }
		else if (!N.IsEmpty()) { Floor = TEXT("Asfalt"); }
		else if (UA9Ears* Ears = UA9Ears::Get(this)) { Earth = Ears->Soil(H.ImpactPoint); if (!Ears->Mapped() && H.ImpactPoint.Z < 90.0) { Earth.X = 0.6f; } if (UA9Tracks* T = UA9Tracks::Get(this)) { const FVector Go = GetVelocity(); T->Foot(H.ImpactPoint, static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(Go.Y, Go.X))), FMath::Clamp(0.30f + 0.70f * Earth.X + 0.35f * Earth.Y, 0.f, 1.f), V > 2.6f); } }      // kıyıda kum
	}
	// Zeminin ayağa verdiği (Documentation/HAREKET_KITABI.md): çakıl ve ot biraz, kuru kum çok yavaşlatır; tutunma da azalır, durmak uzar.
	const float Sand = FString(Floor) == TEXT("Cim") ? FMath::Clamp(Earth.X, 0.f, 1.f) : 0.f; const bool bGravel = FString(Floor) == TEXT("Cakil"), bGrass = FString(Floor) == TEXT("Cim");
	Tread = bGravel ? 0.95f : bGrass ? FMath::Lerp(0.94f, 0.82f, Sand) : 1.f; GetCharacterMovement()->GroundFriction = bGravel ? 7.6f : bGrass ? FMath::Lerp(8.2f, 6.2f, Sand) : 9.f; GetCharacterMovement()->BrakingDecelerationWalking = bGravel ? 2200.f : bGrass ? FMath::Lerp(2400.f, 1900.f, Sand) : 2600.f;
	const bool bFast = V > 2.6f;
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_AD_%s_%s_%d"), Floor, bFast ? TEXT("k") : TEXT("y"), 1 + LastFoot), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		const float Vol = (bFast ? 0.50f : 0.34f) * FMath::FRandRange(0.85f, 1.f) * (IsCrouched() ? 0.5f : 1.f), Pit = FMath::FRandRange(0.95f, 1.05f);
		if (UA9Ears* E = UA9Ears::Get(this))
		{
			// Toprak: ot sesi azalır, altından sıkışmış toprağın kısa çıtırtısı gelir. Paylar göze görünen aşınmayla aynıdır.
			const float Bare = FMath::Clamp(Earth.X + Earth.Y, 0.f, 1.f);
			E->Self(S, Vol * (1.f - 0.65f * Bare), Pit * (1.f - 0.18f * Bare));
			if (Bare > 0.15f) { if (USoundBase* G = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_AD_Cakil_%s_%d"), bFast ? TEXT("k") : TEXT("y"), 1 + LastFoot), nullptr, LOAD_NoWarn | LOAD_Quiet)) { E->Self(G, Vol * (0.32f * Earth.X + 0.95f * Earth.Y), Pit * FMath::Lerp(0.72f, 1.f, Earth.Y)); } }
		}
		else { UGameplayStatics::PlaySound2D(this, S, Vol, Pit); }
	}
}

FString AA9Walker::Report() const
{
	const UCharacterMovementComponent* M = GetCharacterMovement();
	return FString::Printf(TEXT("YAYA yer %.2f %.2f %.2f ayak %.2f hiz %.2f yerde %d bakilan %s"), GetActorLocation().X * 0.01, GetActorLocation().Y * 0.01, GetActorLocation().Z * 0.01, (GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight()) * 0.01, GetVelocity().Size() * 0.01, M->IsMovingOnGround() ? 1 : 0, Look.IsValid() ? *Look->GetName() : TEXT("-"));
}

// ---------------------------------------------------------------------------
// Kapı
// ---------------------------------------------------------------------------

AA9Door::AA9Door()
{
	PrimaryActorTick.bCanEverTick = true;
	Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Mentese")); RootComponent = Hinge;
	Leaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Kanat")); Leaf->SetupAttachment(Hinge);
	Leaf->SetMobility(EComponentMobility::Movable);
	Leaf->SetCollisionProfileName(TEXT("BlockAllDynamic"));
}

void AA9Door::Use(const AActor* Who)
{
	if (IsOpen()) { Want = 0.f; }
	else
	{
		const float Side = Who && bPush && FVector::DotProduct(Who->GetActorLocation() - GetActorLocation(), GetActorForwardVector()) > 0.0 ? -1.f : 1.f;
		Want = Swing * Side;
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *OpenSound, nullptr, LOAD_NoWarn | LOAD_Quiet)) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, Leaf->Bounds.Origin, 0.8f, FMath::FRandRange(0.97f, 1.03f), 0.15f); } else { UGameplayStatics::PlaySoundAtLocation(this, S, Leaf->Bounds.Origin, 0.8f); } }
	}
	bRest = false;
}

void AA9Door::Tick(float Dt)
{
	Super::Tick(Dt);
	if (bRest) { return; }
	Dt = FMath::Min(Dt, 0.05f);
	Speed += ((Want - At) * 26.f - Speed * 9.f) * Dt;
	const float Next = At + Speed * Dt;
	FHitResult Hit;
	Hinge->SetWorldRotation(Hinge->GetComponentRotation());      // yer değişmez; yalnız kanat döner
	Leaf->SetRelativeRotation(FRotator(0.0, Next, 0.0), true, &Hit);
	if (Hit.bBlockingHit && Hit.GetActor() && Hit.GetActor()->IsA<APawn>()) { Speed = 0.f; return; }      // önünde biri var: bekler
	Leaf->SetRelativeRotation(FRotator(0.0, Next, 0.0));
	At = Next;
	if (FMath::Abs(Want - At) < 0.4f && FMath::Abs(Speed) < 2.f)
	{
		At = Want; Speed = 0.f; bRest = true; Leaf->SetRelativeRotation(FRotator(0.0, At, 0.0));
		if (Want == 0.f) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *ShutSound, nullptr, LOAD_NoWarn | LOAD_Quiet)) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, Leaf->Bounds.Origin, 0.7f, FMath::FRandRange(0.97f, 1.03f), 0.5f); } else { UGameplayStatics::PlaySoundAtLocation(this, S, Leaf->Bounds.Origin, 0.7f); } } }
	}
}

// ---------------------------------------------------------------------------
// Dünya
// ---------------------------------------------------------------------------

// Ay ve Mars'ın dünya sistemleri (Dünya küresi, uzay güneşi, gemi, iniş rehberi ...) Florida'da kurulmaz. O sistemlerin koduna dokunulmaz:
// Florida haritası yüklenirken sınıfları "soyut" sayılır, yükleme bitince bayrak geri alınır. Öteki haritalarda hiçbir şey değişmez.
namespace
{
	TArray<UClass*> Hushed;
	void HushOff() { for (UClass* C : Hushed) { C->ClassFlags &= ~CLASS_Abstract; } Hushed.Reset(); }
	void HushOn(const FWorldContext&, const FString& Map)
	{
		HushOff();
		if (!Map.Contains(TEXT("L_A9_FL"))) { return; }
		TArray<UClass*> All; GetDerivedClasses(UWorldSubsystem::StaticClass(), All, true);
		for (UClass* C : All)
		{
			if (C->HasAnyClassFlags(CLASS_Abstract) || !C->GetOutermost()->GetName().Equals(TEXT("/Script/Aether9"))) { continue; }
			if (C->IsChildOf(UA9FloridaSystem::StaticClass())) { continue; }      // Florida'nın kendi sistemleri
			if (C == UA9SubtitleSubsystem::StaticClass()) { continue; }      // altyazı her haritada (sahip, 28 Aralık 18:58)
			if (C == UA9MenuSubsystem::StaticClass()) { continue; }      // duraklatma menüsü ve haritalar arası geçiş burada da gerekir (br1: menü kurulmayınca hiçbir yere gidilmiyordu)
			C->ClassFlags |= CLASS_Abstract; Hushed.Add(C);
		}
		UE_LOG(LogA9Florida, Display, TEXT("[A9] FLORIDA: %d uzay sistemi bu haritada kurulmuyor"), Hushed.Num());
	}
	struct FHush { FHush() { FCoreUObjectDelegates::PreLoadMapWithContext.AddStatic(&HushOn); FCoreUObjectDelegates::PostLoadMapWithWorld.AddLambda([](UWorld*) { HushOff(); }); } } HushNow;
}

AA9FloridaMode::AA9FloridaMode()
{
	PrimaryActorTick.bCanEverTick = true;
	DefaultPawnClass = AA9Walker::StaticClass();
}

bool AA9FloridaMode::Is(const UWorld* World) { return World && World->GetOutermost()->GetName().Contains(TEXT("L_A9_FL")); }

void AA9FloridaMode::BeginPlay()
{
	Super::BeginPlay(); WarmSounds();
	UE_LOG(LogA9Florida, Display, TEXT("[A9] FLORIDA: yeni dünya açıldı, %s"), *GetWorld()->GetOutermost()->GetName());
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) { if (V->bDisableWorldRendering) { UE_LOG(LogA9Florida, Warning, TEXT("[A9] FLORIDA: görüntü kapalıydı, açıldı")); } V->bDisableWorldRendering = false; }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->SetInputMode(FInputModeGameOnly()); PC->SetShowMouseCursor(false); }      // ana menüden gelindiğinde tuşlar menüde kalıyordu
	Sky = AA9Sky::Get(GetWorld()); if (!Sky) { Sky = GetWorld()->SpawnActor<AA9Sky>(); }      // tek gök, tek saat, tek hava
	// Sınama koşusu her zaman haritanın ilk hâliyle başlar; kaydı yalnız a9.Fl kaydet / yukle dener.
	UA9FloridaSave::bOldTown = GetWorld()->GetOutermost()->GetName().Contains(TEXT("EskiSehir"));
	bTest = FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"));
	if (!bTest && !GetWorld()->GetOutermost()->GetName().Contains(TEXT("MeseYolu"))) { Book = UA9FloridaSave::Load(); if (Book) { Phase = 1; PhaseFor = 0.f; } }
	if (!Book) { Book = NewObject<UA9FloridaSave>(this); bFirst = !bTest; }
	if (UA9Crossing* Crossing = UA9Crossing::Get(GetWorld())) { GoPin = Crossing->TakePin(); }
	if (!GoPin.IsEmpty()) { Book->Driving.Reset(); }
	if (const UA9Crossing* Road = UA9Crossing::Get(GetWorld()); Road && Road->Ride.bOn) { Book->Driving.Reset(); GoPin.Reset(); bShown = true; }      // yoldan gelen karanlıktan gelmez
}

void AA9FloridaMode::EndPlay(const EEndPlayReason::Type Why)
{
	if (!bTest && Phase == 0) { Keep(true); }
	Super::EndPlay(Why);
}

bool AA9FloridaMode::Keep(bool bWait)
{
	if (!Book || Phase != 0 || GetWorld()->GetOutermost()->GetName().Contains(TEXT("MeseYolu")) || !Book->Read(GetWorld())) { return false; }      // yolda kayıt tutulmaz: şehrin kaydının üstüne yazmasın
	Book->Store(bWait);
	return true;
}

void AA9FloridaMode::Recall()
{
	if (UA9FloridaSave* S = UA9FloridaSave::Load()) { Book = S; Phase = 1; PhaseFor = 0.f; } else { UE_LOG(LogA9Florida, Warning, TEXT("[A9] FL KAYIT yok")); }
}

void AA9FloridaMode::Stand(const FString& Pin)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	AA9Walker* W = PC ? Cast<AA9Walker>(PC->GetPawn()) : nullptr;
	if (!W) { return; }
	FVector To = W->GetActorLocation(); double Yaw = PC->GetControlRotation().Yaw;
	if (Pin == TEXT("kasaba"))
	{
		for (TActorIterator<AA9House> It(GetWorld()); It; ++It) { if (It->Place == FName(TEXT("Lokanta"))) { To = It->GetActorTransform().TransformPosition(FVector(-700.0, 1300.0, 0.0)); Yaw = (It->GetActorLocation() - To).Rotation().Yaw; } }      // otoparktan lokantaya bakarak
	}
	else { for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It) { To = It->GetActorLocation(); Yaw = It->GetActorRotation().Yaw; } }
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Varis), false, W);
	if (GetWorld()->LineTraceSingleByChannel(H, To + FVector(0.0, 0.0, 220.0), To - FVector(0.0, 0.0, 1500.0), ECC_Pawn, Q)) { To.Z = H.ImpactPoint.Z + W->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4.0; }
	GetWorld()->FindTeleportSpot(W, To, FRotator::ZeroRotator);
	W->GetCharacterMovement()->StopMovementImmediately();
	W->SetActorLocation(To, false, nullptr, ETeleportType::TeleportPhysics); PC->SetControlRotation(FRotator(0.0, Yaw, 0.0));
	KeepIn = FMath::Min(KeepIn, 3.f);
	UE_LOG(LogA9Florida, Display, TEXT("[A9] FL VARIS %s: %.1f %.1f"), *Pin, To.X * 0.01, To.Y * 0.01);
}

bool AA9FloridaMode::TickMap(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	AA9Walker* W = PC ? Cast<AA9Walker>(PC->GetPawn()) : nullptr;
	if (WakeIn >= 0.f && (WakeIn -= Dt) < 0.f && W) { W->EnableInput(PC); }      // seçim tuşu kapıyı ya da aracı da açmasın
	if (LeaveIn >= 0.f)
	{
		if ((LeaveIn -= Dt) >= 0.f) { return true; }
		const FString To = Leaving; Leaving.Reset();
		if (To == TEXT("ev") || To == TEXT("kasaba")) { Stand(To); if (PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black, false); } WakeIn = 0.2f; return true; }
		if (UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>()) { Menu->ActionPlace(To); }
		return true;
	}
	const bool bOpen = Table && Table->IsOpen();
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	// Cep defteri: ilk basış defteri çıkarır (araçta da), ikincisi yayayken haritayı açar, araçtayken defteri cebe koyar.
	if (PC && !bOpen && !(Menu && Menu->IsMenuOpen()) && !(W && W->Resting()))
	{
		// Cep pusulası: yürürken de sürerken de çıkar; defter açılınca cebe girer.
		{ const bool bNorth = PC->WasInputKeyJustPressed(EKeys::G) || PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Up), bPage = PC->WasInputKeyJustPressed(EKeys::M) || PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Down); if (bNorth || bPage) { if (AA9Compass* N = AA9Compass::Get(GetWorld(), bNorth)) { if (bNorth) { N->Toggle(); if (N->IsOpen()) { if (AA9Notebook* B = AA9Notebook::Get(GetWorld(), false)) { B->Close(); } } } else { N->Close(); } } } }
		const bool bKey = PC->WasInputKeyJustPressed(EKeys::M) || PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Down); AA9Notebook* Book_ = AA9Notebook::Get(GetWorld(), bKey);
		if (Book_ && Book_->IsOpen()) { if (bKey) { Book_->Close(); if (!W) { return false; } } else { if (PC->WasInputKeyJustPressed(EKeys::Q) || PC->WasInputKeyJustPressed(EKeys::BackSpace)) { Book_->Close(); } return false; } }
		else if (bKey && Book_ && Book_->Ready()) { Book_->Open(); return false; }
	}
	if (!PC || !W || (Menu && Menu->IsMenuOpen())) { return bOpen; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Click = [this](const TCHAR* Name, float Volume, float Pitch) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Aether9/Expedition/Audio/")) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); } };
	if (!bOpen)
	{
		const bool bDown = Hit({ EKeys::Gamepad_DPad_Down });
		if (W->Resting() || !(bDown || Hit({ EKeys::M }))) { return false; }
		if (!Table) { Table = CreateWidget<UA9MapTable>(PC, UA9MapTable::StaticClass()); if (!Table) { return false; } }
		AA9PaperMap* Paper = AA9PaperMap::Get(GetWorld(), true); const bool bReal = Paper && Paper->Take(Table); Table->Real(bReal); if (!bReal && !Table->IsInViewport()) { Table->AddToViewport(12); }
		bPad = bDown;
		// Yeni Dünya'nın kendi kâğıdı: oyuncu gerçek yerinde görünür, en yakın iğne seçilidir.
		Table->Sheet(true); Table->Me(W->GetActorLocation(), PC->GetControlRotation().Yaw); const FVector2D Here = FVector2D(640.0 + (W->GetActorLocation().X * 0.01 + 1150.0) / 3000.0 * 940.0, 70.0 + (W->GetActorLocation().Y * 0.01 + 1700.0) / 3000.0 * 940.0);
		const UA9Recovery* Job = UA9Recovery::Get(GetWorld()); const bool bJob = Job && Job->Running(); const FVector JobAt = bJob ? Job->Waits() : FVector::ZeroVector; Table->Job(bJob ? &JobAt : nullptr);
		int32 Near = 0; double Best = 1.0e9; for (int32 i = 0; i < UA9MapTable::Pins(true).Num(); ++i) { const double D = FVector2D::Distance(FVector2D(UA9MapTable::Pins(true)[i].At), Here); if (D < Best) { Best = D; Near = i; } }
		Table->Open(Near, bPad);
		W->GetCharacterMovement()->StopMovementImmediately(); W->DisableInput(PC); WakeIn = -1.f;
		Click(TEXT("SW_EX_Kayit"), 0.14f, 1.f);
		return true;
	}
	const bool bLeft = Hit({ EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left }), bRight = Hit({ EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right });
	const bool bUp = Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up }), bDown = Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down });
	if (Hit({ EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Left, EKeys::Gamepad_LeftStick_Right, EKeys::Gamepad_LeftStick_Up, EKeys::Gamepad_LeftStick_Down })) { bPad = true; }
	else if (bLeft || bRight || bUp || bDown) { bPad = false; }
	Table->SetPad(bPad);
	bool bNew = false;
	if (bLeft || bRight || bUp || bDown) { bNew = Table->Step(bLeft ? -1.f : bRight ? 1.f : 0.f, bLeft || bRight ? 0.f : bUp ? -1.f : 1.f); }
	float MX = 0.f, MY = 0.f; PC->GetInputMouseDelta(MX, MY);
	if (MX != 0.f || MY != 0.f) { bPad = false; bNew |= Table->Slide(MX * 14.f, -MY * 14.f); }
	if (bNew) { Click(TEXT("SW_MD_Tik"), 0.45f, 1.3f); }
	if (Hit({ EKeys::Q, EKeys::M, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { Table->Close(); WakeIn = 0.15f; Click(TEXT("SW_EX_Kayit"), 0.12f, 0.8f); return true; }
	if (Hit({ EKeys::E, EKeys::Enter, EKeys::SpaceBar, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left }) && UA9MapTable::Pins(true).IsValidIndex(Table->GetPin()))
	{
		const UA9MapTable::FPin& Chosen = UA9MapTable::Pins(true)[Table->GetPin()];
		if (Chosen.Kind == TEXT('Y')) { Table->Ring(); Click(TEXT("SW_EX_Kayit"), 0.16f, 1.5f); return true; }      // açık dünya: kâğıttaki yere yürünür ya da sürülür, ışınlanılmaz
		if (Chosen.Id == TEXT("agir")) { UA9Recovery* Haul = UA9Recovery::Get(GetWorld()); if (Haul && Haul->Running()) { Table->Ring(); Click(TEXT("SW_EX_Kayit"), 0.16f, 1.5f); return true; } Table->Close(); WakeIn = 0.15f; if (Haul) { Haul->Begin(); } return true; }
		Leaving = UA9MapTable::Pins(true)[Table->GetPin()].Id; LeaveIn = 0.6f; Table->Close();
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.55f, FLinearColor::Black, true, true); }
		UE_LOG(LogA9Florida, Display, TEXT("[A9] HARITA secildi: %s"), *Leaving);
	}
	return true;
}

/** Önce dünya yerine konur, sonra oyuncu; ayağının altındaki zemin yüklenmeden yürümeye başlamaz. */
void AA9FloridaMode::Settle(float Dt)
{
	PhaseFor += Dt;
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	AA9Walker* W = PC ? Cast<AA9Walker>(PC->GetPawn()) : nullptr;
	if (Phase == 1)
	{
		if (!W || PhaseFor < 0.2f) { return; }
		Book->Write(GetWorld());
		W->GetCharacterMovement()->StopMovementImmediately(); W->GetCharacterMovement()->DisableMovement();
		W->SetActorLocation(Book->At, false, nullptr, ETeleportType::TeleportPhysics); PC->SetControlRotation(FRotator(0.0, Book->Yaw, 0.0));
		Phase = 2; PhaseFor = 0.f;
		return;
	}
	if (!W) { Phase = 0; return; }
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Kayit), false, W);
	const bool bGround = GetWorld()->LineTraceSingleByChannel(H, Book->At + FVector(0.0, 0.0, 40.0), Book->At - FVector(0.0, 0.0, 400.0), ECC_Pawn, Q);
	if (!bGround && PhaseFor < 12.f) { return; }
	if (!Book->Driving.IsEmpty())
	{
		for (TActorIterator<AA9Car> It(GetWorld()); It; ++It) { if (UA9FloridaSave::Key(It->Born) == Book->Driving) { W->GetCharacterMovement()->SetMovementMode(MOVE_Walking); It->Enter(W); break; } }
		for (TActorIterator<AA9TwoWheel> It(GetWorld()); It; ++It) { if (UA9FloridaSave::Key(It->Born) == Book->Driving) { W->GetCharacterMovement()->SetMovementMode(MOVE_Walking); It->Enter(W); break; } }
	}
	else
	{
		// Harita o günden beri değişmiş olabilir: yer doluysa en yakın boşluk aranır.
		FVector To = Book->At; if (!GetWorld()->FindTeleportSpot(W, To, FRotator::ZeroRotator)) { To.Z = (bGround ? H.ImpactPoint.Z : To.Z) + 250.0; }
		W->SetActorLocation(To, false, nullptr, ETeleportType::TeleportPhysics); W->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	}
	Phase = 0; KeepIn = 45.f; if (UA9Recovery* Haul = UA9Recovery::Get(this)) { Haul->Resume(*Book); }
	UE_LOG(LogA9Florida, Display, TEXT("[A9] FL KAYIT yuklendi: sayi %lld, yer %.2f %.2f %.2f, saat %.2f, zemin %.2f sn"), Book->Count, Book->At.X * 0.01, Book->At.Y * 0.01, Book->At.Z * 0.01, Book->Hour, PhaseFor);
}

/** Yeni oyun Ağır Kurtarma ile açılır (sahip, 28 Aralık 00:59). Görev baştan sona sınanana kadar kapalı durur. */
static TAutoConsoleVariable<int32> CVarOpening(TEXT("a9.AcilisGorevi"), 0, TEXT("1: yeni oyun Agir Kurtarma goreviyle baslar"));

void AA9FloridaMode::WarmSounds()
{
	FARFilter F; F.bRecursivePaths = true; F.ClassPaths.Add(USoundWave::StaticClass()->GetClassPathName()); for (const TCHAR* P : { TEXT("/Game/Florida") }) { F.PackagePaths.Add(P); }
	IAssetRegistry& Reg = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get(); TArray<FAssetData> Any; Reg.GetAssetsByPath(TEXT("/Game/Florida/AgirKurtarma/Ses"), Any); const bool bScan = Any.Num() == 0; if (bScan) { Reg.ScanPathsSynchronous({ TEXT("/Game/Florida") }, true); }      // paketsiz oyunda liste açılışta daha bitmemiştir: boş dönüyordu ve hiçbir ses önceden yüklenmiyordu (29 Aralık)
	TArray<FAssetData> Found; Reg.GetAssets(F, Found); UE_LOG(LogA9Florida, Display, TEXT("[A9] FL sesler: %d bulundu%s"), Found.Num(), bScan ? TEXT(", liste taranarak") : TEXT(""));
	TArray<FSoftObjectPath> Paths; for (const FAssetData& A : Found) { Paths.Add(A.GetSoftObjectPath()); }
	// İlk görüldüğünde oyunu bekletenler (takılma defteri, 29 Aralık gecesi): eski üsten ödünç sesler, dondurmanın ısırık ısırık modelleri, yağmur.
	auto Also = [&Paths](const TCHAR* Folder, const FString& N) { Paths.Add(FSoftObjectPath(FString::Printf(TEXT("%s%s.%s"), Folder, *N, *N))); };
	const TCHAR* const Old = TEXT("/Game/Aether9/Expedition/Audio/");
	for (int32 i = 1; i <= 5; ++i) { Also(Old, FString::Printf(TEXT("SW_OY_Kus_%d"), i)); for (const TCHAR* G : { TEXT("Asfalt"), TEXT("Cakil"), TEXT("Cim"), TEXT("Tahta"), TEXT("Hali") }) { Also(Old, FString::Printf(TEXT("SW_AD_%s_y_%d"), G, i)); Also(Old, FString::Printf(TEXT("SW_AD_%s_k_%d"), G, i)); } }
	for (const TCHAR* N : { TEXT("SW_EX_Yagmur"), TEXT("SW_DV_Korna_0"), TEXT("SW_DV_Korna_4"), TEXT("SW_BK_Tas"), TEXT("SW_BK_Asfalt"), TEXT("SW_BK_Cakil"), TEXT("SW_BK_Cimen"), TEXT("SW_BK_Ruzgar"), TEXT("SW_DV_Lastik"), TEXT("SW_MT_Surt"), TEXT("SW_DV_Yay_1"), TEXT("SW_DV_Yay_2"), TEXT("SW_DV_Yay_3"), TEXT("SW_DV_M5_Mars"), TEXT("SW_DV_M5_Dur"), TEXT("SW_DV_Yol"), TEXT("SW_DV_Carpma") }) { Also(Old, N); }
	for (const TCHAR* K : { TEXT("Vanilya"), TEXT("Iki"), TEXT("Yumusak"), TEXT("Cubuk"), TEXT("Buz"), TEXT("Kap") }) { for (int32 i = 0; i < 5; ++i) { Also(TEXT("/Game/Florida/Ismaend/"), FString::Printf(TEXT("SM_IS_%s%d"), K, i)); } }
	Also(TEXT("/Game/Florida/Hava/"), TEXT("M_FL_Yagis")); Also(TEXT("/Game/Florida/Hava/"), TEXT("M_FL_Lamba")); Also(TEXT("/Game/Florida/Bisiklet/"), TEXT("SM_BK_Tut_Ince")); Also(TEXT("/Game/Florida/Bisiklet/"), TEXT("SM_BK_Tut_Kalin")); Also(TEXT("/Game/Aether9/EarthSide/Meshes/"), TEXT("SM_DV_Ismaend"));
	// Cep defterleri ve kâğıt harita: harita ilk açılışta oyunu 0,8 sn donduruyordu (hr1, 29 Aralık 13:02).
	{
		FARFilter B; B.bRecursivePaths = true; B.ClassPaths.Add(UStaticMesh::StaticClass()->GetClassPathName()); B.PackagePaths.Add(TEXT("/Game/Florida/Defter")); TArray<FAssetData> Books; Reg.GetAssets(B, Books); for (const FAssetData& A : Books) { Paths.Add(A.GetSoftObjectPath()); }
		const TCHAR* const Code[3] = { TEXT("EN"), TEXT("DA"), TEXT("TR") }; const TCHAR* const Lang = Code[FMath::Clamp(A9Language::Interface(), 0, 2)]; for (const TCHAR* K : { TEXT("Gazeteci"), TEXT("Earl"), TEXT("Eddie"), TEXT("Walt"), TEXT("Kanca"), TEXT("Evi"), TEXT("Pilot"), TEXT("Oyuncu") }) { Also(TEXT("/Game/Florida/Defter/"), FString::Printf(TEXT("T_DF_%s_Yazi_%s"), K, Lang)); }
	}
	if (!Paths.Num()) { return; }
	const double From = FPlatformTime::Seconds(); const int32 Num = Paths.Num();
	Warm = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths), FStreamableDelegate::CreateLambda([From, Num]() { UE_LOG(LogA9Florida, Display, TEXT("[A9] FL sesler hazir: %d, %.1f sn"), Num, FPlatformTime::Seconds() - From); }), FStreamableManager::AsyncLoadHighPriority, false, false, TEXT("A9FloridaSes"));
}

void AA9FloridaMode::WarmJob()
{
	if (WarmHaul.IsValid()) { return; }
	FARFilter F; F.bRecursivePaths = true; F.ClassPaths.Add(UStaticMesh::StaticClass()->GetClassPathName()); for (const TCHAR* P : { TEXT("/Game/Florida/AgirKurtarma"), TEXT("/Game/Florida/Motosiklet") }) { F.PackagePaths.Add(P); }
	TArray<FAssetData> Found; FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get().GetAssets(F, Found); TArray<FSoftObjectPath> Paths; for (const FAssetData& A : Found) { Paths.Add(A.GetSoftObjectPath()); }
	for (const TCHAR* N : { TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Kamyonet.SM_DV_Kamyonet"), TEXT("/Game/Aether9/EarthSide/Materials/M_HD_Surucu.M_HD_Surucu"), TEXT("/Game/Aether9/Hands/Meshes/SK_HD_Ic_Sag.SK_HD_Ic_Sag"), TEXT("/Game/Aether9/Hands/Meshes/SK_HD_Ic_Sol.SK_HD_Ic_Sol"), TEXT("/Game/Aether9/Crew/Meshes/SK_A9_64.SK_A9_64"), TEXT("/Game/Florida/Insan/SM_ED_Bez.SM_ED_Bez"), TEXT("/Game/Florida/Araclar/SM_FL_Minibus.SM_FL_Minibus"), TEXT("/Game/Florida/Motosiklet/M_FL_Eldiven.M_FL_Eldiven"), TEXT("/Game/Aether9/Presentation/Audio/IMZ_Basla.IMZ_Basla") }) { Paths.Add(FSoftObjectPath(N)); }      // Eddie yol kenarında belirirken 0,7 sn donuyordu (tam2, 29 Aralık)
	const double From = FPlatformTime::Seconds(); const int32 Num = Paths.Num();
	WarmHaul = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths), FStreamableDelegate::CreateLambda([From, Num]() { UE_LOG(LogA9Florida, Display, TEXT("[A9] FL gorev modelleri hazir: %d, %.1f sn"), Num, FPlatformTime::Seconds() - From); }), FStreamableManager::DefaultAsyncLoadPriority, false, false, TEXT("A9FloridaGorev"));
}

/** Takılma defteri (HIZ_KITABI.md): oyun sırasında eşzamanlı yüklenen her paket ve uzun kare adıyla yazılır. Yalnız okur, hiçbir şeyi değiştirmez. */
static TArray<FString> GLateLoads; static FDelegateHandle GLateHandle;
static void WatchHitches(const UWorld* W)
{
	if (!GLateHandle.IsValid()) { GLateHandle = FCoreDelegates::OnSyncLoadPackage.AddLambda([](const FString& Pkg) { if (IsInGameThread() && GLateLoads.Num() < 64) { GLateLoads.Add(Pkg); } }); }
	static double Last = 0.0; const double Now = FPlatformTime::Seconds(), Ms = (Now - Last) * 1000.0; const bool bRun = Last > 0.0 && W && W->GetTimeSeconds() > 12.f; Last = Now;
	if (bRun && (GLateLoads.Num() > 0 || (Ms > 80.0 && Ms < 20000.0))) { UE_LOG(LogA9Florida, Display, TEXT("[A9] TAKILMA kare %.0f ms, saniye %.1f, gec yuklenen %d: %s"), Ms, W->GetTimeSeconds(), GLateLoads.Num(), *FString::Join(GLateLoads, TEXT(" ")).Left(600)); }
	GLateLoads.Reset();
}

void AA9FloridaMode::Tick(float Dt)
{
	Super::Tick(Dt);
	WatchHitches(GetWorld());
	if (bFirst && Phase == 0 && GetWorld()->GetTimeSeconds() > 0.3f) { bFirst = false; if (UA9Recovery* Haul = CVarOpening.GetValueOnGameThread() > 0 ? UA9Recovery::Get(this) : nullptr) { Haul->Begin(); } }
	if (!bShown)      // harita açılırken siyahtan gelinir
	{
		if (const APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { if (Phase != 0) { PC->PlayerCameraManager->SetManualCameraFade(1.f, FLinearColor::Black, false); } else { bShown = true; PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.6f, FLinearColor::Black, false); } }
	}
	if (Phase != 0) { Settle(Dt); return; }
	if (!GoPin.IsEmpty()) { Stand(GoPin); GoPin.Reset(); }
	TickMap(Dt);
	Outside(Dt);
	// Kayıt: 45 saniyede bir ve araçtan inince; oyuncu havadaysa iki saniye sonra yeniden denenir.
	const APawn* Riding = UGameplayStatics::GetPlayerPawn(this, 0); const bool bCar = Cast<AA9Car>(Riding) || Cast<AA9TwoWheel>(Riding);
	if (bWasCar && !bCar) { KeepIn = FMath::Min(KeepIn, 1.f); }
	bWasCar = bCar; KeepIn -= Dt;
	if (!bTest && KeepIn <= 0.f) { KeepIn = Keep(false) ? 45.f : 2.f; }
	// Zeminden düşen olursa sessiz kalınmaz: kayda yazılır ve oyuncu düştüğü yerin üstüne konur.
	if (APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); P && P->GetActorLocation().Z < -5000.0)
	{
		UE_LOG(LogA9Florida, Error, TEXT("[A9] FLORIDA DUSTU: %.1f %.1f"), P->GetActorLocation().X * 0.01, P->GetActorLocation().Y * 0.01);
		P->SetActorLocation(FVector(P->GetActorLocation().X, P->GetActorLocation().Y, 3000.0), false, nullptr, ETeleportType::TeleportPhysics);
	}
}

void AA9FloridaMode::Outside(float Dt)
{
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!Cam || !P) { return; }
	auto Start = [this](TObjectPtr<UAudioComponent>& C, const TCHAR* Name, bool bPlace)
	{
		if (C) { return; }
		USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Florida/Ses/SW_YE_%s.SW_YE_%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!S) { static TSet<FString> Told; if (!Told.Contains(Name)) { Told.Add(Name); UE_LOG(LogA9Florida, Error, TEXT("[A9] EKSIK SES: SW_YE_%s"), Name); } return; }
		S->bLooping = true;
		C = NewObject<UAudioComponent>(this);
		C->bAutoDestroy = false; C->bAllowSpatialization = bPlace; C->SetUsingAbsoluteLocation(true);
		if (bPlace)
		{
			C->bOverrideAttenuation = true; FSoundAttenuationSettings& A = C->AttenuationOverrides;
			A.bAttenuate = A.bSpatialize = true; A.AttenuationShapeExtents = FVector(1500.f); A.FalloffDistance = 42000.f; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -48.f;
			A.bAttenuateWithLPF = true; A.LPFRadiusMin = 3000.f; A.LPFRadiusMax = 40000.f; A.LPFFrequencyAtMin = 16000.f; A.LPFFrequencyAtMax = 700.f;
		}
		C->bEnableLowPassFilter = true; C->SetSound(S); C->SetVolumeMultiplier(0.001f); C->RegisterComponent(); C->Play(FMath::FRandRange(0.f, 6.f));
	};
	Start(Wind, TEXT("Ruzgar"), false); Start(Bugs, TEXT("Bocek_Gun"), false); Start(NightBugs, TEXT("Bocek_Gece"), false); Start(Surf, TEXT("Dalga"), true);
	const FVector At = Cam->GetCameraLocation();
	// Kıyı: iki saniyede bir doğuya doğru ilk su aranır; dalga sesi oradan gelir.
	ShoreIn -= Dt;
	if (ShoreIn <= 0.f)
	{
		ShoreIn = 2.f; ShoreFar = 1.0e6f;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Kiyi), false, P);
		for (double X = 0.0; X <= 60000.0; X += FMath::Max(800.0, X * 0.06))
		{
			FHitResult H; const FVector T(At.X + X, At.Y, 0.0);
			if (GetWorld()->LineTraceSingleByChannel(H, T + FVector(0.0, 0.0, 6000.0), T - FVector(0.0, 0.0, 3000.0), ECC_Pawn, Q) && H.ImpactPoint.Z < -90.0 && T.X > 90000.0) { Shore = FVector(T.X, T.Y, -60.0); ShoreFar = static_cast<float>(X); break; }
		}
	}
	float Want = 1.f;
	for (TActorIterator<AA9House> It(GetWorld()); It; ++It) { Want = FMath::Min(Want, It->Openness(At)); }
	if (Cast<AA9Car>(P)) { Want = FMath::Min(Want, 0.35f); }
	float Calm = 1.f; if (const UA9Ears* E = UA9Ears::Get(this)) { Want = FMath::Min(Want, FMath::Lerp(0.22f, 1.f, FMath::SmoothStep(0.05f, 0.6f, E->Open()))); Calm = E->Calm(); }      // sundurma, garaj, istasyon çatısı dışarıyı boğar
	Open = FMath::FInterpTo(Open, Want, Dt, 5.f);
	const float Cut = 650.f * FMath::Pow(30.f, Open);
	const float Beach = FMath::Clamp(1.f - ShoreFar / 9000.f, 0.f, 1.f);
	// Saat ve hava sesi yönetir: ağustos böceği sıcak gündüzde, cırcır böceği karanlıkta; rüzgâr denizden esince artar.
	const float Dark = Sky ? Sky->Night() : 0.f, Up = Sky ? static_cast<float>(Sky->SunHeight()) : 40.f, Gust = Sky ? Sky->WindSpeed() / 4.f : 1.f;
	const float Hot = Sky ? FMath::Clamp((Sky->Celsius() - 21.f) / 8.f, 0.f, 1.f) : 1.f;
	if (Wind) { Wind->SetVolumeMultiplier(FMath::Max(0.001f, Open * (0.30f * Gust + 0.35f * Beach * Gust + 0.02f * static_cast<float>(P->GetVelocity().Size() * 0.01)))); Wind->SetLowPassFilterFrequency(Cut); }
	if (Bugs) { Bugs->SetVolumeMultiplier(FMath::Max(0.001f, Open * Calm * 0.22f * (1.f - Beach) * Hot * FMath::Clamp((Up - 4.f) / 14.f, 0.f, 1.f))); Bugs->SetLowPassFilterFrequency(Cut); }
	if (NightBugs) { NightBugs->SetVolumeMultiplier(FMath::Max(0.001f, Open * Calm * 0.12f * (1.f - Beach) * Dark * FMath::Lerp(0.25f, 1.f, Hot))); NightBugs->SetLowPassFilterFrequency(Cut); }
	// Kuşlar: gün doğarken sık, öğleyin seyrek, gece yok. Her öten gerçek bir yerde durur.
	BirdIn -= Dt;
	if (BirdIn <= 0.f && Up > -5.f && Open > 0.05f && Calm > 0.7f)
	{
		const float Dawn = FMath::Clamp(1.f - FMath::Abs(Up - 4.f) / 16.f, 0.f, 1.f);
		BirdIn = FMath::FRandRange(0.5f, 1.5f) * FMath::Lerp(11.f, 2.2f, Dawn);
		const double W = FMath::FRandRange(0.0, UE_TWO_PI), R = FMath::FRandRange(1200.0, 5200.0);
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_OY_Kus_%d"), FMath::RandRange(1, 5)), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			if (!Perch) { Perch = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& A = Perch->Attenuation; A.bAttenuate = A.bSpatialize = true; A.AttenuationShapeExtents = FVector(700.f); A.FalloffDistance = 8000.f; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -46.f; }
			UGameplayStatics::PlaySoundAtLocation(this, S, At + FVector(FMath::Cos(W) * R, FMath::Sin(W) * R, 350.0), FRotator::ZeroRotator, 0.55f * Open, FMath::FRandRange(0.94f, 1.06f), 0.f, Perch);
		}
	}
	if (Surf) { Surf->SetWorldLocation(ShoreFar < 9.0e5f ? Shore : FVector(1.0e7, 0.0, 0.0)); Surf->SetVolumeMultiplier(FMath::Max(0.001f, Open * 0.95f)); Surf->SetLowPassFilterFrequency(Cut); }
}

// ---------------------------------------------------------------------------
// Sınama: a9.Fl durum | git x y [z] yaw | bak yaw pitch | kullan | sur gaz direksiyon saniye
// ---------------------------------------------------------------------------
#if !UE_BUILD_SHIPPING
namespace
{
	/** En yakın bina, ya da adı verilen (Ev, Lokanta). */
	TArray<AA9House*> Closest(UWorld* W, const APawn* P, FName Place)
	{
		AA9House* Best = nullptr; double D = TNumericLimits<double>::Max();
		for (TActorIterator<AA9House> It(W); It; ++It)
		{
			const double E = FVector::Dist(It->GetActorLocation(), P->GetActorLocation());
			if (Place.IsNone() ? E < D : It->Place == Place) { D = E; Best = *It; }
		}
		return Best ? TArray<AA9House*>{ Best } : TArray<AA9House*>();
	}
	void Fl(const TArray<FString>& A, UWorld* W)
	{
		APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
		APawn* P = PC ? PC->GetPawn() : nullptr;
		if (!P || !A.Num()) { return; }
		auto F = [&A](int32 i, double D = 0.0) { return A.IsValidIndex(i) ? FCString::Atod(*A[i]) : D; };
		if (A[0] == TEXT("git"))
		{
			FVector To(F(1) * 100.0, F(2) * 100.0, 0.0);
			FHitResult H; FCollisionQueryParams Q(NAME_None, true, P);
			const double Top = A.IsValidIndex(4) ? F(4) * 100.0 : 6000.0;
			To.Z = W->LineTraceSingleByChannel(H, FVector(To.X, To.Y, Top), FVector(To.X, To.Y, -6000.0), ECC_Visibility, Q) ? H.ImpactPoint.Z + 95.0 : 3000.0;
			P->SetActorLocation(To, false, nullptr, ETeleportType::TeleportPhysics);
			PC->SetControlRotation(FRotator(0.0, F(3), 0.0));
		}
		else if (A[0] == TEXT("arac")) { for (TActorIterator<AA9Car> It(W); It; ++It) { UE_LOG(LogA9Florida, Display, TEXT("[A9] %s"), *It->Report()); } for (TActorIterator<AA9TwoWheel> It(W); It; ++It) { UE_LOG(LogA9Florida, Display, TEXT("[A9] %s"), *It->Report()); } }
		else if (A[0] == TEXT("kaydet") || A[0] == TEXT("yukle")) { if (AA9FloridaMode* M = W->GetAuthGameMode<AA9FloridaMode>()) { if (A[0] == TEXT("yukle")) { M->Recall(); } else { UE_LOG(LogA9Florida, Display, TEXT("[A9] FL KAYDET %d"), M->Keep(false) ? 1 : 0); } } }
		else if (A[0] == TEXT("kagit"))      // deneme: ele alınabilen en büyük kâğıdın önüne geçip bakar
		{
			AA9Paper* K = nullptr; for (TActorIterator<AA9Paper> It(W); It; ++It) { if (!It->bFixed && (!K || It->Size.Y > K->Size.Y)) { K = *It; } }
			if (K)
			{
				const FVector N = K->GetActorForwardVector(), Spot = K->GetActorLocation() + N * F(1, 110.0); FHitResult H; FCollisionQueryParams Q(NAME_None, true, P);
				P->SetActorLocation(W->LineTraceSingleByChannel(H, Spot, Spot - FVector(0, 0, 600), ECC_Visibility, Q) ? H.ImpactPoint + FVector(0, 0, 95) : Spot, false, nullptr, ETeleportType::TeleportPhysics);
				PC->SetControlRotation((K->GetActorLocation() - (P->GetActorLocation() + FVector(0, 0, 70))).Rotation());
			}
		}
		else if (A[0] == TEXT("motor"))      // deneme: motosikleti x y yön'e getirir ve oyuncuyu bindirir
		{
			AA9Walker* X = Cast<AA9Walker>(P); FHitResult H; FCollisionQueryParams Q(NAME_None, true, P); const FVector To(F(1) * 100.0, F(2) * 100.0, 0.0);
			for (TActorIterator<AA9TwoWheel> It(W); It && X; ++It) { if (It->bMotor) { if (W->LineTraceSingleByChannel(H, To + FVector(0, 0, 3000), To - FVector(0, 0, 3000), ECC_Visibility, Q)) { It->Arrive(X, FTransform(FRotator(0.0, F(3), 0.0), H.ImpactPoint), 0.0); } break; } }
		}
		else if (A[0] == TEXT("bak")) { PC->SetControlRotation(FRotator(F(2), F(1), 0.0)); }
		else if (A[0] == TEXT("kullan")) { if (AA9Walker* X = Cast<AA9Walker>(P)) { X->Use(); } else if (AA9Car* C = Cast<AA9Car>(P)) { C->Leave(); } else if (AA9TwoWheel* T = Cast<AA9TwoWheel>(P)) { T->Leave(); } }
		else if (A[0] == TEXT("ev"))      // ev | ev parça: durum ya da parçayı kullan;  evbak parça: önüne geçip bak
		{
			for (AA9House* It : Closest(W, P, A[0] == TEXT("evgit") && A.IsValidIndex(6) ? FName(*A[6]) : NAME_None))
			{
				if (const int32 k = A.IsValidIndex(1) ? It->Find(FName(*A[1])) : INDEX_NONE; k != INDEX_NONE) { It->Use(k, P); } else if (A.IsValidIndex(1)) { UE_LOG(LogA9Florida, Error, TEXT("[A9] EV PARCASI YOK %s"), *A[1]); }
				UE_LOG(LogA9Florida, Display, TEXT("[A9] %s"), *It->Report());
			}
		}
		else if (A[0] == TEXT("evgit"))      // evgit x y z yaw pitch: evin kendi ekseninde (Blender, metre)
		{
			for (AA9House* It : Closest(W, P, A[0] == TEXT("evgit") && A.IsValidIndex(6) ? FName(*A[6]) : NAME_None))
			{
				P->SetActorLocation(It->GetActorTransform().TransformPosition(FVector(F(1) * 100.0, -F(2) * 100.0, F(3) * 100.0 + 90.0)), false, nullptr, ETeleportType::TeleportPhysics);
				PC->SetControlRotation(FRotator(F(5), It->GetActorRotation().Yaw - F(4), 0.0));
			}
		}
		else if (A[0] == TEXT("tara"))      // bütün harita ve 500 m çevresi: 5 m aralıkla zemin var mı, yürünemeyecek kadar dik yer nerede
		{
			int32 Points = 0, Holes = 0, Steep = 0, Wet = 0; FString Where; FCollisionQueryParams Q(NAME_None, true, P);
			for (double Y = -2000.0; Y <= 1016.0; Y += 5.0)
			{
				for (double X = -1200.0; X <= 1816.0; X += 5.0)
				{
					FHitResult H; ++Points;
					const bool bHit = W->LineTraceSingleByChannel(H, FVector(X * 100.0, Y * 100.0, 9000.0), FVector(X * 100.0, Y * 100.0, -9000.0), ECC_Pawn, Q);
					if (!bHit || H.ImpactPoint.Z < -2000.0) { if (++Holes <= 6) { Where += FString::Printf(TEXT(" delik(%.0f,%.0f)"), X, Y); } }
					else if (H.ImpactPoint.Z < -120.0) { ++Wet; }
					else if (H.ImpactNormal.Z < 0.71) { if (++Steep <= 12) { Where += FString::Printf(TEXT(" dik(%.0f,%.0f)"), X, Y); } }
				}
			}
			UE_LOG(LogA9Florida, Display, TEXT("[A9] FL TARAMA: %d nokta, %d delik, %d dik, %d su altinda;%s"), Points, Holes, Steep, Wet, *Where);
		}
		FString Said;
		if (const AA9Walker* X = Cast<AA9Walker>(PC->GetPawn())) { Said = X->Report(); } else if (const AA9Car* C = Cast<AA9Car>(PC->GetPawn())) { Said = C->Report(); } else if (const AA9TwoWheel* T = Cast<AA9TwoWheel>(PC->GetPawn())) { Said = T->Report(); }
		UE_LOG(LogA9Florida, Display, TEXT("[A9] FL %s: %s"), *A[0], *Said);
	}
	FAutoConsoleCommandWithWorldAndArgs GFl(TEXT("a9.Fl"), TEXT("Yeni açık dünya: durum | git x y yaw | bak yaw pitch | kullan"), FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Fl));
}
#endif

void AA9Walker::Give(AA9Loose* L)
{
	if (InHand.IsValid()) { InHand->Drop(); }
	InHand = L; Press = -1.f; if (L) { L->Grab(Eye->GetComponentLocation(), GetControlRotation()); }
}

/** Görünmez duvar taraması (Documentation/HAREKET_KITABI.md): oyuncunun gövdesi çevrede adım adım yürütülür; çarptığı yerde 12 cm içinde görünen bir yüzey yoksa yazılır. a9.Duvar [yarıçap m] */
static FAutoConsoleCommandWithWorldAndArgs GWallScan(TEXT("a9.Duvar"), TEXT("Gorunmez duvar taramasi: a9.Duvar [yaricap m]"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	const APawn* Me = W ? UGameplayStatics::GetPlayerPawn(W, 0) : nullptr; if (!Me) { return; }
	const double R = A.Num() ? FMath::Clamp(FCString::Atod(*A[0]), 4.0, 150.0) * 100.0 : 4000.0, Pitch = 150.0; const FVector C = Me->GetActorLocation(); const int32 N = FMath::FloorToInt32(R / Pitch);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Duvar), false, Me), Qc(SCENE_QUERY_STAT(A9DuvarC), true, Me); const FCollisionShape Body = FCollisionShape::MakeCapsule(28.f, 66.f);      // 42 cm'ye kadar basamak sayılır, engel değildir
	TMap<FString, int32> Bad; TMap<FString, FVector> Where; int32 Walks = 0, Hits = 0;
	auto Floor = [&](double X, double Y, FVector& P)
	{
		FHitResult H; if (!W->LineTraceSingleByChannel(H, FVector(X, Y, C.Z + 60.0), FVector(X, Y, C.Z - 900.0), ECC_Visibility, Qc) || H.bStartPenetrating || H.ImpactNormal.Z < 0.68) { return false; }
		P = H.ImpactPoint + FVector(0, 0, 112.0); return true;
	};
	auto Seen = [&](const FHitResult& H)
	{
		UPrimitiveComponent* K = H.GetComponent(); const AActor* O = H.GetActor(); if (!K || !O || K->GetClass()->GetName().Contains(TEXT("Landscape")) || K->GetName().StartsWith(TEXT("Agac"))) { return true; }
		TInlineComponentArray<UPrimitiveComponent*> All(O);
		for (UPrimitiveComponent* P : All)
		{
			if (!P || !P->IsVisible() || P->bHiddenInGame || O->IsHidden() || !P->Bounds.GetBox().ExpandBy(12.0).IsInsideOrOn(H.ImpactPoint)) { continue; }
			if (P->GetCollisionEnabled() == ECollisionEnabled::NoCollision) { return true; }      // çizilen gövde ayrı, çarpışma kutusu ayrı (araçlar)
			const FVector U = FVector::CrossProduct(H.ImpactNormal, FMath::Abs(H.ImpactNormal.Z) > 0.95 ? FVector::ForwardVector : FVector::UpVector).GetSafeNormal(), V = FVector::CrossProduct(H.ImpactNormal, U);
			for (int32 k = 0; k < 9; ++k) { const FVector S = H.ImpactPoint + U * ((k % 3) - 1) * 9.0 + V * ((k / 3) - 1) * 9.0; FHitResult T; if (P->LineTraceComponent(T, S + H.ImpactNormal * 14.0, S - H.ImpactNormal * 14.0, Qc)) { return true; } }
		}
		return false;
	};
	for (int32 i = -N; i <= N; ++i)
	{
		for (int32 j = -N; j <= N; ++j)
		{
			FVector P0; if (i * i + j * j > N * N || !Floor(C.X + i * Pitch, C.Y + j * Pitch, P0) || W->OverlapBlockingTestByChannel(P0, FQuat::Identity, ECC_Pawn, Body, Q)) { continue; }
			for (int32 d = 0; d < 2; ++d)
			{
				FVector P1; if (!Floor(P0.X + (d ? 0.0 : Pitch), P0.Y + (d ? Pitch : 0.0), P1) || FMath::Abs(P1.Z - P0.Z) > 90.0) { continue; }
				++Walks; const double Up = FMath::Max(P0.Z, P1.Z); FHitResult H; if (!W->SweepSingleByChannel(H, FVector(P0.X, P0.Y, Up), FVector(P1.X, P1.Y, Up), FQuat::Identity, ECC_Pawn, Body, Q) || H.bStartPenetrating) { continue; }
				++Hits; if (Seen(H)) { continue; }
				const UStaticMeshComponent* M = Cast<UStaticMeshComponent>(H.GetComponent()); const FString Name = GetNameSafe(H.GetActor()) + TEXT(" / ") + (M && M->GetStaticMesh() ? M->GetStaticMesh()->GetName() : GetNameSafe(H.GetComponent())); Bad.FindOrAdd(Name)++; Where.FindOrAdd(Name, H.ImpactPoint);
			}
		}
	}
	UE_LOG(LogA9Florida, Display, TEXT("[A9] DUVAR taramasi %.0f %.0f, yaricap %.0f m: %d adim, %d carpisma, %d gorunmeyen engel"), C.X * 0.01, C.Y * 0.01, R * 0.01, Walks, Hits, Bad.Num());
	for (const TPair<FString, int32>& B : Bad) { const FVector& P = Where[B.Key]; UE_LOG(LogA9Florida, Warning, TEXT("[A9] DUVAR GORUNMEZ: %s, %d kez, ilk %.2f %.2f %.2f"), *B.Key, B.Value, P.X * 0.01, P.Y * 0.01, P.Z * 0.01); }
}));
