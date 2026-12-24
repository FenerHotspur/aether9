// A9BaseBoardWidget.h
// Üs panosu: solda satırlar, sağda ayrıntı. Yalnız çizer; girdiyi AA9BaseSite okur.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9BaseBoardWidget.generated.h"

struct FA9BoardRow { FString Text, Value; bool bEnabled = true; bool bHead = false; };

UCLASS()
class AETHER9_API UA9BaseBoardWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	FString Title, Sub, Foot;
	/** Belgenin sağ üst köşesi: hangi tesisin panosu. */
	FString Place = TEXT("MOON BASE");
	TArray<FA9BoardRow> Rows;
	TArray<FString> Side;
	int32 Selected = 0;
	bool bOpen = false;
	/** Pano kapalıyken kargo inişinin ve dinlenmenin kısa yazıları. */
	TArray<FString> Strip;
	/** Açık renk duvarlı odalarda satırların altına altyazıdaki gibi koyu şerit. */
	bool bPlate = false;
	/** Şeridi yukarı alır (ekran boyunun payı): altyazı varken üst üste binmesin. */
	float Lift = 0.f;
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};
