// A9QuietWidget.h
// Sinematik satırlar: iki satır yazı ve ince üst / alt bant. Yalnız sessiz an ve Dünya'yı izleme sırasında görünür.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9QuietWidget.generated.h"

UCLASS()
class AETHER9_API UA9QuietWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void Set(const FString& InA, const FString& InB, float InAlpha, float InBars) { A = InA; B = InB; Alpha = InAlpha; Bars = InBars; Invalidate(EInvalidateWidgetReason::Paint); }

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;

private:
	FString A, B;
	float Alpha = 0.f, Bars = 0.f;
};
