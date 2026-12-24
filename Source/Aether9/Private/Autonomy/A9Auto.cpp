// A9Auto.cpp

#include "Autonomy/A9Auto.h"

#include "Health/A9Health.h"
#include "Industry/A9Geology.h"
#include "Moonbase/A9BaseSim.h"
#include "Moonbase/A9Lab.h"
#include "Operations/A9Operations.h"
#include "Research/A9Tech.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Auto, Log, All);

namespace
{
	using namespace A9Auto;
	constexpr int32 LogMax = 48;
	const int32 BuildOrder[] = { 2, 9, 5, 0, 8, 3, 4, 1, 6, 7 };       // A9Base::NextStep ile aynı sıra

	/** Saat, kim yapabilir (bit), dışarıda mı. */
	struct FJobKind { float Hours; int32 Can; bool bOutside; };
	constexpr int32 cE = 1 << Engineer, cD = 1 << Doctor, cG = 1 << Geologist, cC = 1 << Carrier, cS = 1 << Scout, cK = 1 << Control;
	const FJobKind JobKinds[JobCount] = {
		{ 3.f, cE | cD | cG, true }, { 2.f, cE | cD, true }, { 0.4f, cC | cK, true }, { 1.f, cC | cK, true }, { 1.f, cE | cC, true }, { 1.5f, cC, true }, { 1.f, cE | cK, false }, { 0.1f, cK, false }, { 0.2f, cK, false },
		{ 0.5f, cG | cD, false }, { 0.5f, cG | cD, false }, { 0.1f, cK, false }, { 5.f, cG, true }, { 0.5f, cG, false }, { 0.3f, cG, false }, { 1.f, cE, false }, { 0.5f, cS, true }, { 1.5f, cE | cD, false }, { 2.f, cG | cD, false } };

	int32 Key(uint8 Job, int32 Arg) { return Job * 1000 + Arg; }
	bool HasState(const FA9BaseRecord& B, int32 I, EA9BuildState X) { return B.Buildings[I].State == static_cast<uint8>(X); }

	void Note(FA9BaseRecord& B, const FString& T)
	{
		FA9AutoRecord& A = B.Auto;
		A.Log.Add(FString::Printf(TEXT("DAY %d %02d:00  %s"), 1 + FMath::FloorToInt32(B.Hours / 24.0), FMath::FloorToInt32(FMath::Fmod(B.Hours, 24.0)), *T));
		while (A.Log.Num() > LogMax) { A.Log.RemoveAt(0); }
		UE_LOG(LogA9Auto, Verbose, TEXT("[A9] OTONOM %.0f sa: %s"), B.Hours, *T);
	}

	bool Stormy(const FA9BaseRecord& B)
	{
		const double Now = A9Ops::Today(B);
		const A9Health::FStorm X = A9Health::StormAt(Now);
		const double Since = (Now - X.Start) * 24.0;
		return X.Id >= 0 && Since > -0.5 && Since < 30.0;
	}

	/** İş hâlâ gerekli mi? Oyuncu ya da başka biri yapmış olabilir. */
	bool Wanted(const FA9BaseRecord& B, uint8 Job, int32 Arg)
	{
		const FA9AutoRecord& A = B.Auto;
		const bool bGate = (Job == Order && (A.Limits & NoOrders)) || (Job == Place && (A.Limits & NoBuilding)) || (Job == Field && (A.Limits & NoField)) || ((Job == LabStart || Job == Analyse) && (A.Limits & NoLab));
		if (bGate) { return false; }
		// Makinelerin ve bilgisayarın işi araştırmayla açılır; insanların işi baştan beri kendilerinindir.
		if ((Job == Order && !A9Tech::Has(B, A9Tech::AutoSupply)) || (Job == Place && !A9Tech::Has(B, A9Tech::Settlement)) || (Job == Flight && !A9Tech::Has(B, A9Tech::SelfDriving))) { return false; }
		const EA9CargoState F = static_cast<EA9CargoState>(B.Flight.State);
		switch (Job)
		{
		case Repair: return B.Buildings[Arg].Fault != 0 && (B.Buildings[Arg].Fault == static_cast<uint8>(EA9Fault::Dust) || B.Buildings[Arg].Fault == static_cast<uint8>(EA9Fault::Drift) || B.Parts >= 1.f || (B.Buildings[Arg].Fault == static_cast<uint8>(EA9Fault::Wear) && B.Industry.Works.Cast > 0));
		case Service: return !B.Buildings[Arg].Fault && A9Base::Running(B, static_cast<EA9Building>(Arg)) && A9Base::WearOf(B, Arg) >= A9Base::WearNotice && (Arg == static_cast<int32>(EA9Building::Power) || B.Parts >= 0.25f);
		case CheckIn: { const FA9Crate* X = B.Crates.FindByPredicate([Arg](const FA9Crate& Q) { return Q.Id == Arg; }); return X && X->State == static_cast<uint8>(EA9CrateState::Delivered); }
		case Unload: return F == EA9CargoState::Landed && !A.bLive;
		case Unpack: return A9Base::CanUnpack(B, Arg).IsEmpty();
		case Cable: return HasState(B, Arg, EA9BuildState::Fitted) && A9Base::Running(B, EA9Building::Power);
		case Commission: return HasState(B, Arg, EA9BuildState::Connected) && (!A9Base::Buildings()[Arg].bPressurised || B.Oxygen >= 18.f);
		case Order: return F == EA9CargoState::None || F == EA9CargoState::Unloaded || F == EA9CargoState::Lost;
		case Place: return A.Goal == Expand && A9Base::CanStake(B, Arg).IsEmpty();
		case LabStart: return A9Base::Running(B, EA9Building::Science) && !B.bSaving && A9Lab::CanStart(B, Arg).IsEmpty() && (Arg != A9Lab::Botany || B.Water > 60.f);
		case LabRead: return A9Base::Running(B, EA9Building::Science) && A9Lab::IsReady(B, Arg);
		case Survey: return A9Geo::CanSurvey(B).IsEmpty();
		case Field: return B.Industry.Sites.IsValidIndex(Arg) && !(B.Industry.Sites[Arg].Steps & A9Geo::Core) && B.Industry.Tubes > 0 && A9Geo::Carried(B) < A9Geo::CarryMax && !B.bDark;
		case HandOver: return A9Base::Running(B, EA9Building::Science) && A9Geo::Carried(B) > 0;
		case Analyse: return !B.bSaving && A9Geo::CanAnalyse(B, Arg).IsEmpty();
		case Tubes: return B.Industry.Sites.Num() > 0 && B.Industry.Tubes == 0 && B.Parts >= 3.f && B.Industry.Sites.ContainsByPredicate([](const FA9GeoSite& X) { return !(X.Steps & A9Geo::Core); });
		case Flight: return A9Base::Running(B, EA9Building::Garage) && B.Drone.Harm[0] < 0.4f && !B.bDark && B.Hours - B.Auto.DayAt < 24.0;
		// Ay gecesinde de yapılır: elektrik istemez.
		case Inspect: return Arg != static_cast<int32>(EA9Building::Power) && A9Base::Buildings()[Arg].bPressurised && !B.Buildings[Arg].Fault && A9Base::Running(B, static_cast<EA9Building>(Arg)) && B.Buildings[Arg].Wear > 0.06f && B.Buildings[Arg].Wear < A9Base::WearNotice;
		case Study: return A9Base::Running(B, EA9Building::Science) && (B.Science > 5.f || B.Industry.Sites.Num() > 0);
		default: return false;
		}
	}

	/** Dünya'dan ne lazım? Boş = şimdilik hiçbir şey. */
	bool Manifest(const FA9BaseRecord& B, int32& OutV, TArray<int32>& Out)
	{
		const FA9AutoRecord& A = B.Auto;
		const int32 Big = A9Base::Running(B, EA9Building::Landing) ? 2 : 1, Folk = FMath::Max(1, A9Base::People(B));
		const float More = A.Goal == Stores ? 2.5f : 1.f;
		Out.Reset();
		auto Try = [&](int32 V, int32 Item) { Out.Add(Item); if (!A9Base::CanOrder(B, V, Out).IsEmpty()) { Out.Pop(); return false; } return true; };
		auto Here = [&B](int32 Item) { return B.Crates.ContainsByPredicate([Item](const FA9Crate& X) { return X.Item == Item && X.State != static_cast<uint8>(EA9CrateState::Used); }); };
		TArray<int32> Need;
		if (!B.bRobots && !Here(0)) { Need.Add(0); }
		if (B.Parts < 3.f * More && !Here(14)) { Need.Add(14); }
		if (A9Base::People(B) > 0 || A.Goal == Stores)
		{
			if (B.Oxygen < 90.f * More && !Here(12)) { Need.Add(12); }
			if (A9Base::FoodDays(B) < 25.f * More && !Here(13) && !Here(20)) { Need.Add(Folk > 2 ? 20 : 13); }
			if (B.Water < 60.f * More && !Here(11)) { Need.Add(11); }
		}
		const bool bBuild = A.Goal == Expand && !(A.Limits & NoBuilding);
		// Kimse yokken yedek parça tek başına uçuş etmez: sıradaki yapının uçuşuna biner.
		const bool bUrgent = Need.Contains(0) || Need.Contains(12) || Need.Contains(13) || Need.Contains(20) || Need.Contains(11) || (Need.Num() > 0 && !bBuild);
		if (bBuild)
		{
			// Yapılar sırayla alınır. Sıradakine para yetmiyorsa beklenir: sonraki ve ucuz olana harcanan para üssü yarım bırakır.
			if (Need.Contains(0)) { OutV = Big; Try(Big, 0); }      // önce robotlar: onlarsız hiçbir şey basılmaz
			for (int32 I : BuildOrder)
			{
				const int32 M = A9Base::Buildings()[I].Module;
				if (B.Buildings[I].State >= static_cast<uint8>(EA9BuildState::Unpacking) || Here(M)) { continue; }
				if (A9Base::Buildings()[I].Phase > A9Base::Phase(B) + 1) { break; }
				if (I != BuildOrder[0] && !A9Base::Running(B, EA9Building::Power) && !Here(A9Base::Buildings()[BuildOrder[0]].Module)) { break; }
				const float Kg = A9Base::Items()[M].Kg;
				if (Kg > A9Base::Vehicles()[Big].Kg) { break; }      // ağır çekirdek LANDING-10'u bekler
				OutV = Big;
				if (!Try(Big, M)) { break; }
			}
			// İlk hava ve su, insanlar gelmeden, yaşam alanıyla birlikte yola çıkar.
			if (Out.Contains(A9Base::Buildings()[0].Module)) { for (int32 I : { 12, 13, 11 }) { if (!Need.Contains(I) && !Here(I)) { Need.Add(I); } } }
			if (Out.Num())
			{
				for (int32 I : Need) { if (!Out.Contains(I)) { Try(OutV, I); } }
				// Yalnız küçük kasa çıktıysa ve sırada bekleyen bir yapı varsa da uçuş yapılır: kasa o yapınındır.
				return true;
			}
		}
		if (!bUrgent) { return false; }
		OutV = B.bRobots ? 0 : Big;       // yalnız erzaksa küçük araç yeter
		for (int32 I : Need) { Try(OutV, I); }
		if (Out.Num() == 0 && OutV == 0) { OutV = Big; for (int32 I : Need) { Try(OutV, I); } }
		return Out.Num() > 0;
	}

	float RankOf(const FA9BaseRecord& B, uint8 Job, int32 Arg)
	{
		static const float Base[JobCount] = { 90.f, 60.f, 55.f, 58.f, 50.f, 52.f, 54.f, 65.f, 40.f, 22.f, 30.f, 45.f, 20.f, 32.f, 28.f, 26.f, 12.f, 10.f, 8.f };
		float R = Base[Job];
		if (Job == Repair) { R += B.Buildings[Arg].Fault == static_cast<uint8>(EA9Fault::Leak) ? 8.f : 0.f; }
		if (Job == Service) { R += 20.f * (A9Base::WearOf(B, Arg) - A9Base::WearNotice); }
		const bool bBuild = Job == Unpack || Job == Cable || Job == Commission || Job == Place, bSci = Job >= LabStart && Job <= Tubes;
		if (B.Auto.Goal == Expand && bBuild) { R += 15.f; }
		if (B.Auto.Goal == Science && bSci) { R += 38.f; }
		return R;
	}

	bool AtWork(const FA9BaseRecord& B, int32 W, uint8 Job)
	{
		if (B.Auto.Workers[W].bStopped) { return false; }
		// Üste henüz kimse oturmuyorken: robotların kendi kasası Dünya'dan açılır; ilk yapıları robotlar donatır, denemesini görev kontrol yapar. Bunun için hedef büyümek olmalı.
		const bool bEmpty = !A9Base::Running(B, EA9Building::Habitat) && B.Auto.Goal == Expand;
		if (W == Control && (Job == Unload || Job == CheckIn)) { return !B.bRobots; }
		if (W == Control && Job == Commission) { return bEmpty; }
		if (W == Carrier && Job == Unpack) { return B.bRobots && bEmpty; }
		if (W == Carrier) { return B.bRobots && A9Tech::Has(B, A9Tech::LongArm); }
		if (W > Geologist) { return true; }
		static const EA9Building Home[3] = { EA9Building::Habitat, EA9Building::Medical, EA9Building::Science };      // kim, hangi yapı çalışınca gelir (A9BaseCrew)
		if (!A9Base::Running(B, Home[W])) { return false; }
		if (JobKinds[Job].bOutside && Stormy(B)) { return false; }
		// Arıza uykudan uyandırır; öteki işler iş saatini bekler.
		return Job == Repair || ShiftOf(W, B.Hours) == 0;
	}

	bool Muted(const FA9BaseRecord& B, int32 Q)
	{
		const int32 I = B.Auto.MuteKey.Find(Q);
		return I != INDEX_NONE && B.Auto.MuteTill[I] > B.Hours;
	}

	void Plan(FA9BaseRecord& B)
	{
		FA9AutoRecord& A = B.Auto;
		auto Ask = [&](uint8 Job, int32 Arg)
		{
			if (!Wanted(B, Job, Arg) || Muted(B, Key(Job, Arg)) || A.Tasks.ContainsByPredicate([Job, Arg](const FA9AutoTask& T) { return T.Job == Job && T.Arg == Arg; })) { return; }
			FA9AutoTask& T = A.Tasks.AddDefaulted_GetRef();
			T.Id = A.NextId++;
			T.Job = Job; T.Arg = Arg; T.Need = JobKinds[Job].Hours;
		};
		for (int32 I = 0; I < A9Base::N; ++I) { Ask(Repair, I); Ask(Service, I); Ask(Unpack, I); Ask(Cable, I); Ask(Commission, I); }
		for (const FA9Crate& X : B.Crates) { if (X.State == static_cast<uint8>(EA9CrateState::Delivered)) { Ask(CheckIn, X.Id); } }
		Ask(Unload, 0);
		for (int32 I : BuildOrder) { if (Wanted(B, Place, I)) { Ask(Place, I); break; } }
		{ int32 V = 0; TArray<int32> L; if (Wanted(B, Order, 0) && Manifest(B, V, L)) { Ask(Order, 0); } }
		for (int32 I = 0; I < A9Lab::Count; ++I) { Ask(LabRead, I); if (I != A9Lab::Telescope && I != A9Lab::Physics) { Ask(LabStart, I); } }
		Ask(Survey, 0);
		for (int32 I = 0; I < B.Industry.Sites.Num(); ++I) { if (Wanted(B, Field, I)) { Ask(Field, I); break; } }
		for (int32 I = 0; I < B.Industry.Sites.Num(); ++I) { if (Wanted(B, Analyse, I)) { Ask(Analyse, I); break; } }
		Ask(HandOver, 0); Ask(Tubes, 0);
		int32 Worst = -1;
		for (int32 I = 0; I < A9Base::N; ++I) { if (Wanted(B, Inspect, I) && !Muted(B, Key(Inspect, I)) && (Worst < 0 || B.Buildings[I].Wear > B.Buildings[Worst].Wear)) { Worst = I; } }
		if (Worst >= 0 && !A.Tasks.ContainsByPredicate([](const FA9AutoTask& T) { return T.Job == Inspect; })) { Ask(Inspect, Worst); }
		Ask(Study, 0); Ask(Study, 1);
	}

	/** Bu iş bir süre yeniden istenmez. */
	void Hush(FA9BaseRecord& B, uint8 Job, int32 Arg, double Hours)
	{
		for (int32 q = B.Auto.MuteKey.Num() - 1; q >= 0; --q) { if (B.Auto.MuteTill[q] <= B.Hours || B.Auto.MuteKey[q] == Key(Job, Arg)) { B.Auto.MuteKey.RemoveAt(q); B.Auto.MuteTill.RemoveAt(q); } }
		B.Auto.MuteKey.Add(Key(Job, Arg));
		B.Auto.MuteTill.Add(B.Hours + Hours);
	}

	/** Biten iş: üssün kendi kuralı çalışır. false = koşul kalmadı. */
	bool Apply(FA9BaseRecord& B, const FA9AutoTask& T, TArray<FString>& Out)
	{
		FString Why;
		switch (T.Job)
		{
		case Repair: if (!A9Base::Repair(B, T.Arg, Why)) { return false; } Out.Add(Why); return true;
		case Service: return A9Base::Service(B, T.Arg, Why);
		case CheckIn: return A9Base::Register(B, T.Arg);
		case Unload:
			// Üs sahnesi kapalıyken kasalar iniş aracının çevresine dizilir.
			for (FA9Crate& X : B.Crates)
			{
				if (X.State != static_cast<uint8>(EA9CrateState::Aboard)) { continue; }
				X.State = static_cast<uint8>(EA9CrateState::Delivered);
				X.At = B.Flight.Target + FRotator(0.0, X.Id * 37.0, 0.0).Vector() * 900.0;
			}
			B.Flight.State = static_cast<uint8>(EA9CargoState::Unloaded);
			return true;
		case Unpack: return A9Base::Unpack(B, T.Arg);
		case Cable: if (!Wanted(B, Cable, T.Arg)) { return false; } B.Buildings[T.Arg].bCabled = true; B.Buildings[T.Arg].State = static_cast<uint8>(EA9BuildState::Connected); return true;
		case Commission: if (!A9Base::Commission(B, T.Arg)) { return false; } Out.Add(FString::Printf(TEXT("%s works"), A9Base::Buildings()[T.Arg].Code)); return true;
		case Order: { int32 V = 0; TArray<int32> L; if (!Manifest(B, V, L) || !A9Base::Order(B, V, L)) { return false; } Out.Add(FString::Printf(TEXT("Mission control ordered a %s from Earth"), A9Base::Vehicles()[V].Name)); return true; }
		case Place: B.Auto.PlaceWish = T.Arg; return true;
		case LabStart: return A9Lab::Start(B, T.Arg);
		case LabRead: { const FString R = A9Lab::Collect(B, T.Arg); if (R.IsEmpty()) { return false; } B.Science += 1.f; Note(B, R);
			// Aynı deney hemen yinelenmez: su sayımı haftada bir, kimya on günde bir, öteki birimler iki günde bir.
			Hush(B, LabStart, T.Arg, T.Arg == A9Lab::Biology ? 168.0 : T.Arg == A9Lab::Chemistry ? 240.0 : 48.0);
			return true; }
		case Survey: return A9Geo::StartSurvey(B);
		case Field: { bool bAny = false; for (int32 X : { A9Geo::Spectrum, A9Geo::Magnet, A9Geo::Core }) { bAny |= A9Geo::Measure(B, T.Arg, X); } return bAny; }
		case HandOver: return A9Geo::HandOver(B) > 0;
		case Analyse: return A9Geo::Analyse(B, T.Arg);
		case Tubes: return A9Geo::MakeTubes(B);
		case Flight: ++B.Drone.Flights; B.Drone.Hours += 0.5f; B.Drone.Shots += 4; B.Science += 0.5f; return true;
		case Inspect: B.Buildings[T.Arg].Wear = FMath::Max(0.f, B.Buildings[T.Arg].Wear - 0.02f); Hush(B, Inspect, T.Arg, 40.0); return true;      // temizlik, sıkma: parça istemez, bakımın yerini tutmaz
		case Study: B.Science += 0.4f; Hush(B, Study, T.Arg, 16.0); return true;
		default: return false;
		}
	}

	void Step(FA9BaseRecord& B, float H, TArray<FString>& Out)
	{
		FA9AutoRecord& A = B.Auto;
		while (A.Workers.Num() < WorkerCount) { A.Workers.AddDefaulted(); }
		if (A.DayAt <= 0.0) { A.DayAt = B.Hours; A.DayDug = B.DugT; A.DayScience = B.Science; A.DayJobs = A.Finished; }
		// Gerekliliği kalmayan işler düşer.
		for (int32 I = A.Tasks.Num() - 1; I >= 0; --I)
		{
			const FA9AutoTask& T = A.Tasks[I];
			if (Wanted(B, T.Job, T.Arg)) { continue; }
			if (T.Who >= 0) { A.Workers[T.Who].Task = 0; }
			A.Tasks.RemoveAt(I);
		}
		Plan(B);
		for (FA9AutoTask& T : A.Tasks) { T.Rank = RankOf(B, T.Job, T.Arg) + (T.bFirst ? 500.f : 0.f); }
		for (int32 W = 0; W < WorkerCount; ++W)
		{
			FA9AutoWorker& X = A.Workers[W];
			float Left = H;
			for (int32 Guard = 0; Left > 0.f && Guard < 12; ++Guard)
			{
				// İşi seç: elindekinden çok daha acil bir şey varsa bırakır.
				int32 Best = -1, Mine = -1;
				for (int32 I = 0; I < A.Tasks.Num(); ++I)
				{
					const FA9AutoTask& T = A.Tasks[I];
					if (T.Id == X.Task) { Mine = I; }
					if ((T.Who >= 0 && T.Who != W) || !(JobKinds[T.Job].Can & (1 << W)) || !AtWork(B, W, T.Job)) { continue; }
					if (Best < 0 || T.Rank > A.Tasks[Best].Rank) { Best = I; }
				}
				if (Mine >= 0 && AtWork(B, W, A.Tasks[Mine].Job) && (Best < 0 || A.Tasks[Best].Rank < A.Tasks[Mine].Rank + 25.f)) { Best = Mine; }
				if (Mine >= 0 && Mine != Best) { A.Tasks[Mine].Who = -1; X.Task = 0; }
				if (Best < 0) { break; }
				FA9AutoTask& T = A.Tasks[Best];
				if (T.Who != W) { T.Who = W; X.Task = T.Id; Note(B, FString::Printf(TEXT("%s: %s. %s"), WorkerName(W), *Title(B, T), *Reason(B, T))); }
				// Deneyim: otuz işten sonra beşte bir daha hızlı. Meslek dışı onarım iki kat sürer.
				const float Rate = (W <= Geologist ? A9Tech::Rate(B, A9Tech::Exercise, 1.1f) : 1.f) * (1.f + 0.2f * FMath::Min(1.f, X.Jobs / 30.f)) * (T.Job == Repair && W != Engineer ? 0.5f : 1.f);
				const float Use = FMath::Min(Left, (T.Need - T.Done) / Rate);
				T.Done += Use * Rate;
				X.Hours += Use;
				Left -= Use;
				if (T.Done < T.Need - 1.0e-4f) { break; }
				const FA9AutoTask Copy = T;
				A.Tasks.RemoveAt(Best);
				X.Task = 0;
				if (Apply(B, Copy, Out)) { ++X.Jobs; ++A.Finished; X.LastJob = Copy.Job; X.LastArg = Copy.Arg; X.LastAt = B.Hours; }
				Left = FMath::Max(0.f, Left - 0.01f);
			}
		}
		if (B.Hours - A.DayAt >= 24.0)
		{
			Note(B, FString::Printf(TEXT("Daily report: %d jobs done, %.1f t dug, science +%.1f, %d waiting"), A.Finished - A.DayJobs, B.DugT - A.DayDug, B.Science - A.DayScience, A.Tasks.Num()));
			A.DayAt = B.Hours; A.DayDug = B.DugT; A.DayScience = B.Science; A.DayJobs = A.Finished;
			if (Wanted(B, Flight, 0) && !Muted(B, Key(Flight, 0)) && !A.Tasks.ContainsByPredicate([](const FA9AutoTask& T) { return T.Job == Flight; })) { FA9AutoTask& T = A.Tasks.AddDefaulted_GetRef(); T.Id = A.NextId++; T.Job = Flight; T.Need = JobKinds[Flight].Hours; }
		}
	}
}

bool A9Auto::IsOn(const FA9BaseRecord& B) { return B.Auto.Mode == 1; }

uint8 A9Auto::ShiftOf(int32 I, double Hours)
{
	// Biri hep gece vardiyasındadır: iki yatak üç kişiye yeter.
	const bool bNight = I == FMath::FloorToInt32(Hours / 168.0) % 3;
	double H = FMath::Fmod(Hours + (bNight ? 12.0 : 0.0) + I * 0.35, 24.0);
	if (H < 0.0) { H += 24.0; }
	if (H >= 22.0 || H < 6.0) { return 4; }
	if ((H >= 6.0 && H < 7.5) || (H >= 12.5 && H < 14.0) || (H >= 18.5 && H < 20.0)) { return 1; }
	return H >= 20.0 ? 2 : 0;
}

const TCHAR* A9Auto::WorkerName(int32 W)
{
	static const TCHAR* T[] = { TEXT("Engineer"), TEXT("Doctor"), TEXT("Geologist"), TEXT("Carrier robot"), TEXT("Drone DRN-01"), TEXT("Mission control") };
	return T[FMath::Clamp(W, 0, 5)];
}

const TCHAR* A9Auto::GoalName(int32 I)
{
	static const TCHAR* T[] = { TEXT("Keep the base running"), TEXT("Expand the base"), TEXT("Science first"), TEXT("Fill the stores") };
	return T[FMath::Clamp(I, 0, 3)];
}

FString A9Auto::Title(const FA9BaseRecord& B, const FA9AutoTask& T)
{
	const TCHAR* Code = A9Base::Buildings()[FMath::Clamp(T.Arg, 0, A9Base::N - 1)].Code;
	const TCHAR* Bench = A9Lab::Bench(FMath::Clamp(T.Arg, 0, A9Lab::Count - 1)).Name;
	switch (T.Job)
	{
	case Repair: return FString::Printf(TEXT("Repair %s"), Code);
	case Service: return FString::Printf(TEXT("Service %s"), Code);
	case CheckIn: return TEXT("Check in a crate");
	case Unload: return TEXT("Unload the cargo lander");
	case Unpack: return FString::Printf(TEXT("Bring the equipment into %s"), Code);
	case Cable: return FString::Printf(TEXT("Lay a cable to %s"), Code);
	case Commission: return FString::Printf(TEXT("Test %s"), Code);
	case Order: return TEXT("Order supplies from Earth");
	case Place: return FString::Printf(TEXT("Choose a place for %s"), Code);
	case LabStart: return FString::Printf(TEXT("Start an experiment: %s"), Bench);
	case LabRead: return FString::Printf(TEXT("Read the result: %s"), Bench);
	case Survey: return TEXT("Start the orbital survey");
	case Field: return FString::Printf(TEXT("Take a core at place %d"), T.Arg + 1);
	case HandOver: return TEXT("Bring the cores to SCI-02");
	case Analyse: return FString::Printf(TEXT("Analyse the core from place %d"), T.Arg + 1);
	case Tubes: return TEXT("Make core tubes");
	case Inspect: return FString::Printf(TEXT("Look through %s"), Code);
	case Study: return T.Arg ? TEXT("Write the report for Earth") : TEXT("Work through the old data");
	default: return TEXT("Look over the base from the air");
	}
}

FString A9Auto::Reason(const FA9BaseRecord& B, const FA9AutoTask& T)
{
	switch (T.Job)
	{
	case Repair: { FString R = A9Base::FaultText(B.Buildings[T.Arg].Fault); return FString(TEXT("Because ")) + R; }
	case Service: return FString::Printf(TEXT("Wear is %.0f%%"), A9Base::WearOf(B, T.Arg) * 100.f);
	case Order: return FString::Printf(TEXT("Parts %.0f, oxygen %.0f kg, food for %.0f days, water %.0f kg"), B.Parts, B.Oxygen, A9Base::FoodDays(B), B.Water);
	case Place: return TEXT("The goal is to expand the base");
	case Tubes: return TEXT("No empty tubes left");
	case Field: return FString::Printf(TEXT("%d tubes ready"), B.Industry.Tubes);
	case Inspect: return B.bSaving ? TEXT("Quiet work for the long night") : TEXT("Small faults are cheap, large ones are not");
	case Study: return B.bSaving ? TEXT("Quiet work for the long night") : TEXT("The next step of the research");
	case Unpack: case Cable: case Commission: return TEXT("The next step of the building");
	case CheckIn: case Unload: return TEXT("Cargo has landed");
	default: return TEXT("The next step of the research");
	}
}

const FA9AutoTask* A9Auto::TaskOf(const FA9BaseRecord& B, int32 W)
{
	if (!IsOn(B) || !B.Auto.Workers.IsValidIndex(W) || !B.Auto.Workers[W].Task) { return nullptr; }
	const int32 Id = B.Auto.Workers[W].Task;
	return B.Auto.Tasks.FindByPredicate([Id](const FA9AutoTask& T) { return T.Id == Id; });
}

FString A9Auto::Doing(const FA9BaseRecord& B, int32 W)
{
	if (!B.Auto.Workers.IsValidIndex(W)) { return TEXT("Not here yet"); }
	if (B.Auto.Workers[W].bStopped) { return TEXT("Stopped by you"); }
	if (B.Auto.Mode == 3) { return TEXT("Emergency stop"); }
	if (const FA9AutoTask* T = TaskOf(B, W)) { return FString::Printf(TEXT("%s, %.0f%%"), *Title(B, *T), T->Done / FMath::Max(0.01f, T->Need) * 100.f); }
	if (W <= Geologist)
	{
		static const EA9Building Home[3] = { EA9Building::Habitat, EA9Building::Medical, EA9Building::Science };
		if (!A9Base::Running(B, Home[W])) { return TEXT("Not here yet"); }
		if (Stormy(B)) { return TEXT("In shelter from the solar storm"); }
		const uint8 X = ShiftOf(W, B.Hours);
		if (X) { return X == 4 ? TEXT("Asleep") : X == 1 ? TEXT("Eating") : TEXT("Free time"); }
	}
	if (W == Carrier && B.bRobots && !A9Tech::Has(B, A9Tech::LongArm)) { return A9Tech::Lock(B, A9Tech::LongArm); }
	if (W == Scout && !A9Tech::Has(B, A9Tech::SelfDriving)) { return A9Tech::Lock(B, A9Tech::SelfDriving); }
	if (W == Carrier && !B.bRobots) { return TEXT("Not here yet"); }
	return TEXT("Ready");
}

FString A9Auto::Tale(FA9BaseRecord& B, int32 W)
{
	if (!B.Auto.Workers.IsValidIndex(W)) { return FString(); }
	FA9AutoWorker& X = B.Auto.Workers[W];
	const uint8 Job = X.LastJob;
	X.LastJob = 255;
	// Fırtına ortak haberdir; onun dışında herkes kendi bitirdiği işi anlatır, bir günden eskisini anlatmaz.
	if (B.Auto.Mars.bStorm && W == Geologist && B.Auto.ToldStorm != B.Auto.Mars.Storms) { B.Auto.ToldStorm = B.Auto.Mars.Storms; return TEXT("X: Mars has gone brown. The machines sit in their shelter and wait. Clever machines."); }
	if (Job == 255 || B.Hours - X.LastAt > 24.0) { return FString(); }
	const TCHAR* Code = A9Base::Buildings()[FMath::Clamp(X.LastArg, 0, A9Base::N - 1)].Code;
	switch (Job)
	{
	case Repair: return FString::Printf(TEXT("X: %s is back. I have kept the broken part. You learn more from it than from the new one."), Code);
	case Service: return FString::Printf(TEXT("X: I have serviced %s. It was not broken. That is the point."), Code);
	case Unpack: return FString::Printf(TEXT("X: Everything is inside %s now. I counted the bolts. One is missing. One is always missing."), Code);
	case Commission: return FString::Printf(TEXT("X: %s works. I stood there for a while and listened to it."), Code);
	case LabStart: return FString::Printf(TEXT("X: I have started a new experiment: %s. Now we wait. That is most of science."), A9Lab::Bench(FMath::Clamp(X.LastArg, 0, A9Lab::Count - 1)).Name);
	case LabRead: return FString::Printf(TEXT("X: The result is in: %s. Read it on the base board before I start to explain it."), A9Lab::Bench(FMath::Clamp(X.LastArg, 0, A9Lab::Count - 1)).Name);
	case Field: return FString::Printf(TEXT("X: I came back with a core from place %d. My shoulders know how hard it was."), X.LastArg + 1);
	case HandOver: return TEXT("X: The cores are in the laboratory. Please do not lean on that table.");
	case Analyse: return FString::Printf(TEXT("X: We have numbers for place %d. Somebody should go and thank the machine."), X.LastArg + 1);
	case Inspect: return FString::Printf(TEXT("X: I went through %s with a cloth and a spanner. Two loose clamps. Nobody will ever know."), Code);
	case Study: return TEXT("X: I have been reading old numbers all day. One of them was interesting.");
	case Tubes: return TEXT("X: I made new core tubes from spare parts. Do not ask which parts.");
	default: return FString();
	}
}

int32 A9Auto::PlaceOf(const FA9BaseRecord& B, int32 W)
{
	const FA9AutoTask* T = TaskOf(B, W);
	if (!T) { return -1; }
	switch (T->Job)
	{
	case Repair: case Service: case Unpack: case Cable: case Commission: case Inspect: return T->Arg;
	case LabStart: case LabRead: case HandOver: case Analyse: case Study: return static_cast<int32>(EA9Building::Science);
	case Tubes: return static_cast<int32>(EA9Building::Garage);
	default: return -1;
	}
}

void A9Auto::Tick(FA9BaseRecord& B, float Hours, TArray<FString>& Out)
{
	if (!IsOn(B)) { return; }
	// Mars robotları: Dünya'dan bağımsız gönderildi; üs onlarla COMMS-06 üzerinden konuşur.
	FA9MarsSiteRecord& M = B.Auto.Mars;
	if (!M.bActive && A9Base::Running(B, EA9Building::Comms) && A9Tech::Has(B, A9Tech::MarsMachines)) { M.bActive = true; A9MarsSite::Init(M); Out.Add(TEXT("First signal from the robots on Mars")); Note(B, TEXT("First signal from the robots on Mars")); }
	M.Away = A9Tech::IsOn(B) ? (A9Tech::Has(B, A9Tech::MarsWater) ? 0 : 1 << A9MarsSite::Plant) | (A9Tech::Has(B, A9Tech::Rotorcraft) ? 0 : 1 << A9MarsSite::Drone) | (A9Tech::Has(B, A9Tech::RobotCare) ? 0 : 1 << A9MarsSite::Mender) : 0;
	M.Together = A9Tech::Rate(B, A9Tech::Teamwork, 1.25f);
	TArray<FString> News;
	A9MarsSite::Tick(M, Hours, News);
	for (const FString& T : News) { Note(B, T); }
	Step(B, Hours, Out);
}

bool A9Auto::AutoLand(FA9BaseRecord& B)
{
	if (!IsOn(B) || B.Auto.bLive || !A9Tech::Has(B, A9Tech::AutoLanding)) { return false; }
	const int32 Pad = static_cast<int32>(EA9Building::Landing);
	const bool bPad = A9Base::Running(B, EA9Building::Landing);
	if (!bPad && !B.bDrop && B.Flight.Target.IsNearlyZero() && B.Deliveries == 0) { return false; }      // ilk iniş: yer bilinmiyor, oyuncu beklenir
	const FVector At = bPad ? B.Buildings[Pad].At : (B.bDrop ? B.Drop : B.Lander + FRotator(0.0, B.LanderYaw + 120.0, 0.0).Vector() * 6000.0);
	A9Base::Touchdown(B, At, 1.3f, 2.5f, 1.f);
	return true;
}

void A9Auto::SetMode(FA9BaseRecord& B, uint8 Mode)
{
	if (B.Auto.Mode == Mode) { return; }
	B.Auto.Mode = Mode;
	if (Mode != 1) { for (FA9AutoTask& T : B.Auto.Tasks) { T.Who = -1; } for (FA9AutoWorker& W : B.Auto.Workers) { W.Task = 0; } }
	Note(B, Mode == 1 ? TEXT("Autonomous work is on") : Mode == 3 ? TEXT("Emergency stop. Everybody waits for you") : TEXT("Autonomous work is off"));
}

void A9Auto::Cancel(FA9BaseRecord& B, int32 Id)
{
	const int32 I = B.Auto.Tasks.IndexOfByPredicate([Id](const FA9AutoTask& T) { return T.Id == Id; });
	if (I == INDEX_NONE) { return; }
	const FA9AutoTask T = B.Auto.Tasks[I];
	if (T.Who >= 0) { B.Auto.Workers[T.Who].Task = 0; }
	B.Auto.Tasks.RemoveAt(I);
	for (int32 q = B.Auto.MuteKey.Num() - 1; q >= 0; --q) { if (B.Auto.MuteTill[q] <= B.Hours || B.Auto.MuteKey[q] == Key(T.Job, T.Arg)) { B.Auto.MuteKey.RemoveAt(q); B.Auto.MuteTill.RemoveAt(q); } }
	B.Auto.MuteKey.Add(Key(T.Job, T.Arg));
	B.Auto.MuteTill.Add(B.Hours + 24.0);
	Note(B, FString::Printf(TEXT("Cancelled by you for a day: %s"), *Title(B, T)));
}

void A9Auto::First(FA9BaseRecord& B, int32 Id)
{
	for (FA9AutoTask& T : B.Auto.Tasks) { if (T.Id == Id) { T.bFirst = !T.bFirst; } }
}

bool A9Auto::SelfTest(FString& Out)
{
	auto Fresh = [](uint8 Goal) { FA9BaseRecord B; A9Base::Init(B); B.bFounded = true; B.Lander = FVector(100, 0, 0); B.bDrop = true; B.Auto.Mode = 1; B.Auto.Goal = Goal; return B; };
	auto Run = [](FA9BaseRecord& B, int32 Hours, TFunctionRef<bool()> Stop)
	{
		TArray<FString> X;
		for (int32 H = 0; H < Hours; ++H)
		{
			A9Base::Tick(B, 1.f, X);
			if (B.Auto.PlaceWish >= 0) { A9Base::Stake(B, B.Auto.PlaceWish, FVector(B.Auto.PlaceWish * 4000.0, 9000.0, 0.0), 0.f); B.Auto.PlaceWish = -1; }
			if (Stop()) { return H; }
		}
		return Hours;
	};
	auto Never = []() { return false; };
	// 1. Oyuncu hiçbir şey yapmadan on yapı da kurulur, arızalar onarılır, araştırma ilerler.
	FA9BaseRecord B = Fresh(Expand);
	const int32 Built = Run(B, 24 * 900, [&B]() { return A9Base::RunningCount(B) == A9Base::N; });
	const bool bBuilt = A9Base::RunningCount(B) == A9Base::N;
	// 2. Kurulu üs 200 gün kendi başına ayakta kalır.
	const int32 Rep0 = B.Repairs, Job0 = B.Auto.Finished;
	const float Sci0 = B.Science, Mars0 = B.Auto.Mars.DugT;
	int32 Down = 0;
	{
		TArray<FString> X;
		for (int32 H = 0; H < 4800; ++H) { A9Base::Tick(B, 1.f, X); int32 F = 0; for (const FA9BaseBuilding& Q : B.Buildings) { F += Q.Fault ? 1 : 0; } Down += F; }
	}
	int32 Known = 0;
	for (const FA9GeoSite& Q : B.Industry.Sites) { Known += Q.Steps & A9Geo::Mass ? 1 : 0; }
	const bool bLives = B.Oxygen > 20.f && B.Food > 5.f && B.Auto.Finished > Job0 + 100 && B.Science > Sci0 + 50.f && Known >= 3 && B.Auto.Mars.DugT > Mars0 + 100.f && Down < 4800 * 10 / 20;
	// 3. Kapalıyken hiçbir şey yapılmaz; acil durdurma da öyle.
	FA9BaseRecord Off = Fresh(Expand);
	SetMode(Off, 2);
	Run(Off, 600, Never);
	const bool bOff = Off.Flights == 0 && Off.Auto.Tasks.Num() == 0;
	// 4. İptal edilen iş bir gün geri gelmez; sınır konan iş hiç gelmez.
	FA9BaseRecord Q = Fresh(KeepRunning);
	Q.Auto.Limits = NoOrders;
	Run(Q, 48, Never);
	const bool bLimit = Q.Flights == 0;
	Q.Auto.Limits = 0;
	Q.Buildings[static_cast<int32>(EA9Building::Power)].State = static_cast<uint8>(EA9BuildState::Running);
	Q.Buildings[0].State = static_cast<uint8>(EA9BuildState::Running); Q.Buildings[0].PressureKpa = A9Base::WorkKpa;
	Q.Buildings[0].Fault = static_cast<uint8>(EA9Fault::Leak); Q.Parts = 3.f; Q.BatteryKwh = 300.f; Q.Oxygen = 200.f;
	{ TArray<FString> X; A9Base::Tick(Q, 0.1f, X); }
	const FA9AutoTask* T = Q.Auto.Tasks.FindByPredicate([](const FA9AutoTask& Z) { return Z.Job == Repair; });
	const bool bAsked = T != nullptr;
	if (T) { Cancel(Q, T->Id); }
	Run(Q, 12, Never);
	const bool bMute = Q.Buildings[0].Fault != 0;
	Run(Q, 24, Never);
	const bool bBack = Q.Buildings[0].Fault == 0;
	const bool bOk = bBuilt && bLives && bOff && bLimit && bAsked && bMute && bBack;
	Out = FString::Printf(TEXT("komutsuz: %d yapı %d günde; sonraki 200 gün: %d iş, %d onarım, arızalı kalma %d yapı-saat, bilim +%.0f, bilinen yer %d, Mars +%.0f t, oksijen %.0f, yemek %.0f, bütçe %.0f; kapalı %d sınır %d iptal %d%d%d"),
		A9Base::RunningCount(B), Built / 24, B.Auto.Finished - Job0, B.Repairs - Rep0, Down, B.Science - Sci0, Known, B.Auto.Mars.DugT - Mars0, B.Oxygen, B.Food, B.Budget, bOff, bLimit, bAsked, bMute, bBack);
	return bOk;
}

bool A9Auto::Scenarios(FString& Out)
{
	auto Go = [](FA9BaseRecord& B, int32 Hours, TFunctionRef<void()> Each)
	{
		TArray<FString> X;
		for (int32 H = 0; H < Hours; ++H)
		{
			A9Base::Tick(B, 1.f, X);
			if (B.Auto.PlaceWish >= 0) { A9Base::Stake(B, B.Auto.PlaceWish, FVector(B.Auto.PlaceWish * 4000.0, 9000.0, 0.0), 0.f); B.Auto.PlaceWish = -1; }
			Each();
		}
	};
	auto Nothing = []() {};
	TArray<FString> Say;
	bool bAll = true;
	auto Mark = [&](const TCHAR* Name, bool bOk, const FString& T) { bAll &= bOk; Say.Add(FString::Printf(TEXT("%s %s: %s"), Name, bOk ? TEXT("tamam") : TEXT("KALDI"), *T)); };

	// G. Boş düzlükten on yapıya.
	FA9BaseRecord B;
	A9Base::Init(B);
	B.bFounded = true; B.Lander = FVector(100, 0, 0); B.bDrop = true;
	B.Auto.Mode = 1; B.Auto.Goal = Expand;
	int32 Days = 0;
	while (Days < 400 && A9Base::RunningCount(B) < A9Base::N) { Go(B, 24, Nothing); ++Days; }
	Mark(TEXT("G"), A9Base::RunningCount(B) == A9Base::N && B.Flights >= 4, FString::Printf(TEXT("%d yapı, %d gün, %d uçuş"), A9Base::RunningCount(B), Days, B.Flights));
	Go(B, 24 * 20, Nothing);

	// A. Mars madeni.   F. Taşıyıcı: çukur ile tesis arasında.
	const FA9MarsSiteRecord M0 = B.Auto.Mars;
	int32 Loads = 0;
	float Carried = 0.f, Was = 0.f;
	Go(B, 24 * 40, [&]() { const FA9MarsMachine& H = B.Auto.Mars.Machines[A9MarsSite::Hauler]; if (H.Load <= 0.f && Was > 0.f) { ++Loads; Carried += Was; } Was = H.Load; });
	const FA9MarsSiteRecord& M = B.Auto.Mars;
	Mark(TEXT("A"), M.DugT > M0.DugT + 20.f && M.WaterKg > M0.WaterKg + 200.f, FString::Printf(TEXT("40 günde +%.0f t kazı, +%.0f kg su"), M.DugT - M0.DugT, M.WaterKg - M0.WaterKg));
	Mark(TEXT("F"), Loads >= 5 && M.DoneT > M0.DoneT, FString::Printf(TEXT("%d sefer görüldü, tesis +%.0f t işledi"), Loads, M.DoneT - M0.DoneT));

	// B. Ay üssü kendi başına.   D. Yerbilimci kendi başına araştırır.
	const float Sci = B.Science;
	const int32 Jobs = B.Auto.Finished, Geo = B.Auto.Workers[Geologist].Jobs;
	bool bAir = true;
	Go(B, 24 * 60, [&]() { bAir &= B.Oxygen > 10.f && B.Food > 2.f && B.Water > 1.f; });
	Mark(TEXT("B"), bAir && B.Auto.Finished > Jobs + 60, FString::Printf(TEXT("60 gün, %d iş, oksijen %.0f kg, yemek %.0f gün"), B.Auto.Finished - Jobs, B.Oxygen, A9Base::FoodDays(B)));
	Mark(TEXT("D"), B.Auto.Workers[Geologist].Jobs > Geo + 15 && B.Science > Sci, FString::Printf(TEXT("yerbilimci %d iş bitirdi, bilim +%.0f"), B.Auto.Workers[Geologist].Jobs - Geo, B.Science - Sci));

	// C. Bozulan taşıyıcı bakım ister ve alır.
	const int32 Rep = B.Auto.Mars.Repairs;
	const float Parts = B.Auto.Mars.Parts;
	B.Auto.Mars.Parts = FMath::Max(2.f, Parts);
	B.Auto.Mars.Machines[A9MarsSite::Hauler].Wear = 1.f;
	bool bBroke = false, bMend = false, bBack = false;
	Go(B, 24 * 6, [&]() { const uint8 S = B.Auto.Mars.Machines[A9MarsSite::Hauler].State; bBroke |= S == A9MarsSite::Broken || S == A9MarsSite::Mended; bMend |= S == A9MarsSite::Mended; bBack |= bMend && S == A9MarsSite::Working; });
	Mark(TEXT("C"), bBroke && bMend && bBack && B.Auto.Mars.Repairs > Rep, FString::Printf(TEXT("bozuldu %d, onarıldı %d, işe döndü %d"), bBroke, bMend, bBack));

	// E. Mars toz fırtınası: araçlar sığınır, sonra döner. Ay'da güneş fırtınası: kimse dışarıda çalışmaz.
	int32 InStorm = 0, Out_ = 0;
	bool bAfter = false, bSeen = false;
	for (int32 k = 0; k < 24 * 160 && !(InStorm > 20 && bAfter); ++k)
	{
		Go(B, 1, Nothing);
		const FA9MarsSiteRecord& R = B.Auto.Mars;
		bSeen |= R.bFront;
		if (R.bStorm) { ++InStorm; for (int32 V : { A9MarsSite::Digger, A9MarsSite::Hauler, A9MarsSite::Drone }) { Out_ += R.Machines[V].State == A9MarsSite::Working ? 1 : 0; } }
		else if (InStorm > 20) { bAfter |= R.Machines[A9MarsSite::Digger].State == A9MarsSite::Working; }
	}
	A9Health::ForceStorm(A9Ops::Today(B) + 0.1, 1.f);
	int32 Outside = 0, Hours = 0;
	Go(B, 30, [&]() { if (!Stormy(B)) { return; } ++Hours; for (int32 W = 0; W <= Geologist; ++W) { if (const FA9AutoTask* T = TaskOf(B, W)) { Outside += JobKinds[T->Job].bOutside ? 1 : 0; } } });
	A9Health::ForceStorm(0.0, 0.f);
	Mark(TEXT("E"), InStorm > 20 && Out_ <= 3 && bAfter && bSeen && Hours > 20 && Outside == 0, FString::Printf(TEXT("Mars fırtınası %d saat, dışarıda çalışan %d, sonra iş %d; Ay'da güneş fırtınası %d saat, dışarıda %d"), InStorm, Out_, bAfter, Hours, Outside));
	Out.Reset();
	for (const FString& S : Say) { Out += (Out.IsEmpty() ? TEXT("") : TEXT(" | ")) + S; }
	return bAll;
}
