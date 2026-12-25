// A9Transit.cpp

#include "Transit/A9Transit.h"

#include "Itv/A9ItvFlight.h"
#include <cmath>

namespace A9Transit
{
	namespace
	{
		// Sayılar oyundaki araçlarındır. Roket: A9TrajectorySimulation (yük 45,7 t). Komuta gemisi: Isp 314 s, 18,4 t yakıt. İniş aracı: A9NavProblem (boş 2,6 t, Isp 311 s, 2,05 km/s).
		constexpr double RocketFuel = 2140000.0, RocketFill = 0.92;                 // A9TrajectorySimulation birinci kademe yakıtı; istasyona boş inen araçla uçuşta doldurma payı
		constexpr double UpperIsp = 421.0, ShipIsp = 314.0, LandIsp = 311.0;
		constexpr double ShipDry = 11900.0, ShipTank = 18400.0, LanderDry = 2600.0, LanderTop = 14500.0;
		constexpr double DescentDv = 2.05, AscentDv = 1.85, TrimDv = 0.05;
		// Mars: ITV-01 yörüngede kalır. ARES iner (26 t, 8 t yakıt), ayrı kalkış aracı çıkar (A9MarsAscent: 25 t oksijen, 7,9 t metan).
		constexpr double AresFuel = 8000.0, AresCargo = 6000.0, AscentFuel = 32900.0, AscentCargo = 300.0;
		// Kişi başına gün: 0,84 kg oksijen (NASA BVAD, oyunun üssü de bunu kullanır), 1,8 kg paketli yiyecek, 2,5 kg içme ve yemek suyu.
		constexpr double ManOxygen = 0.84, ManFood = 1.8, ManWater = 2.5, ShipKw = 1.6, ItvKw = 100.0;

		double Burn(double Dv, double Isp, double End) { return A9Orbit::Propellant(Dv, Isp, End); }

		int Moon(FLeg& L, const FAsk& A, bool bHome)
		{
			const A9Orbit::FMoonTrip T = A9Orbit::MoonTrip(A.MoonDays);
			if (!T.bOk) { return BadTime; }
			L.Days = T.Days;
			// Ay'a yakalanma ateşlemesinden sonra: gemi, yükü ve dönüş yakıtı kalır.
			const double Back = Burn(T.Loi + TrimDv, ShipIsp, ShipDry);
			if (bHome) { L.Dv = T.Loi + TrimDv; L.Fuel[ShipFuel] = Burn(L.Dv, ShipIsp, ShipDry + A.Cargo); return L.Fuel[ShipFuel] > ShipTank ? TooHeavy : Fine; }
			const double End = ShipDry + LanderDry + A.Cargo + Burn(DescentDv, LandIsp, LanderDry + A.Cargo) + Back;
			L.Fuel[ShipFuel] = Burn(T.Loi + TrimDv, ShipIsp, End);
			if (L.Fuel[ShipFuel] + Back > ShipTank) { return TooHeavy; }
			L.Fuel[UpperFuel] = Burn(T.Tli, UpperIsp, End + L.Fuel[ShipFuel]);
			L.Dv = T.Tli + T.Loi + TrimDv;
			return Fine;
		}

		int Mars(FLeg& L, double Day, double Cargo, bool bHome)
		{
			const double Full = A9Itv::DryAll + Cargo + (bHome ? 0.55 * (A9Itv::ChemMax + A9Itv::XenonMax) : A9Itv::ChemMax + A9Itv::XenonMax);
			// Önce yakın fırsat: 400 gün içinde yol varsa daha ucuzu için iki yıl beklenmez.
			A9Itv::FLeg F = A9Itv::Best(Day + 12.0, Day + 400.0, Full, bHome);
			if (!F.bOk) { F = A9Itv::Best(Day + 400.0, Day + 800.0, Full, bHome); }
			if (!F.bOk) { return NoWindow; }
			L.Wait = std::fmax(F.Depart - Day, 0.0); L.Days = F.Days; L.Dv = F.DvOut + F.DvIn + F.ElectricDv;
			L.Fuel[Methalox] = F.Chem; L.Fuel[Xenon] = F.Xenon;
			return Fine;
		}

		int One(FLeg& L, const FAsk& A, double Day)
		{
			if (A.Cargo > Limit(L.From, L.To) + 0.5) { return TooHeavy; }
			switch (L.From * 10 + L.To)
			{
			case EarthBase * 10 + Meridian: L.Days = 0.25; L.Dv = 9.4; L.Fuel[LaunchFuel] = RocketFuel * RocketFill; return Fine;
			case Meridian * 10 + EarthBase: L.Days = 0.15; L.Dv = 0.12; L.Fuel[ShipFuel] = Burn(L.Dv, ShipIsp, ShipDry + A.Cargo); return Fine;
			case Meridian * 10 + LunarOrbit: return Moon(L, A, false);
			case LunarOrbit * 10 + EarthBase: return Moon(L, A, true);
			case LunarOrbit * 10 + MoonBase: L.Days = 0.12; L.Dv = DescentDv; L.Fuel[LanderFuel] = Burn(L.Dv, LandIsp, LanderDry + A.Cargo); return LanderDry + A.Cargo + L.Fuel[LanderFuel] > LanderTop ? TooHeavy : Fine;
			case MoonBase * 10 + LunarOrbit: L.Days = 0.16; L.Dv = AscentDv; L.Fuel[LanderFuel] = Burn(L.Dv, LandIsp, LanderDry + A.Cargo); return Fine;
			case LunarOrbit * 10 + MarsOrbit: return Mars(L, Day, A.Cargo, false);
			case MarsOrbit * 10 + LunarOrbit: return Mars(L, Day, A.Cargo, true);
			case MarsOrbit * 10 + MarsSite: L.Days = 0.1; L.Dv = 0.75; L.Fuel[Methalox] = AresFuel; return Fine;
			case MarsSite * 10 + MarsOrbit: L.Days = 0.2; L.Dv = 4.1; L.Fuel[Methalox] = AscentFuel; return Fine;
			default: return BadTime;
			}
		}
	}

	const TCHAR* StopName(int S)
	{
		static const TCHAR* const N[] = { TEXT("CAPE HALCYON"), TEXT("MERIDIAN STATION"), TEXT("LUNAR ORBIT"), TEXT("MOONBASE"), TEXT("MARS ORBIT"), TEXT("MARS SITE") };
		return S >= 0 && S < StopCount ? N[S] : TEXT("");
	}
	const TCHAR* FuelName(int F)
	{
		static const TCHAR* const N[] = { TEXT("LAUNCH VEHICLE"), TEXT("HYDROGEN AND OXYGEN"), TEXT("SHIP PROPELLANT"), TEXT("LANDER PROPELLANT"), TEXT("METHANE AND OXYGEN"), TEXT("XENON") };
		return F >= 0 && F < FuelCount ? N[F] : TEXT("");
	}
	const TCHAR* WhyText(int W)
	{
		static const TCHAR* const N[] = { TEXT("READY"), TEXT("YOU ARE HERE"), TEXT("TOO MUCH CARGO"), TEXT("NO DEPARTURE WINDOW"), TEXT("NO PATH FOR THIS TRIP TIME") };
		return W >= Fine && W <= BadTime ? N[W] : TEXT("");
	}

	int Path(int From, int To, int* Out)
	{
		// Ağ bir ağaçtır: Ay yörüngesi kavşaktır. Dönüşte gemi istasyona uğramadan doğrudan Dünya'ya iner.
		int N = 0;
		auto Add = [&](int S) { if (N == 0 || Out[N - 1] != S) { Out[N++] = S; } };
		if (From < 0 || To < 0 || From >= StopCount || To >= StopCount) { return 0; }
		Add(From);
		if (From == To) { return N; }
		const bool bNearEarthTo = To <= Meridian;
		if (From <= Meridian && bNearEarthTo) { Add(To); return N; }
		if (From == EarthBase) { Add(Meridian); }
		if (From == MarsSite && To != MarsOrbit) { Add(MarsOrbit); }
		if (From == MarsSite && To == MarsOrbit) { Add(To); return N; }
		if (From == MarsOrbit && To == MarsSite) { Add(To); return N; }
		if (From != LunarOrbit) { Add(LunarOrbit); }
		if (To == LunarOrbit) { return N; }
		if (bNearEarthTo) { Add(EarthBase); if (To == Meridian) { Add(Meridian); } return N; }      // istasyona dönüş yeni bir kalkış ister
		if (To == MarsSite) { Add(MarsOrbit); }
		Add(To);
		return N;
	}

	double Limit(int From, int To)
	{
		if (From == MarsOrbit && To == MarsSite) { return AresCargo; }
		if (From == MarsSite) { return AscentCargo; }
		if (From == LunarOrbit && To == MarsOrbit) { return 10000.0; }
		if (From == MarsOrbit) { return 2000.0; }
		if (From == MoonBase) { return 1000.0; }
		if (From == LunarOrbit && To == EarthBase) { return 1000.0; }
		if (To == EarthBase) { return 1000.0; }
		return 4000.0;
	}

	double Limit(const FAsk& A)
	{
		int S[MaxLegs + 1]; const int N = Path(A.From, A.To, S);
		double Low = N > 1 ? 1.0e9 : 0.0;
		for (int i = 0; i + 1 < N; ++i) { const double L = Limit(S[i], S[i + 1]); if (L < Low) { Low = L; } }
		return Low;
	}

	FQuote Quote(const FAsk& A)
	{
		FQuote Q;
		int S[MaxLegs + 1]; const int N = Path(A.From, A.To, S);
		if (N < 2) { return Q; }
		Q.Why = Fine;
		double Day = A.Day;
		for (int i = 0; i + 1 < N && Q.Why == Fine; ++i)
		{
			FLeg& L = Q.Legs[Q.Count++];
			L.From = S[i]; L.To = S[i + 1];
			Q.Why = One(L, A, Day);
			Day += L.Wait + L.Days;
			Q.Wait += L.Wait; Q.Days += L.Days; Q.Dv += L.Dv;
			for (int f = 0; f < FuelCount; ++f) { Q.Fuel[f] += L.Fuel[f]; }
			Q.Kwh += L.Days * 24.0 * (L.From >= MarsOrbit || L.To >= MarsOrbit ? ItvKw : ShipKw);
		}
		Q.Oxygen = A.Crew * ManOxygen * Q.Days; Q.Food = A.Crew * ManFood * Q.Days; Q.Water = A.Crew * ManWater * Q.Days;
		return Q;
	}

	int Where(const FQuote& Q, double T, double& InLeg)
	{
		double Left = (T < 0.0 ? 0.0 : (T > 1.0 ? 1.0 : T)) * Q.Days;
		for (int i = 0; i < Q.Count; ++i)
		{
			if (Left <= Q.Legs[i].Days || i == Q.Count - 1) { InLeg = Q.Legs[i].Days > 0.0 ? std::fmin(Left / Q.Legs[i].Days, 1.0) : 1.0; return i; }
			Left -= Q.Legs[i].Days;
		}
		InLeg = 0.0;
		return 0;
	}
}
