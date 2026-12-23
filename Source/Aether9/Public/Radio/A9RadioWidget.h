// A9RadioWidget.h
// AETHER9 WORLD RADIO: 1960'ların alıcısı. Yalnız çizer ve tuşları UA9RadioSubsystem'e iletir.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9RadioWidget.generated.h"

UCLASS()
class AETHER9_API UA9RadioWidget : public UUserWidget
{
	GENERATED_BODY()

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
	virtual void NativeTick(const FGeometry& G, float Dt) override;
	virtual FReply NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E) override;

private:
	float Needle = 0.f;
	float Meter = 0.f;
	float Dial = 0.f;
	float Time = 0.f;
	bool bPad = false;
};
