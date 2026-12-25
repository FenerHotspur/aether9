// A9MarsLanderHud.cpp
// İniş ekranı: drone ekranıyla aynı dil (ince çizgi, tek satır). Her sayı benzetimden gelir.

#include "Mars/A9MarsLander.h"

#include "Gamepad/A9PadGuide.h"
#include "Gamepad/A9Gamepad.h"
#include "Language/A9Language.h"
#include "Living/A9LunarMemory.h"
#include "UI/A9Type.h"

int32 UA9MarsLanderHud::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const AA9MarsLander* L = Of.Get();
	if (!L || !L->IsOpen()) { return Layer; }
	using namespace A9MarsLanding;
	const FState& S = L->State();
	FA9Pen P(Out, G, Layer);
	const double K = P.K, W = P.S.X, H = P.S.Y, X0 = W * 0.5, Y0 = H * 0.5;
	const FLinearColor White(0.86f, 0.88f, 0.87f, 0.92f), Faint(0.72f, 0.75f, 0.74f, 0.55f), Amber(1.f, 0.62f, 0.16f, 1.f), Red(0.95f, 0.22f, 0.16f, 1.f), Green(0.45f, 0.85f, 0.42f, 1.f), Plate(0.01f, 0.012f, 0.016f, 0.55f);
	const FSlateFontInfo Small = A9Type::Font(A9Type::EFace::Mono, 13.0 * K), Mid = A9Type::Font(A9Type::EFace::Mono, 15.0 * K), Big = A9Type::Font(A9Type::EFace::Mono, 25.0 * K);
	auto T = [](const TCHAR* Raw) { return A9Language::T(Raw); };
	auto Line = [&](double XA, double YA, double XB, double YB, const FLinearColor& C, double Th = 1.4) { P.Line({ FVector2D(XA, YA), FVector2D(XB, YB) }, C, Th * K); };
	const FString Key = !L->Note().IsEmpty() ? A9Language::T(A9Gamepad::Prompt(UA9PadGuide::Gate(this, L->Note()))) : FString();
	const double Agl = L->Height(), Down = -S.V.Z, Gs = S.V.Size2D();

	if (L->End() != EEnd::None)
	{
		// Sonuç: üç sayı, bir sözcük.
		const bool bSafe = L->End() == EEnd::Safe;
		const FLinearColor C = bSafe ? Green : L->End() == EEnd::Hard || L->End() == EEnd::Aborted ? Amber : Red;
		const FString Word = T(bSafe ? TEXT("Landed on Mars") : L->End() == EEnd::Aborted ? TEXT("Landing aborted") : L->End() == EEnd::Hard ? TEXT("Hard landing. The legs are damaged") : TEXT("The ship is lost"));
		const double Y = H * 0.68;
		P.Box(X0 - 330 * K, Y - 12 * K, 660 * K, 112 * K, Plate);
		Line(X0 - 330 * K, Y - 12 * K, X0 - 330 * K, Y + 100 * K, C, 4.0);
		P.Text(Word, Big, X0, Y, C, 0.5);
		if (L->End() == EEnd::Aborted) { if (!Key.IsEmpty()) { P.Prompt(Key, X0, H * 0.86, 16.0, FA9Pen::Ivory, FA9Pen::Amber); } return Layer + 3; }
		const FString V[4] = { FString::Printf(TEXT("%.1f m/s"), L->Down()), FString::Printf(TEXT("%.1f m/s"), L->Slide()), FString::Printf(TEXT("%.1f m"), L->Miss()), FString::Printf(TEXT("%.0f kg"), S.Fuel) };
		const TCHAR* N[4] = { TEXT("DESCENT"), TEXT("DRIFT"), TEXT("FROM THE MARK"), TEXT("FUEL LEFT") };
		for (int32 k = 0; k < 4; ++k) { const double X = X0 + (k - 1.5) * 158 * K; P.Text(T(N[k]), Small, X, Y + 42 * K, Faint, 0.5); P.Text(V[k], Mid, X, Y + 62 * K, White, 0.5); }
		if (!Key.IsEmpty()) { P.Prompt(Key, X0, H * 0.86, 16.0, FA9Pen::Ivory, FA9Pen::Amber); }
		return Layer + 3;
	}

	// ---- işaret ve aracın kendi yolunun ucu
	auto Mark = [&](const FVector& M, const FLinearColor& C, bool bMain)
	{
		FVector2D At;
		if (!L->Sees(M) || !L->Project(M, At)) { return; }
		const double X = X0 + At.X * W * 0.5, Y = Y0 + At.Y * W * 0.5;
		if (X < 40 * K || X > W - 40 * K || Y < 40 * K || Y > H - 40 * K) { return; }
		if (bMain)
		{
			TArray<FVector2D> R;
			for (int32 q = 0; q <= 24; ++q)
			{
				// Yerde 7 m yarıçaplı halka: ayakların kapladığı yer.
				const double A = q * UE_DOUBLE_TWO_PI / 24.0;
				FVector2D E;
				if (L->Project(M + FVector(FMath::Cos(A), FMath::Sin(A), 0.0) * 7.0, E)) { R.Add(FVector2D(X0 + E.X * W * 0.5, Y0 + E.Y * W * 0.5)); }
			}
			if (R.Num() > 20 && FMath::Abs(R[0].X - R[12].X) > 16 * K) { P.Line(R, C, 1.8 * K); }
			else { P.Line({ FVector2D(X - 10 * K, Y), FVector2D(X, Y - 10 * K), FVector2D(X + 10 * K, Y), FVector2D(X, Y + 10 * K), FVector2D(X - 10 * K, Y) }, C, 1.8 * K); }
			const FString N = FString::Printf(TEXT("%.0f m"), FVector::Dist(S.P, M));
			P.Text(N, Small, X + 18 * K, Y - 22 * K, C);
		}
		else { Line(X - 9 * K, Y, X + 9 * K, Y, C, 1.8); Line(X, Y - 9 * K, X, Y + 9 * K, C, 1.8); }
	};
	const bool bSteep = L->SlopeHere() > 10.0;
	if (S.Mode == EMode::Autopilot) { Mark(S.Target, bSteep ? Red : S.bShort ? Amber : Green, true); }
	else { Mark(L->Impact(), White, false); }
	if (L->View() == 3) { if (!Key.IsEmpty()) { P.Prompt(Key, X0, H * 0.94, 16.0, FA9Pen::Ivory, FA9Pen::Amber); } return Layer + 4; }      // kabinde sayılar göstergelerdedir

	// ---- sol: yükseklik ve alçalma; sağ: yatay hız ve yakıt
	auto Pair = [&](double X, double Side, double Y, const TCHAR* Name, const FString& V, const FLinearColor& C) { P.Text(T(Name), Small, X, Y, Faint, Side > 0 ? 0.0 : 1.0); P.Text(V, Big, X, Y + 17 * K, C, Side > 0 ? 0.0 : 1.0); };
	const double LX = 74 * K, RX = W - 74 * K, Row = 66 * K;
	const double Most = FMath::Max(2.5, 0.85 * FMath::Sqrt(2.0 * 4.0 * FMath::Max(0.0, Agl)));      // kalan itkiyle durdurulabilen hız: 4 m/s2 fren
	const bool bFast = S.Mode != EMode::Autopilot && Down > Most && Agl < 700.0;
	Pair(LX, 1, Y0 - Row * 1.5, TEXT("ALTITUDE"), Agl > 1000.0 ? FString::Printf(TEXT("%.2f km"), Agl * 0.001) : FString::Printf(TEXT("%.0f m"), Agl), White);
	Pair(LX, 1, Y0 - Row * 0.5, TEXT("DESCENT"), FString::Printf(TEXT("%.1f m/s"), Down), bFast ? Red : White);
	Pair(LX, 1, Y0 + Row * 0.5, TEXT("GROUND SPEED"), FString::Printf(TEXT("%.1f m/s"), Gs), Agl < 15.0 && Gs > 1.2 ? Amber : White);
	const double Burn = BurnTime(S);
	const FLinearColor FuelC = Burn < 15.0 ? Red : Burn < 35.0 ? Amber : White;
	Pair(RX, -1, Y0 - Row * 1.5, TEXT("FUEL"), FString::Printf(TEXT("%.0f%%"), S.Fuel / Tank * 100.0), FuelC);
	P.Text(FString::Printf(TEXT("%.0f s"), Burn), Mid, RX, Y0 - Row * 1.5 + 53 * K, FuelC, 1.0);
	Pair(RX, -1, Y0 - Row * 0.3, TEXT("THRUST"), FString::Printf(TEXT("%.0f%%"), S.Throttle * 100.0), White);
	{
		const double Bx = RX - 150 * K, By = Y0 - Row * 0.3 + 58 * K;
		Line(Bx, By, RX, By, Faint, 1.2);
		Line(Bx, By, Bx + 150 * K * S.Throttle, By, White, 3.0);
		if (S.Mode == EMode::Hands) { const double X = Bx + 150 * K * S.Lever; Line(X, By - 7 * K, X, By + 7 * K, Amber, 2.0); }
	}
	Pair(RX, -1, Y0 + Row * 0.75, TEXT("LOAD"), FString::Printf(TEXT("%.1f g"), S.Load), White);
	if (S.Mode == EMode::Rate) { P.Text(FString::Printf(TEXT("%s %.1f m/s"), *T(TEXT("HELD DESCENT")), S.Sink), Mid, LX, Y0 + Row * 1.5, Amber); }

	// ---- üst: kim uçuruyor
	P.Text(TEXT("MHLV"), Mid, X0 - 190 * K, 40 * K, White, 1.0);
	P.Text(T(S.Mode == EMode::Autopilot ? TEXT("AUTOPILOT") : TEXT("MANUAL")), Mid, X0, 40 * K, S.Mode == EMode::Autopilot ? Green : Amber, 0.5);
	P.Text(T(TEXT("FLIGHT SIMULATOR")), Mid, X0 + 190 * K, 40 * K, Faint);

	// ---- eğim
	const double Lean = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(S.Up.Z, -1.0, 1.0)));
	if (Agl < 400.0)
	{
		const FVector Ahead = FRotator(0, S.Yaw, 0).Vector(), Side = FRotator(0, S.Yaw + 90.0, 0).Vector();
		const FVector2D C(X0, H * 0.90), Tilt(FVector::DotProduct(S.Up, Side), -FVector::DotProduct(S.Up, Ahead));
		TArray<FVector2D> R;
		for (int32 q = 0; q <= 24; ++q) { const double A = q * UE_DOUBLE_TWO_PI / 24.0; R.Add(C + FVector2D(FMath::Cos(A), FMath::Sin(A)) * 30.0 * K); }
		P.Line(R, Faint, 1.2 * K);
		const FVector2D E = C + Tilt.GetClampedToMaxSize(0.55) * 54.0 * K;
		Line(E.X - 6 * K, E.Y, E.X + 6 * K, E.Y, Lean > 8.0 && Agl < 20.0 ? Red : White, 2.0); Line(E.X, E.Y - 6 * K, E.X, E.Y + 6 * K, Lean > 8.0 && Agl < 20.0 ? Red : White, 2.0);
		P.Text(FString::Printf(TEXT("%s %.0f\u00B0"), *T(TEXT("SLOPE")), L->SlopeHere()), Small, X0 + 48 * K, H * 0.90 - 8 * K, bSteep ? Red : Faint);
	}

	// ---- uyarı: tek ve en ağırı
	const TCHAR* Warn = S.Fuel <= 0.0 ? TEXT("NO FUEL") : Burn < 15.0 ? TEXT("FUEL LOW. LAND NOW") : bFast ? TEXT("DESCENDING TOO FAST") : bSteep ? TEXT("TOO STEEP. MOVE THE MARK") : S.bShort && Agl > 200.0 ? TEXT("THE MARK IS OUT OF REACH") : nullptr;
	if (Warn)
	{
		const FString V = T(Warn);
		const FVector2D Sz = P.Size(V, Big);
		const FLinearColor C = S.Fuel <= 0.0 || Burn < 15.0 || bFast ? Red : Amber;
		P.Box(X0 - Sz.X * 0.5 - 18 * K, H * 0.14, Sz.X + 36 * K, Sz.Y + 8 * K, Plate);
		Line(X0 - Sz.X * 0.5 - 18 * K, H * 0.14, X0 - Sz.X * 0.5 - 18 * K, H * 0.14 + Sz.Y + 8 * K, C, 4.0);
		P.Text(V, Big, X0, H * 0.14 + 4 * K, C, 0.5);
	}
	if (!Key.IsEmpty()) { P.Prompt(Key, X0, H * 0.94, 16.0, FA9Pen::Ivory, FA9Pen::Amber); }
	return Layer + 4;
}
