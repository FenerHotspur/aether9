// A9CodexWidget.h
// Codex: bilgi arşivi ekranı. Görünüş ve kullanım Historical Missions arşivinin aynısıdır (renkler, yazı, panel, köşe çizgileri, tarama satırları):
// sol bölümler, orta liste, sağ kart; sayfada solda teknik çizim ve ölçüler, sağda metin. Girdiyi ana menü iletir; odak menüde kalır.
#pragma once

#include "Blueprint/UserWidget.h"
#include "Codex/A9Codex.h"
#include "CoreMinimal.h"
#include "A9CodexWidget.generated.h"

struct FStandaloneCompositeFont;

UCLASS()
class AETHER9_API UA9CodexWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Ses: 0 gezinme, 1 onay, 2 geri. */
	void Setup(const TSharedPtr<FStandaloneCompositeFont>& InFont, TFunction<void(int32)> InSound);
	void Open();
	void Close();
	/** Dönüş: ekran kapanmak istiyorsa false. */
	bool HandleKey(const FKey& Key, bool bRepeat);
	bool HandleClick(const FVector2D& ScreenPos);
	void HandleHover(const FVector2D& ScreenPos);
	void HandleWheel(float Delta);
	bool Back();
	bool OpenEntry(const FString& Id);
	void SetChapter(int32 C);
	void Scroll(float Lines);
	FString GetDebugState() const;

protected:
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements,
		int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	enum class EHit : uint8 { Chapter, Row, Open, Link, Back };
	struct FHit { FBox2D Box; EHit Kind; int32 Param; };
	struct FPen;

	void PaintList(FPen& P) const;
	void PaintPage(FPen& P) const;
	void PaintDiagram(FPen& P, const FA9CodexEntry& E, float X, float Y, float Scale, float Alpha) const;
	void Fill();
	void Move(int32 Delta);
	void Show(int32 Entry, bool bRemember);
	void PressLink();
	const FA9CodexEntry* Current() const;
	const FA9CodexEntry* PageEntry() const;
	const FHit* HitAt(const FVector2D& ScreenPos) const;
	void Sound(int32 Which) const { if (SoundFn) { SoundFn(Which); } }

	TSharedPtr<FStandaloneCompositeFont> Face;
	TFunction<void(int32)> SoundFn;
	TMap<FString, float> Facts;
	TArray<int32> Rows;                  // bölümün sayfaları (A9Codex::All sırası)
	TArray<TPair<FString, FString>> LiveRows;
	TArray<int32> History;
	mutable TArray<FHit> Hits;
	mutable float RefScale = 1.f, TextHeight = 0.f;
	mutable FVector2D RefOffset = FVector2D::ZeroVector;
	int32 Chapter = 0, Sel = 0, Top = 0, Page = INDEX_NONE, LinkSel = 0;
	bool bPad = false;
	float Time = 0.f, Reveal = 0.f, Offset = 0.f, LiveIn = 0.f;
};
