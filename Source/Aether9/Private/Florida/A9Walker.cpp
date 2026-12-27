// A9Walker.cpp : bkz. A9Walker.h. Yürüyüş motorun karakter hareketidir (kapsül, basamak, eğim, zıplama); girdiler Enhanced Input ile okunur, klavye ve kumanda aynı eylemleri kullanır.

#include "Florida/A9Walker.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/OverlapResult.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Subsystems/WorldSubsystem.h"
#include "UObject/UObjectHash.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInterface.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EngineUtils.h"
#include "Florida/A9Car.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Sound/SoundBase.h"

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
	M->MaxStepHeight = 42.f; M->SetWalkableFloorAngle(47.f); M->PerchRadiusThreshold = 10.f;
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
		for (const FKey& K : { EKeys::Gamepad_Left2D }) { UInputModifierDeadZone* D = NewObject<UInputModifierDeadZone>(this); D->LowerThreshold = 0.16f; Keys->MapKey(Move, K).Modifiers.Add(D); }
		UInputAction* Mouse = Make(TEXT("Fare"), true); Keys->MapKey(Mouse, EKeys::Mouse2D);
		UInputAction* St = Make(TEXT("Cubuk"), true); { UInputModifierDeadZone* D = NewObject<UInputModifierDeadZone>(this); D->LowerThreshold = 0.14f; Keys->MapKey(St, EKeys::Gamepad_Right2D).Modifiers.Add(D); }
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
	const FRotator Yaw(0.0, GetControlRotation().Yaw, 0.0);
	AddMovementInput(Yaw.Vector(), D.Y); AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y), D.X);
	if (!bRunHeld && D.Size() < 0.5) { bRun = false; }
}
void AA9Walker::OnLook(const FInputActionValue& V)
{
	const FVector2D D = V.Get<FVector2D>();
	AddControllerYawInput(static_cast<float>(D.X) * 0.56f); AddControllerPitchInput(static_cast<float>(-D.Y) * 0.56f);      // eski dünyanın fare hızıyla aynı his
}
void AA9Walker::OnStick(const FInputActionValue& V) { Stick = V.Get<FVector2D>(); }
void AA9Walker::OnJump() { if (IsCrouched()) { UnCrouch(); } else { Jump(); } }
void AA9Walker::OnRun(const FInputActionValue&) { bRun = bRunHeld = true; if (IsCrouched()) { UnCrouch(); } }
void AA9Walker::OnRunStop(const FInputActionValue&) { bRun = bRunHeld = false; }
void AA9Walker::OnRunToggle() { bRun = !bRun; if (bRun && IsCrouched()) { UnCrouch(); } }
void AA9Walker::OnDuck() { if (IsCrouched()) { UnCrouch(); } else { Crouch(); } }
void AA9Walker::OnUse() { Use(); }

void AA9Walker::Use()
{
	if (AA9Door* D = Cast<AA9Door>(Look.Get())) { D->Use(this); }
	else if (AA9Car* C = Cast<AA9Car>(Look.Get())) { C->Enter(this); }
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
	M->MaxWalkSpeed = FMath::FInterpConstantTo(M->MaxWalkSpeed, bRun ? 540.f : 220.f, Dt, 1600.f);
	// İniş ve adım: baş çok az oynar; mide bulandırmaz.
	DipV += (-Dip * 210.f - DipV * 22.f) * Dt; Dip = FMath::Clamp(Dip + DipV * Dt, -3.f, 12.f);
	const float V = static_cast<float>(GetVelocity().Size2D());
	const float High = (IsCrouched() ? 46.f : 76.f) - Dip + 0.9f * FMath::Sin(Bob * UE_TWO_PI) * FMath::Clamp(V / 540.f, 0.f, 1.f);
	Eye->SetRelativeLocation(FVector(0.0, 0.0, FMath::FInterpTo(static_cast<float>(Eye->GetRelativeLocation().Z), High, Dt, IsCrouched() ? 10.f : 16.f)));
	Swim(Dt);
	if (M->IsMovingOnGround()) { Step(Dt); }

	// Bakılan nesne: gözün önünde 2,4 m; geniş bir top süpürülür, tam nişan gerekmez.
	Look = nullptr;
	TArray<FHitResult> Hits;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Bak), false, this);
	const FVector A = Eye->GetComponentLocation(), B = A + GetControlRotation().Vector() * 240.0;
	GetWorld()->SweepMultiByChannel(Hits, A, B, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(16.f), Q);
	for (const FHitResult& H : Hits) { if (H.GetActor() && (H.GetActor()->IsA<AA9Door>() || H.GetActor()->IsA<AA9Car>())) { Look = H.GetActor(); break; } }
	if (!Look.IsValid()) { TArray<FOverlapResult> O; if (GetWorld()->OverlapMultiByObjectType(O, A + (B - A) * 0.5, FQuat::Identity, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), FCollisionShape::MakeSphere(70.f), Q)) { for (const FOverlapResult& H : O) { if (AA9Door* D = Cast<AA9Door>(H.GetActor())) { Look = D; break; } } } }
}

/** Su gerçek bir engeldir ama duvar değildir: göğse kadar yürünür, sonra yüzülür. Deniz ve lagün -1,20 m'dedir. */
void AA9Walker::Swim(float Dt)
{
	constexpr double Sea = -120.0;
	UCharacterMovementComponent* M = GetCharacterMovement();
	const double Z = GetActorLocation().Z, Feet = Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	if (M->MovementMode != MOVE_Flying)
	{
		if (Feet > Sea - 135.0) { if (Feet < Sea - 45.0) { M->MaxWalkSpeed = FMath::Min(M->MaxWalkSpeed, 130.f); } return; }
		if (IsCrouched()) { UnCrouch(); }
		M->SetMovementMode(MOVE_Flying); M->BrakingDecelerationFlying = 220.f;
	}
	M->MaxFlySpeed = bRun ? 170.f : 110.f;
	M->Velocity.Z = FMath::Clamp((Sea - 58.0 + 4.0 * FMath::Sin(GetWorld()->GetTimeSeconds() * 1.4) - Z) * 2.4, -160.0, 160.0);
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Yuz), false, this);
	if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), GetActorLocation() - FVector(0.0, 0.0, 135.0), ECC_Visibility, Q) && H.ImpactPoint.Z > Sea - 128.0) { M->SetMovementMode(MOVE_Falling); }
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
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Adim), true, this);
	if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), GetActorLocation() - FVector(0.0, 0.0, 130.0), ECC_Visibility, Q))
	{
		const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(H.GetComponent());
		const FString N = C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
		if (N.Contains(TEXT("_Oda")) || N.Contains(TEXT("SM_EV_Ev")) || N.Contains(TEXT("Iskele")) || N.Contains(TEXT("Merdiven"))) { Floor = TEXT("Tahta"); }
		else if (N.Contains(TEXT("Avlu")) || N.Contains(TEXT("Cakil"))) { Floor = TEXT("Cakil"); }
		else if (!N.IsEmpty()) { Floor = TEXT("Asfalt"); }
	}
	const bool bFast = V > 2.6f;
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_AD_%s_%s_%d"), Floor, bFast ? TEXT("k") : TEXT("y"), 1 + LastFoot), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		UGameplayStatics::PlaySound2D(this, S, (bFast ? 0.50f : 0.34f) * FMath::FRandRange(0.85f, 1.f) * (IsCrouched() ? 0.5f : 1.f), FMath::FRandRange(0.95f, 1.05f));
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
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *OpenSound, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySoundAtLocation(this, S, Leaf->Bounds.Origin, 0.8f); }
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
		if (Want == 0.f) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *ShutSound, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySoundAtLocation(this, S, Leaf->Bounds.Origin, 0.7f); } }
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
		if (!Map.Contains(TEXT("L_A9_Florida"))) { return; }
		TArray<UClass*> All; GetDerivedClasses(UWorldSubsystem::StaticClass(), All, true);
		for (UClass* C : All)
		{
			if (C->HasAnyClassFlags(CLASS_Abstract) || !C->GetOutermost()->GetName().Equals(TEXT("/Script/Aether9"))) { continue; }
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

bool AA9FloridaMode::Is(const UWorld* World) { return World && World->GetOutermost()->GetName().Contains(TEXT("L_A9_Florida")); }

void AA9FloridaMode::BeginPlay()
{
	Super::BeginPlay();
	UE_LOG(LogA9Florida, Display, TEXT("[A9] FLORIDA: yeni dünya açıldı, %s"), *GetWorld()->GetOutermost()->GetName());
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) { if (V->bDisableWorldRendering) { UE_LOG(LogA9Florida, Warning, TEXT("[A9] FLORIDA: görüntü kapalıydı, açıldı")); } V->bDisableWorldRendering = false; }
	// Gök: eski dünyanın öğle kubbesi (M_EV_Gok), oyuncuyla gider.
	SetActorHiddenInGame(false);      // oyun kipi motorun kuralıyla gizli bir aktördür; gök onun parçası olduğu için onunla birlikte gizleniyordu
	Sky = NewObject<UStaticMeshComponent>(this, TEXT("Gok"));
	Sky->SetMobility(EComponentMobility::Movable);
	Sky->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")));
	Sky->SetCollisionEnabled(ECollisionEnabled::NoCollision); Sky->SetCastShadow(false);
	Sky->SetUsingAbsoluteLocation(true); Sky->SetUsingAbsoluteScale(true); Sky->SetTranslucentSortPriority(-20);
	Sky->RegisterComponent();
	Sky->SetWorldScale3D(FVector(56000.0));
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_EV_Gok.M_EV_Gok"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Sky->SetMaterial(0, M); }
	else { UE_LOG(LogA9Florida, Error, TEXT("[A9] EKSIK MALZEME: M_EV_Gok")); Sky->SetVisibility(false); }
	for (int32 i = 0; i < 14; ++i) { Sky->SetCustomPrimitiveDataFloat(i, i == 9 ? 1.f : 0.f); }
	Sky->SetCustomPrimitiveDataFloat(7, 1.f);
}

void AA9FloridaMode::Tick(float Dt)
{
	Super::Tick(Dt);
	// Yüzeylerin pişmiş ışığı bu sayıları okur (MPC_EarthReturn): eski dünyayla aynı gün ışığı.
	static TWeakObjectPtr<UMaterialParameterCollection> Set;
	if (!Set.IsValid()) { Set = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Aether9/EarthReturn/Data/MPC_EarthReturn.MPC_EarthReturn")); }
	if (UMaterialParameterCollectionInstance* I = Set.IsValid() ? GetWorld()->GetParameterCollectionInstance(Set.Get()) : nullptr)
	{
		I->SetScalarParameterValue(TEXT("Nit"), 17000.f); I->SetScalarParameterValue(TEXT("Safak"), 0.f); I->SetScalarParameterValue(TEXT("Yagis"), 0.f); I->SetScalarParameterValue(TEXT("Karli"), 0.f);
		I->SetScalarParameterValue(TEXT("Clock"), GetWorld()->GetTimeSeconds());
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { const FVector S = -It->GetLightComponent()->GetForwardVector(); I->SetVectorParameterValue(TEXT("SunDir"), FLinearColor(S.X, S.Y, S.Z, 1.f)); if (Sky) { Sky->SetCustomPrimitiveDataFloat(4, static_cast<float>(FMath::Atan2(S.Y, S.X))); } break; }
	}
	if (const APlayerCameraManager* C = UGameplayStatics::GetPlayerCameraManager(this, 0); C && Sky) { Sky->SetWorldLocation(C->GetCameraLocation()); }
	// Zeminden düşen olursa sessiz kalınmaz: kayda yazılır ve oyuncu düştüğü yerin üstüne konur.
	if (APawn* P = UGameplayStatics::GetPlayerPawn(this, 0); P && P->GetActorLocation().Z < -5000.0)
	{
		UE_LOG(LogA9Florida, Error, TEXT("[A9] FLORIDA DUSTU: %.1f %.1f"), P->GetActorLocation().X * 0.01, P->GetActorLocation().Y * 0.01);
		P->SetActorLocation(FVector(P->GetActorLocation().X, P->GetActorLocation().Y, 3000.0), false, nullptr, ETeleportType::TeleportPhysics);
	}
}

// ---------------------------------------------------------------------------
// Sınama: a9.Fl durum | git x y [z] yaw | bak yaw pitch | kullan | sur gaz direksiyon saniye
// ---------------------------------------------------------------------------
#if !UE_BUILD_SHIPPING
namespace
{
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
		else if (A[0] == TEXT("bak")) { PC->SetControlRotation(FRotator(F(2), F(1), 0.0)); }
		else if (A[0] == TEXT("kullan")) { if (AA9Walker* X = Cast<AA9Walker>(P)) { X->Use(); } else if (AA9Car* C = Cast<AA9Car>(P)) { C->Leave(); } }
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
		if (const AA9Walker* X = Cast<AA9Walker>(PC->GetPawn())) { Said = X->Report(); } else if (const AA9Car* C = Cast<AA9Car>(PC->GetPawn())) { Said = C->Report(); }
		UE_LOG(LogA9Florida, Display, TEXT("[A9] FL %s: %s"), *A[0], *Said);
	}
	FAutoConsoleCommandWithWorldAndArgs GFl(TEXT("a9.Fl"), TEXT("Yeni açık dünya: durum | git x y yaw | bak yaw pitch | kullan"), FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Fl));
}
#endif
