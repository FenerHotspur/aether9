// CockpitDSKYDisplay.h
// DSKY'nin elektrolüminesan ekranı: güdüm bilgisayarının (UGuidanceComputerComponent)
// PROG / VERB / NOUN ve R1-R3 kayıtlarını TextRender bileşenleriyle gösterir.
// Widget ya da render target gerektirmez; RX 560X'te maliyeti birkaç draw call.
//
// İsteğe bağlı: oyun başında V16 N60 girerek izlemeyi başlatır
// (R1 yatay hız, R2 düşey hız (0.1 m/s), R3 irtifa (m)).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "CockpitDSKYDisplay.generated.h"

class ASpacecraftActor;
class UMaterialInterface;
class USceneComponent;
class UTextRenderComponent;

UCLASS(Blueprintable)
class AETHER9_API ACockpitDSKYDisplay : public AActor
{
	GENERATED_BODY()

public:
	ACockpitDSKYDisplay();

protected:
	virtual void BeginPlay() override;
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> DisplayRoot;

	/** Tüm yazıların bağlı olduğu düzlem. Yazının bakış yönünü bununla çevirin. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> TextPlane;

	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> ProgLabel;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> ProgText;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> VerbLabel;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> VerbText;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> NounLabel;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> NounText;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> R1Text;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> R2Text;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> R3Text;
	UPROPERTY(VisibleAnywhere, Category = "Components") TObjectPtr<UTextRenderComponent> StatusText;

	/** Yazı materyali (yüksek emissive; fiziksel ışık birimlerinde okunur olmalı). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY|Look")
	TObjectPtr<UMaterialInterface> TextMaterial;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY|Look")
	FColor LitColor = FColor(110, 255, 140);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY|Look")
	FColor LabelColor = FColor(60, 150, 80);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY|Look")
	FColor WarningColor = FColor(255, 170, 40);

	/** Hane yüksekliği (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY|Look", meta = (ClampMin = "0.1"))
	float DigitSize = 1.25f;

	/** Doğru: oyun başında V16 N60 girilir, izleme kendiliğinden başlar. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY")
	bool bAutoStartMonitor = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (ClampMin = "0", ClampMax = "99"))
	int32 AutoMonitorNoun = 60;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (ClampMin = "0.0"))
	float AutoStartDelay = 1.0f;

private:
	UFUNCTION()
	void HandleDisplayChanged(const FDSKYDisplay& Display);

	void ApplyDisplay(const FDSKYDisplay& Display);
	void StartMonitor();
	void LayoutTexts();
	UTextRenderComponent* MakeText(const TCHAR* Name);

	UPROPERTY(Transient)
	TObjectPtr<ASpacecraftActor> Spacecraft;

	UPROPERTY(Transient)
	TObjectPtr<UGuidanceComputerComponent> Computer;

	FTimerHandle AutoStartTimer;
};
