// A9CodexWidget.cpp

#include "UI/A9CodexWidget.h"

#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Gamepad/A9Gamepad.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Language/A9Language.h"
#include "Rendering/DrawElements.h"
#include "UObject/UObjectIterator.h"

namespace
{
	// Historical Missions arşiviyle aynı renkler.
	FLinearColor CxC(uint8 R, uint8 G, uint8 B, float A = 1.f) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; }
	const FLinearColor CxAmber = CxC(0xE0, 0x9A, 0x45);
	const FLinearColor CxAmberDim = CxC(0x8E, 0x66, 0x35);
	const FLinearColor CxText = CxC(0xE6, 0xE1, 0xD2);
	const FLinearColor CxSoft = CxC(0xC2, 0xBD, 0xAE);
	const FLinearColor CxMuted = CxC(0x9A, 0x96, 0x88);
	const FLinearColor CxLine = CxC(0x4A, 0x40, 0x31);
	const FLinearColor CxPanel = CxC(0x15, 0x12, 0x0E, 0.92f);
	const FLinearColor CxOn = CxC(0x3A, 0x2A, 0x16);
	constexpr int32 CxVisible = 14;
	constexpr float CxPitch = 54.f, CxListX = 482.f, CxListY = 206.f, CxListW = 720.f;
	constexpr float CxPageY = 300.f, CxPageH = 640.f, CxPageX = 1050.f, CxPageW = 770.f, CxLabel = 118.f;
}

/** Referans karede (1920x1080) çizen yardımcı. */
struct UA9CodexWidget::FPen
{
	const FGeometry& G;
	FSlateWindowElementList& Out;
	int32 Layer;
	float S;
	FVector2D O;
	const TSharedPtr<FStandaloneCompositeFont>& Face;

	FPaintGeometry Geo(float X, float Y, float W, float H) const { return G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(S, FVector2f(static_cast<float>(O.X) + X * S, static_cast<float>(O.Y) + Y * S))); }
	static const FSlateBrush* White() { static FSlateBrush B; B.DrawAs = ESlateBrushDrawType::Image; return &B; }
	void Rect(float X, float Y, float W, float H, const FLinearColor& C) const { FSlateDrawElement::MakeBox(Out, Layer, Geo(X, Y, W, H), White(), ESlateDrawEffect::None, C); }
	void Frame(float X, float Y, float W, float H, const FLinearColor& C, float T = 1.f) const { Rect(X, Y, W, T, C); Rect(X, Y + H - T, W, T, C); Rect(X, Y, T, H, C); Rect(X + W - T, Y, T, H, C); }
	void Corners(float X, float Y, float W, float H, const FLinearColor& C, float L = 22.f) const
	{
		for (int32 i = 0; i < 4; ++i)
		{
			const bool R = (i & 1) != 0, B = (i & 2) != 0;
			Rect(R ? X + W - L : X, B ? Y + H - 2.f : Y, L, 2.f, C);
			Rect(R ? X + W - 2.f : X, B ? Y + H - L : Y, 2.f, L, C);
		}
	}
	void Lines(const TArray<FVector2f>& Pts, const FLinearColor& C, float T = 1.6f) const { if (Pts.Num() > 1) { FSlateDrawElement::MakeLines(Out, Layer + 1, Geo(0.f, 0.f, 1920.f, 1080.f), Pts, ESlateDrawEffect::None, C, true, T); } }
	FSlateFontInfo Font(float Px, bool bMedium, int32 Spacing) const
	{
		FSlateFontInfo F = Face.IsValid() ? FSlateFontInfo(Face, Px * 0.75f, bMedium ? FName(TEXT("Medium")) : FName(TEXT("Regular")))
			: FSlateFontInfo(LoadObject<UObject>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto"), nullptr, LOAD_NoWarn | LOAD_Quiet), Px * 0.75f, FName(TEXT("Regular")));
		F.LetterSpacing = Spacing;
		return F;
	}
	/** Ekrandaki gerçek boyda ölçer: küçük pencerede harfler yuvarlanır, birim ölçekte ölçmek satırı taşırır. */
	float Width(const FString& T, const FSlateFontInfo& F) const
	{
		const float K = FMath::Max(S * G.GetAccumulatedLayoutTransform().GetScale(), 0.1f);
		return static_cast<float>(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F, K).X) / K;
	}
	/** Sığacak en büyük punto (en az 10). */
	float Fit(const FString& T, float Px, float MaxW) const { const float W = Width(A9Language::T(T), Font(Px, false, 0)); return W > MaxW ? FMath::Max(Px * MaxW / W, 10.f) : Px; }
	/** Çevrilmiş yazıyı basar. Align: 0 sol, 0.5 orta, 1 sağ. */
	float Raw(float X, float Y, FString Str, float Px, const FLinearColor& C, bool bMedium = false, int32 Spacing = 0, float Align = 0.f, float MaxW = 0.f) const
	{
		const FSlateFontInfo F = Font(Px, bMedium, Spacing);
		float W = Width(Str, F);
		if (MaxW > 0.f && W > MaxW)
		{
			while (Str.Len() > 1 && Width(Str + TEXT("\u2026"), F) > MaxW) { Str.LeftChopInline(1); }
			Str = Str.TrimEnd() + TEXT("\u2026");
			W = Width(Str, F);
		}
		FSlateDrawElement::MakeText(Out, Layer + 1, Geo(X - W * Align, Y, W + 4.f, Px * 1.4f), Str, F, ESlateDrawEffect::None, C);
		return W;
	}
	float Text(float X, float Y, const FString& T, float Px, const FLinearColor& C, bool bMedium = false, int32 Spacing = 0, float Align = 0.f, float MaxW = 0.f) const { return Raw(X, Y, A9Language::T(T), Px, C, bMedium, Spacing, Align, MaxW); }
	float Upper(float X, float Y, const FString& T, float Px, const FLinearColor& C, int32 Spacing = 20, float Align = 0.f, float MaxW = 0.f) const { return Raw(X, Y, A9Language::Upper(A9Language::T(T), A9Language::Interface()), Px, C, true, Spacing, Align, MaxW); }
	/** Bütün cümleyi çevirir, sonra satırlara böler; sonraki Y'yi döndürür. MaxLines 0: sınırsız. */
	float Wrap(float X, float Y, float W, const FString& T, float Px, const FLinearColor& C, int32 MaxLines = 0) const
	{
		const FSlateFontInfo F = Font(Px, false, 0);
		TArray<FString> Words;
		A9Language::T(T).ParseIntoArray(Words, TEXT(" "));
		FString Line;
		int32 Count = 0;
		for (int32 i = 0; i <= Words.Num(); ++i)
		{
			const FString Try = i < Words.Num() ? (Line.IsEmpty() ? Words[i] : Line + TEXT(" ") + Words[i]) : FString();
			if (i == Words.Num() || Width(Try, F) > W)
			{
				if (!Line.IsEmpty())
				{
					++Count;
					const bool bCut = MaxLines > 0 && Count == MaxLines && i < Words.Num();
					Raw(X, Y, bCut ? Line + TEXT(" \u2026") : Line, Px, C);
					Y += Px * 1.42f;
					if (bCut) { return Y; }
				}
				Line = i < Words.Num() ? Words[i] : FString();
			}
			else { Line = Try; }
		}
		return Y;
	}
};

void UA9CodexWidget::Setup(const TSharedPtr<FStandaloneCompositeFont>& InFont, TFunction<void(int32)> InSound)
{
	Face = InFont;
	SoundFn = MoveTemp(InSound);
	SetVisibility(ESlateVisibility::Collapsed);
}

void UA9CodexWidget::Open()
{
	Facts = A9Codex::Gather(GetWorld());
	Page = INDEX_NONE;
	History.Reset();
	Reveal = 0.f;
	Fill();
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UA9CodexWidget::Close() { SetVisibility(ESlateVisibility::Collapsed); Hits.Reset(); }

void UA9CodexWidget::Fill()
{
	Rows.Reset();
	const TArray<FA9CodexEntry>& L = A9Codex::All();
	for (int32 i = 0; i < L.Num(); ++i) { if (L[i].Chapter == Chapter) { Rows.Add(i); } }
	Sel = FMath::Clamp(Sel, 0, FMath::Max(Rows.Num() - 1, 0));
	Top = 0;
	Move(0);
}

const FA9CodexEntry* UA9CodexWidget::Current() const { return Rows.IsValidIndex(Sel) ? &A9Codex::All()[Rows[Sel]] : nullptr; }
const FA9CodexEntry* UA9CodexWidget::PageEntry() const { return A9Codex::All().IsValidIndex(Page) ? &A9Codex::All()[Page] : nullptr; }

void UA9CodexWidget::Move(int32 Delta)
{
	const int32 Old = Sel;
	Sel = FMath::Clamp(Sel + Delta, 0, FMath::Max(Rows.Num() - 1, 0));
	Top = FMath::Clamp(Top, FMath::Max(Sel - CxVisible + 1, 0), Sel);
	if (Sel != Old) { Sound(0); }
}

void UA9CodexWidget::SetChapter(int32 C)
{
	Chapter = (C + A9Codex::Chapters) % A9Codex::Chapters;
	Sel = 0;
	Fill();
	Sound(0);
}

void UA9CodexWidget::Show(int32 Entry, bool bRemember)
{
	const TArray<FA9CodexEntry>& L = A9Codex::All();
	if (!L.IsValidIndex(Entry)) { return; }
	if (A9Codex::State(L[Entry], Facts) == EA9CodexState::Undiscovered) { Sound(2); return; }
	if (bRemember && Page != INDEX_NONE) { History.Add(Page); }
	Page = Entry;
	Chapter = L[Entry].Chapter;
	Fill();
	Sel = FMath::Max(Rows.IndexOfByKey(Entry), 0);
	Move(0);
	LinkSel = 0;
	Offset = 0.f;
	Reveal = 0.f;
	LiveIn = 0.f;
	LiveRows.Reset();
	if (!L[Entry].Live.IsEmpty()) { A9Codex::Live(L[Entry].Live, GetWorld(), LiveRows); }
	A9Codex::MarkRead(L[Entry], Facts);
	Sound(1);
}

void UA9CodexWidget::PressLink()
{
	const FA9CodexEntry* E = PageEntry();
	if (E && E->Links.IsValidIndex(LinkSel)) { Show(A9Codex::Find(E->Links[LinkSel]), true); }
}

bool UA9CodexWidget::Back()
{
	Sound(2);
	if (Page == INDEX_NONE) { return false; }
	if (History.Num()) { const int32 To = History.Pop(); Page = INDEX_NONE; Show(To, false); return true; }
	Page = INDEX_NONE;
	Reveal = 0.f;
	return true;
}

void UA9CodexWidget::Scroll(float Lines) { Offset = FMath::Clamp(Offset + Lines * 27.f, 0.f, FMath::Max(TextHeight - CxPageH, 0.f)); }

bool UA9CodexWidget::HandleKey(const FKey& K, bool bRepeat)
{
	bPad = K.IsGamepadKey();
	const int32 V = (K == EKeys::Up || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up) ? -1 : ((K == EKeys::Down || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down) ? 1 : 0);
	const int32 H = (K == EKeys::Left || K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left) ? -1 : ((K == EKeys::Right || K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right) ? 1 : 0);
	const int32 Big = (K == EKeys::PageUp || K == EKeys::Gamepad_LeftTrigger) ? -1 : ((K == EKeys::PageDown || K == EKeys::Gamepad_RightTrigger) ? 1 : 0);
	const bool bOk = K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom;
	if (K == EKeys::Escape || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Right) { return bRepeat || Back(); }
	if (const FA9CodexEntry* E = PageEntry())
	{
		if (V != 0) { Scroll(V * 2.f); }
		else if (Big != 0) { Scroll(Big * 20.f); }
		else if (H != 0 && E->Links.Num()) { LinkSel = (LinkSel + H + E->Links.Num()) % E->Links.Num(); Sound(0); }
		else if (K == EKeys::Tab && !bRepeat && E->Links.Num()) { LinkSel = (LinkSel + 1) % E->Links.Num(); Sound(0); }
		else if ((K == EKeys::Gamepad_LeftShoulder || K == EKeys::Gamepad_RightShoulder || K == EKeys::Q || K == EKeys::E) && !bRepeat)
		{
			// Aynı bölümde bilinen önceki / sonraki sayfa
			const int32 Dir = K == EKeys::Gamepad_LeftShoulder || K == EKeys::Q ? -1 : 1;
			for (int32 i = Sel + Dir; Rows.IsValidIndex(i); i += Dir) { if (A9Codex::State(A9Codex::All()[Rows[i]], Facts) != EA9CodexState::Undiscovered) { History.Reset(); Show(Rows[i], false); break; } }
		}
		else if (bOk && !bRepeat) { PressLink(); }
		return true;
	}
	if (V != 0) { Move(V); }
	else if (Big != 0) { Move(Big * CxVisible); }
	else if (H != 0 || K == EKeys::Gamepad_LeftShoulder || K == EKeys::Gamepad_RightShoulder || K == EKeys::Tab) { SetChapter(Chapter + (H != 0 ? H : (K == EKeys::Gamepad_LeftShoulder ? -1 : 1))); }
	else if (bOk && !bRepeat && Rows.IsValidIndex(Sel)) { History.Reset(); Show(Rows[Sel], false); }
	return true;
}

void UA9CodexWidget::HandleWheel(float Delta) { if (Page != INDEX_NONE) { Scroll(Delta > 0.f ? -3.f : 3.f); } else { Move(Delta > 0.f ? -1 : 1); } }

const UA9CodexWidget::FHit* UA9CodexWidget::HitAt(const FVector2D& ScreenPos) const
{
	const FVector2D P = (GetCachedGeometry().AbsoluteToLocal(ScreenPos) - RefOffset) / FMath::Max(RefScale, 0.01f);
	for (int32 i = Hits.Num() - 1; i >= 0; --i) { if (Hits[i].Box.IsInsideOrOn(P)) { return &Hits[i]; } }
	return nullptr;
}

void UA9CodexWidget::HandleHover(const FVector2D& ScreenPos)
{
	bPad = false;
	const FHit* H = HitAt(ScreenPos);
	if (!H) { return; }
	if (H->Kind == EHit::Row && H->Param != Sel) { Move(H->Param - Sel); }
	if (H->Kind == EHit::Link && H->Param != LinkSel) { LinkSel = H->Param; Sound(0); }
}

bool UA9CodexWidget::HandleClick(const FVector2D& ScreenPos)
{
	bPad = false;
	const FHit* Found = HitAt(ScreenPos);
	if (!Found) { return true; }
	const FHit H = *Found;
	switch (H.Kind)
	{
	case EHit::Chapter: SetChapter(H.Param); break;
	case EHit::Row: Move(H.Param - Sel); History.Reset(); if (Rows.IsValidIndex(Sel)) { Show(Rows[Sel], false); } break;
	case EHit::Open: History.Reset(); if (Rows.IsValidIndex(Sel)) { Show(Rows[Sel], false); } break;
	case EHit::Link: LinkSel = H.Param; PressLink(); break;
	case EHit::Back: return Back();
	}
	return true;
}

bool UA9CodexWidget::OpenEntry(const FString& Id)
{
	const int32 At = A9Codex::Find(Id);
	Facts = A9Codex::Gather(GetWorld());
	if (At == INDEX_NONE) { return false; }
	History.Reset();
	Page = INDEX_NONE;
	Show(At, false);
	return Page == At;
}

FString UA9CodexWidget::GetDebugState() const
{
	int32 N[4] = {};
	for (const FA9CodexEntry& E : A9Codex::All()) { ++N[static_cast<int32>(A9Codex::State(E, Facts))]; }
	const FA9CodexEntry* E = PageEntry();
	return FString::Printf(TEXT("kodeks bolum=%d secili=%s sayfa=%s yukseklik=%.0f kayma=%.0f canli=%d | kapali %d acik %d kazanilan %d guncellenen %d yeni %d"),
		Chapter, Current() ? *Current()->Id : TEXT("-"), E ? *E->Id : TEXT("liste"), TextHeight, Offset, LiveRows.Num(), N[0], N[1], N[2], N[3], A9Codex::NewCount(Facts));
}

void UA9CodexWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const float Dt = FMath::Min(InDeltaTime, 0.1f);
	Time += Dt;
	Reveal = FMath::Min(Reveal + Dt * 3.2f, 1.f);
	LiveIn += Dt;
	const FA9CodexEntry* E = PageEntry();
	if (E && LiveIn > 1.f && !E->Live.IsEmpty() && E->Live != TEXT("window"))   // Mars penceresi pahalı: yalnız açılırken
	{
		LiveIn = 0.f;
		LiveRows.Reset();
		A9Codex::Live(E->Live, GetWorld(), LiveRows);
	}
}

void UA9CodexWidget::PaintDiagram(FPen& P, const FA9CodexEntry& E, float X, float Y, float K, float Alpha) const
{
	auto At = [X, Y, K](float Ax, float Ay) { return FVector2f(X + Ax * K, Y + Ay * K); };
	auto Arc = [&At](float Cx, float Cy, float Rx, float Ry, float A0, float A1)
	{
		TArray<FVector2f> L;
		const int32 N = FMath::Clamp(FMath::CeilToInt32(FMath::Max(Rx, Ry) * FMath::Abs(A1 - A0) / 700.f), 14, 72);
		for (int32 i = 0; i <= N; ++i) { const float A = FMath::DegreesToRadians(FMath::Lerp(A0, A1, static_cast<float>(i) / N)); L.Add(At(Cx + FMath::Cos(A) * Rx, Cy - FMath::Sin(A) * Ry)); }
		return L;
	};
	const FLinearColor Fade(1.f, 1.f, 1.f, Alpha);
	const bool bSmall = K < 0.9f;
	auto Label = [&](float Ax, float Ay, float Px, float Align, const FString& T, const FLinearColor& C, float MaxW = 0.f)
	{
		const FVector2f Q = At(Ax, Ay);
		// Çerçeveden taşmasın: hizaya göre kalan yer
		const float Room = MaxW > 0.f ? MaxW * K : (Align < 0.25f ? 888.f - Ax : (Align > 0.75f ? Ax - 12.f : 2.f * FMath::Min(Ax, 900.f - Ax) - 16.f)) * K;
		const float Size = P.Fit(T, FMath::Max(Px * K, 11.f), Room);
		P.Text(Q.X, Q.Y + (FMath::Max(Px * K, 11.f) - Size) * 0.6f, T, Size, C * Fade, false, 0, Align);
	};
	if (E.Diagram.StartsWith(TEXT("globe")))
	{
		// Dünya'nın yanında gerçek oranla
		const float R = FMath::Max(FCString::Atof(*E.Diagram.Mid(6)), 0.05f), Big = 170.f;
		const bool bHome = R > 0.99f;
		const float Cx = bHome ? 450.f : 300.f;
		P.Lines(Arc(Cx, 290.f, Big, Big, 0.f, 360.f), (bHome ? CxAmber : CxAmberDim) * Fade);
		for (int32 i = -2; i <= 2; ++i) { const float H = Big * FMath::Sin(i * 0.52f), W = Big * FMath::Cos(i * 0.52f); P.Lines(Arc(Cx, 290.f - H, W, W * 0.16f, 180.f, 360.f), CxLine * Fade, 1.f); }
		Label(Cx, 474.f, 17.f, 0.5f, TEXT("Earth"), bHome ? CxText : CxMuted);
		if (!bHome)
		{
			const float r = Big * R;
			P.Lines(Arc(650.f, 290.f, r, r, 0.f, 360.f), CxAmber * Fade, 2.f);
			for (int32 i = -2; i <= 2; ++i) { const float H = r * FMath::Sin(i * 0.52f), W = r * FMath::Cos(i * 0.52f); P.Lines(Arc(650.f, 290.f - H, W, W * 0.16f, 180.f, 360.f), CxAmberDim * Fade, 1.f); }
			Label(650.f, 290.f + r + 16.f, 17.f, 0.5f, E.Title, CxText);
		}
		if (!bSmall) { Label(40.f, 24.f, 16.f, 0.f, TEXT("Drawn to the same scale"), CxMuted); }
		return;
	}
	const TArray<FA9CodexMark>* Marks = A9Codex::Diagram(E.Diagram);
	if (!Marks) { return; }
	for (const FA9CodexMark& M : *Marks)
	{
		const float* Now = M.Live.IsEmpty() ? nullptr : Facts.Find(M.Live);
		const bool bDead = Now && *Now < 0.5f;
		const FLinearColor C = (bDead ? CxLine : (Now ? CxAmber : CxAmberDim)) * Fade, T = (bDead ? CxAmberDim : CxSoft) * Fade;
		const TArray<float>& N = M.N;
		switch (M.Op)
		{
		case TEXT('L'): { TArray<FVector2f> L; for (int32 i = 0; i + 1 < N.Num(); i += 2) { L.Add(At(N[i], N[i + 1])); } P.Lines(L, C); break; }
		case TEXT('D'):
			for (int32 i = 0; i + 3 < N.Num(); i += 2)
			{
				const FVector2f A(N[i], N[i + 1]), B(N[i + 2], N[i + 3]);
				const int32 Steps = FMath::Max(FMath::FloorToInt32((B - A).Size() / 14.f), 1);
				for (int32 s = 0; s < Steps; ++s) { const FVector2f U = A + (B - A) * (s + 0.f) / Steps, W = A + (B - A) * (s + 0.55f) / Steps; P.Lines({ At(U.X, U.Y), At(W.X, W.Y) }, CxLine * Fade * 1.5f, 1.2f); }
			}
			break;
		case TEXT('A'):
			if (N.Num() >= 4)
			{
				const FVector2f A(N[0], N[1]), B(N[2], N[3]), Dir = (B - A).GetSafeNormal(), Side(-Dir.Y, Dir.X);
				const FVector2f H1 = B - Dir * 13.f + Side * 6.f, H2 = B - Dir * 13.f - Side * 6.f;
				const FLinearColor Ac = (bDead ? CxLine : CxAmber) * Fade;
				P.Lines({ At(A.X, A.Y), At(B.X, B.Y) }, Ac);
				P.Lines({ At(H1.X, H1.Y), At(B.X, B.Y), At(H2.X, H2.Y) }, Ac);
			}
			break;
		case TEXT('B'):
			if (N.Num() >= 4)
			{
				const FVector2f Q = At(N[0], N[1]);
				P.Frame(Q.X, Q.Y, N[2] * K, N[3] * K, C, 1.5f);
				if (!M.Text.IsEmpty() && !bSmall) { Label(N[0] + N[2] * 0.5f, N[1] + N[3] * 0.5f - 11.f, 16.f, 0.5f, M.Text, T, N[2] - 14.f); }
			}
			break;
		case TEXT('F'): if (N.Num() >= 4) { const FVector2f Q = At(N[0], N[1]); P.Rect(Q.X, Q.Y, N[2] * K, N[3] * K, CxAmber * FLinearColor(1.f, 1.f, 1.f, (N.Num() > 4 ? N[4] : 0.3f) * Alpha)); } break;
		case TEXT('C'): if (N.Num() >= 3) { P.Lines(Arc(N[0], N[1], N[2], N[2], N.Num() > 3 ? N[3] : 0.f, N.Num() > 4 ? N[4] : 360.f), C); } break;
		case TEXT('E'): if (N.Num() >= 4) { P.Lines(Arc(N[0], N[1], N[2], N[3], 0.f, 360.f), C, 1.2f); } break;
		case TEXT('T'): if (N.Num() >= 4 && !bSmall) { Label(N[0], N[1], N[2], N[3], M.Text, T); } break;
		case TEXT('Z'):
		{
			// Bu kariyerin yolu: gerçek kayıtlardan
			static const TPair<const TCHAR*, const TCHAR*> Steps[] = { { TEXT("orbit"), TEXT("Orbit") }, { TEXT("landings"), TEXT("Moon landing") }, { TEXT("docks"), TEXT("Docking") }, { TEXT("splash"), TEXT("Return to the Earth") }, { TEXT("buildings"), TEXT("Moonbase") }, { TEXT("visits"), TEXT("Meridian Station") }, { TEXT("horizon"), TEXT("Far side") }, { TEXT("itv"), TEXT("ITV-01") } };
			for (int32 i = 0; i < UE_ARRAY_COUNT(Steps); ++i)
			{
				const bool bDone = Facts.FindRef(Steps[i].Key) > 0.f;
				const float Sy = 74.f + i * 56.f;
				P.Lines(Arc(250.f, Sy, 11.f, 11.f, 0.f, 360.f), (bDone ? CxAmber : CxLine) * Fade, 2.f);
				if (bDone) { const FVector2f Q = At(245.f, Sy - 5.f); P.Rect(Q.X, Q.Y, 10.f * K, 10.f * K, CxAmber * Fade); }
				if (i + 1 < UE_ARRAY_COUNT(Steps)) { P.Lines({ At(250.f, Sy + 12.f), At(250.f, Sy + 44.f) }, CxLine * Fade); }
				if (!bSmall) { Label(286.f, Sy - 12.f, 18.f, 0.f, Steps[i].Value, bDone ? CxText : CxMuted); }
			}
			if (!bSmall) { Label(40.f, 24.f, 16.f, 0.f, TEXT("This campaign so far"), CxMuted); }
			break;
		}
		default: break;
		}
	}
}

void UA9CodexWidget::PaintList(FPen& P) const
{
	const TArray<FA9CodexEntry>& All = A9Codex::All();
	// ---- Bölümler ----
	P.Text(100.f, 172.f, TEXT("CHAPTERS"), 16.f, CxAmberDim, true, 110);
	int32 Known = 0;
	for (int32 c = 0; c < A9Codex::Chapters; ++c)
	{
		const float Y = 206.f + c * 62.f;
		int32 Num = 0, Have = 0, New = 0;
		for (const FA9CodexEntry& E : All) { if (E.Chapter == c) { ++Num; Have += A9Codex::State(E, Facts) != EA9CodexState::Undiscovered ? 1 : 0; New += A9Codex::IsNew(E, Facts) ? 1 : 0; } }
		Known += Have;
		const bool bOn = c == Chapter;
		P.Rect(100.f, Y, 340.f, 52.f, bOn ? CxOn : CxPanel);
		P.Frame(100.f, Y, 340.f, 52.f, bOn ? CxAmber : CxLine);
		P.Text(116.f, Y + 14.f, A9Codex::ChapterName(c), 19.f, bOn ? CxText : CxSoft, true, 10, 0.f, 220.f);
		P.Text(424.f, Y + 16.f, FString::Printf(TEXT("%d of %d"), Have, Num), 16.f, New ? CxAmber : CxMuted, false, 0, 1.f);
		if (New) { P.Rect(100.f, Y, 4.f, 52.f, CxAmber); }
		Hits.Add({ FBox2D(FVector2D(100.f, Y), FVector2D(440.f, Y + 52.f)), EHit::Chapter, c });
	}
	P.Text(100.f, 662.f, TEXT("KNOWN PAGES"), 15.f, CxMuted, true, 80);
	P.Text(100.f, 684.f, FString::Printf(TEXT("%d of %d"), Known, All.Num()), 26.f, CxText, true);
	P.Rect(100.f, 724.f, 340.f, 4.f, CxLine);
	P.Rect(100.f, 724.f, 340.f * Known / FMath::Max(All.Num(), 1), 4.f, CxAmber);
	float Ly = 756.f;
	const TPair<EA9CodexKind, const TCHAR*> Kinds[] = { { EA9CodexKind::History, TEXT("documented events") }, { EA9CodexKind::Science, TEXT("established knowledge") }, { EA9CodexKind::Model, TEXT("estimates, and how this game works") }, { EA9CodexKind::Fiction, TEXT("invented for Aether9") } };
	for (const TPair<EA9CodexKind, const TCHAR*>& X : Kinds) { P.Text(100.f, Ly, A9Codex::KindName(X.Key), 14.f, CxAmberDim, true, 60); Ly = P.Wrap(100.f, Ly + 18.f, 340.f, X.Value, 16.f, CxMuted) + 8.f; }

	// ---- Sayfalar ----
	P.Text(CxListX, 172.f, TEXT("PAGES"), 16.f, CxAmberDim, true, 110);
	for (int32 n = 0; n < CxVisible && Rows.IsValidIndex(Top + n); ++n)
	{
		const FA9CodexEntry& E = All[Rows[Top + n]];
		const EA9CodexState S = A9Codex::State(E, Facts);
		const bool bSel = Top + n == Sel, bShut = S == EA9CodexState::Undiscovered, bNew = A9Codex::IsNew(E, Facts);
		const float Y = CxListY + n * CxPitch;
		P.Rect(CxListX, Y, CxListW, CxPitch - 4.f, bSel ? CxOn : CxPanel);
		if (bSel) { P.Rect(CxListX, Y, 4.f, CxPitch - 4.f, CxAmber); }
		P.Upper(CxListX + 24.f, Y + 5.f, E.Title, 19.f, bShut ? CxC(0x6E, 0x69, 0x5D) : (bSel ? CxText : CxSoft), 20, 0.f, 520.f);
		P.Text(CxListX + 24.f, Y + 28.f, bShut ? E.How : E.Line, 15.5f, CxMuted, false, 0, 0.f, 520.f);
		P.Text(CxListX + CxListW - 16.f, Y + 16.f, A9Codex::StateName(S), 14.f, bShut ? CxLine * 1.6f : (bNew ? CxAmber : CxAmberDim), true, 50, 1.f);
		Hits.Add({ FBox2D(FVector2D(CxListX, Y), FVector2D(CxListX + CxListW, Y + CxPitch - 4.f)), EHit::Row, Top + n });
	}
	if (Rows.Num() > CxVisible)
	{
		const float H = CxVisible * CxPitch - 4.f, B = H * CxVisible / Rows.Num();
		P.Rect(CxListX + CxListW + 8.f, CxListY, 3.f, H, CxLine);
		P.Rect(CxListX + CxListW + 8.f, CxListY + (H - B) * Top / FMath::Max(Rows.Num() - CxVisible, 1), 3.f, B, CxAmberDim);
	}

	// ---- Kart ----
	const FA9CodexEntry* E = Current();
	if (!E) { return; }
	const float X = 1240.f, W = 580.f, H = CxVisible * CxPitch - 4.f;
	const EA9CodexState S = A9Codex::State(*E, Facts);
	P.Rect(X, CxListY, W, H, CxPanel);
	P.Corners(X, CxListY, W, H, CxAmberDim);
	const bool bShut = S == EA9CodexState::Undiscovered;
	PaintDiagram(P, *E, X + 10.f, CxListY + 12.f, 560.f / 900.f, bShut ? 0.18f : 1.f);
	P.Rect(X + 24.f, CxListY + 374.f, W - 48.f, 1.f, CxLine);
	float Y = CxListY + 392.f;
	P.Upper(X + 24.f, Y, E->Title, 29.f, CxText, 20, 0.f, W - 48.f);
	Y = P.Wrap(X + 24.f, Y + 44.f, W - 48.f, E->Line, 19.f, CxAmber) + 10.f;
	if (bShut)
	{
		P.Text(X + 24.f, Y, TEXT("HOW TO UNLOCK THIS PAGE"), 15.f, CxAmberDim, true, 80);
		P.Wrap(X + 24.f, Y + 24.f, W - 48.f, E->How, 19.f, CxText);
	}
	else if (E->Texts.Num()) { P.Wrap(X + 24.f, Y, W - 48.f, E->Texts[0].Text, 18.f, CxMuted, 6); }
	P.Text(X + 24.f, CxListY + H - 44.f, A9Codex::StateName(S), 18.f, bShut ? CxMuted : CxAmber, true, 60);
	if (!bShut) { P.Text(X + W - 24.f, CxListY + H - 44.f, TEXT("OPEN PAGE"), 18.f, CxText, true, 40, 1.f); }
	Hits.Add({ FBox2D(FVector2D(X, CxListY), FVector2D(X + W, CxListY + H)), EHit::Open, 0 });
}

void UA9CodexWidget::PaintPage(FPen& P) const
{
	const FA9CodexEntry* E = PageEntry();
	if (!E) { return; }
	const float A = FMath::InterpEaseOut(0.f, 1.f, Reveal, 2.f);
	// ---- Sol: teknik çizim ----
	const float X = 100.f, Y0 = 176.f, W = 900.f, H = 562.f;
	P.Rect(X, Y0, W, H, CxPanel);
	for (int32 i = 1; i < 16; ++i) { P.Rect(X + W * i / 16.f, Y0, 1.f, H, CxC(0x2A, 0x24, 0x1B, 0.6f)); }
	for (int32 i = 1; i < 10; ++i) { P.Rect(X, Y0 + H * i / 10.f, W, 1.f, CxC(0x2A, 0x24, 0x1B, 0.6f)); }
	P.Corners(X, Y0, W, H, CxAmberDim, 30.f);
	PaintDiagram(P, *E, X, Y0, 1.f, A);
	if (Reveal < 1.f) { P.Rect(X, Y0 + H * A, W, 2.f, CxAmber); }
	// ---- Sol alt: ölçüler ----
	for (int32 i = 0; i < E->Specs.Num() && i < 8; ++i)
	{
		const float Sx = X + (i % 2) * 460.f, Sy = 762.f + (i / 2) * 50.f;
		P.Text(Sx, Sy, E->Specs[i].Key, 15.f, CxAmberDim, true, 30, 0.f, 430.f);
		P.Text(Sx, Sy + 19.f, E->Specs[i].Value, 18.f, CxText, false, 0, 0.f, 430.f);
	}
	// ---- Sağ: başlık ----
	P.Upper(CxPageX, 168.f, A9Codex::ChapterName(E->Chapter), 17.f, CxAmber, 60);
	P.Upper(CxPageX, 194.f, E->Title, 40.f, CxText, 20, 0.f, CxPageW);
	P.Text(CxPageX, 250.f, E->Line, 20.f, CxSoft, false, 10, 0.f, CxPageW);
	P.Rect(CxPageX, 286.f, CxPageW, 1.f, CxLine);
	// ---- Sağ: metin, kaydırılır ----
	P.Out.PushClip(FSlateClippingZone(P.Geo(CxPageX - 4.f, CxPageY, CxPageW + 8.f, CxPageH)));
	float Y = CxPageY + 6.f - Offset;
	const float Start = Y, Tx = CxPageX + CxLabel, Tw = CxPageW - CxLabel - 14.f;
	EA9CodexKind Was = EA9CodexKind::Model;
	bool bFirst = true;
	for (const FA9CodexText& T : E->Texts)
	{
		if (!A9Codex::Meets(T.Rule, Facts)) { continue; }
		if (bFirst || T.Kind != Was) { P.Text(CxPageX, Y + 4.f, A9Codex::KindName(T.Kind), 14.f, T.Kind == EA9CodexKind::Fiction ? CxMuted : CxAmberDim, true, 60, 0.f, CxLabel - 8.f); }
		bFirst = false;
		Was = T.Kind;
		Y = P.Wrap(Tx, Y, Tw, T.Text, 19.f, CxText) + 13.f;
	}
	int32 Hidden = 0;
	for (const FA9CodexText& T : E->Texts) { Hidden += A9Codex::Meets(T.Rule, Facts) ? 0 : 1; }
	if (Hidden) { Y = P.Wrap(Tx, Y, Tw, TEXT("This page will grow as you learn more."), 17.f, CxMuted) + 13.f; }
	if (LiveRows.Num())
	{
		P.Text(CxPageX, Y + 4.f, TEXT("NOW"), 14.f, CxAmber, true, 60);
		for (const TPair<FString, FString>& R : LiveRows)
		{
			if (R.Key.IsEmpty()) { Y = P.Wrap(Tx, Y, Tw, R.Value, 17.f, CxSoft) + 5.f; continue; }
			const bool bLong = R.Value.Len() > 34;
			P.Text(Tx, Y, R.Key, 18.f, CxMuted, false, 0, 0.f, bLong ? Tw : Tw * 0.56f);
			if (bLong) { Y = P.Wrap(Tx, Y + 25.f, Tw, R.Value, 18.f, CxText) + 5.f; }
			else { P.Text(Tx + Tw, Y, R.Value, 18.f, CxText, true, 0, 1.f, Tw * 0.42f); Y += 27.f; }
		}
		Y += 13.f;
	}
	P.Text(CxPageX, Y + 3.f, TEXT("SOURCES"), 14.f, CxAmberDim, true, 60, 0.f, CxLabel - 8.f);
	for (const FString& S : E->Sources) { Y = P.Wrap(Tx, Y, Tw, S, 15.5f, CxMuted) + 4.f; }
	P.Out.PopClip();
	TextHeight = Y - Start + 14.f;
	if (TextHeight > CxPageH)
	{
		const float B = CxPageH * CxPageH / TextHeight;
		P.Rect(CxPageX + CxPageW + 8.f, CxPageY, 3.f, CxPageH, CxLine);
		P.Rect(CxPageX + CxPageW + 8.f, CxPageY + (CxPageH - B) * Offset / FMath::Max(TextHeight - CxPageH, 1.f), 3.f, B, CxAmberDim);
	}
	// ---- Bağlantılar ----
	if (E->Links.Num())
	{
		P.Text(CxPageX, 958.f, TEXT("SEE ALSO"), 14.f, CxAmberDim, true, 60, 0.f, CxLabel - 8.f);
		const float Lw = (CxPageW - CxLabel) / E->Links.Num();
		for (int32 i = 0; i < E->Links.Num(); ++i)
		{
			const int32 To = A9Codex::Find(E->Links[i]);
			if (To == INDEX_NONE) { continue; }
			const FA9CodexEntry& Q = A9Codex::All()[To];
			const bool bOn = i == LinkSel, bShut = A9Codex::State(Q, Facts) == EA9CodexState::Undiscovered;
			const float Lx = Tx + i * Lw;
			P.Rect(Lx, 950.f, Lw - 8.f, 36.f, bOn ? CxOn : CxPanel);
			P.Frame(Lx, 950.f, Lw - 8.f, 36.f, bOn ? CxAmber : CxLine);
			P.Text(Lx + (Lw - 8.f) * 0.5f, 958.f, Q.Title, 15.5f, bShut ? CxMuted * 0.7f : (bOn ? CxText : CxSoft), false, 0, 0.5f, Lw - 20.f);
			Hits.Add({ FBox2D(FVector2D(Lx, 950.f), FVector2D(Lx + Lw - 8.f, 986.f)), EHit::Link, i });
		}
	}
}

int32 UA9CodexWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& Style, bool bEnabled) const
{
	LayerId = Super::NativePaint(Args, G, Cull, Out, LayerId, Style, bEnabled);
	const FVector2D View = G.GetLocalSize();
	RefScale = static_cast<float>(FMath::Min(View.X / 1920.0, View.Y / 1080.0));
	RefOffset = (View - FVector2D(1920.0, 1080.0) * RefScale) * 0.5;
	Hits.Reset();
	FPen P{ G, Out, LayerId + 1, RefScale, RefOffset, Face };
	const float Mx = static_cast<float>(RefOffset.X) / FMath::Max(RefScale, 0.01f), My = static_cast<float>(RefOffset.Y) / FMath::Max(RefScale, 0.01f);
	P.Rect(-Mx, -My, 1920.f + 2.f * Mx, 1080.f + 2.f * My, CxC(0x09, 0x08, 0x07, 0.97f));
	P.Layer += 1;
	P.Text(100.f, 58.f, TEXT("CODEX"), 38.f, CxAmber, true, 70);
	P.Text(102.f, 112.f, TEXT("What the program knows about space, its ship and its people. It grows with your flights."), 19.f, CxMuted);
	P.Text(1820.f, 66.f, TEXT("MISSION KNOWLEDGE ARCHIVE"), 18.f, CxAmberDim, true, 90, 1.f);
	P.Rect(100.f, 150.f, 1720.f, 1.f, CxLine);
	P.Rect(74.f, 68.f, 8.f, 24.f, FMath::Fmod(Time, 1.6f) < 1.1f ? CxAmber : CxAmberDim);
	const bool bPage = Page != INDEX_NONE;
	if (bPage) { PaintPage(P); } else { PaintList(P); }
	P.Rect(100.f, 1006.f, 1720.f, 1.f, CxLine);
	P.Text(100.f, 1022.f, A9Gamepad::Names(bPage
		? (bPad ? TEXT("Up / Down  Read      Left / Right  Choose a link      A  Open the link      LB / RB  Page      B  Back") : TEXT("Up / Down  Read      Left / Right  Choose a link      Enter  Open the link      Q / E  Page      Esc  Back"))
		: (bPad ? TEXT("Up / Down  Browse      Left / Right  Chapter      A  Open      B  Back") : TEXT("Up / Down  Browse      Left / Right  Chapter      Enter  Open      Esc  Back"))), 17.f, CxMuted);
	P.Text(1820.f, 1022.f, TEXT("BACK"), 17.f, CxText, true, 50, 1.f);
	Hits.Add({ FBox2D(FVector2D(1740.f, 1010.f), FVector2D(1830.f, 1056.f)), EHit::Back, 0 });
	// Arşivdeki ekran satırları
	P.Layer += 3;
	for (float Y = -My; Y < 1080.f + My; Y += 4.f) { P.Rect(-Mx, Y, 1920.f + 2.f * Mx, 1.f, FLinearColor(0.f, 0.f, 0.f, 0.16f)); }
	P.Rect(-Mx, FMath::Fmod(Time * 70.f, 1300.f) - 120.f, 1920.f + 2.f * Mx, 90.f, FLinearColor(0.9f, 0.55f, 0.2f, 0.012f));
	return P.Layer + 2;
}

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdCodex(TEXT("a9.Kodeks"), TEXT("Bilgi arsivi: durum | ac <kimlik> | bolum <0-6> | kaydir <satir>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			for (TObjectIterator<UA9CodexWidget> It; It; ++It)
			{
				if (It->HasAnyFlags(RF_ClassDefaultObject) || It->GetWorld() != World || !It->IsVisible()) { continue; }
				if (Args.Num() > 1 && Args[0] == TEXT("ac")) { It->OpenEntry(Args[1]); }
				if (Args.Num() > 1 && Args[0] == TEXT("bolum")) { It->SetChapter(FCString::Atoi(*Args[1])); }
				if (Args.Num() > 1 && Args[0] == TEXT("kaydir")) { It->Scroll(FCString::Atof(*Args[1])); }
				UE_LOG(LogTemp, Display, TEXT("[A9] %s"), *It->GetDebugState());
				return;
			}
			UE_LOG(LogTemp, Display, TEXT("[A9] kodeks kapali"));
		}));
}
