// A9Car.cpp : bkz. A9Car.h. Kütle, çekiş, vites ve tutunma eski aracın sayılarıdır; yer teması, yalpa, yokuş, çukur ve çarpışma artık fizikten gelir.

#include "Haptics/A9Haptics.h"
#include "Florida/A9Car.h"
#include "Florida/A9Birds.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Walker.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Kismet/GameplayStatics.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"
#include "Sound/SoundBase.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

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
	UStaticMesh* M = Ride == 0 ? LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Florida/Araclar/SM_FL_Minibus"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;      // minibüsün doğru kaplanmış hâli
	if (!M) { M = LoadObject<UStaticMesh>(nullptr, *R.Mesh); }
	Skin->SetStaticMesh(M);
	const double Tall = M ? FMath::Max(M->GetBoundingBox().Max.Z * 0.01, 1.2) : 1.6, Low = 0.32;
	const FVector Half((R.Nose + R.Tail) * 0.5, R.Half, (Tall - Low) * 0.5), Mid((R.Nose - R.Tail) * 0.5, 0.0, (Tall + Low) * 0.5);
	Body->SetBoxExtent(Half * 100.0, false);
	Skin->SetRelativeLocation(-Mid * 100.0);
	Eye->SetRelativeLocation((FVector(R.Eye.X, -R.Eye.Y, R.Eye.Z) - Mid) * 100.0);
	Body->SetMassOverrideInKg(NAME_None, static_cast<float>(R.Mass), true);
	Body->SetCenterOfMass(FVector(((-R.Base * 0.48) - Mid.X) * 100.0, 0.0, (0.52 - Mid.Z) * 100.0));      // motor önde, ağırlık alçakta
}

FVector AA9Car::FootAt(int32 i) const { return FVector(i < 2 ? 0.0 : -R.Base, (i % 2 ? 0.84 : -0.84) * R.Half, Reach); }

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
	// Motorlar gerçek kayıttan (sahip, 28 Aralık 02:46: hesaplanan motorlar geğirme ve 8 bit gibiydi). MAY (motor 6) da: "MAY sesi de 8 bit" (02:50); eski dosyaları durur.
	USoundBase* S = Name.StartsWith(TEXT("SW_DV_M")) || Name.StartsWith(TEXT("SW_FL_")) ? LoadObject<USoundBase>(nullptr, *(TEXT("/Game/Florida/Araclar/Ses/") + Name.Replace(TEXT("SW_DV_"), TEXT("SW_FL_"))), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
	if (!S) { S = LoadObject<USoundBase>(nullptr, *(TEXT("/Game/Aether9/Expedition/Audio/") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	if (!S) { UE_LOG(LogA9Car, Warning, TEXT("[A9] EKSIK SES %s"), *Name); return nullptr; }
	UAudioComponent* C = NewObject<UAudioComponent>(this);
	C->SetSound(S); C->bAllowSpatialization = false; C->SetupAttachment(Body); C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play();
	return C;
}

void AA9Car::Play(const TCHAR* Name, float Volume, float Pitch) const
{
	if (R.Motor != 6 && FCString::Strstr(Name, TEXT("_Kapi")))      // kapı: gerçek kayıt, üç çekimden biri
	{
		const int32 Take = FMath::RandRange(1, 3); const FString N = FString(FCString::Strstr(Name, TEXT("KapiKapa")) ? TEXT("SW_MP_KapiKapa") : TEXT("SW_MP_KapiAc")) + (Take > 1 ? FString::Printf(TEXT("_%d"), Take) : FString());
		if (USoundBase* X = LoadObject<USoundBase>(nullptr, *(TEXT("/Game/Florida/Kamyonet/Ses/") + N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { const float P = Pitch * FMath::FRandRange(1.02f, 1.10f); UGameplayStatics::PlaySound2D(this, X, Volume, P); if (UA9Ears* E = UA9Ears::Get(this)) { E->Echo(X, GetActorLocation(), Volume, P, 0.55f); } return; }
	}
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Aether9/Expedition/Audio/")) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); if (UA9Ears* E = UA9Ears::Get(this)) { E->Echo(S, GetActorLocation(), Volume, Pitch, FCString::Strstr(Name, TEXT("Korna")) ? 1.f : FCString::Strstr(Name, TEXT("Kapa")) ? 0.55f : 0.f); } }
}

void AA9Car::Honk() { OnHorn(); AA9Birds::Scare(this, GetActorLocation(), 9000.f); }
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
	if (!Leaf.Num() && !OwnCabin() && !bRolling) { Play(*FString::Printf(TEXT("SW_DV_KapiAc_%d"), R.Motor == 1 ? 1 : 0), 0.7f); }
	for (int32 i = 0; i < 8 && !OwnCabin(); ++i)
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
	if (!OwnCabin() && Cab[0] && Cab[0]->GetStaticMesh()) { Skin->SetVisibility(false, false); for (UStaticMeshComponent* L : Leaf) { L->SetVisibility(false); } }
	Driver = Who;
	Who->SetActorHiddenInGame(true); Who->SetActorEnableCollision(false);
	LookYaw = 0.f; LookPitch = -4.f; Since = 0.f;
	PC->Possess(this);
	Who->AttachToComponent(Body, FAttachmentTransformRules::KeepWorldTransform);
	for (int32 i = 0; i < 8; ++i) { Motor.Add(Loop(FString::Printf(TEXT("SW_DV_M%d_%d_%s"), R.Motor, i / 2, i % 2 ? TEXT("Y") : TEXT("B")))); }
	Motor.Add(Loop(TEXT("SW_DV_Yol")));
	if (USoundBase* S = OwnCabin() || bRolling ? nullptr : LoadObject<USoundBase>(nullptr, R.Motor != 6 ? TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_Mars") : TEXT("/Game/Florida/Araclar/Ses/SW_FL_M6_Mars"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S); }
	UE_LOG(LogA9Car, Display, TEXT("[A9] ARAC %d bindi"), Ride);
}

void AA9Car::Arrive(AA9Walker* Who, const FVector& Ground, const FRotator& Face, double Pace)
{
	if (!bReady || Driver) { return; }
	SetActorLocationAndRotation(Ground - Face.RotateVector(Skin->GetRelativeLocation()) + FVector(0, 0, 3), Face, false, nullptr, ETeleportType::ResetPhysics);
	bRolling = true; const float Was = DoorNow; DoorNow = 1.f; AA9Car::Enter(Who); DoorNow = Was; DoorWant = 0.f; ShutIn = EnterIn = -1.f; bRolling = false;
	if (!Driver) { return; }
	Since = 2.f; Body->WakeAllRigidBodies(); Body->SetPhysicsLinearVelocity(Face.Vector() * Pace * 100.0); Rolling();
	if (Box.bBox)      // yolda giderken gelir: hıza uyan vites takılıdır. Birincide kalıyor, otomatik onu ikinciye hiç almıyordu (28 Aralık, my1: 23 km/sa, 4700 devir)
	{
		int32 Fit = Box.Start; for (int32 i = Box.Start; i <= Box.Top; ++i) { if (FMath::Abs(Pace) / Box.Tyre * Box.Ratio[i] * Box.Final * 9.5493 > Box.DownAt + 0.5 * Box.DownGas) { Fit = i; } }
		PutGear.store(Fit);
	}
}

void AA9Car::TrueMass(double Kg, const FVector& Com)
{
	Body->SetMassOverrideInKg(NAME_None, static_cast<float>(Kg), true); Body->SetCenterOfMass(FVector::ZeroVector);
	const double More = Body->GetMass() - Kg; if (FMath::Abs(More) > 1.0) { Body->SetMassOverrideInKg(NAME_None, static_cast<float>(FMath::Max(Kg - More, 1.0)), true); }
	const FTransform T = Body->GetComponentTransform(); const FVector Is = T.InverseTransformPosition(Body->GetCenterOfMass()), To = Skin->GetRelativeLocation() + Com;
	Body->SetCenterOfMass(To - Is);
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
		Motor.Reset(); if (Gravel) { Gravel->Stop(); Gravel->DestroyComponent(); Gravel = nullptr; } Since = -1.f; Gas = Turn = 0.f;
		if (USoundBase* S = OwnCabin() ? nullptr : LoadObject<USoundBase>(nullptr, R.Motor != 6 ? TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_Dur") : TEXT("/Game/Florida/Araclar/Ses/SW_FL_M6_Dur"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S); }
		if (UA9Ears* E = UA9Ears::Get(this)) { E->Shell = 1.f; }
		PC->SetControlRotation(FRotator(0.0, Yaw.Yaw + LookYaw, 0.0));
		PC->Possess(W); W->Settle();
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
		{ UInputModifierDeadZone* Z = NewObject<UInputModifierDeadZone>(this); Z->LowerThreshold = 0.02f; Keys->MapKey(T, EKeys::Gamepad_LeftX).Modifiers.Add(Z); }
		UInputAction* H = Make(TEXT("ElFreni"), EInputActionValueType::Boolean); Keys->MapKey(H, EKeys::SpaceBar); Keys->MapKey(H, EKeys::Gamepad_FaceButton_Right);
		UInputAction* L = Make(TEXT("Bak"), EInputActionValueType::Axis2D); if (!FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { Keys->MapKey(L, EKeys::Mouse2D); }
		UInputAction* St = Make(TEXT("BakCubuk"), EInputActionValueType::Axis2D); { UInputModifierDeadZone* Z = NewObject<UInputModifierDeadZone>(this); Z->LowerThreshold = 0.14f; Keys->MapKey(St, EKeys::Gamepad_Right2D).Modifiers.Add(Z); }
		UInputAction* Out = Make(TEXT("In"), EInputActionValueType::Boolean); Keys->MapKey(Out, EKeys::E); Keys->MapKey(Out, EKeys::Gamepad_FaceButton_Left);
		UInputAction* Horn = Make(TEXT("Korna"), EInputActionValueType::Boolean); Keys->MapKey(Horn, EKeys::H); Keys->MapKey(Horn, EKeys::Gamepad_LeftThumbstick);
		UInputAction* Up = Make(TEXT("VitesArtir"), EInputActionValueType::Boolean); Keys->MapKey(Up, EKeys::R); Keys->MapKey(Up, EKeys::Gamepad_RightShoulder);
		UInputAction* Dn = Make(TEXT("VitesDusur"), EInputActionValueType::Boolean); Keys->MapKey(Dn, EKeys::F); Keys->MapKey(Dn, EKeys::Gamepad_LeftShoulder);
		UInputAction* Cl = Make(TEXT("Debriyaj"), EInputActionValueType::Boolean); Keys->MapKey(Cl, EKeys::LeftShift); Keys->MapKey(Cl, EKeys::Gamepad_FaceButton_Bottom);
	}
	E->BindAction(Acts[0], ETriggerEvent::Triggered, this, &AA9Car::OnDrive); E->BindAction(Acts[0], ETriggerEvent::Completed, this, &AA9Car::OnDriveEnd);
	E->BindAction(Acts[1], ETriggerEvent::Triggered, this, &AA9Car::OnTurn); E->BindAction(Acts[1], ETriggerEvent::Completed, this, &AA9Car::OnTurnEnd);
	E->BindAction(Acts[2], ETriggerEvent::Started, this, &AA9Car::OnHand); E->BindAction(Acts[2], ETriggerEvent::Completed, this, &AA9Car::OnHand);
	E->BindAction(Acts[3], ETriggerEvent::Triggered, this, &AA9Car::OnLook);
	E->BindAction(Acts[4], ETriggerEvent::Triggered, this, &AA9Car::OnStick);
	E->BindAction(Acts[5], ETriggerEvent::Started, this, &AA9Car::OnLeave);
	E->BindAction(Acts[6], ETriggerEvent::Started, this, &AA9Car::Honk);
	E->BindAction(Acts[7], ETriggerEvent::Started, this, &AA9Car::OnGearUp); E->BindAction(Acts[8], ETriggerEvent::Started, this, &AA9Car::OnGearDown);
	E->BindAction(Acts[9], ETriggerEvent::Started, this, &AA9Car::OnClutch); E->BindAction(Acts[9], ETriggerEvent::Completed, this, &AA9Car::OnClutch);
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
void AA9Car::OnLeave() { if (Since > 0.5f && !Grab()) { Leave(); } }

/** Yolun sesi: toprakta çakıl ezilir ve çamurluğa taş sıçrar; çukurda kabin zangırdar. Rastgele çalmaz, sarsıntının değişiminden doğar (Flight Simulator dersi). */
void AA9Car::Road(float Dt, float Soil)
{
	const float V = static_cast<float>(FMath::Abs(SeenV.load())); Dirt = FMath::FInterpTo(Dirt, Soil, Dt, 7.f);
	if (!Gravel) { Gravel = Loop(TEXT("SW_FL_Toprak")); }
	if (Gravel) { const float K = FMath::Clamp(V / 14.f, 0.f, 1.f); Gravel->SetVolumeMultiplier(FMath::Max(Dirt * FMath::Pow(K, 0.8f) * 0.85f, 0.001f)); Gravel->SetPitchMultiplier(0.55f + 0.65f * K); Gravel->SetLowPassFilterEnabled(true); Gravel->SetLowPassFilterFrequency(FMath::Lerp(1500.f, 9000.f, OpenCab())); }
	auto One = [this](const FString& Path, const FVector& Local, float Vol, float Pit) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, Skin->GetComponentTransform().TransformPosition(Local), Vol, Pit); } } };
	StoneIn -= Dt;
	if (Dirt > 0.4f && V > 5.f && StoneIn <= 0.f) { StoneIn = FMath::FRandRange(0.3f, 1.4f) * 14.f / V; const int32 w = FMath::RandHelper(4); One(FString::Printf(TEXT("/Game/Florida/Araclar/Ses/SW_FL_TasVur_%d"), FMath::RandRange(1, 5)), (FootAt(w) * FVector(1, 1, 0) + FVector(-0.3, 0, 0.5)) * 100.0, FMath::FRandRange(0.10f, 0.35f) * FMath::Min(V / 12.f, 1.f), FMath::FRandRange(0.8f, 1.25f)); }
	if (OwnRattle()) { return; }
	const FVector Now = Body->GetPhysicsLinearVelocityAtPoint(Eye->GetComponentLocation()) * 0.01, A = (Now - WasGo) / FMath::Max(Dt, 0.004f); const float Jolt = static_cast<float>((A - WasPush).Size()); WasGo = Now; WasPush = FMath::Lerp(WasPush, A, 0.35);
	Shiver = FMath::Max(Shiver - Dt * 14.f, Jolt); RattleIn -= Dt;
	// Asfaltın ince titremesi tıkırtı çıkarmaz; ancak gerçek bir çukur çıkarır.
	const float Need = FMath::Lerp(11.f, 4.5f, FMath::Clamp(Dirt * 2.f, 0.f, 1.f));
	if (Shiver > Need && RattleIn <= 0.f && Since > 1.5f && !bRollOff) { ++Rattles; RattleIn = FMath::FRandRange(0.28f, 0.7f); const int32 k = FMath::RandRange(1, 3); One(FString(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_CK_Zangir")) + (k > 1 ? FString::Printf(TEXT("_%d"), k) : FString()), Skin->GetComponentTransform().InverseTransformPosition(Eye->GetComponentLocation()) + FVector(45, FMath::FRandRange(-60.f, 60.f), -35), FMath::Clamp((Shiver - Need) * 0.02f, 0.02f, 0.20f), FMath::FRandRange(1.12f, 1.3f)); Shiver = 0.f; }
}

/** Yanından geçilen ev ya da duvar: 0 açık yol, 1 bitişik duvar. */
float AA9Car::Walls(float Dt)
{
	float Want = 0.f; const FVector A = Eye->GetComponentLocation(), Y = Body->GetRightVector();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Yan), true, this); if (Driver) { Q.AddIgnoredActor(Driver); } if (Mate) { Q.AddIgnoredActor(Mate); }
	for (double S : { -1.0, 1.0 }) { FHitResult H; if (GetWorld()->LineTraceSingleByChannel(H, A, A + Y * S * 1100.0, ECC_Visibility, Q)) { Want = FMath::Max(Want, FMath::Square(1.f - FMath::Clamp((H.Distance - 120.f) / 980.f, 0.f, 1.f))); } }
	return NearWall = FMath::FInterpTo(NearWall, Want, Dt, 9.f);
}

void AA9Car::Under(const FGround* G)
{
	if (!Dim)
	{
		UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Florida/Araclar/M_FL_AracAlti"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		UStaticMesh* Flat = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane"));
		Dim = NewObject<UStaticMeshComponent>(this);
		Dim->SetMobility(EComponentMobility::Movable); Dim->SetUsingAbsoluteLocation(true); Dim->SetUsingAbsoluteRotation(true); Dim->SetUsingAbsoluteScale(true);
		Dim->SetStaticMesh(M ? Flat : nullptr); Dim->SetCollisionEnabled(ECollisionEnabled::NoCollision); Dim->SetCastShadow(false); Dim->SetupAttachment(Skin); Dim->RegisterComponent();
		if (M)
		{
			UMaterialInstanceDynamic* I = Dim->CreateDynamicMaterialInstance(0, M);
			const double Mid = (R.Nose - R.Tail) * 0.5, F = FootAt(0).X - Mid, B = FootAt(2).X - Mid, Side = FMath::Abs(FootAt(1).Y);
			I->SetVectorParameterValue(TEXT("Govde"), FLinearColor(static_cast<float>((R.Nose + R.Tail) * 0.5), static_cast<float>(R.Half), 0.f, 0.f));
			I->SetVectorParameterValue(TEXT("Teker"), FLinearColor(static_cast<float>(F), static_cast<float>(B), static_cast<float>(Side), 0.f));
		}
		else { UE_LOG(LogA9Car, Warning, TEXT("[A9] EKSIK MALZEME M_FL_AracAlti")); }
	}
	const bool bAll = G[0].bHit && G[1].bHit && G[2].bHit && G[3].bHit; if (Dim->IsVisible() != bAll) { Dim->SetVisibility(bAll); }
	if (!bAll) { return; }
	const FVector Front = (G[0].P + G[1].P) * 0.5, Back = (G[2].P + G[3].P) * 0.5, X = (Front - Back).GetSafeNormal(), Y = ((G[1].P - G[0].P) + (G[3].P - G[2].P)).GetSafeNormal();
	const FMatrix Axes = FRotationMatrix::MakeFromXY(X, Y); const FVector N = Axes.GetUnitAxis(EAxis::Z);
	const double Mid = ((R.Nose - R.Tail) * 0.5 - FootAt(0).X) * 100.0;
	Dim->SetWorldLocationAndRotation(Front + X * Mid + N * 1.6, Axes.ToQuat());
	Dim->SetWorldScale3D(FVector(R.Nose + R.Tail + 1.6, R.Half * 2.0 + 1.6, 1.0));      // çevresinde 80 cm yumuşak kenar
}

void AA9Car::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bReady) { return; }
	if (Leaf.Num()) { Leaves(Dt); }
	// Tekerlerin altındaki gerçek zemin: arazi, yol, köprü, bordür, ne varsa.
	const FTransform T = Skin->GetComponentTransform();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Teker), true, this); if (Driver) { Q.AddIgnoredActor(Driver); } if (Mate) { Q.AddIgnoredActor(Mate); }
	FGround G[4]; float Soil = 0.f;
	for (int32 i = 0; i < 4; ++i)
	{
		const FVector A = T.TransformPositionNoScale(FootAt(i) * 100.0), D = -T.GetUnitAxis(EAxis::Z);
		FHitResult H;
		G[i].bHit = GetWorld()->LineTraceSingleByChannel(H, A, A + D * (Reach + Droop + 1.2) * 100.0, ECC_Visibility, Q);
		if (G[i].bHit) { G[i].P = H.ImpactPoint; G[i].N = H.ImpactNormal; if (Driver && !Cast<UStaticMeshComponent>(H.GetComponent())) { UA9Ears* E = UA9Ears::Get(this); const FVector2f S = E ? E->Soil(H.ImpactPoint) : FVector2f::ZeroVector; Soil += 0.25f * FMath::Clamp(0.22f + S.X + S.Y, 0.f, 1.f); } }
	}
	// Açık dünya: oyuncu aracı bırakıp uzaklaşınca altındaki arazi bellekten çıkar. Duran araç düşmez; zemin geri gelene kadar bırakıldığı yerde bekler.
	{
		int32 On = 0; for (const FGround& One : G) { On += One.bHit ? 1 : 0; }
		if (bAnchored) { if (Driver || On >= 3) { bAnchored = false; Body->SetSimulatePhysics(true); UE_LOG(LogTemp, Display, TEXT("[A9] ARAC %s zemini geri geldi, yer %.1f %.1f %.2f"), *GetName(), GetActorLocation().X * 0.01, GetActorLocation().Y * 0.01, GetActorLocation().Z * 0.01); } }
		else if (Driver) { bStood = false; }
		else if (Body->IsSimulatingPhysics())
		{
			if (On == 0 && bStood) { bAnchored = true; Body->SetSimulatePhysics(false); UE_LOG(LogTemp, Display, TEXT("[A9] ARAC %s zemini bellekten cikti, yerinde bekliyor: %.1f %.1f %.2f"), *GetName(), GetActorLocation().X * 0.01, GetActorLocation().Y * 0.01, GetActorLocation().Z * 0.01); }
			else if (On >= 3) { bStood = Body->GetPhysicsLinearVelocity().SizeSquared() < 2500.0; }
		}
	}
	Under(G);
	if (Since >= 0.f) { Since += Dt; }
	{
		FScopeLock L(&Gate);
		for (int32 i = 0; i < 4; ++i) { Order.G[i] = G[i]; }
		Order.bOn = Driver != nullptr && Since > 1.0f;      // marş bir saniye sürer
		Order.Gas = Order.bOn ? Gas : 0.f; Order.Turn = Driver ? FMath::Clamp(Turn + Nudge, -1.f, 1.f) : bLoose ? Led : 0.f;
		if (!Driver) { Order.bHand = !bLoose; }
		else if (!bWasIn) { Order.bHand = false; }      // el freni, süreye değil binişe bağlı iner: kabin yüklenirken uzun süren bir kare onu çekili bırakıyordu ve MAY yürümüyordu (27 Aralık, ev2)
		bWasIn = Driver != nullptr;
	}
	if (Driver)
	{
		if (!Body->IsAnyRigidBodyAwake()) { Body->WakeAllRigidBodies(); }      // duran araç fizikte uyur; uyuyan cisme çekiş kuvveti işlemez
		if (!Stick.IsNearlyZero()) { LookYaw = FMath::Clamp(LookYaw + static_cast<float>(Stick.X) * 120.f * Dt, -150.f, 150.f); LookPitch = FMath::Clamp(LookPitch + static_cast<float>(Stick.Y) * 80.f * Dt, -60.f, 60.f); Stick = FVector2D::ZeroVector; }
		else if (FMath::Abs(SeenV.load()) > 3.0) { LookYaw = FMath::FInterpTo(LookYaw, 0.f, Dt, 1.1f); LookPitch = FMath::FInterpTo(LookPitch, -4.f, Dt, 1.1f); }      // giderken bakış yola döner
		Eye->SetRelativeRotation(FRotator(LookPitch, LookYaw, 0.f));
		Sound(Dt); Road(Dt, Soil); Cabin(Dt); Feel(Dt, Soil);
		if (UA9Ears* E = UA9Ears::Get(this)) { E->Shell = OpenCab(); }
	}
}

void AA9Car::Feel(float Dt, float Soil)
{
	UA9Haptics* H = UA9Haptics::Get(this); if (!H || Dt < 1e-4f) { return; }
	A9Haptic::FTelemetry T; const float V = static_cast<float>(SeenV.load()), Fast = FMath::Abs(V);
	const FVector Now = Body->GetPhysicsLinearVelocityAtPoint(Eye->GetComponentLocation()) * 0.01; const float Skid = SeenSkid.exchange(0.f), Spin_ = SeenSpin.exchange(0.f);
	if (!bFelt || Since < 0.2f) { bFelt = true; FeltV = Now; FeltShake = 0.f; for (int32 i = 0; i < 4; ++i) { FeltPress[i] = SeenPress[i].load(); } }
	const FVector Step = Now - FeltV; FeltV = Now; const float Bob = static_cast<float>(FVector::DotProduct(Step, Skin->GetUpVector())) / Dt;
	FeltShake = FMath::FInterpTo(FeltShake, FMath::Min(Bob * Bob, 900.f), Dt, 7.f); T.Rough = FMath::Max(FMath::Sqrt(FeltShake) - 0.25f, 0.f) * FMath::Clamp(Fast / 2.f, 0.f, 1.f);
	T.Texture = (0.32f + 0.95f * FMath::Clamp(Soil, 0.f, 1.f)) * FMath::Min(Fast / 12.f, 1.4f);
	for (int32 i = 0; i < 4; ++i) { const float P = SeenPress[i].load(); T.Jolt = FMath::Max(T.Jolt, (P - FeltPress[i]) / Dt); FeltPress[i] = P; }
	const float Lost = static_cast<float>(Step.Size()); if (Since > 1.5f && Lost < 40.f) { T.Impact = FMath::Max(Lost - 0.25f - 14.f * Dt, 0.f); }
	const bool bStop = (Gas < 0.f && V > 0.3f) || (Gas > 0.f && V < -0.3f);
	T.Rpm = static_cast<float>(SeenRpm.load()); T.Gas = bStop ? 0.f : FMath::Abs(Gas); T.Brake = bStop ? FMath::Abs(Gas) : 0.f; T.Torque = FMath::FInterpTo(FeltAir, T.Gas, Dt, 9.f); FeltAir = T.Torque;
	T.Speed = V; T.Spin = Spin_; T.Skid = Skid; T.Gear = SeenGear.load(); T.bGround = SeenDown.load() > 0; T.bShift = Box.bBox && Fast > 0.8f && SeenClutch.load() > 0.45;
	if (T.bShift) { T.Torque *= 1.f - static_cast<float>(SeenClutch.load()); }
	Feels(T); H->Feed(Machine_(), T);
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
	// Motor kaputun altında, sürücü camın ardında: tizi sac ve cam yutar; yakın duvar egzozu geri yollar.
	const float Near = Walls(Dt); for (int32 i = 0; i < 8; ++i) { if (Motor[i]) { Motor[i]->SetLowPassFilterEnabled(true); Motor[i]->SetLowPassFilterFrequency((2100.f + 1700.f * Load) * (1.f + 0.7f * Near)); Motor[i]->SetVolumeMultiplier(Motor[i]->VolumeMultiplier * (1.f + 0.28f * Near)); } }
	if (Motor[8]) { Motor[8]->SetPitchMultiplier(0.75f + 0.45f * Roll); Motor[8]->SetVolumeMultiplier(FMath::Max(FMath::Pow(Roll, 1.3f), 0.001f)); }
}

/** Motor, kavrama ve düz vites. Tork eğrisi: 1960'ların 4,1 litrelik sıralı altısı (yayımlanmış brüt değer yaklaşık 235 lb-ft @ 1600; burada takılı motor için yüzde 82'si). Dönen: tekerdeki çekiş, N. */
double AA9Car::Drive(double Dt, const FOrder& O, double Speed)
{
	auto Curve = [this](double Rpm) { const double (&X)[10] = Box.CurveX, (&Y)[10] = Box.CurveY; for (int32 i = 1; i < 10; ++i) { if (Rpm < X[i]) { return Y[i - 1] + (Y[i] - Y[i - 1]) * (Rpm - X[i - 1]) / (X[i] - X[i - 1]); } } return 0.0; };
	if (const int32 Put = PutGear.exchange(-1); Put >= 0) { Gear = NextGear = Put; ShiftT = -1.0; Hold = 1.0; bStall = false; Spin = FMath::Max(Box.Idle, FMath::Abs(Speed) / Box.Tyre * FMath::Abs(Box.Ratio[Put]) * Box.Final); }
	const double Rpm = Spin * 9.5493, Foot2 = FMath::Abs(O.Gas);
	if (!O.bOn || !O.bKey) { bStall = false; Hold = FMath::Max(Hold - Dt * 6.0, 0.0); Spin = FMath::Max(Spin - (Spin * 0.9 + 6.0) * Dt * 3.0, 0.0); if (!O.bManual) { Gear = NextGear = Box.Start; } SeenClutch.store(1.0); return 0.0; }
	if (Spin < 10.0 && !bStall) { Spin = Box.Idle + 2.0; }      // marş bitti, motor tuttu

	// Vites isteği: elle (O.Shift: 0 geri .. 4) ya da kendi kendine. Birinci çok kısadır (7,05): düzde ikinciden kalkılır, gerçekte de öyle kullanılır.
	double Foot = O.bFoot ? 1.0 : 0.0;
	if (O.bManual) { if (O.Shift != NextGear && ShiftT < 0.0) { NextGear = O.Shift; ShiftT = 0.0; if (O.Clutch > 0.5f && !O.bFoot && FMath::Abs(Speed) > 0.5) { SeenGrind.fetch_add(1); } } }
	else if (ShiftT < 0.0)
	{
		int32 To = Gear;
		if (Speed < 0.4 && O.Gas < -0.05f) { To = 0; } else if (Gear == 0 && O.Gas > 0.05f && Speed > -0.4) { To = Box.Start; }
		else if (Gear < Box.Start && Gear > 0 && (Speed > 1.5 || O.Gas > 0.05f)) { To = Box.Start; } else if (Gear >= Box.Start) { const double Up = Box.UpAt + Box.UpGas * Foot2, Dn = Box.DownAt + Box.DownGas * Foot2; if (Rpm > Up && Gear < Box.Top && Hold > 0.95) { To = Gear + 1; } else if (Rpm < Dn && Gear > Box.Start && Speed < 14.0) { To = Gear - 1; } }
		if (To != Gear) { NextGear = To; ShiftT = 0.0; }
	}
	double Press = 0.0;      // pedal: 1 basılı
	if (ShiftT >= 0.0)
	{
		ShiftT += Dt; Press = ShiftT < 0.14 ? ShiftT / 0.14 : ShiftT < 0.42 ? 1.0 : FMath::Max(1.0 - (ShiftT - 0.42) / 0.38, 0.0);
		if (ShiftT > 0.28) { Gear = NextGear; }
		if (ShiftT > Box.Swap) { ShiftT = -1.0; }
	}
	const double K = Box.Ratio[Gear] * Box.Final, In = Speed / Box.Tyre * K;      // vites kutusunun giriş mili, rad/s
	if (O.Clutch < 0.5f)      // debriyajı ayak kendi ayarlar: kalkışta yarım kavrama, dururken basılı
	{
		const double Bite = FMath::Clamp((Rpm - Box.Idle * 9.5493 - 47.0) / Box.Bite, 0.0, 1.0), Low = FMath::Clamp((FMath::Abs(In) * 9.5493 - Box.Idle * 8.2) / 260.0, 0.0, 1.0);
		Press = FMath::Max(Press, 1.0 - FMath::Max(Foot2 > 0.03 ? Bite * 0.75 : 0.0, Low));
	}
	Press = FMath::Max(Press, Foot);
	Hold = FMath::FInterpConstantTo(Hold, 1.0 - Press, Dt, 7.0);
	const double Slack = O.bManual || Gear == 0 ? Foot2 : FMath::Max(static_cast<double>(O.Gas), 0.0), Cut2 = ShiftT >= 0.0 && O.Clutch < 0.5f ? 0.12 : 1.0;
	const double Idle = bStall ? 0.0 : FMath::Clamp((Box.Idle - Spin) * 9.0 * Box.J / 0.28, 0.0, 150.0 * FMath::Max(1.0, Box.J / 0.56)), Burn = bStall ? 0.0 : (O.bManual && O.Gas < 0.f && Gear != 0 ? 0.0 : Slack) * Cut2 * Curve(Rpm) * 1.0;
	const double Rub = Box.Rub + Spin * Box.RubV + (Slack < 0.05 ? Spin * Box.RubV * 0.78 : 0.0);
	const double Max = Box.Clutch * FMath::Square(Hold), Tc = FMath::Clamp((Spin - In) * Box.J / Dt * 0.30, -Max, Max);
	Spin = FMath::Max(Spin + (Burn + Idle - (Spin > 0.5 ? Rub : 0.0) - Tc) / Box.J * Dt, 0.0);
	if (!bStall && Spin < Box.Idle * 0.43 && Hold > 0.4) { bStall = true; SeenStall.fetch_add(1); }      // boğuldu
	if (bStall && O.bFoot && Hold < 0.1) { bStall = false; Spin = 0.0; }
	SeenClutch.store(1.0 - Hold);
	return Tc * K * 0.86 / Box.Tyre;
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
	const int32 Want = Box.bBox ? Gear : Speed < -0.05 || (Fast < 0.3 && O.Gas < 0.f) ? 0 : (Speed > 10.0 * R.Shift || (Gear == 3 && Speed > 8.2 * R.Shift) ? 3 : (Speed > 5.0 * R.Shift || (Gear == 2 && Speed > 3.8 * R.Shift) ? 2 : 1));
	if (Want != Gear) { Gear = Want; Cut = 0.20; }
	Cut = FMath::Max(Cut - Dt, 0.0);
	const bool bBrake = (O.Gas < 0.f && (Speed > 0.3 || (Box.bBox && O.bManual && Gear != 0))) || (O.Gas > 0.f && Speed < -0.3 && !(Box.bBox && O.bManual));
	const double Pull = Box.bBox ? Drive(Dt, O, Speed) : !O.bOn || bBrake || Cut > 0.0 || O.bHand ? 0.0 : O.Gas * FMath::Min(R.Pull[FMath::Clamp(Gear, 0, 3)], R.Power * 0.8 / FMath::Max(Fast, 1.0));
	const double Foot = bBrake ? FMath::Abs(O.Gas) : 0.0; double Stop = 6.8 * Foot * R.Mass;
	if (Ride != 8)
	{
		Shoe.Press += (Foot - Shoe.Press) * (1.0 - FMath::Exp(-static_cast<double>(Dt) / Shoe.Lag)); if (Shoe.Press < 0.004 && Foot <= 0.0) { Shoe.Press = 0.0; }
		const double Fade = 1.0 - 0.55 * FMath::SmoothStep(260.0, 520.0, Shoe.Heat); Stop = Shoe.Top * Shoe.Press * Fade * R.Mass;
		Shoe.Heat += (0.9 * FMath::Min(Stop, R.Mass * 9.81 * 0.9) * Fast / (10.5 * R.Mass) - (Shoe.Heat - 32.0) / 290.0 * (1.0 + Fast / 14.0)) * Dt; SeenDrum.store(static_cast<float>(Shoe.Heat));      // sürtünmenin işi kampananın demirine gider
	}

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
		SeenPress[i].store(-static_cast<float>(Droop));
		if (!O.G[i].bHit) { continue; }
		const FVector A = Origin + Rot.RotateVector(FootAt(i) * 100.0);
		const double Dn = FVector::DotProduct(-Up, O.G[i].N);
		if (Dn > -0.2) { continue; }                                    // teker yere bakmıyor (araç yatmış)
		const double Far = FVector::DotProduct(O.G[i].P - A, O.G[i].N) / Dn * 0.01, Stf = i >= 2 ? RearK : FrontK, Sg = Sag / Stf, Press = Reach + Sg - Far, Hard = Spring * Stf;
		if (Press <= 0.0) { continue; }
		++Down; SeenPress[i].store(static_cast<float>(Press - Sg + Sag));
		const FVector C = A - Up * Far * 100.0, Vc = (V + FVector::CrossProduct(W, C - Com)) * 0.01;
		double Fz = Hard * Press - Damp * FMath::Sqrt(Stf) * FVector::DotProduct(Vc, Up);
		if (Press > Sag * 2.4) { Fz += Hard * 6.0 * (Press - Sag * 2.4); }      // yay dibe vurur
		Fz = FMath::Clamp(Fz, 0.0, Share * 9.81 * 7.0 * Stf);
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
		if (All > Limit)
		{
			if (Fast > 1.0 && Limit > 1.0) { const float Over = static_cast<float>(FMath::Min(All / Limit - 1.0, 2.0)); std::atomic<float>& To = Stop > 0.0 || O.bHand ? SeenSkid : SeenSpin; if (Over > To.load()) { To.store(Over); } }      // yalnız okunur: ele ve kulağa gider
			const double Hold2 = Ride == 8 || Fast < 2.0 ? 1.0 : 0.80 + 0.20 * FMath::Exp(-0.6 * FMath::Max(All / Limit - 2.0, 0.0));      // kayan lastik, tutunan lastikten az tutar (kitap 2.3): tepe yaklaşık 7 derece kaymada, sonrası yüzde 80'e iner
			Side *= Hold2 * Limit / All; Along *= Hold2 * Limit / All;
		}
		Push(S * Side + F * Along, C + Up * 18.0);      // kuvvet biraz yukarıdan: gövde fazla yatmasın
	}
	Force -= V.GetSafeNormal() * R.Drag * FMath::Square(V.Size() * 0.01);
	H->AddForce(Force * 100.0);
	H->AddTorque(Torque * 10000.0);

	const double Rpm = Box.bBox ? Spin * 9.5493 : !O.bOn ? 0.0 : FMath::Clamp(FMath::Max(Fast * (Gear == 0 ? 620.0 : Gear == 1 ? 600.0 : Gear == 2 ? 330.0 : 205.0) * R.Gearing, MotorAt[FMath::Clamp(R.Motor, 0, 6)][0] + 700.0 * FMath::Abs(O.Gas) * (Fast < 1.5 ? 1.0 : 0.0)), R.Low, R.High);
	SeenRpm.store(FMath::Lerp(SeenRpm.load(), Rpm, FMath::Min(Dt * (Box.bBox ? 30.0 : 7.0), 1.0))); SeenV.store(Speed); SeenSteer.store(Steer); SeenGear.store(Gear); SeenDown.store(Down);
}

FString AA9Car::Report() const
{
	const FVector P = Skin->GetComponentLocation() * 0.01; const FRotator Q = GetActorRotation();
	return FString::Printf(TEXT("ARAC %d yer %.2f %.2f %.2f yon %.1f egim %.1f yalpa %.1f hiz %.2f vites %d devir %.0f teker %d kampana %.0f C"), Ride, P.X, P.Y, P.Z, Q.Yaw, Q.Pitch, Q.Roll, SeenV.load(), SeenGear.load(), SeenRpm.load(), SeenDown.load(), SeenDrum.load());
}
