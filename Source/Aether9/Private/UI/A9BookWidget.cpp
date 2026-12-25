// A9BookWidget.cpp

#include "UI/A9BookWidget.h"

#include "Gamepad/A9PadGuide.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Gamepad/A9Gamepad.h"
#include "Language/A9Language.h"
#include "Library/A9Books.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Type.h"

namespace
{
	constexpr float PageW = 660.f, PageH = 900.f, Inner = 74.f, Outer = 78.f, TopM = 92.f, Pt = 25.f, RowH = 33.f;
	constexpr int32 PageRows = 22;
	/** Kitabın kendi yazısı: EB Garamond (OFL). Arayüzde kullanılmaz. */
	FSlateFontInfo BookFont(float Px)
	{
		static TSharedPtr<FStandaloneCompositeFont> Face;
		if (!Face.IsValid())
		{
			Face = MakeShared<FStandaloneCompositeFont>();
			FTypefaceEntry& E = Face->DefaultTypeface.Fonts.AddDefaulted_GetRef();
			E.Name = TEXT("Regular");
			E.Font = FFontData(FPaths::ProjectContentDir() / TEXT("Slate/Fonts/EBGaramond-Regular.ttf"), EFontHinting::Auto, EFontLoadingPolicy::LazyLoad);
		}
		return FSlateFontInfo(Face, Px * 0.75f, TEXT("Regular"));
	}
	FLinearColor BookRgb(uint8 R, uint8 G, uint8 B, float A) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; }
}

int32 UA9BookWidget::Spread(int32 From, TArray<FString>& L, TArray<FString>& R) const
{
	const TSharedRef<FSlateFontMeasure> M = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FSlateFontInfo F = BookFont(Pt);
	auto Wide = [&](const FString& S) { return static_cast<double>(M->Measure(S, F, 1.f).X); };
	const FString& T = A9Books::Text(Book);
	const int32 Mid = A9Books::Lay(T, From, PageW - Inner - Outer, PageRows, Wide, L);
	return A9Books::Lay(T, Mid, PageW - Inner - Outer, PageRows, Wide, R);
}

void UA9BookWidget::Open(int32 InBook, int32 InAt)
{
	Book = InBook;
	At = FMath::Clamp(InAt, 0, FMath::Max(0, A9Books::Text(Book).Len() - 1));
	Past.Reset();
	Shown = 0.f;
	Turned = 1.f;
	Next = Spread(At, Left, Right);
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UA9BookWidget::Close()
{
	Book = -1;
	SetVisibility(ESlateVisibility::Collapsed);
}

bool UA9BookWidget::Turn(int32 Way)
{
	if (Book < 0) { return false; }
	if (Way > 0)
	{
		if (Next >= A9Books::Text(Book).Len()) { return false; }
		Past.Add(At);
		At = Next;
	}
	else
	{
		if (At <= 0) { return false; }
		if (Past.Num()) { At = Past.Pop(); }
		else
		{
			// Kayıttan açılan kitapta geriye: yakındaki bir paragraf başından ileri dizilir.
			const FString& T = A9Books::Text(Book);
			int32 P = FMath::Max(0, At - FMath::Max(2600, (Next - At) * 5 / 4));
			while (P > 0 && T[P - 1] != TEXT('\n')) { --P; }
			TArray<FString> A, B;
			for (int32 k = 0; k < 40; ++k) { const int32 Q = Spread(P, A, B); if (Q >= At || Q <= P) { break; } P = Q; }
			At = P;
		}
	}
	Next = Spread(At, Left, Right);
	Turned = 0.f;
	return true;
}

void UA9BookWidget::NativeTick(const FGeometry& MyGeometry, float Dt)
{
	Super::NativeTick(MyGeometry, Dt);
	if (Book < 0) { return; }
	Shown = FMath::Min(1.f, Shown + FMath::Min(Dt, 0.05f) * 2.6f);
	Turned = FMath::Min(1.f, Turned + FMath::Min(Dt, 0.05f) * 5.f);
	InvalidateLayoutAndVolatility();
}

int32 UA9BookWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	if (Book < 0) { return Layer; }
	const FVector2D Size = G.GetLocalSize();
	const float S = static_cast<float>(FMath::Min(Size.X / 1920.0, Size.Y / 1080.0)), Ease = 1.f - FMath::Pow(1.f - Shown, 3.f);
	const FVector2f O(static_cast<float>((Size.X - 1920.0 * S) * 0.5), static_cast<float>((Size.Y - 1080.0 * S) * 0.5));
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	auto Geo = [&](float X, float Y, float W, float H) { return G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(S, FVector2f(O.X + X * S, O.Y + Y * S))); };
	auto Rect = [&](int32 L, float X, float Y, float W, float H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, Layer + L, Geo(X, Y, W, H), White, ESlateDrawEffect::None, C); };
	FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(), White, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.80f * Ease));
	const float Mid = 960.f, Y = (1080.f - PageH) * 0.5f - 22.f + (1.f - Ease) * 46.f;
	for (int32 i = 6; i > 0; --i) { Rect(2, Mid - PageW - i * 3.f, Y - i * 2.f + 14.f, PageW * 2.f + i * 6.f, PageH + i * 5.f, FLinearColor(0.f, 0.f, 0.f, 0.08f * Ease)); }
	// Deri kapak ve sayfa kenarları: okunan yere göre iki yandaki kalınlık değişir.
	const float Way = static_cast<float>(At) / FMath::Max(1, A9Books::Text(Book).Len()), Tl = 4.f + 16.f * Way, Tr = 4.f + 16.f * (1.f - Way);
	Rect(3, Mid - PageW - 30.f, Y - 12.f, PageW * 2.f + 60.f, PageH + 26.f, BookRgb(0x4A, 0x27, 0x18, Ease));
	Rect(3, Mid - PageW - 27.f, Y - 9.f, PageW * 2.f + 54.f, 2.f, BookRgb(0x86, 0x55, 0x33, Ease));
	for (float q = 0.f; q < Tl; q += 2.f) { Rect(4, Mid - PageW - q - 2.f, Y + q * 0.25f, 1.3f, PageH, BookRgb(0xC9, 0xB4, 0x8A, Ease)); }
	for (float q = 0.f; q < Tr; q += 2.f) { Rect(4, Mid + PageW + q, Y + q * 0.25f, 1.3f, PageH, BookRgb(0xC9, 0xB4, 0x8A, Ease)); }
	Rect(5, Mid - PageW, Y, PageW * 2.f, PageH, BookRgb(0xEA, 0xDF, 0xC5, Ease));
	for (int32 i = 0; i < 7; ++i)
	{
		// Cilt payının gölgesi, kenarların koyuluğu
		const float W = 8.f + i * 11.f;
		Rect(6, Mid - W, Y, W * 2.f, PageH, BookRgb(0x6B, 0x52, 0x33, 0.055f * Ease));
		Rect(6, Mid - PageW, Y, W, PageH, BookRgb(0x8F, 0x79, 0x52, 0.035f * Ease));
		Rect(6, Mid + PageW - W, Y, W, PageH, BookRgb(0x8F, 0x79, 0x52, 0.035f * Ease));
		Rect(6, Mid - PageW, Y + PageH - W, PageW * 2.f, W, BookRgb(0x8F, 0x79, 0x52, 0.03f * Ease));
	}
	Rect(6, Mid - 0.8f, Y, 1.6f, PageH, BookRgb(0x3A, 0x28, 0x18, 0.5f * Ease));

	const FSlateFontInfo F = BookFont(Pt), Small = BookFont(19.f);
	const TSharedRef<FSlateFontMeasure> M = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const float Ink = 0.93f * Ease * Turned;
	auto Text = [&](const FString& T, const FSlateFontInfo& Fo, float X, float Ty, float Align, float A) { if (T.IsEmpty()) { return; } const FVector2D W = M->Measure(T, Fo, 1.f); FSlateDrawElement::MakeText(Out, Layer + 7, Geo(X - static_cast<float>(W.X) * Align, Ty, static_cast<float>(W.X) + 4.f, static_cast<float>(W.Y)), T, Fo, ESlateDrawEffect::None, BookRgb(0x2A, 0x22, 0x1C, A)); };
	const FA9Book& B = A9Books::Book(Book);
	const float Xl = Mid - PageW + Outer, Xr = Mid + Inner;
	Text(FString(B.Author).ToUpper(), Small, Mid - PageW * 0.5f, Y + 42.f, 0.5f, 0.6f * Ease);
	Text(FString(B.Title).ToUpper(), Small, Mid + PageW * 0.5f, Y + 42.f, 0.5f, 0.6f * Ease);
	for (int32 i = 0; i < Left.Num(); ++i) { Text(Left[i], F, Xl, Y + TopM + i * RowH, 0.f, Ink); }
	for (int32 i = 0; i < Right.Num(); ++i) { Text(Right[i], F, Xr, Y + TopM + i * RowH, 0.f, Ink); }
	Text(FString::Printf(TEXT("%.1f %%"), Way * 100.f), Small, Mid + PageW * 0.5f, Y + PageH - 56.f, 0.5f, 0.55f * Ease);
	Text(B.Edition, Small, Mid - PageW * 0.5f, Y + PageH - 56.f, 0.5f, 0.55f * Ease);
	FA9Pen P(Out, G, Layer + 8);
	P.Prompt(A9Language::T(A9Gamepad::Prompt(UA9PadGuide::Gate(this, TEXT("Left / Right: Turn the page      Q: Close the book")))), Size.X * 0.5, Size.Y * 0.965, 15.0, FA9Pen::Ivory, FA9Pen::Amber);
	return Layer + 12;
}
