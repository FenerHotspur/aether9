// A9Airburst.cpp

#include "Defense/A9Airburst.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Player/A9RideShake.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Burst, Log, All);

namespace
{
	constexpr double EntryKm = 95.0, EntrySpeed = 17000.0, EntryAngle = 30.0, StonyDensity = 2600.0;
	constexpr double DomeCm = 1.5e6;               // çizim uzaklığı; açılar korunur
	TAutoConsoleVariable<float> CVarBurstLux(TEXT("a9.BolitIsik"), 220000.f, TEXT("Hava patlamasının tepe ışığı (yönlü ışık şiddeti)."));

	FAutoConsoleCommandWithWorldAndArgs CmdBurst(TEXT("a9.Bolit"), TEXT("Hava patlaması: basla [km] [çap m] | sok | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9AirburstSubsystem* B = World ? World->GetSubsystem<UA9AirburstSubsystem>() : nullptr;
			const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			if (!B || !PC || !PC->PlayerCameraManager) { return; }
			if (Args.Num() && Args[0] == TEXT("basla"))
			{
				B->Begin(PC->PlayerCameraManager->GetCameraRotation().Yaw, Args.Num() > 1 ? FCString::Atod(*Args[1]) : 24.0, Args.Num() > 2 ? FCString::Atod(*Args[2]) : 35.0);
			}
			else if (Args.Num() && Args[0] == TEXT("sok")) { B->SkipToShock(); }
			UE_LOG(LogA9Burst, Display, TEXT("[A9] BOLIT %s"), *B->DebugText());
		}));
}

bool UA9AirburstSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}

bool UA9AirburstSubsystem::Begin(double Yaw, double GroundKm, double DiameterM)
{
	Clear();
	Burst = A9Defense::Enter(DiameterM, StonyDensity, EntrySpeed, EntryAngle);
	if (!Burst.bBursts || !Build()) { UE_LOG(LogA9Burst, Warning, TEXT("[A9] BOLIT başlamadı: havada patlamıyor ya da varlık eksik")); return false; }
	const FVector Away = FRotator(0.0, Yaw, 0.0).Vector(), Side = FRotator(0.0, Yaw + 90.0, 0.0).Vector();
	To = Away * GroundKm + FVector(0, 0, Burst.BurstKm);
	// Yol: yandan ve biraz arkadan gelir; yatayla 30 derece iner.
	const double Down = EntryKm - Burst.BurstKm, Flat = Down / FMath::Tan(FMath::DegreesToRadians(EntryAngle));
	From = To + (Side * 0.62 + Away * 0.78).GetSafeNormal() * Flat + FVector(0, 0, Down);
	FallTime = FVector::Dist(From, To) * 1000.0 / EntrySpeed;
	Delay = A9Defense::ShockDelay(Burst.BurstKm, GroundKm);
	Press = A9Defense::Overpressure(Burst.Kilotons, Burst.BurstKm, GroundKm);
	bOn = true;
	UE_LOG(LogA9Burst, Display, TEXT("[A9] BOLIT başladı: %s"), *DebugText());
	return true;
}

FString UA9AirburstSubsystem::DebugText() const
{
	return FString::Printf(TEXT("%d yaş %.1f s, patlama %.1f km yüksekte %.0f kt, düşüş %.1f s, dalga %.0f s sonra %.1f kPa, kalan %.0f s"), bOn, Age, Burst.BurstKm, Burst.Kilotons, FallTime, Delay, Press, ShockIn());
}

bool UA9AirburstSubsystem::Build()
{
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Goktasi.M_TZ_Goktasi"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Plane || !M) { return false; }
	Actor = GetWorld()->SpawnActor<AActor>();
	USceneComponent* Base = NewObject<USceneComponent>(Actor);
	Actor->SetRootComponent(Base);
	Base->RegisterComponent();
	StreakMID = UMaterialInstanceDynamic::Create(M, Actor);
	BallMID = UMaterialInstanceDynamic::Create(M, Actor);
	StreakMID->SetScalarParameterValue(TEXT("Cizgi"), 1.f);
	BallMID->SetScalarParameterValue(TEXT("Cizgi"), 0.f);
	Streak = NewObject<UStaticMeshComponent>(Actor);
	Ball = NewObject<UStaticMeshComponent>(Actor);
	for (UStaticMeshComponent* C : { Streak.Get(), Ball.Get() })
	{
		C->SetStaticMesh(Plane);
		C->SetMaterial(0, C == Streak.Get() ? StreakMID.Get() : BallMID.Get());
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetupAttachment(Base);
		C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
		C->SetBoundsScale(20.f);
		C->SetVisibility(false);
		C->RegisterComponent();
	}
	// İkinci güneş: gölgeler ışıkla birlikte yürür. Birkaç saniye yaşar, yakın alanda gölge atar.
	Light = NewObject<UDirectionalLightComponent>(Actor);
	Light->SetMobility(EComponentMobility::Movable);
	Light->SetupAttachment(Base);
	Light->SetIntensity(0.f);
	Light->SetLightColor(FLinearColor(1.f, 0.95f, 0.86f));
	Light->SetAtmosphereSunLight(false);
	Light->DynamicShadowDistanceMovableLight = 9000.f;
	Light->DynamicShadowCascades = 2;
	Light->SetVisibility(false);
	Light->RegisterComponent();
	return true;
}

void UA9AirburstSubsystem::Clear()
{
	if (Actor) { Actor->Destroy(); }
	Actor = nullptr; Streak = nullptr; Ball = nullptr; StreakMID = nullptr; BallMID = nullptr; Light = nullptr;
	bOn = bHit = bSaid = bTen = bClear = false;
	Age = 0.0;
	EndLine = TEXT("PS_Clear");
}

void UA9AirburstSubsystem::Say(const TCHAR* Line) const
{
	if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, true); }
}

void UA9AirburstSubsystem::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bOn) { return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager || !Actor) { return; }
	Age += Dt;
	const FVector Eye = PC->PlayerCameraManager->GetCameraLocation();
	const double K = FMath::Clamp(Age / FallTime, 0.0, 1.0), After = Age - FallTime;
	const FVector Head = FMath::Lerp(From, To, K), Dir = Head.GetSafeNormal(), Path = (To - From).GetSafeNormal();
	const double Fit = DomeCm / Head.Size();
	// Parlaklık hava yoğunluğuyla (yükseklikle üstel) artar; parçalanınca enerjinin çoğu ilk birkaç saniyede boşalır (Çelyabinsk'te de parlama birkaç saniye sürdü; Güneş'ten parlaktı).
	const double Rise = FMath::Exp((Burst.BurstKm - Head.Z) / 8.0), Flicker = 0.88 + 0.12 * FMath::PerlinNoise1D(static_cast<float>(Age * 19.0));
	const double Shine = After < 0.0 ? 0.42 * Rise * Flicker : FMath::Max(FMath::Exp(-After * 0.7), 0.05 * FMath::Exp(-After * 0.16));
	const bool bLit = After < 26.0;
	Light->SetVisibility(Shine > 0.004 && bLit);
	Light->SetIntensity(static_cast<float>(CVarBurstLux.GetValueOnGameThread() * Shine));
	Light->SetWorldRotation((-Dir).Rotation());
	Streak->SetVisibility(bLit && K > 0.02);
	Ball->SetVisibility(bLit && Rise > 0.05);
	if (bLit)
	{
		const double Long = FMath::Clamp(FVector::Dist(From, Head), 2.0, 60.0), Wide = 5.0;
		const FVector Across = (Path - Dir * FVector::DotProduct(Path, Dir)).GetSafeNormal();
		const double Seen = FMath::Max(Long * FVector::VectorPlaneProject(Path, Dir).Size(), Wide);
		Streak->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXZ(Across, -Dir).ToQuat(), Eye + Dir * DomeCm - Across * Seen * 0.4 * Fit, FVector(Seen * Fit * 0.01, Wide * Fit * 0.01, 1.0)));
		StreakMID->SetScalarParameterValue(TEXT("Oran"), static_cast<float>(Seen / Wide));
		StreakMID->SetScalarParameterValue(TEXT("Guc"), static_cast<float>(FMath::Clamp(Shine, 0.02, 1.0) * 14.0));
		const double Size = 3.0 + 17.0 * FMath::Min(Shine, 1.0);
		Ball->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZX(-Dir, FVector::UpVector).ToQuat(), Eye + Dir * DomeCm * 0.99, FVector(Size * Fit * 0.01, Size * Fit * 0.01, 1.0)));
		BallMID->SetScalarParameterValue(TEXT("Guc"), static_cast<float>(Shine * 16.0));
	}
	const double Left = ShockIn();
	if (!bSaid && After > 4.0) { bSaid = true; Say(TEXT("PS_Flash")); }
	if (!bTen && !bHit && After > 0.0 && Left < 10.5) { bTen = true; Say(TEXT("PS_Ten")); }
	if (!bHit && After >= Delay)
	{
		bHit = true;
		const float Hard = static_cast<float>(FMath::Clamp(Press / 5.0, 0.15, 1.4));
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_PS_Sok.SW_PS_Sok"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, S, FMath::Min(Hard, 1.f)); }
		if (UA9RideShake* R = UA9RideShake::Get(PC)) { R->Kick(0.9f * Hard); }
		OnShock.Broadcast(-FVector(To.X, To.Y, 0.0).GetSafeNormal(), Press);
		UE_LOG(LogA9Burst, Display, TEXT("[A9] BOLIT dalga geldi: patlamadan %.1f s sonra, %.1f kPa"), After, Press);
	}
	if (bHit && !bClear && After > Delay + 12.0) { bClear = true; Say(EndLine); }
	if (After > Delay + 20.0) { Clear(); }
}
