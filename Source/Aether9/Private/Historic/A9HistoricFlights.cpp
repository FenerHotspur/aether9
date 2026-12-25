// A9HistoricFlights.cpp

#include "Historic/A9HistoricFlights.h"

#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Historic, Log, All);

const TArray<A9Historic::FFlight>& A9Historic::Flights()
{
	static TArray<FFlight> List;
	static bool bRead = false;
	if (bRead) { return List; }
	bRead = true;
	FString Text;
	TSharedPtr<FJsonObject> Top;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/HistoricFlights.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Top) || !Top.IsValid())
	{
		UE_LOG(LogA9Historic, Error, TEXT("[A9] EKSIK VERI: HistoricFlights.json"));
		return List;
	}
	auto S = [](const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { FString V; O->TryGetStringField(Field, V); return V; };
	for (const TSharedPtr<FJsonValue>& V : Top->GetArrayField(TEXT("flights")))
	{
		const TSharedPtr<FJsonObject> O = V->AsObject();
		FFlight& F = List.AddDefaulted_GetRef();
		F.Id = S(O, TEXT("id")); F.Archive = S(O, TEXT("archive")); F.Title = S(O, TEXT("title")); F.Date = S(O, TEXT("date"));
		F.Craft = S(O, TEXT("craft")); F.Real = S(O, TEXT("real")); F.Cause = S(O, TEXT("cause"));
		F.Task = S(O, TEXT("task")); F.Trial = S(O, TEXT("trial")); F.Alt = S(O, TEXT("alt"));
		O->TryGetBoolField(TEXT("later_archive"), F.bLater);
		O->TryGetBoolField(TEXT("built"), F.bBuilt);
		for (const TSharedPtr<FJsonValue>& C : O->GetArrayField(TEXT("crew"))) { const TSharedPtr<FJsonObject> P = C->AsObject(); F.Crew.Add({ S(P, TEXT("name")), S(P, TEXT("role")), S(P, TEXT("photo")) }); }
		for (const TSharedPtr<FJsonValue>& C : O->GetArrayField(TEXT("fixes")))
		{
			const TSharedPtr<FJsonObject>* P = nullptr;
			if (C->TryGetObject(P)) { F.Fixes.Add({ S(*P, TEXT("id")), S(*P, TEXT("name")), S(*P, TEXT("text")), S(*P, TEXT("basis")) }); }
			else { F.Fixes.Add({ FString(), C->AsString(), FString(), FString() }); }
		}
		for (const TSharedPtr<FJsonValue>& C : O->GetArrayField(TEXT("sources"))) { F.Sources.Add(C->AsString()); }
	}
	return List;
}

const A9Historic::FFlight* A9Historic::Find(const FString& Id) { return Flights().FindByPredicate([&Id](const FFlight& F) { return F.Id == Id; }); }

double A9Historic::FSoyuzAir::HeightM(double Time)
{
	// Uçlar belgeden (168 km'de ayrılma, iniş anı); ara noktalar tipik Soyuz dönüşünden, yaklaşık.
	static const double At[][2] = { { SeparationS, 168000.0 }, { 930.0, 110000.0 }, { 1080.0, 60000.0 }, { 1180.0, 32000.0 }, { ChuteS, 9500.0 }, { 1720.0, 5000.0 }, { LandingS, 0.0 } };
	if (Time <= At[0][0]) { return At[0][1] + (At[0][0] - Time) * 280.0; }
	for (int32 i = 1; i < UE_ARRAY_COUNT(At); ++i) { if (Time <= At[i][0]) { return FMath::Lerp(At[i - 1][1], At[i][1], (Time - At[i - 1][0]) / (At[i][0] - At[i - 1][0])); } }
	return 0.0;
}

double A9Historic::FSoyuzAir::OutsideKPa(double H) { return 101.3 * FMath::Exp(-H / 7400.0); }

const TCHAR* A9Historic::FSoyuzAir::Objection(uint8 InPlan)
{
	if (InPlan == 0) { return TEXT("Choose at least one change."); }
	if (InPlan & Suits) { return TEXT("Three men in suits do not fit. This plan leaves one of them behind."); }
	return TEXT("");
}

void A9Historic::FSoyuzAir::Begin(uint8 InPlan, bool bInCrew) { *this = FSoyuzAir(); Plan = InPlan; bCrew = bInCrew; }

void A9Historic::FSoyuzAir::Step(double Dt, bool bTurning)
{
	if (bDone) { return; }
	constexpr double GasR = 287.0, Kelvin = 293.0, HandSeconds = 4.0, CrewHandsAt = 10.0, CrewShutAt = SeparationS - 12.0;
	const double H = HeightM(T), Out = OutsideKPa(H);
	const bool bBefore = T < SeparationS, bLow = T > ChuteS && H <= OpenAtM;
	// Mürettebat kendi işini bilir: oyuncu geç kalırsa kolu onlar çevirir.
	const bool bHands = bTurning || (bCrew && (bBefore ? (Plan & CloseBefore) && T > CrewShutAt : bLeak && T > SeparationS + CrewHandsAt));
	if (bBefore && (Plan & CloseBefore) && bHands) { HandClosed = FMath::Min(1.0, HandClosed + Dt / HandSeconds); bShut = HandClosed >= 1.0; }
	if (!bBefore && T - Dt < SeparationS) { bLeak = !(Plan & Hardened) && !bShut; bHeard = bLeak; if (!bShut) { HandClosed = 0.0; } }
	if (!bBefore && bLeak && (Plan & HandValve) && bHands) { HandClosed = FMath::Min(1.0, HandClosed + Dt / HandSeconds); }
	const double Hole = UE_DOUBLE_PI * HoleM * HoleM * 0.25 * (bLeak ? 1.0 - HandClosed : 0.0);
	double Kg = -FlowCd * Hole * KPa * 1000.0 * 0.6847 / FMath::Sqrt(GasR * Kelvin) * (KPa > Out ? 1.0 : 0.0);
	if ((Plan & AirSupply) && KPa < 95.0 && Bottle > 0.0) { const double Feed = FMath::Min(0.030, Bottle / Dt); Kg += Feed; Bottle -= Feed * Dt; }
	KPa = FMath::Max(KPa + Kg * GasR * Kelvin / VolumeM3 * Dt / 1000.0, FMath::Min(KPa, Out));
	// Alçakta valf görevini yapar: kabin dış havayla eşitlenir.
	if (bLow || (bLeak && Out > KPa)) { KPa += (Out - KPa) * FMath::Min(1.0, Dt * 0.05); }
	if (!bLow) { Lowest = FMath::Min(Lowest, KPa); }
	T += Dt;
	if (T >= LandingS) { T = LandingS; bDone = true; }
}

bool A9Historic::SelfTest(FString& Out)
{
	FString Bad;
	static const TCHAR* Names[] = {
		TEXT("Virgil I. Grissom"), TEXT("Edward H. White II"), TEXT("Roger B. Chaffee"), TEXT("Vladimir Komarov"), TEXT("Georgy Dobrovolsky"), TEXT("Vladislav Volkov"), TEXT("Viktor Patsayev"),
		TEXT("Francis R. Scobee"), TEXT("Michael J. Smith"), TEXT("Ellison S. Onizuka"), TEXT("Judith A. Resnik"), TEXT("Ronald E. McNair"), TEXT("Gregory B. Jarvis"), TEXT("S. Christa McAuliffe"),
		TEXT("Rick D. Husband"), TEXT("William C. McCool"), TEXT("Kalpana Chawla"), TEXT("David M. Brown"), TEXT("Laurel B. Clark"), TEXT("Michael P. Anderson"), TEXT("Ilan Ramon") };
	int32 Total = 0;
	TSet<FString> Seen;
	for (const FFlight& F : Flights()) { for (const FPerson& P : F.Crew) { ++Total; Seen.Add(P.Name); if (P.Role.IsEmpty()) { Bad += P.Name + TEXT(": görevi yok; "); } } if (F.Real.IsEmpty() || F.Cause.IsEmpty()) { Bad += F.Id + TEXT(": gerçek kayıt eksik; "); } }
	for (const TCHAR* N : Names) { if (!Seen.Contains(N)) { Bad += FString(N) + TEXT(" yok; "); } }
	if (UE_ARRAY_COUNT(Names) != 21 || Total != 21) { Bad += FString::Printf(TEXT("kişi %d; "), Total); }

	auto Fly = [](uint8 Plan, bool bCrew, double Late) { FSoyuzAir A; A.Begin(Plan, bCrew); while (!A.bDone) { A.Step(0.02, Late >= 0.0 && A.T > FSoyuzAir::SeparationS + Late); } return A; };
	// Belgelenen kaza: önlem yok, boş kabin. 112 s'de boşluğa yakın.
	FSoyuzAir Real;
	Real.Begin(0, false);
	double Near = 0.0;
	while (!Real.bDone && Near == 0.0) { Real.Step(0.02, false); if (Real.KPa < 1.0) { Near = Real.T - FSoyuzAir::SeparationS; } }
	if (Near < 90.0 || Near > 135.0) { Bad += FString::Printf(TEXT("belgeyle uyuşmuyor: %.0f s; "), Near); }
	if (Fly(FSoyuzAir::AirSupply, false, -1.0).Passed()) { Bad += TEXT("yalnız hava tüpü yetmemeli; "); }
	if (Fly(FSoyuzAir::HandValve, false, -1.0).Passed()) { Bad += TEXT("boş kabinde dokunulmayan kol yetmemeli; "); }
	double Worst = 1.0e9;
	int32 Good = 0;
	for (uint8 Plan = 1; Plan < 32; ++Plan)
	{
		if (*FSoyuzAir::Objection(Plan)) { continue; }
		if (!Fly(Plan, false, 3.0).Passed() && !(Plan & (FSoyuzAir::Hardened | FSoyuzAir::HandValve)))
		{
			// Provası hızlı elle bile geçmeyen plan uçmaz; CloseBefore'un işi ayrılmadan öncedir.
			FSoyuzAir A; A.Begin(Plan, false); while (!A.bDone) { A.Step(0.02, true); }
			if (!A.Passed()) { continue; }
		}
		++Good;
		// Oyuncu uçuşta hiçbir şey yapmasa da mürettebat güvendedir.
		const FSoyuzAir A = Fly(Plan, true, -1.0);
		Worst = FMath::Min(Worst, A.Lowest);
		if (!A.Passed()) { Bad += FString::Printf(TEXT("plan %d uçuşta %.0f kPa; "), Plan, A.Lowest); }
	}
	if (Good < 4) { Bad += TEXT("uçabilen plan az; "); }
	Out = FString::Printf(TEXT("21 kişi: %d; kazada boşalma %.0f s (belge 112); uçabilen %d plan, eller boşken en düşük %.0f kPa. %s"), Total, Near, Good, Worst, *Bad);
	return Bad.IsEmpty();
}
