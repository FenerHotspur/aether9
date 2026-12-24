// A9BaseTech.cpp
// Araştırma sayfası ve bildirim kartları. Kurallar A9Tech'tedir; burada yalnız gösterilir ve oyuncunun seçimi iletilir.

#include "Moonbase/A9BaseSite.h"

#include "HAL/IConsoleManager.h"
#include "Living/A9LunarMemory.h"
#include "Moonbase/A9BaseSim.h"
#include "Research/A9Tech.h"
#include "Save/A9SaveStore.h"
#include "UI/A9BaseBoardWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9TechSite, Log, All);

namespace
{
	enum ETechRow : int32 { RowPriority = 1200, RowWeek, RowTeam = 1210, RowTech = 1300 };

	/** Dalın simgesi: sahibin simge levhasındaki sıra (Tools/a9_menu_simge.py). */
	int32 BranchIcon(int32 B)
	{
		static const int32 T[] = { 0, 0, 7, 10, 9, 10, 4, 3, 2, 6, 5, 14, 10, 8, 0, 6 };
		return T[FMath::Clamp(B, 0, 15)];
	}

	FAutoConsoleCommandWithWorldAndArgs CmdTech(TEXT("a9.Arastirma"), TEXT("Araştırma: durum | (deneme) basla | bilgi <n> | saat <sa> | ac <no> | sayfa | kart <tür> <yazı>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			FA9BaseRecord& B = A9LunarMemory::Get().Base;
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			const int32 V = Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0;
			AA9BaseSite* S = AA9BaseSite::Find(World);
			if (A9Save::IsTest())
			{
				if (A == TEXT("basla")) { A9Tech::Begin(B); }
				else if (A == TEXT("bilgi")) { B.Tech.Data += V; }
				else if (A == TEXT("saat")) { TArray<FString> E; A9Tech::Tick(B, V, E); if (S) { for (const FString& T : E) { S->Card(T); } } }
				else if (A == TEXT("ac")) { if (!A9Tech::Start(B, V)) { A9Tech::Approve(B, V); } }
				else if (A == TEXT("sayfa") && S) { S->OpenTech(); }
				else if (A == TEXT("kart") && S) { FString T; for (int32 i = 1; i < Args.Num(); ++i) { T += (i > 1 ? TEXT(" ") : TEXT("")) + Args[i]; } S->Card(T); }
			}
			UE_LOG(LogA9TechSite, Display, TEXT("[A9] ARASTIRMA %s, çağ %d, bilgi %.0f, keşif %d"), A9Tech::IsOn(B) ? TEXT("açık") : TEXT("eski kayıt, her şey serbest"), A9Tech::Era(B), B.Tech.Data, B.Tech.Finds);
			for (int32 q = 0; q < A9Tech::TeamCount; ++q) { const int32 I = A9Tech::Project(B, q); UE_LOG(LogA9TechSite, Display, TEXT("[A9] ARASTIRMA   %s: %s, %s"), A9Tech::TeamName(q), I < 0 ? TEXT("-") : A9Tech::All()[I].Name, I < 0 ? TEXT("boş") : A9Tech::StateText(B.Tech.State[I])); }
		}));
}

void AA9BaseSite::OpenTech() { OpenPanel(EPanel::Tech); }

void AA9BaseSite::FillTech()
{
	const FA9BaseRecord& B = Rec();
	const FA9TechRecord& T = B.Tech;
	TArray<FA9BoardRow>& R = Board->Rows;
	auto Add = [this, &R](const FString& Text, const FString& V, bool bOn, int32 Param, int32 Icon) { FA9BoardRow& X = R.AddDefaulted_GetRef(); X.Text = Text; X.Value = V; X.bEnabled = bOn; X.Icon = Icon; RowParam.Add(Param); };
	auto Head = [this, &R](const FString& Text) { FA9BoardRow& X = R.AddDefaulted_GetRef(); X.Text = Text; X.bHead = true; RowParam.Add(-1); };
	TArray<FString>& S = Board->Side;
	Board->Title = TEXT("Research");
	const TArray<A9Tech::FTech>& All = A9Tech::All();
	if (!A9Tech::IsOn(B))
	{
		// Eski kayıt: hiçbir şey geri alınmaz.
		Add(TEXT("Everything is already in use"), TEXT(""), false, -1, 15);
		S.Add(TEXT("#An older campaign"));
		S.Add(TEXT("This campaign began before the research program. You keep every machine you have. A new campaign begins in the 1960s."));
		return;
	}
	Board->Sub = FString::Printf(TEXT("DATA %.0f      FUNDING %.0f M"), T.Data, B.Budget);
	Board->Foot = TEXT("E or Enter: start or approve      Q or Backspace: back      B: close");
	Head(TEXT("RESEARCH TEAMS"));
	for (int32 q = 0; q < A9Tech::TeamCount; ++q)
	{
		const int32 I = A9Tech::Project(B, q);
		static const int32 Icons[3] = { 9, 10, 14 };
		if (I < 0) { Add(A9Tech::TeamName(q), TEXT("No project"), true, RowTeam + q, Icons[q]); continue; }
		const uint8 St = T.State[I];
		Add(FString::Printf(TEXT("%s: %s"), A9Tech::TeamName(q), All[I].Name), St == A9Tech::Waiting ? FString(A9Tech::StateText(St)) : FString::Printf(TEXT("%s %.0f%%"), A9Tech::StateText(St), 100.f * T.Done[I] / FMath::Max(1.f, A9Tech::HoursFor(B, I))), true, RowTech + I, Icons[q]);
	}
	Add(TEXT("Your priority"), T.Priority < 0 ? TEXT("None") : A9Tech::BranchName(T.Priority), true, RowPriority, 7);
	const FString Why = CanWaitWeek();
	Add(TEXT("Let one week pass"), Why, Why.IsEmpty(), RowWeek, 1);
	// Şu anki çağ ve bir sonraki açık; daha sonrakiler yalnız adıyla.
	const int32 Era = A9Tech::Era(B);
	for (int32 E = 2; E <= 7; ++E)
	{
		Head(A9Tech::EraName(E));
		for (int32 i = 0; i < All.Num(); ++i)
		{
			if (All[i].Era != E) { continue; }
			const uint8 St = T.State[i];
			const bool bDone = St == A9Tech::Ready;
			const FString No = St == A9Tech::Closed ? A9Tech::CanStart(B, i) : FString();
			Add(All[i].Name, St ? FString(A9Tech::StateText(St)) : (No.IsEmpty() ? FString::Printf(TEXT("Start, %.0f data"), All[i].Data) : No), bDone || St || No.IsEmpty(), RowTech + i, bDone || St || No.IsEmpty() ? BranchIcon(All[i].Branch) : 11);
		}
	}
	Head(A9Tech::EraName(1));
	for (int32 i = 0; i < All.Num(); ++i) { if (All[i].Era == 1 && All[i].Hours <= 0.f) { Add(All[i].Name, TEXT("In use"), true, RowTech + i, BranchIcon(All[i].Branch)); } }
	const int32 Row = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : -1;
	if (Row >= RowTech && All.IsValidIndex(Row - RowTech))
	{
		const int32 I = Row - RowTech;
		const A9Tech::FTech& X = All[I];
		S.Add(FString(TEXT("#")) + X.Name);
		S.Add(A9Tech::BranchName(X.Branch));
		S.Add(X.History);
		S.Add(TEXT(""));
		S.Add(X.Gives);
		if (X.bAhead) { S.Add(TEXT("In this story. Not history.")); }
		if (X.Hours > 0.f && T.State[I] != A9Tech::Ready)
		{
			S.Add(TEXT("#What it takes"));
			for (int32 N : X.Needs) { S.Add(FString::Printf(TEXT("%s: %s"), All[N].Name, A9Tech::Has(B, N) ? TEXT("done") : TEXT("missing"))); }
			if (X.Find) { S.Add(FString::Printf(TEXT("%s: %s"), A9Tech::FindText(X.Find), T.Finds & X.Find ? TEXT("done") : TEXT("missing"))); }
			S.Add(FString::Printf(TEXT("%s, %.0f days"), A9Tech::TeamName(X.Team), X.Hours / A9Tech::Speed(B, X.Team) / 24.f));
			S.Add(FString::Printf(TEXT("Prototype %.0f M"), X.Cost));
			if (T.State[I] == A9Tech::Waiting) { const FString No = A9Tech::CanApprove(B, I); S.Add(No.IsEmpty() ? FString(TEXT("E: pay for the prototype and test it")) : No); }
			else if (T.State[I] == A9Tech::Closed) { const FString No = A9Tech::CanStart(B, I); S.Add(No.IsEmpty() ? FString(TEXT("E: start this project")) : No); }
			if ((T.State[I] == A9Tech::Fixing || T.State[I] == A9Tech::Retest) && X.Flaw[0]) { S.Add(X.Flaw); }
		}
	}
	else if (Row >= RowTeam && Row < RowTeam + A9Tech::TeamCount)
	{
		const int32 Of = Row - RowTeam, I = A9Tech::Advice(B, Of);
		S.Add(FString(TEXT("#")) + A9Tech::TeamName(Of));
		S.Add(FString::Printf(TEXT("Speed %.0f%%"), 100.f * A9Tech::Speed(B, Of)));
		if (I >= 0) { S.Add(FString::Printf(TEXT("They suggest: %s"), All[I].Name)); S.Add(All[I].Gives); const FString No = A9Tech::CanStart(B, I); S.Add(No.IsEmpty() ? FString(TEXT("E: start this project")) : No); }
		else { S.Add(TEXT("Nothing is open for them now.")); }
	}
	else if (Row == RowPriority) { S.Add(TEXT("#Your priority")); S.Add(TEXT("The teams suggest work from this field first. You decide what they start.")); }
	else if (Row == RowWeek) { S.Add(TEXT("#Let one week pass")); S.Add(TEXT("The teams on Earth go on working. Possible while nobody lives at the base.")); }
	S.Add(TEXT(""));
	S.Add(TEXT("#Where data comes from"));
	S.Add(TEXT("Good flights, cores, experiments and discoveries."));
	S.Add(TEXT("#The program"));
	S.Add(A9Tech::EraName(Era));
	for (int32 i = T.Log.Num() - 1; i >= FMath::Max(0, T.Log.Num() - 4); --i) { S.Add(T.Log[i]); }
}

FString AA9BaseSite::CanWaitWeek() const
{
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	if (A9Base::Running(B, EA9Building::Habitat)) { return TEXT("People live here now"); }
	if (bShip || B.Flight.State) { return TEXT("A lander is on its way"); }
	return FString();
}

void AA9BaseSite::UseTech(int32 P)
{
	FA9BaseRecord& B = Rec();
	if (!A9Tech::IsOn(B)) { return; }
	if (P == RowPriority) { B.Tech.Priority = static_cast<int8>(B.Tech.Priority + 1 >= A9Tech::BranchCount ? -1 : B.Tech.Priority + 1); }
	else if (P == RowWeek)
	{
		if (!CanWaitWeek().IsEmpty()) { return; }
		TArray<FString> E;
		A9Base::Tick(B, 168.f, E);
		B.Awake = 0.f;
		for (const FString& T : E) { Card(T); }
	}
	else if (P >= RowTech)
	{
		const int32 I = P - RowTech;
		if (A9Tech::Start(B, I)) { Card(FString::Printf(TEXT("%s begins: %s"), A9Tech::TeamName(A9Tech::All()[I].Team), A9Tech::All()[I].Name)); }
		else if (A9Tech::Approve(B, I)) { Card(FString::Printf(TEXT("Prototype approved: %s, %.0f M"), A9Tech::All()[I].Name, A9Tech::All()[I].Cost)); }
		else { return; }
	}
	else if (P >= RowTeam && P < RowTeam + A9Tech::TeamCount) { const int32 I = A9Tech::Advice(B, P - RowTeam); if (I < 0 || !A9Tech::Start(B, I)) { return; } }
	Save(true);
}

void AA9BaseSite::Card(const FString& T)
{
	if (!Board) { return; }
	// Tür, simge ve renk olaydan gelir; aynı renk ve biçim her yerde aynı şeyi söyler.
	auto Has = [&T](const TCHAR* K) { return T.Contains(K); };
	FA9Card C;
	C.Text = T;
	if (Has(TEXT("leaking")) || Has(TEXT("Solar storm")) || Has(TEXT("emergency"))) { C.Kind = FA9Card::Critical; }
	else if (T.StartsWith(TEXT("New technology"))) { C.Kind = FA9Card::Unlocked; }
	else if (T.StartsWith(TEXT("Research completed"))) { C.Kind = FA9Card::Research; }
	else if (T.StartsWith(TEXT("Discovery"))) { C.Kind = FA9Card::Discovery; }
	else if (Has(TEXT("first test")) || Has(TEXT("fault")) || Has(TEXT("broken")) || Has(TEXT("Dust storm")) || Has(TEXT("service due"))) { C.Kind = FA9Card::Warning; }
	else if (Has(TEXT("suggests")) || Has(TEXT("the crew"))) { C.Kind = FA9Card::Crew; }
	else if (Has(TEXT("lander")) || Has(TEXT("Moon")) || Has(TEXT("orbit")) || Has(TEXT("begins"))) { C.Kind = FA9Card::Mission; }
	if (Board->Cards.ContainsByPredicate([&T](const FA9Card& X) { return X.Text == T; })) { return; }
	if (Board->Cards.Num() >= 12) { Board->Cards.RemoveAt(0); }
	Board->Cards.Add(C);
}
