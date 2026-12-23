// A9CareerWidget.cpp

#include "UI/A9CareerWidget.h"

#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Career/A9Career.h"
#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "InputCoreTypes.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9MissionProgram.h"
#include "Rendering/DrawElements.h"
#include "Save/A9SaveStore.h"
#include "Styling/CoreStyle.h"

namespace
{
	FLinearColor KrC(uint8 R, uint8 G, uint8 B, float A = 1.f) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; }
	const FLinearColor KrDesk = KrC(0x1B, 0x1D, 0x1A), KrFolder = KrC(0xB8, 0x9A, 0x66), KrFolderDim = KrC(0x9A, 0x80, 0x54), KrPaper = KrC(0xE8, 0xDF, 0xC9), KrInk = KrC(0x26, 0x24, 0x22), KrSoft = KrC(0x6E, 0x66, 0x57), KrLine = KrC(0xA8, 0x9C, 0x82), KrRed = KrC(0x9E, 0x2B, 0x25), KrPick = KrC(0xD6, 0xC2, 0x8F);
	constexpr float SheetX = 120.f, SheetY = 150.f, SheetW = 1680.f, SheetH = 850.f;
	const TCHAR* TabNames[] = { TEXT("SERVICE RECORD"), TEXT("CERTIFICATES"), TEXT("MISSION PATCHES"), TEXT("MEDALS"), TEXT("FLIGHT SUIT"), TEXT("PATCH WORKSHOP") };
	const TCHAR* WorkRows[] = { TEXT("Design"), TEXT("Shape"), TEXT("Cloth"), TEXT("Border"), TEXT("Symbol"), TEXT("Thread"), TEXT("Words") };
	const TCHAR* ShapeNames[] = { TEXT("Round"), TEXT("Shield"), TEXT("Triangle"), TEXT("Hexagon"), TEXT("Oval"), TEXT("Arch") };
	const TCHAR* SymbolNames[] = { TEXT("Moon"), TEXT("Earth"), TEXT("Lander"), TEXT("Rocket"), TEXT("Capsule"), TEXT("Star"), TEXT("Orbits"), TEXT("Parachute"), TEXT("Habitat"), TEXT("Antenna"), TEXT("Lightning"), TEXT("Rock") };
	constexpr int32 GridCols = 10;
	const TCHAR* FormCountries[] = { TEXT("Argentina"), TEXT("Australia"), TEXT("Brazil"), TEXT("Canada"), TEXT("China"), TEXT("Denmark"), TEXT("Egypt"), TEXT("Finland"), TEXT("France"), TEXT("Germany"), TEXT("Greece"), TEXT("Iceland"), TEXT("India"), TEXT("Iran"), TEXT("Ireland"), TEXT("Italy"), TEXT("Japan"), TEXT("Kenya"), TEXT("Korea"), TEXT("Mexico"), TEXT("Netherlands"), TEXT("Nigeria"), TEXT("Norway"), TEXT("Pakistan"), TEXT("Poland"), TEXT("Portugal"), TEXT("South Africa"), TEXT("Spain"), TEXT("Sweden"), TEXT("Switzerland"), TEXT("T\u00fcrkiye"), TEXT("Ukraine"), TEXT("United Kingdom"), TEXT("United States"), TEXT("Another country") };
	// Kumandayla yazı yazılamaz: hazır adlar arasında gezilir.
	const TCHAR* FormNames[] = { TEXT("Nora Marlow"), TEXT("Deniz Aksoy"), TEXT("Anders Holm"), TEXT("Elif Tuna"), TEXT("Freja Lund"), TEXT("Thomas Reed"), TEXT("Mina Sato"), TEXT("Leo Varga") };

	FString DateOf(const FDateTime& D) { static const TCHAR* M[] = { TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"), TEXT("June"), TEXT("July"), TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December") }; return FString::Printf(TEXT("%d %s %d"), D.GetDay(), M[D.GetMonth() - 1], D.GetYear()); }
	FString Span(float Sec) { const int32 M = FMath::FloorToInt(Sec / 60.f); return FString::Printf(TEXT("%d h %02d min"), M / 60, M % 60); }
	bool IsPrev(const FKey& K) { return K == EKeys::Left || K == EKeys::A || K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left; }
	bool IsNext(const FKey& K) { return K == EKeys::Right || K == EKeys::D || K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right; }
	bool IsUp(const FKey& K) { return K == EKeys::Up || K == EKeys::W || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up; }
	bool IsDown(const FKey& K) { return K == EKeys::Down || K == EKeys::S || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down; }
}

/** Referans karede çizen yardımcı. */
struct UA9CareerWidget::FPen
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
	/** Atlas karesi: Cols x Rows. */
	void Cell(UTexture2D* T, int32 I, int32 Cols, int32 Rows, float X, float Y, float W, float H, FLinearColor C = FLinearColor::White, int32 Up = 1) const
	{
		if (!T || I < 0) { return; }
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(W, H);
		const FVector2f U(static_cast<float>(I % Cols) / Cols, static_cast<float>(I / Cols) / Rows), D(1.f / Cols, 1.f / Rows);
		B.SetUVRegion(FBox2f(U + D * 0.004f, U + D * 0.996f));
		C.A *= A;
		FSlateDrawElement::MakeBox(Out, Layer + Up, Geo(X, Y, W, H), &B, ESlateDrawEffect::None, C);
	}
	/** Ön: 0 daktilo, 1 menü yazısı (başlık). */
	FSlateFontInfo Font(float Px, int32 Kind, int32 Spacing = 0) const
	{
		FSlateFontInfo F = Kind == 0 || !Face.IsValid() ? FCoreStyle::GetDefaultFontStyle(Kind == 0 ? "Mono" : "Bold", FMath::Max(6, FMath::RoundToInt(Px * 0.75f))) : FSlateFontInfo(Face, Px * 0.75f, FName(TEXT("Medium")));
		F.LetterSpacing = Spacing;
		return F;
	}
	static float Width(const FString& T, const FSlateFontInfo& F) { return static_cast<float>(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F, 1.f).X); }
	float Text(float X, float Y, const FString& T, float Px, FLinearColor C, float Align = 0.f, int32 Kind = 0, int32 Spacing = 0, float MaxW = 0.f, int32 Up = 2) const
	{
		const FSlateFontInfo F = Font(Px, Kind, Spacing);
		FString Str = A9Language::T(T);
		float W = Width(Str, F);
		if (MaxW > 0.f && W > MaxW) { while (Str.Len() > 1 && Width(Str + TEXT("\u2026"), F) > MaxW) { Str.LeftChopInline(1); } Str = Str.TrimEnd() + TEXT("\u2026"); W = Width(Str, F); }
		C.A *= A;
		FSlateDrawElement::MakeText(Out, Layer + Up, Geo(X - W * Align, Y, W + 6.f, Px * 1.5f), Str, F, ESlateDrawEffect::None, C);
		return W;
	}
	float Wrap(float X, float Y, float W, const FString& T, float Px, const FLinearColor& C, float Align = 0.f, float Lead = 1.42f) const
	{
		const FSlateFontInfo F = Font(Px, 0);
		TArray<FString> Words;
		T.ParseIntoArray(Words, TEXT(" "));
		FString Line;
		for (int32 i = 0; i <= Words.Num(); ++i)
		{
			const FString Try = i < Words.Num() ? (Line.IsEmpty() ? Words[i] : Line + TEXT(" ") + Words[i]) : FString();
			if (i == Words.Num() || Width(Try, F) > W) { if (!Line.IsEmpty()) { Text(X + W * Align, Y, Line, Px, C, Align); Y += Px * Lead; } Line = i < Words.Num() ? Words[i] : FString(); }
			else { Line = Try; }
		}
		return Y;
	}
	void Hit(float X, float Y, float W, float H, EHit K, int32 Param) const { Hits.Add({ FBox2D(FVector2D(X, Y), FVector2D(X + W, Y + H)), K, Param }); }
	/** Lastik damga: çift çerçeve, eğik değil ama mürekkebi eşit olmayan. */
	void Stamp(float X, float Y, const FString& T, const FString& T2, float K) const
	{
		FLinearColor C = KrRed;
		C.A = 0.86f * K;
		const float W = FMath::Max(Width(A9Language::T(T), Font(34.f, 1, 90)), Width(A9Language::T(T2), Font(17.f, 0))) + 76.f, Zoom = 1.f + (1.f - K) * 0.6f, H = 92.f;
		const float X0 = X - W * Zoom * 0.5f, Y0 = Y - H * Zoom * 0.5f;
		Frame(X0, Y0, W * Zoom, H * Zoom, C, 4.f, 3);
		Frame(X0 + 7.f, Y0 + 7.f, W * Zoom - 14.f, H * Zoom - 14.f, C, 1.5f, 3);
		Text(X, Y0 + 14.f * Zoom, T, 34.f, C, 0.5f, 1, 90, 0.f, 3);
		Text(X, Y0 + 58.f * Zoom, T2, 17.f, C, 0.5f, 0, 0, 0.f, 3);
	}
};

void UA9CareerWidget::Setup(const TSharedPtr<FStandaloneCompositeFont>& InFont, TFunction<void(int32)> InSound)
{
	Face = InFont;
	SoundFn = MoveTemp(InSound);
	SetVisibility(ESlateVisibility::Collapsed);
}

void UA9CareerWidget::Open()
{
	auto Load = [](const TCHAR* N) { return LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Career/Textures/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	Patches = Load(TEXT("T_KR_Arma"));
	Pins = Load(TEXT("T_KR_Rozet"));
	Cloth = Load(TEXT("T_KR_Tulum"));
	if (!Patches || !Pins || !Cloth) { UE_LOG(LogTemp, Error, TEXT("[A9] EKSIK VARLIK: kariyer dokulari")); }
	A9Career::Refresh();
	Reveal = 0.f;
	Stamped = 9.f;
	Exam = -1;
	bTyping = false;
	bForm = false;
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UA9CareerWidget::OpenForm()
{
	Open();
	bForm = true;
	bAccepted = false;
	Tab = ETab::Record;
	FormRow = FormResult = 0;
	FormPast = 1;
	FormName = -1;
	const TCHAR* Home = A9Language::Interface() == 1 ? TEXT("Denmark") : (A9Language::Interface() == 2 ? TEXT("T\u00fcrkiye") : TEXT("United States"));
	FormCountry = 0;
	for (int32 i = 0; i < UE_ARRAY_COUNT(FormCountries); ++i) { if (FCString::Strcmp(FormCountries[i], Home) == 0) { FormCountry = i; } }
}

void UA9CareerWidget::FormAct()
{
	FA9CareerFile* F = A9Career::File();
	if (!F) { return; }
	if (bAccepted) { FormResult = 1; Sound(1); return; }
	if (FormRow == 0) { if (bPad) { FormName = (FormName + 1) % UE_ARRAY_COUNT(FormNames); F->Name = FormNames[FormName]; A9Career::Changed(); } else { bTyping = true; } Sound(1); return; }
	if (FormRow == 3)
	{
		if (A9Career::Join(FormCountries[FormCountry], FormPast)) { bAccepted = true; Stamped = 0.f; Sound(1); } else { FormRow = 0; Sound(2); }
		return;
	}
	if (FormRow == 4) { F->bJoined = true; A9Career::Changed(); FormResult = 2; Sound(1); return; }
	FormRow = FormRow + 1;
	Sound(0);
}

bool UA9CareerWidget::FormKey(const FKey& K, bool bRepeat)
{
	const bool bOk = K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom;
	if (K == EKeys::Escape || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right) { if (bRepeat) { return true; } if (bAccepted) { FormResult = 1; return true; } Sound(2); return false; }
	if (bAccepted) { if (bOk && !bRepeat) { FormAct(); } return true; }
	if (IsUp(K) || IsDown(K)) { FormRow = (FormRow + (IsUp(K) ? 4 : 1)) % 5; Sound(0); return true; }
	if (IsPrev(K) || IsNext(K))
	{
		const int32 D = IsPrev(K) ? -1 : 1, Nc = UE_ARRAY_COUNT(FormCountries), Nn = UE_ARRAY_COUNT(FormNames);
		if (FormRow == 0) { if (FA9CareerFile* F = A9Career::File()) { FormName = (FMath::Max(FormName, D > 0 ? -1 : 0) + D + Nn) % Nn; F->Name = FormNames[FormName]; A9Career::Changed(); } }
		else if (FormRow == 1) { FormCountry = (FormCountry + D + Nc) % Nc; }
		else if (FormRow == 2) { FormPast = (FormPast - 1 + D + 3) % 3 + 1; }
		else { return true; }
		Sound(0);
		return true;
	}
	if (bOk && !bRepeat) { FormAct(); }
	return true;
}

void UA9CareerWidget::Close()
{
	SetVisibility(ESlateVisibility::Collapsed);
	Patches = nullptr;      // dokular yalnız dosya açıkken bellekte
	Pins = nullptr;
	Cloth = nullptr;
}

TArray<int32> UA9CareerWidget::List() const
{
	TArray<int32> L;
	const EA9CareerKind K = Tab == ETab::Patches ? EA9CareerKind::Patch : (Tab == ETab::Medals ? EA9CareerKind::Medal : EA9CareerKind::Certificate);
	const TArray<FA9CareerItem>& All = A9Career::Items();
	if (Tab == ETab::Certificates) { for (int32 b = 0; b < static_cast<int32>(EA9Branch::Count); ++b) { for (int32 i = 0; i < All.Num(); ++i) { if (All[i].Kind == K && static_cast<int32>(All[i].Branch) == b) { L.Add(i); } } } }
	else { for (int32 i = 0; i < All.Num(); ++i) { if (All[i].Kind == K) { L.Add(i); } } }
	return L;
}

int32 UA9CareerWidget::RowCount() const
{
	switch (Tab)
	{
	case ETab::Record: return 1;
	case ETab::Suit: return A9Career::Slots + 1;
	case ETab::Workshop: return UE_ARRAY_COUNT(WorkRows);
	default: return List().Num();
	}
}

void UA9CareerWidget::Go(ETab T)
{
	Tab = T;
	bTyping = false;
	Reveal = 0.55f;
	Sound(0);
}

int32 UA9CareerWidget::AnswerOf(int32 Shown) const { return (Shown + Seed + Question * 2) % 3; }      // 0 = doğru yanıt

void UA9CareerWidget::StartPaper(int32 P)
{
	Exam = P;
	Question = Choice = Right = 0;
	Answered = -1;
	Seed = FMath::RandRange(0, 2);
	if (FA9CareerFile* F = A9Career::File()) { ++F->PaperTries; A9Career::Changed(); }
	Reveal = 0.3f;
	Sound(1);
}

void UA9CareerWidget::NextQuestion()
{
	Answered = -1;
	Choice = 0;
	++Question;
	if (Question == A9Career::Papers()[Exam].Q.Num() && Right >= A9Career::PaperPass) { A9Career::PassPaper(Exam); Stamped = 0.f; }
	Sound(1);
}

void UA9CareerWidget::Step(int32 D)
{
	FA9CareerFile* F = A9Career::File();
	int32& R = Sel[static_cast<int32>(Tab)];
	if (!F) { return; }
	if (Tab == ETab::Suit)
	{
		if (R == A9Career::Slots) { F->SuitColor = static_cast<uint8>((F->SuitColor + D + A9Career::SuitCount) % A9Career::SuitCount); A9Career::Changed(); Sound(0); return; }
		TArray<FString> Can = { FString() };
		for (const FA9CareerItem& X : A9Career::Items()) { if (A9Career::Fits(R, X.Id)) { Can.Add(X.Id); } }
		for (int32 k = 0; k < F->Custom.Num(); ++k) { const FString Id = FString::Printf(TEXT("Custom%d"), k); if (A9Career::Fits(R, Id)) { Can.Add(Id); } }
		const int32 At = FMath::Max(0, Can.Find(A9Career::WornAt(R)));
		A9Career::Wear(R, Can[(At + D + Can.Num()) % Can.Num()]);
		Sound(Can.Num() > 1 ? 0 : 2);
	}
	else if (Tab == ETab::Workshop)
	{
		if (R == 0) { Design = (Design + D + A9Career::CustomMax) % A9Career::CustomMax; Sound(0); return; }
		if (!F->Custom.IsValidIndex(Design)) { while (F->Custom.Num() <= Design) { F->Custom.AddDefaulted(); } }
		FA9CustomPatch& C = F->Custom[Design];
		auto Turn = [D](uint8& V, int32 N) { V = static_cast<uint8>((V + D + N) % N); };
		if (R == 1) { Turn(C.Shape, A9Career::ShapeCount); } else if (R == 2) { Turn(C.Cloth, A9Career::ColorCount); } else if (R == 3) { Turn(C.Border, A9Career::ColorCount); }
		else if (R == 4) { Turn(C.Symbol, A9Career::SymbolCount); } else if (R == 5) { Turn(C.Ink, A9Career::ColorCount); }
		A9Career::Changed();
		Sound(0);
	}
	else if (Tab == ETab::Patches) { const int32 N = RowCount(); R = (R + D + N) % N; Sound(0); }
	else if (Tab == ETab::Medals) { const int32 N = RowCount(); R = (R + D + N) % N; Sound(0); }
}

void UA9CareerWidget::Act()
{
	const int32 R = Sel[static_cast<int32>(Tab)];
	FA9CareerFile* F = A9Career::File();
	if (!F) { return; }
	if (Tab == ETab::Record) { bTyping = !bPad; Sound(1); if (bPad && F->Name.IsEmpty()) { F->Name = TEXT("A9 Pilot"); A9Career::Changed(); } return; }
	if (Tab == ETab::Workshop) { if (R == 6) { while (F->Custom.Num() <= Design) { F->Custom.AddDefaulted(); } bTyping = !bPad; Sound(1); } else { Step(1); } return; }
	if (Tab == ETab::Suit) { Step(1); return; }
	const TArray<int32> L = List();
	if (!L.IsValidIndex(R)) { return; }
	const FA9CareerItem& X = A9Career::Items()[L[R]];
	if (X.Kind == EA9CareerKind::Patch)
	{
		// Arma tulumun ilk boş yerine dikilir; boş yer yoksa sağ göğüstekinin yerine.
		if (!A9Career::Holds(X.Id)) { Sound(2); return; }
		int32 Place = 0;
		for (int32 k = 0; k < 4; ++k) { if (A9Career::WornAt(k) == X.Id) { A9Career::Wear(k, FString()); Sound(2); return; } }
		for (int32 k = 0; k < 4; ++k) { if (A9Career::WornAt(k).IsEmpty()) { Place = k; break; } }
		A9Career::Wear(Place, X.Id);
		Sound(1);
		return;
	}
	if (A9Career::WaitsForSignature(X.Id)) { A9Career::Sign(X.Id); Stamped = 0.f; Sound(1); return; }
	if (!A9Career::Holds(X.Id))
	{
		TArray<FA9CareerNeed> N;
		X.Needs(FA9CareerFacts::Gather(), N);
		for (const FA9CareerNeed& K : N) { if (K.Paper >= 0 && !K.Met()) { StartPaper(K.Paper); return; } }
	}
	Sound(2);
}

bool UA9CareerWidget::Back()
{
	Sound(2);
	if (bTyping) { bTyping = false; return true; }
	if (bForm) { if (bAccepted) { FormResult = 1; return true; } return false; }
	if (Exam >= 0) { Exam = -1; return true; }
	return false;
}

bool UA9CareerWidget::HandleKey(const FKey& K, bool bRepeat)
{
	bPad = K.IsGamepadKey();
	const bool bOk = K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom;
	if (bTyping)
	{
		FA9CareerFile* F = A9Career::File();
		if (bOk || K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right) { bTyping = false; Sound(1); return true; }
		if (K == EKeys::BackSpace && F)
		{
			FString& T = Tab == ETab::Workshop && F->Custom.IsValidIndex(Design) ? F->Custom[Design].Motto : F->Name;
			if (!T.IsEmpty()) { T.LeftChopInline(1); A9Career::Changed(); }
		}
		return true;
	}
	if (bForm) { return FormKey(K, bRepeat); }
	if (K == EKeys::Escape || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right) { return bRepeat || Back(); }
	if (Exam >= 0)
	{
		const int32 N = A9Career::Papers()[Exam].Q.Num();
		if (Question >= N) { if (bOk && !bRepeat) { Exam = -1; Sound(1); } return true; }
		if (Answered < 0 && (IsUp(K) || IsDown(K))) { Choice = (Choice + (IsUp(K) ? 2 : 1)) % 3; Sound(0); }
		else if (bOk && !bRepeat) { if (Answered < 0) { Answered = Choice; const bool bGood = AnswerOf(Choice) == 0; Right += bGood ? 1 : 0; Sound(bGood ? 1 : 2); } else { NextQuestion(); } }
		return true;
	}
	constexpr int32 TabsN = static_cast<int32>(ETab::Count);
	if (K == EKeys::Tab || K == EKeys::E || K == EKeys::PageDown || K == EKeys::Gamepad_RightShoulder) { Go(static_cast<ETab>((static_cast<int32>(Tab) + 1) % TabsN)); return true; }
	if (K == EKeys::Q || K == EKeys::PageUp || K == EKeys::Gamepad_LeftShoulder) { Go(static_cast<ETab>((static_cast<int32>(Tab) + TabsN - 1) % TabsN)); return true; }
	int32& R = Sel[static_cast<int32>(Tab)];
	const int32 N = FMath::Max(1, RowCount()), Jump = Tab == ETab::Patches ? GridCols : (Tab == ETab::Medals ? 0 : 1);
	if (IsUp(K) || IsDown(K)) { if (Jump) { const int32 To = R + (IsUp(K) ? -Jump : Jump); R = Tab == ETab::Patches ? (To >= 0 && To < N ? To : R) : (To + N) % N; Sound(0); Stamped = 9.f; } return true; }
	if (IsPrev(K) || IsNext(K)) { Step(IsPrev(K) ? -1 : 1); return true; }
	if (bOk && !bRepeat) { Act(); }
	return true;
}

void UA9CareerWidget::HandleChar(TCHAR C)
{
	FA9CareerFile* F = A9Career::File();
	if (!bTyping || !F) { return; }
	const bool bWords = Tab == ETab::Workshop && F->Custom.IsValidIndex(Design);
	FString& T = bWords ? F->Custom[Design].Motto : F->Name;
	if (T.Len() >= (bWords ? 14 : 22) || !(FChar::IsAlnum(C) || C == TEXT(' ') || C == TEXT('-') || C == TEXT('.') || C == TEXT('\'')) || (C == TEXT(' ') && T.IsEmpty())) { return; }
	T.AppendChar(C);
	A9Career::Changed();
}

void UA9CareerWidget::HandleWheel(float Delta) { if (Exam < 0 && !bTyping) { HandleKey(Delta > 0.f ? EKeys::Up : EKeys::Down, true); } }

void UA9CareerWidget::HandleHover(const FVector2D& ScreenPos)
{
	bPad = false;
	const FVector2D P = (GetCachedGeometry().AbsoluteToLocal(ScreenPos) - RefOffset) / FMath::Max(RefScale, 0.01f);
	for (int32 i = Hits.Num() - 1; i >= 0; --i)
	{
		if (!Hits[i].Box.IsInsideOrOn(P)) { continue; }
		if (Hits[i].Kind == EHit::Answer && Answered < 0) { Choice = Hits[i].Param; }
		return;
	}
}

bool UA9CareerWidget::HandleClick(const FVector2D& ScreenPos)
{
	bPad = false;
	const FVector2D P = (GetCachedGeometry().AbsoluteToLocal(ScreenPos) - RefOffset) / FMath::Max(RefScale, 0.01f);
	for (int32 i = Hits.Num() - 1; i >= 0; --i)
	{
		if (!Hits[i].Box.IsInsideOrOn(P)) { continue; }
		const FHit H = Hits[i];
		if (bForm) { bTyping = false; if (H.Kind == EHit::Prev || H.Kind == EHit::Next) { FormRow = H.Param; FormKey(H.Kind == EHit::Prev ? EKeys::Left : EKeys::Right, false); } else { FormRow = H.Param; FormAct(); } return true; }
		int32& R = Sel[static_cast<int32>(Tab)];
		switch (H.Kind)
		{
		case EHit::Tab: Go(static_cast<ETab>(H.Param)); break;
		case EHit::Row: if (R == H.Param) { Act(); } else { R = H.Param; bTyping = false; Stamped = 9.f; Sound(0); } break;
		case EHit::Answer: if (Answered < 0) { Choice = H.Param; } HandleKey(EKeys::Enter, false); break;
		case EHit::Prev: R = H.Param; Step(-1); break;
		case EHit::Next: R = H.Param; Step(1); break;
		case EHit::Act: Act(); break;
		}
		return true;
	}
	return true;
}

FString UA9CareerWidget::GetDebugState() const
{
	return FString::Printf(TEXT("personel sayfa=%d satir=%d sinav=%d soru=%d dogru=%d yaziyor=%d"), static_cast<int32>(Tab), Sel[static_cast<int32>(Tab)], Exam, Question, Right, bTyping ? 1 : 0);
}

void UA9CareerWidget::NativeTick(const FGeometry& MyGeometry, float Dt)
{
	Super::NativeTick(MyGeometry, Dt);
	const float D = FMath::Min(Dt, 0.05f);
	Time += D;
	Reveal = FMath::Min(1.f, Reveal + D * 3.4f);
	Stamped += D;
	if (IsVisible()) { InvalidateLayoutAndVolatility(); }
}

// ---------------------------------------------------------------------------
// Çizim
// ---------------------------------------------------------------------------

int32 UA9CareerWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const FVector2D Size = G.GetLocalSize();
	RefScale = static_cast<float>(FMath::Min(Size.X / 1920.0, Size.Y / 1080.0));
	RefOffset = FVector2D((Size.X - 1920.0 * RefScale) * 0.5, (Size.Y - 1080.0 * RefScale) * 0.5);
	Hits.Reset();
	const float Ease = 1.f - FMath::Pow(1.f - Reveal, 3.f);
	FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(), FPen::White(), ESlateDrawEffect::None, KrDesk);
	FPen P{ G, Out, Layer + 2, RefScale, RefOffset, Face, Hits };
	// Masa ışığı: ortası hafif aydınlık.
	for (int32 i = 0; i < 6; ++i) { P.Rect(-40.f + i * 130.f, 0.f, 2000.f - i * 260.f, 1080.f, FLinearColor(1.f, 0.93f, 0.8f, 0.010f)); }
	const float Down = (1.f - Ease) * 24.f;
	// ---- Karton dosya ve sekmeler
	P.Layer += 1;
	for (int32 i = 5; i > 0; --i) { P.Rect(SheetX - 22.f - i * 3.f, SheetY - 12.f - i * 2.f + 10.f, SheetW + 44.f + i * 6.f, SheetH + 34.f + i * 5.f, FLinearColor(0.f, 0.f, 0.f, 0.10f)); }
	constexpr float TabW = 272.f, TabGap = 14.f;
	for (int32 t = 0; t < (bForm ? 0 : static_cast<int32>(ETab::Count)); ++t)
	{
		const bool bOn = t == static_cast<int32>(Tab);
		const float X = SheetX - 22.f + t * (TabW + TabGap), Y = bOn ? 84.f : 94.f;
		P.Rect(X, Y, TabW, 60.f, bOn ? KrFolder : KrFolderDim);
		P.Rect(X + 14.f, Y + 9.f, TabW - 28.f, 30.f, bOn ? KrPaper : KrC(0xC9, 0xBE, 0xA4), 1);
		P.Text(X + TabW * 0.5f, Y + 13.f, TabNames[t], 17.f, bOn ? KrInk : KrSoft, 0.5f, 1, 60, TabW - 34.f, 2);
		P.Hit(X, Y, TabW, 60.f, EHit::Tab, t);
	}
	P.Rect(SheetX - 22.f, SheetY - 12.f, SheetW + 44.f, SheetH + 34.f, KrFolder);
	P.Layer += 3;
	// ---- Kâğıt
	P.A = FMath::Min(1.f, Ease + 0.15f);
	P.Rect(SheetX, SheetY + Down * 0.3f, SheetW, SheetH, KrPaper);
	for (int32 i = 0; i < 4; ++i) { const FLinearColor C = KrC(0x8F, 0x79, 0x52, 0.05f); const float W = 6.f + i * 10.f; P.Rect(SheetX, SheetY, W, SheetH, C); P.Rect(SheetX + SheetW - W, SheetY, W, SheetH, C); P.Rect(SheetX, SheetY, SheetW, W, C); P.Rect(SheetX, SheetY + SheetH - W, SheetW, W, C); }
	for (const float X : { SheetX + 26.f, SheetX + 26.f }) { for (const float Y : { SheetY + 190.f, SheetY + 640.f }) { P.Rect(X, Y, 14.f, 14.f, KrFolderDim); } }      // delgeç
	P.Layer += 1;
	if (bForm) { PaintForm(P); }
	else if (Exam >= 0) { PaintExam(P); }
	else
	{
		switch (Tab)
		{
		case ETab::Record: PaintRecord(P); break;
		case ETab::Certificates: PaintCertificates(P); break;
		case ETab::Patches: PaintPatches(P); break;
		case ETab::Medals: PaintMedals(P); break;
		case ETab::Suit: PaintSuitPage(P); break;
		default: PaintWorkshop(P); break;
		}
	}
	P.A = 1.f;
	const FString Foot = bForm && !bTyping ? (bPad ? A9Gamepad::Names(TEXT("Up / Down: line      Left / Right: change      A: next      B: back")) : FString(TEXT("Up / Down: line      Left / Right: change      Enter: write or next      Esc: back"))) : Exam >= 0 ? FString(TEXT("Up / Down: choose      Enter: answer      Esc: leave the examination"))
		: bTyping ? FString(TEXT("Type      Backspace: delete      Enter: done"))
		: bPad ? A9Gamepad::Names(TEXT("LB / RB: page      D-pad: choose      A: open or sign      B: close the file")) : FString(TEXT("Q / E: page      Arrows: choose      Enter: open or sign      Esc: close the file"));
	P.Text(960.f, 1034.f, Foot, 17.f, KrC(0xC9, 0xBE, 0xA4), 0.5f);
	return P.Layer + 6;
}

void UA9CareerWidget::PaintCustom(FPen& P, const FA9CustomPatch& C, float X, float Y, float Z, float Alpha) const
{
	auto Tint = [Alpha](int32 I) { FLinearColor T = A9Career::PatchColor(I); T.A = Alpha; return T; };
	P.Cell(Patches, 32 + FMath::Min<int32>(C.Shape, A9Career::ShapeCount - 1), 8, 8, X, Y, Z, Z, Tint(C.Cloth), 1);
	P.Cell(Patches, 38 + FMath::Min<int32>(C.Shape, A9Career::ShapeCount - 1), 8, 8, X, Y, Z, Z, Tint(C.Border), 3);
	const float K = C.Motto.IsEmpty() ? 0.80f : 0.68f, Lift = C.Motto.IsEmpty() ? (C.Shape == 2 ? 0.08f : 0.f) : (C.Shape == 2 ? 0.f : -0.07f);
	P.Cell(Patches, 44 + FMath::Min<int32>(C.Symbol, A9Career::SymbolCount - 1), 8, 8, X + Z * (1.f - K) * 0.5f, Y + Z * ((1.f - K) * 0.5f + Lift), Z * K, Z * K, Tint(C.Ink), 2);
	if (!C.Motto.IsEmpty()) { P.Text(X + Z * 0.5f, Y + Z * (C.Shape == 2 ? 0.72f : 0.70f), C.Motto.ToUpper(), Z * (C.Motto.Len() > 9 ? 0.068f : 0.088f), Tint(C.Ink), 0.5f, 1, 40, 0.f, 3); }
}

void UA9CareerWidget::PaintWorn(FPen& P, const FString& Id, float X, float Y, float Z) const
{
	const FA9CareerFile* F = A9Career::File();
	if (Id.IsEmpty() || !F) { return; }
	if (Id.StartsWith(TEXT("Custom"))) { const int32 k = FCString::Atoi(*Id.Mid(6)); if (F->Custom.IsValidIndex(k)) { PaintCustom(P, F->Custom[k], X, Y, Z, 1.f); } return; }
	const int32 I = A9Career::Find(Id);
	if (I < 0) { return; }
	const FA9CareerItem& T = A9Career::Items()[I];
	if (T.Kind == EA9CareerKind::Patch) { P.Cell(Patches, T.Cell, 8, 8, X, Y, Z, Z); } else { P.Cell(Pins, T.Cell, 8, 4, X, Y, Z, Z); }
}

void UA9CareerWidget::PaintSuit(FPen& P, float X, float Y, float Z, bool bEdit) const
{
	const FA9CareerFile* F = A9Career::File();
	if (!F) { return; }
	P.Cell(Cloth, 0, 1, 1, X, Y, Z, Z, A9Career::SuitTint(F->SuitColor), 1);
	// Yerler tulum resminin 1024'lük karesinde: orta X, orta Y, boy.
	static const FVector At[] = { FVector(374, 330, 176), FVector(652, 330, 176), FVector(158, 400, 138), FVector(866, 400, 138), FVector(652, 238, 150) };
	const float K = Z / 1024.f;
	const int32 R = Sel[static_cast<int32>(ETab::Suit)];
	P.Layer += 2;
	// Ad etiketi: siyah deri üstüne altın yazı.
	const FString Name = F->Name.IsEmpty() ? FString(TEXT("NO NAME")) : F->Name.ToUpper();
	P.Rect(X + 288.f * K, Y + 212.f * K, 172.f * K, 46.f * K, KrC(0x1C, 0x19, 0x17));
	P.Frame(X + 291.f * K, Y + 215.f * K, 166.f * K, 40.f * K, KrC(0xB9, 0x92, 0x4A), FMath::Max(1.f, 1.6f * K));
	P.Text(X + 374.f * K, Y + (Name.Len() > 12 ? 225.f : 221.f) * K, Name, (Name.Len() > 12 ? 15.f : 21.f) * K, KrC(0xD9, 0xB4, 0x66), 0.5f, 1, 20, 160.f * K, 1);
	for (int32 s = 0; s < A9Career::Slots; ++s)
	{
		const float W = static_cast<float>(At[s].Z) * K, Px = X + static_cast<float>(At[s].X) * K - W * 0.5f, Py = Y + static_cast<float>(At[s].Y) * K - W * 0.5f;
		const FString Id = A9Career::WornAt(s);
		if (bEdit && s == R) { P.Frame(Px - 6.f, Py + (s == 4 ? W * 0.2f : -6.f), W + 12.f, s == 4 ? W * 0.6f : W + 12.f, KrC(0xF2, 0xD0, 0x7A, 0.55f + 0.35f * FMath::Sin(Time * 4.f)), 2.5f, 3); }
		else if (bEdit && Id.IsEmpty() && s != 4) { P.Frame(Px + W * 0.1f, Py + W * 0.1f, W * 0.8f, W * 0.8f, FLinearColor(0.f, 0.f, 0.f, 0.16f), 1.5f); }
		PaintWorn(P, Id, Px, Py, W);
		if (bEdit) { P.Hit(Px, Py, W, W, EHit::Row, s); }
	}
	// Şerit çubukları: imzalı madalyalar, üçerli sıra.
	int32 n = 0;
	for (const FA9CareerItem& T : A9Career::Items())
	{
		if (T.Kind != EA9CareerKind::Medal || !A9Career::Holds(T.Id)) { continue; }
		const float W = 62.f * K;
		P.Cell(Pins, T.Cell + 6, 8, 4, X + (556.f + (n % 3) * 60.f) * K, Y + (424.f + (n / 3) * 20.f) * K, W, W, FLinearColor::White, 1);
		++n;
	}
	P.Layer -= 2;
}

void UA9CareerWidget::PaintRecord(FPen& P) const
{
	const FA9CareerFile* F = A9Career::File();
	if (!F) { return; }
	auto Stat = [](const TCHAR* N) { return FMath::Max(0.f, A9FlightLog::GetStat(N)); };
	const FA9CareerFacts X = FA9CareerFacts::Gather();
	float Y = SheetY + 46.f;
	P.Text(SheetX + 90.f, Y, TEXT("ASTRONAUT PERSONNEL FILE"), 34.f, KrInk, 0.f, 1, 110);
	P.Text(SheetX + 1030.f, Y + 10.f, FString::Printf(TEXT("FILE  A9-%03d"), 100 + A9Save::Active()), 21.f, KrRed, 1.f);
	P.Text(SheetX + 90.f, Y + 48.f, TEXT("AETHER9 PROGRAM, FLIGHT CREW OFFICE"), 17.f, KrSoft);
	P.Rect(SheetX + 90.f, Y + 80.f, 940.f, 2.f, KrInk);
	Y += 104.f;
	auto Field = [&](float Fx, const TCHAR* L, const FString& V, float W, bool bPick = false)
	{
		if (bPick) { P.Rect(Fx - 8.f, Y - 6.f, W + 16.f, 62.f, KrPick, -1 + 1); }
		P.Text(Fx, Y, L, 14.f, KrSoft, 0.f, 1, 60);
		P.Text(Fx, Y + 20.f, V, 24.f, KrInk, 0.f, 0, 0, W);
		P.Rect(Fx, Y + 52.f, W, 1.5f, KrLine);
	};
	const bool bCaret = bTyping && FMath::Fmod(Time, 1.f) < 0.55f;
	Field(SheetX + 90.f, TEXT("NAME"), (F->Name.IsEmpty() && !bTyping ? FString(*A9Gamepad::Names(bPad ? TEXT("Press A") : TEXT("Press Enter to write"))) : F->Name) + (bCaret ? TEXT("_") : TEXT("")), 450.f, true);
	P.Hit(SheetX + 82.f, Y - 6.f, 466.f, 62.f, EHit::Row, 0);
	Field(SheetX + 580.f, TEXT("POSITION"), A9Career::Title(), 450.f);
	Y += 82.f;
	Field(SheetX + 90.f, TEXT("ENTERED THE PROGRAM"), DateOf(F->Entered) + (F->Past ? TEXT(", ") + A9Language::T(A9Career::PastName(F->Past)).ToLower() : FString()), 450.f);
	Field(SheetX + 580.f, TEXT("GRADE FROM FLIGHTS"), UA9MissionProgram::RankName(X.Quals.Num()), 450.f);
	Y += 100.f;
	// ---- daktilo edilmiş tablo, iki sütun
	const TPair<FString, FString> Rows[] = {
		{ TEXT("Time in flight"), Span(Stat(TEXT("FlightSec"))) }, { TEXT("Certificates"), FString::Printf(TEXT("%d of 20"), A9Career::CountHeld(EA9CareerKind::Certificate)) },
		{ TEXT("Time on the surface"), Span(Stat(TEXT("EvaSec"))) }, { TEXT("Medals"), FString::Printf(TEXT("%d of 6"), A9Career::CountHeld(EA9CareerKind::Medal)) },
		{ TEXT("Launches to orbit"), FString::Printf(TEXT("%.0f"), Stat(TEXT("Launches"))) }, { TEXT("Mission patches"), FString::Printf(TEXT("%d of 30"), A9Career::CountHeld(EA9CareerKind::Patch)) },
		{ TEXT("Moon landings"), FString::Printf(TEXT("%.0f of %.0f tries"), Stat(TEXT("Landings")), Stat(TEXT("LandingTries"))) }, { TEXT("Flight plans filed"), FString::Printf(TEXT("%d of 8"), X.Plans) },
		{ TEXT("Dockings"), FString::Printf(TEXT("%.0f"), Stat(TEXT("Dockings"))) }, { TEXT("Cores and samples"), FString::Printf(TEXT("%.0f"), X.Cores + Stat(TEXT("Samples"))) },
		{ TEXT("Splashdowns"), FString::Printf(TEXT("%.0f"), Stat(TEXT("Splashdowns"))) }, { TEXT("Old signals found"), FString::Printf(TEXT("%d of %d"), X.Finds, X.FindCount) },
		{ TEXT("Safe flights in a row"), FString::Printf(TEXT("%.0f, best %.0f"), Stat(TEXT("SafeRow")), Stat(TEXT("SafeRowBest"))) }, { TEXT("Moonbase buildings"), FString::Printf(TEXT("%d of 10"), X.Buildings) },
		{ TEXT("Failed flights"), FString::Printf(TEXT("%.0f"), Stat(TEXT("Failures"))) }, { TEXT("Written papers"), FString::Printf(TEXT("%d of 5, %d tries"), FMath::CountBits(static_cast<uint64>(F->Papers)), F->PaperTries) } };
	for (int32 i = 0; i < UE_ARRAY_COUNT(Rows); ++i)
	{
		const float Rx = SheetX + (i % 2 ? 580.f : 90.f), Ry = Y + (i / 2) * 33.f;
		P.Text(Rx, Ry, Rows[i].Key, 18.f, KrSoft);
		P.Text(Rx + 450.f, Ry, Rows[i].Value, 18.f, KrInk, 1.f);
		P.Rect(Rx, Ry + 27.f, 450.f, 1.f, KrC(0xC6, 0xBA, 0x9E));
	}
	Y += 8 * 33.f + 22.f;
	P.Text(SheetX + 90.f, Y, TEXT("LAST ENTRIES"), 15.f, KrSoft, 0.f, 1, 60);
	Y += 26.f;
	int32 n = 0;
	for (int32 i = F->Stamps.Num() - 1; i >= 0 && n < 6; --i)
	{
		const int32 I = A9Career::Find(F->Stamps[i].Id);
		if (I < 0) { continue; }
		static const TCHAR* Kinds[] = { TEXT("Certificate"), TEXT("Medal"), TEXT("Patch") };
		const float Lx = SheetX + (n % 2 ? 580.f : 90.f);
		P.Text(Lx, Y + (n / 2) * 27.f, FString::Printf(TEXT("%s: %s%s"), Kinds[static_cast<int32>(A9Career::Items()[I].Kind)], A9Career::Items()[I].Name, F->Stamps[i].bSigned ? TEXT("") : TEXT(" (sign it)")), 17.f, F->Stamps[i].bSigned ? KrInk : KrRed, 0.f, 0, 0, 450.f);
		++n;
	}
	if (n == 0) { P.Text(SheetX + 90.f, Y, TEXT("None yet. The first paper waits under Certificates."), 17.f, KrInk); }
	PaintSuit(P, SheetX + 1090.f, SheetY + 90.f, 540.f, false);
	P.Text(SheetX + 1360.f, SheetY + 652.f, A9Career::SuitName(F->SuitColor), 17.f, KrSoft, 0.5f);
	if (const int32 U = A9Career::Unsigned(); U > 0) { P.Stamp(SheetX + 1360.f, SheetY + 740.f, FString::Printf(TEXT("%d TO SIGN"), U), TEXT("see Certificates and Medals"), 1.f); }
}

void UA9CareerWidget::PaintNeeds(FPen& P, int32 Item, float X, float Y, float W) const
{
	TArray<FA9CareerNeed> N;
	A9Career::Items()[Item].Needs(FA9CareerFacts::Gather(), N);
	for (const FA9CareerNeed& K : N)
	{
		P.Frame(X, Y + 2.f, 20.f, 20.f, KrInk, 1.5f, 1);
		if (K.Met()) { P.Text(X + 10.f, Y - 4.f, TEXT("X"), 24.f, KrRed, 0.5f, 1, 0, 0.f, 3); }
		const bool bNumber = K.Need > 1.f || FCString::Strlen(K.Unit) > 0;
		const FString V = !bNumber ? FString() : (K.Need < 10.f && FCString::Strcmp(K.Unit, TEXT("h")) == 0 ? FString::Printf(TEXT("%.1f of %.0f h"), FMath::Min(K.Have, K.Need), K.Need) : FString::Printf(TEXT("%.0f of %.0f %s"), FMath::Min(FMath::FloorToFloat(K.Have), K.Need), K.Need, K.Unit));
		if (bNumber && !K.Text.Contains(TEXT("graded"))) { P.Text(X + W, Y, V, 18.f, K.Met() ? KrInk : KrSoft, 1.f); }
		P.Text(X + 36.f, Y, K.Text, 18.f, K.Met() ? KrInk : KrSoft, 0.f, 0, 0, W - (bNumber ? 230.f : 40.f));
		Y += 36.f;
	}
}

void UA9CareerWidget::PaintCertificates(FPen& P) const
{
	const TArray<int32> L = List();
	const int32 R = FMath::Clamp(Sel[static_cast<int32>(Tab)], 0, L.Num() - 1);
	const TArray<FA9CareerItem>& All = A9Career::Items();
	float Y = SheetY + 34.f;
	int32 Branch = -1;
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const FA9CareerItem& X = All[L[i]];
		if (static_cast<int32>(X.Branch) != Branch) { Branch = static_cast<int32>(X.Branch); Y += Branch ? 10.f : 0.f; P.Text(SheetX + 70.f, Y, A9Career::BranchName(X.Branch), 14.f, KrRed, 0.f, 1, 50); Y += 22.f; }
		if (i == R) { P.Rect(SheetX + 60.f, Y - 2.f, 500.f, 29.f, KrPick); }
		const bool bHeld = A9Career::Holds(X.Id), bWait = A9Career::WaitsForSignature(X.Id);
		P.Cell(Pins, X.Cell, 8, 4, SheetX + 64.f, Y - 10.f, 46.f, 46.f, FLinearColor(1.f, 1.f, 1.f, bHeld ? 1.f : 0.22f));
		P.Text(SheetX + 118.f, Y, X.Name, 18.f, bHeld || bWait ? KrInk : KrSoft);
		P.Text(SheetX + 550.f, Y, bHeld ? TEXT("held") : (bWait ? TEXT("sign") : TEXT("")), 16.f, bWait ? KrRed : KrSoft, 1.f);
		P.Hit(SheetX + 60.f, Y - 2.f, 500.f, 29.f, EHit::Row, i);
		Y += 29.f;
	}
	// ---- Belge
	const FA9CareerItem& X = All[L[R]];
	const FA9CareerStamp* S = A9Career::Stamp(X.Id);
	const float Dx = SheetX + 620.f, Dy = SheetY + 40.f, Dw = 1000.f, Dh = 770.f, Cx = Dx + Dw * 0.5f;
	P.Rect(Dx + 6.f, Dy + 8.f, Dw, Dh, FLinearColor(0.f, 0.f, 0.f, 0.18f));
	P.Rect(Dx, Dy, Dw, Dh, KrC(0xF1, 0xEA, 0xD8), 1);
	P.Layer += 2;
	P.Frame(Dx + 18.f, Dy + 18.f, Dw - 36.f, Dh - 36.f, KrC(0x3C, 0x4A, 0x44), 5.f);
	P.Frame(Dx + 30.f, Dy + 30.f, Dw - 60.f, Dh - 60.f, KrC(0x3C, 0x4A, 0x44), 1.5f);
	P.Text(Cx, Dy + 58.f, TEXT("AETHER9 PROGRAM"), 18.f, KrSoft, 0.5f, 1, 160);
	P.Text(Cx, Dy + 88.f, FString(X.Name).ToUpper(), 42.f, KrInk, 0.5f, 1, 80, Dw - 100.f);
	P.Cell(Pins, X.Cell, 8, 4, Cx - 95.f, Dy + 116.f, 190.f, 190.f, FLinearColor(1.f, 1.f, 1.f, S ? 1.f : 0.35f));
	const FString Name = A9Career::PlayerName().IsEmpty() ? FString(TEXT("The holder")) : A9Career::PlayerName();
	if (S)
	{
		P.Text(Cx, Dy + 318.f, TEXT("This is to certify that"), 19.f, KrSoft, 0.5f);
		P.Text(Cx, Dy + 352.f, Name, 34.f, KrInk, 0.5f, 0, 0, Dw - 160.f);
		P.Rect(Cx - 300.f, Dy + 402.f, 600.f, 1.5f, KrLine);
		P.Wrap(Cx - 360.f, Dy + 422.f, 720.f, FString(X.Text) + TEXT("."), 21.f, KrInk, 0.5f);
		P.Rect(Dx + 90.f, Dy + 640.f, 300.f, 1.5f, KrInk);
		P.Text(Dx + 90.f, Dy + 648.f, TEXT("Signature of the holder"), 15.f, KrSoft);
		P.Rect(Dx + 610.f, Dy + 640.f, 300.f, 1.5f, KrInk);
		P.Text(Dx + 610.f, Dy + 648.f, TEXT("Date"), 15.f, KrSoft);
		if (S->bSigned)
		{
			P.Text(Dx + 100.f, Dy + 602.f, Name, 26.f, KrC(0x22, 0x36, 0x66), 0.f, 0, -40, 290.f);
			P.Text(Dx + 616.f, Dy + 608.f, DateOf(S->When), 22.f, KrInk);
			P.Stamp(Cx, Dy + 548.f, TEXT("APPROVED"), TEXT("Flight Crew Office"), FMath::Clamp(Stamped * 7.f, 0.f, 1.f));
		}
		else { P.Text(Cx, Dy + 560.f, *A9Gamepad::Names(bPad ? TEXT("Press A to sign") : TEXT("Press Enter to sign")), 26.f, KrRed, 0.5f, 1, 40); P.Hit(Cx - 200.f, Dy + 540.f, 400.f, 70.f, EHit::Act, 0); }
	}
	else
	{
		P.Wrap(Cx - 360.f, Dy + 312.f, 720.f, FString(TEXT("The holder ")) + X.Text + TEXT("."), 19.f, KrSoft, 0.5f);
		P.Text(Dx + 90.f, Dy + 384.f, TEXT("REQUIREMENTS"), 15.f, KrRed, 0.f, 1, 60);
		PaintNeeds(P, L[R], Dx + 90.f, Dy + 414.f, Dw - 180.f);
		TArray<FA9CareerNeed> N;
		X.Needs(FA9CareerFacts::Gather(), N);
		for (const FA9CareerNeed& K : N) { if (K.Paper >= 0 && !K.Met()) { P.Text(Cx, Dy + 604.f, FString::Printf(TEXT("%s to sit the paper: %s"), *A9Gamepad::Names(bPad ? TEXT("Press A") : TEXT("Press Enter")), A9Career::Papers()[K.Paper].Name), 21.f, KrRed, 0.5f, 1, 20); P.Hit(Cx - 320.f, Dy + 590.f, 640.f, 54.f, EHit::Act, 0); break; } }
	}
	const bool bReal = FCString::Strlen(X.Real) > 0;
	P.Wrap(Dx + 90.f, Dy + 684.f, Dw - 180.f, bReal ? FString(TEXT("Real world: ")) + X.Real + TEXT(" This certificate is valid only in the game.") : FString(TEXT("Fictional qualification of the Aether9 story.")), 15.f, KrSoft, 0.5f, 1.35f);
	P.Layer -= 2;
}

void UA9CareerWidget::PaintPatches(FPen& P) const
{
	const TArray<int32> L = List();
	const TArray<FA9CareerItem>& All = A9Career::Items();
	const int32 R = FMath::Clamp(Sel[static_cast<int32>(Tab)], 0, L.Num() - 1);
	constexpr float Step_ = 158.f;
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const FA9CareerItem& X = All[L[i]];
		const float Px = SheetX + 56.f + (i % GridCols) * Step_, Py = SheetY + 30.f + (i / GridCols) * 176.f;
		const bool bHeld = A9Career::Holds(X.Id);
		if (i == R) { P.Rect(Px - 4.f, Py - 4.f, 152.f, 168.f, KrPick); }
		if (bHeld) { P.Cell(Patches, X.Cell, 8, 8, Px, Py, 144.f, 144.f); }
		else { P.Cell(Patches, X.Cell, 8, 8, Px, Py, 144.f, 144.f, FLinearColor(0.16f, 0.14f, 0.11f, 0.16f)); }
		int32 Place = -1;
		for (int32 k = 0; k < 4; ++k) { if (A9Career::WornAt(k) == X.Id) { Place = k; } }
		if (Place >= 0) { P.Text(Px + 72.f, Py + 144.f, TEXT("on the suit"), 13.f, KrRed, 0.5f); }
		P.Hit(Px, Py, 144.f, 160.f, EHit::Row, i);
	}
	const FA9CareerItem& X = All[L[R]];
	const float Y = SheetY + 575.f;
	P.Rect(SheetX + 60.f, Y, SheetW - 120.f, 1.5f, KrLine);
	const bool bHeld = A9Career::Holds(X.Id);
	if (bHeld) { P.Cell(Patches, X.Cell, 8, 8, SheetX + 80.f, Y + 14.f, 236.f, 236.f); } else { P.Cell(Patches, X.Cell, 8, 8, SheetX + 80.f, Y + 14.f, 236.f, 236.f, FLinearColor(0.16f, 0.14f, 0.11f, 0.22f)); }
	P.Text(SheetX + 360.f, Y + 24.f, FString(X.Name).ToUpper(), 32.f, KrInk, 0.f, 1, 60);
	float Ty = P.Wrap(SheetX + 360.f, Y + 72.f, 760.f, FString(X.Text) + (FString(X.Text).EndsWith(TEXT(".")) ? TEXT("") : TEXT(".")), 19.f, KrInk);
	if (bHeld)
	{
		const FA9CareerStamp* S = A9Career::Stamp(X.Id);
		const int32 Grade = FString(X.Id).StartsWith(TEXT("P_")) ? A9FlightLog::GetBest(FString(X.Id).Mid(2)) : 0;
		P.Text(SheetX + 360.f, Ty + 14.f, FString::Printf(TEXT("Awarded %s%s"), *DateOf(S->When), Grade > 0 ? *FString::Printf(TEXT(". Best result: %s"), UA9MissionProgram::GradeName(Grade)) : TEXT("")), 18.f, KrSoft);
		P.Text(SheetX + 360.f, Ty + 50.f, *A9Gamepad::Names(bPad ? TEXT("A: sew it on the suit, or take it off") : TEXT("Enter: sew it on the suit, or take it off")), 18.f, KrRed);
	}
	else { P.Text(SheetX + 360.f, Ty + 14.f, TEXT("NOT EARNED YET"), 15.f, KrRed, 0.f, 1, 60); PaintNeeds(P, L[R], SheetX + 360.f, Ty + 44.f, 760.f); }
	P.Text(SheetX + SheetW - 80.f, Y + 28.f, FString::Printf(TEXT("%d of %d"), A9Career::CountHeld(EA9CareerKind::Patch), L.Num()), 24.f, KrInk, 1.f);
	P.Wrap(SheetX + SheetW - 420.f, Y + 72.f, 340.f, TEXT("A patch is given for a completed mission, never for a launch. It stays in this file for good."), 16.f, KrSoft, 1.f);
}

void UA9CareerWidget::PaintMedals(FPen& P) const
{
	const TArray<int32> L = List();
	const TArray<FA9CareerItem>& All = A9Career::Items();
	const int32 R = FMath::Clamp(Sel[static_cast<int32>(Tab)], 0, L.Num() - 1);
	// Kadife kaplı kutu
	P.Rect(SheetX + 60.f, SheetY + 36.f, SheetW - 120.f, 400.f, KrC(0x3A, 0x2A, 0x1C));
	P.Rect(SheetX + 74.f, SheetY + 50.f, SheetW - 148.f, 372.f, KrC(0x22, 0x2B, 0x3E), 1);
	P.Layer += 2;
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const FA9CareerItem& X = All[L[i]];
		const float W = (SheetW - 148.f) / L.Num(), Px = SheetX + 74.f + W * i;
		const bool bHeld = A9Career::Holds(X.Id), bWait = A9Career::WaitsForSignature(X.Id);
		if (i == R) { P.Rect(Px + 6.f, SheetY + 56.f, W - 12.f, 360.f, KrC(0x3A, 0x48, 0x66)); }
		P.Cell(Pins, X.Cell, 8, 4, Px + W * 0.5f - 145.f, SheetY + 56.f, 290.f, 290.f, bHeld || bWait ? FLinearColor::White : FLinearColor(0.02f, 0.025f, 0.035f, 0.75f));
		P.Wrap(Px + 16.f, SheetY + 356.f, W - 32.f, X.Name, 17.f, bHeld ? KrC(0xE8, 0xDF, 0xC9) : KrC(0x8E, 0x93, 0xA0), 0.5f, 1.3f);
		P.Hit(Px, SheetY + 50.f, W, 372.f, EHit::Row, i);
	}
	P.Layer -= 2;
	const FA9CareerItem& X = All[L[R]];
	const float Y = SheetY + 470.f;
	P.Text(SheetX + 90.f, Y, FString(X.Name).ToUpper(), 34.f, KrInk, 0.f, 1, 70);
	P.Text(SheetX + 90.f, Y + 50.f, FString(TEXT("Awarded ")) + X.Text + TEXT("."), 20.f, KrInk);
	PaintNeeds(P, L[R], SheetX + 90.f, Y + 100.f, 860.f);
	if (const FA9CareerStamp* S = A9Career::Stamp(X.Id))
	{
		if (S->bSigned) { P.Stamp(SheetX + 1330.f, Y + 100.f, TEXT("AWARDED"), DateOf(S->When), FMath::Clamp(Stamped * 7.f, 0.f, 1.f)); }
		else { P.Text(SheetX + 1330.f, Y + 90.f, *A9Gamepad::Names(bPad ? TEXT("Press A to accept") : TEXT("Press Enter to accept")), 26.f, KrRed, 0.5f, 1, 40); P.Hit(SheetX + 1130.f, Y + 70.f, 400.f, 70.f, EHit::Act, 0); }
	}
	P.Text(SheetX + 90.f, SheetY + SheetH - 60.f, TEXT("Medals of the Aether9 story. Accepted medals appear as ribbon bars on the suit."), 16.f, KrSoft);
}

void UA9CareerWidget::PaintSuitPage(FPen& P) const
{
	const FA9CareerFile* F = A9Career::File();
	if (!F) { return; }
	PaintSuit(P, SheetX + 60.f, SheetY + 20.f, 818.f, true);
	const float X = SheetX + 960.f, W = 640.f;
	float Y = SheetY + 60.f;
	P.Text(X, Y, TEXT("FLIGHT SUIT"), 34.f, KrInk, 0.f, 1, 100);
	Y = P.Wrap(X, Y + 54.f, W, TEXT("Everything on this suit was earned. Left and right change what is sewn on."), 18.f, KrSoft) + 22.f;
	const int32 R = Sel[static_cast<int32>(Tab)];
	for (int32 s = 0; s <= A9Career::Slots; ++s)
	{
		FString V = s == A9Career::Slots ? FString(A9Career::SuitName(F->SuitColor)) : TEXT("Empty");
		if (s < A9Career::Slots)
		{
			const FString Id = A9Career::WornAt(s);
			if (Id.StartsWith(TEXT("Custom"))) { V = FString::Printf(TEXT("Own design %d"), FCString::Atoi(*Id.Mid(6)) + 1); }
			else if (const int32 I = A9Career::Find(Id); I >= 0) { V = A9Career::Items()[I].Name; }
		}
		if (s == R) { P.Rect(X - 14.f, Y - 8.f, W + 28.f, 70.f, KrPick); }
		P.Text(X, Y, s == A9Career::Slots ? TEXT("CLOTH") : *FString(A9Career::SlotName(s)).ToUpper(), 14.f, KrSoft, 0.f, 1, 60);
		P.Text(X, Y + 22.f, V, 23.f, V == TEXT("Empty") ? KrSoft : KrInk, 0.f, 0, 0, W - 110.f);
		P.Text(X + W - 60.f, Y + 14.f, TEXT("<"), 30.f, s == R ? KrInk : KrLine);
		P.Text(X + W - 20.f, Y + 14.f, TEXT(">"), 30.f, s == R ? KrInk : KrLine);
		P.Hit(X - 14.f, Y - 8.f, W - 70.f, 70.f, EHit::Row, s);
		P.Hit(X + W - 74.f, Y - 8.f, 40.f, 70.f, EHit::Prev, s);
		P.Hit(X + W - 32.f, Y - 8.f, 46.f, 70.f, EHit::Next, s);
		Y += 82.f;
	}
	P.Wrap(X, Y + 8.f, W, TEXT("The name tag comes from the service record. Medals appear as ribbon bars by themselves."), 16.f, KrSoft);
}

void UA9CareerWidget::PaintWorkshop(FPen& P) const
{
	const FA9CareerFile* F = A9Career::File();
	if (!F) { return; }
	const FA9CustomPatch C = F->Custom.IsValidIndex(Design) ? F->Custom[Design] : FA9CustomPatch();
	// Çizim masası: kareli kâğıt üstünde arma
	P.Rect(SheetX + 80.f, SheetY + 60.f, 740.f, 730.f, KrC(0xDC, 0xE2, 0xDA));
	for (int32 i = 0; i <= 20; ++i) { P.Rect(SheetX + 80.f + i * 37.f, SheetY + 60.f, 1.f, 730.f, KrC(0xA9, 0xBD, 0xB8, 0.6f)); P.Rect(SheetX + 80.f, SheetY + 60.f + i * 36.5f, 740.f, 1.f, KrC(0xA9, 0xBD, 0xB8, 0.6f)); }
	P.Layer += 1;
	PaintCustom(P, C, SheetX + 150.f, SheetY + 125.f, 600.f, 1.f);
	P.Layer -= 1;
	const float X = SheetX + 920.f, W = 680.f;
	float Y = SheetY + 60.f;
	P.Text(X, Y, TEXT("PATCH WORKSHOP"), 34.f, KrInk, 0.f, 1, 100);
	Y = P.Wrap(X, Y + 54.f, W, TEXT("Three patches of your own. They can be worn on the suit, but they are not awards."), 18.f, KrSoft) + 20.f;
	const FString V[] = { FString::Printf(TEXT("%d of %d"), Design + 1, A9Career::CustomMax), ShapeNames[FMath::Min<int32>(C.Shape, 5)], A9Career::PatchColorName(C.Cloth), A9Career::PatchColorName(C.Border), SymbolNames[FMath::Min<int32>(C.Symbol, 11)], A9Career::PatchColorName(C.Ink),
		(C.Motto.IsEmpty() && !bTyping ? FString(TEXT("Enter to write")) : C.Motto) + (bTyping && FMath::Fmod(Time, 1.f) < 0.55f ? TEXT("_") : TEXT("")) };
	const int32 R = Sel[static_cast<int32>(Tab)];
	for (int32 i = 0; i < UE_ARRAY_COUNT(WorkRows); ++i)
	{
		if (i == R) { P.Rect(X - 14.f, Y - 8.f, W + 28.f, 66.f, KrPick); }
		P.Text(X, Y + 10.f, WorkRows[i], 20.f, KrSoft);
		P.Text(X + 190.f, Y + 7.f, V[i], 24.f, KrInk, 0.f, 0, 0, 380.f);
		if (i == 2 || i == 3 || i == 5) { P.Rect(X + W - 130.f, Y + 6.f, 36.f, 36.f, A9Career::PatchColor(i == 2 ? C.Cloth : (i == 3 ? C.Border : C.Ink)), 1); P.Frame(X + W - 130.f, Y + 6.f, 36.f, 36.f, KrInk, 1.5f, 2); }
		P.Hit(X - 14.f, Y - 8.f, W - 70.f, 66.f, EHit::Row, i);
		if (i < 6)
		{
			P.Text(X + W - 60.f, Y + 6.f, TEXT("<"), 30.f, i == R ? KrInk : KrLine);
			P.Text(X + W - 20.f, Y + 6.f, TEXT(">"), 30.f, i == R ? KrInk : KrLine);
			P.Hit(X + W - 74.f, Y - 8.f, 40.f, 66.f, EHit::Prev, i);
			P.Hit(X + W - 32.f, Y - 8.f, 46.f, 66.f, EHit::Next, i);
		}
		Y += 74.f;
	}
}

void UA9CareerWidget::PaintForm(FPen& P) const
{
	const FA9CareerFile* F = A9Career::File();
	if (!F) { return; }
	const float X = SheetX + 230.f, W = SheetW - 460.f, Mid = SheetX + SheetW * 0.5f;
	float Y = SheetY + 44.f;
	P.Text(Mid, Y, TEXT("AETHER9 PROGRAM, FLIGHT CREW OFFICE"), 17.f, KrSoft, 0.5f, 1, 120);
	P.Text(Mid, Y + 28.f, TEXT("APPLICATION FOR ASTRONAUT SERVICE"), 38.f, KrInk, 0.5f, 1, 80);
	P.Rect(X, Y + 88.f, W, 2.f, KrInk);
	Y += 116.f;
	if (bAccepted)
	{
		P.Text(Mid, Y + 30.f, F->Name, 46.f, KrInk, 0.5f);
		P.Text(Mid, Y + 96.f, A9Career::PastName(F->Past), 22.f, KrSoft, 0.5f);
		P.Stamp(Mid, Y + 220.f, TEXT("ACCEPTED"), TEXT("astronaut in training"), FMath::Clamp(Stamped * 7.f, 0.f, 1.f));
		P.Text(Mid, Y + 330.f, TEXT("Your training already counts as one written paper:"), 20.f, KrInk, 0.5f);
		P.Text(Mid, Y + 362.f, A9Career::Papers()[A9Career::PastPaper(F->Past)].Name, 22.f, KrInk, 0.5f, 1, 40);
		P.Text(Mid, Y + 430.f, TEXT("Your first day starts in a dark cockpit. We will wake it up together."), 20.f, KrInk, 0.5f);
		P.Text(Mid, Y + 500.f, *A9Gamepad::Names(bPad ? TEXT("A: go to the cockpit") : TEXT("Enter: go to the cockpit")), 20.f, KrRed, 0.5f);
		P.Hit(X, Y, W, 560.f, EHit::Row, 3);
		return;
	}
	auto Line = [&](int32 I, const TCHAR* L, const FString& V, bool bTurn, bool bEmpty)
	{
		if (FormRow == I) { P.Rect(X - 14.f, Y - 10.f, W + 28.f, 84.f, KrPick); }
		P.Hit(X - 14.f, Y - 10.f, W + 28.f, 84.f, EHit::Row, I);
		P.Text(X, Y, L, 15.f, KrSoft, 0.f, 1, 60);
		P.Text(X, Y + 24.f, V, 28.f, bEmpty ? KrRed : KrInk, 0.f, 0, 0, W - 150.f);
		P.Rect(X, Y + 66.f, W, 1.5f, KrLine);
		if (bTurn) { P.Text(X + W - 80.f, Y + 22.f, TEXT("<"), 30.f, KrInk, 0.5f, 1); P.Hit(X + W - 108.f, Y + 6.f, 54.f, 60.f, EHit::Prev, I); P.Text(X + W - 24.f, Y + 22.f, TEXT(">"), 30.f, KrInk, 0.5f, 1); P.Hit(X + W - 52.f, Y + 6.f, 54.f, 60.f, EHit::Next, I); }
		Y += 98.f;
	};
	const bool bCaret = bTyping && FMath::Fmod(Time, 1.f) < 0.55f, bNone = F->Name.IsEmpty() && !bTyping;
	Line(0, TEXT("NAME"), bNone ? FString(*A9Gamepad::Names(bPad ? TEXT("Press A for a name") : TEXT("Press Enter to write"))) : F->Name + (bCaret ? TEXT("_") : TEXT("")), true, bNone);
	Line(1, TEXT("COUNTRY"), FormCountries[FormCountry], true, false);
	Line(2, TEXT("WHAT YOU DID BEFORE"), A9Career::PastName(FormPast), true, false);
	static const TCHAR* Abouts[] = { TEXT("You have flown aircraft that nobody had flown before. Houston speaks to you as a pilot."), TEXT("You know why machines fail. Houston gives you the numbers first."), TEXT("You came to find something out. Houston knows you will ask why.") };
	Y = P.Wrap(X, Y - 4.f, W, A9Language::T(Abouts[FormPast - 1]), 19.f, KrInk);
	Y = P.Wrap(X, Y + 2.f, W, A9Language::T(TEXT("The Moon is the same for everyone. Your past changes one paper in your file and how people talk to you.")), 17.f, KrSoft) + 22.f;
	auto Button = [&](int32 I, const TCHAR* T, const TCHAR* T2)
	{
		P.Rect(X - 14.f, Y, W + 28.f, 66.f, FormRow == I ? KrPick : KrC(0xDC, 0xD1, 0xB6));
		P.Text(Mid, Y + 10.f, T, 21.f, KrInk, 0.5f, 1, 40);
		P.Text(Mid, Y + 38.f, T2, 15.f, KrSoft, 0.5f);
		P.Hit(X - 14.f, Y, W + 28.f, 66.f, EHit::Act, I);
		Y += 78.f;
	};
	Button(3, TEXT("Sign the application"), F->Name.IsEmpty() ? TEXT("Your name is missing") : TEXT("Then your first day, about nine minutes"));
	Button(4, TEXT("Quick start"), TEXT("Skip the form and choose a mission. You can write your name later"));
}

void UA9CareerWidget::PaintExam(FPen& P) const
{
	const FA9Paper& T = A9Career::Papers()[Exam];
	const float X = SheetX + 240.f, W = SheetW - 480.f;
	float Y = SheetY + 56.f;
	P.Text(SheetX + SheetW * 0.5f, Y, TEXT("WRITTEN EXAMINATION"), 18.f, KrSoft, 0.5f, 1, 140);
	P.Text(SheetX + SheetW * 0.5f, Y + 30.f, FString(T.Name).ToUpper(), 40.f, KrInk, 0.5f, 1, 90);
	P.Text(SheetX + SheetW * 0.5f, Y + 86.f, FString::Printf(TEXT("For: %s. Five of six right answers are needed."), T.For), 18.f, KrSoft, 0.5f);
	P.Rect(X, Y + 124.f, W, 2.f, KrInk);
	Y += 160.f;
	if (Question >= T.Q.Num())
	{
		const bool bPass = Right >= A9Career::PaperPass;
		P.Text(SheetX + SheetW * 0.5f, Y + 40.f, FString::Printf(TEXT("%d of %d"), Right, T.Q.Num()), 64.f, KrInk, 0.5f);
		P.Stamp(SheetX + SheetW * 0.5f, Y + 210.f, bPass ? TEXT("PASSED") : TEXT("NOT PASSED"), bPass ? TEXT("entered in the personnel file") : TEXT("it may be repeated at any time"), bPass ? FMath::Clamp(Stamped * 7.f, 0.f, 1.f) : 1.f);
		P.Text(SheetX + SheetW * 0.5f, Y + 320.f, *A9Gamepad::Names(bPad ? TEXT("A: back to the file") : TEXT("Enter: back to the file")), 20.f, KrSoft, 0.5f);
		return;
	}
	const FA9PaperQuestion& Q = T.Q[Question];
	P.Text(X, Y, FString::Printf(TEXT("Question %d of %d"), Question + 1, T.Q.Num()), 18.f, KrRed);
	P.Text(X + W, Y, FString::Printf(TEXT("%d right"), Right), 18.f, KrSoft, 1.f);
	Y = P.Wrap(X, Y + 40.f, W, Q.Ask, 27.f, KrInk) + 26.f;
	for (int32 i = 0; i < 3; ++i)
	{
		const int32 A = AnswerOf(i);
		const TCHAR* S = A == 0 ? Q.Right : (A == 1 ? Q.Wrong1 : Q.Wrong2);
		if (i == Choice) { P.Rect(X - 12.f, Y - 10.f, W + 24.f, 56.f, KrPick); }
		P.Frame(X, Y + 2.f, 30.f, 30.f, KrInk, 2.f, 1);
		if (Answered == i) { P.Text(X + 15.f, Y - 4.f, TEXT("X"), 34.f, KrC(0x22, 0x36, 0x66), 0.5f, 1, 0, 0.f, 3); }
		P.Text(X + 52.f, Y + 2.f, S, 23.f, Answered >= 0 && A == 0 ? KrC(0x2E, 0x5A, 0x36) : KrInk, 0.f, 0, 0, W - 60.f);
		P.Hit(X - 12.f, Y - 10.f, W + 24.f, 56.f, EHit::Answer, i);
		Y += 66.f;
	}
	if (Answered >= 0)
	{
		const bool bGood = AnswerOf(Answered) == 0;
		P.Text(X, Y + 18.f, bGood ? TEXT("Right.") : TEXT("Wrong."), 24.f, bGood ? KrC(0x2E, 0x5A, 0x36) : KrRed);
		P.Wrap(X + 120.f, Y + 20.f, W - 120.f, Q.Why, 21.f, KrInk);
		P.Text(X + W, SheetY + SheetH - 70.f, *A9Gamepad::Names(bPad ? TEXT("A: next") : TEXT("Enter: next")), 20.f, KrSoft, 1.f);
	}
}
