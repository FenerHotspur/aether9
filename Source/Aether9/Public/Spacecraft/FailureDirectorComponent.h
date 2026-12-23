// FailureDirectorComponent.h
// İniş arıza yönetmeni. Arızalar kurayla değil nedenle olur (kurallar: Spacecraft/A9CraftWear.h):
//   - Radar: zayıf verici ısınır; önce gürültü, sonra koruma keser, soğuyunca döner. Kapatmak soğutur.
//   - 1202: buluşma radarı arayüzü bilgisayar zamanı çalıyorsa ve pilot ek ekran izliyorsa iş yetişmez (Apollo 11).
//   - İtki: gaz kolu sert ve sık oynatılırsa püskürtücü yıpranır.
//   - Bara B: aşınan pompa yatağı aşırı akım çeker, termik sigorta atar.
//   - Alçakta yana yatık uçuş radar huzmesini tepelere çevirir.
// Kura yalnız aracın hangi parçasının zayıf olduğunu seçer. Eğitim düzeyinde zayıf parça yoktur.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Spacecraft/A9CraftWear.h"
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
	/** Araçta bir zayıf parça; pompa değil. */
	Standard,
	/** İki zayıf parça, pompa dâhil; daha büyük seyir hatası. */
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

	/** P63 girişinde otomatik çağrılır: zorluk düzeyine göre aracın zayıf parçalarını belirler. */
	UFUNCTION(BlueprintCallable, Category = "Failures")
	void ArmScenario();

	UFUNCTION(BlueprintCallable, Category = "Failures")
	void SetDifficulty(EA9Difficulty NewDifficulty);

	UFUNCTION(BlueprintPure, Category = "Failures")
	EA9Difficulty GetDifficulty() const { return Difficulty; }

	UFUNCTION(BlueprintPure, Category = "Failures")
	TArray<FA9FailureEvent> GetEventLog() const { return EventLog; }

	/** Aracın zayıf parçaları ve şu anki yükleri: test ve hata ayıklama için. */
	UFUNCTION(BlueprintPure, Category = "Failures")
	FString DescribePlan() const;

	const A9Wear::FLander& GetWear() const { return Wear; }
	/** Bilgisayarın iş yükü; 1'i aşınca 1202 yaklaşır. */
	float GetComputerLoad() const { return Load; }
	/** Deneme: zayıf parçaları elle seçer (A9Wear bitleri). */
	void SetWeakParts(uint8 Bits) { Wear.Weak = Bits; bScenarioActive = true; bForced = true; }

	UPROPERTY(BlueprintAssignable, Category = "Failures")
	FOnA9FailureTriggered OnFailureTriggered;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures")
	EA9Difficulty Difficulty = EA9Difficulty::Standard;

	/** 0 = her oyunda farklı. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures")
	int32 Seed = 0;

	/** Gaz kolu bu hızı (1/sn) aşarsa "sert gaz" sayılır. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures|Conditional", meta = (ClampMin = "0.1"))
	float HardThrottleRate = 0.9f;

	/** Gerçek irtifa bunun altında yatık uçuş radar huzmesini araziye çevirir. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Failures|Conditional")
	float TerrainMultipathAltitudeM = 300.f;

private:
	void ApplyDifficultyToNavigation();

	UPROPERTY(Transient) TObjectPtr<UGuidanceComputerComponent> Guidance;
	UPROPERTY(Transient) TObjectPtr<UShipSystemsComponent> Systems;
	UPROPERTY(Transient) TObjectPtr<USpacecraftFlightComponent> Flight;
	UPROPERTY(Transient) TObjectPtr<USpacecraftTelemetryComponent> Telemetry;

	A9Wear::FLander Wear;
	A9Wear::ERadar RadarWas = A9Wear::ERadar::Fine;
	float Load = 0.f;
	bool bTiltFault = false;
	TArray<FA9FailureEvent> EventLog;
	FRandomStream Rng;
	int32 LastProgram = -1;
	float ScenarioTime = 0.f;
	bool bScenarioActive = false, bForced = false;
	float PrevThrottle = 0.f;
};
