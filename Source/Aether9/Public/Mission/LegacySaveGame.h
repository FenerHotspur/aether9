// LegacySaveGame.h
// Kalıcı tarih: oyuncunun bir dönemde bıraktığı izler sonraki dönemlerde dünyada durur.
// 1969'da Ay'a indirilen modülün konumu, kalan yakıtı ve gövde durumu kaydedilir;
// 2029'da aynı bölgeye gidildiğinde modül orada bulunur.
//
// Konumlar dünya koordinatı olarak DEĞİL, bir "iniş bölgesi çapası"na (ALegacySiteAnchor)
// göre saklanır. Böylece 1969 ve 2029 seviyeleri dünyada farklı yerlerde dursa da
// kalıntı doğru kayanın yanında belirir.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/SaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "LegacySaveGame.generated.h"

UENUM(BlueprintType)
enum class ELegacyHullState : uint8
{
	/** Yumuşak iniş: araç dik ve sağlam. */
	Intact,
	/** Sert iniş: eğik, bacak hasarlı. */
	Damaged,
	/** Çakılma: enkaz. */
	Wrecked
};

USTRUCT(BlueprintType)
struct FLegacyLanderRecord
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Legacy") FName MissionId = NAME_None;
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") int32 Year = 0;
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") FText CraftName;

	/** Kaydın ait olduğu iniş bölgesi. */
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") FName SiteId = NAME_None;

	/** Aracın, bölge çapasına göre konumu ve yönelimi (çift duyarlıklı). */
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") FTransform SiteRelativeTransform;

	UPROPERTY(BlueprintReadOnly, Category = "Legacy") float MainFuelKg = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") float RCSFuelKg = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") ELegacyHullState HullState = ELegacyHullState::Intact;

	/** Temas anındaki hızlar (m/s) ve durduğundaki eğim (derece). */
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") float TouchdownVerticalSpeed = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") float TouchdownHorizontalSpeed = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Legacy") float RestTiltDeg = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Legacy") FDateTime RecordedAt;
};

UCLASS()
class AETHER9_API ULegacySaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY()
	int32 Version = 1;

	UPROPERTY()
	TArray<FLegacyLanderRecord> Landers;
};

/** Kalıcı tarih kaydını yükler, günceller ve diske yazar. */
UCLASS()
class AETHER9_API ULegacySubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** Bir iniş kaydı ekler; aynı görevin eski kaydı varsa yerine yazar. Diske eşzamansız kaydeder. */
	UFUNCTION(BlueprintCallable, Category = "Legacy")
	void RecordLanding(const FLegacyLanderRecord& Record);

	UFUNCTION(BlueprintPure, Category = "Legacy")
	bool FindRecord(FName MissionId, FLegacyLanderRecord& OutRecord) const;

	UFUNCTION(BlueprintPure, Category = "Legacy")
	TArray<FLegacyLanderRecord> GetRecordsForSite(FName SiteId) const;

	/** Tüm tarihi siler (yeni oyun). */
	UFUNCTION(BlueprintCallable, Category = "Legacy")
	void ClearAll();

	/** Temas hızları ve eğimden gövde durumunu sınıflandırır. */
	UFUNCTION(BlueprintPure, Category = "Legacy")
	static ELegacyHullState ClassifyHullState(float VerticalSpeed, float HorizontalSpeed, float TiltDeg);

private:
	void Save();

	UPROPERTY(Transient)
	TObjectPtr<ULegacySaveGame> SaveData;

	static const FString SlotName;
	static const int32 UserIndex;
};

/**
 * İniş bölgesi çapası. Aynı SiteId'ye sahip çapayı hem 1969 hem 2029 seviyesinde,
 * arazinin AYNI noktasına ve AYNI yönelimle yerleştirin.
 */
UCLASS(Blueprintable)
class AETHER9_API ALegacySiteAnchor : public AActor
{
	GENERATED_BODY()

public:
	ALegacySiteAnchor();

	/** Bu bölgeye ait kayıtlı araçları kalıntı olarak dünyaya yerleştirir. */
	UFUNCTION(BlueprintCallable, Category = "Legacy")
	void SpawnRelics();

	UFUNCTION(BlueprintPure, Category = "Legacy")
	FName GetSiteId() const { return SiteId; }

protected:
	virtual void BeginPlay() override;

	/** Kalıntı yerleşti: gövde durumuna göre mesh / toz / hasar ayarlayın. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Legacy", meta = (DisplayName = "On Relic Spawned"))
	void K2_OnRelicSpawned(AActor* Relic, const FLegacyLanderRecord& Record);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Legacy")
	FName SiteId = TEXT("Site_Aether9");

	/** Görev kimliği -> o görevin aracının kalıntı aktörü (ör. Aether9_1969 -> BP_Relic_Aether9). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Legacy")
	TMap<FName, TSubclassOf<AActor>> RelicClasses;

	/** Bu seviyede kalıntılar kendiliğinden yerleşsin mi? (1969 seviyesinde kapalı, 2029'da açık.) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Legacy")
	bool bSpawnRelicsOnBeginPlay = false;
};
