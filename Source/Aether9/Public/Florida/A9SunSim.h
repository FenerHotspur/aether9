// A9SunSim.h : Florida'nın tek göğü için hesap. Motordan bağımsızdır; Tools/testler/gunes_sina.cpp ile konteynerde sınanır.
// Güneş ve Ay'ın yeri: Meeus, Astronomical Algorithms (kısaltılmış diziler; Güneş ~0,01°, Ay ~0,3°). Hava: Rayleigh + Mie + ozon, tek saçılma, küresel Dünya
// (katsayılar: Bruneton ve Neyret 2008; Hillaire 2020). Çoklu saçılma yaklaşıktır: BASITLESTIRME, Documentation/GUNES_VE_GOK.md.
#pragma once
#include <cmath>

namespace A9Sun
{
	constexpr double Pi = 3.14159265358979323846, Rad = Pi / 180.0;
	struct V3 { double X = 0, Y = 0, Z = 0; };      // Unreal ekseni: x doğu, y güney, z yukarı
	inline V3 operator*(const V3& A, double K) { return { A.X * K, A.Y * K, A.Z * K }; }
	inline V3 operator+(const V3& A, const V3& B) { return { A.X + B.X, A.Y + B.Y, A.Z + B.Z }; }
	inline double Dot(const V3& A, const V3& B) { return A.X * B.X + A.Y * B.Y + A.Z * B.Z; }
	inline double Wrap(double D) { D = std::fmod(D, 360.0); return D < 0 ? D + 360.0 : D; }

	/** J2000'den beri gün (UTC). */
	inline double Days(int Y, int M, int D, double HourUtc)
	{
		if (M <= 2) { Y -= 1; M += 12; }
		const int A = Y / 100, B = 2 - A + A / 4;
		return std::floor(365.25 * (Y + 4716)) + std::floor(30.6001 * (M + 1)) + D + B - 1524.5 + HourUtc / 24.0 - 2451545.0;
	}
	/** Florida'nın saat farkı: 1967-1973 arasında nisanın son pazarından ekimin son pazarına kadar yaz saati (Uniform Time Act). */
	inline double Zone(int Y, int M, int D)
	{
		auto LastSunday = [Y](int Mo, int Len) { const int W = static_cast<int>(std::fmod(std::floor(Days(Y, Mo, Len, 12.0) + 2451545.0 + 1.0), 7.0)); return Len - W; };      // 0: pazar
		const bool bSummer = (M > 4 && M < 10) || (M == 4 && D >= LastSunday(4, 30)) || (M == 10 && D < LastSunday(10, 31));
		return bSummer ? -4.0 : -5.0;
	}
	/** Yerel yıldız zamanı, derece. */
	inline double Sidereal(double T, double Lon) { return Wrap(280.46061837 + 360.98564736629 * T + Lon); }
	/** Sağ açıklık ve dik açıklıktan (derece) gökteki yön. */
	inline V3 Place(double Ra, double Dec, double T, double Lat, double Lon)
	{
		const double H = (Sidereal(T, Lon) - Ra) * Rad, De = Dec * Rad, La = Lat * Rad;
		const double E = -std::cos(De) * std::sin(H), N = std::sin(De) * std::cos(La) - std::cos(De) * std::cos(H) * std::sin(La), U = std::sin(De) * std::sin(La) + std::cos(De) * std::cos(H) * std::cos(La);
		return { E, -N, U };
	}
	/** Ufka yakın ışığın havada kırılması (Bennett): yön biraz yükselir. */
	inline V3 Refract(const V3& D)
	{
		const double H = std::asin(std::fmin(1.0, std::fmax(-1.0, D.Z))) / Rad;
		if (H < -1.5) { return D; }
		const double R = 1.02 / std::tan((H + 10.3 / (H + 5.11)) * Rad) / 60.0, Hn = (H + R) * Rad, C = std::sqrt(std::fmax(1e-12, D.X * D.X + D.Y * D.Y));
		return { D.X / C * std::cos(Hn), D.Y / C * std::cos(Hn), std::sin(Hn) };
	}
	inline void SunEq(double T, double& Ra, double& Dec, double& Lambda)
	{
		const double L = Wrap(280.460 + 0.9856474 * T), G = Wrap(357.528 + 0.9856003 * T) * Rad;
		Lambda = L + 1.915 * std::sin(G) + 0.020 * std::sin(2 * G);
		const double Ep = (23.439 - 0.0000004 * T) * Rad;
		Ra = Wrap(std::atan2(std::cos(Ep) * std::sin(Lambda * Rad), std::cos(Lambda * Rad)) / Rad); Dec = std::asin(std::sin(Ep) * std::sin(Lambda * Rad)) / Rad;
	}
	inline V3 Sun(double T, double Lat, double Lon) { double Ra, De, La; SunEq(T, Ra, De, La); return Refract(Place(Ra, De, T, Lat, Lon)); }
	/** Ay'ın yeri; Lit: aydınlık yüzün payı 0-1. */
	inline V3 Moon(double T, double Lat, double Lon, double& Lit)
	{
		const double C = T / 36525.0;
		auto S = [](double D) { return std::sin(D * Rad); };
		const double L = 218.32 + 481267.881 * C + 6.29 * S(135.0 + 477198.87 * C) - 1.27 * S(259.3 - 413335.36 * C) + 0.66 * S(235.7 + 890534.22 * C) + 0.21 * S(269.9 + 954397.74 * C) - 0.19 * S(357.5 + 35999.05 * C) - 0.11 * S(186.5 + 966404.03 * C);
		const double B = 5.13 * S(93.3 + 483202.02 * C) + 0.28 * S(228.2 + 960400.89 * C) - 0.28 * S(318.3 + 6003.15 * C) - 0.17 * S(217.6 - 407332.21 * C);
		const double Ep = 23.439 * Rad, l = std::cos(B * Rad) * std::cos(L * Rad), m = std::cos(Ep) * std::cos(B * Rad) * std::sin(L * Rad) - std::sin(Ep) * std::sin(B * Rad), n = std::sin(Ep) * std::cos(B * Rad) * std::sin(L * Rad) + std::cos(Ep) * std::sin(B * Rad);
		double Ra, De, La; SunEq(T, Ra, De, La);
		Lit = 0.5 * (1.0 - std::cos(B * Rad) * std::cos((L - La) * Rad));
		V3 P = Place(Wrap(std::atan2(m, l) / Rad), std::asin(n) / Rad, T, Lat, Lon);
		P.Z -= 1.0 / 60.27; const double K = 1.0 / std::sqrt(Dot(P, P));      // Dünya'nın üstünden bakılır (paralaks)
		return Refract(P * K);
	}

	// ---------------------------------------------------------------- hava (metre, 1/m); aynı sayılar gökün malzemesinde de vardır (Tools/a9_fl_gok.py)
	constexpr double Re = 6371000.0, Rt = 6431000.0;
	constexpr double BetaR[3] = { 5.802e-6, 13.558e-6, 33.1e-6 }, BetaO[3] = { 0.650e-6, 1.881e-6, 0.085e-6 };
	constexpr double BetaM = 3.6e-6, BetaMx = 4.0e-6, HR = 8000.0, HM = 1200.0, G = 0.78;      // yağmur sonrası açık kıyı havası
	struct C3 { double C[3] = { 0, 0, 0 }; double& operator[](int I) { return C[I]; } double operator[](int I) const { return C[I]; } };
	inline double Lum(const C3& A) { return 0.2126 * A[0] + 0.7152 * A[1] + 0.0722 * A[2]; }

	/** Yerden Alt metre yüksekte, Sz (yönün dikey bileşeni) doğrultusunda havanın sonuna kadar kalan ışık. Yol yere çarparsa sıfırdır. */
	inline C3 Through(double Alt, double Sz, int N = 12)
	{
		C3 O; const double R = Re + Alt, B = R * Sz, D = B * B - R * R + Rt * Rt;
		if (B < 0 && B * B - R * R + Re * Re > 0) { return O; }
		const double L = -B + std::sqrt(std::fmax(D, 0.0)); double Dr = 0, Dm = 0, Do = 0;
		for (int I = 0; I < N; ++I)
		{
			const double A0 = double(I) / N, A1 = double(I + 1) / N, T0 = L * A0 * A0, T1 = L * A1 * A1, T = 0.5 * (T0 + T1), H = std::sqrt(R * R + T * T + 2 * R * T * Sz) - Re, S = T1 - T0;
			Dr += std::exp(-H / HR) * S; Dm += std::exp(-H / HM) * S; Do += std::fmax(0.0, 1.0 - std::fabs(H - 25000.0) / 15000.0) * S;
		}
		for (int I = 0; I < 3; ++I) { O[I] = std::exp(-(BetaR[I] * Dr + BetaMx * Dm + BetaO[I] * Do)); }
		return O;
	}
	/** Havanın üstündeki ışık 1 iken göğün V yönündeki parlaklığı. */
	inline C3 Radiance(const V3& V, const V3& S, int N = 16)
	{
		C3 O; const double R = Re + 2.0, Mu = Dot(V, S), Vz = std::fmax(V.Z, 0.002), B = R * Vz, L = -B + std::sqrt(B * B - R * R + Rt * Rt);
		const double Pr = 3.0 / (16.0 * Pi) * (1 + Mu * Mu), Pm = 3.0 / (8.0 * Pi) * (1 - G * G) * (1 + Mu * Mu) / ((2 + G * G) * std::pow(1 + G * G - 2 * G * Mu, 1.5));
		double Dr = 0, Dm = 0, Do = 0;
		for (int I = 0; I < N; ++I)
		{
			const double A0 = double(I) / N, A1 = double(I + 1) / N, T0 = L * A0 * A0, T1 = L * A1 * A1, T = 0.5 * (T0 + T1), St = T1 - T0;
			const double Px = V.X * T, Py = V.Y * T, Pz = R + Vz * T, Rr = std::sqrt(Px * Px + Py * Py + Pz * Pz), H = Rr - Re, Sz = (Px * S.X + Py * S.Y + Pz * S.Z) / Rr;
			const double Xr = std::exp(-H / HR), Xm = std::exp(-H / HM), Xo = std::fmax(0.0, 1.0 - std::fabs(H - 25000.0) / 15000.0);
			Dr += Xr * St * 0.5; Dm += Xm * St * 0.5; Do += Xo * St * 0.5;
			const C3 Ts = Through(H, Sz, 8);
			const double Ms = 0.046 * std::fmin(1.0, std::fmax(0.0, (Sz + 0.10) / 0.35)) + 0.022 * std::exp(56.0 * std::fmin(Sz, 0.0));      // çoklu saçılma: yön tanımayan, mavisi güçlü pay (yaklaşık)
			static const double Tint[3] = { 0.62, 0.95, 1.65 };
			for (int K = 0; K < 3; ++K)
			{
				const double Tv = std::exp(-(BetaR[K] * Dr + BetaMx * Dm + BetaO[K] * Do));
				O[K] += Tv * St * ((BetaR[K] * Xr * Pr + BetaM * Xm * Pm) * Ts[K] + (BetaR[K] * Xr + BetaM * Xm) * Ms * Tint[K]);
			}
			Dr += Xr * St * 0.5; Dm += Xm * St * 0.5; Do += Xo * St * 0.5;
		}
		return O;
	}
	/** Yatay yüzeye gökten düşen ışık (güneş hariç) / pi. */
	inline C3 SkyFill(const V3& S)
	{
		C3 O; const int Na = 12, Nz = 5; double W = 0;
		for (int J = 0; J < Nz; ++J)
		{
			const double Z = std::sqrt((J + 0.5) / Nz), C = std::sqrt(1 - Z * Z);      // kosinüs ağırlıklı
			for (int I = 0; I < Na; ++I) { const double A = 2 * Pi * (I + 0.5 * (J % 2)) / Na; const C3 L = Radiance({ C * std::cos(A), C * std::sin(A), Z }, S, 10); for (int K = 0; K < 3; ++K) { O[K] += L[K]; } W += 1; }
		}
		for (int K = 0; K < 3; ++K) { O[K] /= W; }
		return O;
	}
	/** Gözün alışması: ışık bin kat azalınca görüntü bin kat kararmaz. Doğal ışığın düzeyi (öğle 1) için ekran çarpanı; alacakaranlıktan sonra göz daha da açılır. */
	inline double Eye(double Level) { const double L = std::fmax(Level, 1e-9), L0 = 0.005; return (L > L0 ? std::pow(L, 0.58) : std::pow(L0, 0.58) * std::pow(L / L0, 0.22)) / L; }

	/** Kıyı Brevard'ın ay ortalaması günlük en düşük ve en yüksek sıcaklığı, °C (NOAA 1991-2020 Titusville/Melbourne normallerine yakın, yuvarlanmış). */
	inline double Heat(int Month, double Hour)
	{
		static const double Lo[12] = { 10, 11, 13, 16, 20, 23, 23.5, 24, 23, 20, 15, 12 }, Hi[12] = { 22, 23, 25, 28, 30, 32, 33, 33, 31, 29, 25, 23 };
		const double K = 0.5 + 0.5 * std::cos((Hour - 14.5) * Pi / (Hour >= 6.0 && Hour < 14.5 ? 8.5 : 15.5)), H = Hour < 6.0 ? 0.5 + 0.5 * std::cos((Hour + 9.5) * Pi / 15.5) : K;
		return Lo[Month - 1] + (Hi[Month - 1] - Lo[Month - 1]) * H;
	}
}
