// A9OpsTravel.cpp
// Seyir bilgisayarının TRAVEL sayfası: hedef, yük, süre ve yolculuk şekli; bedeli gidilmeden önce görünür.

#include "Operations/A9OpsTerminal.h"

#include "Async/Async.h"
#include "Core/Aether9CVars.h"
#include "Gamepad/A9Gamepad.h"
#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Operations.h"
#include "Operations/A9VectorPen.h"
#include "Transit/A9TransitBook.h"

using namespace A9Transit;

namespace
{
	const FLinearColor TvFull(1.f, 1.f, 1.f, 1.f), TvMid(1.f, 1.f, 1.f, 0.62f), TvLow(1.f, 1.f, 1.f, 0.34f);   // tek fosfor: rengi tüpün malzemesi verir
	// Bu terminal Ay üssündedir: listede üssün kendisi yoktur.
	const int32 Goals[] = { EarthBase, Meridian, LunarOrbit, MarsOrbit, MarsSite };
	constexpr int32 GoalCount = UE_ARRAY_COUNT(Goals), Lines4 = 4;
}

void FA9OpsTerminal::AskWay(const FA9BaseRecord& B)
{
	ToPick = FMath::Clamp(ToPick, 0, GoalCount - 1);
	WayPick = FMath::Clamp(WayPick, 0, A9TransitBook::WayCount - 1);
	Trip.From = MoonBase; Trip.To = Goals[ToPick]; Trip.Day = A9Ops::Today(B); Trip.MoonDays = TripDays; Trip.Crew = 3;
	TripCargo = FMath::Clamp(TripCargo, 0.0, Limit(Trip));
	Trip.Cargo = TripCargo;
	Working.Reset();
	if (Trip.To < MarsOrbit) { Fare = Quote(Trip); return; }
	Fare = FQuote(); Fare.Why = Fine;
	const FAsk Copy = Trip;
	Working = MakeShared<TFuture<FQuote>, ESPMode::ThreadSafe>(Async(EAsyncExecution::ThreadPool, [Copy]() { return Quote(Copy); }));
}

bool FA9OpsTerminal::TravelKey(EA9OpsKey K, FA9BaseRecord& B)
{
	Refusal.Reset();
	if (K == EA9OpsKey::Back) { return false; }
	if (K == EA9OpsKey::Up) { Row = (Row + Lines4 - 1) % Lines4; return true; }
	if (K == EA9OpsKey::Down) { Row = (Row + 1) % Lines4; return true; }
	const int32 D = K == EA9OpsKey::Left || K == EA9OpsKey::FastLeft ? -1 : (K == EA9OpsKey::Right || K == EA9OpsKey::FastRight ? 1 : 0);
	if (D)
	{
		if (Row == 0) { ToPick = (ToPick + GoalCount + D) % GoalCount; }
		else if (Row == 1) { TripCargo += D * (K == EA9OpsKey::FastLeft || K == EA9OpsKey::FastRight ? 500.0 : 100.0); }
		else if (Row == 2) { TripDays = FMath::Clamp(TripDays + D * 0.25, 2.5, 4.5); }
		else { WayPick = (WayPick + A9TransitBook::WayCount + D) % A9TransitBook::WayCount; return true; }
		AskWay(B);
		return true;
	}
	if (K == EA9OpsKey::Enter)
	{
		if (Working || !A9TransitBook::Blocked(B, Fare, WayPick).IsEmpty()) { Noise = 3; return true; }
		Noise = 2;
		bGo = true;
	}
	return true;
}

void FA9OpsTerminal::DrawTravel(FA9VectorPen& P, const FA9BaseRecord& B) const
{
	const bool bEasy = Aether9CVars::IsEasyMode();
	const FString Why = !Refusal.IsEmpty() ? Refusal : Working ? FString() : A9TransitBook::Blocked(B, Fare, WayPick);

	// Ağ: duraklar ve aralarındaki yollar. Dolu çizgi izinli, kesik çizgi değil; seçilen yol parlaktır.
	const FVector2D At[StopCount] = { { 110, 268 }, { 270, 200 }, { 470, 268 }, { 610, 200 }, { 770, 268 }, { 910, 200 } };
	const int32 Pair[5][2] = { { EarthBase, Meridian }, { Meridian, LunarOrbit }, { LunarOrbit, MoonBase }, { LunarOrbit, MarsOrbit }, { MarsOrbit, MarsSite } };
	auto Used = [&](int32 X, int32 Y) { for (int32 i = 0; i < Fare.Count; ++i) { if ((Fare.Legs[i].From == X && Fare.Legs[i].To == Y) || (Fare.Legs[i].From == Y && Fare.Legs[i].To == X)) { return true; } } return false; };
	auto Way = [&](int32 X, int32 Y, bool bOpen)
	{
		const FVector2D U = (At[Y] - At[X]).GetSafeNormal() * 24.0, S = At[X] + U, E = At[Y] - U;
		const bool bUsed = Used(X, Y);
		if (bOpen) { P.Line(S, E, bUsed ? TvFull : TvLow, bUsed ? 1.8f : 1.f); } else { P.Dash(S, E, bUsed ? TvMid : TvLow, 9.f, 8.f, 1.f); }
	};
	for (int32 e = 0; e < 5; ++e) { Way(Pair[e][0], Pair[e][1], A9TransitBook::Needs(B, e).IsEmpty()); }
	if (Used(EarthBase, LunarOrbit)) { Way(EarthBase, LunarOrbit, A9TransitBook::Needs(B, 1).IsEmpty()); }
	for (int32 i = 0; i < StopCount; ++i)
	{
		const bool bEnd = i == Trip.From || i == Trip.To;
		P.Circle(At[i], 13.f, bEnd ? TvFull : TvMid, bEnd ? 1.8f : 1.f);
		if (i == Trip.From) { P.Circle(At[i], 5.f, TvFull, 1.6f); }
		if (i == Trip.To && Blink < 0.6f) { P.Circle(At[i], 19.f, TvFull, 1.f); }
		P.Text(StopName(i), At[i].X, At[i].Y + (At[i].Y > 230 ? 26 : -40), 12.5f, bEnd ? TvFull : TvLow, 1);
	}

	const FString Value[Lines4] = { StopName(Trip.To), FString::Printf(TEXT("%.0f KG  OF  %.0f"), TripCargo, Limit(Trip)), FString::Printf(TEXT("%.2f DAYS"), TripDays), A9TransitBook::WayName(WayPick) };
	const TCHAR* const Label[Lines4] = { TEXT("DESTINATION"), TEXT("CARGO"), TEXT("EARTH TO MOON"), TEXT("WAY TO TRAVEL") };
	for (int32 i = 0; i < Lines4; ++i)
	{
		const float Y = 338 + i * 42;
		if (i == Row) { P.Box(40, Y - 10, 470, 36, TvFull); }
		P.Text(Label[i], 56, Y, 14, i == Row ? TvFull : TvMid);
		P.Text(Value[i], 494, Y, 15, i == Row ? TvFull : TvMid, 2, i == Row ? 1.25f : 1.f);
	}
	P.Wrap(A9TransitBook::WayText(WayPick), 56, 512, 450, 13, 22, TvMid);

	float Y = 336;
	auto Fact = [&](const TCHAR* N, const FString& V, bool bLoud = false) { P.Text(N, 560, Y, 13.5f, TvMid); P.Text(V, 978, Y, 14.5f, bLoud ? TvFull : TvMid, 2); Y += 27; };
	if (Working) { P.Text(FString(TEXT("SEARCHING THE SKY FOR A WAY")) + FString::ChrN(1 + FMath::FloorToInt32(Age * 2.f) % 3, TEXT('.')), 560, 360, 15, TvFull); }
	else if (Fare.Ok())
	{
		const double Leave = Trip.Day + Fare.Wait;
		Fact(TEXT("LEAVE"), A9Ops::DateText(Leave)); Fact(TEXT("ARRIVE"), A9Ops::DateText(Leave + Fare.Days), true); Fact(TEXT("TRAVEL TIME"), Fare.Days < 60.0 ? FString::Printf(TEXT("%.1f DAYS"), Fare.Days) : FString::Printf(TEXT("%.0f DAYS"), Fare.Days));
		Fact(TEXT("SPEED CHANGE"), FString::Printf(TEXT("%.2f KM/S"), Fare.Dv));
		for (int32 f = 0; f < FuelCount; ++f) { if (Fare.Fuel[f] > 0.5) { Fact(FuelName(f), FString::Printf(TEXT("%.1f T"), Fare.Fuel[f] * 0.001)); } }
		Fact(TEXT("CREW OXYGEN AND FOOD"), FString::Printf(TEXT("%.0f KG"), Fare.Oxygen + Fare.Food));
		if (WayPick == A9TransitBook::Instant) { Fact(TEXT("PRICE"), FString::Printf(TEXT("%.0f M  OF  %.0f"), A9TransitBook::Price(Fare, bEasy), B.Budget), true); }
	}
	P.Line(FVector2D(46, 620), FVector2D(978, 620), TvLow);
	P.Text(Why.IsEmpty() ? (Working ? FString() : A9Gamepad::Prompt(TEXT("ENTER: GO")).ToUpper()) : Why, 512, 642, 19, Why.IsEmpty() ? (Blink < 0.6f ? TvFull : TvMid) : TvMid, 1, 1.2f);
	P.Text(FString::Printf(TEXT("TRIPS %d     DISTANCE %.0f THOUSAND KM"), B.Transit.Trips, B.Transit.Km * 0.001), 46, 682, 12.5f, TvLow);
}
