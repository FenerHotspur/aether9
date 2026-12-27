// A9Car.cpp : bkz. A9Car.h. Kütle, çekiş, vites ve tutunma eski aracın sayılarıdır; yer teması, yalpa, yokuş, çukur ve çarpışma artık fizikten gelir.

#include "Florida/A9Car.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Florida/A9Walker.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Kismet/GameplayStatics.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Car, Log, All);

namespace
{
	constexpr double Reach = 0.95, Droop = 0.14, Sag = 0.09;      // m: ışının araç zemininden yukarıda başladığı yer, tekerin sarkma payı, dururken yayın ezilmesi
	constexpr float MotorAt[7][4] = { { 700.f, 1300.f, 2200.f, 3400.f }, { 600.f, 1150.f, 2000.f, 3000.f }, { 600.f, 1000.f, 1500.f, 2100.f }, { 620.f, 1250.f, 2100.f, 3200.f }, { 650.f, 1100.f, 1650.f, 2200.f }, { 850.f, 1700.f, 2900.f, 4500.f }, { 550.f, 1050.f, 1650.f, 2300.f } };
}

AA9Car::AA9Car()
{
	PrimaryActorTick.bCanEverTick = true;
	bAsyncPhysicsTickEnabled = true;
#if WITH_EDITORONLY_DATA
	bIsSpatiallyLoaded = false;      // haritanın parçaları uzaklaşınca bellekten çıkar; sürülen araç doğduğu parçayla birlikte silinmesin
#endif
	Body = CreateDefaultSubobject<UBoxComponent>(TEXT("Govde")); RootComponent = Body;
	Body->SetMobility(EComponentMobility::Movable);
	Body->SetCollisionProfileName(TEXT("Vehicle"));
	Body->SetCollisionResponseToAllChannels(ECR_Block);
	Body->SetSimulatePhysics(true);
	Body->SetLinearDamping(0.f); Body->SetAngularDamping(0.4f);
	Body->bReturnMaterialOnMove = false; Body->CanCharacterStepUpOn = ECB_No;
	Skin = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Sac")); Skin->SetupAttachment(Body);
	Skin->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Goz")); Eye->SetupAttachment(Body);
	Eye->SetFieldOfView(78.f);
	FPostProcessSettings& PP = Eye->PostProcessSettings;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 14.2f;
	PP.bOverride_AutoExposureBias = true; PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
}

void AA9Car::OnConstruction(const FTransform& At) { Super::OnConstruction(At); Build(); }

/** Gövdenin eksenleri: +X ön, +Y sağ (Unreal), sıfır noktası ön dingilin altında, yerde. Kutunun ortası gövdenin ortasıdır. */
void AA9Car::Build()
{
	bReady = A9Base::RideData(Ride, R);
	if (!bReady) { return; }
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *R.Mesh);
	Skin->SetStaticMesh(M);
	const double Tall = M ? FMath::Max(M->GetBoundingBox().Max.Z * 0.01, 1.2) : 1.6, Low = 0.32;
	const FVector Half((R.Nose + R.Tail) * 0.5, R.Half, (Tall - Low) * 0.5), Mid((R.Nose - R.Tail) * 0.5, 0.0, (Tall + Low) * 0.5);
	Body->SetBoxExtent(Half * 100.0, false);
	Skin->SetRelativeLocation(-Mid * 100.0);
	Eye->SetRelativeLocation((FVector(R.Eye.X, -R.Eye.Y, R.Eye.Z) - Mid) * 100.0);
	Body->SetMassOverrideInKg(NAME_None, static_cast<float>(R.Mass), true);
	Body->SetCenterOfMass(FVector(((-R.Base * 0.48) - Mid.X) * 100.0, 0.0, (0.52 - Mid.Z) * 100.0));      // motor önde, ağırlık alçakta
}

void AA9Car::BeginPlay()
{
	Super::BeginPlay();
	Born = GetActorLocation();
	Build();
	if (!bReady) { UE_LOG(LogA9Car, Error, TEXT("[A9] ARAC %d tablosu yok"), Ride); return; }
	Skin->bCastHiddenShadow = true;      // içerideyken dış kabuk çizilmez ama gölgesi kalır
	if (Ride != 8) { return; }
	for (const TCHAR* N : { TEXT("SM_DV_MayKapi_L"), TEXT("SM_DV_MayKapi_R"), TEXT("SM_DV_MayKaput_L"), TEXT("SM_DV_MayKaput_R") })      // MAY'ın kapıları ve kaputu ayrı parçadır
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Car, Error, TEXT("[A9] EKSIK MODEL: %s"), N); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->bCastHiddenShadow = true; C->SetupAttachment(Skin); C->RegisterComponent();
		Leaf.Add(C);
	}
}

UAudioComponent* AA9Car::Loop(const FString& Name)
{
	USoundBase* S = LoadObject<USoundBase>(nullptr, *(TEXT("/Game/Aether9/Expedition/Audio/") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!S) { UE_LOG(LogA9Car, Warning, TEXT("[A9] EKSIK SES %s"), *Name); return nullptr; }
	UAudioComponent* C = NewObject<UAudioComponent>(this);
	C->SetSound(S); C->bAllowSpatialization = false; C->SetupAttachment(Body); C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play();
	return C;
}

void AA9Car::Play(const TCHAR* Name, float Volume, float Pitch) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Aether9/Expedition/Audio/")) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); }
}

void AA9Car::OnHorn()
{
	Play(R.Motor == 6 ? TEXT("SW_MY_Korna") : *FString::Printf(TEXT("SW_DV_Korna_%d"), FMath::Clamp(R.Motor, 0, 1)), 0.9f);
}

/** MAY'ın kapısı: kol çekilir, kapı dışa açılır, oturunca kapanır; inince de öyle (A9ExpeditionMayDoors.cpp ile aynı menteşe). */
void AA9Car::Leaves(float Dt)
{
	if (EnterIn >= 0.f && (EnterIn -= Dt) < 0.f) { EnterIn = -1.f; if (AA9Walker* W = Waiting.Get(); W && FVector::Dist2D(W->GetActorLocation(), GetActorLocation()) < 800.0) { Enter(W); } Waiting.Reset(); ShutIn = 0.25f; }
	if (ShutIn >= 0.f && (ShutIn -= Dt) < 0.f) { ShutIn = -1.f; DoorWant = 0.f; DoorSpeed = 0.f; }
	if (DoorWant > DoorNow) { DoorSpeed = FMath::Min(DoorSpeed + 9.f * Dt, FMath::Min(2.2f, 0.25f + 4.5f * (1.f - DoorNow))); DoorNow = FMath::Min(DoorNow + DoorSpeed * Dt, 1.f); }
	else if (DoorWant < DoorNow) { DoorSpeed += 9.f * Dt; DoorNow -= DoorSpeed * Dt; if (DoorNow <= 0.f) { DoorNow = 0.f; Play(TEXT("SW_MY_KapiKapa"), 0.95f); } }
	else { return; }
	if (!Leaf.Num() || !Leaf[0]) { return; }
	const FVector Hinge(-57.5, -95.0, 0.0);
	const FQuat Q(FVector::ZAxisVector, FMath::DegreesToRadians(DoorNow * 62.0));
	Leaf[0]->SetRelativeLocationAndRotation(Hinge - Q.RotateVector(Hinge), Q);
}

/** Direksiyon, vites kolu ve ibreler gerçek değerleri gösterir. Yakıt yeni haritada henüz harcanmaz: depo yarım durur. */
void AA9Car::Cabin(float Dt)
{
	if (Cab.Num() < 3) { return; }
	const double V = FMath::Abs(SeenV.load()), Rpm = SeenRpm.load(); const int32 G = SeenGear.load();
	const bool bOn = Since > 1.f;
	if (Cab[1]) { Cab[1]->SetRelativeRotation((FRotator(-R.Rake, 0.0, 0.0).Quaternion() * FRotator(0.0, 0.0, FMath::RadiansToDegrees(SeenSteer.load()) * 14.0).Quaternion()).Rotator()); }
	static const FVector2D Slot[] = { FVector2D(-7, -9), FVector2D(8, -4), FVector2D(-8, -4), FVector2D(8, 5) };
	Lever = FMath::Vector2DInterpTo(Lever, Slot[FMath::Clamp(G, 0, 3)], Dt, 9.f);
	if (Cab[2]) { Cab[2]->SetRelativeRotation(FRotator(-Lever.X, 0.0, Lever.Y)); }
	Heat = FMath::Min(Heat + (bOn ? Dt / 240.f : 0.f), 0.5f);
	for (int32 i = 0; i < 5; ++i)      // 0 hız, 1 yakıt, 2 ısı, 3 yağ, 4 akım, 5 devir, 6 hava
	{
		float To = -60.f;
		switch (R.Dial[i])
		{
		case 0: To = static_cast<float>(-135.0 + 270.0 * FMath::Min(V * 2.23694 / R.Top, 1.0)); break;
		case 1: To = bOn ? 0.f : -60.f; break;
		case 2: To = -60.f + 120.f * Heat; break;
		case 3: To = -60.f + 120.f * (Rpm > 400.0 ? 0.45f + 0.1f * static_cast<float>(Rpm / 3000.0) : 0.f); break;
		case 5: To = static_cast<float>(-135.0 + 270.0 * FMath::Clamp(Rpm / 4000.0, 0.0, 1.0)); break;
		case 6: To = -60.f + 120.f * 0.75f; break;
		default: To = -60.f + 120.f * (bOn ? 0.58f : 0.f); break;
		}
		Needle[i] = FMath::FInterpTo(Needle[i], To * R.Sweep[i], Dt, 6.f);
		if (Cab.IsValidIndex(3 + i) && Cab[3 + i]) { Cab[3 + i]->SetRelativeRotation((FRotator(-R.Dash, 0.0, 0.0).Quaternion() * FRotator(0.0, 0.0, Needle[i]).Quaternion()).Rotator()); }
	}
	const bool bBrake = (Gas < -0.05f && SeenV.load() > 0.3) || (Gas > 0.05f && SeenV.load() < -0.3);
	if (R.bAir && bBraked && !bBrake) { Play(R.Motor == 6 ? TEXT("SW_MY_Birak") : TEXT("SW_DV_Hava"), 0.62f, FMath::FRandRange(0.96f, 1.06f)); }
	bBraked = bBrake;
}

void AA9Car::Enter(AA9Walker* Who)
{
	APlayerController* PC = Who ? Cast<APlayerController>(Who->GetController()) : nullptr;
	if (!PC || !bReady || Driver) { return; }
	if (Leaf.Num() && DoorNow < 0.5f)
	{
		if (EnterIn < 0.f) { Waiting = Who; EnterIn = 0.62f; ShutIn = -1.f; DoorWant = 1.f; DoorSpeed = 0.f; Play(TEXT("SW_MY_KapiAc"), 0.8f); }
		return;
	}
	if (!Leaf.Num()) { Play(*FString::Printf(TEXT("SW_DV_KapiAc_%d"), R.Motor == 1 ? 1 : 0), 0.7f); }
	for (int32 i = 0; i < 8; ++i)
	{
		const FString N = i < 3 ? R.Cab[i] : FString(TEXT("Ibre"));
		UStaticMesh* M = N.IsEmpty() ? nullptr : LoadObject<UStaticMesh>(nullptr, *(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_") + N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Car, Error, TEXT("[A9] EKSIK MODEL: SM_DV_%s"), *N); }
		const FVector At = i < 3 ? R.CabAt[i] : R.DialAt[i - 3];
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetupAttachment(Skin);
		C->SetRelativeLocation(FVector(At.X, -At.Y, At.Z) * 100.0); if (i > 2) { C->SetRelativeScale3D(FVector(R.DialSize[i - 3])); }
		C->RegisterComponent(); Cab.Add(C);
	}
	if (Cab[0] && Cab[0]->GetStaticMesh()) { Skin->SetVisibility(false, false); for (UStaticMeshComponent* L : Leaf) { L->SetVisibility(false); } }
	Driver = Who;
	Who->SetActorHiddenInGame(true); Who->SetActorEnableCollision(false);
	LookYaw = 0.f; LookPitch = -4.f; Since = 0.f;
	PC->Possess(this);
	Who->AttachToComponent(Body, FAttachmentTransformRules::KeepWorldTransform);
	for (int32 i = 0; i < 8; ++i) { Motor.Add(Loop(FString::Printf(TEXT("SW_DV_M%d_%d_%s"), R.Motor, i / 2, i % 2 ? TEXT("Y") : TEXT("B")))); }
	Motor.Add(Loop(TEXT("SW_DV_Yol")));
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M%d_Mars"), R.Motor), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S); }
	UE_LOG(LogA9Car, Display, TEXT("[A9] ARAC %d bindi"), Ride);
}

/** İnilecek yer gerçek boşluktur: sürücü kapısı, öteki kapı, arka, ön; kapsül sığmıyorsa inilmez. */
bool AA9Car::Leave()
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !Driver || FMath::Abs(SeenV.load()) > 1.0) { return false; }
	const UCapsuleComponent* Cap = Driver->GetCapsuleComponent();
	const float Rad = Cap->GetUnscaledCapsuleRadius(), Hi = Cap->GetUnscaledCapsuleHalfHeight();
	const FVector Mid = Skin->GetComponentLocation();
	const FRotator Yaw(0.0, GetActorRotation().Yaw, 0.0);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9In), false, this); Q.AddIgnoredActor(Driver);
	for (const FVector& P : { FVector(R.Eye.X, -R.Door * (R.Half + 0.55), 0.0), FVector(R.Eye.X, R.Door * (R.Half + 0.55), 0.0), FVector(-R.Tail - 0.6, 0.0, 0.0), FVector(R.Nose + 0.6, 0.0, 0.0) })
	{
		const FVector A = Mid + Yaw.RotateVector(P * 100.0);
		FHitResult H;
		if (!GetWorld()->LineTraceSingleByChannel(H, A + FVector(0, 0, 180), A - FVector(0, 0, 250), ECC_Visibility, Q)) { continue; }
		const FVector To = H.ImpactPoint + FVector(0, 0, Hi + 3.0);
		if (GetWorld()->OverlapBlockingTestByChannel(To, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(Rad, Hi), Q)) { continue; }
		AA9Walker* W = Driver; Driver = nullptr;
		for (UStaticMeshComponent* C : Cab) { if (C) { C->DestroyComponent(); } }
		Cab.Reset(); Skin->SetVisibility(true, false); for (UStaticMeshComponent* L : Leaf) { L->SetVisibility(true); }
		if (Leaf.Num()) { DoorNow = 0.99f; DoorWant = 1.f; ShutIn = 0.52f; Play(TEXT("SW_MY_KapiAc"), 0.8f); }
		W->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
		W->SetActorLocationAndRotation(To, Yaw, false, nullptr, ETeleportType::TeleportPhysics);
		W->SetActorHiddenInGame(false); W->SetActorEnableCollision(true);
		for (UAudioComponent* C : Motor) { if (C) { C->Stop(); C->DestroyComponent(); } }
		Motor.Reset(); Since = -1.f; Gas = Turn = 0.f;
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_M%d_Dur"), R.Motor), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S); }
		PC->SetControlRotation(FRotator(0.0, Yaw.Yaw + LookYaw, 0.0));
		PC->Possess(W);
		{ FScopeLock L(&Gate); Order.Gas = Order.Turn = 0.f; Order.bHand = true; Order.bOn = false; }
		UE_LOG(LogA9Car, Display, TEXT("[A9] ARAC %d indi"), Ride);
		return true;
	}
	UE_LOG(LogA9Car, Display, TEXT("[A9] ARAC %d: inecek yer yok"), Ride);
	return false;
}

void AA9Car::SetupPlayerInputComponent(UInputComponent* Input)
{
	Super::SetupPlayerInputComponent(Input);
	UEnhancedInputComponent* E = Cast<UEnhancedInputComponent>(Input);
	if (!E) { return; }
	if (!Keys)
	{
		Keys = NewObject<UInputMappingContext>(this, TEXT("SurusTuslari"));
		auto Make = [this](const TCHAR* N, EInputActionValueType T) { UInputAction* A = NewObject<UInputAction>(this, N); A->ValueType = T; Acts.Add(A); return A; };
		auto Neg = [this](FEnhancedActionKeyMapping& Q) { Q.Modifiers.Add(NewObject<UInputModifierNegate>(this)); };
		UInputAction* D = Make(TEXT("Gaz"), EInputActionValueType::Axis1D);
		Keys->MapKey(D, EKeys::W); Keys->MapKey(D, EKeys::Up); Keys->MapKey(D, EKeys::Gamepad_RightTriggerAxis);
		Neg(Keys->MapKey(D, EKeys::S)); Neg(Keys->MapKey(D, EKeys::Down)); Neg(Keys->MapKey(D, EKeys::Gamepad_LeftTriggerAxis));
		UInputAction* T = Make(TEXT("Direksiyon"), EInputActionValueType::Axis1D);
		Keys->MapKey(T, EKeys::D); Keys->MapKey(T, EKeys::Right); Neg(Keys->MapKey(T, EKeys::A)); Neg(Keys->MapKey(T, EKeys::Left));
		{ UInputModifierDeadZone* Z = NewObject<UInputModifierDeadZone>(this); Z->LowerThreshold = 0.10f; Keys->MapKey(T, EKeys::Gamepad_LeftX).Modifiers.Add(Z); }
		UInputAction* H = Make(TEXT("ElFreni"), EInputActionValueType::Boolean); Keys->MapKey(H, EKeys::SpaceBar); Keys->MapKey(H, EKeys::Gamepad_FaceButton_Right);
		UInputAction* L = Make(TEXT("Bak"), EInputActionValueType::Axis2D); Keys->MapKey(L, EKeys::Mouse2D);
		UInputAction* St = Make(TEXT("BakCubuk"), EInputActionValueType::Axis2D); { UInputModifierDeadZone* Z = NewObject<UInputModifierDeadZone>(this); Z->LowerThreshold = 0.14f; Keys->MapKey(St, EKeys::Gamepad_Right2D).Modifiers.Add(Z); }
		UInputAction* Out = Make(TEXT("In"), EInputActionValueType::Boolean); Keys->MapKey(Out, EKeys::E); Keys->MapKey(Out, EKeys::Gamepad_FaceButton_Left);
		UInputAction* Horn = Make(TEXT("Korna"), EInputActionValueType::Boolean); Keys->MapKey(Horn, EKeys::H); Keys->MapKey(Horn, EKeys::Gamepad_LeftThumbstick);
	}
	E->BindAction(Acts[0], ETriggerEvent::Triggered, this, &AA9Car::OnDrive); E->BindAction(Acts[0], ETriggerEvent::Completed, this, &AA9Car::OnDriveEnd);
	E->BindAction(Acts[1], ETriggerEvent::Triggered, this, &AA9Car::OnTurn); E->BindAction(Acts[1], ETriggerEvent::Completed, this, &AA9Car::OnTurnEnd);
	E->BindAction(Acts[2], ETriggerEvent::Started, this, &AA9Car::OnHand); E->BindAction(Acts[2], ETriggerEvent::Completed, this, &AA9Car::OnHand);
	E->BindAction(Acts[3], ETriggerEvent::Triggered, this, &AA9Car::OnLook);
	E->BindAction(Acts[4], ETriggerEvent::Triggered, this, &AA9Car::OnStick);
	E->BindAction(Acts[5], ETriggerEvent::Started, this, &AA9Car::OnLeave);
	E->BindAction(Acts[6], ETriggerEvent::Started, this, &AA9Car::OnHorn);
}

void AA9Car::PawnClientRestart()
{
	Super::PawnClientRestart();
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (UEnhancedInputLocalPlayerSubsystem* S = PC ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()) : nullptr) { S->ClearAllMappings(); if (Keys) { S->AddMappingContext(Keys, 0); } }
}

void AA9Car::OnDrive(const FInputActionValue& V) { Gas = FMath::Clamp(V.Get<float>(), -1.f, 1.f); }
void AA9Car::OnDriveEnd(const FInputActionValue&) { Gas = 0.f; }
void AA9Car::OnTurn(const FInputActionValue& V) { Turn = FMath::Clamp(V.Get<float>(), -1.f, 1.f); }
void AA9Car::OnTurnEnd(const FInputActionValue&) { Turn = 0.f; }
void AA9Car::OnHand(const FInputActionValue& V) { FScopeLock L(&Gate); Order.bHand = V.Get<bool>(); }
void AA9Car::OnLook(const FInputActionValue& V) { const FVector2D D = V.Get<FVector2D>(); LookYaw = FMath::Clamp(LookYaw + static_cast<float>(D.X) * 1.4f, -150.f, 150.f); LookPitch = FMath::Clamp(LookPitch + static_cast<float>(D.Y) * 1.4f, -60.f, 60.f); }
void AA9Car::OnStick(const FInputActionValue& V) { Stick = V.Get<FVector2D>(); }
void AA9Car::OnLeave() { if (Since > 0.5f) { Leave(); } }

void AA9Car::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bReady) { return; }
	if (Leaf.Num()) { Leaves(Dt); }
	// Tekerlerin altındaki gerçek zemin: arazi, yol, köprü, bordür, ne varsa.
	const FTransform T = Skin->GetComponentTransform();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Teker), true, this); if (Driver) { Q.AddIgnoredActor(Driver); }
	FGround G[4];
	for (int32 i = 0; i < 4; ++i)
	{
		const FVector A = T.TransformPositionNoScale(FVector(i < 2 ? 0.0 : -R.Base, (i % 2 ? 0.84 : -0.84) * R.Half, Reach) * 100.0), D = -T.GetUnitAxis(EAxis::Z);
		FHitResult H;
		G[i].bHit = GetWorld()->LineTraceSingleByChannel(H, A, A + D * (Reach + Droop + 1.2) * 100.0, ECC_Visibility, Q);
		if (G[i].bHit) { G[i].P = H.ImpactPoint; G[i].N = H.ImpactNormal; }
	}
	if (Since >= 0.f) { Since += Dt; }
	{
		FScopeLock L(&Gate);
		for (int32 i = 0; i < 4; ++i) { Order.G[i] = G[i]; }
		Order.bOn = Driver != nullptr && Since > 1.0f;      // marş bir saniye sürer
		Order.Gas = Order.bOn ? Gas : 0.f; Order.Turn = Driver ? Turn : 0.f;
		if (!Driver) { Order.bHand = true; }
		else if (!bWasIn) { Order.bHand = false; }      // el freni, süreye değil binişe bağlı iner: kabin yüklenirken uzun süren bir kare onu çekili bırakıyordu ve MAY yürümüyordu (27 Aralık, ev2)
		bWasIn = Driver != nullptr;
	}
	if (Driver)
	{
		if (!Body->IsAnyRigidBodyAwake()) { Body->WakeAllRigidBodies(); }      // duran araç fizikte uyur; uyuyan cisme çekiş kuvveti işlemez
		if (!Stick.IsNearlyZero()) { LookYaw = FMath::Clamp(LookYaw + static_cast<float>(Stick.X) * 120.f * Dt, -150.f, 150.f); LookPitch = FMath::Clamp(LookPitch + static_cast<float>(Stick.Y) * 80.f * Dt, -60.f, 60.f); Stick = FVector2D::ZeroVector; }
		else if (FMath::Abs(SeenV.load()) > 3.0) { LookYaw = FMath::FInterpTo(LookYaw, 0.f, Dt, 1.1f); LookPitch = FMath::FInterpTo(LookPitch, -4.f, Dt, 1.1f); }      // giderken bakış yola döner
		Eye->SetRelativeRotation(FRotator(LookPitch, LookYaw, 0.f));
		Sound(Dt); Cabin(Dt);
	}
}

void AA9Car::Sound(float Dt)
{
	if (Motor.Num() < 9) { return; }
	const float Rpm = static_cast<float>(SeenRpm.load()), (&At)[4] = MotorAt[FMath::Clamp(R.Motor, 0, 6)];
	Load = FMath::FInterpTo(Load, FMath::Abs(Gas), Dt, 9.f);
	int32 K = 0; while (K < 2 && Rpm > At[K + 1]) { ++K; }
	const float Mix = FMath::Clamp((Rpm - At[K]) / (At[K + 1] - At[K]), 0.f, 1.f), In = FMath::SmoothStep(0.8f, 1.4f, Since);
	for (int32 i = 0; i < 8; ++i)
	{
		if (!Motor[i]) { continue; }
		const float S = i / 2 == K ? 1.f - Mix : (i / 2 == K + 1 ? Mix : 0.f);
		Motor[i]->SetPitchMultiplier(FMath::Clamp(Rpm / At[i / 2], 0.15f, 6.f));
		Motor[i]->SetVolumeMultiplier(FMath::Max(In * S * (i % 2 ? Load : 1.f - Load), 0.001f));
	}
	const float Roll = FMath::Clamp(static_cast<float>(FMath::Abs(SeenV.load())) / 18.f, 0.f, 1.f);
	if (Motor[8]) { Motor[8]->SetPitchMultiplier(0.75f + 0.45f * Roll); Motor[8]->SetVolumeMultiplier(FMath::Max(FMath::Pow(Roll, 1.3f), 0.001f)); }
}

/** Fizik adımı (120 Hz). Birimler burada N, kg, m; motor cm ister, sonda çevrilir. */
void AA9Car::AsyncPhysicsTickActor(float Dt, float Sim)
{
	Super::AsyncPhysicsTickActor(Dt, Sim);
	FBodyInstance* B = bReady ? Body->GetBodyInstance() : nullptr;
	const FPhysicsActorHandle Actor = B ? B->GetPhysicsActorHandle() : nullptr;
	Chaos::FRigidBodyHandle_Internal* H = Actor ? Actor->GetPhysicsThreadAPI() : nullptr;
	if (!H || !H->CanTreatAsRigid() || H->ObjectState() != Chaos::EObjectStateType::Dynamic) { return; }
	FOrder O; { FScopeLock L(&Gate); O = Order; }

	const FQuat Rot(H->R());
	const FVector X = H->X(), Com = X + Rot.RotateVector(H->CenterOfMass()), V = H->V(), W = H->W();
	const FVector Fwd = Rot.GetForwardVector(), Right = Rot.GetRightVector(), Up = Rot.GetUpVector();
	const FVector Origin = X + Rot.RotateVector(Skin->GetRelativeLocation());      // aracın sıfır noktası (ön dingilin altı)
	const double Speed = FVector::DotProduct(V, Fwd) * 0.01, Fast = FMath::Abs(Speed);

	// Direksiyon: hızlandıkça lastiğin tuttuğu kadar.
	const double Lock = FMath::Min(FMath::DegreesToRadians(R.Lock), FMath::Atan(R.Base * R.Grip * 1.15 / FMath::Max(Speed * Speed, 0.5)));
	Steer = FMath::FInterpConstantTo(Steer, O.Turn * Lock, static_cast<double>(Dt), FMath::Abs(O.Turn) > 0.05 ? 1.3 : 1.9);

	// Vites ve çekiş: eski aracın sayıları.
	const int32 Want = Speed < -0.05 || (Fast < 0.3 && O.Gas < 0.f) ? 0 : (Speed > 10.0 * R.Shift || (Gear == 3 && Speed > 8.2 * R.Shift) ? 3 : (Speed > 5.0 * R.Shift || (Gear == 2 && Speed > 3.8 * R.Shift) ? 2 : 1));
	if (Want != Gear) { Gear = Want; Cut = 0.20; }
	Cut = FMath::Max(Cut - Dt, 0.0);
	const bool bBrake = (O.Gas < 0.f && Speed > 0.3) || (O.Gas > 0.f && Speed < -0.3);
	const double Pull = !O.bOn || bBrake || Cut > 0.0 || O.bHand ? 0.0 : O.Gas * FMath::Min(R.Pull[FMath::Clamp(Gear, 0, 3)], R.Power * 0.8 / FMath::Max(Fast, 1.0));
	const double Stop = bBrake ? 6.8 * FMath::Abs(O.Gas) * R.Mass : 0.0;

	FVector Force = FVector::ZeroVector, Torque = FVector::ZeroVector;
	auto Push = [&](const FVector& F, const FVector& At) { Force += F; Torque += FVector::CrossProduct((At - Com) * 0.01, F); };
	int32 Down = 0;
	// Park: durduğu yeri tutar, yana yatık zeminde de kaymaz.
	const bool bPark = O.bHand && V.Size() < 60.0;
	if (!bPark) { bAnchor = false; } else if (!bAnchor && V.Size() < 4.0) { bAnchor = true; Anchor = Origin; }
	const FVector Slip = bAnchor ? (Origin - Anchor) * 0.01 : FVector::ZeroVector;
	const double Share = R.Mass * 0.25, Spring = Share * 9.81 / Sag, Damp = 2.0 * 0.42 * FMath::Sqrt(Spring * Share);
	for (int32 i = 0; i < 4; ++i)
	{
		if (!O.G[i].bHit) { continue; }
		const FVector A = Origin + Rot.RotateVector(FVector(i < 2 ? 0.0 : -R.Base, (i % 2 ? 0.84 : -0.84) * R.Half, Reach) * 100.0);
		const double Dn = FVector::DotProduct(-Up, O.G[i].N);
		if (Dn > -0.2) { continue; }                                    // teker yere bakmıyor (araç yatmış)
		const double Far = FVector::DotProduct(O.G[i].P - A, O.G[i].N) / Dn * 0.01, Press = Reach + Sag - Far;
		if (Press <= 0.0) { continue; }
		++Down;
		const FVector C = A - Up * Far * 100.0, Vc = (V + FVector::CrossProduct(W, C - Com)) * 0.01;
		double Fz = Spring * Press - Damp * FVector::DotProduct(Vc, Up);
		if (Press > Sag * 2.4) { Fz += Spring * 6.0 * (Press - Sag * 2.4); }      // yay dibe vurur
		Fz = FMath::Clamp(Fz, 0.0, Share * 9.81 * 7.0);
		Push(Up * Fz, A);
		// Lastik: yanal kaymayı durdurmak ister, ancak yükü kadar tutar.
		const FVector N = O.G[i].N, Nose = i < 2 ? (Fwd * FMath::Cos(Steer) + Right * FMath::Sin(Steer)) : Fwd;
		const FVector F = FVector::VectorPlaneProject(Nose, N).GetSafeNormal(), S = FVector::CrossProduct(N, F);
		const double Mu = FMath::Min(R.Grip * 0.19, 0.98), Limit = Mu * Fz;
		double Side = -FVector::DotProduct(Vc, S) * Share * 9.0, Along = i >= 2 ? Pull * 0.5 : 0.0;
		const double Roll = FVector::DotProduct(Vc, F);
		Along -= FMath::Clamp(Roll * Share * 12.0, -1.0, 1.0) * (Stop * 0.25 + (O.bHand && i >= 2 ? Share * 9.0 : 0.0) + Share * 9.81 * 0.015 + (O.Gas == 0.f ? Share * 0.35 : 0.0));
		if (bAnchor) { Side -= FVector::DotProduct(Slip, S) * Share * 40.0; }
		if (O.bHand && Fast < 0.6) { Along = -Roll * Share * 9.0 - (bAnchor ? FVector::DotProduct(Slip, F) * Share * 40.0 : 0.0); }      // park: yokuşta kaymaz
		const double All = FMath::Sqrt(Side * Side + Along * Along);
		if (All > Limit) { Side *= Limit / All; Along *= Limit / All; }
		Push(S * Side + F * Along, C + Up * 18.0);      // kuvvet biraz yukarıdan: gövde fazla yatmasın
	}
	Force -= V.GetSafeNormal() * R.Drag * FMath::Square(V.Size() * 0.01);
	H->AddForce(Force * 100.0);
	H->AddTorque(Torque * 10000.0);

	const double Rpm = !O.bOn ? 0.0 : FMath::Clamp(FMath::Max(Fast * (Gear == 0 ? 620.0 : Gear == 1 ? 600.0 : Gear == 2 ? 330.0 : 205.0) * R.Gearing, MotorAt[FMath::Clamp(R.Motor, 0, 6)][0] + 700.0 * FMath::Abs(O.Gas) * (Fast < 1.5 ? 1.0 : 0.0)), R.Low, R.High);
	SeenRpm.store(FMath::Lerp(SeenRpm.load(), Rpm, FMath::Min(Dt * 7.0, 1.0))); SeenV.store(Speed); SeenSteer.store(Steer); SeenGear.store(Gear); SeenDown.store(Down);
}

FString AA9Car::Report() const
{
	const FVector P = Skin->GetComponentLocation() * 0.01; const FRotator Q = GetActorRotation();
	return FString::Printf(TEXT("ARAC %d yer %.2f %.2f %.2f yon %.1f egim %.1f yalpa %.1f hiz %.2f vites %d devir %.0f teker %d"), Ride, P.X, P.Y, P.Z, Q.Yaw, Q.Pitch, Q.Roll, SeenV.load(), SeenGear.load(), SeenRpm.load(), SeenDown.load());
}
