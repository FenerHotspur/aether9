// A9QuietWidget.cpp

#include "UI/A9QuietWidget.h"

#include "Language/A9Language.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Type.h"

int32 UA9QuietWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const FVector2D S = G.GetLocalSize();
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	if (Bars > 0.f)
	{
		const double H = FMath::Max(0.0, (S.Y - S.X / 2.39) * 0.5) * Bars;
		if (H > 1.0)
		{
			FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(S.X, H), FSlateLayoutTransform(FVector2f(0.f, 0.f))), White, ESlateDrawEffect::None, FLinearColor::Black);
			FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(S.X, H), FSlateLayoutTransform(FVector2f(0.f, S.Y - H))), White, ESlateDrawEffect::None, FLinearColor::Black);
		}
	}
	if (Alpha > 0.01f && A9Type::Words())
	{
		const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
		auto Line = [&](const FString& Raw, int32 Size, double Y, const FLinearColor& C)
		{
			const FString T = A9Language::T(Raw);
			if (T.IsEmpty()) { return; }
			const FSlateFontInfo F = A9Type::Font(A9Type::EFace::Light, Size * 1.2, 110);
			const FVector2D W = Measure->Measure(T, F);
			const FVector2f P((S.X - W.X) * 0.5, Y);
			FSlateDrawElement::MakeText(Out, Layer + 2, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(P + FVector2f(1.5f, 1.5f))), T, F, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.7f * Alpha));
			FSlateDrawElement::MakeText(Out, Layer + 3, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(P)), T, F, ESlateDrawEffect::None, FLinearColor(C.R, C.G, C.B, Alpha));
		};
		Line(A, 24, S.Y * 0.775, FLinearColor(0.88f, 0.86f, 0.80f));
		Line(B, 15, S.Y * 0.775 + 46.0, FLinearColor(0.62f, 0.62f, 0.58f));
	}
	return Layer + 3;
}
