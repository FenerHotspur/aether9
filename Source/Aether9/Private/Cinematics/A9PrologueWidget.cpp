// A9PrologueWidget.cpp

#include "Cinematics/A9PrologueWidget.h"

#include "Cinematics/A9FilmSubsystem.h"
#include "Cinematics/A9PrologueDirector.h"
#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "Language/A9Language.h"
#include "UI/A9Subtitle.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/FileManager.h"
#include "InputCoreTypes.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

void UA9PrologueWidget::SetDirector(UA9PrologueDirector* In) { Director = In; }

namespace
{
	const FLinearColor Paper(0.86f, 0.83f, 0.74f);
	const FLinearColor Dust(0.52f, 0.50f, 0.44f);
	const FLinearColor Amber(0.86f, 0.47f, 0.12f);
	/** Yumuşak giriş ve çıkış. */
	float Window(float T, float A, float B, float In, float Out) { return FMath::SmoothStep(0.f, 1.f, FMath::Clamp((T - A) / In, 0.f, 1.f)) * FMath::SmoothStep(0.f, 1.f, FMath::Clamp((B - T) / Out, 0.f, 1.f)); }
}

TSharedRef<SWidget> UA9PrologueWidget::RebuildWidget()
{
	const FString Dir = FPaths::ProjectContentDir() / TEXT("Slate/Fonts");
	const FString R = Dir / TEXT("Archivo-Regular.ttf"), M = Dir / TEXT("Archivo-Medium.ttf");
	if (!Face.IsValid() && IFileManager::Get().FileExists(*R) && IFileManager::Get().FileExists(*M))
	{
		Face = MakeShared<FStandaloneCompositeFont>();
		for (const TPair<FName, FString>& F : { TPair<FName, FString>(TEXT("Regular"), R), TPair<FName, FString>(TEXT("Medium"), M) })
		{
			FTypefaceEntry& E = Face->DefaultTypeface.Fonts.AddDefaulted_GetRef();
			E.Name = F.Key;
			E.Font = FFontData(F.Value, EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
		}
	}
	if (UTexture2D* T = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Aether9/Cinematics/Textures/T_A9_Amblem.T_A9_Amblem"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Badge.SetResourceObject(T); Badge.ImageSize = FVector2D(256, 256); }
	SetIsFocusable(true);
	SetVisibility(ESlateVisibility::Visible);
	return Super::RebuildWidget();
}

int32 UA9PrologueWidget::NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bParentEnabled) const
{
	Layer = Super::NativePaint(Args, Geo, Cull, Out, Layer, Style, bParentEnabled);
	const UA9PrologueDirector* D = Director.Get();
	if (!D) { return Layer; }
	const FVector2D S = Geo.GetLocalSize();
	const float U = static_cast<float>(FMath::Min(S.Y / 1080.0, S.X / 1500.0));   // dar ekranda da taşmaz
	const float T = D->GetTime();
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	auto Box = [&](double X, double Y, double W, double H, const FLinearColor& C, int32 L) { FSlateDrawElement::MakeBox(Out, L, Geo.ToPaintGeometry(FVector2D(W, H), FSlateLayoutTransform(FVector2D(X, Y))), White, ESlateDrawEffect::None, C); };
	auto Text = [&](const FString& Str, double X, double Y, float Px, bool bMedium, int32 Spacing, const FLinearColor& C, float Align, int32 L, bool bShadow)
	{
		FSlateFontInfo F = Face.IsValid() ? FSlateFontInfo(Face, FMath::Max(Px * U * 0.75f, 6.f), bMedium ? FName(TEXT("Medium")) : FName(TEXT("Regular"))) : FCoreStyle::GetDefaultFontStyle("Regular", FMath::Max(FMath::RoundToInt(Px * U * 0.75f), 6));
		F.LetterSpacing = Spacing;
		const FVector2D M = FVector2D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Str, F));
		const FVector2D P(X - M.X * Align, Y - M.Y * 0.5);
		if (bShadow) { FSlateDrawElement::MakeText(Out, L, Geo.ToPaintGeometry(M, FSlateLayoutTransform(P + FVector2D(0, 1.6 * U))), Str, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, C.A * 0.8f)); }
		FSlateDrawElement::MakeText(Out, L + 1, Geo.ToPaintGeometry(M, FSlateLayoutTransform(P)), Str, F, ESlateDrawEffect::None, C);
		return M;
	};
	// Analog ekran: çok hafif parlaklık oynaması
	const float Analog = 0.965f + 0.035f * FMath::Sin(T * 41.f) * FMath::Sin(T * 17.3f);

	// Video, karartma, sonra yazı. Görüntü 16:9 kalır: klipler kırpılmaz.
	if (UMediaTexture* V = D->GetVideo())
	{
		Box(0, 0, S.X, S.Y, FLinearColor::Black, Layer);
		UA9FilmWidget::PaintVideo(Out, Layer + 1, Geo, V, 1.f);
		++Layer;
	}
	if (D->GetFade() > 0.f) { Box(0, 0, S.X, S.Y, FLinearColor(0, 0, 0, D->GetFade()), Layer + 1); }

	const double Left = S.X * 0.075;
	for (const FA9PrologueChapter& C : UA9PrologueDirector::Chapters())
	{
		const float A = Window(T, C.Start, C.End, 0.9f, 0.9f) * Analog;
		if (A <= 0.002f) { continue; }
		const double Y = S.Y * 0.17;
		const FVector2D M = Text(C.Year, Left, Y, 74.f, true, 120, Paper.CopyWithNewOpacity(A), 0.f, Layer + 4, true);
		const float Draw = FMath::SmoothStep(C.Start + 0.3f, C.Start + 1.6f, T);
		Box(Left + 3 * U, Y + M.Y * 0.46, 420.0 * U * Draw, FMath::Max(1.4 * U, 1.0), Amber.CopyWithNewOpacity(A * 0.9f), Layer + 5);
		Text(C.Title, Left + 3 * U, Y + M.Y * 0.46 + 26 * U, 21.f, false, 260, Paper.CopyWithNewOpacity(A * Window(T, C.Start + 0.6f, C.End, 0.9f, 0.9f)), 0.f, Layer + 4, true);
	}
	for (const FA9PrologueLine& L : UA9PrologueDirector::Lines())
	{
		const float A = Window(T, L.Start - 0.10f, L.End + 0.55f, 0.35f, 0.45f);
		if (A <= 0.002f) { continue; }
		// Anlatıcı: oyunun altyazısıyla aynı yazı, boy, renk ve dil; adı yazılmaz.
		A9Subs::FCue C;
		C.Voice = A9Subs::EVoice::Narrator;
		C.Pages = A9Subs::Pages(A9Language::In(L.Text, A9Language::Subtitles()), L.End - L.Start, A9Subs::Limit(A9Subs::Style().Size), C.End);
		C.Age = FMath::Max(0.f, T - L.Start);
		A9Subs::Paint(Out, Geo, Layer + 4, C, A, S.Y * 0.955);
	}
	// Amblem ve oyunun adı: filmlerin içindekiyle aynı yerde. Video gösterilirken çizilmez (videoda zaten var).
	if (!D->GetVideo())
	{
		const double H = FMath::Min(S.Y, S.X * 9.0 / 16.0), Wd = H * 16.0 / 9.0;
		const float A = Window(T, 2.2f, 90.0f, 1.6f, 0.8f) * (1.f - D->GetFade()) * 0.94f;
		if (A > 0.002f)
		{
			const double K = H / 720.0, Cx = (S.X - Wd) * 0.5 + 1159.5 * K, Y0 = (S.Y - H) * 0.5;
			if (Badge.GetResourceObject()) { FSlateDrawElement::MakeBox(Out, Layer + 4, Geo.ToPaintGeometry(FVector2D(76.0 * K, 76.0 * K), FSlateLayoutTransform(FVector2D(Cx - 38.0 * K, Y0 + 561.5 * K))), &Badge, ESlateDrawEffect::None, FLinearColor(1, 1, 1, A)); }
			// Harf aralığı filmlerdekiyle aynı olsun diye harfler tek tek yerleştirilir.
			static const TCHAR* Letters[7] = { TEXT("A"), TEXT("E"), TEXT("T"), TEXT("H"), TEXT("E"), TEXT("R"), TEXT("9") };
			static const double Widths[7] = { 15.3, 14.8, 13.5, 16.1, 14.8, 15.9, 12.6 };   // Archivo Medium, 22 px
			double Total = 6.4 * 6.0, X0 = 0.0;
			for (double W : Widths) { Total += W; }
			X0 = Cx - Total * 0.5 * K;
			for (int32 i = 0; i < 7; ++i)
			{
				Text(Letters[i], X0 + Widths[i] * 0.5 * K, Y0 + 655.0 * K, static_cast<float>(K) * 22.f / U, true, 0, Paper.CopyWithNewOpacity(A), 0.5f, Layer + 4, true);
				X0 += (Widths[i] + 6.4) * K;
			}
		}
	}
	const float End = UA9PrologueDirector::EndTime, T0 = UA9PrologueDirector::TitleTime;
	if (T > T0 - 0.1f)
	{
		const float A = Window(T, T0, End - 0.35f, 1.2f, 1.3f) * Analog;
		const float Open = 1.f - FMath::Exp(-(T - T0) * 0.55f);   // harf aralığı çok yavaş açılır
		Text(TEXT("AETHER9"), S.X * 0.5, S.Y * 0.455, 118.f, true, FMath::RoundToInt(300.f + 90.f * Open), Paper.CopyWithNewOpacity(A), 0.5f, Layer + 4, false);
		const float B = Window(T, T0 + 1.9f, End - 0.35f, 1.0f, 1.3f);
		Box(S.X * 0.5 - 170 * U * B, S.Y * 0.455 + 82 * U, 340 * U * B, FMath::Max(1.4 * U, 1.0), Amber.CopyWithNewOpacity(B), Layer + 5);
		Text(TEXT("SPACE IS NOT YOUR DESTINATION."), S.X * 0.5, S.Y * 0.455 + 122 * U, 23.f, false, 260, Paper.CopyWithNewOpacity(B), 0.5f, Layer + 4, false);
		Text(TEXT("IT'S YOUR RESPONSIBILITY."), S.X * 0.5, S.Y * 0.455 + 160 * U, 23.f, false, 260, Paper.CopyWithNewOpacity(Window(T, T0 + 2.8f, End - 0.35f, 1.0f, 1.3f)), 0.5f, Layer + 4, false);
	}
	const float P = D->GetPromptAlpha();
	if (P > 0.002f)
	{
		Text(bGamepad ? TEXT("A   SKIP INTRO") : TEXT("ENTER   SKIP INTRO"), S.X * 0.925, 44.0 * U, 17.f, false, 180, Dust.CopyWithNewOpacity(P), 1.f, Layer + 4, true);
	}
	return Layer + 6;
}

FReply UA9PrologueWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	UA9PrologueDirector* D = Director.Get();
	const FKey K = InKeyEvent.GetKey();
	bGamepad = K.IsGamepadKey();
	if (D)
	{
		if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Bottom || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::Gamepad_Special_Right) { D->Skip(); }
		else { D->NotifyInput(); }
	}
	return FReply::Handled();
}

FReply UA9PrologueWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	// İlk tık yalnız ipucunu gösterir: yanlışlıkla atlanmasın.
	if (UA9PrologueDirector* D = Director.Get()) { if (D->GetPromptAlpha() > 0.5f) { D->Skip(); } else { D->NotifyInput(); } }
	return FReply::Handled();
}

FReply UA9PrologueWidget::NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (InMouseEvent.GetCursorDelta().SizeSquared() > 16.f) { bGamepad = false; if (UA9PrologueDirector* D = Director.Get()) { D->NotifyInput(); } }
	return FReply::Handled();
}
