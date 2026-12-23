// A9HorizonSim.cpp

#include "Horizon/A9HorizonSim.h"

#include "Living/A9LunarMemory.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

bool A9Horizon::IsPlayable() { return bPlayable || FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit")); }

namespace
{
	const FA9BaseBuilding* Built(const FA9BaseRecord& B, EA9Building I) { return B.Buildings.IsValidIndex(static_cast<int32>(I)) ? &B.Buildings[static_cast<int32>(I)] : nullptr; }
	/** Yapının kuruluşta aldığı yol, 0..1. */
	float BuildProgress(const FA9BaseRecord& B, EA9Building I) { const FA9BaseBuilding* X = Built(B, I); return X ? FMath::Clamp((X->State + (X->State == static_cast<uint8>(EA9BuildState::Printing) ? X->Printed : 0.f)) / static_cast<float>(EA9BuildState::Running), 0.f, 1.f) : 0.f; }
	FString BuildText(const FA9BaseRecord& B, EA9Building I) { const FA9BaseBuilding* X = Built(B, I); return FString::Printf(TEXT("%s: %s"), A9Base::Buildings()[static_cast<int32>(I)].Code, *FString(A9Base::StateText(X ? X->State : 0)).ToLower()); }
	bool Healthy(const FA9BaseRecord& B, EA9Building I) { const FA9BaseBuilding* X = Built(B, I); return A9Base::Running(B, I) && X && X->Fault == 0; }
	/** Teslim edilen donanımın durumu: sipariş edilmedi, geldi, deneniyor, hazır. */
	FString KitText(bool bHere, float Test, float Need, const TCHAR* Order) { return !bHere ? FString(Order) : (Test < 0.f ? FString(TEXT("Delivered. Test it at the base board")) : (Test < Need ? FString::Printf(TEXT("Testing: %.0f of %.0f h"), Test, Need) : FString(TEXT("Tested and ready")))); }
	float KitProgress(bool bHere, float Test, float Need) { return !bHere ? 0.f : 0.4f + 0.6f * FMath::Clamp(Test / Need, 0.f, 1.f); }
}

void A9Horizon::Requirements(const FA9LunarMemoryRecord& M, TArray<FA9Requirement>& Out)
{
	Out.Reset();
	const FA9BaseRecord& B = M.Base;
	const FA9StationRecord& S = M.Station;
	auto Add = [&Out](const TCHAR* Name, const FString& Now, float Progress, bool bMet) { FA9Requirement& R = Out.AddDefaulted_GetRef(); R.Name = Name; R.Now = Now; R.bMet = bMet; R.Progress = bMet ? 1.f : FMath::Clamp(Progress, 0.f, 0.99f); };

	const int32 Working = A9Base::RunningCount(B);
	Add(TEXT("Lunar base"), B.bFounded ? FString::Printf(TEXT("%d of 3 buildings working"), FMath::Min(Working, 3)) : FString(TEXT("Not founded")), Working / 3.f, B.bFounded && Working >= 3);

	const FA9BaseBuilding* H = Built(B, EA9Building::Habitat);
	const bool bHome = A9Base::Running(B, EA9Building::Habitat);
	const bool bAir = bHome && H && H->PressureKpa >= A9Base::WorkKpa * 0.9f, bStores = B.Oxygen >= 20.f && B.Water >= 20.f && A9Base::FoodDays(B) >= 5.f;
	Add(TEXT("Living quarters and air"), !bHome ? BuildText(B, EA9Building::Habitat) : (!bAir ? FString::Printf(TEXT("Air pressure %.0f of %.0f kPa"), H->PressureKpa, A9Base::WorkKpa) : (bStores ? FString(TEXT("Air, water and food for the crew")) : FString::Printf(TEXT("Stores low: oxygen %.0f, water %.0f kg, food %.0f days"), B.Oxygen, B.Water, B.Food))), bHome ? (bAir ? 0.9f : 0.75f) : BuildProgress(B, EA9Building::Habitat) * 0.7f, bAir && bStores);

	const float Made = A9Base::PowerMade(B), Used = A9Base::PowerUsed(B), Max = A9Base::BatteryMax(B);
	const bool bPower = A9Base::Running(B, EA9Building::Power), bGood = bPower && A9Base::PowerDay(B) >= A9Base::PowerWanted(B) && Max > 0.f && (B.bDark || B.BatteryKwh >= Max * 0.4f);
	Add(TEXT("Lunar power"), !bPower ? BuildText(B, EA9Building::Power) : FString::Printf(TEXT("%.0f kW made, %.0f used, battery %.0f%%"), Made, Used, Max > 0.f ? B.BatteryKwh / Max * 100.f : 0.f), bPower ? 0.8f : BuildProgress(B, EA9Building::Power) * 0.7f, bGood);

	Add(TEXT("Orbital station"), S.Visits == 0 ? FString(TEXT("Meridian not visited")) : (S.Level >= 1 ? FString::Printf(TEXT("Meridian extended, %d deliveries"), S.Deliveries) : FString(TEXT("Stow one full delivery at Meridian"))), S.Visits > 0 ? 0.5f : 0.f, S.Visits > 0 && S.Level >= 1);
	Add(TEXT("Refueling in orbit"), FString::Printf(TEXT("%.1f of 5.0 t pumped at Meridian"), FMath::Min(S.PumpedKg, 5000.f) * 0.001f), S.PumpedKg / 5000.f, S.PumpedKg >= 5000.f);
	Add(TEXT("Cargo from Earth to the Moon"), FString::Printf(TEXT("%d of 3 deliveries checked in"), FMath::Min(B.Deliveries, 3)), B.Deliveries / 3.f, B.Deliveries >= 3);
	Add(TEXT("Lunar communications"), A9Base::Running(B, EA9Building::Comms) && !Healthy(B, EA9Building::Comms) ? FString(TEXT("COMMS-06 needs repair")) : BuildText(B, EA9Building::Comms), BuildProgress(B, EA9Building::Comms), Healthy(B, EA9Building::Comms));
	Add(TEXT("Far-side relay satellite"), KitText(B.bRelayHere, B.RelayTest, RelayHours, TEXT("Order it from Earth")), KitProgress(B.bRelayHere, B.RelayTest, RelayHours), B.bRelayHere && B.RelayTest >= RelayHours);
	Add(TEXT("Science set and field camp"), !B.bCampHere && B.bScienceHere ? FString(TEXT("The field camp is missing")) : KitText(B.bScienceHere, B.ScienceTest, ScienceHours, TEXT("Order both from Earth")), KitProgress(B.bScienceHere, B.ScienceTest, ScienceHours) * (B.bCampHere ? 1.f : 0.7f), B.bScienceHere && B.bCampHere && B.ScienceTest >= ScienceHours);

	bool bFlewBack = false; float Drove = 0.f;
	for (const FA9MoonSite& X : M.Sites) { bFlewBack |= X.bStageLeft && X.TouchdownMs < 3.f; Drove += X.DroveM; }
	Add(TEXT("Lander and rover proven"), !bFlewBack ? FString(TEXT("Land softly and fly back to orbit once")) : FString::Printf(TEXT("Lander proven. Rover %.0f of 300 m"), FMath::Min(Drove, 300.f)), (bFlewBack ? 0.5f : 0.f) + 0.5f * FMath::Min(Drove / 300.f, 1.f), bFlewBack && Drove >= 300.f);
	check(Out.Num() == Count);
}

int32 A9Horizon::Met(const FA9LunarMemoryRecord& M)
{
	TArray<FA9Requirement> R;
	Requirements(M, R);
	int32 N = 0;
	for (const FA9Requirement& X : R) { N += X.bMet ? 1 : 0; }
	return N;
}

bool A9Horizon::Authorize(FA9LunarMemoryRecord& M)
{
	if (M.Horizon.bAuthorized || Met(M) < Count) { return false; }
	M.Horizon.bAuthorized = true;
	M.Base.Log.Add(FString::Printf(TEXT("Day %d: Operation Dark Horizon authorized"), 1 + FMath::FloorToInt32(M.Base.Hours / 24.f)));
	return true;
}

void A9Horizon::Ares(const FA9LunarMemoryRecord& M, TArray<FA9AresStep>& Out)
{
	Out.Reset();
	const FA9BaseRecord& B = M.Base;
	auto Add = [&Out](const TCHAR* Name, const FString& Now, bool bDone, bool bFuture = false) { FA9AresStep& X = Out.AddDefaulted_GetRef(); X.Name = Name; X.Now = bFuture ? FString(TEXT("COMING SOON")) : Now; X.bDone = bDone && !bFuture; X.bFuture = bFuture; };
	auto On = [&B](std::initializer_list<EA9Building> L) { int32 N = 0; for (EA9Building I : L) { N += A9Base::Running(B, I) ? 1 : 0; } return N; };
	Add(TEXT("Lunar exploration"), FString::Printf(TEXT("%d landing places on record"), M.Sites.Num()), M.Sites.Num() > 0);
	const int32 Stage = B.bFounded ? A9Base::Stage(B) : 0;
	Add(TEXT("Permanent lunar base"), Stage > 0 ? FString::Printf(TEXT("Stage %d of 5"), FMath::Min(Stage, 5)) : FString(TEXT("Not founded")), Stage >= 5);
	const int32 Works = On({ EA9Building::Isru, EA9Building::Garage, EA9Building::Storage, EA9Building::Landing });
	Add(TEXT("Industry"), FString::Printf(TEXT("%d of 4 works running"), Works), Works == 4);
	Add(TEXT("Mining"), FString::Printf(TEXT("%.0f of 1,500 t of soil dug"), FMath::Min(B.DugT, 1500.f)), Works == 4 && B.DugT >= 1500.f);
	Add(TEXT("Liquid oxygen for engines"), FString::Printf(TEXT("%.0f of %.0f kg stored"), FMath::Min(B.LoxKg, LoxGoalKg), LoxGoalKg), B.LoxKg >= LoxGoalKg);
	Add(TEXT("Orbital shipyard"), A9Yard::StateText(B), B.Itv.Joined >= A9Yard::Pieces);
	Add(TEXT("Mars transfer vehicle"), B.Itv.Joined < A9Yard::Pieces ? FString(TEXT("After the last piece")) : A9Yard::StateText(B), A9Yard::Ready(B));
	Add(TEXT("Uncrewed cargo to Mars"), FString(), false, true);
	Add(TEXT("First crew to Mars"), FString(), false, true);
}

void A9Horizon::FillForTest(FA9LunarMemoryRecord& M)
{
	A9Base::Init(M.Base);
	A9Station::Init(M.Station);
	M.Base.bFounded = true;
	for (FA9BaseBuilding& X : M.Base.Buildings) { X.State = static_cast<uint8>(EA9BuildState::Running); X.Printed = X.Unpacked = 1.f; X.PressureKpa = A9Base::WorkKpa; X.bCabled = true; }
	M.Base.BatteryKwh = A9Base::BatteryMax(M.Base);
	M.Base.Deliveries = 3;
	M.Base.Food = 80.f;      // dört kişi, yirmi gün
	M.Base.bRelayHere = M.Base.bScienceHere = M.Base.bCampHere = true;
	M.Base.RelayTest = RelayHours; M.Base.ScienceTest = ScienceHours;
	M.Station.Visits = 1; M.Station.Level = 1; M.Station.PumpedKg = 5000.f;
	FA9MoonSite& X = M.Sites.AddDefaulted_GetRef();
	X.bStageLeft = true; X.TouchdownMs = 1.5f; X.DroveM = 300.f;
}

bool A9Horizon::SelfTest(FString& OutText)
{
	FA9LunarMemoryRecord Empty;
	A9Base::Init(Empty.Base);
	A9Station::Init(Empty.Station);
	const int32 Zero = Met(Empty);
	const bool bShut = !Authorize(Empty);
	FA9LunarMemoryRecord Full;
	FillForTest(Full);
	const int32 All = Met(Full);
	// Her şart tek başına kapıyı tutmalı.
	int32 Holds = 0;
	for (int32 i = 0; i < Count; ++i)
	{
		FA9LunarMemoryRecord T = Full;
		switch (i)
		{
		case 0: T.Base.bFounded = false; break;
		case 1: T.Base.Oxygen = 0.f; break;
		case 2: T.Base.BatteryKwh = 0.f; break;
		case 3: T.Station.Level = 0; break;
		case 4: T.Station.PumpedKg = 4000.f; break;
		case 5: T.Base.Deliveries = 2; break;
		case 6: T.Base.Buildings[static_cast<int32>(EA9Building::Comms)].Fault = static_cast<uint8>(EA9Fault::Drift); break;
		case 7: T.Base.RelayTest = 1.f; break;
		case 8: T.Base.bCampHere = false; break;
		default: T.Sites[0].bStageLeft = false; break;
		}
		TArray<FA9Requirement> R;
		Requirements(T, R);
		Holds += !R[i].bMet && !Authorize(T) ? 1 : 0;
	}
	const bool bOpen = Authorize(Full) && Full.Horizon.bAuthorized && !Authorize(Full);
	OutText = FString::Printf(TEXT("bos kayit %d / 10, tam kayit %d / 10, tek basina tutan sart %d / 10, yetki bir kez %s"), Zero, All, Holds, bOpen ? TEXT("evet") : TEXT("HAYIR"));
	return bShut && Zero == 0 && All == Count && Holds == Count && bOpen;
}
