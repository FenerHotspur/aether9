// A9ArchiveWidget.cpp

#include "UI/A9ArchiveWidget.h"

#include "Historic/A9HistoricFlights.h"
#include "UI/A9MenuSubsystem.h"
#include "Language/A9Language.h"
#include "Gamepad/A9Gamepad.h"
#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "InputCoreTypes.h"
#include "Misc/DateTime.h"
#include "Rendering/DrawElements.h"
#include "UObject/UObjectIterator.h"

namespace
{
	FLinearColor ArC(uint8 R, uint8 G, uint8 B, float A = 1.f) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; }
	const FLinearColor ArAmber = ArC(0xE0, 0x9A, 0x45);
	const FLinearColor ArAmberDim = ArC(0x8E, 0x66, 0x35);
	const FLinearColor ArText = ArC(0xE6, 0xE1, 0xD2);
	const FLinearColor ArMuted = ArC(0x9A, 0x96, 0x88);
	const FLinearColor ArLine = ArC(0x4A, 0x40, 0x31);
	const FLinearColor ArPanel = ArC(0x15, 0x12, 0x0E, 0.92f);
	constexpr int32 RowsVisible = 13;
	constexpr int32 FilterRows = 6;
	constexpr float RowPitch = 54.f;
	constexpr float ListX = 482.f, ListY = 206.f, ListW = 720.f;
	constexpr float LineX0 = 100.f, LineX1 = 1820.f, LineY = 966.f;
	const TCHAR* FilterNames[FilterRows] = { TEXT("SEARCH"), TEXT("PROGRAM"), TEXT("COUNTRY"), TEXT("AGENCY"), TEXT("YEAR"), TEXT("SHOW EVERYTHING") };

	FString LongDate(const FString& Iso)
	{
		FDateTime D;
		return FDateTime::ParseIso8601(*(Iso + TEXT("T00:00:00Z")), D) ? D.ToFormattedString(TEXT("%d %B %Y")) : Iso;
	}
}

/** Referans karede (1920x1080) çizen yardımcı. */
struct UA9ArchiveWidget::FPen
{
	const FGeometry& G;
	FSlateWindowElementList& Out;
	int32 Layer;
	float S;
	FVector2D O;
	const TSharedPtr<FStandaloneCompositeFont>& Face;

	FPaintGeometry Geo(float X, float Y, float W, float H) const
	{
		return G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(S, FVector2f(static_cast<float>(O.X) + X * S, static_cast<float>(O.Y) + Y * S)));
	}
	static const FSlateBrush* White()
	{
		static FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::Image;
		return &B;
	}
	void Rect(float X, float Y, float W, float H, const FLinearColor& C) const { FSlateDrawElement::MakeBox(Out, Layer, Geo(X, Y, W, H), White(), ESlateDrawEffect::None, C); }
	void Frame(float X, float Y, float W, float H, const FLinearColor& C, float T = 1.f) const
	{
		Rect(X, Y, W, T, C); Rect(X, Y + H - T, W, T, C); Rect(X, Y, T, H, C); Rect(X + W - T, Y, T, H, C);
	}
	void Corners(float X, float Y, float W, float H, const FLinearColor& C, float L = 22.f) const
	{
		for (int32 i = 0; i < 4; ++i)
		{
			const bool R = (i & 1) != 0, B = (i & 2) != 0;
			Rect(R ? X + W - L : X, B ? Y + H - 2.f : Y, L, 2.f, C);
			Rect(R ? X + W - 2.f : X, B ? Y + H - L : Y, 2.f, L, C);
		}
	}
	void Pic(float X, float Y, float W, float H, UTexture2D* T, const FLinearColor& C) const
	{
		if (!T) { return; }
		FSlateBrush B;
		B.SetResourceObject(T);
		B.ImageSize = FVector2D(W, H);
		FSlateDrawElement::MakeBox(Out, Layer, Geo(X, Y, W, H), &B, ESlateDrawEffect::None, C);
	}
	FSlateFontInfo Font(float Px, bool bMedium, int32 Spacing) const
	{
		FSlateFontInfo F = Face.IsValid() ? FSlateFontInfo(Face, Px * 0.75f, bMedium ? FName(TEXT("Medium")) : FName(TEXT("Regular")))
			: FSlateFontInfo(LoadObject<UObject>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto"), nullptr, LOAD_NoWarn | LOAD_Quiet), Px * 0.75f, FName(TEXT("Regular")));
		F.LetterSpacing = Spacing;
		return F;
	}
	static float Width(const FString& T, const FSlateFontInfo& F) { return static_cast<float>(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F, 1.f).X); }
	/** Align: 0 sol, 0.5 orta, 1 sağ. MaxW aşılırsa üç nokta ile kısalır. */
	float Text(float X, float Y, const FString& T, float Px, const FLinearColor& C, bool bMedium = false, int32 Spacing = 0, float Align = 0.f, float MaxW = 0.f) const
	{
		const FSlateFontInfo F = Font(Px, bMedium, Spacing);
		FString Str = A9Language::T(T);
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
	/** Satırlara böler, çizer; sonraki Y'yi döndürür. */
	float Wrap(float X, float Y, float W, const FString& T, float Px, const FLinearColor& C) const
	{
		const FSlateFontInfo F = Font(Px, false, 0);
		TArray<FString> Words;
		A9Language::T(T).ParseIntoArray(Words, TEXT(" "));   // cümle bölünmeden çevrilir
		FString Line;
		for (int32 i = 0; i <= Words.Num(); ++i)
		{
			const FString Try = i < Words.Num() ? (Line.IsEmpty() ? Words[i] : Line + TEXT(" ") + Words[i]) : FString();
			if (i == Words.Num() || Width(Try, F) > W)
			{
				if (!Line.IsEmpty()) { Text(X, Y, Line, Px, C); Y += Px * 1.42f; }
				Line = i < Words.Num() ? Words[i] : FString();
			}
			else { Line = Try; }
		}
		return Y;
	}
};

void UA9ArchiveWidget::Setup(const TSharedPtr<FStandaloneCompositeFont>& InFont, TFunction<void(int32)> InSound)
{
	Face = InFont;
	SoundFn = MoveTemp(InSound);
	SetVisibility(ESlateVisibility::Collapsed);
}

void UA9ArchiveWidget::Open()
{
	bDetail = false;
	bInFilters = false;
	Reveal = 0.f;
	Notice = 0.f;
	Requery(true);
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UA9ArchiveWidget::Close()
{
	SetVisibility(ESlateVisibility::Collapsed);
	Images.Reset();
	ImageOrder.Reset();
}

const FA9HistoricalMission* UA9ArchiveWidget::Current() const
{
	const FA9HistoricalArchive& A = FA9HistoricalArchive::Get();
	return Shown.IsValidIndex(Sel) && A.Missions.IsValidIndex(Shown[Sel]) ? &A.Missions[Shown[Sel]] : nullptr;
}

void UA9ArchiveWidget::Requery(bool bKeepSelection)
{
	const int32 Before = Shown.IsValidIndex(Sel) ? Shown[Sel] : INDEX_NONE;
	Shown = FA9HistoricalArchive::Get().Query(Filter);
	const int32 At = bKeepSelection ? Shown.IndexOfByKey(Before) : INDEX_NONE;
	Sel = FMath::Max(At, 0);
	Top = 0;
	Settle = 0.f;
	Move(0);
}

void UA9ArchiveWidget::Move(int32 Delta)
{
	const int32 Old = Sel;
	Sel = FMath::Clamp(Sel + Delta, 0, FMath::Max(Shown.Num() - 1, 0));
	Top = FMath::Clamp(Top, FMath::Max(Sel - RowsVisible + 1, 0), Sel);
	if (Sel != Old) { Settle = 0.f; Notice = 0.f; Sound(0); }
}

void UA9ArchiveWidget::JumpYear(int32 Direction)
{
	const FA9HistoricalMission* M = Current();
	if (!M) { return; }
	const TArray<FA9HistoricalMission>& All = FA9HistoricalArchive::Get().Missions;
	int32 i = Sel;
	while (Shown.IsValidIndex(i) && All[Shown[i]].Year == M->Year) { i += Direction; }
	if (!Shown.IsValidIndex(i)) { i = Direction > 0 ? Shown.Num() - 1 : 0; }
	else if (Direction < 0) { while (i > 0 && All[Shown[i - 1]].Year == All[Shown[i]].Year) { --i; } }
	Move(i - Sel);
}

FString UA9ArchiveWidget::FilterValue(int32 Row) const
{
	const FA9HistoricalArchive& A = FA9HistoricalArchive::Get();
	switch (Row)
	{
	case 0: return Filter.Search;
	case 1:
	{
		const TPair<FString, FString>* P = A.Programs.FindByPredicate([this](const TPair<FString, FString>& X) { return X.Key == Filter.Program; });
		return P ? P->Value : FString(TEXT("All programs"));
	}
	case 2: return Filter.Country.IsEmpty() ? FString(TEXT("All countries")) : Filter.Country;
	case 3: return Filter.Agency.IsEmpty() ? FString(TEXT("All agencies")) : Filter.Agency;
	case 4: return Filter.Year == 0 ? FString(TEXT("1957 to 2026")) : FString::FromInt(Filter.Year);
	default: return FString();
	}
}

void UA9ArchiveWidget::StepFilter(int32 Row, int32 Direction)
{
	const FA9HistoricalArchive& A = FA9HistoricalArchive::Get();
	auto Step = [Direction](int32 At, int32 Num) { return (At + 1 + Direction + Num + 1) % (Num + 1) - 1; };   // -1: hepsi
	switch (Row)
	{
	case 0:
		if (!bPad) { return; }   // klavyede doğrudan yazılır; kumandada son harf çevrilir
		if (Filter.Search.IsEmpty()) { Filter.Search = TEXT("A"); }
		else
		{
			static const FString Set = TEXT("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -");
			int32 At = 0;
			Set.FindChar(FChar::ToUpper(Filter.Search[Filter.Search.Len() - 1]), At);
			Filter.Search[Filter.Search.Len() - 1] = Set[(FMath::Max(At, 0) + Direction + Set.Len()) % Set.Len()];
		}
		break;
	case 1:
	{
		const int32 N = Step(A.Programs.IndexOfByPredicate([this](const TPair<FString, FString>& X) { return X.Key == Filter.Program; }), A.Programs.Num());
		Filter.Program = A.Programs.IsValidIndex(N) ? A.Programs[N].Key : FString();
		break;
	}
	case 2: { const int32 N = Step(A.Countries.IndexOfByKey(Filter.Country), A.Countries.Num()); Filter.Country = A.Countries.IsValidIndex(N) ? A.Countries[N] : FString(); break; }
	case 3: { const int32 N = Step(A.Agencies.IndexOfByKey(Filter.Agency), A.Agencies.Num()); Filter.Agency = A.Agencies.IsValidIndex(N) ? A.Agencies[N] : FString(); break; }
	case 4: { const int32 N = Step(A.Years.IndexOfByKey(Filter.Year), A.Years.Num()); Filter.Year = A.Years.IsValidIndex(N) ? A.Years[N] : 0; break; }
	default: return;
	}
	Sound(0);
	Requery(true);
}

namespace
{
	const A9Historic::FFlight* HistoricOf(const FString& Record)
	{
		return Record.IsEmpty() ? nullptr : A9Historic::Flights().FindByPredicate([&Record](const A9Historic::FFlight& F) { return F.bBuilt && F.Archive == Record; });
	}
}

void UA9ArchiveWidget::PressLaunch()
{
	// Yalnız gerçekten yapılmış alternatif tarih uçuşu başlar (Historic/A9HistoricFlights, "built"). Öteki kayıtlar tarihtir.
	if (const A9Historic::FFlight* F = HistoricOf(Shown.IsValidIndex(Sel) ? FA9HistoricalArchive::Get().Missions[Shown[Sel]].Id : FString()))
	{
		if (UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>()) { Sound(1); Menu->ActionHistoric(F->Id); return; }
	}
	Notice = 2.6f;
	Sound(2);
}

bool UA9ArchiveWidget::Back()
{
	Sound(2);
	if (bDetail) { bDetail = false; Reveal = 0.f; return true; }
	if (bInFilters) { bInFilters = false; return true; }
	if (!Filter.IsEmpty()) { Filter = FA9ArchiveFilter(); Requery(true); return true; }
	return false;
}

bool UA9ArchiveWidget::HandleKey(const FKey& K, bool bRepeat)
{
	bPad = K.IsGamepadKey();
	const int32 V = (K == EKeys::Up || K == EKeys::Gamepad_DPad_Up || K == EKeys::Gamepad_LeftStick_Up) ? -1 : ((K == EKeys::Down || K == EKeys::Gamepad_DPad_Down || K == EKeys::Gamepad_LeftStick_Down) ? 1 : 0);
	const int32 H = (K == EKeys::Left || K == EKeys::Gamepad_DPad_Left || K == EKeys::Gamepad_LeftStick_Left) ? -1 : ((K == EKeys::Right || K == EKeys::Gamepad_DPad_Right || K == EKeys::Gamepad_LeftStick_Right) ? 1 : 0);
	const bool bOk = K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom;
	if (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right) { return bRepeat || Back(); }
	if (bDetail)
	{
		if (V != 0 || H != 0) { Move(V != 0 ? V : H); Reveal = FMath::Min(Reveal, 0.4f); }
		else if (bOk && !bRepeat) { PressLaunch(); }
		return true;
	}
	if (K == EKeys::Tab || K == EKeys::Gamepad_FaceButton_Top) { if (!bRepeat) { bInFilters = !bInFilters; Sound(0); } return true; }
	if (K == EKeys::Gamepad_LeftShoulder || K == EKeys::Gamepad_RightShoulder) { StepFilter(1, K == EKeys::Gamepad_RightShoulder ? 1 : -1); return true; }
	if (K == EKeys::PageUp || K == EKeys::PageDown || K == EKeys::Gamepad_LeftTrigger || K == EKeys::Gamepad_RightTrigger)
	{
		Move((K == EKeys::PageUp || K == EKeys::Gamepad_LeftTrigger) ? -RowsVisible : RowsVisible);
		return true;
	}
	if (K == EKeys::Home || K == EKeys::End) { Move(K == EKeys::Home ? -Shown.Num() : Shown.Num()); return true; }
	if (K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Left)
	{
		if (!Filter.Search.IsEmpty()) { Filter.Search.LeftChopInline(1); Sound(0); Requery(true); }
		return true;
	}
	if (bInFilters)
	{
		if (V != 0) { FilterRow = (FilterRow + V + FilterRows) % FilterRows; Sound(0); }
		else if (H != 0) { StepFilter(FilterRow, H); }
		else if (bOk && !bRepeat)
		{
			if (FilterRow == 0 && bPad) { Filter.Search += TEXT("A"); Sound(0); Requery(true); }
			else if (FilterRow == 5) { Filter = FA9ArchiveFilter(); Sound(1); Requery(true); bInFilters = false; }
			else { bInFilters = false; Sound(1); }
		}
		return true;
	}
	if (V != 0) { Move(V); }
	else if (H != 0) { JumpYear(H); }
	else if (bOk && !bRepeat && Current()) { bDetail = true; Reveal = 0.f; Notice = 0.f; Sound(1); }
	return true;
}

void UA9ArchiveWidget::HandleChar(TCHAR C)
{
	if (bDetail || C < 32 || C == 127 || Filter.Search.Len() >= 24 || (C == TEXT(' ') && Filter.Search.IsEmpty())) { return; }
	bPad = false;
	Filter.Search.AppendChar(C);
	FilterRow = 0;
	Requery(false);
}

void UA9ArchiveWidget::HandleWheel(float Delta) { Move(Delta > 0.f ? (bDetail ? -1 : -3) : (bDetail ? 1 : 3)); }

FVector2D UA9ArchiveWidget::ToRef(const FVector2D& ScreenPos) const
{
	return (GetCachedGeometry().AbsoluteToLocal(ScreenPos) - RefOffset) / FMath::Max(RefScale, 0.01f);
}

const UA9ArchiveWidget::FHit* UA9ArchiveWidget::HitAt(const FVector2D& ScreenPos) const
{
	const FVector2D P = ToRef(ScreenPos);
	for (int32 i = Hits.Num() - 1; i >= 0; --i) { if (Hits[i].Box.IsInsideOrOn(P)) { return &Hits[i]; } }
	return nullptr;
}

void UA9ArchiveWidget::HandleHover(const FVector2D& ScreenPos)
{
	bPad = false;
	const FHit* H = HitAt(ScreenPos);
	if (!H) { return; }
	if (H->Kind == EHit::Row && H->Param != Sel) { bInFilters = false; Move(H->Param - Sel); }
	else if (H->Kind == EHit::Filter || H->Kind == EHit::FilterPrev || H->Kind == EHit::FilterNext) { bInFilters = true; FilterRow = H->Param; }
}

bool UA9ArchiveWidget::HandleClick(const FVector2D& ScreenPos)
{
	bPad = false;
	const FHit* Found = HitAt(ScreenPos);
	if (!Found) { return true; }
	const FHit H = *Found;
	switch (H.Kind)
	{
	case EHit::Row: Move(H.Param - Sel); bInFilters = false; bDetail = true; Reveal = 0.f; Notice = 0.f; Sound(1); break;
	case EHit::Open: bDetail = Current() != nullptr; Reveal = 0.f; Sound(1); break;
	case EHit::Filter: if (H.Param == 5) { Filter = FA9ArchiveFilter(); Sound(1); Requery(true); } else { StepFilter(H.Param, 1); } break;
	case EHit::FilterPrev: StepFilter(H.Param, -1); break;
	case EHit::FilterNext: StepFilter(H.Param, 1); break;
	case EHit::Launch: PressLaunch(); break;
	case EHit::Back: return Back();
	case EHit::Timeline:
	{
		// Çizgide en yakın kayda git
		const double Year = 1957.0 + (ToRef(ScreenPos).X - LineX0) / (LineX1 - LineX0) * 70.0;
		const TArray<FA9HistoricalMission>& All = FA9HistoricalArchive::Get().Missions;
		int32 Best = Sel;
		double Near = 1e9;
		for (int32 i = 0; i < Shown.Num(); ++i) { const double D = FMath::Abs(All[Shown[i]].Year + 0.5 - Year); if (D < Near) { Near = D; Best = i; } }
		Move(Best - Sel);
		break;
	}
	}
	return true;
}

void UA9ArchiveWidget::SetSearch(const FString& Text) { Filter = FA9ArchiveFilter(); Filter.Search = Text; Requery(false); }

bool UA9ArchiveWidget::OpenMission(const FString& Id)
{
	const int32 At = FA9HistoricalArchive::Get().Find(Id);
	if (At == INDEX_NONE) { return false; }
	Filter = FA9ArchiveFilter();
	Requery(false);
	Move(Shown.IndexOfByKey(At) - Sel);
	bDetail = true;
	Reveal = 0.f;
	return true;
}

FString UA9ArchiveWidget::GetDebugState() const
{
	const FA9HistoricalMission* M = Current();
	return FString::Printf(TEXT("arsiv sayfa=%s gosterilen=%d secili=%s durum=%s baslatilabilir=%d arama='%s' program='%s' ulke='%s' kurum='%s' yil=%d odak=%s uyari=%d"),
		bDetail ? TEXT("dosya") : TEXT("liste"), Shown.Num(), M ? *M->Id : TEXT("-"), M && M->Status == EA9ArchiveStatus::Available ? TEXT("AVAILABLE") : TEXT("COMING_SOON"),
		M && M->CanLaunch() ? 1 : 0, *Filter.Search, *Filter.Program, *Filter.Country, *Filter.Agency, Filter.Year, bInFilters ? TEXT("suzgec") : TEXT("liste"), Notice > 0.f ? 1 : 0);
}

UTexture2D* UA9ArchiveWidget::Image(const FString& Name) const
{
	const TObjectPtr<UTexture2D>* T = Images.Find(Name);
	return T ? T->Get() : nullptr;
}

void UA9ArchiveWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const float Dt = FMath::Min(InDeltaTime, 0.1f);
	Time += Dt;
	Settle += Dt;
	Reveal = FMath::Min(Reveal + Dt * 3.2f, 1.f);
	Notice = FMath::Max(Notice - Dt, 0.f);
	const FA9HistoricalMission* M = Current();
	if (!M || Settle < 0.09f) { return; }   // hızlı gezinirken her satır için resim açılmaz
	for (const FString& Name : { M->Art, M->Photo })
	{
		if (Name.IsEmpty() || Images.Contains(Name)) { continue; }
		UTexture2D* T = FImageUtils::ImportFileAsTexture2D(FA9HistoricalArchive::ImagePath(Name));
		if (!T) { UE_LOG(LogTemp, Warning, TEXT("[A9] Arsiv resmi yok: %s"), *Name); }
		Images.Add(Name, T);
		ImageOrder.Add(Name);
		if (ImageOrder.Num() > 10) { Images.Remove(ImageOrder[0]); ImageOrder.RemoveAt(0); }
		break;   // karede en çok bir resim
	}
}

void UA9ArchiveWidget::PaintFrame(FPen& P) const
{
	P.Text(100.f, 58.f, TEXT("HISTORICAL MISSIONS"), 38.f, ArAmber, true, 70);
	P.Text(102.f, 112.f, TEXT("Experience humanity\u2019s greatest space exploration missions. Coming to Aether9."), 19.f, ArMuted);
	P.Text(1820.f, 66.f, TEXT("FLIGHT ARCHIVE  1957\u20132026"), 18.f, ArAmberDim, true, 90, 1.f);
	P.Text(1820.f, 98.f, FString::Printf(TEXT("%d OF %d RECORDS"), Shown.Num(), FA9HistoricalArchive::Get().Missions.Num()), 18.f, ArMuted, false, 60, 1.f);
	P.Rect(100.f, 150.f, 1720.f, 1.f, ArLine);
	const bool bBlink = FMath::Fmod(Time, 1.6f) < 1.1f;
	P.Rect(74.f, 68.f, 8.f, 24.f, bBlink ? ArAmber : ArAmberDim);
}

void UA9ArchiveWidget::PaintTimeline(FPen& P) const
{
	const FA9HistoricalArchive& A = FA9HistoricalArchive::Get();
	const float K = (LineX1 - LineX0) / 70.f;
	auto At = [K](const FA9HistoricalMission& M) { const int32 Mon = FCString::Atoi(*M.Date.Mid(5, 2)); return LineX0 + (M.Year - 1957 + (Mon - 1) / 12.f) * K; };
	P.Rect(LineX0, LineY, LineX1 - LineX0, 1.f, ArLine);
	for (int32 Y = 1960; Y <= 2020; Y += 10)
	{
		P.Rect(LineX0 + (Y - 1957) * K, LineY, 1.f, 9.f, ArMuted);
		P.Text(LineX0 + (Y - 1957) * K, LineY + 11.f, FString::FromInt(Y), 16.f, ArMuted, false, 0, 0.5f);
	}
	TBitArray<> On(false, A.Missions.Num());
	for (int32 i : Shown) { On[i] = true; }
	for (int32 i = 0; i < A.Missions.Num(); ++i) { P.Rect(At(A.Missions[i]), LineY - (On[i] ? 17.f : 8.f), 2.f, On[i] ? 17.f : 8.f, On[i] ? ArAmberDim : ArLine); }
	if (const FA9HistoricalMission* M = Current())
	{
		const float X = At(*M);
		P.Rect(X - 1.f, LineY - 34.f, 4.f, 34.f, ArAmber);
		P.Text(FMath::Clamp(X, LineX0 + 24.f, LineX1 - 24.f), LineY - 60.f, FString::FromInt(M->Year), 18.f, ArAmber, true, 0, 0.5f);
	}
	Hits.Add({ FBox2D(FVector2D(LineX0, LineY - 40.f), FVector2D(LineX1, LineY + 30.f)), EHit::Timeline, 0 });
}

void UA9ArchiveWidget::PaintList(FPen& P) const
{
	const FA9HistoricalArchive& A = FA9HistoricalArchive::Get();
	// ---- Süzgeçler ----
	P.Text(100.f, 172.f, TEXT("FILTERS"), 16.f, ArAmberDim, true, 110);
	for (int32 i = 0; i < FilterRows; ++i)
	{
		const float Y = 206.f + i * 78.f;
		const bool bOn = bInFilters && FilterRow == i;
		if (i == 5)
		{
			P.Rect(100.f, Y + 6.f, 340.f, 44.f, bOn ? ArC(0x3A, 0x2A, 0x16) : ArPanel);
			P.Frame(100.f, Y + 6.f, 340.f, 44.f, bOn ? ArAmber : ArLine);
			P.Text(270.f, Y + 16.f, FilterNames[i], 17.f, Filter.IsEmpty() ? ArMuted : ArText, true, 60, 0.5f);
			Hits.Add({ FBox2D(FVector2D(100.f, Y + 6.f), FVector2D(440.f, Y + 50.f)), EHit::Filter, i });
			continue;
		}
		P.Text(100.f, Y, FilterNames[i], 15.f, bOn ? ArAmber : ArMuted, true, 80);
		P.Rect(100.f, Y + 22.f, 340.f, 42.f, bOn ? ArC(0x3A, 0x2A, 0x16) : ArPanel);
		P.Frame(100.f, Y + 22.f, 340.f, 42.f, bOn ? ArAmber : ArLine);
		const FString Value = FilterValue(i);
		if (i == 0)
		{
			const bool bEmpty = Value.IsEmpty();
			const float W = P.Text(114.f, Y + 32.f, bEmpty ? FString(bPad ? TEXT("Mission, craft or crew") : TEXT("Type a mission, craft or crew")) : Value, 18.f, bEmpty ? ArMuted : ArText, false, 0, 0.f, 306.f);
			if (FMath::Fmod(Time, 1.f) < 0.55f) { P.Rect(bEmpty ? 109.f : 118.f + W, Y + 32.f, 2.f, 22.f, ArAmber); }
			Hits.Add({ FBox2D(FVector2D(100.f, Y + 22.f), FVector2D(440.f, Y + 64.f)), EHit::Filter, i });
			continue;
		}
		const bool bSet = (i == 1 && !Filter.Program.IsEmpty()) || (i == 2 && !Filter.Country.IsEmpty()) || (i == 3 && !Filter.Agency.IsEmpty()) || (i == 4 && Filter.Year != 0);
		P.Text(270.f, Y + 32.f, Value, 18.f, bSet ? ArAmber : ArText, false, 0, 0.5f, 262.f);
		P.Text(116.f, Y + 31.f, TEXT("<"), 19.f, bOn ? ArAmber : ArMuted, true);
		P.Text(424.f, Y + 31.f, TEXT(">"), 19.f, bOn ? ArAmber : ArMuted, true, 0, 1.f);
		Hits.Add({ FBox2D(FVector2D(100.f, Y + 22.f), FVector2D(270.f, Y + 64.f)), EHit::FilterPrev, i });
		Hits.Add({ FBox2D(FVector2D(270.f, Y + 22.f), FVector2D(440.f, Y + 64.f)), EHit::FilterNext, i });
	}
	int32 Crewed = 0;
	for (int32 i : Shown) { Crewed += A.Missions[i].Crew.IsEmpty() ? 0 : 1; }
	P.Text(100.f, 690.f, TEXT("IN THIS VIEW"), 15.f, ArMuted, true, 80);
	P.Text(100.f, 714.f, FString::Printf(TEXT("%d missions, %d with crew"), Shown.Num(), Crewed), 18.f, ArText);
	P.Text(100.f, 740.f, TEXT("None can be flown yet"), 18.f, ArMuted);

	// ---- Liste ----
	P.Text(ListX, 172.f, TEXT("MISSION RECORDS"), 16.f, ArAmberDim, true, 110);
	if (Shown.Num() == 0)
	{
		P.Text(ListX, ListY + 20.f, TEXT("No record matches."), 24.f, ArText);
		P.Text(ListX, ListY + 56.f, TEXT("Change a filter, or go back to clear them."), 18.f, ArMuted);
	}
	for (int32 n = 0; n < RowsVisible && Shown.IsValidIndex(Top + n); ++n)
	{
		const FA9HistoricalMission& M = A.Missions[Shown[Top + n]];
		const float Y = ListY + n * RowPitch;
		const bool bSel = Top + n == Sel;
		P.Rect(ListX, Y, ListW, RowPitch - 4.f, bSel ? ArC(0x3A, 0x2A, 0x16) : ArPanel);
		if (bSel) { P.Rect(ListX, Y, 4.f, RowPitch - 4.f, bInFilters ? ArAmberDim : ArAmber); }
		P.Text(ListX + 20.f, Y + 13.f, FString::FromInt(M.Year), 19.f, bSel ? ArAmber : ArAmberDim, true);
		P.Text(ListX + 88.f, Y + 5.f, M.Name.ToUpper(), 19.f, bSel ? ArText : ArC(0xC2, 0xBD, 0xAE), true, 20, 0.f, 460.f);
		P.Text(ListX + 88.f, Y + 28.f, M.Headline, 15.5f, ArMuted, false, 0, 0.f, 460.f);
		P.Text(ListX + ListW - 16.f, Y + 16.f, TEXT("COMING SOON"), 15.f, bSel ? ArAmber : ArAmberDim, true, 50, 1.f);
		Hits.Add({ FBox2D(FVector2D(ListX, Y), FVector2D(ListX + ListW, Y + RowPitch - 4.f)), EHit::Row, Top + n });
	}
	if (Shown.Num() > RowsVisible)
	{
		const float H = RowsVisible * RowPitch - 4.f, B = FMath::Max(H * RowsVisible / Shown.Num(), 24.f);
		P.Rect(ListX + ListW + 8.f, ListY, 3.f, H, ArLine);
		P.Rect(ListX + ListW + 8.f, ListY + (H - B) * Top / FMath::Max(Shown.Num() - RowsVisible, 1), 3.f, B, ArAmberDim);
	}

	// ---- Kart ----
	const FA9HistoricalMission* M = Current();
	if (!M) { return; }
	const float X = 1240.f, W = 580.f;
	P.Rect(X, ListY, W, 698.f, ArPanel);
	P.Corners(X, ListY, W, 698.f, ArAmberDim);
	P.Pic(X + 10.f, ListY + 14.f, 560.f, 350.f, Image(M->Art), ArAmber * FLinearColor(1.f, 1.f, 1.f, 0.95f));
	P.Rect(X + 24.f, ListY + 376.f, W - 48.f, 1.f, ArLine);
	float Y = ListY + 392.f;
	P.Text(X + 24.f, Y, M->Name.ToUpper(), 29.f, ArText, true, 20, 0.f, W - 48.f);
	P.Text(X + 24.f, Y + 42.f, FString::Printf(TEXT("%d  \u2014  %s"), M->Year, *M->Country.ToUpper()), 18.f, ArAmber, true, 40, 0.f, W - 48.f);
	Y = P.Wrap(X + 24.f, Y + 76.f, W - 48.f, M->Headline.ToUpper(), 19.f, ArText);
	Y = P.Wrap(X + 24.f, Y + 8.f, W - 48.f, M->Significance, 18.f, ArMuted);
	P.Text(X + 24.f, ListY + 654.f, TEXT("STATUS: COMING SOON"), 18.f, ArAmber, true, 60);
	P.Text(X + W - 24.f, ListY + 654.f, TEXT("OPEN FILE"), 18.f, ArText, true, 40, 1.f);
	Hits.Add({ FBox2D(FVector2D(X, ListY), FVector2D(X + W, ListY + 698.f)), EHit::Open, 0 });
}

void UA9ArchiveWidget::PaintDetail(FPen& P) const
{
	const FA9HistoricalMission* M = Current();
	if (!M) { return; }
	const float A = FMath::InterpEaseOut(0.f, 1.f, Reveal, 2.f);
	// ---- Sol: şema ----
	const float X = 100.f, Y0 = 176.f, W = 900.f, H = 562.f;
	P.Rect(X, Y0, W, H, ArPanel);
	for (int32 i = 1; i < 16; ++i) { P.Rect(X + W * i / 16.f, Y0, 1.f, H, ArC(0x2A, 0x24, 0x1B, 0.6f)); }
	for (int32 i = 1; i < 10; ++i) { P.Rect(X, Y0 + H * i / 10.f, W, 1.f, ArC(0x2A, 0x24, 0x1B, 0.6f)); }
	P.Corners(X, Y0, W, H, ArAmberDim, 30.f);
	P.Pic(X, Y0, W, H, Image(M->Art), ArAmber * FLinearColor(1.f, 1.f, 1.f, A));
	if (Reveal < 1.f) { P.Rect(X, Y0 + H * A, W, 2.f, ArAmber); }
	P.Text(X + 20.f, Y0 + H - 34.f, M->IsNasaModel() ? TEXT("SCHEMATIC FROM A NASA 3D MODEL") : TEXT("REPRESENTATIVE SCHEMATIC, NOT TO SCALE"), 15.f, ArMuted, true, 50);
	// ---- Sol alt: hedefin fotoğrafı ve teknik bilgi ----
	float FX = X;
	if (UTexture2D* T = Image(M->Photo))
	{
		P.Pic(X, 754.f, 256.f, 144.f, T, FLinearColor(0.92f, 0.86f, 0.76f, 1.f));
		P.Layer += 2;   // yazı şeridi resmin üstünde kalsın
		P.Frame(X, 754.f, 256.f, 144.f, ArLine);
		P.Rect(X, 874.f, 256.f, 24.f, FLinearColor(0.f, 0.f, 0.f, 0.72f));
		P.Text(X + 8.f, 877.f, M->PhotoCaption, 14.f, ArText, false, 0, 0.f, 240.f);
		FX = X + 284.f;
	}
	auto Field = [&P](float FXx, float Yy, float Ww, const TCHAR* Label, const FString& Value)
	{
		P.Text(FXx, Yy, Label, 15.5f, ArAmberDim, true, 80);
		P.Wrap(FXx, Yy + 19.f, Ww, Value, 18.f, ArText);
	};
	const float FW = (X + W - FX) * 0.5f - 12.f;
	Field(FX, 758.f, FW, TEXT("LAUNCH VEHICLE"), M->Vehicle);
	Field(FX + FW + 24.f, 758.f, FW, TEXT("SPACECRAFT"), M->Craft);
	Field(FX, 836.f, FW, *M->DateLabel, LongDate(M->Date));
	Field(FX + FW + 24.f, 836.f, FW, TEXT("PROGRAM"), M->ProgramTitle);

	// ---- Sağ: dosya ----
	const float R = 1050.f, RW = 770.f;
	P.Text(R, 172.f, FString::Printf(TEXT("%d  \u2014  %s"), M->Year, *M->Country.ToUpper()), 20.f, ArAmber, true, 50, 0.f, RW);
	P.Text(R, 200.f, M->Name.ToUpper(), 44.f, ArText, true, 20, 0.f, RW);
	P.Text(R, 258.f, M->Headline.ToUpper(), 20.f, ArText, false, 40, 0.f, RW);
	P.Rect(R, 296.f, RW, 1.f, ArLine);
	float Y = 312.f;
	auto Block = [&](const TCHAR* Label, const FString& Value, const FLinearColor& C)
	{
		P.Text(R, Y + 2.f, Label, 15.5f, ArAmberDim, true, 80);
		Y = P.Wrap(R + 170.f, Y, RW - 170.f, Value, 19.f, C) + 14.f;
	};
	Block(TEXT("AGENCY"), M->Agency, ArText);
	Block(TEXT("CREW"), M->Crew.IsEmpty() ? FString(TEXT("No crew")) : M->Crew, ArText);
	Block(TEXT("OBJECTIVE"), M->Objective, ArText);
	Block(TEXT("SIGNIFICANCE"), M->Significance, ArText);
	Block(TEXT("OUTCOME"), M->Outcome, ArText);
	Block(TEXT("RESULT"), M->Result, ArAmber);

	// ---- Durum ve kapalı düğme ----
	const bool bFly = HistoricOf(M->Id) != nullptr;
	P.Text(R, 746.f, bFly ? TEXT("STATUS: PLAYABLE") : TEXT("STATUS: COMING SOON"), 22.f, ArAmber, true, 60);
	const bool bHot = bFly || Notice > 0.f;
	P.Rect(R, 786.f, RW, 56.f, bHot ? ArC(0x2C, 0x20, 0x12) : ArC(0x14, 0x12, 0x0F));
	P.Frame(R, 786.f, RW, 56.f, bHot ? ArAmber : ArLine);
	if (bFly) { P.Text(R + RW * 0.5f, 802.f, TEXT("FLY THIS MISSION"), 20.f, ArAmber, true, 70, 0.5f); }
	else if (bHot) { P.Text(R + RW * 0.5f, 802.f, TEXT("HISTORICAL SIMULATION IN DEVELOPMENT"), 20.f, ArAmber, true, 50, 0.5f); }
	else { P.Text(R + RW * 0.5f, 802.f, TEXT("LAUNCH UNAVAILABLE"), 20.f, ArC(0x6E, 0x69, 0x5D), true, 70, 0.5f); }
	P.Text(R, 856.f, bFly ? TEXT("Alternate history. In this version the whole crew comes home.") : TEXT("This record is history, not a playable mission."), 17.f, ArMuted);
	Hits.Add({ FBox2D(FVector2D(R, 786.f), FVector2D(R + RW, 842.f)), EHit::Launch, 0 });
}

int32 UA9ArchiveWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 LayerId, const FWidgetStyle& Style, bool bEnabled) const
{
	LayerId = Super::NativePaint(Args, G, Cull, Out, LayerId, Style, bEnabled);
	const FVector2D View = G.GetLocalSize();
	RefScale = static_cast<float>(FMath::Min(View.X / 1920.0, View.Y / 1080.0));
	RefOffset = (View - FVector2D(1920.0, 1080.0) * RefScale) * 0.5;
	Hits.Reset();
	FPen P{ G, Out, LayerId + 1, RefScale, RefOffset, Face };
	const float Mx = static_cast<float>(RefOffset.X) / FMath::Max(RefScale, 0.01f), My = static_cast<float>(RefOffset.Y) / FMath::Max(RefScale, 0.01f);
	P.Rect(-Mx, -My, 1920.f + 2.f * Mx, 1080.f + 2.f * My, ArC(0x09, 0x08, 0x07, 0.97f));
	P.Layer += 1;
	PaintFrame(P);
	if (bDetail) { PaintDetail(P); } else { PaintList(P); }
	PaintTimeline(P);
	const FString Hint = A9Gamepad::Names(bDetail
		? (bPad ? TEXT("D-Pad  Next record      B  Back") : TEXT("Arrows  Next record      Esc  Back"))
		: (bInFilters
			? (bPad ? (FilterRow == 0 ? TEXT("Left / Right  Letter      A  Add      X  Delete      Y  To the list") : TEXT("Left / Right  Change      A or Y  To the list      B  Back")) : TEXT("Left / Right  Change      Enter or Tab  To the list      Esc  Back"))
			: (bPad ? TEXT("D-Pad  Browse, by year      A  Open      Y  Filters      LB / RB  Program      B  Back") : TEXT("Up / Down  Browse      Left / Right  Year      Enter  Open      Tab  Filters      Type  Search      Esc  Back"))));
	P.Text(100.f, 1022.f, Hint, 17.f, ArMuted);
	P.Text(1820.f, 1022.f, TEXT("BACK"), 17.f, ArText, true, 50, 1.f);
	Hits.Add({ FBox2D(FVector2D(1740.f, 1010.f), FVector2D(1830.f, 1056.f)), EHit::Back, 0 });
	// CRT: ince satırlar ve yavaş kayan parlak bant
	P.Layer += 2;
	for (float Y = -My; Y < 1080.f + My; Y += 4.f) { P.Rect(-Mx, Y, 1920.f + 2.f * Mx, 1.f, FLinearColor(0.f, 0.f, 0.f, 0.16f)); }
	P.Rect(-Mx, FMath::Fmod(Time * 70.f, 1300.f) - 120.f, 1920.f + 2.f * Mx, 90.f, FLinearColor(0.9f, 0.55f, 0.2f, 0.012f));
	return P.Layer + 2;
}

namespace
{
	/** a9.Arsiv durum | ara <metin> | ac <kimlik>: açık arşivi sınar. Oynanışa etkisi yoktur. */
	FAutoConsoleCommandWithWorldAndArgs CmdArchive(TEXT("a9.Arsiv"), TEXT("Tarih arsivi: durum | ara <metin> | ac <kimlik>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			for (TObjectIterator<UA9ArchiveWidget> It; It; ++It)
			{
				if (It->HasAnyFlags(RF_ClassDefaultObject) || It->GetWorld() != World || !It->IsVisible()) { continue; }
				const FString Rest = FString::Join(TArray<FString>(Args.GetData() + FMath::Min(1, Args.Num()), FMath::Max(Args.Num() - 1, 0)), TEXT(" "));
				if (Args.Num() > 0 && Args[0] == TEXT("ara")) { It->SetSearch(Rest); }
				if (Args.Num() > 0 && Args[0] == TEXT("ac")) { It->OpenMission(Rest); }
				UE_LOG(LogTemp, Display, TEXT("[A9] %s"), *It->GetDebugState());
				return;
			}
			UE_LOG(LogTemp, Display, TEXT("[A9] arsiv kapali"));
		}));
}
