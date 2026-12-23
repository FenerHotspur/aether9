// A9BaseBoardWidget.cpp

#include "UI/A9BaseBoardWidget.h"

#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

int32 UA9BaseBoardWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const FVector2D S = G.GetLocalSize();
	const float K = FMath::Max(0.55f, static_cast<float>(S.Y / 1080.0));
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FLinearColor Ivory(0.86f, 0.84f, 0.76f), Dim(0.50f, 0.50f, 0.47f), Amber(1.f, 0.60f, 0.20f);
	auto Box = [&](double X, double Y, double W, double H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, C); };
	auto Text = [&](const FString& Raw, int32 Size, double X, double Y, const FLinearColor& C, const TCHAR* Face = TEXT("Regular"), int32 Align = 0)
	{
		const FString T = A9Language::T(Raw);
		if (T.IsEmpty()) { return 0.0; }
		const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(Face, FMath::Max(8, FMath::RoundToInt(Size * K)));
		const FVector2D W = Measure->Measure(T, F);
		if (Align == 1) { X -= W.X * 0.5; }
		if (Align == 2) { X -= W.X; }
		FSlateDrawElement::MakeText(Out, Layer + 2, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(FVector2f(X + 1.5, Y + 1.5))), T, F, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.8f));
		FSlateDrawElement::MakeText(Out, Layer + 3, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(FVector2f(X, Y))), T, F, ESlateDrawEffect::None, C);
		return W.X;
	};
	if (!bOpen)
	{
		double Y = S.Y * (0.80 - Lift);
		bool bAny = false;
		for (const FString& Row : Strip) { bAny |= !Row.IsEmpty(); }
		if (bPlate && bAny) { const bool bHead = !Strip[0].IsEmpty(); Box(S.X * 0.5 - 470.0 * K, Y + (bHead ? -6.0 : 28.0) * K, 940.0 * K, (bHead ? 76.0 : 40.0) * K, FLinearColor(0.f, 0.f, 0.f, 0.55f)); }
		for (int32 i = 0; i < Strip.Num(); ++i) { Text(A9Gamepad::Prompt(Strip[i]), i == 0 ? 20 : 16, S.X * 0.5, Y, i == 0 ? Ivory : Dim, TEXT("Regular"), 1); Y += (i == 0 ? 34 : 27) * K; }
		return Layer + 3;
	}
	const double L = S.X * 0.5 - 830.0 * K, T = 96.0 * K, W = 1660.0 * K, H = S.Y - 192.0 * K;
	Box(L, T, W, H, FLinearColor(0.008f, 0.009f, 0.011f, 0.93f));
	Box(L, T, W, 3.0 * K, FLinearColor(0.60f, 0.33f, 0.10f));
	Text(Title, 28, L + 44 * K, T + 26 * K, Ivory, TEXT("Light"));
	Text(Sub, 15, L + 44 * K, T + 76 * K, Dim);
	const double RowH = 41.0 * K, Top = T + 122 * K;
	const int32 Fit = FMath::Max(1, FMath::FloorToInt32((H - 190.0 * K) / RowH));
	const int32 First = FMath::Clamp(Selected - Fit / 2, 0, FMath::Max(0, Rows.Num() - Fit));
	const double LW = 960.0 * K;
	for (int32 i = First; i < FMath::Min(Rows.Num(), First + Fit); ++i)
	{
		const double Y = Top + (i - First) * RowH;
		const FA9BoardRow& R = Rows[i];
		if (R.bHead) { Text(R.Text, 13, L + 44 * K, Y + 14 * K, Amber); continue; }
		if (i == Selected) { Box(L + 28 * K, Y, LW - 20 * K, RowH - 4 * K, FLinearColor(0.10f, 0.075f, 0.045f, 1.f)); Box(L + 28 * K, Y, 4 * K, RowH - 4 * K, Amber); }
		const FLinearColor C = R.bEnabled ? Ivory : FLinearColor(0.34f, 0.34f, 0.32f);
		Text(A9Gamepad::Prompt(R.Text), 17, L + 52 * K, Y + 6 * K, C);
		Text(A9Gamepad::Prompt(R.Value), 14, L + LW - 8 * K, Y + 9 * K, i == Selected ? Amber : Dim, TEXT("Regular"), 2);
	}
	Box(L + LW + 22 * K, Top, 1.0, H - 200 * K, FLinearColor(0.20f, 0.19f, 0.17f));
	double Y = Top;
	for (const FString& Raw : Side)
	{
		const FString Line = Raw.StartsWith(TEXT("E: ")) ? A9Gamepad::Prompt(Raw) : Raw;
		const bool bHead = Line.StartsWith(TEXT("#"));
		// Uzun satırı sözcüklerden böl.
		TArray<FString> Words;
		A9Language::T(bHead ? Line.Mid(1) : Line).ParseIntoArray(Words, TEXT(" "));
		FString Now;
		const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(TEXT("Regular"), FMath::Max(8, FMath::RoundToInt((bHead ? 19 : 15) * K)));
		auto Flush = [&]() { Text(Now, bHead ? 19 : 15, L + LW + 48 * K, Y, bHead ? Ivory : FLinearColor(0.66f, 0.65f, 0.60f)); Y += (bHead ? 36 : 27) * K; Now.Reset(); };
		for (const FString& Word : Words)
		{
			if (!Now.IsEmpty() && Measure->Measure(Now + TEXT(" ") + Word, F).X > W - LW - 90 * K) { Flush(); }
			Now += (Now.IsEmpty() ? TEXT("") : TEXT(" ")) + Word;
		}
		if (Now.IsEmpty()) { Y += 12 * K; } else { Flush(); }
		if (Y > T + H - 70 * K) { break; }
	}
	Text(A9Gamepad::Prompt(Foot), 14, L + 44 * K, T + H - 40 * K, Dim);
	return Layer + 3;
}
