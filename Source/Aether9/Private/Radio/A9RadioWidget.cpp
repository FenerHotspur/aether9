// A9RadioWidget.cpp

#include "Radio/A9RadioWidget.h"

#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "InputCoreTypes.h"
#include "Radio/A9RadioSubsystem.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

void UA9RadioWidget::NativeTick(const FGeometry& G, float Dt)
{
	Super::NativeTick(G, Dt);
	const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	if (!R) { return; }
	Time += Dt;
	const TArray<int32> V = R->Visible();
	const float Want = V.Num() > 1 ? static_cast<float>(FMath::Max(V.Find(R->GetStation()), 0)) / (V.Num() - 1) : 0.f;
	Dial = FMath::FInterpTo(Dial, Want, Dt, 7.f);
	const float Q = R->Current().Kind == EA9RadioKind::World ? 0.f : (R->Current().Kind == EA9RadioKind::Period ? R->Link().Quality : 1.f);
	Meter = FMath::FInterpTo(Meter, R->IsOn() ? Q * (0.96f + 0.04f * FMath::Sin(Time * 5.f)) : 0.f, Dt, 4.f);
	Needle = FMath::FInterpTo(Needle, R->IsOn() ? FMath::Clamp(R->GetHeard() * 1.6f, 0.f, 1.f) * (0.72f + 0.16f * FMath::Sin(Time * 9.1f) + 0.12f * FMath::Sin(Time * 5.3f + 1.f)) : 0.f, Dt, 12.f);
	Invalidate(EInvalidateWidgetReason::Paint);
}

FReply UA9RadioWidget::NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E)
{
	UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	if (!R) { return FReply::Handled(); }
	const FKey K = E.GetKey();
	bPad = K.IsGamepadKey();
	auto Is = [&K](std::initializer_list<FKey> L) { for (const FKey& X : L) { if (K == X) { return true; } } return false; };
	if (Is({ EKeys::J, EKeys::Escape, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right }) && !E.IsRepeat()) { R->TogglePanel(); }
	else if (Is({ EKeys::Left, EKeys::A, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left })) { R->Tune(-1); }
	else if (Is({ EKeys::Right, EKeys::D, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right })) { R->Tune(1); }
	else if (Is({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up })) { R->StepLevel(0, 1); }
	else if (Is({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down })) { R->StepLevel(0, -1); }
	else if (E.IsRepeat()) { return FReply::Handled(); }
	else if (Is({ EKeys::Enter, EKeys::SpaceBar, EKeys::U, EKeys::Gamepad_FaceButton_Bottom })) { R->SetOn(!R->IsOn()); }
	else if (Is({ EKeys::N, EKeys::Gamepad_RightShoulder })) { R->NextTrack(1); }
	else if (Is({ EKeys::Gamepad_LeftShoulder })) { R->NextTrack(-1); }
	else if (Is({ EKeys::F, EKeys::Gamepad_FaceButton_Left })) { R->ToggleFavorite(); }
	else if (Is({ EKeys::H, EKeys::Gamepad_FaceButton_Top })) { R->bHistorical = !R->bHistorical; R->SaveSettings(); if (!R->Visible().Contains(R->GetStation())) { R->SetStation(0); } }
	else if (K == EKeys::O) { R->OpenSite(); }
	else
	{
		const FKey Num[5] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five };
		for (int32 i = 0; i < 5; ++i) { if (K == Num[i]) { if (E.IsShiftDown()) { R->StorePreset(i); } else { R->RecallPreset(i); } } }
	}
	return FReply::Handled();
}

int32 UA9RadioWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	if (!R) { return Layer; }
	const FVector2D S = G.GetLocalSize();
	const float K = FMath::Max(0.5f, static_cast<float>(S.Y / 1080.0));
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FLinearColor Ink(0.045f, 0.047f, 0.040f), Cream(0.62f, 0.57f, 0.45f), Olive(0.085f, 0.095f, 0.062f), Edge(0.20f, 0.21f, 0.16f), Amber(1.f, 0.52f, 0.14f), Dim(0.42f, 0.40f, 0.33f), Lamp(0.95f, 0.72f, 0.36f), Red(0.75f, 0.10f, 0.04f);
	const double W = 1180.0 * K, H = 430.0 * K, L = (S.X - W) * 0.5, T = S.Y - H - 64.0 * K;
	auto Box = [&](double X, double Y, double Bw, double Bh, const FLinearColor& C, int32 Z = 1) { FSlateDrawElement::MakeBox(Out, Layer + Z, G.ToPaintGeometry(FVector2f(Bw, Bh), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, C); };
	auto Line = [&](const TArray<FVector2f>& P, const FLinearColor& C, float Thick, int32 Z = 3) { FSlateDrawElement::MakeLines(Out, Layer + Z, G.ToPaintGeometry(), P, ESlateDrawEffect::None, C, true, Thick * K); };
	auto Arc = [&](double Cx, double Cy, double Rad, float A0, float A1, const FLinearColor& C, float Thick, int32 Z = 3) { TArray<FVector2f> P; for (int32 i = 0; i <= 28; ++i) { const float A = FMath::DegreesToRadians(FMath::Lerp(A0, A1, i / 28.f)); P.Emplace(Cx + Rad * FMath::Cos(A), Cy - Rad * FMath::Sin(A)); } Line(P, C, Thick, Z); };
	auto Text = [&](const FString& Str, int32 Size, double X, double Y, const FLinearColor& C, int32 Align = 0, const TCHAR* Face = TEXT("Regular"), double Max = 0.0)
	{
		if (Str.IsEmpty()) { return; }
		FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(Face, FMath::Max(7, FMath::RoundToInt(Size * K)));
		FVector2D M = Measure->Measure(Str, F);
		if (Max > 0.0 && M.X > Max) { F.Size = FMath::Max(7, static_cast<int32>(F.Size * Max / M.X)); M = Measure->Measure(Str, F); }
		X -= Align == 1 ? M.X * 0.5 : (Align == 2 ? M.X : 0.0);
		FSlateDrawElement::MakeText(Out, Layer + 5, G.ToPaintGeometry(FVector2f(M.X, M.Y), FSlateLayoutTransform(FVector2f(X, Y))), Str, F, ESlateDrawEffect::None, C);
	};

	const FA9RadioStation& Q = R->Current();
	const FA9RadioTrack* Tr = R->NowPlaying();
	const bool bOn = R->IsOn(), bWorld = Q.Kind == EA9RadioKind::World;
	// Gövde: zeytin boyalı sac, ince açık kenar, dört vida.
	Box(L - 3 * K, T - 3 * K, W + 6 * K, H + 6 * K, FLinearColor(0.f, 0.f, 0.f, 0.6f), 0);
	Box(L, T, W, H, Edge);
	Box(L + 2 * K, T + 2 * K, W - 4 * K, H - 4 * K, Olive, 2);
	for (int32 i = 0; i < 4; ++i) { const double X = L + (i % 2 ? W - 18 * K : 18 * K), Y = T + (i / 2 ? H - 18 * K : 18 * K); Arc(X, Y, 5 * K, 0, 360, Cream * 0.55f, 2.f); Line({ FVector2f(X - 3 * K, Y - 3 * K), FVector2f(X + 3 * K, Y + 3 * K) }, Ink, 1.5f); }
	Text(TEXT("AETHER9"), 17, L + 44 * K, T + 16 * K, Cream, 0, TEXT("Bold"));
	Text(TEXT("WORLD RADIO"), 17, L + 150 * K, T + 16 * K, Cream);
	Text(R->IsHistoricalNow() ? TEXT("HISTORICAL  1957 TO 1969") : TEXT("MODERN"), 11, L + W - 44 * K, T + 21 * K, Dim, 2);

	// Kadran: aydınlatılmış cam, istasyon çizgileri, kırmızı ibre.
	const double Dx = L + 44 * K, Dw = W - 88 * K, Dy = T + 52 * K, Dh = 86 * K;
	Box(Dx, Dy, Dw, Dh, Ink, 2);
	Box(Dx + 2 * K, Dy + 2 * K, Dw - 4 * K, Dh - 4 * K, bOn ? FLinearColor(0.20f, 0.125f, 0.045f) : FLinearColor(0.035f, 0.032f, 0.026f), 3);
	const FLinearColor Mark = bOn ? Lamp : Dim * 0.7f;
	const TArray<int32> V = R->Visible();
	const double X0 = Dx + 52 * K, Xw = Dw - 104 * K;
	for (int32 i = 0; i <= 78; ++i) { const double X = X0 + Xw * i / 78.0; const float Hh = i % 6 ? 6.f : 12.f; Line({ FVector2f(X, Dy + Dh - 10 * K), FVector2f(X, Dy + Dh - (10 + Hh) * K) }, Mark * 0.5f, 1.f, 4); }
	for (int32 i = 0; i < V.Num(); ++i)
	{
		const double X = X0 + Xw * (V.Num() > 1 ? static_cast<double>(i) / (V.Num() - 1) : 0.0);
		const FA9RadioStation& St = A9Radio::Stations()[V[i]];
		Text(St.Band, 11, X, Dy + 12 * K, V[i] == R->GetStation() ? Mark : Mark * 0.6f, 1, V[i] == R->GetStation() ? TEXT("Bold") : TEXT("Regular"));
		if (R->IsFavorite(V[i])) { Text(TEXT("*"), 15, X, Dy + 30 * K, bOn ? Amber : Dim, 1, TEXT("Bold")); }
		Line({ FVector2f(X, Dy + Dh - 10 * K), FVector2f(X, Dy + Dh - 32 * K) }, Mark, 2.f, 4);
	}
	{ const double X = X0 + Xw * Dial; Box(X - 1.5 * K, Dy + 3 * K, 3 * K, Dh - 6 * K, Red, 6); }

	// Yazı penceresi.
	const double Ty = Dy + Dh + 18 * K, Tw = 600 * K, Th = 176 * K;
	Box(Dx, Ty, Tw, Th, Ink, 2);
	Box(Dx + 2 * K, Ty + 2 * K, Tw - 4 * K, Th - 4 * K, FLinearColor(0.010f, 0.009f, 0.006f), 3);
	const FLinearColor Glow = bOn ? Amber : Amber * 0.32f;
	Text(Q.Name, 23, Dx + 20 * K, Ty + 12 * K, Glow, 0, TEXT("Bold"), 400 * K);
	Text(Q.Country, 14, Dx + Tw - 20 * K, Ty + 20 * K, Glow * 0.75f, 2);
	Text(R->Status(), 14, Dx + 20 * K, Ty + 50 * K, bWorld ? FLinearColor(0.85f, 0.25f, 0.10f) : Glow * 0.85f);
	if (Tr)
	{
		Text(Tr->Title, 17, Dx + 20 * K, Ty + 82 * K, Glow, 0, TEXT("Regular"), Tw - 40 * K);
		Text(Tr->Who, 13, Dx + 20 * K, Ty + 110 * K, Glow * 0.65f);
		Text(Tr->Moment, 11, Dx + Tw - 20 * K, Ty + 113 * K, Glow * 0.5f, 2);
	}
	else if (bWorld)
	{
		Text(Q.About, 14, Dx + 20 * K, Ty + 82 * K, Amber * 0.75f, 0, TEXT("Regular"), Tw - 40 * K);
		Text(Q.Site[0] ? TEXT("The station has not given permission to play here. Press O for its own website") : TEXT("The station has not given permission to play here"), 12, Dx + 20 * K, Ty + 110 * K, Amber * 0.5f, 0, TEXT("Regular"), Tw - 40 * K);
	}
	else { Text(Q.About, 14, Dx + 20 * K, Ty + 82 * K, Glow * 0.65f, 0, TEXT("Regular"), Tw - 40 * K); }
	Text(FString::Printf(TEXT("%s   %.0f %%"), *R->Link().Route.ToUpper(), R->Link().Quality * 100.f), 11, Dx + 20 * K, Ty + Th - 30 * K, Glow * 0.5f, 0, TEXT("Regular"), Tw - 40 * K);

	// İki ibreli gösterge.
	auto Gauge = [&](double X, const TCHAR* Name, float Val)
	{
		const double Gw = 142 * K, Gh = 104 * K, Cx = X + Gw * 0.5, Cy = Ty + Gh - 12 * K;
		Box(X, Ty, Gw, Gh, Ink, 2);
		Box(X + 2 * K, Ty + 2 * K, Gw - 4 * K, Gh - 4 * K, bOn ? FLinearColor(0.55f, 0.42f, 0.22f) : FLinearColor(0.16f, 0.145f, 0.11f), 3);
		Arc(Cx, Cy, 68 * K, 140, 40, Ink, 1.6f, 4);
		Arc(Cx, Cy, 68 * K, 58, 40, Red, 4.f, 4);
		for (int32 i = 0; i <= 10; ++i) { const float A = FMath::DegreesToRadians(140.f - 10.f * i); const float In = i % 5 ? 62.f : 57.f; Line({ FVector2f(Cx + In * K * FMath::Cos(A), Cy - In * K * FMath::Sin(A)), FVector2f(Cx + 68 * K * FMath::Cos(A), Cy - 68 * K * FMath::Sin(A)) }, Ink, 1.4f, 4); }
		const float A = FMath::DegreesToRadians(140.f - 100.f * FMath::Clamp(Val, 0.f, 1.f));
		Line({ FVector2f(Cx, Cy), FVector2f(Cx + 64 * K * FMath::Cos(A), Cy - 64 * K * FMath::Sin(A)) }, Ink, 2.4f, 6);
		Text(Name, 10, Cx, Ty + 62 * K, Ink, 1, TEXT("Bold"));
	};
	const double Gx = Dx + Tw + 22 * K;
	Gauge(Gx, TEXT("SIGNAL"), Meter);
	Gauge(Gx + 156 * K, TEXT("LEVEL"), Needle);
	// Ses düğmesi.
	{
		const double Cx = Gx + 390 * K, Cy = Ty + 48 * K;
		for (int32 i = 0; i <= 10; ++i) { const float A = FMath::DegreesToRadians(225.f - 27.f * i); Line({ FVector2f(Cx + 45 * K * FMath::Cos(A), Cy - 45 * K * FMath::Sin(A)), FVector2f(Cx + 52 * K * FMath::Cos(A), Cy - 52 * K * FMath::Sin(A)) }, i <= R->GetLevel(0) ? Cream : Dim * 0.6f, 2.f); }
		for (int32 r = 1; r <= 19; ++r) { Arc(Cx, Cy, 2.0 * r * K, 0, 360, r > 16 ? Ink * 1.6f : Ink, 3.2f, 3); }
		const float A = FMath::DegreesToRadians(225.f - 27.f * R->GetLevel(0));
		Line({ FVector2f(Cx + 14 * K * FMath::Cos(A), Cy - 14 * K * FMath::Sin(A)), FVector2f(Cx + 35 * K * FMath::Cos(A), Cy - 35 * K * FMath::Sin(A)) }, Cream, 3.5f, 6);
		Text(TEXT("VOLUME"), 10, Cx, Cy + 58 * K, Dim, 1);
	}
	// Hazır tuşları.
	for (int32 i = 0; i < 5; ++i)
	{
		const double X = Gx + i * 91 * K, Y = Ty + 128 * K;
		const int32 St = R->GetPresets().IsValidIndex(i) ? A9Radio::Find(R->GetPresets()[i]) : INDEX_NONE;
		const bool bSel = St != INDEX_NONE && St == R->GetStation();
		Box(X, Y, 82 * K, 48 * K, Ink, 2);
		Box(X + 2 * K, Y + (bSel ? 5 : 2) * K, 78 * K, (bSel ? 41 : 42) * K, bSel ? Cream : Cream * 0.62f, 3);
		Text(FString::FromInt(i + 1), 13, X + 41 * K, Y + 6 * K, Ink, 1, TEXT("Bold"));
		Text(St != INDEX_NONE ? A9Radio::Stations()[St].Band : TEXT("EMPTY"), 9, X + 41 * K, Y + 27 * K, Ink, 1);
	}
	const FString Foot = bPad ? FString(TEXT("A  On / Off      D-pad  Tune, Volume      RB  Next piece      X  Favorite      Y  Era      B  Close"))
		: FString(TEXT("ENTER  On / Off      ARROWS  Tune, Volume      N  Next piece      F  Favorite      1-5  Presets, SHIFT to store      H  Era      J  Close"));
	Text(Foot, 12, L + W * 0.5, T + H - 40 * K, Dim, 1);
	return Layer + 6;
}
