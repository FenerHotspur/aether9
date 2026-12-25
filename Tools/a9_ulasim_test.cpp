// Ulaşım ağının hesabını motor olmadan sınar:
//   g++ -std=c++17 -O2 -Wall -Wshadow -I Source/Aether9/Public Tools/a9_ulasim_test.cpp -o /tmp/ulasim && /tmp/ulasim
#define A9_STANDALONE
#define AETHER9_API
#define TCHAR wchar_t
#define TEXT(x) L##x
#include "../Source/Aether9/Private/Operations/A9OrbitMath.cpp"
#include "../Source/Aether9/Private/Itv/A9ItvFlight.cpp"
#include "../Source/Aether9/Private/Transit/A9Transit.cpp"
#include <chrono>
#include <cstdio>
using namespace A9Transit;
static int Bad = 0;
static void Is(const char* N, bool k) { Bad += !k; std::printf("%s %s\n", k ? "OK  " : "HATA", N); }
static void Near(const char* N, double V, double W, double Tol) { const bool k = std::fabs(V - W) <= Tol; Bad += !k; std::printf("%s %-58s %12.3f  (beklenen %.3f +- %.3f)\n", k ? "OK  " : "HATA", N, V, W, Tol); }
static FQuote Ask(int F, int T, double Kg = 0, double Days = 3.0, double Day = A9Orbit::DaysFromDate(2031, 1, 1)) { FAsk A; A.From = F; A.To = T; A.Cargo = Kg; A.MoonDays = Days; A.Day = Day; return Quote(A); }
int main()
{
	std::printf("%-18s -> %-18s bekle   yol(gun)  dv      yakit(t)\n", "", "");
	for (int f = 0; f < StopCount; ++f) for (int t = 0; t < StopCount; ++t) { if (f == t) continue; const auto a = std::chrono::steady_clock::now(); const FQuote Q = Ask(f, t); const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count(); std::printf("%-18ls -> %-18ls %6.1f %8.2f %7.2f  %9.1f  parca %d  %ls  (%.0f ms)\n", StopName(f), StopName(t), Q.Wait, Q.Days, Q.Dv, Q.AllFuel() / 1000, Q.Count, WhyText(Q.Why), ms); Is("  yol bulunur", Q.Ok()); }
	Is("ayni yer: yolculuk yok", Ask(MoonBase, MoonBase).Why == SameStop);
	const FQuote A = Ask(EarthBase, MoonBase), B = Ask(EarthBase, MoonBase, 2000), C = Ask(Meridian, LunarOrbit, 0, 4.5), D = Ask(Meridian, LunarOrbit, 0, 2.5), E = Ask(Meridian, LunarOrbit);
	Near("Dunya'dan Ay ussune, gun", A.Days, 3.37, 0.02); Is("yuk yakiti artirir", B.AllFuel() > A.AllFuel()); Is("yavas yol daha az yakit", C.AllFuel() < E.AllFuel() && E.AllFuel() < D.AllFuel());
	Near("inis yakiti, 0 kg (roket denklemi elle)", Ask(LunarOrbit, MoonBase).Fuel[LanderFuel], 2600 * (std::exp(2050 / (311 * 9.80665)) - 1), 0.1);
	Is("asiri yuk geri cevrilir", Ask(EarthBase, MoonBase, 9000).Why == TooHeavy); Is("sinirdaki yuk gider", Ask(EarthBase, MoonBase, [] { FAsk Q; Q.From = EarthBase; Q.To = MoonBase; return Limit(Q); }()).Ok());
	Is("10 gunluk Ay yolu yok", Ask(Meridian, LunarOrbit, 0, 10).Why == BadTime); Near("mars yolu, gun", Ask(LunarOrbit, MarsOrbit).Days, 230, 70);
	double In; const int W = Where(A, 0.5, In); Is("yarida: Ay yolunda", A.Legs[W].From == Meridian && In > 0.3 && In < 0.7); Where(A, 1.0, In); Near("sonda", In, 1.0, 1e-9);
	Near("3 kisi, oksijen kg", A.Oxygen, 3 * 0.84 * A.Days, 1e-9);
	std::printf("%s: %d hata\n", Bad ? "KALDI" : "GECTI", Bad);
	return Bad != 0;
}
