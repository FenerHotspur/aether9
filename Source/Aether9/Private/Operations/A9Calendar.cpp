// A9Calendar.cpp

#include "Operations/A9Calendar.h"

#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Operations.h"

const TCHAR* A9Calendar::KindName(EKind K)
{
	static const TCHAR* const N[] = { TEXT("CARGO"), TEXT("BUILDING"), TEXT("TEST"), TEXT("SUNLIGHT"), TEXT("RADIO"), TEXT("LAUNCH WINDOW"), TEXT("MARS SEASON") };
	return N[FMath::Min<int32>(static_cast<int32>(K), 6)];
}

FString A9Calendar::Clock(double H)
{
	const int32 M = FMath::FloorToInt32(FMath::Fmod(H + 24.0, 24.0) * 60.0 + 1.0e-6);
	return FString::Printf(TEXT("%02d:%02d"), M / 60, M % 60);
}

FString A9Calendar::Stamp(double Days)
{
	const double Mid = Days + 0.5;   // J2000 öğlendir; takvim günü gece yarısı başlar
	return FString::Printf(TEXT("%s %s"), *A9Ops::DateText(Days), *Clock((Mid - FMath::FloorToDouble(Mid)) * 24.0));
}

FString A9Calendar::Until(double Days)
{
	if (Days <= 0.0) { return TEXT("NOW"); }
	if (Days >= 100.0) { return FString::Printf(TEXT("IN %.0f D"), Days); }
	const int32 H = FMath::FloorToInt32(Days * 24.0);
	return H >= 24 ? FString::Printf(TEXT("IN %d D %02d H"), H / 24, H % 24) : FString::Printf(TEXT("IN %d H"), H);
}

TArray<A9Orbit::FMarsTrip> A9Calendar::Windows(double From, int32 Count)
{
	TArray<A9Orbit::FMarsTrip> L;
	double At = From;
	for (int32 i = 0; i < Count; ++i)
	{
		const A9Orbit::FMarsTrip T = A9Orbit::BestMars(At, At + 790.0, true);
		if (!T.bOk) { break; }
		L.Add(T);
		At = T.Depart + 400.0;   // sonraki kavuşum yaklaşık 780 gün sonra
	}
	return L;
}

TArray<A9Calendar::FEvent> A9Calendar::Collect(const FA9BaseRecord& B, bool bSky)
{
	TArray<FEvent> L;
	const double Now = A9Ops::Today(B);
	auto Add = [&L](EKind K, double Day, const FString& T, double Length = 0.0) { FEvent E; E.Kind = K; E.Day = Day; E.Text = T; E.Length = Length; L.Add(E); };

	// ---- üs: kalan iş ve hızdan
	const EA9CargoState F = static_cast<EA9CargoState>(B.Flight.State);
	if (F >= EA9CargoState::Loading && F <= EA9CargoState::Orbit) { Add(EKind::Cargo, Now + A9Base::HoursToLanding(B) / 24.0, FString::Printf(TEXT("%s LANDS"), *FString(A9Base::Vehicles()[B.Flight.Vehicle].Name).ToUpper())); }
	for (int32 i = 0; i < B.Buildings.Num() && i < A9Base::N; ++i)
	{
		const FA9BaseBuilding& X = B.Buildings[i];
		const TCHAR* Code = A9Base::Buildings()[i].Code;
		if (X.State == static_cast<uint8>(EA9BuildState::Printing)) { Add(EKind::Build, Now + (1.0 - X.Printed) * A9Base::ShellTonnes(i) / (A9Base::PrintTph * 0.6) / 24.0, FString::Printf(TEXT("%s WALLS PRINTED, %.0f%% NOW"), Code, X.Printed * 100.f)); }
		if (X.State == static_cast<uint8>(EA9BuildState::Unpacking)) { Add(EKind::Build, Now + (1.0 - X.Unpacked) * A9Base::UnpackHours / 24.0, FString::Printf(TEXT("%s EQUIPMENT IN PLACE"), Code)); }
	}

	// ---- gün ışığı
	for (int32 k = 0; k < 2; ++k)
	{
		const double T = A9Time::NextMoonSun(Now, BaseLon, BaseLat, k == 0);
		if (T > 0.0) { Add(EKind::Sun, T, k == 0 ? TEXT("SUNRISE AT THE BASE") : TEXT("SUNSET AT THE BASE. 14.8 DAYS OF NIGHT")); }
	}
	if (bSky)
	{
		// Güneş kavuşumu: Mars'a komut gitmez.
		bool bWas = A9Time::EarthMars(Now).bBlocked;
		double Began = Now;
		for (double D = 0.5; D < 850.0; D += 0.5)
		{
			const bool b = A9Time::EarthMars(Now + D).bBlocked;
			if (b && !bWas) { Began = Now + D; }
			if (!b && bWas) { Add(EKind::Radio, Began, TEXT("SUN IN FRONT OF MARS. NO COMMANDS"), Now + D - Began); break; }
			bWas = b;
		}
		for (const A9Orbit::FMarsTrip& T : Windows(Now, 2)) { Add(EKind::Window, T.Depart, FString::Printf(TEXT("BEST DAY TO LEAVE FOR MARS. %.0f DAYS"), T.Days), 0.0); }
		double Ls = A9Time::Mars(Now, 0, 0).Ls;
		int32 Found = 0;
		for (double D = 1.0; D < 690.0 && Found < 2; D += 1.0)
		{
			const double Q = A9Time::Mars(Now + D, 0, 0).Ls;
			if (FMath::FloorToInt32(Q / 90.0) != FMath::FloorToInt32(Ls / 90.0)) { Add(EKind::Season, Now + D, A9Time::MarsSeason(Q)); ++Found; }
			Ls = Q;
		}
	}
	L.Sort([](const FEvent& A, const FEvent& C) { return A.Day < C.Day; });
	return L;
}
