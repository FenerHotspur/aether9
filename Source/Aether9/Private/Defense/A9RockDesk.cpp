// A9RockDesk.cpp
// Sonda masasının ikinci sayfası: A9-NEO-442. Kurallar A9Rock'ta. Masanın kendi takvimi vardır: bir emir, dosyayı günlerce ileri alır.

#include "Core/Aether9CVars.h"
#include "Defense/A9HeliosDesk.h"
#include "Defense/A9Rock.h"
#include "Defense/A9RockStrike.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Sound/SoundBase.h"
#include "UI/A9BaseBoardWidget.h"

void UA9HeliosDesk::FillRock()
{
	const FA9RockRecord& R = A9LunarMemory::Get().Rock;
	Board->bOpen = true;
	Board->Rows.Reset(); Board->Side.Reset();
	Board->Title = TEXT("A9-NEO-442");
	Board->Foot = TEXT("Up / Down: choose      E or Enter: confirm      Q or Backspace: back");
	auto Add = [this](const FString& T, const FString& V, bool bCan = true, bool bHead = false) { FA9BoardRow& X = Board->Rows.AddDefaulted_GetRef(); X.Text = T; X.Value = V; X.bEnabled = bCan; X.bHead = bHead; };
	if (R.Stage == 1)
	{
		Board->Sub = TEXT("IT HAS PASSED");
		Add(TEXT("WHAT HAPPENED"), TEXT(""), true, true);
		Add(R.Report.Num() && R.Report.Last().Contains(TEXT("seven years")) ? TEXT("Seven years later: open the file again") : TEXT("Open the next file"), TEXT(""));
		Board->Side = R.Report;
	}
	else
	{
		Board->Sub = FString::Printf(TEXT("DARK ROCK      DAY %.0f OF %.0f"), R.Day, A9Rock::PassDay);
		Add(TEXT("LOOK"), TEXT(""), true, true);
		Add(TEXT("Ask the telescopes on the ground"), TEXT("10 days"));
		Add(TEXT("Ask the heat camera"), TEXT("10 days"));
		const bool bThere = R.ScoutDay >= 0.0 && R.Day >= R.ScoutDay;
		if (R.ScoutDay < 0.0) { Add(TEXT("Send the scout"), FString::Printf(TEXT("%.0f days to get there"), A9Rock::ScoutTrip), R.Day + A9Rock::ScoutTrip < A9Rock::PassDay); }
		else if (!bThere) { Add(TEXT("The scout is on its way"), FString::Printf(TEXT("there on day %.0f"), R.ScoutDay), false); }
		else if (!R.bMapped) { Add(TEXT("Map it from 10 km"), TEXT("10 days")); }
		else if (!R.bWeighed) { Add(TEXT("Go down to 1 km and weigh it"), TEXT("14 days")); }
		else { Add(TEXT("The scout stays and watches"), TEXT(""), false); }
		Add(TEXT("STRIKE"), TEXT(""), true, true);
		const bool bGone = R.LaunchDay >= 0.0;
		Add(TEXT("How many craft"), FString::FromInt(R.Craft), !bGone);
		Add(TEXT("Aim at"), R.Aim == 1 ? TEXT("The middle of the rock") : TEXT("The middle of the light"), R.bMapped);
		const double Hit = A9Rock::NextHit(R);
		if (!bGone) { Add(TEXT("Launch them"), FString::Printf(TEXT("first blow on day %.0f"), R.Day + A9Rock::CraftTrip), R.Day + A9Rock::CraftTrip < A9Rock::PassDay); }
		else if (Hit >= 0.0) { Add(FString::Printf(TEXT("Craft %d, day %.0f"), R.Next + 1, Hit), R.bTurnAway ? TEXT("Turn it away") : TEXT("Let it strike")); }
		else { Add(TEXT("No craft left"), TEXT(""), false); }
		Add(TEXT("TIME"), TEXT(""), true, true);
		const double Next = Hit >= 0.0 ? Hit : A9Rock::PassDay;
		const bool bScoutFirst = R.ScoutDay > R.Day && R.ScoutDay < Next;
		Add(TEXT("Wait"), bScoutFirst ? FString::Printf(TEXT("until the scout is there, day %.0f"), R.ScoutDay) : (Hit >= 0.0 ? FString::Printf(TEXT("until the next blow, day %.0f"), Next) : FString::Printf(TEXT("until it passes, day %.0f"), Next)));

		TArray<FString>& S = Board->Side;
		S.Add(TEXT("#What we know"));
		S.Add(FString::Printf(TEXT("Where it will pass: give or take %.0f km"), R.Track));
		S.Add(R.bWeighed ? FString::Printf(TEXT("Weight: %.1f million tonnes, give or take %.0f %%"), UE_DOUBLE_PI / 6.0 * FMath::Pow(A9Rock::Truth(R).DiameterM, 3.0) * A9Rock::Truth(R).Density * 1.0e-9, R.Mass * 100.0) : FString(TEXT("Weight: only a guess, 2 to 9 million tonnes")));
		S.Add(R.bMapped || R.bSeen ? (A9Rock::Truth(R).bLoose ? TEXT("Ground: a loose heap. A blow throws much out, and that pushes too") : TEXT("Ground: one hard piece. A blow throws little out")) : TEXT("Ground: nobody has seen it"));
		S.Add(FString::Printf(TEXT("Chance that it goes through a gap and comes back: %.0f %%"), A9Rock::Chance(R) * 100.0));
		S.Add(TEXT(""));
		S.Add(TEXT("#The gaps"));
		S.Add(TEXT("This time it misses the Earth. If it goes through a gap 120 km wide, the Earth bends its path and it hits years later."));
		if (R.Track < 1000.0) { S.Add(TEXT("There is a second gap, 70 km wide, 470 km further on. Too hard a push is also a mistake.")); }
		S.Add(TEXT(""));
		S.Add(TEXT("#The push"));
		const double First = Hit >= 0.0 ? Hit : R.Day + A9Rock::CraftTrip;
		const int32 Most = Aether9CVars::IsEasyMode() ? 3 : 1;
		if (!bGone || Hit >= 0.0)
		{
			for (int32 i = 1; i <= (bGone ? FMath::Min(Most, R.Craft - R.Next) : Most); ++i)
			{
				const FVector2D E = A9Rock::Expect(R, First, i);
				if (i == 1) { S.Add(FString::Printf(TEXT("One blow on day %.0f moves it %.0f to %.0f km"), First, E.X, E.Y)); }
				else if (i == 2) { S.Add(FString::Printf(TEXT("Two blows from day %.0f: %.0f to %.0f km"), First, E.X, E.Y)); }
				else { S.Add(FString::Printf(TEXT("Three blows from day %.0f: %.0f to %.0f km"), First, E.X, E.Y)); }
			}
		}
		if (R.Struck > 0) { S.Add(FString::Printf(TEXT("Blows so far: %d"), R.Struck)); }
		if (R.Struck > 0 && R.Beta > 0.0) { S.Add(FString::Printf(TEXT("They have moved it %.0f km by the day it passes"), R.Drift)); }
		if (R.Day < 118.0 && R.ScoutDay < 0.0) { S.Add(TEXT("")); S.Add(TEXT("From the ground it stands too close to the Sun to be seen.")); }
	}
	Pick = FMath::Clamp(Pick, 0, Board->Rows.Num() - 1);
	if (Board->Rows[Pick].bHead) { ++Pick; }
	Board->Selected = Pick;
	Board->Redraw();
}

void UA9HeliosDesk::PressRock()
{
	FA9RockRecord& R = A9LunarMemory::Get().Rock;
	if (!Board->Rows.IsValidIndex(Pick) || !Board->Rows[Pick].bEnabled || Board->Rows[Pick].bHead) { return; }
	auto Say = [this](const TCHAR* Line) { if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, true); } };
	const bool bPassed = R.Stage == 1;
	const uint8 Struck = R.Struck;
	if (bPassed)
	{
		const bool bBack = R.Report.Num() && R.Report.Last().Contains(TEXT("seven years"));
		FA9RockRecord New;
		New.Cleared = R.Cleared; New.Returned = R.Returned;
		New.File = bBack ? R.File : R.File + 1;
		// Aynı kaya geri dönerse öğrenilenler kalır.
		if (bBack) { New.bWeighed = R.bWeighed; New.bMapped = R.bMapped; New.Mass = R.Mass; New.Size = R.Size; New.Beta = R.Beta; New.Aim = R.Aim; New.Track = 400.0; }
		R = New;
		Pick = 1;
	}
	else
	{
		switch (Pick)
		{
		case 1: A9Rock::AskGround(R); break;
		case 2: A9Rock::AskHeat(R); break;
		case 3: if (R.ScoutDay < 0.0) { A9Rock::SendScout(R); } else if (!R.bMapped) { A9Rock::Map(R); } else { A9Rock::Weigh(R); } break;
		case 5: R.Craft = static_cast<uint8>(R.Craft % 3 + 1); break;
		case 6: R.Aim ^= 1; break;
		case 7: if (R.LaunchDay < 0.0) { A9Rock::Launch(R); Say(TEXT("RK_Launch")); } else { R.bTurnAway = !R.bTurnAway; } break;
		case 9:
		{
			const double Hit = A9Rock::NextHit(R), Next = Hit >= 0.0 ? Hit : A9Rock::PassDay;
			// Vuruş sırası geldiyse önce aracın gönderdiği resimler: sonuç onlardan sonra işlenir.
			if (Hit >= 0.0 && !R.bTurnAway && !(R.ScoutDay > R.Day && R.ScoutDay < Next) && !Strike.IsValid())
			{
				if (AA9RockStrike* V = AA9RockStrike::Open(GetWorld(), R)) { Close(); Strike = V; return; }
			}
			A9Rock::Wait(R, (R.ScoutDay > R.Day && R.ScoutDay < Next ? R.ScoutDay : Next) - R.Day);
			break;
		}
		default: return;
		}
		Outcome(Struck);
	}
	Click();
	A9LunarMemory::Save();
	Fill();
}

void UA9HeliosDesk::Watch(bool bNow)
{
	AA9RockStrike* V = Strike.Get();
	if (!V || !(bNow || V->IsOver())) { return; }
	V->Leave();
	Strike = nullptr;
	FA9RockRecord& R = A9LunarMemory::Get().Rock;
	const uint8 Was = R.Struck;
	const double Hit = A9Rock::NextHit(R);
	if (Hit >= 0.0) { A9Rock::Wait(R, Hit - R.Day); }
	A9LunarMemory::Save();
	Open();
	if (!bOpen) { return; }
	bRock = true;
	Pick = 7;
	Outcome(Was);
	Fill();
}

void UA9HeliosDesk::Click() { if (USoundBase* S = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik.SW_A9_SalterKlik"))) { UGameplayStatics::PlaySound2D(this, S, 0.35f); } }

void UA9HeliosDesk::Outcome(uint8 Was)
{
	FA9RockRecord& R = A9LunarMemory::Get().Rock;
	auto Say = [this](const TCHAR* Line) { if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, true); } };
	if (R.Stage == 1)
	{
		const bool bBack = R.Report.Num() && R.Report.Last().Contains(TEXT("seven years"));
		Say(bBack ? TEXT("RK_Back") : TEXT("RK_Clear"));
		A9FlightLog::AddStat(bBack ? TEXT("RockBack") : TEXT("RockCleared"));
		Pick = 1;
	}
	else if (R.Struck > Was) { Say(TEXT("RK_Strike")); }
}
