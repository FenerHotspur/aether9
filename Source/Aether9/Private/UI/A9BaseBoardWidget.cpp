// A9BaseBoardWidget.cpp

#include "UI/A9BaseBoardWidget.h"

#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Tablet.h"
#include "UI/A9Type.h"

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
		const FSlateFontInfo F = A9Type::Style(Face, FMath::Max(8, FMath::RoundToInt(Size * K)));
		const FVector2D W = Measure->Measure(T, F);
		if (Align == 1) { X -= W.X * 0.5; }
		if (Align == 2) { X -= W.X; }
		FSlateDrawElement::MakeText(Out, Layer + 2, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(FVector2f(X + 1.5, Y + 1.5))), T, F, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.8f));
		FSlateDrawElement::MakeText(Out, Layer + 3, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(FVector2f(X, Y))), T, F, ESlateDrawEffect::None, C);
		return W.X;
	};
	if (!bOpen)
	{
		{
			FString All;
			for (const FString& Row : Strip) { if (!Row.IsEmpty()) { All += (All.IsEmpty() ? TEXT("") : TEXT("      ")) + Row; } }
			if (!All.IsEmpty()) { UA9TabletSubsystem::Here(this, All); }
		}
		if (!A9Type::Words())
		{
			// Yazısız kip: yalnız ilk tuş. Oyuncudan 1 ya da 2 istenen yerde seçenekler okunmalıdır, onlar kalır.
			if (Strip.Num() > 1 && Strip[0].StartsWith(TEXT("1   "))) { FA9Pen Q(Out, G, Layer); double Yq = S.Y * (0.80 - Lift); for (const FString& Row : Strip) { Q.Prompt(Row.Left(1) + TEXT(": ") + A9Language::T(Row.Mid(4)), S.X * 0.5, Yq, 16.0, FA9Pen::Ivory, FA9Pen::Amber); Yq += 36.0 * Q.K; } return Layer + 4; }
			for (const FString& Row : Strip) { if (const FString Key = FA9Pen::KeyOnly(A9Gamepad::Prompt(Row)); !Key.IsEmpty()) { FA9Pen Q(Out, G, Layer); Q.Prompt(Key, S.X * 0.5, S.Y * 0.80, 16.0, FA9Pen::Ivory, FA9Pen::Amber); break; } }
			return Layer + 4;
		}
		// İlk satır ad ya da sayı (ince, harf arası açık), sonrakiler düğmeler. Açık duvarlı odada arkada yumuşak bir gölge.
		FA9Pen P(Out, G, Layer);
		const FSlateFontInfo F = A9Type::Font(A9Type::EFace::Light, 23.0 * P.K, 90);
		double Y = S.Y * (0.80 - Lift), Deep = 0.0;
		for (int32 i = 0; i < Strip.Num(); ++i) { if (!Strip[i].IsEmpty()) { Deep = (i == 0 ? 36.0 : 40.0 + 36.0 * i) * P.K; } }
		if (bPlate && Deep > 0.0) { const double From = Strip[0].IsEmpty() ? 36.0 * P.K : -4.0 * P.K; for (int32 q = 0; q < 4; ++q) { const double In = q * 36.0 * P.K; P.Box(S.X * 0.5 - 430.0 * P.K + In, Y + From, 860.0 * P.K - In * 2.0, Deep - From + 4.0 * P.K, FLinearColor(0.f, 0.f, 0.f, 0.17f)); } }
		for (int32 i = 0; i < Strip.Num(); ++i)
		{
			const FString T = A9Language::T(A9Gamepad::Prompt(Strip[i]));
			if (i == 0) { P.Text(T, F, S.X * 0.5, Y, FA9Pen::Ivory, 0.5); Y += 40.0 * P.K; }
			else { P.Prompt(T, S.X * 0.5, Y, 16.0, FA9Pen::Ivory, FA9Pen::Amber); Y += 36.0 * P.K; }
		}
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
		const FSlateFontInfo F = A9Type::Style(TEXT("Regular"), FMath::Max(8, FMath::RoundToInt((bHead ? 19 : 15) * K)));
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
