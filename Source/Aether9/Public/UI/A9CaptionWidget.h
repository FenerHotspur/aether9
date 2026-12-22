// A9CaptionWidget.h
// Telsiz altyazısı. Ekranda yapay UI yok kuralı sürer: yalnızca Options > Audio > Radio Captions açıkken görünür (varsayılan kapalı).

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9CaptionWidget.generated.h"

class UBorder;
class UTextBlock;

UCLASS()
class AETHER9_API UA9CaptionWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Telsiz satırının metnini Seconds saniye gösterir. Metni olmayan satır için false. */
	bool ShowLine(FName Line, float Seconds);
	void HideLine();
	static FString TextFor(FName Line);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	UPROPERTY(Transient) TObjectPtr<UBorder> Box;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Text;
	float Remaining = 0.f;
};
