// Uzay saatini motor olmadan, yayınlanmış değerlerle sınar:
//   g++ -std=c++17 -O2 -Wall -Wshadow -I Source/Aether9/Public Tools/a9_zaman_test.cpp -o /tmp/zm && /tmp/zm
#define A9_STANDALONE
#define AETHER9_API
#define TCHAR wchar_t
#define TEXT(x) L##x
#include "../Source/Aether9/Private/Operations/A9OrbitMath.cpp"
#include "../Source/Aether9/Private/Operations/A9SpaceTime.cpp"
#include <cstdio>
using namespace A9Orbit; using namespace A9Time;
static int Bad = 0;
static void Near(const char* N, double V, double W, double Tol) { const bool k = std::fabs(V - W) <= Tol; Bad += !k; std::printf("%s %-52s %14.5f  (beklenen %.5f +- %.5f)\n", k ? "OK  " : "HATA", N, V, W, Tol); }
static double At(int Y, int M, int D, double H) { return DaysFromDate(Y, M, D) + H / 24.0; }
int main()
{
	// NASA GISS Mars24, "Algorithm and Worked Examples"
	FMars A = Mars(At(2000, 1, 6, 0), 0, 0);
	Near("Mars24 ornek 1: Ls", A.Ls, 277.18758, 2e-4); Near("  MST", A.Mtc, 23.99425, 2e-5); Near("  LTST", A.True, 23.64840, 2e-5); Near("  sapma", A.Dec, -25.22825, 2e-4); Near("  gunes AU", A.SunAu, 1.39358, 2e-5); Near("  yukseklik", A.SunUp, 90 - 154.26182, 2e-3);
	A = Mars(2453008.07397 - 2451545.0, -184.702, -14.640);
	Near("Mars24 ornek 2 (Spirit): Ls", A.Ls, 327.32416, 2e-4); Near("  MST", A.Mtc, 13.16537, 3e-4); Near("  LMST", A.Mean, 0.85190, 3e-4); Near("  yukseklik", A.SunUp, 90 - 151.93895, 5e-3);
	// Mars yılları (Clancy / Piqueux): MY 36 = 7 Subat 2021, MY 37 = 26 Aralik 2022, MY 38 = 12 Kasim 2024, MY 26 = 5 Mayis 2000 dolayi
	Near("Mars yili 8 Subat 2021", Mars(At(2021, 2, 8, 12), 0, 0).Year, 36, 0); Near("Mars yili 6 Subat 2021", Mars(At(2021, 2, 6, 0), 0, 0).Year, 35, 0); Near("Mars yili 27 Aralik 2022", Mars(At(2022, 12, 27, 0), 0, 0).Year, 37, 0); Near("  Ls 26 Aralik 2022", std::fmod(Mars(At(2022, 12, 26, 16), 0, 0).Ls + 180, 360), 180, 0.3);
	Near("yilin gunu: yeni yildan 100 sol sonra", Mars(At(2022, 12, 26, 16) + 100.5 * 1.02749125, 0, 0).SolOfYear, 100, 1);
	int Last = -1, Years = 0, Most = 0; bool bOrder = true; int WasY = Mars(At(2029, 1, 1, 0), 0, 0).Year;
	for (double S = 0; S < 668.6 * 20; S += 1) { const FMars Q = Mars(At(2029, 1, 1, 0) + S * 1.0274912517, 0, 0); if (Q.Year != WasY) { bOrder = bOrder && Q.Year == WasY + 1; WasY = Q.Year; ++Years; Last = -1; } bOrder = bOrder && Q.SolOfYear >= Last; Last = Q.SolOfYear; Most = Q.SolOfYear > Most ? Q.SolOfYear : Most; }
	Near("20 Mars yili: her yil bir kez degisir, gun geri gitmez", bOrder, 1, 0); Near("  yil sayisi", Years, 20, 1); Near("  en buyuk gun", Most, 668, 1);
	// Perseverance: 18 Subat 2021 20:44 UTC (uzay araci), Jezero 77,45 D, yerel saat yaklasik 15:54
	A = Mars(At(2021, 2, 18, 20 + 44 / 60.0), 77.45, 18.44); Near("Perseverance inisi, yerel ortalama saat", A.Mean, 15.9, 0.15);
	const double S1 = LocalSol(At(2021, 2, 18, 20.7), 77.45), S2 = LocalSol(At(2021, 2, 18, 20.7) + 1.0274912517, 77.45); Near("bir sol sonra gun numarasi", S2 - S1, 1, 1e-9);
	Near("sol suresi, s", 1.0274912517 * 86400, SolSeconds, 0.001); Near("yil / sol", MarsYearDays * 86400 / SolSeconds, SolsPerYear, 0.01);
	// Ay
	Near("Apollo 11 inisinde gunes yuksekligi", Moon(At(1969, 7, 20, 20 + 17.67 / 60), 23.473, 0.674).SunUp, 10.8, 1.2);
	Near("Apollo 17 inisinde", Moon(At(1972, 12, 11, 19.9), 30.77, 20.19).SunUp, 13.3, 1.5);
	Near("dolunay 21 Ocak 2000 04:40, aydinlik", Moon(At(2000, 1, 21, 4.67), 0, 0).Lit, 1, 0.002); Near("yeniay 6 Ocak 2000 18:14", Moon(At(2000, 1, 6, 18.23), 0, 0).Lit, 0, 0.0005); Near("dolunay 31 Aralik 2028 16:48", Moon(At(2028, 12, 31, 16.8), 0, 0).Lit, 1, 0.002);
	double T = At(2029, 3, 1, 0), Sum = 0; int N = 0; double R0 = NextMoonSun(T, 23, 1, true); const double First = R0;
	while (N < 60) { const double S = NextMoonSun(R0, 23, 1, false), R1 = NextMoonSun(R0 + 0.01, 23, 1, true); if (S < R0 || S > R1) { ++Bad; std::printf("HATA batim siralamasi\n"); } Sum += R1 - R0; R0 = R1; ++N; }
	Near("Ay gunu ortalamasi, 60 dogum, gun", (R0 - First) / 60, SynodicMonth, 0.02);
	double Light = 0; int K = 0; for (double D = 0; D < 354.367; D += 0.05) { Light += Moon(T + D, 23, 1).SunUp > 0; ++K; } Near("orta enlemde aydinlik oran", Light / K, 0.5, 0.01);
	double Lo = 99, Hi = -99; for (double D = 0; D < 7000; D += 1) { const double L = Moon(T + D, 0, 0).SunLat; Lo = L < Lo ? L : Lo; Hi = L > Hi ? L : Hi; } Near("gunesin enlemi en cok", Hi, 1.54, 0.01); Near("  en az", Lo, -1.54, 0.01);
	float Bowl[36], Ridge[36]; for (int i = 0; i < 36; ++i) { Bowl[i] = 12.f; Ridge[i] = i > 8 && i < 13 ? 1.2f : -1.6f; }
	double Pit = 0, Top = 0, Dark = 0, Long = 0; K = 0; for (double D = 0; D < 365; D += 0.05) { Pit += MoonLight(T + D, 0, -89.6, Bowl); const double L = MoonLight(T + D, 0, -89.45, Ridge); Top += L > 0; Dark = L > 0 ? 0 : Dark + 0.05; Long = Dark > Long ? Dark : Long; ++K; }
	Near("kutup cukuru hic isik almaz", Pit, 0, 0); std::printf("     ornek sirt: %.0f%% aydinlik, en uzun karanlik %.1f gun\n", 100 * Top / K, Long);
	// Isik suresi
	Near("Mars en yakin 6 Ekim 2020, dakika", EarthMars(At(2020, 10, 6, 14)).OneWay / 60, 3.45, 0.02); 
	FLink L = EarthMars(At(2021, 10, 8, 0)); Near("kavusum 8 Ekim 2021: engelli", L.bBlocked, 1, 0); Near("  Gunes'ten aci", L.SunAngle, 0.65, 0.3); Near("  isik suresi, dakika", L.OneWay / 60, 21.9, 0.4); Near("2 Eylul 2021 baglanti var", EarthMars(At(2021, 9, 2, 0)).bBlocked, 0, 0);
	int Days = 0; for (double D = At(2021, 9, 1, 0); D < At(2021, 11, 15, 0); D += 0.25) { Days += EarthMars(D).bBlocked; } std::printf("     2 dereceden yakin: %.1f gun (NASA 2021: komutsuz 2-16 Ekim)\n", Days / 4.0);
	Near("gidis donus", (Arrives(Arrives(100, 225e6), 225e6) - 100) * 1440, 25.0, 0.05);
	// Takvim ve kayma: 30 yil, saatlik toplama ile dogrudan hesap ayni
	int y, m, d; DateFromDays(DaysFromDate(2028, 2, 28) + 1, y, m, d); Near("artik yil 2028: 29 Subat", y * 10000 + m * 100 + d, 20280229, 0); DateFromDays(DaysFromDate(2100, 2, 28) + 1, y, m, d); Near("2100 artik yil degil", y * 10000 + m * 100 + d, 21000301, 0); DateFromDays(DaysFromDate(2029, 12, 31) + 1, y, m, d); Near("yil donumu", y * 10000 + m * 100 + d, 20300101, 0);
	double Acc = 0; for (long i = 0; i < 30L * 8766 * 60; ++i) { Acc += 1.0 / 60.0; } Near("30 yil dakikalik adim, kayma saniye", (Acc - 30 * 8766.0) * 3600, 0, 1);
	float F = 0; for (long i = 0; i < 2L * 8766 * 3600; ++i) { F += 1.f / 3600.f; } std::printf("     ayni toplama float ile 2 yil: %.0f saat (olmasi gereken 17532)\n", F);
	std::printf(Bad ? "HATA: %d\n" : "HEPSI GECTI\n", Bad); return Bad != 0;
}
