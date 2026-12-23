// A9RadioWidget.cpp

#include "Radio/A9RadioWidget.h"

#include "Gamepad/A9Gamepad.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "InputCoreTypes.h"
#include "Radio/A9RadioSubsystem.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

void UA9RadioWidget::NativeTick(const FGeometry& G, float Dt)
{
	Super::NativeTick(G, Dt);
	UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	if (!R) { return; }
	Time += Dt;
	Idle += Dt;
	// Makaralar yalnız bir şey çalarken döner; dururken yavaşlayarak kalır.
	const bool bPlaying = R->IsOn() && (R->NowPlaying() || R->IsStreaming()) && R->Current().Kind != EA9RadioKind::World;
	Speed = FMath::FInterpTo(Speed, bPlaying ? 1.f : 0.f, Dt, bPlaying ? 5.f : 2.5f);
	Turn = FMath::Fmod(Turn + Speed * Dt * 110.f, 360.f);
	Glow = FMath::FInterpTo(Glow, R->IsOn() ? 1.f : 0.f, Dt, 6.f);
	if (Idle > 6.f) { R->TogglePanel(); return; }   // dokunulmazsa kendiliğinden kaybolur
	Invalidate(EInvalidateWidgetReason::Paint);
}

FReply UA9RadioWidget::NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E)
{
	UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	if (!R) { return FReply::Handled(); }
	const FKey K = E.GetKey();
	bPad = K.IsGamepadKey();
	Idle = 0.f;
	bTouched = true;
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
	// Tek satır: iki makara, parça, istasyon, ses. Sağ altta, manzarayı kapatmaz.
	const FVector2D S = G.GetLocalSize();
	const float K = FMath::Max(0.6f, static_cast<float>(S.Y / 1080.0));
	const float Fade = FMath::Clamp(FMath::Min(Time / 0.25f, (6.f - Idle) / 0.8f), 0.f, 1.f);
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FA9RadioStation& Q = R->Current();
	const FA9RadioTrack* Tr = R->NowPlaying();
	const bool bOn = R->IsOn(), bWorld = Q.Kind == EA9RadioKind::World, bLost = Q.Kind == EA9RadioKind::Period && R->Link().Quality < 0.05f;
	auto Faded = [Fade](FLinearColor C) { C.A *= Fade; return C; };
	// Her kasetin kendi rengi: film müziği krem, klasik mavi, 1969 programı turuncu, dünya istasyonu gri.
	const FLinearColor Tape = Q.Kind == EA9RadioKind::Live || Q.Kind == EA9RadioKind::Files ? FLinearColor(0.34f, 0.62f, 0.36f) : Q.Kind == EA9RadioKind::Local ? FLinearColor(0.80f, 0.74f, 0.60f) : (Q.Kind == EA9RadioKind::Concert ? FLinearColor(0.30f, 0.46f, 0.74f) : (Q.Kind == EA9RadioKind::Period ? FLinearColor(0.90f, 0.40f, 0.10f) : FLinearColor(0.36f, 0.36f, 0.35f)));
	const FLinearColor Ivory(0.86f, 0.84f, 0.78f), Dim(0.46f, 0.45f, 0.42f);

	FString Main, Side;
	if (!bTouched && Time < 3.f) { Main = A9Gamepad::Names(bPad || A9Gamepad::IsPadActive() ? TEXT("D-pad  tape and volume     A  on or off") : TEXT("Arrows  tape and volume     Enter  on or off")); }
	else if (!bOn) { Main = Q.Name; Side = TEXT("off"); }
	else if (bWorld) { Main = Q.Name; Side = Q.Site[0] ? TEXT("no license to play.  O  opens its website") : TEXT("no license to play"); }
	else if (Q.Kind == EA9RadioKind::Live) { Main = Q.Name; Side = R->StreamNote(); }
	else if (bLost) { Main = Q.Name; Side = TEXT("no signal"); }
	else { Main = Tr ? FString(Tr->Title) : FString(Q.Name); Side = Tr ? FString(Tr->Who) : FString(); }

	const FSlateFontInfo Fa = FCoreStyle::GetDefaultFontStyle("Regular", FMath::Max(8, FMath::RoundToInt(13 * K))), Fb = FCoreStyle::GetDefaultFontStyle("Light", FMath::Max(8, FMath::RoundToInt(12 * K)));
	const FVector2D Ma = Measure->Measure(Main, Fa), Mb = Measure->Measure(Side, Fb);
	const double H = 38.0 * K, Reel = 11.0 * K, Vol = 60.0 * K, Gap = 14.0 * K;
	const double W = Gap + Reel * 4.0 + 8.0 * K + Gap + Ma.X + (Side.IsEmpty() ? 0.0 : Gap + Mb.X) + Gap * 1.4 + Vol + Gap;
	const double X0 = S.X - W - 40.0 * K, Y0 = S.Y - H - 40.0 * K, Cy = Y0 + H * 0.5;
	auto Box = [&](double X, double Y, double Bw, double Bh, const FLinearColor& C, int32 Z) { FSlateDrawElement::MakeBox(Out, Layer + Z, G.ToPaintGeometry(FVector2f(Bw, Bh), FSlateLayoutTransform(FVector2f(X, Y))), White, ESlateDrawEffect::None, Faded(C)); };
	auto Ring = [&](double Cx, double Rad, const FLinearColor& C, float Thick) { TArray<FVector2f> P; for (int32 i = 0; i <= 28; ++i) { const float A = 2.f * PI * i / 28.f; P.Emplace(Cx + Rad * FMath::Cos(A), Cy + Rad * FMath::Sin(A)); } FSlateDrawElement::MakeLines(Out, Layer + 3, G.ToPaintGeometry(), P, ESlateDrawEffect::None, Faded(C), true, Thick * K); };
	Box(X0, Y0, W, H, FLinearColor(0.008f, 0.008f, 0.008f, 0.72f), 1);
	const FLinearColor Lit = Tape * FMath::Lerp(0.40f, 1.f, Glow);
	for (int32 r = 0; r < 2; ++r)
	{
		const double Cx = X0 + Gap + Reel + r * (Reel * 2.0 + 8.0 * K);
		Ring(Cx, Reel, Lit.CopyWithNewOpacity(1.f), 1.8f);
		Ring(Cx, Reel * 0.34, Lit.CopyWithNewOpacity(1.f), 1.4f);
		for (int32 i = 0; i < 3; ++i)
		{
			const float A = FMath::DegreesToRadians(Turn + r * 37.f + i * 120.f);
			FSlateDrawElement::MakeLines(Out, Layer + 3, G.ToPaintGeometry(), TArray<FVector2f>{ FVector2f(Cx + Reel * 0.40 * FMath::Cos(A), Cy + Reel * 0.40 * FMath::Sin(A)), FVector2f(Cx + Reel * 0.80 * FMath::Cos(A), Cy + Reel * 0.80 * FMath::Sin(A)) }, ESlateDrawEffect::None, Faded(Lit.CopyWithNewOpacity(1.f)), true, 2.2f * K);
		}
	}
	double X = X0 + Gap + Reel * 4.0 + 8.0 * K + Gap;
	auto Text = [&](const FString& T, const FSlateFontInfo& F, const FVector2D& M, const FLinearColor& C) { FSlateDrawElement::MakeText(Out, Layer + 4, G.ToPaintGeometry(FVector2f(M.X, M.Y), FSlateLayoutTransform(FVector2f(X, Cy - M.Y * 0.5))), T, F, ESlateDrawEffect::None, Faded(C)); };
	Text(Main, Fa, Ma, bOn && !bLost ? Ivory : Dim);
	X += Ma.X;
	if (!Side.IsEmpty()) { X += Gap; Text(Side, Fb, Mb, Dim); X += Mb.X; }
	X += Gap * 1.4;
	Box(X, Cy - 1.0 * K, Vol, 2.0 * K, Dim * 0.6f, 2);
	Box(X, Cy - 1.0 * K, Vol * R->GetLevel(0) / 10.0, 2.0 * K, Lit.CopyWithNewOpacity(1.f), 3);
	return Layer + 5;
}
