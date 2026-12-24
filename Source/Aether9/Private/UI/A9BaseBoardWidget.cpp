// A9BaseBoardWidget.cpp

#include "UI/A9BaseBoardWidget.h"

#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Engine/Texture2D.h"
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
	auto Box = [&](double X, double Y, double W, double H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, C); };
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
	// Açık pano: görev arşivinden çıkmış bir belge (sahibin direktifi, 24.12.2026). Ölçüler 1080 satırlık ekrana göre.
	auto Rgb = [](uint8 R, uint8 Gr, uint8 B, float A = 1.f) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, Gr, B)); C.A = A; return C; };
	const FLinearColor Ink = Rgb(33, 31, 29), Soft = Rgb(92, 86, 76), Blue = Rgb(38, 78, 122), Rule = Rgb(120, 110, 94), Faint = Rgb(140, 131, 114), Cream = Rgb(236, 228, 208), Gold = Rgb(240, 205, 140);
	auto Font = [&](A9Type::EFace Face, double Px, int32 Space = 0) { return A9Type::Font(Face, Px * 0.75 * K, Space); };      // Slate punto ister: 0.75 x piksel
	auto Wide = [&](const FString& T, const FSlateFontInfo& F) { return static_cast<double>(Measure->Measure(T, F).X); };
	auto Put = [&](const FString& T, const FSlateFontInfo& F, double X, double Mid, const FLinearColor& C, double Align = 0.0)
	{
		if (T.IsEmpty()) { return 0.0; }
		const FVector2D W = Measure->Measure(T, F);
		FSlateDrawElement::MakeText(Out, Layer + 4, G.ToPaintGeometry(FVector2f(W), FSlateLayoutTransform(FVector2f(static_cast<float>(X - W.X * Align), static_cast<float>(Mid - W.Y * 0.5)))), T, F, ESlateDrawEffect::None, C);
		return static_cast<double>(W.X);
	};
	auto Fit = [&](FString T, const FSlateFontInfo& F, double Room) { if (Wide(T, F) <= Room) { return T; } while (T.Len() > 1 && Wide(T + TEXT("..."), F) > Room) { T.LeftChopInline(1); } return T.TrimEnd() + TEXT("..."); };
	using EF = A9Type::EFace;
	const double L0 = S.X * 0.5 - 830.0 * K, T0 = 96.0 * K, W = 1660.0 * K, H = S.Y - 192.0 * K, L = L0 + 56.0 * K, R0 = L0 + W - 56.0 * K;
	// Kenarları kırılmış eski tablet: gövde, kâğıt sayfa ve üstünde köşesinden çatlamış cam (Tools/a9_tablet_cerceve.py).
	auto Sheet = [&](int32 I, double X, double Y, double Bw, double Bh, int32 Up, const FLinearColor& C, bool bTile)
	{
		static const TCHAR* const Names[3] = { TEXT("T_A9_Kagit"), TEXT("T_A9_TabletCerceve"), TEXT("T_A9_TabletCam") };
		static TWeakObjectPtr<UTexture2D> Kept[3];
		static bool bAsked[3] = { false, false, false };
		if (!bAsked[I]) { bAsked[I] = true; if (UTexture2D* Tx = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/_Project/UI/Menu/%s.%s"), Names[I], Names[I]), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Tx->AddToRoot(); Kept[I] = Tx; } }
		UTexture2D* Tx = Kept[I].Get();
		if (!Tx) { return false; }
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::Image;
		B.SetResourceObject(Tx);
		B.ImageSize = bTile ? FVector2D(1024.0 * K, 1024.0 * K) : FVector2D(Bw, Bh);
		if (bTile) { B.Tiling = ESlateBrushTileType::Both; }
		FSlateDrawElement::MakeBox(Out, Layer + Up, G.ToPaintGeometry(FVector2f(Bw, Bh), FSlateLayoutTransform(FVector2f(X, Y))), &B, ESlateDrawEffect::None, C);
		return true;
	};
	Box(0.0, 0.0, S.X, S.Y, FLinearColor(0.f, 0.f, 0.f, 0.45f));
	if (!Sheet(0, L0, T0, W, H, 2, FLinearColor(0.79f, 0.79f, 0.79f), true)) { FSlateDrawElement::MakeBox(Out, Layer + 2, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(L0, T0))), White, ESlateDrawEffect::None, Rgb(208, 198, 176)); }
	Sheet(2, L0, T0, W, H, 5, FLinearColor::White, false);
	Sheet(1, L0 - 90.0 * K, T0 - 78.0 * K, 1840.0 * K, H + 156.0 * K, 6, FLinearColor::White, false);
	auto Mark = [&](double X, double Y, double Bw, double Bh, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, Layer + 3, G.ToPaintGeometry(FVector2f(Bw, Bh), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, C); };
	const double Hair = FMath::Max(1.0, K);
	const FSlateFontInfo Tag = Font(EF::Medium, 19, 130), Item = Font(EF::Regular, 27, 10), ItemOn = Font(EF::Medium, 27, 10), Value = Font(EF::Regular, 23, 10), Num = Font(EF::Medium, 19, 20), Head = Font(EF::Serif, 38), Body = Font(EF::Regular, 24, 10);
	Put(A9Language::T(TEXT("AETHER9 MISSION ARCHIVE")), Tag, L, T0 + 42 * K, Soft);
	Put(A9Language::T(Place), Tag, R0, T0 + 42 * K, Soft, 1.0);
	Mark(L, T0 + 61 * K, R0 - L, 2.0 * Hair, Ink);
	Mark(L, T0 + 66 * K, R0 - L, Hair, Rule);
	const double Tw = Put(A9Language::T(Title), Font(EF::Serif, 54), L, T0 + 106 * K, Ink);
	Put(Fit(A9Language::T(Sub), Body, R0 - L - Tw - 40 * K), Body, R0, T0 + 114 * K, Soft, 1.0);
	const double RowH = 41.0 * K, Top = T0 + 158 * K, Lw = 930.0 * K, End = T0 + H - 62.0 * K;
	const int32 Room = FMath::Max(1, FMath::FloorToInt32((End - 14 * K - Top) / RowH));
	const int32 First = FMath::Clamp(Selected - Room / 2, 0, FMath::Max(0, Rows.Num() - Room));
	int32 No = 0;
	for (int32 i = 0; i < First; ++i) { No += Rows[i].bHead ? 0 : 1; }
	for (int32 i = First; i < FMath::Min(Rows.Num(), First + Room); ++i)
	{
		const FA9BoardRow& X = Rows[i];
		const double Y = Top + (i - First) * RowH, Mid = Y + RowH * 0.5;
		if (X.bHead)
		{
			const double Hw = Put(A9Language::T(X.Text), Tag, L, Mid + 4 * K, Blue);
			Mark(L + Hw + 16 * K, Mid + 5 * K, FMath::Max(0.0, Lw - Hw - 16 * K), Hair, FLinearColor(Blue.R, Blue.G, Blue.B, 0.6f));
			continue;
		}
		++No;
		const bool bOn = i == Selected;
		if (bOn) { Mark(L - 14 * K, Y + K, Lw + 28 * K, RowH - 2 * K, Ink); }
		const FLinearColor C = bOn ? Cream : (X.bEnabled ? Ink : Faint);
		Put(FString::Printf(TEXT("%02d"), No), Num, L, Mid, bOn ? Rgb(190, 178, 150) : (X.bEnabled ? Soft : Faint));
		const FString V = Fit(A9Language::T(A9Gamepad::Prompt(X.Value)), Value, Lw * 0.55);
		const double Vw = Put(V, Value, L + Lw, Mid, bOn ? Gold : (X.bEnabled ? Soft : Faint), 1.0);
		const double Aw = Put(Fit(A9Language::T(A9Gamepad::Prompt(X.Text)), bOn ? ItemOn : Item, Lw - 60 * K - Vw), bOn ? ItemOn : Item, L + 44 * K, Mid, C);
		if (!bOn && !V.IsEmpty())
		{
			const double From = L + 58 * K + Aw, To = L + Lw - Vw - 12 * K;
			for (double q = From; q < To; q += 9.0 * K) { Mark(q, Mid + 8 * K, 1.6 * Hair, 1.6 * Hair, FLinearColor(Rule.R, Rule.G, Rule.B, 0.7f)); }
		}
	}
	// Panodan taşan satırlar varsa yanda ince bir yer göstergesi.
	if (Rows.Num() > Room)
	{
		const double Hs = Room * RowH;
		Mark(L + Lw + 20 * K, Top, Hair, Hs, FLinearColor(Rule.R, Rule.G, Rule.B, 0.5f));
		Mark(L + Lw + 19 * K, Top + Hs * First / Rows.Num(), 3.0 * Hair, Hs * Room / Rows.Num(), Ink);
	}
	const double Sx = L + Lw + 58 * K;
	Mark(Sx - 28 * K, Top, Hair, End - 24 * K - Top, Rule);
	double Y = Top + 20 * K;
	bool bFirst = true;
	for (const FString& Raw : Side)
	{
		if (Y > End - 24 * K) { break; }
		const FString Line = Raw.StartsWith(TEXT("E: ")) ? A9Gamepad::Prompt(Raw) : Raw;
		if (Line.IsEmpty()) { Y += 12 * K; continue; }
		const bool bHead = Line.StartsWith(TEXT("#"));
		if (bHead && !bFirst) { Y += 12 * K; }
		bFirst = false;
		const FSlateFontInfo& F = bHead ? Head : Body;
		TArray<FString> Words;
		A9Language::T(bHead ? Line.Mid(1) : Line).ParseIntoArray(Words, TEXT(" "));
		FString Now;
		auto Flush = [&]() { if (Y < End - 8 * K) { Put(Now, F, Sx, Y, Ink); } Y += (bHead ? 44 : 31) * K; Now.Reset(); };
		for (const FString& Word : Words)
		{
			if (!Now.IsEmpty() && Wide(Now + TEXT(" ") + Word, F) > R0 - Sx) { Flush(); }
			Now += (Now.IsEmpty() ? TEXT("") : TEXT(" ")) + Word;
		}
		if (!Now.IsEmpty()) { Flush(); }
	}
	Mark(L, End, R0 - L, Hair, Rule);
	Put(A9Language::T(A9Gamepad::Prompt(Foot)), Value, L, End + 30 * K, Ink);
	return Layer + 7;
}
