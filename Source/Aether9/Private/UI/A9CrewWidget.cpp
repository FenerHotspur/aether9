// A9CrewWidget.cpp

#include "UI/A9CrewWidget.h"

#include "Crew/A9CrewCenter.h"
#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Gamepad/A9Gamepad.h"
#include "InputCoreTypes.h"
#include "Language/A9Language.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

namespace
{
	FLinearColor EkC(uint8 R, uint8 G, uint8 B, float A = 1.f) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; }
	// Renkler personel dosyasıyla aynıdır.
	const FLinearColor EkDesk = EkC(0x1B, 0x1D, 0x1A), EkFolder = EkC(0xB8, 0x9A, 0x66), EkFolderDim = EkC(0x9A, 0x80, 0x54), EkPaper = EkC(0xE8, 0xDF, 0xC9), EkInk = EkC(0x26, 0x24, 0x22), EkSoft = EkC(0x6E, 0x66, 0x57), EkLine = EkC(0xA8, 0x9C, 0x82), EkRed = EkC(0x9E, 0x2B, 0x25), EkPick = EkC(0xD6, 0xC2, 0x8F), EkGood = EkC(0x3F, 0x5E, 0x3A);
	constexpr float EkX = 120.f, EkY = 150.f, EkW = 1680.f, EkH = 850.f;
	constexpr int32 EkCols = 8, SignSlot = 12;
	const TCHAR* EkPageNames[] = { TEXT("REGISTRY"), TEXT("DOSSIER"), TEXT("CREW"), TEXT("SELECTION RULES") };
	bool EkLeft(const FKey& K) { return K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left; }
	bool EkRight(const FKey& K) { return K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right; }
	bool EkUp(const FKey& K) { return K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up; }
	bool EkDown(const FKey& K) { return K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down; }
	/** Dil adları: "Danish" uyruk değil dil olarak çevrilsin. */
	FString EkTongues(const TCHAR* List)
	{
		TArray<FString> L;
		FString(List).ParseIntoArray(L, TEXT(", "));
		for (FString& X : L) { const FString Key = X + TEXT(" language"), V = A9Language::T(Key); if (V != Key) { X = V; } }
		return FString::Join(L, TEXT(", "));
	}
	FString EkDay(const FDateTime& D) { return FString::Printf(TEXT("%02d.%02d.%d"), D.GetDay(), D.GetMonth(), D.GetYear()); }
}

struct UA9CrewWidget::FPen
{
	const FGeometry& G;
	FSlateWindowElementList& Out;
	int32 Layer;
	float S;
	FVector2D O;
	const TSharedPtr<FStandaloneCompositeFont>& Face;
	TArray<FHit>& Hits;
	float A = 1.f;

	FPaintGeometry Geo(float X, float Y, float W, float H) const { return G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(S, FVector2f(static_cast<float>(O.X) + X * S, static_cast<float>(O.Y) + Y * S))); }
	static const FSlateBrush* White() { static FSlateBrush B; B.DrawAs = ESlateBrushDrawType::Image; return &B; }
	void Rect(float X, float Y, float W, float H, FLinearColor C, int32 Up = 0) const { C.A *= A; FSlateDrawElement::MakeBox(Out, Layer + Up, Geo(X, Y, W, H), White(), ESlateDrawEffect::None, C); }
	void Frame(float X, float Y, float W, float H, const FLinearColor& C, float T = 1.5f, int32 Up = 0) const { Rect(X, Y, W, T, C, Up); Rect(X, Y + H - T, W, T, C, Up); Rect(X, Y, T, H, C, Up); Rect(X + W - T, Y, T, H, C, Up); }
	/** Vesikalık: 6 x 4 kare, beyaz kenarlı baskı. */
	void Photo(UTexture2D* T, int32 I, float X, float Y, float Z, float Alpha = 1.f) const
	{
		const float E = FMath::Max(3.f, Z * 0.035f);
		Rect(X - E + 2.f, Y - E + 3.f, Z + E * 2.f, Z + E * 2.f, FLinearColor(0.f, 0.f, 0.f, 0.22f * Alpha));
		Rect(X - E, Y - E, Z + E * 2.f, Z + E * 2.f, EkC(0xF4, 0xF0, 0xE6), 1);
		if (!T || I < 0) { return; }
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(Z, Z);
		const FVector2f D(1.f / 6.f, 1.f / 4.f), U(static_cast<float>(I % 6) * D.X, static_cast<float>(I / 6) * D.Y);
		B.SetUVRegion(FBox2f(U + D * 0.004f, U + D * 0.996f));
		FSlateDrawElement::MakeBox(Out, Layer + 2, Geo(X, Y, Z, Z), &B, ESlateDrawEffect::None, FLinearColor(1.f, 0.97f, 0.9f, Alpha * A));
	}
	FSlateFontInfo Font(float Px, int32 Kind, int32 Spacing = 0) const
	{
		FSlateFontInfo F = Kind == 0 || !Face.IsValid() ? FCoreStyle::GetDefaultFontStyle(Kind == 0 ? "Mono" : "Bold", FMath::Max(6, FMath::RoundToInt(Px * 0.75f))) : FSlateFontInfo(Face, Px * 0.75f, FName(TEXT("Medium")));
		F.LetterSpacing = Spacing;
		return F;
	}
	static float Width(const FString& T, const FSlateFontInfo& F) { return static_cast<float>(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F, 1.f).X); }
	/** Çevrilmiş metni çizer. */
	float Raw(float X, float Y, FString Str, float Px, FLinearColor C, float Align = 0.f, int32 Kind = 0, int32 Spacing = 0, float MaxW = 0.f, int32 Up = 2) const
	{
		const FSlateFontInfo F = Font(Px, Kind, Spacing);
		float W = Width(Str, F);
		if (MaxW > 0.f && W > MaxW) { while (Str.Len() > 1 && Width(Str + TEXT("\u2026"), F) > MaxW) { Str.LeftChopInline(1); } Str = Str.TrimEnd() + TEXT("\u2026"); W = Width(Str, F); }
		C.A *= A;
		FSlateDrawElement::MakeText(Out, Layer + Up, Geo(X - W * Align, Y, W + 6.f, Px * 1.5f), Str, F, ESlateDrawEffect::None, C);
		return W;
	}
	float Text(float X, float Y, const FString& T, float Px, const FLinearColor& C, float Align = 0.f, int32 Kind = 0, int32 Spacing = 0, float MaxW = 0.f, int32 Up = 2) const { return Raw(X, Y, A9Language::T(T), Px, C, Align, Kind, Spacing, MaxW, Up); }
	/** Bütün cümle çevrilir, sonra satırlara bölünür. Dönüş: alt kenar. */
	float Wrap(float X, float Y, float W, const FString& T, float Px, const FLinearColor& C, float Lead = 1.38f) const
	{
		const FSlateFontInfo F = Font(Px, 0);
		TArray<FString> Words;
		A9Language::T(T).ParseIntoArray(Words, TEXT(" "));
		FString Line;
		for (const FString& Word : Words)
		{
			const FString Try = Line.IsEmpty() ? Word : Line + TEXT(" ") + Word;
			if (Width(Try, F) > W && !Line.IsEmpty()) { Raw(X, Y, Line, Px, C); Y += Px * Lead; Line = Word; } else { Line = Try; }
		}
		if (!Line.IsEmpty()) { Raw(X, Y, Line, Px, C); Y += Px * Lead; }
		return Y;
	}
	float Head(float X, float Y, float W, const TCHAR* T) const { Text(X, Y, T, 15.f, EkSoft, 0.f, 1, 60, W); Rect(X, Y + 23.f, W, 1.5f, EkLine); return Y + 31.f; }
	void Hit(float X, float Y, float W, float H, EHit K, int32 Param) const { Hits.Add({ FBox2D(FVector2D(X, Y), FVector2D(X + W, Y + H)), K, Param }); }
	void Stamp(float X, float Y, const TCHAR* T, const FString& T2, float K) const
	{
		FLinearColor C = EkRed;
		C.A = 0.86f * K;
		const float W = FMath::Max(Width(A9Language::T(T), Font(28.f, 1, 80)), Width(A9Language::T(T2), Font(16.f, 0))) + 72.f, Zoom = 1.f + (1.f - K) * 0.6f, H = 80.f, X0 = X - W * Zoom * 0.5f, Y0 = Y - H * Zoom * 0.5f;
		Frame(X0, Y0, W * Zoom, H * Zoom, C, 4.f, 3);
		Frame(X0 + 7.f, Y0 + 7.f, W * Zoom - 14.f, H * Zoom - 14.f, C, 1.5f, 3);
		Text(X, Y0 + 13.f * Zoom, T, 28.f, C, 0.5f, 1, 80, 0.f, 3);
		Text(X, Y0 + 50.f * Zoom, T2, 16.f, C, 0.5f, 0, 0, 0.f, 3);
	}
};

void UA9CrewWidget::Setup(const TSharedPtr<FStandaloneCompositeFont>& InFont, TFunction<void(int32)> InSound)
{
	Face = InFont;
	SoundFn = MoveTemp(InSound);
	SetVisibility(ESlateVisibility::Collapsed);
}

void UA9CrewWidget::Open()
{
	Photos = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Aether9/Career/Textures/T_EK_Portre.T_EK_Portre"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Photos) { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK VARLIK: aday portreleri")); }
	Reveal = 0.f;
	Stamped = 9.f;
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UA9CrewWidget::Close()
{
	SetVisibility(ESlateVisibility::Collapsed);
	Photos = nullptr;      // doku yalnız ekran açıkken bellekte
}

bool UA9CrewWidget::Shows(int32 C) const { return Filter < 0 || A9Crew::Fit(C, Filter) == 2; }

void UA9CrewWidget::Go(EPage To)
{
	if (To == EPage::Dossier && Page != EPage::Dossier) { From = Page == EPage::Rules ? EPage::Registry : Page; }
	Page = To;
	Reveal = 0.55f;
	Sound(0);
}

void UA9CrewWidget::Turn(int32 D)
{
	const int32 N = A9Crew::People().Num();
	if (Page == EPage::Dossier) { Person = (Person + D + N) % N; Sound(0); return; }
	if (Page != EPage::Crew || PostAt >= SignSlot) { return; }
	FA9CrewFile* F = A9Crew::File();
	if (!F) { return; }
	const bool bBack = PostAt >= A9Crew::Posts;
	const int32 Post = PostAt % A9Crew::Posts, Was = A9Crew::At(*F, bBack, Post);
	// -1 (boş) dahil sırayla, yalnız bu göreve yeterli ve boşta olanlar.
	for (int32 k = 1; k <= N; ++k)
	{
		const int32 To = (Was + 1 + D * k + (N + 1) * 2) % (N + 1) - 1;
		if (A9Crew::MayTake(*F, bBack, Post, To)) { A9Crew::Assign(*F, bBack, Post, To); A9Crew::Changed(); if (To >= 0) { Person = To; } Sound(0); return; }
	}
	Sound(2);
}

void UA9CrewWidget::Propose()
{
	FA9CrewFile* F = A9Crew::File();
	if (!F) { return; }
	for (const bool bBack : { false, true })
	{
		for (int32 q = 0; q < A9Crew::Posts; ++q)
		{
			if (A9Crew::At(*F, bBack, q) >= 0 || !A9Crew::Assign(*F, bBack, q, Person)) { continue; }
			A9Crew::Changed();
			PostAt = q + (bBack ? A9Crew::Posts : 0);
			Go(EPage::Crew);
			Sound(1);
			return;
		}
	}
	Sound(2);
}

void UA9CrewWidget::Sign()
{
	FA9CrewFile* F = A9Crew::File();
	if (F && A9Crew::Sign(*F)) { A9Crew::Changed(); Stamped = 0.f; Sound(1); } else { Sound(2); }
}

bool UA9CrewWidget::Back()
{
	Sound(2);
	if (Page == EPage::Dossier) { Page = From; Reveal = 0.55f; return true; }
	return false;
}

bool UA9CrewWidget::HandleKey(const FKey& K, bool bRepeat)
{
	bPad = K.IsGamepadKey();
	const bool bOk = K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom;
	const bool bAlt = K == EKeys::F || K == EKeys::Gamepad_FaceButton_Left;
	if (K == EKeys::Escape || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right) { return bRepeat || Back(); }
	constexpr int32 PagesN = static_cast<int32>(EPage::Count);
	if (K == EKeys::Tab || K == EKeys::E || K == EKeys::PageDown || K == EKeys::Gamepad_RightShoulder) { Go(static_cast<EPage>((static_cast<int32>(Page) + 1) % PagesN)); return true; }
	if (K == EKeys::Q || K == EKeys::PageUp || K == EKeys::Gamepad_LeftShoulder) { Go(static_cast<EPage>((static_cast<int32>(Page) + PagesN - 1) % PagesN)); return true; }
	const int32 N = A9Crew::People().Num();
	switch (Page)
	{
	case EPage::Registry:
	{
		int32 To = Person;
		if (EkLeft(K)) { To = Person - 1; } else if (EkRight(K)) { To = Person + 1; } else if (EkUp(K)) { To = Person - EkCols; } else if (EkDown(K)) { To = Person + EkCols; }
		if (To != Person) { if (To >= 0 && To < N) { Person = To; Sound(0); } return true; }
		if (bOk && !bRepeat) { Go(EPage::Dossier); Sound(1); }
		else if (bAlt && !bRepeat) { Filter = Filter + 1 >= A9Crew::Posts ? -1 : Filter + 1; if (!Shows(Person)) { for (int32 i = 0; i < N; ++i) { if (Shows(i)) { Person = i; break; } } } Sound(0); }
		break;
	}
	case EPage::Dossier:
		if (EkLeft(K) || EkUp(K)) { Turn(-1); } else if (EkRight(K) || EkDown(K)) { Turn(1); } else if (bOk && !bRepeat) { Propose(); }
		break;
	case EPage::Crew:
		if (EkUp(K) || EkDown(K)) { PostAt = (PostAt + (EkUp(K) ? SignSlot : 1)) % (SignSlot + 1); Stamped = 9.f; Sound(0); }
		else if (EkLeft(K)) { Turn(-1); }
		else if (EkRight(K)) { Turn(1); }
		else if (bOk && !bRepeat)
		{
			if (PostAt == SignSlot) { Sign(); break; }
			const FA9CrewFile* F = A9Crew::File();
			const int32 P = F ? A9Crew::At(*F, PostAt >= A9Crew::Posts, PostAt % A9Crew::Posts) : -1;
			if (P >= 0) { Person = P; Go(EPage::Dossier); Sound(1); } else { Turn(1); }
		}
		else if (bAlt && !bRepeat && PostAt < SignSlot)
		{
			if (FA9CrewFile* F = A9Crew::File()) { A9Crew::Assign(*F, PostAt >= A9Crew::Posts, PostAt % A9Crew::Posts, -1); A9Crew::Changed(); Sound(2); }
		}
		break;
	default: break;
	}
	return true;
}

void UA9CrewWidget::HandleWheel(float Delta) { HandleKey(Delta > 0.f ? EKeys::Up : EKeys::Down, true); }

void UA9CrewWidget::HandleHover(const FVector2D& ScreenPos) { bPad = false; }

bool UA9CrewWidget::HandleClick(const FVector2D& ScreenPos)
{
	bPad = false;
	const FVector2D P = (GetCachedGeometry().AbsoluteToLocal(ScreenPos) - RefOffset) / FMath::Max(RefScale, 0.01f);
	for (int32 i = Hits.Num() - 1; i >= 0; --i)
	{
		if (!Hits[i].Box.IsInsideOrOn(P)) { continue; }
		const FHit H = Hits[i];
		switch (H.Kind)
		{
		case EHit::Page: Go(static_cast<EPage>(H.Param)); break;
		case EHit::Person: if (Person == H.Param) { Go(EPage::Dossier); Sound(1); } else { Person = H.Param; Sound(0); } break;
		case EHit::Post: if (PostAt == H.Param) { HandleKey(EKeys::Enter, false); } else { PostAt = H.Param; Sound(0); } break;
		case EHit::Prev: if (Page == EPage::Crew) { PostAt = H.Param; } Turn(-1); break;
		case EHit::Next: if (Page == EPage::Crew) { PostAt = H.Param; } Turn(1); break;
		case EHit::Filter: HandleKey(EKeys::F, false); break;
		case EHit::Propose: Propose(); break;
		case EHit::Sign: PostAt = SignSlot; Sign(); break;
		}
		return true;
	}
	return true;
}

FString UA9CrewWidget::GetDebugState() const { return FString::Printf(TEXT("ekip sayfa=%d kisi=%d yer=%d suzgec=%d foto=%d"), static_cast<int32>(Page), Person, PostAt, Filter, Photos ? 1 : 0); }

void UA9CrewWidget::NativeTick(const FGeometry& MyGeometry, float Dt)
{
	Super::NativeTick(MyGeometry, Dt);
	const float D = FMath::Min(Dt, 0.05f);
	Reveal = FMath::Min(1.f, Reveal + D * 3.4f);
	Stamped += D;
	if (IsVisible()) { InvalidateLayoutAndVolatility(); }
}

int32 UA9CrewWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const FVector2D Size = G.GetLocalSize();
	RefScale = static_cast<float>(FMath::Min(Size.X / 1920.0, Size.Y / 1080.0));
	RefOffset = FVector2D((Size.X - 1920.0 * RefScale) * 0.5, (Size.Y - 1080.0 * RefScale) * 0.5);
	Hits.Reset();
	const float Ease = 1.f - FMath::Pow(1.f - Reveal, 3.f);
	FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(), FPen::White(), ESlateDrawEffect::None, EkDesk);
	FPen P{ G, Out, Layer + 2, RefScale, RefOffset, Face, Hits };
	for (int32 i = 0; i < 6; ++i) { P.Rect(-40.f + i * 130.f, 0.f, 2000.f - i * 260.f, 1080.f, FLinearColor(1.f, 0.93f, 0.8f, 0.010f)); }
	P.Layer += 1;
	P.Text(960.f, 38.f, TEXT("ASTRONAUT PERSONNEL AND CREW SELECTION CENTER"), 20.f, EkC(0xC9, 0xBE, 0xA4), 0.5f, 1, 120);
	for (int32 i = 5; i > 0; --i) { P.Rect(EkX - 22.f - i * 3.f, EkY - 2.f - i * 2.f, EkW + 44.f + i * 6.f, EkH + 34.f + i * 5.f, FLinearColor(0.f, 0.f, 0.f, 0.10f)); }
	constexpr float TabW = 272.f, TabGap = 14.f;
	for (int32 t = 0; t < static_cast<int32>(EPage::Count); ++t)
	{
		const bool bOn = t == static_cast<int32>(Page);
		const float X = EkX - 22.f + t * (TabW + TabGap), Y = bOn ? 84.f : 94.f;
		P.Rect(X, Y, TabW, 60.f, bOn ? EkFolder : EkFolderDim);
		P.Rect(X + 14.f, Y + 9.f, TabW - 28.f, 30.f, bOn ? EkPaper : EkC(0xC9, 0xBE, 0xA4), 1);
		P.Text(X + TabW * 0.5f, Y + 13.f, EkPageNames[t], 17.f, bOn ? EkInk : EkSoft, 0.5f, 1, 60, TabW - 34.f, 2);
		P.Hit(X, Y, TabW, 60.f, EHit::Page, t);
	}
	P.Rect(EkX - 22.f, EkY - 12.f, EkW + 44.f, EkH + 34.f, EkFolder);
	P.Layer += 3;
	P.A = FMath::Min(1.f, Ease + 0.15f);
	P.Rect(EkX, EkY, EkW, EkH, EkPaper);
	for (int32 i = 0; i < 4; ++i) { const FLinearColor C = EkC(0x8F, 0x79, 0x52, 0.05f); const float W = 6.f + i * 10.f; P.Rect(EkX, EkY, W, EkH, C); P.Rect(EkX + EkW - W, EkY, W, EkH, C); P.Rect(EkX, EkY, EkW, W, C); P.Rect(EkX, EkY + EkH - W, EkW, W, C); }
	P.Layer += 1;
	const TCHAR* Keys = TEXT(""), *Pad = TEXT("");
	switch (Page)
	{
	case EPage::Registry: PaintRegistry(P); Keys = TEXT("Q / E: page      Arrows: choose      Enter: open the dossier      F: filter by post      Esc: close"); Pad = TEXT("LB / RB: page      D-pad: choose      A: open the dossier      X: filter by post      B: close"); break;
	case EPage::Dossier: PaintDossier(P); Keys = TEXT("Q / E: page      Left / Right: next person      Enter: propose for a free post      Esc: back"); Pad = TEXT("LB / RB: page      D-pad: next person      A: propose for a free post      B: back"); break;
	case EPage::Crew: PaintCrew(P); Keys = TEXT("Q / E: page      Up / Down: post      Left / Right: change the person      Enter: open the dossier or sign      F: clear      Esc: close"); Pad = TEXT("LB / RB: page      Up / Down: post      Left / Right: change the person      A: open the dossier or sign      X: clear      B: close"); break;
	default: PaintRules(P); Keys = TEXT("Q / E: page      Esc: close"); Pad = TEXT("LB / RB: page      B: close"); break;
	}
	P.A = 1.f;
	P.Text(960.f, 1034.f, bPad ? A9Gamepad::Names(Pad) : FString(Keys), 17.f, EkC(0xC9, 0xBE, 0xA4), 0.5f);
	return P.Layer + 6;
}

void UA9CrewWidget::PaintRegistry(FPen& P) const
{
	const FA9CrewFile* F = A9Crew::File();
	if (!F) { return; }
	P.Text(EkX + 60.f, EkY + 34.f, TEXT("CANDIDATE REGISTRY"), 32.f, EkInk, 0.f, 1, 100);
	const TCHAR* Post = Filter < 0 ? TEXT("All posts") : A9Crew::PostName(Filter);
	P.Rect(EkX + EkW - 520.f, EkY + 32.f, 460.f, 40.f, EkPick);
	P.Text(EkX + EkW - 290.f, EkY + 42.f, FString(TEXT("Show: ")) + Post, 18.f, EkInk, 0.5f, 0, 0, 440.f);
	P.Hit(EkX + EkW - 520.f, EkY + 32.f, 460.f, 40.f, EHit::Filter, 0);
	constexpr float CellW = 196.f, CellH = 246.f, Z = 158.f;
	for (int32 i = 0; i < A9Crew::People().Num(); ++i)
	{
		const FA9Candidate& C = A9Crew::People()[i];
		const float X = EkX + 56.f + (i % EkCols) * CellW, Y = EkY + 92.f + (i / EkCols) * CellH;
		const bool bOn = Shows(i), bPrime = F->Prime.Contains(i), bBack = F->Backup.Contains(i);
		if (i == Person) { P.Rect(X, Y, CellW - 4.f, CellH - 6.f, EkPick); }
		P.Photo(Photos, i, X + (CellW - 4.f - Z) * 0.5f, Y + 12.f, Z, bOn ? 1.f : 0.28f);
		const FLinearColor Ink = bOn ? EkInk : EkLine;
		P.Raw(X + CellW * 0.5f - 2.f, Y + Z + 22.f, C.Name, 16.f, Ink, 0.5f, 0, 0, CellW - 12.f);
		const FString Job = A9Language::T(C.Job);
		int32 Cut = INDEX_NONE;
		P.Raw(X + CellW * 0.5f - 2.f, Y + Z + 45.f, Job.FindChar(TEXT(','), Cut) ? Job.Left(Cut) : Job, 13.f, bOn ? EkSoft : EkLine, 0.5f, 0, 0, CellW - 12.f);
		if (bPrime || bBack) { P.Rect(X + 24.f, Y + Z - 14.f, CellW - 52.f, 22.f, EkRed, 3); P.Text(X + CellW * 0.5f - 2.f, Y + Z - 11.f, bPrime ? TEXT("PRIME") : TEXT("BACKUP"), 13.f, EkPaper, 0.5f, 1, 80, 0.f, 4); }
		P.Hit(X, Y, CellW - 4.f, CellH - 6.f, EHit::Person, i);
	}
}

void UA9CrewWidget::PaintDossier(FPen& P) const
{
	const FA9CrewFile* F = A9Crew::File();
	if (!F) { return; }
	const FA9Candidate& C = A9Crew::People()[Person];
	const float L = EkX + 60.f, M = EkX + 480.f, R = EkX + 1130.f;
	P.Photo(Photos, Person, L + 8.f, EkY + 48.f, 344.f);
	P.Rect(L + 142.f, EkY + 26.f, 76.f, 30.f, EkC(0xB9, 0xB7, 0xAE, 0.9f), 3);      // ataç bandı
	float Y = EkY + 424.f;
	auto Row = [&](const TCHAR* K, const FString& V) { P.Text(L, Y, K, 14.f, EkSoft, 0.f, 1, 40); P.Raw(L, Y + 18.f, V, 17.f, EkInk, 0.f, 0, 0, 370.f); P.Rect(L, Y + 42.f, 370.f, 1.f, EkLine); Y += 51.f; };
	Row(TEXT("CITIZENSHIP AND AGE"), A9Language::T(FString(C.Nation) + TEXT(" citizen")) + FString::Printf(TEXT(", %d"), C.Age));
	Row(TEXT("LANGUAGES"), EkTongues(C.Languages));
	Row(TEXT("ENGLISH ON THE RADIO"), A9Language::T(C.English >= 4 ? TEXT("Fluent") : (C.English == 3 ? TEXT("Good") : TEXT("Needs practice"))));
	Row(TEXT("JET FLIGHT HOURS"), C.JetHours ? A9Language::T(FString::Printf(TEXT("%d hours"), C.JetHours)) : A9Language::T(TEXT("None")));
	Row(TEXT("TIME IN ORBIT"), C.OrbitDays ? A9Language::T(FString::Printf(TEXT("%d days"), C.OrbitDays)) : A9Language::T(TEXT("None")));
	Row(TEXT("MEDICAL SCREENING"), A9Language::T(A9Crew::MedicalName(C.Medical)));
	P.Text(L, Y + 2.f, TEXT("The flight surgeon keeps the reasons."), 13.f, EkSoft, 0.f, 0, 0, 370.f);

	P.Raw(M, EkY + 40.f, C.Name, 36.f, EkInk, 0.f, 1, 40, 600.f);
	P.Text(M, EkY + 90.f, C.Job, 18.f, EkRed, 0.f, 0, 0, 600.f);
	P.Rect(M, EkY + 120.f, 600.f, 2.f, EkInk);
	Y = EkY + 136.f;
	const TPair<const TCHAR*, const TCHAR*> Parts[] = { { TEXT("EDUCATION"), C.School }, { TEXT("BACKGROUND"), C.Past }, { TEXT("STRENGTH"), C.Good }, { TEXT("LIMITATION"), C.Limit }, { TEXT("SEEN IN THE GROUP EXERCISE"), C.Seen } };
	for (const TPair<const TCHAR*, const TCHAR*>& X : Parts) { Y = P.Head(M, Y, 600.f, X.Key); Y = P.Wrap(M, Y, 600.f, X.Value, 20.f, EkInk) + 18.f; }

	Y = P.Head(R, EkY + 48.f, 490.f, TEXT("TECHNICAL ASSESSMENT"));
	for (int32 s = 0; s < A9Crew::Skills; ++s)
	{
		const int32 V = A9Crew::SkillOf(Person, static_cast<EA9Skill>(s));
		P.Text(R, Y, A9Crew::SkillName(s), 17.f, EkInk, 0.f, 0, 0, 280.f);
		P.Text(R + 490.f, Y, A9Crew::LevelName(V), 17.f, V >= 3 ? EkInk : (V == 0 ? EkLine : EkSoft), 1.f, V >= 3 ? 1 : 0, V >= 3 ? 20 : 0, 200.f);
		Y += 27.f;
	}
	Y = P.Head(R, Y + 14.f, 490.f, TEXT("POSTS THIS PERSON CAN HOLD"));
	for (int32 q = 0; q < A9Crew::Posts; ++q)
	{
		const int32 V = A9Crew::Fit(Person, q);
		if (V == 0) { continue; }
		P.Text(R, Y, A9Crew::PostName(q), 17.f, V == 2 ? EkInk : EkSoft, 0.f, 0, 0, 290.f);
		P.Text(R + 490.f, Y, V == 2 ? TEXT("Qualified") : TEXT("Can assist"), 17.f, V == 2 ? EkGood : EkSoft, 1.f, 0, 0, 190.f);
		Y += 27.f;
	}
	const float By = EkY + EkH - 150.f;
	P.Text(R, By - 34.f, A9Crew::StatusOf(*F, Person), 18.f, EkRed, 0.f, 1, 40, 490.f);
	P.Rect(R, By, 490.f, 52.f, EkPick);
	P.Text(R + 245.f, By + 15.f, F->Prime.Contains(Person) || F->Backup.Contains(Person) ? TEXT("Propose for one more post") : TEXT("Propose for a free post"), 19.f, EkInk, 0.5f, 1, 30, 470.f);
	P.Hit(R, By, 490.f, 52.f, EHit::Propose, 0);
	P.Text(R, By + 66.f, FString::Printf(TEXT("Person %d of %d"), Person + 1, A9Crew::People().Num()), 15.f, EkSoft);
	P.Text(R + 400.f, By + 62.f, TEXT("<"), 24.f, EkInk, 0.5f, 1); P.Hit(R + 370.f, By + 56.f, 60.f, 40.f, EHit::Prev, 0);
	P.Text(R + 465.f, By + 62.f, TEXT(">"), 24.f, EkInk, 0.5f, 1); P.Hit(R + 435.f, By + 56.f, 60.f, 40.f, EHit::Next, 0);
}

void UA9CrewWidget::PaintCrew(FPen& P) const
{
	const FA9CrewFile* F = A9Crew::File();
	if (!F) { return; }
	const bool bBackRow = PostAt >= A9Crew::Posts && PostAt < SignSlot;
	for (int32 c = 0; c < 2; ++c)
	{
		const float X = EkX + 50.f + c * 520.f, W = 500.f;
		P.Text(X, EkY + 34.f, c == 0 ? TEXT("PRIME CREW") : TEXT("BACKUP CREW"), 28.f, EkInk, 0.f, 1, 90);
		P.Text(X + W, EkY + 42.f, FString::Printf(TEXT("People: %d"), A9Crew::Members(*F, c == 1).Num()), 17.f, EkSoft, 1.f);
		for (int32 q = 0; q < A9Crew::Posts; ++q)
		{
			const int32 I = q + c * A9Crew::Posts, Who = A9Crew::At(*F, c == 1, q);
			const float Y = EkY + 84.f + q * 106.f;
			if (I == PostAt) { P.Rect(X - 6.f, Y, W + 12.f, 100.f, EkPick); }
			P.Rect(X, Y + 102.f, W, 1.f, EkLine);
			P.Hit(X - 6.f, Y, W + 12.f, 100.f, EHit::Post, I);
			if (Who >= 0) { P.Photo(Photos, Who, X + 8.f, Y + 9.f, 82.f); } else { P.Frame(X + 8.f, Y + 9.f, 82.f, 82.f, EkLine, 1.5f); }
			P.Text(X + 108.f, Y + 12.f, A9Crew::PostName(q), 15.f, EkSoft, 0.f, 1, 40, 380.f);
			if (Who >= 0)
			{
				P.Raw(X + 108.f, Y + 34.f, A9Crew::People()[Who].Name, 21.f, EkInk, 0.f, 0, 0, 320.f);
				P.Text(X + 108.f, Y + 64.f, A9Crew::People()[Who].Job, 14.f, EkSoft, 0.f, 0, 0, 380.f);
			}
			else { P.Text(X + 108.f, Y + 36.f, TEXT("Empty"), 21.f, EkRed); }
			if (I == PostAt)
			{
				P.Text(X + W - 62.f, Y + 32.f, TEXT("<"), 24.f, EkInk, 0.5f, 1); P.Hit(X + W - 84.f, Y + 24.f, 42.f, 44.f, EHit::Prev, I);
				P.Text(X + W - 20.f, Y + 32.f, TEXT(">"), 24.f, EkInk, 0.5f, 1); P.Hit(X + W - 42.f, Y + 24.f, 42.f, 44.f, EHit::Next, I);
			}
		}
	}
	// ---- İmza
	const bool bSigned = A9Crew::IsSigned(*F), bReady = A9Crew::Check(*F, false).Ready() && A9Crew::Check(*F, true).Ready();
	const float Sy = EkY + 748.f;
	P.Rect(EkX + 44.f, Sy, 1032.f, 56.f, PostAt == SignSlot ? EkPick : EkC(0xDC, 0xD1, 0xB6));
	P.Text(EkX + 560.f, Sy + 17.f, bSigned ? FString(TEXT("Signed. Any change needs a new signature")) : (bReady ? FString(TEXT("Sign the crew assignment")) : FString(TEXT("Both crews must be complete before you can sign"))), 19.f, bReady ? EkInk : EkSoft, 0.5f, 1, 30, 1000.f);
	P.Hit(EkX + 44.f, Sy, 1032.f, 56.f, EHit::Sign, 0);

	// ---- Sağ sütun: seçili ekibin durumu
	const float R = EkX + 1120.f, W = 510.f;
	const FA9CrewCheck C = A9Crew::Check(*F, bBackRow);
	const TArray<int32> Crew = A9Crew::Members(*F, bBackRow);
	float Y = EkY + 40.f;
	if (PostAt < SignSlot)
	{
		Y = P.Head(R, Y, W, TEXT("THIS POST NEEDS"));
		Y = P.Wrap(R, Y, W, A9Crew::PostNeed(PostAt % A9Crew::Posts), 17.f, EkInk) + 12.f;
	}
	Y = P.Head(R, Y, W, bBackRow ? TEXT("BACKUP CREW: SKILLS") : TEXT("PRIME CREW: SKILLS"));
	for (const FString& M : C.Missing) { P.Text(R, Y, M, 17.f, EkRed, 0.f, 0, 0, W); Y += 24.f; }
	auto Names = [](const TArray<EA9Skill>& L) { FString S; for (const EA9Skill K : L) { S += (S.IsEmpty() ? TEXT("") : TEXT(", ")) + A9Language::T(A9Crew::SkillName(static_cast<int32>(K))).ToLower(); } return S; };
	if (Crew.Num())
	{
		if (C.None.Num()) { P.Text(R, Y, TEXT("Nobody is trained in:"), 16.f, EkRed); Y = P.Wrap(R, Y + 22.f, W, Names(C.None), 16.f, EkInk) + 6.f; }
		if (C.Single.Num()) { P.Text(R, Y, TEXT("Only one person is trained in:"), 16.f, EkSoft); Y = P.Wrap(R, Y + 22.f, W, Names(C.Single), 16.f, EkInk) + 6.f; }
		if (!C.None.Num() && !C.Single.Num()) { P.Text(R, Y, TEXT("At least two people cover every skill."), 16.f, EkGood, 0.f, 0, 0, W); Y += 26.f; }
	}
	Y = P.Head(R, Y + 10.f, W, TEXT("OBSERVED TOGETHER"));
	const TArray<FA9CrewNote> Notes = A9Crew::Notes(Crew);
	if (!Notes.Num()) { Y = P.Wrap(R, Y, W, TEXT("Nothing written yet."), 16.f, EkSoft); }
	for (const FA9CrewNote& N : Notes)
	{
		if (Y > EkY + (bSigned ? 590.f : 680.f)) { break; }
		P.Rect(R, Y + 3.f, 5.f, 14.f, N.bGood ? EkGood : EkRed);
		P.Text(R + 14.f, Y, N.Who, 15.f, EkSoft, 0.f, 0, 0, W - 14.f);
		Y = P.Wrap(R + 14.f, Y + 20.f, W - 14.f, N.Text, 16.f, EkInk) + 8.f;
	}
	P.Wrap(R, EkY + 770.f, W, TEXT("Notes from interviews and one short exercise. They are not a forecast."), 14.f, EkSoft);
	if (bSigned) { P.Stamp(R + W * 0.5f, EkY + 712.f, TEXT("CREW ASSIGNED"), EkDay(F->Signed), FMath::Clamp(Stamped / 0.22f, 0.f, 1.f)); }
}

void UA9CrewWidget::PaintRules(FPen& P) const
{
	const float L = EkX + 70.f, R = EkX + 880.f, W = 730.f;
	P.Text(L, EkY + 40.f, TEXT("HOW ASTRONAUTS WERE CHOSEN"), 28.f, EkInk, 0.f, 1, 80);
	P.Text(L, EkY + 82.f, TEXT("Documented history"), 18.f, EkGood);
	P.Text(R, EkY + 40.f, TEXT("HOW YOU CHOOSE HERE"), 28.f, EkInk, 0.f, 1, 80);
	P.Text(R, EkY + 82.f, TEXT("Rules of this game. The people are fictional"), 18.f, EkRed);
	P.Rect(EkX + 840.f, EkY + 44.f, 1.5f, EkH - 90.f, EkLine);
	const TPair<const TCHAR*, const TCHAR*> Past[] = {
		{ TEXT("1959"), TEXT("NASA wanted military test pilots under 40 and shorter than 180 cm, with a degree and 1,500 jet hours. 508 files were read, 110 men qualified, and 7 were chosen.") },
		{ TEXT("1965"), TEXT("The first scientist-astronauts joined. They needed a doctorate or equal experience in science, medicine or engineering. The six who were chosen also learned to fly jets.") },
		{ TEXT("1978"), TEXT("NASA chose its first women astronauts, six of 35. Mission specialists no longer had to be pilots.") } };
	float Y = EkY + 128.f;
	for (const TPair<const TCHAR*, const TCHAR*>& X : Past) { Y = P.Head(L, Y, W - 30.f, X.Key); Y = P.Wrap(L, Y, W - 30.f, X.Value, 18.f, EkInk) + 20.f; }
	P.Wrap(L, EkY + EkH - 90.f, W - 30.f, TEXT("Source: NASA History, selection of the first astronauts, and NASA fact sheet on astronaut selection and training."), 14.f, EkSoft);
	const TPair<const TCHAR*, const TCHAR*> Here[] = {
		{ TEXT("WHO MAY APPLY"), TEXT("Women and men from every country, up to the age of 50. In real history this took decades longer.") },
		{ TEXT("THE CREW"), TEXT("Six posts and four to six people. One person can hold two posts. The commander never flies as pilot at the same time.") },
		{ TEXT("PRIME AND BACKUP"), TEXT("Both crews must be complete before you sign. Nobody can be in both.") },
		{ TEXT("WHAT THE NOTES MEAN"), TEXT("There is no number for how well people get along. You read what others saw, and you decide.") } };
	Y = EkY + 128.f;
	for (const TPair<const TCHAR*, const TCHAR*>& X : Here) { Y = P.Head(R, Y, W, X.Key); Y = P.Wrap(R, Y, W, X.Value, 18.f, EkInk) + 20.f; }
}
