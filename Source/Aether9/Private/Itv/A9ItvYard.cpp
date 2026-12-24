// A9ItvYard.cpp

#include "Itv/A9ItvYard.h"

#include "Research/A9Tech.h"
#include "Horizon/A9HorizonSim.h"
#include "Itv/A9ItvFlight.h"
#include "Living/A9LunarMemory.h"
#include "Moonbase/A9BaseSim.h"

namespace
{
	constexpr float MetalMost = 600.f, MetalSaves = 0.15f;     // kg, M/kg
	constexpr float LoxSaves = 0.010f;                         // M/kg
	void Tell(FA9BaseRecord& B, TArray<FString>& News, const FString& T)
	{
		News.Add(T);
		B.Log.Add(FString::Printf(TEXT("Day %d: %s"), 1 + FMath::FloorToInt32(B.Hours / 24.0), *T));
	}
	A9Yard::EStep StepOf(const FA9BaseRecord& B) { return static_cast<A9Yard::EStep>(B.Itv.Step); }
	void Go(FA9BaseRecord& B, A9Yard::EStep S) { B.Itv.Step = static_cast<uint8>(S); B.Itv.Hours = 0.f; }
}

const A9Yard::FPiece* A9Yard::Piece()
{
	static const FPiece P[Pieces] = {
		{ TEXT("Command module"), TEXT("Three docking ports, the flight deck and the radio room."), 14.f, 190.f, 0.0, -13.0 },
		{ TEXT("Habitat"), TEXT("Cabins, galley and exercise room. The storm shelter is in the middle, inside the water tanks."), 26.f, 260.f, -13.0, -28.95 },
		{ TEXT("Laboratory"), TEXT("Science and medical module, with the telescope outside."), 13.f, 170.f, -28.95, -36.9 },
		{ TEXT("Airlock and robot arm"), TEXT("The way outside, stores and the long arm."), 9.f, 150.f, -36.9, -42.8 },
		{ TEXT("Methane stage"), TEXT("Two engines for the large burns. The tanks arrive empty."), 24.f, 240.f, -42.8, -56.8 },
		{ TEXT("Truss"), TEXT("55 metres that keep the crew away from the reactor. It carries the xenon tanks and twenty electric thrusters. Metal made on the Moon goes into it."), 34.f, 280.f, -56.8, -112.0 },
		{ TEXT("Generators and radiators"), TEXT("Four turbines and 1,600 square metres of radiator panel, folded for the trip."), 40.f, 300.f, -112.0, -121.7 },
		{ TEXT("Reactor"), TEXT("The reactor and its shield. It stays cold until departure."), 15.f, 340.f, -121.7, -128.0 } };
	return P;
}

const A9Yard::FLoad* A9Yard::Load()
{
	static const FLoad L[LoadCount] = {
		{ TEXT("Xenon"), TEXT("124 tonnes for the electric thrusters. All of it comes from Earth."), 124.f, 320.f },
		{ TEXT("Methane"), TEXT("35 tonnes of fuel for the two engines, from Earth."), 35.f, 130.f },
		{ TEXT("Oxygen"), TEXT("125 tonnes. Every kilogram stored at the base is one that Earth does not have to launch."), 125.f, 210.f } };
	return L;
}

const A9Yard::FTest* A9Yard::Test()
{
	static const FTest T[TestCount] = {
		{ TEXT("Leak test"), TEXT("Every room is filled with air and watched for a day."), 24.f },
		{ TEXT("Radio with delay"), TEXT("Messages are held back for 20 minutes, as they will be at Mars."), 6.f },
		{ TEXT("Open the radiators"), TEXT("Sixty-four panels unfold along the truss."), 12.f },
		{ TEXT("Emergency power"), TEXT("The ship runs without the reactor."), 24.f },
		{ TEXT("Shelter drill"), TEXT("The crew moves into the storm shelter and stays there."), 8.f },
		{ TEXT("Electric thrusters"), TEXT("All twenty run at low power. Needs xenon."), 48.f } };
	return T;
}

FString A9Yard::Closed(const FA9BaseRecord& B)
{
	if (B.Itv.Joined > 0 || B.Itv.Step) { return FString(); }
	if (!A9Tech::Has(B, A9Tech::IonDrive)) { return A9Tech::Lock(B, A9Tech::IonDrive); }
	if (!A9Base::Running(B, EA9Building::Comms)) { return TEXT("Needs COMMS-06"); }
	if (!A9Base::Running(B, EA9Building::Landing)) { return TEXT("Needs LANDING-10"); }
	if (B.LoxKg < A9Horizon::LoxGoalKg) { return FString::Printf(TEXT("Needs %.0f kg of oxygen for engines"), A9Horizon::LoxGoalKg); }
	return FString();
}

FString A9Yard::NextName(const FA9BaseRecord& B)
{
	const FA9ItvRecord& R = B.Itv;
	return R.Joined < Pieces ? FString(Piece()[R.Joined].Name) : (R.Loads < LoadCount ? FString(Load()[R.Loads].Name) : FString());
}

float A9Yard::NextCost(const FA9BaseRecord& B)
{
	const FA9ItvRecord& R = B.Itv;
	if (R.Joined < Pieces) { return Piece()[R.Joined].Cost - (R.Joined == 5 ? FMath::Min(MetalMost, B.Industry.Works.Iron + B.Industry.Works.Alloy) * MetalSaves : 0.f); }
	return R.Loads < LoadCount ? Load()[R.Loads].Cost - (R.Loads == 2 ? B.LoxKg * LoxSaves : 0.f) : 0.f;
}

FString A9Yard::CanOrder(const FA9BaseRecord& B)
{
	if (const FString T = Closed(B); !T.IsEmpty()) { return T; }
	if (B.Itv.Step) { return TEXT("The last delivery is not finished"); }
	if (B.Itv.Joined >= Pieces && B.Itv.Loads >= LoadCount) { return TEXT("Nothing left to order"); }
	const float Short = NextCost(B) - B.Budget;
	return Short > 0.f ? FString::Printf(TEXT("%.0f M over budget"), Short) : FString();
}

bool A9Yard::Order(FA9BaseRecord& B)
{
	if (!CanOrder(B).IsEmpty()) { return false; }
	B.Budget -= NextCost(B);
	if (B.Itv.Joined == 5)
	{
		float Left = FMath::Min(MetalMost, B.Industry.Works.Iron + B.Industry.Works.Alloy);
		B.Itv.MoonMetalKg = Left;
		for (float* V : { &B.Industry.Works.Iron, &B.Industry.Works.Alloy }) { const float Take = FMath::Min(*V, Left); *V -= Take; Left -= Take; B.Industry.Works.Used += Take; }
	}
	else if (B.Itv.Joined >= Pieces && B.Itv.Loads == 2) { B.Itv.MoonLoxKg = B.LoxKg; B.LoxKg = 0.f; }
	Go(B, EStep::Flying);
	B.Log.Add(FString::Printf(TEXT("Day %d: ITV-01, %s ordered"), 1 + FMath::FloorToInt32(B.Hours / 24.0), *NextName(B)));
	return true;
}

FString A9Yard::CanTest(const FA9BaseRecord& B, int32 T)
{
	const FA9ItvRecord& R = B.Itv;
	if (T < 0 || T >= TestCount) { return TEXT("Unknown test"); }
	if (R.Tests & (1 << T)) { return TEXT("Passed"); }
	if (R.Joined < Pieces) { return TEXT("After the last piece"); }
	if (R.Test >= 0) { return R.Test == T ? TEXT("Running") : TEXT("Another test is running"); }
	if (T == 5 && R.Loads < 1) { return TEXT("Needs xenon"); }
	return FString();
}

bool A9Yard::StartTest(FA9BaseRecord& B, int32 T)
{
	if (!CanTest(B, T).IsEmpty()) { return false; }
	B.Itv.Test = T;
	B.Itv.TestHours = 0.f;
	return true;
}

void A9Yard::Join(FA9BaseRecord& B, float ContactMs, TArray<FString>& News)
{
	FA9ItvRecord& R = B.Itv;
	if (R.Joined >= Pieces || (StepOf(B) != EStep::Waiting && StepOf(B) != EStep::Arm)) { return; }
	if (ContactMs > 0.f) { ++R.ByHand; R.BestMs = R.BestMs > 0.f ? FMath::Min(R.BestMs, ContactMs) : ContactMs; }
	const TCHAR* N = Piece()[R.Joined].Name;
	++R.Joined;
	Go(B, EStep::Idle);
	Tell(B, News, FString::Printf(TEXT("ITV-01: %s joined, %d of %d"), N, R.Joined, Pieces));
}

void A9Yard::Tick(FA9BaseRecord& B, float H, TArray<FString>& News)
{
	FA9ItvRecord& R = B.Itv;
	if (R.Step) { R.Hours += H; }
	switch (StepOf(B))
	{
	case EStep::Flying:
		if (R.Hours >= FlightHours)
		{
			const FString N = NextName(B);
			const bool bLoad = R.Joined >= Pieces;
			Go(B, bLoad ? EStep::Arm : EStep::Waiting);
			Tell(B, News, bLoad ? FString::Printf(TEXT("ITV-01: the %s tanker is at the ship"), *N.ToLower()) : FString::Printf(TEXT("ITV-01: %s is in lunar orbit and waits for you"), *N));
		}
		break;
	case EStep::Arm:
		if (R.Joined < Pieces) { if (R.Hours >= ArmHours) { Join(B, 0.f, News); } }
		else if (R.Hours >= TankHours)
		{
			const FString N = NextName(B);
			++R.Loads;
			Go(B, EStep::Idle);
			Tell(B, News, FString::Printf(TEXT("ITV-01: %s on board"), *N));
		}
		break;
	default: break;
	}
	if (R.Test >= 0)
	{
		R.TestHours += H;
		if (R.TestHours >= Test()[R.Test].Hours)
		{
			R.Tests |= 1 << R.Test;
			Tell(B, News, FString::Printf(TEXT("ITV-01: %s passed"), *FString(Test()[R.Test].Name).ToLower()));
			B.Budget += 40.f;
			R.Test = -1;
			if (Ready(B)) { Tell(B, News, TEXT("ITV-01 is ready")); }
		}
	}
}

bool A9Yard::Ready(const FA9BaseRecord& B) { return B.Itv.Joined >= Pieces && B.Itv.Loads >= LoadCount && B.Itv.Tests == (1 << TestCount) - 1; }

float A9Yard::Tonnes(const FA9BaseRecord& B)
{
	float T = 0.f;
	for (int32 i = 0; i < FMath::Min(B.Itv.Joined, Pieces); ++i) { T += Piece()[i].Tonnes; }
	for (int32 i = 0; i < FMath::Min(B.Itv.Loads, LoadCount); ++i) { T += Load()[i].Tonnes; }
	return T;
}

FString A9Yard::StateText(const FA9BaseRecord& B)
{
	const FA9ItvRecord& R = B.Itv;
	if (const FString T = Closed(B); !T.IsEmpty()) { return T; }
	if (Ready(B)) { return TEXT("Ready"); }
	switch (StepOf(B))
	{
	case EStep::Flying: return FString::Printf(TEXT("%s: %.0f h away"), *NextName(B), FMath::Max(0.f, FlightHours - R.Hours));
	case EStep::Waiting: return FString::Printf(TEXT("%s waits to be joined"), *NextName(B));
	case EStep::Arm: return FString::Printf(TEXT("%s: %.0f h left"), *NextName(B), FMath::Max(0.f, (R.Joined < Pieces ? ArmHours : TankHours) - R.Hours));
	default: break;
	}
	return R.Joined < Pieces ? FString::Printf(TEXT("%d of %d pieces"), R.Joined, Pieces) : (R.Loads < LoadCount ? FString::Printf(TEXT("%d of %d propellant loads"), R.Loads, LoadCount) : FString(TEXT("Tests remain")));
}

A9Yard::EContact A9Yard::Fly(FJoin& J, const FVector& Wish, float Dt)
{
	const FVector Before = J.V;
	J.V.X = FMath::Clamp(J.V.X + FMath::Clamp(Wish.X, -1.0, 1.0) * Push * Dt, -1.2, 1.2);
	for (int32 a = 1; a < 3; ++a)
	{
		if (FMath::Abs(Wish[a]) > 0.02) { J.V[a] = FMath::Clamp(J.V[a] + FMath::Clamp(Wish[a], -1.0, 1.0) * Push * Dt, -0.6, 0.6); }
		else { J.V[a] = FMath::Abs(J.V[a]) <= Push * Dt ? 0.0 : J.V[a] - FMath::Sign(J.V[a]) * Push * Dt; }
	}
	J.Gas += static_cast<float>((J.V - Before).Size());
	J.P += J.V * Dt;
	if (J.P.X < -60.0) { J.P.X = -60.0; J.V.X = FMath::Max(0.0, J.V.X); }
	for (int32 a = 1; a < 3; ++a) { if (FMath::Abs(J.P[a]) > 14.0) { J.P[a] = FMath::Sign(J.P[a]) * 14.0; J.V[a] = 0.0; } }
	if (J.P.X < 0.0) { return EContact::None; }
	const bool bFast = J.V.X > MaxClose, bOff = FVector2D(J.P.Y, J.P.Z).Size() > MaxSide || FVector2D(J.V.Y, J.V.Z).Size() > MaxSlide;
	if (!bFast && !bOff) { return EContact::Joined; }
	// Halkalar tutmadı: yaylar parçayı yavaşça geri iter.
	J.P.X = -0.01;
	J.V.X = -FMath::Clamp(J.V.X * 0.5, 0.06, 0.25);
	return bFast ? EContact::TooFast : EContact::OffCentre;
}

bool A9Yard::SelfTest(FString& Out)
{
	FA9LunarMemoryRecord M;
	A9Horizon::FillForTest(M);
	FA9BaseRecord& B = M.Base;
	B.LoxKg = 0.f; B.Budget = 100.f;
	const bool bShut = !CanOrder(B).IsEmpty() && !Order(B);
	B.LoxKg = 2000.f; B.Industry.Works.Iron = 500.f; B.Industry.Works.Alloy = 300.f;
	const bool bPoor = !Order(B) && B.Budget == 100.f;
	B.Budget = 5000.f;
	float Spent = 0.f;
	TArray<FString> News;
	bool bOk = bShut && bPoor && !StartTest(B, 0);
	for (int32 i = 0; i < Pieces + LoadCount; ++i)
	{
		const float Cost = NextCost(B);
		bOk &= Order(B) && !Order(B);
		Spent += Cost;
		for (int32 h = 0; h < 14; ++h) { Tick(B, 10.f, News); }
		if (i < Pieces) { bOk &= StepOf(B) == EStep::Waiting && B.Itv.Joined == i; Join(B, i % 2 ? 0.08f : 0.f, News); }
		else { for (int32 h = 0; h < 3; ++h) { Tick(B, 10.f, News); } }
	}
	bOk &= B.Itv.Joined == Pieces && B.Itv.Loads == LoadCount && FMath::IsNearlyEqual(5000.f - B.Budget, Spent, 0.1f) && B.LoxKg == 0.f && FMath::IsNearlyEqual(B.Itv.MoonMetalKg, 600.f, 0.1f) && !Ready(B);
	const float Mass = Tonnes(B);
	bOk &= FMath::IsNearlyEqual(Mass, static_cast<float>((A9Itv::DryAll + A9Itv::XenonMax + A9Itv::ChemMax) / 1000.0), 0.6f);
	for (int32 t = 0; t < TestCount; ++t) { bOk &= StartTest(B, t) && !StartTest(B, t); for (int32 h = 0; h < 6; ++h) { Tick(B, 10.f, News); } }
	bOk &= Ready(B);
	// Elle birleştirme: basit bir pilot hem ulaşmalı hem yumuşak değmeli; gözü kapalı ileri itiş tutmamalı.
	FJoin J;
	EContact C = EContact::None;
	float T = 0.f;
	for (; T < 900.f && C == EContact::None; T += 0.02f)
	{
		const double Want = FMath::Clamp(-J.P.X * 0.05, 0.08, 0.6);
		C = Fly(J, FVector((Want - J.V.X) * 8.0, FMath::Abs(J.P.Y) > 0.03 ? (-J.P.Y * 0.12 - J.V.Y) * 20.0 : 0.0, FMath::Abs(J.P.Z) > 0.03 ? (-J.P.Z * 0.12 - J.V.Z) * 20.0 : 0.0), 0.02f);
	}
	FJoin Blind;
	EContact D = EContact::None;
	for (int32 i = 0; i < 40000 && D == EContact::None; ++i) { D = Fly(Blind, FVector(1, 0, 0), 0.02f); }
	bOk &= C == EContact::Joined && D == EContact::TooFast && Blind.V.X < 0.0;
	Out = FString::Printf(TEXT("%d parça, %d yük, %.0f M, %.0f t, elle birleştirme %.0f sn, gaz %.2f m/s, kör pilot reddedildi %d"), B.Itv.Joined, B.Itv.Loads, Spent, Mass, T, J.Gas, D == EContact::TooFast);
	return bOk;
}
