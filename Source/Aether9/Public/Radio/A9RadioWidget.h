// A9RadioWidget.h
// AETHER9 WORLD RADIO: tek satırlık kaset. İki makara, parça, ses; dokunulmazsa kaybolur. Yalnız çizer ve tuşları UA9RadioSubsystem'e iletir.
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
	float Turn = 0.f;     // makara açısı
	float Speed = 0.f;
	float Glow = 0.f;
	float Time = 0.f;
	float Idle = 0.f;     // son tuştan beri
	bool bTouched = false;
	bool bPad = false;
};
