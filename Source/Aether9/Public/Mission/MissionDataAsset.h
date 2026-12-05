// MissionDataAsset.h
// Bir tarihsel dönemi / görevi tanımlayan veri varlığı (1957 Zarya-1, 1969 Aether-9,
// 1988 Horizont, 2029 Odyssey-1 ...). Kod dönemleri bilmez; her şey bu varlıktan okunur.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Mission/MissionTypes.h"
#include "Spacecraft/SpacecraftActor.h" // ESpacecraftControlScheme
#include "MissionDataAsset.generated.h"

class UDataTable;
class UWorld;

UCLASS(BlueprintType)
class AETHER9_API UMissionDataAsset : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	virtual FPrimaryAssetId GetPrimaryAssetId() const override;

	// ---- Kimlik ----
	/** Benzersiz kimlik (ör. "Aether9_1969"). Kayıtlar ve anlık görüntüler bununla eşlenir. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	FName MissionId = NAME_None;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	int32 Year = 1969;

	/** Kurgusal ajans. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	FText AgencyName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	FText MissionName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	FText CraftName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	FText AstronautName;

	/** Telsizdeki çağrı adı. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	FText AstronautCallsign;

	/** Yer kontrol merkezinin çağrı adı. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Identity")
	FText GroundControlCallsign;

	// ---- Ortam ----
	/** cm/s². Ay 162, Mars 371, yörünge 0. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Environment", meta = (ClampMin = "0.0"))
	float GravityAccel = 162.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Environment")
	FVector GravityDirection = FVector(0.0, 0.0, -1.0);

	// ---- Araç ----
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Craft")
	ECockpitTechLevel TechLevel = ECockpitTechLevel::Transistor;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Craft")
	ESpacecraftControlScheme ControlScheme = ESpacecraftControlScheme::Landing;

	/** Kullanılabilir gövde kamerası sayısı (1957'de 0 ya da 1; ileri dönemlerde daha çok). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Craft", meta = (ClampMin = "0"))
	int32 NumHullCameras = 3;

	/**
	 * Sinematik görev: kamera kesmelerini yalnızca senaryo yapar. Oyuncunun D-pad ile
	 * kamera değiştirmesi ve Panel moduna geçince kokpite dönme kapatılır.
	 */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Craft")
	bool bCinematicCameraLock = false;

	/** Elektroniğin ısınma süresi (sn). Vakum tüpleri için 8–12, transistör için ~1. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Craft", meta = (ClampMin = "0.05"))
	float ElectronicsWarmupSeconds = 0.8f;

	// ---- Başlangıç durumu ----
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Initial State", meta = (ClampMin = "0.0"))
	float InitialMainFuelKg = 1400.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Initial State", meta = (ClampMin = "0.0"))
	float InitialRCSFuelKg = 180.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Initial State", meta = (ClampMin = "0.0"))
	float InitialO2TankKg = 14.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Initial State", meta = (ClampMin = "0.0"))
	float InitialBatteryWh = 9000.f;

	/** Sahne başında aracın hızı (cm/s, dünya uzayı). Ör. 300 m'de -12 m/s alçalma = (0,0,-1200). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Initial State")
	FVector InitialVelocity = FVector::ZeroVector;

	/** Sahne başında gaz kolu (0..1). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Initial State", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float InitialThrottleLever = 0.f;

	/** Güdüm bilgisayarının başlangıç programı (bilgisayarsız dönemlerde yok sayılır). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Initial State", meta = (ClampMin = "0", ClampMax = "99"))
	int32 InitialProgram = 0;

	// ---- Dünya ----
	/** Bu görevin seviyesi. Kalıcı (persistent) seviyenin üstüne akışla yüklenir. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "World")
	TSoftObjectPtr<UWorld> Level;

	/** Seviyenin dünyadaki yerleşim noktası. Dönemleri birbirinden uzak tutun. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "World")
	FVector LevelOrigin = FVector::ZeroVector;

	/** İniş kaydı tutulsun mu? (Kalıcı tarih: ileriki dönemlerde kalıntı olarak görünür.) */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "World")
	bool bRecordsLegacyLanding = false;

	// ---- Senaryo ----
	/** Sırayla işlenen görev adımları. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Script")
	TArray<FMissionStep> Steps;

	/**
	 * Sıradan bağımsız adımlar: her biri koşulu gerçekleştiği anda, BİR KEZ tetiklenir.
	 * Sıralı zincirin neresinde olunursa olunsun çalışması gereken olaylar içindir
	 * (ör. "4 metrede kes", "yakıt 90 saniyenin altına indi"). StepTime burada görev
	 * saati olarak yorumlanır; Timeout da görev saatine göredir.
	 */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Script")
	TArray<FMissionStep> ParallelSteps;

	/** Telsiz satırları (satır yapısı: FRadioLine). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Script")
	TObjectPtr<UDataTable> RadioLines;

	// ---- Zaman sıçraması ----
	/** StartTimeJump eylemiyle geçilecek görev. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Time Jump")
	TSoftObjectPtr<UMissionDataAsset> TimeJumpTarget;

	/** Kararma süresi (sn). 0.05 = sert kesme. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Time Jump", meta = (ClampMin = "0.0"))
	float JumpFadeOutSeconds = 0.05f;

	/** Siyah ekranda bekleme (sn). Sessizlik burada yaşanır. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Time Jump", meta = (ClampMin = "0.0"))
	float JumpBlackHoldSeconds = 4.f;

	/** Yeni dönemin açılma süresi (sn). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Time Jump", meta = (ClampMin = "0.0"))
	float JumpFadeInSeconds = 3.f;
};
