// g++ -O2 -I Source/Aether9/Public Tools/a9_mors_test.cpp -o /tmp/mors && /tmp/mors
#include "Letters/A9MorseCode.h"
#include <cstdio>
#include <cstring>
#include <random>
int main()
{
	const char* T[] = { "LAMP IS ON.", "LETTER IS POSTED.", "88", "HI", "PARIS", "YES", "I KNOW. WORK.", "SOS", "E", "THOMAS" };
	std::mt19937 R(7);
	for (float Jit : { 0.f, .1f, .2f, .3f }) for (float U : { .06f, .1f, .18f })
	{
		int Ok = 0, All = 0;
		for (const char* S : T) for (int k = 0; k < 200; ++k)
		{
			float B[512]; char O[128]; int N = A9MorseCode::Encode(S, U, B, 512);
			std::uniform_real_distribution<float> D(1 - Jit, 1 + Jit);
			for (int i = 0; i < N; ++i) B[i] *= D(R);
			A9MorseCode::Decode(B, N, O, 128); ++All; Ok += !strcmp(S, O); if (!Jit && !k && strcmp(S, O)) printf("  '%s' -> '%s'\n", S, O);
		}
		printf("sapma %%%2.0f, birim %.2f sn: %d / %d\n", Jit * 100, U, Ok, All);
	}
	float B[512], L = 0; int N = A9MorseCode::Encode("PARIS", 1.f, B, 512); for (int i = 0; i < N; ++i) L += B[i] < 0 ? -B[i] : B[i];
	printf("PARIS %.0f birim (43 + sozcuk arasi 7 = 50)\n", L);
}
