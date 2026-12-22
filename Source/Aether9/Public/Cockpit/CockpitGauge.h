// CockpitGauge.h
// Analog gösterge: ibre, dikey şerit ya da materyal sürümlü tambur sayaç.
// Etkileşilebilir DEĞİLDİR; bu yüzden BaseCockpitSwitch'ten türemez.
//
// Değer kaynağı telemetri ya da alt sistem delegelerinden gelir; ibre bir yay-sönüm
// modeliyle hedefe gider (mekanik atalet, hafif taşma). Güç kesilince ibre dinlenme
// konumuna düşer. Eşik altında titreme (ör. yakıt < %10) isteğe bağlıdır.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Spacecraft/ShipSystemsComponent.h"          // FShipSystemsState
#include "Spacecraft/SpacecraftTelemetryComponent.h"  // FSpacecraftTelemetry
#include "CockpitGauge.generated.h"

class ASpacecraftActor;
class USceneComponent;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class ECockpitGaugeSource : uint8
{
	VerticalSpeed      UMETA(DisplayName = "Vertical Speed (m/s)"),
	HorizontalSpeed    UMETA(DisplayName = "Horizontal Speed (m/s)"),
	ForwardDrift       UMETA(DisplayName = "Forward Drift (m/s)"),
	LateralDrift       UMETA(DisplayName = "Lateral Drift (m/s)"),
	RadarAltitude      UMETA(DisplayName = "Radar Altitude (m)"),
	PitchDeg           UMETA(DisplayName = "Pitch (deg)"),
	RollDeg            UMETA(DisplayName = "Roll (deg)"),
	EngineThrottle     UMETA(DisplayName = "Engine Throttle (0-1)"),
	MainFuel           UMETA(DisplayName = "Main Fuel (0-1)"),
	RCSFuel            UMETA(DisplayName = "RCS Fuel (0-1)"),
	FuelSeconds        UMETA(DisplayName = "Fuel Seconds Remaining"),
	Battery            UMETA(DisplayName = "Battery (0-1)"),
	PowerDraw          UMETA(DisplayName = "Power Draw (W)"),
	O2Tank             UMETA(DisplayName = "O2 Tank (0-1)"),
	CabinO2            UMETA(DisplayName = "Cabin O2 (0-1)"),
	HullTemp           UMETA(DisplayName = "Hull Temp (C)")
};

UENUM(BlueprintType)
enum class ECockpitGaugeOutput : uint8
{
	/** İbre: Axis etrafında OutputMin..OutputMax derece. */
	Rotation,
	/** Şerit / sürgü: Axis boyunca OutputMin..OutputMax cm. */
	Translation,
	/** Tambur sayaç vb.: IndicatorMesh materyalinde skaler parametre (ham değer yazılır). */
	MaterialParameter
};

/** Kademeli ölçeğin bir düğümü: kaynak değeri -> çıkış (derece ya da cm). */
USTRUCT(BlueprintType)
struct FGaugeScalePoint
{
	GENERATED_BODY()

	/** Kaynak değeri (ör. m/s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Gauge")
	float Input = 0.f;

	/** Bu değerde ibrenin / şeridin konumu (Rotation: derece, Translation: cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Gauge")
	float Output = 0.f;
};

UCLASS(Blueprintable)
class AETHER9_API ACockpitGauge : public AActor
{
	GENERATED_BODY()

public:
	ACockpitGauge();

	virtual void Tick(float DeltaSeconds) override;

	/** O an gösterilen (ataletli) kaynak değeri. */
	UFUNCTION(BlueprintPure, Category = "Cockpit|Gauge")
	float GetDisplayedValue() const { return DisplayedValue; }

	// ---- Öz-test (a9.OzTest) ----
	ECockpitGaugeSource GetSource() const { return Source; }

	/** Kaynağın kadran aralığına sıkıştırılmış anlık değeri (ibrenin varması gereken yer). */
	float GetSourceValueClamped() const
	{
		bool bValid = false;
		float V = ReadSourceValue(bValid);
		if (!bValid || (bRequiresPower && !CachedSystems.bBusAPowered)) { V = UnpoweredValue; }
		const bool bScale = ScalePoints.Num() >= 2 && Output != ECockpitGaugeOutput::MaterialParameter;
		const float Low = bScale ? ScalePoints[0].Input : FMath::Min(InputMin, InputMax);
		const float High = bScale ? ScalePoints.Last().Input : FMath::Max(InputMin, InputMax);
		return FMath::Clamp(V, Low, High);
	}

	float GetInputSpan() const { return FMath::Abs(InputMax - InputMin); }

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> GaugeRoot;

	/** Kadran yüzü, çerçeve, cam. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> FaceMesh;

	/** İbre, şerit ya da tambur. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> IndicatorMesh;

	// ---- Kaynak ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	ECockpitGaugeSource Source = ECockpitGaugeSource::VerticalSpeed;

	/** Kadranın gösterebildiği en küçük / en büyük kaynak değeri. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	float InputMin = -30.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	float InputMax = 30.f;

	// ---- Çıkış ----
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	ECockpitGaugeOutput Output = ECockpitGaugeOutput::Rotation;

	/** InputMin'e karşılık gelen açı (derece) ya da öteleme (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	float OutputMin = -135.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	float OutputMax = 135.f;

	/**
	 * Kademeli (doğrusal olmayan) ölçek. Doluysa InputMin/Max -> OutputMin/Max doğrusal
	 * eşlemesinin YERİNE kullanılır; düğümler arasında doğrusal ara değer alınır.
	 * Input değerleri artan sırada olmalıdır. Kadran yüzündeki çizgiler aynı düğümlere
	 * göre çizilmelidir. (MaterialParameter çıkışında kullanılmaz.)
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	TArray<FGaugeScalePoint> ScalePoints;

	/** IndicatorMesh'in başlangıç yerel uzayında eksen. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	FVector Axis = FVector(1.0, 0.0, 0.0);

	/**
	 * Output = MaterialParameter iken: doğru (önerilen) ise değer Custom Primitive Data'ya
	 * (CustomDataIndex) yazılır ve materyal örneği oluşturulmaz.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	bool bUseCustomPrimitiveData = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge", meta = (ClampMin = "0", ClampMax = "35"))
	int32 CustomDataIndex = 0;

	/** Output = MaterialParameter ve Custom Primitive Data kapalıyken yazılacak parametre. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge")
	FName MaterialParameterName = TEXT("Value");

	// ---- Mekanik davranış ----
	/** Yay sertliği. Yüksek = ibre hedefe hızlı gider. 0 = ataletsiz. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Mechanics", meta = (ClampMin = "0.0"))
	float Stiffness = 120.f;

	/** Sönüm. 2·√Stiffness civarı taşmasız; daha düşük = hafif taşma ve salınım. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Mechanics", meta = (ClampMin = "0.0"))
	float Damping = 16.f;

	// ---- Güç ----
	/** Bara A enerjisizken ibre UnpoweredValue'ya düşer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Power")
	bool bRequiresPower = true;

	/** Enerjisizken (ya da radar kilidi yokken) gösterilen kaynak değeri. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Power")
	float UnpoweredValue = 0.f;

	// ---- Titreme ----
	/** Değer eşiğin altına inince ibre titresin mi? (Yakıt göstergesi: %10.) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Jitter")
	bool bJitterBelowThreshold = false;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Jitter", meta = (EditCondition = "bJitterBelowThreshold"))
	float JitterThreshold = 0.1f;

	/** Kaynak değeri biriminde titreme genliği. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Jitter", meta = (EditCondition = "bJitterBelowThreshold", ClampMin = "0.0"))
	float JitterAmplitude = 0.012f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cockpit|Gauge|Jitter", meta = (EditCondition = "bJitterBelowThreshold", ClampMin = "0.1"))
	float JitterFrequency = 17.f;

private:
	UFUNCTION()
	void HandleTelemetry(const FSpacecraftTelemetry& Telemetry);

	UFUNCTION()
	void HandleSystems(const FShipSystemsState& State);

	float ReadSourceValue(bool& bOutValid) const;
	/** Kaynak değerini çıkış birimine çevirir (kademeli ölçek varsa onu kullanır). */
	float MapToOutput(float Value) const;
	void ApplyOutput(float Value);

	UPROPERTY(Transient)
	TObjectPtr<ASpacecraftActor> Spacecraft;

	FSpacecraftTelemetry CachedTelemetry;
	FShipSystemsState CachedSystems;

	float DisplayedValue = 0.f;
	float Velocity = 0.f;
	/** En son mesh'e uygulanan değer; değişmediyse dönüşüm güncellenmez. */
	float LastAppliedValue = TNumericLimits<float>::Max();
	float CurrentTickInterval = -1.f;
	float JitterTime = 0.f;

	FVector InitialRelativeLocation = FVector::ZeroVector;
	FQuat InitialRelativeQuat = FQuat::Identity;
};
