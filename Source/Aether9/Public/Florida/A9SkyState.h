// A9SkyState.h : günün bir anında Florida'nın bütün ışığı. Tek kaynak budur: gök, güneş ışığı, yüzeyler, evlerin içi, su, ses ve hava aynı sayıları okur.
// Birim: ekranın kendi birimi (Nit = 17000 cd/m2 ile çarpılır). Motordan bağımsız; önizleme: Tools/testler/gok_oniz.py.
#pragma once
#include "A9SunSim.h"

namespace A9Sun
{
	constexpr double Lat = 28.3957, Lon = -80.6016;      // evin ve kasabanın gerçek yeri (UTM 17N, 539000-539350 D, 3141100 K)
	struct FState
	{
		double Sun[4], Moon[4];                     // yön; w: güneşin yüksekliği (derece), Ay'ın aydınlık payı
		double Light[4], LightRgb[4];               // o an gölge düşüren ışık (güneş ya da Ay): yön; renk: tam karşısındaki beyaz yüzeyin parlaklığı
		double Disc[4], Fill[4], Ground[4];         // güneş diskinin rengi; gökten dolgu; yerden yansıyan
		double Sky[4], Cloud[4], Cloud2[4], Star[4];// gök haritasının çarpanları; bulut (örtü, kayma, kayma, boy); (tül, gölge, görüş cm, ıslak); (yıldız saati, görünme, Ay diski, yağış)
		double Morning, Evening;                    // evlerin pişmiş ışığında doğudan ve batıdan gelen payların ağırlığı
		double Eye, Night, Level;                   // gözün çarpanı; gece 0-1; öğleye göre doğal ışık
		double Celsius, Wind, WindFrom;             // °C; m/s; nereden (derece, kuzeyden doğuya)
	};
	inline double Smooth(double A, double B, double X) { X = std::fmin(1.0, std::fmax(0.0, (X - A) / (B - A))); return X * X * (3 - 2 * X); }

	/** Yazın olağan günü: sabah açık, öğleyin kabaran kümeler, ikindide karanın üstünde yığılan bulut, akşam dağılır. */
	inline double SummerCover(double Hour) { return 0.18 + 0.16 * Smooth(9.5, 13.5, Hour) + 0.14 * Smooth(14.0, 16.5, Hour) - 0.32 * Smooth(18.0, 21.5, Hour); }

	/** Yaz sağanağı: Florida'nın kıyısında temmuzda yaklaşık iki günde bir, ikindide deniz esintisinin kaldırdığı bulut yağar ve yarım saatte diner. 0-1.
	    Hangi gün: takvimden (çift günler; 16 Temmuz açık). Gelişi gibi saati de günden güne kayar. Sayılar: olağan yaz düzeni; o günlerin ölçülmüş kaydı DEĞİLDİR (Documentation/GUNES_VE_GOK.md). */
	inline double StormAt(int M, int D, double Hour, double& Gather)
	{
		Gather = 0.0; if (M < 6 || M > 9 || D % 2 != 0 || (M == 7 && D == 16)) { return 0.0; }
		const double From = 15.1 + 0.35 * (D * 7 % 5), To = From + 0.55 + 0.1 * (D * 3 % 4);
		Gather = Smooth(From - 0.9, From, Hour) * (1.0 - Smooth(To, To + 1.1, Hour)); return Smooth(From, From + 0.12, Hour) * (1.0 - Smooth(To - 0.18, To, Hour));
	}

	/** Yerel saat (0-24). Cover < 0: günün kendi bulutu. Drift: rüzgârın bulutu sürüklediği yol, m. */
	inline FState Look(int Y, int M, int D, double Hour, double Cover = -1.0, double DriftX = 0.0, double DriftY = 0.0)
	{
		FState O{}; const double T = Days(Y, M, D, Hour - Zone(Y, M, D)); double Lit = 0;
		const V3 S = A9Sun::Sun(T, Lat, Lon), A = A9Sun::Moon(T, Lat, Lon, Lit);
		const double Alt = std::asin(std::fmin(1.0, std::fmax(-1.0, S.Z))) / Rad, MAlt = std::asin(std::fmin(1.0, std::fmax(-1.0, A.Z))) / Rad;
		if (Cover < 0) { Cover = SummerCover(Hour); }
		constexpr double E0 = 5.12, SkyGain = 1.12, FillGain = 2.3, MoonGain = 8.0;      // E0: havanın üstündeki güneş, ekran biriminde (75.000 lx yer ışığından geriye). Gök ve dolgu çarpanları görüntü kararıdır, ölçü değildir
		const double Full = 2.6e-6 * std::pow(Lit, 2.2);                 // dolunay güneşin yaklaşık 400 binde biridir; hilal çok daha azdır
		const C3 Ts = Through(2.0, S.Z), Tm = Through(2.0, A.Z), Fs = SkyFill(S), Fm = SkyFill(A);
		const double Up = std::fmax(S.Z, 0.0), MUp = std::fmax(A.Z, 0.0), Veil = 1.0 - 0.55 * Cover;
		const double Hz = std::sqrt(std::fmax(1e-9, S.X * S.X + S.Y * S.Y)); const double Glow = Lum(Radiance({ S.X / Hz * 0.9976, S.Y / Hz * 0.9976, 0.07 }, S));      // batan güneşin yanındaki ufuk da gözü kısar
		O.Level = (Lum(Ts) / Pi * (0.5 + 0.5 * Up) * Veil + Lum(Fs) + 0.45 * Glow + Full * (Lum(Tm) / Pi * MUp + Lum(Fm))) / 0.31 + 4e-9;
		O.Eye = A9Sun::Eye(O.Level); O.Night = 1.0 - Smooth(0.03, 0.26, O.Level * O.Eye);
		const double Ks = O.Eye, Km = O.Eye * Full, Ws = Smooth(-0.9, 0.6, Alt), Wm = Smooth(-7.0, -10.0, Alt) * Smooth(-0.5, 2.0, MAlt);
		const bool bSun = Ws > 0.0; const V3& L = bSun ? S : A;
		const double Set[3] = { S.X, S.Y, S.Z }, MSet[3] = { A.X, A.Y, A.Z }, LSet[3] = { L.X, L.Y, L.Z };
		static const double Soil[3] = { 0.30, 0.27, 0.17 };
		for (int I = 0; I < 3; ++I)
		{
			O.Sun[I] = Set[I]; O.Moon[I] = MSet[I]; O.Light[I] = LSet[I];
			O.LightRgb[I] = E0 / Pi * (bSun ? Ts[I] * Ks * Ws : Tm[I] * Km * Wm * MoonGain);
			O.Disc[I] = E0 / Pi * Ts[I] * Ks * Smooth(-0.9, -0.3, Alt);
			O.Fill[I] = E0 * FillGain * (Fs[I] * Ks + Fm[I] * Km * MoonGain * 0.5) + (I == 2 ? 0.080 : I == 1 ? 0.056 : 0.046) * O.Night;
			{ const double Grey = Lum(Fs) * E0 * FillGain * Ks, W = 0.30 + 0.35 * Cover; O.Fill[I] = O.Fill[I] * (1 - W) + Grey * W * (I == 0 ? 1.03 : I == 1 ? 1.0 : 0.95); }      // gölge bütün gökten, buluttan ve havadan dolar: katıksız mavi değildir
			O.Ground[I] = Soil[I] * (O.LightRgb[I] * std::fmax(L.Z, 0.0) * Veil + O.Fill[I]);
		}
		O.Sun[3] = Alt; O.Moon[3] = Lit; O.Light[3] = bSun ? 1 : 0; O.LightRgb[3] = O.Fill[3] = O.Ground[3] = 0;
		O.Sky[0] = E0 * SkyGain * Ks * Smooth(-14.0, -6.0, Alt); O.Sky[1] = E0 * SkyGain * Km * MoonGain * 0.5; O.Sky[2] = O.Night; O.Sky[3] = Smooth(0.60, 0.98, Cover);
		O.Cloud[0] = Cover; O.Cloud[1] = DriftX / 14000.0; O.Cloud[2] = DriftY / 14000.0; O.Cloud[3] = std::fmin(1.0, 0.35 + 1.1 * Cover);
		O.Cloud2[0] = 0.6; O.Cloud2[1] = bSun ? Smooth(1.0, 8.0, Alt) : 0.8; O.Cloud2[2] = 1.9e6; O.Cloud2[3] = 0;
		O.Star[0] = Sidereal(T, Lon) * Rad; O.Star[1] = Smooth(0.55, 0.98, O.Night) * (1 - 0.5 * Lit * Smooth(-2, 15, MAlt)); O.Star[2] = MAlt > -1.0 ? 0.55 + 0.35 * (1 - O.Night) * O.Eye : 0; O.Star[3] = 0;
		O.Morning = std::fmax(L.X, 0.0) / 0.766; O.Evening = std::fmax(-L.X, 0.0) / 0.766;
		O.Celsius = Heat(M, Hour) - 2.0 * Cover;
		const double Sea = Smooth(9.0, 14.0, Hour) * (1 - Smooth(17.5, 21.0, Hour)); O.Wind = 1.6 + 4.2 * Sea; O.Disc[3] = O.Wind / 6.0; O.WindFrom = 100.0 * Sea + 230.0 * (1 - Sea);      // gündüz denizden, gece karadan
		return O;
	}
}
