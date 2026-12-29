// A9TwoWheel.cpp : bkz. A9TwoWheel.h. Hesabın ekseni sağ ellidir (+X ön, +Y sol, metre); Unreal'e geçerken Y'nin işareti döner. Sıfır, ön tekerin yere değdiği noktadır.

#include "Florida/A9TwoWheel.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Animation/Skeleton.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/OverlapResult.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "Haptics/A9Haptics.h"
#include "Gamepad/A9Gamepad.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Kismet/GameplayStatics.h"
#include "LandscapeHeightfieldCollisionComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Two, Log, All);

namespace
{
	FVector Un(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
	// Ölçüler eski oyundaki modellerin ölçüleridir (A9ExpeditionMoto.cpp, A9ExpeditionBike.cpp).
	const FVector Yoke(-0.2949, 0.0, 0.8591), SteerAxis(-0.4915, 0.0, 0.8709), FrontAxle(0.0, 0.0, 0.3365), RearAxle(-1.63, 0.0, 0.323), Swing(-1.277, 0.0, 0.338), KickAt(-1.0534, -0.135, 0.2973), StandAt(-0.6385, 0.13, 0.1758);
	const FVector Speedo(-0.6123, 0.0, 1.0002), Grips(-0.5462, 0.4239, 1.0727), LampAt(-0.2283, 0.0, 0.948), Rider(-1.10, 0.0, 1.47);
	const FVector Pivot(-0.196, 0.0, 0.70), HeadAxis(-0.342, 0.0, 0.940), HubF(0.0, 0.0, A9Bike::WheelR), HubR(-A9Bike::Base, 0.0, A9Bike::WheelR), CrankAt(-0.68, 0.0, 0.29), DialAt(-0.146, 0.034, 1.168), GripAt(-0.257, 0.0, 1.122), Cyclist(-0.74, 0.0, 1.56);
	constexpr double SpeedoTilt = -57.8, DialTilt = -48.0, GripOut = 0.315, PedalR = 0.170, PedalOut = 0.135;
	constexpr float Catch = 1.30f, MotorAt[4] = { 850.f, 1700.f, 2900.f, 4500.f };
	enum { MFrame, MFork, MSlider, MFront, MSwing, MBack, MKick, MStand, MNeedle };
	enum { BFrame, BFork, BFront, BBack, BCrank, BPedalL, BPedalR, BNeedle };

	// Tutuş: parmaklar 3,8 cm kalın elciğe sarılır (burada gidonun modeli ve elin iskeletiyle hesaplandı; Tools/a9_el_tutus.py). Fren ve debriyajda işaret ile orta parmak kola uzanır, sonra kapanır.
	const FVector HoldAt(9.0, 0.0, -3.4);
	constexpr double UpperArm = 31.0, ForeArm = 27.0;
	FA9HandPose Fist(float Brake)
	{
		static const float Bar[15] = { 45, 62, 35,  54, 66, 39,  46, 63, 40,  33, 52, 38,  10, 44, 34 }, Far[3] = { 14, 38, 22 };
		FA9HandPose P; const float Reach = FMath::SmoothStep(0.f, 0.12f, Brake);
		for (int32 i = 0; i < 15; ++i) { P.Bend[i] = i < 6 ? FMath::Lerp(Bar[i], FMath::Lerp(Far[i % 3], Bar[i] * 0.86f, Brake), Reach) : Bar[i]; }
		P.Oppose = 27.f;
		return P;
	}
	/** Elin duruşu: Y gidonun dışa bakan ekseni, X koldan gelen yönün ona dik payı, Z el sırtı. Avuç sapı biraz çapraz tutar: dörtte bir payla ön kola döner (dirsekler dışarıdayken bilek 47 derece kırılıyordu, şimdi 16; Tools/a9_el_tutus.py ile çizildi, sahip 29 Aralık 03:32). */
	FQuat GripFrame(const FVector& Bar, const FVector& From, bool bLeft)
	{
		const FVector Flat = (From - Bar * FVector::DotProduct(From, Bar)).GetSafeNormal(), X = (Flat + (From - Flat) * 0.25).GetSafeNormal(), Side = bLeft ? -Bar : Bar, Y = (Side - X * FVector::DotProduct(X, Side)).GetSafeNormal();
		return FQuat(FMatrix(X, Y, FVector::CrossProduct(X, Y), FVector::ZeroVector));
	}
}

AA9TwoWheel::AA9TwoWheel()
{
	PrimaryActorTick.bCanEverTick = true;
#if WITH_EDITORONLY_DATA
	bIsSpatiallyLoaded = false;
#endif
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Kok")); RootComponent->SetMobility(EComponentMobility::Movable);
	Body = CreateDefaultSubobject<UBoxComponent>(TEXT("Govde")); Body->SetupAttachment(RootComponent);
	Body->SetMobility(EComponentMobility::Movable); Body->SetCollisionProfileName(TEXT("BlockAllDynamic")); Body->CanCharacterStepUpOn = ECB_No;
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Goz")); Eye->SetupAttachment(RootComponent);
	FPostProcessSettings& PP = Eye->PostProcessSettings;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 14.2f;
	PP.bOverride_AutoExposureBias = true; PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
}

void AA9TwoWheel::OnConstruction(const FTransform& At)
{
	Super::OnConstruction(At);
	const FVector Half = bMotor ? FVector(112.0, 36.0, 48.0) : FVector(86.0, 26.0, 46.0);
	Body->SetBoxExtent(Half, false); Body->SetRelativeLocation(FVector(bMotor ? -82.0 : -55.0, 0.0, 14.0 + Half.Z));
}

UStaticMeshComponent* AA9TwoWheel::Part(const TCHAR* Name, USceneComponent* On, const FVector& At)
{
	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *(FString(TEXT("/Game/Aether9/EarthSide/Meshes/")) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Mesh) { UE_LOG(LogA9Two, Error, TEXT("[A9] EKSIK MODEL: %s"), Name); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(Mesh); C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetupAttachment(On ? On : RootComponent.Get()); C->SetRelativeLocation(Un(At)); C->RegisterComponent();
	Parts.Add(C);
	return C;
}

void AA9TwoWheel::Build()
{
	if (Parts.Num()) { return; }
	if (bMotor)
	{
		UStaticMeshComponent* Frame = Part(TEXT("SM_MT_Govde"), nullptr, FVector::ZeroVector);
		UStaticMeshComponent* Fork = Part(TEXT("SM_MT_Catal"), Frame, Yoke);
		UStaticMeshComponent* Slider = Part(TEXT("SM_MT_Kizak"), Fork, FrontAxle - Yoke);
		Part(TEXT("SM_MT_OnTeker"), Slider, FVector::ZeroVector);
		UStaticMeshComponent* Arm = Part(TEXT("SM_MT_Salincak"), Frame, Swing);
		Part(TEXT("SM_MT_ArkaTeker"), Arm, RearAxle - Swing);
		Part(TEXT("SM_MT_Mars"), Frame, KickAt); Part(TEXT("SM_MT_Ayak"), Frame, StandAt);
		Part(TEXT("SM_DV_Ibre"), Frame, Speedo)->SetRelativeScale3D(FVector(0.88));
	}
	else
	{
		UStaticMeshComponent* Frame = Part(TEXT("SM_BK_Kadro"), nullptr, FVector::ZeroVector);
		UStaticMeshComponent* Fork = Part(TEXT("SM_BK_Catal"), Frame, Pivot);
		Part(TEXT("SM_BK_Teker"), Fork, HubF - Pivot); Part(TEXT("SM_BK_Teker"), Frame, HubR);
		UStaticMeshComponent* Crank = Part(TEXT("SM_BK_Krank"), Frame, CrankAt);
		Part(TEXT("SM_BK_Pedal"), Crank, FVector::ZeroVector); Part(TEXT("SM_BK_Pedal"), Crank, FVector::ZeroVector);
		Part(TEXT("SM_DV_Ibre"), Fork, DialAt - Pivot)->SetRelativeScale3D(FVector(0.62));
	}
}

void AA9TwoWheel::BeginPlay()
{
	Super::BeginPlay();
	Born = GetActorLocation();
	Build();
	Put(GetActorTransform());
}

/** Park yeri: motor durur, ayaklık iner. */
void AA9TwoWheel::Put(const FTransform& T)
{
	const FVector P = T.GetLocation() * 0.01; const double Yaw = -FMath::DegreesToRadians(T.Rotator().Yaw);
	M = A9Moto::FState(); M.X = P.X; M.Y = -P.Y; M.Yaw = Yaw; M.Heave = P.Z;
	B = A9Bike::FState(); B.X = P.X; B.Y = -P.Y; B.Yaw = Yaw; B.Crank = 0.9; B.Zf = B.Zr = P.Z;
	SetActorLocationAndRotation(T.GetLocation(), FRotator(0.0, T.Rotator().Yaw, 0.0), false, nullptr, ETeleportType::TeleportPhysics);
	bParked = false; Pose(0.f);
}

FVector AA9TwoWheel::GetVelocity() const { return Driver ? GetActorForwardVector() * (bMotor ? M.U : B.V) * 100.0 : FVector::ZeroVector; }

/** Tekerin altındaki gerçek zemin. Arazi çimdir, kıyıda kum; üstüne konmuş yol ve döşeme serttir. */
/** Tekerin altı. Yol modellerinin basit çarpışması yoktur: basit ışın asfaltın içinden geçip toprağa değiyordu, bisiklet yolda çimen direnciyle 3 m/sn gidiyordu (28 Aralık 21:40). */
double AA9TwoWheel::Road(double X, double Y, int& Kind) const
{
	const double Near = GetActorLocation().Z;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9IkiTeker), true, this); if (Driver) { Q.AddIgnoredActor(Driver); }
	FHitResult H; const FVector P(X * 100.0, -Y * 100.0, 0.0);
	if (!GetWorld()->LineTraceSingleByChannel(H, FVector(P.X, P.Y, Near + 75.0), FVector(P.X, P.Y, Near - 700.0), ECC_Visibility, Q))
	{
		// Zemin bulunamazsa aracın kendi yüksekliği zemin sayılıyordu: burnu öne eğilen motosiklet kendi kendine 115 m/sn'ye çıktı (mt2, 29 Aralık 06:36). Önce yukarıdan bakılır, o da yoksa son bilinen zemin düz sayılır.
		const bool bAbove = GetWorld()->LineTraceSingleByChannel(H, FVector(P.X, P.Y, Near + 700.0), FVector(P.X, P.Y, Near + 60.0), ECC_Visibility, Q) && H.GetComponent() && H.GetComponent()->IsA<ULandscapeHeightfieldCollisionComponent>();
		if (Clock > LostSaid) { LostSaid = Clock + 3.f; UE_LOG(LogA9Two, Warning, TEXT("[A9] IKITEKER zemin yok: %.1f %.1f, arac %.2f m, ustteki arazi %.2f m"), X, Y, Near * 0.01, bAbove ? H.ImpactPoint.Z * 0.01 : -99.0); }
		if (!bAbove) { Kind = A9Bike::Grass; return LastRoad; }
	}
	LastRoad = H.ImpactPoint.Z * 0.01;
	const bool bLand = H.GetComponent() && H.GetComponent()->IsA<ULandscapeHeightfieldCollisionComponent>();
	Kind = !bLand ? A9Bike::Asphalt : (P.X > 90000.0 && H.ImpactPoint.Z < 260.0 ? A9Bike::Sand : A9Bike::Grass);
	// Yalnız görünen pürüz sarsar. Eski üssün yolunda her 4,6 m'de çizilmiş bir çatlak vardı; bu haritanın asfaltında yok, o yüzden burada tekere de gelmez (sahip, 28 Aralık 21:41-21:43: "önünde çukur yok, niye zıplıyor").
	const double Rough = Kind == A9Bike::Asphalt ? 0.0004 * A9Bike::Noise(X * 16.0, Y * 16.0) + 0.0012 * A9Bike::Noise(X * 0.5, Y * 0.5) : Kind == A9Bike::Grass ? 0.0060 * A9Bike::Noise(X * 1.1, Y * 1.1) + 0.0018 * A9Bike::Noise(X * 5.0, Y * 5.0) : 0.7 * A9Bike::Texture(Kind, X, Y);
	return H.ImpactPoint.Z * 0.01 + Rough;
}

/** Gövdenin bir noktası engele değiyor mu; derin su da engeldir (deniz -1,20 m'dedir). */
bool AA9TwoWheel::Fits(const FVector& P) const
{
	int Kind = 0; const double Z = Road(P.X, P.Y, Kind);
	if (Z < -1.45 || Z > GetActorLocation().Z * 0.01 + 0.45) { return false; }
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9IkiEngel), false, this); if (Driver) { Q.AddIgnoredActor(Driver); }
	const FVector Where = FVector(P.X, -P.Y, Z + 0.72) * 100.0;
	if (GetWorld()->OverlapBlockingTestByChannel(Where, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(24.f), Q)) { return false; }
	Q.bTraceComplex = true;      // basit çarpışması olmayan model de katıdır (sahip, 28 Aralık 20:48: bisiklet araçların içinden geçiyordu)
	return !GetWorld()->OverlapBlockingTestByChannel(Where, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(20.f), Q);
}

/** Yolu kesen nesnenin adı: görünmeyen engel bulunabilsin (tam1, 29 Aralık 06:03: motosiklet Earl'ün bahçesinde boş çimde takıldı). */
FString AA9TwoWheel::Blocker(const FVector& P) const
{
	int Kind = 0; const double Z = Road(P.X, P.Y, Kind); if (Z < -1.45 || Z > GetActorLocation().Z * 0.01 + 0.45) { return FString::Printf(TEXT("yer %.2f, arac %.2f"), Z, GetActorLocation().Z * 0.01); }
	FString Out = FString::Printf(TEXT("zemin %.2f arac %.2f: "), Z, GetActorLocation().Z * 0.01); for (const bool bFine : { false, true })
	{
		FCollisionQueryParams Q(SCENE_QUERY_STAT(A9IkiKim), bFine, this); if (Driver) { Q.AddIgnoredActor(Driver); } TArray<FOverlapResult> O; GetWorld()->OverlapMultiByChannel(O, FVector(P.X, -P.Y, Z + 0.72) * 100.0, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(bFine ? 20.f : 24.f), Q);
		for (const FOverlapResult& R : O) { if (R.bBlockingHit) { Out += FString::Printf(TEXT("%s/%s "), *GetNameSafe(R.GetActor()), *GetNameSafe(R.GetComponent())); } }
	}
	return Out;
}

void AA9TwoWheel::Play(const TCHAR* Name, float Volume, float Pitch) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Aether9/Expedition/Audio/")) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, Volume, Pitch); }
}

UAudioComponent* AA9TwoWheel::Loop(const TCHAR* Name)
{
	USoundBase* S = FCString::Strstr(Name, TEXT("SW_DV_M5")) ? LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Florida/Araclar/Ses/")) + FString(Name).Replace(TEXT("SW_DV_"), TEXT("SW_FL_"))), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;      // motosikletin motoru da gerçek kayıttan
	if (!S) { S = LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Aether9/Expedition/Audio/")) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	if (!S) { UE_LOG(LogA9Two, Warning, TEXT("[A9] EKSIK SES %s"), Name); return nullptr; }
	UAudioComponent* C = NewObject<UAudioComponent>(this);
	C->SetSound(S); C->bAllowSpatialization = false; C->SetupAttachment(RootComponent); C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play();
	return C;
}

void AA9TwoWheel::Arrive(AA9Walker* Who, const FTransform& At, double Pace)
{
	Put(At); Enter(Who); if (!Driver) { return; }
	Since = 2.f; if (bMotor) { M.U = Pace; M.Lean = 0.0; M.bRun = true; } else { B.V = Pace; }
}

void AA9TwoWheel::Enter(AA9Walker* Who)
{
	APlayerController* PC = Who ? Cast<APlayerController>(Who->GetController()) : nullptr;
	if (!PC || Driver || !Parts.Num()) { return; }
	if (Fall > 0.f)      // yerde yatıyor: önce kaldırılır
	{
		Fall = 0.f; M.bDown = false; M.Lean = 0.09; M.LeanRate = 0.0; bParked = false;
		Play(TEXT("SW_DV_Yay_1"), 0.6f, 0.8f); Pose(0.f);
		UE_LOG(LogA9Two, Display, TEXT("[A9] MOTOSIKLET kaldirildi"));
		return;
	}
	Driver = Who;
	Who->SetActorHiddenInGame(true); Who->SetActorEnableCollision(false);
	{ const A9Moto::FState Old = M; M = A9Moto::FState(); M.X = Old.X; M.Y = Old.Y; M.Yaw = Old.Yaw; M.Heave = Old.Heave; M.Pitch = Old.Pitch; M.F.Z = M.F.Ground = Old.F.Z; M.B.Z = M.B.Ground = Old.B.Z; M.Lean = 0.12; LastRoad = Old.F.Z; }      // yükseklik kalır: sıfırlanınca araç 1,94 m'lik zeminin altına düşüyor, takılıyor ve kendini itiyordu (mt3, 29 Aralık 07:10)
	B.V = 0.0; B.bReady = false; B.LeanRate = B.SteerRate = 0.0;
	Since = 0.f; Wrist = Gas = Squeeze = Jolt = Head = 0.f; LookYaw = 0.f; LookPitch = bMotor ? -15.f : -13.f; Fov = 88.f; Steps = 0; bRun = false;
	PC->Possess(this);
	Who->AttachToComponent(RootComponent, FAttachmentTransformRules::KeepWorldTransform);
	for (float& V : Mix) { V = 0.f; }
	if (bMotor)
	{
		for (int32 i = 0; i < 8; ++i) { Voice.Add(Loop(*FString::Printf(TEXT("SW_DV_M5_%d_%s"), i / 2, i % 2 ? TEXT("Y") : TEXT("B")))); }
		for (const TCHAR* N : { TEXT("SW_BK_Asfalt"), TEXT("SW_BK_Cakil"), TEXT("SW_BK_Cimen"), TEXT("SW_BK_Ruzgar"), TEXT("SW_DV_Lastik"), TEXT("SW_MT_Surt") }) { Voice.Add(Loop(N)); }
		Play(TEXT("SW_DV_Yay_3"), 0.4f, 1.15f);
	}
	else
	{
		for (const TCHAR* N : { TEXT("SW_BK_Asfalt"), TEXT("SW_BK_Cakil"), TEXT("SW_BK_Cimen"), TEXT("SW_BK_Ruzgar"), TEXT("SW_BK_Zincir"), TEXT("SW_BK_Tikirti"), TEXT("SW_BK_Fren") }) { Voice.Add(Loop(N)); }
		Play(TEXT("SW_BK_Vur"), 0.22f, 1.3f);
	}
	for (int32 s = 0; s < 2; ++s)
	{
		const FString N = FString::Printf(TEXT("SK_HD_Ic_%s"), s ? TEXT("Sol") : TEXT("Sag"));
		USkeletalMesh* Mesh = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Hands/Meshes/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		// Gazete dağıtan çocuk eldivensizdir: aynı iskelete oturan çıplak el (Tools/insan/cocuk_el.py)
		const FString Bare = FString::Printf(TEXT("SK_BK_El_%s"), s ? TEXT("Sol") : TEXT("Sag")); USkeletalMesh* Skin = Child > 0.5f ? LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Florida/Bisiklet/%s.%s"), *Bare, *Bare), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr; if (Skin && !Skin->GetSkeleton()) { UE_LOG(LogA9Two, Error, TEXT("[A9] El modelinin iskeleti yok: %s"), *Bare); Skin = nullptr; } if (Skin) { Mesh = Skin; }
		if (!Mesh) { UE_LOG(LogA9Two, Warning, TEXT("[A9] El modeli yok: %s"), *N); break; }
		UPoseableMeshComponent* C = NewObject<UPoseableMeshComponent>(this);
		C->SetupAttachment(Parts[bMotor ? static_cast<int32>(MFork) : static_cast<int32>(BFork)]); C->SetSkinnedAssetAndUpdate(Mesh);
		if (UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_HD_Surucu.M_HD_Surucu"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { for (int32 i = 0; i < C->GetNumMaterials(); ++i) { C->SetMaterial(i, Mat); } }
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetBoundsScale(2.f); C->RegisterComponent();
		Hand[s] = C;
		if (UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, Skin ? TEXT("/Game/Florida/Bisiklet/M_BK_El.M_BK_El") : TEXT("/Game/Florida/Motosiklet/M_FL_Eldiven.M_FL_Eldiven"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Glove[s] = UMaterialInstanceDynamic::Create(Mat, this); for (int32 i = 0; i < C->GetNumMaterials(); ++i) { C->SetMaterial(i, Glove[s]); } }
		for (int32 k = 0; k < 2; ++k)
		{
			UStaticMesh* Sleeve = LoadObject<UStaticMesh>(nullptr, k ? TEXT("/Game/Florida/Motosiklet/SM_FL_OnKol.SM_FL_OnKol") : TEXT("/Game/Florida/Motosiklet/SM_FL_UstKol.SM_FL_UstKol"), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (Skin) { if (UStaticMesh* Own = LoadObject<UStaticMesh>(nullptr, k ? TEXT("/Game/Florida/Bisiklet/SM_BK_OnKol.SM_BK_OnKol") : TEXT("/Game/Florida/Bisiklet/SM_BK_UstKol.SM_BK_UstKol"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Sleeve = Own; } }      // çıplak ön kol, kısa kollu tişört
			if (!Sleeve) { UE_LOG(LogA9Two, Warning, TEXT("[A9] Kol modeli yok")); break; }
			UStaticMeshComponent* A = NewObject<UStaticMeshComponent>(this); A->SetMobility(EComponentMobility::Movable); A->SetupAttachment(C->GetAttachParent()); A->SetStaticMesh(Sleeve); A->SetCollisionEnabled(ECollisionEnabled::NoCollision); A->SetCastShadow(false); A->SetCustomPrimitiveDataFloat(0, 200.f); A->RegisterComponent(); Sleeves[s * 2 + k] = A;
		}
		for (int32 i = 0; i < FA9HandRig::Bones; ++i) { Bones[s][i] = C->GetBoneTransformByName(FA9HandRig::BoneName(i), EBoneSpaces::ComponentSpace); }
	}
	UE_LOG(LogA9Two, Display, TEXT("[A9] %s bindi"), bMotor ? TEXT("MOTOSIKLET") : TEXT("BISIKLET"));
}

/** İnilecek yer gerçek boşluktur: sol, sağ, arka, ön; kapsül sığmıyorsa inilmez. */
bool AA9TwoWheel::Leave()
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	const bool bFell = Fall > 0.f;
	if (!PC || !Driver || (!bFell && FMath::Abs(bMotor ? M.U : B.V) > 1.2)) { return false; }
	const UCapsuleComponent* Cap = Driver->GetCapsuleComponent();
	const float Rad = Cap->GetUnscaledCapsuleRadius(), Hi = Cap->GetUnscaledCapsuleHalfHeight();
	const FRotator Yaw(0.0, GetActorRotation().Yaw, 0.0);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9IkiIn), false, Driver);
	const double Out = bFell ? 1.75 : 0.95, Mid = bMotor ? -1.1 : -0.6;
	for (const FVector& P : { FVector(Mid, -Out, 0.0), FVector(Mid, Out, 0.0), FVector(bMotor ? -2.8 : -2.1, 0.0, 0.0), FVector(1.1, 0.0, 0.0) })
	{
		const FVector A = GetActorLocation() + Yaw.RotateVector(P * 100.0);
		FHitResult H;
		if (!GetWorld()->LineTraceSingleByChannel(H, A + FVector(0, 0, 160), A - FVector(0, 0, 250), ECC_Visibility, Q)) { continue; }
		const FVector To = H.ImpactPoint + FVector(0, 0, Hi + 3.0);
		if (GetWorld()->OverlapBlockingTestByChannel(To, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(Rad, Hi), Q)) { continue; }
		AA9Walker* W = Driver; Driver = nullptr;
		W->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
		W->SetActorLocationAndRotation(To, Yaw, false, nullptr, ETeleportType::TeleportPhysics);
		W->SetActorHiddenInGame(false); W->SetActorEnableCollision(true);
		for (UAudioComponent* C : Voice) { if (C) { C->Stop(); C->DestroyComponent(); } }
		Voice.Reset();
		for (TObjectPtr<UPoseableMeshComponent>& C : Hand) { if (C) { C->DestroyComponent(); C = nullptr; } }
		for (TObjectPtr<UStaticMeshComponent>& C : Sleeves) { if (C) { C->DestroyComponent(); C = nullptr; } }
		if (Beam) { Beam->DestroyComponent(); Beam = nullptr; } Lit = 0.f;
		if (bMotor && !bFell) { Play(TEXT("SW_DV_M5_Dur"), 1.f); }
		A9Gamepad::SetHum(this, 0.f);
		M.U = M.W = M.R = 0.0; M.bRun = false; M.Rpm = 0.0; B.V = 0.0; Go = Stop = Rear = Turn = 0.f; Since = -1.f; bParked = false;
		PC->SetControlRotation(FRotator(bFell ? -20.0 : 0.0, Yaw.Yaw + (bFell ? 0.f : LookYaw), 0.0));
		PC->Possess(W); W->Settle();
		Pose(0.f);
		UE_LOG(LogA9Two, Display, TEXT("[A9] %s indi%s"), bMotor ? TEXT("MOTOSIKLET") : TEXT("BISIKLET"), bFell ? TEXT(" (dustu)") : TEXT(""));
		return true;
	}
	UE_LOG(LogA9Two, Display, TEXT("[A9] IKI TEKER: inecek yer yok"));
	return false;
}

void AA9TwoWheel::SetupPlayerInputComponent(UInputComponent* Input)
{
	Super::SetupPlayerInputComponent(Input);
	UEnhancedInputComponent* E = Cast<UEnhancedInputComponent>(Input);
	if (!E) { return; }
	if (!Keys)      // tuşlar arabanınkiyle aynıdır
	{
		Keys = NewObject<UInputMappingContext>(this, TEXT("IkiTekerTuslari"));
		auto Make = [this](const TCHAR* N, EInputActionValueType T) { UInputAction* A = NewObject<UInputAction>(this, N); A->ValueType = T; Acts.Add(A); return A; };
		auto Neg = [this](FEnhancedActionKeyMapping& Q) { Q.Modifiers.Add(NewObject<UInputModifierNegate>(this)); };
		UInputAction* D = Make(TEXT("Gaz"), EInputActionValueType::Axis1D);
		Keys->MapKey(D, EKeys::W); Keys->MapKey(D, EKeys::Up); Keys->MapKey(D, EKeys::Gamepad_RightTriggerAxis);
		Neg(Keys->MapKey(D, EKeys::S)); Neg(Keys->MapKey(D, EKeys::Down)); Neg(Keys->MapKey(D, EKeys::Gamepad_LeftTriggerAxis));
		UInputAction* T = Make(TEXT("Gidon"), EInputActionValueType::Axis1D);
		Keys->MapKey(T, EKeys::D); Keys->MapKey(T, EKeys::Right); Neg(Keys->MapKey(T, EKeys::A)); Neg(Keys->MapKey(T, EKeys::Left));
		{ UInputModifierDeadZone* Z = NewObject<UInputModifierDeadZone>(this); Z->LowerThreshold = 0.02f; Keys->MapKey(T, EKeys::Gamepad_LeftX).Modifiers.Add(Z); }
		UInputAction* H = Make(TEXT("ArkaFren"), EInputActionValueType::Boolean); Keys->MapKey(H, EKeys::SpaceBar); Keys->MapKey(H, EKeys::Gamepad_FaceButton_Right);
		UInputAction* L = Make(TEXT("Bak"), EInputActionValueType::Axis2D); if (!FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { Keys->MapKey(L, EKeys::Mouse2D); }
		UInputAction* St = Make(TEXT("BakCubuk"), EInputActionValueType::Axis2D); { UInputModifierDeadZone* Z = NewObject<UInputModifierDeadZone>(this); Z->LowerThreshold = 0.02f; Keys->MapKey(St, EKeys::Gamepad_Right2D).Modifiers.Add(Z); }      // ölü bölge kumanda kodunda zaten kesilir; ikinci kez kesilince çubuğun ilk yüzde 43ü ölüydü (gz6, 29 Aralık 14:46)
		UInputAction* Out = Make(TEXT("In"), EInputActionValueType::Boolean); Keys->MapKey(Out, EKeys::E); Keys->MapKey(Out, EKeys::Gamepad_FaceButton_Left);
		UInputAction* Fast = Make(TEXT("Hizlan"), EInputActionValueType::Boolean); Keys->MapKey(Fast, EKeys::LeftShift); Keys->MapKey(Fast, EKeys::Gamepad_LeftThumbstick);
		UInputAction* Bell = Make(TEXT("Zil"), EInputActionValueType::Boolean); Keys->MapKey(Bell, EKeys::H); Keys->MapKey(Bell, EKeys::Gamepad_FaceButton_Top);
	}
	E->BindAction(Acts[0], ETriggerEvent::Triggered, this, &AA9TwoWheel::OnGo); E->BindAction(Acts[0], ETriggerEvent::Completed, this, &AA9TwoWheel::OnGoEnd);
	E->BindAction(Acts[1], ETriggerEvent::Triggered, this, &AA9TwoWheel::OnTurn); E->BindAction(Acts[1], ETriggerEvent::Completed, this, &AA9TwoWheel::OnTurnEnd);
	E->BindAction(Acts[2], ETriggerEvent::Started, this, &AA9TwoWheel::OnRear); E->BindAction(Acts[2], ETriggerEvent::Completed, this, &AA9TwoWheel::OnRear);
	E->BindAction(Acts[3], ETriggerEvent::Triggered, this, &AA9TwoWheel::OnLook);
	E->BindAction(Acts[4], ETriggerEvent::Triggered, this, &AA9TwoWheel::OnStick);
	E->BindAction(Acts[5], ETriggerEvent::Started, this, &AA9TwoWheel::OnLeave);
	E->BindAction(Acts[6], ETriggerEvent::Started, this, &AA9TwoWheel::OnRun); E->BindAction(Acts[6], ETriggerEvent::Completed, this, &AA9TwoWheel::OnRun);
	E->BindAction(Acts[7], ETriggerEvent::Started, this, &AA9TwoWheel::OnBell);
}

void AA9TwoWheel::PawnClientRestart()
{
	Super::PawnClientRestart();
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (UEnhancedInputLocalPlayerSubsystem* S = PC ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()) : nullptr) { S->ClearAllMappings(); if (Keys) { S->AddMappingContext(Keys, 0); } }
}

void AA9TwoWheel::OnGo(const FInputActionValue& V) { const float A = FMath::Clamp(V.Get<float>(), -1.f, 1.f); Go = FMath::Max(A, 0.f); Stop = FMath::Max(-A, 0.f); }
void AA9TwoWheel::OnGoEnd(const FInputActionValue&) { Go = Stop = 0.f; }
void AA9TwoWheel::OnTurn(const FInputActionValue& V) { Turn = FMath::Clamp(V.Get<float>(), -1.f, 1.f); }
void AA9TwoWheel::OnTurnEnd(const FInputActionValue&) { Turn = 0.f; }
void AA9TwoWheel::OnRear(const FInputActionValue& V) { Rear = V.Get<bool>() ? 1.f : 0.f; }
void AA9TwoWheel::OnRun(const FInputActionValue& V) { bRun = V.Get<bool>(); }
void AA9TwoWheel::OnLook(const FInputActionValue& V) { const FVector2D D = V.Get<FVector2D>(); LookYaw = FMath::Clamp(LookYaw + static_cast<float>(D.X) * 1.4f, -150.f, 150.f); LookPitch = FMath::Clamp(LookPitch + static_cast<float>(D.Y) * 1.4f, -65.f, 60.f); }
void AA9TwoWheel::OnStick(const FInputActionValue& V) { Stick = V.Get<FVector2D>(); }
void AA9TwoWheel::OnBell()
{
	const float Now = GetWorld()->GetTimeSeconds(); if (bMotor || Now < BellAt) { return; } BellAt = Now + 0.35f;
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/AgirKurtarma/Ses/SW_AK_CvZil_%d"), FMath::RandRange(1, 3)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySoundAtLocation(this, S, Eye->GetComponentLocation() + GetActorForwardVector() * 55.0 - FVector(0, 0, 45.0), 0.8f, FMath::FRandRange(0.985f, 1.015f)); }
}
void AA9TwoWheel::OnLeave() { if (Since > 0.5f && Fall <= 0.f) { Leave(); } }

void AA9TwoWheel::Tick(float Dt)
{
	Super::Tick(Dt);
	Clock += Dt; Quiet = FMath::Max(Quiet - Dt, 0.f);
	if (!Driver)
	{
		if (!bParked && Fall <= 0.f) { Pose(Dt); }      // altındaki zemin yüklenene kadar her karede aranır
		return;
	}
	Since += Dt;
	// Tuş 0 ya da 1'dir, bilek arada gezer. Çubuk kendisi ölçülüdür: üstüne ikinci bir ölü bölge ve gecikme eklenmez (sahip, 28 Aralık 22:11).
	const bool bPad = A9Gamepad::IsPadActive(); const float Ask = bPad ? -Turn : -Turn;
	Wrist = FMath::FInterpConstantTo(Wrist, Ask, Dt, bPad ? 11.f : FMath::Abs(Turn) > FMath::Abs(Wrist) ? 3.4f : 5.5f);
	const float Pace = static_cast<float>(FMath::Abs(bMotor ? M.U : B.V));
	if (!Stick.IsNearlyZero()) { LookYaw = FMath::Clamp(LookYaw + static_cast<float>(Stick.X) * 120.f * Dt, -150.f, 150.f); LookPitch = FMath::Clamp(LookPitch + static_cast<float>(Stick.Y) * 80.f * Dt, -65.f, 60.f); Stick = FVector2D::ZeroVector; }
	else if (Pace > 3.f) { LookYaw = FMath::FInterpTo(LookYaw, 0.f, Dt, 1.1f); LookPitch = FMath::FInterpTo(LookPitch, bMotor ? -11.f : -10.f, Dt, 0.9f); }
	if (bMotor) { StepMoto(Dt); } else { StepBike(Dt); }
	if (Driver) { Sound(Dt); }
}

void AA9TwoWheel::StepMoto(float Dt)
{
	if (Since >= 0.30f && Since - Dt < 0.30f) { Play(TEXT("SW_DV_M5_Mars"), 1.f); }
	if (!M.bRun && Since >= Catch && Fall <= 0.f) { M.bRun = true; M.Rpm = 1150.0; }
	A9Moto::FInput In;
	Gas = FMath::FInterpConstantTo(Gas, M.bRun ? Go : 0.f, Dt, Go > Gas ? 3.2f : 7.f);
	Squeeze = FMath::FInterpConstantTo(Squeeze, Stop, Dt, Stop > Squeeze ? 4.5f : 9.f);
	In.Gas = Gas; In.BrakeF = Squeeze; In.BrakeR = FMath::Max(0.8f * Squeeze, Rear); In.Turn = Wrist; In.Help = Aether9CVars::IsSimpleMode() ? 1.0 : Aether9CVars::IsEasyMode() ? 0.85 : 0.45;
	const int32 Gear = M.Gear, N = FMath::Clamp(FMath::RoundToInt32(Dt * 960.f), 1, 96);
	const double H = Dt / N;
	auto Ground = [this](double X, double Y, int& K) { return Road(X, Y, K); };
	M.Hit = 0.0;
	bool bHit = false;
	for (int32 i = 0; i < N && !bHit && Fall <= 0.f; ++i)
	{
		const A9Moto::FState Was = M;
		A9Moto::Step(M, In, H, (Steps++ & 3) == 0, Ground);
		if (i % 8) { continue; }
		const FVector Way(FMath::Cos(M.Yaw), FMath::Sin(M.Yaw), 0.0), Across(-Way.Y, Way.X, 0.0), At(M.X, M.Y, 0.0);
		const FVector Edge[4] = { At + Way * 0.36, At - Way * 1.95, At - Way * 0.62 + Across * 0.26, At - Way * 0.62 - Across * 0.26 }; const FVector Back(Was.X - M.X, Was.Y - M.Y, 0.0); int32 Bad = -1;
		// Zaten değdiği yerden kurtulmasına izin vardır: bir saniye gaz verip kıpırdayamayan, dokunduğu şeyin içinden değil, yanından çıkar.
		for (int32 k = 0; k < 4 && Bad < 0; ++k) { if (!Fits(Edge[k]) && (Jam < 1.f || Fits(Edge[k] + Back * 6.0))) { Bad = k; } }
		if (Bad >= 0)
		{
			if (Go > 0.2f && FMath::Abs(Was.U) < 0.4) { Jam += Dt; if (Jam > 1.f && Clock > JamSaid) { JamSaid = Clock + 4.f; UE_LOG(LogA9Two, Warning, TEXT("[A9] MOTOSIKLET takildi, nokta %d: %s"), Bad, *Blocker(Edge[Bad])); } }
			const double Hard = FMath::Abs(Was.U);
			M = Was; M.U = -0.12 * Hard; M.W = 0.0; M.R *= 0.2; bHit = true;
			if (Hard > 1.0) { M.Hit = 60.0 + 40.0 * Hard; Play(TEXT("SW_DV_Carpma"), FMath::Clamp(static_cast<float>(Hard) / 9.f, 0.2f, 1.f), 1.12f); }
			if (Hard > 9.0) { M.bDown = true; } else if (Hard < 0.6) { M.U = 0.0; }
		}
	}
	if (!bHit && FMath::Abs(M.U) > 1.5) { Jam = 0.f; }
	const FVector Way(FMath::Cos(M.Yaw), FMath::Sin(M.Yaw), 0.0);
	if (FMath::Abs(M.U) < 0.25 && Stop > 0.5f && Since > Catch + 0.5f && Fall <= 0.f)      // dururken fren: sürücü ayaklarıyla geri iter
	{
		const FVector To = FVector(M.X, M.Y, 0.0) - Way * 0.45 * Dt;
		if (Fits(To - Way * 2.0)) { M.X = To.X; M.Y = To.Y; M.Yaw -= 0.30 * Wrist * Dt; M.F.Spin -= 0.45 * Dt / A9Moto::WheelR; M.B.Spin = M.F.Spin; M.U = 0.0; }
	}
	if (M.bDown && Fall <= 0.f)
	{
		Fall = 0.001f; Slide = FMath::Max(M.U, 0.0); M.bRun = false; M.LeanRate = 0.0;
		Play(TEXT("SW_DV_Carpma"), 0.8f, 0.9f); A9Gamepad::Kick(this, 1.f, 0.35f, true);
		UE_LOG(LogA9Two, Display, TEXT("[A9] MOTOSIKLET dustu: hiz %.1f, yatma %.0f"), M.U, FMath::RadiansToDegrees(M.Lean));
	}
	if (Fall > 0.f)
	{
		APlayerController* PC = Cast<APlayerController>(GetController());
		Fall += Dt;
		M.Lean = FMath::FInterpTo(static_cast<float>(M.Lean), M.Lean < 0.0 ? -1.36f : 1.36f, Dt, 7.f);
		Slide = FMath::Max(Slide - 6.2 * Dt, 0.0);
		const FVector To = FVector(M.X, M.Y, 0.0) + Way * Slide * Dt;
		if (Fits(To + Way * 0.36) && Fits(To - Way * 1.95)) { M.X = To.X; M.Y = To.Y; } else { Slide = 0.0; }
		int K = 0; M.F.Z = M.F.Ground = Road(M.X, M.Y, K); M.Heave = M.B.Z = M.F.Z; M.Pitch = 0.0; M.U = Slide; M.Scrape = Slide > 0.5 ? 1.0 : 0.0;
		if (PC && PC->PlayerCameraManager && Fall > 1.3f && Fall - Dt <= 1.3f) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.7f, FLinearColor::Black, false, true); }
		if (Fall > 2.2f) { Pose(Dt); if (!Leave()) { Fall = 0.f; M.bDown = false; M.Lean = 0.1; } if (PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black); } return; }
	}
	const float V = static_cast<float>(M.U), Hit = static_cast<float>(M.Hit), Rpm = static_cast<float>(M.Rpm);
	if (Hit > 70.f && Quiet <= 0.f && !bHit)
	{
		const float Hard = FMath::Clamp((Hit - 60.f) / 420.f, 0.f, 1.f);
		Play(*FString::Printf(TEXT("SW_DV_Yay_%d"), FMath::RandRange(1, 3)), 0.18f + 0.75f * FMath::Sqrt(Hard), FMath::FRandRange(1.02f, 1.18f) - 0.15f * Hard);
		Jolt = FMath::Max(Jolt, Hard); Quiet = 0.10f;
	}
	Jolt = FMath::FInterpTo(Jolt, 0.f, Dt, 7.f);
	if (UA9Haptics* Hap = UA9Haptics::Get(this))      // ele giden: motorun devri ve yükü, yayın darbesi, iki lastiğin kayması
	{
		A9Haptic::FTelemetry T; T.Rpm = M.bRun ? Rpm : 0.f; T.Torque = Gas; T.Gas = Gas; T.Brake = Squeeze; T.Speed = V; T.Rough = static_cast<float>(M.Buzz) * 0.16f; T.Jolt = Hit / 95.f; T.Gear = M.Gear; T.bShift = M.Cut > 0.0; T.bGround = !(M.F.bAir && M.B.bAir);
		T.Spin = FMath::Clamp((static_cast<float>(M.B.Slip) - 0.12f) * 2.5f, 0.f, 1.5f); T.Skid = V > 1.5f ? FMath::Clamp((-static_cast<float>(FMath::Min(M.F.Slip, M.B.Slip)) - 0.12f) * 2.5f, 0.f, 1.5f) : 0.f; Hap->Feed(A9Haptic::Motorcycle, T);
	}
	if (Gear != M.Gear) { Play(*FString::Printf(TEXT("SW_DV_Vites_%d"), FMath::RandRange(1, 3)), 0.50f, 1.18f); }

	// Far: karanlıkta kendiliğinden yanar.
	const AA9Sky* Sky = AA9Sky::Get(GetWorld());
	Lit = FMath::FInterpTo(Lit, Sky && Sky->Night() > 0.35f && M.bRun ? 1.f : 0.f, Dt, 9.f);
	static IConsoleVariable* Power = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Far"));
	if (Lit > 0.004f && !Beam)
	{
		Beam = NewObject<USpotLightComponent>(this);
		Beam->SetMobility(EComponentMobility::Movable); Beam->SetupAttachment(Parts[MFork]);
		Beam->SetRelativeLocationAndRotation(Un(LampAt - Yoke + FVector(0.14, 0.0, 0.45)), FRotator(-5.5, 0.0, 0.0));
		Beam->SetIntensityUnits(ELightUnits::Candelas); Beam->SetIntensity(0.f); Beam->SetLightColor(FLinearColor(1.f, 0.84f, 0.60f));
		Beam->SetAttenuationRadius(5200.f); Beam->SetOuterConeAngle(34.f); Beam->SetInnerConeAngle(9.f); Beam->SetSourceRadius(12.f); Beam->SetCastShadows(false); Beam->RegisterComponent();
	}
	if (Beam) { Beam->SetIntensity((Power ? Power->GetFloat() : 1.8e7f) * 0.62f * Lit * Lit * (M.bRun ? FMath::Clamp(Rpm / 1400.f, 0.6f, 1.f) : 0.8f)); if (Lit < 0.004f) { Beam->DestroyComponent(); Beam = nullptr; } }

	Pose(Dt);
	float Down = 0.f;
	for (const float T : { 0.35f, 0.95f }) { const float A = (Since - T) / 0.42f; if (A > 0.f && A < 1.f) { Down = A < 0.35f ? FMath::Square(A / 0.35f) : 1.f - (A - 0.35f) / 0.65f; } }
	Parts[MKick]->SetRelativeRotation(FRotator(-92.f * Down, 0.f, 0.f));

	// Göz: baş yatmanın bir kısmını düzeltir ve viraja bakar; çatalın dalışı, gazın itişi ve yolun titreşimi gelir.
	const double Yaw = M.Yaw, Lean = M.Lean, Lie = Fall > 0.f ? FMath::SmoothStep(0.f, 0.55f, Fall) : 0.0;
	const FVector Left(-FMath::Sin(Yaw), FMath::Cos(Yaw), 0.0), Fwd(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0);
	const double Seat = M.Heave - 0.45 * M.Pitch, Settle = FMath::SmoothStep(0.f, 0.7f, Since), Hop = 0.05 * FMath::Max(0.f, FMath::Sin(FMath::Clamp((Since - 0.2f) / 1.15f, 0.f, 1.f) * 2.f * UE_PI)) * (M.bRun ? 0.0 : 1.0);
	Head = Since <= Dt * 1.5f ? static_cast<float>(Seat) : FMath::FInterpTo(Head, static_cast<float>(Seat), Dt, 16.f);
	const double Slump = FMath::Clamp(-0.010 * M.Accel, -0.05, 0.09), High = FMath::Lerp(Rider.Z, 0.50, Lie);
	const FVector At = FVector(M.X, M.Y, 0.0) + Fwd * (Rider.X + Slump) + Left * FMath::Sin(Lean * 0.92) * High * (1.0 - 0.5 * Lie) + FVector(0.0, 0.0, 0.6 * Head + 0.4 * Seat + High * FMath::Cos(Lean * (1.0 - Lie)) + 0.08 * (1.0 - Settle) + Hop);
	const double Buzz = FMath::Min(M.Buzz / 130.0, 0.6), Idle = M.bRun ? 0.055 * FMath::Clamp(1.6 - Rpm / 1500.0, 0.0, 1.0) : 0.0;
	const double Pitch = 0.55 * FMath::RadiansToDegrees(M.Pitch) - 1.8 * Jolt + 0.40 * Buzz * FMath::PerlinNoise1D(Clock * 23.f) + Idle * FMath::Sin(Clock * 2.0 * UE_DOUBLE_PI * Rpm / 120.0);
	Fov = FMath::FInterpTo(Fov, 86.f + 12.f * FMath::Clamp((V - 8.f) / 26.f, 0.f, 1.f), Dt, 1.8f);
	Eye->SetWorldLocationAndRotation(Un(At), FRotator(LookPitch + Pitch, -FMath::RadiansToDegrees(Yaw) + LookYaw - FMath::RadiansToDegrees(Lean) * 0.26, -FMath::RadiansToDegrees(Lean) * FMath::Lerp(0.55, 0.85, Lie) + 0.35 * Buzz * FMath::PerlinNoise1D(Clock * 17.f + 9.f)));
	Eye->SetFieldOfView(Fov);
}

void AA9TwoWheel::StepBike(float Dt)
{
	A9Bike::FInput In;
	In.Pedal = Go; In.Brake = FMath::Max(Stop, Rear); In.Turn = Wrist; In.bSprint = bRun; In.Help = Aether9CVars::IsSimpleMode() ? 1.0 : Aether9CVars::IsEasyMode() ? 0.7 : 0.0;
	const int32 N = FMath::Clamp(FMath::CeilToInt32(Dt * 240.f), 1, 24);
	const double H = Dt / N;
	auto Ground = [this](double X, double Y, int& K) { return Road(X, Y, K); };
	B.Hit = 0.0;
	bool bHit = false;
	for (int32 i = 0; i < N && !bHit; ++i)
	{
		const A9Bike::FState Was = B;
		A9Bike::Step(B, In, H, Ground);
		if (i % 2) { continue; }
		const FVector Way(FMath::Cos(B.Yaw), FMath::Sin(B.Yaw), 0.0), At(B.X, B.Y, 0.0);
		if (!Fits(At + Way * 0.36) || !Fits(At - Way * 0.9)) { const double Hard = Was.V; B = Was; B.V = 0.0; bHit = true; if (Hard > 0.6) { B.Hit = 40.0 + 45.0 * Hard; B.VfKick(-0.12 * Hard); } }
	}
	if (B.V < 0.12 && In.Brake > 0.5 && Since > 0.6f)      // dururken fren: ayaklarıyla geri iter
	{
		const FVector Way(FMath::Cos(B.Yaw), FMath::Sin(B.Yaw), 0.0), To = FVector(B.X, B.Y, 0.0) - Way * 0.55 * Dt;
		if (Fits(To - Way * 1.45)) { B.X = To.X; B.Y = To.Y; B.Yaw -= 0.35 * Wrist * Dt; B.Spin -= 0.55 * Dt / A9Bike::WheelR; }
	}
	const float V = static_cast<float>(B.V), Hit = static_cast<float>(B.Hit);
	if (Hit > 17.f && Quiet <= 0.f)
	{
		const float Hard = FMath::Clamp((Hit - 12.f) / 130.f, 0.f, 1.f);
		Play(Hard > 0.12f ? TEXT("SW_BK_Vur") : TEXT("SW_BK_Tas"), 0.20f + 0.75f * FMath::Sqrt(Hard), FMath::FRandRange(0.92f, 1.08f) * (1.1f - 0.25f * Hard));
		Jolt = FMath::Max(Jolt, Hard); Quiet = 0.09f; ++Knocks;
	}
	Jolt = FMath::FInterpTo(Jolt, 0.f, Dt, 7.f);
	if (UA9Haptics* Hap = UA9Haptics::Get(this))      // bisikletin motoru yoktur: yol gidona doğrudan gelir
	{
		A9Haptic::FTelemetry T; T.Brake = static_cast<float>(In.Brake); T.Speed = V; T.Rough = V > 0.3f ? static_cast<float>(B.Buzz) * 0.22f : 0.f; T.Jolt = bHit ? 0.f : Hit / 42.f; T.Impact = bHit ? Hit / 45.f - 0.8f : 0.f; Hap->Feed(A9Haptic::Bicycle, T);
	}
	Squeeze = static_cast<float>(In.Brake);
	Pose(Dt);
	const double Yaw = B.Yaw, Sway = 0.013 * B.Effort * FMath::Sin(B.Crank) * (B.bCoast ? 0.0 : 1.0), Tilt = FMath::Sin(B.Lean * 0.86);
	const double Rise = B.Head + 0.35 * (0.5 * (B.Zf + B.Zr) - B.Head), Settle = FMath::SmoothStep(0.f, 0.7f, Since);
	const FVector Fore(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0), Left(-FMath::Sin(Yaw), FMath::Cos(Yaw), 0.0);
	const FVector At = FVector(B.X, B.Y, 0.0) + Fore * (Cyclist.X + 0.012 * B.Accel) + Left * (Tilt * (Cyclist.Z - 0.24 * Child) + Sway) + FVector(0.0, 0.0, Rise + (Cyclist.Z - 0.24 * Child) * FMath::Cos(B.Lean) + 0.09 * (1.0 - Settle) + 0.004 * FMath::Cos(2.0 * B.Crank) * B.Effort);
	const double Pitch = FMath::RadiansToDegrees(FMath::Atan2(B.Zf - B.Zr, A9Bike::Base)) * 0.6 + 0.35 * B.Accel, Buzz = FMath::Min(B.Buzz / 40.0, 0.5);
	Fov = FMath::FInterpTo(Fov, 88.f + 7.f * FMath::Clamp((V - 3.f) / 6.f, 0.f, 1.f), Dt, 1.6f);
	Eye->SetWorldLocationAndRotation(Un(At), FRotator(LookPitch + Pitch - 1.6 * Jolt + 0.35 * Buzz * FMath::PerlinNoise1D(Clock * 27.f), -FMath::RadiansToDegrees(Yaw) + LookYaw - FMath::RadiansToDegrees(B.Want) * 0.35, -FMath::RadiansToDegrees(B.Lean) * 0.52 - Sway * 45.0 + 0.5 * Jolt * FMath::PerlinNoise1D(Clock * 13.f + 5.f)));
	Eye->SetFieldOfView(Fov);
}

void AA9TwoWheel::Pose(float Dt)
{
	if (!Parts.Num()) { return; }
	int K = 0;
	double X, Y, Z, Yaw, Pitch, Lean, Lie = 0.0;
	if (bMotor)
	{
		if (!Driver)
		{
			M.F.Z = Road(M.X, M.Y, K); M.B.Z = Road(M.X - A9Moto::Base * FMath::Cos(M.Yaw), M.Y - A9Moto::Base * FMath::Sin(M.Yaw), K);
			M.Pitch = FMath::Atan2(M.F.Z - M.B.Z, A9Moto::Base); M.Heave = M.F.Z - A9Moto::Fore * M.Pitch;
			if (Fall <= 0.f) { M.Lean = 0.17; M.Steer = 0.42; }      // yan ayağa yaslı, gidon sola kırık
		}
		X = M.X; Y = M.Y; Yaw = M.Yaw; Pitch = M.Pitch; Lean = M.Lean; Z = M.Heave + A9Moto::Fore * M.Pitch; Lie = FMath::Max(FMath::Abs(Lean) - 0.95, 0.0) * 0.42;
	}
	else
	{
		if (!Driver) { B.Zf = Road(B.X, B.Y, K); B.Zr = Road(B.X - A9Bike::Base * FMath::Cos(B.Yaw), B.Y - A9Bike::Base * FMath::Sin(B.Yaw), K); B.Lean = 0.085; B.Steer = 0.32; B.Buzz = 0.0; }
		X = B.X; Y = B.Y; Z = B.Zf; Yaw = B.Yaw; Pitch = FMath::Atan2(B.Zf - B.Zr, A9Bike::Base); Lean = B.Lean;
	}
	SetActorLocationAndRotation(Un(FVector(X, Y, Z)), FRotator(0.0, -FMath::RadiansToDegrees(Yaw), 0.0), false, nullptr, ETeleportType::TeleportPhysics);
	if (!Driver)
	{
		FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Park), false, this);
		bParked = GetWorld()->LineTraceSingleByChannel(H, GetActorLocation() + FVector(0, 0, 60), GetActorLocation() - FVector(0, 0, 120), ECC_Visibility, Q);
	}
	Parts[0]->SetRelativeLocationAndRotation(FVector(0.0, 0.0, Lie * 100.0), FRotator(FMath::RadiansToDegrees(Pitch), 0.0, 0.0).Quaternion() * FRotator(0.0, 0.0, -FMath::RadiansToDegrees(Lean)).Quaternion());
	auto Turned = [](double Spin) { return FRotator(-FMath::RadiansToDegrees(FMath::Fmod(Spin, 2.0 * UE_DOUBLE_PI)), 0.0, 0.0); };
	if (bMotor)
	{
		const double Zb = M.Heave - A9Moto::Back * M.Pitch, Shake = FMath::Min(M.Buzz, 120.0) * 0.00012 * FMath::PerlinNoise1D(Clock * 27.f);
		Parts[MFork]->SetRelativeRotation(FQuat(Un(SteerAxis).GetSafeNormal(), -(M.Steer + Shake)));
		const double Dive = FMath::Clamp(M.F.Z - Z, -0.10, 0.15) / SteerAxis.Z, Sag = FMath::Clamp(M.B.Z - Zb, -0.09, 0.11);
		Parts[MSlider]->SetRelativeLocation(Un(FrontAxle - Yoke) + Un(SteerAxis) * Dive);
		Parts[MSwing]->SetRelativeRotation(FRotator(-FMath::RadiansToDegrees(FMath::Asin(Sag / 0.353)), 0.0, 0.0));
		Parts[MFront]->SetRelativeRotation(Turned(M.F.Spin)); Parts[MBack]->SetRelativeRotation(Turned(M.B.Spin));
		Parts[MStand]->SetRelativeRotation(FRotator(Driver || Fall > 0.f ? 78.0 : 0.0, 0.0, 0.0));
		Needle = Driver ? FMath::FInterpTo(Needle, static_cast<float>(-135.0 + 270.0 * FMath::Clamp(M.F.Omega * A9Moto::WheelR * 2.23694 / 120.0, 0.0, 1.0)), Dt, 7.f) : -135.f;
		Parts[MNeedle]->SetRelativeRotation(FQuat(FRotator(SpeedoTilt, 0.0, 0.0)) * FQuat(FRotator(0.0, 0.0, Needle)));
	}
	else
	{
		const double Shake = FMath::Min(B.Buzz, 30.0) * 0.00035 * FMath::PerlinNoise1D(Clock * 31.f), Foot = FMath::RadiansToDegrees(FMath::Fmod(B.Crank, 2.0 * UE_DOUBLE_PI));
		Parts[BFork]->SetRelativeRotation(FQuat(Un(HeadAxis).GetSafeNormal(), -(B.Steer + Shake)));
		Parts[BFront]->SetRelativeRotation(Turned(B.Spin)); Parts[BBack]->SetRelativeRotation(Turned(B.Spin));
		Parts[BCrank]->SetRelativeRotation(FRotator(-Foot, 0.0, 0.0));
		for (int32 i = 0; i < 2; ++i) { const double S = i ? -1.0 : 1.0; Parts[BPedalL + i]->SetRelativeLocationAndRotation(FVector(0.0, S * PedalOut, -S * PedalR) * 100.0, FRotator(Foot, 0.0, 0.0)); }
		Needle = FMath::FInterpTo(Needle, static_cast<float>(-135.0 + 270.0 * FMath::Min(B.V * 2.23694 / 30.0, 1.0)), Dt, 6.f);
		Parts[BNeedle]->SetRelativeRotation(FQuat(FRotator(DialTilt, 0.0, 0.0)) * FQuat(FRotator(0.0, 0.0, Needle)));
	}
	if (Driver) { Hands(Squeeze); }
}

void AA9TwoWheel::Hands(float Brake)
{
	const USceneComponent* Fork = Parts[bMotor ? static_cast<int32>(MFork) : static_cast<int32>(BFork)]; const FTransform T = Fork->GetComponentTransform();
	const FQuat Trunk = Parts[0]->GetComponentQuat();      // omuzlar gövdeyle döner, bakışla değil
	for (int32 s = 0; s < 2; ++s)
	{
		if (!Hand[s]) { continue; }
		const double S = s ? -1.0 : 1.0;      // Unreal'de sağ +Y
		FTransform D[FA9HandRig::Bones];
		FA9HandRig::Solve(Fist(bMotor && s ? static_cast<float>(1.0 - M.Clutch) * 0.6f : Brake), s == 1, D);      // motosiklette sol el debriyajdır
		const FVector Bar = (bMotor ? FVector(-0.614, 0.731 * S, -0.297) : FVector(-0.726, 0.684 * S, -0.067)).GetSafeNormal();
		const FVector Grip = bMotor ? FVector(Grips.X - Yoke.X, Grips.Y * S, Grips.Z - Yoke.Z) * 100.0 : FVector(GripAt.X - Pivot.X, GripOut * S, GripAt.Z - Pivot.Z) * 100.0;
		const FVector Shoulder = T.InverseTransformPosition(Eye->GetComponentLocation() + Trunk.RotateVector(FVector(-3.0, 19.0 * S, -27.0)));
		// Kol iki kemiktir: omuz ve gidon belli, dirsek aşağı ve biraz dışarı düşer. El, ön kolun geldiği yönden tutar.
		FVector From = (Grip - Shoulder - FVector(10.0, 14.0 * S, -26.0)).GetSafeNormal(), Cuff = Grip, Elbow = Shoulder; FQuat Q = FQuat::Identity;
		for (int32 n = 0; n < 4; ++n)
		{
			Q = GripFrame(Bar, From, s == 1); if (bMotor && !s) { Q = FQuat(Bar, -0.42 * Gas) * Q; }      // sağ bilek gazı açınca aşağı düşer
			Cuff = Grip - Q.RotateVector(HoldAt);
			const FVector Way = Cuff - Shoulder; const double Far = FMath::Clamp(Way.Size(), 8.0, UpperArm + ForeArm - 0.4); const FVector U = Way.GetSafeNormal();
			const double Along = (UpperArm * UpperArm - ForeArm * ForeArm + Far * Far) / (2.0 * Far), Out = FMath::Sqrt(FMath::Max(UpperArm * UpperArm - Along * Along, 0.0)); const FVector Drop(-0.35, -0.30 * S, -1.0);      // geriye kıvrık gidonda dirsek gövdeye yakın durur
			Elbow = Shoulder + U * Along + (Drop - U * FVector::DotProduct(Drop, U)).GetSafeNormal() * Out; From = (Cuff - Elbow).GetSafeNormal();
		}
		Hand[s]->SetRelativeTransform(FTransform(Q, Cuff));
		for (int32 i = 1; i < FA9HandRig::Bones; ++i) { Hand[s]->SetBoneTransformByName(FA9HandRig::BoneName(i), Bones[s][i] * D[i], EBoneSpaces::ComponentSpace); }
		if (Glove[s]) { Glove[s]->SetVectorParameterValue(TEXT("Bilek"), FLinearColor(FVector(T.TransformPosition(Cuff)))); Glove[s]->SetVectorParameterValue(TEXT("Yon"), FLinearColor(T.TransformVectorNoScale(Q.GetAxisX()))); }
		auto Lay = [](UStaticMeshComponent* C, const FVector& P0, const FVector& P1, double Long) { if (C) { const FVector W = P1 - P0; C->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromXZ(W, FVector::UpVector).ToQuat(), P0, FVector(W.Size() / Long, 1.0, 1.0))); } };
		Lay(Sleeves[s * 2], Shoulder, Elbow, UpperArm); Lay(Sleeves[s * 2 + 1], Elbow, Cuff + From * 1.2, ForeArm);
	}
}

void AA9TwoWheel::Sound(float Dt)
{
	auto Set = [&](int32 i, float Volume, float Pitch) { if (Voice.IsValidIndex(i) && Voice[i]) { Mix[i] = FMath::FInterpTo(Mix[i], Volume, Dt, 10.f); Voice[i]->SetVolumeMultiplier(FMath::Max(Mix[i], 0.001f)); Voice[i]->SetPitchMultiplier(FMath::Clamp(Pitch, 0.15f, 6.f)); } };
	if (bMotor)
	{
		const float Rpm = static_cast<float>(M.Rpm), V = static_cast<float>(FMath::Abs(M.U)), In = M.bRun ? FMath::SmoothStep(1.0f, 1.6f, Since) : 0.f;
		int32 K = 0; while (K < 2 && Rpm > MotorAt[K + 1]) { ++K; }
		const float A = FMath::Clamp((Rpm - MotorAt[K]) / (MotorAt[K + 1] - MotorAt[K]), 0.f, 1.f);
		for (int32 i = 0; i < 8; ++i) { const float S = i / 2 == K ? 1.f - A : (i / 2 == K + 1 ? A : 0.f); Set(i, In * S * (i % 2 ? Gas : 1.f - Gas), Rpm / MotorAt[i / 2]); }
		const bool bLoose = M.B.Kind == A9Bike::Gravel || M.B.Kind == A9Bike::Sand, bGrass = M.B.Kind == A9Bike::Grass, bHard = !bLoose && !bGrass;
		const float Slip = FMath::Clamp(FMath::Max(FMath::Abs(static_cast<float>(M.B.Slip)) - 0.14f, FMath::Abs(static_cast<float>(M.B.Side)) - 0.09f) * 4.f, 0.f, 1.f) * FMath::Clamp((V + 2.f * Gas - 0.6f) / 2.f, 0.f, 1.f);
		const float Roll = FMath::Clamp(V / 16.f, 0.f, 1.4f), Air = FMath::Clamp((V - 4.f) / 26.f, 0.f, 1.2f);
		Set(8, bHard ? 0.45f * Roll : 0.f, 0.55f + 0.40f * Roll); Set(9, bLoose ? 0.80f * FMath::Max(FMath::Sqrt(Roll), Slip * 0.8f) : 0.f, 0.60f + 0.40f * Roll);
		Set(10, bGrass ? 0.75f * FMath::Max(FMath::Sqrt(Roll), Slip * 0.6f) : 0.f, 0.62f + 0.38f * Roll); Set(11, 0.95f * FMath::Pow(Air, 1.5f), 0.70f + 0.55f * Air);
		Set(12, bHard ? Slip * 0.70f : 0.f, 0.92f + 0.12f * Slip); Set(13, 0.75f * static_cast<float>(M.Scrape), 0.9f + 0.2f * Roll);
		return;
	}
	const float V = static_cast<float>(B.V), Roll = FMath::Clamp(V / 7.f, 0.f, 1.4f), Air = FMath::Clamp((V - 1.5f) / 8.f, 0.f, 1.2f), Push = FMath::Clamp(static_cast<float>(B.Effort) * 2.2f, 0.f, 1.f);
	const bool bLoose = B.Kind == A9Bike::Gravel || B.Kind == A9Bike::Sand, bGrass = B.Kind == A9Bike::Grass;
	Set(0, bLoose || bGrass ? 0.f : 0.55f * Roll, 0.65f + 0.45f * Roll); Set(1, bLoose ? (B.Kind == A9Bike::Sand ? 0.45f : 0.85f) * FMath::Min(Roll * 1.8f, 1.f) : 0.f, 0.7f + 0.5f * Roll);
	Set(2, bGrass ? 0.60f * FMath::Min(Roll * 1.6f, 1.f) : 0.f, 0.75f + 0.45f * Roll); Set(3, 0.75f * Air * Air, 0.75f + 0.5f * Air);
	Set(4, Push * 0.34f * FMath::Min(V, 1.f), FMath::Clamp(V / 5.f, 0.35f, 1.8f)); Set(5, B.bCoast && V > 0.5f ? 0.40f : 0.f, V / 4.2f); Set(6, Squeeze > 0.1f && V > 0.4f ? 0.30f * Squeeze : 0.f, 0.85f + 0.05f * V);
}

FString AA9TwoWheel::Report() const
{
	const FVector P = GetActorLocation() * 0.01;
	return FString::Printf(TEXT("%s yer %.2f %.2f %.2f yon %.1f hiz %.2f yatma %.1f vites %d devir %.0f zemin %d dusme %.1f"), bMotor ? TEXT("MOTOSIKLET") : TEXT("BISIKLET"), P.X, P.Y, P.Z, GetActorRotation().Yaw, bMotor ? M.U : B.V, FMath::RadiansToDegrees(bMotor ? M.Lean : B.Lean), M.Gear, M.Rpm, bMotor ? M.F.Kind : B.Kind, Fall);
}
