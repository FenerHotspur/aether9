// A9CrewWidget.h
// ASTRONAUT PERSONNEL & CREW SELECTION CENTER: aday kütüğü, kişi dosyası, ekip kurma ve seçim kuralları.
// Personel dosyasıyla (UA9CareerWidget) aynı karton dosya ve kâğıt dili; girdiyi ana menü iletir.
#pragma once

#include "Blueprint/UserWidget.h"
#include "CoreMinimal.h"
#include "A9CrewWidget.generated.h"

class UTexture2D;
struct FStandaloneCompositeFont;

UCLASS()
class AETHER9_API UA9CrewWidget : public UUserWidget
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
	FString GetDebugState() const;

protected:
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements,
		int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;

private:
	enum class EPage : uint8 { Registry, Dossier, Crew, Rules, Count };
	enum class EHit : uint8 { Page, Person, Post, Prev, Next, Filter, Propose, Sign };
	struct FHit { FBox2D Box; EHit Kind; int32 Param; };
	struct FPen;

	void PaintRegistry(FPen& P) const;
	void PaintDossier(FPen& P) const;
	void PaintCrew(FPen& P) const;
	void PaintRules(FPen& P) const;

	void Go(EPage To);
	void Turn(int32 Direction);
	void Propose();
	void Sign();
	bool Shows(int32 Candidate) const;
	void Sound(int32 Which) const { if (SoundFn) { SoundFn(Which); } }

	UPROPERTY(Transient) TObjectPtr<UTexture2D> Photos;
	TSharedPtr<FStandaloneCompositeFont> Face;
	TFunction<void(int32)> SoundFn;
	mutable TArray<FHit> Hits;
	mutable float RefScale = 1.f;
	mutable FVector2D RefOffset = FVector2D::ZeroVector;
	EPage Page = EPage::Registry, From = EPage::Registry;
	int32 Person = 0;
	/** 0-5 asıl ekip, 6-11 yedek ekip, 12 imza. */
	int32 PostAt = 0;
	int32 Filter = -1;
	bool bPad = false;
	float Reveal = 0.f, Stamped = 9.f;
};
