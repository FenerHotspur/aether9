// A9BaseCrew.cpp
// Üs mürettebatının işi: kim ne zaman gelir, nereye gider, neye yardım eder, ne söyler. Hareketi A9CrewMember yapar.

#include "Moonbase/A9BaseSite.h"

#include "Autonomy/A9Auto.h"
#include "Camera/PlayerCameraManager.h"
#include "Crew/A9CrewGrowth.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Living/A9LunarMemory.h"
#include "Living/A9LunarRover.h"
#include "Moonbase/A9CrewMember.h"
#include "Save/A9SaveStore.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Crew, Log, All);

namespace
{
	constexpr float RepairSeconds = 40.f;
	constexpr double GreetM = 7.5;

	FAutoConsoleCommandWithWorldAndArgs CmdCrew(TEXT("a9.Ekip"), TEXT("Üs mürettebatı: durum | getir | yuru <ileri m> <sağ m> | el | is"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			AA9BaseSite* S = World ? AA9BaseSite::Find(World) : nullptr;
			if (S) { S->CrewTest(Args); }
			else { UE_LOG(LogA9Crew, Display, TEXT("[A9] EKIP: üs yok")); }
		}));

	// Kısa, işe dair, oyuncunun yaptığına göre. Bir kişi aynı sözü üst üste söylemez.
	const TArray<const TCHAR*>& Small(int32 Who)
	{
		static const TArray<const TCHAR*> L[3] = {
			{ TEXT("Mira: If it hums, leave it alone. If it stops humming, call me."), TEXT("Mira: I labelled every valve. Somebody has turned the labels round. I will find out who."), TEXT("Mira: That printer has laid forty tonnes and it still asks me if I am sure."),
			  TEXT("Mira: Dust in the bearings again. The Moon wants all of this back."), TEXT("Mira: You can lend a hand, or you can stand in my light. Both is not possible.") },
			{ TEXT("Tomas: Drink something. That was a medical opinion."), TEXT("Tomas: Your pulse is on my screen, you know. You enjoy driving too much."), TEXT("Tomas: Nobody has been ill for a week. I have started to look at the plants."),
			  TEXT("Tomas: In one sixth gravity my knees are twenty years old. The rest of me is not."), TEXT("Tomas: If Mira says she is fine, tell me at once.") },
			{ TEXT("Ines: Walk around that one, please. It has been lying there for three billion years."), TEXT("Ines: Grey, you say. There are eleven greys here. I have named them."), TEXT("Ines: I found a boot print next to my best sample. Size forty four. Yours?"),
			  TEXT("Ines: Listen. Nothing. I never get used to it, and I hope I never do."), TEXT("Ines: If you see a flash on the plain, mark the direction. New crater, new rocks.") } };
		return L[FMath::Clamp(Who, 0, 2)];
	}
	// Oyuncunun seçtiği kişiler: yalnız işe dair, kimsenin geçmişini uydurmaz.
	const TArray<const TCHAR*>& Work(int32 Who)
	{
		static const TArray<const TCHAR*> L[3] = {
			{ TEXT("X: That pump is louder than yesterday. I will open it up."), TEXT("X: I checked the seals. They will hold."), TEXT("X: Bring the tool box when you come back this way.") },
			{ TEXT("X: Drink before you feel thirsty."), TEXT("X: Come by after your walk. I want to read your dose."), TEXT("X: Sleep is on the plan. Please follow the plan.") },
			{ TEXT("X: Mark where you pick it up. A rock without a place tells us half."), TEXT("X: These grains were glass once."), TEXT("X: The next good rock is always a little further out.") } };
		return L[FMath::Clamp(Who, 0, 2)];
	}
}

/** Kim, hangi yapı çalışınca gelir. */
bool AA9BaseSite::CrewBelongs(int32 I) const
{
	static const EA9Building Home[3] = { EA9Building::Habitat, EA9Building::Medical, EA9Building::Science };
	return A9Base::Running(Rec(), Home[FMath::Clamp(I, 0, 2)]);
}

FVector AA9BaseSite::CrewSpot(int32 I, double& OutYaw) const
{
	// Servis panelinin önü: yüzü yapıya döner.
	const FVector W = Place(I).TransformPosition(Service(I));
	OutYaw = (Rec().Buildings[I].At - W).Rotation().Yaw;
	return W;
}

void AA9BaseSite::TickCrew(float Dt)
{
	FA9BaseRecord& B = Rec();
	if (!Who.IsValid() || (bShip && !bShipDown)) { return; }
	const FVector Me = Who->GetActorLocation();
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FVector Eyes = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : Me;
	CrewQuiet -= Dt;
	TArray<TPair<FVector, double>> Keep0;
	AddKeepOut(Keep0);
	Keep0.Emplace(Lander, 620.0);
	for (TActorIterator<AA9LunarRover> It(GetWorld()); It; ++It) { Keep0.Emplace(It->GetActorLocation(), 260.0); }
	for (int32 i = 0; i < 3; ++i)
	{
		FCrew& C = Crew[i];
		if (!CrewBelongs(i)) { continue; }
		if (!C.Man)
		{
			// İlk görünüş: kendi yapısının önünde.
			static const EA9Building Home[3] = { EA9Building::Habitat, EA9Building::Medical, EA9Building::Science };
			double Yaw = 0.0;
			const FVector At = CrewSpot(static_cast<int32>(Home[i]), Yaw);
			C.Man = GetWorld()->SpawnActor<AA9CrewMember>();
			if (!C.Man) { continue; }
			C.Man->Begin(i, At + FRotator(0, Yaw, 0).RotateVector(FVector(-90.0, 0, 0)), Yaw);
			C.Man->SetPose(AA9CrewMember::EPose::Work);
			C.At = static_cast<int32>(Home[i]);
			C.Stay = FMath::FRandRange(14.f, 30.f);
			UE_LOG(LogA9Crew, Display, TEXT("[A9] Ekip: %s üste (%s)"), *CrewName(i), AA9CrewMember::JobOf(i));
		}
		AA9CrewMember* M = C.Man;
		if (AtHome(i)) { continue; }      // evde ya da kapıda: A9BaseLife yürütür
		const FVector Him = M->GetActorLocation();
		const double Away = FVector::Dist2D(Him, Me) * 0.01;
		M->KeepOut = Keep0;
		M->KeepOut.Emplace(Me, 95.0);
		for (int32 k = 0; k < 3; ++k) { if (k != i && Crew[k].Man) { M->KeepOut.Emplace(Crew[k].Man->GetActorLocation(), 90.0); } }
		C.Shy -= Dt;

		// Yakındaki oyuncuya bakar; uzun zamandır görmediyse el sallar, sonra bir şey söyler.
		const bool bNear = Away < GreetM && !HasInput();
		M->LookAt(bNear ? Eyes : FVector::ZeroVector);
		if (bNear && C.Shy <= 0.f && CrewQuiet <= 0.f)
		{
			C.Shy = 95.f;
			CrewQuiet = 16.f;
			M->WaveOnce();
			Tell(CrewWords(i), 6.5f);
		}
		// Doktor: yedek şişeyle giysi havasını tamamlar.
		if (i == 1 && Away < 2.6 && Who->GiveAir(Dt * 0.05f) && C.Air <= 0.f) { C.Air = 120.f; Tell(CrewName(1) + TEXT(": ") + TEXT("Topping up your suit oxygen"), 5.f); }
		C.Air -= Dt;
		if (C.bTest) { continue; }

		if (!M->IsThere()) { continue; }
		if (C.At >= 0)
		{
			// Mühendis: arızalı yapının başında durunca onarır (yedek parça kuralı oyuncununkiyle aynıdır).
			if (i == 0 && !B.Buildings[C.At].Fault && A9Base::WearOf(B, C.At) >= A9Base::WearNotice && B.Parts >= 0.25f)
			{
				// Belirti çıktıysa bozulmadan bakımını yapar.
				C.Fix += Dt;
				if (C.Fix < RepairSeconds * 0.6f) { continue; }
				C.Fix = 0.f;
				FString Why;
				if (A9Base::Service(B, C.At, Why)) { Tell(CrewName(0) + TEXT(": ") + Why, 6.f); Save(true); }
			}
			else if (i == 0 && B.Buildings[C.At].Fault)
			{
				C.Fix += Dt;
				const TArray<FA9Body>& Bodies = A9LunarMemory::Get().Health.Crew;
				if (C.Fix > RepairSeconds * (1.6f - 0.2f * A9Crew::DutyLevel(EA9CrewPost::Engineer, EA9Skill::Repair, 3)) / (Bodies.IsValidIndex(1) ? A9Health::WorkRate(Bodies[1]) : 1.f))      // yorgun mühendis yavaş çalışır
				{
					C.Fix = 0.f;
					FString Why;
					const FString Was = A9Base::FaultText(B.Buildings[C.At].Fault);
					if (A9Base::Repair(B, C.At, Why)) { Tell(FString::Printf(TEXT("%s: %s works again"), *CrewName(0), A9Base::Buildings()[C.At].Code), 7.f); A9Crew::BaseWork(EA9CrewDeed::Fault, 1); Save(true); UE_LOG(LogA9Crew, Display, TEXT("[A9] Ekip: %s onardı, %s (%s)"), *CrewName(0), A9Base::Buildings()[C.At].Code, *Was); }
					else { C.Stay = 0.f; C.NoParts = 60.f; }
				}
				if (C.Stay > 0.f || C.Fix > 0.f) { continue; }
			}
			else { C.Fix = 0.f; }
		}
		// Jeolog arazideyken bilim azar azar birikir.
		if (i == 2 && C.At < 0) { B.Science += Dt * 0.004f * (0.4f + 0.2f * A9Crew::DutyLevel(EA9CrewPost::Science, EA9Skill::Science, 3)); }
		C.Stay -= Dt;
		C.NoParts -= Dt;
		int32 Job = -1;
		if (i == 0 && C.NoParts <= 0.f) { for (int32 k = 0; k < A9Base::N; ++k) { if (B.Buildings[k].Fault && A9Base::Running(B, static_cast<EA9Building>(k)) && k != C.At) { Job = k; break; } }
			for (int32 k = 0; Job < 0 && k < A9Base::N; ++k) { if (k != C.At && k != static_cast<int32>(EA9Building::Landing) && A9Base::Running(B, static_cast<EA9Building>(k)) && A9Base::WearOf(B, k) >= A9Base::WearNotice && B.Parts >= 0.25f) { Job = k; } } }
		// Otonom görev: kişi işinin olduğu yapıya gider ve iş sürdükçe orada kalır.
		if (Job < 0) { const int32 Go = A9Auto::PlaceOf(B, i); if (Go >= 0 && Go == C.At) { C.Stay = FMath::Max(C.Stay, 3.f); } else if (Go >= 0) { Job = Go; } }
		if (C.Stay > 0.f && Job < 0) { continue; }
		CrewNext(i, Job);
	}
}

/** Sıradaki iş: arıza varsa o; yoksa çalışan yapılardan biri. Jeolog sık sık araziye çıkar. */
void AA9BaseSite::CrewNext(int32 i, int32 Job)
{
	FA9BaseRecord& B = Rec();
	FCrew& C = Crew[i];
	double Yaw = 0.0;
	if (Job < 0 && i == 2 && FMath::FRand() < 0.65f)
	{
		for (int32 Try = 0; Try < 12; ++Try)
		{
			const FVector W = B.Buildings[static_cast<int32>(EA9Building::Science)].At + FRotator(0, FMath::FRandRange(0.0, 360.0), 0).Vector() * FMath::FRandRange(1500.0, 3200.0);
			FVector P, N;
			bool bFree = Ground(W, P, N) && N.Z > 0.95 && FVector::Dist2D(W, Lander) > 900.0;
			for (const FA9BaseBuilding& X : B.Buildings) { bFree = bFree && (!X.State || FVector::Dist2D(X.At, W) > 1100.0); }
			if (!bFree) { continue; }
			C.At = -1;
			C.Stay = FMath::FRandRange(28.f, 55.f);
			C.Man->SetPose(FMath::RandBool() ? AA9CrewMember::EPose::Tablet : AA9CrewMember::EPose::Point);
			C.Man->GoTo(P, FMath::FRandRange(-180.0, 180.0));
			return;
		}
	}
	if (Job < 0)
	{
		TArray<int32> Open;
		for (int32 k = 0; k < A9Base::N; ++k) { if (k != C.At && k != static_cast<int32>(EA9Building::Landing) && A9Base::Running(B, static_cast<EA9Building>(k))) { Open.Add(k); } }
		for (const FCrew& O : Crew) { Open.Remove(O.At); }
		if (Open.Num() == 0) { C.Stay = 30.f; return; }
		Job = Open[FMath::RandHelper(Open.Num())];
	}
	C.At = Job;
	C.Stay = FMath::FRandRange(26.f, 60.f);
	C.Man->SetPose(i == 0 ? AA9CrewMember::EPose::Work : (FMath::RandBool() ? AA9CrewMember::EPose::Work : AA9CrewMember::EPose::Tablet));
	const FVector W = CrewSpot(Job, Yaw);
	C.Man->GoTo(W, Yaw);
}

FString AA9BaseSite::CrewName(int32 i, bool* bChosen) const
{
	static const EA9CrewPost Post[3] = { EA9CrewPost::Engineer, EA9CrewPost::Medical, EA9CrewPost::Science };
	const FString N = A9Crew::OnDuty(Post[FMath::Clamp(i, 0, 2)]);
	// İki görevi üstlenen kişi üste bir yerde durur; öteki işi üssün kendi insanı yapar.
	bool bTwice = false;
	for (int32 k = 0; k < i; ++k) { bTwice |= A9Crew::OnDuty(Post[k]) == N; }
	const bool bMine = !N.IsEmpty() && !bTwice;
	if (bChosen) { *bChosen = bMine; }
	return bMine ? N : FString(i == 0 ? TEXT("Mira") : (i == 1 ? TEXT("Tomas") : TEXT("Ines")));
}

/** Söz: önce olan bitene dair, yoksa kendine özgü bir şey. */
FString AA9BaseSite::CrewWords(int32 i)
{
	bool bChosen = false;
	const FString Name = CrewName(i, &bChosen);
	FString Said = CrewTalk(i, bChosen), Head, Rest;
	return Said.Split(TEXT(": "), &Head, &Rest) ? Name + TEXT(": ") + Rest : Said;
}

FString AA9BaseSite::CrewTalk(int32 i, bool bChosen)
{
	const FA9BaseRecord& B = Rec();
	FCrew& C = Crew[i];
	const FA9LunarMemoryRecord& R = A9LunarMemory::Get();
	if (!C.bMet)
	{
		C.bMet = true;
		if (bChosen) { return i == 0 ? TEXT("X: Good to see you down here. The machines are mine to look after.") : (i == 1 ? TEXT("X: Stand close if your air runs low. I carry a spare.") : TEXT("X: I will be out on the plain most days. Wave, and I will wave back.")); }
		return i == 0 ? TEXT("Mira: Mira Solberg, engineer. If something breaks, I am already walking.") : (i == 1 ? TEXT("Tomas: Tomas Okafor, doctor. Stand close if your air runs low. I carry a spare.") : TEXT("Ines: Ines Duarte, geologist. I will be out on the plain most days. Wave, and I will wave back."));
	}
	if (!C.bLanding && R.Sites.Num() && R.Sites.Last().TouchdownMs > 0.f)
	{
		C.bLanding = true;
		const float V = R.Sites.Last().TouchdownMs;
		if (V > 2.f) { return i == 0 ? FString::Printf(TEXT("Mira: %.1f metres a second. I heard that one through my boots."), V) : (i == 1 ? FString(TEXT("Tomas: Come and see me about your back. That was not a landing, that was an arrival.")) : FString(TEXT("Ines: You made a very interesting hole. I may publish it."))); }
		if (V < 1.f) { return i == 0 ? FString(TEXT("Mira: Under one metre a second. I checked the log twice. Nicely done.")) : (i == 1 ? FString(TEXT("Tomas: I did not feel you land. I want that in writing.")) : FString(TEXT("Ines: You hardly moved the dust. Thank you."))); }
	}
	if (i == 0) { for (int32 k = 0; k < A9Base::N; ++k) { if (B.Buildings[k].Fault) { return B.Parts < 1.f ? FString::Printf(TEXT("Mira: %s is down and the parts shelf is empty. Order some, would you?"), A9Base::Buildings()[k].Code) : FString::Printf(TEXT("Mira: %s is acting up. I am on it."), A9Base::Buildings()[k].Code); } } }
	if (i == 1 && B.Oxygen < 12.f) { return TEXT("Tomas: Oxygen stock is low. I would like that fixed before I start to count breaths."); }
	if (i == 1 && A9Base::FoodDays(B) < 4.f) { return TEXT("Tomas: We are down to the lentils. Morale is a medical matter."); }
	if (const FString Tale = A9Auto::Tale(Rec(), i); !Tale.IsEmpty()) { return Tale; }
	const TArray<const TCHAR*>& L = bChosen ? Work(i) : Small(i);
	C.Line = (C.Line + 1 + FMath::RandHelper(L.Num() - 1)) % L.Num();
	return L[C.Line];
}

void AA9BaseSite::EndCrew()
{
	EndHome();
	for (FCrew& C : Crew) { if (C.Man) { C.Man->Destroy(); } C = FCrew(); }
}

void AA9BaseSite::CrewTest(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	const FVector Me = Who.IsValid() ? Who->GetActorLocation() : Lander;
	const double Yaw = Who.IsValid() ? Who->LookYawDeg() : 0.0;
	if (A9Save::IsTest())
	{
		int32 n = 0;
		for (FCrew& C : Crew)
		{
			if (!C.Man) { ++n; continue; }
			const FRotationMatrix M(FRotator(0, Yaw, 0));
			if (A == TEXT("getir")) { C.bTest = true; FVector P, N; const FVector W = Me + M.TransformVector(FVector(520.0, (n - 1) * 190.0, 0)); C.Man->Begin2(Ground(W, P, N) ? P : W, Yaw + 180.0); }
			else if (A == TEXT("yuru") && Args.Num() > 2) { C.bTest = true; C.Man->GoTo(C.Man->GetActorLocation() + M.TransformVector(FVector(FCString::Atod(*Args[1]) * 100.0, FCString::Atod(*Args[2]) * 100.0, 0)), Yaw + 180.0); }
			else if (A == TEXT("el")) { C.Man->WaveOnce(); }
			else if (A == TEXT("is")) { C.bTest = false; C.Stay = 0.f; }
			++n;
		}
	}
	for (const FCrew& C : Crew) { if (C.Man) { UE_LOG(LogA9Crew, Display, TEXT("[A9] EKIP %s, yer %d, kalan %.0f s"), *C.Man->DebugText(), C.At, C.Stay); } }
}
