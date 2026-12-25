// A9DroneHud.cpp
// Drone kamerasının ekranı (sahibin üç ekran taslağından). Her sayı benzetimden gelir; ölçülmeyen şey yazılmaz.

#include "Drone/A9DroneFlight.h"

#include "Gamepad/A9PadGuide.h"
#include "Gamepad/A9Gamepad.h"
#include "Language/A9Language.h"
#include "UI/A9Type.h"

int32 UA9DroneHud::NativePaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	Layer = Super::NativePaint(Args, G, Cull, Out, Layer, Style, bEnabled);
	const AA9DroneFlight* D = Of.Get();
	if (!D || !D->IsOpen()) { return Layer; }
	const A9Drone::FState& S = D->State();
	const A9Drone::FSpec& A = D->Spec();
	FA9Pen P(Out, G, Layer);
	const double K = P.K, W = P.S.X, H = P.S.Y, X0 = W * 0.5, Y0 = H * 0.5;
	const FLinearColor White(0.86f, 0.88f, 0.87f, 0.92f), Faint(0.72f, 0.75f, 0.74f, 0.55f), Amber(1.f, 0.62f, 0.16f, 1.f), Red(0.95f, 0.22f, 0.16f, 1.f), Green(0.45f, 0.85f, 0.42f, 1.f), Plate(0.01f, 0.012f, 0.016f, 0.55f);
	const FSlateFontInfo Small = A9Type::Font(A9Type::EFace::Mono, 13.0 * K), Mid = A9Type::Font(A9Type::EFace::Mono, 15.0 * K), Big = A9Type::Font(A9Type::EFace::Mono, 25.0 * K);
	auto T = [](const TCHAR* Raw) { return A9Language::T(Raw); };
	auto Line = [&](double XA, double YA, double XB, double YB, const FLinearColor& C, double Th = 1.4) { P.Line({ FVector2D(XA, YA), FVector2D(XB, YB) }, C, Th * K); };
	auto Corner = [&](double CX, double CY, double R, double L, const FLinearColor& C)
	{
		for (int32 q = 0; q < 4; ++q) { const double Sx = q & 1 ? 1.0 : -1.0, Sy = q & 2 ? 1.0 : -1.0; P.Line({ FVector2D(CX + Sx * R, CY + Sy * (R - L)), FVector2D(CX + Sx * R, CY + Sy * R), FVector2D(CX + Sx * (R - L), CY + Sy * R) }, C, 1.5 * K); }
	};
	const FString Key = !D->Note().IsEmpty() ? A9Language::T(A9Gamepad::Prompt(UA9PadGuide::Gate(this, D->Note()))) : FString();

	if (D->Outside())
	{
		if (!Key.IsEmpty()) { P.Prompt(Key, X0, H * 0.86, 16.0, FA9Pen::Ivory, FA9Pen::Amber); }
		return Layer + 3;
	}

	// ---- çerçeve ve üst şerit
	const double M = 34.0 * K;
	for (int32 q = 0; q < 4; ++q) { const double X = q & 1 ? W - M : M, Y = q & 2 ? H - M : M, Sx = q & 1 ? -1.0 : 1.0, Sy = q & 2 ? -1.0 : 1.0; P.Line({ FVector2D(X, Y + Sy * 62 * K), FVector2D(X, Y), FVector2D(X + Sx * 62 * K, Y) }, White, 2.4 * K); }
	P.Text(FString(A.Id), Mid, X0 - 250 * K, 24 * K, White);
	static const TCHAR* Modes[] = { TEXT("OPTICAL"), TEXT("THERMAL"), TEXT("NIGHT VISION"), TEXT("MINERALS") };
	P.Text(T(Modes[static_cast<int32>(D->Cam())]), Mid, X0 + 250 * K, 24 * K, D->Cam() == A9Drone::ECam::Optical ? White : Amber, 1.0);

	// ---- sol üst: güç, telsiz, uçuş kipi
	const double Left = A9Drone::HoverTime(S, A, D->Air()), Share = A.bMars ? S.Energy / A.Battery : S.Gas / A.Gas;
	double Y = 58.0 * K;
	const double L0 = 62.0 * K, R0 = W - 62.0 * K, Row = 24.0 * K;
	const FLinearColor FuelC = Share < 0.15 ? Red : (S.bReserve ? Amber : White);
	P.Line({ FVector2D(L0, Y + 3 * K), FVector2D(L0 + 34 * K, Y + 3 * K), FVector2D(L0 + 34 * K, Y + 17 * K), FVector2D(L0, Y + 17 * K), FVector2D(L0, Y + 3 * K) }, FuelC, 1.2 * K);
	P.Box(L0 + 3 * K, Y + 6 * K, 28 * K * FMath::Clamp(Share, 0.0, 1.0), 8 * K, FuelC);
	P.Text(FString::Printf(TEXT("%s %.0f%%   %d:%02d"), *T(A.bMars ? TEXT("BATTERY") : TEXT("GAS")), Share * 100.0, static_cast<int32>(Left) / 60, static_cast<int32>(Left) % 60), Mid, L0 + 46 * K, Y, FuelC); Y += Row;
	if (!A.bMars) { P.Text(FString::Printf(TEXT("%s %.0f%%"), *T(TEXT("BATTERY")), S.Energy / A.Battery * 100.0), Mid, L0, Y, S.Energy / A.Battery < 0.15 ? Red : White); Y += Row; }
	P.Text(FString::Printf(TEXT("%s %.0f%%"), *T(TEXT("SIGNAL")), S.Signal * 100.0), Mid, L0, Y, S.Signal < 0.06 ? Red : (S.Signal < 0.3 ? Amber : White)); Y += Row;
	static const TCHAR* Autos[] = { TEXT("MANUAL"), TEXT("RETURNING"), TEXT("ROUTE"), TEXT("LANDING") };
	P.Text(S.bFlying ? T(Autos[static_cast<int32>(S.Auto)]) : T(TEXT("ON THE GROUND")), Mid, L0, Y, S.Auto == A9Drone::EAuto::Manual ? White : Amber); Y += Row;
	if (S.Harm > 0.05) { P.Text(FString::Printf(TEXT("%s %.0f%%"), *T(TEXT("DAMAGE")), S.Harm * 100.0), Mid, L0, Y, S.Harm > 0.5 ? Red : Amber); }

	// ---- sağ üst: kayıt, bellek
	P.Text(FString::Printf(TEXT("%s %d"), *T(TEXT("PICTURES LEFT")), D->ShotsLeft()), Mid, R0, 58 * K, D->ShotsLeft() ? White : Red, 1.0);
	P.Text(FString::Printf(TEXT("%02d:%02d"), static_cast<int32>(S.Clock) / 60, static_cast<int32>(S.Clock) % 60), Mid, R0, 58 * K + Row, White, 1.0);
	P.Text(FString::Printf(TEXT("%s %.1f %s"), *T(TEXT("EARTH")), D->Delay() > 90.0 ? D->Delay() / 60.0 : D->Delay(), D->Delay() > 90.0 ? TEXT("min") : TEXT("s")), Mid, R0, 58 * K + Row * 2, Faint, 1.0);

	// ---- pusula şeridi
	const double Hdg = FMath::Fmod(S.Yaw + 360.0, 360.0), Tw = 300.0 * K, Ty = 70.0 * K;
	for (int32 q = -6; q <= 6; ++q)
	{
		const double Deg = FMath::RoundToDouble(Hdg / 10.0) * 10.0 + q * 10.0, X = X0 + (Deg - Hdg) / 60.0 * Tw;
		if (FMath::Abs(X - X0) > Tw) { continue; }
		const int32 V = (FMath::RoundToInt32(Deg) + 720) % 360;
		const bool bLong = V % 30 == 0;
		Line(X, Ty + 20 * K, X, Ty + (bLong ? 34 : 28) * K, bLong ? White : Faint);
		if (bLong) { P.Text(V == 0 ? TEXT("N") : V == 90 ? TEXT("E") : V == 180 ? TEXT("S") : V == 270 ? TEXT("W") : *FString::Printf(TEXT("%03d"), V), Small, X, Ty, White, 0.5); }
	}
	P.Text(FString::Printf(TEXT("%03d\u00B0"), FMath::RoundToInt32(Hdg) % 360), Big, X0, Ty + 40 * K, White, 0.5);

	// ---- iki cetvel: solda yükseklik, sağda hız
	auto Scale = [&](double X, double Side, double V, double StepV, double Per, const FString& Label, const FString& Now)
	{
		const double Half = 190.0 * K;
		Line(X, Y0 - Half, X, Y0 + Half, Faint, 1.2);
		for (int32 q = -20; q <= 20; ++q)
		{
			const double Val = (FMath::FloorToDouble(V / StepV) + q) * StepV, Yv = Y0 - (Val - V) / StepV * Per * K;
			if (FMath::Abs(Yv - Y0) > Half || Val < -0.001) { continue; }
			const bool bLong = FMath::RoundToInt32(Val / StepV) % 5 == 0;
			Line(X, Yv, X - Side * (bLong ? 16 : 8) * K, Yv, bLong ? White : Faint, 1.2);
			if (bLong && FMath::Abs(Yv - Y0) > 24 * K) { P.Text(FString::Printf(TEXT("%.0f"), Val), Small, X - Side * 24 * K, Yv - 9 * K, Faint, Side > 0 ? 1.0 : 0.0); }
		}
		P.Text(Label, Small, X + Side * 16 * K, Y0 - 34 * K, Faint, Side > 0 ? 0.0 : 1.0);
		P.Text(Now, Big, X + Side * 16 * K, Y0 - 17 * K, White, Side > 0 ? 0.0 : 1.0);
		P.Line({ FVector2D(X + Side * 11 * K, Y0 - 6 * K), FVector2D(X + Side * 2 * K, Y0), FVector2D(X + Side * 11 * K, Y0 + 6 * K) }, Amber, 1.8 * K);
	};
	const double Agl = S.Altitude();
	Scale(118 * K, 1.0, Agl, Agl > 100.0 ? 10.0 : 1.0, 16.0, T(TEXT("ALTITUDE")), FString::Printf(TEXT("%.1f m"), Agl));
	P.Text(FString::Printf(TEXT("%+.1f m/s"), S.V.Z), Mid, 134 * K, Y0 + 18 * K, S.V.Z < -2.0 && Agl < 12.0 ? Red : White);
	const double Gs = FVector(S.V.X, S.V.Y, 0).Size();
	Scale(W - 118 * K, -1.0, Gs, 1.0, 16.0, T(TEXT("GROUND SPEED")), FString::Printf(TEXT("%.1f m/s"), Gs));
	if (A.bMars)
	{
		const FVector Wind = D->Air().Wind;
		P.Text(FString::Printf(TEXT("%s %.1f m/s"), *T(TEXT("WIND")), Wind.Size()), Mid, W - 134 * K, Y0 + 18 * K, Wind.Size() > 8.0 ? Amber : White, 1.0);
		const double Rel = FMath::DegreesToRadians(Wind.Rotation().Yaw - S.Yaw);
		const FVector2D C(W - 150 * K, Y0 + 66 * K), Dir(FMath::Sin(Rel), -FMath::Cos(Rel)), Nrm(-Dir.Y, Dir.X);
		P.Line({ C - Dir * 13 * K, C + Dir * 13 * K }, White, 1.6 * K);
		P.Line({ C + Dir * 5 * K + Nrm * 5 * K, C + Dir * 13 * K, C + Dir * 5 * K - Nrm * 5 * K }, White, 1.6 * K);
		P.Text(FString::Printf(TEXT("%.0f \u00B0C"), D->Air().TempC), Small, W - 172 * K, Y0 + 58 * K, Faint, 1.0);
	}

	// ---- orta: nişan ve yatıklık yayı
	Corner(X0, Y0, 46 * K, 16 * K, Faint);
	Line(X0 - 14 * K, Y0, X0 - 5 * K, Y0, White); Line(X0 + 5 * K, Y0, X0 + 14 * K, Y0, White); Line(X0, Y0 - 14 * K, X0, Y0 - 5 * K, White); Line(X0, Y0 + 5 * K, X0, Y0 + 14 * K, White);
	const FVector Side = FRotator(0, S.Yaw + 90.0, 0).Vector(), Ahead = FRotator(0, S.Yaw, 0).Vector();
	const double Roll = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(FVector::DotProduct(S.Up, Side), -1.0, 1.0))), Nose = -FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(FVector::DotProduct(S.Up, Ahead), -1.0, 1.0)));
	{
		TArray<FVector2D> Arc;
		const double R = 172.0 * K;
		for (int32 q = -30; q <= 30; q += 3) { const double An = FMath::DegreesToRadians(q); Arc.Add(FVector2D(X0 + R * FMath::Sin(An), Y0 - R * FMath::Cos(An))); }
		P.Line(Arc, Faint, 1.3 * K);
		for (int32 q = -30; q <= 30; q += 10) { const double An = FMath::DegreesToRadians(q); Line(X0 + R * FMath::Sin(An), Y0 - R * FMath::Cos(An), X0 + (R + (q ? 8 : 14) * K) * FMath::Sin(An), Y0 - (R + (q ? 8 : 14) * K) * FMath::Cos(An), Faint); }
		const double An = FMath::DegreesToRadians(FMath::Clamp(Roll, -32.0, 32.0));
		const FVector2D Tip(X0 + (R - 3 * K) * FMath::Sin(An), Y0 - (R - 3 * K) * FMath::Cos(An)), In(-FMath::Sin(An), FMath::Cos(An)), Per(In.Y, -In.X);
		P.Line({ Tip, Tip + In * 11 * K + Per * 6 * K, Tip + In * 11 * K - Per * 6 * K, Tip }, White, 1.6 * K);
	}
	if (Agl < 30.0 && S.bFlying)
	{
		// Alçakta sürüklenme oku: yer hızının aracın burnuna göre yönü.
		const FVector2D Drift(FVector::DotProduct(S.V, Side), -FVector::DotProduct(S.V, Ahead));
		if (Drift.Size() > 0.15) { const FVector2D E = FVector2D(X0, Y0) + Drift.GetSafeNormal() * FMath::Min(90.0, 20.0 + Drift.Size() * 14.0) * K; Line(X0, Y0, E.X, E.Y, Drift.Size() > 0.8 && Agl < 3.0 ? Red : Green, 2.0); }
	}

	// ---- hedefler
	const double HalfW = W * 0.5;
	for (int32 k = 0; k < D->Goals().Num(); ++k)
	{
		FVector2D At;
		const AA9DroneFlight::FGoal& Aim = D->Goals()[k];
		const bool bIn = D->Project(D->ToCm(Aim.At), At);
		double X = X0 + At.X * HalfW, Yk = Y0 + At.Y * HalfW;
		const FLinearColor C = D->Seen(k) ? Green : Amber;
		if (bIn && X > 60 * K && X < W - 60 * K && Yk > 60 * K && Yk < H - 60 * K)
		{
			Corner(X, Yk, 17 * K, 7 * K, C);
			const FString Name = FString::Printf(TEXT("%s   %.0f m"), *T(Aim.Name), FVector::Dist(S.P, Aim.At));
			const FVector2D Sz = P.Size(Name, Small);
			P.Box(X + 24 * K, Yk - 12 * K, Sz.X + 12 * K, 22 * K, Plate);
			P.Text(Name, Small, X + 30 * K, Yk - 10 * K, C);
		}
		else if (!D->Seen(k))
		{
			// Ekranın dışında: kenarda yön ucu. Arkadaysa sağa ya da sola.
			const double Turn = FRotator::NormalizeAxis((Aim.At - S.P).Rotation().Yaw - S.Yaw), Ex = Turn > 0.0 ? W - 60 * K : 60 * K, Sx = Turn > 0.0 ? 1.0 : -1.0, Ey = H * 0.70 + k * 30 * K;
			P.Line({ FVector2D(Ex - Sx * 8 * K, Ey - 7 * K), FVector2D(Ex, Ey), FVector2D(Ex - Sx * 8 * K, Ey + 7 * K) }, C, 1.8 * K);
			P.Text(FString::Printf(TEXT("%s  %.0f m"), *T(Aim.Name), FVector::Dist(S.P, Aim.At)), Small, Ex - Sx * 18 * K, Ey - 10 * K, C, Turn > 0.0 ? 1.0 : 0.0);
		}
	}
	for (int32 k = 0; k < S.Route.Num(); ++k)
	{
		FVector2D At;
		if (!D->Project(D->ToCm(S.Route[k]), At)) { continue; }
		const double X = X0 + At.X * HalfW, Yk = Y0 + At.Y * HalfW;
		P.Line({ FVector2D(X, Yk - 9 * K), FVector2D(X + 8 * K, Yk), FVector2D(X, Yk + 9 * K), FVector2D(X - 8 * K, Yk), FVector2D(X, Yk - 9 * K) }, S.Auto == A9Drone::EAuto::Route && S.Next == k ? Amber : White, 1.5 * K);
		P.Text(FString::FromInt(k + 1), Small, X, Yk - 30 * K, White, 0.5);
	}

	// ---- alt: kamera ve uzaklık
	const double By = H - 104.0 * K;
	P.Text(FString::Printf(TEXT("%.1fx"), D->Zoom()), Big, R0, By - 8 * K, White, 1.0);
	P.Text(FString::Printf(TEXT("%s %.1f\u00B0   %s %.0f\u00B0"), *T(TEXT("VIEW")), D->Fov(), *T(TEXT("CAMERA")), D->Gimbal()), Small, R0, By + 24 * K, Faint, 1.0);
	P.Text(FString::Printf(TEXT("%s %.0f m"), *T(TEXT("FROM THE LANDING POINT")), FVector::Dist2D(S.P, S.Home)), Mid, L0, By, White);
	P.Text(FString::Printf(TEXT("%s %+.0f\u00B0   %s %+.0f\u00B0"), *T(TEXT("PITCH")), Nose, *T(TEXT("ROLL")), Roll), Small, L0, By + 24 * K, Faint);
	if (D->Range() > 0.0)
	{
		FString R = FString::Printf(TEXT("%.0f m"), D->Range());
		if (D->Cam() == A9Drone::ECam::Thermal) { R += FString::Printf(TEXT("   ~%.0f \u00B0C"), D->Skin()); }
		P.Text(R, Mid, X0, Y0 + 60 * K, White, 0.5);
	}
	if (D->Cam() == A9Drone::ECam::Minerals)
	{
		// Renk anahtarı: M_DR_Kamera ile aynı dört renk.
		const TPair<const TCHAR*, FLinearColor> Keys[] = { { TEXT("Iron dust"), FLinearColor(0.95f, 0.58f, 0.16f) }, { TEXT("Dark basalt"), FLinearColor(0.28f, 0.40f, 0.72f) }, { TEXT("Pale layered rock"), FLinearColor(0.20f, 0.85f, 0.86f) } };
		double X = X0 - 250 * K;
		for (const auto& Q : Keys) { P.Box(X, H - 62 * K, 14 * K, 14 * K, Q.Value); X += 22 * K; X += P.Text(T(Q.Key), Small, X, H - 66 * K, White) + 26 * K; }
	}
	if (D->Cam() == A9Drone::ECam::Thermal)
	{
		for (int32 q = 0; q < 40; ++q) { const float X = q / 39.f; const FLinearColor C = X < 0.33f ? FMath::Lerp(FLinearColor(0.02f, 0.01f, 0.10f), FLinearColor(0.42f, 0.05f, 0.52f), X / 0.33f) : X < 0.66f ? FMath::Lerp(FLinearColor(0.42f, 0.05f, 0.52f), FLinearColor(0.96f, 0.45f, 0.10f), (X - 0.33f) / 0.33f) : FMath::Lerp(FLinearColor(0.96f, 0.45f, 0.10f), FLinearColor(1.f, 0.97f, 0.72f), (X - 0.66f) / 0.34f); P.Box(X0 - 160 * K + q * 8 * K, H - 60 * K, 8.5 * K, 10 * K, C); }
		P.Text(A.bMars ? TEXT("-108 \u00B0C") : TEXT("-163 \u00B0C"), Small, X0 - 170 * K, H - 66 * K, White, 1.0);
		P.Text(A.bMars ? TEXT("27 \u00B0C") : TEXT("122 \u00B0C"), Small, X0 + 170 * K, H - 66 * K, White);
	}

	// ---- uyarı ve kısa söz
	const TCHAR* Warn = S.bBroken ? TEXT("DRONE LOST") : S.Signal < 0.06 ? TEXT("NO SIGNAL") : S.bReserve ? TEXT("RETURN NOW") : (S.bFlying && S.V.Z < -2.0 && Agl < 12.0) ? TEXT("DESCENDING TOO FAST") : nullptr;
	if (Warn)
	{
		const FString V = T(Warn);
		const FVector2D Sz = P.Size(V, Big);
		P.Box(X0 - Sz.X * 0.5 - 18 * K, H * 0.245, Sz.X + 36 * K, Sz.Y + 8 * K, Plate);
		P.Line({ FVector2D(X0 - Sz.X * 0.5 - 18 * K, H * 0.245), FVector2D(X0 - Sz.X * 0.5 - 18 * K, H * 0.245 + Sz.Y + 8 * K) }, S.bBroken || S.Signal < 0.06 ? Red : Amber, 4.0 * K);
		P.Text(V, Big, X0, H * 0.245 + 4 * K, S.bBroken || S.Signal < 0.06 ? Red : Amber, 0.5);
	}
	if (!Key.IsEmpty()) { P.Prompt(Key, X0, H * 0.80, 16.0, FA9Pen::Ivory, FA9Pen::Amber); }
	if (D->Flash() > 0.f) { P.Box(0, 0, W, H, FLinearColor(0.f, 0.f, 0.f, D->Flash() > 0.27f ? 0.85f : 0.f)); }
	return Layer + 4;
}
