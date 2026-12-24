// A9MomentWidget.cpp
// Ölçüler 1080 satırlık ekrana göredir; FA9Pen her çözünürlüğe ve geniş ekrana ölçekler (kart orta 16:9 alanda kalır).

#include "Presentation/A9MomentWidget.h"

#include "Language/A9Language.h"
#include "Semiotic/A9Semiotic.h"
#include "UI/A9Type.h"

namespace
{
	using EFace = A9Type::EFace;
	double Clamp01(double X) { return FMath::Clamp(X, 0.0, 1.0); }
	double OutQ(double X) { X = Clamp01(X); return 1.0 - FMath::Pow(1.0 - X, 4.0); }
	double InQ(double X) { X = Clamp01(X); return X * X * X; }
	double Smooth(double X) { X = Clamp01(X); return X * X * (3.0 - 2.0 * X); }
	double Hash(int32 I) { return FMath::Frac(FMath::Sin(I * 127.1 + 11.7) * 43758.5453); }

	const FLinearColor Ivory(0.90f, 0.87f, 0.79f), Stone(0.60f, 0.59f, 0.54f), Ink(0.10f, 0.095f, 0.085f), Paper(0.80f, 0.76f, 0.66f);

	/** Bir harfin o anki hâli. */
	struct FGlyph { double X = 0.0, Y = 0.0, A = 1.0, Light = 0.0; };

	struct FStage
	{
		const FA9Pen& P;
		TMap<FString, TArray<float>>& Cache;
		double L, W;                      // 16:9 alanın solu ve genişliği (1080'lik ölçü)
		bool bReduced;

		const TArray<float>& Advance(const FString& S, const FSlateFontInfo& F, const TCHAR* Id) const
		{
			const FString Key = FString(Id) + S;
			if (const TArray<float>* Old = Cache.Find(Key)) { return *Old; }
			TArray<float> N;
			N.Reserve(S.Len() + 1);
			for (int32 i = 0; i <= S.Len(); ++i) { N.Add(i ? static_cast<float>(P.Size(S.Left(i), F).X) : 0.f); }
			return Cache.Add(Key, MoveTemp(N));
		}
		/** Harf harf yazar. Track: harf arası (px), Of(i, n, u): harfin sapması. Genişliği döndürür. */
		double Letters(const FString& S, const FSlateFontInfo& F, const TCHAR* Id, double X, double Y, const FLinearColor& C, double Align, double Track, TFunctionRef<FGlyph(int32, int32, double)> Of) const
		{
			const TArray<float>& Q = Advance(S, F, Id);
			const int32 N = S.Len();
			const double Full = Q[N] + Track * FMath::Max(N - 1, 0), X0 = X - Full * Align;
			for (int32 i = 0; i < N; ++i)
			{
				if (S[i] == TEXT(' ')) { continue; }
				const FGlyph O = Of(i, N, N > 1 ? static_cast<double>(i) / (N - 1) : 0.0);
				if (O.A <= 0.004) { continue; }
				const FString One = S.Mid(i, 1);
				const double PX = X0 + Q[i] + Track * i + O.X, PY = Y + O.Y;
				P.Text(One, F, PX + 1.6, PY + 1.6, FLinearColor(0.f, 0.f, 0.f, static_cast<float>(0.55 * O.A)), 0.0, false);
				const float U = static_cast<float>(O.Light);
				P.Text(One, F, PX, PY, FLinearColor(FMath::Lerp(C.R, 1.f, U), FMath::Lerp(C.G, 0.98f, U), FMath::Lerp(C.B, 0.92f, U), static_cast<float>(C.A * O.A)), 0.0, false);
			}
			return Full;
		}
		void Hair(double X0, double Y0, double X1, double Y1, double A, double Wd = 1.2) const { if (A > 0.004) { P.Line({ FVector2D(X0, Y0), FVector2D(X1, Y1) }, FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(A)), Wd); } }
		/** Çok az, çok sönük toz: derinlik hissi. */
		void Dust(double X, double Y, double Wd, double Hg, double T, double A) const
		{
			if (bReduced) { return; }
			for (int32 i = 0; i < 18; ++i)
			{
				const double Near = 0.35 + 0.65 * Hash(i + 40), PX = X + Wd * FMath::Frac(Hash(i) + T * 0.006 * Near), PY = Y + Hg * FMath::Frac(Hash(i + 20) - T * 0.010 * Near);
				const double Fade = FMath::Sin(UE_DOUBLE_PI * FMath::Frac(Hash(i) + T * 0.006 * Near)) * (0.5 + 0.5 * FMath::Sin(T * (0.6 + Near) + i));
				P.Box(PX, PY, 1.0 + 1.6 * Near, 1.0 + 1.6 * Near, FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(0.30 * A * Fade * Near)));
			}
		}
	};

	/** Harfin aşağıdan yerine oturması; ışık geçişi Sweep anında soldan sağa. */
	FGlyph Rise(double T, double At, double Step, int32 I, double U, double Sweep, bool bReduced, double From = 16.0)
	{
		const double K = OutQ((T - At - Step * I) / 0.9);
		FGlyph G;
		G.A = bReduced ? Smooth((T - At) / 0.6) : K;
		G.Y = bReduced ? 0.0 : From * (1.0 - K);
		if (!bReduced && Sweep > 0.0) { const double D = (T - Sweep) / 1.5 - U; G.Light = 0.85 * FMath::Exp(-D * D * 60.0); }
		return G;
	}

	// ---- görev başlar: uçuş belgesinin kapağı, sol altta
	void Dossier(const FStage& S, const FA9MomentCard& C, double T, double Exit, double Up)
	{
		const double X = S.L + 118.0, Y = 716.0 - Up, E = T - Exit, Drift = S.bReduced ? 0.0 : T;
		const double Rule = OutQ(T / 0.8) * (1.0 - Smooth((E - 1.0) / 0.8));
		S.Hair(X - 24.0, Y - 6.0 + 158.0 * (1.0 - Rule) * (E > 0.0 ? 1.0 : 0.0), X - 24.0, E > 0.0 ? Y + 152.0 : Y - 6.0 + 158.0 * Rule, 0.75);
		// Belge satırı: daktilo gibi tek tek; en son o silinir.
		const FString Meta = A9Language::T(C.Meta), Title = A9Language::T(C.Title).ToUpper(), Under = A9Language::T(C.Under);
		const FSlateFontInfo FM = A9Type::Font(EFace::Mono, 15), FT = A9Type::Font(EFace::Light, 56), FU = A9Type::Font(EFace::Regular, 21);
		S.Letters(Meta, FM, TEXT("m"), X - Drift * 0.5, Y, Stone, 0.0, 1.2, [&](int32 i, int32 n, double) { FGlyph G; G.A = (T > 0.35 + i * 0.024 ? 1.0 : 0.0) * (E > 0.9 + (n - i) * 0.018 ? 0.0 : 1.0); return G; });
		const double Track = S.bReduced ? 3.0 : 3.0 + 7.0 * (1.0 - OutQ((T - 0.6) / 2.2)) + 16.0 * InQ((E - 0.45) / 1.3);
		S.Letters(Title, FT, TEXT("t"), X + Drift * 0.9, Y + 22.0, Ivory, 0.0, Track, [&](int32 i, int32 n, double U) { FGlyph G = Rise(T, 0.7, 0.045, i, U, 2.8, S.bReduced); G.A *= 1.0 - Smooth((E - 0.45 - 0.5 * (1.0 - U)) / 0.7); return G; });
		TArray<FString> Rows = S.P.Wrap(Under, FU, 720.0);
		if (Rows.Num() > 2) { Rows.SetNum(2); }
		for (int32 r = 0; r < Rows.Num(); ++r)
		{
			const double K = OutQ((T - 1.7 - 0.18 * r) / 1.0), Go = Smooth((E - 0.12 * r) / 0.6);
			S.P.Text(Rows[r], FU, X - (S.bReduced ? 0.0 : 26.0 * (1.0 - K) + 30.0 * Go), Y + 120.0 + 32.0 * r, FLinearColor(0.76f, 0.74f, 0.68f, static_cast<float>(K * (1.0 - Go))));
		}
		S.Dust(X - 30.0, Y - 60.0, 760.0, 220.0, T, Smooth(T / 1.5) * (1.0 - Smooth(E / 1.2)));
	}

	/** Dünya ile Ay arasındaki serbest dönüş yolu: sekiz biçimli, sade çizim. U 0..1. */
	FVector2D Loop(double U)
	{
		const double A = UE_DOUBLE_TWO_PI * U;
		return FVector2D(-FMath::Cos(A), FMath::Sin(A) * FMath::Cos(A) * 0.62 * (1.0 + 0.35 * FMath::Cos(A)));
	}

	// ---- görev tamam ve Mars inişi: ortada, satırlar sırayla ayrılır; her birinin yolu başka
	void Ceremony(const FStage& S, const FA9MomentCard& C, double T, double Exit, bool bMars)
	{
		const double CX = S.L + S.W * 0.5, Y = 366.0, E = T - Exit;
		// Arkada yol: çizilir, üstünden küçük bir araç geçer.
		if (!S.bReduced)
		{
			const double Draw = Smooth((T - 0.6) / 5.0), A = 0.26 * Smooth(T / 2.0) * (1.0 - Smooth((E - 0.6) / 1.6));
			auto At = [&](double U) { const FVector2D Q = Loop(U); return FVector2D(CX + Q.X * 470.0 + (T - 5.0) * 1.4, Y + 78.0 + Q.Y * 250.0); };
			TArray<FVector2D> Path;
			for (int32 i = 0; i <= FMath::FloorToInt(96 * Draw); ++i) { Path.Add(At(i / 96.0)); }
			if (Path.Num() > 1 && A > 0.004) { S.P.Line(Path, FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(A)), 1.0); const FVector2D H = At(Draw); S.P.Box(H.X - 2.5, H.Y - 2.5, 5.0, 5.0, FLinearColor(1.f, 0.95f, 0.8f, static_cast<float>(FMath::Min(1.0, A * 3.2)))); }
			for (int32 k = 0; k < 2; ++k)
			{
				const FVector2D O = At(k ? 0.5 : 0.0) + FVector2D(k ? -34.0 : 52.0, 0.0); const double R = (k ? 13.0 : 30.0) * OutQ((T - 0.3 - k) / 1.4);
				TArray<FVector2D> Ring; for (int32 i = 0; i <= 40; ++i) { const double Q = UE_DOUBLE_TWO_PI * i / 40; Ring.Add(O + FVector2D(FMath::Cos(Q), FMath::Sin(Q)) * R); }
				S.P.Line(Ring, FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(A * 1.3)), 1.1);
			}
		}
		// 1. satır: aralık kapanarak gelir, yukarı süzülerek gider.
		const FString Head = A9Language::T(bMars ? TEXT("TOUCHDOWN ON MARS") : TEXT("MISSION COMPLETE")).ToUpper(), Title = A9Language::T(C.Title).ToUpper(), Kind = A9Language::T(C.Under).ToUpper();
		const double H = OutQ(T / 1.8), HG = InQ((E - 1.9) / 1.3);
		S.Letters(Head, A9Type::Font(EFace::Medium, 21), TEXT("h"), CX, Y - 40.0 * HG, Stone, 0.5, S.bReduced ? 9.0 : 9.0 + 34.0 * (1.0 - H), [&](int32, int32, double) { FGlyph G; G.A = Smooth(T / 1.0) * (1.0 - HG); return G; });
		const double Bar = 300.0 * OutQ((T - 0.7) / 1.4) * (1.0 - Smooth((E - 2.3) / 1.1));
		if (Bar > 1.0) { S.Hair(CX - Bar, Y + 42.0, CX + Bar, Y + 42.0, 0.6); }
		// 2. satır: harfler yerine oturur; giderken sağa doğru ışık gibi çekilir.
		const double Wide = S.bReduced ? 4.0 : 4.0 + 12.0 * (1.0 - OutQ((T - 1.0) / 2.4));
		S.Letters(Title, A9Type::Font(EFace::Light, 74), TEXT("T"), CX, Y + 50.0, Ivory, 0.5, Wide, [&](int32 i, int32 n, double U)
		{
			FGlyph G = Rise(T, 1.0, 0.055, i, U, 3.4, S.bReduced, 22.0);
			const double Q = Smooth((E - 1.0 - 0.55 * U) / 0.75);
			G.A *= 1.0 - Q; if (!S.bReduced) { G.X += 70.0 * Q * Q; }
			return G;
		});
		// 3. satır: sola kayarak gider.
		const double K = OutQ((T - 2.2) / 1.1), KG = Smooth((E - 0.55) / 0.8);
		S.Letters(Kind, A9Type::Font(EFace::Regular, 19), TEXT("k"), CX + (S.bReduced ? 0.0 : 34.0 * (1.0 - K) - 60.0 * KG), Y + 178.0, FLinearColor(0.74f, 0.72f, 0.66f), 0.5, 6.0, [&](int32, int32, double) { FGlyph G; G.A = K * (1.0 - KG); return G; });
		// 4. satırlar: işaret çizilir; giderken tek tek aşağı düşer (Ay'da gibi ağır).
		const FSlateFontInfo FR = A9Type::Font(EFace::Mono, 16);
		for (int32 r = 0; r < FMath::Min(C.Rows.Num(), 4); ++r)
		{
			const FString Row = A9Language::T(C.Rows[r]);
			const double In = OutQ((T - 3.0 - 0.32 * r) / 0.7), G = FMath::Max(0.0, E - 0.16 * (3 - r)), Fall = S.bReduced ? 0.0 : 0.5 * 160.0 * G * G, A = In * (1.0 - Smooth(G / 0.75));
			if (A <= 0.004) { continue; }
			const double Wd = S.P.Size(Row, FR).X, X0 = CX - Wd * 0.5 - 14.0, Y0 = Y + 232.0 + 32.0 * r + Fall, D = Clamp01((T - 3.2 - 0.32 * r) / 0.35);
			const FVector2D P0(X0 - 14.0, Y0 + 11.0), P1(X0 - 9.0, Y0 + 16.0), P2(X0 + 1.0, Y0 + 4.0);
			const FLinearColor Tick = A9Semiotic::Linear(EA9State::Normal, static_cast<float>(A));
			if (D > 0.02) { TArray<FVector2D> L = { P0, D < 0.35 ? FMath::Lerp(P0, P1, D / 0.35) : P1 }; if (D > 0.35) { L.Add(FMath::Lerp(P1, P2, (D - 0.35) / 0.65)); } S.P.Line(L, Tick, 2.0); }
			S.P.Text(Row, FR, X0 + 14.0, Y0, FLinearColor(0.72f, 0.70f, 0.64f, static_cast<float>(A)));
		}
		S.Dust(CX - 620.0, Y - 120.0, 1240.0, 480.0, T, Smooth(T / 2.0) * (1.0 - Smooth(E / 2.0)));
	}

	// ---- görev başarısız: hareket yok, süs yok. Belirir, durur, söner.
	void Still(const FStage& S, const FA9MomentCard& C, double T, double Exit)
	{
		const double CX = S.L + S.W * 0.5, Y = 470.0, E = T - Exit, A = Smooth(T / 2.2), Last = 1.0 - Smooth((E - 0.8) / 1.2);
		TArray<FVector2D> Sh = A9Semiotic::Shape(EA9State::Critical);
		for (FVector2D& Q : Sh) { Q = FVector2D(CX, Y - 44.0) + Q * 9.0; }
		if (Sh.Num()) { const FVector2D First = Sh[0]; Sh.Add(First); S.P.Line(Sh, A9Semiotic::Linear(EA9State::Critical, static_cast<float>(A * Last)), 1.8); }
		S.P.Text(A9Language::T(C.Title), A9Type::Font(EFace::Light, 44, 60), CX, Y, FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(A * Last)), 0.5);
		S.P.Text(A9Language::T(C.Under), A9Type::Font(EFace::Regular, 20), CX, Y + 84.0, FLinearColor(0.70f, 0.68f, 0.62f, static_cast<float>(Smooth((T - 1.6) / 1.6) * (1.0 - Smooth(E / 1.0)))), 0.5);
	}

	// ---- yazısız işaret: çizilir, bir an durur, gider. Hedef: onay; kontrol noktası: üç çentik; kenetlenme: iki yay kapanır; tehlike geçti: halka açılır.
	void DrawMark(const FStage& S, const FA9MomentCard& C, double T, double Exit, double Up)
	{
		const double X = S.L + 104.0, Y = 958.0 - Up, A = Smooth(T / 0.25) * (1.0 - Smooth((T - Exit) / 0.55));
		auto Arc = [&](FVector2D O, double R, double A0, double A1, const FLinearColor& Col, double W) { TArray<FVector2D> L; for (int32 i = 0; i <= 28; ++i) { const double Q = FMath::Lerp(A0, A1, i / 28.0); L.Add(O + FVector2D(FMath::Cos(Q), FMath::Sin(Q)) * R); } S.P.Line(L, Col, W); };
		const FLinearColor I(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(A)), Ok = A9Semiotic::Linear(EA9State::Normal, static_cast<float>(A)), Info = A9Semiotic::Linear(EA9State::Info, static_cast<float>(A));
		const FVector2D O(X, Y);
		const double Pi = UE_DOUBLE_PI, K = OutQ(T / 0.7);
		switch (C.Kind)
		{
		case EA9Moment::GoalDone:
			Arc(O, 17.0, -Pi * 0.5, -Pi * 0.5 + 2.0 * Pi * K, I, 1.4);
			if (T > 0.3) { const double D = Clamp01((T - 0.3) / 0.4); const FVector2D P0 = O + FVector2D(-7, 0), P1 = O + FVector2D(-2, 6), P2 = O + FVector2D(9, -7); TArray<FVector2D> L = { P0, D < 0.35 ? FMath::Lerp(P0, P1, D / 0.35) : P1 }; if (D > 0.35) { L.Add(FMath::Lerp(P1, P2, (D - 0.35) / 0.65)); } S.P.Line(L, Ok, 2.4); }
			break;
		case EA9Moment::GoalNew:
			Arc(O, 17.0, -Pi * 0.5, -Pi * 0.5 + 2.0 * Pi * K, Info, 1.6);
			S.P.Box(X - 2.5, Y - 2.5, 5.0, 5.0, Info);
			break;
		case EA9Moment::GoalChanged:
			Arc(O, 17.0, -Pi * 0.5 + Pi * K, Pi + Pi * K, I, 1.4);
			S.P.Box(X - 2.0, Y - 2.0, 4.0, 4.0, I);
			break;
		case EA9Moment::Checkpoint:
			for (int32 i = 0; i < 3; ++i) { const double Q = OutQ((T - 0.09 * i) / 0.4), H = i == 1 ? 26.0 : 15.0; S.Hair(X - 12.0 + 12.0 * i, Y + 13.0, X - 12.0 + 12.0 * i, Y + 13.0 - H * Q, A, 1.6); }
			break;
		case EA9Moment::Docking:
		{
			const FVector2D Q(S.L + S.W * 0.5, 850.0 - Up); const double Gap = 46.0 * (1.0 - Smooth(T / 2.4)); const bool bShut = T > 2.45;
			const FLinearColor Col = bShut ? Ok : I;
			Arc(Q + FVector2D(-Gap, 0), 30.0, Pi * 0.5, Pi * 1.5, Col, 2.0); Arc(Q + FVector2D(Gap, 0), 30.0, -Pi * 0.5, Pi * 0.5, Col, 2.0);
			if (bShut) { const double R = OutQ((T - 2.45) / 1.0); Arc(Q, 30.0 + 26.0 * R, 0.0, 2.0 * Pi, FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(A * (1.0 - R) * 0.6)), 1.0); }
			break;
		}
		default:
		{
			const FVector2D Q(S.L + S.W * 0.5, 850.0 - Up); const double R = OutQ(T / 2.6);
			Arc(Q, 16.0 + 20.0 * R, 0.0, 2.0 * Pi, Ok, 2.2 - 1.0 * R); Arc(Q, 16.0 + 64.0 * R, 0.0, 2.0 * Pi, FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(A * (1.0 - R) * 0.5)), 1.0);
		}
		}
	}

	// ---- yeni yer: haritadan bir parça; ad ortadan iki yana açılır, altında ölçek çubuğu
	void Map(const FStage& S, const FA9MomentCard& C, double T, double Exit, double Up)
	{
		const double CX = S.L + S.W * 0.5, Y = 800.0 - Up, E = T - Exit;
		const FString Title = A9Language::T(C.Title).ToUpper();
		const double Track = S.bReduced ? 14.0 : 14.0 - 6.0 * (1.0 - OutQ(T / 4.0)) + 6.0 * Smooth(T / Exit);
		S.Letters(Title, A9Type::Font(EFace::Light, 50), TEXT("p"), CX, Y, Ivory, 0.5, Track, [&](int32 i, int32, double U)
		{
			const double Off = FMath::Abs(U - 0.5) * 2.0; FGlyph G;
			G.A = Smooth((T - 0.4 - 0.9 * Off) / 1.1) * (1.0 - Smooth((E - 1.1 * Hash(i * 3 + 1)) / 0.7));      // harfler dağınık sırayla söner, sis gibi
			return G;
		});
		const double L = 150.0 * OutQ((T - 1.3) / 1.2) * (1.0 - Smooth((E - 0.9) / 0.9));
		if (L > 2.0) { S.Hair(CX - L, Y + 78.0, CX + L, Y + 78.0, 0.7); for (int32 i = -5; i <= 5; ++i) { const double X = CX + 30.0 * i; if (FMath::Abs(X - CX) <= L) { S.Hair(X, Y + 78.0, X, Y + (i % 5 == 0 ? 69.0 : 73.0), 0.6, 1.0); } } }
		const FString Meta = A9Language::T(C.Meta);
		S.Letters(Meta, A9Type::Font(EFace::Mono, 15), TEXT("m"), CX, Y + 90.0, Stone, 0.5, 1.6, [&](int32 i, int32, double) { FGlyph G; G.A = (T > 2.0 + 0.028 * i ? 1.0 : 0.0) * (1.0 - Smooth(E / 0.5)); return G; });
	}

	// ---- teknoloji ve bilim: uzak yazıcının kâğıdı alttan satır satır çıkar
	void Teleprinter(const FStage& S, const FA9MomentCard& C, double T, double Exit)
	{
		const double Wd = 520.0, X = S.L + S.W - 96.0 - Wd, E = T - Exit;
		const FSlateFontInfo F = A9Type::Font(EFace::Mono, 17);
		TArray<FString> Rows = { A9Language::T(C.Meta).ToUpper() };
		Rows.Append(S.P.Wrap(A9Language::T(C.Title).ToUpper(), F, Wd - 64.0));
		TArray<FString> More = S.P.Wrap(A9Language::T(C.Under), F, Wd - 64.0);
		if (More.Num() > 3) { More.SetNum(3); }
		Rows.Append(More);
		const double Cps = 46.0, Line = 27.0;
		// Satır bitince kâğıt bir satır atlar.
		double Fed = 0.0, Start = 0.35;
		TArray<double> Begin;
		for (const FString& R : Rows) { Begin.Add(Start); Fed += Line * OutQ((T - Start) / 0.10); Start += R.Len() / Cps + 0.16; }
		const double Drop = 260.0 * InQ((E - 0.5) / 1.1), Shake = S.bReduced || T > Start ? 0.0 : 0.5 * FMath::Sin(T * 160.0);
		const double Top = 1080.0 - 26.0 - Fed + Drop + Shake, A = Smooth(T / 0.2);
		S.P.Box(X + 6.0, Top + 8.0, Wd, 1100.0 - Top, FLinearColor(0.f, 0.f, 0.f, static_cast<float>(0.35 * A)));
		S.P.Box(X, Top, Wd, 1100.0 - Top, FLinearColor(Paper.R, Paper.G, Paper.B, static_cast<float>(0.97 * A)), 1);
		// Üst kenar koparılmış; iki yanda sürücü delikleri.
		for (int32 i = 0; i < 26; ++i) { S.P.Box(X + 20.0 * i, Top - 1.0 - 2.4 * Hash(i), 20.0, 3.4, FLinearColor(Paper.R, Paper.G, Paper.B, static_cast<float>(0.97 * A)), 1); }
		for (double Q = Top + 14.0; Q < 1080.0; Q += 27.0) { for (const double PX : { X + 9.0, X + Wd - 17.0 }) { S.P.Box(PX, Q, 8.0, 8.0, FLinearColor(0.12f, 0.115f, 0.10f, static_cast<float>(0.85 * A)), 2); } }
		FA9Pen Pen = S.P;
		Pen.Layer += 3;
		for (int32 r = 0; r < Rows.Num(); ++r)
		{
			const int32 N = FMath::Clamp(FMath::FloorToInt((T - Begin[r]) * Cps), 0, Rows[r].Len());
			if (N > 0) { Pen.Text(Rows[r].Left(N), F, X + 32.0, Top + 14.0 + Line * r, FLinearColor(Ink.R, Ink.G, Ink.B, static_cast<float>((r == 0 ? 0.65 : 0.95) * A)), 0.0, false); }
		}
	}

	// ---- üs büyür: arazi defterinden bir çizim; kemer çizgi çizgi kurulur
	void Survey(const FStage& S, const FA9MomentCard& C, double T, double Exit, double Up)
	{
		const double X = S.L + 118.0, Y = 900.0 - Up, E = T - Exit, A = Smooth(T / 0.4) * (1.0 - Smooth((E - 0.7) / 1.0));
		const FLinearColor I(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(0.85 * A));
		auto Part = [&](const TArray<FVector2D>& L, double At, double Take, double W) { const double K = Clamp01((T - At) / Take) * (E > 0.0 ? 1.0 - Smooth(E / 1.2) : 1.0); const int32 N = L.Num() - 1; const double F = K * N; TArray<FVector2D> Q = { L[0] }; for (int32 i = 1; i <= N && i <= F; ++i) { Q.Add(L[i]); } const int32 J = FMath::FloorToInt(F); if (J < N && F > J) { Q.Add(FMath::Lerp(L[J], L[J + 1], F - J)); } if (Q.Num() > 1) { S.P.Line(Q, I, W); } };
		Part({ FVector2D(X - 14, Y), FVector2D(X + 176, Y) }, 0.1, 0.5, 1.2);
		TArray<FVector2D> Big, Small, Rib;
		for (int32 i = 0; i <= 22; ++i) { const double Q = UE_DOUBLE_PI * i / 22; Big.Add(FVector2D(X + 48.0 - 48.0 * FMath::Cos(Q), Y - 56.0 * FMath::Sin(Q))); Small.Add(FVector2D(X + 48.0 - 38.0 * FMath::Cos(Q), Y - 45.0 * FMath::Sin(Q))); Rib.Add(FVector2D(X + 48.0 - 48.0 * FMath::Cos(Q) + 62.0 , Y - 18.0 - 56.0 * FMath::Sin(Q) * 0.86)); }
		Part(Big, 0.5, 0.9, 1.8); Part(Small, 0.9, 0.8, 1.0); Part({ FVector2D(X + 48, Y - 56), FVector2D(X + 110, Y - 66) }, 1.3, 0.35, 1.4); Part({ FVector2D(X + 96, Y), FVector2D(X + 158, Y - 18) }, 1.3, 0.35, 1.4);
		TArray<FVector2D> Back(Rib.GetData() + 11, 12); Part(Back, 1.6, 0.5, 1.4); Part({ FVector2D(X + 38, Y), FVector2D(X + 38, Y - 26), FVector2D(X + 58, Y - 26), FVector2D(X + 58, Y) }, 1.9, 0.4, 1.4);
		const double TX = X + 214.0;
		S.P.Text(A9Language::T(C.Meta).ToUpper(), A9Type::Font(EFace::Mono, 15), TX, Y - 88.0, FLinearColor(Stone.R, Stone.G, Stone.B, static_cast<float>(Smooth((T - 1.0) / 0.5) * (1.0 - Smooth((E - 0.9) / 0.6)))));
		S.Letters(A9Language::T(C.Title), A9Type::Font(EFace::Light, 38), TEXT("b"), TX, Y - 68.0, Ivory, 0.0, 1.5, [&](int32 i, int32, double U) { FGlyph G = Rise(T, 1.3, 0.032, i, U, 0.0, S.bReduced, 10.0); const double Q = Smooth((E - 0.35 - 0.02 * i) / 0.6); G.A *= 1.0 - Q; G.Y += S.bReduced ? 0.0 : 8.0 * Q; return G; });
		S.P.Text(A9Language::T(C.Under), A9Type::Font(EFace::Regular, 19), TX, Y + 0.0, FLinearColor(0.72f, 0.70f, 0.64f, static_cast<float>(Smooth((T - 2.1) / 0.8) * (1.0 - Smooth(E / 0.6)))));
	}

	// ---- insan: mektup gibi tek cümle, sözcük sözcük
	void Letter(const FStage& S, const FA9MomentCard& C, double T, double Exit, double Up)
	{
		const double CX = S.L + S.W * 0.5, Y = 806.0 - Up, E = T - Exit;
		const FSlateFontInfo F = A9Type::Font(EFace::Serif, 34);
		int32 Word = 0;
		TArray<FString> Rows = S.P.Wrap(A9Language::T(C.Title), F, 1000.0);
		for (int32 r = 0; r < FMath::Min(Rows.Num(), 2); ++r)
		{
			TArray<FString> W; Rows[r].ParseIntoArray(W, TEXT(" "));
			double X = CX - S.P.Size(Rows[r], F).X * 0.5;
			for (const FString& One : W)
			{
				const double K = Smooth((T - 0.3 - 0.20 * Word) / 1.0), G = Smooth((E - 0.10 * Word) / 0.8);
				S.P.Text(One, F, X, Y + 46.0 * r + (S.bReduced ? 0.0 : 5.0 * (1.0 - K) - 6.0 * G), FLinearColor(Ivory.R, Ivory.G, Ivory.B, static_cast<float>(K * (1.0 - G))));
				X += S.P.Size(One + TEXT(" "), F).X;
				++Word;
			}
		}
		S.P.Text(A9Language::T(C.Under), A9Type::Font(EFace::Regular, 18, 40), CX, Y + 62.0 + 46.0 * (FMath::Min(Rows.Num(), 2) - 1), FLinearColor(Stone.R, Stone.G, Stone.B, static_cast<float>(Smooth((T - 1.8) / 1.2) * (1.0 - Smooth((E - 0.4) / 0.9)))), 0.5);
	}
}

void UA9MomentWidget::Set(const FA9MomentCard* InCard, double InT, bool bInReduced, float InRaise)
{
	const bool bNew = InCard && (!bAny || InCard->Key != Card.Key || InCard->Kind != Card.Kind || InCard->Title != Card.Title);
	const bool bWas = bAny;
	bAny = InCard != nullptr;
	if (InCard) { if (bNew) { Card = *InCard; Widths.Reset(); } T = InT; }
	bReduced = bInReduced;
	Raise = InRaise;
	if (bAny || bWas) { Invalidate(EInvalidateWidgetReason::Paint); }
}

int32 UA9MomentWidget::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	if (!bAny) { return Layer; }
	const FA9Pen P(Out, G, Layer + 1);
	// Geniş ekranda kart uzaklara dağılmaz: orta 16:9 alan. Dar ekranda bütün genişlik.
	const double Full = P.S.X / FMath::Max(P.K, 0.01), W = FMath::Min(Full, 1920.0), L = (Full - W) * 0.5;
	const FStage S{ P, Widths, L, W, bReduced };
	const double Exit = A9Moments::ExitAt(Card.Kind), Up = 96.0 * Raise;
	switch (A9Moments::Spec(Card.Kind).Style)
	{
	case EA9MomentStyle::Dossier: Dossier(S, Card, T, Exit, Up); break;
	case EA9MomentStyle::Ceremony: Ceremony(S, Card, T, Exit, Card.Kind == EA9Moment::MarsLanding); break;
	case EA9MomentStyle::Still: Still(S, Card, T, Exit); break;
	case EA9MomentStyle::Mark: DrawMark(S, Card, T, Exit, Up); break;
	case EA9MomentStyle::Map: Map(S, Card, T, Exit, Up); break;
	case EA9MomentStyle::Teleprinter: Teleprinter(S, Card, T, Exit); break;
	case EA9MomentStyle::Survey: Survey(S, Card, T, Exit, Up); break;
	case EA9MomentStyle::Letter: Letter(S, Card, T, Exit, Up); break;
	default: break;
	}
	return Layer + 8;
}
