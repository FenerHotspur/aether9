// A9Codex.cpp

#include "Codex/A9Codex.h"

#include "Career/A9Career.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Industry/A9Geology.h"
#include "Industry/A9Works.h"
#include "Itv/A9ItvYard.h"
#include "Letters/A9Letters.h"
#include "Living/A9LunarMemory.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9MissionProgram.h"
#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9Operations.h"
#include "Save/A9SaveStore.h"
#include "Talk/A9TalkSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Codex, Log, All);

namespace
{
	bool bCodexAll = false;   // yalnız test kaydında

	struct FCodexData { TArray<FA9CodexEntry> Entries; TMap<FString, TArray<FA9CodexMark>> Marks; };

	const FCodexData& Data()
	{
		static FCodexData D;
		static bool bRead = false;
		if (bRead) { return D; }
		bRead = true;
		TArray<FString> Lines;
		if (!FFileHelper::LoadFileToStringArray(Lines, *(FPaths::ProjectContentDir() / TEXT("Data/Codex/codex.txt")))) { UE_LOG(LogA9Codex, Warning, TEXT("[A9] codex.txt okunamadi")); return D; }
		FString Rule;
		TArray<FA9CodexMark>* Mark = nullptr;
		for (const FString& L : Lines)
		{
			if (L.Len() < 3) { continue; }
			const TCHAR Op = L[0];
			const FString Rest = L.Mid(2);
			if (Op == TEXT('@'))
			{
				TArray<FString> P;
				Rest.ParseIntoArray(P, TEXT("|"), false);
				if (P.Num() < 7) { continue; }
				for (FString& X : P) { X.TrimStartAndEndInline(); }
				FA9CodexEntry& E = D.Entries.AddDefaulted_GetRef();
				E.Id = P[0]; E.Chapter = FMath::Clamp(static_cast<int32>(P[1][0] - TEXT('A')), 0, A9Codex::Chapters - 1);
				E.Title = P[2]; E.Line = P[3]; E.Rule = P[4]; E.How = P[5]; E.Diagram = P[6];
				E.bOpen = E.Rule == TEXT("open");
				Rule.Reset();
				Mark = nullptr;
				continue;
			}
			if (Op == TEXT('=')) { Mark = &D.Marks.Add(Rest.TrimStartAndEnd()); continue; }
			if (Mark)
			{
				FA9CodexMark& M = Mark->AddDefaulted_GetRef();
				M.Op = Op;
				TArray<FString> W;
				Rest.ParseIntoArray(W, TEXT(" "));
				int32 i = 0;
				if (W.Num() && W[0].StartsWith(TEXT("*"))) { M.Live = W[0].Mid(1); i = 1; }
				const int32 Most = Op == TEXT('T') || Op == TEXT('B') ? i + 4 : MAX_int32;   // sonrası yazıdır
				for (; i < W.Num() && i < Most && W[i].IsNumeric(); ++i) { M.N.Add(FCString::Atof(*W[i])); }
				for (; i < W.Num(); ++i) { M.Text += (M.Text.IsEmpty() ? TEXT("") : TEXT(" ")) + W[i]; }
				continue;
			}
			if (D.Entries.Num() == 0) { continue; }
			FA9CodexEntry& E = D.Entries.Last();
			switch (Op)
			{
			case TEXT('?'): Rule = Rest; break;
			case TEXT('H'): E.Texts.Add({ EA9CodexKind::History, Rest, Rule }); break;
			case TEXT('S'): E.Texts.Add({ EA9CodexKind::Science, Rest, Rule }); break;
			case TEXT('E'): E.Texts.Add({ EA9CodexKind::Model, Rest, Rule }); break;
			case TEXT('F'): E.Texts.Add({ EA9CodexKind::Fiction, Rest, Rule }); break;
			case TEXT('V'): { FString A, B; if (Rest.Split(TEXT(" = "), &A, &B)) { E.Specs.Emplace(A, B); } break; }
			case TEXT('L'): E.Live = Rest.TrimStartAndEnd(); break;
			case TEXT('>'): Rest.ParseIntoArray(E.Links, TEXT(", ")); break;
			case TEXT('#'): E.Sources.Add(Rest); break;
			default: break;
			}
		}
		D.Entries.StableSort([](const FA9CodexEntry& A, const FA9CodexEntry& B) { return A.Chapter < B.Chapter; });
		return D;
	}

	FString Num(float V, int32 Digits = 0) { return FString::Printf(TEXT("%.*f"), Digits, V); }
	const TCHAR* OnOff(bool b) { return b ? TEXT("On") : TEXT("Off"); }
	FString DayText(double Hours) { return FString::Printf(TEXT("Day %d"), 1 + FMath::FloorToInt32(Hours / 24.0)); }
}

const TCHAR* A9Codex::ChapterName(int32 C)
{
	static const TCHAR* const N[Chapters] = { TEXT("Solar System"), TEXT("Spacecraft"), TEXT("Science"), TEXT("Mission History"), TEXT("Crew Archive"), TEXT("Discoveries"), TEXT("Life on Mars") };
	return N[FMath::Clamp(C, 0, Chapters - 1)];
}

const TCHAR* A9Codex::KindName(EA9CodexKind K)
{
	static const TCHAR* const N[] = { TEXT("HISTORY"), TEXT("SCIENCE"), TEXT("MODEL"), TEXT("STORY") };
	return N[static_cast<int32>(K)];
}

const TCHAR* A9Codex::StateName(EA9CodexState S)
{
	static const TCHAR* const N[] = { TEXT("UNDISCOVERED"), TEXT("AVAILABLE"), TEXT("UNLOCKED"), TEXT("UPDATED") };
	return N[static_cast<int32>(S)];
}

const TArray<FA9CodexEntry>& A9Codex::All() { return Data().Entries; }
int32 A9Codex::Find(const FString& Id) { return All().IndexOfByPredicate([&Id](const FA9CodexEntry& E) { return E.Id == Id; }); }
const TArray<FA9CodexMark>* A9Codex::Diagram(const FString& Name) { return Data().Marks.Find(Name); }

TMap<FString, float> A9Codex::Gather(const UWorld* World)
{
	TMap<FString, float> R;
	const FA9CareerFacts F = FA9CareerFacts::Gather();
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	const FA9BaseRecord& B = M.Base;
	R.Add(TEXT("landings"), F.Stat(TEXT("Landings")));
	R.Add(TEXT("splash"), F.Stat(TEXT("Splashdowns")));
	R.Add(TEXT("docks"), F.Stat(TEXT("Dockings")));
	R.Add(TEXT("launches"), F.Stat(TEXT("Launches")));
	R.Add(TEXT("samples"), F.Stat(TEXT("Samples")));
	R.Add(TEXT("evasec"), F.Stat(TEXT("EvaSec")));
	R.Add(TEXT("orbit"), F.Quals.Contains(TEXT("Orbit")) || F.Stat(TEXT("Launches")) > 0.f ? 1.f : 0.f);
	R.Add(TEXT("poweron"), F.Quals.Contains(TEXT("ColdStart")) ? 1.f : 0.f);
	R.Add(TEXT("career"), static_cast<float>(UA9MissionProgram::CareerProgress()));
	R.Add(TEXT("finds"), static_cast<float>(F.Finds));
	R.Add(TEXT("cores"), static_cast<float>(F.Cores));
	R.Add(TEXT("works"), static_cast<float>(F.WorksMissions));
	R.Add(TEXT("plans"), static_cast<float>(F.Plans));
	R.Add(TEXT("marsplans"), static_cast<float>(F.MarsPlans));
	R.Add(TEXT("pumped"), F.PumpedKg);
	R.Add(TEXT("buildings"), static_cast<float>(F.Buildings));
	R.Add(TEXT("stage"), static_cast<float>(A9Base::Stage(B)));
	R.Add(TEXT("relaytest"), B.RelayTest >= A9Horizon::RelayHours ? 1.f : 0.f);
	R.Add(TEXT("visits"), static_cast<float>(M.Station.Visits));
	R.Add(TEXT("horizon"), static_cast<float>(M.Horizon.Flown));
	R.Add(TEXT("legread"), M.bLegRead ? 1.f : 0.f);
	R.Add(TEXT("itv"), static_cast<float>(B.Itv.Joined));
	R.Add(TEXT("itvtests"), static_cast<float>(FMath::CountBits(static_cast<uint64>(B.Itv.Tests))));
	const TPair<const TCHAR*, EA9Building> Rooms[] = { { TEXT("b_hab"), EA9Building::Habitat }, { TEXT("b_sci"), EA9Building::Science }, { TEXT("b_isru"), EA9Building::Isru }, { TEXT("b_med"), EA9Building::Medical }, { TEXT("b_green"), EA9Building::Greenhouse } };
	for (const TPair<const TCHAR*, EA9Building>& X : Rooms) { R.Add(X.Key, A9Base::Running(B, X.Value) ? 1.f : 0.f); }
	float Drove = 0.f;
	for (const FA9MoonSite& S : M.Sites) { Drove += S.DroveM; }
	R.Add(TEXT("rover"), Drove > 1.f ? 1.f : 0.f);
	int32 Any = 0;
	for (const FA9TalkNote& N : M.Talk)
	{
		const TCHAR* Key = nullptr;
		switch (static_cast<A9Talk::ENote>(N.Kind))
		{
		case A9Talk::ENote::BusALost: Key = TEXT("note_a"); break;
		case A9Talk::ENote::BusBLost: Key = TEXT("note_b"); break;
		case A9Talk::ENote::PumpStopped: Key = TEXT("note_pump"); break;
		case A9Talk::ENote::LowFuel: Key = TEXT("note_fuel"); break;
		default: break;
		}
		if (Key) { R.FindOrAdd(Key) += 1.f; ++Any; }
	}
	R.Add(TEXT("note_any"), static_cast<float>(Any) + F.Stat(TEXT("Failures")));
	// Çizimlerdeki canlı işaretler: 1 çalışıyor, 0 çalışmıyor; anahtar yoksa araç yok demektir.
	const UA9TalkSubsystem* T = World ? World->GetSubsystem<UA9TalkSubsystem>() : nullptr;
	if (const FA9TalkFacts S = T ? T->Facts() : FA9TalkFacts(); S.bCraft)
	{
		R.Add(TEXT("busA"), S.bBusA ? 1.f : 0.f);
		R.Add(TEXT("busB"), S.bBusB ? 1.f : 0.f);
		R.Add(TEXT("pump"), S.bPump ? 1.f : 0.f);
	}
	return R;
}

bool A9Codex::Meets(const FString& Rule, const TMap<FString, float>& Facts)
{
	if (Rule.IsEmpty() || Rule == TEXT("open") || (bCodexAll && A9Save::IsTest())) { return true; }
	TArray<FString> Or;
	Rule.ParseIntoArray(Or, TEXT(" or "));
	for (const FString& G : Or)
	{
		TArray<FString> And;
		G.ParseIntoArray(And, TEXT(" and "));
		bool bAll = And.Num() > 0;
		for (const FString& X : And)
		{
			FString K, V;
			bAll = bAll && X.Split(TEXT(">="), &K, &V) && Facts.FindRef(K.TrimStartAndEnd()) >= FCString::Atof(*V);
		}
		if (bAll) { return true; }
	}
	return false;
}

int32 A9Codex::KnownTexts(const FA9CodexEntry& E, const TMap<FString, float>& Facts)
{
	if (!Meets(E.Rule, Facts)) { return 0; }
	int32 N = 0;
	for (const FA9CodexText& T : E.Texts) { N += Meets(T.Rule, Facts) ? 1 : 0; }
	return N;
}

EA9CodexState A9Codex::State(const FA9CodexEntry& E, const TMap<FString, float>& Facts)
{
	if (!Meets(E.Rule, Facts)) { return EA9CodexState::Undiscovered; }
	const FA9CareerFile* F = A9Career::File();
	const uint8* Read = F ? F->Codex.Find(E.Id) : nullptr;
	if (Read && *Read < KnownTexts(E, Facts)) { return EA9CodexState::Updated; }
	return E.bOpen ? EA9CodexState::Available : EA9CodexState::Unlocked;
}

bool A9Codex::IsNew(const FA9CodexEntry& E, const TMap<FString, float>& Facts)
{
	const EA9CodexState S = State(E, Facts);
	if (S == EA9CodexState::Updated) { return true; }
	const FA9CareerFile* F = A9Career::File();
	return S == EA9CodexState::Unlocked && F && !F->Codex.Contains(E.Id);
}

int32 A9Codex::NewCount(const TMap<FString, float>& Facts)
{
	int32 N = 0;
	for (const FA9CodexEntry& E : All()) { N += IsNew(E, Facts) ? 1 : 0; }
	return N;
}

void A9Codex::MarkRead(const FA9CodexEntry& E, const TMap<FString, float>& Facts)
{
	FA9CareerFile* F = A9Career::File();
	const uint8 Known = static_cast<uint8>(FMath::Min(KnownTexts(E, Facts), 255));
	if (!F || Known == 0) { return; }
	const uint8* Was = F->Codex.Find(E.Id);
	if (Was && *Was >= Known) { return; }
	F->Codex.Add(E.Id, Known);
	A9Career::Changed();
}

void A9Codex::Live(const FString& Block, const UWorld* World, TArray<TPair<FString, FString>>& Out)
{
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	const FA9BaseRecord& B = M.Base;
	const UA9TalkSubsystem* Talk = World ? World->GetSubsystem<UA9TalkSubsystem>() : nullptr;
	const FA9TalkFacts S = Talk ? Talk->Facts() : FA9TalkFacts();
	auto Row = [&Out](const FString& A, const FString& V) { Out.Emplace(A, V); };
	auto Last = [&Row](const TArray<FString>& Log, int32 Max) { for (int32 i = Log.Num() - 1; i >= FMath::Max(Log.Num() - Max, 0); --i) { Row(FString(), Log[i]); } };
	const bool bShip = Block == TEXT("ship") || Block == TEXT("fuel") || Block == TEXT("power") || Block == TEXT("air") || Block == TEXT("hull") || Block == TEXT("rcs");
	if (bShip && !S.bCraft) { Row(TEXT("Your lander"), TEXT("No lander here")); return; }
	if (Block == TEXT("ship") || Block == TEXT("fuel"))
	{
		Row(TEXT("Descent fuel"), FString::Printf(TEXT("%.0f kg, %.0f %%"), S.FuelKg, S.FuelPart * 100.f));
		if (Block == TEXT("fuel")) { Row(TEXT("Lasts at this thrust"), S.FuelSeconds > 0.f && S.FuelSeconds < 3600.f ? FString::Printf(TEXT("%.0f s"), S.FuelSeconds) : FString(TEXT("Engine off"))); }
	}
	if (Block == TEXT("ship") || Block == TEXT("power"))
	{
		Row(TEXT("Main bus A"), OnOff(S.bBusA));
		Row(TEXT("Main bus B"), OnOff(S.bBusB));
		Row(TEXT("Battery"), FString::Printf(TEXT("%.0f %%"), S.Battery * 100.f));
		if (Block == TEXT("power")) { Row(TEXT("In use now"), FString::Printf(TEXT("%.0f W"), S.Watts)); }
	}
	if (Block == TEXT("ship") || Block == TEXT("air"))
	{
		Row(TEXT("Oxygen pump"), OnOff(S.bPump));
		Row(TEXT("Oxygen tank"), FString::Printf(TEXT("%.0f %%"), S.TankO2 * 100.f));
		if (Block == TEXT("air")) { Row(TEXT("Carbon dioxide"), FString::Printf(TEXT("%.1f mmHg"), S.CabinCO2)); Row(TEXT("Cabin air quality"), FString::Printf(TEXT("%.0f %%"), S.CabinO2 * 100.f)); Row(TEXT("Oxygen lasts"), FString::Printf(TEXT("%.0f h"), S.O2Hours)); }
	}
	if (Block == TEXT("ship") || Block == TEXT("hull")) { Row(TEXT("Hull temperature"), FString::Printf(TEXT("%.0f C"), S.HullC)); }
	if (Block == TEXT("rcs")) { Row(TEXT("Thruster fuel"), FString::Printf(TEXT("%.0f %%"), S.RcsPart * 100.f)); Row(TEXT("Main bus B"), OnOff(S.bBusB)); }
	if (Block == TEXT("link"))
	{
		Row(TEXT("Radio contact"), S.bLink ? TEXT("Yes") : TEXT("No"));
		Row(TEXT("Delay, one way"), FString::Printf(TEXT("%.1f s"), S.LinkDelaySec));
	}
	if (Block == TEXT("landing"))
	{
		const float N = FMath::Max(A9FlightLog::GetStat(TEXT("Landings")), 0.f), Soft = A9FlightLog::GetStat(TEXT("SoftestMs"));
		Row(TEXT("Safe landings"), Num(N));
		if (Soft >= 0.f) { Row(TEXT("Softest touchdown"), FString::Printf(TEXT("%.2f m/s"), Soft)); }
	}
	if (Block == TEXT("yard"))
	{
		Row(TEXT("Pieces joined"), FString::Printf(TEXT("%d of %d"), B.Itv.Joined, A9Yard::Pieces));
		Row(TEXT("Propellant loads"), FString::Printf(TEXT("%d of %d"), B.Itv.Loads, A9Yard::LoadCount));
		Row(TEXT("Tests passed"), FString::Printf(TEXT("%d of %d"), FMath::CountBits(static_cast<uint64>(B.Itv.Tests)), A9Yard::TestCount));
		Row(TEXT("Mass now"), FString::Printf(TEXT("%.0f t"), A9Yard::Tonnes(B)));
	}
	if (Block == TEXT("plant"))
	{
		const FA9WorksRecord& W = B.Industry.Works;
		Row(TEXT("Process"), A9Works::Name(W.Process));
		Row(TEXT("Soil worked"), FString::Printf(TEXT("%.0f kg"), W.FeedKg));
		Row(TEXT("Oxygen made"), FString::Printf(TEXT("%.1f kg"), W.OxygenKg));
		Row(TEXT("Iron"), FString::Printf(TEXT("%.1f kg"), W.Iron));
		Row(TEXT("Power used"), FString::Printf(TEXT("%.0f kWh"), W.Kwh));
	}
	if (Block == TEXT("stores"))
	{
		Row(TEXT("Food"), FString::Printf(TEXT("%.0f days"), A9Base::FoodDays(B)));
		Row(TEXT("Water"), FString::Printf(TEXT("%.0f kg"), B.Water));
		Row(TEXT("Oxygen"), FString::Printf(TEXT("%.0f kg"), B.Oxygen));
	}
	if (Block == TEXT("geology"))
	{
		int32 Known = 0;
		for (const FA9GeoSite& X : B.Industry.Sites) { if (X.Steps) { ++Known; Row(A9Geo::Title(X), X.Steps & A9Geo::InLab ? TEXT("In the laboratory") : TEXT("Seen in the field")); } }
		if (!Known) { Row(TEXT("Sites near the base"), TEXT("None studied yet")); }
	}
	if (Block == TEXT("missions"))
	{
		for (const FA9MissionSpec& Q : UA9MissionProgram::All()) { if (const int32 G = A9FlightLog::GetBest(Q.Id); G > 0) { Row(Q.Title, UA9MissionProgram::GradeName(G)); } }
		if (Out.Num() == 0) { Row(TEXT("Missions"), TEXT("None completed yet")); }
	}
	if (Block == TEXT("current")) { Row(TEXT("Objective"), S.Objective.IsEmpty() ? FString(TEXT("No flight in progress")) : S.Objective); }
	if (Block == TEXT("milestones"))
	{
		const FA9CareerFacts F = FA9CareerFacts::Gather();
		auto Mark = [&Row](const TCHAR* N, bool b) { Row(N, b ? TEXT("Done") : TEXT("Not yet")); };
		Mark(TEXT("First flight to orbit"), F.Stat(TEXT("Launches")) > 0.f);
		Mark(TEXT("First landing on the Moon"), F.Stat(TEXT("Landings")) > 0.f);
		Mark(TEXT("First docking"), F.Stat(TEXT("Dockings")) > 0.f);
		Mark(TEXT("First return to the Earth"), F.Stat(TEXT("Splashdowns")) > 0.f);
		Mark(TEXT("First building on the Moon"), F.Buildings > 0);
		Mark(TEXT("Landing on the far side"), M.Horizon.Flown > 0);
		Mark(TEXT("First piece of ITV-01 in orbit"), B.Itv.Joined > 0);
	}
	if (Block == TEXT("reports")) { Last(B.Log, 7); Last(M.Station.Log, 4); if (Out.Num() == 0) { Row(TEXT("Reports"), TEXT("None yet")); } }
	if (Block == TEXT("discoveries"))
	{
		for (int32 i = 0; i < A9LunarMemory::Finds().Num(); ++i) { if (M.Found & (1 << i)) { Row(A9LunarMemory::Finds()[i].Name, TEXT("Found")); } }
		for (const FA9GeoSite& X : B.Industry.Sites) { if (X.Steps & A9Geo::InLab) { Row(A9Geo::Title(X), TEXT("In the laboratory")); } }
		if (M.Horizon.Flown > 0) { Row(TEXT("Buried slab of melted rock"), TEXT("Found")); }
	}
	if (Block == TEXT("incidents"))
	{
		static const TCHAR* const N[] = { TEXT(""), TEXT("Main bus A lost"), TEXT("Main bus B lost"), TEXT("Oxygen pump stopped"), TEXT("Low fuel") };
		for (int32 i = M.Talk.Num() - 1; i >= 0; --i) { if (const uint8 K = M.Talk[i].Kind; K > 0 && K < UE_ARRAY_COUNT(N)) { Row(N[K], DayText(M.Talk[i].Hours)); } }
		if (const float Lost = A9FlightLog::GetStat(TEXT("Failures")); Lost > 0.f) { Row(TEXT("Failed flights"), Num(Lost)); }
	}
	if (Block == TEXT("commander"))
	{
		const FA9CareerFacts F = FA9CareerFacts::Gather();
		Row(TEXT("Name"), A9Career::PlayerName());
		Row(TEXT("Position"), A9Career::Title());
		Row(TEXT("Flight time"), FString::Printf(TEXT("%.1f h"), F.Stat(TEXT("FlightSec")) / 3600.f));
		Row(TEXT("Certificates"), FString::FromInt(A9Career::CountHeld(EA9CareerKind::Certificate)));
	}
	if (Block == TEXT("health") || Block == TEXT("dose"))
	{
		FA9HealthRecord H = M.Health;
		A9Health::Init(H);
		const FA9Body& X = H.Crew[0];
		if (Block == TEXT("health")) { Row(TEXT("Hip bone"), FString::Printf(TEXT("-%.1f %%"), X.Bone)); Row(TEXT("Leg strength"), FString::Printf(TEXT("-%.0f %%"), X.Muscle)); Row(TEXT("Sleep debt"), FString::Printf(TEXT("%.0f h"), X.SleepDebt)); }
		else { Row(TEXT("Absorbed dose"), FString::Printf(TEXT("%.1f mGy"), X.AbsorbedMGy)); Row(TEXT("Dose equivalent"), FString::Printf(TEXT("%.1f mSv"), X.EquivalentMSv)); Row(TEXT("Solar storms"), FString::Printf(TEXT("%.0f mGy-Eq"), X.StormMGyEq)); }
	}
	if (Block == TEXT("repairs")) { Row(TEXT("Repairs at the base"), FString::FromInt(B.Repairs)); Row(TEXT("Spare parts"), Num(B.Parts)); }
	if (Block == TEXT("window"))
	{
		for (const A9Orbit::FMarsTrip& W : A9Calendar::Windows(A9Ops::Today(B), 3)) { if (W.bOk) { Row(FString::Printf(TEXT("Leave %s"), *A9Ops::DateText(W.Depart)), FString::Printf(TEXT("%.0f days, %.2f km/s"), W.Days, W.Total)); } }
	}
}

bool A9Codex::SelfTest(FString& Out)
{
	const TArray<FA9CodexEntry>& L = All();
	int32 PerChapter[Chapters] = {}, Bad = 0;
	const TMap<FString, float> None;
	for (const FA9CodexEntry& E : L)
	{
		++PerChapter[E.Chapter];
		for (const FString& X : E.Links) { if (Find(X) == INDEX_NONE) { ++Bad; Out += TEXT(" bağ:") + X; } }
		const bool bDraw = E.Diagram.StartsWith(TEXT("globe")) || Diagram(E.Diagram);
		if (!bDraw || E.Texts.Num() == 0 || E.Sources.Num() == 0 || (!E.bOpen && E.How.IsEmpty())) { ++Bad; Out += TEXT(" eksik:") + E.Id; }
	}
	for (const int32 N : PerChapter) { Bad += N < 5 ? 1 : 0; }
	// Acil durum bilgisi baştan açık olmalı; kazanılan sayfalar kapalı başlamalı.
	const int32 Em = Find(TEXT("emergency")), Dock = Find(TEXT("docking"));
	bool bOk = Bad == 0 && L.Num() >= 60 && Em != INDEX_NONE && Dock != INDEX_NONE;
	if (bOk && !bCodexAll)
	{
		TMap<FString, float> F;
		F.Add(TEXT("docks"), 1.f);
		bOk = Meets(L[Em].Rule, None) && !Meets(L[Dock].Rule, None) && Meets(L[Dock].Rule, F) && !Meets(TEXT("a>=1 and docks>=1"), F) && Meets(TEXT("a>=1 or docks>=1"), F);
		F.Add(TEXT("landings"), 1.f);
		const FA9CodexEntry& Moon = L[FMath::Max(Find(TEXT("moon")), 0)];
		bOk = bOk && KnownTexts(Moon, F) > KnownTexts(Moon, None);
	}
	Out = FString::Printf(TEXT("%d sayfa, %d çizim, hata %d%s"), L.Num(), Data().Marks.Num(), Bad, *Out);
	return bOk;
}

static FAutoConsoleCommandWithWorldAndArgs GA9CodexAll(TEXT("a9.KodeksHepsi"), TEXT("Test: bütün sayfaları açar (yalnız test kaydı): a9.KodeksHepsi 0|1"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld*) { bCodexAll = A.Num() > 0 && A[0] == TEXT("1"); }));
