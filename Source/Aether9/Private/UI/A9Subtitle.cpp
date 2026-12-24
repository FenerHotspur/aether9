// A9Subtitle.cpp

#include "UI/A9Subtitle.h"

#include "Cinematics/A9PrologueDirector.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Language/A9Language.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Sound/SoundBase.h"
#include "Styling/CoreStyle.h"
#include "Talk/A9ShipTalk.h"
#include "UI/A9CaptionWidget.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Subs, Log, All);

namespace
{
	const TCHAR* const SubSection = TEXT("/Script/Aether9.Subtitles");
	const TCHAR* const SubKeys[A9Subs::Settings] = { TEXT("Size"), TEXT("Background"), TEXT("Color"), TEXT("Contrast"), TEXT("Names"), TEXT("NameColors"), TEXT("Direction") };
	const int32 SubCount[A9Subs::Settings] = { 4, 4, 4, 2, 2, 2, 2 };

	// 1080 satırlık ekranda harf boyu (em, piksel). 46: BBC ve Game Accessibility Guidelines'ın önerdiği okuma boyu; bunu Extra Large aşar. Standart, sahibin isteğiyle küçük (2026-12-25).
	const double SubPx[4] = { 26.0, 32.0, 40.0, 50.0 };
	constexpr float FadeIn = 0.16f, FadeOut = 0.30f, Tail = 0.45f, ReadRate = 17.f;      // saniyede harf
	constexpr double RowStep = 1.24, NameScale = 0.54;

	double GTop = 1.0;                       // bu karede alt kenarı tutan arayüzün üst sınırı
	double GTopTime = -1.0;

	/** Archivo: açılış filminin yazısı; geniş ve okunaklı. Dosya yoksa motorun yazısı. */
	FSlateFontInfo SubFont(bool bMedium, double Pt, int32 Spacing)
	{
		static TSharedPtr<FStandaloneCompositeFont> Face;
		static bool bTried = false;
		if (!bTried)
		{
			bTried = true;
			const FString Dir = FPaths::ProjectContentDir() / TEXT("Slate/Fonts"), R = Dir / TEXT("Archivo-Regular.ttf"), M = Dir / TEXT("Archivo-Medium.ttf");
			if (IFileManager::Get().FileExists(*R) && IFileManager::Get().FileExists(*M))
			{
				Face = MakeShared<FStandaloneCompositeFont>();
				for (const TPair<FName, FString>& F : { TPair<FName, FString>(TEXT("Regular"), R), TPair<FName, FString>(TEXT("Medium"), M) })
				{
					FTypefaceEntry& E = Face->DefaultTypeface.Fonts.AddDefaulted_GetRef();
					E.Name = F.Key;
					E.Font = FFontData(F.Value, EFontHinting::Auto, EFontLoadingPolicy::LazyLoad);
				}
			}
		}
		const float Size = static_cast<float>(FMath::Max(Pt, 6.0));
		FSlateFontInfo I = Face.IsValid() ? FSlateFontInfo(Face, Size, bMedium ? FName(TEXT("Medium")) : FName(TEXT("Regular"))) : FCoreStyle::GetDefaultFontStyle("Regular", FMath::RoundToInt(Size));
		I.LetterSpacing = Spacing;
		return I;
	}

	FLinearColor TextColor(const A9Subs::FStyle& S)
	{
		static const FLinearColor C[4] = { FLinearColor(0.90f, 0.88f, 0.81f), FLinearColor(1.f, 1.f, 1.f), FLinearColor(1.f, 0.82f, 0.26f), FLinearColor(0.50f, 0.78f, 1.f) };
		return S.Contrast && S.Color == 0 ? C[1] : C[FMath::Clamp(S.Color, 0, 3)];
	}
	/** Durum renkleri (yeşil, kehribar, kırmızı) kullanılmaz; renk tek başına bilgi taşımaz, ad hep yazılıdır. */
	FLinearColor NameColor(const FString& Key, const A9Subs::FStyle& S)
	{
		if (S.Contrast) { return FLinearColor(0.86f, 0.86f, 0.86f); }
		if (!S.Hues) { return FLinearColor(0.56f, 0.55f, 0.50f); }
		static const FLinearColor C[5] = { FLinearColor(0.36f, 0.60f, 0.80f), FLinearColor(0.78f, 0.60f, 0.38f), FLinearColor(0.56f, 0.50f, 0.82f), FLinearColor(0.32f, 0.66f, 0.68f), FLinearColor(0.74f, 0.52f, 0.66f) };
		if (Key.StartsWith(TEXT("HOUSTON"), ESearchCase::IgnoreCase)) { return C[0]; }
		uint32 H = 2166136261u;
		for (const TCHAR Ch : Key) { H = (H ^ static_cast<uint32>(FChar::ToUpper(Ch))) * 16777619u; }
		return C[1 + (H >> 8) % 4u];
	}
	bool EndsSentence(const FString& W) { const FString X = W.TrimQuotes(); return X.EndsWith(TEXT(".")) || X.EndsWith(TEXT("?")) || X.EndsWith(TEXT("!")) || X.EndsWith(TEXT("\u2026")); }
	bool EndsPhrase(const FString& W) { return W.EndsWith(TEXT(",")) || W.EndsWith(TEXT(";")) || W.EndsWith(TEXT(":")); }
	/** Satır sonunda yalnız kalmaması gereken kısa sözler (İngilizce, Danca, Türkçe). */
	bool Hangs(const FString& W)
	{
		static const TSet<FString> S = { TEXT("a"), TEXT("an"), TEXT("the"), TEXT("of"), TEXT("to"), TEXT("in"), TEXT("on"), TEXT("at"), TEXT("for"), TEXT("and"), TEXT("or"), TEXT("but"), TEXT("with"), TEXT("i"), TEXT("en"), TEXT("et"), TEXT("den"), TEXT("det"), TEXT("de"), TEXT("og"), TEXT("er"), TEXT("p\u00E5"), TEXT("til"), TEXT("af"), TEXT("som"), TEXT("bir"), TEXT("ve"), TEXT("bu"), TEXT("\u015Fu"), TEXT("o"), TEXT("en") };
		return S.Contains(W.ToLower());
	}
	int32 LengthOf(const TArray<FString>& W, int32 A, int32 B) { int32 N = FMath::Max(0, B - A - 1); for (int32 i = A; i < B; ++i) { N += W[i].Len(); } return N; }
	FString JoinWords(const TArray<FString>& W, int32 A, int32 B) { FString R; for (int32 i = A; i < B; ++i) { R += (i > A ? TEXT(" ") : TEXT("")) + W[i]; } return R; }
	/** İki satıra sığıyorsa en iyi bölme yeri, yoksa -1. Tek satıra sığıyorsa B. */
	int32 BestCut(const TArray<FString>& W, int32 A, int32 B, int32 Max)
	{
		if (LengthOf(W, A, B) <= Max) { return B; }
		int32 Best = -1;
		double Score = 1.0e9;
		for (int32 c = A + 1; c < B; ++c)
		{
			const int32 One = LengthOf(W, A, c), Two = LengthOf(W, c, B);
			if (One > Max || Two > Max) { continue; }
			const double V = FMath::Abs(One - Two) + (Two > One ? 1.5 : 0.0) - (EndsSentence(W[c - 1]) ? 14.0 : EndsPhrase(W[c - 1]) ? 9.0 : 0.0) + (Hangs(W[c - 1]) ? 8.0 : 0.0);
			if (V < Score) { Score = V; Best = c; }
		}
		return Best;
	}
	double Scale(const FVector2D& S) { return FMath::Min(S.Y / 1080.0, S.X / 1500.0); }      // dar ekranda da taşmaz, geniş ekranda ortada kalır
}

bool A9Subs::On()
{
	static const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Altyazi"));
	if (!V) { V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Altyazi")); }
	return V && V->GetInt() != 0;
}

A9Subs::FStyle& A9Subs::Style()
{
	static FStyle S;
	static bool bRead = false;
	if (!bRead)
	{
		bRead = true;
		int32* V[Settings] = { &S.Size, &S.Back, &S.Color, &S.Contrast, &S.Names, &S.Hues, &S.Arrow };
		if (GConfig && !FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { for (int32 i = 0; i < Settings; ++i) { GConfig->GetInt(SubSection, SubKeys[i], *V[i], GGameUserSettingsIni); } }
		for (int32 i = 0; i < Settings; ++i) { *V[i] = FMath::Clamp(*V[i], 0, SubCount[i] - 1); }
	}
	return S;
}

FString A9Subs::SettingLabel(int32 Row)
{
	const FStyle& S = Style();
	static const TCHAR* const Sizes[] = { TEXT("Small"), TEXT("Standard"), TEXT("Large"), TEXT("Extra Large") };
	static const TCHAR* const Backs[] = { TEXT("Off"), TEXT("Soft"), TEXT("Darker"), TEXT("Solid") };
	static const TCHAR* const Colors[] = { TEXT("Ivory"), TEXT("White"), TEXT("Yellow"), TEXT("Blue") };
	switch (Row)
	{
	case 0: return Sizes[S.Size];
	case 1: return Backs[S.Back];
	case 2: return Colors[S.Color];
	case 3: return S.Contrast ? TEXT("High") : TEXT("Standard");
	case 4: return S.Names ? TEXT("On") : TEXT("Off");
	case 5: return S.Hues ? TEXT("On") : TEXT("Off");
	default: return S.Arrow ? TEXT("On") : TEXT("Off");
	}
}

void A9Subs::SettingStep(int32 Row, int32 Dir)
{
	FStyle& S = Style();
	int32* V[Settings] = { &S.Size, &S.Back, &S.Color, &S.Contrast, &S.Names, &S.Hues, &S.Arrow };
	if (Row < 0 || Row >= Settings) { return; }
	*V[Row] = (*V[Row] + (Dir < 0 ? SubCount[Row] - 1 : 1)) % SubCount[Row];
	if (!GConfig || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit"))) { return; }
	GConfig->SetInt(SubSection, SubKeys[Row], *V[Row], GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}

int32 A9Subs::Limit(int32 Size) { static const int32 N[4] = { 44, 42, 38, 32 }; return N[FMath::Clamp(Size, 0, 3)]; }

TArray<FString> A9Subs::Break(const FString& Text, int32 MaxChars)
{
	TArray<FString> W;
	Text.ParseIntoArrayWS(W);
	if (W.Num() == 0) { return {}; }
	const int32 C = BestCut(W, 0, W.Num(), MaxChars);
	if (C == W.Num()) { return { JoinWords(W, 0, W.Num()) }; }
	if (C > 0) { return { JoinWords(W, 0, C), JoinWords(W, C, W.Num()) }; }
	// Sığmıyor (çok uzun tek söz): düz böl.
	TArray<FString> R;
	int32 A = 0;
	while (A < W.Num()) { int32 B = A + 1; while (B < W.Num() && LengthOf(W, A, B + 1) <= MaxChars) { ++B; } R.Add(JoinWords(W, A, B)); A = B; }
	return R;
}

TArray<A9Subs::FPage> A9Subs::Pages(const FString& Text, float Speech, int32 MaxChars, float& OutEnd)
{
	TArray<FPage> R;
	TArray<FString> W;
	Text.ParseIntoArrayWS(W);
	TArray<double> Weight;
	double Sum = 0.0;
	for (int32 A = 0; A < W.Num();)
	{
		// İki satıra sığan en uzun parça; içinde cümle sonu varsa orada, yoksa virgülde biter.
		int32 Far = A + 1;
		while (Far < W.Num() && BestCut(W, A, Far + 1, MaxChars) > 0) { ++Far; }
		int32 B = Far;
		if (Far < W.Num())
		{
			int32 Stop = -1, Comma = -1, Word = Far;
			for (int32 c = A + 1; c <= Far; ++c)
			{
				const int32 N = LengthOf(W, A, c);
				if (N < 14) { continue; }
				if (EndsSentence(W[c - 1])) { Stop = c; }
				else if (EndsPhrase(W[c - 1]) && N >= MaxChars * 0.7) { Comma = c; }
			}
			while (Word > A + 2 && Hangs(W[Word - 1])) { --Word; }
			// Geriye tek söz bırakma.
			if (W.Num() - Word < 3 && Word - A > 5) { Word -= 2; }
			B = Stop > 0 ? Stop : (Comma > 0 ? Comma : Word);
		}
		FPage& P = R.AddDefaulted_GetRef();
		P.Rows = Break(JoinWords(W, A, B), MaxChars);
		double V = LengthOf(W, A, B) + 4.0;
		for (int32 i = A; i < B; ++i) { V += EndsSentence(W[i]) ? 7.0 : EndsPhrase(W[i]) ? 3.0 : 0.0; }
		Weight.Add(V);
		Sum += V;
		A = B;
	}
	float T = 0.f;
	for (int32 i = 0; i < R.Num(); ++i)
	{
		R[i].At = T;
		R[i].Long = static_cast<float>(FMath::Max(Speech, 0.1f) * Weight[i] / FMath::Max(Sum, 1.0));
		T += R[i].Long;
	}
	OutEnd = 0.f;
	if (R.Num())
	{
		// Son sayfa sesle bitmez: okunacak kadar kalır.
		FPage& Z = R.Last();
		int32 N = 0;
		for (const FString& Row : Z.Rows) { N += Row.Len(); }
		Z.Long = FMath::Max3(Z.Long + Tail, 1.2f, N / ReadRate + 0.3f);
		OutEnd = Z.At + Z.Long;
	}
	return R;
}

int32 A9Subs::PageAt(const FCue& C)
{
	int32 K = 0;
	while (K + 1 < C.Pages.Num() && C.Age >= C.Pages[K + 1].At) { ++K; }
	return K;
}

void A9Subs::Occupy(double Top)
{
	const double Now = FPlatformTime::Seconds();
	if (Now - GTopTime > 0.05) { GTop = 1.0; }
	GTopTime = Now;
	GTop = FMath::Min(GTop, Top);
}

double A9Subs::Height(const FCue& C)
{
	if (C.Pages.Num() == 0) { return 0.0; }
	const FStyle& S = Style();
	const double Px = SubPx[S.Size];
	return C.Pages[PageAt(C)].Rows.Num() * Px * RowStep + (S.Names && !C.Name.IsEmpty() ? Px * 0.86 : 0.0) + 22.0;
}

double A9Subs::Paint(FSlateWindowElementList& Out, const FGeometry& G, int32 Layer, const FCue& C, float Alpha, double Bottom, double Across)
{
	if (C.Pages.Num() == 0 || Alpha < 0.005f) { return 0.0; }
	const FStyle& S = Style();
	const FVector2D Sz = G.GetLocalSize();
	const double U = Scale(Sz), Px = SubPx[S.Size], Mid = Sz.X * Across;
	const int32 K = PageAt(C);
	const FPage& P = C.Pages[K];
	// Sayfa değişirken yumuşak geçiş: ses kesilmez, yazı kısa bir nefes alır.
	const float In = K > 0 ? FMath::Clamp((C.Age - P.At) / 0.10f, 0.f, 1.f) : 1.f, Go = K + 1 < C.Pages.Num() ? FMath::Clamp((P.At + P.Long - C.Age) / 0.08f, 0.f, 1.f) : 1.f;
	const float A = Alpha * FMath::SmoothStep(0.f, 1.f, FMath::Min(In, Go));
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FSlateFontInfo F = SubFont(S.Contrast != 0, Px * 0.75 * U, 8), Fn = SubFont(true, Px * NameScale * 0.75 * U, 150);
	const int32 Edge = FMath::Max(1, FMath::RoundToInt((S.Contrast ? 3.4 : 1.8) * FMath::Max(Px, 32.0) / 32.0 * U));
	auto Put = [&](const FString& T, const FSlateFontInfo& Fo, double X, double Y, const FLinearColor& Col, float Al)
	{
		const FVector2D W = Measure->Measure(T, Fo);
		auto At = [&](double Dy) { return G.ToPaintGeometry(FVector2f(W), FSlateLayoutTransform(FVector2f(static_cast<float>(X - W.X * 0.5), static_cast<float>(Y + Dy)))); };
		FSlateFontInfo H = Fo;
		H.OutlineSettings = FFontOutlineSettings(Edge, FLinearColor(0.f, 0.f, 0.f, (S.Contrast ? 0.95f : 0.50f) * Al));
		FSlateDrawElement::MakeText(Out, Layer + 1, At(1.5 * U), T, H, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, (S.Contrast ? 0.95f : 0.50f) * Al));
		FSlateDrawElement::MakeText(Out, Layer + 2, At(0.0), T, Fo, ESlateDrawEffect::None, FLinearColor(Col.R, Col.G, Col.B, Al));
		return W.X;
	};
	const bool bName = S.Names && !C.Name.IsEmpty();
	const double Step = Px * RowStep * U, NameH = bName ? Px * 0.86 * U : 0.0, Pad = 11.0 * U;
	double Wide = 0.0;
	for (const FString& R : P.Rows) { Wide = FMath::Max(Wide, static_cast<double>(Measure->Measure(R, F).X)); }
	const double Tall = P.Rows.Num() * Step + NameH + Pad * 2.0;
	double Y = Bottom - Tall;

	const float Back = S.Contrast ? FMath::Max(0.80f, S.Back == 3 ? 0.90f : 0.f) : (S.Back == 0 ? 0.f : S.Back == 1 ? 0.40f : S.Back == 2 ? 0.60f : 0.86f);
	if (Back > 0.f)
	{
		// Kutu değil, dört yanı karanlığa karışan gölge: yatay geçiş, üstü ve altı sönen ince dilimlerle çizilir. Koyu seçenekler düz kalır.
		const bool bHard = S.Contrast || S.Back == 3;
		const double Soft = (bHard ? 26.0 : 120.0) * U, W = Wide + 2.0 * (Soft + 18.0 * U), Over = bHard ? 0.0 : 16.0 * U;
		const double Y0 = Y - Over, High = Tall + Over * 2.0;
		const int32 Strips = bHard ? 1 : FMath::Clamp(FMath::RoundToInt(High / 3.0), 18, 64);
		for (int32 i = 0; i < Strips; ++i)
		{
			const double A0 = FMath::RoundToDouble(Y0 + High * i / Strips), A1 = FMath::RoundToDouble(Y0 + High * (i + 1) / Strips), V = (i + 0.5) / Strips;
			const float B = Back * Alpha * (bHard ? 1.f : static_cast<float>(FMath::SmoothStep(0.0, 0.42, V) * FMath::SmoothStep(0.0, 0.42, 1.0 - V)));
			if (A1 <= A0 || B < 0.004f) { continue; }
			const FLinearColor None(0.f, 0.f, 0.f, 0.f), Half(0.f, 0.f, 0.f, B * 0.5f), Full(0.f, 0.f, 0.f, B);
			TArray<FSlateGradientStop> Stops;
			Stops.Add(FSlateGradientStop(FVector2D(0.0, 0.0), None));
			Stops.Add(FSlateGradientStop(FVector2D(Soft * 0.5, 0.0), Half));
			Stops.Add(FSlateGradientStop(FVector2D(Soft, 0.0), Full));
			Stops.Add(FSlateGradientStop(FVector2D(W - Soft, 0.0), Full));
			Stops.Add(FSlateGradientStop(FVector2D(W - Soft * 0.5, 0.0), Half));
			Stops.Add(FSlateGradientStop(FVector2D(W, 0.0), None));
			FSlateDrawElement::MakeGradient(Out, Layer, G.ToPaintGeometry(FVector2f(static_cast<float>(W), static_cast<float>(A1 - A0)), FSlateLayoutTransform(FVector2f(static_cast<float>(Mid - W * 0.5), static_cast<float>(A0)))), Stops, Orient_Vertical, ESlateDrawEffect::None);
		}
	}
	Y += Pad;
	if (bName)
	{
		const FLinearColor Cn = NameColor(C.Key.IsEmpty() ? C.Name : C.Key, S);
		const double W = Put(C.Name, Fn, Mid, Y, Cn, Alpha * 0.95f);
		const double Cy = Y + Measure->Measure(C.Name, Fn).Y * 0.5, X0 = W * 0.5 + 14.0 * U;
		const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
		auto Bar = [&](double X, double Wd, double Hd) { FSlateDrawElement::MakeBox(Out, Layer + 2, G.ToPaintGeometry(FVector2f(static_cast<float>(Wd), static_cast<float>(Hd)), FSlateLayoutTransform(FVector2f(static_cast<float>(X), static_cast<float>(Cy - Hd * 0.5)))), White, ESlateDrawEffect::None, FLinearColor(Cn.R, Cn.G, Cn.B, Alpha * 0.60f)); };
		const double Dot = FMath::Max(1.0, 3.0 * U);
		if (C.Voice == EVoice::Radio) { const double L = 26.0 * U, H = FMath::Max(1.0, 1.4 * U); Bar(Mid - X0 - L, L, H); Bar(Mid + X0, L, H); }
		else if (C.Voice == EVoice::Tape) { for (const double D : { 0.0, 9.0 }) { Bar(Mid - X0 - D * U - Dot, Dot, Dot); Bar(Mid + X0 + D * U, Dot, Dot); } }
		Y += NameH;
	}
	for (const FString& R : P.Rows) { Put(R, F, Mid, Y, TextColor(S), A * (C.bOld ? 0.80f : 1.f)); Y += Step; }
	if (S.Arrow && FMath::Abs(C.Side) > 0.02f)
	{
		// Konuşan görüşün dışında: o yandaki ince ok.
		const double Sg = C.Side > 0.f ? 1.0 : -1.0, X = Mid + Sg * (Wide * 0.5 + 34.0 * U), Cy = Y - P.Rows.Num() * Step * 0.5, H = Px * 0.24 * U;
		const TArray<FVector2f> L = { FVector2f(static_cast<float>(X - Sg * H * 0.55), static_cast<float>(Cy - H)), FVector2f(static_cast<float>(X + Sg * H * 0.55), static_cast<float>(Cy)), FVector2f(static_cast<float>(X - Sg * H * 0.55), static_cast<float>(Cy + H)) };
		const FLinearColor Ct = TextColor(S);
		const float Al = Alpha * FMath::Abs(C.Side);
		FSlateDrawElement::MakeLines(Out, Layer + 1, G.ToPaintGeometry(), L, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.6f * Al), true, static_cast<float>(FMath::Max(3.0, 6.0 * U)));
		FSlateDrawElement::MakeLines(Out, Layer + 2, G.ToPaintGeometry(), L, ESlateDrawEffect::None, FLinearColor(Ct.R, Ct.G, Ct.B, Al), true, static_cast<float>(FMath::Max(1.5, 3.0 * U)));
	}
	return Tall / FMath::Max(U, 0.01);
}

bool A9Subs::SelfTest(FString& Out)
{
	// Oyundaki her söz, üç dilde ve dört boyda: en çok iki satır, sözcük kaybı yok, sayfalar aralıksız, satır ekrana sığar.
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	int32 Lines = 0, Split = 0, Bad = 0, Fast = 0;
	double Widest = 0.0, Rate = 0.0;
	FString First;
	auto Try = [&](const FString& T, float Speech, const FString& Id)
	{
		if (T.IsEmpty()) { return; }
		++Lines;
		TArray<FString> Raw;
		T.ParseIntoArrayWS(Raw);
		for (int32 z = 0; z < 4; ++z)
		{
			float End = 0.f;
			const TArray<FPage> P = Pages(T, Speech, Limit(z), End);
			FString Back;
			float Next = 0.f;
			bool bFine = P.Num() > 0;
			const FSlateFontInfo F = SubFont(false, SubPx[z] * 0.75, 8);
			for (const FPage& X : P)
			{
				bFine &= X.Rows.Num() >= 1 && X.Rows.Num() <= 2 && FMath::IsNearlyEqual(X.At, Next, 0.01f);
				Next = X.At + X.Long;
				int32 N = 0;
				for (const FString& R : X.Rows) { Back += (Back.IsEmpty() ? TEXT("") : TEXT(" ")) + R; N += R.Len(); const double Wd = Measure->Measure(R, F).X; Widest = FMath::Max(Widest, Wd); bFine &= Wd < 1400.0; }
				if (z == 1) { const double C = N / FMath::Max(X.Long, 0.01f); Rate = FMath::Max(Rate, C); Fast += C > 25.0 ? 1 : 0; }
			}
			bFine &= Back == JoinWords(Raw, 0, Raw.Num()) && End >= Speech;
			if (!bFine) { ++Bad; if (First.IsEmpty()) { First = Id; } }
			if (z == 1 && P.Num() > 1) { ++Split; }
		}
	};
	for (const FName Id : UA9CaptionWidget::All())
	{
		FString Who, T;
		if (!UA9CaptionWidget::Row(Id, Who, T)) { ++Bad; continue; }
		const FString Path = FString::Printf(TEXT("/Game/_Project/Audio/A9/Telsiz/SW_A9_T_%s.SW_A9_T_%s"), *Id.ToString(), *Id.ToString());
		const USoundBase* S = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		for (int32 d = 0; d < 3; ++d) { Try(A9Language::In(T, d), S ? S->GetDuration() : 0.8f + T.Len() * 0.055f, Id.ToString()); }
	}
	for (const A9ShipTalk::FScene& S : A9ShipTalk::Library()) { for (const A9ShipTalk::FLine& L : S.Lines) { for (int32 d = 0; d < 3; ++d) { Try(L.Text[d], 0.8f + L.Text[d].Len() * 0.055f, S.Id); } } }
	for (const FA9PrologueLine& L : UA9PrologueDirector::Lines()) { for (int32 d = 0; d < 3; ++d) { Try(A9Language::In(L.Text, d), L.End - L.Start, TEXT("acilis")); } }
	Out = FString::Printf(TEXT("%d söz x 4 boy, bölünen %d, hatalı %d %s, en geniş satır %.0f px, en hızlı %.0f harf/sn, 25 üstü %d sayfa"), Lines, Split, Bad, *First, Widest, Rate, Fast);
	return Bad == 0 && Lines > 900;
}

// ---------------------------------------------------------------------------

int32 UA9SubtitleWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& InStyle, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, InStyle, bEnabled);
	const UA9SubtitleSubsystem* S = GetWorld() ? GetWorld()->GetSubsystem<UA9SubtitleSubsystem>() : nullptr;
	if (!S) { return Layer; }
	const FVector2D Sz = G.GetLocalSize();
	const double U = Scale(Sz);
	if (bSample) { A9Subs::Paint(Out, G, Layer + 1, S->Sample(), 1.f, Sz.Y * 0.80, 0.70); return Layer + 4; }
	for (const A9Subs::FCue& C : S->Shown())
	{
		const float A = FMath::SmoothStep(0.f, 1.f, FMath::Min(FMath::Clamp(C.Age / FadeIn, 0.f, 1.f), FMath::Clamp((C.End + FadeOut - C.Age) / FadeOut, 0.f, 1.f)));
		A9Subs::Paint(Out, G, Layer + 1, C, A, Sz.Y * S->Floor() - C.Rise * U);
	}
	return Layer + 4;
}

bool UA9SubtitleSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}

TStatId UA9SubtitleSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9SubtitleSubsystem, STATGROUP_Tickables); }

void UA9SubtitleSubsystem::Say(const UObject* World, FName Channel, A9Subs::EVoice Voice, const FString& Name, const FString& Text, float Speech, const FString& Key)
{
	UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(World, EGetWorldErrorMode::ReturnNull) : nullptr;
	UA9SubtitleSubsystem* S = W ? W->GetSubsystem<UA9SubtitleSubsystem>() : nullptr;
	if (!S || !A9Subs::On() || Text.IsEmpty()) { return; }
	// Yer açılmadan yeni söz görünmez: iki yazı geçişte de birbirine değmez. Aynı kişi konuşuyorsa eskisi üste çıkmaz, söner.
	const FString Who = A9Language::Upper(Name, A9Language::Subtitles());
	float Wait = 0.f;
	for (A9Subs::FCue& C : S->Cues)
	{
		// Bitmemiş söz: hâlâ okunuyorsa kısa süre üstte, soluk kalır; değilse hemen söner.
		const bool bUnread = C.Age < C.End - 0.35f && !C.bOld && C.Pages.Num() && A9Subs::PageAt(C) == C.Pages.Num() - 1 && C.Name != Who;
		if (C.Age > 0.f && C.Age < C.End + FadeOut) { Wait = FMath::Max(Wait, bUnread ? 0.20f : FMath::Max(0.f, FMath::Min(C.End, C.Age) + FadeOut - C.Age) * 0.85f); }
		C.End = FMath::Min(C.End, C.Age + (bUnread ? 1.3f : 0.f));
		C.bOld = true;
	}
	while (S->Cues.Num() > 1) { S->Cues.RemoveAt(0); }      // ekranda en çok iki kişi
	A9Subs::FCue& C = S->Cues.AddDefaulted_GetRef();
	C.Channel = Channel;
	C.Voice = Voice;
	C.Name = Who;
	C.Age = -Wait;
	C.Key = Key.IsEmpty() ? Name : Key;
	C.Pages = A9Subs::Pages(Text, Speech, A9Subs::Limit(A9Subs::Style().Size), C.End);
	FString Log;
	for (const A9Subs::FPage& P : C.Pages) { Log += FString::Printf(TEXT(" [%.1f-%.1f] %s"), P.At, P.At + P.Long, *FString::Join(P.Rows, TEXT(" / "))); }
	UE_LOG(LogA9Subs, Display, TEXT("[A9] ALTYAZI %s %s:%s"), *Channel.ToString(), *C.Name, *Log);
}

void UA9SubtitleSubsystem::Clear(const UObject* World, FName Channel)
{
	UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(World, EGetWorldErrorMode::ReturnNull) : nullptr;
	if (UA9SubtitleSubsystem* S = W ? W->GetSubsystem<UA9SubtitleSubsystem>() : nullptr) { for (A9Subs::FCue& C : S->Cues) { if (C.Channel == Channel) { C.End = FMath::Min(C.End, C.Age); } } }
}

void UA9SubtitleSubsystem::At(const UObject* World, FName Channel, const FVector& Where)
{
	UWorld* W = GEngine ? GEngine->GetWorldFromContextObject(World, EGetWorldErrorMode::ReturnNull) : nullptr;
	if (UA9SubtitleSubsystem* S = W ? W->GetSubsystem<UA9SubtitleSubsystem>() : nullptr) { for (A9Subs::FCue& C : S->Cues) { if (C.Channel == Channel && !C.bOld) { C.Place = Where; } } }
}

void UA9SubtitleSubsystem::Tick(float DeltaTime)
{
	UWorld* W = GetWorld();
	APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
	if (!PC) { return; }
	const float Dt = FMath::Min(DeltaTime, 0.1f);
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Menu && Menu->IsMenuOpen();

	// Alttaki düğme satırının üstüne çıkar; o kaybolunca hemen inmez, yarım saniye bekler.
	const double Free = FPlatformTime::Seconds() - GTopTime < 0.15 ? FMath::Clamp(GTop - 0.016, 0.55, 0.93) : 0.93;
	Hold = Free < Low - 0.001 ? 0.5 : FMath::Max(0.0, Hold - Dt);
	if (Free < Low || Hold <= 0.0) { Low = FMath::FInterpTo(Low, Free, static_cast<double>(Dt), Cues.Num() ? 9.0 : 60.0); }

	if (!W->IsPaused())
	{
		double Above = 0.0;
		for (int32 i = Cues.Num() - 1; i >= 0; --i)
		{
			A9Subs::FCue& C = Cues[i];
			C.Age += Dt;
			C.Rise = i == Cues.Num() - 1 ? 0.f : FMath::FInterpTo(C.Rise, static_cast<float>(Above), Dt, 24.f);
			Above += A9Subs::Height(C) + 4.0;
			float Want = 0.f;
			if (C.Place.IsSet() && PC->PlayerCameraManager)
			{
				const FVector D = PC->PlayerCameraManager->GetCameraRotation().UnrotateVector(C.Place.GetValue() - PC->PlayerCameraManager->GetCameraLocation());
				const double Yaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X));
				Want = FMath::Abs(Yaw) > PC->PlayerCameraManager->GetFOVAngle() * 0.5 ? (Yaw > 0.0 ? 1.f : -1.f) : 0.f;
			}
			C.Side = FMath::FInterpTo(C.Side, Want, Dt, 8.f);
		}
		Cues.RemoveAll([](const A9Subs::FCue& C) { return C.Age > C.End + FadeOut; });
	}

	const bool bShow = Cues.Num() > 0 && !bMenu && A9Subs::On();
	if (bShow && !Panel) { Panel = CreateWidget<UA9SubtitleWidget>(PC, UA9SubtitleWidget::StaticClass()); if (Panel) { Panel->SetVisibility(ESlateVisibility::HitTestInvisible); } }
	if (Panel && bShow && !Panel->IsInViewport()) { Panel->AddToViewport(14); }
	if (Panel && !bShow && Panel->IsInViewport()) { Panel->RemoveFromParent(); }

	// Ayar sayfası: örnek satır menünün üstünde durur, her değişiklik anında görünür.
	SampleLeft -= DeltaTime;
	const bool bSample = SampleLeft > 0.f;
	if (bSample)
	{
		const int32 L = A9Language::Subtitles(), Now = A9Subs::Style().Size * 10 + L;
		if (Now != SampleKey)
		{
			SampleKey = Now;
			SampleCue = A9Subs::FCue();
			SampleCue.Voice = A9Subs::EVoice::Radio;
			SampleCue.Key = TEXT("HOUSTON");
			SampleCue.Name = TEXT("HOUSTON");
			SampleCue.Pages = A9Subs::Pages(A9Language::In(TEXT("Aether 9, you are go for the burn that brings you home."), L), 100.f, A9Subs::Limit(A9Subs::Style().Size), SampleCue.End);
		}
		SampleCue.Side = A9Subs::Style().Arrow ? -1.f : 0.f;
	}
	if (bSample && !SamplePanel) { SamplePanel = CreateWidget<UA9SubtitleWidget>(PC, UA9SubtitleWidget::StaticClass()); if (SamplePanel) { SamplePanel->bSample = true; SamplePanel->SetVisibility(ESlateVisibility::HitTestInvisible); } }
	if (SamplePanel && bSample && !SamplePanel->IsInViewport()) { SamplePanel->AddToViewport(60); }
	if (SamplePanel && !bSample && SamplePanel->IsInViewport()) { SamplePanel->RemoveFromParent(); }
}

FString UA9SubtitleSubsystem::Debug() const
{
	FString R = FString::Printf(TEXT("açık %d, taban %.3f, söz %d"), A9Subs::On(), Low, Cues.Num());
	for (const A9Subs::FCue& C : Cues) { R += FString::Printf(TEXT(" | %s %.1f / %.1f, sayfa %d / %d, yan %.1f"), *C.Name, C.Age, C.End, A9Subs::PageAt(C) + 1, C.Pages.Num(), C.Side); }
	return R;
}

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdSubs(TEXT("a9.AltyaziDene"), TEXT("Altyazı sınaması: durum | ayar <0-6> <değer> | soz <tel|kisi|bant> <sn> <ad> <söz...>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* World)
		{
			UA9SubtitleSubsystem* S = World ? World->GetSubsystem<UA9SubtitleSubsystem>() : nullptr;
			if (!S) { return; }
			using A9Subs::EVoice;
			if (A.Num() > 2 && A[0] == TEXT("ayar"))
			{
				A9Subs::FStyle& Y = A9Subs::Style();
				int32* const V[A9Subs::Settings] = { &Y.Size, &Y.Back, &Y.Color, &Y.Contrast, &Y.Names, &Y.Hues, &Y.Arrow };
				const int32 k = FMath::Clamp(FCString::Atoi(*A[1]), 0, A9Subs::Settings - 1);
				*V[k] = FMath::Clamp(FCString::Atoi(*A[2]), 0, SubCount[k] - 1);
			}
			else if (A.Num() > 4 && A[0] == TEXT("soz"))
			{
				TArray<FString> T = A;
				T.RemoveAt(0, 4);
				UA9SubtitleSubsystem::Say(World, TEXT("test"), A[1] == TEXT("tel") ? EVoice::Radio : (A[1] == TEXT("bant") ? EVoice::Tape : EVoice::Person), A[3], FString::Join(T, TEXT(" ")), FCString::Atof(*A[2]));
			}
			UE_LOG(LogA9Subs, Display, TEXT("[A9] ALTYAZI durum: %s"), *S->Debug());
		}));
}
