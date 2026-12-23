// A9CrewGrowth.cpp

#include "Crew/A9CrewGrowth.h"

#include "Living/A9LunarMemory.h"

namespace
{
	// Bir düzeyden ötekine: tam bir kursun değeri. Uzmanlık (3 -> 4) kursla değil, işle gelir.
	const float LevelNeed[4] = { 10.f, 20.f, 40.f, 80.f }, CourseDays[3] = { 14.f, 21.f, 42.f };
	constexpr float RefreshDays = 3.f, BasicDays = 28.f, MissionDays = 21.f, SameWindow = 90.f;
	constexpr int32 ExpertDeeds = 3;

	/** Bir iş hangi görev yerinin hangi becerisini kullanır; Weight 1 işi yapan, 0.3 yanında bulunan. */
	struct FCrewDuty { EA9CrewDeed Deed; EA9CrewPost Post; EA9Skill Skill; float Weight; };
	const FCrewDuty Duties[] = {
		{ EA9CrewDeed::Launch, EA9CrewPost::Pilot, EA9Skill::Pilot, 0.6f }, { EA9CrewDeed::Launch, EA9CrewPost::Engineer, EA9Skill::Mechanical, 0.3f },
		{ EA9CrewDeed::Docking, EA9CrewPost::Pilot, EA9Skill::Pilot, 1.f }, { EA9CrewDeed::Docking, EA9CrewPost::Commander, EA9Skill::Navigation, 0.6f },
		{ EA9CrewDeed::Landing, EA9CrewPost::Pilot, EA9Skill::Pilot, 1.f }, { EA9CrewDeed::Landing, EA9CrewPost::Commander, EA9Skill::Navigation, 1.f }, { EA9CrewDeed::Landing, EA9CrewPost::Engineer, EA9Skill::Computer, 0.3f },
		{ EA9CrewDeed::Return, EA9CrewPost::Commander, EA9Skill::Navigation, 1.f }, { EA9CrewDeed::Return, EA9CrewPost::Pilot, EA9Skill::Pilot, 0.6f },
		{ EA9CrewDeed::Samples, EA9CrewPost::Science, EA9Skill::Science, 1.f },
		{ EA9CrewDeed::Fault, EA9CrewPost::Engineer, EA9Skill::Electrical, 1.f }, { EA9CrewDeed::Fault, EA9CrewPost::Engineer, EA9Skill::Repair, 1.f },
		{ EA9CrewDeed::HealthWatch, EA9CrewPost::Medical, EA9Skill::Medical, 0.5f }, { EA9CrewDeed::AirWatch, EA9CrewPost::LifeSupport, EA9Skill::LifeSupport, 0.5f } };

	const FA9CrewGrowth* GrowthAt(const FA9CrewFile& F, int32 P) { return F.Growth.IsValidIndex(P) ? &F.Growth[P] : nullptr; }
	FA9CrewGrowth& Grow(FA9CrewFile& F, int32 P)
	{
		while (F.Growth.Num() < A9Crew::People().Num()) { F.Growth.AddDefaulted(); }
		FA9CrewGrowth& G = F.Growth[P];
		while (G.Learned.Num() < A9Crew::Skills) { G.Learned.Add(0.f); }
		while (G.Used.Num() < A9Crew::Skills) { G.Used.Add(0.f); }
		while (G.Done.Num() < A9Crew::Skills) { G.Done.Add(0); }
		return G;
	}
	void Climb(const FA9CrewFile& F, int32 P, int32 S, int32& OutLevel, float& OutLeft)
	{
		const FA9CrewGrowth* G = GrowthAt(F, P);
		OutLevel = A9Crew::SkillOf(P, static_cast<EA9Skill>(S));
		OutLeft = G && G->Learned.IsValidIndex(S) ? G->Learned[S] : 0.f;
		const int32 Deeds = G && G->Done.IsValidIndex(S) ? G->Done[S] : 0;
		while (OutLevel < 4 && OutLeft >= LevelNeed[OutLevel] - 0.001f && (OutLevel < 3 || Deeds >= ExpertDeeds)) { OutLeft -= LevelNeed[OutLevel]; ++OutLevel; }
	}
	void Enter(FA9CrewFile& F, int32 P, int32 S, EA9CrewDeed Deed, int32 Result, float Gain, int32 Flight)
	{
		FA9CrewGrowth& G = Grow(F, P);
		G.Learned[S] += Gain;
		G.Used[S] = static_cast<float>(A9Crew::Day(F));
		if (Flight != 0 && Result > 0) { ++G.Done[S]; }
		FA9CrewEvent E;
		E.Day = G.Used[S]; E.Person = static_cast<uint8>(P); E.Skill = static_cast<uint8>(S); E.Deed = static_cast<uint8>(Deed); E.Result = static_cast<uint8>(Result); E.Gain = Gain; E.Flight = Flight;
		F.Events.Add(E);
		if (F.Events.Num() > A9Crew::EventCap) { F.Events.RemoveAt(0, F.Events.Num() - A9Crew::EventCap); }
	}
	/** Uçuş güvenliğine doğrudan bağlı beceriler daha sık tazelenir. */
	bool Vital(int32 S) { return S == static_cast<int32>(EA9Skill::Pilot) || S == static_cast<int32>(EA9Skill::Repair) || S == static_cast<int32>(EA9Skill::Medical); }
	int32 PostOf(const FA9CrewFile& F, int32 P) { int32 I = F.Prime.Find(P); if (I < 0) { I = F.Backup.Find(P); } return I; }
	/** Görev yerinin ana becerisi: birden çok yol varsa kişinin en iyisi. */
	int32 MainSkill(const FA9CrewFile& F, int32 P, int32 Post)
	{
		auto Best = [&](EA9Skill A, EA9Skill B) { return static_cast<int32>(A9Crew::Level(F, P, static_cast<int32>(A)) >= A9Crew::Level(F, P, static_cast<int32>(B)) ? A : B); };
		switch (static_cast<EA9CrewPost>(Post))
		{
		case EA9CrewPost::Commander: return Best(EA9Skill::Navigation, EA9Skill::Pilot);
		case EA9CrewPost::Pilot: return static_cast<int32>(EA9Skill::Pilot);
		case EA9CrewPost::Engineer: return Best(EA9Skill::Electrical, EA9Skill::Mechanical);
		case EA9CrewPost::Medical: return static_cast<int32>(EA9Skill::Medical);
		case EA9CrewPost::Science: return static_cast<int32>(EA9Skill::Science);
		default: return static_cast<int32>(EA9Skill::LifeSupport);
		}
	}
	TArray<int32> Everyone(const FA9CrewFile& F) { TArray<int32> L = A9Crew::Members(F, false); L.Append(A9Crew::Members(F, true)); return L; }
}

double A9Crew::Day(const FA9CrewFile& F) { return F.Extra + F.BaseDay; }
bool A9Crew::BaseRuns() { return A9LunarMemory::Get().Base.bFounded; }

void A9Crew::Sync(FA9CrewFile& F)
{
	const double Now = Day(F);
	for (int32 i = F.Courses.Num() - 1; i >= 0; --i)
	{
		const FA9CrewCourse C = F.Courses[i];
		if (Now < C.Start + C.Days - 0.01) { continue; }
		F.Courses.RemoveAt(i);
		FA9CrewGrowth& G = Grow(F, C.Person);
		G.TrainingDays += C.Days;
		if (C.Subject >= SubjectBasic) { G.Stage = FMath::Max<uint8>(G.Stage, C.Subject - SubjectBasic + 1); if (C.Subject == SubjectMission) { for (float& U : G.Used) { U = static_cast<float>(Now); } } continue; }
		int32 L = 0;
		float Left = 0.f;
		Climb(F, C.Person, C.Subject, L, Left);
		Enter(F, C.Person, C.Subject, C.bRefresher ? EA9CrewDeed::Refresher : EA9CrewDeed::Course, 1, C.bRefresher || L >= 3 ? 0.f : LevelNeed[L] - Left, 0);
		// Öğretmek de öğretir, ama az; öğretenin bilgisi de tazelenir.
		if (C.Mentor >= 0) { Enter(F, C.Mentor, C.Subject, EA9CrewDeed::Taught, 1, 3.f, 0); }
	}
}

bool A9Crew::Pass(FA9CrewFile& F, double Days)
{
	if (Days <= 0.0) { return false; }
	F.Extra += Days;
	Sync(F);
	return true;
}

int32 A9Crew::Level(const FA9CrewFile& F, int32 P, int32 S) { int32 L = 0; float Left = 0.f; Climb(F, P, S, L, Left); return L; }
float A9Crew::Progress(const FA9CrewFile& F, int32 P, int32 S) { int32 L = 0; float Left = 0.f; Climb(F, P, S, L, Left); return L >= 4 ? 1.f : FMath::Clamp(Left / LevelNeed[L], 0.f, 1.f); }
EA9Ready A9Crew::Ready(const FA9CrewFile& F, int32 P, int32 S)
{
	const FA9CrewGrowth* G = GrowthAt(F, P);
	const double Since = Day(F) - (G && G->Used.IsValidIndex(S) ? G->Used[S] : 0.f), Good = Vital(S) ? 120.0 : 240.0;
	return Since <= Good ? EA9Ready::Current : (Since <= Good * 1.5 ? EA9Ready::Due : EA9Ready::Lapsed);
}
int32 A9Crew::Working(const FA9CrewFile& F, int32 P, int32 S) { const int32 L = Level(F, P, S); return L >= 2 && Ready(F, P, S) == EA9Ready::Lapsed ? L - 1 : L; }
const TCHAR* A9Crew::ReadyName(EA9Ready R) { return R == EA9Ready::Current ? TEXT("Current") : (R == EA9Ready::Due ? TEXT("Refresher due") : TEXT("Lapsed")); }
const TCHAR* A9Crew::DeedName(EA9CrewDeed D)
{
	static const TCHAR* N[] = { TEXT("Completed a course"), TEXT("Completed a refresher"), TEXT("Taught a colleague"), TEXT("Launch to orbit"), TEXT("Docking"), TEXT("Landed on the Moon"), TEXT("Return through the atmosphere"), TEXT("Collected samples"), TEXT("Handled a fault"), TEXT("Watched crew health"), TEXT("Watched air and water"), TEXT("Led the crew") };
	return N[FMath::Clamp(static_cast<int32>(D), 0, static_cast<int32>(EA9CrewDeed::Count) - 1)];
}

const FA9CrewCourse* A9Crew::CourseOf(const FA9CrewFile& F, int32 P) { return F.Courses.FindByPredicate([P](const FA9CrewCourse& C) { return C.Person == P; }); }
bool A9Crew::Busy(const FA9CrewFile& F, int32 P) { return F.Courses.ContainsByPredicate([P](const FA9CrewCourse& C) { return C.Person == P || C.Mentor == P; }); }

TArray<int32> A9Crew::Mentors(const FA9CrewFile& F, int32 P, int32 S)
{
	TArray<int32> R;
	const int32 L = Level(F, P, S);
	for (const int32 M : Everyone(F)) { if (M != P && !Busy(F, M) && Working(F, M, S) >= 3 && Working(F, M, S) > L) { R.Add(M); } }
	R.StableSort([&](int32 A, int32 B) { return Working(F, A, S) > Working(F, B, S); });
	return R;
}

FA9CoursePlan A9Crew::Plan(const FA9CrewFile& F, int32 P, int32 Subject, int32 Mentor)
{
	FA9CoursePlan R;
	const int32 Stage = GrowthAt(F, P) ? GrowthAt(F, P)->Stage : 0;
	if (!IsSigned(F) || PostOf(F, P) < 0) { R.Refused = TEXT("Only a signed crew can train"); return R; }
	if (Busy(F, P)) { R.Refused = TEXT("This person is busy"); }
	if (Subject >= SubjectBasic)
	{
		R.Days = Subject == SubjectBasic ? BasicDays : MissionDays;
		if (Stage != Subject - SubjectBasic) { R.Refused = TEXT("Not the next step"); }
		return R;
	}
	const int32 L = Level(F, P, Subject);
	R.bRefresher = Ready(F, P, Subject) != EA9Ready::Current && L >= 2;
	R.To = R.bRefresher ? L : L + 1;
	R.Days = R.bRefresher ? RefreshDays : (L < 3 ? CourseDays[L] : 0.f);
	if (!R.bRefresher && L >= 3) { R.Refused = L >= 4 ? TEXT("Already an expert") : TEXT("Only real work leads to expert level"); return R; }
	// Merkez eğitmeni her derse yeter; iyi bir usta yanında ders daha kısa sürer.
	if (Mentor >= 0)
	{
		if (!Mentors(F, P, Subject).Contains(Mentor)) { R.Refused = TEXT("This mentor cannot teach it now"); }
		R.Days = FMath::CeilToFloat(R.Days * (Working(F, Mentor, Subject) >= 4 ? 0.7f : 0.85f));
	}
	if (Stage < 1 && R.Refused.IsEmpty()) { R.Refused = TEXT("Basic training comes first"); }
	int32 Taken = 0;
	for (const FA9CrewCourse& C : F.Courses) { Taken += C.Subject < SubjectBasic ? 1 : 0; }
	if (Taken >= Seats && R.Refused.IsEmpty()) { R.Refused = TEXT("All four training places are taken"); }
	return R;
}

bool A9Crew::Enrol(FA9CrewFile& F, int32 P, int32 Subject, int32 Mentor)
{
	const FA9CoursePlan N = Plan(F, P, Subject, Mentor);
	if (!N.Refused.IsEmpty()) { return false; }
	FA9CrewCourse C;
	C.Person = static_cast<uint8>(P); C.Subject = static_cast<uint8>(Subject); C.Mentor = Subject < SubjectBasic ? Mentor : -1; C.Start = static_cast<float>(Day(F)); C.Days = N.Days; C.bRefresher = N.bRefresher;
	F.Courses.Add(C);
	return true;
}

int32 A9Crew::NextStage(const FA9CrewFile& F)
{
	int32 Low = 2;
	for (const int32 P : Everyone(F)) { Low = FMath::Min<int32>(Low, GrowthAt(F, P) ? GrowthAt(F, P)->Stage : 0); }
	return Low >= 2 ? -1 : SubjectBasic + Low;
}

int32 A9Crew::EnrolAll(FA9CrewFile& F)
{
	const int32 Subject = NextStage(F);
	int32 N = 0;
	if (Subject >= 0) { for (const int32 P : Everyone(F)) { N += Enrol(F, P, Subject, -1) ? 1 : 0; } }
	return N;
}

TArray<FString> A9Crew::CertifyNeeds(const FA9CrewFile& F)
{
	TArray<FString> R;
	if (!IsSigned(F)) { R.Add(TEXT("Sign the crew assignment first")); return R; }
	const int32 Next = NextStage(F);
	if (Next == SubjectBasic) { R.Add(TEXT("Basic training is not complete")); }
	else if (Next == SubjectMission) { R.Add(TEXT("Mission training is not complete")); }
	for (int32 q = 0; q < Posts; ++q)
	{
		const int32 P = At(F, false, q);
		if (P < 0) { continue; }
		if (People()[P].Medical == 3) { R.Add(FString(People()[P].Name) + TEXT(": ") + TEXT("medical decision pending")); }
		if (Working(F, P, MainSkill(F, P, q)) < 2) { R.Add(FString(People()[P].Name) + TEXT(": ") + TEXT("main skill needs training")); }
		else if (Ready(F, P, MainSkill(F, P, q)) == EA9Ready::Lapsed) { R.Add(FString(People()[P].Name) + TEXT(": ") + TEXT("refresher needed")); }
	}
	for (const int32 P : Members(F, false)) { if (Busy(F, P)) { R.Add(FString(People()[P].Name) + TEXT(": ") + TEXT("still in training")); } }
	return R;
}

bool A9Crew::Certify(FA9CrewFile& F)
{
	if (F.bCertified || CertifyNeeds(F).Num()) { return false; }
	F.bCertified = true;
	return true;
}

int32 A9Crew::Flying(const FA9CrewFile& F, int32 Post)
{
	if (!F.bCertified) { return -1; }
	const int32 A = At(F, false, Post), B = At(F, true, Post);
	return A >= 0 && !Busy(F, A) ? A : (B >= 0 && !Busy(F, B) ? B : -1);
}

int32 A9Crew::FlightDone(FA9CrewFile& F, const FString& Title, int32 Points, bool bPassed, float Hours, const TArray<FA9CrewTask>& Tasks)
{
	Sync(F);
	FA9CrewFlight N;
	bool bAny = false;
	for (int32 q = 0; q < Posts; ++q) { N.Crew.Add(Flying(F, q)); bAny |= N.Crew[q] >= 0; }
	F.Extra += Hours / 24.0;
	if (!bAny) { return 0; }
	N.Number = ++F.FlightCount; N.Day = static_cast<float>(Day(F)); N.Hours = Hours; N.Title = Title; N.Points = Points; N.bPassed = bPassed;
	for (const FA9CrewTask& T : Tasks)
	{
		for (const FCrewDuty& D : Duties)
		{
			const int32 P = N.Crew[static_cast<int32>(D.Post)];
			if (D.Deed != T.Deed || P < 0) { continue; }
			// Aynı iş kısa sürede tekrarlandıkça daha az öğretir.
			int32 Same = 0;
			for (const FA9CrewEvent& E : F.Events) { Same += E.Person == P && E.Skill == static_cast<uint8>(D.Skill) && E.Deed == static_cast<uint8>(T.Deed) && E.Day > N.Day - SameWindow ? 1 : 0; }
			Enter(F, P, static_cast<int32>(D.Skill), T.Deed, T.Result, 8.f * D.Weight * (T.Result == 0 ? 0.5f : (T.Result == 2 ? 1.5f : 1.f)) / (1.f + 0.35f * Same), N.Number);
		}
	}
	F.Flights.Add(N);
	if (F.Flights.Num() > FlightCap) { F.Flights.RemoveAt(0); }
	Sync(F);
	return N.Number;
}

FString A9Crew::Report(const FString& Title, int32 Points, bool bPassed, float Hours, const TArray<FA9CrewTask>& Tasks)
{
	FA9CrewFile* F = File();
	if (!F || !F->bCertified) { return FString(); }
	const int32 N = FlightDone(*F, Title, Points, bPassed, Hours, Tasks);
	Changed();
	return N ? FString::Printf(TEXT("Flight %d is in the crew's record"), N) : FString();
}

FString A9Crew::Lesson(const FA9CrewFile& F, const FA9CrewFlight& L, int32 P)
{
	int32 Bad = 0, Clean = 0, Any = 0;
	for (const FA9CrewEvent& E : F.Events) { if (E.Flight == L.Number && E.Person == P) { ++Any; Bad += E.Result == 0 ? 1 : 0; Clean += E.Result == 2 ? 1 : 0; } }
	if (Bad) { return TEXT("Go through the failed part again in the simulator."); }
	if (Clean) { return TEXT("Clean work. Can show others how it is done."); }
	return Any ? TEXT("Did the job. Nothing to correct.") : TEXT("No task of their own on this flight.");
}

int32 A9Crew::Advice(const FA9CrewFile& F, int32 P)
{
	const int32 Post = PostOf(F, P);
	if (Post < 0) { return -1; }
	const int32 Main = MainSkill(F, P, Post);
	if (Ready(F, P, Main) != EA9Ready::Current) { return Main; }
	for (int32 S = 0; S < Skills; ++S) { if (Level(F, P, S) >= 3 && Ready(F, P, S) != EA9Ready::Current) { return S; } }
	if (Level(F, P, Main) < 3) { return Main; }
	// Ana iş sağlamsa: ekipte yalnız bir kişinin bildiği iş.
	const FA9CrewCheck C = Check(F, F.Backup.Contains(P));
	for (const EA9Skill S : C.None) { return static_cast<int32>(S); }
	for (const EA9Skill S : C.Single) { if (Level(F, P, static_cast<int32>(S)) < 2) { return static_cast<int32>(S); } }
	return -1;
}

int32 A9Crew::FlightsOf(const FA9CrewFile& F, int32 P, bool bPassedOnly) { int32 N = 0; for (const FA9CrewFlight& L : F.Flights) { N += L.Crew.Contains(P) && (L.bPassed || !bPassedOnly) ? 1 : 0; } return N; }

const TCHAR* A9Crew::StageName(const FA9CrewFile& F, int32 P)
{
	if (PostOf(F, P) < 0) { return TEXT("Not selected"); }
	if (!IsSigned(F)) { return TEXT("Proposed"); }
	const int32 Stage = GrowthAt(F, P) ? GrowthAt(F, P)->Stage : 0;
	if (Stage >= 2) { return F.bCertified && F.Prime.Contains(P) ? TEXT("Flight certified") : TEXT("Mission qualified"); }
	const FA9CrewCourse* C = CourseOf(F, P);
	if (C && C->Subject == SubjectBasic) { return TEXT("Basic training"); }
	return Stage == 1 ? TEXT("Mission training") : TEXT("Selected candidate");
}

const TCHAR* A9Crew::RankName(const FA9CrewFile& F, int32 P)
{
	const int32 N = FlightsOf(F, P, true);
	int32 Led = 0, Experts = 0;
	for (const FA9CrewFlight& L : F.Flights) { Led += L.bPassed && L.Crew.Num() && L.Crew[0] == P ? 1 : 0; }
	for (int32 S = 0; S < Skills; ++S) { Experts += Level(F, P, S) >= 4 ? 1 : 0; }
	if (N >= 10 && Experts >= 1) { return TEXT("Exploration veteran"); }
	if (Led >= 3) { return TEXT("Proven commander"); }
	if (N >= 4 && Experts >= 1) { return TEXT("Senior specialist"); }
	return N >= 1 ? TEXT("Flight experienced") : TEXT("");
}

TArray<A9Crew::FPaper> A9Crew::Papers(const FA9CrewFile& F, int32 P)
{
	const int32 Stage = GrowthAt(F, P) ? GrowthAt(F, P)->Stage : 0, Safe = FlightsOf(F, P, true);
	auto Lv = [&](EA9Skill S) { return Working(F, P, static_cast<int32>(S)); };
	auto Did = [&](EA9CrewDeed D) { int32 N = 0; for (const FA9CrewEvent& E : F.Events) { N += E.Person == P && E.Deed == static_cast<uint8>(D) && E.Result > 0 && E.Flight != 0 ? 1 : 0; } return N; };
	bool bFresh = true;
	for (int32 S = 0; S < Skills; ++S) { bFresh &= Level(F, P, S) < 3 || Ready(F, P, S) != EA9Ready::Lapsed; }
	TArray<FPaper> R;
	R.Add({ TEXT("Spacecraft crew member"), Stage >= 2, TEXT("Finish mission training") });
	if (Lv(EA9Skill::Pilot) >= 2) { R.Add({ TEXT("Lunar landing pilot"), Stage >= 2 && Lv(EA9Skill::Pilot) >= 3 && Did(EA9CrewDeed::Landing) >= 1, TEXT("Land on the Moon as pilot or commander") }); R.Add({ TEXT("Rendezvous pilot"), Stage >= 2 && Lv(EA9Skill::Pilot) >= 3 && Did(EA9CrewDeed::Docking) >= 1, TEXT("Dock once as pilot or commander") }); }
	if (Lv(EA9Skill::Electrical) >= 2 || Lv(EA9Skill::Mechanical) >= 2) { R.Add({ TEXT("Qualified flight engineer"), Stage >= 2 && FMath::Max(Lv(EA9Skill::Electrical), Lv(EA9Skill::Mechanical)) >= 3 && Did(EA9CrewDeed::Fault) >= 1, TEXT("Solve one fault in flight or at the base") }); }
	if (Lv(EA9Skill::Medical) >= 2) { R.Add({ TEXT("Flight surgeon in space"), Stage >= 2 && Lv(EA9Skill::Medical) >= 3 && Did(EA9CrewDeed::HealthWatch) >= 1, TEXT("Look after a crew on one flight") }); }
	if (Lv(EA9Skill::Science) >= 2) { R.Add({ TEXT("Lunar field geologist"), Stage >= 2 && Lv(EA9Skill::Science) >= 3 && Did(EA9CrewDeed::Samples) >= 1, TEXT("Bring back samples from the Moon") }); }
	R.Add({ TEXT("Mars expedition qualified"), Stage >= 2 && Safe >= 3 && bFresh && People()[P].Medical < 2 && Lv(EA9Skill::LifeSupport) >= 2, TEXT("Three safe flights, life support at working level, full medical clearance") });
	return R;
}

float A9Crew::BreakerSeconds()
{
	const FA9CrewFile* F = File();
	const int32 P = F ? Flying(*F, static_cast<int32>(EA9CrewPost::Engineer)) : -1;
	return P < 0 ? 60.f : 90.f - 15.f * Working(*F, P, static_cast<int32>(EA9Skill::Electrical));      // 30-90 sn; ekip yoksa eskisi gibi 60
}

FString A9Crew::OnDuty(EA9CrewPost Post)
{
	const FA9CrewFile* F = File();
	const int32 P = F ? Flying(*F, static_cast<int32>(Post)) : -1;
	if (P < 0) { return FString(); }
	const FString N = People()[P].Name;
	int32 Gap = INDEX_NONE;
	return N.FindLastChar(TEXT(' '), Gap) ? N.Mid(Gap + 1) : N;
}

int32 A9Crew::DutyLevel(EA9CrewPost Post, EA9Skill Skill, int32 Else)
{
	const FA9CrewFile* F = File();
	const int32 P = F ? Flying(*F, static_cast<int32>(Post)) : -1;
	return P < 0 ? Else : Working(*F, P, static_cast<int32>(Skill));
}

float A9Crew::NoticeSeconds() { return 25.f + 5.f * DutyLevel(EA9CrewPost::Engineer, EA9Skill::Electrical, 1); }

void A9Crew::BaseWork(EA9CrewDeed Deed, int32 Result)
{
	FA9CrewFile* F = File();
	if (!F || !F->bCertified) { return; }
	bool bAny = false;
	for (const FCrewDuty& D : Duties)
	{
		const int32 P = D.Deed == Deed ? Flying(*F, static_cast<int32>(D.Post)) : -1;
		if (P < 0) { continue; }
		int32 Same = 0;
		for (const FA9CrewEvent& E : F->Events) { Same += E.Person == P && E.Skill == static_cast<uint8>(D.Skill) && E.Deed == static_cast<uint8>(Deed) && E.Day > Day(*F) - SameWindow ? 1 : 0; }
		Enter(*F, P, static_cast<int32>(D.Skill), Deed, Result, 4.f * D.Weight / (1.f + 0.35f * Same), -1);
		bAny = true;
	}
	if (bAny) { Changed(); }
}

bool A9Crew::GrowthTest(FString& Out)
{
	FString Bad;
	auto Need = [&Bad](bool b, const TCHAR* T) { if (!b) { Bad += FString(T) + TEXT(" "); } };
	FA9CrewFile F;
	for (const bool bBack : { false, true }) { for (int32 q = 0; q < Posts; ++q) { for (int32 p = 0; p < People().Num(); ++p) { if (People()[p].Medical < 3 && !Members(F, bBack).Contains(p) && Assign(F, bBack, q, p)) { break; } } } }
	const int32 Pilot = At(F, false, 1), Lead = At(F, false, 0), Eng = At(F, false, 2), Sci = At(F, false, 4), SkP = static_cast<int32>(EA9Skill::Pilot), SkR = static_cast<int32>(EA9Skill::Robotics), SkE = static_cast<int32>(EA9Skill::Electrical), SkN = static_cast<int32>(EA9Skill::Navigation);
	Need(!Plan(F, Pilot, SkR, -1).Refused.IsEmpty() && Flying(F, 1) < 0, TEXT("imzasiz"));
	Need(Sign(F), TEXT("imza"));
	Need(EnrolAll(F) == 12 && Busy(F, Lead) && !Certify(F), TEXT("temel"));
	Pass(F, 27.0); Need(NextStage(F) == SubjectBasic, TEXT("erken"));
	Pass(F, 1.0); Need(NextStage(F) == SubjectMission && !Busy(F, Lead), TEXT("temel-bitti"));
	// Kurs: bir düzey, süresi dolunca.
	const int32 R0 = Level(F, Pilot, SkR);
	const float Alone = Plan(F, Pilot, SkR, -1).Days;
	Need(Enrol(F, Pilot, SkR, -1), TEXT("kurs")); Pass(F, Alone); Need(Level(F, Pilot, SkR) == R0 + 1, TEXT("kurs-duzey"));
	// Usta yanında daha kısa; usta da meşgul.
	const TArray<int32> M = Mentors(F, Sci, SkE);
	Need(M.Num() > 0 && Plan(F, Sci, SkE, M[0]).Days < Plan(F, Sci, SkE, -1).Days, TEXT("usta"));
	if (M.Num()) { Need(Enrol(F, Sci, SkE, M[0]) && Busy(F, M[0]) && Mentors(F, Pilot, SkE).Contains(M[0]) == false, TEXT("usta-mesgul")); Pass(F, 60.0); }
	// Dört yer.
	int32 Got = 0;
	for (const int32 P : Everyone(F)) { Got += Enrol(F, P, SkR, -1) ? 1 : 0; }
	Need(Got <= Seats, TEXT("yer")); Pass(F, 60.0);
	Need(EnrolAll(F) > 0, TEXT("gorev")); Pass(F, 21.0);
	Need(Certify(F) && Flying(F, 1) == Pilot, TEXT("sertifika"));
	// Deneyim: iş öğretir, tekrar az öğretir, başarısız iniş daha az, süre hiç.
	const TArray<FA9CrewTask> Land = { { EA9CrewDeed::Landing, 1 } };
	const float E0 = F.Growth[Pilot].Learned[SkP], N0 = F.Growth[Lead].Learned[SkN];
	FlightDone(F, TEXT("T"), 70, true, 24.f, Land); const float G1 = F.Growth[Pilot].Learned[SkP] - E0;
	FlightDone(F, TEXT("T"), 70, true, 24.f, Land); const float G2 = F.Growth[Pilot].Learned[SkP] - E0 - G1;
	Need(G1 > 0.f && G2 > 0.f && G2 < G1 && F.Growth[Lead].Learned[SkN] > N0, TEXT("deneyim"));
	const int32 Before = F.Events.Num(); FlightDone(F, TEXT("T"), 0, false, 500.f, {}); Need(F.Events.Num() == Before && F.Flights.Num() == 3, TEXT("sure-ogretmez"));
	{
		int32 Held = 0, Moonfall = 0;
		for (const FPaper& X : Papers(F, Pilot)) { Held += X.bHeld ? 1 : 0; Moonfall += X.bHeld && FCString::Strcmp(X.Name, TEXT("Lunar landing pilot")) == 0 ? 1 : 0; }
		FA9CrewFile Blank;
		int32 None = 0;
		for (const FPaper& X : Papers(Blank, Pilot)) { None += X.bHeld ? 1 : 0; }
		Need(Held >= 1 && None == 0 && (Moonfall == 1 || Working(F, Pilot, static_cast<int32>(EA9Skill::Pilot)) < 3), TEXT("belge"));
	}
	Need(FCString::Strcmp(RankName(F, Pilot), TEXT("Flight experienced")) == 0 && Lesson(F, F.Flights[0], Pilot).Len() > 0, TEXT("unvan"));
	// Tazelik: deneyim kalır, hazırlık düşer, tazeleme geri getirir.
	const int32 L0 = Level(F, Pilot, SkP);
	Pass(F, 200.0); Need(Ready(F, Pilot, SkP) == EA9Ready::Lapsed && Level(F, Pilot, SkP) == L0 && Working(F, Pilot, SkP) == L0 - 1 && Advice(F, Pilot) == SkP, TEXT("tazelik"));
	Need(Plan(F, Pilot, SkP, -1).bRefresher && Enrol(F, Pilot, SkP, -1) && Flying(F, 1) == At(F, true, 1), TEXT("yedek-girer"));
	Pass(F, 3.0); Need(Working(F, Pilot, SkP) == L0 && Flying(F, 1) == Pilot, TEXT("tazeleme"));
	// Uzmanlık yalnız işle.
	FA9CrewFile X = F;
	Grow(X, Eng).Learned[SkR] = 500.f; X.Growth[Eng].Done[SkR] = 0; const int32 Capped = Level(X, Eng, SkR); X.Growth[Eng].Done[SkR] = 3;
	Need(Capped == 3 && Level(X, Eng, SkR) == 4, TEXT("uzman"));
	// Değişiklik sertifikayı siler, geçmişi silmez.
	Assign(F, false, 3, -1); Need(!F.bCertified && F.Flights.Num() == 3 && F.Growth[Pilot].Learned[SkP] > E0, TEXT("degisim"));
	Out = FString::Printf(TEXT("inis kazanci %.1f sonra %.1f, robotik kursu %.0f gun, gun %.0f, defter %d %s"), G1, G2, Alone, Day(F), F.Events.Num(), *Bad);
	return Bad.IsEmpty();
}
