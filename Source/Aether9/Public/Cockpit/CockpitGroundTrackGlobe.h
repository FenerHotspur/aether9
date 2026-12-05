// CockpitGroundTrackGlobe.h
// Mekanik yer izi küresi (1957 kapsülü). Panele gömülü küçük bir Dünya küresi; camın
// üstündeki sabit artının altından, kapsülün o an üzerinde bulunduğu nokta geçer.
//
// FDAI'den farkı: küre uzayda sabit durmaz. Bir saat mekanizmasıyla iki eksende döner:
//   - yörünge ekseni : her yörünge turunda bir tam dönüş
//   - kutup ekseni   : Dünya'nın kendi dönüşü (yer izinin her turda batıya kayması)
// Mekanizma elektrik motoruyla sürülür: Bara A kesilince durur ve güç gelince KALDIĞI
// YERDEN devam eder; yani gösterdiği konum gerçeğin gerisinde kalır. Pilot bunu bilir.

#pragma once

#include "CoreMinimal.h"
#include "Cockpit/CockpitFDAI.h"
#include "CockpitGroundTrackGlobe.generated.h"

UCLASS(Blueprintable)
class AETHER9_API ACockpitGroundTrackGlobe : public ACockpitFDAI
{
	GENERATED_BODY()

public:
	ACockpitGroundTrackGlobe();

	virtual void Tick(float DeltaSeconds) override;

	/** Mekanizmanın gösterdiği yörünge açısı (derece, 0..360). */
	UFUNCTION(BlueprintPure, Category = "Cockpit|Globe")
	float GetOrbitAngleDeg() const { return FMath::Fmod(OrbitAngleDeg, 360.f); }

	/** Küreyi elle ayarlar (yer kontrolden gelen düzeltme, sekanslar). */
	UFUNCTION(BlueprintCallable, Category = "Cockpit|Globe")
	void SetMechanism(float NewOrbitAngleDeg, float NewEarthAngleDeg);

protected:
	virtual void BeginPlay() override;

	/** Bir yörünge turunun süresi (sn). Gerçek alçak yörünge ~5400 sn (90 dk). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe", meta = (ClampMin = "10.0"))
	float OrbitPeriodSeconds = 5400.f;

	/** Dünya'nın bir tam dönüş süresi (sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe", meta = (ClampMin = "10.0"))
	float EarthRotationSeconds = 86164.f;

	/** Mekanizma hızı çarpanı. 10 dakikalık sahnede hareketin görünmesi için 3–6 önerilir. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe", meta = (ClampMin = "0.0"))
	float TimeScale = 4.f;

	/** BallMesh'in başlangıç yerel uzayında yörünge ekseni (yörünge düzlemine dik). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe")
	FVector OrbitAxis = FVector(0.0, 1.0, 0.0);

	/** Küre mesh'inin kendi kutup ekseni (mesh uzayı). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe")
	FVector PolarAxis = FVector(0.0, 0.0, 1.0);

	/** Yörünge eğikliği (derece): kutup ekseninin yörünge eksenine göre yatıklığı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe", meta = (ClampMin = "0.0", ClampMax = "90.0"))
	float InclinationDeg = 65.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe")
	float InitialOrbitAngleDeg = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Globe")
	float InitialEarthAngleDeg = 0.f;

private:
	void ApplyMechanism();

	FQuat InitialBallRelativeQuat = FQuat::Identity;
	float OrbitAngleDeg = 0.f;
	float EarthAngleDeg = 0.f;
	float LastAppliedOrbitAngle = TNumericLimits<float>::Max();
};
