// A9Rock.cpp

#include "Defense/A9Rock.h"

#include "Defense/A9Defense.h"

namespace
{
	// Üç kaya: gevşek yığın, tek parça, çok hafif yığın. Geri tepme değerleri 1,5-5 aralığından seçildi (DART'ta 3,6 ölçüldü).
	constexpr A9Rock::FTruth Rocks[3] = { { 180.0, 1400.0, 3.6, 20.0, true }, { 170.0, 2400.0, 1.7, -35.0, false }, { 200.0, 1150.0, 4.6, 45.0, true } };

	A9Defense::FBody Body(const FA9RockRecord& R) { const A9Rock::FTruth& T = A9Rock::Truth(R); A9Defense::FBody B; B.DiameterM = T.DiameterM; B.DensityKgM3 = T.Density; B.Beta = T.Beta; return B; }

	void See(FA9RockRecord& R, double Hours, double Angle, double RangeKm)
	{
		A9Defense::FKnown K; K.Diameter = R.Size; K.Mass = R.Mass; K.TrackKm = R.Track;
		A9Defense::Observe(K, Hours, Angle, RangeKm);
		R.Size = K.Diameter; R.Mass = K.Mass; R.Track = K.TrackKm;
	}
	/** Işığın ortasına nişan: Güneş yandan vurunca ağırlık merkezini tutturamaz; itişin bir kısmı dönmeye gider. */
	double AimShare(const FA9RockRecord& R) { return R.Aim == 1 && R.bMapped ? 1.0 : 0.88; }
}

const A9Rock::FTruth& A9Rock::Truth(const FA9RockRecord& R) { return Rocks[FMath::Abs(R.File) % 3]; }

double A9Rock::SunAngle(double Day) { return FMath::Min(12.0 + Day * 0.11, 70.0); }

double A9Rock::NextHit(const FA9RockRecord& R) { return R.LaunchDay < 0.0 || R.Next >= R.Craft ? -1.0 : R.LaunchDay + CraftTrip + Behind * R.Next; }

void A9Rock::Wait(FA9RockRecord& R, double Days)
{
	const double End = FMath::Min(R.Day + FMath::Max(Days, 0.0), PassDay);
	if (R.ScoutDay > R.Day && R.ScoutDay <= End) { R.Report.Add(FString::Printf(TEXT("Day %.0f   The scout is beside the rock"), R.ScoutDay)); }
	for (double H = NextHit(R); H >= 0.0 && H <= End; H = NextHit(R))
	{
		++R.Next;
		if (R.bTurnAway) { R.bTurnAway = false; R.Report.Add(FString::Printf(TEXT("Day %.0f   Craft %d turned away and flew past"), H, R.Next)); continue; }
		const double Push = A9Defense::Push(Body(R), CraftKg, CraftMs) * AimShare(R);
		R.Drift += A9Defense::DriftKm(Push, PassDay - H);
		++R.Struck;
		R.bSeen = true;
		R.Report.Add(FString::Printf(TEXT("Day %.0f   Craft %d struck"), H, R.Next));
		// Geri tepme yalnız yanında duran bir kâşif varsa ölçülür; yerden ancak yörünge yeniden izlenerek anlaşılır.
		if (R.ScoutDay >= 0.0 && R.ScoutDay <= H) { R.Beta = Truth(R).Beta; R.Report.Add(FString::Printf(TEXT("Day %.0f   The scout measured the push: %.1f mm/s"), H, Push * 1000.0)); }
		else { R.Track = FMath::Max(R.Track, 80.0); R.Report.Add(FString::Printf(TEXT("Day %.0f   Nobody was there to measure the push"), H)); }
	}
	R.Day = End;
	if (R.Day < PassDay || R.Stage != 0) { return; }
	const double At = Truth(R).MissKm + R.Drift;
	const bool bFirst = FMath::Abs(At) < HoleHalf, bSecond = FMath::Abs(At - SecondAt) < SecondHalf;
	R.Stage = 1;
	R.Report.Add(FString::Printf(TEXT("Day %.0f   It passed the Earth. The blows had moved it %.0f km"), PassDay, R.Drift));
	if (bFirst || bSecond) { ++R.Returned; R.Report.Add(bFirst ? TEXT("It went through the gap. It will be back in seven years") : TEXT("It missed the first gap and went through the second. It will be back in seven years")); }
	else { ++R.Cleared; R.Report.Add(TEXT("It missed both gaps. It is only a rock again")); }
}

void A9Rock::AskGround(FA9RockRecord& R) { See(R, 40.0, SunAngle(R.Day), 5.0e7); Wait(R, 10.0); }
void A9Rock::AskHeat(FA9RockRecord& R) { See(R, 80.0, 60.0, 4.0e7); Wait(R, 10.0); }
void A9Rock::SendScout(FA9RockRecord& R) { if (R.ScoutDay < 0.0) { R.ScoutDay = R.Day + ScoutTrip; } }

void A9Rock::Map(FA9RockRecord& R)
{
	if (R.ScoutDay < 0.0 || R.Day < R.ScoutDay) { return; }
	See(R, 240.0, 60.0, 100.0);
	R.bMapped = true;
	Wait(R, 10.0);
}

void A9Rock::Weigh(FA9RockRecord& R)
{
	// 1 km'de kayanın çekimi güneş ışığının itişinden büyüktür; kâşifin yolundaki kıvrım kütleyi verir.
	if (!R.bMapped || R.Day < R.ScoutDay) { return; }
	See(R, 336.0, 60.0, 1.0);
	R.bWeighed = true;
	Wait(R, 14.0);
}

void A9Rock::Launch(FA9RockRecord& R) { if (R.LaunchDay < 0.0 && R.Day + CraftTrip < PassDay) { R.LaunchDay = R.Day; R.Next = 0; } }

FVector2D A9Rock::Expect(const FA9RockRecord& R, double HitDay, int32 N)
{
	// Tartılana kadar kütle bilinmez: çap ve yoğunluk tahmini. Haritadan sonra zemin türü geri tepme aralığını daraltır.
	const FTruth& T = Truth(R);
	const double True = A9Defense::MassKg(Body(R));
	const double Low = R.bWeighed ? True * (1.0 - R.Mass) : 2.2e9, High = R.bWeighed ? True * (1.0 + R.Mass) : 9.0e9;
	const double B0 = R.Beta > 0.0 ? R.Beta * 0.95 : (R.bMapped || R.bSeen ? (T.bLoose ? 3.0 : 1.4) : 1.3), B1 = R.Beta > 0.0 ? R.Beta * 1.05 : (R.bMapped || R.bSeen ? (T.bLoose ? 5.0 : 2.4) : 5.0);
	FVector2D Out(0.0, 0.0);
	for (int32 i = 0; i < N; ++i)
	{
		const double Left = PassDay - (HitDay + Behind * i);
		if (Left <= 0.0) { break; }
		Out.X += A9Defense::DriftKm(B0 * CraftKg * CraftMs / High * AimShare(R), Left);
		Out.Y += A9Defense::DriftKm(B1 * CraftKg * CraftMs / Low * AimShare(R), Left);
	}
	return Out;
}

double A9Rock::Chance(const FA9RockRecord& R)
{
	// Yörünge hatası küçüldükçe tahmin gerçek yere yaklaşır.
	const double At = (Truth(R).MissKm + R.Drift) * (R.Track < 1000.0 ? 1.0 : 0.0);
	return FMath::Min(1.0, A9Defense::KeyholeChance(At, HoleHalf, R.Track) + A9Defense::KeyholeChance(At - SecondAt, SecondHalf, R.Track));
}

bool A9Rock::SelfTest(FString& Out)
{
	// İyi yol: kâşif ve üç araç ilk gün yola çıkar; kâşif harita çıkarır, tartar; oyuncu ölçüme bakıp kaç vuruş gerektiğine karar verir.
	auto Play = [](int32 File, int32 Hits, bool bScout) { FA9RockRecord R; R.File = File; R.Craft = 3; if (bScout) { SendScout(R); } Launch(R);
		if (bScout) { Wait(R, ScoutTrip); Map(R); Weigh(R); R.Aim = 1; }
		for (int32 i = 0; i < 3; ++i) { R.bTurnAway = i >= Hits; Wait(R, NextHit(R) - R.Day); }
		Wait(R, 1000.0); return R; };
	const FA9RockRecord One = Play(0, 1, true), Two = Play(0, 2, true), Three = Play(0, 3, true), Hard1 = Play(1, 1, true), Hard2 = Play(1, 2, true), Light1 = Play(2, 1, true), Blind = Play(2, 2, false);
	FA9RockRecord G; AskGround(G); const bool bBlind = G.Track == 9000.0;
	const double Far = Chance(G); for (int32 i = 0; i < 9; ++i) { AskHeat(G); }
	const double Near = Chance(G);
	FA9RockRecord Idle; Wait(Idle, 1000.0);
	const FVector2D Wide = Expect(FA9RockRecord(), 140.0, 1); FA9RockRecord K; SendScout(K); Wait(K, ScoutTrip); Map(K); Weigh(K); K.Aim = 1; const FVector2D Tight = Expect(K, 140.0, 1);
	Out = FString::Printf(TEXT("gevşek kaya 1/2/3 vuruş %.0f / %.0f / %.0f km; sert kaya %.0f / %.0f; hafif %.0f, kör iki vuruş %.0f; yerden görülmez %d; olasılık %%%.1f -> %%%.0f (±%.0f km); tahmin %.0f-%.0f, tartınca %.0f-%.0f km"),
		One.Drift, Two.Drift, Three.Drift, Hard1.Drift, Hard2.Drift, Light1.Drift, Blind.Drift, bBlind, Far * 100.0, Near * 100.0, G.Track, Wide.X, Wide.Y, Tight.X, Tight.Y);
	return One.Cleared == 1 && Two.Returned == 1 && Three.Cleared == 1 && Hard1.Returned == 1 && Hard2.Cleared == 1 && Light1.Cleared == 1 && Blind.Returned == 1 && Idle.Returned == 1
		&& bBlind && Far < 0.02 && Near > 0.4 && Tight.Y - Tight.X < (Wide.Y - Wide.X) * 0.5 && Tight.X < One.Drift && Tight.Y > One.Drift && One.Report.Num() < 14;
}
