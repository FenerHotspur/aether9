// SpacecraftTelemetryComponent.h
// Uçuş verilerini hesaplar ve kokpit göstergelerine delegate ile yayınlar.
//
// İki yayın hızı vardır:
//  - OnTelemetryUpdated      : her karede. Analog ibreler bununla sürülür.
//  - OnTelemetryDigitalTick  : DigitalRefreshHz hızında. CRT / nixie sayaçlar bununla
//                              güncellenir; dönemin donanımı gibi adım adım değişir.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/EngineTypes.h"
#include "SpacecraftTelemetryComponent.generated.h"

class UPrimitiveComponent;
class USpacecraftFlightComponent;

USTRUCT(BlueprintType)
struct FSpacecraftTelemetry
{
	GENERATED_BODY()

	/** m/s. Pozitif = yükseliyor, negatif = alçalıyor. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float VerticalSpeed = 0.f;

	/** m/s. Yüzeye paralel toplam hız. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float HorizontalSpeed = 0.f;

	/** m/s. Aracın burun yönüne göre ileri (+) / geri (−) kayma. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float ForwardDrift = 0.f;

	/** m/s. Sağa (+) / sola (−) kayma. Çapraz ibreli gösterge için. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float LateralDrift = 0.f;

	/** m. İniş ayaklarından yüzeye mesafe. Kilit yoksa son geçerli değer. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float RadarAltitude = 0.f;

	/** Radar yüzeyi görüyor ve enerjili mi? */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	bool bRadarLock = false;

	/**
	 * m. GERÇEK ayak-yüzey mesafesi (fiziksel; radar arızalarından etkilenmez). Pilot göremez:
	 * yalnızca temas sondası ve test araçları kullanır. Yüzey yoksa -1.
	 */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float TrueAltitude = -1.f;

	/** Derece. Burun yukarı (+). */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float PitchDeg = 0.f;

	/** Derece. Sağa yatış (+). */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float RollDeg = 0.f;

	/** Derece. Dikeyden toplam sapma. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float TiltDeg = 0.f;

	/** 0..1. Motorun gerçek gazı. */
	UPROPERTY(BlueprintReadOnly, Category = "Telemetry")
	float MainThrottle = 0.f;
};

/** İniş radarı arıza modları. */
UENUM(BlueprintType)
enum class ERadarFault : uint8
{
	None,
	/** Kilit aralıklı kopar; ölçüm son geçerli değerde donar. */
	Dropout,
	/** Ölçüm sabit ofsetle kayar: arıza anındaki irtifanın Magnitude katı (ör. 0.25 = +%25). */
	Bias,
	/** Rastgele sıçramalar (Magnitude: en büyük göreli hata). */
	Noise,
	/** Tam kilit kaybı (anten / sinyal). */
	Loss
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnTelemetryUpdated, const FSpacecraftTelemetry&, Telemetry);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnRadarLockChanged, bool, bHasLock);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API USpacecraftTelemetryComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	/** cm: araç merkezinden ayak tabanına. */
	double GetFootpadOffsetCm() const { return static_cast<double>(RadarOriginToFootpadCm); }

	USpacecraftTelemetryComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UFUNCTION(BlueprintPure, Category = "Telemetry")
	const FSpacecraftTelemetry& GetTelemetry() const { return Telemetry; }

	/**
	 * Aracın tam altındaki yüzey noktası ve normali (dünya uzayı). Toz efekti bunu kullanır.
	 * Radar şalterinden bağımsızdır; yüzey menzil dışındaysa false döner.
	 */
	UFUNCTION(BlueprintPure, Category = "Telemetry")
	bool GetSurfacePoint(FVector& OutLocation, FVector& OutNormal, float& OutDistanceMeters) const;

	/** Alt sistemler belirler: güç + radar şalteri. */
	UFUNCTION(BlueprintCallable, Category = "Telemetry")
	void SetRadarPowered(bool bPowered) { bRadarPowered = bPowered; }
	bool IsRadarPowered() const { return bRadarPowered; }

	/** Radar arızası enjekte eder. Duration <= 0: kalıcı (ClearRadarFault'a kadar). */
	UFUNCTION(BlueprintCallable, Category = "Telemetry|Radar")
	void SetRadarFault(ERadarFault Fault, float Magnitude = 0.25f, float DurationSeconds = 0.f);

	UFUNCTION(BlueprintCallable, Category = "Telemetry|Radar")
	void ClearRadarFault() { SetRadarFault(ERadarFault::None); }

	UFUNCTION(BlueprintPure, Category = "Telemetry|Radar")
	ERadarFault GetRadarFault() const { return RadarFault; }

	/**
	 * Yörünge yaklaşması (O1): araç sahnede sabit tutulurken irtifa ve hızlar yörünge modelinden gelir.
	 * Açıkken göstergeler, DSKY ve ses bu değerleri görür; kapanınca gerçek fizik değerlerine dönülür.
	 */
	UFUNCTION(BlueprintCallable, Category = "Telemetry|Orbit")
	void SetOrbitOverride(bool bActive, float AltitudeM = 0.f, float VerticalSpeedMs = 0.f, float HorizontalSpeedMs = 0.f);

	UFUNCTION(BlueprintPure, Category = "Telemetry|Orbit")
	bool IsOrbitOverrideActive() const { return bOrbitOverride; }

	/** Her karede (analog ibreler). */
	UPROPERTY(BlueprintAssignable, Category = "Telemetry")
	FOnTelemetryUpdated OnTelemetryUpdated;

	/** DigitalRefreshHz hızında (CRT / sayısal göstergeler). */
	UPROPERTY(BlueprintAssignable, Category = "Telemetry")
	FOnTelemetryUpdated OnTelemetryDigitalTick;

	UPROPERTY(BlueprintAssignable, Category = "Telemetry")
	FOnRadarLockChanged OnRadarLockChanged;

protected:
	virtual void BeginPlay() override;

	/** cm. Radarın en uzak menzili (varsayılan 15 km). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Telemetry|Radar", meta = (ClampMin = "100.0"))
	double MaxRadarRangeCm = 1500000.0;

	/** cm. Aktör orijininden iniş ayaklarının tabanına mesafe. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Telemetry|Radar", meta = (ClampMin = "0.0"))
	float RadarOriginToFootpadCm = 250.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Telemetry|Radar")
	TEnumAsByte<ECollisionChannel> RadarTraceChannel = ECC_Visibility;

	/** Sayısal göstergelerin yenilenme hızı (Hz). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Telemetry", meta = (ClampMin = "0.5", ClampMax = "60.0"))
	float DigitalRefreshHz = 5.f;

private:
	void UpdateRadar(const FVector& Origin, const FVector& Down);

	UPROPERTY(Transient)
	TObjectPtr<UPrimitiveComponent> Body;

	UPROPERTY(Transient)
	TObjectPtr<USpacecraftFlightComponent> Flight;

	UPROPERTY(Transient)
	TArray<TObjectPtr<AActor>> RadarIgnoredActors;

	FSpacecraftTelemetry Telemetry;

	bool bRadarPowered = true;

	// Yörünge yaklaşması (O1)
	bool bOrbitOverride = false;
	float OrbitAltitudeM = 0.f;
	float OrbitVerticalSpeed = 0.f;
	float OrbitHorizontalSpeed = 0.f;

	// Radar arızası
	ERadarFault RadarFault = ERadarFault::None;
	float RadarFaultMagnitude = 0.f;
	float RadarFaultRemaining = 0.f;
	float DropoutTimer = 0.f;
	bool bDropoutGap = false;
	float NoiseHoldTimer = 0.f;
	float NoiseFactor = 0.f;
	double BiasOffsetCm = 0.0;
	FRandomStream FaultRng;

	// Radar gücünden bağımsız yüzey izi (VFX için)
	bool bSurfaceHit = false;
	FVector SurfaceLocation = FVector::ZeroVector;
	FVector SurfaceNormal = FVector::UpVector;
	double SurfaceDistanceCm = 0.0;
	bool bIgnoreListBuilt = false;
	float DigitalAccumulator = 0.f;
};
