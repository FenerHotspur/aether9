// ITV-01 uçuş hesabını motor olmadan sınar:
//   g++ -std=c++17 -O2 -Wall -Wshadow -I Source/Aether9/Public Tools/a9_itv_test.cpp -o /tmp/itv && /tmp/itv
#define A9_STANDALONE
#define AETHER9_API
#define TCHAR wchar_t
#define TEXT(x) L##x
#include "../Source/Aether9/Private/Operations/A9OrbitMath.cpp"
#include "../Source/Aether9/Private/Itv/A9ItvFlight.cpp"
#include <cstdio>
using namespace A9Orbit; using namespace A9Itv;
static int Bad = 0;
static void Near(const char* N, double V, double W, double Tol) { const bool k = std::fabs(V - W) <= Tol; Bad += !k; std::printf("%s %-50s %12.4f  (beklenen %.4f +- %.4f)\n", k ? "OK  " : "HATA", N, V, W, Tol); }
static void Show(const char* N, const FLeg& L) { int y, m, d; DateFromDays(L.Depart, y, m, d); std::printf("     %s %04d-%02d-%02d %.0f gun | vinf %.2f -> %.2f | kimyasal %.2f + %.2f km/s, %.1f t | ksenon %.1f t, elektrik %.2f km/s, %.0f gun itki | sapma %.0f km | %.0f -> %.0f t\n", N, y, m, d, L.Days, L.VinfOut, L.VinfIn, L.DvOut, L.DvIn, L.Chem / 1000, L.Xenon / 1000, L.ElectricDv, L.ThrustDays, L.MissKm, L.StartMass / 1000, L.EndMass / 1000); }
int main()
{
	double Q = 0; const double F = HallThrust(20, ElectricW, Q);
	Near("itki, N (Compass 83,9)", F, 83.9, 0.6); Near("ksenon kg/gun", Q * 86400, 284.3, 3); Near("kalkista ivme mm/s2", F / 459e3 * 1000, 0.183, 0.002);
	Near("yarim itici yarim itki", HallThrust(10, ElectricW, Q) / F, 0.5, 1e-9); Near("guc yoksa itki yok", HallThrust(20, 5e4, Q), 0, 0); Near("50 kW fazlasi: kismi", HallThrust(20, 1.5e5, Q) / F, 0.05 / 1.8, 1e-6);
	Near("radyator sicakligi K, 4 MW", RadiatorK(WasteW, RadiatorM2), 395, 8); Near("  ayni isi geri", Radiates(RadiatorM2, RadiatorK(WasteW, RadiatorM2)), WasteW, 1); std::printf("     yarisi kapaliyken: %.0f K\n", RadiatorK(WasteW, RadiatorM2 / 2));
	Near("toplam kutle, t", (DryAll + XenonMax + ChemMax) / 1000, 459, 0.01);
	// Sayisal adim: itkisiz yol Kepler cozumuyle ayni olmali
	FV P, V, A, B; Planet(EBody::Earth, DaysFromDate(2031, 1, 1), P, V); FV P1 = P, V1 = V; for (int i = 0; i < 600; ++i) { Step(P1, V1, {}, 43200); } Propagate(P, V, 300 * Day, MuSun, A, B); Near("300 gun itkisiz: Kepler'den fark, km", Len(Sub(P1, A)), 0, 1);
	Show("ornek 2031", Fly(DaysFromDate(2031, 1, 15), 280, 2.0, 1.5, 459e3, false));
	const FMission M = Plan(DaysFromDate(2030, 6, 1)); Show("GIDIS", M.Out); Show("DONUS", M.Back);
	std::printf("     bekleme %.0f gun, toplam %.0f gun, kalan kimyasal %.1f t ksenon %.1f t, uygun %d\n", M.StayDays, M.TotalDays, M.ChemLeft / 1000, M.XenonLeft / 1000, M.bOk);
	std::printf(Bad ? "HATA: %d\n" : "HEPSI GECTI\n", Bad); return Bad != 0;
}
