// CockpitGauge.cpp

#include "Cockpit/CockpitGauge.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Spacecraft/SpacecraftActor.h"

ACockpitGauge::ACockpitGauge()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;

	GaugeRoot = CreateDefaultSubobject<USceneComponent>(TEXT("GaugeRoot"));
	GaugeRoot->SetMobility(EComponentMobility::Movable);
	SetRootComponent(GaugeRoot);

	FaceMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FaceMesh"));
	FaceMesh->SetupAttachment(GaugeRoot);
	FaceMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	FaceMesh->SetGenerateOverlapEvents(false);

	IndicatorMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("IndicatorMesh"));
	IndicatorMesh->SetupAttachment(GaugeRoot);
	IndicatorMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	IndicatorMesh->SetGenerateOverlapEvents(false);
	IndicatorMesh->SetCastShadow(false);
}

void ACockpitGauge::BeginPlay()
{
	Super::BeginPlay();

	InitialRelativeLocation = IndicatorMesh->GetRelativeLocation();
	InitialRelativeQuat = IndicatorMesh->GetRelativeRotation().Quaternion();

	Spacecraft = ASpacecraftActor::FindOwningSpacecraft(this);
	if (Spacecraft)
	{
		Spacecraft->GetTelemetryComponent()->OnTelemetryUpdated.AddUniqueDynamic(this, &ACockpitGauge::HandleTelemetry);
		Spacecraft->GetSystemsComponent()->OnSystemsUpdated.AddUniqueDynamic(this, &ACockpitGauge::HandleSystems);

		CachedTelemetry = Spacecraft->GetTelemetryComponent()->GetTelemetry();
		CachedSystems = Spacecraft->GetSystemsComponent()->GetState();
	}
	else
	{
		UE_LOG(LogTemp, Warning, TEXT("CockpitGauge '%s': bağlı olduğu bir SpacecraftActor bulunamadı."), *GetName());
	}

	// İbre dinlenme konumunda başlar; güç gelince hedefe süzülür.
	DisplayedValue = UnpoweredValue;
	ApplyOutput(DisplayedValue);
}

void ACockpitGauge::HandleTelemetry(const FSpacecraftTelemetry& Telemetry)
{
	CachedTelemetry = Telemetry;
}

void ACockpitGauge::HandleSystems(const FShipSystemsState& State)
{
	CachedSystems = State;
}

float ACockpitGauge::ReadSourceValue(bool& bOutValid) const
{
	bOutValid = true;

	switch (Source)
	{
	case ECockpitGaugeSource::VerticalSpeed:   return CachedTelemetry.VerticalSpeed;
	case ECockpitGaugeSource::HorizontalSpeed: return CachedTelemetry.HorizontalSpeed;
	case ECockpitGaugeSource::ForwardDrift:    return CachedTelemetry.ForwardDrift;
	case ECockpitGaugeSource::LateralDrift:    return CachedTelemetry.LateralDrift;
	case ECockpitGaugeSource::RadarAltitude:
		bOutValid = CachedTelemetry.bRadarLock; // Kilit yoksa sayaç dinlenme konumuna döner
		return CachedTelemetry.RadarAltitude;
	case ECockpitGaugeSource::PitchDeg:        return CachedTelemetry.PitchDeg;
	case ECockpitGaugeSource::RollDeg:         return CachedTelemetry.RollDeg;
	case ECockpitGaugeSource::EngineThrottle:  return CachedTelemetry.MainThrottle;
	case ECockpitGaugeSource::MainFuel:        return CachedSystems.MainFuelFraction;
	case ECockpitGaugeSource::RCSFuel:         return CachedSystems.RCSFuelFraction;
	case ECockpitGaugeSource::FuelSeconds:     return CachedSystems.FuelSecondsRemaining;
	case ECockpitGaugeSource::Battery:         return CachedSystems.BatteryFraction;
	case ECockpitGaugeSource::PowerDraw:       return CachedSystems.PowerDrawWatts;
	case ECockpitGaugeSource::O2Tank:          return CachedSystems.O2TankFraction;
	case ECockpitGaugeSource::CabinO2:         return CachedSystems.CabinO2Level;
	case ECockpitGaugeSource::HullTemp:        return CachedSystems.HullTempC;
	}

	bOutValid = false;
	return 0.f;
}

void ACockpitGauge::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// Güncelleme hızı: kokpit görünürken platform ayarı (a9.Cockpit.GaugeTickHz),
	// gövde kamerasındayken (ibre ekranda değil) saniyede 4.
	const bool bCockpitVisible = !Spacecraft || Spacecraft->IsCockpitViewActive();
	const float TickHz = bCockpitVisible ? Aether9CVars::GetGaugeTickHz() : 4.f;
	const float DesiredInterval = (TickHz > 0.f) ? 1.f / TickHz : 0.f;
	if (!FMath::IsNearlyEqual(DesiredInterval, CurrentTickInterval))
	{
		CurrentTickInterval = DesiredInterval;
		SetActorTickInterval(DesiredInterval);
	}

	// ---- Hedef ----
	bool bValid = false;
	float Target = ReadSourceValue(bValid);

	const bool bPowered = !bRequiresPower || CachedSystems.bBusAPowered;
	if (!bPowered || !bValid)
	{
		Target = UnpoweredValue;
	}
	else
	{
		if (bJitterBelowThreshold && Target < JitterThreshold)
		{
			JitterTime += DeltaSeconds * JitterFrequency;
			Target += FMath::PerlinNoise1D(JitterTime) * JitterAmplitude;
		}
	}

	// Kademeli ölçek tanımlıysa ibrenin sınırları onun ilk ve son düğümüdür.
	float Low = FMath::Min(InputMin, InputMax);
	float High = FMath::Max(InputMin, InputMax);
	if (ScalePoints.Num() >= 2 && Output != ECockpitGaugeOutput::MaterialParameter)
	{
		Low = ScalePoints[0].Input;
		High = ScalePoints.Last().Input;
	}
	Target = FMath::Clamp(Target, Low, High);

	// ---- Yay-sönüm: mekanik ibre ataleti ----
	if (Stiffness <= KINDA_SMALL_NUMBER)
	{
		DisplayedValue = Target;
		Velocity = 0.f;
	}
	else
	{
		// Büyük kare sürelerinde kararlılık için alt adımlara böl.
		float Remaining = FMath::Min(DeltaSeconds, 0.1f);
		while (Remaining > 0.f)
		{
			const float Step = FMath::Min(Remaining, 1.f / 120.f);
			const float Accel = (Target - DisplayedValue) * Stiffness - Velocity * Damping;
			Velocity += Accel * Step;
			DisplayedValue += Velocity * Step;
			Remaining -= Step;
		}
	}

	// Mekanik durdurucular: ibre kadranın dışına taşamaz.
	if (DisplayedValue < Low || DisplayedValue > High)
	{
		DisplayedValue = FMath::Clamp(DisplayedValue, Low, High);
		Velocity = 0.f;
	}

	// Duran ibre için dönüşüm güncellemesi yapma: render durumu boşuna kirlenmesin.
	const float Epsilon = FMath::Max((High - Low) * 0.0002f, KINDA_SMALL_NUMBER);
	if (!FMath::IsNearlyEqual(DisplayedValue, LastAppliedValue, Epsilon))
	{
		ApplyOutput(DisplayedValue);
	}
}

float ACockpitGauge::MapToOutput(float Value) const
{
	const int32 Num = ScalePoints.Num();
	if (Num < 2)
	{
		return FMath::GetMappedRangeValueClamped(
			FVector2D(InputMin, InputMax), FVector2D(OutputMin, OutputMax), Value);
	}

	// Parçalı doğrusal: değerin düştüğü aralığı bul ve ara değer al.
	if (Value <= ScalePoints[0].Input)
	{
		return ScalePoints[0].Output;
	}
	for (int32 Index = 1; Index < Num; ++Index)
	{
		const FGaugeScalePoint& A = ScalePoints[Index - 1];
		const FGaugeScalePoint& B = ScalePoints[Index];
		if (Value <= B.Input)
		{
			const float Span = B.Input - A.Input;
			const float Alpha = (Span > KINDA_SMALL_NUMBER) ? (Value - A.Input) / Span : 0.f;
			return FMath::Lerp(A.Output, B.Output, Alpha);
		}
	}
	return ScalePoints.Last().Output;
}

void ACockpitGauge::ApplyOutput(float Value)
{
	if (!IndicatorMesh)
	{
		return;
	}

	LastAppliedValue = Value;

	if (Output == ECockpitGaugeOutput::MaterialParameter)
	{
		// Tambur sayaç: materyal ham değeri alır ve haneleri kendisi döndürür.
		if (bUseCustomPrimitiveData)
		{
			IndicatorMesh->SetCustomPrimitiveDataFloat(CustomDataIndex, Value);
		}
		else
		{
			IndicatorMesh->SetScalarParameterValueOnMaterials(MaterialParameterName, Value);
		}
		return;
	}

	const float Mapped = MapToOutput(Value);

	const FVector UnitAxis = Axis.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);

	if (Output == ECockpitGaugeOutput::Rotation)
	{
		const FQuat Delta(UnitAxis, FMath::DegreesToRadians(static_cast<double>(Mapped)));
		IndicatorMesh->SetRelativeRotation(InitialRelativeQuat * Delta);
	}
	else
	{
		const FVector Offset = InitialRelativeQuat.RotateVector(UnitAxis) * static_cast<double>(Mapped);
		IndicatorMesh->SetRelativeLocation(InitialRelativeLocation + Offset);
	}
}
