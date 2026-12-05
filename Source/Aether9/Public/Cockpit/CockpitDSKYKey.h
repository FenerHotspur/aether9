// CockpitDSKYKey.h
// DSKY tuşu: yaylı basmalı buton (ABaseCockpitSwitch / PushButton). Basıldığında aracın
// güdüm bilgisayarına (UGuidanceComputerComponent::PressKey) tuşu iletir. Üstünde
// tuş etiketini (VERB, NOUN, 7, ENTR...) TextRender ile taşır.

#pragma once

#include "CoreMinimal.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "CockpitDSKYKey.generated.h"

class UGuidanceComputerComponent;
class UMaterialInterface;
class UTextRenderComponent;

/** Güdüm bilgisayarında karşılığı olmayan Apollo tuşları (+, -, KEY REL) için. */
UENUM(BlueprintType)
enum class EDSKYKeyBinding : uint8
{
	Computer,   // Key/Digit güdüm bilgisayarına gider
	Unassigned  // Mekanik olarak çalışır, bilgisayar henüz yorumlamaz
};

UCLASS(Blueprintable)
class AETHER9_API ACockpitDSKYKey : public ABaseCockpitSwitch
{
	GENERATED_BODY()

public:
	ACockpitDSKYKey();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY")
	EDSKYKeyBinding Binding = EDSKYKeyBinding::Computer;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (EditCondition = "Binding == EDSKYKeyBinding::Computer"))
	EDSKYKey Key = EDSKYKey::Digit;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (ClampMin = "0", ClampMax = "9"))
	int32 Digit = 0;

	/** Tuş üstündeki yazı (ör. "VERB", "7", "KEY\nREL"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY")
	FString Legend;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY")
	TObjectPtr<UMaterialInterface> LegendMaterial;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "DSKY", meta = (ClampMin = "0.1"))
	float LegendSize = 0.55f;

protected:
	virtual void BeginPlay() override;
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UTextRenderComponent> LegendText;

private:
	UFUNCTION()
	void HandleSwitchChanged(ABaseCockpitSwitch* Switch, int32 NewPosition, float NormalizedValue);

	void ApplyLegend();

	UPROPERTY(Transient)
	TObjectPtr<UGuidanceComputerComponent> Computer;
};
