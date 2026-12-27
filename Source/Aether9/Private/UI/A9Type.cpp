// A9Type.cpp

#include "UI/A9Type.h"
#include "Gamepad/A9Gamepad.h"

#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

namespace
{
	const TCHAR* const TypeFiles[6] = { TEXT("BarlowCondensed-Light.ttf"), TEXT("BarlowCondensed-Regular.ttf"), TEXT("BarlowCondensed-Medium.ttf"), TEXT("VT323-Regular.ttf"), TEXT("EBGaramond-Regular.ttf"), TEXT("CourierPrime-Regular.ttf") };
	FString TypeFile(int32 I) { return FPaths::ProjectContentDir() / TEXT("Slate/Fonts") / TypeFiles[I]; }

	TSharedPtr<FStandaloneCompositeFont> TypeFace(int32 I)
	{
		static TSharedPtr<FStandaloneCompositeFont> Faces[6];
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
	bool Ready() { for (int32 i = 0; i < 5; ++i) { if (!TypeFace(i).IsValid()) { return false; } } return true; }
}

const FLinearColor FA9Pen::Ivory(0.86f, 0.84f, 0.76f);
const FLinearColor FA9Pen::Dim(0.56f, 0.55f, 0.50f);
const FLinearColor FA9Pen::Amber(1.f, 0.60f, 0.20f);

FA9Pen::FA9Pen(FSlateWindowElementList& InOut, const FGeometry& InG, int32 InLayer) : Out(InOut), G(InG), Layer(InLayer), S(InG.GetLocalSize()) { K = FMath::Max(0.55, S.Y / 1080.0); }

FVector2D FA9Pen::Size(const FString& T, const FSlateFontInfo& F) const { return FVector2D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F)); }

double FA9Pen::Text(const FString& T, const FSlateFontInfo& F, double X, double Y, const FLinearColor& C, double Align, bool bHalo) const
{
	if (T.IsEmpty() || Alpha * C.A < 0.01f || !FMath::IsFinite(X + Y)) { return 0.0; }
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
	if (!(W > 0.01 && H > 0.01) || !FMath::IsFinite(X + Y)) { return; }
	FSlateDrawElement::MakeBox(Out, Layer + Up, G.ToPaintGeometry(FVector2f(static_cast<float>(W), static_cast<float>(H)), FSlateLayoutTransform(FVector2f(static_cast<float>(X), static_cast<float>(Y)))), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor(C.R, C.G, C.B, C.A * Alpha));
}

void FA9Pen::Line(const TArray<FVector2D>& P, const FLinearColor& C, double W) const
{
	// Boyu sıfır çizgi köşe üretmez; boş köşe tamponu çizim iş parçacığında çökertir (24 Aralık 2026, ilk görev kartının ilk karesi).
	TArray<FVector2f> Q;
	for (const FVector2D& V : P) { if (FMath::IsFinite(V.X) && FMath::IsFinite(V.Y) && (Q.Num() == 0 || FVector2f::DistSquared(Q.Last(), FVector2f(V)) > 0.04f)) { Q.Emplace(V); } }
	if (Q.Num() < 2 || C.A * Alpha < 0.004f) { return; }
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

namespace
{
	// Sahibin v2 tuş işaretleri: Xbox, PlayStation ve klavye. Hangisinin çizileceğini son kullanılan aygıt belirler; adı bulunmayan tuş boş tuşun üstüne yazılır.
	struct FGlyph { const TCHAR* Name; int32 Kind; float X, Y, W, H; };
	const FGlyph Glyphs[] = {
#include "A9KeyGlyphs.inl"
	};
	const FGlyph& BlankKey() { return Glyphs[UE_ARRAY_COUNT(Glyphs) - 1]; }

	UTexture2D* GlyphTexture()
	{
		static TWeakObjectPtr<UTexture2D> Kept;
		static bool bAsked = false;
		if (!bAsked)
		{
			bAsked = true;
			if (UTexture2D* X = LoadObject<UTexture2D>(nullptr, TEXT("/Game/_Project/UI/Menu/T_A9_Tus.T_A9_Tus"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { X->AddToRoot(); Kept = X; }
		}
		return Kept.Get();
	}
	const FGlyph* FindGlyph(const FString& In, int32 Kind)
	{
		FString N = In.TrimStartAndEnd();
		if (Kind == 0 && N.Equals(TEXT("Left stick"), ESearchCase::IgnoreCase)) { N = TEXT("LS"); }
		if (Kind == 0 && N.Equals(TEXT("Right stick"), ESearchCase::IgnoreCase)) { N = TEXT("RS"); }
		if (Kind == 1 && N.Equals(TEXT("Press right stick"), ESearchCase::IgnoreCase)) { N = TEXT("R3"); }
		for (const FGlyph& Q : Glyphs) { if (Q.Kind == Kind && N.Equals(Q.Name, ESearchCase::IgnoreCase) && &Q != &BlankKey()) { return &Q; } }
		return nullptr;
	}
	/** "A / D", "W A S D", "LT / RT": hepsi biliniyorsa her biri ayrı tuş. Bilinmeyen varsa boş döner. */
	TArray<const FGlyph*> FindGlyphs(const FString& Name, int32 Kind)
	{
		TArray<const FGlyph*> R;
		if (const FGlyph* One = FindGlyph(Name, Kind)) { R.Add(One); return R; }
		TArray<FString> W;
		Name.Replace(TEXT("/"), TEXT(" ")).ParseIntoArray(W, TEXT(" "), true);
		for (const FString& X : W) { const FGlyph* Q = W.Num() > 1 ? FindGlyph(X, Kind) : nullptr; if (!Q) { return {}; } R.Add(Q); }
		return R;
	}
}

int32 A9Type::KeyPictures(const FString& Name, bool bPad, bool bPlayStation) { return FindGlyphs(Name, bPad ? (bPlayStation ? 1 : 0) : 2).Num(); }
bool A9Type::KeyAtlas() { return GlyphTexture() != nullptr; }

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
			if (UTexture2D* Atlas = bLcd ? nullptr : GlyphTexture())
			{
				const TArray<const FGlyph*> Q = FindGlyphs(Name, A9Gamepad::IsPadActive() ? (A9Gamepad::IsPlayStation() ? 1 : 0) : 2);
				const double Gh = H * 1.24, Gy = Y + (H - Gh) * 0.5;
				// Kehribar olağan durumdur ve işaret kendi rengini korur; başka renk (soluk, tehlike) işarete de geçer.
				const FLinearColor Tint = Key.Equals(Amber, 0.02f) ? FLinearColor(1.f, 1.f, 1.f, Key.A * Alpha) : FLinearColor(FMath::Lerp(1.f, Key.R, 0.6f), FMath::Lerp(1.f, Key.G, 0.6f), FMath::Lerp(1.f, Key.B, 0.6f), Key.A * Alpha);
				auto Draw = [&](const FGlyph& C0, double U0, double U1, double Gx, double Gw)
				{
					FSlateBrush B;
					B.SetResourceObject(Atlas);
					B.ImageSize = FVector2D(C0.W, C0.H);
					B.DrawAs = ESlateBrushDrawType::Image;
					B.SetUVRegion(FBox2f(FVector2f((C0.X + U0 * C0.W) / 1024.f, C0.Y / 512.f), FVector2f((C0.X + U1 * C0.W) / 1024.f, (C0.Y + C0.H) / 512.f)));
					FSlateDrawElement::MakeBox(Out, Layer, G.ToPaintGeometry(FVector2f(Gw, Gh), FSlateLayoutTransform(FVector2f(Gx, Gy))), &B, ESlateDrawEffect::None, Tint);
				};
				if (Q.Num())
				{
					for (const FGlyph* One : Q) { const double Gw = Gh * One->W / One->H; if (bDraw) { Draw(*One, 0.0, 1.0, X, Gw); } X += Gw + Pt * 0.10 * K; }
				}
				else
				{
					// Boş tuş: iki ucu bozulmaz, ortası yazıya göre uzar.
					const FVector2D Wn = Size(Name, Fk);
					const double Gw = FMath::Max(Gh, Wn.X + Gh * 0.62), End = Gh * 0.34;
					if (bDraw)
					{
						Draw(BlankKey(), 0.0, 0.34, X, End);
						Draw(BlankKey(), 0.34, 0.66, X + End - 0.5, Gw - End * 2.0 + 1.0);
						Draw(BlankKey(), 0.66, 1.0, X + Gw - End, End);
						Text(Name, Fk, X + Gw * 0.5, Y + (H - Wn.Y) * 0.5, FLinearColor(0.93f * Tint.R, 0.94f * Tint.G, 0.92f * Tint.B, Key.A), 0.5, false);
					}
					X += Gw + Pt * 0.10 * K;
				}
				X += Pt * 0.52 * K;
			}
			else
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
/** Sahibin kararı (27 Aralık 2026 04:57): ekranda tek başına "E" görünmez. Dokunulacak bir şey varsa bakışın altında sessiz bir halka belirir; tuşların listesi duraklatma ekranındadır. */
static TAutoConsoleVariable<int32> CVarLoneKey(TEXT("a9.TusResmi"), 0, TEXT("Yazısız kipte dokunma işareti: 0 küçük halka, 1 tuşun resmi."));
void FA9Pen::Prompt(const FString& T, double X, double Y, double Pt, const FLinearColor& C, const FLinearColor& Key) const
{
	if (T.IsEmpty()) { return; }
	if (!bLcd && CVarLoneKey.GetValueOnAnyThread() == 0 && T.Len() <= 15 && KeyOnly(T) == T)
	{
		const double Cy = Y + Pt * 0.86 * K, R = 6.5 * K;
		auto Ring = [&](double Rad, const FLinearColor& Col, double Wide) { TArray<FVector2D> P; for (int32 i = 0; i <= 24; ++i) { const double A = UE_DOUBLE_TWO_PI * i / 24.0; P.Add(FVector2D(X + Rad * FMath::Cos(A), Cy + Rad * FMath::Sin(A))); } Line(P, Col, Wide); };
		Ring(R + 1.0, FLinearColor(0.f, 0.f, 0.f, 0.35f), 3.0);
		Ring(R, C, 1.6);
		Box(X - 1.4 * K, Cy - 1.4 * K, 2.8 * K, 2.8 * K, C);
		return;
	}
	{ Keys(T, X - PromptWidth(T, Pt) * 0.5, Y, Pt, C, Key, true); } }
