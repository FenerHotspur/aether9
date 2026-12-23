// Görev merkezinin hesabını motor olmadan, bilinen değerlerle sınar:
//   g++ -std=c++17 -O2 -Wall -Wshadow -I Source/Aether9/Public Tools/a9_oc_hesap_test.cpp -o /tmp/oc && /tmp/oc
#define A9_STANDALONE
#define AETHER9_API
#define TCHAR wchar_t
#define TEXT(x) L##x
#include "../Source/Aether9/Private/Operations/A9OrbitMath.cpp"
#include <cstdio>
using namespace A9Orbit;
static int Bad = 0;
static void Near(const char* N, double V, double W, double Tol) { const bool k = std::fabs(V - W) <= Tol; Bad += !k; std::printf("%s %-46s %12.4f  (beklenen %.4f +- %.4f)\n", k ? "OK  " : "HATA", N, V, W, Tol); }
int main()
{
	int y, m, d; DateFromDays(DaysFromDate(2031, 2, 28), y, m, d); Near("takvim", y * 10000 + m * 100 + d, 20310228, 0); Near("J2000 gunu", DaysFromDate(2000, 1, 1), -0.5, 0);
	FV P, V; Planet(EBody::Earth, DaysFromDate(2025, 1, 4), P, V); Near("Dunya gunberi uzakligi, AU", Len(P) / AU, 0.9833, 0.0003); Near("Dunya gunberi hizi, km/s", Len(V), 30.29, 0.03);
	FV A, B; Planet(EBody::Earth, DaysFromDate(2020, 10, 6), P, V); Planet(EBody::Mars, DaysFromDate(2020, 10, 6), A, B); Near("Mars yakinlasmasi 6 Ekim 2020, milyon km", Len(Sub(A, P)) / 1e6, 62.07, 0.25);
	// Curtis, Orbital Mechanics, ornek 5.2
	FV R1{ 5000, 10000, 2100 }, R2{ -14600, 2500, 7000 }, V1, V2; Lambert(R1, R2, 3600, 398600, V1, V2); Near("Lambert v1x", V1.X, -5.9925, 0.001); Near("Lambert v1y", V1.Y, 1.9254, 0.001); 
	Propagate(R1, V1, 3600, 398600, A, B); Near("Lambert yolu hedefe variyor, km", Len(Sub(A, R2)), 0, 0.01); Near("varis hizi bagimsiz hesapla ayni", Len(Sub(B, V2)), 0, 1e-6);
	FMoonTrip T = MoonTrip(3.05); Near("Ay 3.05 gun TLI, km/s", T.Tli, 3.15, 0.04); Near("Ay 3.05 gun LOI, km/s", T.Loi, 0.90, 0.09);
	const double L = LongestMoonTrip(); T = MoonTrip(L); Near("en uzun Ay yolu, gun", L, 4.97, 0.03); Near("en ucuz TLI, km/s", T.Tli, 3.131, 0.01); Near("supurme, derece", T.Sweep, 180, 1.5); Near("onde gitme acisi, derece", T.Lead, 114.5, 2);
	// Perseverance: 30 Temmuz 2020, varis 18 Subat 2021, yayinlanan C3 yaklasik 14.5
	FMarsTrip Q = MarsTrip(DaysFromDate(2020, 7, 30), 203); Near("Mars 2020 C3", Q.C3, 14.5, 1.5);
	Q = MarsTrip(DaysFromDate(2003, 6, 8), 210); std::printf("     2003-06-08, 210 gun: C3 %.2f\n", Q.C3);
	for (int s = 2028; s < 2036; s += 2) { Q = BestMars(DaysFromDate(s, 6, 1), DaysFromDate(s + 2, 6, 1)); DateFromDays(Q.Depart, y, m, d); std::printf("     en ucuz %d: %04d-%02d-%02d  %.0f gun  C3 %.2f  dv %.2f + %.2f = %.2f\n", s, y, m, d, Q.Days, Q.C3, Q.Out, Q.In, Q.Total); }
	Q = MarsTrip(DaysFromDate(2031, 1, 25), 280, true); std::printf("     Ay'dan 2031: %.2f + %.2f\n", Q.Out, Q.In);
	Near("Dunya-Mars pencere arasi, gun", Synodic(365.256, 686.98), 779.9, 0.5); Near("Hohmann Mars, gun", HohmannDays(AU, 1.5237 * AU, MuSun), 258.9, 0.5);
	Near("roket denklemi gidis donus", DeltaV(314, 1000 + Propellant(2.5, 314, 1000), 1000), 2.5, 1e-9);
	double h; const double b = LandingBurn(1500, 20, 3.2); const double hit = Landing(1500, 20, b, 3.2, h); Near("tam yukseklikte acinca durma, m", h, 0, 0.001); Near("degme hizi", hit, 0, 0.05); std::printf("     ates yuksekligi %.0f m, 50 m gec: %.1f m/s\n", b, Landing(1500, 20, b - 50, 3.2, h));
	double v; Near("hesap 1", Calculate(L"sqrt(398600.4/6563)", v) ? v : -1, 7.7932, 0.001); Near("hesap 2", Calculate(L"-2^2+3*(4-1)/9", v) ? v : -1, -3, 1e-9); Near("hesap 3", Calculate(L"SIN(30)*exp(ln(2))", v) ? v : -1, 1, 1e-9);
	Near("bozuk ifade reddedildi", !Calculate(L"2+", v) && !Calculate(L"(3", v) && !Calculate(L"1/0", v) && !Calculate(L"abc(2)", v) && !Calculate(L"", v), 1, 0);
	std::printf(Bad ? "HATA: %d\n" : "HEPSI GECTI\n", Bad); return Bad != 0;
}
