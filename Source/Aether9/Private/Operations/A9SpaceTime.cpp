// A9SpaceTime.cpp

#include "Operations/A9SpaceTime.h"

#include <cmath>

namespace A9Time
{
	namespace
	{
		constexpr double Dr = A9Orbit::Pi / 180.0;
		double Sind(double D) { return std::sin(D * Dr); }
		double Cosd(double D) { return std::cos(D * Dr); }
		double Asind(double V) { return std::asin(V < -1.0 ? -1.0 : (V > 1.0 ? 1.0 : V)) / Dr; }
		double Acosd(double V) { return std::acos(V < -1.0 ? -1.0 : (V > 1.0 ? 1.0 : V)) / Dr; }
		double Turn(double D, double Full) { const double W = std::fmod(D, Full); return W < 0.0 ? W + Full : W; }
	}

	double TtMinusUtc(double Days)
	{
		// 1972'den beri artık saniyeler: TAI - UTC değiştiği gün (J2000'den gün) ve yeni değer.
		static const double Table[][2] = { { -10227.5, 10 }, { -10045.5, 11 }, { -9861.5, 12 }, { -9496.5, 13 }, { -9131.5, 14 }, { -8766.5, 15 }, { -8400.5, 16 }, { -8035.5, 17 }, { -7670.5, 18 }, { -7305.5, 19 },
			{ -6758.5, 20 }, { -6393.5, 21 }, { -6028.5, 22 }, { -5297.5, 23 }, { -4383.5, 24 }, { -3652.5, 25 }, { -3287.5, 26 }, { -2740.5, 27 }, { -2375.5, 28 }, { -2010.5, 29 }, { -1461.5, 30 }, { -914.5, 31 },
			{ -365.5, 32 }, { 2191.5, 33 }, { 3287.5, 34 }, { 4564.5, 35 }, { 5659.5, 36 }, { 6209.5, 37 } };
		if (Days < Table[0][0]) { const double T = Days / 36525.0; return 64.184 + 59.0 * T - 51.2 * T * T - 67.1 * T * T * T - 16.4 * T * T * T * T; }
		double Tai = 10.0;
		for (const double (&R)[2] : Table) { if (Days >= R[0]) { Tai = R[1]; } }
		return Tai + 32.184;
	}

	FMars Mars(double Days, double LonEast, double Lat)
	{
		FMars R;
		const double D = Days + TtMinusUtc(Days) / 86400.0;
		const double M = 19.3871 + 0.52402073 * D, Fms = 270.3871 + 0.524038496 * D;
		static const double P[7][3] = { { 0.0071, 2.2353, 49.409 }, { 0.0057, 2.7543, 168.173 }, { 0.0039, 1.1177, 191.837 }, { 0.0037, 15.7866, 21.736 }, { 0.0021, 2.1354, 15.704 }, { 0.0020, 2.4694, 95.528 }, { 0.0018, 32.8493, 49.095 } };
		double Pbs = 0.0;
		for (const double (&Q)[3] : P) { Pbs += Q[0] * Cosd(0.985626 * D / Q[1] + Q[2]); }
		const double Eoc = (10.691 + 3.0e-7 * D) * Sind(M) + 0.623 * Sind(2.0 * M) + 0.050 * Sind(3.0 * M) + 0.005 * Sind(4.0 * M) + 0.0005 * Sind(5.0 * M) + Pbs;
		R.Ls = Turn(Fms + Eoc, 360.0);
		R.Eot = 2.861 * Sind(2.0 * R.Ls) - 0.071 * Sind(4.0 * R.Ls) + 0.002 * Sind(6.0 * R.Ls) - Eoc;
		R.Msd = (D - 4.5) / 1.0274912517 + 44796.0 - 0.0009626;
		R.Mtc = Turn(24.0 * R.Msd, 24.0);
		R.Mean = Turn(R.Mtc + LonEast / 15.0, 24.0);
		R.True = Turn(R.Mean + R.Eot / 15.0, 24.0);
		R.Dec = Asind(0.42565 * Sind(R.Ls)) + 0.25 * Sind(R.Ls);
		R.SunAu = 1.52367934 * (1.00436 - 0.09309 * Cosd(M) - 0.004336 * Cosd(2.0 * M) - 0.00031 * Cosd(3.0 * M) - 0.00003 * Cosd(4.0 * M));
		R.SunUp = 90.0 - Acosd(Sind(R.Dec) * Sind(Lat) + Cosd(R.Dec) * Cosd(Lat) * Cosd((R.True - 12.0) * 15.0));
		// Yarım gün yayı: güneşin merkezi ufukta (Mars'ta kırılma yok denecek kadar az).
		const double C = -std::tan(Lat * Dr) * std::tan(R.Dec * Dr);
		const double Half = C >= 1.0 ? 0.0 : (C <= -1.0 ? 12.0 : Acosd(C) / 15.0);
		R.Rise = 12.0 - Half; R.Set = 12.0 + Half;
		if (Half >= 12.0) { R.Rise = R.Set = 24.0; }
		// Mars yılı Ls = 0 anında değişir; başlangıç 11 Nisan 1955. Dönem uzunluğu yaklaşık, sınırda Ls kesindir.
		const double Raw = (D - (2435208.456 - 2451545.0)) / MarsYearDays;
		int Y = static_cast<int>(std::floor(Raw));
		const double Part = Raw - Y;
		if (Part > 0.9 && R.Ls < 40.0) { ++Y; } else if (Part < 0.1 && R.Ls > 320.0) { --Y; }
		R.Year = Y + 1;
		// Yılın günü: Ls = 0'dan beri geçen gün, Kepler yayından (ortalama anomali farkı).
		const double M0 = 360.0 - 251.0 + 0.0;   // Ls = 0'daki ortalama anomali yaklaşığı, aşağıda düzeltilir
		double A = M0;
		for (int i = 0; i < 8; ++i) { const double E = 10.691 * Sind(A) + 0.623 * Sind(2.0 * A) + 0.050 * Sind(3.0 * A); A = Turn(M - Fms - E, 360.0); }
		R.SolOfYear = static_cast<int>(std::floor(Turn(M - A, 360.0) / 0.52402073 / 1.0274912517));
		return R;
	}

	const TCHAR* MarsSeason(double Ls) { return Ls < 90.0 ? TEXT("NORTHERN SPRING") : (Ls < 180.0 ? TEXT("NORTHERN SUMMER") : (Ls < 270.0 ? TEXT("NORTHERN AUTUMN") : TEXT("NORTHERN WINTER"))); }

	double LocalSol(double Days, double LonEast) { return (Days + TtMinusUtc(Days) / 86400.0 - 4.5) / 1.0274912517 + 44796.0 - 0.0009626 + LonEast / 360.0; }

	FMoon Moon(double Days, double LonEast, double Lat)
	{
		FMoon R;
		const double D = Days + TtMinusUtc(Days) / 86400.0;
		const double Gs = 357.529 + 0.98560028 * D, Sun = 280.459 + 0.98564736 * D + 1.915 * Sind(Gs) + 0.020 * Sind(2.0 * Gs);
		const double L = 218.3164477 + 13.17639648 * D, Node = 125.0445 - 0.05295377 * D;
		R.SunLon = Turn(Sun - L - 180.0 + 180.0, 360.0) - 180.0;
		R.SunLat = Asind(Sind(Sun - Node) * Sind(1.5424));
		const double H = LonEast - R.SunLon;
		R.SunUp = Asind(Sind(Lat) * Sind(R.SunLat) + Cosd(Lat) * Cosd(R.SunLat) * Cosd(H));
		R.SunAz = Turn(std::atan2(-Cosd(R.SunLat) * Sind(H), Sind(R.SunLat) * Cosd(Lat) - Cosd(R.SunLat) * Sind(Lat) * Cosd(H)) / Dr, 360.0);
		R.Hour = Turn(12.0 + H / 15.0, 24.0);
		// Evre: ayın gerçek boylamı (en büyük düzeltmeler), güneşten uzaklığı.
		const double Mm = 134.963 + 13.06499295 * D, El = 297.850 + 12.19074912 * D;
		const double Lt = L + 6.289 * Sind(Mm) + 1.274 * Sind(2.0 * El - Mm) + 0.658 * Sind(2.0 * El) + 0.214 * Sind(2.0 * Mm) - 0.186 * Sind(Gs);
		const double E = Turn(Lt - Sun, 360.0);
		R.Lit = (1.0 - Cosd(E)) * 0.5;
		R.Age = E / 360.0 * SynodicMonth;
		return R;
	}

	double NextMoonSun(double Days, double LonEast, double Lat, bool bRise)
	{
		const double Edge = -0.267;   // güneşin yarıçapı; havasız, kırılma yok
		double Was = Moon(Days, LonEast, Lat).SunUp - Edge;
		for (double T = Days + 0.25; T < Days + 40.0; T += 0.25)
		{
			const double Now = Moon(T, LonEast, Lat).SunUp - Edge;
			if (bRise ? (Was < 0.0 && Now >= 0.0) : (Was >= 0.0 && Now < 0.0))
			{
				double A = T - 0.25, B = T;
				for (int i = 0; i < 30; ++i) { const double C = (A + B) * 0.5; if (((Moon(C, LonEast, Lat).SunUp - Edge) >= 0.0) == bRise) { B = C; } else { A = C; } }
				return B;
			}
			Was = Now;
		}
		return -1.0;
	}

	double MoonLight(double Days, double LonEast, double Lat, const float* Horizon36)
	{
		const FMoon M = Moon(Days, LonEast, Lat);
		double Ridge = 0.0;
		if (Horizon36)
		{
			const double A = M.SunAz / 10.0;
			const int I = static_cast<int>(std::floor(A)) % 36;
			const double F = A - std::floor(A);
			Ridge = Horizon36[I] * (1.0 - F) + Horizon36[(I + 1) % 36] * F;
		}
		const double Seen = (M.SunUp - Ridge + 0.267) / 0.534;
		return Seen < 0.0 ? 0.0 : (Seen > 1.0 ? 1.0 : Seen);
	}

	FLink EarthTo(double Days, const A9Orbit::FV& P)
	{
		FLink R;
		A9Orbit::FV E, V;
		A9Orbit::Planet(A9Orbit::EBody::Earth, Days, E, V);
		const A9Orbit::FV D = A9Orbit::Sub(P, E);
		R.Km = A9Orbit::Len(D);
		R.OneWay = R.Km / LightKmS;
		R.SunAngle = Acosd(-(D.X * E.X + D.Y * E.Y + D.Z * E.Z) / (R.Km * A9Orbit::Len(E) + 1.0e-9));
		// Yalnız Güneş ötesindeyken: önünden geçen geminin sinyali Güneş'in gürültüsünde kalır, o da zayıf sayılır.
		R.bBlocked = R.SunAngle < 2.0;
		R.bPoor = !R.bBlocked && R.SunAngle < 5.0;
		return R;
	}

	FLink EarthMars(double Days)
	{
		A9Orbit::FV P, V;
		A9Orbit::Planet(A9Orbit::EBody::Mars, Days, P, V);
		return EarthTo(Days, P);
	}

	double Arrives(double Sent, double DistanceKm) { return Sent + DistanceKm / LightKmS / 86400.0; }
}
