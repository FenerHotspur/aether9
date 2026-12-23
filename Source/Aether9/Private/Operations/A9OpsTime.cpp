// A9OpsTime.cpp
// Seyir bilgisayarının TIME sayfası: saatler, olaylar, Ay günü, Mars yılı, Mars pencereleri.

#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9OpsTerminal.h"
#include "Operations/A9VectorPen.h"

namespace
{
	const FLinearColor TmFull(1.f, 1.f, 1.f, 1.f), TmMid(1.f, 1.f, 1.f, 0.62f), TmLow(1.f, 1.f, 1.f, 0.34f), TmFaint(1.f, 1.f, 1.f, 0.16f);
	const TCHAR* const ViewName[] = { TEXT("CLOCKS"), TEXT("COMING UP"), TEXT("LUNAR DAY"), TEXT("MARS YEAR"), TEXT("MARS FLIGHTS") };
}

bool FA9OpsTerminal::TimeKey(EA9OpsKey K, const FA9BaseRecord& B)
{
	if (K == EA9OpsKey::Left || K == EA9OpsKey::Right) { TimeView = (TimeView + (K == EA9OpsKey::Right ? 1 : 4)) % 5; Row = 0; TimeShift = 0.0; return true; }
	if (K == EA9OpsKey::Up || K == EA9OpsKey::Down)
	{
		const double Sign = K == EA9OpsKey::Down ? 1.0 : -1.0;
		if (TimeView == 1) { Row = FMath::Clamp(Row + static_cast<int32>(Sign), 0, FMath::Max(0, Events.Num() - 1)); }
		else { TimeShift = FMath::Clamp(TimeShift + Sign * (TimeView == 3 ? 10.0 : 1.0), 0.0, 1400.0); }
		return true;
	}
	if (K == EA9OpsKey::Enter) { TimeShift = 0.0; Row = 0; return true; }
	return false;
}

void FA9OpsTerminal::TimeRefresh(const FA9BaseRecord& B)
{
	// Gök olayları yarım günde bir, üs olayları saatte bir yeniden hesaplanır.
	if (Page != EPage::Time) { return; }
	const double Now = A9Ops::Today(B);
	if (EventsAt >= 0.0 && FMath::Abs(Now - EventsAt) < 0.04) { return; }
	if (SkyAt < 0.0 || FMath::Abs(Now - SkyAt) > 0.5) { SkyAt = Now; SkyEvents = A9Calendar::Collect(B, true).FilterByPredicate([](const A9Calendar::FEvent& E) { return E.Kind >= A9Calendar::EKind::Radio; }); Trips = A9Calendar::Windows(Now, 3); }
	EventsAt = Now;
	Events = A9Calendar::Collect(B, false);
	Events.Append(SkyEvents);
	Events.Sort([](const A9Calendar::FEvent& A, const A9Calendar::FEvent& C) { return A.Day < C.Day; });
}

void FA9OpsTerminal::DrawTimePage(FA9VectorPen& P, const FA9BaseRecord& B) const
{
	const double Now = A9Ops::Today(B), T = Now + TimeShift;
	float Tx = 46;
	for (int32 i = 0; i < 5; ++i) { Tx += P.Text(ViewName[i], Tx, 132, 13, i == TimeView ? TmFull : TmLow, 0, i == TimeView ? 1.3f : 1.f) + 34; }
	P.Line(FVector2D(46, 156), FVector2D(978, 156), TmFaint);
	const A9Time::FMoon Mo = A9Time::Moon(T, A9Calendar::BaseLon, A9Calendar::BaseLat);
	const A9Time::FMars Ma = A9Time::Mars(T, A9Calendar::JezeroLon, A9Calendar::JezeroLat);
	const A9Time::FLink Li = A9Time::EarthMars(T);
	auto Dial = [&](double X, double Y, float R, double Hour, const TCHAR* Name, const FString& Big, const FString& Small)
	{
		// 24 saatlik kadran: tek ibre, öğle yukarıda.
		P.Circle(FVector2D(X, Y), R, TmFull, 1.4f);
		for (int32 k = 0; k < 24; ++k) { const double A = k * UE_DOUBLE_TWO_PI / 24.0; const FVector2D D(FMath::Sin(A), FMath::Cos(A)); P.Line(FVector2D(X, Y) + D * (k % 6 ? R - 7 : R - 14), FVector2D(X, Y) + D * R, k % 6 ? TmLow : TmFull); }
		const double A = Hour * UE_DOUBLE_TWO_PI / 24.0;
		P.Line(FVector2D(X, Y), FVector2D(X - FMath::Sin(A) * (R - 20), Y + FMath::Cos(A) * (R - 20)), TmFull, 2.2f);
		P.Circle(FVector2D(X, Y), 4, TmFull);
		P.Text(TEXT("12"), X, Y - R + 18, 11, TmMid, 1); P.Text(TEXT("24"), X, Y + R - 30, 11, TmMid, 1);
		P.Text(Name, X, Y - R - 34, 15, TmMid, 1);
		P.Text(Big, X, Y + R + 18, 24, TmFull, 1, 1.25f);
		P.Text(Small, X, Y + R + 54, 12.5f, TmMid, 1);
	};
	switch (TimeView)
	{
	case 0:
	{
		const double Ut = (T + 0.5 - FMath::FloorToDouble(T + 0.5)) * 24.0;
		Dial(190, 330, 104, Ut, TEXT("EARTH, UTC"), A9Calendar::Clock(Ut), A9Ops::DateText(T));
		Dial(512, 330, 104, Mo.Hour, TEXT("MOON, AT THE BASE"), A9Calendar::Clock(Mo.Hour), Mo.SunUp > -0.27 ? FString::Printf(TEXT("DAY. SUN %.0f DEG HIGH"), Mo.SunUp) : FString(TEXT("NIGHT")));
		Dial(834, 330, 104, Ma.True, TEXT("MARS, JEZERO"), A9Calendar::Clock(Ma.Mean), FString::Printf(TEXT("YEAR %d, SOL %d"), Ma.Year, Ma.SolOfYear + 1));
		P.Text(TEXT("ONE TURN: 24 H 00 M"), 190, 540, 12, TmLow, 1); P.Text(TEXT("ONE TURN: 29.5 EARTH DAYS"), 512, 540, 12, TmLow, 1); P.Text(TEXT("ONE TURN: 24 H 39 M 35 S"), 834, 540, 12, TmLow, 1);
		P.Line(FVector2D(46, 572), FVector2D(978, 572), TmFaint);
		P.Text(FString::Printf(TEXT("BASE ELAPSED TIME   %d D %s"), FMath::FloorToInt32(B.Hours / 24.0), *A9Calendar::Clock(FMath::Fmod(B.Hours, 24.0))), 46, 590, 15, TmFull);
		P.Text(FString::Printf(TEXT("RADIO TO MARS   %.1f MIN ONE WAY, %.1f MIN FOR AN ANSWER%s"), Li.OneWay / 60.0, Li.OneWay / 30.0, Li.bBlocked ? TEXT(".  BLOCKED BY THE SUN") : TEXT("")), 46, 622, 15, TmFull);
		P.Text(TEXT("RADIO TO THE EARTH FROM HERE   1.3 S ONE WAY"), 46, 654, 13, TmMid);
		break;
	}
	case 1:
	{
		if (Events.Num() == 0) { P.Text(TEXT("NOTHING PLANNED"), 46, 200, 16, TmMid); break; }
		const int32 First = FMath::Clamp(Row - 4, 0, FMath::Max(0, Events.Num() - 10));
		for (int32 n = 0; n < 10 && Events.IsValidIndex(First + n); ++n)
		{
			const A9Calendar::FEvent& E = Events[First + n];
			const float Y = 180 + n * 48;
			const bool b = First + n == Row;
			if (b) { P.Box(40, Y - 8, 944, 42, TmMid); }
			P.Text(A9Calendar::Stamp(E.Day), 56, Y, 13, b ? TmFull : TmMid);
			P.Text(E.Text, 292, Y, 14, TmFull);
			P.Text(A9Calendar::KindName(E.Kind), 292, Y + 18, 10, TmLow);
			P.Text(A9Calendar::Until(E.Day - Now), 968, Y, 13, b ? TmFull : TmMid, 2);
			if (E.Length > 0.0) { P.Text(FString::Printf(TEXT("FOR %.0f DAYS"), E.Length), 968, Y + 18, 10, TmLow, 2); }
		}
		break;
	}
	case 2:
	{
		// Güneşin üsteki yüksekliği: önceki 5, sonraki 40 gün.
		const double L = 70, R = 960, Mid = 372, Px = 1.55, From = T - 5.0, Span = 45.0;
		P.Line(FVector2D(L, Mid), FVector2D(R, Mid), TmMid);
		P.Text(TEXT("HORIZON"), L, Mid + 6, 10, TmLow);
		FVector2D Last;
		for (int32 k = 0; k <= 180; ++k)
		{
			const double D = From + Span * k / 180.0, Up = A9Time::Moon(D, A9Calendar::BaseLon, A9Calendar::BaseLat).SunUp;
			const FVector2D At(L + (R - L) * k / 180.0, Mid - Up * Px);
			if (k) { P.Line(Last, At, Up > 0.0 ? TmFull : TmLow, Up > 0.0 ? 1.7f : 1.f); }
			if (Up <= 0.0 && k % 3 == 0) { P.Line(FVector2D(At.X, Mid + 2), FVector2D(At.X, At.Y), TmFaint); }
			Last = At;
		}
		for (int32 k = 0; k <= 9; ++k) { const double D = From + k * 5.0, Bx = L + (R - L) * k / 9.0; P.Line(FVector2D(Bx, 530), FVector2D(Bx, 538), TmMid); P.Text(A9Ops::DateText(D).Left(6), Bx, 544, 11, TmMid, 1); }
		const double Xn = L + (R - L) * 5.0 / Span;
		P.Dash(FVector2D(Xn, 200), FVector2D(Xn, 530), TmFull, 6, 6); P.Text(TimeShift > 0.0 ? TEXT("CHOSEN DAY") : TEXT("TODAY"), Xn, 178, 12, TmFull, 1);
		const double Rise = A9Time::NextMoonSun(T, A9Calendar::BaseLon, A9Calendar::BaseLat, true), Set = A9Time::NextMoonSun(T, A9Calendar::BaseLon, A9Calendar::BaseLat, false);
		P.Text(FString::Printf(TEXT("NEXT SUNRISE   %s"), *A9Calendar::Stamp(Rise)), 70, 580, 15, TmFull); P.Text(FString::Printf(TEXT("NEXT SUNSET   %s"), *A9Calendar::Stamp(Set)), 70, 610, 15, TmFull);
		P.Text(FString::Printf(TEXT("FROM THE EARTH THE MOON IS %.0f%% LIT"), Mo.Lit * 100.0), 560, 580, 14, TmMid);
		P.Text(TEXT("FLAT GROUND AT THE BASE. NEAR THE POLES HILLS DECIDE"), 560, 610, 12, TmLow);
		P.Text(TEXT("THE LIGHT ON THIS PAGE IS CALCULATED. THE VIEW OUTSIDE DOES NOT FOLLOW IT YET"), 70, 660, 12, TmLow);
		break;
	}
	case 3:
	{
		// Yörünge halkası: Ls 0 sağda, ileri saat yönünün tersine; uzaklık gerçek oranlı.
		const FVector2D C(290, 420);
		TArray<FVector2D> Ring;
		for (int32 k = 0; k < 90; ++k) { const double Ls = k * 4.0, Rr = 1.5104 / (1.0 + 0.0934 * FMath::Cos(FMath::DegreesToRadians(Ls - 251.0))), A = FMath::DegreesToRadians(Ls); Ring.Add(C + FVector2D(FMath::Cos(A), -FMath::Sin(A)) * Rr * 126.0); }
		P.Path(Ring, TmMid, 1.3f, true);
		P.Circle(C, 9, TmFull);
		static const TCHAR* const S[] = { TEXT("N. SPRING"), TEXT("N. SUMMER"), TEXT("N. AUTUMN"), TEXT("N. WINTER") };
		for (int32 k = 0; k < 4; ++k) { const double A = k * UE_DOUBLE_HALF_PI, M = A + UE_DOUBLE_PI / 4.0; P.Line(C + FVector2D(FMath::Cos(A), -FMath::Sin(A)) * 30, C + FVector2D(FMath::Cos(A), -FMath::Sin(A)) * 214, TmFaint); P.Text(S[k], C.X + FMath::Cos(M) * 118, C.Y - FMath::Sin(M) * 118 - 7, 12, TmMid, 1); }
		const double Am = FMath::DegreesToRadians(Ma.Ls);
		const FVector2D At = C + FVector2D(FMath::Cos(Am), -FMath::Sin(Am)) * Ma.SunAu * 126.0;
		P.Circle(At, 8, TmFull, 2.f); P.Line(C, At, TmLow);
		float Y = 190;
		auto Row2 = [&](const TCHAR* N, const FString& V) { P.Text(N, 590, Y, 12, TmLow); P.Text(V, 590, Y + 18, 17, TmFull); Y += 54; };
		Row2(TEXT("EARTH DATE"), A9Calendar::Stamp(T));
		Row2(TEXT("MARS YEAR AND SOL"), FString::Printf(TEXT("YEAR %d, SOL %d OF 669"), Ma.Year, Ma.SolOfYear + 1));
		Row2(TEXT("SOLAR LONGITUDE, LS"), FString::Printf(TEXT("%.1f DEG,  %s"), Ma.Ls, A9Time::MarsSeason(Ma.Ls)));
		Row2(TEXT("JEZERO, LOCAL TIME"), FString::Printf(TEXT("%s,  SUN %.0f DEG"), *A9Calendar::Clock(Ma.Mean), Ma.SunUp));
		Row2(TEXT("SUNRISE AND SUNSET, SUN TIME"), FString::Printf(TEXT("%s  AND  %s"), *A9Calendar::Clock(Ma.Rise), *A9Calendar::Clock(Ma.Set)));
		Row2(TEXT("DISTANCE TO THE SUN"), FString::Printf(TEXT("%.3f AU,  SUNLIGHT %.0f W/M2"), Ma.SunAu, 1361.0 / FMath::Square(Ma.SunAu)));
		P.Text(TEXT("SOUTHERN SEASONS ARE THE OPPOSITE. GREAT DUST STORMS COME MOSTLY AFTER LS 180"), 46, 670, 12, TmLow);
		break;
	}
	default:
	{
		P.Text(TEXT("CHEAPEST TRIPS FROM LUNAR ORBIT, WORKED OUT FROM THE REAL PATHS OF BOTH PLANETS"), 46, 178, 13, TmMid);
		for (int32 i = 0; i < Trips.Num(); ++i)
		{
			const A9Orbit::FMarsTrip& Q = Trips[i];
			const float Y = 222 + i * 128;
			const A9Time::FMars Arr = A9Time::Mars(Q.Depart + Q.Days, A9Calendar::JezeroLon, A9Calendar::JezeroLat);
			P.Box(46, Y, 932, 108, i == 0 ? TmFull : TmLow);
			P.Text(FString::Printf(TEXT("LEAVE  %s"), *A9Ops::DateText(Q.Depart)), 66, Y + 16, 17, TmFull); P.Text(A9Calendar::Until(Q.Depart - Now), 958, Y + 18, 14, TmMid, 2);
			P.Text(FString::Printf(TEXT("ARRIVE %s   AFTER %.0f DAYS"), *A9Ops::DateText(Q.Depart + Q.Days), Q.Days), 66, Y + 46, 15, TmMid);
			P.Text(FString::Printf(TEXT("SPEED CHANGE %.2f + %.2f KM/S"), Q.Out, Q.In), 66, Y + 76, 13, TmMid);
			P.Text(FString::Printf(TEXT("AT ARRIVAL: LS %.0f, %s, RADIO %.0f MIN"), Arr.Ls, A9Time::MarsSeason(Arr.Ls), A9Time::EarthMars(Q.Depart + Q.Days).OneWay / 60.0), 958, Y + 76, 13, TmMid, 2);
		}
		P.Text(TEXT("A WINDOW OPENS ABOUT EVERY 780 DAYS, WHEN THE EARTH CATCHES UP WITH MARS"), 46, 640, 13, TmLow);
		break;
	}
	}
}
