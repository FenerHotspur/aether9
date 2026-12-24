// A9Tablet.cpp

#include "UI/A9Tablet.h"

#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Gamepad/A9Gamepad.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Language/A9Language.h"
#include "Mission/A9MissionProgram.h"
#include "Operations/A9Operations.h"
#include "Photo/A9PhotoSubsystem.h"
#include "Radio/A9RadioSubsystem.h"
#include "Rendering/DrawElements.h"
#include "Semiotic/A9Semiotic.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "UI/A9MenuSubsystem.h"
#include "UI/A9Type.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Tablet, Log, All);

namespace
{
	// Resimdeki cam, 0-1 (Tools/a9_tablet_uret.py: kamera 24, mercek 100, algılayıcı 36).
	constexpr double GlassL = 0.1545, GlassR = 0.7638, GlassT = 0.1840, GlassB = 0.7850;
	const TCHAR* const PageNames[UA9TabletSubsystem::PagesN] = { TEXT("MISSION"), TEXT("SHIP"), TEXT("LOG") };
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

	// Aşağıdan ele gelir, elde çok hafif oynar.
	const double E = FMath::InterpEaseOut(0.0, 1.0, static_cast<double>(FMath::Clamp(Open, 0.f, 1.f)), 3.0);
	P.Alpha = static_cast<float>(FMath::Min(1.0, E * 1.6));
	P.Box(0, 0, P.S.X, P.S.Y, FLinearColor(0.f, 0.f, 0.f, 0.38f));
	const double H = FMath::Min(P.S.Y * 1.02, P.S.X * 0.62), W = H * 4.0 / 3.0;
	// Tam piksele oturur: nokta ızgarası kayarken titremesin.
	const double X0 = FMath::RoundToDouble((P.S.X - W) * 0.5 + FMath::PerlinNoise1D(Clock * 0.21f) * 5.0 * K), Y0 = FMath::RoundToDouble((P.S.Y - H) * 0.5 + (1.0 - E) * P.S.Y * 0.75 + FMath::PerlinNoise1D(Clock * 0.27f + 9.f) * 6.0 * K);
	auto Image = [&](const FSlateBrush& B, double X, double Y, double Ww, double Hh, float A, int32 Up)
	{
		FSlateDrawElement::MakeBox(Out, Layer + Up, G.ToPaintGeometry(FVector2f(static_cast<float>(Ww), static_cast<float>(Hh)), FSlateLayoutTransform(FVector2f(static_cast<float>(X), static_cast<float>(Y)))), &B, ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, A * P.Alpha));
	};
	if (Body) { Image(BodyBrush, X0, Y0, W, H, 1.f, 1); } else { P.Box(X0 + W * 0.07, Y0 + H * 0.09, W * 0.86, H * 0.82, FLinearColor(0.05f, 0.055f, 0.05f), 1); }

	// ---- Camın içi. Yazı, açılırken ve sayfa değişince tüp gibi ısınır.
	P.Layer = Layer + 2;
	const double L = X0 + W * GlassL + 34.0 * K, R = X0 + W * GlassR - 34.0 * K, Top = Y0 + H * GlassT + 24.0 * K, Bot = Y0 + H * GlassB - 24.0 * K, Wide = R - L;
	const float Warm = FMath::Clamp(Turned / 0.35f, 0.f, 1.f), Flick = 0.97f + 0.03f * FMath::Sin(Clock * 47.f);
	const float All = P.Alpha;
	P.Alpha = All * Warm * Flick;
	// Tek renk, beyaza yakın açık yeşil (elektrolüminesan panel; Apollo DSKY'si de böyleydi): önem parlaklıkla, durum şekille ve yanıp sönmeyle anlatılır.
	const FLinearColor Ink(0.60f, 0.92f, 0.66f), Soft(0.155f, 0.36f, 0.20f), Rule(0.060f, 0.155f, 0.082f), Hot(0.86f, 1.f, 0.88f);
	const double Kt = K * 1.32;
	auto Px = [&](double N) { return Font(EFace::Mono, N * Kt); };
	P.bPlasma = true;
	P.Box(X0 + W * GlassL, Y0 + H * GlassT, W * (GlassR - GlassL), H * (GlassB - GlassT), FLinearColor(0.05f, 0.22f, 0.10f, 0.085f));   // katmanın zemin ışıması
	double X = L;
	for (int32 i = 0; i < UA9TabletSubsystem::PagesN; ++i)
	{
		const bool bOn = i == T->Page;
		const double Tw = P.Text(Tr(PageNames[i]), Px(16.0), X, Top, bOn ? Hot : Soft, 0.0, false);
		if (bOn) { P.Box(X, Top + 28.0 * Kt, Tw - 3.0 * Kt, 2.0 * Kt, Hot, 1); }
		X += Tw + 34.0 * Kt;
	}
	P.Box(L, Top + 32.0 * Kt, Wide, 1.0, Rule);
	double Y = Top + 56.0 * Kt;
	auto Para = [&](const FString& Raw, const FSlateFontInfo& F, const FLinearColor& C, double Step, double Indent, int32 Max)
	{
		int32 N = 0;
		for (const FString& Row : P.Wrap(Raw, F, Wide - Indent)) { if (N++ >= Max || Y + Step > Bot) { break; } P.Text(Row, F, L + Indent, Y, C, 0.0, false); Y += Step; }
	};
	auto Head = [&](const TCHAR* N) { P.Text(Tr(N), Px(12.0), L, Y, Soft, 0.0, false); Y += 22.0 * Kt; };
	const double Clk = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	auto Ago = [&](double At) { const int32 S = FMath::Max(0, FMath::FloorToInt32(Clk - At)); return S < 60 ? FString::Printf(TEXT("-0:%02d"), S) : FString::Printf(TEXT("-%d:%02d"), S / 60, S % 60); };

	if (T->Page == 0)
	{
		const UA9MissionProgram* Pr = GetWorld() ? GetWorld()->GetSubsystem<UA9MissionProgram>() : nullptr;
		const FA9MissionSpec* M = Pr ? Pr->GetActive() : nullptr;
		if (M)
		{
			Para(Tr(M->Title), Px(34.0), Ink, 44.0 * Kt, 0.0, 2);
			Para(Tr(M->Objective), Px(17.0), Soft, 25.0 * Kt, 0.0, 3);
			Y += 20.0 * Kt;
		}
		Head(TEXT("NOW"));
		if (T->Now.IsEmpty()) { Para(Tr(TEXT("Nothing to do. Look around.")), Px(25.0), Ink, 34.0 * Kt, 22.0 * Kt, 1); }
		else
		{
			const double R0 = 5.0 * Kt, Cy = Y + 17.0 * Kt;
			P.Line({ FVector2D(L + R0, Cy - R0), FVector2D(L + R0 * 2, Cy), FVector2D(L + R0, Cy + R0), FVector2D(L, Cy), FVector2D(L + R0, Cy - R0) }, Hot, 2.0);
			Para(A9Language::T(A9Gamepad::Prompt(T->Now)), Px(26.0), Ink, 35.0 * Kt, 22.0 * Kt, 3);
			if (!T->Why.IsEmpty()) { Para(A9Gamepad::Names(A9Language::T(T->Why)), Px(17.0), Soft, 25.0 * Kt, 22.0 * Kt, 4); }
		}
		if (!T->Hand.IsEmpty() && FPlatformTime::Seconds() - T->HandAt < 1.0)
		{
			Y += 12.0 * Kt;
			const FString Do = A9Language::T(A9Gamepad::Prompt(T->Hand));
			P.Prompt(Do, L + 22.0 * Kt + P.PromptWidth(Do, 21.0) * 0.5, Y, 21.0, Ink, Hot);
			Y += 34.0 * Kt;
		}
		Y += 20.0 * Kt;
		if (T->Before.Num() && Y + 60.0 * Kt < Bot)
		{
			Head(TEXT("BEFORE"));
			for (int32 i = T->Before.Num() - 1; i >= 0 && Y + 26.0 * Kt < Bot; --i)
			{
				P.Text(Ago(T->Before[i].At), Px(12.0), R, Y + 3.0 * Kt, Rule, 1.0, false);
				const FSlateFontInfo F = Px(17.0);
				P.Text(P.Wrap(A9Language::T(A9Gamepad::Prompt(T->Before[i].Text)), F, Wide - 110.0 * Kt)[0], F, L + 22.0 * Kt, Y, Soft, 0.0, false);
				Y += 26.0 * Kt;
			}
		}
	}
	else if (T->Page == 1)
	{
		// Yalnız pilotun içinde oturduğu geminin gerçek değerleri; başka yerde uydurma sayı yok.
		const APlayerController* PC = GetOwningPlayer();
		const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		const ASpacecraftActor* Craft = Pawn ? Cast<ASpacecraftActor>(Pawn->GetAttachParentActor()) : nullptr;
		const UShipSystemsComponent* Sys = Craft ? Craft->FindComponentByClass<UShipSystemsComponent>() : nullptr;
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
				P.Text(Row, Px(20.0), L, Y, Ink, 0.0, false);
				P.Box(L, Y + 30.0 * Kt, Wide, 1.0, Rule);
				Y += 42.0 * Kt;
			}
		}
		if (Sys)
		{
			bAny = true;
			const FShipSystemsState& Q = Sys->GetState();
			struct FBar { const TCHAR* Name; float V; FString Read; EA9State St; };
			auto Level = [](float V) { return V < 0.08f ? EA9State::Critical : (V < 0.20f ? EA9State::Caution : EA9State::Normal); };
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
				for (const FVector2D& V : A9Semiotic::Shape(B.St)) { Sh.Add(FVector2D(L + 8.0 * Kt, Y + 13.0 * Kt) + V * 7.0 * Kt); }
				if (Sh.Num()) { Sh.Add(FVector2D(Sh[0])); P.Line(Sh, C, 1.8); }
				P.Text(Tr(B.Name), Px(18.0), L + 30.0 * Kt, Y, Ink, 0.0, false);
				P.Text(B.Read, Px(16.0), R, Y + 2.0 * Kt, C, 1.0, false);
				P.Box(L + 30.0 * Kt, Y + 32.0 * Kt, Wide - 30.0 * Kt, 3.0 * Kt, Rule);
				P.Box(L + 30.0 * Kt, Y + 32.0 * Kt, (Wide - 30.0 * Kt) * FMath::Clamp(B.V, 0.f, 1.f), 3.0 * Kt, C, 1);
				Y += 60.0 * Kt;
			}
			if (Y + 24.0 * Kt < Bot) P.Text(FString::Printf(TEXT("%s %s     %s %s"), *Tr(TEXT("MAIN BUS A")), *Tr(Q.bBusAPowered ? TEXT("ON") : TEXT("OFF")), *Tr(TEXT("MAIN BUS B")), *Tr(Q.bBusBPowered ? TEXT("ON") : TEXT("OFF"))), Px(14.0), L + 30.0 * Kt, Y, Soft, 0.0, false);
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
			P.Text(Tr(*Q.Who), Px(12.0), L, Y, i == T->Log.Num() - 1 ? Hot : Soft, 0.0, false);
			P.Text(Ago(Q.At), Px(12.0), R, Y, Rule, 1.0, false);
			Y += 20.0 * Kt;
			Para(Tr(*Q.Text), Px(19.0), i == T->Log.Num() - 1 ? Ink : Soft, 27.0 * Kt, 0.0, 3);
			Y += 12.0 * Kt;
		}
	}
	// Üstte: panelin nokta ızgarası, sonra kalın cam: çatlak, çizik, parmak izi; en üstte elle birlikte kayan pencere yansıması.
	P.Alpha = All;
	P.bPlasma = false;
	const double Gx = X0 + W * GlassL, Gy = Y0 + H * GlassT, Gw = W * (GlassR - GlassL), Gh = H * (GlassB - GlassT);
	if (Dots) { Image(DotBrush, Gx, Gy, Gw, Gh, 1.f, 6); }
	if (Glass) { Image(GlassBrush, Gx, Gy, Gw, Gh, 1.f, 7); }
	if (Shine)
	{
		const float Su = 0.22f + 0.10f * FMath::PerlinNoise1D(Clock * 0.19f + 3.f) + 0.18f * (1.f - static_cast<float>(E)), Sv = 0.20f + 0.08f * FMath::PerlinNoise1D(Clock * 0.23f + 17.f) + 0.20f * (1.f - static_cast<float>(E));
		const_cast<FSlateBrush&>(ShineBrush).SetUVRegion(FBox2f(FVector2f(Su, Sv), FVector2f(Su + 0.56f, Sv + 0.56f)));
		Image(ShineBrush, Gx, Gy, Gw, Gh, 1.f, 8);
	}
	const bool bPad = A9Gamepad::IsPadActive();
	const FString Keys = (bPad ? A9Gamepad::Names(TEXT("LB / RB")) : FString(TEXT("A / D"))) + TEXT(": ") + Tr(TEXT("Page")) + TEXT("      ") + (bPad ? A9Gamepad::Names(TEXT("B")) : FString(TEXT("TAB"))) + TEXT(": ") + Tr(TEXT("Put away"));
	P.Layer = Layer + 9;
	P.Alpha = All * 0.85f;
	P.Prompt(Keys, P.S.X * 0.5, P.S.Y - 46.0 * K, 14.0, FA9Pen::Ivory, FA9Pen::Ivory);
	return Layer + 13;
}

FReply UA9TabletWidget::NativeOnKeyDown(const FGeometry& G, const FKeyEvent& E)
{
	UA9TabletSubsystem* T = Owner.Get();
	if (!T) { return FReply::Handled(); }
	const FKey K = E.GetKey();
	auto Is = [&K](std::initializer_list<FKey> L) { for (const FKey& X : L) { if (K == X) { return true; } } return false; };
	if (E.IsRepeat()) { return FReply::Handled(); }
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
	T->Now = Text; T->Why = InWhy; T->NowAt = At;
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
		// Panelin noktaları: 3 x 3 piksellik göz, iki kenarı koyu.
		W->Dots = UTexture2D::CreateTransient(3, 3, PF_B8G8R8A8);
		if (W->Dots)
		{
			W->Dots->Filter = TF_Nearest; W->Dots->SRGB = true; W->Dots->NeverStream = true; W->Dots->AddressX = W->Dots->AddressY = TA_Wrap;
			FTexture2DMipMap& Mip = W->Dots->GetPlatformData()->Mips[0];
			FColor* Px = static_cast<FColor*>(Mip.BulkData.Lock(LOCK_READ_WRITE));
			for (int32 i = 0; i < 9; ++i) { Px[i] = FColor(0, 0, 0, (i % 3 == 2 || i / 3 == 2) ? 118 : 0); }
			Mip.BulkData.Unlock();
			W->Dots->UpdateResource();
			W->DotBrush.SetResourceObject(W->Dots); W->DotBrush.ImageSize = FVector2D(3.0, 3.0); W->DotBrush.Tiling = ESlateBrushTileType::Both; W->DotBrush.DrawAs = ESlateBrushDrawType::Image;
		}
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
	if (bFree && !IsOpen())
	{
		// Kısa View; uzun basış radyodur. RB basılıyken kısa View bilgisayarın okuma sayfasını çevirir (A9PadSync).
		const bool bView = PC->IsInputKeyDown(EKeys::Gamepad_Special_Left);
		const bool bTap = !bView && ViewHeld > 0.f && ViewHeld < 0.45f && !PC->IsInputKeyDown(EKeys::Gamepad_RightShoulder);
		ViewHeld = bView ? ViewHeld + Dt : 0.f;
		if (PC->WasInputKeyJustPressed(EKeys::Tab) || bTap) { ViewHeld = 0.f; Toggle(); }
	}
	else { ViewHeld = 0.f; }
	if (Held && Held->IsInViewport())
	{
		Held->Clock += Dt; Held->Turned += Dt;
		Held->Open = FMath::Clamp(Held->Open + Dt * (bClosing ? -4.2f : 2.6f), 0.f, 1.f);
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
	return FString::Printf(TEXT("tablet %s, sayfa %d, iş '%s', neden '%s', önceki %d, telsiz %d, yazı tipi %s"), IsOpen() ? TEXT("elde") : TEXT("kapalı"), Page, *Now, *Why, Before.Num(), Log.Num(), A9Type::Ready() ? TEXT("tamam") : TEXT("EKSIK"));
}

namespace
{
	FAutoConsoleCommandWithWorldAndArgs CmdTablet(TEXT("a9.Tablet"), TEXT("Görev tableti: ac | kapat | sayfa <0-2> | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UA9TabletSubsystem* T = World ? World->GetSubsystem<UA9TabletSubsystem>() : nullptr) { UE_LOG(LogA9Tablet, Display, TEXT("[A9] %s"), *T->Debug(Args)); }
	}));
}
