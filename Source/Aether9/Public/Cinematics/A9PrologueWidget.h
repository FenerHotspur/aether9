// A9PrologueWidget.h
// Açılış filminin yazıları: bölüm tarihleri, anlatıcı altyazısı, son başlık, sinema bantları ve karartma. Tek çizim geçişi.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9PrologueWidget.generated.h"

class UA9PrologueDirector;
struct FStandaloneCompositeFont;

UCLASS()
class AETHER9_API UA9PrologueWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetDirector(UA9PrologueDirector* In) { Director = In; }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bParentEnabled) const override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;

private:
	TWeakObjectPtr<UA9PrologueDirector> Director;
	TSharedPtr<FStandaloneCompositeFont> Face;
	UPROPERTY(Transient) FSlateBrush Badge;
	bool bGamepad = false;
};
