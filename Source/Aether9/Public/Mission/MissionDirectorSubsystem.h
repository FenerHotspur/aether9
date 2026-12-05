// MissionDirectorSubsystem.h
// Görev yöneticisi. Oyun örneğine bağlıdır; seviye değişse de yaşar.
//
//  1) Durum makinesi: etkin görevin adımlarını (UMissionDataAsset::Steps) sırayla işler.
//     Her adım bir koşul bekler (irtifa, süre, şalter, program, uyarı...) ve gerçekleşince
//     eylemlerini çalıştırır (telsiz, 1202 alarmı, RCS arızası, kamera, zaman sıçraması...).
//
//  2) Zaman sıçraması: krizin zirvesinde ekran kararır, o anki dünya durumu anlık görüntü
//     olarak saklanır, eski dönemin seviyesi boşaltılır ve ÖNCEDEN yüklenmiş yeni dönemin
//     seviyesi görünür yapılır. Yükleme ekranı yoktur; siyah bekleme süresi tamamen
//     kurgusaldır.
//
// Seviye düzeni: boş bir kalıcı seviye (L_Persistent: GameMode, PlayerStart) + her görev
// kendi seviyesinde, akışla (Level Streaming) yüklenir. Oyuncu pawn'ı kalıcı seviyede
// yaşar ve dönemler arasında aynı kalır; yalnızca oturduğu araç değişir.

#pragma once

#include "CoreMinimal.h"
#include "Mission/MissionTypes.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "MissionDirectorSubsystem.generated.h"

class APlayerCameraManager;
class ASpacecraftActor;
class ULevelStreamingDynamic;
class UMissionDataAsset;

UENUM(BlueprintType)
enum class EMissionPhase : uint8
{
	Idle,
	/** Seviye yükleniyor / araç bekleniyor. */
	Loading,
	Running,
	/** Kararma ve siyah bekleme. */
	TimeJump,
	Completed
};

UENUM(BlueprintType)
enum class ETimeJumpStage : uint8
{
	None,
	FadingOut,
	HoldingBlack,
	WaitingForLevel,
	FadingIn
};

/** Zaman sıçraması anında dondurulan görev durumu. Göreve geri dönüldüğünde buradan sürer. */
USTRUCT(BlueprintType)
struct FMissionSnapshot
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Mission") FName MissionId = NAME_None;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") float MissionTime = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") int32 StepIndex = 0;

	/** Aracın, görev seviyesinin orijinine göre dönüşümü (çift duyarlıklı). */
	UPROPERTY(BlueprintReadOnly, Category = "Mission") FTransform CraftTransform;
	/** cm/s, dünya uzayı. */
	UPROPERTY(BlueprintReadOnly, Category = "Mission") FVector Velocity = FVector::ZeroVector;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") FVector AngularVelocityDeg = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Mission") float MainFuelKg = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") float RCSFuelKg = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") float O2TankFraction = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") float BatteryFraction = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") float ThrottleLever = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") float AltitudeMeters = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Mission") float VerticalSpeed = 0.f;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnMissionChanged, UMissionDataAsset*, Mission);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnMissionStepChanged, FName, StepId);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnMissionEvent, FName, EventName);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnTimeJumpStageChanged, ETimeJumpStage, Stage);

UCLASS()
class AETHER9_API UMissionDirectorSubsystem : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	// ---- FTickableGameObject ----
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickable() const override { return !IsTemplate(); }
	virtual UWorld* GetTickableGameObjectWorld() const override;

	// ---- Görev akışı ----

	/**
	 * Görevi başlatır: seviyesini akışla yükler, aracı bekler, başlangıç değerlerini uygular.
	 * bResumeFromSnapshot: varsa önceki zaman sıçramasında dondurulan durumdan sürdürür.
	 */
	UFUNCTION(BlueprintCallable, Category = "Mission")
	void StartMission(UMissionDataAsset* Mission, bool bResumeFromSnapshot = false);

	/** Blueprint'ten senaryoya olay bildirir (NamedEvent tetikleyicisi). */
	UFUNCTION(BlueprintCallable, Category = "Mission")
	void NotifyEvent(FName EventName);

	/** Etkin görevin Time Jump Target'ına geçer. Senaryoda StartTimeJump eylemi bunu çağırır. */
	UFUNCTION(BlueprintCallable, Category = "Mission")
	void StartTimeJump();

	UFUNCTION(BlueprintCallable, Category = "Mission")
	void CompleteMission();

	/** Araçlar BeginPlay / EndPlay'de kendilerini bildirir. */
	void RegisterSpacecraft(ASpacecraftActor* Craft);
	void UnregisterSpacecraft(ASpacecraftActor* Craft);

	// ---- Okumalar ----
	UFUNCTION(BlueprintPure, Category = "Mission")
	UMissionDataAsset* GetActiveMission() const { return ActiveMission; }

	UFUNCTION(BlueprintPure, Category = "Mission")
	EMissionPhase GetPhase() const { return Phase; }

	UFUNCTION(BlueprintPure, Category = "Mission")
	float GetMissionTime() const { return MissionTime; }

	UFUNCTION(BlueprintPure, Category = "Mission")
	FName GetCurrentStepId() const;

	UFUNCTION(BlueprintPure, Category = "Mission")
	ASpacecraftActor* GetSpacecraft() const { return Spacecraft; }

	UFUNCTION(BlueprintPure, Category = "Mission")
	bool GetSnapshot(FName MissionId, FMissionSnapshot& OutSnapshot) const;

	// ---- Olaylar ----
	UPROPERTY(BlueprintAssignable, Category = "Mission")
	FOnMissionChanged OnMissionStarted;

	UPROPERTY(BlueprintAssignable, Category = "Mission")
	FOnMissionChanged OnMissionCompleted;

	UPROPERTY(BlueprintAssignable, Category = "Mission")
	FOnMissionStepChanged OnStepChanged;

	/** BroadcastEvent eylemleri: ses, efekt ve Sequencer tetiklemek için. */
	UPROPERTY(BlueprintAssignable, Category = "Mission")
	FOnMissionEvent OnMissionEvent;

	/** Zaman sıçramasının aşamaları: ses miksi ve unvan kartı buna bağlanır. */
	UPROPERTY(BlueprintAssignable, Category = "Mission")
	FOnTimeJumpStageChanged OnTimeJumpStageChanged;

private:
	struct FPendingAction
	{
		FMissionAction Action;
		float Remaining = 0.f;
	};

	// Durum makinesi
	void BeginRunning();
	void TickSteps(float DeltaTime);
	/** Sıradan bağımsız adımlar. Görev durduysa (bitti / zaman sıçraması) false döner. */
	bool TickParallelSteps();
	void RunStepActions(const TArray<FMissionAction>& Actions);
	bool EvaluateTrigger(const FMissionStep& Step, float ElapsedForStepTime);
	void ExecuteAction(const FMissionAction& Action);
	void AdvanceStep();

	// Zaman sıçraması
	void TickTimeJump(float DeltaTime);
	void SetJumpStage(ETimeJumpStage NewStage);
	void SwapToNextMission();
	void SaveSnapshot();
	void ApplySnapshot(const FMissionSnapshot& Snapshot);

	// Seviye akışı
	ULevelStreamingDynamic* StreamMissionLevel(const UMissionDataAsset* Mission, bool bVisible);
	void UnloadMissionLevel(const UMissionDataAsset* Mission);

	// Kalıcı tarih
	void TickLegacyRecord(float DeltaTime);
	void WriteLegacyRecord();

	APlayerCameraManager* GetCameraManager() const;

	UFUNCTION()
	void HandleTouchdown(float VerticalSpeed, float HorizontalSpeed);

	UFUNCTION()
	void HandleProceedPressed();

	UPROPERTY(Transient)
	TObjectPtr<UMissionDataAsset> ActiveMission;

	UPROPERTY(Transient)
	TObjectPtr<UMissionDataAsset> PendingNextMission;

	UPROPERTY(Transient)
	TObjectPtr<ASpacecraftActor> Spacecraft;

	/** Görev kimliği -> akışla yüklenmiş seviyesi. */
	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<ULevelStreamingDynamic>> StreamedLevels;

	UPROPERTY(Transient)
	TMap<FName, FMissionSnapshot> Snapshots;

	EMissionPhase Phase = EMissionPhase::Idle;
	ETimeJumpStage JumpStage = ETimeJumpStage::None;
	float JumpTimer = 0.f;

	int32 StepIndex = 0;
	float MissionTime = 0.f;
	float StepTime = 0.f;
	bool bResumePending = false;

	TArray<FPendingAction> PendingActions;
	/** Tetiklenmiş paralel adımların dizinleri. */
	TSet<int32> FiredParallelSteps;
	TSet<FName> PendingEvents;
	bool bTouchdownFlag = false;
	bool bProceedFlag = false;

	// Kalıcı tarih kaydı: araç durana kadar beklenir
	bool bLegacyPending = false;
	float LegacyTimer = 0.f;
	float LegacyVerticalSpeed = 0.f;
	float LegacyHorizontalSpeed = 0.f;
};
