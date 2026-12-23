// A9Career.cpp

#include "Career/A9Career.h"

#include "HAL/IConsoleManager.h"
#include "Industry/A9Geology.h"
#include "Living/A9LunarMemory.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9MissionProgram.h"
#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Operations.h"
#include "Save/A9SaveStore.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Career, Log, All);

namespace
{
	using FF = FA9CareerFacts;
	using FN = TArray<FA9CareerNeed>;
	void Need(FN& L, const FString& T, float Have, float Want, const TCHAR* Unit = TEXT("")) { FA9CareerNeed& N = L.AddDefaulted_GetRef(); N.Text = T; N.Have = Have; N.Need = Want; N.Unit = Unit; }
	void Paper(const FF& F, FN& L, int32 P) { Need(L, FString(TEXT("Written paper: ")) + A9Career::Papers()[P].Name, F.Papers & (1 << P) ? 1.f : 0.f, 1.f); L.Last().Paper = P; }
	void Held(const FF& F, FN& L, const TCHAR* Id) { const int32 I = A9Career::Find(Id); Need(L, FString(TEXT("Certificate: ")) + (I >= 0 ? A9Career::Items()[I].Name : Id), F.Held.Contains(Id) ? 1.f : 0.f, 1.f); }
	void Flown(const FF& F, FN& L, const TCHAR* Id, int32 Grade = 1)
	{
		const int32 I = UA9MissionProgram::Find(Id);
		const FString Name = I >= 0 ? UA9MissionProgram::All()[I].Title : Id;
		const uint8* B = F.Best.Find(Id);
		Need(L, Grade > 1 ? FString::Printf(TEXT("Mission: %s, graded %s"), *Name, UA9MissionProgram::GradeName(Grade)) : FString(TEXT("Mission: ")) + Name, B ? *B : 0.f, static_cast<float>(Grade));
	}
	void Qual(const FF& F, FN& L, const TCHAR* Id, const TCHAR* Text) { Need(L, Text, F.Quals.Contains(Id) ? 1.f : 0.f, 1.f); }
	float Hours(const FF& F) { return (F.Stat(TEXT("FlightSec")) + F.Stat(TEXT("EvaSec"))) / 3600.f; }
	int32 Different(const FF& F) { int32 N = 0; for (const TPair<FString, uint8>& P : F.Best) { N += P.Value > 0 ? 1 : 0; } return N; }

	constexpr EA9CareerKind KC = EA9CareerKind::Certificate, KM = EA9CareerKind::Medal, KP = EA9CareerKind::Patch;
	constexpr EA9Branch BF = EA9Branch::Flight, BA = EA9Branch::Astronaut, BL = EA9Branch::Lunar, BE = EA9Branch::Engineering, BM = EA9Branch::Mars;

	/** Her görevin arması, yalnız o görev başarıyla bitince. */
	template <int32 I> void PatchNeed(const FF& F, FN& L);
	struct FPatchArt { const TCHAR* Mission; int32 Cell; EA9Branch Branch; };
	const FPatchArt PatchArt[] = {
		{ TEXT("Expedition"), 0, BF }, { TEXT("MoonHome"), 1, BF }, { TEXT("PowerUp"), 2, BA }, { TEXT("Descent"), 3, BF }, { TEXT("Approach"), 4, BF }, { TEXT("Return"), 5, BF }, { TEXT("Station"), 6, BA },
		{ TEXT("DarkHorizon"), 7, BL }, { TEXT("Pinpoint"), 8, BF }, { TEXT("ShortTanks"), 9, BF }, { TEXT("RadarOut"), 10, BF }, { TEXT("Steep"), 11, BF }, { TEXT("Shallow"), 12, BF }, { TEXT("TwoMains"), 13, BF },
		{ TEXT("CFirstOrbit"), 14, BF }, { TEXT("CReturn"), 15, BF }, { TEXT("CSteep"), 16, BF }, { TEXT("CDocking"), 17, BF }, { TEXT("CEmergency"), 18, BF }, { TEXT("CSoft"), 19, BF }, { TEXT("CFarSide"), 20, BF },
		{ TEXT("CRehearsal"), 21, BF }, { TEXT("CLanding"), 22, BF } };
	template <int32 I> void PatchNeed(const FF& F, FN& L) { Flown(F, L, PatchArt[I].Mission); }
	template <int32... Is> void AddPatches(TArray<FA9CareerItem>& L, TIntegerSequence<int32, Is...>)
	{
		void (*Fn[])(const FF&, FN&) = { &PatchNeed<Is>... };
		for (int32 k = 0; k < static_cast<int32>(UE_ARRAY_COUNT(PatchArt)); ++k)
		{
			const int32 M = UA9MissionProgram::Find(PatchArt[k].Mission);
			if (M < 0) { continue; }
			// Arma kimliği görev kimliğinden türer: "P_" öneki belgelerle karışmasın.
			static TMap<int32, FString> Names;
			const FString& Id = Names.Add(k, FString(TEXT("P_")) + PatchArt[k].Mission);
			L.Add({ *Id, KP, PatchArt[k].Branch, PatchArt[k].Cell, UA9MissionProgram::All()[M].Title, UA9MissionProgram::All()[M].Objective, TEXT(""), Fn[k] });
		}
	}

	bool bFull = false;      // yalnız test: her koşul tutuyormuş gibi

	FAutoConsoleCommand CmdCareer(TEXT("a9.Kariyer"), TEXT("durum | ad <metin> | imzala | kagit <n> | doldur (yalniz test kaydi)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			FA9CareerFile* F = A9Career::File();
			if (!F) { return; }
			if (A9Save::IsTest())
			{
				if (A == TEXT("doldur")) { bFull = true; for (int32 k = 0; k < 6; ++k) { A9Career::Refresh(); for (const FA9CareerItem& X : A9Career::Items()) { A9Career::Sign(X.Id); } } bFull = false; }
				else if (A == TEXT("ad") && Args.Num() > 1) { F->Name = Args[1]; for (int32 k = 2; k < Args.Num(); ++k) { F->Name += TEXT(" ") + Args[k]; } A9Career::Changed(); }
				else if (A == TEXT("sifirla")) { if (UA9FlightLogSave* S = Cast<UA9FlightLogSave>(A9Save::Get(EA9SaveCat::Career))) { S->File = FA9CareerFile(); S->Entries.Reset(); S->Best.Reset(); S->Qualifications.Reset(); S->Stats.Reset(); A9Career::Changed(); } return; }
				else if (A == TEXT("imzala")) { A9Career::Refresh(); for (const FA9CareerItem& X : A9Career::Items()) { A9Career::Sign(X.Id); } }
				else if (A == TEXT("kagit") && Args.Num() > 1) { A9Career::PassPaper(FCString::Atoi(*Args[1])); }
			}
			A9Career::Refresh();
			FString W;
			for (int32 k = 0; k < A9Career::Slots; ++k) { W += FString::Printf(TEXT(" %d=%s"), k, *A9Career::WornAt(k)); }
			UE_LOG(LogA9Career, Display, TEXT("[A9] KARIYER ad='%s' unvan='%s' belge %d madalya %d arma %d imza bekleyen %d sinav %d | ucus %.0f sn yuzey %.0f sn | tulum%s"), *F->Name, *A9Career::Title(), A9Career::CountHeld(KC), A9Career::CountHeld(KM), A9Career::CountHeld(KP),
				A9Career::Unsigned(), F->Papers, A9FlightLog::GetStat(TEXT("FlightSec")), A9FlightLog::GetStat(TEXT("EvaSec")), *W);
		}));
}

FA9CareerFacts FA9CareerFacts::Gather()
{
	FA9CareerFacts F;
	const UA9FlightLogSave* S = Cast<UA9FlightLogSave>(A9Save::Get(EA9SaveCat::Career));
	if (!S) { return F; }
	F.Best = S->Best;
	F.Quals.Append(S->Qualifications);
	F.Stats = S->Stats;
	F.Papers = S->File.Papers;
	for (const FA9CareerStamp& X : S->File.Stamps) { if (X.bSigned) { F.Held.Add(X.Id); } }
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	const FA9BaseRecord& B = M.Base;
	F.Buildings = A9Base::RunningCount(B);
	F.Deliveries = B.Deliveries;
	F.Repairs = B.Repairs;
	for (const FA9GeoSite& X : B.Industry.Sites) { F.Cores += X.Steps & A9Geo::InLab ? 1 : 0; }
	F.GeoMissions = FMath::CountBits(static_cast<uint64>(B.Industry.Missions));
	F.WorksMissions = FMath::CountBits(static_cast<uint64>(B.Industry.Works.Missions));
	F.Frames = B.Industry.Works.Frames;
	F.Plans = A9Ops::DoneCount(B);
	for (const uint8 G : B.Ops.BestFd) { F.HardPlans += G > 0 ? 1 : 0; }
	for (int32 k = 6; k < 8; ++k) { F.MarsPlans += A9Ops::Best(B, k) > 0 ? 1 : 0; }
	F.LoxKg = B.LoxKg;
	F.PumpedKg = M.Station.PumpedKg;
	F.FindCount = A9LunarMemory::Finds().Num();
	F.Finds = A9LunarMemory::FoundCount();
	return F;
}

const TArray<FA9CareerItem>& A9Career::Items()
{
	static TArray<FA9CareerItem> L;
	static bool bBuilt = false;
	if (bBuilt) { return L; }
	bBuilt = true;
	const TCHAR* Fiction = TEXT("");
	// ---- A. Uçuş: adları gerçek lisanslardan gelir, sınavları bu oyunun uçuşlarıdır.
	L.Add({ TEXT("Student"), KC, BF, 0, TEXT("Student Pilot"), TEXT("may train in the program's vehicles with guidance"), TEXT("In the United States today a student pilot must be 16 and hold a medical certificate to fly alone."),
		[](const FF& F, FN& N) { Paper(F, N, 0); } });
	L.Add({ TEXT("Private"), KC, BF, 1, TEXT("Private Pilot"), TEXT("may fly a landing craft without an instructor"), TEXT("The real licence needs at least 40 flight hours in an aircraft and a flight test."),
		[](const FF& F, FN& N) { Held(F, N, TEXT("Student")); Need(N, TEXT("Safe Moon landings"), F.Stat(TEXT("Landings")), 3.f); Need(N, TEXT("Flight time"), F.Stat(TEXT("FlightSec")) / 60.f, 30.f, TEXT("min")); } });
	L.Add({ TEXT("Instrument"), KC, BF, 2, TEXT("Instrument Rating"), TEXT("may land when the view or the radar is lost"), TEXT("The real rating needs 40 hours of instrument flying, part of it in a simulator."),
		[](const FF& F, FN& N) { Held(F, N, TEXT("Private")); Paper(F, N, 1); Flown(F, N, TEXT("RadarOut")); } });
	L.Add({ TEXT("Commercial"), KC, BF, 3, TEXT("Commercial Pilot"), TEXT("may carry crew and paid cargo"), TEXT("The real licence usually needs 250 flight hours."),
		[](const FF& F, FN& N) { Held(F, N, TEXT("Instrument")); Need(N, TEXT("Flight time"), F.Stat(TEXT("FlightSec")) / 3600.f, 2.f, TEXT("h")); Flown(F, N, TEXT("Pinpoint")); Flown(F, N, TEXT("ShortTanks")); } });
	L.Add({ TEXT("Advanced"), KC, BF, 4, TEXT("Advanced Flight Operations"), TEXT("may fly at the edge of the flight envelope"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("Commercial")); Qual(F, N, TEXT("HandsOn"), TEXT("Land safely without assistance")); Qual(F, N, TEXT("EdgeOfAir"), TEXT("Complete Steep and Shallow Corridor")); Need(N, TEXT("Flight time"), F.Stat(TEXT("FlightSec")) / 3600.f, 5.f, TEXT("h")); } });
	L.Add({ TEXT("Spacecraft"), KC, BF, 5, TEXT("Spacecraft Pilot"), TEXT("may command a ship from launch to docking"), Fiction,
		[](const FF& F, FN& N) { Paper(F, N, 4); Qual(F, N, TEXT("Orbit"), TEXT("Fly a rocket from the pad to orbit")); Need(N, TEXT("Dockings"), F.Stat(TEXT("Dockings")), 1.f); Qual(F, N, TEXT("PowerUp"), TEXT("Power up a dark cockpit by hand")); } });
	// ---- B. Astronot
	L.Add({ TEXT("Candidate"), KC, BA, 6, TEXT("Astronaut Candidate"), TEXT("has been accepted into astronaut training"), Fiction,
		[](const FF& F, FN& N) { Paper(F, N, 2); Qual(F, N, TEXT("PowerUp"), TEXT("Power up a dark cockpit by hand")); } });
	L.Add({ TEXT("EvaQual"), KC, BA, 7, TEXT("EVA Qualified"), TEXT("may work outside in a pressure suit"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("Candidate")); Paper(F, N, 3); Need(N, TEXT("Time on the surface"), F.Stat(TEXT("EvaSec")) / 60.f, 30.f, TEXT("min")); } });
	L.Add({ TEXT("Specialist"), KC, BA, 8, TEXT("Mission Specialist"), TEXT("may lead scientific work on a mission"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("EvaQual")); Need(N, TEXT("Drill cores or samples in the laboratory"), FMath::Max(static_cast<float>(F.Cores), F.Stat(TEXT("Samples"))), 3.f); Need(N, TEXT("Flight plans filed at OPS-01"), F.Plans, 1.f); } });
	L.Add({ TEXT("FlightReady"), KC, BA, 9, TEXT("Flight-Ready Astronaut"), TEXT("may be assigned to any crew"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("Specialist")); Need(N, TEXT("Certificate: Spacecraft Pilot or Flight Planner"), F.Held.Contains(TEXT("Spacecraft")) || F.Held.Contains(TEXT("Planner")) ? 1.f : 0.f, 1.f); Flown(F, N, TEXT("CEmergency")); } });
	L.Add({ TEXT("Veteran"), KC, BA, 10, TEXT("Veteran Astronaut"), TEXT("may command an expedition and train others"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("FlightReady")); Need(N, TEXT("Different missions completed"), Different(F), 10.f); Need(N, TEXT("Splashdowns"), F.Stat(TEXT("Splashdowns")), 3.f); Need(N, TEXT("Time in flight and on the surface"), Hours(F), 8.f, TEXT("h")); } });
	// ---- C. Ay
	L.Add({ TEXT("SiteEngineer"), KC, BL, 11, TEXT("Lunar Site Engineer"), TEXT("may direct building work on the Moon"), Fiction,
		[](const FF& F, FN& N) { Need(N, TEXT("Buildings in service"), F.Buildings, 3.f); Need(N, TEXT("Complete cargo deliveries"), F.Deliveries, 1.f); } });
	L.Add({ TEXT("FieldGeologist"), KC, BL, 12, TEXT("Lunar Field Geologist"), TEXT("may choose sites for mining"), Fiction,
		[](const FF& F, FN& N) { Need(N, TEXT("Geology missions completed"), F.GeoMissions, 4.f); } });
	L.Add({ TEXT("BaseChief"), KC, BL, 13, TEXT("Moonbase Chief"), TEXT("holds responsibility for everyone at the base"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("SiteEngineer")); Need(N, TEXT("Buildings in service"), F.Buildings, 10.f); Need(N, TEXT("Repairs"), F.Repairs, 3.f); } });
	// ---- D. Mühendislik ve görev merkezi: pilot belgesi istemez
	L.Add({ TEXT("Planner"), KC, BE, 14, TEXT("Flight Planner"), TEXT("may sign flight plans at OPS-01"), Fiction,
		[](const FF& F, FN& N) { Need(N, TEXT("Different flight plans filed"), F.Plans, 3.f); } });
	L.Add({ TEXT("Metallurgist"), KC, BE, 15, TEXT("Lunar Process Engineer"), TEXT("may run the processing plant"), Fiction,
		[](const FF& F, FN& N) { Need(N, TEXT("Processing missions completed"), F.WorksMissions, 4.f); } });
	L.Add({ TEXT("Dynamics"), KC, BE, 16, TEXT("Flight Dynamics Officer"), TEXT("may calculate a flight without the computer's help"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("Planner")); Paper(F, N, 4); Need(N, TEXT("Plans solved in Flight Dynamics mode"), F.HardPlans, 4.f); } });
	L.Add({ TEXT("Director"), KC, BE, 17, TEXT("Flight Director"), TEXT("has the final word in mission control"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("Dynamics")); Paper(F, N, 2); Need(N, TEXT("Different flight plans filed"), F.Plans, 8.f); } });
	// ---- E. Mars: bugün yapılabilenler
	L.Add({ TEXT("MarsPlanner"), KC, BM, 18, TEXT("Mars Mission Planner"), TEXT("may plan departures to Mars"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("Planner")); Need(N, TEXT("Mars plans filed: transfer window, supply network"), F.MarsPlans, 2.f); } });
	L.Add({ TEXT("MarsLogistics"), KC, BM, 19, TEXT("Mars Logistics Officer"), TEXT("may supply a ship to Mars from the Moon"), Fiction,
		[](const FF& F, FN& N) { Held(F, N, TEXT("MarsPlanner")); Need(N, TEXT("Lunar oxygen for engines"), F.LoxKg, 500.f, TEXT("kg")); Need(N, TEXT("Fuel pumped at Meridian Station"), F.PumpedKg, 2000.f, TEXT("kg")); Need(N, TEXT("Solar panels built on the Moon"), F.Frames, 1.f); } });
	// ---- Madalyalar
	L.Add({ TEXT("Safety"), KM, BF, 20, TEXT("Flight Safety Medal"), TEXT("for ten safe flights in a row"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Safe landings and returns in a row"), F.Stat(TEXT("SafeRowBest")), 10.f); } });
	L.Add({ TEXT("Service"), KM, BF, 21, TEXT("Distinguished Mission Service"), TEXT("for a complete expedition flown without fault"), Fiction, [](const FF& F, FN& N) { Flown(F, N, TEXT("Expedition"), 3); } });
	L.Add({ TEXT("LunarMedal"), KM, BL, 22, TEXT("Lunar Exploration Medal"), TEXT("for finding every lost machine on the plain"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Old signals found"), F.Finds, static_cast<float>(F.FindCount)); Need(N, TEXT("Safe Moon landings"), F.Stat(TEXT("Landings")), 12.f); } });
	L.Add({ TEXT("EvaMedal"), KM, BA, 23, TEXT("EVA Excellence"), TEXT("for long and careful work outside"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Time on the surface"), F.Stat(TEXT("EvaSec")) / 3600.f, 5.f, TEXT("h")); Qual(F, N, TEXT("Geologist"), TEXT("Bring home all five samples and run both experiments")); } });
	L.Add({ TEXT("Discovery"), KM, BL, 24, TEXT("Scientific Discovery Award"), TEXT("for what was learned on the far side"), Fiction, [](const FF& F, FN& N) { Flown(F, N, TEXT("DarkHorizon"), 3); Held(F, N, TEXT("FieldGeologist")); } });
	L.Add({ TEXT("Founder"), KM, BL, 25, TEXT("Lunar Base Founder"), TEXT("for the first permanent settlement on another world"), Fiction, [](const FF& F, FN& N) { Held(F, N, TEXT("BaseChief")); Held(F, N, TEXT("Metallurgist")); } });
	// ---- Armalar
	AddPatches(L, TMakeIntegerSequence<int32, UE_ARRAY_COUNT(PatchArt)>());
	L.Add({ TEXT("P_Base1"), KP, BL, 23, TEXT("First Shelter"), TEXT("Three buildings of the moonbase in service"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Buildings in service"), F.Buildings, 3.f); } });
	L.Add({ TEXT("P_Base2"), KP, BL, 24, TEXT("Ten Buildings"), TEXT("The whole moonbase in service"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Buildings in service"), F.Buildings, 10.f); } });
	L.Add({ TEXT("P_Geology"), KP, BL, 25, TEXT("Lunar Survey"), TEXT("All four geology missions"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Geology missions completed"), F.GeoMissions, 4.f); } });
	L.Add({ TEXT("P_Plant"), KP, BE, 26, TEXT("Lunar Metal"), TEXT("All four missions of the processing plant"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Processing missions completed"), F.WorksMissions, 4.f); } });
	L.Add({ TEXT("P_Ops"), KP, BE, 27, TEXT("Flight Plans"), TEXT("All eight plans of OPS-01"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Different flight plans filed"), F.Plans, 8.f); } });
	L.Add({ TEXT("P_Career"), KP, BF, 28, TEXT("Twelve Years"), TEXT("The ten career flights from 1957 to 1969"), Fiction, [](const FF& F, FN& N) { Qual(F, N, TEXT("Career"), TEXT("Complete the career, 1957 to 1969")); } });
	L.Add({ TEXT("P_Traces"), KP, BL, 29, TEXT("Old Signals"), TEXT("Every old machine found by its radio signal"), Fiction, [](const FF& F, FN& N) { Need(N, TEXT("Old signals found"), F.Finds, static_cast<float>(F.FindCount)); } });
	return L;
}

int32 A9Career::Find(const FString& Id)
{
	const TArray<FA9CareerItem>& L = Items();
	for (int32 i = 0; i < L.Num(); ++i) { if (Id == L[i].Id) { return i; } }
	return -1;
}

const TCHAR* A9Career::BranchName(EA9Branch B)
{
	static const TCHAR* L[] = { TEXT("FLIGHT OPERATIONS"), TEXT("ASTRONAUT QUALIFICATION"), TEXT("LUNAR OPERATIONS"), TEXT("ENGINEERING AND MISSION CONTROL"), TEXT("MARS EXPLORATION") };
	return L[static_cast<int32>(B)];
}

const TCHAR* A9Career::SlotName(int32 S)
{
	static const TCHAR* L[] = { TEXT("Right chest"), TEXT("Left chest"), TEXT("Right sleeve"), TEXT("Left sleeve"), TEXT("Metal insignia") };
	return L[FMath::Clamp(S, 0, Slots - 1)];
}

FLinearColor A9Career::PatchColor(int32 I)
{
	static const FColor L[ColorCount] = { FColor(0x14, 0x1c, 0x33), FColor(0xd2, 0xa0, 0x3a), FColor(0xec, 0xe7, 0xda), FColor(0xa8, 0x32, 0x2c), FColor(0x22, 0x37, 0x6b), FColor(0xcf, 0x6a, 0x2c), FColor(0x4d, 0x73, 0x50), FColor(0x86, 0xb2, 0xd0), FColor(0x8d, 0x91, 0x97), FColor(0x4a, 0x3a, 0x66) };
	return FLinearColor::FromSRGBColor(L[FMath::Clamp(I, 0, ColorCount - 1)]);
}

const TCHAR* A9Career::PatchColorName(int32 I)
{
	static const TCHAR* L[ColorCount] = { TEXT("Midnight"), TEXT("Gold"), TEXT("Cream"), TEXT("Brick red"), TEXT("Navy"), TEXT("Orange"), TEXT("Field green"), TEXT("Sky"), TEXT("Grey"), TEXT("Violet") };
	return L[FMath::Clamp(I, 0, ColorCount - 1)];
}

FLinearColor A9Career::SuitTint(int32 I)
{
	static const FColor L[SuitCount] = { FColor(0x4d, 0x67, 0x92), FColor(0xe2, 0xde, 0xd2), FColor(0xd6, 0x6a, 0x30), FColor(0x7a, 0x7d, 0x58) };
	return FLinearColor::FromSRGBColor(L[FMath::Clamp(I, 0, SuitCount - 1)]);
}

const TCHAR* A9Career::SuitName(int32 I)
{
	static const TCHAR* L[SuitCount] = { TEXT("Flight blue"), TEXT("Undyed cotton"), TEXT("Recovery orange"), TEXT("Field olive") };
	return L[FMath::Clamp(I, 0, SuitCount - 1)];
}

const TArray<FA9Paper>& A9Career::Papers()
{
	static const TArray<FA9Paper> L = {
		{ TEXT("Air and Vacuum"), TEXT("Student Pilot"), {
			{ TEXT("An aircraft flies level at a steady speed. The lift of its wings equals"), TEXT("its weight"), TEXT("its drag"), TEXT("the thrust of the engine"), TEXT("In level flight the forces up and down are in balance.") },
			{ TEXT("A wing stalls when it passes its critical"), TEXT("angle of attack"), TEXT("height"), TEXT("temperature"), TEXT("The angle to the air decides, at any speed.") },
			{ TEXT("You raise the nose and leave the power alone. The airspeed"), TEXT("falls"), TEXT("rises"), TEXT("stays the same"), TEXT("Speed is traded for height.") },
			{ TEXT("The rudder of an aircraft controls"), TEXT("yaw"), TEXT("roll"), TEXT("pitch"), TEXT("It turns the nose left and right.") },
			{ TEXT("Why would wings be useless on the Moon?"), TEXT("There is no air to lift them"), TEXT("The gravity is too weak"), TEXT("The ground is too cold"), TEXT("Lift comes from moving air downward.") },
			{ TEXT("A lunar lander drifts to the right. To stop it, you"), TEXT("tilt so that the engine pushes left"), TEXT("turn the nose to the left"), TEXT("switch the engine off"), TEXT("Only the engine can change the path. There is nothing else to push against.") } } },
		{ TEXT("Flying by Numbers"), TEXT("Instrument Rating"), {
			{ TEXT("Radar and computer differ by 40 m near the ground. The radar data are steady. You trust"), TEXT("the radar"), TEXT("the computer"), TEXT("the average of both"), TEXT("The radar measures the ground below. The computer only estimates it.") },
			{ TEXT("Height 100 m, falling at a steady 5 m/s. The ground is"), TEXT("20 seconds away"), TEXT("5 seconds away"), TEXT("50 seconds away"), TEXT("100 divided by 5.") },
			{ TEXT("Heading 090 means that the nose points"), TEXT("east"), TEXT("south"), TEXT("west"), TEXT("Headings count clockwise from north.") },
			{ TEXT("The attitude ball shows the nose 10 degrees below the horizon. For certain you are"), TEXT("pitched down"), TEXT("losing height"), TEXT("rolling"), TEXT("Attitude is not motion. Over the Moon a craft can pitch down and still climb.") },
			{ TEXT("Which instrument works with no view outside and no radio?"), TEXT("The inertial platform"), TEXT("The star telescope"), TEXT("The landing radar"), TEXT("Its gyros and accelerometers need nothing from outside.") },
			{ TEXT("You fall from rest for 10 seconds near the Moon, 1.62 m/s2. Your speed is about"), TEXT("16 m/s"), TEXT("98 m/s"), TEXT("6 m/s"), TEXT("1.62 times 10.") } } },
		{ TEXT("Systems and Emergencies"), TEXT("Astronaut Candidate, Flight Director"), {
			{ TEXT("Program alarm 1202 during the descent means"), TEXT("the computer has too much to do and drops the less important jobs"), TEXT("the fuel is low"), TEXT("the landing radar has failed"), TEXT("The computer restarts its list and keeps flying.") },
			{ TEXT("Main bus A goes dark. The first action is to"), TEXT("reset its breaker"), TEXT("fire the ascent engine"), TEXT("switch off bus B as well"), TEXT("Open the breaker, close it, then restart the computer program.") },
			{ TEXT("Cabin pressure falls. What comes first?"), TEXT("Close the visors and check suit oxygen"), TEXT("Look for the hole without a helmet"), TEXT("Finish the checklist page"), TEXT("Protect the crew, then look for the leak.") },
			{ TEXT("The low fuel light comes on at 60 m. The worst choice is to"), TEXT("hover and think"), TEXT("land at once"), TEXT("abort at once"), TEXT("Hovering burns the fuel that both other choices need.") },
			{ TEXT("Fuel cells join hydrogen and oxygen. Besides power they give"), TEXT("water"), TEXT("helium"), TEXT("nitrogen"), TEXT("Apollo crews drank it.") },
			{ TEXT("One of three main parachutes fails. The capsule"), TEXT("hits the water harder, but was designed for it"), TEXT("must use its engine"), TEXT("cannot be saved"), TEXT("It happened to Apollo 15 in 1971. The crew was safe.") } } },
		{ TEXT("Suit and Survival"), TEXT("EVA Qualified"), {
			{ TEXT("Suit pressure is kept far below sea level pressure because"), TEXT("a stiffer suit would be hard to bend"), TEXT("oxygen is expensive"), TEXT("the visor would fog"), TEXT("A suit is a balloon. Low pressure lets the joints move.") },
			{ TEXT("Breathing pure oxygen before going out"), TEXT("washes nitrogen out of the blood"), TEXT("warms the body"), TEXT("saves suit oxygen"), TEXT("Nitrogen could form bubbles when the pressure falls.") },
			{ TEXT("Far from the lander, suit oxygen shows 25 %. You"), TEXT("walk back now"), TEXT("finish the sample first"), TEXT("sit down to save air"), TEXT("The way back needs air too.") },
			{ TEXT("On the Moon an astronaut with suit weighs, compared with Earth,"), TEXT("about one sixth"), TEXT("about one half"), TEXT("nothing"), TEXT("The mass stays the same. It is still hard to stop.") },
			{ TEXT("Lunar dust is dangerous because its grains are"), TEXT("sharp and stick to everything"), TEXT("hot"), TEXT("magnetic only"), TEXT("No wind or water has ever rounded them.") },
			{ TEXT("After a splashdown in high waves, the crew first"), TEXT("keeps the capsule upright and waits for recovery"), TEXT("swims to the ship"), TEXT("opens every hatch"), TEXT("A sealed capsule is the best lifeboat.") } } },
		{ TEXT("Orbits"), TEXT("Spacecraft Pilot, Flight Dynamics Officer"), {
			{ TEXT("A ship is ahead of you in the same round orbit. To catch it you first"), TEXT("drop to a lower orbit"), TEXT("speed up and climb"), TEXT("wait where you are"), TEXT("Lower orbits go around faster.") },
			{ TEXT("A burn forward at the lowest point of an orbit raises"), TEXT("the highest point"), TEXT("the lowest point"), TEXT("the tilt of the orbit"), TEXT("A burn changes the height on the opposite side most.") },
			{ TEXT("The speed in a low orbit around the Moon is about"), TEXT("1.6 km/s"), TEXT("7.8 km/s"), TEXT("11.2 km/s"), TEXT("7.8 is a low Earth orbit. 11.2 is escape from Earth.") },
			{ TEXT("A capsule enters the atmosphere at too flat an angle. It may"), TEXT("skip back into space"), TEXT("stop in the air"), TEXT("burn faster than on a steep path"), TEXT("The corridor has two edges. The steep edge means too much load.") },
			{ TEXT("Ships brake into lunar orbit behind the Moon because"), TEXT("their path is closest to the Moon there"), TEXT("it is colder there"), TEXT("the radio must be off"), TEXT("Braking at the lowest point costs the least fuel.") },
			{ TEXT("Good departure windows to Mars come about every"), TEXT("26 months"), TEXT("12 months"), TEXT("5 years"), TEXT("Earth needs that long to catch up with Mars.") } } } };
	return L;
}

FA9CareerFile* A9Career::File()
{
	UA9FlightLogSave* S = Cast<UA9FlightLogSave>(A9Save::Get(EA9SaveCat::Career));
	if (!S) { return nullptr; }
	FA9CareerFile& F = S->File;
	if (F.Worn.Num() != Slots) { F.Worn.SetNum(Slots); }
	if (F.Entered.GetTicks() == 0) { F.Entered = FDateTime::Now(); }
	return &F;
}

void A9Career::Changed() { A9Save::Touch(EA9SaveCat::Career); }

const FA9CareerStamp* A9Career::Stamp(const FString& Id)
{
	const FA9CareerFile* F = File();
	return F ? F->Stamps.FindByPredicate([&Id](const FA9CareerStamp& S) { return S.Id == Id; }) : nullptr;
}

bool A9Career::Holds(const FString& Id) { const FA9CareerStamp* S = Stamp(Id); return S && S->bSigned; }
bool A9Career::WaitsForSignature(const FString& Id) { const FA9CareerStamp* S = Stamp(Id); return S && !S->bSigned; }

TArray<FString> A9Career::Refresh()
{
	TArray<FString> New;
	FA9CareerFile* F = File();
	if (!F) { return New; }
	const FA9CareerFacts Facts = FA9CareerFacts::Gather();
	for (const FA9CareerItem& X : Items())
	{
		if (Stamp(X.Id)) { continue; }
		TArray<FA9CareerNeed> N;
		X.Needs(Facts, N);
		bool bAll = N.Num() > 0;
		for (const FA9CareerNeed& K : N) { bAll = bAll && K.Met(); }
		if (!bAll && !bFull) { continue; }
		FA9CareerStamp& S = F->Stamps.AddDefaulted_GetRef();
		S.Id = X.Id;
		S.When = FDateTime::Now();
		S.bSigned = X.Kind == EA9CareerKind::Patch;
		New.Add(X.Name);
		UE_LOG(LogA9Career, Display, TEXT("[A9] KARIYER kazanildi: %s"), X.Id);
	}
	if (New.Num()) { Changed(); }
	return New;
}

int32 A9Career::Unsigned() { const FA9CareerFile* F = File(); int32 N = 0; if (F) { for (const FA9CareerStamp& S : F->Stamps) { N += S.bSigned ? 0 : 1; } } return N; }

bool A9Career::Sign(const FString& Id)
{
	FA9CareerFile* F = File();
	FA9CareerStamp* S = F ? F->Stamps.FindByPredicate([&Id](const FA9CareerStamp& X) { return X.Id == Id; }) : nullptr;
	if (!S || S->bSigned) { return false; }
	S->bSigned = true;
	S->When = FDateTime::Now();
	Changed();
	Refresh();      // imza başka bir belgenin koşulu olabilir
	return true;
}

int32 A9Career::CountHeld(EA9CareerKind Kind)
{
	const FA9CareerFile* F = File();
	int32 N = 0;
	if (F) { for (const FA9CareerStamp& S : F->Stamps) { const int32 I = Find(S.Id); N += S.bSigned && I >= 0 && Items()[I].Kind == Kind ? 1 : 0; } }
	return N;
}

FString A9Career::Title()
{
	for (const TCHAR* Id : { TEXT("Veteran"), TEXT("FlightReady"), TEXT("Specialist"), TEXT("EvaQual"), TEXT("Candidate") }) { if (Holds(Id)) { return Items()[Find(Id)].Name; } }
	return TEXT("Applicant");
}

FString A9Career::PlayerName() { const FA9CareerFile* F = File(); return F && !F->Name.IsEmpty() ? F->Name : FString(); }

void A9Career::PassPaper(int32 P)
{
	FA9CareerFile* F = File();
	if (!F || P < 0 || P >= PaperCount) { return; }
	F->Papers |= 1 << P;
	Changed();
	Refresh();
}

bool A9Career::Fits(int32 Slot, const FString& Id)
{
	if (Slot < 0 || Slot >= Slots) { return false; }
	if (Id.IsEmpty()) { return true; }
	if (Id.StartsWith(TEXT("Custom"))) { const FA9CareerFile* F = File(); return Slot < 4 && F && F->Custom.IsValidIndex(FCString::Atoi(*Id.Mid(6))); }
	const int32 I = Find(Id);
	return I >= 0 && Holds(Id) && Items()[I].Kind == (Slot == 4 ? EA9CareerKind::Certificate : EA9CareerKind::Patch);
}

void A9Career::Wear(int32 Slot, const FString& Id)
{
	FA9CareerFile* F = File();
	if (!F || !Fits(Slot, Id)) { return; }
	F->Worn[Slot] = Id;
	Changed();
}

FString A9Career::WornAt(int32 Slot) { const FA9CareerFile* F = File(); return F && F->Worn.IsValidIndex(Slot) && Fits(Slot, F->Worn[Slot]) ? F->Worn[Slot] : FString(); }

void A9Career::AddTime(bool bSurface, float Seconds)
{
	static float Wait[2] = {};
	float& W = Wait[bSurface ? 1 : 0];
	W += Seconds;
	if (W < 10.f) { return; }
	A9FlightLog::AddStat(bSurface ? TEXT("EvaSec") : TEXT("FlightSec"), W);
	W = 0.f;
}

void A9Career::CountResult(bool bSafe)
{
	UA9FlightLogSave* S = Cast<UA9FlightLogSave>(A9Save::Get(EA9SaveCat::Career));
	if (!S) { return; }
	float& Row = S->Stats.FindOrAdd(TEXT("SafeRow"));
	Row = bSafe ? Row + 1.f : 0.f;
	const float Now = Row;
	if (!bSafe) { S->Stats.FindOrAdd(TEXT("Failures")) += 1.f; }
	float& Best = S->Stats.FindOrAdd(TEXT("SafeRowBest"));
	Best = FMath::Max(Best, Now);
	Changed();
}

bool A9Career::NeedsForm()
{
	const UA9FlightLogSave* S = Cast<UA9FlightLogSave>(A9Save::Get(EA9SaveCat::Career));
	return S && !S->File.bJoined && S->File.Name.IsEmpty() && S->Entries.Num() == 0 && S->Best.Num() == 0 && S->Qualifications.Num() == 0;
}

const TCHAR* A9Career::PastName(int32 P) { static const TCHAR* N[] = { TEXT("Not stated"), TEXT("Test pilot"), TEXT("Engineer"), TEXT("Scientist") }; return N[FMath::Clamp(P, 0, 3)]; }
int32 A9Career::PastPaper(int32 P) { return P == 1 ? 0 : (P == 2 ? 2 : (P == 3 ? 4 : -1)); }      // hava, sistemler, yörüngeler

bool A9Career::Join(const FString& Country, int32 Past)
{
	FA9CareerFile* F = File();
	if (!F || F->Name.TrimStartAndEnd().IsEmpty() || Past < 1 || Past > 3) { return false; }
	F->Name = F->Name.TrimStartAndEnd();
	F->Country = Country;
	F->Past = static_cast<uint8>(Past);
	F->bJoined = true;
	PassPaper(PastPaper(Past));
	Changed();
	return true;
}

bool A9Career::SelfTest(FString& OutText)
{
	bool bOk = Items().Num() == 56 && Papers().Num() == PaperCount;
	TSet<FString> Seen, Cells;
	FA9CareerFacts None, All;
	for (const FA9MissionSpec& M : UA9MissionProgram::All()) { All.Best.Add(M.Id, 3); }
	for (const UA9MissionProgram::FQualification& Q : UA9MissionProgram::Qualifications()) { All.Quals.Add(Q.Id); }
	for (const TCHAR* S : { TEXT("Landings"), TEXT("Splashdowns"), TEXT("Dockings"), TEXT("Samples"), TEXT("SafeRowBest") }) { All.Stats.Add(S, 100.f); }
	All.Stats.Add(TEXT("FlightSec"), 1.0e6f); All.Stats.Add(TEXT("EvaSec"), 1.0e6f);
	All.Papers = (1 << PaperCount) - 1;
	All.Buildings = 10; All.Deliveries = 6; All.Repairs = 6; All.Cores = 8; All.GeoMissions = 4; All.WorksMissions = 4; All.Frames = 3; All.Plans = 8; All.HardPlans = 8; All.MarsPlans = 2; All.Finds = All.FindCount; All.LoxKg = 5000.f; All.PumpedKg = 9000.f;
	FString Bad;
	int32 Rows = 0;
	for (const FA9CareerItem& X : Items())
	{
		TArray<FA9CareerNeed> N0, N1;
		X.Needs(None, N0);
		bool bFree = N0.Num() == 0 || Seen.Contains(X.Id);
		for (const FA9CareerNeed& K : N0) { bFree |= K.Met() || K.Need <= 0.f; }      // boş kayıtta hiçbir satır hazır görünmemeli
		Seen.Add(X.Id);
		Rows += N0.Num();
		if (bFree) { bOk = false; Bad += FString(X.Id) + TEXT(" "); }
	}
	// Belgeler ancak sırayla alınabilir: her turda bir halka açılır, sonunda hepsi alınmış olur.
	int32 Rounds = 0;
	for (bool bMore = true; bMore && Rounds < 12; ++Rounds)
	{
		bMore = false;
		TArray<FString> Now;
		for (const FA9CareerItem& X : Items())
		{
			if (All.Held.Contains(X.Id)) { continue; }
			TArray<FA9CareerNeed> N;
			X.Needs(All, N);
			bool bAll = true;
			for (const FA9CareerNeed& K : N) { bAll &= K.Met(); }
			if (bAll) { Now.Add(X.Id); }
		}
		for (const FString& I : Now) { All.Held.Add(I); bMore = true; }
	}
	if (All.Held.Num() != Items().Num()) { bOk = false; for (const FA9CareerItem& X : Items()) { if (!All.Held.Contains(X.Id)) { Bad += FString(TEXT("alinamaz:")) + X.Id + TEXT(" "); } } }
	for (const FA9Paper& P : Papers()) { bOk &= P.Q.Num() == 6; for (const FA9PaperQuestion& Q : P.Q) { bOk &= FCString::Strcmp(Q.Right, Q.Wrong1) != 0 && FCString::Strcmp(Q.Right, Q.Wrong2) != 0 && FCString::Strcmp(Q.Wrong1, Q.Wrong2) != 0; } }
	OutText = FString::Printf(TEXT("%d kayit, %d kosul, %d halka, %d sinav %s"), Items().Num(), Rows, Rounds - 1, Papers().Num(), *Bad);
	return bOk;
}
