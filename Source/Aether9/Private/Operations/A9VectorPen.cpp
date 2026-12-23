// A9VectorPen.cpp

#include "Operations/A9VectorPen.h"

#include "Language/A9Language.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"

namespace
{
	struct FA9Stroke { int32 Wide; const char* Path; };
	const FA9Stroke StrokeRows[] = {
#include "A9StrokeFont.inl"
	};
	constexpr float CapUnits = 21.f;
	/** Danca ve Türkçe harfler: temel harf ve üstüne ya da altına çizilen işaret. İşaret, harfin ortasına göre (yazı biriminde). */
	struct FA9Accent { TCHAR Letter, Base; const char* Mark; };
	const FA9Accent Accents[] = {
		{ 0x00D6, TEXT('O'), "L9L; T9T;" }, { 0x00DC, TEXT('U'), "L9L; T9T;" }, { 0x0130, TEXT('I'), "P8P:" }, { 0x011E, TEXT('G'), "K8L:N;R;T:U8" }, { 0x00C7, TEXT('C'), "PUPXRYRZQ[N[" }, { 0x015E, TEXT('S'), "PUPXRYRZQ[N[" },
		{ 0x00C5, TEXT('A'), "P<N;M9N7P6R7S9R;P<" }, { 0x00D8, TEXT('O'), "HUXA" },
		{ 0x00C2, TEXT('A'), "N<R7V<" }, { 0x00CE, TEXT('I'), "N<R7V<" }, { 0x00DB, TEXT('U'), "N<R7V<" } };
	const FA9Accent* AccentOf(TCHAR C) { if (static_cast<int32>(C) < 128) { return nullptr; } const TCHAR U = C == 0x0131 ? TEXT('I') : (C == 0x015F || C == 0x011F ? static_cast<TCHAR>(C - 1) : FChar::ToUpper(C)); for (const FA9Accent& A : Accents) { if (A.Letter == U) { return &A; } } return nullptr; }
	/** Çevrilir; Æ iki harfle, noktasız ı büyük I ile çizilir. */
	FString Shown(const FString& S)
	{
		FString R = A9Language::T(S);
		R.ReplaceInline(TEXT("\u00C6"), TEXT("AE"), ESearchCase::CaseSensitive); R.ReplaceInline(TEXT("\u00E6"), TEXT("ae"), ESearchCase::CaseSensitive); R.ReplaceInline(TEXT("\u0131"), TEXT("I"), ESearchCase::CaseSensitive);
		return R;
	}
	const FA9Stroke& StrokeOf(TCHAR C) { if (const FA9Accent* A = AccentOf(C)) { C = A->Base; } const int32 I = static_cast<int32>(C) - 32; return StrokeRows[I >= 0 && I < UE_ARRAY_COUNT(StrokeRows) ? I : 0]; }
}

int32 FA9VectorPen::Num() const { return List.Num(); }

void FA9VectorPen::Tri(const FVector2D& A, const FVector2D& B, const FVector2D& C, const FLinearColor& Ca, const FLinearColor& Cb, const FLinearColor& Cc)
{
	FV3& T = List.AddDefaulted_GetRef();
	T.P[0] = A; T.P[1] = B; T.P[2] = C;
	T.C[0] = Ca; T.C[1] = Cb; T.C[2] = Cc;
}

void FA9VectorPen::Strip(const FVector2D& A, const FVector2D& B, float Half, const FLinearColor& C)
{
	// Ortası parlak, kenarı saydam: pürüzsüz çizgi. Uçlar yarım genişlik uzar.
	FVector2D D = B - A;
	const double L = D.Size();
	D = L > 1e-4 ? D / L : FVector2D(1.0, 0.0);
	const FVector2D S(-D.Y * Half, D.X * Half), P = A - D * (Half * 0.4), Q = B + D * (Half * 0.4);
	const FLinearColor Z(C.R, C.G, C.B, 0.f);
	Tri(P, Q, Q + S, C, C, Z); Tri(P, Q + S, P + S, C, Z, Z);
	Tri(P, Q, Q - S, C, C, Z); Tri(P, Q - S, P - S, C, Z, Z);
}

void FA9VectorPen::Line(const FVector2D& A, const FVector2D& B, const FLinearColor& C, float W)
{
	const FVector2D P = Map(A), Q = Map(B);
	const float H = Width * W * Scale;
	Strip(P, Q, H, C);
	if (Glow > 0.f && W > 1.15f) { FLinearColor G = C; G.A *= 0.16f * Glow; Strip(P, Q, H * 4.5f, G); }
}

void FA9VectorPen::Path(const TArray<FVector2D>& P, const FLinearColor& C, float W, bool bClosed)
{
	for (int32 i = 1; i < P.Num(); ++i) { Line(P[i - 1], P[i], C, W); }
	if (bClosed && P.Num() > 2) { Line(P.Last(), P[0], C, W); }
}

void FA9VectorPen::Dash(const FVector2D& A, const FVector2D& B, const FLinearColor& C, float On, float Off, float W)
{
	const double L = (B - A).Size();
	if (L < 1e-3) { return; }
	const FVector2D D = (B - A) / L;
	for (double T = 0.0; T < L; T += On + Off) { Line(A + D * T, A + D * FMath::Min(L, T + On), C, W); }
}

void FA9VectorPen::Circle(const FVector2D& O, float R, const FLinearColor& C, float W, float From, float To)
{
	const int32 N = FMath::Clamp(FMath::CeilToInt(FMath::Abs(To - From) / 360.f * FMath::Clamp(R * 1.1f, 12.f, 120.f)), 3, 160);
	FVector2D Last;
	for (int32 i = 0; i <= N; ++i)
	{
		const float A = FMath::DegreesToRadians(From + (To - From) * i / N);
		const FVector2D P = O + FVector2D(FMath::Cos(A), FMath::Sin(A)) * R;
		if (i) { Line(Last, P, C, W); }
		Last = P;
	}
}

void FA9VectorPen::Box(float X, float Y, float W, float H, const FLinearColor& C, float Thick)
{
	Path({ FVector2D(X, Y), FVector2D(X + W, Y), FVector2D(X + W, Y + H), FVector2D(X, Y + H) }, C, Thick, true);
}

void FA9VectorPen::Quad(const FVector2D& A, const FVector2D& B, const FVector2D& C, const FVector2D& D, const FLinearColor& Ca, const FLinearColor& Cb)
{
	Tri(Map(A), Map(B), Map(C), Ca, Ca, Cb);
	Tri(Map(A), Map(C), Map(D), Ca, Cb, Cb);
}

void FA9VectorPen::Fill(float X, float Y, float W, float H, const FLinearColor& C) { Quad(FVector2D(X, Y), FVector2D(X + W, Y), FVector2D(X + W, Y + H), FVector2D(X, Y + H), C, C); }

float FA9VectorPen::Wide(const FString& T, float Size)
{
	float W = 0.f;
	for (const TCHAR C : Shown(T)) { W += StrokeOf(C).Wide; }
	return W * Size / CapUnits;
}

float FA9VectorPen::Text(const FString& T, float X, float Y, float Size, const FLinearColor& C, int32 Align, float W, float Shake)
{
	const float K = Size / CapUnits, All = Wide(T, Size);
	if (Align) { X -= Align == 1 ? All * 0.5f : All; }
	uint32 Seed = GetTypeHash(T);
	auto Rnd = [&Seed, Shake]() { Seed = Seed * 1664525u + 1013904223u; return (static_cast<float>(Seed >> 16) / 65535.f - 0.5f) * Shake; };
	for (const TCHAR Ch : Shown(T))
	{
		const FA9Stroke& G = StrokeOf(Ch);
		const FVector2D J(Rnd() * 0.6f, Rnd());
		bool bDown = false;
		FVector2D Last;
		for (const char* P = G.Path; *P; )
		{
			if (*P == ' ') { bDown = false; ++P; continue; }
			// 64 kaydırma; satırın üst çizgisi 0.
			const FVector2D Q = FVector2D(X + (P[0] - 64) * K, Y + (P[1] - 64) * K) + J + FVector2D(Rnd(), Rnd()) * 0.35;
			if (bDown) { Line(Last, Q, C, W); }
			Last = Q;
			bDown = true;
			P += 2;
		}
		if (const FA9Accent* A = AccentOf(Ch))
		{
			bDown = false;
			const float Mid = X + G.Wide * 0.5f * K;
			for (const char* P = A->Mark; *P; )
			{
				if (*P == ' ') { bDown = false; ++P; continue; }
				const FVector2D Q = FVector2D(Mid + (P[0] - 80) * K, Y + (P[1] - 64) * K) + J;
				if (bDown) { Line(Last, Q, C, W); }
				Last = Q;
				bDown = true;
				P += 2;
			}
		}
		X += G.Wide * K;
	}
	return All;
}

float FA9VectorPen::Wrap(const FString& T, float X, float Y, float Room, float Size, float Step, const FLinearColor& C, float Shake)
{
	TArray<FString> Words;
	A9Language::T(T).ParseIntoArray(Words, TEXT(" "));
	FString L;
	for (const FString& Q : Words)
	{
		const FString Try = L.IsEmpty() ? Q : L + TEXT(" ") + Q;
		if (Wide(Try, Size) > Room && !L.IsEmpty()) { Text(L, X, Y, Size, C, 0, 1.f, Shake); Y += Step; L = Q; } else { L = Try; }
	}
	if (!L.IsEmpty()) { Text(L, X, Y, Size, C, 0, 1.f, Shake); Y += Step; }
	return Y;
}

void FA9VectorPen::Flush(UCanvas* Canvas, bool bAdd)
{
	if (!Canvas || !Canvas->Canvas || List.Num() == 0) { List.Reset(); return; }
	TArray<FCanvasUVTri> Tris;
	Tris.Reserve(List.Num());
	for (const FV3& T : List)
	{
		FCanvasUVTri& U = Tris.AddDefaulted_GetRef();
		U.V0_Pos = T.P[0]; U.V1_Pos = T.P[1]; U.V2_Pos = T.P[2];
		U.V0_Color = T.C[0]; U.V1_Color = T.C[1]; U.V2_Color = T.C[2];
	}
	FCanvasTriangleItem Item(Tris, GWhiteTexture);
	Item.BlendMode = bAdd ? SE_BLEND_Additive : SE_BLEND_Translucent;
	Canvas->DrawItem(Item);
	List.Reset();
}
