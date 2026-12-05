// CockpitAnnunciatorPanel.h
// Uyarı ışıkları matrisi (12'li ızgara). Her kutucuk panel mesh'inde ayrı bir materyal
// yuvasıdır; kutucuk yanınca o yuvanın materyalindeki "Lit" parametresi 1 olur.
// Mantık CautionWarningComponent'tedir; bu aktör yalnızca gösterir.
//
// Kutucuk materyali Lit değerini MPC_Cockpit.BusAGlow ile çarpmalıdır; böylece Bara A
// kesilince tüm matris akkor lamba gibi sönerek kararır.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CockpitAnnunciatorPanel.generated.h"

class ASpacecraftActor;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

USTRUCT(BlueprintType)
struct FAnnunciatorTile
{
	GENERATED_BODY()

	/** Uyarı kimliği (bkz. SpacecraftWarnings.h), ör. LOW_FUEL. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Annunciator")
	FName WarningId = NAME_None;

	/**
	 * Custom Primitive Data kullanılıyorsa (önerilen): bu kutucuğun veri dizini (0..35).
	 * Kullanılmıyorsa: PanelMesh üzerindeki materyal yuvası.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Annunciator", meta = (ClampMin = "0"))
	int32 MaterialSlot = 0;

	/** Yanıkken yanıp sönsün mü? (MASTER ALARM.) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Annunciator")
	bool bFlash = false;

	/**
	 * İsteğe bağlı etiket aktörü (TextRender). Kutucuk yanınca bileşenlerinin Custom Primitive
	 * Data[0]'ı 1 olur: etiket materyali bununla arkadan aydınlatmalı maske gibi koyulaşır.
	 */
	UPROPERTY(EditInstanceOnly, BlueprintReadOnly, Category = "Annunciator")
	TObjectPtr<AActor> LegendActor = nullptr;
};

UCLASS(Blueprintable)
class AETHER9_API ACockpitAnnunciatorPanel : public AActor
{
	GENERATED_BODY()

public:
	ACockpitAnnunciatorPanel();

	virtual void Tick(float DeltaSeconds) override;

	/** Lamba testi: tüm kutucukları yakar / gerçek duruma döndürür. */
	UFUNCTION(BlueprintCallable, Category = "Annunciator")
	void SetLampTest(bool bEnabled);

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> PanelMesh;

	/** Envanterdeki 12'li ızgara. Boş kutucuklar için WarningId = None bırakın. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Annunciator")
	TArray<FAnnunciatorTile> Tiles;

	/**
	 * Doğru (önerilen): tüm panel TEK materyal ve tek çizimdir; her kutucuğun yanıklığı
	 * Custom Primitive Data'ya yazılır (kutucuk dizini mesh'in ikinci UV kanalında ya da
	 * köşe renginde kodludur). Yanlış: kutucuk başına materyal yuvası ve materyal örneği.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Annunciator")
	bool bUseCustomPrimitiveData = true;

	/** Kutucuk materyalindeki skaler parametre (0 sönük, 1 yanık). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Annunciator")
	FName LitParameterName = TEXT("Lit");

	/** Yanıp sönme periyodu (sn). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Annunciator", meta = (ClampMin = "0.1"))
	float FlashPeriod = 0.8f;

private:
	UFUNCTION()
	void HandleAnnunciatorChanged(FName WarningId, bool bLit);

	void RefreshTile(int32 TileIndex);
	void UpdateTickState();

	UPROPERTY(Transient)
	TObjectPtr<ASpacecraftActor> Spacecraft;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UMaterialInstanceDynamic>> TileMaterials;

	TArray<bool> TileLit;
	bool bLampTest = false;
	float FlashTime = 0.f;
	bool bFlashPhaseOn = true;
};
