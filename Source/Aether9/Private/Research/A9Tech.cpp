// A9Tech.cpp

#include "Research/A9Tech.h"

#include "Industry/A9Geology.h"
#include "Moonbase/A9BaseSim.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Tech, Log, All);

namespace
{
	constexpr int32 TechLogMax = 24, StartCount = 6;
	constexpr float MissionHours = 720.f;      // iki uçuş arasında programın bir aylık çalışması

	bool IsState(const FA9BaseRecord& B, int32 T, uint8 S) { return B.Tech.State.IsValidIndex(T) && B.Tech.State[T] == S; }

	void TechNote(FA9BaseRecord& B, TArray<FString>* Out, const FString& T)
	{
		B.Tech.Log.Add(FString::Printf(TEXT("DAY %d  %s"), 1 + FMath::FloorToInt32(B.Hours / 24.0), *T));
		while (B.Tech.Log.Num() > TechLogMax) { B.Tech.Log.RemoveAt(0); }
		if (Out) { Out->Add(T); }
		UE_LOG(LogA9Tech, Display, TEXT("[A9] ARASTIRMA %s"), *T);
	}

	/** Eski kayda sonradan eklenen teknolojiler kapalı başlar. */
	void Fit(FA9TechRecord& R)
	{
		while (R.State.Num() < A9Tech::TechCount) { R.State.Add(A9Tech::Closed); }
		while (R.Done.Num() < A9Tech::TechCount) { R.Done.Add(0.f); }
	}
}

const TArray<A9Tech::FTech>& A9Tech::All()
{
	// Tarih bilgileri Documentation/TECHNOLOGY.md içindeki kaynaklardandır. Saat, bilgi ve para oyun değeridir.
	static const TArray<FTech> T = {
		{ TEXT("Chemical rockets"), Propulsion, 1, Machines, 0.f, 0.f, 0.f, {}, NoFind, TEXT("Every crewed flight of the 1960s left Earth on them."), TEXT("Your spacecraft and cargo landers fly on them."), TEXT(""), false },
		{ TEXT("Guidance computer"), Computing, 1, Computers, 0.f, 0.f, 0.f, {}, NoFind, TEXT("The Apollo computer had 2,048 words of memory it could change."), TEXT("The display with verbs and nouns in the cockpit."), TEXT(""), false },
		{ TEXT("Long distance radio"), Communication, 1, Computers, 0.f, 0.f, 0.f, {}, NoFind, TEXT("Three large ground stations around the Earth kept Apollo in contact."), TEXT("Houston, and the radio in your helmet."), TEXT(""), false },
		{ TEXT("Air cleaning canisters"), LifeSupport, 1, Life, 0.f, 0.f, 0.f, {}, NoFind, TEXT("Lithium hydroxide took the carbon dioxide out of the cabin. Each canister worked once."), TEXT("People can live in a cabin for days, not for months."), TEXT(""), false },
		{ TEXT("Fuel cells"), Energy, 1, Machines, 0.f, 0.f, 0.f, {}, NoFind, TEXT("Gemini 5 was the first crewed flight with them, in 1965."), TEXT("Electricity and drinking water from hydrogen and oxygen."), TEXT(""), false },
		{ TEXT("Hand tools and hand drill"), Exploration, 1, Machines, 0.f, 0.f, 0.f, {}, NoFind, TEXT("Hammers, scoops, tongs and core tubes came home with rocks."), TEXT("You collect samples yourself."), TEXT(""), false },

		{ TEXT("Integrated circuits"), Computing, 1, Computers, 72.f, 10.f, 8.f, { GuidanceComputer }, NoFind, TEXT("The Apollo computer was one of the first machines built with them."), TEXT("Smaller and safer computers. Later work is built on it."), TEXT(""), false },
		{ TEXT("Remote manipulator"), Robotics, 1, Machines, 72.f, 10.f, 10.f, { HandTools }, NoFind, TEXT("Surveyor 3 dug trenches on the Moon with a small arm in 1967."), TEXT("Equipment goes into a new building a quarter faster."), TEXT("The arm shakes when it stops. The team makes it slower at the end of each move."), false },
		{ TEXT("Rover driven from Earth"), Exploration, 2, Machines, 96.f, 20.f, 16.f, { Manipulator, Radio }, NoFind, TEXT("Lunokhod 1 was driven from Earth in 1970. It worked for ten months."), TEXT("Construction machines and robots need it."), TEXT("The driver sees the picture seconds late and hits a rock. The team adds a tilt sensor that stops the wheels."), false },
		{ TEXT("Construction machines"), Mining, 2, Machines, 120.f, 30.f, 24.f, { DrivenRover, Circuits }, NoFind, TEXT("Nobody has built with lunar soil yet. In this story it happens decades early."), TEXT("You can order the construction robots. The base can grow."), TEXT("Dust gets into the bearings of the digger. The team changes the seals."), true },
		{ TEXT("Sealed core tubes"), Instruments, 2, Machines, 96.f, 15.f, 10.f, { HandTools }, NoFind, TEXT("Luna 16 brought 101 grams of soil home without a crew in 1970."), TEXT("One spare part makes five core tubes instead of three."), TEXT(""), false },
		{ TEXT("Microprocessor"), Computing, 2, Computers, 168.f, 30.f, 18.f, { Circuits }, NoFind, TEXT("The Intel 4004 of 1971 was the first one on sale."), TEXT("One chip does the work of a cabinet. Almost everything later needs it."), TEXT(""), false },
		{ TEXT("Automatic cargo landing"), Navigation, 2, Computers, 192.f, 35.f, 25.f, { Microprocessor, Radio }, NoFind, TEXT("Surveyor 1 landed on the Moon by itself in 1966."), TEXT("Cargo landers come down while you sleep or fly."), TEXT("The radar takes the edge of a crater for the ground. The team compares two beams."), false },
		{ TEXT("Water from the cabin air"), LifeSupport, 2, Life, 168.f, 25.f, 18.f, { AirCleaner }, NoFind, TEXT("Soviet stations collected water from the cabin air in the 1970s."), TEXT("The crew uses 40% less water."), TEXT(""), false },
		{ TEXT("Exercise on long flights"), Medicine, 2, Life, 168.f, 25.f, 8.f, { AirCleaner }, NoFind, TEXT("Skylab crews trained more on each flight and came home stronger."), TEXT("The crew works 10% faster."), TEXT(""), false },
		{ TEXT("Small mass spectrometer"), Instruments, 2, Life, 192.f, 35.f, 22.f, { SampleTubes }, CoreRead, TEXT("The Viking landers carried one to Mars in 1976."), TEXT("Tests in SCI-02 take a third less time."), TEXT(""), false },

		{ TEXT("Long robot arm"), Robotics, 3, Machines, 480.f, 60.f, 35.f, { Manipulator, Microprocessor }, NoFind, TEXT("The arm of the Space Shuttle flew first in 1981. It was 15 metres long."), TEXT("The carrier robot handles cargo by itself."), TEXT("A joint slips under full load. The team fits a second brake."), false },
		{ TEXT("Air recovery"), LifeSupport, 3, Life, 480.f, 60.f, 30.f, { WaterRecovery }, NightLived, TEXT("Skylab cleaned its air with a filter that could be used again."), TEXT("The crew uses 30% less oxygen."), TEXT(""), false },
		{ TEXT("Long life batteries"), Energy, 3, Machines, 420.f, 50.f, 30.f, { FuelCell }, NightLived, TEXT("The Hubble telescope was launched with nickel-hydrogen batteries in 1990."), TEXT("The base battery holds half as much again."), TEXT(""), false },
		{ TEXT("Station of many modules"), Habitat, 3, Machines, 480.f, 60.f, 40.f, { Builders }, NoFind, TEXT("Mir was put together in orbit from modules, starting in 1986."), TEXT("Equipment goes into buildings a third faster."), TEXT("Two docking rings do not match. The team writes one standard for all."), false },
		{ TEXT("Relay satellites"), Communication, 3, Computers, 420.f, 55.f, 40.f, { Radio, Microprocessor }, NoFind, TEXT("The first NASA relay satellite went up in 1983."), TEXT("Contact with machines that do not see the Earth. Mars needs it."), TEXT(""), false },

		{ TEXT("Machines that see the ground"), Intelligence, 4, Computers, 600.f, 100.f, 45.f, { Microprocessor, DrivenRover }, NoFind, TEXT("Sojourner went around rocks on Mars by itself in 1997."), TEXT("The lunar drone can fly under your control."), TEXT("Long shadows look like holes. The team lets the machine look twice from two places."), false },
		{ TEXT("Self driving"), Navigation, 4, Computers, 720.f, 130.f, 55.f, { TerrainSight }, NoFind, TEXT("The Mars rovers of 2004 chose their own way for part of each drive."), TEXT("The lunar drone looks over the base every day without a pilot."), TEXT("The machine stops for its own shadow. The team teaches it what its shadow looks like."), false },
		{ TEXT("Computer that finds faults"), Intelligence, 4, Computers, 600.f, 110.f, 45.f, { Microprocessor }, LongStay, TEXT("In 1999 a program on Deep Space 1 ran the spacecraft for a short time and dealt with simulated faults."), TEXT("Buildings wear out 25% slower, because small faults are found early."), TEXT(""), false },
		{ TEXT("Planning by computer"), Logistics, 4, Computers, 600.f, 110.f, 40.f, { Microprocessor }, NoFind, TEXT("The observing plan of the Hubble telescope was made with a planning program."), TEXT("You can give the crew a goal: science first, or fill the stores."), TEXT(""), false },
		{ TEXT("Ion engine"), Propulsion, 4, Machines, 720.f, 130.f, 60.f, { FuelCell, Microprocessor }, NoFind, TEXT("Deep Space 1 flew on one in 1998. The thrust was about the weight of a sheet of paper."), TEXT("The shipyard can begin ITV-01."), TEXT("The grid wears away too fast. The team lowers the voltage."), false },

		{ TEXT("Robots that repair robots"), Robotics, 5, Machines, 900.f, 220.f, 80.f, { LongArm, FaultFinder }, NoFind, TEXT("In 2007 one satellite refuelled another and changed a battery, without a crew."), TEXT("A service rover for Mars."), TEXT("It holds a bolt so hard that the thread breaks. The team adds a force limit."), false },
		{ TEXT("Supply without orders"), Logistics, 5, Computers, 720.f, 200.f, 55.f, { Scheduler, AutoLanding }, NoFind, TEXT("European cargo ships docked with the space station by themselves from 2008."), TEXT("Mission control orders parts, air and food before they run out."), TEXT(""), false },
		{ TEXT("Printing with soil"), Mining, 5, Machines, 800.f, 210.f, 70.f, { Builders, Modules }, CoreRead, TEXT("In 2013 a test block of 1.5 tonnes was printed from imitation lunar soil."), TEXT("The printer lays 25% more soil in an hour."), TEXT("Layers printed at noon crack at night. The team prints only while the ground is cool."), false },
		{ TEXT("Oxygen from the ground"), LifeSupport, 5, Life, 800.f, 220.f, 70.f, { AirRecovery, Spectrometer }, CoreRead, TEXT("A box on the Perseverance rover made oxygen from the air of Mars in 2021."), TEXT("ISRU-04 makes 40% more oxygen."), TEXT(""), false },
		{ TEXT("Plants under lamps"), LifeSupport, 5, Life, 720.f, 180.f, 45.f, { WaterRecovery, Exercise }, LongStay, TEXT("The space station crew ate lettuce they had grown themselves in 2015."), TEXT("GREEN-08 grows 30% more food."), TEXT(""), false },
		{ TEXT("Small reactor"), Energy, 5, Machines, 900.f, 240.f, 90.f, { Batteries }, NightLived, TEXT("A small test reactor for space ran for 28 hours in Nevada in 2018."), TEXT("You can order reactors for the long night."), TEXT("The heat pipes start too slowly when cold. The team warms them first."), false },
		{ TEXT("Rotorcraft for thin air"), Exploration, 5, Computers, 900.f, 230.f, 75.f, { SelfDriving, Batteries }, NoFind, TEXT("Ingenuity flew on Mars in April 2021. The air there is about one hundredth as dense as ours."), TEXT("The Mars drone, for you and for the robot site."), TEXT("The blades bend at full speed. The team makes them stiffer and shorter."), false },
		{ TEXT("Surfaces that throw off dust"), Materials, 5, Machines, 720.f, 180.f, 50.f, { Batteries, SampleTubes }, NoFind, TEXT("A dust shield with electric fields was tested on the Moon in 2025."), TEXT("Half as much dust settles on the solar arrays."), TEXT(""), false },
		{ TEXT("Landing on an engine from high speed"), Spacecraft, 5, Machines, 900.f, 250.f, 95.f, { AutoLanding, TerrainSight }, NoFind, TEXT("A rocket stage came back from space and landed upright in 2015. Heavy landings on Mars need the same."), TEXT("You can fly the Mars lander."), TEXT("The gas of the engine pushes the shield to one side. The team fires a ring of engines."), false },

		{ TEXT("Mining machines for Mars"), Mining, 6, Machines, 1200.f, 420.f, 160.f, { Microprocessor, SelfDriving, LongArm, TerrainSight, Batteries, Relays, Builders }, CoreRead, TEXT("Nobody has mined on Mars. The parts of the machine exist, the machine does not."), TEXT("A digger and a hauler start to work on Mars."), TEXT("The digger lifts itself off the ground: it weighs too little on Mars. The team gives it two drums that turn against each other."), true },
		{ TEXT("Water from Martian soil"), LifeSupport, 6, Life, 1100.f, 420.f, 140.f, { MarsMachines, SoilOxygen }, MarsSoil, TEXT("Curiosity found about two percent water in Martian soil. Nobody has collected it."), TEXT("A plant on Mars turns soil into water."), TEXT("Salt blocks the valves. The team washes them with the first water."), true },
		{ TEXT("Machines that work together"), Intelligence, 6, Computers, 1200.f, 450.f, 130.f, { MarsMachines, RobotCare, Scheduler }, MarsSoil, TEXT("Small groups of robots have shared a job in tests. A mine is still ahead of us."), TEXT("The digger and the plant on Mars do 25% more."), TEXT(""), true },
		{ TEXT("A settlement that runs itself"), Logistics, 7, Computers, 1600.f, 800.f, 220.f, { Teamwork, AutoSupply, SoilPrinter, LampPlants }, LongStay, TEXT("This is a goal, not history."), TEXT("You can give the goal to expand: the base orders, places and finishes its own buildings."), TEXT("Two machines wait for each other for a whole day. The team gives every job an owner."), true },
	};
	return T;
}

const TCHAR* A9Tech::BranchName(int32 I)
{
	static const TCHAR* T[] = { TEXT("Spacecraft"), TEXT("Propulsion"), TEXT("Navigation"), TEXT("Computing"), TEXT("Robotics"), TEXT("Artificial intelligence"), TEXT("Communication"), TEXT("Energy"), TEXT("Life support"), TEXT("Exploration"), TEXT("Mining and building"), TEXT("Instruments"), TEXT("Materials"), TEXT("Medicine"), TEXT("Habitats"), TEXT("Logistics") };
	return T[FMath::Clamp(I, 0, BranchCount - 1)];
}

const TCHAR* A9Tech::EraName(int32 E)
{
	static const TCHAR* T[] = { TEXT("THE BEGINNING, 1957 TO 1969"), TEXT("FIRST ROBOTS, 1970S"), TEXT("STATIONS, 1980S"), TEXT("MACHINES THAT SEE, 1990S"), TEXT("ROBOTS AND AUTOMATION, 2000 TO 2029"), TEXT("BETWEEN PLANETS, 2030 TO 2050"), TEXT("AFTER 2050") };
	return T[FMath::Clamp(E, 1, 7) - 1];
}

const TCHAR* A9Tech::TeamName(int32 I)
{
	static const TCHAR* T[] = { TEXT("Machine team"), TEXT("Computer team"), TEXT("Life team") };
	return T[FMath::Clamp(I, 0, TeamCount - 1)];
}

const TCHAR* A9Tech::StateText(uint8 S)
{
	static const TCHAR* T[] = { TEXT("Not started"), TEXT("Research"), TEXT("Prototype waits for you"), TEXT("Test"), TEXT("Correcting a fault"), TEXT("Second test"), TEXT("In use") };
	return T[FMath::Min<int32>(S, 6)];
}

const TCHAR* A9Tech::FindText(int32 F)
{
	switch (F)
	{
	case CoreRead: return TEXT("Read one lunar core completely in SCI-02");
	case NightLived: return TEXT("Live through one lunar night");
	case MarsSoil: return TEXT("Dig 20 tonnes of Martian soil");
	case LongStay: return TEXT("Keep the base alive for 60 days");
	default: return TEXT("");
	}
}

void A9Tech::Begin(FA9BaseRecord& B)
{
	FA9TechRecord& R = B.Tech;
	R = FA9TechRecord();
	Fit(R);
	for (int32 i = 0; i < StartCount; ++i) { R.State[i] = Ready; }
	R.Data = 25.f;
	R.SeenScience = B.Science;
	for (int32 X : { Circuits, Manipulator, WaterRecovery }) { R.State[X] = Research; }      // üç ekip işe başlamış durumda
	TechNote(B, nullptr, TEXT("The program begins with the technology of the 1960s"));
}

bool A9Tech::IsOn(const FA9BaseRecord& B) { return B.Tech.State.Num() > 0; }
bool A9Tech::Has(const FA9BaseRecord& B, int32 T) { return !IsOn(B) || IsState(B, T, Ready); }
float A9Tech::Rate(const FA9BaseRecord& B, int32 T, float Good) { return IsOn(B) && IsState(B, T, Ready) ? Good : 1.f; }
FString A9Tech::Lock(const FA9BaseRecord& B, int32 T) { return Has(B, T) ? FString() : FString::Printf(TEXT("Needs research: %s"), All()[T].Name); }

int32 A9Tech::Era(const FA9BaseRecord& B)
{
	if (!IsOn(B)) { return 6; }
	// Bir çağ, tekniğinin yarısı kullanıma girince geride kalır.
	for (int32 E = 1; E < 7; ++E)
	{
		int32 Have = 0, Of = 0;
		for (int32 i = 0; i < TechCount; ++i) { if (All()[i].Era == E + 1) { ++Of; Have += Has(B, i) ? 1 : 0; } }
		if (Have * 2 < Of || Of == 0) { return E; }
	}
	return 7;
}

int32 A9Tech::Project(const FA9BaseRecord& B, int32 Team)
{
	for (int32 i = 0; i < B.Tech.State.Num() && i < TechCount; ++i) { if (All()[i].Team == Team && B.Tech.State[i] > Closed && B.Tech.State[i] < Ready) { return i; } }
	return -1;
}

float A9Tech::Speed(const FA9BaseRecord& B, int32 Team)
{
	// Üsteki uzman kendi dalındaki ekibe yerinde deneme yapar; laboratuvar herkese yarar.
	const EA9Building Home[3] = { EA9Building::Garage, EA9Building::Comms, EA9Building::Medical };
	return 1.f + (A9Base::Running(B, Home[FMath::Clamp(Team, 0, 2)]) ? 0.25f : 0.f) + (A9Base::Running(B, EA9Building::Science) ? 0.25f : 0.f);
}

float A9Tech::HoursFor(const FA9BaseRecord& B, int32 T)
{
	const float H = All()[T].Hours;
	switch (B.Tech.State.IsValidIndex(T) ? B.Tech.State[T] : 0) { case Testing: return H * 0.20f; case Fixing: return H * 0.15f; case Retest: return H * 0.10f; default: return H; }
}

FString A9Tech::CanStart(const FA9BaseRecord& B, int32 T)
{
	if (!IsOn(B) || !B.Tech.State.IsValidIndex(T)) { return TEXT("Already in use"); }
	const FTech& X = All()[T];
	if (B.Tech.State[T] == Ready) { return TEXT("Already in use"); }
	if (B.Tech.State[T] != Closed) { return StateText(B.Tech.State[T]); }
	for (int32 N : X.Needs) { if (!Has(B, N)) { return FString::Printf(TEXT("Needs research: %s"), All()[N].Name); } }
	if (X.Find && !(B.Tech.Finds & X.Find)) { return FString::Printf(TEXT("Needs a discovery: %s"), FindText(X.Find)); }
	if (Project(B, X.Team) >= 0) { return TEXT("The team is busy with another project"); }
	if (B.Tech.Data < X.Data) { return FString::Printf(TEXT("Needs %.0f more data"), X.Data - B.Tech.Data); }
	return FString();
}

bool A9Tech::Start(FA9BaseRecord& B, int32 T)
{
	if (!CanStart(B, T).IsEmpty()) { return false; }
	B.Tech.Data -= All()[T].Data;
	B.Tech.State[T] = Research;
	B.Tech.Done[T] = 0.f;
	TechNote(B, nullptr, FString::Printf(TEXT("%s begins: %s"), TeamName(All()[T].Team), All()[T].Name));
	return true;
}

FString A9Tech::CanApprove(const FA9BaseRecord& B, int32 T)
{
	if (!IsState(B, T, Waiting)) { return TEXT("No prototype yet"); }
	return B.Budget < All()[T].Cost ? FString::Printf(TEXT("%.0f M over budget"), All()[T].Cost - B.Budget) : FString();
}

bool A9Tech::Approve(FA9BaseRecord& B, int32 T)
{
	if (!CanApprove(B, T).IsEmpty()) { return false; }
	B.Budget -= All()[T].Cost;
	B.Tech.State[T] = Testing;
	B.Tech.Done[T] = 0.f;
	TechNote(B, nullptr, FString::Printf(TEXT("Prototype approved: %s, %.0f M"), All()[T].Name, All()[T].Cost));
	return true;
}

int32 A9Tech::Advice(const FA9BaseRecord& B, int32 Team)
{
	// Önce oyuncunun dalı, sonra en çok kapıyı açan, sonra en ucuz.
	int32 Best = -1;
	float Top = -1.f;
	for (int32 i = 0; i < TechCount; ++i)
	{
		const FTech& X = All()[i];
		if (X.Team != Team || !IsState(B, i, Closed)) { continue; }
		const FString Why = CanStart(B, i);
		if (!Why.IsEmpty() && !Why.StartsWith(TEXT("Needs ")) ) { continue; }
		bool bOpen = !X.Find || (B.Tech.Finds & X.Find);
		for (int32 N : X.Needs) { bOpen &= Has(B, N); }
		if (!bOpen) { continue; }
		int32 Opens = 0;
		for (const FTech& Y : All()) { Opens += Y.Needs.Contains(i) ? 1 : 0; }
		const float V = (X.Branch == B.Tech.Priority ? 100.f : 0.f) + Opens * 3.f + 10.f / X.Era;
		if (V > Top) { Top = V; Best = i; }
	}
	return Best;
}

void A9Tech::OnMission(FA9BaseRecord& B, const FString& Id, int32 Grade, TArray<FString>& Out)
{
	if (!IsOn(B) || Grade <= 0) { return; }
	Fit(B.Tech);
	const int32 Was = B.Tech.Paid.FindRef(Id), New = FMath::Max(0, FMath::Min(Grade, 3) - Was);
	if (New > 0)
	{
		B.Tech.Paid.Add(Id, static_cast<uint8>(FMath::Min(Grade, 3)));
		const float D = 12.f * New;
		B.Tech.Data += D;
		TechNote(B, &Out, FString::Printf(TEXT("The flight brought %.0f data for the research teams"), D));
	}
	Tick(B, MissionHours, Out);      // iki uçuş arasında program çalışır; üs saati ilerlemez
}

void A9Tech::Tick(FA9BaseRecord& B, float Hours, TArray<FString>& Out)
{
	if (!IsOn(B) || Hours <= 0.f) { return; }
	FA9TechRecord& R = B.Tech;
	Fit(R);
	// ---- bilgi: üssün bilimi
	if (B.Science > R.SeenScience) { R.Data += (B.Science - R.SeenScience) * 0.25f; }
	R.SeenScience = B.Science;
	// ---- keşifler: gerçekten olmuş olaylardan
	auto Found = [&](int32 F, bool bNow, const TCHAR* T) { if (bNow && !(R.Finds & F)) { R.Finds |= F; R.Data += 20.f; TechNote(B, &Out, FString::Printf(TEXT("Discovery: %s"), T)); } };
	Found(CoreRead, B.Industry.Sites.ContainsByPredicate([](const FA9GeoSite& S) { return (S.Steps & A9Geo::Mass) != 0; }), TEXT("a lunar core has told us everything it can"));
	Found(NightLived, B.Hours > 720.0 && !B.bDark && A9Base::Running(B, EA9Building::Habitat), TEXT("we know what a lunar night does to machines"));
	Found(MarsSoil, B.Auto.Mars.DugT >= 20.f, TEXT("the first 20 tonnes of Martian soil"));
	Found(LongStay, B.Hours > 1440.0 && A9Base::Running(B, EA9Building::Habitat), TEXT("people have lived here for 60 days"));
	// ---- projeler
	for (int32 Team = 0; Team < TeamCount; ++Team)
	{
		float Left = Hours * Speed(B, Team);
		for (int32 Guard = 0; Left > 0.f && Guard < 6; ++Guard)
		{
			const int32 I = Project(B, Team);
			if (I < 0 || R.State[I] == Waiting) { break; }
			const float Need = HoursFor(B, I) - R.Done[I], Use = FMath::Min(Left, Need);
			R.Done[I] += Use;
			Left -= Use;
			if (R.Done[I] < HoursFor(B, I) - 1.0e-3f) { break; }
			const FTech& X = All()[I];
			R.Done[I] = 0.f;
			switch (R.State[I])
			{
			case Research: R.State[I] = Waiting; TechNote(B, &Out, FString::Printf(TEXT("Research completed: %s. The prototype waits for your approval"), X.Name)); break;
			case Testing:
				if (X.Flaw[0]) { R.State[I] = Fixing; TechNote(B, &Out, FString::Printf(TEXT("%s, first test: %s"), X.Name, X.Flaw)); break; }
				[[fallthrough]];
			case Retest: R.State[I] = Ready; TechNote(B, &Out, FString::Printf(TEXT("New technology: %s. %s"), X.Name, X.Gives)); break;
			case Fixing: R.State[I] = Retest; break;
			default: break;
			}
		}
	}
	// ---- boş kalan ekip on günde bir öneri getirir; kendi başlamaz
	if (B.Hours - R.AskedAt > 240.0)
	{
		for (int32 Team = 0; Team < TeamCount; ++Team)
		{
			const int32 A = Project(B, Team) < 0 ? Advice(B, Team) : -1;
			if (A >= 0) { R.AskedAt = B.Hours; TechNote(B, &Out, FString::Printf(TEXT("%s has no project. It suggests: %s"), TeamName(Team), All()[A].Name)); break; }
		}
	}
}

bool A9Tech::SelfTest(FString& Out)
{
	const TArray<FTech>& T = All();
	bool bOk = T.Num() == TechCount;
	int32 Branches = 0, Eras = 0;
	for (int32 i = 0; i < T.Num() && bOk; ++i)
	{
		Branches |= 1 << T[i].Branch; Eras |= 1 << T[i].Era;
		bOk &= FCString::Strlen(T[i].Name) > 3 && FCString::Strlen(T[i].History) > 10 && FCString::Strlen(T[i].Gives) > 10 && (i < StartCount || (T[i].Needs.Num() > 0 && T[i].Hours > 0.f && T[i].Data > 0.f && T[i].Cost > 0.f));
		for (int32 N : T[i].Needs) { bOk &= N < i && T[N].Era <= T[i].Era; }      // döngü yok, geleceğe bağlı değil
	}
	bOk &= Branches == (1 << BranchCount) - 1 && Eras == 0xFE;
	const bool bTree = bOk;
	// Eski kayıt: hiçbir şey kapanmaz, denge değişmez.
	FA9BaseRecord Old;
	A9Base::Init(Old);
	bOk &= !IsOn(Old) && Has(Old, Settlement) && Lock(Old, Builders).IsEmpty() && Rate(Old, SoilPrinter, 1.25f) == 1.f;
	// Yeni kariyer: robot, drone, Mars ve hedefler kapalı; para tek başına yetmez.
	FA9BaseRecord B;
	A9Base::Init(B);
	B.bFounded = true;
	Begin(B);
	B.Budget = 100000.f;
	B.Tech.Data = 100000.f;
	for (int32 X : { Builders, LongArm, SelfDriving, Rotorcraft, MarsMachines, Settlement, SmallReactor, Scheduler }) { bOk &= !Has(B, X) && !CanStart(B, X).IsEmpty(); }
	bOk &= Era(B) == 1;
	const bool bShut = bOk;
	// Oyuncunun yerine geçen: önerileri başlatır, örnekleri onaylar. Keşifler kayıttan gelir.
	int32 Flaws = 0, H = 0;
	TArray<FString> E;
	for (; H < 24 * 1500 && !Has(B, Settlement); H += 12)
	{
		B.Hours += 12.0;
		if (B.Hours > 400.0) { B.Buildings[0].State = static_cast<uint8>(EA9BuildState::Running); }
		if (B.Hours > 900.0 && B.Industry.Sites.Num() == 0) { B.Industry.Sites.AddDefaulted_GetRef().Steps = A9Geo::Mass; }
		if (Has(B, MarsMachines)) { B.Auto.Mars.DugT += 1.f; }
		for (int32 q = 0; q < TeamCount; ++q)
		{
			const int32 P = Project(B, q);
			if (P >= 0) { Approve(B, P); }
			else { const int32 A = Advice(B, q); if (A >= 0) { Start(B, A); } }
		}
		E.Reset();
		Tick(B, 12.f, E);
		for (const FString& X : E) { Flaws += X.Contains(TEXT("first test")) ? 1 : 0; }
	}
	int32 Have = 0;
	for (int32 i = 0; i < TechCount; ++i) { Have += Has(B, i) ? 1 : 0; }
	bOk &= Has(B, Settlement) && Flaws >= 8 && Era(B) >= 6 && B.Tech.Finds == 15;
	const bool bRun = bOk;
	// Uçuş bir kez öder, ama program her uçuşta çalışır. Onaysız örnek ilerlemez.
	FA9BaseRecord M;
	A9Base::Init(M);
	Begin(M);
	const float D0 = M.Tech.Data;
	E.Reset();
	OnMission(M, TEXT("Descent"), 2, E);
	const float D1 = M.Tech.Data;
	OnMission(M, TEXT("Descent"), 2, E);
	const bool bPaid = FMath::IsNearlyEqual(D1 - D0, 24.f, 0.01f) && FMath::IsNearlyEqual(M.Tech.Data, D1, 0.01f) && M.Tech.State[Circuits] == Waiting;
	OnMission(M, TEXT("Descent"), 2, E);
	bOk &= bPaid && M.Tech.State[Circuits] == Waiting && Approve(M, Circuits);
	OnMission(M, TEXT("Descent"), 1, E);
	bOk &= Has(M, Circuits);
	Out = FString::Printf(TEXT("%d teknoloji, 16 dal, 7 çağ; ağaç %d, 1960 kapalı %d, bütün yol %d: %d gün, %d kullanımda, %d deneme kusuru; uçuş %d"), T.Num(), bTree, bShut, bRun, H / 24, Have, Flaws, bPaid);
	return bOk;
}
