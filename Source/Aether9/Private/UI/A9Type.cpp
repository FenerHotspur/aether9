// A9Type.cpp

#include "UI/A9Type.h"

#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

namespace
{
	const TCHAR* const TypeFiles[4] = { TEXT("BarlowCondensed-Light.ttf"), TEXT("BarlowCondensed-Regular.ttf"), TEXT("BarlowCondensed-Medium.ttf"), TEXT("VT323-Regular.ttf") };
	FString TypeFile(int32 I) { return FPaths::ProjectContentDir() / TEXT("Slate/Fonts") / TypeFiles[I]; }

	TSharedPtr<FStandaloneCompositeFont> TypeFace(int32 I)
	{
		static TSharedPtr<FStandaloneCompositeFont> Faces[4];
		if (!Faces[I].IsValid() && IFileManager::Get().FileExists(*TypeFile(I)))
		{
			Faces[I] = MakeShared<FStandaloneCompositeFont>();
			FTypefaceEntry& E = Faces[I]->DefaultTypeface.Fonts.AddDefaulted_GetRef();
			E.Name = TEXT("Regular");
			E.Font = FFontData(TypeFile(I), EFontHinting::Auto, EFontLoadingPolicy::LazyLoad);
		}
		return Faces[I];
	}
	/** Üç ve daha çok boşluk iki işi ayırır. */
	TArray<FString> Parts(const FString& T)
	{
		TArray<FString> P;
		T.ParseIntoArray(P, TEXT("   "), true);
		for (FString& X : P) { X.TrimStartAndEndInline(); }
		P.RemoveAll([](const FString& X) { return X.IsEmpty(); });
		return P;
	}
}

namespace
{
	TAutoConsoleVariable<int32> CVarWords(TEXT("a9.EkranYazi"), 0, TEXT("Oyun sırasında ekrandaki yazılar: 0 = yalnız işaretler (sözler tablette), 1 = yazılar da."));
}

namespace A9Type
{
	bool Words() { return CVarWords.GetValueOnAnyThread() != 0; }
	FSlateFontInfo Font(EFace Face, double Size, int32 Spacing)
	{
		const int32 Px = FMath::Max(7, FMath::RoundToInt(Face == EFace::Mono ? Size * 1.32 : Size));   // VT323 kutusuna göre küçük çizilir
		const TSharedPtr<FStandaloneCompositeFont> F = TypeFace(static_cast<int32>(Face));
		FSlateFontInfo I = F.IsValid() ? FSlateFontInfo(F, static_cast<float>(Px), TEXT("Regular")) : FCoreStyle::GetDefaultFontStyle(Face == EFace::Mono ? "Mono" : "Regular", Px);
		I.LetterSpacing = Spacing;
		return I;
	}
	FSlateFontInfo Style(const FString& Face, int32 Size)
	{
		const bool bLight = Face == TEXT("Light"), bBold = Face == TEXT("Bold"), bMono = Face == TEXT("Mono");
		return Font(bMono ? EFace::Mono : (bBold ? EFace::Medium : (bLight ? EFace::Light : EFace::Regular)), Size * (bMono ? 1.05 : 1.16), bMono ? 0 : 35);
	}
	bool Ready() { for (int32 i = 0; i < 4; ++i) { if (!TypeFace(i).IsValid()) { return false; } } return true; }
}

const FLinearColor FA9Pen::Ivory(0.86f, 0.84f, 0.76f);
const FLinearColor FA9Pen::Dim(0.56f, 0.55f, 0.50f);
const FLinearColor FA9Pen::Amber(1.f, 0.60f, 0.20f);

FA9Pen::FA9Pen(FSlateWindowElementList& InOut, const FGeometry& InG, int32 InLayer) : Out(InOut), G(InG), Layer(InLayer), S(InG.GetLocalSize()) { K = FMath::Max(0.55, S.Y / 1080.0); }

FVector2D FA9Pen::Size(const FString& T, const FSlateFontInfo& F) const { return FVector2D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F)); }

double FA9Pen::Text(const FString& T, const FSlateFontInfo& F, double X, double Y, const FLinearColor& C, double Align, bool bHalo) const
{
	if (T.IsEmpty() || Alpha * C.A < 0.01f) { return 0.0; }
	const FVector2D W = Size(T, F);
	const FPaintGeometry P = G.ToPaintGeometry(FVector2f(W), FSlateLayoutTransform(FVector2f(static_cast<float>(X - W.X * Align), static_cast<float>(Y))));
	const FLinearColor Col(C.R, C.G, C.B, C.A * Alpha);
	if (bLcd)
	{
		// Sıvı kristal camın önündedir; harfin gölgesi arkadaki yansıtıcıya az kayık düşer.
		const FPaintGeometry Sh = G.ToPaintGeometry(FVector2f(W), FSlateLayoutTransform(FVector2f(static_cast<float>(X - W.X * Align + 2.2 * K), static_cast<float>(Y + 3.0 * K))));
		FSlateDrawElement::MakeText(Out, Layer + 2, Sh, T, F, ESlateDrawEffect::None, FLinearColor(Col.R, Col.G, Col.B, 0.15f * Col.A));
	}
	else if (bHalo)
	{
		FSlateFontInfo H = F;
		H.OutlineSettings = FFontOutlineSettings(FMath::Max(1, FMath::RoundToInt(2.0 * K)), FLinearColor(0.f, 0.f, 0.f, 0.42f * Col.A));
		FSlateDrawElement::MakeText(Out, Layer + 2, P, T, H, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.42f * Col.A));
	}
	FSlateDrawElement::MakeText(Out, Layer + 3, P, T, F, ESlateDrawEffect::None, Col);
	return W.X;
}

void FA9Pen::Box(double X, double Y, double W, double H, const FLinearColor& C, int32 Up) const
{
	FSlateDrawElement::MakeBox(Out, Layer + Up, G.ToPaintGeometry(FVector2f(static_cast<float>(W), static_cast<float>(H)), FSlateLayoutTransform(FVector2f(static_cast<float>(X), static_cast<float>(Y)))), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor(C.R, C.G, C.B, C.A * Alpha));
}

void FA9Pen::Line(const TArray<FVector2D>& P, const FLinearColor& C, double W) const
{
	TArray<FVector2f> Q;
	for (const FVector2D& V : P) { Q.Emplace(V); }
	FSlateDrawElement::MakeLines(Out, Layer + 1, G.ToPaintGeometry(), Q, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, (bLcd ? 0.10f : 0.30f) * C.A * Alpha), true, static_cast<float>((W + 1.6) * K));
	FSlateDrawElement::MakeLines(Out, Layer + 2, G.ToPaintGeometry(), Q, ESlateDrawEffect::None, FLinearColor(C.R, C.G, C.B, C.A * Alpha), true, static_cast<float>(FMath::Max(W * K, 0.8)));
}

TArray<FString> FA9Pen::Wrap(const FString& T, const FSlateFontInfo& F, double Width) const
{
	TArray<FString> Words, Rows;
	T.ParseIntoArray(Words, TEXT(" "));
	FString Now;
	for (const FString& W : Words)
	{
		if (!Now.IsEmpty() && Size(Now + TEXT(" ") + W, F).X > Width) { Rows.Add(Now); Now.Reset(); }
		Now += (Now.IsEmpty() ? TEXT("") : TEXT(" ")) + W;
	}
	if (!Now.IsEmpty()) { Rows.Add(Now); }
	return Rows;
}

double FA9Pen::Keys(const FString& T, double X, double Y, double Pt, const FLinearColor& C, const FLinearColor& Key, bool bDraw) const
{
	const FSlateFontInfo F = A9Type::Font(bLcd ? A9Type::EFace::Medium : A9Type::EFace::Regular, Pt * K, bLcd ? 20 : 45), Fk = A9Type::Font(A9Type::EFace::Medium, Pt * 0.80 * K, 20);
	const double H = Pt * 1.72 * K, X0 = X;
	const TArray<FString> P = Parts(T);
	for (int32 i = 0; i < P.Num(); ++i)
	{
		if (i) { X += Pt * 2.0 * K; }
		int32 At = INDEX_NONE;
		FString Name, Work = P[i];
		if (P[i].FindChar(TEXT(':'), At) && At > 0 && At <= 14 && (P[i].Len() == At + 1 || P[i][At + 1] == TEXT(' '))) { Name = P[i].Left(At); Work = P[i].Mid(At + 1).TrimStart(); }
		if (!Name.IsEmpty())
		{
			const FVector2D W = Size(Name, Fk);
			const double Kw = FMath::Max(H, W.X + Pt * 0.9 * K);
			if (bDraw)
			{
				// Köşesi kırık ince çerçeve: levhalardaki gibi.
				const double Cut = H * 0.20, R = X + Kw, B = Y + H;
				if (!bLcd) { Box(X + 1.0, Y + 1.0, Kw - 2.0, H - 2.0, FLinearColor(0.f, 0.f, 0.f, 0.34f)); }
				Line({ FVector2D(X + Cut, Y), FVector2D(R, Y), FVector2D(R, B - Cut), FVector2D(R - Cut, B), FVector2D(X, B), FVector2D(X, Y + Cut), FVector2D(X + Cut, Y) }, Key, 1.2);
				Text(Name, Fk, X + Kw * 0.5, Y + (H - W.Y) * 0.5, Key, 0.5, false);
			}
			X += Kw + Pt * 0.62 * K;
		}
		const FVector2D W = Size(Work, F);
		if (bDraw) { Text(Work, F, X, Y + (H - W.Y) * 0.5, C); }
		X += W.X;
	}
	return X - X0;
}

FString FA9Pen::KeyOnly(const FString& T)
{
	for (const FString& X : Parts(T))
	{
		int32 At = INDEX_NONE;
		if (X.FindChar(TEXT(':'), At) && At > 0 && At <= 14 && (X.Len() == At + 1 || X[At + 1] == TEXT(' '))) { return X.Left(At + 1); }
	}
	return FString();
}

double FA9Pen::PromptWidth(const FString& T, double Pt) const { return Keys(T, 0.0, 0.0, Pt, Ivory, Amber, false); }
void FA9Pen::Prompt(const FString& T, double X, double Y, double Pt, const FLinearColor& C, const FLinearColor& Key) const { if (!T.IsEmpty()) { Keys(T, X - PromptWidth(T, Pt) * 0.5, Y, Pt, C, Key, true); } }
