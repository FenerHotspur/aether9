// A9LetterWidget.h
// Evden mektup: daktiloyla yazılmış tek sayfa. Ana menünün üstünde açılır; girdiyi menü iletir. Doğrudan çizilir (1920x1080 referans).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9LetterWidget.generated.h"

UCLASS()
class AETHER9_API UA9LetterWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void Open(int32 InLetter);
	void Close();
	bool IsOpen() const { return Letter >= 0; }

protected:
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& MyCullingRect, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	int32 Letter = -1;
	float Shown = 0.f;
};
