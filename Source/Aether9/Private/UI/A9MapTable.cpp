// A9MapTable.cpp

#include "UI/A9MapTable.h"

#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Fonts/SlateFontInfo.h"
#include "Framework/Application/SlateApplication.h"
#include "ImageUtils.h"
#include "Language/A9Language.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "UI/A9Type.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Map, Log, All);

namespace { FLinearColor MapInk(uint8 R, uint8 G, uint8 B, float A) { FLinearColor C = FLinearColor::FromSRGBColor(FColor(R, G, B)); C.A = A; return C; } }

TSet<FString> UA9MapTable::Rings;

const TArray<UA9MapTable::FPin>& UA9MapTable::Pins(bool bNew)
{
	auto Read = [](const TCHAR* File, int32 Cells)
	{
		TArray<FPin> L; TArray<FString> Rows; FFileHelper::LoadFileToStringArray(Rows, *(FPaths::ProjectContentDir() / TEXT("Data/Media") / File));
		for (const FString& Row : Rows)
		{
			if (Row.IsEmpty() || Row[0] == TEXT('#')) { continue; }
			TArray<FString> P; Row.ParseIntoArray(P, TEXT("|"), false);
			if (P.Num() != Cells) { UE_LOG(LogA9Map, Error, TEXT("[A9] %s satiri eksik: %s"), File, *Row); continue; }
			FPin& N = L.AddDefaulted_GetRef();
			N.Id = P[0]; N.At = FVector2f(FCString::Atof(*P[1]), FCString::Atof(*P[2])); N.Kind = P[3].Len() ? P[3][0] : TEXT('Y'); N.bMission = N.Kind == TEXT('G') || N.Kind == TEXT('H');
			N.Name[0] = P[4]; N.Name[2] = P[5]; N.Name[1] = P[6]; N.Text[0] = P[7]; N.Text[2] = P[8]; N.Text[1] = P[9]; if (Cells > 10) { N.Art = FCString::Atoi(*P[10]); }
		}
		if (!L.Num()) { UE_LOG(LogA9Map, Error, TEXT("[A9] EKSIK DOSYA: Data/Media/%s"), File); }
		return L;
	};
	static const TArray<FPin> Old = Read(TEXT("harita.txt"), 10);
	if (!bNew) { return Old; }
	static const TArray<FPin> New = Read(TEXT("harita_fl.txt"), 11);
	return New;
}

void UA9MapTable::Me(const FVector& World, double Yaw)
{
	const float U = static_cast<float>(640.0 + (World.X * 0.01 + 1150.0) / 3000.0 * 940.0), V = static_cast<float>(70.0 + (World.Y * 0.01 + 1700.0) / 3000.0 * 940.0);      // kâğıttaki kare: Tools/a9_bh_masa.py
	MeAt = U > 640.f && U < 1580.f && V > 70.f && V < 1010.f ? FVector2f(U, V) : FVector2f(-1.f, -1.f); MeWay = FVector2f(static_cast<float>(FMath::Cos(FMath::DegreesToRadians(Yaw))), static_cast<float>(FMath::Sin(FMath::DegreesToRadians(Yaw))));
}

void UA9MapTable::Job(const FVector* World)
{
	static FVector2f Home(-1.f, -1.f); FPin* P = const_cast<TArray<FPin>&>(Pins(true)).FindByPredicate([](const FPin& Q) { return Q.Id == TEXT("agir"); }); if (!P) { return; }
	if (Home.X < 0.f) { Home = P->At; } bJob = World != nullptr;
	P->At = World ? FVector2f(static_cast<float>(FMath::Clamp(640.0 + (World->X * 0.01 + 1150.0) / 3000.0 * 940.0, 650.0, 1570.0)), static_cast<float>(FMath::Clamp(70.0 + (World->Y * 0.01 + 1700.0) / 3000.0 * 940.0, 80.0, 1000.0))) : Home;
}

void UA9MapTable::Ring()
{
	if (!Pins(bSheet).IsValidIndex(Pin)) { return; } const FString& Id = Pins(bSheet)[Pin].Id; Tip = Pins(bSheet)[Pin].At + FVector2f(25.f, 0.f); TipFor = 1.3f; if (Rings.Contains(Id)) { Rings.Remove(Id); } else { Rings.Add(Id); }
}

void UA9MapTable::Open(int32 InPin, bool bInPad)
{
	if (!Pins(bSheet).Num()) { return; }
	Pin = Pins(bSheet).IsValidIndex(InPin) ? InPin : 0;
	Tip = Pins(bSheet)[Pin].At + FVector2f(26.f, 30.f);
	bOpen = true; bPad = bInPad; Shown = Since = TipFor = 0.f;
	if (bReal && bSheet) { SetVisibility(ESlateVisibility::HitTestInvisible); UE_LOG(LogA9Map, Display, TEXT("[A9] HARITA kagitta acildi, %d yuva"), Pins(bSheet).Num()); return; }
	Board = FImageUtils::ImportFileAsTexture2D(FPaths::ProjectContentDir() / (bSheet ? TEXT("Data/Media/harita_fl.img") : TEXT("Data/Media/harita.img")));
	if (!Board) { UE_LOG(LogA9Map, Error, TEXT("[A9] EKSIK RESIM: Data/Media/harita%s.img"), bSheet ? TEXT("_fl") : TEXT("")); }
	BoardBrush = FSlateBrush();
	BoardBrush.SetResourceObject(Board);
	BoardBrush.DrawAs = ESlateBrushDrawType::Image;
	BoardBrush.ImageSize = FVector2f(1920.f, 1080.f);
	if (bSheet && !Brass) { Brass = FImageUtils::ImportFileAsTexture2D(FPaths::ProjectContentDir() / TEXT("Data/Media/igne.img")); if (!Brass) { UE_LOG(LogA9Map, Error, TEXT("[A9] EKSIK RESIM: Data/Media/igne.img")); } }
	if (bSheet && Brass) { for (int32 i = 0; i < 12; ++i) { FSlateBrush& B = PinBrush[i]; B.SetResourceObject(Brass); B.DrawAs = ESlateBrushDrawType::Image; B.ImageSize = FVector2f(260.f, 220.f); const FVector2f A(static_cast<float>(i % 4) / 4.f, static_cast<float>(i / 4) / 3.f); B.SetUVRegion(FBox2f(A, A + FVector2f(0.25f, 1.f / 3.f))); } }
	SetVisibility(ESlateVisibility::HitTestInvisible);
	UE_LOG(LogA9Map, Display, TEXT("[A9] HARITA açıldı, %d yuva"), Pins(bSheet).Num());
}

void UA9MapTable::Close()
{
	bOpen = false;
	BoardBrush.SetResourceObject(nullptr);
	Board = nullptr;
	SetVisibility(ESlateVisibility::Collapsed);
}

bool UA9MapTable::Step(float X, float Y)
{
	const FVector2f Way(X, Y), From = Pins(bSheet)[Pin].At;
	int32 Best = -1;
	float Score = 1.0e9f;
	for (int32 i = 0; i < Pins(bSheet).Num(); ++i)
	{
		const FVector2f D = Pins(bSheet)[i].At - From;
		const float Along = FVector2f::DotProduct(D, Way), Off = FMath::Abs(D.X * Way.Y - D.Y * Way.X);
		if (i == Pin || Along < 8.f || Off > Along * 2.6f) { continue; }
		if (Along + Off * 1.4f < Score) { Score = Along + Off * 1.4f; Best = i; }
	}
	if (Best < 0) { return false; }
	Pin = Best; Since = 0.f; Tip = Pins(bSheet)[Pin].At + FVector2f(26.f, 30.f); TipFor = 0.f;
	return true;
}

bool UA9MapTable::Slide(float X, float Y)
{
	if (X == 0.f && Y == 0.f) { return false; }
	TipFor = 2.5f;
	Tip = FVector2f(FMath::Clamp(Tip.X + X, 130.f, 1790.f), FMath::Clamp(Tip.Y + Y, 45.f, 1035.f));
	int32 Best = Pin;
	float Near = 90.f;
	for (int32 i = 0; i < Pins(bSheet).Num(); ++i) { const float D = (Pins(bSheet)[i].At - Tip).Size(); if (D < Near) { Near = D; Best = i; } }
	if (Best == Pin) { return false; }
	Pin = Best; Since = 0.f;
	return true;
}

void UA9MapTable::NativeTick(const FGeometry& MyGeometry, float Dt)
{
	Super::NativeTick(MyGeometry, Dt);
	if (!bReal) { Beat(Dt); }
}

void UA9MapTable::Beat(float Dt)
{
	if (!bOpen) { return; }
	const float D = FMath::Min(Dt, 0.05f);
	Shown = FMath::Min(1.f, Shown + D * 2.2f); Since += D; TipFor -= D;
	InvalidateLayoutAndVolatility();
}

int32 UA9MapTable::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	if (!bOpen || !Pins(bSheet).IsValidIndex(Pin)) { return Layer; }
	const int32 Tongue = FMath::Clamp(A9Language::Interface(), 0, 2);
	const FVector2D Size = G.GetLocalSize();
	const float S = static_cast<float>(FMath::Min(Size.X / 1920.0, Size.Y / 1080.0)), Ease = 1.f - FMath::Pow(1.f - Shown, 3.f);
	const FVector2f O(static_cast<float>((Size.X - 1920.0 * S) * 0.5), static_cast<float>((Size.Y - 1080.0 * S) * 0.5 + (bReal ? 0.f : 1.f - Ease) * 40.f * S));
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	static const FSlateRoundedBoxBrush Round(FLinearColor::White);
	const TSharedRef<FSlateFontMeasure> M = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Geo = [&](float X, float Y, float W, float H) { return G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(S, FVector2f(O.X + X * S, O.Y + Y * S))); };
	auto Disc = [&](int32 L, float X, float Y, float R, const FLinearColor& C) { FSlateDrawElement::MakeBox(Out, Layer + L, Geo(X - R, Y - R, R * 2.f, R * 2.f), &Round, ESlateDrawEffect::None, C); };
	auto Line = [&](int32 L, const TArray<FVector2f>& P, float W, const FLinearColor& C) { FSlateDrawElement::MakeLines(Out, Layer + L, Geo(0.f, 0.f, 1920.f, 1080.f), P, ESlateDrawEffect::None, C, true, W * S); };
	auto Wide = [&](const FString& T, const FSlateFontInfo& F) { return static_cast<float>(M->Measure(T, F, 1.f).X); };
	auto Text = [&](const FString& T, const FSlateFontInfo& F, float X, float Y, const FLinearColor& C) { const FVector2D Z = M->Measure(T, F, 1.f); FSlateDrawElement::MakeText(Out, Layer + 9, Geo(X, Y, static_cast<float>(Z.X) + 4.f, static_cast<float>(Z.Y) + 2.f), T, F, ESlateDrawEffect::None, C); };
	auto Serif = [](float Px) { return A9Type::Font(A9Type::EFace::Serif, Px * 0.75); };
	auto Typed = [](float Px) { return A9Type::Font(A9Type::EFace::Typed, Px * 0.75); };
	if (!bReal) { FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(), White, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, Ease)); }
	if (Board && !bReal) { FSlateDrawElement::MakeBox(Out, Layer + 2, Geo(0.f, 0.f, 1920.f, 1080.f), &BoardBrush, ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, Ease)); }

	// Yer: yuvarlak başlı raptiye. Görev: küçük kırmızı bayrak. Seçilen yuvasından kalkar, gölgesi uzar.
	for (int32 i = 0; i < Pins(bSheet).Num(); ++i)
	{
		const FPin& P = Pins(bSheet)[i];
		const bool bHere = i == Pin;
		const float Up = bHere ? FMath::InterpEaseOut(0.f, 1.f, FMath::Min(Since * 5.f, 1.f), 2.f) : 0.f, X = P.At.X, Y = P.At.Y, Rise = 12.f * Up, Scale = 1.f + 0.35f * Up;
		if (bSheet && (Brass || bReal) && P.Art >= 0 && P.Art < 12)      // sahibin pirinç iğneleri: seçilen yuvasından kalkar, gölgesi uzar
		{
			const float Z = 0.37f * Scale, Yb = Y - Rise;
			if (Rings.Contains(P.Id)) { TArray<FVector2f> Hoop; for (int32 k = 0; k <= 40; ++k) { const float T = k * UE_TWO_PI / 38.f, Rr = 25.f + 1.6f * FMath::Sin(T * 2.f + X) + 0.05f * k; Hoop.Add(FVector2f(X + Rr * FMath::Cos(T), Y + Rr * 0.94f * FMath::Sin(T))); } Line(3, Hoop, 2.4f, MapInk(0xB0, 0x2A, 0x20, 0.85f * Ease)); }
			if (bReal) { Disc(3, X, Y, 5.f, FLinearColor(0.f, 0.f, 0.f, 0.10f * Ease)); Disc(3, X, Y, 2.6f, FLinearColor(0.f, 0.f, 0.f, 0.22f * Ease)); } else { Line(3, { FVector2f(X, Y), FVector2f(X + 30.f + 20.f * Up, Y + 15.f + 10.f * Up) }, 3.5f, FLinearColor(0.f, 0.f, 0.f, 0.18f * Ease)); }
			if (!bReal) { FSlateDrawElement::MakeBox(Out, Layer + (bHere ? 7 : 5), Geo(X - 100.f * Z, Yb - 212.f * Z, 260.f * Z, 220.f * Z), &PinBrush[P.Art], ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, Ease)); }
			if (!bHere) { FSlateFontInfo F = Typed(bReal ? 20.f : 15.f); if (bReal) { F.OutlineSettings = FFontOutlineSettings(3, MapInk(0xE8, 0xE4, 0xD8, 0.80f * Ease)); }      // yer adının çevresinde kâğıt rengi pay: altındaki çizgiler yazıyı bozmaz
			  const float Wt = Wide(P.Name[Tongue], F); const float Lx = P.Id == TEXT("bay3") ? X - Wt - 16.f : P.Id == TEXT("ramp") ? X + 16.f : X - Wt * 0.5f, Ly = P.Id == TEXT("bay3") ? Y - 34.f : P.Id == TEXT("ramp") ? Y - 78.f : Y + 9.f;      // yan yana üç iğne: yazılar üst üste binmez
				Text(P.Name[Tongue], F, Lx, Ly, MapInk(0x1E, 0x1B, 0x18, (bReal ? 0.96f : 0.80f) * Ease)); }
			continue;
		}
		if (P.Id == TEXT("deniz") || P.Id == TEXT("future")) { Disc(3, X, Y, 11.f, MapInk(0x9A, 0x78, 0x32, Ease)); Disc(4, X, Y, 6.5f, MapInk(0x1E, 0x18, 0x10, Ease)); }      // denizde maketin yuvası yok
		if (P.bMission)
		{
			const float Top = Y - (46.f + Rise) * Scale;
			Line(3, { FVector2f(X + 1.f, Y + 1.f), FVector2f(X + 34.f + 16.f * Up, Y + 22.f + 9.f * Up) }, 4.f, FLinearColor(0.f, 0.f, 0.f, 0.20f * Ease));
			Line(5, { FVector2f(X, Y), FVector2f(X, Top) }, 2.6f, MapInk(0x6E, 0x5A, 0x34, Ease));
			const float Fw = 30.f * Scale, Fh = 20.f * Scale;
			for (float k = 0.f; k <= Fh; k += 1.f) { const float Half = 1.f - FMath::Abs(k / Fh * 2.f - 1.f); Line(6, { FVector2f(X + 1.f, Top + k), FVector2f(X + 1.f + Fw * Half + 1.f, Top + k) }, 1.8f, bHere ? MapInk(0xC4, 0x2A, 0x20, Ease) : MapInk(0x9E, 0x3A, 0x32, 0.92f * Ease)); }
			Disc(6, X, Top - 1.f, 3.2f, MapInk(0xC9, 0xA2, 0x4C, Ease));
		}
		else
		{
			const float R = 11.f * Scale, Cy = Y - 7.f - Rise;
			Disc(3, X + 9.f + 9.f * Up, Y + 7.f + 7.f * Up, R * 1.15f, FLinearColor(0.f, 0.f, 0.f, 0.16f * Ease));
			Disc(5, X, Cy, R, bHere ? MapInk(0xB8, 0x8A, 0x30, Ease) : MapInk(0x4E, 0x4C, 0x48, Ease));
			Disc(6, X - R * 0.30f, Cy - R * 0.34f, R * 0.30f, FLinearColor(1.f, 1.f, 1.f, 0.55f * Ease));
		}
		if (!bHere)
		{
			const FSlateFontInfo F = Typed(17.f);
			const float W = Wide(P.Name[Tongue], F);
			Text(P.Name[Tongue], F, X - W * 0.5f, Y + 16.f, MapInk(0x3A, 0x36, 0x32, 0.72f * Ease));
		}
	}
	if (bSheet && MeAt.X > 0.f)      // buradasın: kalemle çizilmiş küçük ok, baktığın yöne
	{
		const FVector2f N(-MeWay.Y, MeWay.X), T = MeAt + MeWay * 15.f, L = MeAt - MeWay * 9.f + N * 9.f, R = MeAt - MeWay * 9.f - N * 9.f, B = MeAt - MeWay * 4.f; const float Beat = 0.75f + 0.25f * FMath::Sin(Since * 4.f);
		Line(8, { T, L, B, R, T }, 3.2f, MapInk(0xB0, 0x2A, 0x20, Ease * Beat)); Disc(8, MeAt.X, MeAt.Y, 2.6f, MapInk(0xB0, 0x2A, 0x20, Ease));
	}
	if (TipFor > 0.f && !bReal) { Line(8, { Tip, Tip + FVector2f(20.f, 26.f) }, 5.f, MapInk(0x2E, 0x2B, 0x28, Ease * FMath::Min(TipFor, 1.f))); Disc(8, Tip.X, Tip.Y, 2.2f, MapInk(0x14, 0x12, 0x10, Ease * FMath::Min(TipFor, 1.f))); }

	// Sol boşluk: seçilen yerin adı ve açıklaması, kurşun kalem karası.
	const FPin& P = Pins(bSheet)[Pin];
	const float X0 = 178.f, Max = 420.f, A = Ease * FMath::Min(Since * 4.f + 0.15f, 1.f);
	const FLinearColor Pencil = MapInk(0x26, 0x23, 0x20, 0.94f * A);
	Text(A9Language::T(P.bMission && bSheet && bJob && P.Id == TEXT("agir") ? TEXT("THE JOB WAITS HERE") : P.bMission ? TEXT("MISSION") : bSheet && P.Kind == TEXT('U') ? TEXT("BEYOND THIS SHEET") : TEXT("FREE ROAM")), Typed(20.f), X0, 300.f, P.bMission ? MapInk(0xB0, 0x2A, 0x20, A) : MapInk(0x26, 0x23, 0x20, 0.6f * A));
	float Px = 52.f, Y = 334.f;
	auto Wrap = [&](const FString& T, const FSlateFontInfo& F) { TArray<FString> Words, L; T.ParseIntoArray(Words, TEXT(" ")); FString Row; for (const FString& K : Words) { const FString Try = Row.IsEmpty() ? K : Row + TEXT(" ") + K; if (!Row.IsEmpty() && Wide(Try, F) > Max) { L.Add(Row); Row = K; } else { Row = Try; } } if (!Row.IsEmpty()) { L.Add(Row); } return L; };
	while (Px > 30.f && (Wrap(P.Name[Tongue], Serif(Px)).Num() > 2 || Wide(P.Name[Tongue], Serif(Px)) > Max * 1.9f)) { Px -= 2.f; }
	for (const FString& T : Wrap(P.Name[Tongue], Serif(Px))) { Text(T, Serif(Px), X0, Y, Pencil); Y += Px * 1.18f; }
	Line(9, { FVector2f(X0, Y + 12.f), FVector2f(X0 + 120.f, Y + 11.f) }, 1.6f, MapInk(0xB0, 0x2A, 0x20, 0.8f * A));
	Y += 34.f;
	for (const FString& T : Wrap(P.Text[Tongue], Serif(27.f))) { Text(T, Serif(27.f), X0, Y, MapInk(0x26, 0x23, 0x20, 0.86f * A)); Y += 36.f; }
	Y += 34.f;
	const FString Keys[2] = { FString(bPad ? TEXT("A") : TEXT("E")) + TEXT("   ") + A9Language::T(P.bMission && bSheet && bJob && P.Id == TEXT("agir") ? (Rings.Contains(P.Id) ? TEXT("Rub out the pencil mark") : TEXT("Mark it with the pencil")) : P.bMission ? TEXT("Start the mission") : bSheet && P.Kind == TEXT('Y') ? (Rings.Contains(P.Id) ? TEXT("Rub out the pencil mark") : TEXT("Mark it with the pencil")) : TEXT("Go there")), FString(bPad ? TEXT("B") : TEXT("Q")) + TEXT("   ") + A9Language::T(TEXT("Put the map away")) };
	for (const FString& K : Keys) { Text(K, Typed(21.f), X0, Y, MapInk(0x26, 0x23, 0x20, 0.78f * Ease)); Y += 32.f; }
	return Layer + 12;
}
