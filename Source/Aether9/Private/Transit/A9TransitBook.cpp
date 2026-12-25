// A9TransitBook.cpp

#include "Transit/A9TransitBook.h"

#include "Core/Aether9CVars.h"
#include "Itv/A9ItvYard.h"
#include "Moonbase/A9BaseSim.h"
#include "Operations/A9NavProblem.h"
#include "Operations/A9Operations.h"

using namespace A9Transit;

namespace
{
	/** Ortalama yol uzunluğu, km: yalnız defterdeki toplam içindir. */
	const double EdgeKm[] = { 1900.0, 410000.0, 480.0, 5.6e8, 900.0 };
	constexpr float RocketPrice = 120.f, ShipPerTonne = 2.f, UpperPerTonne = 0.4f;   // M; roket ücreti orta kargo uçuşuyla (115 M) aynı düzeydedir
}

const TCHAR* A9TransitBook::WayName(int32 Way)
{
	static const TCHAR* const N[] = { TEXT("INSTANT"), TEXT("ASSISTED"), TEXT("FAST TIME"), TEXT("MANUAL"), TEXT("CINEMATIC") };
	return Way >= 0 && Way < WayCount ? N[Way] : TEXT("");
}

const TCHAR* A9TransitBook::WayText(int32 Way)
{
	static const TCHAR* const N[] = {
		TEXT("YOU ARRIVE AT ONCE. THE CALENDAR AND THE BUDGET MOVE."),
		TEXT("THE COMPUTER FLIES. TAKE THE CONTROLS WHENEVER YOU LIKE."),
		TEXT("THE COMPUTER FLIES AND THE QUIET HOURS PASS QUICKLY."),
		TEXT("YOU FLY EVERY BURN."),
		TEXT("WATCH THE FLIGHT FROM OUTSIDE. TAKE OVER WHENEVER YOU LIKE.") };
	return Way >= 0 && Way < WayCount ? N[Way] : TEXT("");
}

int32 A9TransitBook::Edge(int32 From, int32 To)
{
	const int32 Lo = FMath::Min(From, To), Hi = FMath::Max(From, To);
	if (Lo == EarthBase) { return Hi == Meridian ? 0 : 1; }       // Ay'dan dönen gemi doğrudan Dünya'ya iner: Ay yolu izniyle
	if (Lo == Meridian) { return 1; }
	if (Lo == LunarOrbit) { return Hi == MoonBase ? 2 : 3; }
	return 4;
}

FString A9TransitBook::Needs(const FA9BaseRecord& B, int32 E)
{
	if ((B.Transit.Flown >> E) & 1) { return FString(); }
	switch (E)
	{
	case 0: return FString();
	case 1: return A9Ops::Best(B, A9Nav::Transfer) > 0 ? FString() : FString(TEXT("SOLVE MISSION 001 OR FLY IT ONCE"));
	case 2: return A9Ops::Best(B, A9Nav::Landing) > 0 ? FString() : FString(TEXT("SOLVE MISSION 003 OR FLY IT ONCE"));
	case 3: return B.Itv.Joined < A9Yard::Pieces || B.Itv.Loads < A9Yard::LoadCount ? FString(TEXT("THE MARS SHIP IS NOT READY")) : FString(TEXT("MARS TRAVEL OPENS LATER"));
	default: return FString(TEXT("MARS TRAVEL OPENS LATER"));
	}
}

FString A9TransitBook::Blocked(const FA9BaseRecord& B, const FQuote& Q, int32 Way)
{
	if (!Q.Ok()) { return WhyText(Q.Why); }
	for (int32 i = 0; i < Q.Count; ++i)
	{
		const int32 E = Edge(Q.Legs[i].From, Q.Legs[i].To);
		if (E >= 3 || Way == Instant) { if (const FString N = Needs(B, E); !N.IsEmpty()) { return N; } }
	}
	if (Way == Instant && !Aether9CVars::IsEasyMode() && B.Budget < Price(Q, false)) { return TEXT("NOT ENOUGH BUDGET. FLYING IT YOURSELF IS FREE."); }
	return FString();
}

float A9TransitBook::Price(const FQuote& Q, bool bEasy)
{
	const float M = (Q.Fuel[LaunchFuel] > 0.0 ? RocketPrice : 0.f) + static_cast<float>((Q.Fuel[ShipFuel] + Q.Fuel[LanderFuel] + Q.Fuel[Methalox] + Q.Fuel[Xenon]) * 0.001) * ShipPerTonne + static_cast<float>(Q.Fuel[UpperFuel] * 0.001) * UpperPerTonne;
	return FMath::RoundToFloat(bEasy ? M * 0.5f : M);
}

void A9TransitBook::Settle(FA9BaseRecord& B, const FAsk& A, const FQuote& Q, bool bEasy)
{
	FA9TransitRecord& T = B.Transit;
	FA9TripNote N;
	N.From = static_cast<uint8>(A.From); N.To = static_cast<uint8>(A.To); N.Way = Instant;
	N.Cargo = static_cast<float>(A.Cargo); N.Days = static_cast<float>(Q.Days); N.FuelT = static_cast<float>(Q.AllFuel() * 0.001); N.Price = Price(Q, bEasy); N.Day = A.Day + Q.Wait;
	if (B.Budget < N.Price) { N.Price = FMath::Max(B.Budget, 0.f); ++T.Helped; }      // yalnız kolay seviyede buraya düşer: kalanı kurum öder
	B.Budget -= N.Price;
	B.AwayHours += static_cast<float>((Q.Wait + Q.Days) * 24.0);                      // üs bu saatleri oyuncu dönünce işler
	T.Log.Add(N);
	if (T.Log.Num() > 60) { T.Log.RemoveAt(0); }
	++T.Trips;
	for (int32 i = 0; i < Q.Count; ++i) { T.Km += EdgeKm[Edge(Q.Legs[i].From, Q.Legs[i].To)]; }
	B.Log.Add(FString::Printf(TEXT("Trip to %s: %.1f days, %.0f M"), *FString(StopName(A.To)).ToLower(), Q.Days, N.Price));
}

void A9TransitBook::Flew(FA9BaseRecord& B, int32 From, int32 To)
{
	const int32 E = Edge(From, To);
	B.Transit.Flown |= 1 << E;
	++B.Transit.Trips;
	B.Transit.Km += EdgeKm[E];
}

bool A9TransitBook::SelfTest(FString& Out)
{
	FA9BaseRecord B;
	A9Base::Init(B);
	FAsk A; A.From = MoonBase; A.To = EarthBase; A.Day = A9Ops::Today(B);
	const FQuote Q = Quote(A);
	const bool bShut = !Blocked(B, Q, Instant).IsEmpty(), bFree = Blocked(B, Q, Manual).IsEmpty();      // izinsiz: anında yok, kendi uçmak hep serbest
	Flew(B, MoonBase, LunarOrbit); Flew(B, LunarOrbit, EarthBase);
	B.Budget = 100.f;
	const bool bOpen = Blocked(B, Q, Instant).IsEmpty();
	const float Before = B.Budget, Cost = Price(Q, false), Hours = B.AwayHours;
	Settle(B, A, Q, false);
	const bool bPaid = FMath::IsNearlyEqual(B.Budget, Before - Cost, 0.01f) && FMath::IsNearlyEqual(B.AwayHours - Hours, static_cast<float>(Q.Days * 24.0), 0.1f) && B.Transit.Log.Num() == 1;
	B.Budget = 1.f;
	Settle(B, A, Q, true);
	const bool bHelp = B.Budget >= 0.f && B.Transit.Helped == 1;                                        // para biterse borç yok, takılma yok
	FAsk M = A; M.To = MarsSite;
	FQuote Far; Far.Why = Fine; Far.Count = 1; Far.Legs[0].From = LunarOrbit; Far.Legs[0].To = MarsOrbit;
	const bool bMars = !Blocked(B, Far, Manual).IsEmpty();
	Out = FString::Printf(TEXT("izinsiz kapali %d, elle acik %d, izinle acik %d, ucret %.0f M ve %.1f gun islendi %d, kurtarma %d, Mars kapali %d"), bShut, bFree, bOpen, Cost, Q.Days, bPaid, bHelp, bMars);
	return bShut && bFree && bOpen && bPaid && bHelp && bMars && Cost > 0.f;
}
