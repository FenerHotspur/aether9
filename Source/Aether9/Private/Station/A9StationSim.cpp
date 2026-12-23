// A9StationSim.cpp

#include "Station/A9StationSim.h"

#include "Expedition/A9TrajectorySimulation.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Station, Log, All);

void A9Station::Note(FA9StationRecord& S, const FString& T)
{
	S.Log.Add(FString::Printf(TEXT("VISIT %d  %s"), S.Visits, *T));
	while (S.Log.Num() > 16) { S.Log.RemoveAt(0); }
	UE_LOG(LogA9Station, Display, TEXT("[A9] ISTASYON: %s"), *T);
}

void A9Station::Init(FA9StationRecord& S)
{
	if (S.Rack.Num() == Slots) { return; }
	// İlk hâl: rafların üçte biri dolu, ikisi Ay üssünün siparişi.
	static const uint8 First[Slots] = { 1, 0, 3, 0, 4, 2, 0, 1, 0, 0, 3, 0, 5, 0, 1, 0, 2, 0, 0, 3, 0, 4, 0, 0, 1, 0, 0, 5, 0, 0 };
	S.Rack.Reset();
	for (int32 i = 0; i < Slots; ++i) { S.Rack.Add(First[i]); }
}

float A9Station::TankMax(const FA9StationRecord& S) { return S.Level >= 2 ? 54000.f : 36000.f; }
float A9Station::PumpRate(const FA9StationRecord& S) { return S.Level >= 1 ? 90.f : 55.f; }

float A9Station::Pump(FA9StationRecord& S, float& ShipKg, float ShipMax, float GoalKg, float Dt)
{
	const float Kg = FMath::Max(0.f, FMath::Min3(PumpRate(S) * Dt, S.TankKg, FMath::Min(ShipMax, GoalKg) - ShipKg));
	S.TankKg -= Kg;
	ShipKg += Kg;
	S.PumpedKg += Kg;
	return Kg;
}

double A9Station::TransferDv(double A, double B)
{
	const double Mu = FA9TrajectorySimulation::EarthMu, R1 = FA9TrajectorySimulation::EarthR + A, R2 = FA9TrajectorySimulation::EarthR + B;
	const double V1 = FMath::Sqrt(Mu / R1), V2 = FMath::Sqrt(Mu / R2);
	return FMath::Abs(V1 * (FMath::Sqrt(2.0 * R2 / (R1 + R2)) - 1.0)) + FMath::Abs(V2 * (1.0 - FMath::Sqrt(2.0 * R1 / (R1 + R2))));
}

double A9Station::BurnKg(double M, double Dv, double Isp) { return M * (1.0 - FMath::Exp(-Dv / (Isp * FA9TrajectorySimulation::G0))); }

const TCHAR* A9Station::CrateName(uint8 K)
{
	static const TCHAR* N[] = { TEXT("Empty"), TEXT("Air filters"), TEXT("Spare pumps"), TEXT("Food, 30 days"), TEXT("Moon base: parts"), TEXT("Moon base: drill parts") };
	return N[FMath::Min<int32>(K, static_cast<int32>(EA9Crate::Count) - 1)];
}

bool A9Station::IsMoonCrate(uint8 K) { return K == static_cast<uint8>(EA9Crate::MoonBase) || K == static_cast<uint8>(EA9Crate::Drill); }

int32 A9Station::Count(const FA9StationRecord& S, bool bMoon)
{
	int32 C = 0;
	for (uint8 K : S.Rack) { C += K && IsMoonCrate(K) == bMoon ? 1 : 0; }
	return C;
}

int32 A9Station::FreeSlot(const FA9StationRecord& S)
{
	for (int32 i = 0; i < S.Rack.Num(); ++i) { if (!S.Rack[i]) { return i; } }
	return -1;
}

void A9Station::Arrive(FA9StationRecord& S)
{
	Init(S);
	++S.Visits;
	if (S.Visits > 1) { S.TankKg = FMath::Min(TankMax(S), S.TankKg + 12000.f); }
	// Raf dolmasın: iki uğrama arasında mürettebat ikmal kasalarını kullanır, üsse iki yeni kasa hazırlanır.
	if (S.Visits > 1)
	{
		int32 Used = 0, New = 0;
		for (uint8& K : S.Rack) { if (K && !IsMoonCrate(K) && Used < 3) { K = 0; ++Used; } }
		for (uint8& K : S.Rack) { if (!K && New < 2 && Count(S, true) < 8) { K = static_cast<uint8>(New ? EA9Crate::Drill : EA9Crate::MoonBase); ++New; } }
	}
	S.Arrived.Reset();
	S.Arrived.Add(static_cast<uint8>(EA9Crate::Filters));
	S.Arrived.Add(static_cast<uint8>(EA9Crate::Pumps));
	S.Arrived.Add(static_cast<uint8>(EA9Crate::Food));
	S.ShipLoad = 0;
	Note(S, TEXT("Ship docked at port 1 with three supply crates"));
}

bool A9Station::Stow(FA9StationRecord& S, int32 Slot, uint8 Kind)
{
	if (!S.Rack.IsValidIndex(Slot) || S.Rack[Slot] || !Kind) { return false; }
	S.Rack[Slot] = Kind;
	if (IsMoonCrate(Kind)) { return false; }
	if (Kind == static_cast<uint8>(EA9Crate::Pumps)) { S.Parts += 2; }
	for (uint8 K : S.Arrived) { if (K) { return false; } }
	S.Arrived.Reset();
	++S.Deliveries;
	Note(S, FString::Printf(TEXT("Delivery %d stowed: three crates"), S.Deliveries));
	const int32 New = S.Deliveries >= 3 ? 2 : 1;
	if (New <= S.Level) { return false; }
	S.Level = New;
	Note(S, New == 1 ? TEXT("New solar wings are working. The pumps run faster") : TEXT("Two more tanks are in service"));
	return true;
}

uint8 A9Station::Take(FA9StationRecord& S, int32 Slot)
{
	if (!S.Rack.IsValidIndex(Slot)) { return 0; }
	const uint8 K = S.Rack[Slot];
	S.Rack[Slot] = 0;
	return K;
}

FString A9Station::NextStep(const FA9StationRecord& S, float ShipKg, float ShipMax)
{
	int32 Wait = 0;
	for (uint8 K : S.Arrived) { Wait += K ? 1 : 0; }
	if (ShipKg < ShipMax - 50.f && S.TankKg > 50.f) { return TEXT("Fill the ship's tank in the propellant module"); }
	if (Wait) { return FString::Printf(TEXT("Carry the supply crates to the cargo module: %d left"), Wait); }
	if (S.ShipLoad < ShipRoom && Count(S, true) > 0) { return TEXT("Load an orange crate for the Moon base, or go back to your ship"); }
	return TEXT("Everything is done. Go back to your ship");
}

bool A9Station::SelfTest(FString& Out)
{
	FA9StationRecord S;
	bool bOk = true;
	const double Dv = TransferDv(FA9TrajectorySimulation::ParkingM, OrbitM);
	bOk &= Dv > 115.0 && Dv < 130.0;                 // el hesabı: iki yanma, yaklaşık 61 + 60 m/s
	double Before = 0.0, After = 0.0;
	int32 Filled = 0;
	for (int32 v = 0; v < 4; ++v)
	{
		Arrive(S);
		float Ship = static_cast<float>(FA9TrajectorySimulation::CruisePropKg - BurnKg(134000.0, Dv, FA9TrajectorySimulation::CruiseIsp));
		Before = S.TankKg + Ship;
		for (int32 i = 0; i < 4000 && Pump(S, Ship, static_cast<float>(FA9TrajectorySimulation::CruisePropKg), 1.0e9f, 0.1f) > 0.f; ++i) {}
		After = S.TankKg + Ship;
		bOk &= FMath::Abs(Before - After) < 2.0 && S.TankKg >= 0.f && Ship <= FA9TrajectorySimulation::CruisePropKg + 0.5;
		Filled += Ship > FA9TrajectorySimulation::CruisePropKg - 1.0 ? 1 : 0;
		for (int32 c = 0; c < 3; ++c) { const uint8 K = S.Arrived[c]; S.Arrived[c] = 0; const int32 At = FreeSlot(S); bOk &= At >= 0; Stow(S, At, K); }
	}
	bOk &= S.Deliveries == 4 && S.Level == 2 && Filled == 4 && !Stow(S, -1, 1);
	Out = FString::Printf(TEXT("aktarma %.1f m/s, 4 uğrama, %d dolum, %.0f kg pompalandı, kütle farkı %.2f kg, teslimat %d, düzey %d"), Dv, Filled, S.PumpedKg, FMath::Abs(Before - After), S.Deliveries, S.Level);
	return bOk;
}
