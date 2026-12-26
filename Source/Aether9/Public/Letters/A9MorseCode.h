// A9MorseCode.h
// Uluslararası Mors (ITU-R M.1677-1): çizgi 3, harf arası 3, sözcük arası 7 birim; birim = 1,2 / (dakikada sözcük) sn (PARIS ölçüsü).
// Yalnız hesap; motora bağlı değildir, Tools/a9_mors_test.cpp ile oyun dışında da sınanır.
#pragma once

namespace A9MorseCode
{
	inline const char* Sign(char C)
	{
		static const char* const Abc[26] = { ".-", "-...", "-.-.", "-..", ".", "..-.", "--.", "....", "..", ".---", "-.-", ".-..", "--", "-.", "---", ".--.", "--.-", ".-.", "...", "-", "..-", "...-", ".--", "-..-", "-.--", "--.." };
		static const char* const Num[10] = { "-----", ".----", "..---", "...--", "....-", ".....", "-....", "--...", "---..", "----." };
		if (C >= 'a' && C <= 'z') { C = static_cast<char>(C - 32); }
		return C >= 'A' && C <= 'Z' ? Abc[C - 'A'] : C >= '0' && C <= '9' ? Num[C - '0'] : C == '.' ? ".-.-.-" : C == '?' ? "..--.." : C == ',' ? "--..--" : nullptr;
	}

	inline char Letter(const char* Marks)
	{
		static const char Set[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.?,";
		for (const char* C = Set; *C; ++C)
		{
			const char* A = Sign(*C); const char* B = Marks;
			while (*A && *A == *B) { ++A; ++B; }
			if (*A == *B) { return *C; }
		}
		return '#';                                                                  // okunamadı; tahmin edilmez
	}

	/** Metni süreye çevirir: artı ses, eksi sessizlik, sn. Dönen: adım sayısı. */
	inline int Encode(const char* Text, float Unit, float* Out, int Max)
	{
		int N = 0;
		float Gap = 0.f;
		for (; *Text; ++Text)
		{
			const char* S = Sign(*Text);
			if (!S) { if (N) { Gap = 7.f; } continue; }
			for (bool bFirst = true; *S; ++S, bFirst = false)
			{
				const float Wait = bFirst ? Gap : 1.f;
				if (N + 2 > Max) { return N; }
				if (Wait > 0.f) { Out[N++] = -Wait * Unit; }
				Out[N++] = (*S == '-' ? 3.f : 1.f) * Unit;
			}
			Gap = 3.f;
		}
		return N;
	}

	/** Elle vurulanı okur. Nokta ile çizgiyi vuranın kendi hızından ayırır: usta da acemi de okunur. Dönen: harf sayısı. */
	inline int Decode(const float* Step, int Num, char* Out, int Max)
	{
		float Lo = 1e9f, Hi = 0.f;
		for (int i = 0; i < Num; ++i) { if (Step[i] > 0.f) { Lo = Step[i] < Lo ? Step[i] : Lo; Hi = Step[i] > Hi ? Step[i] : Hi; } }
		if (Hi <= 0.f || Max < 2) { if (Max > 0) { Out[0] = 0; } return 0; }
		const float Cut = Hi > Lo * 1.9f ? (Lo + Hi) * 0.5f : 0.24f;                  // hepsi aynı uzunluktaysa insan eli sınırı
		float Dot = 0.f; int Dots = 0;
		for (int i = 0; i < Num; ++i) { if (Step[i] > 0.f) { Dot += Step[i] < Cut ? Step[i] : Step[i] / 3.f; ++Dots; } }
		Dot /= Dots;
		char Now[8]; int K = 0, N = 0;
		auto Close = [&]() { if (K && N + 1 < Max) { Now[K < 7 ? K : 7] = 0; Out[N++] = Letter(Now); } K = 0; };
		for (int i = 0; i < Num; ++i)
		{
			if (Step[i] > 0.f) { if (K < 7) { Now[K++] = Step[i] < Cut ? '.' : '-'; } }
			else
			{
				if (-Step[i] > Dot * 2.f) { Close(); }
				if (-Step[i] > Dot * 5.f && N && N + 1 < Max && Out[N - 1] != ' ') { Out[N++] = ' '; }
			}
		}
		Close();
		Out[N] = 0;
		return N;
	}
}
