// CockpitGroundTrackGlobe.cpp

#include "Cockpit/CockpitGroundTrackGlobe.h"

#include "Components/StaticMeshComponent.h"

ACockpitGroundTrackGlobe::ACockpitGroundTrackGlobe()
{
	// Saat mekanizması: saniyede 10 adım fazlasıyla yeter.
	PrimaryActorTick.TickInterval = 0.1f;
}

void ACockpitGroundTrackGlobe::BeginPlay()
{
	Super::BeginPlay();

	if (BallMesh)
	{
		InitialBallRelativeQuat = BallMesh->GetRelativeRotation().Quaternion();
	}

	OrbitAngleDeg = InitialOrbitAngleDeg;
	EarthAngleDeg = InitialEarthAngleDeg;
	ApplyMechanism();
}

void ACockpitGroundTrackGlobe::SetMechanism(float NewOrbitAngleDeg, float NewEarthAngleDeg)
{
	OrbitAngleDeg = NewOrbitAngleDeg;
	EarthAngleDeg = NewEarthAngleDeg;
	LastAppliedOrbitAngle = TNumericLimits<float>::Max();
	ApplyMechanism();
}

void ACockpitGroundTrackGlobe::Tick(float DeltaSeconds)
{
	// FDAI'nin "uzayda sabit" davranışını bilerek atlıyoruz: yalnızca aktör tick'i.
	AActor::Tick(DeltaSeconds);

	if (!BallMesh || !IsInstrumentPowered())
	{
		return; // Motor durdu: küre kaldığı yerde bekler ve gerçeğin gerisinde kalır.
	}

	const float Scaled = DeltaSeconds * TimeScale;
	OrbitAngleDeg += 360.f * Scaled / FMath::Max(OrbitPeriodSeconds, 10.f);
	EarthAngleDeg += 360.f * Scaled / FMath::Max(EarthRotationSeconds, 10.f);

	// Gözle görülmeyecek kadar küçük değişimde mesh'e dokunma.
	if (FMath::Abs(OrbitAngleDeg - LastAppliedOrbitAngle) >= 0.02f)
	{
		ApplyMechanism();
	}
}

void ACockpitGroundTrackGlobe::ApplyMechanism()
{
	if (!BallMesh)
	{
		return;
	}

	LastAppliedOrbitAngle = OrbitAngleDeg;

	const FVector OrbitAxisN = OrbitAxis.GetSafeNormal(UE_SMALL_NUMBER, FVector::RightVector);
	const FVector PolarAxisN = PolarAxis.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);

	// Eğiklik: kutup eksenini, yörünge eksenine dik bir eksen etrafında yatır.
	FVector TiltAxis = FVector::CrossProduct(OrbitAxisN, PolarAxisN);
	if (TiltAxis.IsNearlyZero())
	{
		TiltAxis = FVector::ForwardVector;
	}
	TiltAxis.Normalize();

	const FQuat OrbitSpin(OrbitAxisN, FMath::DegreesToRadians(static_cast<double>(OrbitAngleDeg)));
	const FQuat Tilt(TiltAxis, FMath::DegreesToRadians(static_cast<double>(InclinationDeg)));
	// Dünya doğuya döner; yer izi batıya kayar (eksi işaret).
	const FQuat EarthSpin(PolarAxisN, FMath::DegreesToRadians(static_cast<double>(-EarthAngleDeg)));

	// Sıra: önce küre kendi kutbu etrafında, sonra eğiklik, en dışta yörünge dönüşü.
	BallMesh->SetRelativeRotation(InitialBallRelativeQuat * OrbitSpin * Tilt * EarthSpin);
}
