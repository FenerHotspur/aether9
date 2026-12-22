// A9ArchiveWidget.h
// Historical Missions: ana menünün üstünde açılan endüstriyel arşiv terminali (liste, süzgeç, arama, zaman çizgisi, dosya sayfası).
// Doğrudan çizilir (NativePaint, 1920x1080 referans kare). Girdiyi sahibi olan ana menü iletir; odak menüde kalır.

#pragma once

#include "CoreMinimal.h"
#include "Archive/A9HistoricalArchive.h"
#include "Blueprint/UserWidget.h"
#include "A9ArchiveWidget.generated.h"

class UTexture2D;
struct FStandaloneCompositeFont;

UCLASS()
class AETHER9_API UA9ArchiveWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Ses: 0 gezinme, 1 onay, 2 geri veya kapalı düğme. */
	void Setup(const TSharedPtr<FStandaloneCompositeFont>& InFont, TFunction<void(int32)> InSound);
	void Open();
	void Close();

	/** Dönüş: arşiv kapanmak istiyorsa false. */
	bool HandleKey(const FKey& Key, bool bRepeat);
	void HandleChar(TCHAR Char);
	bool HandleClick(const FVector2D& ScreenPos);
	void HandleHover(const FVector2D& ScreenPos);
	void HandleWheel(float Delta);
	bool Back();

	void SetSearch(const FString& Text);
	bool OpenMission(const FString& Id);
	FString GetDebugState() const;

protected:
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements,
		int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	enum class EHit : uint8 { Row, Filter, FilterPrev, FilterNext, Timeline, Open, Launch, Back };
	struct FHit { FBox2D Box; EHit Kind; int32 Param; };
	struct FPen;

	void PaintList(FPen& P) const;
	void PaintDetail(FPen& P) const;
	void PaintTimeline(FPen& P) const;
	void PaintFrame(FPen& P) const;
	void Requery(bool bKeepSelection);
	void Move(int32 Delta);
	void JumpYear(int32 Direction);
	void StepFilter(int32 Row, int32 Direction);
	void PressLaunch();
	FString FilterValue(int32 Row) const;
	const FA9HistoricalMission* Current() const;
	UTexture2D* Image(const FString& Name) const;
	FVector2D ToRef(const FVector2D& ScreenPos) const;
	const FHit* HitAt(const FVector2D& ScreenPos) const;
	void Sound(int32 Which) const { if (SoundFn) { SoundFn(Which); } }

	UPROPERTY(Transient) TMap<FString, TObjectPtr<UTexture2D>> Images;
	TArray<FString> ImageOrder;
	TSharedPtr<FStandaloneCompositeFont> Face;
	TFunction<void(int32)> SoundFn;
	FA9ArchiveFilter Filter;
	TArray<int32> Shown;
	mutable TArray<FHit> Hits;
	mutable float RefScale = 1.f;
	mutable FVector2D RefOffset = FVector2D::ZeroVector;
	int32 Sel = 0;
	int32 Top = 0;
	int32 FilterRow = 0;
	bool bInFilters = false;
	bool bDetail = false;
	bool bPad = false;
	float Time = 0.f;
	float Settle = 0.f;
	float Reveal = 0.f;
	float Notice = 0.f;
};
