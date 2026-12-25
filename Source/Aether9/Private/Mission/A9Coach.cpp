// A9Coach.cpp

#include "Mission/A9Coach.h"
#include "Gamepad/A9PadGuide.h"
#include "UI/A9Tablet.h"

#include "Cockpit/BaseCockpitSwitch.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Core/Aether9CVars.h"
#include "Engine/World.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Gamepad/A9Gamepad.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Language/A9Language.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Navigation/A9NavigationSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Rendering/DrawElements.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Subtitle.h"
#include "UI/A9Type.h"
#include "UI/A9MenuSubsystem.h"
#include "Semiotic/A9Semiotic.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Coach, Log, All);

// ---------------------------------------------------------------------------
// Sürüş hesabı
// ---------------------------------------------------------------------------

A9Drive::FOut A9Drive::Step(const FIn& In)
{
	FOut O;
	// ---- Yatay: çubuk hız ister. Alçakta yavaş; son metrelerde yalnız kayma sıfırlanır.
	const double Alt = FMath::Max(In.Alt, 0.f);
	if (!In.Stick.IsNearlyZero(0.08)) { O.WantV = In.Stick.GetClampedToMaxSize(1.0) * (Alt < 4.0 ? 0.0 : FMath::Clamp(Alt * 0.09, 0.8, 4.5)); }
	else if (In.bSite)
	{
		const double Time = FMath::Clamp(Alt / FMath::Max(-In.VS, 1.f) * 0.5, 6.0, 25.0);
		O.WantV = (In.Site / Time).GetClampedToMaxSize(Alt < 8.0 ? 0.0 : FMath::Clamp(Alt * 0.08, 0.6, 8.0));
	}
	const FVector2D Accel = (O.WantV - FVector2D(In.Lat, In.Fwd)) / 2.0;
	constexpr double Full = 20.0;      // uçuş bileşeninde tam çubuk 20 derece yatmadır
	O.Tilt.X = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(Accel.X / In.Gravity)) / Full, -1.0, 1.0);
	O.Tilt.Y = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(Accel.Y / In.Gravity)) / Full, -1.0, 1.0);
	// ---- Dikey: asılı kalma, ya da irtifaya göre yavaşlayan iniş.
	double Want = 0.0;
	if (!In.bHover)
	{
		Want = Alt > 60.0 ? -FMath::Clamp(Alt * 0.02 + 2.0, 3.2, 25.0) : (Alt > 20.0 ? -2.4 : -1.2);
		if (Alt < 22.0 && FVector2D(In.Lat, In.Fwd).Size() > 1.1) { Want = Alt < 6.0 ? -0.5 : -0.2; }      // kayma sönmeden yere değme
	}
	if (In.Up > 0.05f) { Want = 3.0 * In.Up; }
	else if (In.Down > 0.05f) { Want = FMath::Min(Want, -FMath::Clamp(Alt * 0.07, 1.2, 9.0) * In.Down); }
	O.WantVS = static_cast<float>(Want);
	const double Need = FMath::Max(In.Gravity + 0.8 * (Want - In.VS), 0.0);
	const double Share = Need / FMath::Max(In.FullAccel * FMath::Cos(FMath::DegreesToRadians(FMath::Min(In.Tilt, 40.f))), 0.1);
	O.Lever = static_cast<float>(FMath::Clamp((Share - 0.1) / 0.9, 0.04, 1.0));      // motorun en düşük gazı yüzde 10
	return O;
}

bool A9Drive::SelfTest(FString& Out)
{
	// Nokta kütle: motor ve yatma gecikmeleriyle. Üç uçuş: el değmeden iniş, düz yere iniş, gezip bırakma.
	bool bOk = true;
	for (int32 Case = 0; Case < 3; ++Case)
	{
		double Alt = Case == 2 ? 120.0 : 900.0, VS = Case == 2 ? 0.0 : -20.0, X = 0.0, Y = 0.0, Vx = Case == 0 ? 3.0 : 0.0, Vy = 0.0, Tx = 0.0, Ty = 0.0, Eng = 0.0, T = 0.0, Fast = 0.0;
		const FVector2D Site = Case == 1 ? FVector2D(60.0, 140.0) : FVector2D::ZeroVector;
		constexpr double Dt = 1.0 / 60.0;
		for (; T < 400.0 && Alt > 0.0; T += Dt)
		{
			FIn I;
			I.Alt = static_cast<float>(Alt); I.VS = static_cast<float>(VS); I.Fwd = static_cast<float>(Vy); I.Lat = static_cast<float>(Vx); I.Tilt = static_cast<float>(FMath::Sqrt(Tx * Tx + Ty * Ty));
			I.bSite = Case == 1; I.Site = Site - FVector2D(X, Y);
			if (Case == 2) { I.bHover = T < 40.0; if (T > 5.0 && T < 20.0) { I.Stick = FVector2D(0.0, 1.0); } }
			const FOut O = Step(I);
			auto Toward = [](double& A, double B, double Rate) { A += FMath::Clamp((B - A) * 1.1, -Rate, Rate) * Dt; };
			Toward(Tx, O.Tilt.X * 20.0, 7.0); Toward(Ty, O.Tilt.Y * 20.0, 7.0);
			Eng += FMath::Clamp(0.1 + 0.9 * O.Lever - Eng, -1.6 * Dt, 1.6 * Dt);
			const double A = Eng * I.FullAccel;
			Vx += A * FMath::Sin(FMath::DegreesToRadians(Tx)) * Dt; Vy += A * FMath::Sin(FMath::DegreesToRadians(Ty)) * Dt;
			VS += (A * FMath::Cos(FMath::DegreesToRadians(I.Tilt)) - I.Gravity) * Dt;
			X += Vx * Dt; Y += Vy * Dt; Alt += VS * Dt; Fast = FMath::Max(Fast, Vy);
		}
		const double Side = FMath::Sqrt(Vx * Vx + Vy * Vy), Off = FVector2D::Distance(Site, FVector2D(X, Y));
		const bool bGood = Alt <= 0.0 && VS > -2.0 && Side < 0.9 && FMath::Sqrt(Tx * Tx + Ty * Ty) < 6.0 && (Case != 1 || Off < 12.0) && (Case != 2 || (Fast > 3.6 && Y > 35.0));
		Out += FString::Printf(TEXT("[%d: %.0f sn, %.2f m/s, kayma %.2f, uzak %.0f m, yol %.0f m%s] "), Case, T, VS, Side, Off, Y, bGood ? TEXT("") : TEXT(" KOTU"));
		bOk &= bGood;
	}
	return bOk;
}

// ---------------------------------------------------------------------------
// Kart
// ---------------------------------------------------------------------------

int32 UA9CoachWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	if (Alpha < 0.01f) { return Layer; }
	const FVector2D S = G.GetLocalSize();
	const double K = FMath::Max(0.55, S.Y / 1080.0);
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	static const FSlateRoundedBoxBrush Round(FLinearColor::White), Soft(FLinearColor::White, 10.f);
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	const FLinearColor Ivory(0.86f, 0.84f, 0.76f), Dim(0.50f, 0.50f, 0.47f), Amber(1.f, 0.60f, 0.20f), Green = A9Semiotic::Linear(EA9State::Normal);
	auto A = [this](FLinearColor C) { C.A *= Alpha; return C; };
	auto Box = [&](const FSlateBrush* B, double X, double Y, double W, double H, const FLinearColor& C, int32 Up = 1) { FSlateDrawElement::MakeBox(Out, Layer + Up, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), B, ESlateDrawEffect::None, A(C)); };
	auto Font = [&](double Size, const TCHAR* Face) { return A9Type::Style(Face, FMath::Max(8, FMath::RoundToInt(Size * K))); };
	auto Line = [&](const FString& T, double X, double Y, double Size, const FLinearColor& C, const TCHAR* Face = TEXT("Regular"), bool bMid = false, int32 Up = 4)
	{
		const FSlateFontInfo F = Font(Size, Face);
		const FVector2D W = Measure->Measure(T, F);
		if (bMid) { X -= W.X * 0.5; Y -= W.Y * 0.5; }
		FSlateDrawElement::MakeText(Out, Layer + Up, G.ToPaintGeometry(FVector2f(W.X, W.Y), FSlateLayoutTransform(FVector2f(X, Y))), T, F, ESlateDrawEffect::None, A(C));
	};
	// Sade yönlendirme: kutu yok. Altta küçük düğme, yanında kısa başlık; açıklama altı saniye sonra çekilir (okulda kalır).
	const bool bDone = !Done.IsEmpty(), bGlyph = Glyph != EA9Glyph::None && !bDone;
	const bool bWords = A9Type::Words() || bSchool;   // okulda ders okunur, uçuşta yalnız düğme
	const FString Title = bWords ? A9Language::T(bDone ? Done : Head) : FString(), Text = bDone || !bWords ? FString() : A9Language::T(Body);
	const float Note = Steps > 0 ? 1.f : FMath::Clamp(6.5f - Age, 0.f, 1.f);
	// Uzun açıklama en çok iki satıra bölünür.
	TArray<FString> Rows;
	{
		TArray<FString> Words;
		Text.ParseIntoArray(Words, TEXT(" "));
		const FSlateFontInfo F = Font(15.0, TEXT("Regular"));
		FString Now;
		for (const FString& Word : Words)
		{
			if (!Now.IsEmpty() && Measure->Measure(Now + TEXT(" ") + Word, F).X > 760.0 * K) { Rows.Add(Now); Now.Reset(); }
			Now += (Now.IsEmpty() ? TEXT("") : TEXT(" ")) + Word;
		}
		if (!Now.IsEmpty()) { Rows.Add(Now); }
	}
	const double TitleW = Measure->Measure(Title, Font(22.0, TEXT("Light"))).X, Gap = bGlyph ? (bWords ? 66.0 : 48.0) * K : 0.0, Y0 = S.Y * 0.80;
	A9Subs::Occupy(0.785);
	const double L = (S.X - TitleW - Gap) * 0.5;
	auto Shade = [&](const FString& Str, double X, double Y, double Size, const FLinearColor& Col, const TCHAR* Face, bool bMid, float Al)
	{
		Line(Str, X + 1.5 * K, Y + 1.5 * K, Size, FLinearColor(0.f, 0.f, 0.f, 0.85f * Al), Face, bMid, 3);
		Line(Str, X, Y, Size, FLinearColor(Col.R, Col.G, Col.B, Al), Face, bMid, 4);
	};
	Shade(Title, L + Gap + TitleW * 0.5, Y0, 22.0, bDone ? Green : Ivory, TEXT("Light"), true, 1.f);
	if (Note > 0.01f) { for (int32 i = 0; i < Rows.Num(); ++i) { Shade(Rows[i], S.X * 0.5, Y0 + (42.0 + i * 25.0) * K, 15.0, FLinearColor(0.70f, 0.70f, 0.67f), TEXT("Regular"), true, Note); } }
	for (int32 i = 0; i < Steps; ++i) { Box(White, S.X * 0.5 + (i - Steps * 0.5) * 22.0 * K, Y0 + (56.0 + Rows.Num() * 25.0) * K, 16.0 * K, 2.0 * K, i < Step ? Green : (i == Step ? Ivory : FLinearColor(0.45f, 0.45f, 0.43f, 0.6f)), 2); }

	// ---- Düğme resmi
	const FVector2D C(L + 24.0 * K, Y0);
	const bool bPad = A9Gamepad::IsPadActive(), bSony = A9Gamepad::IsPlayStation();
	auto Disc = [&](const FVector2D& P, double R, const FLinearColor& Col, int32 Up) { Box(&Round, P.X - R, P.Y - R, R * 2.0, R * 2.0, Col, Up); };
	auto Key = [&](const FString& N, const FVector2D& P, double Ww, double Hh, bool bLit) { Box(&Soft, P.X - Ww * 0.5, P.Y - Hh * 0.5, Ww, Hh, bLit ? Amber : FLinearColor(0.20f, 0.20f, 0.19f), 2); Line(N, P.X, P.Y, 13.0, bLit ? FLinearColor(0.02f, 0.02f, 0.02f) : Ivory, TEXT("Bold"), true); };
	const double Beat = 0.5 + 0.5 * FMath::Sin(Clock * 5.0);
	if (bGlyph)
	{
	const double Q = K * 0.46;   // büyük kartın resimleri, küçültülmüş
	switch (Glyph)
	{
	case EA9Glyph::A:
		if (!bPad) { Key(TEXT("E"), C, (76.0 - 6.0 * Beat) * Q, (76.0 - 6.0 * Beat) * Q, Beat > 0.5); break; }
		Disc(C, (50.0 + 7.0 * Beat) * Q, FLinearColor(0.f, 0.f, 0.f, 0.6f), 2);
		Disc(C, 46.0 * Q, bSony ? FLinearColor(0.10f, 0.16f, 0.34f) : FLinearColor(0.10f, 0.42f, 0.12f), 3);
		Line(bSony ? TEXT("X") : TEXT("A"), C.X, C.Y, 18.0, FLinearColor::White, TEXT("Bold"), true, 5);
		break;
	case EA9Glyph::LeftStick:
	case EA9Glyph::RightStick:
	case EA9Glyph::LeftRight:
	{
		if (!bPad && Glyph != EA9Glyph::RightStick)
		{
			const double D = 40.0 * Q;
			Key(TEXT("W"), C - FVector2D(0, D * 0.55), D * 0.92, D * 0.92, Glyph == EA9Glyph::LeftStick && Beat > 0.5); Key(TEXT("S"), C + FVector2D(0, D * 0.5), D * 0.92, D * 0.92, false);
			Key(TEXT("A"), C + FVector2D(-D, D * 0.5), D * 0.92, D * 0.92, Glyph == EA9Glyph::LeftRight && Beat > 0.5); Key(TEXT("D"), C + FVector2D(D, D * 0.5), D * 0.92, D * 0.92, Glyph == EA9Glyph::LeftRight && Beat <= 0.5);
			break;
		}
		if (!bPad) { Key(TEXT("MOUSE"), C, 104.0 * Q, 60.0 * Q, Beat > 0.5); break; }
		const FVector2D Go = Glyph == EA9Glyph::LeftStick ? FVector2D(0.0, -22.0 * FMath::Max(0.0, FMath::Sin(Clock * 2.6))) : FVector2D(22.0 * FMath::Sin(Clock * 2.2), 0.0);
		Disc(C, 56.0 * Q, FLinearColor(0.16f, 0.16f, 0.15f), 2);
		Disc(C, 50.0 * Q, FLinearColor(0.03f, 0.03f, 0.03f), 3);
		Disc(C + Go * Q, 33.0 * Q, Amber, 4);
		Line(Glyph == EA9Glyph::RightStick ? TEXT("R") : TEXT("L"), C.X + Go.X * Q, C.Y + Go.Y * Q, 12.0, FLinearColor(0.02f, 0.02f, 0.02f), TEXT("Bold"), true, 5);
		break;
	}
	case EA9Glyph::Hands:
		Disc(C, 46.0 * Q, FLinearColor(0.16f, 0.16f, 0.15f), 2);
		Disc(C, 40.0 * Q, FLinearColor(0.03f, 0.03f, 0.03f), 3);
		Box(White, C.X - 13.0 * Q, C.Y - 17.0 * Q, 8.0 * Q, 34.0 * Q, Ivory, 4); Box(White, C.X + 5.0 * Q, C.Y - 17.0 * Q, 8.0 * Q, 34.0 * Q, Ivory, 4);
		break;
	default: break;
	}
	if (Hold > 0.01f) { Box(White, C.X - 50.0 * Q, C.Y + 66.0 * Q, 100.0 * Q * FMath::Min(Hold, 1.f), 6.0 * Q, Green, 3); }
	}
	return Layer + 6;
}

// ---------------------------------------------------------------------------
// Alt sistem
// ---------------------------------------------------------------------------

bool UA9CoachSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}
TStatId UA9CoachSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9CoachSubsystem, STATGROUP_Tickables); }

namespace
{
	bool TestPilotOn() { static const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot")); return V && V->GetInt() != 0; }
	struct FLesson { const TCHAR* Head; const TCHAR* Body; EA9Glyph Glyph; const TCHAR* Done; };
	const FLesson Lessons[] = {
		{ TEXT("Welcome aboard"), TEXT("You are 120 m above the Moon. ADA, the ship's computer, holds the ship still. Press the button."), EA9Glyph::A, TEXT("Good") },
		{ TEXT("Look around"), TEXT("Move the right stick. Find the Moon through the window."), EA9Glyph::RightStick, TEXT("Good") },
		{ TEXT("Go forward"), TEXT("Push the left stick forward and keep it there. The ship is heavy. She needs a few seconds."), EA9Glyph::LeftStick, TEXT("You are flying") },
		{ TEXT("Let go"), TEXT("Take your thumb off the stick. The ship stops by herself."), EA9Glyph::Hands, TEXT("She stopped") },
		{ TEXT("Left and right"), TEXT("Now push the left stick to one side."), EA9Glyph::LeftRight, TEXT("Good") },
		{ TEXT("Land"), TEXT("Press the button. ADA goes down and lands. Use the left stick if you want another place."), EA9Glyph::A, TEXT("Going down") },
		{ TEXT("Going down"), TEXT("Nothing to press. The engine gets louder near the ground, and dust will hide it."), EA9Glyph::Hands, TEXT("") } };
	constexpr int32 LessonCount = UE_ARRAY_COUNT(Lessons);
}

bool UA9CoachSubsystem::Use(const UObject* Context)
{
	const UWorld* World = Context ? Context->GetWorld() : nullptr;
	const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC || !Aether9CVars::IsSimpleMode() || TestPilotOn()) { return false; }
	if (const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>(); Menu && Menu->IsMenuOpen()) { return false; }
	return PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom) || PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Enter);
}

bool UA9CoachSubsystem::InSchool() const
{
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	return Program && Program->GetActive() && Program->GetActive()->bSchool;
}

bool UA9CoachSubsystem::Drive(ASpacecraftActor* Craft, float Dt, const FVector2D& Stick, float Up, float Down, FVector2D& OutTilt, float& OutLever)
{
	if (!Aether9CVars::IsSimpleMode() || TestPilotOn() || !Craft) { return false; }
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	if (!Story || Story->IsOrbitActive()) { return false; }
	const EA9StoryPhase P = Story->GetPhase();
	const bool bFlying = P == EA9StoryPhase::Descent || P == EA9StoryPhase::Crisis || P == EA9StoryPhase::Recovery || (P == EA9StoryPhase::Boot && InSchool());
	if (!bFlying || Craft->HasLanded()) { return false; }
	const FSpacecraftTelemetry& T = Craft->GetTelemetryComponent()->GetTelemetry();
	const USpacecraftFlightComponent* F = Craft->GetFlightComponent();
	A9Drive::FIn I;
	I.Alt = T.TrueAltitude; I.VS = T.VerticalSpeed; I.Fwd = T.ForwardDrift; I.Lat = T.LateralDrift; I.Tilt = T.TiltDeg;
	I.Gravity = FMath::Max(F->GetGravityAccel() * 0.01f, 0.1f);
	I.FullAccel = F->GetMaxMainThrustN() * FMath::Max(F->GetThrustScale(), 0.1f) / FMath::Max(F->GetCurrentMass(), 1.f);
	I.Stick = Stick; I.Up = Up; I.Down = Down;
	SteerIdle = Stick.IsNearlyZero(0.08) ? SteerIdle + Dt : 0.f;
	if (SteerIdle < 0.1f) { bTouched = true; }
	I.bHover = InSchool() && LessonNo < LessonCount - 1;
	// Oyuncu yer seçmediyse bilgisayar bulduğu en düz yere gider.
	if (const UA9NavigationSubsystem* Nav = GetWorld()->GetSubsystem<UA9NavigationSubsystem>(); Nav && !bTouched && !I.bHover && Nav->GetState().Target == EA9NavTarget::Site)
	{
		const double Rel = FMath::DegreesToRadians(static_cast<double>(Nav->GetState().Relative));
		I.bSite = true;
		I.Site = FVector2D(FMath::Sin(Rel), FMath::Cos(Rel)) * static_cast<double>(Nav->GetState().GroundRangeM);
	}
	const A9Drive::FOut O = A9Drive::Step(I);
	OutTilt = O.Tilt; OutLever = O.Lever;
	return true;
}

void UA9CoachSubsystem::Show(const FString& Head, const FString& Body, EA9Glyph Glyph, float Seconds)
{
	if (!Card) { return; }
	const FString Key = Head + TEXT("|") + Body;
	if (Key != LastKey) { LastKey = Key; ShowLeft = Seconds; UE_LOG(LogA9Coach, Display, TEXT("[A9] Kart: %s | %s"), *Head, *Body); }
	Card->Head = Head; Card->Body = Body; Card->Glyph = Glyph;
	UA9TabletSubsystem::Goal(this, Head, Body);
}

void UA9CoachSubsystem::NextLesson()
{
	Card->Done = Lessons[LessonNo].Done;
	DoneLeft = 1.3f;
	A9Gamepad::Kick(this, 0.35f, 0.15f);
	UE_LOG(LogA9Coach, Display, TEXT("[A9] Okul: ders %d bitti (%.1f sn)"), LessonNo, LessonTime);
}

void UA9CoachSubsystem::Lesson(float Dt, ASpacecraftActor* Craft, AAstronautPawn* Pilot)
{
	Card->Steps = LessonCount; Card->Hold = 0.f;
	if (LessonNo < 0) { LessonNo = 0; LessonTime = Good = 0.f; LookFrom = Pilot->GetHeadAngles(); }
	Card->Step = LessonNo;
	if (DoneLeft > 0.f)
	{
		DoneLeft -= Dt;
		if (DoneLeft <= 0.f) { Card->Done.Reset(); if (LessonNo < LessonCount - 1) { ++LessonNo; } LessonTime = Good = 0.f; LookFrom = Pilot->GetHeadAngles(); bTouched = LessonNo < LessonCount - 1; }
		return;
	}
	const FLesson& N = Lessons[LessonNo];
	Show(N.Head, N.Body, N.Glyph);
	LessonTime += Dt;
	const FSpacecraftTelemetry& T = Craft->GetTelemetryComponent()->GetTelemetry();
	const FVector2D Stick = Pilot->GetAttitudeInput();
	bool bNow = false;
	float Need = 1.f;
	switch (LessonNo)
	{
	case 0: case 5: if (LessonTime > 0.6f && Use(this)) { NextLesson(); } return;
	case 1: { const FVector2D H = Pilot->GetHeadAngles(); const double D = FVector2D::Distance(H, LookFrom); LookFrom = H; Good += static_cast<float>(FMath::Min(D, 6.0) / 60.0); Card->Hold = Good; if (Good >= 1.f) { NextLesson(); } return; }
	case 2: bNow = Stick.Y > 0.3 && T.ForwardDrift > 1.5f; Need = 2.5f; break;
	case 3: bNow = Stick.IsNearlyZero(0.08) && T.HorizontalSpeed < 0.6f; Need = 0.8f; break;
	case 4: bNow = FMath::Abs(Stick.X) > 0.3 && FMath::Abs(T.LateralDrift) > 1.2f; Need = 2.f; break;
	default: return;
	}
	if (bNow) { Good += Dt / Need; }
	Card->Hold = Good;
	if (Good >= 1.f) { NextLesson(); }
}

void UA9CoachSubsystem::Flight(float Dt, ASpacecraftActor* Craft, AAstronautPawn* Pilot)
{
	Card->Steps = 0; Card->Hold = 0.f; Card->Done.Reset();
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	const UA9LandingGuideSubsystem* Guide = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>();
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	const EA9StoryPhase P = Story->GetPhase();
	const FSpacecraftTelemetry& T = Craft->GetTelemetryComponent()->GetTelemetry();
	FString Task, How;
	if (Guide && Guide->External(Task, How))
	{
		// Fırlatma, yolculuk, kenetlenme, dönüş: o görevin kendi satırları büyük yazıyla.
		if (Task.IsEmpty() && How.IsEmpty()) { ShowLeft = 0.f; return; }
		const FString Say = A9Gamepad::Names(A9Gamepad::Prompt(How));
		const bool bPress = How.StartsWith(TEXT("E:")) || How.StartsWith(TEXT("ENTER:")) || How.StartsWith(TEXT("A:"));
		if (bPress) { Show(Task, Say, EA9Glyph::A); } else { LastKey.Reset(); ShowLeft = 0.f; }
		return;
	}
	if (Program && Program->IsPowerUpActive() && P == EA9StoryPhase::Orbit)
	{
		static const TCHAR* Why[] = {
			TEXT("The ship's first power line. It wakes ADA, the radar and the displays."),
			TEXT("The second power line, beside the first. It feeds the engine, the thrusters and the air pump."),
			TEXT("The light behind the instruments, so you can read them."),
			TEXT("Four groups of small thrusters turn the ship. This opens the first one."), TEXT("The second group of small thrusters."), TEXT("The third group of small thrusters."), TEXT("The last group of small thrusters."),
			TEXT("Makes the big landing engine ready. The red guard stops you from doing it by accident."),
			TEXT("Tells ADA that you are ready to fly.") };
		const TArray<UA9MissionProgram::FPowerStep>& Steps = UA9MissionProgram::PowerSteps();
		const int32 I = FMath::Clamp(Program->GetPowerStep(), 0, Steps.Num() - 1);
		Card->Steps = Steps.Num(); Card->Step = I;
		Show(Steps[I].Title, Why[FMath::Min(I, 8)], EA9Glyph::A);
		if (Cooldown <= 0.f && Use(this))
		{
			Cooldown = 0.5f;
			if (I == Steps.Num() - 1) { Craft->GetGuidanceComputer()->PressKey(EDSKYKey::Proceed); }
			else if (ABaseCockpitSwitch* Sw = UA9MissionProgram::FindSwitch(Craft, Steps[I].SwitchId)) { Sw->SetPosition(I == 2 ? 6 : 1); }
		}
		return;
	}
	if (static_cast<uint8>(P) != LastPhase) { LastPhase = static_cast<uint8>(P); Tail = 0.f; if (P == EA9StoryPhase::Boot) { bTouched = false; } }
	Tail += Dt;
	switch (P)
	{
	case EA9StoryPhase::Orbit:
	case EA9StoryPhase::Deorbit:
		Show(TEXT("Lunar orbit"), TEXT("ADA starts the engine and brakes. Look around with the right stick."), EA9Glyph::RightStick, 12.f);
		break;
	case EA9StoryPhase::Descent:
	case EA9StoryPhase::Recovery:
		if (Craft->GetGuidanceComputer()->IsProgramAlarmActive())
		{
			Show(TEXT("ADA has too much to do"), TEXT("Alarm 1202. Houston says you can go on. Press the button to clear it."), EA9Glyph::A);
			if (Use(this)) { Craft->GetGuidanceComputer()->PressKey(EDSKYKey::Reset); Craft->GetCautionWarningComponent()->AcknowledgeMasterAlarm(); }
		}
		else if (T.TrueAltitude > 200.f) { Show(TEXT("Going down"), TEXT("ADA flies and lands. Push the left stick only if you want another place."), EA9Glyph::LeftStick, 12.f); }
		else if (T.TrueAltitude > 25.f) { Show(TEXT("Choose your place"), TEXT("Left stick: move. Let go and the ship lands there. Avoid big rocks and slopes."), EA9Glyph::LeftStick, 12.f); }
		else { Show(TEXT("Almost down"), TEXT("Hands off. ADA does the rest."), EA9Glyph::Hands, 20.f); }
		break;
	case EA9StoryPhase::Flashback:
		if (Story->WantsBreath()) { Show(TEXT("Breathe"), TEXT("Hold the button until the red goes away."), EA9Glyph::A); Card->Hold = Story->GetCalm(); Cooldown = 0.8f; }
		else { LastKey.Reset(); ShowLeft = 0.f; }
		break;
	case EA9StoryPhase::Outcome:
	{
		if (Tail < 3.f) { LastKey.Reset(); ShowLeft = 0.f; break; }
		const bool bOk = Story->GetVerdict() != EA9LandingVerdict::Failed;
		const bool bHome = Program && Program->WillContinueHome();
		Show(bOk ? TEXT("You landed on the Moon") : TEXT("That was too hard"), bHome ? TEXT("Press the button to take the crew home.") : TEXT("Press the button to fly again."), EA9Glyph::A);
		if (Use(this)) { Craft->GetGuidanceComputer()->PressKey(EDSKYKey::Proceed); }
		break;
	}
	default: LastKey.Reset(); ShowLeft = 0.f; break;
	}
}

void UA9CoachSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	if (!PC) { return; }
	const float Dt = FMath::Min(DeltaTime, 0.1f);
	Cooldown -= Dt;
	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	AAstronautPawn* Pilot = Cast<AAstronautPawn>(PC->GetPawn());
	ASpacecraftActor* Craft = Pilot ? Cast<ASpacecraftActor>(Pilot->GetAttachParentActor()) : nullptr;
	const bool bWant = Aether9CVars::IsSimpleMode() && !TestPilotOn() && Craft && !(Menu && Menu->IsMenuOpen()) && !Pilot->IsMenuLookActive();
	if (bWant && !Card)
	{
		Card = CreateWidget<UA9CoachWidget>(PC, UA9CoachWidget::StaticClass());
		if (Card) { Card->SetVisibility(ESlateVisibility::HitTestInvisible); Card->AddToViewport(6); }
	}
	if (!Card) { return; }
	Card->Clock += Dt;
	if (Card->Head != Card->SeenHead) { Card->SeenHead = Card->Head; Card->Age = 0.f; } else { Card->Age += Dt; }
	bool bShow = false;
	Card->bSchool = InSchool();
	const UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>();
	if (bWant && Story)
	{
		const EA9StoryPhase P = Story->GetPhase();
		if (InSchool())
		{
			if (P == EA9StoryPhase::Boot && LastPhase != static_cast<uint8>(P)) { LessonNo = -1; bFlew = false; Card->Done.Reset(); DoneLeft = 0.f; }
			LastPhase = static_cast<uint8>(P);
			if (P == EA9StoryPhase::Descent) { Lesson(Dt, Craft, Pilot); bShow = true; Tail = 0.f; }
			else if (P == EA9StoryPhase::Outcome)
			{
				Tail += Dt;
				Card->Done.Reset(); Card->Hold = 0.f;
				if (Tail > 2.f)
				{
					const bool bOk = Story->GetVerdict() != EA9LandingVerdict::Failed;
					if (bOk && !bFlew) { bFlew = true; A9FlightLog::AddStat(TEXT("School")); UE_LOG(LogA9Coach, Display, TEXT("[A9] Okul bitti: ay'a inildi")); }
					Card->Step = bOk ? LessonCount : LessonCount - 1;
					Show(bOk ? TEXT("You landed on the Moon") : TEXT("That was too hard"), bOk ? TEXT("That is all you need: the left stick to go, one button to say yes. Press it to see your missions.") : TEXT("It happens. Press the button to try again."), EA9Glyph::A);
					bShow = true;
					if (Use(this) || Tail > 22.f)
					{
						Tail = -100.f;
						if (bOk) { if (UA9MenuSubsystem* M = World->GetSubsystem<UA9MenuSubsystem>()) { M->ReturnFromEarthReturn(); } }
						else { Craft->GetGuidanceComputer()->PressKey(EDSKYKey::Proceed); }
					}
				}
			}
		}
		else { Flight(Dt, Craft, Pilot); ShowLeft -= Dt; bShow = ShowLeft > 0.f && (Card->Glyph != EA9Glyph::A || !UA9PadGuide::Gate(this, TEXT("E: ") + Card->Head).IsEmpty()); }
	}
	Card->Alpha = FMath::FInterpTo(Card->Alpha, bShow ? 1.f : 0.f, Dt, bShow ? 8.f : 14.f);
	if (!bWant) { Card->Alpha = 0.f; }
	Card->Redraw();
}

FString UA9CoachSubsystem::Debug(const TArray<FString>& Args)
{
	if (Args.Num() > 1 && Args[0] == TEXT("adim")) { LessonNo = FMath::Clamp(FCString::Atoi(*Args[1]), 0, LessonCount - 1); LessonTime = Good = DoneLeft = 0.f; }
	return FString::Printf(TEXT("okul %d ders %d (%.1f sn, %.2f) kart '%s' gorunur %.2f"), InSchool() ? 1 : 0, LessonNo, LessonTime, Good, Card ? *Card->Head : TEXT("-"), Card ? Card->Alpha : 0.f);
}

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdSchool(TEXT("a9.Okul"), TEXT("Uçuş okulu: durum | adim <n>"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UA9CoachSubsystem* C = World ? World->GetSubsystem<UA9CoachSubsystem>() : nullptr) { UE_LOG(LogA9Coach, Display, TEXT("[A9] %s"), *C->Debug(Args)); }
	}));
}
