// A9CareerWidget.h
// PERSONNEL FILE: karton dosya içinde sicil, belgeler, armalar, madalyalar, uçuş tulumu ve arma atölyesi.
// Ana menünün üstünde açılır, doğrudan çizilir (1920x1080 referans kare). Girdiyi ana menü iletir.
#pragma once

#include "Blueprint/UserWidget.h"
#include "Career/A9CareerFile.h"
#include "CoreMinimal.h"
#include "A9CareerWidget.generated.h"

class UTexture2D;
struct FStandaloneCompositeFont;

UCLASS()
class AETHER9_API UA9CareerWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Ses: 0 gezinme, 1 onay, 2 geri. */
	void Setup(const TSharedPtr<FStandaloneCompositeFont>& InFont, TFunction<void(int32)> InSound);
	void Open();
	/** Yeni kariyerin başvuru formu; aynı dosyanın ilk sayfası. */
	void OpenForm();
	/** 0 sürüyor, 1 imzalandı, 2 hızlı başlangıç. Okununca sıfırlanır. */
	int32 TakeFormResult() { const int32 R = FormResult; FormResult = 0; return R; }
	void Close();
	/** Dönüş: dosya kapanmak istiyorsa false. */
	bool HandleKey(const FKey& Key, bool bRepeat);
	void HandleChar(TCHAR Char);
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
	enum class ETab : uint8 { Record, Certificates, Patches, Medals, Suit, Workshop, Count };
	enum class EHit : uint8 { Tab, Row, Answer, Prev, Next, Act };
	struct FHit { FBox2D Box; EHit Kind; int32 Param; };
	struct FPen;

	void PaintRecord(FPen& P) const;
	void PaintCertificates(FPen& P) const;
	void PaintPatches(FPen& P) const;
	void PaintMedals(FPen& P) const;
	void PaintSuit(FPen& P, float X, float Y, float Size, bool bEdit) const;
	void PaintSuitPage(FPen& P) const;
	void PaintWorkshop(FPen& P) const;
	void PaintExam(FPen& P) const;
	void PaintForm(FPen& P) const;
	bool FormKey(const FKey& Key, bool bRepeat);
	void FormAct();
	void PaintNeeds(FPen& P, int32 Item, float X, float Y, float W) const;
	void PaintCustom(FPen& P, const FA9CustomPatch& C, float X, float Y, float Size, float Alpha) const;
	void PaintWorn(FPen& P, const FString& Id, float X, float Y, float Size) const;

	int32 RowCount() const;
	void Go(ETab T);
	void Step(int32 Direction);
	void Act();
	void StartPaper(int32 Paper);
	void NextQuestion();
	int32 AnswerOf(int32 Shown) const;
	TArray<int32> List() const;
	void Sound(int32 Which) const { if (SoundFn) { SoundFn(Which); } }

	UPROPERTY(Transient) TObjectPtr<UTexture2D> Patches;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Pins;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Cloth;
	TSharedPtr<FStandaloneCompositeFont> Face;
	TFunction<void(int32)> SoundFn;
	mutable TArray<FHit> Hits;
	mutable float RefScale = 1.f;
	mutable FVector2D RefOffset = FVector2D::ZeroVector;
	ETab Tab = ETab::Record;
	int32 Sel[static_cast<int32>(ETab::Count)] = {};
	int32 Design = 0;
	bool bTyping = false;
	bool bPad = false;
	float Reveal = 0.f, Stamped = 9.f, Time = 0.f;
	// Yazılı sınav
	int32 Exam = -1, Question = 0, Choice = 0, Right = 0, Seed = 0;
	int32 Answered = -1;
	// Başvuru formu: 0 ad, 1 ülke, 2 geçmiş, 3 imza, 4 hızlı başlangıç
	bool bForm = false, bAccepted = false;
	int32 FormRow = 0, FormResult = 0, FormPast = 1, FormCountry = 0, FormName = -1;
};
