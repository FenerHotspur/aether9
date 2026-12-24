// A9CaptionWidget.h
// Telsiz sözlerinin metin tablosu. Çizimi A9Subtitle yapar (25 Aralık 2026'ya kadar kendi kutusunu çiziyordu).

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "A9CaptionWidget.generated.h"

UCLASS()
class AETHER9_API UA9CaptionWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Konuşan ve söz, İngilizce. Metni olmayan satır için false. */
	static bool Row(FName Line, FString& Who, FString& Text);
	/** "HOUSTON:  ..." */
	static FString TextFor(FName Line);
	static TArray<FName> All();
};
