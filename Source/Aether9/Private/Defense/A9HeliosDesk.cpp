// A9HeliosDesk.cpp

#include "Defense/A9HeliosDesk.h"

#include "Blueprint/UserWidget.h"
#include "Defense/A9CometRun.h"
#include "Defense/A9Helios.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Sound/SoundBase.h"
#include "UI/A9BaseBoardWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Helios, Log, All);

namespace
{
	constexpr double QuietHours = 40.0, NextHours = 72.0, SisterHours = 240.0;
	const TCHAR* const NearText[] = { TEXT("9.9 Sun radii"), TEXT("14 Sun radii") };
	const TCHAR* const WheelText[] = { TEXT("Before the silence only"), TEXT("Whenever they are nearly full"), TEXT("Wait for our word") };
	const TCHAR* const LightText[] = { TEXT("Note it, carry on"), TEXT("Turn away from the light"), TEXT("Stop everything, only survive") };
	const TCHAR* const PanelText[] = { TEXT("Pulled in"), TEXT("Halfway"), TEXT("Fully out") };
	const TCHAR* const MemoryText[] = { TEXT("Magnetic field"), TEXT("Particles"), TEXT("Pictures") };

	/** Güneş'ten uzaklık: en yakın noktadan T saniye uzakta (Kepler). */
	double Distance(double T, double Near, double Far)
	{
		const double A = (Near + Far) * 0.5, Ecc = (Far - Near) / (Far + Near), M = FMath::Sqrt(A9Helios::SunMu / (A * A * A)) * T;
		double E = M;
		for (int32 i = 0; i < 24; ++i) { E -= (E - Ecc * FMath::Sin(E) - M) / (1.0 - Ecc * FMath::Cos(E)); }
		return A * (1.0 - Ecc * FMath::Cos(E));
	}
}

A9Helios::FOutcome A9Helios::Fly(const FA9HeliosRecord& R)
{
	FOutcome Q;
	const double Near = (R.Near == 0 ? 9.86 : 14.0) * SunRadius, Far = 0.73 * Au;
	FPointing P;
	P.Stored = R.Wheels == 0 ? 0.0 : 1.5;
	bool bSafe = false, bGrain = false, bFull = false, bLitOne = false, bLitTwo = false, bBurnt = false;
	double Soak = 0.0, Away = 0.0;
	int32 Dumps = 0, Fills = 0, Slips = 0;
	constexpr double Scramble = 7200.0;                       // telaşla dönüş: iki saat ölçüm yok
	auto Say = [&Q](double Hour, const TCHAR* What) { Q.Lines.Add(Hour < 0.0 ? FString::Printf(TEXT("%.0f h before   %s"), -Hour, What) : FString::Printf(TEXT("%.0f h after   %s"), Hour, What)); };
	const int32 Steps = static_cast<int32>(QuietHours * 3600.0);
	double Dist = Near;
	for (int32 i = 0; i < Steps; ++i)
	{
		const double T = i - Steps * 0.5, Hour = T / 3600.0;
		if (i % 60 == 0) { Dist = Distance(T, Near, Far); }
		P.Step(1.0, Dist);
		if (!bFull && FMath::Abs(P.Stored) >= FPointing::Capacity * 0.98) { bFull = true; if (Fills++ == 0) { Say(Hour, TEXT("Wheels are full")); } }
		if (R.Wheels == 1 && FMath::Abs(P.Stored) > FPointing::Capacity * 0.9) { Q.Fuel += P.Dump(); ++Dumps; Away = 1200.0; }
		if (bFull && FMath::Abs(P.Stored) < FPointing::Capacity * 0.5) { bFull = false; }
		// Üç saat sonra bir toz tanesi bir algılayıcıya çarpar: ışık yokken "ışık" der.
		if (!bGrain && Hour > 3.0)
		{
			bGrain = true;
			Say(Hour, TEXT("Sensor 4 sees light. The other six see nothing"));
			if (R.One == 1) { P.Error += 1.3; Away = Scramble; Say(Hour, TEXT("By your order it turned away. There was no light. Now there is")); }
			else if (R.One == 2) { bSafe = true; Say(Hour, TEXT("By your order everything stopped, for one grain of dust")); }
		}
		const double Tilt = FMath::Abs(P.Error), Allowed = Tolerance(Dist, 1.2, 0.8, 3.0);
		if (!bLitOne && Tilt > 1.0)
		{
			bLitOne = true;
			if (R.One == 2) { const bool bNew = !bSafe; bSafe = true; Q.Fuel += P.Dump() * 1.5; P.Error = P.Rate = 0.0; if (bNew) { Say(Hour, TEXT("First true light. It stopped everything and straightened up")); } }
			else if (R.One == 1 && bFull) { Q.Fuel += P.Dump() * 1.5; P.Error = P.Rate = 0.0; Away = Scramble; if (Slips++ == 0) { Say(Hour, TEXT("First true light. It turned back into the shade")); } }
		}
		if (Tilt > Allowed)
		{
			if (!bLitTwo && Slips++ == 0) { Say(Hour, TEXT("Two sensors see light. The shade has slipped")); }
			if (R.Two == 0) { Soak += FMath::Min(1.0, (Tilt - Allowed) / 1.5) * Flux(Dist) / 476.0; }
			else { Soak += 20.0 / 60.0; Q.Fuel += P.Dump() * 1.5; P.Error = P.Rate = 0.0; Away = Scramble; if (!bLitTwo && Slips == 1) { Say(Hour, R.Two == 1 ? TEXT("By your order it turned back into the shade") : TEXT("It turned back and switched the instruments off")); } bSafe |= R.Two == 2; }
			bLitTwo = true;
			if (P.Error > 25.0) { P.Error = 25.0; P.Rate = 0.0; }
		}
		else if (Tilt < 0.5) { bLitOne = false; bLitTwo = false; }
		// Işığa çıkan kutu yaklaşık yarım saat dayanır (kendi kütlesi ve yüzeyiyle; uydurma sonda için tahmin).
		if (Soak > 1800.0) { Q.bLost = true; Say(Hour, TEXT("Last words: the box behind the shield is at 160 C")); return Q; }
		if (!bBurnt && R.Panel == 2 && Flux(Dist) > 180.0) { bBurnt = true; Say(Hour, TEXT("The panels are too hot. Half the cells are gone")); }
		Away = FMath::Max(0.0, Away - 1.0);
		Q.Dark += Away > 0.0 ? 1.0 / 60.0 : 0.0;
		const double Power = R.Panel == 0 ? 0.55 : (R.Panel == 1 ? 1.0 : (bBurnt ? 0.45 : 1.0));
		if (!bSafe && Away <= 0.0) { Q.Gigabits += 0.55 / 3600.0 * 1.5 * Power * (Dist < 15.0 * SunRadius ? 1.8 : 0.8); }
	}
	Q.Hot = Soak;
	if (Slips > 1) { Q.Lines.Add(FString::Printf(TEXT("The shade slipped %d times. Each time cost two hours"), Slips)); }
	if (Dumps > 0) { Q.Lines.Add(FString::Printf(TEXT("Wheels emptied %d times, %.0f min without measuring"), Dumps, Q.Dark)); }
	return Q;
}

bool A9Helios::DeskTest(FString& Out)
{
	FA9HeliosRecord Good, Lazy, Jumpy, Shy, Hot;
	Good.Wheels = 1; Good.One = 0; Good.Two = 1; Good.Panel = 1;
	Lazy = Good; Lazy.Wheels = 0; Lazy.Two = 0;
	Jumpy = Good; Jumpy.One = 1;
	Shy = Good; Shy.One = 2;
	Hot = Good; Hot.Panel = 2;
	const FOutcome A = Fly(Good), B = Fly(Lazy), C = Fly(Jumpy), D = Fly(Shy), E = Fly(Hot);
	Out = FString::Printf(TEXT("iyi emir %.0f Gbit, kayıp %d (%d satır); dolu tekerlek ve önemseme: kayıp %d; tek algılayıcıya dönen %.0f; duran %.0f; panel dışarıda %.0f Gbit"),
		A.Gigabits, A.bLost, A.Lines.Num(), B.bLost, C.Gigabits, D.Gigabits, E.Gigabits);
	return !A.bLost && B.bLost && !D.bLost && D.Gigabits < A.Gigabits * 0.8 && E.Gigabits < A.Gigabits * 0.8 && A.Gigabits > 20.0 && Fly(Good).Gigabits == A.Gigabits;
}

// ---------------------------------------------------------------------------

FA9HeliosRecord& UA9HeliosDesk::Rec() { return A9LunarMemory::Get().Helios; }

void UA9HeliosDesk::Advance(double Hours)
{
	FA9HeliosRecord& R = Rec();
	if (R.Stage == 0 || R.Stage == 2 || Hours < R.Until) { return; }
	if (R.Stage == 3) { R.Stage = 0; R.Report.Reset(); A9LunarMemory::Save(); return; }
	const A9Helios::FOutcome Q = A9Helios::Fly(R);
	R.Report = Q.Lines;
	++R.Passes;
	if (Q.bLost) { ++R.Lost; A9FlightLog::AddStat(TEXT("HeliosLost")); }
	else
	{
		R.Gigabits += static_cast<float>(Q.Gigabits);
		// Bellek sınırlı: seçilen tür tam gelir; bol veri varsa ikincisi de sığar.
		R.Found |= 1 << R.Memory;
		if (Q.Gigabits > 45.0) { R.Found |= 1 << ((R.Memory + 1) % 3); }
		R.Report.Add(FString::Printf(TEXT("%.0f gigabits, %.0f hours to send home"), Q.Gigabits, A9Helios::DownlinkHours(Q.Gigabits, 555.0)));
		A9FlightLog::AddStat(TEXT("HeliosPasses"));
	}
	R.Stage = Q.bLost ? 3 : 2;
	R.Until = Hours + (Q.bLost ? SisterHours : 0.0);
	A9LunarMemory::Save();
	UE_LOG(LogA9Helios, Display, TEXT("[A9] HELIOS geçişi: kayıp %d, %.0f Gbit, yakıt %.3f kg, ışıkta %.0f s"), Q.bLost, Q.Gigabits, Q.Fuel, Q.Hot);
}

void UA9HeliosDesk::Open()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (bOpen || !PC) { return; }
	if (!Board) { Board = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass()); }
	if (!Board) { return; }
	Board->Place = TEXT("ITV-01");
	Board->SetVisibility(ESlateVisibility::HitTestInvisible);
	Board->AddToViewport(11);
	bOpen = true;
	bRock = false;
	Pick = 1;
	Advance(A9LunarMemory::Get().Base.Hours);
	Fill();
}

void UA9HeliosDesk::Close()
{
	if (Board) { Board->bOpen = false; Board->Redraw(); Board->RemoveFromParent(); }
	bOpen = false;
}

void UA9HeliosDesk::EndPlay(const EEndPlayReason::Type Reason) { Close(); Board = nullptr; Super::EndPlay(Reason); }

void UA9HeliosDesk::Fill()
{
	if (bRock) { FillRock(); return; }
	const FA9HeliosRecord& R = Rec();
	const double Hours = A9LunarMemory::Get().Base.Hours;
	Board->bOpen = true;
	Board->Rows.Reset(); Board->Side.Reset();
	Board->Title = TEXT("HELIOS-9");
	Board->Foot = TEXT("Up / Down: choose      E or Enter: confirm      Q or Backspace: close");
	auto Add = [this](const FString& T, const FString& V, bool bCan = true, bool bHead = false) { FA9BoardRow& X = Board->Rows.AddDefaulted_GetRef(); X.Text = T; X.Value = V; X.bEnabled = bCan; X.bHead = bHead; };
	if (R.Stage == 1)
	{
		Board->Sub = TEXT("BEHIND THE SUN      NO SIGNAL");
		Add(TEXT("IT IS ALONE NOW"), TEXT(""), true, true);
		Add(TEXT("We hear from it again in"), FString::Printf(TEXT("%.0f hours"), FMath::Max(0.0, R.Until - Hours)));
		Board->Side = { TEXT("#Silence"), TEXT("Nobody can reach it. It has only the orders you wrote."), TEXT(""), TEXT("Work, or sleep. It will call when it comes out.") };
	}
	else if (R.Stage >= 2)
	{
		Board->Sub = R.Stage == 2 ? TEXT("IT CAME OUT") : TEXT("NO SIGNAL SINCE THE PASS");
		Add(TEXT("WHAT IT DID, HOUR BY HOUR"), TEXT(""), true, true);
		Add(R.Stage == 2 ? TEXT("Write new orders") : TEXT("The sister probe arrives in"), R.Stage == 2 ? FString() : FString::Printf(TEXT("%.0f days"), FMath::Max(0.0, (R.Until - Hours) / 24.0)), R.Stage == 2);
		Board->Side = R.Report;
		if (R.Stage == 2)
		{
			Board->Side.Add(TEXT(""));
			Board->Side.Add(TEXT("#What we learned"));
			if (R.Memory == 0) { Board->Side.Add(TEXT("The field flips back on itself for minutes at a time, like a bent stream.")); }
			else if (R.Memory == 1) { Board->Side.Add(TEXT("The wind from the Sun gets its last push here, not at the surface.")); }
			else { Board->Side.Add(TEXT("Streamers pass on both sides of the probe. It is flying through them.")); }
		}
	}
	else
	{
		Board->Sub = FString::Printf(TEXT("SOLAR PROBE      PASS %d      %.0f GIGABITS HOME"), R.Passes + 1, R.Gigabits);
		Add(TEXT("ORDERS FOR THE TIME WE CANNOT HEAR IT"), TEXT(""), true, true);
		Add(TEXT("How near"), NearText[R.Near % 2]);
		Add(TEXT("Empty the wheels"), WheelText[R.Wheels % 3]);
		Add(TEXT("One sensor sees light"), LightText[R.One % 3]);
		Add(TEXT("Two sensors see light"), LightText[R.Two % 3]);
		Add(TEXT("Solar panels"), PanelText[R.Panel % 3]);
		Add(TEXT("Memory is kept for"), MemoryText[R.Memory % 3]);
		Add(TEXT("SEND"), TEXT(""), true, true);
		Add(TEXT("Send the orders and let it go"), FString::Printf(TEXT("%.0f hours of silence"), QuietHours));
		Add(TEXT("COMET NIVIS"), TEXT(""), true, true);
		Add(TEXT("Let the lander go"), R.Comet & 16 ? FString::Printf(TEXT("%d of 4 answers home"), FMath::CountBits(static_cast<uint64>(R.Comet & 15))) : FString(TEXT("Waiting above it")), AA9CometRun::Ready());
		Board->Side.Add(TEXT("#The place"));
		const double Dist = (R.Near == 0 ? 9.86 : 14.0) * A9Helios::SunRadius;
		Board->Side.Add(FString::Printf(TEXT("Sunlight %.0f times ours. Shield %.0f C."), A9Helios::Flux(Dist), A9Helios::FaceTemp(Dist)));
		Board->Side.Add(FString::Printf(TEXT("The shade forgives %.1f degrees."), A9Helios::Tolerance(Dist, 1.2, 0.8, 3.0)));
		Board->Side.Add(TEXT(""));
		Board->Side.Add(TEXT("#The wheels"));
		Board->Side.Add(TEXT("Sunlight pushes on the shield. Spinning wheels hold it straight, and fill up in about four hours close in. Full wheels cannot hold anything."));
		Board->Side.Add(TEXT(""));
		Board->Side.Add(TEXT("#Sensors"));
		Board->Side.Add(TEXT("Seven, just inside the shade. Dust is fast there."));
	}
	Add(TEXT("ROCK A9-NEO-442"), TEXT(""), true, true);
	Add(TEXT("Open the file"), A9LunarMemory::Get().Rock.Stage ? FString(TEXT("It has passed")) : FString::Printf(TEXT("day %.0f of 426"), A9LunarMemory::Get().Rock.Day));
	Pick = FMath::Clamp(Pick, 0, Board->Rows.Num() - 1);
	if (Board->Rows[Pick].bHead) { ++Pick; }
	Board->Selected = Pick;
	Board->Redraw();
}

void UA9HeliosDesk::Press()
{
	if (bRock) { PressRock(); return; }
	FA9HeliosRecord& R = Rec();
	if (!Board->Rows.IsValidIndex(Pick) || !Board->Rows[Pick].bEnabled) { return; }
	if (Board->Rows[Pick].Text == TEXT("Open the file")) { bRock = true; Pick = 1; Fill(); return; }
	auto Turn = [](uint8& V, int32 N) { V = static_cast<uint8>((V + 1) % N); };
	if (R.Stage == 2) { R.Stage = 0; R.Report.Reset(); Pick = 1; }
	else if (R.Stage == 0)
	{
		switch (Pick)
		{
		case 1: Turn(R.Near, 2); break;
		case 2: Turn(R.Wheels, 3); break;
		case 3: Turn(R.One, 3); break;
		case 4: Turn(R.Two, 3); break;
		case 5: Turn(R.Panel, 3); break;
		case 6: Turn(R.Memory, 3); break;
		case 8:
			R.Stage = 1;
			R.Until = A9LunarMemory::Get().Base.Hours + QuietHours;
			if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(TEXT("HE_Sent"), true); }
			break;
		case 10: Close(); Comet = AA9CometRun::Open(GetWorld()); return;
		default: return;
		}
	}
	else { return; }
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"))) { UGameplayStatics::PlaySound2D(this, S, 0.35f); }
	A9LunarMemory::Save();
	Fill();
}

void UA9HeliosDesk::Work()
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!bOpen || !PC || !Board) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	if (Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right })) { if (!bRock) { Close(); return; } bRock = false; Pick = 1; }
	const int32 D = Hit({ EKeys::Down, EKeys::S, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down }) ? 1 : (Hit({ EKeys::Up, EKeys::W, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up }) ? -1 : 0);
	if (D) { for (int32 i = 0; i < Board->Rows.Num(); ++i) { Pick = (Pick + D + Board->Rows.Num()) % Board->Rows.Num(); if (!Board->Rows[Pick].bHead) { break; } } }
	if (Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom })) { Press(); if (!bOpen) { return; } }
	Advance(A9LunarMemory::Get().Base.Hours);
	Fill();
}

FString UA9HeliosDesk::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	auto N = [&Args](int32 i) { return Args.IsValidIndex(i) ? FCString::Atoi(*Args[i]) : 0; };
	if (A == TEXT("ac")) { Open(); }
	else if (A == TEXT("kapat")) { Close(); }
	else if (A == TEXT("nivis") && bOpen) { Pick = 10; Press(); }
	else if (A == TEXT("kaya") && bOpen) { bRock = true; if (N(1) > 0) { Pick = N(1); Press(); } else { Pick = 1; Fill(); } return FString::Join(A9LunarMemory::Get().Rock.Report, TEXT(" | ")); }
	else if (A == TEXT("gor")) { Watch(true); }
	else if (A == TEXT("emir")) { FA9HeliosRecord& R = Rec(); R.Near = N(1); R.Wheels = N(2); R.One = N(3); R.Two = N(4); R.Panel = N(5); R.Memory = N(6); }
	else if (A == TEXT("yolla") && bOpen) { Pick = 8; Press(); }
	else if (A == TEXT("bitir")) { Rec().Until = 0.0; Advance(A9LunarMemory::Get().Base.Hours); }
	const FA9HeliosRecord& R = Rec();
	return FString::Printf(TEXT("aşama %d, geçiş %d, kayıp %d, %.0f Gbit, bulgu %d, rapor %s"), R.Stage, R.Passes, R.Lost, R.Gigabits, R.Found, *FString::Join(R.Report, TEXT(" | ")));
}
