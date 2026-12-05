// FailureDirectorComponent.h
// İniş arıza yönetmeni: P63/P64 fazlarında rastgele (zorluk seviyesine göre) ya da koşullu
// arızalar tetikler. Arızalar alt sistemlerin kendi arıza girişlerini kullanır:
//   radar (telemetri), bara sigortası (gemi sistemleri), kısmi itki (uçuş), 1202 (güdüm).
//
// Koşullu tetikleyiciler (pilotun davranışına bağlı):
//   - Sert gaz kullanımı (gaz kolunun hızlı ve tekrarlı değişimi) yanma odası kararsızlığına,
//     yani kısmi itki kaybına yol açabilir.
//   - P64'te radar verisi katılırken N66/N68 izlemek yürütücüyü aşırı yükleyip 1202
//     program alarmına yol açabilir (Apollo 11'in gerçek senaryosu).
//   - Gerçek irtifa 300 m altında arazi yansıması radar kesintisi üretebilir.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FailureDirectorComponent.generated.h"

class UGuidanceComputerComponent;
class UShipSystemsComponent;
class USpacecraftFlightComponent;
class USpacecraftTelemetryComponent;

UENUM(BlueprintType)
enum class EA9Failure : uint8
{
	None,
	RadarDropout       UMETA(DisplayName = "Radar: aralıklı kilit kaybı"),
	RadarBias          UMETA(DisplayName = "Radar: irtifa kayması"),
	RadarNoise         UMETA(DisplayName = "Radar: gürültülü veri"),
	RadarLoss          UMETA(DisplayName = "Radar: tam kayıp"),
	BusATrip           UMETA(DisplayName = "Bara A sigortası"),
	BusBTrip           UMETA(DisplayName = "Bara B sigortası"),
	PartialThrustLoss  UMETA(DisplayName = "Kısmi itki kaybı"),
	ProgramAlarm1202   UMETA(DisplayName = "1202 yürütücü aşırı yükü")
};

UENUM(BlueprintType)
enum class EA9Difficulty : uint8
{
	/** Arıza yok, kusursuz seyir. */
	Training,
	/** Bir rastgele arıza; bara arızaları yok. */
	Standard,
	/** 2–3 arıza, bara arızaları dahil; daha büyük seyir hatası. */
	Apollo
};

USTRUCT(BlueprintType)
struct FA9FailureEvent
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Failures") EA9Failure Type = EA9Failure::None;
	/** sn: P63 başından beri. */
	UPROPERTY(BlueprintReadOnly, Category = "Failures") float Time = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Failures") int32 Program = 0;
	/** m: tetiklenme anında gerçek irtifa. */
	UPROPERTY(BlueprintReadOnly, Category = "Failures") float Altitude = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Failures") FString Cause;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnA9FailureTriggered, EA9Failure, Failure, const FString&, Cause);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API UFailureDirectorComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UFailureDirectorComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Arızayı hemen tetikler. Magnitude/Duration < 0: varsayılan. */
	UFUNCTION(BlueprintCallable, Category = "Failures")
	void TriggerFailure(EA9Failure Failure, float Magnitude = -1.f, float DurationSeconds = -1.f, const FString& Cause = TEXT("elle"));

	/** Tüm arızaları temizler, zamanlanmış senaryoyu iptal eder (bara sigortaları sıfırlanmaz: şalter işi). */
	UFUNCTION(BlueprintCallable, Category = "Failures")
	void ClearAllFailures();

	/** P63 girişinde otomatik çağrılır: zorluk seviyesine göre arıza planı yapar. */
	UFUNCTION(BlueprintCallable, Category = "Failures")
	void ArmScenario();

	UFUNCTION(BlueprintCallable, Category = "Failures")
	void SetDifficulty(EA9Difficulty NewDifficulty);

	UFUNCTION(BlueprintPure, Category = "Failures")
	EA9Difficulty GetDifficulty() const { return Difficulty; }

	UFUNCTION(BlueprintPure, Category = "Failures")
	TArray<FA9FailureEvent> GetEventLog() const { return EventLog; }

	/** Zamanlanmış (henüz tetiklenmemiş) arızalar: test ve hata ayıklama için. */
	UFUNCTION(BlueprintPure, Category = "Failures")
	FString DescribePlan() const;

	UPROPERTY(BlueprintAssignable, Category = "Failures")
	FOnA9FailureTriggered OnFailureTriggered;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures")
	EA9Difficulty Difficulty = EA9Difficulty::Standard;

	/** false: yalnızca elle / koşullu arızalar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures")
	bool bRandomFailures = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures")
	bool bConditionalFailures = true;

	/** 0 = her oyunda farklı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures")
	int32 Seed = 0;

	/** Gaz kolu bu hızı (1/sn) aşarsa "sert gaz" sayılır. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures|Conditional", meta = (ClampMin = "0.1"))
	float HardThrottleRate = 0.9f;

	/** Sert gaz saniyesi başına kısmi itki kaybı olasılığı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures|Conditional", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float HardThrottleFailureChancePerSecond = 0.06f;

	/** P64'te radar katılırken N66/N68 izlenen saniye başına 1202 olasılığı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures|Conditional", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float ExecutiveOverloadChancePerSecond = 0.04f;

	/** Gerçek irtifa bunun altında arazi yansıması radar kesintisi olasılığı (saniye başına). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures|Conditional")
	float TerrainMultipathAltitudeM = 300.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures|Conditional", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float TerrainMultipathChancePerSecond = 0.015f;

private:
	struct FPlannedFailure
	{
		EA9Failure Type = EA9Failure::None;
		int32 Program = 63;
		/** Bilgisayar irtifası bunun altına inince tetiklenir. */
		float TriggerAltitude = 0.f;
		bool bFired = false;
	};

	bool HasFired(EA9Failure Failure) const;
	void ApplyDifficultyToNavigation();

	UPROPERTY(Transient) TObjectPtr<UGuidanceComputerComponent> Guidance;
	UPROPERTY(Transient) TObjectPtr<UShipSystemsComponent> Systems;
	UPROPERTY(Transient) TObjectPtr<USpacecraftFlightComponent> Flight;
	UPROPERTY(Transient) TObjectPtr<USpacecraftTelemetryComponent> Telemetry;

	TArray<FPlannedFailure> Plan;
	TArray<FA9FailureEvent> EventLog;
	FRandomStream Rng;
	int32 LastProgram = -1;
	float ScenarioTime = 0.f;
	bool bScenarioActive = false;
	float PrevThrottle = 0.f;
	float StartAltitude = 0.f;
};
