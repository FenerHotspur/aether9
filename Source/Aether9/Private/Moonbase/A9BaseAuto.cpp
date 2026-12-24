// A9BaseAuto.cpp
// Otonom çalışmanın üs sahnesindeki karşılığı: yer seçimi, kablo, kasa, robotlar ve görev kontrol sayfası. Kurallar A9Auto'dadır.

#include "Moonbase/A9BaseSite.h"

#include "Autonomy/A9Auto.h"
#include "Components/StaticMeshComponent.h"
#include "HAL/IConsoleManager.h"
#include "Living/A9LunarMemory.h"
#include "Research/A9Tech.h"
#include "Save/A9SaveStore.h"
#include "UI/A9BaseBoardWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9AutoSite, Log, All);

namespace
{
	enum ERow : int32 { RowMode = 700, RowStop, RowGoal, RowLimit, RowWorker = 710, RowMars = 740, RowTask = 10000 };
	const TCHAR* LimitNames[4] = { TEXT("Orders from Earth"), TEXT("New buildings"), TEXT("Field trips"), TEXT("Experiments") };

	FAutoConsoleCommandWithWorldAndArgs CmdAuto(TEXT("a9.Otonom"), TEXT("Otonom üs: durum | ac | kapat | dur | hedef <0-3> | saat <sa>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			FA9BaseRecord& B = A9LunarMemory::Get().Base;
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			if (A9Save::IsTest())
			{
				if (A == TEXT("ac")) { A9Auto::SetMode(B, 1); }
				else if (A == TEXT("kapat")) { A9Auto::SetMode(B, 2); }
				else if (A == TEXT("dur")) { A9Auto::SetMode(B, 3); }
				else if (A == TEXT("hedef") && Args.Num() > 1) { B.Auto.Goal = static_cast<uint8>(FMath::Clamp(FCString::Atoi(*Args[1]), 0, 3)); }
				else if (A == TEXT("saat") && Args.Num() > 1) { TArray<FString> E; A9Base::Tick(B, FCString::Atof(*Args[1]), E); }
				else if (A == TEXT("robot")) { B.bRobots = true; }
				else if (A == TEXT("kazici")) { if (AA9BaseSite* S = AA9BaseSite::Find(World)) { S->ViewDigger(); } }
				else if (A == TEXT("sayfa")) { if (AA9BaseSite* S = AA9BaseSite::Find(World)) { S->OpenAuto(); } }
			}
			UE_LOG(LogA9AutoSite, Display, TEXT("[A9] OTONOM kip %d hedef %d, %d iş bitti, %d bekliyor, bilim %.1f, parça %.1f, oksijen %.0f, Mars kazı %.1f t su %.0f kg"), B.Auto.Mode, B.Auto.Goal, B.Auto.Finished, B.Auto.Tasks.Num(), B.Science, B.Parts, B.Oxygen, B.Auto.Mars.DugT, B.Auto.Mars.WaterKg);
			for (int32 W = 0; W < A9Auto::WorkerCount; ++W) { UE_LOG(LogA9AutoSite, Display, TEXT("[A9] OTONOM   %s: %s"), A9Auto::WorkerName(W), *A9Auto::Doing(B, W)); }
			for (int32 i = FMath::Max(0, B.Auto.Log.Num() - 8); i < B.Auto.Log.Num(); ++i) { UE_LOG(LogA9AutoSite, Display, TEXT("[A9] OTONOM   %s"), *B.Auto.Log[i]); }
		}));
}

void AA9BaseSite::ViewDigger()
{
	const FTransform T(FRotator(0, Digger.Yaw, 0), Digger.P);
	ShowView(true, T.TransformPosition(FVector(620.0, 430.0, 210.0)), T.TransformPosition(FVector(60.0, 0.0, 70.0)), 46.f);
	ViewHold = 6.f;
}

void AA9BaseSite::OpenAuto() { OpenPanel(EPanel::Auto); }

void AA9BaseSite::BeginAuto(bool bPilot)
{
	FA9BaseRecord& B = Rec();
	B.Auto.bLive = true;
	B.Auto.PlaceWish = -1;
	if (!B.Auto.Mode && !bPilot) { B.Auto.Mode = 1; }      // yeni oyun ve eski kayıt: üs kendi işini yapar, yeni yapı ise hedef verilince
	for (int32 i = 0; i < A9Base::N; ++i) { AutoState[i] = B.Buildings.IsValidIndex(i) ? B.Buildings[i].State : 0; }
}

void AA9BaseSite::TickAuto(float Dt)
{
	FA9BaseRecord& B = Rec();
	AutoIn -= Dt;
	if (AutoIn > 0.f) { return; }
	AutoIn = 0.5f;
	if (B.Auto.PlaceWish >= 0)
	{
		const int32 I = B.Auto.PlaceWish;
		B.Auto.PlaceWish = -1;
		FVector At;
		float Yaw = 0.f;
		if (I < A9Base::N && A9Base::CanStake(B, I).IsEmpty() && PlanFor != I && Suggest(I, At, Yaw)) { A9Base::Stake(B, I, At, Yaw); BuildVisual(I); Tell(FString::Printf(TEXT("%s: the crew has marked a place"), A9Base::Buildings()[I].Code), 6.f); Save(true); }
	}
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		const uint8 Now = B.Buildings[i].State;
		if (Now == AutoState[i]) { continue; }
		if (Now == static_cast<uint8>(EA9BuildState::Connected) && B.Buildings[i].bCabled && AutoState[i] == static_cast<uint8>(EA9BuildState::Fitted)) { DrawCable(i); }
		if (Now == static_cast<uint8>(EA9BuildState::Running)) { Lock[i] = 1.f; }
		AutoState[i] = Now;
	}
	for (const FA9Crate& C : B.Crates)
	{
		if (C.State != static_cast<uint8>(EA9CrateState::Used)) { continue; }
		if (UStaticMeshComponent* M = CrateMesh.FindRef(C.Id)) { if (M->IsVisible()) { M->SetVisibility(false); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); } }
	}
	if (B.bRobots) { BuildBots(Centre); }
}

/** Görev kontrol: ne oluyor, kim yapıyor, niçin; ve oyuncunun eli. */
void AA9BaseSite::FillAuto()
{
	const FA9BaseRecord& B = Rec();
	const FA9AutoRecord& A = B.Auto;
	TArray<FA9BoardRow>& R = Board->Rows;
	auto Add = [this, &R](const FString& T, const FString& V, bool bOn, int32 Param) { FA9BoardRow& X = R.AddDefaulted_GetRef(); X.Text = T; X.Value = V; X.bEnabled = bOn; RowParam.Add(Param); };
	auto Head = [this, &R](const TCHAR* T) { FA9BoardRow& X = R.AddDefaulted_GetRef(); X.Text = T; X.bHead = true; RowParam.Add(-1); };
	TArray<FString>& S = Board->Side;
	Board->Title = TEXT("Mission control");
	Board->Foot = TEXT("E or Enter: change      X or Delete: cancel a job      Q or Backspace: back");
	Add(TEXT("Autonomous work"), A.Mode == 1 ? TEXT("On") : TEXT("Off"), true, RowMode);
	Add(TEXT("Emergency stop"), A.Mode == 3 ? TEXT("Everybody has stopped") : TEXT("Ready"), true, RowStop);
	Add(TEXT("Goal"), A9Auto::GoalName(A.Goal), true, RowGoal);
	for (int32 k = 0; k < 4; ++k) { Add(LimitNames[k], A.Limits & (1 << k) ? TEXT("Not allowed") : TEXT("Allowed"), true, RowLimit + k); }
	Head(TEXT("CREW AND ROBOTS"));
	for (int32 W = 0; W < A9Auto::WorkerCount; ++W) { Add(W <= A9Auto::Geologist ? CrewName(W) : FString(A9Auto::WorkerName(W)), A9Auto::Doing(B, W), true, RowWorker + W); }
	Head(TEXT("WAITING"));
	TArray<const FA9AutoTask*> L;
	for (const FA9AutoTask& T : A.Tasks) { if (T.Who < 0) { L.Add(&T); } }
	L.Sort([](const FA9AutoTask& X, const FA9AutoTask& Y) { return X.Rank > Y.Rank; });
	for (int32 k = 0; k < FMath::Min(10, L.Num()); ++k) { Add(A9Auto::Title(B, *L[k]), L[k]->bFirst ? FString(TEXT("First")) : FString::Printf(TEXT("%.1f h"), L[k]->Need), true, RowTask + L[k]->Id); }
	if (L.Num() == 0) { Add(TEXT("Nothing waits"), TEXT(""), false, -1); }
	if (A.Mars.bActive)
	{
		Head(TEXT("ROBOTS ON MARS"));
		for (int32 k = 0; k < A.Mars.Machines.Num(); ++k) { Add(A9MarsSite::Name(k), A9MarsSite::StateText(A.Mars.Machines[k].State), true, RowMars + k); }
	}
	const int32 Row = RowParam.IsValidIndex(Pick) ? RowParam[Pick] : -1;
	if (Row >= RowTask)
	{
		if (const FA9AutoTask* T = A.Tasks.FindByPredicate([Row](const FA9AutoTask& X) { return X.Id == Row - RowTask; })) { S.Add(FString(TEXT("#")) + A9Auto::Title(B, *T)); S.Add(A9Auto::Reason(B, *T)); S.Add(FString::Printf(TEXT("Takes %.1f hours"), T->Need)); S.Add(TEXT("E: do it first")); S.Add(TEXT("X: cancel it for a day")); S.Add(TEXT("")); }
	}
	else if (Row >= RowMars && Row < RowMars + A9MarsSite::Count && A.Mars.Machines.IsValidIndex(Row - RowMars))
	{
		const FA9MarsMachine& M = A.Mars.Machines[Row - RowMars];
		S.Add(FString(TEXT("#")) + A9MarsSite::Name(Row - RowMars));
		if (Row - RowMars != A9MarsSite::Plant) { S.Add(FString::Printf(TEXT("Charge %.0f%%"), M.Charge * 100.f)); }
		S.Add(FString::Printf(TEXT("Wear %.0f%%, %.0f hours of work"), M.Wear * 100.f, M.Hours));
		S.Add(M.bStopped ? TEXT("E: let it work") : TEXT("E: stop it"));
		S.Add(TEXT(""));
		S.Add(TEXT("#The site"));
		S.Add(FString::Printf(TEXT("Dug %.0f t, water %.0f kg"), A.Mars.DugT, A.Mars.WaterKg));
		S.Add(FString::Printf(TEXT("Power %.0f kW, battery %.0f kWh"), A9MarsSite::PowerMade(A.Mars), A.Mars.BatteryKwh));
		S.Add(FString::Printf(TEXT("Spare parts %.0f, repairs %d"), A.Mars.Parts, A.Mars.Repairs));
		S.Add(A.Mars.bStorm ? FString::Printf(TEXT("Dust storm, optical depth %.1f"), A.Mars.Tau) : FString::Printf(TEXT("Clear, optical depth %.1f"), A.Mars.Tau));
		if (A.Mars.Ascent.State > 0) { const FString Wait = A9Ascent::CannotLand(A.Mars.Ascent); S.Add(Wait.IsEmpty() ? FString(TEXT("The ascent vehicle is full of oxygen made on Mars. The crew may land")) : Wait); }
		S.Add(TEXT("No people are there. An order needs up to 22 minutes to arrive."));
		return;
	}
	else if (Row >= RowWorker && Row < RowWorker + A9Auto::WorkerCount)
	{
		const int32 W = Row - RowWorker;
		S.Add(FString(TEXT("#")) + (W <= A9Auto::Geologist ? CrewName(W) : FString(A9Auto::WorkerName(W))));
		if (const FA9AutoTask* T = A9Auto::TaskOf(B, W)) { S.Add(A9Auto::Title(B, *T)); S.Add(A9Auto::Reason(B, *T)); }
		if (A.Workers.IsValidIndex(W)) { S.Add(FString::Printf(TEXT("%d jobs, %.0f hours of work"), A.Workers[W].Jobs, A.Workers[W].Hours)); S.Add(A.Workers[W].bStopped ? TEXT("E: let it work") : TEXT("E: stop it")); }
		S.Add(TEXT(""));
	}
	else if (Row == RowGoal)
	{
		static const TCHAR* What[] = { TEXT("Repairs, service, cargo and experiments. No new buildings."), TEXT("The crew orders the next building, chooses its place and finishes it."), TEXT("Cores and experiments come before other work. Repairs stay first."), TEXT("Bigger stores of parts, oxygen, food and water.") };
		S.Add(TEXT("#Goal")); S.Add(What[FMath::Clamp<int32>(A.Goal, 0, 3)]); if (!A9Tech::Has(B, A9Tech::Scheduler)) { S.Add(A9Tech::Lock(B, A9Tech::Scheduler)); } else if (!A9Tech::Has(B, A9Tech::Settlement)) { S.Add(A9Tech::Lock(B, A9Tech::Settlement)); } S.Add(TEXT(""));
	}
	else if (Row == RowMode) { S.Add(TEXT("#Autonomous work")); S.Add(TEXT("The base looks after itself, also while you sleep or fly. You can still do every job yourself.")); S.Add(TEXT("")); }
	S.Add(TEXT("#What happened"));
	for (int32 i = A.Log.Num() - 1; i >= FMath::Max(0, A.Log.Num() - 7); --i) { S.Add(A.Log[i]); }
}

void AA9BaseSite::UseAuto(int32 P, bool bCancel)
{
	FA9BaseRecord& B = Rec();
	FA9AutoRecord& A = B.Auto;
	if (P >= RowTask) { if (bCancel) { A9Auto::Cancel(B, P - RowTask); } else { A9Auto::First(B, P - RowTask); } }
	else if (bCancel) { return; }
	else if (P >= RowMars && A.Mars.Machines.IsValidIndex(P - RowMars)) { A.Mars.Machines[P - RowMars].bStopped = !A.Mars.Machines[P - RowMars].bStopped; }
	else if (P >= RowWorker && A.Workers.IsValidIndex(P - RowWorker)) { A.Workers[P - RowWorker].bStopped = !A.Workers[P - RowWorker].bStopped; }
	else if (P >= RowLimit && P < RowLimit + 4) { A.Limits ^= static_cast<uint8>(1 << (P - RowLimit)); }
	else if (P == RowGoal) { for (int32 q = 0; q < A9Auto::GoalCount; ++q) { A.Goal = static_cast<uint8>((A.Goal + 1) % A9Auto::GoalCount); if (A.Goal == 0 || A9Tech::Has(B, A.Goal == 1 ? A9Tech::Settlement : A9Tech::Scheduler)) { break; } } }
	else if (P == RowStop) { A9Auto::SetMode(B, A.Mode == 3 ? 1 : 3); }
	else if (P == RowMode) { A9Auto::SetMode(B, A.Mode == 1 ? 2 : 1); }
	Save(true);
}
