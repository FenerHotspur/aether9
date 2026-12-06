// SpacecraftTelemetryComponent.cpp

#include "Spacecraft/SpacecraftTelemetryComponent.h"

#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"

USpacecraftTelemetryComponent::USpacecraftTelemetryComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics; // Bu karenin fizik sonucunu oku
}

void USpacecraftTelemetryComponent::BeginPlay()
{
	Super::BeginPlay();

	if (AActor* Owner = GetOwner())
	{
		Body = Cast<UPrimitiveComponent>(Owner->GetRootComponent());
		Flight = Owner->FindComponentByClass<USpacecraftFlightComponent>();
	}
}

void USpacecraftTelemetryComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!Body)
	{
		return;
	}

	// Radar ışını araca bağlı aktörleri (şalterler, pilot) görmezden gelir.
	// İlk karede kurulur; o ana kadar tüm bağlamalar tamamlanmış olur.
	if (!bIgnoreListBuilt)
	{
		TArray<AActor*> Attached;
		GetOwner()->GetAttachedActors(Attached, /*bResetArray*/ true, /*bRecursivelyIncludeAttachedActors*/ true);
		RadarIgnoredActors.Reset();
		RadarIgnoredActors.Append(Attached);
		bIgnoreListBuilt = true;
	}

	const FTransform BodyTransform = Body->GetComponentTransform();
	const FVector Forward = BodyTransform.GetUnitAxis(EAxis::X);
	const FVector CraftUp = BodyTransform.GetUnitAxis(EAxis::Z);

	// "Aşağı": yerçekimi varsa yerçekimi yönü, yoksa (yörünge) aracın tabanı.
	const bool bHasGravity = Flight && Flight->HasGravity();
	const FVector Down = bHasGravity ? Flight->GetGravityDirection() : -CraftUp;
	const FVector Up = -Down;

	// ---- Hızlar (cm/s -> m/s) ----
	const FVector Velocity = Body->GetPhysicsLinearVelocity();
	const double VerticalCm = FVector::DotProduct(Velocity, Up);
	const FVector HorizontalVelocity = Velocity - Up * VerticalCm;

	Telemetry.VerticalSpeed = static_cast<float>(VerticalCm * 0.01);
	Telemetry.HorizontalSpeed = static_cast<float>(HorizontalVelocity.Size() * 0.01);

	// Kaymayı aracın burun yönüne göre ayrıştır (yatay düzleme izdüşüm).
	const FVector ForwardFlat = (Forward - Up * FVector::DotProduct(Forward, Up)).GetSafeNormal();
	if (!ForwardFlat.IsNearlyZero())
	{
		const FVector RightFlat = FVector::CrossProduct(Up, ForwardFlat);
		Telemetry.ForwardDrift = static_cast<float>(FVector::DotProduct(HorizontalVelocity, ForwardFlat) * 0.01);
		Telemetry.LateralDrift = static_cast<float>(FVector::DotProduct(HorizontalVelocity, RightFlat) * 0.01);
	}
	else
	{
		// Burun tam dikey: yön tanımsız.
		Telemetry.ForwardDrift = 0.f;
		Telemetry.LateralDrift = 0.f;
	}

	// ---- Yönelim ----
	const FVector Right = BodyTransform.GetUnitAxis(EAxis::Y);
	Telemetry.PitchDeg = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(static_cast<float>(FVector::DotProduct(Forward, Up)), -1.f, 1.f)));
	Telemetry.RollDeg = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(static_cast<float>(-FVector::DotProduct(Right, Up)), -1.f, 1.f)));
	Telemetry.TiltDeg = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(static_cast<float>(FVector::DotProduct(CraftUp, Up)), -1.f, 1.f)));

	Telemetry.MainThrottle = Flight ? Flight->GetActualThrottle() : 0.f;

	// ---- Radar ----
	if (RadarFault != ERadarFault::None && RadarFaultRemaining > 0.f)
	{
		RadarFaultRemaining -= DeltaTime;
		if (RadarFaultRemaining <= 0.f)
		{
			RadarFault = ERadarFault::None;
		}
	}
	DropoutTimer -= DeltaTime;
	if (DropoutTimer <= 0.f)
	{
		// Kesinti: 0.4–2.5 sn boşluk, 0.5–3 sn veri.
		bDropoutGap = !bDropoutGap;
		DropoutTimer = bDropoutGap ? FaultRng.FRandRange(0.4f, 2.5f) : FaultRng.FRandRange(0.5f, 3.f);
	}
	NoiseHoldTimer -= DeltaTime;
	if (NoiseHoldTimer <= 0.f)
	{
		NoiseHoldTimer = FaultRng.FRandRange(0.3f, 1.2f);
		// Çoğu örnek küçük hata, arada büyük sıçrama.
		NoiseFactor = (FaultRng.FRand() < 0.35f ? FaultRng.FRandRange(-1.f, 1.f) : FaultRng.FRandRange(-0.08f, 0.08f));
	}
	UpdateRadar(BodyTransform.GetLocation(), Down);

	// Yörünge yaklaşması: araç sahnede sabit, sayılar yörünge modelinden (bkz. A9StoryLoopSubsystem).
	if (bOrbitOverride)
	{
		Telemetry.VerticalSpeed = OrbitVerticalSpeed;
		Telemetry.HorizontalSpeed = OrbitHorizontalSpeed;
		Telemetry.ForwardDrift = OrbitHorizontalSpeed;
		Telemetry.LateralDrift = 0.f;
		Telemetry.TrueAltitude = OrbitAltitudeM;
		if (bRadarPowered)
		{
			Telemetry.RadarAltitude = OrbitAltitudeM;
		}
	}

	// ---- Yayın ----
	OnTelemetryUpdated.Broadcast(Telemetry);

	DigitalAccumulator += DeltaTime;
	const float DigitalInterval = 1.f / FMath::Max(DigitalRefreshHz, 0.5f);
	if (DigitalAccumulator >= DigitalInterval)
	{
		DigitalAccumulator = FMath::Fmod(DigitalAccumulator, DigitalInterval);
		OnTelemetryDigitalTick.Broadcast(Telemetry);
	}
}

void USpacecraftTelemetryComponent::UpdateRadar(const FVector& Origin, const FVector& Down)
{
	bool bNewLock = false;
	bSurfaceHit = false;
	Telemetry.TrueAltitude = -1.f;

	if (UWorld* World = GetWorld())
	{
		// Uç noktalar FVector (double): 15 km'lik ışın LWC ile hassasiyet kaybetmez.
		const FVector End = Origin + Down * MaxRadarRangeCm;

		FCollisionQueryParams Params(SCENE_QUERY_STAT(SpacecraftRadar), /*bTraceComplex*/ false, GetOwner());
		for (AActor* Ignored : RadarIgnoredActors)
		{
			if (Ignored)
			{
				Params.AddIgnoredActor(Ignored);
			}
		}

		FHitResult Hit;
		if (World->LineTraceSingleByChannel(Hit, Origin, End, RadarTraceChannel, Params))
		{
			// Yüzey izi her zaman tutulur (toz efekti radar şalterine bağlı değildir).
			bSurfaceHit = true;
			SurfaceLocation = Hit.ImpactPoint;
			SurfaceNormal = Hit.ImpactNormal;
			SurfaceDistanceCm = FMath::Max(static_cast<double>(Hit.Distance) - RadarOriginToFootpadCm, 0.0);
			Telemetry.TrueAltitude = static_cast<float>(SurfaceDistanceCm * 0.01);

			// Gösterge değeri yalnızca radar enerjiliyken ve arıza izin verdikçe güncellenir.
			if (bRadarPowered)
			{
				double Measured = SurfaceDistanceCm;
				bNewLock = true;
				switch (RadarFault)
				{
				case ERadarFault::Dropout:
					bNewLock = !bDropoutGap;
					break;
				case ERadarFault::Loss:
					bNewLock = false;
					break;
				case ERadarFault::Bias:
					if (BiasOffsetCm == 0.0)
					{
						BiasOffsetCm = SurfaceDistanceCm * static_cast<double>(RadarFaultMagnitude);
					}
					Measured = FMath::Max(Measured + BiasOffsetCm, 0.0);
					break;
				case ERadarFault::Noise:
					Measured *= FMath::Max(0.0, 1.0 + static_cast<double>(NoiseFactor * RadarFaultMagnitude));
					break;
				default:
					break;
				}
				if (bNewLock)
				{
					Telemetry.RadarAltitude = static_cast<float>(Measured * 0.01);
				}
			}
		}
	}

	if (bNewLock != Telemetry.bRadarLock)
	{
		Telemetry.bRadarLock = bNewLock;
		OnRadarLockChanged.Broadcast(bNewLock);
	}
}

void USpacecraftTelemetryComponent::SetRadarFault(ERadarFault Fault, float Magnitude, float DurationSeconds)
{
	RadarFault = Fault;
	RadarFaultMagnitude = Magnitude;
	RadarFaultRemaining = DurationSeconds > 0.f ? DurationSeconds : 0.f;
	DropoutTimer = 0.f;
	bDropoutGap = false;
	BiasOffsetCm = 0.0;
	if (FaultRng.GetInitialSeed() == 0)
	{
		FaultRng.Initialize(FMath::Rand());
	}
	UE_LOG(LogTemp, Log, TEXT("Aether9 radar arızası: %d (büyüklük %.2f, süre %.1f sn)"), static_cast<int32>(Fault), Magnitude, DurationSeconds);
}

void USpacecraftTelemetryComponent::SetOrbitOverride(bool bActive, float AltitudeM, float VerticalSpeedMs, float HorizontalSpeedMs)
{
	if (bOrbitOverride && !bActive)
	{
		// Kapanış anında gerçek değerlere dön: aynı karede okuyanlar (a9.Inis, hikâye) eski yörünge irtifasını görmesin.
		Telemetry.TrueAltitude = bSurfaceHit ? static_cast<float>(SurfaceDistanceCm * 0.01) : -1.f;
		if (bSurfaceHit && bRadarPowered)
		{
			Telemetry.RadarAltitude = Telemetry.TrueAltitude;
		}
		Telemetry.VerticalSpeed = 0.f;
		Telemetry.HorizontalSpeed = 0.f;
		Telemetry.ForwardDrift = 0.f;
	}
	bOrbitOverride = bActive;
	OrbitAltitudeM = AltitudeM;
	OrbitVerticalSpeed = VerticalSpeedMs;
	OrbitHorizontalSpeed = HorizontalSpeedMs;
}

bool USpacecraftTelemetryComponent::GetSurfacePoint(FVector& OutLocation, FVector& OutNormal, float& OutDistanceMeters) const
{
	OutLocation = SurfaceLocation;
	OutNormal = SurfaceNormal;
	OutDistanceMeters = static_cast<float>(SurfaceDistanceCm * 0.01);
	return bSurfaceHit;
}
