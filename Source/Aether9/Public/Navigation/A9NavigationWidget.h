// A9NavigationWidget.h
// Cam nişangâhı: pusula şeridi, hedef işareti, kadraj dışı ok, flight director ve ölçülen değerler.
// Tek widget, tek çizim geçişi; çalışırken yeni widget kurulmaz. Yerleşim her karede etkin kameradan hesaplanır.
// Kabinde yalnızca ön camın içinde çizilir (cama yansıyan nişangâh gibi başla birlikte kayar), panele taşmaz.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9NavigationWidget.generated.h"

class UA9NavigationSubsystem;

UCLASS()
class AETHER9_API UA9NavigationWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetSource(UA9NavigationSubsystem* In) { Source = In; }
	/** Kadraj poligonunu dikdörtgene kırpar ve ortasına doğru daraltır (saf hesap). */
	static TArray<FVector2D> ClipToRect(const TArray<FVector2D>& Poly, const FVector2D& Min, const FVector2D& Max, float Shrink);
	FString DebugState() const { return Debug; }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bParentEnabled) const override;

private:
	TWeakObjectPtr<UA9NavigationSubsystem> Source;
	float Alpha = 0.f;
	/** 0 = kadrajda, 1 = kenarda; geçiş yumuşak. */
	float Edge = 0.f;
	uint8 LastMode = 255;
	float Occluded = 0.f;
	float OccludeTimer = 0.f;
	FVector2D Cue = FVector2D::ZeroVector;
	mutable bool bPaintInside = true;
	mutable FString Debug;
};
