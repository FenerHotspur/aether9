// A9CabSpeaker.h : 1960'ların kamyonet radyosu, göstergedeki tek kâğıt koni ve küçük sac kabin (sahip, 28 Aralık 2026 05:10: "arabanın içinde çaldığına ikna et beni").
// Motordan bağımsız saf C++: aynı kod burada (Tools/a9_kabin_radyo.cpp) ve oyunda çalışır.
//  Yayın -> lambalı/transistörlü çıkış katı (ses açılınca kırpılır, marşta çöker) -> oval koni (290 Hz altı yok, 330 Hz ve 2,1 kHz tümseği, 4,6 kHz üstü yok) -> kabin (ön cam, tavan, kapılar, arka cam yansımaları).
//  Parazit: 6 silindirli dört zamanlıda saniyede devir/60*3 kıvılcım; AM alıcıda yayın zayıfladıkça duyulur. Dinamo ıslığı devirle tizleşir.
#pragma once
#include <cmath>
#include <cstdint>
#include <vector>

struct FA9CabWants { float Vol = .6f, Rpm = 0.f, Sag = 0.f, Cut = 20000.f, Weak = 0.f; int Kind = 0; };      // Kind 0 yayın, 1 hışırtı kanalı (kıvılcım buraya biner)

class FA9CabSpeaker
{
	struct FTwo      // iki kutuplu süzgeç, RBJ
	{
		double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
		void Set(int Type, double F, double Q, double Db, double Sr)
		{
			const double w = 2.0 * 3.14159265358979 * F / Sr, c = std::cos(w), al = std::sin(w) / (2.0 * Q), A = std::pow(10.0, Db / 40.0); double a0 = 1.0 + al;
			if (Type == 0) { b0 = b2 = (1 - c) / 2; b1 = 1 - c; a1 = -2 * c; a2 = 1 - al; }
			else if (Type == 1) { b0 = b2 = (1 + c) / 2; b1 = -(1 + c); a1 = -2 * c; a2 = 1 - al; }
			else { a0 = 1 + al / A; b0 = 1 + al * A; b1 = -2 * c; b2 = 1 - al * A; a1 = -2 * c; a2 = 1 - al / A; }
			b0 /= a0; b1 /= a0; b2 /= a0; a1 /= a0; a2 /= a0;
		}
		double Go(double x) { const double y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; }
	};
	FTwo High, High2, Body, Bite, Low, Low2, Box, Spit;
	std::vector<float> Line; int Head = 0; double Sr = 48000.0;
	float Loop[4] = { 0, 0, 0, 0 }, Vol = .6f, Rpm = 0.f, Sag = 0.f, Cut = 20000.f, Weak = 0.f, O1 = 0.f, O2 = 0.f, Pop = 0.f, Whine = 0.f; double Spark = 0.0, Next = 1.0; uint32_t Seed = 1969;
	float Rnd() { Seed = Seed * 1664525u + 1013904223u; return static_cast<float>(Seed >> 8) / 8388608.f - 1.f; }
	float Tap(double Ms) const { const int n = static_cast<int>(Line.size()); int i = Head - static_cast<int>(Ms * .001 * Sr); if (i < 0) { i += n; } return Line[i]; }
	static float Soft(float x) { return x / (1.f + std::fabs(x)); }
public:
	FA9CabWants Want;
	void Init(double InSr)
	{
		Sr = InSr; Line.assign(static_cast<size_t>(Sr * .06), 0.f); Head = 0;
		High.Set(1, 290, .75, 0, Sr); High2.Set(1, 150, .7, 0, Sr); Body.Set(2, 330, 1.8, 3.0, Sr); Bite.Set(2, 2100, .8, 9.0, Sr); Low.Set(0, 4600, .9, 0, Sr); Low2.Set(0, 5200, .6, 0, Sr); Box.Set(2, 520, 1.2, 2.0, Sr); Spit.Set(2, 2200, .9, 9.0, Sr);
	}
	/** Tek kanal, yerinde. */
	void Run(float* X, int Num)
	{
		if (Line.empty()) { return; }
		const float k = 1.f - std::exp(-1.f / static_cast<float>(.03 * Sr)), Fast = 1.f - std::exp(-1.f / static_cast<float>(.006 * Sr));
		for (int i = 0; i < Num; ++i)
		{
			Vol += (Want.Vol - Vol) * k; Rpm += (Want.Rpm - Rpm) * k; Sag += (Want.Sag - Sag) * Fast; Cut += (Want.Cut - Cut) * k; Weak += (Want.Weak - Weak) * k;
			float x = X[i];
			if (Want.Kind == 1)
			{
				const double Hz = Rpm / 60.0 * 3.0;
				if (Rpm > 80.f) { Spark += Hz / Sr; if (Spark >= Next) { Spark -= Next; Next = 1.0 + .06 * Rnd(); Pop = .55f + .45f * std::fabs(Rnd()); } }
				const float Tick = Pop * Rnd(); Pop *= std::exp(-1.f / static_cast<float>(.00035 * Sr));
				Whine += static_cast<float>(Rpm / 60.0 * 2.2 * 14.0 / Sr); if (Whine >= 1.f) { Whine -= 1.f; }
				x = x * .8f + static_cast<float>(Spit.Go(Tick)) * (.05f + .60f * Weak) + (Rpm > 80.f ? std::sin(6.2831853f * Whine) * (.004f + .010f * Weak) : 0.f);
			}
			// çıkış katı: ses düğmesi açıldıkça tek yanı önce kırpılır; marşta akü çöker
			const float Drive = (.7f + 2.6f * Vol * Vol) * (1.f - .93f * Sag); float y = x * Drive;
			y = y > 0.f ? Soft(y * 1.15f) * 1.45f : Soft(y * .85f) * 1.70f; y += .012f * Sag * std::sin(static_cast<float>(i) * .0131f);
			y = static_cast<float>(High2.Go(High.Go(y))); y = static_cast<float>(Bite.Go(Body.Go(y))); y = static_cast<float>(Low2.Go(Low.Go(y)));
			// kabin: 1,5 x 1,2 x 1,1 m; cam ve sac geri verir, koltuk ve paspas yutar
			const float Back = .50f * Tap(2.1) + .34f * Tap(3.3) - .30f * Tap(4.5) + .27f * Tap(5.2) + .33f * Tap(6.6);
			const float In[4] = { Tap(7.9), Tap(9.7), Tap(12.1), Tap(14.9) }; float Tail = 0.f;
			for (int j = 0; j < 4; ++j) { Loop[j] += (In[j] - Loop[j]) * .33f; Tail += (j & 1 ? -.24f : .26f) * Loop[j]; }
			Line[Head] = y + Tail; if (++Head >= static_cast<int>(Line.size())) { Head = 0; }
			float z = static_cast<float>(Box.Go(.62f * y + .52f * Back + .40f * Tail));
			// kulak dışarıdaysa kapalı sac ve cam tizi keser
			const float a = 1.f - std::exp(-6.2831853f * (Cut < 20.f ? 20.f : Cut) / static_cast<float>(Sr)); O1 += (z - O1) * a; O2 += (O1 - O2) * a;
			z = Cut > 15000.f ? z : O2; X[i] = z > 1.f ? 1.f : z < -1.f ? -1.f : z;
		}
	}
};
