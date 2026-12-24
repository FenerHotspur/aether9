// A9PresentationSubsystem.cpp

#include "Presentation/A9PresentationSubsystem.h"

#include "Blueprint/UserWidget.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Cinematics/A9PrologueDirector.h"
#include "Components/AudioComponent.h"
#include "Drone/A9DroneFlight.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9ExpeditionController.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Mars/A9MarsLander.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Moonbase/A9BaseSim.h"
#include "Moonbase/A9BaseSite.h"
#include "Photo/A9PhotoSubsystem.h"
#include "Presentation/A9MomentWidget.h"
#include "Radio/A9RadioSubsystem.h"
#include "Research/A9Tech.h"
#include "Save/A9SaveStore.h"
#include "Sound/SoundWave.h"
#include "Station/A9OrbitalStation.h"
#include "Talk/A9ShipTalk.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Present, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarShow(TEXT("a9.Sunum"), 2, TEXT("Önemli anların sunumu: 0 kapalı, 1 sade (hareketsiz), 2 tam."));
	TAutoConsoleVariable<int32> CVarLayers(TEXT("a9.MuzikKatman"), 1, TEXT("Tehlikeye ve sakinliğe göre müzik katmanları: 0 kapalı, 1 açık. Ses düzeyi: Mission Music Level."));
	const TCHAR* const Stems[4] = { TEXT("KAT_Sakin"), TEXT("KAT_Merak"), TEXT("KAT_Gerilim1"), TEXT("KAT_Gerilim2") };
	FString PathOf(const TCHAR* N) { return FString::Printf(TEXT("/Game/Aether9/Presentation/Audio/%s.%s"), N, N); }

	/** Görevin yapıldığı alan, belge başlığı gibi. */
	FString FieldOf(const FA9MissionSpec& S)
	{
		if (S.bBase) { return TEXT("Lunar base operations"); }
		if (S.bHorizon) { return TEXT("Far side operations"); }
		if (S.bSchool) { return TEXT("Flight school"); }
		switch (S.Start)
		{
		case EA9MissionStart::EarthReturn: return TEXT("Earth return operations");
		case EA9MissionStart::Expedition: return TEXT("Lunar expedition");
		case EA9MissionStart::Segment: return TEXT("Flight operations");
		default: return TEXT("Lunar landing operations");
		}
	}

	FAutoConsoleCommandWithWorldAndArgs CmdMoment(TEXT("a9.An"), TEXT("Önemli an: a9.An durum | <tür adı> [başlık...]. Türler: Started Complete Failed Place TechReady BaseGrown ..."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* W)
		{
			const UA9PresentationSubsystem* P = W ? W->GetSubsystem<UA9PresentationSubsystem>() : nullptr;
			if (!P) { return; }
			if (Args.Num() && Args[0] != TEXT("durum"))
			{
				for (int32 i = 0; i < static_cast<int32>(EA9Moment::Count); ++i)
				{
					const EA9Moment K = static_cast<EA9Moment>(i);
					if (!Args[0].Equals(A9Moments::Spec(K).Name, ESearchCase::IgnoreCase)) { continue; }
					FString Title;
					for (int32 a = 1; a < Args.Num(); ++a) { Title += (a > 1 ? TEXT(" ") : TEXT("")) + Args[a]; }
					UA9PresentationSubsystem::Tell(W, K, FString(), Title.IsEmpty() ? FString(TEXT("The First Frontier")) : Title, TEXT("FLIGHT PLAN    AETHER 9    TEST CARD"), TEXT("Lunar surface operations"),
						{ TEXT("Touchdown    1.2 m/s"), TEXT("Samples    5 of 5"), TEXT("Fuel left    18 %") });
				}
			}
			UE_LOG(LogA9Present, Display, TEXT("[A9] AN %s"), *P->Debug());
		}));
}

bool UA9PresentationSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}
TStatId UA9PresentationSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9PresentationSubsystem, STATGROUP_Tickables); }

void UA9PresentationSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	// İmzalar arka planda yüklenir; ilk an geldiğinde kare takılmaz.
	TArray<FSoftObjectPath> Paths;
	for (int32 i = 0; i < static_cast<int32>(EA9Moment::Count); ++i) { Paths.AddUnique(FSoftObjectPath(PathOf(A9Moments::Spec(static_cast<EA9Moment>(i)).Sound))); }
	for (const TCHAR* N : Stems) { Paths.Add(FSoftObjectPath(PathOf(N))); }
	Paths.Add(FSoftObjectPath(PathOf(TEXT("SUN_Teleks"))));
	TWeakObjectPtr<UA9PresentationSubsystem> Self(this);
	Loading = UAssetManager::GetStreamableManager().RequestAsyncLoad(Paths, FStreamableDelegate::CreateLambda([Self, Paths]()
	{
		if (!Self.IsValid()) { return; }
		for (const FSoftObjectPath& P : Paths) { if (USoundBase* S = Cast<USoundBase>(P.ResolveObject())) { Self->Kept.Add(S); } else { UE_LOG(LogA9Present, Warning, TEXT("[A9] EKSIK SES: %s"), *P.ToString()); } }
	}));
}

void UA9PresentationSubsystem::Deinitialize()
{
	if (Page) { Page->RemoveFromParent(); Page = nullptr; }
	if (Loading.IsValid()) { Loading->CancelHandle(); Loading.Reset(); }
	Super::Deinitialize();
}

USoundBase* UA9PresentationSubsystem::Sound(const TCHAR* Name) const
{
	for (USoundBase* S : Kept) { if (S && S->GetName() == Name) { return S; } }
	return nullptr;      // daha yüklenmedi: beklemek yerine sessiz geçer
}

void UA9PresentationSubsystem::Tell(const UObject* Context, EA9Moment Kind, const FString& Key, const FString& Title, const FString& Meta, const FString& Under, const TArray<FString>& Rows)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	UA9PresentationSubsystem* P = W ? W->GetSubsystem<UA9PresentationSubsystem>() : nullptr;
	if (!P || CVarShow.GetValueOnGameThread() <= 0) { return; }
	FA9MomentCard C;
	C.Kind = Kind; C.Key = Key; C.Title = Title; C.Meta = Meta; C.Under = Under; C.Rows = Rows;
	const bool bTook = P->Queue.Push(C, P->Now);
	UE_LOG(LogA9Present, Display, TEXT("[A9] An %s '%s' %s"), A9Moments::Spec(Kind).Name, *Title, bTook ? TEXT("sıraya girdi") : TEXT("tekrar, atlandı"));
}

bool UA9PresentationSubsystem::IsSounding(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr;
	const UA9PresentationSubsystem* P = W ? W->GetSubsystem<UA9PresentationSubsystem>() : nullptr;
	return P && P->Now < P->VoiceEnds;
}

bool UA9PresentationSubsystem::IsOpen() const
{
	const UWorld* W = GetWorld();
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	if (Menu && Menu->IsMenuOpen()) { return false; }
	if (const UA9FilmSubsystem* F = W->GetSubsystem<UA9FilmSubsystem>(); F && F->IsPlaying()) { return false; }
	if (const UA9PrologueDirector* D = W->GetSubsystem<UA9PrologueDirector>(); D && D->IsPlaying()) { return false; }
	if (const UA9CinematicDirector* D = W->GetSubsystem<UA9CinematicDirector>(); D && D->IsBusy()) { return false; }
	if (const UA9PhotoSubsystem* F = W->GetSubsystem<UA9PhotoSubsystem>(); F && F->IsActive()) { return false; }
	if (const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this); R && R->IsPanelOpen()) { return false; }
	return true;
}

void UA9PresentationSubsystem::NewPlace(const TCHAR* Id, const FString& Title, const FString& Meta)
{
	// Yer bir kez keşfedilir; sonra gelişler sessizdir.
	const FString Stat = FString(TEXT("Seen")) + Id;
	if (A9FlightLog::GetStat(Stat) > 0.f && !A9Save::IsTest()) { return; }
	if (!A9Save::IsTest()) { A9FlightLog::AddStat(Stat); }
	Tell(this, EA9Moment::Place, Stat, Title, Meta);
}

namespace
{
	/** Dönüm noktası filmi: oyun her açıldığında en çok bir kez, atlanabilir; a9.Filmler 0 iken hiç. */
	void PlayOnce(UWorld* World, int32 No)
	{
		static TSet<int32> Shown;
		UA9FilmSubsystem* Films = World ? World->GetSubsystem<UA9FilmSubsystem>() : nullptr;
		if (!Films || Films->IsPlaying() || Shown.Contains(No) || !UA9FilmSubsystem::TransitionsEnabled()) { return; }
		if (Films->PlayFilm(No, []() {})) { Shown.Add(No); }
	}
}

void UA9PresentationSubsystem::Watch()
{
	UWorld* W = GetWorld();
	const UA9MissionProgram* Program = W->GetSubsystem<UA9MissionProgram>();
	const UA9LandingGuideSubsystem* Guide = W->GetSubsystem<UA9LandingGuideSubsystem>();
	const AA9ExpeditionController* X = AA9ExpeditionController::Find(W);
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	const FA9MissionSpec* Spec = Program ? Program->GetActive() : nullptr;
	const bool bOpen = IsOpen();

	FSeen N;
	N.bValid = true;
	N.Mission = Program ? Program->GetActiveIndex() : -1;
	N.Phase = X ? static_cast<int32>(X->GetPhase()) : -1;
	N.Finds = B.Tech.Finds; N.Stage = B.StagesDone; N.Repairs = B.Repairs; N.Tech = B.Tech.State;
	N.MarsGood = B.MarsLanding.Good; N.MarsTries = B.MarsLanding.Tries;
	for (int32 i = 0; i < 6; ++i) { N.Lab += B.Lab.Done[i]; }
	for (int32 i = 0; i < B.Buildings.Num(); ++i) { if (A9Base::Running(B, static_cast<EA9Building>(i))) { N.Running |= 1u << i; } N.Faults += B.Buildings[i].Fault ? 1 : 0; }
	if (Program) { N.Samples = Program->GetExpedition().Samples; N.Experiments = Program->GetExpedition().Experiments; }
	N.Marks = A9FlightLog::GetQualifications().Num();
	N.bDebrief = Program && Program->HasDebrief();
	N.bAlarm = Guide && Guide->IsAlarmOn();
	const AA9BaseSite* Site = AA9BaseSite::Find(W);
	N.bBase = Site != nullptr && Spec && Spec->bBase;
	N.bStation = AA9OrbitalStation::Find(W) != nullptr;
	for (TActorIterator<AA9DroneFlight> It(W); It; ++It) { N.bDrone |= It->IsOpen(); }
	for (TActorIterator<AA9MarsLander> It(W); It; ++It) { N.bMars |= It->IsOpen(); }

	// Uçuş başladı: menü kapandı, görev seçili. Belge kapağı görüntü oturunca gelir.
	if (bOpen && OpenSince < 0.0) { OpenSince = Now; }
	if (!bOpen) { OpenSince = -1.0; }
	if (N.Mission >= 0 && (N.Mission != Was.Mission || !Was.bValid)) { ++Session; StartAt = 0.0; }
	if (StartAt == 0.0 && bOpen && Spec && OpenSince >= 0.0)
	{
		StartAt = Now;
		Tell(this, EA9Moment::Accepted, FString::Printf(TEXT("kabul%d"), Session), Spec->Title);
	}
	if (StartAt > 0.0 && Now - StartAt > 3.4 && Spec && bOpen)
	{
		StartAt = -1.0;
		Tell(this, EA9Moment::Started, FString::Printf(TEXT("basla%d"), Session), Spec->Title, FString::Printf(TEXT("FLIGHT PLAN    AETHER 9    %s"), *FieldOf(*Spec).ToUpper()), Spec->Objective);
	}
	if (!Was.bValid || N.Mission != Was.Mission) { const bool bKeep = N.bDebrief; Was = N; Was.bDebrief = bKeep; return; }

	// Sonuç: var olan değerlendirme satırlarından okunur, yeniden hesaplanmaz.
	if (N.bDebrief && !Was.bDebrief && Spec && !Spec->bVisit)
	{
		bool bLost = false;
		TArray<FString> Rows;
		for (const TPair<FString, FString>& R : Program->GetDebrief())
		{
			bLost |= (R.Key == TEXT("Landing") && R.Value == TEXT("Failed")) || (R.Key == TEXT("Evaluation") && R.Value == TEXT("Crew lost"));
			if (R.Key != TEXT("Mission") && R.Key != TEXT("Rank") && R.Key != TEXT("Flight model") && Rows.Num() < 4) { FString V = R.Value; int32 Cut = V.Find(TEXT("      ")); if (Cut > 0) { V.LeftInline(Cut); } Rows.Add(FString::Printf(TEXT("%s    %s"), *R.Key, *V)); }
		}
		if (bLost) { Tell(this, EA9Moment::Failed, FString::Printf(TEXT("son%d"), Session), TEXT("Mission failed"), FString(), TEXT("The crew's record keeps the flight. Try again when you are ready.")); }
		else if (Program->WillContinueHome()) { Tell(this, EA9Moment::Milestone, FString::Printf(TEXT("indi%d"), Session), TEXT("On the Moon"), TEXT("TOUCHDOWN CONFIRMED")); }
		else { Tell(this, EA9Moment::Complete, FString::Printf(TEXT("son%d"), Session), Spec->Title, FString(), FieldOf(*Spec), Rows); }
	}

	// Sefer aşamaları.
	if (N.Phase != Was.Phase && N.Phase >= 0 && Was.Phase >= 0)
	{
		const EA9ExPhase P = static_cast<EA9ExPhase>(N.Phase), Q = static_cast<EA9ExPhase>(Was.Phase);
		if (Q == EA9ExPhase::Docking && P != EA9ExPhase::Failed) { Tell(this, EA9Moment::Docking, FString::Printf(TEXT("kenet%d"), Session), FString()); }
		else if (P == EA9ExPhase::EarthOrbit) { Tell(this, EA9Moment::Milestone, FString::Printf(TEXT("yorunge%d"), Session), TEXT("Earth orbit"), TEXT("INSERTION CONFIRMED")); }
		else if (P == EA9ExPhase::LunarOrbit && Q == EA9ExPhase::OrbitInsertion) { Tell(this, EA9Moment::Milestone, FString::Printf(TEXT("ayyor%d"), Session), TEXT("Lunar orbit"), TEXT("CAPTURE CONFIRMED")); }
		else if (P == EA9ExPhase::Surface && !N.bBase) { Tell(this, EA9Moment::Milestone, FString::Printf(TEXT("yuzey%d"), Session), TEXT("The surface of the Moon"), TEXT("HATCH OPEN")); }
		else if (P != EA9ExPhase::Failed && P != EA9ExPhase::Complete) { Tell(this, EA9Moment::Checkpoint, FString::Printf(TEXT("asama%d_%d"), Session, N.Phase), FString()); }
	}
	if (N.Samples != Was.Samples && FMath::CountBits64(static_cast<uint32>(N.Samples)) > FMath::CountBits64(static_cast<uint32>(Was.Samples))) { Tell(this, EA9Moment::GoalDone, FString::Printf(TEXT("ornek%d_%d"), Session, N.Samples), FString()); }
	if (N.Experiments > Was.Experiments) { Tell(this, EA9Moment::GoalDone, FString::Printf(TEXT("deney%d_%d"), Session, N.Experiments), FString()); }

	// Üs, araştırma, bilim.
	if (N.Stage > Was.Stage) { Tell(this, EA9Moment::BaseGrown, FString::Printf(TEXT("asama_us%d"), N.Stage), FString(A9Base::StageName(N.Stage)).Replace(TEXT("   "), TEXT(": ")), TEXT("BASE LOG    STAGE COMPLETE"), TEXT("The base is ready for the next step.")); }
	else if (const uint32 New = N.Running & ~Was.Running)
	{
		if (Was.Running == 0 && N.bBase) { PlayOnce(W, 12); }      // üssün ilk çalışan yapısı: "First Light on the Moon"
		const int32 I = static_cast<int32>(FMath::CountTrailingZeros(New));
		const FA9BuildingSpec& S = A9Base::Buildings()[I];
		Tell(this, EA9Moment::BaseGrown, FString::Printf(TEXT("yapi%d"), I), S.Name, FString::Printf(TEXT("BASE LOG    %s IN SERVICE"), S.Code), S.Purpose);
	}
	if (const int32 New = N.Finds & ~Was.Finds) { Tell(this, EA9Moment::TechFound, FString::Printf(TEXT("kesif%d"), New), A9Tech::FindText(New & -New), TEXT("SCIENCE DESK    DISCOVERY CONFIRMED"), TEXT("New research is open to the teams.")); }
	for (int32 i = 0; i < FMath::Min(N.Tech.Num(), Was.Tech.Num()); ++i)
	{
		if (N.Tech[i] != A9Tech::Ready || Was.Tech[i] == A9Tech::Ready) { continue; }
		const A9Tech::FTech& Q = A9Tech::All()[i];
		Tell(this, EA9Moment::TechReady, FString::Printf(TEXT("teknik%d"), i), Q.Name, FString::Printf(TEXT("%s    RELEASED FOR SERVICE"), *FString(A9Tech::TeamName(Q.Team)).ToUpper()), Q.Gives);
		break;
	}
	if (N.Lab > Was.Lab) { Tell(this, EA9Moment::Research, FString::Printf(TEXT("lab%d"), N.Lab), TEXT("An experiment gave its result"), TEXT("SCI-02    LABORATORY REPORT"), TEXT("The numbers are in the station log.")); }

	// Tehlike geçti: alarm en az üç saniye sürmüşse ya da üssün arızası onarıldıysa.
	if (N.bAlarm && !Was.bAlarm) { AlarmSince = Now; }
	if (!N.bAlarm && Was.bAlarm && AlarmSince >= 0.0 && Now - AlarmSince > 3.0 && !N.bDebrief) { Tell(this, EA9Moment::AllClear, FString(), FString()); }
	if (N.Repairs > Was.Repairs && N.Faults < Was.Faults) { Tell(this, EA9Moment::AllClear, FString(), FString()); }

	// Yerler.
	if (N.bBase && !Was.bBase) { NewPlace(TEXT("Base"), TEXT("Moonbase"), TEXT("LUNAR NEAR SIDE    BUILT BY HAND AND ROBOT")); }
	if (N.bStation && !Was.bStation) { NewPlace(TEXT("Station"), TEXT("Meridian Station"), TEXT("LOW EARTH ORBIT")); }
	if (N.bDrone && !Was.bDrone) { NewPlace(TEXT("Drone"), TEXT("From above"), TEXT("REMOTE FLIGHT    SIGNAL ACQUIRED")); }
	if (N.bMars && !Was.bMars) { PlayOnce(W, 13); NewPlace(TEXT("Mars"), TEXT("Mars"), TEXT("ENTRY INTERFACE BEHIND YOU    THIN AIR AHEAD")); }
	if (N.MarsGood > Was.MarsGood) { Tell(this, EA9Moment::MarsLanding, FString::Printf(TEXT("mars%d"), N.MarsGood), TEXT("The red shore"), FString(), TEXT("Mars surface operations"), { FString::Printf(TEXT("Best distance to the mark    %.0f m"), FMath::Max(B.MarsLanding.BestMiss, 0.f)) }); }
	// Kişisel başarı: görev sonu kartı zaten sayıyorsa ayrı kart açılmaz.
	if (N.Marks > Was.Marks && !N.bDebrief) { Tell(this, EA9Moment::CrewDeed, FString::Printf(TEXT("nitelik%d"), N.Marks), TEXT("Your name is in the crew book again."), FString(), TEXT("NEW QUALIFICATION")); }
	Was = N;
}

void UA9PresentationSubsystem::Begin(const FA9MomentCard& C, double At)
{
	const FA9MomentSpec& S = A9Moments::Spec(C.Kind);
	const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	const float Level = FMath::Square(FMath::Clamp((R ? R->GetLevel(1) : 5) / 10.f, 0.f, 1.f)) * 2.4f;      // 5 = tasarım düzeyi (0.6)
	if (USoundBase* W = Sound(S.Sound); W && Level > 0.001f)
	{
		if (IsValid(Voice)) { Voice->FadeOut(0.5f, 0.f); }
		Voice = UGameplayStatics::CreateSound2D(this, W, FMath::Min(Level, 1.3f), 1.f, 0.f, nullptr, false, true);
		if (Voice) { Voice->Play(); VoiceEnds = At + W->GetDuration(); }
	}
	// Uzak yazıcı gerçekten çalışır: kâğıt çıktığı sürece tıkırdar.
	if (S.Style == EA9MomentStyle::Teleprinter) { if (USoundBase* W = Sound(TEXT("SUN_Teleks"))) { UGameplayStatics::PlaySound2D(this, W, 0.30f * UA9RadioSubsystem::Ambient(this), 1.f, 0.3f); } }
	UE_LOG(LogA9Present, Display, TEXT("[A9] An başladı: %s '%s'"), S.Name, *C.Title);
}

float UA9PresentationSubsystem::Danger() const
{
	const UWorld* W = GetWorld();
	float D = 0.f;
	if (const UA9LandingGuideSubsystem* G = W->GetSubsystem<UA9LandingGuideSubsystem>(); G && G->IsAlarmOn()) { D = 1.f; }
	// Mars alçalması: araç alçaldıkça ve yakıt azaldıkça.
	for (TActorIterator<AA9MarsLander> It(W); It; ++It) { if (It->IsOpen()) { D = FMath::Max(D, It->Tension()); } }
	// Üssün hava kaçağı: içeride ya da yakındaysa.
	if (Was.bBase && Was.Faults > 0)
	{
		const AA9BaseSite* S = AA9BaseSite::Find(W);
		if (S && !S->IsAway()) { for (const FA9BaseBuilding& X : A9LunarMemory::Get().Base.Buildings) { if (X.Fault == static_cast<uint8>(EA9Fault::Leak)) { D = FMath::Max(D, 0.45f); } } }
	}
	return D;
}

void UA9PresentationSubsystem::Score(float Dt)
{
	const UA9RadioSubsystem* R = UA9RadioSubsystem::Get(this);
	const UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>();
	const bool bRadio = R && R->IsOn();
	const float Level = CVarLayers.GetValueOnGameThread() ? FMath::Square(FMath::Clamp((R ? R->GetLevel(1) : 5) / 10.f, 0.f, 1.f)) * 2.4f : 0.f;
	const bool bOpen = IsOpen(), bWants = bOpen && Level > 0.001f && !bRadio && Was.Mission >= 0;
	const bool bHush = Now < VoiceEnds || (G && G->IsRadioTalking());
	Music.Tick(Dt, bWants ? Danger() : 0.f, bWants && !Was.bDebrief, bHush);
	if (Music.IsSilent())
	{
		for (UAudioComponent* C : Layers) { if (IsValid(C)) { C->Stop(); } }
		Layers.Reset();
		return;
	}
	if (Layers.Num() == 0)
	{
		// Dört katman aynı karede başlar: aynı uzunluk ve aynı ton, birlikte tek parça.
		for (const TCHAR* N : Stems)
		{
			USoundBase* W = Sound(N);
			UAudioComponent* C = W ? UGameplayStatics::CreateSound2D(this, W, 1.f, 1.f, 0.f, nullptr, false, false) : nullptr;
			if (C) { C->SetVolumeMultiplier(0.0001f); }
			Layers.Add(C);
		}
		for (UAudioComponent* C : Layers) { if (C) { C->Play(); } }
	}
	for (int32 i = 0; i < Layers.Num(); ++i) { if (IsValid(Layers[i])) { Layers[i]->SetVolumeMultiplier(FMath::Max(Music.Level[i] * FMath::Min(Level, 1.3f), 0.0001f)); } }
}

void UA9PresentationSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	UWorld* W = GetWorld();
	APlayerController* PC = W && W->HasBegunPlay() ? W->GetFirstPlayerController() : nullptr;
	if (!PC) { return; }
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);      // oyun saati hızlansa da yazı gerçek saniyede yürür
	Now += Dt;
	const int32 Mode = CVarShow.GetValueOnGameThread();
	Poll -= Dt;
	if (Poll <= 0.f) { Poll = 0.25f; Watch(); }
	Score(Dt);
	if (Mode <= 0) { Queue.Clear(); }
	const bool bOpen = Mode > 0 && IsOpen();
	if (Queue.Tick(Now, bOpen) && Queue.Current()) { Begin(*Queue.Current(), Now); }
	const FA9MomentCard* C = Queue.Current();
	const bool bPaint = C && bOpen && A9Moments::Spec(C->Kind).Style != EA9MomentStyle::Sound;
	if (bPaint && !Page)
	{
		Page = CreateWidget<UA9MomentWidget>(PC, UA9MomentWidget::StaticClass());
		if (Page) { Page->SetVisibility(ESlateVisibility::HitTestInvisible); Page->AddToViewport(12); }
	}
	if (Page)
	{
		const UA9LandingGuideSubsystem* G = W->GetSubsystem<UA9LandingGuideSubsystem>();
		const UA9ShipTalkSubsystem* Life = W->GetSubsystem<UA9ShipTalkSubsystem>();
		const bool bSpeech = (G && G->IsRadioTalking()) || (Life && Life->IsTalking());
		Gain = FMath::FInterpTo(Gain, bSpeech ? 1.f : 0.f, Dt, 4.f);                       // altyazıya yer açar
		Page->Set(bPaint ? C : nullptr, C ? Queue.Age(Now) : 0.0, Mode == 1, Gain);
		if (!bPaint && Queue.Waiting() == 0 && !C) { Page->RemoveFromParent(); Page = nullptr; }
	}
}

FString UA9PresentationSubsystem::Debug() const
{
	const FA9MomentCard* C = Queue.Current();
	return FString::Printf(TEXT("şimdi %s, bekleyen %d, gösterilen %d, atlanan %d | açık %d, görev %d, imza %d/%d yüklü | tehlike %.2f, katman %.2f %.2f %.2f %.2f, sessiz %.0f s, t=%.1f"),
		C ? A9Moments::Spec(C->Kind).Name : TEXT("-"), Queue.Waiting(), Queue.Shown, Queue.Dropped, IsOpen() ? 1 : 0, Was.Mission, Kept.Num(), 24, Music.Danger, Music.Level[0], Music.Level[1], Music.Level[2], Music.Level[3], Music.Quiet, Now);
}
