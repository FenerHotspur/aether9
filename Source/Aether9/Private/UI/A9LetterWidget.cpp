// A9LetterWidget.cpp

#include "UI/A9LetterWidget.h"

#include "Gamepad/A9PadGuide.h"
#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Letters/A9Letters.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

namespace
{
	constexpr float SheetW = 900.f, SheetH = 960.f, Margin = 96.f, LetterPx = 24.f, LetterLine = 33.f;
	FLinearColor PaperRgb(uint8 R, uint8 G, uint8 B, float A) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; }
	const FSlateBrush* PaperBrush() { static FSlateBrush B; B.DrawAs = ESlateBrushDrawType::Image; return &B; }
}

void UA9LetterWidget::Open(int32 InLetter)
{
	Letter = InLetter;
	Shown = 0.f;
	A9Letters::MarkRead(Letter);
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UA9LetterWidget::OpenReply(const FString& Date, const FString& Greet, const FString& Body, const FString& CloseLine, const FString& Sign)
{
	Letter = -1; bReply = true; Shown = 0.f;
	ReplyText[0] = Date; ReplyText[1] = Greet; ReplyText[2] = Body; ReplyText[3] = CloseLine; ReplyText[4] = Sign;
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UA9LetterWidget::Close()
{
	Letter = -1;
	bReply = false;
	SetVisibility(ESlateVisibility::Collapsed);
}

void UA9LetterWidget::NativeTick(const FGeometry& MyGeometry, float Dt)
{
	Super::NativeTick(MyGeometry, Dt);
	if (IsOpen() && Shown < 1.f) { Shown = FMath::Min(1.f, Shown + FMath::Min(Dt, 0.05f) * 2.6f); }
	if (IsOpen()) { InvalidateLayoutAndVolatility(); }
}

int32 UA9LetterWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	if (!bReply && !A9Letters::All().IsValidIndex(Letter)) { return Layer; }
	FA9Letter L = A9Letters::All()[bReply ? 0 : Letter];
	if (bReply) { L.Date = *ReplyText[0]; L.Open = *ReplyText[1]; L.Body = *ReplyText[2]; L.Close = *ReplyText[3]; L.Sign = *ReplyText[4]; }
	const FVector2D Size = G.GetLocalSize();
	const float S = static_cast<float>(FMath::Min(Size.X / 1920.0, Size.Y / 1080.0)), Ease = 1.f - FMath::Pow(1.f - Shown, 3.f);
	const FVector2f O(static_cast<float>((Size.X - 1920.0 * S) * 0.5), static_cast<float>((Size.Y - 1080.0 * S) * 0.5));
	auto Geo = [&](float X, float Y, float W, float H) { return G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(S, FVector2f(O.X + X * S, O.Y + Y * S))); };
	auto Rect = [&](int32 At, float X, float Y, float W, float H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, At, Geo(X, Y, W, H), PaperBrush(), ESlateDrawEffect::None, C); };
	FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(), PaperBrush(), ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.72f * Ease));
	const float X = (1920.f - SheetW) * 0.5f, Y = (1080.f - SheetH) * 0.5f - 14.f + (1.f - Ease) * 46.f;
	for (int32 i = 6; i > 0; --i) { Rect(Layer + 2, X - i * 3.f + 6.f, Y - i * 2.f + 12.f, SheetW + i * 6.f, SheetH + i * 5.f, FLinearColor(0.f, 0.f, 0.f, 0.075f * Ease)); }
	Rect(Layer + 3, X, Y, SheetW, SheetH, PaperRgb(0xE6, 0xDC, 0xC4, Ease));
	// Zarftan çıkmış kâğıt: iki kat izi ve koyulaşmış kenarlar.
	for (int32 i = 1; i < 3; ++i) { const float F = Y + SheetH * i / 3.f; Rect(Layer + 4, X, F, SheetW, 1.5f, PaperRgb(0x9A, 0x8B, 0x6C, 0.42f * Ease)); Rect(Layer + 4, X, F + 1.5f, SheetW, 9.f, PaperRgb(0xFF, 0xF8, 0xE4, 0.24f * Ease)); Rect(Layer + 4, X, F - 9.f, SheetW, 9.f, PaperRgb(0xB8, 0xA8, 0x86, 0.13f * Ease)); }
	for (int32 i = 0; i < 5; ++i) { const FLinearColor C = PaperRgb(0x8F, 0x79, 0x52, 0.055f * Ease); const float W = 6.f + i * 9.f; Rect(Layer + 4, X, Y, W, SheetH, C); Rect(Layer + 4, X + SheetW - W, Y, W, SheetH, C); Rect(Layer + 4, X, Y, SheetW, W, C); Rect(Layer + 4, X, Y + SheetH - W, SheetW, W, C); }

	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Mono", FMath::RoundToInt(LetterPx * 0.75f));
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FLinearColor Ink = PaperRgb(0x2A, 0x26, 0x24, 0.93f * Ease);
	auto Text = [&](float Tx, float Ty, const FString& T, const FLinearColor& C) { FSlateDrawElement::MakeText(Out, Layer + 5, Geo(Tx, Ty, SheetW, LetterLine), T, Font, ESlateDrawEffect::None, C); };
	auto Wide = [&](const FString& T) { return static_cast<float>(Measure->Measure(T, Font, 1.f).X); };
	const float Left = X + Margin, Room = SheetW - Margin * 2.f;
	float At = Y + 72.f;
	const FString Date = A9Language::T(L.Date);
	Text(Left + Room - Wide(Date), At, Date, Ink);
	At += LetterLine * 1.6f;
	Text(Left, At, A9Language::T(L.Open), Ink);
	At += LetterLine * 1.35f;
	TArray<FString> Parts;
	FString(L.Body).ParseIntoArray(Parts, TEXT("\n"));
	for (const FString& P : Parts)
	{
		TArray<FString> Words;
		A9Language::T(P).ParseIntoArray(Words, TEXT(" "));
		FString Line;
		for (const FString& W : Words)
		{
			const FString Try = Line.IsEmpty() ? W : Line + TEXT(" ") + W;
			if (Wide(Try) > Room) { Text(Left, At, Line, Ink); At += LetterLine; Line = W; } else { Line = Try; }
		}
		if (!Line.IsEmpty()) { Text(Left, At, Line, Ink); At += LetterLine; }
		At += LetterLine * 0.38f;
	}
	At += LetterLine * 0.25f;
	Text(Left + Room * 0.52f, At, A9Language::T(L.Close), Ink);
	Text(Left + Room * 0.52f, At + LetterLine * 1.15f, A9Language::T(L.Sign), Ink);
	const FString Hint = A9Language::T(A9Gamepad::Prompt(UA9PadGuide::Gate(this, TEXT("Esc: Put the letter away"))));
	const FSlateFontInfo Small = FCoreStyle::GetDefaultFontStyle("Regular", 13);
	FSlateDrawElement::MakeText(Out, Layer + 5, Geo(960.f - static_cast<float>(Measure->Measure(Hint, Small, 1.f).X) * 0.5f, 1042.f, 400.f, 24.f), Hint, Small, ESlateDrawEffect::None, FLinearColor(0.8f, 0.77f, 0.7f, 0.8f * Ease));
	return Layer + 5;
}
