// A9ChaseHud.cpp

#include "Expedition/A9ChaseHud.h"

#include "Gamepad/A9PadGuide.h"
#include "Blueprint/WidgetLayoutLibrary.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Gamepad/A9Gamepad.h"
#include "Language/A9Language.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Subtitle.h"
#include "UI/A9Type.h"
#include "Semiotic/A9Semiotic.h"

void UA9ChaseHud::NativeTick(const FGeometry& G, float Dt)
{
	Super::NativeTick(G, Dt);
	Clock += Dt;
	Fade = FMath::FInterpTo(Fade, Info.bOn ? 1.f : 0.f, Dt, 5.f);
	Rush = FMath::FInterpTo(Rush, Info.bOn && Info.bHurry ? 1.f : 0.f, Dt, Info.bHurry ? 3.5f : 6.f);
	Lock = FMath::FInterpTo(Lock, Info.bLocked ? 1.f : 0.f, Dt, 6.f);
	Redraw();
}

int32 UA9ChaseHud::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const APlayerController* PC = GetOwningPlayer();
	if (Fade < 0.01f || !PC) { return Layer; }
	const FVector2D S = G.GetLocalSize();
	const double K = FMath::Max(0.6, S.Y / 1080.0);
	const FVector2D C = S * 0.5;
	const FLinearColor Blue(0.20f, 0.52f, 1.f), Pale(0.52f, 0.76f, 1.f), Ivory(0.90f, 0.89f, 0.84f), Amber = A9Semiotic::Linear(EA9State::Caution);
	auto Tint = [this](FLinearColor X, float A) { X.A = A * Fade; return X; };
	auto Lines = [&](const TArray<FVector2f>& P, const FLinearColor& X, double W) { FSlateDrawElement::MakeLines(Out, Layer + 2, G.ToPaintGeometry(), P, ESlateDrawEffect::None, X, true, static_cast<float>(W * K)); };
	// Her çizgi iki kez: geniş ve soluk mavi (ışıma), üstünde ince ve açık.
	auto Stroke = [&](const TArray<FVector2f>& P, const FLinearColor& X, float A, double W) { FSlateDrawElement::MakeLines(Out, Layer + 1, G.ToPaintGeometry(), P, ESlateDrawEffect::None, Tint(Blue, A * 0.22f), true, static_cast<float>(W * K * 4.5)); Lines(P, Tint(X, A), W); };
	auto Pt = [](const FVector2D& P) { return FVector2f(static_cast<float>(P.X), static_cast<float>(P.Y)); };
	auto Seg = [&](const FVector2D& A, const FVector2D& B, const FLinearColor& X, float Al, double W) { Stroke({ Pt(A), Pt(B) }, X, Al, W); };
	auto Ring = [&](const FVector2D& O, double R, double From, double To, const FLinearColor& X, float Al, double W) { TArray<FVector2f> P; const int32 N = FMath::Max(6, FMath::RoundToInt((To - From) / 9.0)); for (int32 i = 0; i <= N; ++i) { const double A = FMath::DegreesToRadians(From + (To - From) * i / N); P.Add(Pt(O + FVector2D(FMath::Cos(A), FMath::Sin(A)) * R)); } Stroke(P, X, Al, W); };
	const TSharedRef<FSlateFontMeasure> M = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	auto Text = [&](const FString& Raw, const FVector2D& At, int32 Size, const FLinearColor& X, float Al, double Align, const char* Face = "Light")
	{
		if (Raw.IsEmpty() || !A9Type::Words()) { return; }
		const FString T = A9Language::T(Raw);
		const FSlateFontInfo F = A9Type::Style(Face, FMath::Max(7, FMath::RoundToInt(Size * K)));
		const FVector2D B = M->Measure(T, F);
		const FVector2f P(static_cast<float>(At.X - B.X * Align), static_cast<float>(At.Y - B.Y * 0.5));
		// Parlak Dünya üstünde de okunsun: yazının altında yumuşak koyu şerit.
		for (int32 q = 0; q < 3; ++q) { const FVector2D Pad((14.0 - 4.0 * q) * K, (5.0 - 1.5 * q) * K); FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(FVector2f(B + Pad * 2.0), FSlateLayoutTransform(P - Pt(Pad))), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, Tint(FLinearColor(0.f, 0.015f, 0.045f), Al * 0.17f)); }
		FSlateDrawElement::MakeText(Out, Layer + 3, G.ToPaintGeometry(FVector2f(B), FSlateLayoutTransform(P + FVector2f(1.2f, 1.2f))), T, F, ESlateDrawEffect::None, Tint(FLinearColor(0.f, 0.02f, 0.06f), Al * 0.8f));
		FSlateDrawElement::MakeText(Out, Layer + 4, G.ToPaintGeometry(FVector2f(B), FSlateLayoutTransform(P)), T, F, ESlateDrawEffect::None, Tint(X, Al));
	};

	// ---- Hız çizgileri: yalnız acele ederken. Ortadan dışa akar, kenara doğru uzar.
	if (Rush > 0.02f)
	{
		for (int32 i = 0; i < 46; ++i)
		{
			const double H = FMath::Frac(FMath::Sin(i * 12.9898) * 43758.5453), H2 = FMath::Frac(FMath::Sin(i * 78.233) * 12543.123), A = H * UE_DOUBLE_TWO_PI;
			const double U = FMath::Frac(Clock * (0.7 + 0.9 * H2) + H2 * 7.0), E = U * U;
			const FVector2D D(FMath::Cos(A), FMath::Sin(A));
			const double R0 = S.Y * (0.26 + 0.80 * E), Len = S.Y * (0.02 + 0.16 * E);
			Lines({ Pt(C + D * R0), Pt(C + D * (R0 + Len)) }, Tint(H2 > 0.5 ? Pale : Blue, static_cast<float>(0.55 * Rush * FMath::Sin(U * UE_DOUBLE_PI))), 1.0 + 1.6 * E);
		}
	}

	// ---- Burun halkası
	FVector2D N;
	const bool bNose = UWidgetLayoutLibrary::ProjectWorldLocationToWidgetPosition(const_cast<APlayerController*>(PC), Info.Nose, N, false);
	if (bNose)
	{
		const double R = 13.0 * K;
		Ring(N, R, 0.0, 360.0, Pale, 0.85f, 1.5);
		Seg(N + FVector2D(R, 0), N + FVector2D(R * 2.3, 0), Pale, 0.85f, 1.5); Seg(N - FVector2D(R, 0), N - FVector2D(R * 2.3, 0), Pale, 0.85f, 1.5); Seg(N - FVector2D(0, R), N - FVector2D(0, R * 1.9), Pale, 0.85f, 1.5);
	}

	// ---- Hedef
	if (Info.bTarget)
	{
		FVector2D T;
		const FVector Cam = PC->PlayerCameraManager->GetCameraLocation(), Look = PC->PlayerCameraManager->GetCameraRotation().Vector(), To = Info.Target - Cam;
		const bool bFront = FVector::DotProduct(To, Look) > 0.0 && UWidgetLayoutLibrary::ProjectWorldLocationToWidgetPosition(const_cast<APlayerController*>(PC), Info.Target, T, false);
		const FVector2D Edge(S.X * 0.40, S.Y * 0.38);
		if (bFront && FMath::Abs(T.X - C.X) < S.X * 0.49 && FMath::Abs(T.Y - C.Y) < S.Y * 0.47)
		{
			const double Fov = FMath::DegreesToRadians(PC->PlayerCameraManager->GetFOVAngle() * 0.5), Px = Info.TargetRadius / FMath::Max(To.Size(), 1.0) / FMath::Tan(Fov) * S.X * 0.5;
			const double B = FMath::Clamp(Px, 22.0 * K, S.Y * 0.36) * (1.0 + 0.25 * (1.0 - Lock)), L = FMath::Clamp(B * 0.32, 9.0 * K, 34.0 * K);
			const FLinearColor X = Info.bDocking ? Ivory : Pale;
			for (const double Sx : { -1.0, 1.0 }) { for (const double Sy : { -1.0, 1.0 }) { const FVector2D P = T + FVector2D(Sx, Sy) * B; Stroke({ Pt(P - FVector2D(Sx * L, 0)), Pt(P), Pt(P - FVector2D(0, Sy * L)) }, X, 0.95f, 1.9); } }
			if (Info.bDocking) { Ring(T, B * 0.55, -90.0, -90.0 + 360.0 * FMath::Clamp(1.0 - Info.Range / FMath::Max(Info.RangeFull, 1.0), 0.0, 1.0), Pale, 0.8f, 2.2); }
			const FVector2D Tag = T + FVector2D(B + 16.0 * K, -B);
			Text(Info.Name, Tag + FVector2D(0, 8.0 * K), 13, Ivory, 0.95f, 0.0, "Regular");
			Text(Info.RangeText, Tag + FVector2D(0, 31.0 * K), 17, Pale, 1.f, 0.0);
			if (bNose && (T - N).Size() > 60.0 * K)
			{
				// Burundan hedefe kesikli iz: hangi yöne döneceğini gösterir.
				const FVector2D D = (T - N).GetSafeNormal();
				for (double q = 34.0 * K; q < (T - N).Size() - B - 8.0 * K; q += 16.0 * K) { Lines({ Pt(N + D * q), Pt(N + D * (q + 6.0 * K)) }, Tint(Pale, 0.45f), 1.4); }
			}
		}
		else
		{
			FVector2D D = FVector2D(FVector::DotProduct(To, PC->PlayerCameraManager->GetCameraRotation().Quaternion().GetRightVector()), -FVector::DotProduct(To, PC->PlayerCameraManager->GetCameraRotation().Quaternion().GetUpVector())).GetSafeNormal();
			if (D.IsNearlyZero()) { D = FVector2D(1, 0); }
			const FVector2D P = C + D * FMath::Min(Edge.X / FMath::Max(FMath::Abs(D.X), 0.001), Edge.Y / FMath::Max(FMath::Abs(D.Y), 0.001));
			const FVector2D Q(-D.Y, D.X);
			const double Beat = 1.0 + 0.15 * FMath::Sin(Clock * 6.0);
			for (int32 i = 0; i < 2; ++i) { const FVector2D O = P + D * (i * 13.0 * K * Beat); Stroke({ Pt(O - D * 12.0 * K + Q * 14.0 * K), Pt(O), Pt(O - D * 12.0 * K - Q * 14.0 * K) }, Amber, 0.95f, 2.4); }
			Text(Info.Name, P - D * 46.0 * K - FVector2D(0, 11.0 * K), 12, Ivory, 0.9f, 0.5, "Regular");
			Text(Info.RangeText, P - D * 46.0 * K + FVector2D(0, 11.0 * K), 14, Pale, 0.95f, 0.5);
		}
	}

	// ---- Yan ölçekler: solda hız, sağda uzaklık. Dışa kıvrık yay, içinde dolan çizgi.
	auto Scale = [&](double Side, double U, double WantU, const FString& Value, const TCHAR* Label)
	{
		const FVector2D O = C + FVector2D(-Side * S.Y * 0.16, 0.0);
		const double R = S.Y * 0.58, Half = 21.0;
		auto On = [&](double V, double Rad) { const double A = FMath::DegreesToRadians(Side > 0.0 ? Half - 2.0 * Half * V : 180.0 - Half + 2.0 * Half * V); return O + FVector2D(FMath::Cos(A), FMath::Sin(A)) * Rad; };
		auto Arc = [&](double A, double B, double Rad) { TArray<FVector2f> P; for (int32 i = 0; i <= 20; ++i) { P.Add(Pt(On(FMath::Lerp(A, B, i / 20.0), Rad))); } return P; };
		Lines(Arc(0.0, 1.0, R), Tint(Pale, 0.32f), 1.3);
		for (int32 i = 0; i <= 20; ++i) { const double V = i / 20.0; Lines({ Pt(On(V, R + 5.0 * K)), Pt(On(V, R + (i % 5 ? 11.0 : 18.0) * K)) }, Tint(Pale, i % 5 ? 0.30f : 0.6f), 1.2); }
		if (U > 0.005) { Stroke(Arc(0.0, FMath::Clamp(U, 0.0, 1.0), R - 6.0 * K), Pale, 0.95f, 3.4); }
		if (WantU >= 0.0) { const FVector2D P = On(FMath::Clamp(WantU, 0.0, 1.0), R - 14.0 * K), D = (O - P).GetSafeNormal(), Q(-D.Y, D.X); Stroke({ Pt(P), Pt(P + D * 13.0 * K + Q * 7.0 * K), Pt(P + D * 13.0 * K - Q * 7.0 * K), Pt(P) }, Ivory, 0.95f, 1.6); }
		const FVector2D At = On(0.0, R) + FVector2D(0.0, 30.0 * K);
		Text(Value, At, 20, Ivory, 1.f, 0.5);
		Text(Label, At + FVector2D(0.0, 25.0 * K), 10, Pale, 0.8f, 0.5, "Regular");
	};
	Scale(-1.0, Info.Speed / FMath::Max(Info.SpeedFull, 1e-6), Info.Want < 0.0 ? -1.0 : Info.Want / FMath::Max(Info.SpeedFull, 1e-6), Info.SpeedText, TEXT("SPEED"));
	if (Info.bTarget) { Scale(1.0, Info.Range / FMath::Max(Info.RangeFull, 1e-6), -1.0, Info.RangeText, TEXT("DISTANCE")); }
	if (!Info.Hint.IsEmpty() && A9Type::Words()) { A9Subs::Occupy(0.905); }
	Text(A9Gamepad::Prompt(UA9PadGuide::Gate(this, Info.Hint)), FVector2D(C.X, S.Y * 0.925), 14, Ivory, 1.f, 0.5, "Regular");
	if (!Info.Title.IsEmpty()) { Text(Info.Title, FVector2D(C.X, S.Y * 0.060), 13, Pale, 0.95f, 0.5, "Regular"); }
	if (!Info.Note.IsEmpty()) { Text(A9Gamepad::Prompt(Info.Note), FVector2D(C.X, S.Y * 0.060 + 26.0 * K), 15, Ivory, 0.9f, 0.5); }
	return Layer + 5;
}
