// A9BaseSim.cpp

#include "Moonbase/A9BaseSim.h"

#include "Autonomy/A9Auto.h"
#include "Research/A9Tech.h"
#include "Horizon/A9HorizonSim.h"
#include "Industry/A9Geology.h"
#include "Industry/A9Works.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9Operations.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Base, Log, All);

namespace
{
#include "A9BasePaths.inl"
	constexpr float PrintDensity = 2.0f;      // t/m3
	constexpr float LoadHours = 18.f, LaunchHours = 0.3f, OrbitHours = 6.f;

	void BaseLog(FA9BaseRecord& B, TArray<FString>* Out, const FString& T)
	{
		B.Log.Add(FString::Printf(TEXT("DAY %d  %s"), 1 + FMath::FloorToInt32(B.Hours / 24.f), *T));
		while (B.Log.Num() > 24) { B.Log.RemoveAt(0); }
		if (Out) { Out->Add(T); }
		UE_LOG(LogA9Base, Display, TEXT("[A9] ÜS %.0f sa: %s"), B.Hours, *T);
	}
}

const TArray<FA9BuildingSpec>& A9Base::Buildings()
{
	static const TArray<FA9BuildingSpec> L = {
		{ TEXT("HAB-01"), TEXT("Living Quarters"), TEXT("Beds, a galley and air for the crew"), 1, 6.2f, 6.9f, true, 4, 6.f, 200.f },
		{ TEXT("SCI-02"), TEXT("Research Laboratory"), TEXT("Turns samples into funding"), 2, 5.8f, 7.05f, true, 8, 7.f, 200.f },
		{ TEXT("POWER-03"), TEXT("Power Station"), TEXT("Solar arrays and batteries for everything"), 1, 4.8f, 0.f, false, 1, 0.f, 140.f },
		{ TEXT("ISRU-04"), TEXT("Resource Plant"), TEXT("Makes oxygen from lunar soil and sieves it faster"), 2, 5.4f, 0.f, false, 6, 12.f, 180.f },
		{ TEXT("GARAGE-05"), TEXT("Vehicle Garage"), TEXT("Keeps the robots working faster, with fewer faults"), 2, 6.8f, 0.f, false, 7, 2.f, 120.f },
		{ TEXT("COMMS-06"), TEXT("Communications Center"), TEXT("Guides cargo landers down more exactly"), 1, 5.2f, 0.f, false, 3, 2.f, 130.f },
		{ TEXT("MED-07"), TEXT("Medical Module"), TEXT("Treatment room for a permanent crew"), 3, 6.4f, 6.95f, true, 9, 5.f, 200.f },
		{ TEXT("GREEN-08"), TEXT("Lunar Greenhouse"), TEXT("Grows food, returns water and oxygen"), 3, 8.6f, 9.3f, true, 10, 9.f, 220.f },
		{ TEXT("STORAGE-09"), TEXT("Material Storage"), TEXT("Room for 300 tonnes of sieved soil"), 2, 6.8f, 0.f, false, 5, 1.f, 90.f },
		{ TEXT("LANDING-10"), TEXT("Cargo Landing Zone"), TEXT("Hard surface and dust wall for heavy landers"), 1, 14.8f, 0.f, false, 2, 1.f, 120.f } };
	return L;
}

const TArray<FA9ItemSpec>& A9Base::Items()
{
	static const TArray<FA9ItemSpec> L = {
		{ TEXT("Construction robots"), TEXT("Printer, digger and carrier"), 1900.f, 13.f, 110.f, 2, -1, 0, 0, 0, 0 },
		{ TEXT("Power equipment"), TEXT("Arrays, batteries, small night reactor, radiator"), 3950.f, 22.f, 90.f, 2, 2, 0, 0, 0, 0 },
		{ TEXT("Landing lights and beacon"), TEXT("Twelve lamps, one beacon"), 320.f, 1.9f, 15.f, 1, 9, 0, 0, 0, 0 },
		{ TEXT("Mast and dish"), TEXT("Lattice mast, dish, consoles"), 680.f, 5.5f, 40.f, 1, 5, 0, 0, 0, 0 },
		{ TEXT("Habitat core"), TEXT("Pressure liner, airlock, life support"), 5800.f, 34.f, 160.f, 2, 0, 0, 0, 0, 0 },
		{ TEXT("Racks and roof net"), TEXT("Shelves, lamps, roof net"), 900.f, 8.f, 15.f, 1, 8, 0, 0, 0, 0 },
		{ TEXT("Oxygen plant"), TEXT("Two reactors, tanks, conveyor"), 3300.f, 20.f, 110.f, 2, 3, 0, 0, 0, 0 },
		{ TEXT("Garage equipment"), TEXT("Hoist, tools, charger"), 1500.f, 11.f, 35.f, 2, 4, 0, 0, 0, 0 },
		{ TEXT("Laboratory core"), TEXT("Pressure liner, benches, telescope"), 4600.f, 30.f, 130.f, 2, 1, 0, 0, 0, 0 },
		{ TEXT("Medical core"), TEXT("Pressure liner, table, scanner"), 4300.f, 28.f, 120.f, 2, 6, 0, 0, 0, 0 },
		{ TEXT("Greenhouse core"), TEXT("Glass vault, racks, lamps, seeds"), 5200.f, 40.f, 110.f, 2, 7, 0, 0, 0, 0 },
		{ TEXT("Water, 200 kg"), TEXT("For the crew and the greenhouse"), 225.f, 0.4f, 6.f, 0, -1, 200.f, 0, 0, 0 },
		{ TEXT("Oxygen, 100 kg"), TEXT("For breathing and filling rooms"), 165.f, 0.6f, 6.f, 0, -1, 0, 100.f, 0, 0 },
		{ TEXT("Food, 30 days"), TEXT("Dry food for one person"), 60.f, 0.3f, 4.f, 0, -1, 0, 0, 30.f, 0 },
		{ TEXT("Spare parts, 4"), TEXT("Needed for repairs"), 160.f, 0.5f, 10.f, 0, -1, 0, 0, 0, 4.f },
		{ TEXT("Relay satellite"), TEXT("For the far side of the Moon. Test it at COMMS-06"), 380.f, 2.4f, 45.f, 1, -1, 0, 0, 0, 0 },
		{ TEXT("Far-side science set"), TEXT("Radio antennas, seismometer, drill. Test it at SCI-02"), 1250.f, 9.f, 60.f, 2, -1, 0, 0, 0, 0 },
		{ TEXT("Field camp"), TEXT("Small shelter, solar panel, storage for the far side"), 900.f, 7.f, 35.f, 2, -1, 0, 0, 0, 0 },
		{ TEXT("Observation lounge"), TEXT("Folded room with a wide window, two seats and a radio"), 1450.f, 12.f, 60.f, 2, -1, 0, 0, 0, 0 },
		{ TEXT("Night reactor, 20 kW"), TEXT("Keeps more of the base awake in the lunar night. Stays in its shielded container"), 3400.f, 9.f, 120.f, 2, -1, 0, 0, 0, 0 },
		{ TEXT("Food for four, 60 days"), TEXT("Dry food for the whole crew"), 480.f, 2.4f, 26.f, 1, -1, 0, 0, 240.f, 0 } };
	return L;
}

const TArray<FA9VehicleSpec>& A9Base::Vehicles()
{
	static const TArray<FA9VehicleSpec> L = {
		{ TEXT("Courier"), TEXT("Small lander. Lands on open ground"), 500.f, 3.f, 40.f, false, 620.f, 200.f, 190.f },
		{ TEXT("Hauler"), TEXT("Medium lander. Lands on open ground"), 4000.f, 30.f, 115.f, false, 3100.f, 331.f, 360.f },
		{ TEXT("Percheron"), TEXT("Heavy lander. Needs LANDING-10"), 12000.f, 80.f, 230.f, true, 7800.f, 468.f, 520.f } };
	return L;
}

float A9Base::ShellTonnes(int32 I) { return PathRows[I].VolumeM3 * PrintDensity; }
int32 A9Base::ShellLayers(int32 I) { return PathRows[I].Layers; }

FVector A9Base::NozzleAt(int32 I, float Progress)
{
	const FPathRow& R = PathRows[I];
	const float L = FMath::Clamp(Progress, 0.f, 0.99999f) * R.Layers;
	const int32 Layer = FMath::FloorToInt(L);
	const float U = (L - Layer) * 16.f;
	const int32 J = FMath::Min(FMath::FloorToInt(U), 15);
	const int16* P = R.P + (Layer * 17 + J) * 3;
	return FMath::Lerp(FVector(P[0], -P[1], P[2]), FVector(P[3], -P[4], P[5]), static_cast<double>(U - J));   // FBX içe aktarımı Y işaretini çevirir
}

void A9Base::Init(FA9BaseRecord& B) { while (B.Buildings.Num() < N) { B.Buildings.AddDefaulted(); } }
FA9BaseBuilding& A9Base::At(FA9BaseRecord& B, EA9Building I) { Init(B); return B.Buildings[static_cast<int32>(I)]; }

bool A9Base::Running(const FA9BaseRecord& B, EA9Building I)
{
	const int32 n = static_cast<int32>(I);
	return B.Buildings.IsValidIndex(n) && B.Buildings[n].State == static_cast<uint8>(EA9BuildState::Running);
}

int32 A9Base::RunningCount(const FA9BaseRecord& B)
{
	int32 C = 0;
	for (int32 i = 0; i < N; ++i) { C += Running(B, static_cast<EA9Building>(i)) ? 1 : 0; }
	return C;
}

int32 A9Base::Phase(const FA9BaseRecord& B)
{
	for (int32 P = 1; P <= 3; ++P)
	{
		for (int32 i = 0; i < N; ++i) { if (Buildings()[i].Phase == P && !Running(B, static_cast<EA9Building>(i))) { return P; } }
	}
	return 4;
}

const TCHAR* A9Base::StageName(int32 S)
{
	static const TCHAR* T[] = { TEXT("STAGE 1   INITIAL LANDING SITE"), TEXT("STAGE 2   SURVIVAL INFRASTRUCTURE"), TEXT("STAGE 3   INDUSTRIAL DEVELOPMENT"), TEXT("STAGE 4   PERMANENT SETTLEMENT"), TEXT("STAGE 5   ADVANCED OUTPOST"), TEXT("ALL FIVE STAGES COMPLETE") };
	return T[FMath::Clamp(S, 1, 6) - 1];
}

void A9Base::StageGoals(const FA9BaseRecord& B, int32 S, TArray<TPair<FString, bool>>& Out)
{
	auto Works = [&B, &Out](EA9Building I) { const FA9BuildingSpec& X = Buildings()[static_cast<int32>(I)]; Out.Emplace(FString::Printf(TEXT("%s works"), X.Code), Running(B, I)); };
	Out.Reset();
	switch (S)
	{
	case 1:
		Out.Emplace(TEXT("Receive the first cargo lander"), B.Deliveries > 0);
		Out.Emplace(TEXT("Check in the construction robots"), B.bRobots);
		Works(EA9Building::Power);
		Works(EA9Building::Landing);
		break;
	case 2:
		Works(EA9Building::Comms);
		Works(EA9Building::Habitat);
		break;
	case 3:
		Works(EA9Building::Storage);
		Works(EA9Building::Isru);
		Works(EA9Building::Garage);
		break;
	case 4:
		Works(EA9Building::Science);
		Works(EA9Building::Medical);
		Works(EA9Building::Greenhouse);
		break;
	case 5:
	{
		int32 Faults = 0;
		for (const FA9BaseBuilding& X : B.Buildings) { Faults += X.Fault ? 1 : 0; }
		Out.Emplace(FString::Printf(TEXT("Oxygen in store: %.0f of 250 kg"), B.Oxygen), B.Oxygen >= 250.f);
		Out.Emplace(FString::Printf(TEXT("Food in store: %.0f of 15 days"), FoodDays(B)), FoodDays(B) >= 15.f);
		Out.Emplace(FString::Printf(TEXT("Science: %.0f of 300"), B.Science), B.Science >= 300.f);
		Out.Emplace(TEXT("No open faults"), Faults == 0);
		break;
	}
	default: break;
	}
}

int32 A9Base::Stage(const FA9BaseRecord& B)
{
	// Tamamlanan aşama geri alınmaz (stok sonradan azalabilir).
	TArray<TPair<FString, bool>> G;
	for (int32 S = B.StagesDone + 1; S <= 5; ++S)
	{
		StageGoals(B, S, G);
		for (const TPair<FString, bool>& X : G) { if (!X.Value) { return S; } }
	}
	return 6;
}

float A9Base::HoursToLanding(const FA9BaseRecord& B)
{
	const float Part[] = { LoadHours, LaunchHours, A9Ops::CargoHours(B), OrbitHours };
	const int32 S = static_cast<int32>(B.Flight.State) - static_cast<int32>(EA9CargoState::Loading);
	if (S < 0 || S > 3) { return -1.f; }
	float H = -B.Flight.Hours;
	for (int32 i = S; i < 4; ++i) { H += Part[i]; }
	return FMath::Max(0.f, H);
}

int32 A9Base::PrintJob(const FA9BaseRecord& B)
{
	for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (B.Buildings[i].State == static_cast<uint8>(EA9BuildState::Printing)) { return i; } }
	for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (B.Buildings[i].State == static_cast<uint8>(EA9BuildState::Staked)) { return i; } }
	return -1;
}

// Topraktan motor oksijeni: eritme-elektroliz türü yöntemler için kaynaklarda kilogram başına yaklaşık 20-30 kWh verilir; ölçülen eriyik elektrolizi bunun yaklaşık iki katıdır (bkz. LUNAR_INDUSTRY.md). Yalnız artan elektrik kullanılır.

namespace
{
	float SourceKw(const FA9BaseRecord& B, float Condition, float Sun)
	{
		const float Own = 0.6f + 0.4f * Condition;
		return (A9Base::ArrayKw + B.Industry.Works.Frames * A9Works::FrameKw) * (1.f - B.ArrayDust) * Own * Sun + A9Base::NightKw * Own + A9Base::ReactorKw * B.Reactors;
	}

	/** Kısıtlamada tam güçle çalışan yapılar: önce yaşam alanı ve telsiz, sonra oyuncunun seçtiği, sonra kalanlar. */
	int32 OnMask(const FA9BaseRecord& B)
	{
		using E = EA9Building;
		static const E Order[3][5] = { { E::Science, E::Medical, E::Greenhouse, E::Isru, E::Garage }, { E::Greenhouse, E::Medical, E::Science, E::Isru, E::Garage }, { E::Isru, E::Medical, E::Greenhouse, E::Science, E::Garage } };
		float Left = A9Base::PowerMade(B);
		for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (A9Base::Running(B, static_cast<E>(i))) { Left -= A9Base::Buildings()[i].UsesKw * A9Base::Standby; } }
		int32 Mask = 1 << static_cast<int32>(E::Power);
		auto Wake = [&](E I, bool bMust)
		{
			if (!A9Base::Running(B, I)) { return; }
			const float More = A9Base::Buildings()[static_cast<int32>(I)].UsesKw * (1.f - A9Base::Standby) + (I == E::Science ? A9Geo::PowerUsed(B) : 0.f);
			if (bMust || More <= Left) { Left -= More; Mask |= 1 << static_cast<int32>(I); }
		};
		Wake(E::Habitat, true);
		Wake(E::Comms, true);
		for (const E I : Order[FMath::Min<int32>(B.NightFirst, 2)]) { Wake(I, false); }
		Wake(E::Storage, false);
		Wake(E::Landing, false);
		return Mask;
	}
}

float A9Base::PowerMade(const FA9BaseRecord& B)
{
	if (!Running(B, EA9Building::Power)) { return 0.f; }
	const FA9BaseBuilding& P = B.Buildings[static_cast<int32>(EA9Building::Power)];
	return SourceKw(B, P.Condition, SunShare(B));
}

float A9Base::PowerDay(const FA9BaseRecord& B)
{
	return Running(B, EA9Building::Power) ? SourceKw(B, B.Buildings[static_cast<int32>(EA9Building::Power)].Condition, 1.f) : 0.f;
}

float A9Base::SunShare(const FA9BaseRecord& B)
{
	// Dizi güneşi izler; ufka yakınken arazi ve panellerin birbirine gölgesi verimi düşürür.
	const double Up = A9Time::Moon(A9Ops::Today(B), A9Calendar::BaseLon, A9Calendar::BaseLat).SunUp;
	return static_cast<float>(FMath::Clamp((Up + 0.3) / 2.3, 0.0, 1.0));
}

const TCHAR* A9Base::NightName(int32 First)
{
	static const TCHAR* T[] = { TEXT("Laboratory first"), TEXT("Greenhouse first"), TEXT("Oxygen plant first") };
	return T[FMath::Clamp(First, 0, 2)];
}

int32 A9Base::People(const FA9BaseRecord& B)
{
	return !Running(B, EA9Building::Habitat) ? 0 : 2 + (Running(B, EA9Building::Medical) ? 1 : 0) + (Running(B, EA9Building::Science) ? 1 : 0);
}

float A9Base::FoodDays(const FA9BaseRecord& B) { return B.Food / FMath::Max(1, People(B)); }

bool A9Base::Powered(const FA9BaseRecord& B, EA9Building I) { return Running(B, I) && (!B.bSaving || (OnMask(B) & (1 << static_cast<int32>(I)))); }

float A9Base::PowerUsed(const FA9BaseRecord& B)
{
	if (!B.bSaving) { return PowerWanted(B); }
	const int32 Mask = OnMask(B);
	float K = 0.f;
	for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (Running(B, static_cast<EA9Building>(i))) { K += Buildings()[i].UsesKw * (Mask & (1 << i) ? 1.f : Standby); } }
	return K + (Mask & (1 << static_cast<int32>(EA9Building::Science)) ? A9Geo::PowerUsed(B) : 0.f);
}

float A9Base::PowerWanted(const FA9BaseRecord& B)
{
	float K = 0.f;
	for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (Running(B, static_cast<EA9Building>(i))) { K += Buildings()[i].UsesKw; } }
	if (B.bRobots && Running(B, EA9Building::Power) && PrintJob(B) >= 0) { K += 16.f; }
	return K + A9Geo::PowerUsed(B);
}

float A9Base::BatteryMax(const FA9BaseRecord& B) { return Running(B, EA9Building::Power) ? 400.f * A9Tech::Rate(B, A9Tech::Batteries, 1.5f) : 0.f; }

FString A9Base::CanStake(const FA9BaseRecord& B, int32 I)
{
	if (!B.bRobots) { return A9Tech::Has(B, A9Tech::Builders) ? FString(TEXT("Construction robots must land first")) : A9Tech::Lock(B, A9Tech::Builders); }
	if (B.Buildings.IsValidIndex(I) && B.Buildings[I].State != 0) { return TEXT("Already marked out"); }
	if (Buildings()[I].Phase > Phase(B)) { return FString(TEXT("Finish the earlier buildings first")); }
	for (const FA9BaseBuilding& O : B.Buildings) { if (O.State == static_cast<uint8>(EA9BuildState::Staked)) { return TEXT("One plan is already waiting for the printer"); } }
	return FString();
}

FString A9Base::CanOrder(const FA9BaseRecord& B, int32 V, const TArray<int32>& L)
{
	const FA9VehicleSpec& S = Vehicles()[V];
	const EA9CargoState F = static_cast<EA9CargoState>(B.Flight.State);
	if (F != EA9CargoState::None && F != EA9CargoState::Unloaded && F != EA9CargoState::Lost) { return TEXT("A cargo flight is already under way"); }
	if (L.Num() == 0) { return TEXT("The manifest is empty"); }
	float Kg = 0.f, M3 = 0.f, Cost = S.Cost + A9Ops::CargoExtra(B);
	for (int32 I : L)
	{
		const FA9ItemSpec& X = Items()[I];
		if (I == 0 && !A9Tech::Has(B, A9Tech::Builders)) { return A9Tech::Lock(B, A9Tech::Builders); }
		if (I == ReactorItem && !A9Tech::Has(B, A9Tech::SmallReactor)) { return A9Tech::Lock(B, A9Tech::SmallReactor); }
		if (X.Kg > S.Kg || X.M3 > S.M3) { return FString::Printf(TEXT("%s does not fit in the %s"), X.Name, S.Name); }
		Kg += X.Kg; M3 += X.M3; Cost += X.Cost;
	}
	if (Kg > S.Kg) { return FString::Printf(TEXT("%.0f kg too heavy"), Kg - S.Kg); }
	if (M3 > S.M3) { return FString::Printf(TEXT("%.1f m3 too large"), M3 - S.M3); }
	if (S.bNeedsPad && !Running(B, EA9Building::Landing)) { return FString::Printf(TEXT("The %s needs LANDING-10"), S.Name); }
	if (Cost > B.Budget) { return FString::Printf(TEXT("%.0f M over budget"), Cost - B.Budget); }
	return FString();
}

bool A9Base::Order(FA9BaseRecord& B, int32 V, const TArray<int32>& L)
{
	if (!CanOrder(B, V, L).IsEmpty()) { return false; }
	const FA9VehicleSpec& S = Vehicles()[V];
	float Cost = S.Cost + A9Ops::CargoExtra(B), Kg = 0.f;
	for (int32 I : L) { Cost += Items()[I].Cost; Kg += Items()[I].Kg; }
	B.Budget -= Cost;
	B.Flight = FA9CargoFlight();
	B.Flight.State = static_cast<uint8>(EA9CargoState::Loading);
	B.Flight.Vehicle = V;
	B.Flight.Items = L;
	// İstasyonun kasaları, araçta yer kaldıysa bu uçuşla iner.
	while (B.Freight > 0 && Kg + Items()[14].Kg <= S.Kg)
	{
		--B.Freight;
		B.Flight.Items.Add(14);
		Kg += Items()[14].Kg;
		BaseLog(B, nullptr, TEXT("One crate from Meridian Station joins this flight"));
	}
	B.Flight.LaunchKg = Kg;
	++B.Flights;
	BaseLog(B, nullptr, FString::Printf(TEXT("%s ordered: %d items, %.0f kg, %.0f M"), S.Name, L.Num(), Kg, Cost));
	return true;
}

void A9Base::Stake(FA9BaseRecord& B, int32 I, const FVector& P, float Yaw)
{
	Init(B);
	FA9BaseBuilding& X = B.Buildings[I];
	X = FA9BaseBuilding();
	X.State = static_cast<uint8>(EA9BuildState::Staked);
	X.At = P;
	X.Yaw = Yaw;
	BaseLog(B, nullptr, FString::Printf(TEXT("%s marked out"), Buildings()[I].Code));
}

FString A9Base::CanUnpack(const FA9BaseRecord& B, int32 I)
{
	const FA9BaseBuilding& X = B.Buildings[I];
	if (X.State != static_cast<uint8>(EA9BuildState::Shell)) { return TEXT("The shell is not finished"); }
	for (const FA9Crate& C : B.Crates)
	{
		if (C.Item != Buildings()[I].Module) { continue; }
		if (C.State == static_cast<uint8>(EA9CrateState::Registered)) { return FString(); }
		if (C.State != static_cast<uint8>(EA9CrateState::Used)) { return TEXT("Its crate is here but not checked in yet"); }
	}
	return FString::Printf(TEXT("Needs from Earth: %s"), Items()[Buildings()[I].Module].Name);
}

bool A9Base::Unpack(FA9BaseRecord& B, int32 I)
{
	if (!CanUnpack(B, I).IsEmpty()) { return false; }
	for (FA9Crate& C : B.Crates)
	{
		if (C.Item == Buildings()[I].Module && C.State == static_cast<uint8>(EA9CrateState::Registered))
		{
			C.State = static_cast<uint8>(EA9CrateState::Used);
			B.Buildings[I].Condition = C.Condition;
			break;
		}
	}
	B.Buildings[I].State = static_cast<uint8>(EA9BuildState::Unpacking);
	BaseLog(B, nullptr, FString::Printf(TEXT("%s: equipment goes in"), Buildings()[I].Code));
	return true;
}

bool A9Base::Register(FA9BaseRecord& B, int32 Id)
{
	FA9Crate* C = B.Crates.FindByPredicate([Id](const FA9Crate& X) { return X.Id == Id; });
	if (!C || C->State >= static_cast<uint8>(EA9CrateState::Registered) || C->State == static_cast<uint8>(EA9CrateState::Aboard)) { return false; }
	const FA9ItemSpec& S = Items()[C->Item];
	B.ImportedKg += S.Kg;
	B.Water += S.Water * C->Condition;
	B.Oxygen += S.Oxygen * C->Condition;
	B.Food += S.Food * C->Condition;
	B.Parts += S.Parts;
	// Her sevkiyatta üretim katına da bir kutu gelir: besin tuzu, süzgeç, tel, film.
	if (B.Floor.bOpen)
	{
		const TPair<const TCHAR*, float> Box[] = { { TEXT("Nutrient"), 40.f }, { TEXT("FilterMembrane"), 0.5f }, { TEXT("FilterCanister"), 0.5f }, { TEXT("PackFilm"), 1.f }, { TEXT("CopperWire"), 2.f }, { TEXT("SealRubber"), 1.f }, { TEXT("PolymerFilament"), 1.5f }, { TEXT("SiliconChip"), 0.5f } };
		for (const auto& I : Box) { A9Prod::Add(B.Floor.Stock, I.Key, I.Value); }
	}
	C->State = static_cast<uint8>(S.For >= 0 ? EA9CrateState::Registered : EA9CrateState::Used);
	if (C->Item == 0) { B.bRobots = true; }
	if (C->Item == LoungeItem) { B.bLoungeHere = true; }
	if (C->Item == ReactorItem) { B.Reactors = FMath::Min(B.Reactors + 1, MaxReactors); }
	if (C->Item >= A9Horizon::RelayItem && C->Item <= A9Horizon::CampItem)
	{
		// Hassas donanım: sert inişte zarar görmüşse kabul edilmez, yenisi gerekir.
		if (C->Condition < 0.7f) { BaseLog(B, nullptr, FString::Printf(TEXT("%s: damaged in the landing. Order a new one"), S.Name)); }
		else if (C->Item == A9Horizon::RelayItem) { B.bRelayHere = true; }
		else if (C->Item == A9Horizon::ScienceItem) { B.bScienceHere = true; }
		else { B.bCampHere = true; }
	}
	BaseLog(B, nullptr, FString::Printf(TEXT("Checked in: %s, %.0f%% good"), S.Name, C->Condition * 100.f));
	// Teslimat: son kasa da kayda girince yük doğrulanır ve ödenir.
	FA9CargoFlight& F = B.Flight;
	if (!F.bPaid && F.Items.Num() && !B.Crates.ContainsByPredicate([](const FA9Crate& X) { return X.State < static_cast<uint8>(EA9CrateState::Registered); }))
	{
		F.bPaid = true;
		++B.Deliveries;
		const float Pay = 10.f * F.Good + (F.MissM <= 5.f ? 10.f : (F.MissM <= 15.f ? 5.f : 0.f));
		B.Budget += Pay;
		BaseLog(B, nullptr, FString::Printf(TEXT("Delivery %d complete: %d of %d crates, %.0f%% good, %.0f m from the mark. Funding +%.0f M"), B.Deliveries, F.Items.Num(), F.Items.Num(), F.Good * 100.f, F.MissM, Pay));
	}
	return true;
}

FString A9Base::CanTestKit(const FA9BaseRecord& B, int32 Kit)
{
	const bool bRelay = Kit == 0;
	if (bRelay ? !B.bRelayHere : !B.bScienceHere) { return TEXT("Not delivered"); }
	if ((bRelay ? B.RelayTest : B.ScienceTest) >= 0.f) { return (bRelay ? B.RelayTest >= A9Horizon::RelayHours : B.ScienceTest >= A9Horizon::ScienceHours) ? TEXT("Ready") : TEXT("Test running"); }
	const EA9Building Where = bRelay ? EA9Building::Comms : EA9Building::Science;
	if (!Running(B, Where)) { return FString::Printf(TEXT("Needs %s"), Buildings()[static_cast<int32>(Where)].Code); }
	return FString();
}

bool A9Base::TestKit(FA9BaseRecord& B, int32 Kit)
{
	if (!CanTestKit(B, Kit).IsEmpty()) { return false; }
	(Kit == 0 ? B.RelayTest : B.ScienceTest) = 0.f;
	BaseLog(B, nullptr, Kit == 0 ? TEXT("Relay satellite: test started at COMMS-06") : TEXT("Far-side science set: test started at SCI-02"));
	return true;
}

void A9Base::Touchdown(FA9BaseRecord& B, const FVector& Where, float Ms, float MissM, float Tilt)
{
	FA9CargoFlight& F = B.Flight;
	F.Target = Where;
	F.TouchdownMs = Ms;
	// Motorun kaldırdığı toz güneş dizisine konar: yakın iniş pahalıdır, iniş alanı ve toz duvarı bunu büyük ölçüde önler.
	if (Running(B, EA9Building::Power))
	{
		const float Away = static_cast<float>(FVector::Dist2D(Where, B.Buildings[static_cast<int32>(EA9Building::Power)].At)) * 0.01f;
		const bool bPad = Running(B, EA9Building::Landing) && FVector::Dist2D(Where, B.Buildings[static_cast<int32>(EA9Building::Landing)].At) < 1500.0;
		B.ArrayDust = FMath::Min(0.6f, B.ArrayDust + 0.16f * FMath::Clamp(1.f - Away / 300.f, 0.f, 1.f) * (bPad ? 0.2f : 1.f));
	}
	F.MissM = MissM;
	F.Hours = 0.f;
	if (Ms > 7.f || Tilt > 25.f)
	{
		F.State = static_cast<uint8>(EA9CargoState::Lost);
		BaseLog(B, nullptr, FString::Printf(TEXT("Cargo lander lost: %.1f m/s, %.0f degrees"), Ms, Tilt));
		return;
	}
	F.State = static_cast<uint8>(EA9CargoState::Landed);
	const float Good = Ms <= 2.5f ? 1.f : FMath::Clamp(1.f - (Ms - 2.5f) * 0.16f, 0.25f, 1.f);
	F.Good = Good;
	for (int32 I : F.Items)
	{
		FA9Crate& C = B.Crates.AddDefaulted_GetRef();
		C.Id = B.NextCrate++;
		C.Item = I;
		C.At = Where;
		C.Condition = Good;
	}
	BaseLog(B, nullptr, FString::Printf(TEXT("%s down: %.1f m/s, %.0f m from the mark, cargo %.0f%% good"), Vehicles()[F.Vehicle].Name, Ms, MissM, Good * 100.f));
}

bool A9Base::Commission(FA9BaseRecord& B, int32 I)
{
	FA9BaseBuilding& X = B.Buildings[I];
	const FA9BuildingSpec& S = Buildings()[I];
	if (X.State != static_cast<uint8>(EA9BuildState::Connected)) { return false; }
	const float Fill = S.bPressurised ? 18.f : 0.f;    // odayı dolduran oksijen, kg
	if (B.Oxygen < Fill) { return false; }
	B.Oxygen -= Fill;
	X.State = static_cast<uint8>(EA9BuildState::Running);
	X.PressureKpa = S.bPressurised ? WorkKpa : 0.f;
	B.Budget += S.Reward;
	if (I == static_cast<int32>(EA9Building::Power)) { B.BatteryKwh = 120.f; }
	const int32 P = Phase(B);
	BaseLog(B, nullptr, FString::Printf(TEXT("%s works. Funding +%.0f M"), S.Code, S.Reward));
	if (P > S.Phase) { BaseLog(B, nullptr, P == 2 ? TEXT("The outpost is complete") : (P == 3 ? TEXT("The research base is complete") : TEXT("The settlement is complete"))); }
	return true;
}

bool A9Base::Repair(FA9BaseRecord& B, int32 I, FString& Why)
{
	FA9BaseBuilding& X = B.Buildings[I];
	const EA9Fault F = static_cast<EA9Fault>(X.Fault);
	if (F == EA9Fault::None) { Why = TEXT("Nothing to repair"); return false; }
	const bool bCast = F == EA9Fault::Wear && B.Industry.Works.Cast > 0;      // döküm parça yalnız aşınan makineye olur
	if (!bCast && (F == EA9Fault::Leak || F == EA9Fault::Wear) && B.Parts < 1.f) { Why = TEXT("Needs one spare part. Order more from Earth"); return false; }
	if (bCast) { --B.Industry.Works.Cast; }
	else if (F == EA9Fault::Leak || F == EA9Fault::Wear) { B.Parts -= 1.f; }
	if (F == EA9Fault::Dust) { B.ArrayDust = 0.f; }
	X.Fault = 0;
	X.Wear = 0.f;
	X.Integrity = 1.f;
	X.Condition = FMath::Max(X.Condition, 0.95f);
	++B.Repairs;
	Why = FString::Printf(TEXT("%s repaired"), Buildings()[I].Code);
	BaseLog(B, nullptr, Why);
	return true;
}

void A9Base::Tick(FA9BaseRecord& B, float Hours, TArray<FString>& Out)
{
	Init(B);
	// Uzun adımlar yarım saatlik parçalara bölünür.
	while (Hours > 0.f)
	{
		const float H = FMath::Min(Hours, 0.5f);
		Hours -= H;
		B.Hours += static_cast<double>(H);
		// ---- kargo
		FA9CargoFlight& F = B.Flight;
		F.Hours += H;
		auto Go = [&B, &F, &Out](EA9CargoState S, const FString& T) { F.State = static_cast<uint8>(S); F.Hours = 0.f; BaseLog(B, &Out, T); };
		const TCHAR* Ship = Vehicles()[F.Vehicle].Name;
		switch (static_cast<EA9CargoState>(F.State))
		{
		case EA9CargoState::Loading: if (F.Hours >= LoadHours) { Go(EA9CargoState::Launch, FString::Printf(TEXT("%s: cargo loaded, lift off"), Ship)); } break;
		case EA9CargoState::Launch: if (F.Hours >= LaunchHours) { Go(EA9CargoState::Transfer, FString::Printf(TEXT("%s: on the way to the Moon"), Ship)); } break;
		case EA9CargoState::Transfer: if (F.Hours >= A9Ops::CargoHours(B)) { Go(EA9CargoState::Orbit, FString::Printf(TEXT("%s: in lunar orbit"), Ship)); } break;
		case EA9CargoState::Orbit: if (F.Hours >= OrbitHours) { Go(EA9CargoState::Descent, FString::Printf(TEXT("%s: coming down now. Look up"), Ship)); return; } break;
		case EA9CargoState::Descent: if (A9Auto::AutoLand(B)) { break; } return;    // iniş gerçek zamanda oynanır; üs saati bekler
		default: break;
		}
		// ---- güç
		const float Made = PowerMade(B), Max = BatteryMax(B);
		if (Running(B, EA9Building::Power))
		{
			const bool bDark = SunShare(B) <= 0.f;
			if (bDark != B.bDark)
			{
				B.bDark = bDark;
				BaseLog(B, &Out, bDark ? FString::Printf(TEXT("The Sun has set. %.0f kW until sunrise in 14 days"), Made) : FString(TEXT("Sunrise at the base. The arrays wake up")));
			}
			// Akünün son bölümü acil duruma saklanır: ondan önce ikinci derecedeki yapılar bekletilir.
			const float Full = PowerWanted(B);
			if (!B.bSaving && Made < Full && B.BatteryKwh < Max * 0.4f) { B.bSaving = true; BaseLog(B, &Out, TEXT("Not enough power. Living quarters and radio come first, the rest waits")); }
			else if (B.bSaving && Made >= Full) { B.bSaving = false; BaseLog(B, &Out, TEXT("Enough power again. Every building is back to work")); }
		}
		else { B.bSaving = false; }
		const float Used = PowerUsed(B);
		const float Plant = A9Works::Draw(B, Made - Used);
		// Üretim katı: fazla elektrikle ya da akünün beşte birine kadar çalışır; altına inerse makineler bekler.
		const float Shop = A9Floor::Draw(B);
		const bool bShop = Shop <= 0.f || Made - Used - Plant >= Shop || B.BatteryKwh > Max * 0.2f + Shop * H;
		B.BatteryKwh = FMath::Clamp(B.BatteryKwh + (Made - Used - Plant - (bShop ? Shop : 0.f)) * H, 0.f, Max);
		const bool bPower = Made >= Used || B.BatteryKwh > 0.5f;
		// ---- kazı ve basım
		const bool bGarage = Running(B, EA9Building::Garage);
		const float Robots = !B.bRobots ? 0.f : (Running(B, EA9Building::Power) ? (bPower && !B.bSaving ? 1.f : 0.25f) : 0.6f) * (bGarage ? 1.4f : 1.f);
		const float FeedMax = Running(B, EA9Building::Storage) ? 300.f : 40.f;
		const float Dig = FMath::Min(DigTph * Robots * (Powered(B, EA9Building::Isru) ? 1.4f : 1.f) * H, FMath::Max(0.f, FeedMax - B.FeedT));
		B.FeedT += Dig;
		B.DugT += Dig;
		const int32 Job = PrintJob(B);
		if (Job >= 0 && Robots > 0.f)
		{
			FA9BaseBuilding& X = B.Buildings[Job];
			X.State = static_cast<uint8>(EA9BuildState::Printing);
			const float Lay = FMath::Min3(PrintTph * Robots * H * A9Tech::Rate(B, A9Tech::SoilPrinter, 1.25f), B.FeedT, (1.f - X.Printed) * ShellTonnes(Job) + 0.001f);
			B.FeedT -= Lay;
			X.Printed = FMath::Min(1.f, X.Printed + Lay / ShellTonnes(Job));
			if (X.Printed >= 0.9999f) { X.Printed = 1.f; X.State = static_cast<uint8>(EA9BuildState::Shell); BaseLog(B, &Out, FString::Printf(TEXT("%s: %d layers printed, %.0f t of local soil"), Buildings()[Job].Code, ShellLayers(Job), ShellTonnes(Job))); }
		}
		// ---- yapılar
		int32 Rooms = 0;
		for (int32 i = 0; i < N; ++i)
		{
			FA9BaseBuilding& X = B.Buildings[i];
			const FA9BuildingSpec& S = Buildings()[i];
			if (X.State == static_cast<uint8>(EA9BuildState::Unpacking))
			{
				X.Unpacked = FMath::Min(1.f, X.Unpacked + H / UnpackHours * A9Tech::Rate(B, A9Tech::Manipulator, 1.33f) * A9Tech::Rate(B, A9Tech::Modules, 1.5f));
				if (X.Unpacked >= 1.f) { X.State = static_cast<uint8>(X.bCabled || i == static_cast<int32>(EA9Building::Power) ? EA9BuildState::Connected : EA9BuildState::Fitted); BaseLog(B, &Out, FString::Printf(TEXT("%s: equipment in place"), S.Code)); }
			}
			if (X.State != static_cast<uint8>(EA9BuildState::Running)) { continue; }
			X.Condition = FMath::Max(0.3f, X.Condition - (bGarage ? 0.00012f : 0.0002f) * H);
			X.TempC = FMath::FInterpTo(X.TempC, !bPower ? -35.f : (Powered(B, static_cast<EA9Building>(i)) ? 21.f : 6.f), H, 0.25f);
			if (X.TempC < -5.f) { X.Condition = FMath::Max(0.3f, X.Condition - 0.0010f * H); }      // don: contalar ve yağ
			if (S.bPressurised)
			{
				++Rooms;
				const float Leak = X.Fault == static_cast<uint8>(EA9Fault::Leak) ? 0.9f : 0.f;
				if (Leak > 0.f) { X.Integrity = FMath::Max(0.4f, X.Integrity - 0.002f * H); }
				X.PressureKpa -= Leak * H;
				const float Need = FMath::Clamp(WorkKpa - X.PressureKpa, 0.f, 1.2f * H);
				const float Kg = Need * 0.52f;
				if (bPower && B.Oxygen >= Kg) { B.Oxygen -= Kg; X.PressureKpa += Need; }
				X.PressureKpa = FMath::Max(0.f, X.PressureKpa);
			}
		}
		// ---- Dark Horizon donanım denemeleri: yalnız ilgili yapı çalışırken ve elektrik varken ilerler
		auto Try = [&](float& T, float Need, EA9Building Where, const TCHAR* Done) { if (T >= 0.f && T < Need && bPower && Powered(B, Where)) { T += H; if (T >= Need) { BaseLog(B, &Out, Done); } } };
		Try(B.RelayTest, A9Horizon::RelayHours, EA9Building::Comms, TEXT("Relay satellite: test passed"));
		Try(B.ScienceTest, A9Horizon::ScienceHours, EA9Building::Science, TEXT("Far-side science set: test passed"));
		// ---- jeoloji: tarama ve laboratuvar
		TArray<FString> GeoNews;
		A9Geo::Tick(B, H, bPower, GeoNews);
		A9Lab::Tick(B, H, bPower && Powered(B, EA9Building::Science));
		A9Works::Tick(B, H, Plant, GeoNews);      // fazla elektrik: motor oksijeni, metal, blok
		A9Floor::Tick(B, H, bPower && bShop && Powered(B, EA9Building::Storage), GeoNews);
		for (const FString& T : GeoNews) { BaseLog(B, &Out, T); }
		A9Yard::Tick(B, H, Out);                  // Ay yörüngesindeki tersane
		// ---- insan ve üretim
		// Bir kişi günde 0,84 kg oksijen; su büyük ölçüde geri kazanılır (kurgu: 1960'larda bu sistem yoktu).
		const float Crew = static_cast<float>(People(B));
		B.Oxygen = FMath::Max(0.f, B.Oxygen - 0.035f * Crew * H * A9Tech::Rate(B, A9Tech::AirRecovery, 0.7f));
		B.Water = FMath::Max(0.f, B.Water - 0.03f * Crew * H * A9Tech::Rate(B, A9Tech::WaterRecovery, 0.6f));
		B.Food = FMath::Max(0.f, B.Food - Crew * H / 24.f);
		if (bPower && Powered(B, EA9Building::Isru)) { B.Oxygen = FMath::Min(1500.f, B.Oxygen + 0.40f * H * A9Tech::Rate(B, A9Tech::SoilOxygen, 1.4f)); }
		// 9 kW lamba yaklaşık 1,8 kişiyi besler (tahmin: 3 µmol/J, mol ışık başına 0,5 g yenebilir kuru ürün, kişi başına günde 0,62 kg). Kalan yemek Dünya'dan gelir.
		if (bPower && Powered(B, EA9Building::Greenhouse) && B.Water > 5.f) { B.Food = FMath::Min(400.f, B.Food + 0.075f * H * A9Tech::Rate(B, A9Tech::LampPlants, 1.3f)); B.Oxygen = FMath::Min(1500.f, B.Oxygen + 0.06f * H); B.Water = FMath::Min(2000.f, B.Water + 0.06f * H); }
		if (bPower && Powered(B, EA9Building::Science)) { const float G = 0.9f * H * B.Buildings[1].Condition; B.Science += G; B.Budget += G * 0.6f; }
		B.Budget += 0.25f * RunningCount(B) * H;       // işleyen her yapı için destek
		// ---- aşama
		for (int32 Now = Stage(B); B.StagesDone + 1 < Now; )
		{
			++B.StagesDone;
			B.Budget += 40.f;
			BaseLog(B, &Out, FString::Printf(TEXT("%s: complete. Funding +40 M"), StageName(B.StagesDone)));
		}
		A9Tech::Tick(B, H, Out);                  // araştırma ekipleri
		A9Auto::Tick(B, H, Out);                  // otonom ekip ve makineler
		// ---- arıza
		if (Running(B, EA9Building::Power)) { B.ArrayDust = FMath::Min(0.6f, B.ArrayDust + (B.Industry.Works.Slabs >= A9Works::PathSlabs ? 0.0001f : 0.00025f) * A9Tech::Rate(B, A9Tech::DustShield, 0.5f) * H); }
		for (int32 i = 0; i < N; ++i)
		{
			FA9BaseBuilding& X = B.Buildings[i];
			if (X.Fault || !Running(B, static_cast<EA9Building>(i)) || i == static_cast<int32>(EA9Building::Landing)) { continue; }
			const float Was = X.Wear;       // POWER-03 için en son görülen toz
			if (i != static_cast<int32>(EA9Building::Power))
			{
				// Ömür yapıdan yapıya ve onarımdan onarıma değişir; bakımsız donanım, don ve garajsız iş hızlandırır.
				const float Life = 1500.f * (0.75f + 0.5f * FMath::Frac(0.618034f * (i * 7 + B.Repairs * 3 + 1)));
				X.Wear += H / Life * (1.f + 3.f * (1.f - X.Condition)) * (X.TempC < 0.f ? 2.f : 1.f) * (bGarage ? 0.7f : 1.f) * A9Tech::Rate(B, A9Tech::FaultFinder, 0.75f);
			}
			const float Now = WearOf(B, i);
			X.Wear = Now;
			if (Was < WearNotice && Now >= WearNotice) { BaseLog(B, &Out, FString::Printf(TEXT("%s: the %s need service soon"), Buildings()[i].Code, PartName(i))); }
			if (Now >= 1.f)
			{
				const EA9Fault Kind = FaultKind(i);
				X.Fault = static_cast<uint8>(Kind);
				++B.Events;
				if (Kind == EA9Fault::Wear) { X.Condition = FMath::Min(X.Condition, 0.6f); }
				BaseLog(B, &Out, FString::Printf(TEXT("%s: %s"), Buildings()[i].Code, FaultText(static_cast<uint8>(Kind))));
			}
		}
	}
}

EA9Fault A9Base::FaultKind(int32 I)
{
	return I == static_cast<int32>(EA9Building::Power) ? EA9Fault::Dust : (I == static_cast<int32>(EA9Building::Comms) ? EA9Fault::Drift : (Buildings()[I].bPressurised ? EA9Fault::Leak : EA9Fault::Wear));
}

const TCHAR* A9Base::PartName(int32 I)
{
	static const TCHAR* T[] = { TEXT("parts"), TEXT("door seals"), TEXT("solar arrays"), TEXT("dish bearings"), TEXT("drive units") };
	return T[static_cast<int32>(FaultKind(I))];
}

float A9Base::WearOf(const FA9BaseRecord& B, int32 I)
{
	if (!B.Buildings.IsValidIndex(I)) { return 0.f; }
	return I == static_cast<int32>(EA9Building::Power) ? B.ArrayDust / DustFault : B.Buildings[I].Wear;
}

bool A9Base::Service(FA9BaseRecord& B, int32 I, FString& Why)
{
	if (!Running(B, static_cast<EA9Building>(I)) || B.Buildings[I].Fault) { Why = TEXT("Nothing to service"); return false; }
	const bool bDust = I == static_cast<int32>(EA9Building::Power);
	if (!bDust && B.Parts < 0.25f) { Why = TEXT("Needs a quarter of a spare part. Order more from Earth"); return false; }
	if (bDust) { B.ArrayDust = 0.f; } else { B.Parts -= 0.25f; }
	B.Buildings[I].Wear = 0.f;
	B.Buildings[I].Condition = FMath::Min(1.f, B.Buildings[I].Condition + 0.1f);
	Why = FString::Printf(TEXT("%s: %s serviced"), Buildings()[I].Code, PartName(I));
	BaseLog(B, nullptr, Why);
	return true;
}

const TCHAR* A9Base::FaultText(uint8 F)
{
	static const TCHAR* T[] = { TEXT("no fault"), TEXT("air is leaking from the door seal"), TEXT("dust covers the solar arrays"), TEXT("a moonquake moved the dish"), TEXT("a drive unit is worn out") };
	return T[FMath::Min<int32>(F, 4)];
}

const TCHAR* A9Base::StateText(uint8 S)
{
	static const TCHAR* T[] = { TEXT("Not started"), TEXT("Marked out"), TEXT("Printing"), TEXT("Shell ready"), TEXT("Fitting out"), TEXT("Needs cable"), TEXT("Ready for test"), TEXT("Working") };
	return T[FMath::Min<int32>(S, 7)];
}

const TCHAR* A9Base::CargoText(uint8 S)
{
	static const TCHAR* T[] = { TEXT("No flight"), TEXT("Loading on Earth"), TEXT("Launch"), TEXT("On the way to the Moon"), TEXT("In lunar orbit"), TEXT("Landing"), TEXT("Landed, unloading"), TEXT("Unloaded"), TEXT("Lost") };
	return T[FMath::Min<int32>(S, 8)];
}

FString A9Base::NextStep(const FA9BaseRecord& B)
{
	const EA9CargoState F = static_cast<EA9CargoState>(B.Flight.State);
	const bool bFlying = F >= EA9CargoState::Loading && F <= EA9CargoState::Orbit;
	if (F == EA9CargoState::Descent) { return TEXT("A cargo lander is coming down. Watch it, or fly it from the base board"); }
	for (const FA9Crate& C : B.Crates) { if (C.State == static_cast<uint8>(EA9CrateState::Delivered) || (C.State == static_cast<uint8>(EA9CrateState::OnGround) && !B.bRobots)) { return FString::Printf(TEXT("Check in the crate: %s"), Items()[C.Item].Name); } }
	if (F == EA9CargoState::Landed) { return TEXT("The carrier is unloading the lander"); }
	for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (B.Buildings[i].Fault) { return FString::Printf(TEXT("Repair %s: %s"), Buildings()[i].Code, FaultText(B.Buildings[i].Fault)); } }
	for (int32 i = 0; i < B.Buildings.Num(); ++i)
	{
		const EA9BuildState S = static_cast<EA9BuildState>(B.Buildings[i].State);
		const TCHAR* Code = Buildings()[i].Code;
		if (S == EA9BuildState::Connected) { return FString::Printf(TEXT("Test %s at its panel"), Code); }
		if (S == EA9BuildState::Fitted) { return Running(B, EA9Building::Power) ? FString::Printf(TEXT("Run a cable from POWER-03 to %s"), Code) : FString(TEXT("POWER-03 must work before other buildings get a cable")); }
		if (S == EA9BuildState::Shell && CanUnpack(B, i).IsEmpty()) { return FString::Printf(TEXT("Bring the equipment into %s"), Code); }
	}
	if (!B.bRobots) { return bFlying ? TEXT("The robots are on their way. Sleep, or fly a mission until they arrive") : TEXT("Order a Hauler with the construction robots"); }
	for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (B.Buildings[i].State == static_cast<uint8>(EA9BuildState::Shell) && !bFlying) { return FString::Printf(TEXT("%s waits for: %s"), Buildings()[i].Code, Items()[Buildings()[i].Module].Name); } }
	const int32 Job = PrintJob(B);
	if (Job < 0)
	{
		static const int32 Order[] = { 2, 9, 5, 0, 8, 3, 4, 1, 6, 7 };
		for (int32 i : Order) { if (B.Buildings[i].State == 0 && Buildings()[i].Phase <= Phase(B)) { return FString::Printf(TEXT("Choose a place for %s"), Buildings()[i].Code); } }
	}
	if (Phase(B) > 3 && Stage(B) == 5) { return TEXT("All ten buildings work. Build up stores and science for the last stage"); }
	if (Phase(B) > 3) { return TEXT("All ten buildings work. The settlement is yours to look after"); }
	return Job >= 0 ? FString::Printf(TEXT("%s is being printed. Fly a mission, drive or sleep"), Buildings()[Job].Code) : FString(TEXT("Nothing waits for you here. Fly a mission or sleep"));
}

bool A9Base::SelfTest(FString& Out)
{
	FA9BaseRecord B;
	Init(B);
	TArray<FString> Ev;
	const int32 Plan[] = { 2, 9, 5, 0, 8, 3, 4, 1, 6, 7 };
	int32 At_ = 0, Guard = 0;
	double Local = 0.0;
	bool bOk = CanOrder(B, 0, { 0 }).Len() > 0 && CanOrder(B, 2, { 11 }).Len() > 0 && CanStake(B, 2).Len() > 0;   // kurallar gerçekten engelliyor mu
	while (Stage(B) < 6 && ++Guard < 6000)
	{
		Tick(B, 1.f, Ev);
		const EA9CargoState F = static_cast<EA9CargoState>(B.Flight.State);
		if (F == EA9CargoState::Descent) { Touchdown(B, FVector::ZeroVector, 1.4f, 3.f, 1.f); }
		if (F == EA9CargoState::Landed) { for (int32 i = 0; i < B.Crates.Num(); ++i) { if (B.Crates[i].State == 0) { B.Crates[i].State = static_cast<uint8>(EA9CrateState::Delivered); Register(B, B.Crates[i].Id); } } B.Flight.State = static_cast<uint8>(EA9CargoState::Unloaded); }
		// sipariş: sıradaki yapıların parçaları, sığdığı kadar
		if (F == EA9CargoState::None || F == EA9CargoState::Unloaded)
		{
			TArray<int32> Want;
			if (!B.bRobots) { Want.Add(0); }
			for (int32 i : Plan)
			{
				const int32 M = Buildings()[i].Module;
				if (B.Buildings[i].State < static_cast<uint8>(EA9BuildState::Unpacking) && Buildings()[i].Phase <= Phase(B) + 1 && !B.Crates.ContainsByPredicate([M](const FA9Crate& C) { return C.Item == M; })) { Want.Add(M); }
			}
			TArray<int32> Load;
			const int32 V = Running(B, EA9Building::Landing) ? 2 : 1;
			if (B.Parts < 3.f) { Load.Add(14); }
			if (B.Oxygen < 90.f) { Load.Add(12); }
			if (B.Food < 70.f && People(B) > 2) { Load.Add(20); } else if (B.Food < 20.f) { Load.Add(13); }
			if (B.Water < 40.f) { Load.Add(11); }
			const int32 Small = Load.Num();
			for (int32 M : Want) { Load.Add(M); if (!CanOrder(B, V, Load).IsEmpty()) { Load.Pop(); } }
			if (Load.Num() > Small || (Load.Num() > 0 && Want.Num() == 0)) { Order(B, V, Load); }
		}
		if (At_ < N && CanStake(B, Plan[At_]).IsEmpty()) { Stake(B, Plan[At_], FVector::ZeroVector, 0.f); ++At_; }
		for (int32 i = 0; i < N; ++i)
		{
			FString Why;
			if (B.Buildings[i].Fault) { Repair(B, i, Why); }
			if (B.Buildings[i].State == static_cast<uint8>(EA9BuildState::Shell)) { Unpack(B, i); }
			if (B.Buildings[i].State == static_cast<uint8>(EA9BuildState::Fitted) && Running(B, EA9Building::Power)) { B.Buildings[i].bCabled = true; B.Buildings[i].State = static_cast<uint8>(EA9BuildState::Connected); }
			if (B.Buildings[i].State == static_cast<uint8>(EA9BuildState::Connected)) { Commission(B, i); }
		}
		bOk &= B.Budget >= -0.01f && B.Oxygen >= 0.f && B.FeedT >= -0.01f;
	}
	for (int32 i = 0; i < N; ++i) { Local += ShellTonnes(i); }
	// Ay gecesi: tam üs reaktörle ayakta kalır, sıra değişince başka yapı uyanır, ikinci reaktör daha çoğunu açar.
	{
		FA9BaseRecord Nt = B;
		TArray<FString> E;
		for (FA9BaseBuilding& X : Nt.Buildings) { X.Fault = 0; X.Wear = 0.f; X.Condition = 1.f; }
		Nt.ArrayDust = 0.f; Nt.BatteryKwh = 400.f; Nt.Oxygen = 300.f; Nt.Water = 500.f; Nt.Food = 200.f; Nt.Budget = 1000.f;
		Nt.Industry.LabSite = -1; Nt.bSaving = false; Nt.Flight.State = 0;
		int32 Wait = 0;
		auto Mend = [&Nt]() { FString Y; for (int32 i = 0; i < N; ++i) { if (Nt.Buildings[i].Fault) { Nt.Parts = 20.f; Repair(Nt, i, Y); } } };
		while (SunShare(Nt) <= 0.f && ++Wait < 900) { Tick(Nt, 0.5f, E); Nt.Flight.State = 0; Mend(); }      // gece ortasından başlamasın
		while (SunShare(Nt) > 0.f && ++Wait < 1800) { Tick(Nt, 0.5f, E); Nt.Flight.State = 0; Mend(); }
		Nt.BatteryKwh = 400.f; Nt.Oxygen = 300.f; Nt.Water = 500.f; Nt.Food = 200.f;
		const float O0 = Nt.Oxygen;
		int32 Hours = 0; float Low = 400.f; bool bWarm = true, bHeld = true;
		while (SunShare(Nt) <= 0.f && ++Hours < 900)
		{
			Tick(Nt, 0.5f, E);
			Mend();
			Low = FMath::Min(Low, Nt.BatteryKwh);
			bWarm &= Nt.Buildings[0].TempC > 15.f && Nt.Buildings[0].PressureKpa > 30.f;
			bHeld &= Hours < 60 || (Nt.bSaving && Powered(Nt, EA9Building::Habitat) && Powered(Nt, EA9Building::Comms) && !Powered(Nt, EA9Building::Isru));
		}
		const float Breath = O0 - Nt.Oxygen;
		Nt.Hours -= 48.0; Nt.bSaving = true;
		const bool bLab0 = Powered(Nt, EA9Building::Science);
		Nt.Reactors = 1; Nt.NightFirst = 1;
		const bool bGreen = Powered(Nt, EA9Building::Greenhouse);
		Nt.NightFirst = 2;
		const bool bOxy = Powered(Nt, EA9Building::Isru) && PowerUsed(Nt) <= PowerMade(Nt) + 0.01f;
		const bool bNight = Hours > 680 && Hours < 720 && Low > 60.f && bWarm && bHeld && Breath > 25.f && Breath < 60.f && !bLab0 && bGreen && bOxy && People(Nt) == 4;
		if (!bNight) { UE_LOG(LogA9Base, Warning, TEXT("[A9] GECE sınaması: %d yarım saat, akü en az %.0f, ılık %d, tutuldu %d, oksijen %.1f, lab %d sera %d oks %d kişi %d"), Hours, Low, bWarm, bHeld, Breath, bLab0, bGreen, bOxy, People(Nt)); }
		bOk &= bNight;
	}
	// Aşınma: önce belirti, sonra arıza; bakım yapılınca arıza çıkmaz; bakımsız yapı daha çabuk bozulur; yakın iniş toz kaldırır.
	{
		auto Run = [](float Condition, bool bCare, int32& OutNotices)
		{
			FA9BaseRecord W; Init(W);
			for (const EA9Building X : { EA9Building::Power, EA9Building::Habitat }) { FA9BaseBuilding& Y = W.Buildings[static_cast<int32>(X)]; Y.State = static_cast<uint8>(EA9BuildState::Running); Y.PressureKpa = WorkKpa; Y.TempC = 21.f; Y.Condition = Condition; }
			W.Oxygen = 1000.f; W.BatteryKwh = 400.f; W.Parts = 20.f;
			OutNotices = 0;
			for (int32 h = 0; h < 6000; ++h)
			{
				TArray<FString> E; Tick(W, 0.5f, E);
				for (const FString& T : E) { OutNotices += T.Contains(TEXT("HAB-01")) && T.Contains(TEXT("service soon")) ? 1 : 0; }
				if (W.Buildings[0].Fault) { return h; }
				FString Y;
				if (bCare) { for (int32 i = 0; i < N; ++i) { if (Running(W, static_cast<EA9Building>(i)) && WearOf(W, i) >= WearNotice) { Service(W, i, Y); } } }
			}
			return 6000;
		};
		int32 n0 = 0, n1 = 0, n2 = 0;
		const int32 Good = Run(1.f, false, n0), Poor = Run(0.6f, false, n1), Cared = Run(1.f, true, n2);
		FA9BaseRecord D; Init(D); D.Buildings[static_cast<int32>(EA9Building::Power)].State = static_cast<uint8>(EA9BuildState::Running);
		Touchdown(D, FVector(5000.0, 0, 0), 1.f, 0.f, 0.f); const float Near = D.ArrayDust; D.ArrayDust = 0.f;
		Touchdown(D, FVector(40000.0, 0, 0), 1.f, 0.f, 0.f);
		const bool bWear = n0 == 1 && n1 == 1 && Poor < Good && Cared == 6000 && Near > 0.03f && D.ArrayDust == 0.f;
		if (!bWear) { UE_LOG(LogA9Base, Warning, TEXT("[A9] AŞINMA sınaması: iyi %d kötü %d bakımlı %d, belirti %d %d %d, toz %.3f %.3f"), Good, Poor, Cared, n0, n1, n2, Near, D.ArrayDust); }
		bOk &= bWear;
	}
	const double Balance = B.DugT - B.FeedT - Local;       // kazılan = basılan + stok
	bOk &= Phase(B) == 4 && B.StagesDone == 5 && B.Deliveries >= B.Flights - 1 && FMath::Abs(Balance) < 0.5;
	Out = FString::Printf(TEXT("%d / 10 yapı, %.0f gün, %d uçuş, ithal %.1f t, yerel %.0f t, kütle farkı %.2f t, bütçe %.0f, arıza %d onarım %d, teslimat %d, aşama %d"), RunningCount(B), B.Hours / 24.f, B.Flights, B.ImportedKg * 0.001f, Local, Balance, B.Budget, B.Events, B.Repairs, B.Deliveries, B.StagesDone);
	return bOk;
}
