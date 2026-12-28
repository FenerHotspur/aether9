// Kabin hoparlörünü oyunsuz dener: g++ -O2 -I Source/Aether9/Public Tools/a9_kabin_radyo.cpp -o /tmp/kabin ; /tmp/kabin yayin.f32 hisirti.f32 komut.f32 cikti.f32   (48 kHz; komut: her 10 ms 5 sayı: Vol Rpm Sag Cut Weak)
#include "Florida/A9CabSpeaker.h"
#include <cstdio>
#include <algorithm>
static std::vector<float> Oku(const char* p) { std::vector<float> v; if (FILE* f = fopen(p, "rb")) { fseek(f, 0, 2); v.resize(ftell(f) / 4); fseek(f, 0, 0); if (fread(v.data(), 4, v.size(), f)) {} fclose(f); } return v; }
int main(int, char** a)
{
	auto X = Oku(a[1]), H = Oku(a[2]), K = Oku(a[3]); FA9CabSpeaker S, N; S.Init(48000); N.Init(48000); N.Want.Kind = 1; const int B = 480; const size_t n = std::min({ X.size(), H.size(), K.size() / 5 * B });
	for (size_t i = 0; i + B <= n; i += B) { const float* k = &K[i / B * 5]; for (auto* q : { &S, &N }) { q->Want.Vol = k[0]; q->Want.Rpm = k[1]; q->Want.Sag = k[2]; q->Want.Cut = k[3]; q->Want.Weak = k[4]; } S.Run(&X[i], B); N.Run(&H[i], B); for (int j = 0; j < B; ++j) { X[i + j] = X[i + j] + H[i + j]; } }
	FILE* f = fopen(a[4], "wb"); fwrite(X.data(), 4, n, f); fclose(f); return 0;
}
