// HullCameraDirectorComponent.h
// Gövdeye sabitlenmiş belgesel kameraları (Hull-Mounted IMAX) ve aralarındaki geçiş.
//
// UHullCameraComponent: araç Blueprint'ine eklenen, gövdeye sabit bir kamera. Araçla
// birlikte hareket eder; kadrajda araç kıpırdamaz, dünya akar.
// UHullCameraDirectorComponent: kokpit görüşü ile gövde kameraları arasında KESME ile
// geçer (yumuşak geçiş yok; belgesel kurgusu gibi sert kesme).

#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraComponent.h"
#include "Components/ActorComponent.h"
#include "HullCameraDirectorComponent.generated.h"

class APawn;
class APlayerController;

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API UHullCameraComponent : public UCameraComponent
{
	GENERATED_BODY()

public:
	UHullCameraComponent();

	/** Sekansların bu kamerayı adıyla çağırması için (ör. "LegStrut", "EngineBell"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hull Camera")
	FName CameraId = NAME_None;

	/** Dolaşma sırası (küçük olan önce). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hull Camera")
	int32 SortOrder = 0;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnHullCameraViewChanged, bool, bExternalView, FName, CameraId);

UCLASS(ClassGroup = (Spacecraft), meta = (BlueprintSpawnableComponent))
class AETHER9_API UHullCameraDirectorComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UHullCameraDirectorComponent();

	/** Görüşü yönetilecek pilot (SpacecraftActor koltuğa oturturken çağırır). */
	void SetPilot(APawn* InPilot);

	/** Kokpit -> kamera 1 -> kamera 2 -> ... -> kokpit. */
	UFUNCTION(BlueprintCallable, Category = "Hull Camera")
	void CycleCamera();

	UFUNCTION(BlueprintCallable, Category = "Hull Camera")
	void ShowCameraByIndex(int32 Index);

	/** Sekanslar için: kimliğiyle kamera seç. Bulunamazsa false. */
	UFUNCTION(BlueprintCallable, Category = "Hull Camera")
	bool ShowCameraById(FName CameraId);

	UFUNCTION(BlueprintCallable, Category = "Hull Camera")
	void ReturnToCockpit();

	UFUNCTION(BlueprintPure, Category = "Hull Camera")
	bool IsExternalViewActive() const { return ActiveIndex != INDEX_NONE || bManagedExternal; }

	/** Gövde kamerası açıksa kapatır; kamera yöneticisinin kendi görüşüne dokunmaz. */
	void ReturnFromHull();
	/** Kamera yöneticisi dış görüşe geçti / döndü: ses ve gösterge mantığı gövde kamerasıyla aynı olur. */
	void SetManagedExternal(bool bExternal, FName Id);

	/** Oyuncunun D-pad istekleri (kilitliyken yok sayılır). Senaryo çağrıları kilitten etkilenmez. */
	UFUNCTION()
	void PlayerCycleCamera();

	UFUNCTION()
	void PlayerReturnToCockpit();

	/** Sinematik sahnelerde oyuncunun kamera kontrolünü kapatır. */
	UFUNCTION(BlueprintCallable, Category = "Hull Camera")
	void SetPlayerControlLocked(bool bLocked) { bPlayerControlLocked = bLocked; }

	UFUNCTION(BlueprintPure, Category = "Hull Camera")
	bool IsPlayerControlLocked() const { return bPlayerControlLocked; }

	/** Kullanılabilir kamera sayısı (görevin izin verdiği kadar). */
	UFUNCTION(BlueprintPure, Category = "Hull Camera")
	int32 GetNumCameras() const { return FMath::Min(Cameras.Num(), MaxCameras); }

	/** Dönemin teknolojisine göre kamera sayısını sınırlar (1957'de 0 olabilir). */
	UFUNCTION(BlueprintCallable, Category = "Hull Camera")
	void SetMaxCameras(int32 NewMax);

	/** Görüş değişti: ses miksini (dışarıda sessizlik) ve efektleri buna bağlayın. */
	UPROPERTY(BlueprintAssignable, Category = "Hull Camera")
	FOnHullCameraViewChanged OnViewChanged;

protected:
	virtual void BeginPlay() override;

private:
	APlayerController* GetPilotController() const;
	void DeactivateAll();

	UPROPERTY(Transient)
	TArray<TObjectPtr<UHullCameraComponent>> Cameras;

	UPROPERTY(Transient)
	TObjectPtr<APawn> Pilot;

	int32 ActiveIndex = INDEX_NONE;
	int32 MaxCameras = MAX_int32;
	bool bPlayerControlLocked = false;
	bool bManagedExternal = false;
};
