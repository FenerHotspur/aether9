// A9BookWidget.h
// Açık kitap: iki sayfa, sayfa numarası ve okunan yer. Girdiyi üs iletir. Doğrudan çizilir (1920x1080 referans).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9BookWidget.generated.h"

UCLASS()
class AETHER9_API UA9BookWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void Open(int32 InBook, int32 InAt);
	void Close();
	/** +1 sonraki, -1 önceki iki sayfa. false: kitabın ucu. */
	bool Turn(int32 Way);
	bool IsOpen() const { return Book >= 0; }
	int32 GetBook() const { return Book; }
	int32 GetAt() const { return At; }

protected:
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& MyCullingRect, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	int32 Spread(int32 From, TArray<FString>& L, TArray<FString>& R) const;
	int32 Book = -1;
	int32 At = 0;
	int32 Next = 0;
	float Shown = 0.f;
	float Turned = 1.f;
	TArray<FString> Left, Right;
	TArray<int32> Past;
};
