// AetherEventDirector.cpp

#include "Events/AetherEventDirector.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "HAL/IConsoleManager.h"
#include "Health/A9Health.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Living/A9LunarRover.h"
#include "Living/A9MeteorSubsystem.h"
#include "Moonbase/A9BaseSite.h"
#include "Operations/A9Operations.h"
#include "Production/A9Production.h"
#include "Player/A9Fall.h"
#include "Player/A9VisorDust.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Event, Log, All);

namespace
{
	constexpr float Beat = 0.25f;                  // sn; karar aralığı
	constexpr int32 MaxHistory = 40;
	TAutoConsoleVariable<int32> CVarEvents(TEXT("a9.Olaylar"), 1, TEXT("Yüzeyde dinamik olaylar: 0 kapalı, 1 açık."));

	FAutoConsoleCommandWithWorldAndArgs CmdEvent(TEXT("a9.Olay"), TEXT("Olaylar: durum | basla <ad> | bitir | tohum <n>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UAetherEventDirectorSubsystem* D = World ? World->GetSubsystem<UAetherEventDirectorSubsystem>() : nullptr;
			if (!D) { return; }
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			if (A == TEXT("basla") && Args.Num() > 1) { UE_LOG(LogA9Event, Display, TEXT("[A9] OLAY basla %s: %d"), *Args[1], D->Start(FName(*Args[1]))); }
			else if (A == TEXT("bitir")) { D->Finish(false); }
			else if (A == TEXT("tohum") && Args.Num() > 1) { D->Seed(FCString::Atoi(*Args[1])); }
			UE_LOG(LogA9Event, Display, TEXT("[A9] OLAY %s"), *D->DebugText());
		}));

	const TCHAR* Compass(const FVector& D)
	{
		// Dünya X ekseni kuzey sayılır; seyir göstergesiyle aynı kabul.
		static const TCHAR* const N[8] = { TEXT("north"), TEXT("north-east"), TEXT("east"), TEXT("south-east"), TEXT("south"), TEXT("south-west"), TEXT("west"), TEXT("north-west") };
		return N[(FMath::RoundToInt(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) / 45.0) + 8) % 8];
	}
}

// ---------------------------------------------------------------------------
// Tempo
// ---------------------------------------------------------------------------

bool FAetherPacing::Fits(const UAetherEventDefinition& D, const FAetherWorldContext& C) const
{
	if (Clock < QuietUntil || Tension + D.Tension > 1.f || C.Margin() < D.MinMargin || !C.bOnSurface || C.bInAir || C.bDown || C.bLeak || C.bQuiet) { return false; }
	if (const double* L = Last.Find(D.Id); L && Clock - *L < D.Cooldown) { return false; }
	switch (D.Category)
	{
	case EAetherEventCategory::Vehicle: return C.bDriving && C.DroveM > 500.0;                 // yalnız yorulan araç arızalanır
	case EAetherEventCategory::Power: return C.Dust > 0.12f || C.Cooling < 0.6f;               // sebep: toz ya da azalan su
	case EAetherEventCategory::Discovery: return C.FindM < 1500.0 && C.FindM > 120.0 && !C.bDriving;
	case EAetherEventCategory::Surface: return C.ShadeS > 45.0;
	default: return !C.bDriving;
	}
}

const UAetherEventDefinition* FAetherPacing::Pick(const TArray<TObjectPtr<UAetherEventDefinition>>& All, const FAetherWorldContext& C)
{
	float Sum = 0.f;
	for (const UAetherEventDefinition* D : All) { if (D && D->Weight > 0.f && Fits(*D, C)) { Sum += D->Weight; } }
	// Ortalama üç dakikada bir şans: uygun olmak, hemen olmak demek değildir.
	if (Sum <= 0.f || Dice.FRand() > Beat / 180.f) { return nullptr; }
	float At = Dice.FRand() * Sum;
	for (const UAetherEventDefinition* D : All) { if (D && D->Weight > 0.f && Fits(*D, C)) { At -= D->Weight; if (At <= 0.f) { return D; } } }
	return nullptr;
}

TArray<TObjectPtr<UAetherEventDefinition>> UAetherEventDirectorSubsystem::Defaults(UObject* Outer)
{
	TArray<TObjectPtr<UAetherEventDefinition>> R;
	auto Add = [&](const TCHAR* Id, EAetherEventCategory K, float Weight, float Cool, float Tension, float Breath, float Margin)
	{
		UAetherEventDefinition* D = NewObject<UAetherEventDefinition>(Outer);
		D->Id = Id; D->Category = K; D->Weight = Weight; D->Cooldown = Cool; D->Tension = Tension; D->Breath = Breath; D->MinMargin = Margin;
		R.Add(D);
	};
	Add(TEXT("Meteor.Shower"), EAetherEventCategory::Meteor, 1.f, 2700.f, 0.55f, 300.f, 1.8f);
	Add(TEXT("Solar.Storm"), EAetherEventCategory::Solar, 0.f, 0.f, 0.60f, 120.f, 0.f);         // yalnız benzetim başlatır
	Add(TEXT("Comms.Blackout"), EAetherEventCategory::Comms, 0.f, 600.f, 0.30f, 180.f, 0.f);    // yalnız fırtınanın zinciri
	Add(TEXT("Power.CoolingPump"), EAetherEventCategory::Power, 1.f, 2400.f, 0.45f, 300.f, 1.6f);
	Add(TEXT("Discovery.Signal"), EAetherEventCategory::Discovery, 1.4f, 1500.f, 0.10f, 180.f, 2.2f);
	Add(TEXT("Vehicle.Breaker"), EAetherEventCategory::Vehicle, 1.f, 1800.f, 0.40f, 240.f, 1.5f);
	Add(TEXT("Surface.ColdShadow"), EAetherEventCategory::Surface, 1.f, 1200.f, 0.20f, 150.f, 1.3f);
	Add(TEXT("Crew.AirRun"), EAetherEventCategory::Crew, 0.f, 900.f, 0.15f, 120.f, 0.f);        // havası azalana mürettebat gelir
	return R;
}

// ---------------------------------------------------------------------------
// Yaşam
// ---------------------------------------------------------------------------

bool UAetherEventDirectorSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && (W->WorldType == EWorldType::Game || W->WorldType == EWorldType::PIE);
}

void UAetherEventDirectorSubsystem::OnWorldBeginPlay(UWorld& W)
{
	Super::OnWorldBeginPlay(W);
	All = Defaults(this);
	Pace.Dice.Initialize(FMath::Rand());
	W.GetTimerManager().SetTimer(Timer, FTimerDelegate::CreateUObject(this, &UAetherEventDirectorSubsystem::Think), Beat, true);
}

void UAetherEventDirectorSubsystem::Deinitialize()
{
	if (UWorld* W = GetWorld()) { W->GetTimerManager().ClearTimer(Timer); }
	Super::Deinitialize();
}

float UAetherEventDirectorSubsystem::Jam(const UWorld* W)
{
	const UAetherEventDirectorSubsystem* D = W ? W->GetSubsystem<UAetherEventDirectorSubsystem>() : nullptr;
	return D && D->JamLeft > 0.f ? D->JamTo : 1.f;
}

void UAetherEventDirectorSubsystem::Tell(const TCHAR* T, float Seconds) const { if (Who.IsValid()) { Who->Tip(T, Seconds); } }

void UAetherEventDirectorSubsystem::Sound(const TCHAR* Name, float Volume) const
{
	if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Immersion/Audio/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(GetWorld(), S, Volume); }
}

void UAetherEventDirectorSubsystem::Remember(const TCHAR* What, int32 Value)
{
	TArray<FA9EventNote>& H = A9LunarMemory::Get().Events;
	while (H.Num() >= MaxHistory) { H.RemoveAt(0); }
	FA9EventNote& N = H.AddDefaulted_GetRef();
	N.What = What;
	N.Value = Value;
	N.When = FDateTime::Now();
	A9LunarMemory::Save();
}

void UAetherEventDirectorSubsystem::Gather()
{
	const bool bWas = Now.bOnSurface;
	const double Shade = Now.ShadeS;
	Now = FAetherWorldContext();
	if (!Who.IsValid()) { for (TActorIterator<AA9SurfaceAstronaut> It(GetWorld()); It; ++It) { Who = *It; break; } }
	AA9SurfaceAstronaut* A = Who.Get();
	if (!A || !A->IsActive()) { if (bWas && Live) { Finish(false); } return; }
	Now.bOnSurface = true;
	Now.bDriving = A->IsDriving();
	Now.bInAir = A->IsBreathing();
	Now.bSunny = A->IsSunny();
	Now.Oxygen = A->GetOxygen();
	Now.Cooling = A->GetCooling();
	Now.SecondsLeft = A->SecondsLeft();
	Now.SecondsHome = A->SecondsHome();
	Now.ShadeS = Now.bSunny || Now.bInAir ? 0.0 : Shade + Beat;
	if (const UA9Fall* F = A->GetFall()) { Now.bDown = F->IsDown(); Now.bLeak = F->Hull.HoleMm > 0.f && !F->Hull.bPatched; if (F->Visor.IsValid()) { Now.Dust = F->Visor->Mean(); } }
	if (const AA9LunarRover* R = A->GetRover()) { Now.bRover = true; Now.RoverCharge = R->GetCharge(); Now.DroveM = R->GetDroveM(); }
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	Now.Found = M.Found;
	if (const UA9LivingMoonSubsystem* L = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>())
	{
		Now.bQuiet = L->IsQuiet();
		for (int32 i = 0; i < L->FindPlaces().Num(); ++i) { if (!(M.Found & (1 << i))) { Now.FindM = FMath::Min(Now.FindM, FVector::Dist2D(L->FindPlaces()[i], A->GetActorLocation()) * 0.01); } }
	}
	if (AA9BaseSite::Find(GetWorld()))
	{
		const double Day = A9Ops::Today(M.Base);
		const A9Health::FStorm S = A9Health::StormAt(Day);
		const double H = (Day - S.Start) * 24.0;
		Now.bStorm = S.Id >= 0 && H >= 0.0 && H < 12.0;       // ilk yarım gün: parçacık akısı en yüksek
	}
}

void UAetherEventDirectorSubsystem::Think()
{
	if (CVarEvents.GetValueOnGameThread() == 0) { if (Live) { Finish(false); } return; }
	if (const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>(); Menu && Menu->IsMenuOpen()) { return; }
	Gather();
	JamLeft = FMath::Max(0.f, JamLeft - Beat);
	if (!Now.bOnSurface) { return; }
	Pace.Step(Beat);
	// Zincir: gerçek fırtına başlayınca telsiz yolu bozulur. Fırtınanın dozunu ve haberini üs yürütür.
	if (Now.bStorm && !bStormTold) { bStormTold = true; Pace.Tension = FMath::Min(1.f, Pace.Tension + 0.6f); Remember(TEXT("Solar.Storm"), 1); OnEvent.Broadcast(TEXT("Solar.Storm"), true); if (!Live) { Start(TEXT("Comms.Blackout")); } }
	if (!Now.bStorm) { bStormTold = false; }
	if (Live) { Run(Beat); return; }
	if (const UAetherEventDefinition* D = Pace.Pick(All, Now)) { Start(D->Id); }
}

bool UAetherEventDirectorSubsystem::Start(FName Id)
{
	if (Live) { return false; }
	Gather();
	if (!Now.bOnSurface || !Who.IsValid()) { return false; }
	const TObjectPtr<UAetherEventDefinition>* D = All.FindByPredicate([Id](const TObjectPtr<UAetherEventDefinition>& X) { return X && X->Id == Id; });
	if (!D) { return false; }
	Live = *D;
	Age = 0.f;
	Stage = 0;
	Flight = 0.0;
	FoundWas = Now.Found;
	Who->TakeEventUse();
	Pace.Begin(*Live);
	Remember(*Id.ToString(), 0);
	OnEvent.Broadcast(Id, true);
	UE_LOG(LogA9Event, Display, TEXT("[A9] OLAY başladı: %s | gerilim %.2f, dönüş payı %.1f"), *Id.ToString(), Pace.Tension, Now.Margin());
	return true;
}

void UAetherEventDirectorSubsystem::Finish(bool bSolved)
{
	if (!Live) { return; }
	const FName Id = Live->Id;
	if (Who.IsValid())
	{
		Who->EventPrompt.Reset();
		Who->CoolingLoad = 1.f;
		if (AA9LunarRover* R = Who->GetRover()) { R->PowerLimit = 1.f; }
	}
	// Yağmur geçti: bir tanesi üretim katının duvarını deldi. Ses ve kağıt bulur.
	if (Live->Category == EAetherEventCategory::Meteor)
	{
		FA9BaseRecord& B = A9LunarMemory::Get().Base;
		if (A9Base::Powered(B, EA9Building::Storage) && A9Floor::Puncture(B, 60.f)) { UE_LOG(LogA9Event, Display, TEXT("[A9] OLAY zinciri: üretim katı delindi")); }
	}
	Pace.End(*Live);
	Live = nullptr;
	if (bSolved) { Remember(*(Id.ToString() + TEXT(".Solved")), FMath::RoundToInt(Age)); }
	OnEvent.Broadcast(Id, false);
	UE_LOG(LogA9Event, Display, TEXT("[A9] OLAY bitti: %s, çözüldü %d, %.0f sn"), *Id.ToString(), bSolved, Age);
}

void UAetherEventDirectorSubsystem::Run(float Dt)
{
	AA9SurfaceAstronaut* A = Who.Get();
	if (!A) { Finish(false); return; }
	const float Was = Age;
	Age += Dt;
	auto At = [&](float T) { return Was < T && Age >= T; };
	switch (Live->Category)
	{
	case EAetherEventCategory::Meteor:
	{
		// İşaret: ufukta parlama. Saçılan taneler 45 derecelik yayla gelir: v2/g kadar yol, 2 v sin45 / g kadar süre. Çözüm: siper.
		UA9MeteorSubsystem* Sky = GetWorld()->GetSubsystem<UA9MeteorSubsystem>();
		constexpr double Metres = 2100.0;
		if (Flight <= 0.0) { const double V = FMath::Sqrt(Metres * 1.62); Flight = 2.0 * V * UE_INV_SQRT_2 / 1.62; }
		if (Stage == 0) { if (!Sky || !Sky->StrikeMoon(Metres)) { Finish(false); return; } Stage = 1; }
		if (At(3.f)) { Tell(TEXT("Impact on the horizon. Grains will arrive in under a minute. Get indoors or behind the lander"), 12.f); }
		const double Left = Flight - Age;
		if (Stage == 1 && Left <= 0.0)
		{
			Stage = 2;
			if (Sky && !Now.bInAir) { Sky->StrikeNear(0.0, false); }        // savrulan taneler çevreye de düşer
			const bool bShelter = Now.bInAir || Now.bDriving || A->IsSheltered();
			if (!bShelter)
			{
				if (UA9Fall* F = A->GetFall()) { F->Hull.Where = FVector2D(FMath::FRandRange(0.3, 0.7), FMath::FRandRange(0.28, 0.55)); if (F->Hull.Hit(0.08f, 0.f)) { Sound(TEXT("SW_DU_Cam"), 0.6f); } }
				Sound(TEXT("SW_DU_Tokez"), 0.35f);
				Tell(TEXT("Grains struck the suit. Check the visor"), 8.f);
			}
			else { Tell(TEXT("The grains missed you. Good shelter"), 6.f); }
			Finish(bShelter);
		}
		break;
	}
	case EAetherEventCategory::Comms:
		// Sebep: fırtınanın radyo gürültüsü. Çözüm: beklemek ya da büyük çanak (radyo sistemi çanağı kendisi hesaba katar).
		if (Stage == 0) { Stage = 1; JamLeft = 110.f; JamTo = 0.12f; Sound(TEXT("SW_DU_Parazit"), 0.5f); Tell(TEXT("Solar noise on the link. Earth may not hear you for two minutes"), 9.f); }
		if (JamLeft <= 0.f) { Sound(TEXT("SW_DU_Parazit"), 0.2f); Tell(TEXT("The link is clear again"), 6.f); Finish(true); }
		break;
	case EAetherEventCategory::Power:
		// Sebep: tozlu süblimatör. İşaret: soğutma suyu iki kat hızlı azalır. Çözüm: ikinci pompa.
		if (Stage == 0) { Stage = 1; A->CoolingLoad = 2.f; Tell(TEXT("Cooling pump is labouring. Water is going twice as fast"), 9.f); }
		A->EventPrompt = TEXT("E: Switch to the second pump");
		if (A->TakeEventUse()) { Tell(TEXT("Second pump running. Brush the dust off when you are home"), 7.f); Finish(true); }
		else if (Age > 240.f) { Tell(TEXT("The pump cleared itself"), 6.f); Finish(false); }
		break;
	case EAetherEventCategory::Discovery:
	{
		if (Stage == 0)
		{
			Stage = 1;
			FVector To = FVector::ZeroVector;
			double Best = 1.0e18;
			if (const UA9LivingMoonSubsystem* L = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()) { for (int32 i = 0; i < L->FindPlaces().Num(); ++i) { const FVector D = L->FindPlaces()[i] - A->GetActorLocation(); if (!(Now.Found & (1 << i)) && D.SizeSquared2D() < Best) { Best = D.SizeSquared2D(); To = D; } } }
			if (To.IsZero()) { Finish(false); return; }
			Tell(*FString::Printf(TEXT("A weak beat on the receiver, %s of here"), Compass(To)), 10.f);
			Sound(TEXT("SW_DU_Parazit"), 0.15f);
		}
		if (Now.Found != FoundWas) { Finish(true); }
		else if (Age > 900.f) { Finish(false); }
		break;
	}
	case EAetherEventCategory::Vehicle:
	{
		// Sebep: ısınan sürücü. İşaret: araç ağırlaşır. Çözüm: dur, inmeden şalteri kur.
		AA9LunarRover* R = A->GetRover();
		if (!R) { Finish(false); return; }
		if (Stage == 0) { Stage = 1; R->PowerLimit = 0.45f; Tell(TEXT("Two drive motors tripped. Stop and reset the breaker"), 9.f); }
		A->EventPrompt = Now.bDriving && FMath::Abs(R->GetSpeed()) < 12.0 ? TEXT("E: Reset the drive breaker") : TEXT("");
		if (!A->EventPrompt.IsEmpty() && A->TakeEventUse()) { Tell(TEXT("All four motors are back"), 6.f); Finish(true); }
		else if (Age > 300.f) { Finish(false); }
		break;
	}
	case EAetherEventCategory::Surface:
		// Sebep: gölgede toprak eksi 150 dereceye iner. Isıtıcı gözlüğü buğudan korur ama su devresi donar. Çözüm: güneşe çık.
		if (Stage == 0) { Stage = 1; Tell(TEXT("Deep shadow. The boots are cooling fast. Walk to the light"), 9.f); }
		A->CoolingLoad = 1.35f;
		if (Now.bSunny || Now.bInAir) { Tell(TEXT("Back in the sun"), 5.f); Finish(true); }
		else if (Age > 300.f) { Finish(false); }
		break;
	default: Finish(false); break;
	}
}

FString UAetherEventDirectorSubsystem::DebugText() const
{
	return FString::Printf(TEXT("durum: %s, aşama %d, yaş %.0f | gerilim %.2f, sessizlik %.0f sn | yüzey %d hava %d araç %d güneş %d, pay %.1f, toz %.2f, bulgu %.0f m, gölge %.0f sn | parazit %.0f sn | geçmiş %d"),
		Live ? *Live->Id.ToString() : TEXT("yok"), Stage, Age, Pace.Tension, FMath::Max(0.0, Pace.QuietUntil - Pace.Clock), Now.bOnSurface, Now.bInAir, Now.bDriving, Now.bSunny, Now.Margin(), Now.Dust, FMath::Min(Now.FindM, 99999.0), Now.ShadeS, JamLeft, A9LunarMemory::Get().Events.Num());
}

bool UAetherEventDirectorSubsystem::SelfTest(FString& Out)
{
	FString Bad;
	auto Say = [&](bool b, const TCHAR* N) { if (!b) { Bad += FString(TEXT(" ")) + N; } };
	TArray<TObjectPtr<UAetherEventDefinition>> D = Defaults(GetTransientPackage());
	uint8 Kinds = 0;
	for (const UAetherEventDefinition* X : D) { Kinds |= 1 << static_cast<int32>(X->Category); }
	Say(Kinds == 0xFF, TEXT("sekiz-tur"));
	// Dört saatlik yüzey: olay sayısı makul, aralar nefesli, aynı tohum aynı sıra.
	auto Play = [&](int32 Seed, float Oxygen, TArray<FString>& Log)
	{
		FAetherPacing P;
		P.Dice.Initialize(Seed);
		double Free = 0.0, Gap = 1.0e9;
		for (int32 i = 0; i < 4 * 3600 * 4; ++i)
		{
			P.Step(Beat);
			FAetherWorldContext C;
			const int32 Part = (i / 2400) % 4;
			C.bOnSurface = true; C.Dust = 0.3f; C.FindM = 600.0; C.SecondsLeft = 1500.0 * Oxygen; C.SecondsHome = 300.0;
			C.bDriving = Part == 1; C.DroveM = 900.0; C.bSunny = Part != 2; C.ShadeS = Part == 2 ? 90.0 : 0.0;
			if (P.Clock < Free) { continue; }
			if (const UAetherEventDefinition* E = P.Pick(D, C)) { if (Log.Num()) { Gap = FMath::Min(Gap, P.Clock - Free); } P.Begin(*E); Log.Add(FString::Printf(TEXT("%s@%.0f"), *E->Id.ToString(), P.Clock)); P.Clock += 60.0; P.End(*E); Free = P.Clock; }
		}
		return Gap;
	};
	TArray<FString> A, B, C, Low;
	const double Gap = Play(7, 1.f, A);
	Play(7, 1.f, B); Play(8, 1.f, C); Play(7, 0.2f, Low);
	Say(A == B, TEXT("ayni-tohum")); Say(A != C, TEXT("baska-tohum"));
	Say(A.Num() >= 8 && A.Num() <= 40, TEXT("siklik")); Say(Gap >= 149.0, TEXT("nefes")); Say(Low.Num() == 0, TEXT("az-hava"));
	TSet<FString> Names;
	for (const FString& S : A) { FString L, R; S.Split(TEXT("@"), &L, &R); Names.Add(L); }
	Say(Names.Num() >= 4, TEXT("cesit"));
	Out = FString::Printf(TEXT("4 saatte %d olay, %d tür, en kısa ara %.0f sn%s"), A.Num(), Names.Num(), Gap, *Bad);
	return Bad.IsEmpty();
}
