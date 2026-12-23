// Sekiz görev hesabının her biri kazanılabilir mi, yanlış girdi geri çevriliyor mu? (motor gerekmez)
//   g++ -std=c++17 -O2 -Wall -Wshadow -I Source/Aether9/Public Tools/a9_oc_gorev_test.cpp -o /tmp/og && /tmp/og
#define A9_STANDALONE
#define AETHER9_API
#define TCHAR wchar_t
#define TEXT(x) L##x
#include "../Source/Aether9/Private/Operations/A9OrbitMath.cpp"
#include "../Source/Aether9/Private/Operations/A9NavProblem.cpp"
#include <cstdio>
#include <chrono>
using namespace A9Nav;
int main()
{
	// en az, en çok, adım: A9Operations.cpp ile aynı
	const double In[8][3][3] = { { { 2, 5, .05 }, { 80, 160, .5 } }, { { 500, 8000, 100 }, { 1000, 14000, 50 } }, { { 200, 1500, 10 }, { 30, 100, 5 } }, { { 8, 90, 1 }, { 0, 13.5, .25 } }, { { 2, 70, 1 }, { 0, 60, .5 } }, { { 0, 12, 1 }, { 0, 8, 1 }, { 0, 8, 1 } }, { { 0, 1600, 10 }, { 120, 420, 10 } }, { { 0, 100, 5 }, { 5, 40, 1 } } };
	FWorld W; W.Today = A9Orbit::DaysFromDate(2029, 3, 1);
	const double K[] = { 2600, 320, 680, 5800, 900, 3300, 1500, 4600, 4300, 5200 }, M[] = { 15, 1.9, 5.5, 34, 8, 20, 11, 30, 28, 40 }; W.Pieces = 10; for (int i = 0; i < 10; ++i) { W.Kg[i] = K[i]; W.M3[i] = M[i]; }
	bool ok = true;
	for (int p = 0; p < ProblemCount; ++p)
	{
		auto t0 = std::chrono::steady_clock::now(); Prepare(W, p); const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
		int g[4] = {}, f[6] = {}; double Bx[3] = {}; FOut B; const int n = p == Expansion ? 3 : 2;
		for (double a = In[p][0][0]; a <= In[p][0][1] + 1e-6; a += In[p][0][2]) for (double b = In[p][1][0]; b <= In[p][1][1] + 1e-6; b += In[p][1][2]) for (double c = 0; c <= (n > 2 ? 8 : 0); ++c) { const double X[3] = { a, b, c }; const FOut R = Solve(p, X, W); ++g[R.Grade]; ++f[R.Fail]; if (R.Grade > B.Grade) { B = R; Bx[0] = a; Bx[1] = b; Bx[2] = c; } }
		double A[3]; const int q = Answers(p, Bx, W, A); const int all = g[0] + g[1] + g[2] + g[3];
		std::printf("%d  not 3: %5.2f%%  2: %5.2f%%  1: %5.2f%%  olmaz: %5.2f%%  ret %d/%d/%d/%d  ornek %.2f %.2f %.0f  dv %.3f yakit %.0f  | %d soru: %.4f %.4f %.4f  (%.0f ms)\n", p + 1, 100. * g[3] / all, 100. * g[2] / all, 100. * g[1] / all, 100. * g[0] / all, f[1], f[2], f[3], f[4], Bx[0], Bx[1], Bx[2], B.Dv, B.Prop, q, A[0], A[1], A[2], ms);
		ok = ok && g[3] > 0 && g[0] > 0;
	}
	std::printf(ok ? "HEPSI KAZANILIR\n" : "HATA\n"); return !ok;
}
