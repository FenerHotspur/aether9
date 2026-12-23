// A9CrewCenter.cpp

#include "Crew/A9CrewCenter.h"

#include "Career/A9Career.h"
#include "Crew/A9CrewGrowth.h"
#include "HAL/IConsoleManager.h"
#include "Living/A9LunarMemory.h"
#include "Save/A9SaveStore.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Aday, Log, All);

namespace
{
	enum ECrewTrait : int32 { TrCalm, TrEndure, TrTeam, TrSmall, TrSolve, TrLead, TrFollow, TrTalk };
	int32 CrewTrait(int32 P, int32 T) { return A9Crew::People()[P].Trait[T] - '0'; }
	bool TakesCharge(int32 P) { return CrewTrait(P, TrLead) >= 4 || (CrewTrait(P, TrLead) >= 3 && CrewTrait(P, TrFollow) <= 2); }
	FString CrewName(int32 P) { return A9Crew::People()[P].Name; }
	void CrewShape(FA9CrewFile& F) { for (TArray<int32>* L : { &F.Prime, &F.Backup }) { while (L->Num() < A9Crew::Posts) { L->Add(-1); } for (int32& P : *L) { if (!A9Crew::People().IsValidIndex(P)) { P = -1; } } } }
	/** Yalnız test: kurallara uyan ilk ekip. */
	void CrewFill(FA9CrewFile& F)
	{
		for (const bool bBack : { false, true }) { for (int32 q = 0; q < A9Crew::Posts; ++q) { for (int32 p = 0; p < A9Crew::People().Num(); ++p) { if (A9Crew::People()[p].Medical < 3 && !A9Crew::Members(F, bBack).Contains(p) && A9Crew::Assign(F, bBack, q, p)) { break; } } } }
	}

	FAutoConsoleCommand CmdCrew(TEXT("a9.Aday"), TEXT("durum | doldur | bosalt | imzala | hazir | ucus | gun <n> (yalniz test kaydi)"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		FA9CrewFile* F = A9Crew::File();
		if (!F) { return; }
		const FString A = Args.Num() ? Args[0] : TEXT("durum");
		if (A9Save::IsTest())
		{
			if (A == TEXT("doldur")) { *F = FA9CrewFile(); CrewShape(*F); CrewFill(*F); A9Crew::Changed(); }
			else if (A == TEXT("bosalt")) { *F = FA9CrewFile(); CrewShape(*F); A9Crew::Changed(); }
			else if (A == TEXT("imzala")) { A9Crew::Sign(*F); A9Crew::Changed(); }
			else if (A == TEXT("gun") && Args.Num() > 1) { A9Crew::Pass(*F, FCString::Atof(*Args[1])); A9Crew::Changed(); }
			else if (A == TEXT("hazir")) { *F = FA9CrewFile(); CrewShape(*F); CrewFill(*F); A9Crew::Sign(*F); A9Crew::EnrolAll(*F); A9Crew::Pass(*F, 28.0); A9Crew::EnrolAll(*F); A9Crew::Pass(*F, 21.0); A9Crew::Certify(*F); A9Crew::Changed(); }
			else if (A == TEXT("ucus")) { A9Crew::Report(TEXT("Lunar Descent"), 82, true, 6.f, { { EA9CrewDeed::Landing, 2 } }); A9Crew::Report(TEXT("The Complete Expedition"), 71, true, 190.f, { { EA9CrewDeed::Launch, 1 }, { EA9CrewDeed::Docking, 2 }, { EA9CrewDeed::Landing, 1 }, { EA9CrewDeed::Samples, 1 }, { EA9CrewDeed::Fault, 1 }, { EA9CrewDeed::Return, 1 }, { EA9CrewDeed::HealthWatch, 1 }, { EA9CrewDeed::AirWatch, 1 } }); A9Crew::Report(TEXT("Final Approach"), 0, false, 2.f, { { EA9CrewDeed::Landing, 0 } }); }
		}
		UE_LOG(LogA9Aday, Display, TEXT("[A9] EKIP gun %.1f | sertifika %d | kurs %d | ucus %d | defter %d | sigorta %.0f sn"), A9Crew::Day(*F), F->bCertified ? 1 : 0, F->Courses.Num(), F->FlightCount, F->Events.Num(), A9Crew::BreakerSeconds());
		for (const bool bBack : { false, true })
		{
			FString L;
			for (int32 q = 0; q < A9Crew::Posts; ++q) { const int32 P = A9Crew::At(*F, bBack, q); L += FString::Printf(TEXT(" | %s: %s"), A9Crew::PostName(q), P < 0 ? TEXT("-") : A9Crew::People()[P].Name); }
			const FA9CrewCheck C = A9Crew::Check(*F, bBack);
			UE_LOG(LogA9Aday, Display, TEXT("[A9] EKIP %s%s | kisi %d eksik %d tek %d hic %d not %d imza %d"), bBack ? TEXT("yedek") : TEXT("asil"), *L, C.People, C.Missing.Num(), C.Single.Num(), C.None.Num(), A9Crew::Notes(A9Crew::Members(*F, bBack)).Num(), A9Crew::IsSigned(*F) ? 1 : 0);
		}
	}));
}

const TArray<FA9Candidate>& A9Crew::People()
{
	static const TArray<FA9Candidate> L = {
#include "A9CrewPeople.inl"
	};
	return L;
}

int32 A9Crew::SkillOf(int32 P, EA9Skill S) { return People()[P].Skill[static_cast<int32>(S)] - '0'; }
const TCHAR* A9Crew::SkillName(int32 S) { static const TCHAR* N[] = { TEXT("Piloting"), TEXT("Navigation"), TEXT("Electrical systems"), TEXT("Mechanical systems"), TEXT("Computers"), TEXT("Life support"), TEXT("Scientific research"), TEXT("Emergency repair"), TEXT("Medical care"), TEXT("Robotics") }; return N[FMath::Clamp(S, 0, Skills - 1)]; }
const TCHAR* A9Crew::LevelName(int32 L) { static const TCHAR* N[] = { TEXT("No training"), TEXT("Basic"), TEXT("Trained"), TEXT("Qualified"), TEXT("Expert") }; return N[FMath::Clamp(L, 0, 4)]; }
const TCHAR* A9Crew::PostName(int32 P) { static const TCHAR* N[] = { TEXT("Mission commander"), TEXT("Flight pilot"), TEXT("Flight engineer"), TEXT("Medical officer"), TEXT("Science officer"), TEXT("Life-support specialist") }; return N[FMath::Clamp(P, 0, Posts - 1)]; }
const TCHAR* A9Crew::PostNeed(int32 P)
{
	static const TCHAR* N[] = { TEXT("Has commanded people in danger, and knows flying or navigation"), TEXT("Qualified pilot, trained navigator, 1,000 jet hours"), TEXT("Qualified in electrical or mechanical systems, and trained in repair"), TEXT("Qualified in medical care"), TEXT("Qualified in scientific research"), TEXT("Qualified in life support") };
	return N[FMath::Clamp(P, 0, Posts - 1)];
}
const TCHAR* A9Crew::MedicalName(int32 S) { static const TCHAR* N[] = { TEXT("Accepted at first screening"), TEXT("Accepted with glasses"), TEXT("Accepted for short missions"), TEXT("Decision pending") }; return N[FMath::Clamp(S, 0, 3)]; }

int32 A9Crew::Fit(const FA9CrewFile& F, int32 P, int32 Post)
{
	if (!People().IsValidIndex(P)) { return 0; }
	auto S = [&F, P](EA9Skill K) { return Level(F, P, static_cast<int32>(K)); };
	auto Grade = [](int32 V) { return V >= 3 ? 2 : (V == 2 ? 1 : 0); };
	switch (static_cast<EA9CrewPost>(Post))
	{
	case EA9CrewPost::Commander:
	{
		const int32 Way = FMath::Max(S(EA9Skill::Pilot), S(EA9Skill::Navigation));
		return People()[P].Command >= 3 && Way >= 2 ? 2 : (People()[P].Command >= 2 && Way >= 2 ? 1 : 0);
	}
	case EA9CrewPost::Pilot: return S(EA9Skill::Pilot) >= 3 && S(EA9Skill::Navigation) >= 2 && People()[P].JetHours >= 1000 ? 2 : (S(EA9Skill::Pilot) >= 2 ? 1 : 0);
	case EA9CrewPost::Engineer:
	{
		const int32 Best = FMath::Max(S(EA9Skill::Electrical), S(EA9Skill::Mechanical));
		return Best >= 3 && S(EA9Skill::Repair) >= 2 ? 2 : (Best >= 2 ? 1 : 0);
	}
	case EA9CrewPost::Medical: return Grade(S(EA9Skill::Medical));
	case EA9CrewPost::Science: return Grade(S(EA9Skill::Science));
	default: return Grade(S(EA9Skill::LifeSupport));
	}
}

FA9CrewFile* A9Crew::File()
{
	FA9CareerFile* C = A9Career::File();
	if (!C) { return nullptr; }
	FA9CrewFile& F = C->Crew;
	CrewShape(F);
	// Üs kuruluysa program saatini üs ilerletir; üs yeniden başlarsa geçen günler kaybolmaz.
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	const double Base = B.bFounded ? B.Hours / 24.0 : 0.0;
	if (Base < F.BaseDay) { F.Extra += F.BaseDay; }
	F.BaseDay = Base;
	Sync(F);
	return &F;
}

void A9Crew::Changed() { A9Career::Changed(); }
int32 A9Crew::At(const FA9CrewFile& F, bool bBackup, int32 Post) { const TArray<int32>& L = bBackup ? F.Backup : F.Prime; return L.IsValidIndex(Post) ? L[Post] : -1; }

TArray<int32> A9Crew::Members(const FA9CrewFile& F, bool bBackup)
{
	TArray<int32> R;
	for (const int32 P : bBackup ? F.Backup : F.Prime) { if (P >= 0) { R.AddUnique(P); } }
	return R;
}

bool A9Crew::MayTake(const FA9CrewFile& F, bool bBackup, int32 Post, int32 P)
{
	if (P < 0) { return true; }
	if (Fit(F, P, Post) < 2 || (bBackup ? F.Prime : F.Backup).Contains(P)) { return false; }
	int32 Held = 0;
	for (int32 q = 0; q < Posts; ++q) { Held += q != Post && At(F, bBackup, q) == P ? 1 : 0; }
	// Komutan aynı anda pilotluk yapmaz: karar verenin elleri boş olmalı.
	const int32 Other = Post == 0 ? 1 : (Post == 1 ? 0 : -1);
	return Held < MaxPosts && (Other < 0 || At(F, bBackup, Other) != P);
}

bool A9Crew::Assign(FA9CrewFile& F, bool bBackup, int32 Post, int32 P)
{
	CrewShape(F);
	if (Post < 0 || Post >= Posts || !MayTake(F, bBackup, Post, P)) { return false; }
	int32& Slot = (bBackup ? F.Backup : F.Prime)[Post];
	if (Slot != P) { Slot = P; F.Signed = FDateTime(0); F.bCertified = false; }
	return true;
}

FA9CrewCheck A9Crew::Check(const FA9CrewFile& F, bool bBackup)
{
	FA9CrewCheck C;
	const TArray<int32> Crew = Members(F, bBackup);
	C.People = Crew.Num();
	int32 Empty = 0;
	for (int32 q = 0; q < Posts; ++q) { Empty += At(F, bBackup, q) < 0 ? 1 : 0; }
	if (Empty) { C.Missing.Add(FString::Printf(TEXT("Posts without a person: %d"), Empty)); }
	else if (Crew.Num() < MinCrew) { C.Missing.Add(FString::Printf(TEXT("A crew has at least %d people"), MinCrew)); }
	for (const int32 P : Crew) { if (People()[P].Medical == 3 && !bBackup) { C.Missing.Add(FString(People()[P].Name) + TEXT(": ") + TEXT("medical decision pending")); } }
	for (int32 s = 0; s < Skills && Crew.Num() > 0; ++s)
	{
		int32 N = 0;
		for (const int32 P : Crew) { N += Level(F, P, s) >= 2 ? 1 : 0; }
		if (N == 0) { C.None.Add(static_cast<EA9Skill>(s)); } else if (N == 1) { C.Single.Add(static_cast<EA9Skill>(s)); }
	}
	return C;
}

TArray<FA9CrewNote> A9Crew::Notes(const TArray<int32>& Crew)
{
	TArray<FA9CrewNote> Bad, Good;
	auto Pair = [](int32 A, int32 B) { return CrewName(A) + TEXT(" / ") + CrewName(B); };
	bool bAnyLead = false;
	for (int32 a = 0; a < Crew.Num(); ++a)
	{
		const int32 A = Crew[a];
		bAnyLead |= CrewTrait(A, TrLead) >= 3;
		for (int32 b = a + 1; b < Crew.Num(); ++b)
		{
			const int32 B = Crew[b];
			if (TakesCharge(A) && TakesCharge(B)) { Bad.Add({ Pair(A, B), TEXT("Both gave orders in the group exercise. The others waited to see which one counted.") }); }
			if (People()[A].Unit == People()[B].Unit) { Good.Add({ Pair(A, B), TEXT("They have worked together before and needed few words."), true }); }
			if (FMath::Min(People()[A].English, People()[B].English) <= 2 && People()[A].English + People()[B].English <= 5) { Bad.Add({ Pair(A, B), TEXT("Several radio calls had to be repeated between them.") }); }
		}
		if (CrewTrait(A, TrTalk) <= 2 && !TakesCharge(A)) { Bad.Add({ CrewName(A), TEXT("Noticed a problem and reported it late.") }); }
		if (CrewTrait(A, TrSmall) <= 2) { Bad.Add({ CrewName(A), TEXT("Spent every free hour alone after the second day.") }); }
		if (CrewTrait(A, TrTeam) >= 4 && CrewTrait(A, TrTalk) >= 4) { Good.Add({ CrewName(A), TEXT("Others came to this person when they disagreed."), true }); }
		if (CrewTrait(A, TrEndure) >= 4 && CrewTrait(A, TrSmall) >= 4) { Good.Add({ CrewName(A), TEXT("Kept the same mood and the same routine until the last day."), true }); }
	}
	if (Crew.Num() >= MinCrew && !bAnyLead) { Bad.Insert({ FString(TEXT("Whole crew")), TEXT("When the instructor stayed silent, nobody made the decision.") }, 0); }
	// Önce sürtünme, sonra iyi işaretler; ikisi de görünür kalsın.
	TArray<FA9CrewNote> R;
	for (int32 i = 0; i < FMath::Min(3, Bad.Num()); ++i) { R.Add(Bad[i]); }
	for (int32 i = 0; i < Good.Num() && R.Num() < 5; ++i) { R.Add(Good[i]); }
	return R;
}

bool A9Crew::IsSigned(const FA9CrewFile& F) { return F.Signed.GetTicks() != 0; }
bool A9Crew::Sign(FA9CrewFile& F)
{
	if (IsSigned(F) || !Check(F, false).Ready() || !Check(F, true).Ready()) { return false; }
	F.Signed = FDateTime::Now();
	return true;
}

const TCHAR* A9Crew::StatusOf(const FA9CrewFile& F, int32 P)
{
	const bool bPrime = F.Prime.Contains(P), bBack = F.Backup.Contains(P);
	if (!bPrime && !bBack) { return TEXT("Not selected"); }
	if (!IsSigned(F)) { return bPrime ? TEXT("Proposed, prime crew") : TEXT("Proposed, backup crew"); }
	return bPrime ? TEXT("Selected candidate, prime crew") : TEXT("Selected candidate, backup crew");
}

FString A9Crew::Summary()
{
	const FA9CrewFile* F = File();
	if (!F) { return FString(); }
	if (F->bCertified) { return FString::Printf(TEXT("Certified to Fly. %d Flights Together"), F->Flights.Num()); }
	if (IsSigned(*F)) { return F->Courses.Num() ? TEXT("In Training") : TEXT("The Crew Is Signed. Training Comes Next"); }
	const int32 N = Members(*F, false).Num() + Members(*F, true).Num();
	return N ? FString::Printf(TEXT("%d People Proposed. Not Signed Yet"), N) : FString(TEXT("Choose the People Who Will Fly. 24 Candidates"));
}

bool A9Crew::SelfTest(FString& Out)
{
	const TArray<FA9Candidate>& L = People();
	FString Bad;
	bool bOk = L.Num() == 24;
	FA9CrewFile F;
	CrewShape(F);
	int32 Per[Posts] = {}, BestSum = 0;
	for (int32 p = 0; p < L.Num(); ++p)
	{
		int32 Posted = 0, Top = 0, Sum = 0;
		for (int32 q = 0; q < Posts; ++q) { const bool b = Fit(F, p, q) == 2; Per[q] += b ? 1 : 0; Posted += b ? 1 : 0; }
		for (int32 s = 0; s < Skills; ++s) { const int32 V = SkillOf(p, static_cast<EA9Skill>(s)); Top += V >= 3 ? 1 : 0; Sum += V; }
		BestSum = FMath::Max(BestSum, Sum);
		// Herkes en az bir göreve yeter, kimse hepsine yetmez.
		if (Posted < 1 || Posted > 3 || Top > 5) { bOk = false; Bad += FString(L[p].Name) + TEXT(" "); }
		for (int32 o = 0; o < L.Num(); ++o)
		{
			bool bOver = o != p;
			for (int32 s = 0; s < Skills && bOver; ++s) { bOver = SkillOf(p, static_cast<EA9Skill>(s)) > SkillOf(o, static_cast<EA9Skill>(s)); }
			if (bOver) { bOk = false; Bad += TEXT("ustun:") + FString(L[p].Name) + TEXT(" "); }
		}
	}
	for (int32 q = 0; q < Posts; ++q) { if (Per[q] < 3) { bOk = false; Bad += FString::Printf(TEXT("az:%s "), PostName(q)); } }
	bOk &= !Check(F, false).Ready() && !Sign(F);
	CrewFill(F);
	bOk &= Check(F, false).Ready() && Check(F, true).Ready() && Sign(F) && IsSigned(F);
	const int32 Lead = At(F, false, 0);
	bOk &= !MayTake(F, true, 0, Lead) && !MayTake(F, false, 1, Lead);          // iki ekipte ve komutan + pilot olamaz
	bOk &= Assign(F, false, 3, -1) && !IsSigned(F) && !Check(F, false).Ready();   // değişiklik imzayı siler
	const TArray<FA9CrewNote> Clash = Notes({ 0, 8 });                            // Rosendahl ve Bellandi
	bOk &= Clash.Num() > 0 && !Clash[0].bGood;
	Out = FString::Printf(TEXT("%d aday, gorev basina %d/%d/%d/%d/%d/%d, en yuksek toplam %d %s"), L.Num(), Per[0], Per[1], Per[2], Per[3], Per[4], Per[5], BestSum, *Bad);
	return bOk;
}
