// A9MomentWidget.h - önemli anların ekrandaki hâli: harf harf çizilen yazı, saç teli çizgi, az toz. Girdi almaz, oynanışı durdurmaz.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "Presentation/A9Moment.h"
#include "A9MomentWidget.generated.h"

UCLASS()
class AETHER9_API UA9MomentWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** InT: kartın yaşı, s. bReduced: toz, kayma ve ışık geçişi yok; yalnız belirir ve söner. */
	void Set(const FA9MomentCard* InCard, double InT, bool bInReduced, float InRaise);

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
	FA9MomentCard Card;
	bool bAny = false, bReduced = false;
	double T = 0.0;
	float Raise = 0.f;           // altyazı varken alttaki kart yukarı çekilir
	/** Harf genişlikleri: kart değişince bir kez ölçülür. */
	mutable TMap<FString, TArray<float>> Widths;
};
