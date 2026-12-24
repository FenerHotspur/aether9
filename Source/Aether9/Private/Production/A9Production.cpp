// A9Production.cpp

#include "Production/A9Production.h"

A9Prod::FList A9Prod::Parse(const FString& S)
{
	FList Out;
	TArray<FString> Parts;
	S.ParseIntoArray(Parts, TEXT(";"));
	for (const FString& P : Parts)
	{
		FString Name, Value;
		if (P.Split(TEXT(":"), &Name, &Value)) { Out.Add(TPair<FName, float>(FName(*Name.TrimStartAndEnd()), FCString::Atof(*Value))); }
	}
	return Out;
}

float A9Prod::Have(const TArray<FA9StockItem>& Stock, FName Tag)
{
	for (const FA9StockItem& I : Stock) { if (I.Tag == Tag) { return I.Amount; } }
	return 0.f;
}

void A9Prod::Add(TArray<FA9StockItem>& Stock, FName Tag, float Amount)
{
	for (FA9StockItem& I : Stock) { if (I.Tag == Tag) { I.Amount = FMath::Max(0.f, I.Amount + Amount); return; } }
	if (Amount > 0.f) { FA9StockItem N; N.Tag = Tag; N.Amount = Amount; Stock.Add(N); }
}

FName A9Prod::Missing(const TArray<FA9StockItem>& Stock, const FList& Need)
{
	for (const TPair<FName, float>& N : Need) { if (Have(Stock, N.Key) + 1.0e-4f < N.Value) { return N.Key; } }
	return NAME_None;
}

bool A9Prod::Fits(FName Machine, const FA9RecipeData& Recipe)
{
	const FString M = Machine.ToString(), S = Recipe.StationTag.ToString();
	if (M.EndsWith(S)) { return true; }
	// Tablodaki iki ad listesi her yerde aynı değil; karşılıkları burada.
	static const TCHAR* Same[][2] = {
		{ TEXT("MCH_WS_RoboticsBay"), TEXT("WS_Robotics") }, { TEXT("MCH_LS_O2Electrolysis"), TEXT("LS_O2Gen") },
		{ TEXT("MCH_LS_CO2Scrubber"), TEXT("LS_CO2Scrub") }, { TEXT("MCH_FD_ColdStorage"), TEXT("FD_Freezer") }, { TEXT("MCH_WS_Electronics"), TEXT("WS_Battery") } };
	for (const auto& P : Same) { if (M == P[0] && S == P[1]) { return true; } }
	return false;
}

int32 A9Prod::TierOfYear(int32 Year) { return Year < 1970 ? 0 : (Year < 1990 ? 1 : (Year < 2010 ? 2 : (Year < 2035 ? 3 : 4))); }

bool A9Prod::Start(FA9MachineSave& M, const FA9MachineData& D, FName RecipeId, const FA9RecipeData& R, TArray<FA9StockItem>& Stock, FString& Why)
{
	const EA9MachineState S = static_cast<EA9MachineState>(M.State);
	if (S == EA9MachineState::Faulted) { Why = TEXT("Out of order. Repair it first"); return false; }
	if (!M.Recipe.IsNone()) { Why = TEXT("Already working"); return false; }
	const FList Need = Parse(R.Inputs);
	if (const FName Gap = Missing(Stock, Need); !Gap.IsNone()) { Why = FString::Printf(TEXT("Missing: %s"), *FName::NameToDisplayString(Gap.ToString(), false)); return false; }
	for (const TPair<FName, float>& N : Need) { Add(Stock, N.Key, -N.Value); }      // malzeme makineye girer
	M.Recipe = RecipeId;
	M.Minutes = 0.f;
	M.State = static_cast<uint8>(EA9MachineState::Running);
	Why.Reset();
	return true;
}

FString A9Prod::Tick(FA9MachineSave& M, const FA9MachineData& D, const FA9RecipeData* R, TArray<FA9StockItem>& Stock, float Hours, bool bPower)
{
	const EA9MachineState S = static_cast<EA9MachineState>(M.State);
	if (Hours <= 0.f || S == EA9MachineState::Faulted || S == EA9MachineState::Offline) { return FString(); }
	const bool bWork = !M.Recipe.IsNone() && R != nullptr;
	if (!bPower) { if (bWork) { M.State = static_cast<uint8>(EA9MachineState::Starved); } return FString(); }
	if (!bWork) { M.State = static_cast<uint8>(EA9MachineState::Idle); return FString(); }
	M.State = static_cast<uint8>(EA9MachineState::Running);
	// Yarım kalan son adım: yalnız gereken süre kadar aşınır.
	const float Left = FMath::Max(R->DurationMinutes - M.Minutes, 0.f) / 60.f, Use = FMath::Min(Hours, Left);
	M.Minutes += Use * 60.f;
	M.Condition = FMath::Max(0.f, M.Condition - D.WearPerHour * Use);
	FString Said;
	if (M.Minutes + 1.0e-3f >= R->DurationMinutes)
	{
		for (const TPair<FName, float>& O : Parse(R->Outputs)) { Add(Stock, O.Key, O.Value); }
		M.Condition = FMath::Max(0.f, M.Condition - R->WearAdded);
		M.Recipe = NAME_None;
		M.Minutes = 0.f;
		++M.Made;
		M.State = static_cast<uint8>(EA9MachineState::Idle);
		Said = FString::Printf(TEXT("%s: done"), *R->DisplayName.ToString());
	}
	if (M.Condition <= D.FailureThresholdPct + 1.0e-3f)
	{
		// Arıza yarım işi bitirmez ama malzemeyi de yok etmez: tamirden sonra kaldığı yerden sürer.
		M.State = static_cast<uint8>(EA9MachineState::Faulted);
		Said = FString::Printf(TEXT("Worn out. %s"), *D.FailureConsequence.ToString());
	}
	return Said;
}

bool A9Prod::Repair(FA9MachineSave& M, const FA9MachineData& D, TArray<FA9StockItem>& Stock, FString& Why)
{
	if (M.Condition > 95.f) { Why = TEXT("Nothing to repair"); return false; }
	// El takımı harcanmaz, yedek parça harcanır.
	const bool bTool = D.RepairPartTag == FName(TEXT("HandTools"));
	if (!bTool && Have(Stock, D.RepairPartTag) < 1.f) { Why = FString::Printf(TEXT("Needs a spare part: %s"), *FName::NameToDisplayString(D.RepairPartTag.ToString(), false)); return false; }
	if (!bTool) { Add(Stock, D.RepairPartTag, -1.f); }
	M.Condition = 100.f;
	++M.Repairs;
	M.State = static_cast<uint8>(M.Recipe.IsNone() ? EA9MachineState::Idle : EA9MachineState::Running);
	Why.Reset();
	return true;
}

bool A9Prod::SelfTest(FString& Out)
{
	FA9MachineData D;
	D.WearPerHour = 0.6f; D.FailureThresholdPct = 20.f; D.RepairPartTag = TEXT("PressureValve");
	FA9RecipeData R;
	R.StationTag = TEXT("LS_O2Gen"); R.Inputs = TEXT("PotableWater:1.0"); R.Outputs = TEXT("OxygenKg:0.88;HydrogenKg:0.11"); R.DurationMinutes = 60.f; R.WearAdded = 1.f;
	TArray<FA9StockItem> S;
	FA9MachineSave M;
	M.Machine = TEXT("MCH_LS_O2Electrolysis");
	FString Why;
	const bool bRefused = !Start(M, D, TEXT("R"), R, S, Why) && Why.Contains(TEXT("Potable"));
	Add(S, TEXT("PotableWater"), 100.f);
	const bool bGo = Start(M, D, TEXT("R"), R, S, Why) && FMath::IsNearlyEqual(Have(S, TEXT("PotableWater")), 99.f);
	Tick(M, D, &R, S, 0.5f, true);
	Tick(M, D, &R, S, 2.f, false);                                                            // elektrik yok: iş durur, süre ilerlemez
	const bool bStarved = M.State == static_cast<uint8>(EA9MachineState::Starved) && FMath::IsNearlyEqual(M.Minutes, 30.f, 0.01f);
	Tick(M, D, &R, S, 1.f, true);
	const bool bMade = M.Made == 1 && FMath::IsNearlyEqual(Have(S, TEXT("OxygenKg")), 0.88f, 0.001f) && M.Recipe.IsNone();
	int32 Runs = 1;
	while (M.State != static_cast<uint8>(EA9MachineState::Faulted) && Runs < 500 && Start(M, D, TEXT("R"), R, S, Why)) { Tick(M, D, &R, S, 1.f, true); ++Runs; }
	const bool bWorn = Runs == 50;                                                            // iş başına 1.6 puan: 80 puan elli işte biter
	const bool bNoPart = !Repair(M, D, S, Why) && !Start(M, D, TEXT("R"), R, S, Why);
	Add(S, TEXT("PressureValve"), 1.f);
	const bool bFixed = Repair(M, D, S, Why) && Have(S, TEXT("PressureValve")) == 0.f && M.Condition == 100.f && Start(M, D, TEXT("R"), R, S, Why);
	const bool bFits = Fits(M.Machine, R) && !Fits(TEXT("MCH_WS_Workbench"), R) && TierOfYear(1969) == 0 && TierOfYear(1985) == 1 && TierOfYear(2026) == 3;
	Out = FString::Printf(TEXT("eksik malzeme %d, başlar %d, elektriksiz bekler %d, ürün %d, %d işte aşınır, parçasız tamir olmaz %d, tamir %d, eşleme %d"), bRefused, bGo, bStarved, bMade, Runs, bNoPart, bFixed, bFits);
	return bRefused && bGo && bStarved && bMade && bWorn && bNoPart && bFixed && bFits;
}
