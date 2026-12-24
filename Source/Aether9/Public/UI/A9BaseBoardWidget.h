// A9BaseBoardWidget.h
// Üs panosu: solda satırlar, sağda ayrıntı. Yalnız çizer; girdiyi AA9BaseSite okur.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9BaseBoardWidget.generated.h"

struct FA9BoardRow { FString Text, Value; bool bEnabled = true; bool bHead = false; int32 Icon = -1; };

/** Kısa bildirim: tür rengi, simgeyi ve başlığı belirler; hiçbir zaman yalnız renk konuşmaz. */
struct FA9Card
{
	enum EKind : uint8 { Info, Mission, Crew, Discovery, Warning, Critical, Research, Unlocked };
	uint8 Kind = Info;
	FString Text;
	float Age = 0.f;
};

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
	/** Sıradaki bildirimler; aynı anda en çok üçü görünür. */
	TArray<FA9Card> Cards;
	void AgeCards(float Dt);
	/** Pano kapalıyken kargo inişinin ve dinlenmenin kısa yazıları. */
	TArray<FString> Strip;
	/** Açık renk duvarlı odalarda satırların altına altyazıdaki gibi koyu şerit. */
	bool bPlate = false;
	/** Şeridi yukarı alır (ekran boyunun payı): altyazı varken üst üste binmesin. */
	float Lift = 0.f;
	void Redraw() { Invalidate(EInvalidateWidgetReason::Paint); }

protected:
	void PaintCards(const FGeometry& G, FSlateWindowElementList& Out, int32 Layer) const;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
};
