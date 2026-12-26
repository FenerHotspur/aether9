// A9Tablet.cpp

#include "UI/A9Tablet.h"

#include "Player/AstronautPawn.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Gamepad/A9Gamepad.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Mission/A9MissionProgram.h"
#include "Navigation/A9NavigationSubsystem.h"
#include "Operations/A9Operations.h"
#include "Photo/A9PhotoSubsystem.h"
#include "Radio/A9RadioSubsystem.h"
#include "Rendering/DrawElements.h"
#include "Semiotic/A9Semiotic.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Type.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Tablet, Log, All);

namespace
{
	// Resimdeki yerler, 0-1 (Tools/a9_tablet_uret.py yazar): cam, üç lamba, üç sayfa tuşu.
	constexpr double ArtW = 1540.0, ArtH = 2100.0, GlassL = 0.1974, GlassR = 0.8299, GlassT = 0.1010, GlassB = 0.3814;
	constexpr double LampX[3] = { 0.2279, 0.3019, 0.3779 }, LampY = 0.4886, LampW = 104.0 / ArtW, LampH = 84.0 / ArtH;
	constexpr double KeyX[3] = { 0.2237, 0.3032, 0.3824 }, KeyY = 0.5455;
	/** Rakam tuşları, ENTR ve CLR (gövde resminden ölçüldü). */
	constexpr double PadX[12] = { 0.5810, 0.5810, 0.6630, 0.7450, 0.5810, 0.6630, 0.7450, 0.5810, 0.6630, 0.7450, 0.4736, 0.4736 };
	constexpr double PadY[12] = { 0.6614, 0.6014, 0.6014, 0.6014, 0.5405, 0.5405, 0.5405, 0.4824, 0.4824, 0.4824, 0.6014, 0.6614 };
	/** Yedi parçalı hane: üst, sağ üst, sağ alt, alt, sol alt, sol üst, orta. */
	int32 Segments(TCHAR C)
	{
		static const int32 D[10] = { 63, 6, 91, 79, 102, 109, 125, 7, 127, 111 };
		return C >= TEXT('0') && C <= TEXT('9') ? D[C - TEXT('0')] : (C == TEXT('-') ? 64 : 0);
	}
}

// ---------------------------------------------------------------------------
// Çizim
// ---------------------------------------------------------------------------

int32 UA9TabletWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const UA9TabletSubsystem* T = Owner.Get();
	if (!T) { return Layer; }
	using A9Type::EFace;
	using A9Type::Font;
	FA9Pen P(Out, G, Layer);
	const double K = P.K;
	auto Tr = [](const TCHAR* X) { return A9Language::T(X); };
	if (!bHeld)
	{
		if (Hint < 0.01f) { return Layer; }
		P.Alpha = Hint * 0.9f;
		// Simge: küçük tablet, yanında tuşu. Söz yok.
		const FString Key = (A9Gamepad::IsPadActive() ? A9Gamepad::Names(TEXT("View")) : FString(TEXT("TAB"))) + TEXT(":");
		const double Kw = P.PromptWidth(Key, 13.0), X = P.S.X - 64.0 * K - Kw, Y = P.S.Y - 86.0 * K, Ix = X - 48.0 * K, Iw = 36.0 * K, Ih = 26.0 * K;
		P.Prompt(Key, X + Kw * 0.5, Y, 13.0, FA9Pen::Ivory, FA9Pen::Ivory);
		auto Frame = [&](double Fx, double Fy, double Fw, double Fh, double Wd) { P.Line({ FVector2D(Fx, Fy), FVector2D(Fx + Fw, Fy), FVector2D(Fx + Fw, Fy + Fh), FVector2D(Fx, Fy + Fh), FVector2D(Fx, Fy) }, FA9Pen::Ivory, Wd); };
		Frame(Ix, Y - 2.0 * K, Iw, Ih, 1.6);
		Frame(Ix + 4.0 * K, Y + 2.0 * K, Iw - 14.0 * K, Ih - 8.0 * K, 1.0);
		const FVector2D D(Ix + 15.0 * K, Y + 11.0 * K);
		P.Line({ D + FVector2D(0, -4.0 * K), D + FVector2D(4.0 * K, 0), D + FVector2D(0, 4.0 * K), D + FVector2D(-4.0 * K, 0), D + FVector2D(0, -4.0 * K) }, FA9Pen::Amber, 1.8);
		return Layer + 4;
	}

	// Önce bütünüyle aşağıdan gelir, sonra yüze yaklaşır: cam ve sayfa tuşları okunacak boya gelir. Elde çok hafif oynar.
	const double E = FMath::InterpEaseOut(0.0, 1.0, FMath::Clamp(Open / 0.6, 0.0, 1.0), 3.f), Z = FMath::InterpEaseInOut(0.0, 1.0, FMath::Clamp((Open - 0.35) / 0.65, 0.0, 1.0), 2.4f);
	P.Alpha = static_cast<float>(FMath::Min(1.0, E * 1.6));
	P.Box(0, 0, P.S.X, P.S.Y, FLinearColor(0.f, 0.f, 0.f, 0.34f));
	const double Zoom = FMath::Lerp(0.49, 0.90, Z) * P.S.Y / 1080.0, W = ArtW * Zoom, H = ArtH * Zoom;
	// Tam piksele oturur: yazı kayarken titremesin.
	const double X0 = FMath::RoundToDouble((P.S.X - W) * 0.5 + FMath::PerlinNoise1D(Clock * 0.21f) * 5.0 * K), Y0 = FMath::RoundToDouble(FMath::Lerp((P.S.Y - H) * 0.5, FMath::Lerp(-34.0, -172.0, FMath::SmoothStep(0.f, 1.f, Low)) * K, Z) + (1.0 - E) * P.S.Y * 1.0 + FMath::PerlinNoise1D(Clock * 0.27f + 9.f) * 6.0 * K);
	auto Image = [&](const FSlateBrush& B, double X, double Y, double Ww, double Hh, float A, int32 Up)
	{
		FSlateDrawElement::MakeBox(Out, Layer + Up, G.ToPaintGeometry(FVector2f(static_cast<float>(Ww), static_cast<float>(Hh)), FSlateLayoutTransform(FVector2f(static_cast<float>(X), static_cast<float>(Y)))), &B, ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, A * P.Alpha));
	};
	if (Body) { Image(BodyBrush, X0, Y0, W, H, 1.f, 1); } else { P.Box(X0 + W * 0.04, Y0 + H * 0.02, W * 0.92, H * 0.94, FLinearColor(0.55f, 0.52f, 0.42f), 1); }

	// ---- Gerçek durum: yalnız pilotun içinde oturduğu geminin değerleri; başka yerde uydurma sayı yok.
	const APlayerController* PC = GetOwningPlayer();
	const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	const ASpacecraftActor* Craft = Pawn ? Cast<ASpacecraftActor>(Pawn->GetAttachParentActor()) : nullptr;
	const UShipSystemsComponent* Sys = Craft ? Craft->FindComponentByClass<UShipSystemsComponent>() : nullptr;
	const UGuidanceComputerComponent* Agc = Craft ? Craft->FindComponentByClass<UGuidanceComputerComponent>() : nullptr;
	const UA9NavigationSubsystem* NavS = Craft && GetWorld() ? GetWorld()->GetSubsystem<UA9NavigationSubsystem>() : nullptr;
	const FA9NavState* Nav = NavS && NavS->GetState().Target != EA9NavTarget::None ? &NavS->GetState() : nullptr;
	auto Level = [](float V) { return V < 0.08f ? EA9State::Critical : (V < 0.20f ? EA9State::Caution : EA9State::Normal); };
	EA9State Worst = EA9State::Normal;
	if (Sys)
	{
		const FShipSystemsState& Q = Sys->GetState();
		auto Add = [&Worst](EA9State X) { if (X == EA9State::Critical || (X == EA9State::Caution && Worst == EA9State::Normal)) { Worst = X; } };
		Add(Level(Q.MainFuelFraction)); Add(Level(Q.RCSFuelFraction)); Add(Level(Q.O2TankFraction)); Add(Level(Q.BatteryFraction));
		Add(Q.CabinCO2 > 15.f ? EA9State::Critical : (Q.CabinCO2 > 7.6f ? EA9State::Caution : EA9State::Normal));
		if (Q.RCSQuadsFailed > 0) { Add(EA9State::Caution); }
		if (Agc && Agc->IsProgramAlarmActive()) { Add(EA9State::Caution); }
	}

	// ---- Lambalar: bilgisayar çalışıyor, uyarı var, okunmamış iş var. Üç sayfa tuşundan açık olanın altında ışık.
	if (Lamps)
	{
		const bool bOn[3] = { Turned < 0.30f || (Agc && Agc->GetDisplay().bPowered && Agc->GetDisplay().bCompActivity), Worst == EA9State::Critical ? FMath::Fmod(Clock, 0.8f) < 0.5f : Worst == EA9State::Caution, T->bUnread };
		for (int32 i = 0; i < 3; ++i)
		{
			if (!bOn[i]) { continue; }
			const_cast<FSlateBrush&>(LampBrush).SetUVRegion(FBox2f(FVector2f(i / 3.f, 0.f), FVector2f((i + 1) / 3.f, 1.f)));
			Image(LampBrush, X0 + W * (LampX[i] - LampW * 0.5), Y0 + H * (LampY - LampH * 0.5), W * LampW, H * LampH, 1.f, 2);
		}
	}
	P.Layer = Layer + 2;
	if (T->Pressed >= 0 && FPlatformTime::Seconds() - T->PressedAt < 0.14)   // basılan tuş içeri girer: gölgede kalır
	{
		P.Box(X0 + W * PadX[T->Pressed] - 50.0 * Zoom, Y0 + H * PadY[T->Pressed] - 48.0 * Zoom, 100.0 * Zoom, 96.0 * Zoom, FLinearColor(0.f, 0.f, 0.f, 0.45f), 1);
	}
	P.Box(X0 + W * KeyX[T->Page] - 40.0 * Zoom, Y0 + H * KeyY + 20.0 * Zoom, 80.0 * Zoom, 5.0 * Zoom, FLinearColor(1.f, 0.62f, 0.20f), 1);

	// ---- Camın içi: soluk zemin üstünde koyu sıvı kristal (ilk örneği 1968). Sayfa değişince kristal yavaş döner.
	const double Kg = Zoom / 0.90;   // yaklaşırken yazı da büyür
	const double L = X0 + W * GlassL + 30.0 * Kg, R = X0 + W * GlassR - 30.0 * Kg, Top = Y0 + H * GlassT + 24.0 * Kg, Floor = Y0 + H * GlassB - 18.0 * Kg, Wide = R - L;
	const bool bSide = (T->Page == 0 && Craft) || (T->Page == 1 && Nav);   // solda çizim var, geri sayım onun altına girer
	const double Bot = Floor - (T->TimerShown() && !bSide ? 62.0 * Kg : 0.0);
	const float Warm = FMath::Clamp(Turned / 0.35f, 0.f, 1.f), All = P.Alpha;
	P.Alpha = All * Warm;
	// Tek renk: önem koyulukla, durum şekille ve yanıp sönmeyle anlatılır.
	const FLinearColor Ink(0.012f, 0.016f, 0.014f, 0.90f), Soft(0.012f, 0.016f, 0.014f, 0.62f), Rule(0.012f, 0.016f, 0.014f, 0.26f), Hot(0.f, 0.f, 0.f, 1.f), Paper(0.60f, 0.61f, 0.50f);
	const double Kt = Kg * 1.10;
	auto Px = [&](double N) { return Font(N < 18.5 ? EFace::Medium : EFace::Regular, N * 1.10 * Kt, 12); };
	P.bLcd = true;
	auto Tag = [&](const FString& N, double X, double Yy, double Ww)
	{
		P.Box(X, Yy, Ww, 23.0 * Kt, Ink);
		P.bLcd = false; P.Text(N, Font(EFace::Medium, 17.0 * Kt, 40), X + Ww * 0.5, Yy - 0.5 * Kt, Paper, 0.5, false); P.bLcd = true;
	};
	// Yedi parçalı haneler; sönük parçalar camda hayal gibi görünür.
	auto Digits = [&](const FString& N, int32 Count, double X, double Yy, double Hh)
	{
		const double Dw = Hh * 0.50, Th = FMath::Max(2.0, FMath::RoundToDouble(Hh * 0.12)), Gp = Th * 0.35;
		for (int32 i = 0; i < Count; ++i)
		{
			const int32 At = N.Len() - Count + i, M = At >= 0 ? Segments(N[At]) : 0;
			const double Dx = FMath::RoundToDouble(X + i * Dw * 1.42), Dy = FMath::RoundToDouble(Yy), Hv = Hh * 0.5 - Th * 0.5 - Gp * 2.0;
			// x, y, en, boy: üst, sağ üst, sağ alt, alt, sol alt, sol üst, orta.
			const double A[7][4] = { { Th * .6, 0, Dw - Th * 1.2, Th }, { Dw - Th, Th * .5 + Gp, Th, Hv }, { Dw - Th, Hh * .5 + Gp, Th, Hv }, { Th * .6, Hh - Th, Dw - Th * 1.2, Th }, { 0, Hh * .5 + Gp, Th, Hv }, { 0, Th * .5 + Gp, Th, Hv }, { Th * .6, (Hh - Th) * .5, Dw - Th * 1.2, Th } };
			for (int32 q = 0; q < 7; ++q)
			{
				const bool bLit = (M >> q) & 1;
				if (bLit) { P.Box(Dx + A[q][0] + 1.6 * Kt, Dy + A[q][1] + 2.0 * Kt, A[q][2], A[q][3], FLinearColor(0.012f, 0.016f, 0.014f, 0.13f)); }
				P.Box(Dx + A[q][0], Dy + A[q][1], A[q][2], A[q][3], bLit ? Ink : FLinearColor(0.012f, 0.016f, 0.014f, 0.055f), 1);
			}
		}
	};
	auto Ring = [&](const FVector2D& C, double Rx, double Ry, double A0, double A1, const FLinearColor& Col, double Wd, bool bDash)
	{
		const int32 N = FMath::Max(8, FMath::CeilToInt32(FMath::Abs(A1 - A0) / 0.10));
		TArray<FVector2D> Pt;
		for (int32 i = 0; i <= N; ++i)
		{
			const double A = FMath::Lerp(A0, A1, static_cast<double>(i) / N);
			Pt.Add(C + FVector2D(FMath::Sin(A) * Rx, -FMath::Cos(A) * Ry));
			if (bDash && Pt.Num() == 2) { if (i % 2) { P.Line(Pt, Col, Wd); } Pt.RemoveAt(0); }
		}
		if (!bDash) { P.Line(Pt, Col, Wd); }
	};
	auto AltVel = [&](double X, double Yy, double Ww)
	{
		if (!Nav) { return; }
		const double Alt = Nav->AltitudeM, Vel = FMath::Sqrt(FMath::Square(static_cast<double>(Nav->HorizontalSpeed)) + FMath::Square(static_cast<double>(Nav->VerticalSpeed)));
		auto Row = [&](const TCHAR* N, const FString& V, const TCHAR* U, double Ry)
		{
			P.Text(N, Font(EFace::Medium, 21.0 * Kt, 20), X, Ry + 7.0 * Kt, Soft, 0.0, false);
			P.Text(U, Font(EFace::Medium, 18.0 * Kt, 20), X + Ww, Ry + 10.0 * Kt, Soft, 1.0, false);
			P.Text(V, Font(EFace::Medium, 30.0 * Kt), X + Ww - 44.0 * Kt, Ry, Ink, 1.0, false);
		};
		Row(TEXT("ALT"), !Nav->bAltitudeValid ? FString(TEXT("---")) : (Alt >= 10000.0 ? FString::Printf(TEXT("%.1f"), Alt * 0.001) : FString::Printf(TEXT("%.0f"), Alt)), Alt >= 10000.0 ? TEXT("KM") : TEXT("M"), Yy);
		Row(TEXT("VEL"), FString::Printf(TEXT("%.*f"), Vel < 20.0 ? 1 : 0, Vel), TEXT("M/S"), Yy + 38.0 * Kt);
	};
	if (T->TimerShown())
	{
		// Yazarken girilen haneler, sonra kalan süre. Süre dolunca yanıp söner.
		const int32 S = T->EndAt > 0.0 ? T->Left() : -1;
		const FString Mm = S >= 0 ? FString::Printf(TEXT("%02d"), S / 60) : T->Typed.LeftChop(2), Ss = S >= 0 ? FString::Printf(TEXT("%02d"), S % 60) : T->Typed.Right(2);
		const double Ty = Floor - 44.0 * Kt, Tx = L + 94.0 * Kt;
		Tag(TEXT("TIME"), L + 4.0 * Kt, Ty + 9.0 * Kt, 74.0 * Kt);
		if (S != 0 || FMath::Fmod(Clock, 0.8f) < 0.5f)
		{
			Digits(Mm, 2, Tx, Ty, 40.0 * Kt); Digits(Ss, 2, Tx + 72.0 * Kt, Ty, 40.0 * Kt);
			if (S < 0 || S % 2 == 0) { P.Box(Tx + 59.0 * Kt, Ty + 11.0 * Kt, 4.5 * Kt, 4.5 * Kt, Ink); P.Box(Tx + 59.0 * Kt, Ty + 25.0 * Kt, 4.5 * Kt, 4.5 * Kt, Ink); }
		}
	}
	double Y = Top;
	double Tl = L, Tr_ = R;   // yazı sütunu; geminin içinde yanlara çizim ve haneler girer
	auto Para = [&](const FString& Raw, const FSlateFontInfo& F, const FLinearColor& C, double Step, double Indent, int32 Max)
	{
		int32 N = 0;
		Step = FMath::Max(Step, P.Size(TEXT("Ag"), F).Y * 0.92);
		for (const FString& Row : P.Wrap(Raw, F, Tr_ - Tl - Indent)) { if (N++ >= Max || Y + Step > Bot) { break; } P.Text(Row, F, Tl + Indent, Y, C, 0.0, false); Y += Step; }
	};
	auto Head = [&](const TCHAR* N) { P.Text(Tr(N), Px(13.0), Tl, Y, Soft, 0.0, false); Y += 22.0 * Kt; };
	const double Clk = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	auto Ago = [&](double At) { const int32 S = FMath::Max(0, FMath::FloorToInt32(Clk - At)); return S < 60 ? FString::Printf(TEXT("-0:%02d"), S) : FString::Printf(TEXT("-%d:%02d"), S / 60, S % 60); };

	if (T->Page == 0)
	{
		if (Craft)
		{
			// Solda Ay ve geminin yeri: halka 110 km'lik bekleme yörüngesi, uzaklık yüzeyden irtifayla büyür (ölçekli değildir).
			const double Rr = 118.0 * Kt, Rm = Rr * 0.60;
			const FVector2D C(L + Rr + 6.0 * Kt, Top + Rr + 14.0 * Kt);
			if (Moon) { Image(MoonBrush, C.X - Rm, C.Y - Rm, Rm * 2.0, Rm * 2.0, 1.f, 3); }
			Ring(C, Rr, Rr, 0.0, 2.0 * UE_DOUBLE_PI, Ink, 1.8, false);
			for (int32 q = 0; q < 4; ++q) { const double A = q * UE_DOUBLE_PI * 0.5; const FVector2D D(FMath::Sin(A), -FMath::Cos(A)); P.Line({ C + D * (Rm + 6.0 * Kt), C + D * (Rr + 9.0 * Kt) }, Rule, 1.0); }
			if (Nav && Nav->bAltitudeValid)
			{
				const double Up = FMath::Lerp(Rm + 5.0 * Kt, Rr, FMath::Clamp(Nav->AltitudeM / 110000.0, 0.0, 1.0)), A = Nav->Target == EA9NavTarget::Site ? -FMath::Min(1.2, Nav->GroundRangeM / 1737400.0) : 0.0;
				if (Nav->AltitudeM > 8000.f && Nav->AltitudeM < 100000.f) { Ring(C + FVector2D(0, (Rr - Up) * 0.5), (Up + Rr) * 0.5, (Up + Rr) * 0.5, 0.0, 2.0 * UE_DOUBLE_PI, Soft, 1.6, true); }
				const FVector2D D(FMath::Sin(A), -FMath::Cos(A)), F(-D.Y, D.X), M = C + D * Up;
				auto Q = [&](double U, double V) { return M + F * (U * Kt) + D * (V * Kt); };
				// Geminin küçük silueti: gövde, kabin, iki ayak.
				P.Line({ Q(-9, -4), Q(9, -4), Q(9, 3), Q(5, 3), Q(5, 10), Q(-5, 10), Q(-5, 3), Q(-9, 3), Q(-9, -4) }, Hot, 2.6);
				P.Line({ Q(-9, -4), Q(-13, -10) }, Hot, 2.0); P.Line({ Q(9, -4), Q(13, -10) }, Hot, 2.0); P.Line({ Q(-4, 6), Q(4, 6) }, Hot, 5.0);
			}
			AltVel(L + 4.0 * Kt, C.Y + Rr + 22.0 * Kt, Rr * 2.0 + 4.0 * Kt);
			Tl = C.X + Rr + 34.0 * Kt;
			// Sağda bilgisayarın gerçek haneleri.
			const double Cw = 78.0 * Kt, Cx = R - Cw;
			if (Agc && Agc->GetDisplay().bPowered)
			{
				const FDSKYDisplay& Q = Agc->GetDisplay();
				const TCHAR* const N[3] = { TEXT("PROG"), TEXT("VERB"), TEXT("NOUN") };
				const FString* const V[3] = { &Q.Prog, &Q.Verb, &Q.Noun };
				double Cy = Top;
				for (int32 i = 0; i < 3; ++i) { Tag(N[i], Cx, Cy, Cw); Digits(*V[i], 2, Cx + 14.0 * Kt, Cy + 35.0 * Kt, 40.0 * Kt); Cy += 97.0 * Kt; }
				Tag(TEXT("SYS"), Cx, Cy, Cw);
				P.Text(Worst == EA9State::Normal ? TEXT("OK") : (Worst == EA9State::Caution ? TEXT("CHECK") : TEXT("ACT")), Font(EFace::Medium, 32.0 * Kt), Cx + Cw * 0.5, Cy + 25.0 * Kt, Worst == EA9State::Critical && FMath::Fmod(Clock, 0.8f) > 0.5f ? Rule : Ink, 0.5, false);
				Tr_ = Cx - 26.0 * Kt;
			}
		}
		else if (Moon) { const double Rm = 92.0 * Kt; Image(MoonBrush, R - Rm * 2.0, Top + 4.0 * Kt, Rm * 2.0, Rm * 2.0, 0.55f, 3); Tr_ = R - Rm * 2.0 - 26.0 * Kt; }
		const UA9MissionProgram* Pr = GetWorld() ? GetWorld()->GetSubsystem<UA9MissionProgram>() : nullptr;
		const FA9MissionSpec* M = Pr ? Pr->GetActive() : nullptr;
		if (M)
		{
			Para(Tr(M->Title), Px(28.0), Hot, 34.0 * Kt, 0.0, 2);
			Para(Tr(M->Objective), Px(17.0), Soft, 24.0 * Kt, 0.0, 3);
			Y += 14.0 * Kt;
		}
		Head(TEXT("NOW"));
		if (T->Now.IsEmpty()) { Para(Tr(TEXT("Nothing to do. Look around.")), Px(23.0), Ink, 30.0 * Kt, 22.0 * Kt, 1); }
		else
		{
			const double R0 = 5.0 * Kt, Cy = Y + 17.0 * Kt;
			P.Line({ FVector2D(Tl + R0, Cy - R0), FVector2D(Tl + R0 * 2, Cy), FVector2D(Tl + R0, Cy + R0), FVector2D(Tl, Cy), FVector2D(Tl + R0, Cy - R0) }, Hot, 2.0);
			Para(A9Language::T(A9Gamepad::Prompt(T->Now)), Px(24.0), Ink, 31.0 * Kt, 22.0 * Kt, 3);
			if (!T->Why.IsEmpty()) { Para(A9Gamepad::Names(A9Language::T(T->Why)), Px(17.0), Soft, 25.0 * Kt, 22.0 * Kt, 4); }
		}
		if (!T->Hand.IsEmpty() && FPlatformTime::Seconds() - T->HandAt < 1.0)
		{
			Y += 12.0 * Kt;
			const FString Do = A9Language::T(A9Gamepad::Prompt(T->Hand));
			P.Prompt(Do, Tl + 22.0 * Kt + P.PromptWidth(Do, 21.0) * 0.5, Y, 21.0, Ink, Hot);
			Y += 34.0 * Kt;
		}
		Y += 14.0 * Kt;
		if (T->Before.Num() && Y + 60.0 * Kt < Bot)
		{
			Head(TEXT("BEFORE"));
			for (int32 i = T->Before.Num() - 1; i >= 0 && Y + 26.0 * Kt < Bot; --i)
			{
				P.Text(Ago(T->Before[i].At), Px(14.0), Tr_, Y + 3.0 * Kt, Soft, 1.0, false);
				const FSlateFontInfo F = Px(17.0);
				P.Text(P.Wrap(A9Language::T(A9Gamepad::Prompt(T->Before[i].Text)), F, Tr_ - Tl - 80.0 * Kt)[0], F, Tl + 22.0 * Kt, Y, Soft, 0.0, false);
				Y += 26.0 * Kt;
			}
		}
	}
	else if (T->Page == 1)
	{
		if (Nav)
		{
			// Uçuş işareti: ekrandaki "o +" ile aynı değer.
			const double Rr = 104.0 * Kt;
			const FVector2D C(L + Rr + 12.0 * Kt, Top + Rr + 14.0 * Kt);
			Ring(C, Rr, Rr, 0.0, 2.0 * UE_DOUBLE_PI, Ink, 1.8, false);
			for (int32 q = 0; q < 4; ++q) { const double A = q * UE_DOUBLE_PI * 0.5; const FVector2D D(FMath::Sin(A), -FMath::Cos(A)); P.Line({ C + D * Rr * 0.72, C + D * (Rr + 10.0 * Kt) }, Ink, 1.8); }
			P.Line({ C + FVector2D(-Rr * 0.34, 0), C + FVector2D(-Rr * 0.10, 0) }, Ink, 2.2); P.Line({ C + FVector2D(Rr * 0.10, 0), C + FVector2D(Rr * 0.34, 0) }, Ink, 2.2);
			FVector2D O = Nav->bDirector ? FVector2D(Nav->Director.X, -Nav->Director.Y) / 20.0 : FVector2D::ZeroVector;
			if (O.Size() > 0.9) { O *= 0.9 / O.Size(); }
			Ring(C + O * Rr, Rr * 0.09, Rr * 0.09, 0.0, 2.0 * UE_DOUBLE_PI, Nav->bDirector ? Hot : Rule, 2.4, false);
			AltVel(L + 4.0 * Kt, C.Y + Rr + 26.0 * Kt, Rr * 2.0 + 16.0 * Kt);
			Tl = C.X + Rr + 44.0 * Kt;
		}
		bool bAny = false;
		if (!T->Numbers.IsEmpty() && FPlatformTime::Seconds() - T->NumbersAt < 1.0)
		{
			bAny = true;
			TArray<FString> Rows;
			A9Language::T(A9Gamepad::Prompt(T->Numbers)).ParseIntoArray(Rows, TEXT("   "), true);
			for (FString& Row : Rows)
			{
				Row.TrimStartAndEndInline();
				if (Row.IsEmpty() || Y + 34.0 * Kt > Bot) { continue; }
				P.Text(Row, Px(22.0), Tl, Y, Ink, 0.0, false);
				P.Box(Tl, Y + 30.0 * Kt, (Tr_ - Tl), 1.0, Rule);
				Y += 42.0 * Kt;
			}
		}
		if (Sys)
		{
			bAny = true;
			const FShipSystemsState& Q = Sys->GetState();
			struct FBar { const TCHAR* Name; float V; FString Read; EA9State St; };
			const FBar Bars[] = {
				{ TEXT("ENGINE PROPELLANT"), Q.MainFuelFraction, FString::Printf(TEXT("%.0f%%   %.0f s"), Q.MainFuelFraction * 100.f, Q.FuelSecondsRemaining), Level(Q.MainFuelFraction) },
				{ TEXT("SMALL THRUSTERS"), Q.RCSFuelFraction, FString::Printf(TEXT("%.0f%%   %d / 4"), Q.RCSFuelFraction * 100.f, Q.RCSQuadsOpen), Q.RCSQuadsFailed > 0 ? EA9State::Caution : Level(Q.RCSFuelFraction) },
				{ TEXT("OXYGEN"), Q.O2TankFraction, FString::Printf(TEXT("%.0f%%"), Q.O2TankFraction * 100.f), Level(Q.O2TankFraction) },
				{ TEXT("BATTERY"), Q.BatteryFraction, FString::Printf(TEXT("%.0f%%   %.0f W"), Q.BatteryFraction * 100.f, Q.PowerDrawWatts), Level(Q.BatteryFraction) },
				{ TEXT("CARBON DIOXIDE"), FMath::Clamp(Q.CabinCO2 / 15.f, 0.f, 1.f), FString::Printf(TEXT("%.1f mmHg"), Q.CabinCO2), Q.CabinCO2 > 15.f ? EA9State::Critical : (Q.CabinCO2 > 7.6f ? EA9State::Caution : EA9State::Normal) } };
			for (const FBar& B : Bars)
			{
				const FLinearColor C = B.St == EA9State::Critical ? (FMath::Fmod(Clock, 0.8f) < 0.5f ? Hot : Soft) : (B.St == EA9State::Caution ? Hot : Ink);
				if (Y + 56.0 * Kt > Bot) { break; }
				TArray<FVector2D> Sh;
				for (const FVector2D& V : A9Semiotic::Shape(B.St)) { Sh.Add(FVector2D(Tl + 8.0 * Kt, Y + 13.0 * Kt) + V * 7.0 * Kt); }
				if (Sh.Num()) { Sh.Add(FVector2D(Sh[0])); P.Line(Sh, C, 1.8); }
				P.Text(Tr(B.Name), Px(18.0), Tl + 30.0 * Kt, Y, Ink, 0.0, false);
				P.Text(B.Read, Px(16.0), R, Y + 2.0 * Kt, C, 1.0, false);
				P.Box(Tl + 30.0 * Kt, Y + 32.0 * Kt, (Tr_ - Tl) - 30.0 * Kt, 3.0 * Kt, Rule);
				P.Box(Tl + 30.0 * Kt, Y + 32.0 * Kt, ((Tr_ - Tl) - 30.0 * Kt) * FMath::Clamp(B.V, 0.f, 1.f), 3.0 * Kt, C, 1);
				Y += 64.0 * Kt;
			}
			if (Y + 24.0 * Kt < Bot) P.Text(FString::Printf(TEXT("%s %s     %s %s"), *Tr(TEXT("MAIN BUS A")), *Tr(Q.bBusAPowered ? TEXT("ON") : TEXT("OFF")), *Tr(TEXT("MAIN BUS B")), *Tr(Q.bBusBPowered ? TEXT("ON") : TEXT("OFF"))), Px(15.0), Tl + 30.0 * Kt, Y, Soft, 0.0, false);
			Y += 34.0 * Kt;
		}
		if (!bAny) { Para(Tr(TEXT("No ship is connected to this tablet.")), Px(24.0), Soft, 34.0 * Kt, 0.0, 2); }
	}
	else
	{
		if (!T->Log.Num()) { Para(Tr(TEXT("Nobody has called yet.")), Px(24.0), Soft, 34.0 * Kt, 0.0, 2); }
		for (int32 i = T->Log.Num() - 1; i >= 0 && Y + 50.0 * Kt < Bot; --i)
		{
			const FA9TabletLine& Q = T->Log[i];
			P.Text(Tr(*Q.Who), Px(14.0), L, Y, i == T->Log.Num() - 1 ? Hot : Soft, 0.0, false);
			P.Text(Ago(Q.At), Px(14.0), R, Y, Soft, 1.0, false);
			Y += 20.0 * Kt;
			Para(Tr(*Q.Text), Px(20.0), i == T->Log.Num() - 1 ? Ink : Soft, 27.0 * Kt, 0.0, 3);
			Y += 12.0 * Kt;
		}
	}
	// Üstte kalın cam: çatlak, çizik, parmak izi; en üstte elle birlikte kayan pencere yansıması.
	P.Alpha = All;
	P.bLcd = false;
	const double Gx = X0 + W * GlassL, Gy = Y0 + H * GlassT, Gw = W * (GlassR - GlassL), Gh = H * (GlassB - GlassT);
	if (Glass) { Image(GlassBrush, Gx, Gy, Gw, Gh, 1.f, 7); }
	if (Shine)
	{
		const float Su = 0.22f + 0.10f * FMath::PerlinNoise1D(Clock * 0.19f + 3.f) + 0.18f * (1.f - static_cast<float>(E)), Sv = 0.20f + 0.08f * FMath::PerlinNoise1D(Clock * 0.23f + 17.f) + 0.20f * (1.f - static_cast<float>(E));
		const_cast<FSlateBrush&>(ShineBrush).SetUVRegion(FBox2f(FVector2f(Su, Sv), FVector2f(Su + 0.56f, Sv + 0.56f)));
		Image(ShineBrush, Gx, Gy, Gw, Gh, 1.f, 8);
	}
	const bool bPad = A9Gamepad::IsPadActive();
	// Tuşlar tabletin yanında, altta; söz yalnız burada.
	P.Layer = Layer + 9;
	P.Alpha = All * 0.85f * static_cast<float>(Z);
	const FString Kp[3] = { (bPad ? A9Gamepad::Names(TEXT("LB / RB")) : FString(TEXT("A / D"))) + TEXT(": ") + Tr(TEXT("Page")), (bPad ? A9Gamepad::Names(TEXT("B")) : FString(TEXT("TAB"))) + TEXT(": ") + Tr(TEXT("Put away")), FString(bPad ? TEXT("X") : TEXT("0-9")) + TEXT(": ") + Tr(TEXT("Timer")) };
	for (int32 i = 0; i < 3; ++i) { P.Prompt(i == 2 && bPad ? A9Gamepad::Names(Kp[i]) : Kp[i], P.S.X - 40.0 * K - P.PromptWidth(Kp[i], 14.0) * 0.5, P.S.Y - (96.0 - (i == 2 ? -1 : i) * 42.0) * K, 14.0, FA9Pen::Ivory, FA9Pen::Ivory); }
	return Layer + 13;
}

FReply UA9TabletWidget::NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E)
{
	UA9TabletSubsystem* T = Owner.Get();
	if (!T) { return FReply::Handled(); }
	const FKey K = E.GetKey();
	auto Is = [&K](std::initializer_list<FKey> L) { for (const FKey& X : L) { if (K == X) { return true; } } return false; };
	if (E.IsRepeat()) { return FReply::Handled(); }
	static const FKey Row[10] = { EKeys::Zero, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine };
	static const FKey Pad[10] = { EKeys::NumPadZero, EKeys::NumPadOne, EKeys::NumPadTwo, EKeys::NumPadThree, EKeys::NumPadFour, EKeys::NumPadFive, EKeys::NumPadSix, EKeys::NumPadSeven, EKeys::NumPadEight, EKeys::NumPadNine };
	for (int32 i = 0; i < 10; ++i) { if (K == Row[i] || K == Pad[i]) { T->Key(i); return FReply::Handled(); } }
	if ((K == EKeys::Enter && !T->Typed.IsEmpty()) || (K == EKeys::Gamepad_FaceButton_Left && !T->Typed.IsEmpty())) { T->Key(10); return FReply::Handled(); }
	if (Is({ EKeys::Delete, EKeys::C, EKeys::Gamepad_FaceButton_Left }) || (K == EKeys::BackSpace && !T->Typed.IsEmpty())) { if (T->TimerShown()) { T->Key(11); } else if (K == EKeys::Gamepad_FaceButton_Left) { T->Nudge(1); } return FReply::Handled(); }
	if (Is({ EKeys::Up, EKeys::Gamepad_DPad_Up })) { T->Nudge(1); return FReply::Handled(); }
	if (Is({ EKeys::Down, EKeys::Gamepad_DPad_Down })) { T->Nudge(-1); return FReply::Handled(); }
	if (Is({ EKeys::Tab, EKeys::Escape, EKeys::BackSpace, EKeys::Q, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_Special_Left, EKeys::Gamepad_Special_Right })) { T->Toggle(); }
	else if (Is({ EKeys::Left, EKeys::A, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left })) { T->Turn(-1); }
	else if (Is({ EKeys::Right, EKeys::D, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right, EKeys::Gamepad_FaceButton_Bottom, EKeys::Enter })) { T->Turn(1); }
	return FReply::Handled();
}

// ---------------------------------------------------------------------------
// Alt sistem
// ---------------------------------------------------------------------------

bool UA9TabletSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}
TStatId UA9TabletSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9TabletSubsystem, STATGROUP_Tickables); }

UA9TabletSubsystem* UA9TabletSubsystem::Get(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	return W ? W->GetSubsystem<UA9TabletSubsystem>() : nullptr;
}

void UA9TabletSubsystem::Goal(const UObject* Context, const FString& Text, const FString& InWhy)
{
	UA9TabletSubsystem* T = Get(Context);
	if (!T || T->Now == Text) { if (T && !InWhy.IsEmpty()) { T->Why = InWhy; } return; }
	const double At = T->GetWorld()->GetTimeSeconds();
	if (!T->Now.IsEmpty() && At - T->NowAt > 4.0)   // bir an görünen uyarı geçmişe yazılmaz
	{
		T->Before.RemoveAll([T](const FA9TabletLine& L) { return L.Text == T->Now; });
		T->Before.Add({ FString(), T->Now, At });
		if (T->Before.Num() > 8) { T->Before.RemoveAt(0); }
	}
	T->Now = Text; T->Why = InWhy; T->NowAt = At; T->bUnread = !Text.IsEmpty();
	if (!Text.IsEmpty() && !T->IsOpen()) { T->TipLeft = 5.f; }
}

void UA9TabletSubsystem::Status(const UObject* Context, const FString& Text) { if (UA9TabletSubsystem* T = Get(Context)) { T->Numbers = Text; T->NumbersAt = FPlatformTime::Seconds(); } }

void UA9TabletSubsystem::Here(const UObject* Context, const FString& Prompt) { if (UA9TabletSubsystem* T = Get(Context)) { T->Hand = Prompt; T->HandAt = FPlatformTime::Seconds(); } }

void UA9TabletSubsystem::Heard(const UObject* Context, const FString& Who, const FString& Text)
{
	UA9TabletSubsystem* T = Get(Context);
	if (!T || Text.IsEmpty()) { return; }
	T->Log.Add({ Who, Text, T->GetWorld()->GetTimeSeconds() });
	if (T->Log.Num() > 20) { T->Log.RemoveAt(0); }
}

UA9TabletWidget* UA9TabletSubsystem::Make(bool bHand)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	UA9TabletWidget* W = PC ? CreateWidget<UA9TabletWidget>(PC, UA9TabletWidget::StaticClass()) : nullptr;
	if (!W) { return nullptr; }
	W->bHeld = bHand;
	W->Owner = this;
	if (bHand)
	{
		W->SetIsFocusable(true);
		W->Body = LoadObject<UTexture2D>(nullptr, TEXT("/Game/_Project/UI/Menu/T_A9_Tablet.T_A9_Tablet"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		W->Glass = LoadObject<UTexture2D>(nullptr, TEXT("/Game/_Project/UI/Menu/T_A9_Tablet_Cam.T_A9_Tablet_Cam"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!W->Body || !W->Glass || !LoadObject<UTexture2D>(nullptr, TEXT("/Game/_Project/UI/Menu/T_A9_Tablet_Yansi.T_A9_Tablet_Yansi"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UE_LOG(LogA9Tablet, Error, TEXT("[A9] EKSIK VARLIK: T_A9_Tablet / T_A9_Tablet_Cam")); }
		W->BodyBrush.SetResourceObject(W->Body); W->GlassBrush.SetResourceObject(W->Glass);
		W->Shine = LoadObject<UTexture2D>(nullptr, TEXT("/Game/_Project/UI/Menu/T_A9_Tablet_Yansi.T_A9_Tablet_Yansi"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		W->ShineBrush.SetResourceObject(W->Shine);
		W->Lamps = LoadObject<UTexture2D>(nullptr, TEXT("/Game/_Project/UI/Menu/T_A9_Tablet_Lamba.T_A9_Tablet_Lamba"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		W->Moon = LoadObject<UTexture2D>(nullptr, TEXT("/Game/_Project/UI/Menu/T_A9_Tablet_Ay.T_A9_Tablet_Ay"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!W->Lamps || !W->Moon) { UE_LOG(LogA9Tablet, Error, TEXT("[A9] EKSIK VARLIK: T_A9_Tablet_Lamba / T_A9_Tablet_Ay")); }
		W->LampBrush.SetResourceObject(W->Lamps); W->MoonBrush.SetResourceObject(W->Moon);
		W->LampBrush.DrawAs = W->MoonBrush.DrawAs = ESlateBrushDrawType::Image;
		W->ShineBrush.DrawAs = W->BodyBrush.DrawAs = W->GlassBrush.DrawAs = ESlateBrushDrawType::Image;
	}
	else { W->SetVisibility(ESlateVisibility::HitTestInvisible); }
	return W;
}

void UA9TabletSubsystem::Toggle()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	A9Semiotic::Play(this, EA9Tone::Click, 0.7f);
	if (IsOpen())
	{
		bClosing = true;
		PC->SetInputMode(FInputModeGameOnly());
		PC->FlushPressedKeys();
		return;
	}
	if (!Held) { Held = Make(true); }
	if (!Held) { return; }
	bClosing = false; TipLeft = 0.f; Held->Turned = -0.12f;
	if (!Held->IsInViewport()) { Held->Open = 0.f; Held->AddToViewport(28); }
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Held->TakeWidget());
	PC->FlushPressedKeys();
	PC->SetInputMode(Mode);
	A9Gamepad::Kick(this, 0.25f, 0.06f);
	UE_LOG(LogA9Tablet, Display, TEXT("[A9] Tablet açıldı: sayfa %d, iş '%s', %d önceki, %d telsiz"), Page, *Now, Before.Num(), Log.Num());
}

void UA9TabletSubsystem::Turn(int32 Direction)
{
	Page = (Page + Direction + PagesN) % PagesN;
	if (Held) { Held->Turned = 0.f; }
	A9Semiotic::Play(this, EA9Tone::Click, 0.5f);
}

int32 UA9TabletSubsystem::Parse(const FString& In)
{
	const int32 N = FCString::Atoi(*In);
	return FMath::Clamp((N / 100) * 60 + N % 100, 0, 99 * 60 + 59);
}

int32 UA9TabletSubsystem::Left() const
{
	return EndAt > 0.0 && GetWorld() ? FMath::Max(0, FMath::CeilToInt32(EndAt - GetWorld()->GetTimeSeconds())) : -1;
}

void UA9TabletSubsystem::Key(int32 N)
{
	Pressed = FMath::Clamp(N, 0, 11); PressedAt = FPlatformTime::Seconds();
	bool bOk = true;
	if (N == 11) { Typed.Reset(); EndAt = 0.0; Rang = 0; }
	else if (N == 10)
	{
		const int32 S = Parse(Typed);
		bOk = S > 0;
		if (bOk) { EndAt = GetWorld()->GetTimeSeconds() + S; Rang = 0; }
		Typed.Reset();
	}
	else
	{
		EndAt = 0.0; Rang = 0;   // yeni süre yazılırken eskisi durur
		if (Typed.Len() < 4 && !(Typed.IsEmpty() && N == 0)) { Typed.AppendInt(N); } else { bOk = false; }
	}
	A9Semiotic::Play(this, bOk ? EA9Tone::Click : EA9Tone::Refused, 0.6f);
}

void UA9TabletSubsystem::Nudge(int32 Minutes)
{
	const int32 M = FMath::Clamp((EndAt > 0.0 ? Left() / 60 : Parse(Typed) / 60) + Minutes, 0, 99);
	EndAt = 0.0; Rang = 0;
	Typed = M > 0 ? FString::Printf(TEXT("%d00"), M) : FString();
	PressedAt = FPlatformTime::Seconds(); Pressed = -1;
	A9Semiotic::Play(this, EA9Tone::Click, 0.6f);
}

void UA9TabletSubsystem::Tick(float)
{
	const double Real = FPlatformTime::Seconds();
	const float Dt = LastReal > 0.0 ? FMath::Clamp(static_cast<float>(Real - LastReal), 0.f, 0.1f) : 0.f;
	LastReal = Real;
	UWorld* W = GetWorld();
	APlayerController* PC = W && W->HasBegunPlay() ? W->GetFirstPlayerController() : nullptr;
	if (!PC) { return; }
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	const UA9RadioSubsystem* Radio = UA9RadioSubsystem::Get(this);
	const UA9PhotoSubsystem* Photo = W->GetSubsystem<UA9PhotoSubsystem>();
	const bool bFree = Menu && Menu->IsSessionActive() && !Menu->IsMenuOpen() && !(Radio && Radio->IsPanelOpen()) && !(Photo && Photo->IsActive()) && !A9Ops::bKeyboardBusy;
	if (IsOpen() && (!Menu || Menu->IsMenuOpen())) { bClosing = true; Held->RemoveFromParent(); }
	if (bFree && !Held) { Held = Make(true); }   // dokular ilk açılışta hazır olsun
	if (bFree && !IsOpen())
	{
		// Kısa View; uzun basış radyodur. RB basılıyken kısa View bilgisayarın okuma sayfasını çevirir (A9PadSync).
		const bool bView = PC->IsInputKeyDown(EKeys::Gamepad_Special_Left);
		const bool bTap = !bView && ViewHeld > 0.f && ViewHeld < 0.45f && !PC->IsInputKeyDown(EKeys::Gamepad_RightShoulder);
		ViewHeld = bView ? ViewHeld + Dt : 0.f;
		if ((PC->WasInputKeyJustPressed(EKeys::Tab) || bTap) && !(PC->GetViewTarget() && PC->GetViewTarget()->ActorHasTag(TEXT("A9ViewTusu")))) { ViewHeld = 0.f; Toggle(); }
	}
	else { ViewHeld = 0.f; }
	// Süre doldu: iki saniye arayla üç kez çalar, tablet kapalıysa simgesi belirir. CLR ya da yeni süre susturur.
	if (EndAt > 0.0 && Rang < 3 && W->GetTimeSeconds() >= EndAt + Rang * 2.0)
	{
		A9Semiotic::Play(this, EA9Tone::Caution, 0.8f);
		A9Gamepad::Kick(this, 0.3f, 0.12f);
		if (!IsOpen()) { TipLeft = 5.f; }
		if (++Rang == 1) { UE_LOG(LogA9Tablet, Display, TEXT("[A9] Tablet geri sayımı doldu")); }
	}
	if (EndAt > 0.0 && W->GetTimeSeconds() >= EndAt + 60.0) { EndAt = 0.0; Rang = 0; }
	if (Held && Held->IsInViewport())
	{
		Held->Low = FMath::FInterpTo(Held->Low, Real - PressedAt < 2.5 ? 1.f : 0.f, Dt, 6.f);
		Held->Clock += Dt; Held->Turned += Dt;
		Held->Open = FMath::Clamp(Held->Open + Dt * (bClosing ? -3.0f : 1.45f), 0.f, 1.f);
		if (IsOpen() && Page == 0 && Held->Clock > 0.f && Held->Turned > 3.f) { bUnread = false; }
		if (bClosing && Held->Open <= 0.f) { Held->RemoveFromParent(); } else { Held->Redraw(); }
	}
	TipLeft -= Dt;
	if (TipLeft > 0.f && !Tip) { Tip = Make(false); if (Tip) { Tip->AddToViewport(7); } }
	if (Tip)
	{
		Tip->Hint = FMath::FInterpTo(Tip->Hint, TipLeft > 0.f && bFree && !IsOpen() ? 1.f : 0.f, Dt, 5.f);
		Tip->Redraw();
	}
}

FString UA9TabletSubsystem::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	if ((A == TEXT("ac") && !IsOpen()) || (A == TEXT("kapat") && IsOpen())) { Toggle(); }
	else if (A == TEXT("sayfa") && Args.Num() > 1) { Page = FMath::Clamp(FCString::Atoi(*Args[1]), 0, PagesN - 1); if (Held) { Held->Turned = 0.f; } }
	else if (A == TEXT("tus") && Args.Num() > 1) { for (int32 i = 1; i < Args.Num(); ++i) { Key(FCString::Atoi(*Args[i])); } }
	return FString::Printf(TEXT("süre %d sn, yazılan '%s', "), Left(), *Typed) + FString::Printf(TEXT("tablet %s, sayfa %d, iş '%s', neden '%s', önceki %d, telsiz %d, yazı tipi %s"), IsOpen() ? TEXT("elde") : TEXT("kapalı"), Page, *Now, *Why, Before.Num(), Log.Num(), A9Type::Ready() ? TEXT("tamam") : TEXT("EKSIK"));
}

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdTablet(TEXT("a9.Tablet"), TEXT("Görev tableti: ac | kapat | sayfa <0-2> | tus <0-9, 10 ENTR, 11 CLR> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UA9TabletSubsystem* T = World ? World->GetSubsystem<UA9TabletSubsystem>() : nullptr) { UE_LOG(LogA9Tablet, Display, TEXT("[A9] %s"), *T->Debug(Args)); }
	}));
}
