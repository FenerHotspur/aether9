// A9Papers.cpp

#include "Media/A9Papers.h"

#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "ImageUtils.h"
#include "Language/A9Language.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Type.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Papers, Log, All);

namespace
{
	/** Büyük harf: FString::ToUpper yalnız İngiliz harflerini çevirir; Türkçede i, İ olur. */
	FString Capital(const FString& In, int32 Tongue)
	{
		FString R = In;
		for (TCHAR& C : R)
		{
			if (C == TEXT('i') && Tongue == 1) { C = TEXT('\u0130'); }
			else if (C == TEXT('\u0131')) { C = TEXT('I'); }
			else if (C == TEXT('\u011f') || C == TEXT('\u015f')) { C = static_cast<TCHAR>(C - 1); }
			else if (C >= TEXT('\u00e0') && C <= TEXT('\u00fe') && C != TEXT('\u00f7')) { C = static_cast<TCHAR>(C - 0x20); }
			else { C = FChar::ToUpper(C); }
		}
		return R;
	}

	constexpr float Pw = 760.f, Ph = 948.f, Side = 34.f, PhotoH = 356.f;                       // sayfa, 1920x1080 referans
	FString PhotoPath(const FString& Name) { return FPaths::ProjectContentDir() / TEXT("Data/Media") / (Name + TEXT(".img")); }
	FLinearColor Ink(uint8 R, uint8 G, uint8 B, float A) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; }
	/** "16 July 1969" -> 19690716 */
	int32 DateOf(const FString& Day)
	{
		static const TCHAR* const Month[] = { TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"), TEXT("June"), TEXT("July"), TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December") };
		TArray<FString> P;
		Day.ParseIntoArray(P, TEXT(" "));
		if (P.Num() != 3) { return 0; }
		for (int32 m = 0; m < 12; ++m) { if (P[1] == Month[m]) { return FCString::Atoi(*P[2]) * 10000 + (m + 1) * 100 + FCString::Atoi(*P[0]); } }
		return 0;
	}
}

namespace { TArray<A9Papers::FPaper>& PaperStore(); }
const TArray<A9Papers::FPaper>& A9Papers::All() { return PaperStore(); }
int32 A9Papers::Rewrite(FPaper&& P)
{
	TArray<FPaper>& L = PaperStore();
	const int32 i = Find(P.Id);
	if (i >= 0) { L[i] = MoveTemp(P); return i; }
	return L.Add(MoveTemp(P));
}

namespace {
TArray<A9Papers::FPaper>& PaperStore()
{
	using namespace A9Papers;
	static TArray<FPaper> List = []()
	{
		TArray<FPaper> L;
		TArray<FString> Rows;
		FFileHelper::LoadFileToStringArray(Rows, *(FPaths::ProjectContentDir() / TEXT("Data/Media/gazete.txt")));
		for (const FString& Row : Rows)
		{
			if (Row.IsEmpty() || Row[0] == TEXT('#')) { continue; }
			TArray<FString> P;
			Row.ParseIntoArray(P, TEXT("|"), false);
			if (Row[0] == TEXT('@') && P.Num() == 5)
			{
				FPaper& N = L.AddDefaulted_GetRef();
				N.Id = P[0].Mid(1); N.Day = P[1]; N.Name = P[2]; N.Place = P[3]; N.Photo = P[4]; N.Date = DateOf(P[1]);
				N.Pages.AddDefaulted();
			}
			else if (Row[0] != TEXT('@') && P.Num() == 4 && L.Num())
			{
				FRow R;
				R.Kind = Row[0]; R.Said[0] = P[1]; R.Said[1] = P[3]; R.Said[2] = P[2];   // dosyada İngilizce, Türkçe, Danca
				if (R.Kind == TEXT('N')) { L.Last().Pages.AddDefaulted(); }
				L.Last().Pages.Last().Add(MoveTemp(R));
			}
			else { UE_LOG(LogA9Papers, Error, TEXT("[A9] gazete.txt satiri eksik: %s"), *Row); }
		}
		if (!L.Num()) { UE_LOG(LogA9Papers, Error, TEXT("[A9] EKSIK DOSYA: Data/Media/gazete.txt")); }
		for (int32 i = 0; i < L.Num(); ++i) { L[i].Mesh = i; }
		// Arşiv dosyaları aynı okuyucuyla açılır.
		Rows.Reset();
		FFileHelper::LoadFileToStringArray(Rows, *(FPaths::ProjectContentDir() / TEXT("Data/Media/dosya.txt")));
		int32 Files = 0;
		for (const FString& Row : Rows)
		{
			if (Row.IsEmpty() || Row[0] == TEXT('#')) { continue; }
			TArray<FString> P;
			Row.ParseIntoArray(P, TEXT("|"), false);
			if (Row[0] == TEXT('@') && P.Num() == 5)
			{
				FPaper& N = L.AddDefaulted_GetRef();
				N.Id = P[0].Mid(1); N.Day = P[1]; N.Name = P[2]; N.Place = P[3]; N.bFacts = P[4] == TEXT("1"); N.bFile = true; N.Date = DateOf(P[1]); N.Mesh = Files++;
				N.Pages.AddDefaulted();
			}
			else if (Row[0] != TEXT('@') && P.Num() == 4 && Files > 0)
			{
				FRow R;
				R.Kind = Row[0]; R.Said[0] = P[1]; R.Said[1] = P[3]; R.Said[2] = P[2];
				L.Last().Pages.Last().Add(MoveTemp(R));
			}
			else { UE_LOG(LogA9Papers, Error, TEXT("[A9] dosya.txt satiri eksik: %s"), *Row); }
		}
		if (!Files) { UE_LOG(LogA9Papers, Error, TEXT("[A9] EKSIK DOSYA: Data/Media/dosya.txt")); }
		return L;
	}();
	return List;
}
}

namespace { bool bReading = false; }
bool A9Papers::Reading() { return bReading; }

FString A9Papers::MeshPath(const FPaper& P) { const FString N = FString::Printf(TEXT("SM_MD_%s_%d"), P.bFile ? TEXT("Dosya") : TEXT("Gazete"), P.Mesh); return TEXT("/Game/Aether9/EarthSide/Meshes/") + N + TEXT(".") + N; }

int32 A9Papers::Find(const FString& Id) { return All().IndexOfByPredicate([&](const FPaper& P) { return P.Id == Id; }); }

TArray<FString> A9Papers::Check()
{
	TArray<FString> Bad;
	if (All().Num() < 9) { Bad.Add(TEXT("gazete az")); }
	for (int32 i = 0; i < All().Num(); ++i)
	{
		const FPaper& P = All()[i];
		if (P.Date <= 0 || P.Date > 19690716) { Bad.Add(P.Id + TEXT(" tarihi oyunun gününden sonra ya da okunmuyor")); }
		if (!P.bFile && !FPaths::FileExists(PhotoPath(P.Photo))) { Bad.Add(P.Id + TEXT(" resmi yok")); }
		if (!LoadObject<UObject>(nullptr, *MeshPath(P), nullptr, LOAD_NoWarn | LOAD_Quiet)) { Bad.Add(P.Id + TEXT(" modeli yok")); }
		for (const TArray<FRow>& G : P.Pages)
		{
			if (!G.Num()) { Bad.Add(P.Id + TEXT(" boş sayfa")); }
			for (const FRow& R : G) { for (const FString& S : R.Said) { if (S.IsEmpty()) { Bad.Add(P.Id + TEXT(" eksik çeviri")); } } }
		}
	}
	return Bad;
}

void UA9PaperWidget::Open(int32 InPaper)
{
	if (!A9Papers::All().IsValidIndex(InPaper)) { return; }
	bReading = true;
	Paper = InPaper; Page = 0; Shown = 0.f; Turned = 1.f;
	const bool bFile = A9Papers::All()[Paper].bFile;
	Photo = bFile ? nullptr : FImageUtils::ImportFileAsTexture2D(PhotoPath(A9Papers::All()[Paper].Photo));
	if (!Photo && !bFile) { UE_LOG(LogA9Papers, Error, TEXT("[A9] EKSIK RESIM: %s"), *A9Papers::All()[Paper].Photo); }
	PhotoBrush = FSlateBrush();
	PhotoBrush.SetResourceObject(Photo);
	PhotoBrush.DrawAs = ESlateBrushDrawType::Image;
	if (Photo)
	{
		PhotoBrush.ImageSize = FVector2f(Photo->GetSizeX(), Photo->GetSizeY());
		const float Keep = FMath::Min(1.f, PhotoH * Photo->GetSizeX() / FMath::Max(1.f, (Pw - Side * 2.f) * Photo->GetSizeY()));      // resim sütun boyuna ortadan kesilir
		PhotoBrush.SetUVRegion(FBox2f(FVector2f(0.f, (1.f - Keep) * 0.5f), FVector2f(1.f, (1.f + Keep) * 0.5f)));
	}
	SetVisibility(ESlateVisibility::HitTestInvisible);
	UE_LOG(LogA9Papers, Display, TEXT("[A9] GAZETE %s açıldı"), *A9Papers::All()[Paper].Id);
}

void UA9PaperWidget::Close()
{
	Paper = -1;
	bReading = false;
	PhotoBrush.SetResourceObject(nullptr);
	Photo = nullptr;
	SetVisibility(ESlateVisibility::Collapsed);
}

bool UA9PaperWidget::Turn(int32 Way)
{
	if (Paper < 0 || !A9Papers::All()[Paper].Pages.IsValidIndex(Page + Way)) { return false; }
	Page += Way;
	Turned = 0.f;
	return true;
}

void UA9PaperWidget::NativeTick(const FGeometry& MyGeometry, float Dt)
{
	Super::NativeTick(MyGeometry, Dt);
	if (Paper < 0) { return; }
	Shown = FMath::Min(1.f, Shown + FMath::Min(Dt, 0.05f) * 2.8f);
	Turned = FMath::Min(1.f, Turned + FMath::Min(Dt, 0.05f) * 4.f);
	InvalidateLayoutAndVolatility();
}

int32 UA9PaperWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	if (!A9Papers::All().IsValidIndex(Paper)) { return Layer; }
	const A9Papers::FPaper& P = A9Papers::All()[Paper];
	const int32 Tongue = FMath::Clamp(A9Language::Interface(), 0, 2);
	const FVector2D Size = G.GetLocalSize();
	const float S = static_cast<float>(FMath::Min(Size.X / 1920.0, Size.Y / 1080.0)), Ease = 1.f - FMath::Pow(1.f - Shown, 3.f);
	const FVector2f O(static_cast<float>((Size.X - 1920.0 * S) * 0.5), static_cast<float>((Size.Y - 1080.0 * S) * 0.5));
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	const TSharedRef<FSlateFontMeasure> M = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Geo = [&](float X, float Y, float W, float H) { return G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(S, FVector2f(O.X + X * S, O.Y + Y * S))); };
	auto Rect = [&](int32 L, float X, float Y, float W, float H, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, Layer + L, Geo(X, Y, W, H), White, ESlateDrawEffect::None, C); };
	auto Serif = [](float Px) { return A9Type::Font(A9Type::EFace::Serif, Px * 0.75); };
	auto Wide = [&](const FString& T, const FSlateFontInfo& F) { return static_cast<float>(M->Measure(T, F, 1.f).X); };
	const float Half = FMath::Abs(1.f - 2.f * Turned), Fold = FMath::Max(Turned < 1.f ? Half : 1.f, 0.02f), Fresh = Turned < 0.5f ? 0.f : 1.f;       // sayfa çevrilirken daralır, açılırken yenisi görünür
	const float W = Pw * Fold, X0 = 960.f - Pw * 0.5f, Y0 = 14.f + (1.f - Ease) * 60.f;
	FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(), White, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.72f * Ease));
	for (int32 i = 6; i > 0; --i) { Rect(2, X0 - i * 3.f, Y0 - i * 2.f + 12.f, W + i * 6.f, Ph + i * 5.f, FLinearColor(0.f, 0.f, 0.f, 0.08f * Ease)); }
	Rect(3, X0 + 5.f, Y0 + 5.f, Pw, Ph, Ink(0xB9, 0xAC, 0x8E, Ease));             // alttaki sayfalar
	Rect(4, X0, Y0, W, Ph, Ink(0xE2, 0xD6, 0xBC, Ease));
	for (int32 i = 0; i < 6; ++i) { const float E = 5.f + i * 8.f; Rect(5, X0, Y0, E, Ph, Ink(0x8F, 0x79, 0x52, 0.03f * Ease)); Rect(5, X0 + W - E, Y0, E, Ph, Ink(0x8F, 0x79, 0x52, 0.03f * Ease)); Rect(5, X0, Y0 + Ph * 0.5f - E * 0.35f, W, E * 0.7f, Ink(0x6B, 0x56, 0x36, 0.022f * Ease)); }
	const float A = 0.94f * Ease * Fresh * FMath::Clamp((Fold - 0.75f) * 4.f, 0.f, 1.f);
	auto Text = [&](const FString& T, const FSlateFontInfo& F, float X, float Y, float Align, float Al) { const FVector2D Z = M->Measure(T, F, 1.f); FSlateDrawElement::MakeText(Out, Layer + 7, Geo(X - static_cast<float>(Z.X) * Align, Y, static_cast<float>(Z.X) + 4.f, static_cast<float>(Z.Y)), T, F, ESlateDrawEffect::None, Ink(0x24, 0x21, 0x1E, Al)); };
	auto Fit = [&](const FString& T, float Px, float Max) { while (Px > 20.f && Wide(T, Serif(Px)) > Max) { Px -= 2.f; } return Px; };
	auto Wrap = [&](const FString& T, const FSlateFontInfo& F, float Max)
	{
		TArray<FString> Words, L;
		T.ParseIntoArray(Words, TEXT(" "));
		FString Line;
		for (const FString& K : Words) { const FString Try = Line.IsEmpty() ? K : Line + TEXT(" ") + K; if (!Line.IsEmpty() && Wide(Try, F) > Max) { L.Add(Line); Line = K; } else { Line = Try; } }
		if (!Line.IsEmpty()) { L.Add(Line); }
		return L;
	};
	if (A > 0.f && P.bFile)
	{
		// Arşiv dosyası: karton kapak, tek sayfa, daktilo; kurşun kalemle eklenen not eğik durmaz ama solgundur.
		auto Typed = [](float Px) { return A9Type::Font(A9Type::EFace::Typed, Px * 0.75); };
		Rect(2, X0 - 22.f, Y0 - 6.f, Pw + 50.f, Ph + 14.f, Ink(0xC2, 0x9A, 0x5E, Ease));
		Rect(2, X0 + Pw * 0.62f, Y0 - 30.f, 210.f, 30.f, Ink(0xC2, 0x9A, 0x5E, Ease));
		Rect(4, X0, Y0, Pw, Ph, Ink(0xEC, 0xE6, 0xD4, Ease));
		for (int32 i = 0; i < 2; ++i) { Rect(5, X0 + Pw * 0.5f - 72.f + i * 134.f, Y0 + 14.f, 12.f, 12.f, Ink(0x6A, 0x54, 0x34, 0.8f * Ease)); }      // telin delikleri
		const float Left = X0 + 62.f, In = Pw - 124.f, End = Y0 + Ph - 46.f;
		float Y = Y0 + 48.f, N = 34.f;
		while (N > 20.f && Wide(P.Name, Typed(N)) > In) { N -= 1.f; }
		Text(P.Name, Typed(N), Left, Y, 0.f, A); Y += N * 1.35f;
		Text(P.Day, Typed(19.f), Left, Y, 0.f, A * 0.8f); Y += 26.f;
		for (const FString& T : Wrap(P.Place, Typed(17.f), In)) { Text(T, Typed(17.f), Left, Y, 0.f, A * 0.7f); Y += 23.f; }
		Rect(6, Left, Y + 8.f, In, 1.5f, Ink(0x24, 0x21, 0x1E, A * 0.8f)); Y += 24.f;
		struct FTyped { FString T; TCHAR Kind; };
		TArray<FTyped> L;
		float Px = 26.f;
		for (; Px >= 19.f; Px -= 1.f)
		{
			L.Reset();
			for (const A9Papers::FRow& R : P.Pages[Page])
			{
				if (L.Num()) { L.Add({ FString(), TEXT(' ') }); }
				for (const FString& T : Wrap(R.Said[Tongue], R.Kind == TEXT('K') ? Serif(Px + 6.f) : Typed(Px), In - (R.Kind == TEXT('K') ? 90.f : 0.f))) { L.Add({ R.Kind == TEXT('B') ? Capital(T, Tongue) : T, R.Kind }); }
			}
			float H = 0.f;
			for (const FTyped& T : L) { H += T.T.IsEmpty() ? Px * 0.62f : Px * 1.28f; }
			if (Y + H < End) { break; }
		}
		Px = FMath::Max(Px, 19.f);
		for (const FTyped& T : L)
		{
			if (T.T.IsEmpty()) { Y += Px * 0.62f; continue; }
			if (Y + Px > End) { static int32 Told = -1; if (Told != Paper * 10 + Tongue) { Told = Paper * 10 + Tongue; UE_LOG(LogA9Papers, Error, TEXT("[A9] DOSYA TASTI %s dil %d"), *P.Id, Tongue); } break; }
			if (T.Kind == TEXT('K')) { Text(T.T, Serif(Px + 6.f), Left + 80.f, Y, 0.f, A * 0.62f); } else { Text(T.T, Typed(Px), Left, Y, 0.f, A); }
			if (T.Kind == TEXT('B')) { Rect(6, Left, Y + Px * 1.12f, FMath::Min(Wide(T.T, Typed(Px)), In), 1.2f, Ink(0x24, 0x21, 0x1E, A * 0.7f)); }
			Y += Px * 1.28f;
		}
		const FString Note = A9Language::T(P.bFacts ? TEXT("RECONSTRUCTION. The file is invented; what it says about real flights is true.") : TEXT("ALTERNATE HISTORY. This file and its people are invented."));
		Text(Note, Serif(Fit(Note, 16.f, In)), Left, Y0 + Ph - 32.f, 0.f, A * 0.75f);
	}
	else if (A > 0.f)
	{
		const float Mid = X0 + Pw * 0.5f, In = Pw - Side * 2.f;
		float Y = Y0 + 20.f;
		auto Rule = [&](float Ry, float H) { Rect(6, X0 + Side, Ry, In, H, Ink(0x24, 0x21, 0x1E, A)); };
		if (Page == 0)
		{
			const float N = Fit(P.Name, 66.f, In);
			Text(P.Name, Serif(N), Mid, Y, 0.5f, A); Y += N * 1.28f;
			Rule(Y, 3.f); Y += 5.f;
		}
		Text(P.Day, Serif(19.f), X0 + Side, Y, 0.f, A * 0.85f);
		Text(Page == 0 ? P.Place : P.Name, Serif(19.f), X0 + Pw - Side, Y, 1.f, A * 0.85f);
		Y += 27.f; Rule(Y, 1.5f); Y += 6.f;
		// Yazı iki sütuna akar; sığmazsa harf bir punto küçülür (en az 19).
		struct FLine { FString T; bool bHead; };
		const TArray<A9Papers::FRow>& Rows = P.Pages[Page];
		for (const A9Papers::FRow& R : Rows)
		{
			const FString& T = R.Said[Tongue];
			if (R.Kind == TEXT('H') || R.Kind == TEXT('N')) { const float H = Fit(T, R.Kind == TEXT('H') ? 78.f : 42.f, In); Text(T, Serif(H), Mid, Y, 0.5f, A); Y += H * 1.22f; }
			else if (R.Kind == TEXT('D')) { for (const FString& L : Wrap(T, Serif(27.f), In - 40.f)) { Text(L, Serif(27.f), Mid, Y, 0.5f, A); Y += 32.f; } Y += 6.f; }
		}
		if (Page == 0 && Photo)
		{
			const float H = PhotoH;
			FSlateDrawElement::MakeBox(Out, Layer + 6, Geo(X0 + Side, Y, In, H), &PhotoBrush, ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, A));
			Y += H + 3.f;
			for (const A9Papers::FRow& R : Rows) { if (R.Kind == TEXT('C')) { Text(R.Said[Tongue], Serif(Fit(R.Said[Tongue], 18.f, In)), X0 + Side, Y, 0.f, A * 0.85f); Y += 27.f; } }
		}
		const float Gap = 26.f, Col = (In - Gap) * 0.5f, End = Y0 + Ph - 40.f;
		TArray<FLine> L;
		float Px = 29.f, Row = 0.f;
		int32 Max = 1;
		for (; Px >= 19.f; Px -= 1.f)
		{
			L.Reset();
			for (const A9Papers::FRow& R : Rows)
			{
				if (R.Kind != TEXT('P') && R.Kind != TEXT('B')) { continue; }
				const bool bHead = R.Kind == TEXT('B');
				if (bHead && L.Num()) { L.Add({ FString(), false }); }
				for (const FString& T : Wrap((bHead ? TEXT("") : TEXT("   ")) + R.Said[Tongue], Serif(bHead ? Px + 5.f : Px), Col - 8.f)) { L.Add({ T, bHead }); }
			}
			Row = Px * 1.27f;
			Max = FMath::Max(1, FMath::FloorToInt32((End - Y - 6.f) / Row));
			if (L.Num() <= Max * 2 - 1) { break; }
		}
		Px = FMath::Max(Px, 19.f);
		int32 Each = FMath::Clamp((L.Num() + 1) / 2, 1, Max);
		while (Each > 1 && Each < Max && L.IsValidIndex(Each - 1) && (L[Each - 1].bHead || L[Each - 1].T.IsEmpty())) { ++Each; }      // başlık sütunun dibinde yalnız kalmaz
		Rect(6, X0 + Side + Col + Gap * 0.5f, Y + 6.f, 1.f, Each * Row, Ink(0x24, 0x21, 0x1E, A * 0.45f));
		for (int32 i = 0; i < FMath::Min(L.Num(), Each * 2); ++i) { Text(L[i].T, Serif(L[i].bHead ? Px + 5.f : Px), X0 + Side + (i / Each) * (Col + Gap), Y + 4.f + (i % Each) * Row, 0.f, A); }
		if (L.Num() > Each * 2) { static int32 Told = -1; if (Told != Paper * 100 + Page * 10 + Tongue) { Told = Paper * 100 + Page * 10 + Tongue; UE_LOG(LogA9Papers, Error, TEXT("[A9] GAZETE TASTI %s sayfa %d dil %d: %d satır"), *P.Id, Page, Tongue, L.Num() - Each * 2); } }
		// Dürüstlük satırı: bu gerçek bir gazete değildir.
		const FString Note = A9Language::T(P.Id == TEXT("Courier69") ? TEXT("ALTERNATE HISTORY. This paper, its people and this flight are invented.") : TEXT("RECONSTRUCTION. The paper is invented; the events and the numbers are real."));
		Text(Note, Serif(Fit(Note, 16.f, In - 60.f)), X0 + Side, Y0 + Ph - 32.f, 0.f, A * 0.75f);
		Text(FString::Printf(TEXT("%d / %d"), Page + 1, P.Pages.Num()), Serif(17.f), X0 + Pw - Side, Y0 + Ph - 33.f, 1.f, A * 0.75f);
	}
	return Layer + 12;
}
