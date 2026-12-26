// A9MissionProgram.cpp

#include "Mission/A9MissionProgram.h"

#include "Career/A9Career.h"
#include "Crew/A9CrewGrowth.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Cinematics/A9CinematicDirector.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Expedition/A9ExpeditionController.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Horizon/A9FarTerrain.h"
#include "Materials/MaterialInterface.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Navigation/A9NavigationSubsystem.h"
#include "Spacecraft/FailureDirectorComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Talk/A9TalkSubsystem.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Mission, Log, All);

namespace
{
	const TCHAR* Limits = TEXT("Down 3 m/s, drift 1.5 m/s, tilt 12 degrees");
	const TCHAR* ReturnLimits = TEXT("12 g for the crew, 11 m/s into the water");

	FAutoConsoleCommandWithWorldAndArgs CmdMission(TEXT("a9.Gorev"), TEXT("Görev: a9.Gorev <kimlik> | durum"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UA9MissionProgram* P = World ? World->GetSubsystem<UA9MissionProgram>() : nullptr;
			if (!P) { return; }
			const int32 I = Args.Num() ? UA9MissionProgram::Find(Args[0]) : INDEX_NONE;
			if (I == INDEX_NONE) { UE_LOG(LogA9Mission, Display, TEXT("[A9] %s"), *P->DebugState()); return; }
			if (UA9MenuSubsystem* M = World->GetSubsystem<UA9MenuSubsystem>()) { M->ActionMission(I); }
		}));

	EA9Failure FaultByName(const FString& N)
	{
		if (N == TEXT("radar")) { return EA9Failure::RadarLoss; }
		if (N == TEXT("itki"))  { return EA9Failure::PartialThrustLoss; }
		return EA9Failure::None;
	}
}

const TArray<FA9MissionSpec>& UA9MissionProgram::All()
{
	static const TArray<FA9MissionSpec> List = []()
	{
		TArray<FA9MissionSpec> L;
		auto Add = [&L](const TCHAR* Id, const TCHAR* Title, const TCHAR* Summary, const TCHAR* Situation, const TCHAR* Objective, const TCHAR* Lim, EA9MissionStart Start) -> FA9MissionSpec&
		{
			FA9MissionSpec& S = L.AddDefaulted_GetRef();
			S.Id = Id; S.Title = Title; S.Summary = Summary; S.Situation = Situation; S.Objective = Objective; S.Limits = Lim; S.Start = Start;
			return S;
		};
		Add(TEXT("Expedition"), TEXT("The Complete Expedition"), TEXT("Launch, Travel, Land, Explore, Come Home. About Forty Minutes, Saved at Every Stage"),
			TEXT("Launch pad, before dawn's work begins. The rocket is fuelled and every system is off."), TEXT("Fly the whole mission: Earth orbit, the Moon, a walk on the surface, and the journey home"), Limits, EA9MissionStart::Expedition).bReturnHome = true;
		Add(TEXT("MoonHome"), TEXT("Moon and Home"), TEXT("Land on the Moon, Then Bring the Crew Home. About Twelve Minutes"),
			TEXT("Lunar orbit, 15,000 m. The landing site is ahead."), TEXT("Land safely, then survive re-entry and reach the recovery ship"), Limits, EA9MissionStart::Orbit).bReturnHome = true;
		Add(TEXT("PowerUp"), TEXT("Cold Cockpit"), TEXT("Wake a Dark Lander by Hand, Then Fly It. About Nine Minutes"),
			TEXT("Lunar orbit. Every system is off to save the batteries."), TEXT("Power the cockpit switch by switch, then brake and land"), Limits, EA9MissionStart::Orbit).bPowerUp = true;
		Add(TEXT("Descent"), TEXT("Lunar Descent"), TEXT("Orbit to Touchdown. About Six Minutes"),
			TEXT("Lunar orbit, 15,000 m, 1,673 m/s."), TEXT("Brake out of orbit and land"), Limits, EA9MissionStart::Orbit);
		Add(TEXT("Approach"), TEXT("Final Approach"), TEXT("Start at 900 m, Already Descending. About Three Minutes"),
			TEXT("900 m above the surface, falling at 20 m/s."), TEXT("Take the throttle and land"), Limits, EA9MissionStart::Approach);
		Add(TEXT("Return"), TEXT("Earth Return"), TEXT("Re-entry, Parachutes and Splashdown. About Five Minutes"),
			TEXT("20,000 km out and falling toward the entry corridor."), TEXT("Separate, turn the heat shield forward, ride it down"), ReturnLimits, EA9MissionStart::EarthReturn);

		{
			FA9MissionSpec& V = Add(TEXT("Station"), TEXT("Meridian Station"), TEXT("Dock in Earth Orbit, Go Inside, Refuel and Stow Supplies. About Ten Minutes"),
				TEXT("Earth orbit, 185 km. Meridian Station flies 400 km up."), TEXT("Dock, fill the ship's tank, stow three supply crates and return to the ship"), TEXT("Contact below 0.45 m/s, within 0.45 m of center"), EA9MissionStart::Segment);
			V.SegFrom = EA9ExPhase::Station; V.SegTo = EA9ExPhase::Station;
		}
		Add(TEXT("DarkHorizon"), TEXT("Operation Dark Horizon"), TEXT("A Crewed Expedition to the Far Side of the Moon"),
			TEXT("1969, alternate history. The South Pole-Aitken basin, where Earth is never in the sky."), TEXT("Lose sight of Earth, set up a relay, find out what the seismometer hears, choose what to bring home"), TEXT("Needs everything you have built on the Moon and in orbit"), EA9MissionStart::Segment).bHorizon = true;
		L.Last().SegFrom = EA9ExPhase::LunarOrbit; L.Last().SegTo = EA9ExPhase::HomeBurn;
		Add(TEXT("Free"), TEXT("Free Flight"), TEXT("Fly Over the Landing Site as Long as You Like. Nothing Is Scored"),
			TEXT("900 m above the surface. The tanks refill while you fly."), TEXT("Explore, practise, or simply look around"), TEXT("None. Results are not recorded"), EA9MissionStart::Approach).bFree = true;

		{
			FA9MissionSpec& V = Add(TEXT("Visit"), TEXT("Return to a Landing Site"), TEXT("Walk or Drive Where You Have Been Before"),
				TEXT("You are down near one of your earlier landing sites."), TEXT("Look around, find old signals, visit what you left"), TEXT("25 minutes of oxygen"), EA9MissionStart::Segment);
			V.bVisit = true; V.SegFrom = EA9ExPhase::Surface; V.SegTo = EA9ExPhase::Surface;
		}
		{
			FA9MissionSpec& V = Add(TEXT("Moonbase"), TEXT("Moonbase"), TEXT("Build a Settlement From Lunar Soil and Cargo"),
				TEXT("You are down on an empty plain. The first robots are still on Earth."), TEXT("Five stages, ten buildings: from a landing site to an advanced outpost"), TEXT("Suit oxygen fills up at the lander and indoors"), EA9MissionStart::Segment);
			V.bVisit = true; V.bBase = true; V.SegFrom = EA9ExPhase::Surface; V.SegTo = EA9ExPhase::Surface;
		}
		FA9MissionSpec* S = &Add(TEXT("Pinpoint"), TEXT("Pinpoint Landing"), TEXT("Set Down Beside the Landing Beacons"),
			TEXT("A supply sled is already down: four beacons, 70 m ahead and 30 m right."), TEXT("Touch down within 50 m of the beacons. Closer scores higher"), Limits, EA9MissionStart::Approach);
		S->bChallenge = true; S->PadForwardM = 70.f; S->PadRightM = 30.f;
		S = &Add(TEXT("ShortTanks"), TEXT("Short Tanks"), TEXT("Less Descent Fuel. No Time to Hover"),
			TEXT("A leak in orbit cost you part of the descent fuel."), TEXT("Land before the tanks run dry"), Limits, EA9MissionStart::Approach);
		S->bChallenge = true; S->FuelScale = 0.45f; S->FuelScaleReal = 0.8f;
		S = &Add(TEXT("RadarOut"), TEXT("Radar Silence"), TEXT("The Landing Radar Dies Below 700 m"),
			TEXT("The landing radar is unreliable. Expect to lose it."), TEXT("Land on the window view and the computer's estimate"), Limits, EA9MissionStart::Approach);
		S->bChallenge = true; S->Fault = TEXT("radar");
		S = &Add(TEXT("Steep"), TEXT("Steep Corridor"), TEXT("Too Steep Into the Atmosphere. Heavy g"),
			TEXT("A late correction left you at 7.3 degrees, near the steep edge."), TEXT("Keep the lift up and hold the load below 12 g"), ReturnLimits, EA9MissionStart::EarthReturn);
		S->bChallenge = true; S->EntryAngleDeg = -7.3f;
		S = &Add(TEXT("Shallow"), TEXT("Shallow Corridor"), TEXT("Too Flat. The Capsule Wants to Skip Back Into Space"),
			TEXT("You are at 5.6 degrees, near the shallow edge."), TEXT("Roll the lift down in time to stay in the atmosphere"), ReturnLimits, EA9MissionStart::EarthReturn);
		S->bChallenge = true; S->EntryAngleDeg = -5.6f;
		S = &Add(TEXT("TwoMains"), TEXT("Two Good Mains"), TEXT("One Main Parachute Fails to Open"),
			TEXT("One main parachute is damaged."), TEXT("Bring the crew down on the other two"), TEXT("12 g for the crew, 15 m/s into the water"), EA9MissionStart::EarthReturn);
		S->bChallenge = true; S->Fault = TEXT("ana1");

		S = &Add(TEXT("School"), TEXT("Flight School"), TEXT("Learn the Controls in Four Minutes. Nothing Can Go Wrong"),
			TEXT("120 m above a quiet plain. ADA holds the ship still."), TEXT("Do what the card on the screen says, one button at a time"), TEXT("None. Results are not recorded"), EA9MissionStart::Approach);
		S->bFree = true; S->bSchool = true;

		// ---- Kariyer uçuşları: kurgu. Gerçek olaylar Career() listesinde.
		S = &Add(TEXT("CFirstOrbit"), TEXT("First Climb"), TEXT("From the Launch Pad to Earth Orbit"), TEXT("A cold rocket on the pad. Nobody in this program has flown one yet."),
			TEXT("Power the cabin, ride three stages and reach a stable orbit"), TEXT("Stay close to the line in thick air. Low point above 120 km"), EA9MissionStart::Segment);
		S->bCareer = true; S->SegFrom = EA9ExPhase::Preflight; S->SegTo = EA9ExPhase::Ascent;
		S = &Add(TEXT("CReturn"), TEXT("The Long Fall"), TEXT("Bring a Capsule Down Through the Air"), TEXT("20,000 km out and falling toward the entry corridor."),
			TEXT("Survive re-entry and splash down"), ReturnLimits, EA9MissionStart::EarthReturn);
		S->bCareer = true;
		S = &Add(TEXT("CSteep"), TEXT("Heavy Air"), TEXT("A Steeper Entry, With More Load on the Crew"), TEXT("A small error has made the entry steeper than planned: 7.0 degrees."),
			TEXT("Hold the lift up and keep the load below 12 g"), ReturnLimits, EA9MissionStart::EarthReturn);
		S->bCareer = true; S->EntryAngleDeg = -7.0f;
		S = &Add(TEXT("CDocking"), TEXT("Close Company"), TEXT("Find Another Ship and Join It"), TEXT("The other ship is 230 m ahead and waiting."),
			TEXT("Dock slowly and on center"), TEXT("Contact below 0.45 m/s, within 0.45 m of center"), EA9MissionStart::Segment);
		S->bCareer = true; S->SegFrom = EA9ExPhase::Docking; S->SegTo = EA9ExPhase::Docking;
		S = &Add(TEXT("CEmergency"), TEXT("Dark Bus"), TEXT("Lose Power and Radio, and Keep the Course"), TEXT("On the way to the Moon. The electrical load has been unsteady since launch."),
			TEXT("Handle what fails, then correct the course"), TEXT("Moon pass near 110 km. Do not let the batteries fall below 25%"), EA9MissionStart::Segment);
		S->bCareer = true; S->SegFrom = EA9ExPhase::Outbound; S->SegTo = EA9ExPhase::Outbound;
		S = &Add(TEXT("CSoft"), TEXT("Soft Ground"), TEXT("Land Close to a Marked Site"), TEXT("Four beacons mark firm ground, 70 m ahead and 30 m right."),
			TEXT("Touch down gently within 50 m of the beacons"), Limits, EA9MissionStart::Approach);
		S->bCareer = true; S->PadForwardM = 70.f; S->PadRightM = 30.f;
		S = &Add(TEXT("CFarSide"), TEXT("Behind the Moon"), TEXT("Brake Into Lunar Orbit, Out of Contact"), TEXT("Falling past the Moon. The engine must fire on the far side, with no radio."),
			TEXT("Turn the engine forward, ignite on time and hold the attitude"), TEXT("Orbit near 110 km. A late burn means no capture"), EA9MissionStart::Segment);
		S->bCareer = true; S->SegFrom = EA9ExPhase::OrbitInsertion; S->SegTo = EA9ExPhase::OrbitInsertion;
		S = &Add(TEXT("CRehearsal"), TEXT("Up Again"), TEXT("Lift Off From the Moon and Reach Orbit"), TEXT("On the surface. The ascent engine has one chance to work."),
			TEXT("Arm the engine, lift off and follow the line to orbit"), TEXT("Keep the nose up until 2 km"), EA9MissionStart::Segment);
		S->bCareer = true; S->SegFrom = EA9ExPhase::LunarAscent; S->SegTo = EA9ExPhase::LunarAscent;
		S = &Add(TEXT("CLanding"), TEXT("Down to the Plain"), TEXT("From Lunar Orbit to the Surface"), TEXT("Lunar orbit, 15,000 m. The site lies beside a canyon."),
			TEXT("Brake out of orbit and land safely"), Limits, EA9MissionStart::Orbit);
		S->bCareer = true;
		return L;
	}();
	return List;
}

const TArray<UA9MissionProgram::FQualification>& UA9MissionProgram::Qualifications()
{
	static const TArray<FQualification> Q = {
		{ TEXT("FirstLanding"), TEXT("Boots on the Moon"), TEXT("Land and walk away") },
		{ TEXT("SoftLanding"),  TEXT("Feather Touch"),     TEXT("Touch down at 1 m/s or less") },
		{ TEXT("HandsOn"),      TEXT("Hands On"),          TEXT("Land safely without assistance") },
		{ TEXT("Pinpoint"),     TEXT("On the Mark"),       TEXT("Land within 15 m of the beacons") },
		{ TEXT("ShortTanks"),   TEXT("Fumes"),             TEXT("Complete Short Tanks") },
		{ TEXT("RadarOut"),     TEXT("By Eye"),            TEXT("Complete Radar Silence") },
		{ TEXT("PowerUp"),      TEXT("Cold Start"),        TEXT("Power up a dark cockpit by hand") },
		{ TEXT("Splashdown"),   TEXT("Home Again"),        TEXT("Bring a crew back to Earth") },
		{ TEXT("ManualEntry"),  TEXT("Corridor Pilot"),    TEXT("Fly re-entry without assistance") },
		{ TEXT("EdgeOfAir"),    TEXT("Edge of the Air"),   TEXT("Complete Steep and Shallow Corridor") },
		{ TEXT("MoonHome"),     TEXT("There and Back"),    TEXT("Complete Moon and Home") },
		{ TEXT("Geologist"),    TEXT("Field Geologist"),   TEXT("Bring home all five samples and run both experiments") },
		{ TEXT("Expedition"),   TEXT("The Whole Way"),     TEXT("Complete the full expedition") },
		{ TEXT("Orbit"),        TEXT("Above the Sky"),     TEXT("Fly a rocket from the pad to orbit") },
		{ TEXT("Docking"),      TEXT("Two Ships"),         TEXT("Dock at 0.2 m/s or less") },
		{ TEXT("FullTanks"),    TEXT("Careful Hands"),     TEXT("Land safely with 25 % of the fuel left") },
		{ TEXT("Career"),       TEXT("Twelve Years"),      TEXT("Complete the career, 1957 to 1969") } };
	return Q;
}

const TArray<FA9CareerStep>& UA9MissionProgram::Career()
{
	static const TArray<FA9CareerStep> C = {
		{ 1957, TEXT("CFirstOrbit"), TEXT("4 October 1957"),  TEXT("Sputnik 1, a Soviet satellite, becomes the first object in orbit. It carries no crew") },
		{ 1961, TEXT("CReturn"),     TEXT("12 April 1961"),   TEXT("Yuri Gagarin circles Earth once in Vostok 1, the first human in space") },
		{ 1962, TEXT("CSteep"),      TEXT("20 February 1962"),TEXT("John Glenn flies three orbits. A false heat shield warning makes his return tense") },
		{ 1965, TEXT("CDocking"),    TEXT("15 December 1965"),TEXT("Gemini VI-A meets Gemini VII: the first rendezvous of two crewed ships") },
		{ 1966, TEXT("CEmergency"),  TEXT("16 March 1966"),   TEXT("Gemini VIII makes the first docking, then spins out of control. The crew recovers") },
		{ 1966, TEXT("CSoft"),       TEXT("2 June 1966"),     TEXT("Surveyor 1 makes the first American soft landing on the Moon, without a crew") },
		{ 1968, TEXT("CFarSide"),    TEXT("24 December 1968"),TEXT("Apollo 8 enters lunar orbit with the first people to see the far side") },
		{ 1969, TEXT("CRehearsal"),  TEXT("22 May 1969"),     TEXT("Apollo 10 flies its lander to about 15 km above the Moon and climbs back") },
		{ 1969, TEXT("CLanding"),    TEXT("20 July 1969"),    TEXT("Apollo 11 lands. Neil Armstrong and Buzz Aldrin walk on the Moon") },
		{ 1969, TEXT("Expedition"),  TEXT("14 November 1969"),TEXT("Apollo 12 leaves for a precise landing beside Surveyor 3") } };
	return C;
}

int32 UA9MissionProgram::CareerProgress()
{
	int32 N = 0;
	while (N < Career().Num() && A9FlightLog::GetBest(Career()[N].MissionId) > 0) { ++N; }
	return N;
}

void UA9MissionProgram::CheckCareer() { if (CareerProgress() == Career().Num()) { Award(TEXT("Career")); } }

int32 UA9MissionProgram::Find(const FString& Id)
{
	return All().IndexOfByPredicate([&Id](const FA9MissionSpec& S) { return Id.Equals(S.Id, ESearchCase::IgnoreCase); });
}

bool UA9MissionProgram::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9MissionProgram::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9MissionProgram, STATGROUP_Tickables); }

FString UA9MissionProgram::LockReason(int32 Index)
{
	if (!All().IsValidIndex(Index) || !All()[Index].bHorizon) { return FString(); }
	const FA9LunarMemoryRecord& M = A9LunarMemory::Get();
	if (!M.Horizon.bAuthorized) { return FString::Printf(TEXT("Locked: %d of %d requirements ready"), A9Horizon::Met(M), A9Horizon::Count); }
	return A9Horizon::IsPlayable() ? FString() : FString(TEXT("Authorized. The expedition itself is still being built"));
}

void UA9MissionProgram::Select(int32 Index)
{
	if (!All().IsValidIndex(Index)) { return; }
	Active = Index;
	A9FarTerrain::Set(GetWorld(), All()[Index].bHorizon);
	Lunar = Home = FA9Score();
	PadDistance = -1.f;
	bLunarPending = bFaultPending = false;
	PowerStep = -1;
	NewAwards.Reset();
	Debrief.Reset();
	ClearPad();
	UE_LOG(LogA9Mission, Display, TEXT("[A9] Görev seçildi: %s"), All()[Index].Id);
}

// ---------------------------------------------------------------------------
// Ay
// ---------------------------------------------------------------------------

void UA9MissionProgram::OnDescentStart(ASpacecraftActor* InCraft, float NominalFuelKg)
{
	const FA9MissionSpec* S = GetActive();
	Craft = InCraft;
	bLunarPending = false;
	NewAwards.Reset();
	ClearPad();
	FreeFuelKg = NominalFuelKg;
	if (!S || !InCraft || S->Start == EA9MissionStart::EarthReturn) { return; }
	const float Fuel = Aether9CVars::IsEasyMode() ? FMath::Max(S->FuelScale, S->FuelScaleReal * 1.15f) : S->FuelScaleReal;
	if (Fuel < 1.f && NominalFuelKg > 0.f)
	{
		InCraft->GetSystemsComponent()->SetResourceLevels(NominalFuelKg * Fuel, -1.f, -1.f, -1.f);
		UE_LOG(LogA9Mission, Display, TEXT("[A9] Görev yakıtı: %.0f kg"), NominalFuelKg * Fuel);
	}
	bFaultPending = FaultByName(S->Fault) != EA9Failure::None;
	if (S->HasPad()) { PlacePad(InCraft); }
}

const TArray<UA9MissionProgram::FPowerStep>& UA9MissionProgram::PowerSteps()
{
	static const TArray<FPowerStep> S = {
		{ TEXT("MainBusA"),            TEXT("MAIN BUS A - ON"),        TEXT("COMPUTER, RADAR, DISPLAYS") },
		{ TEXT("MainBusB"),            TEXT("MAIN BUS B - ON"),        TEXT("ENGINE, THRUSTERS, PUMPS") },
		{ TEXT("InstrumentBacklight"), TEXT("INSTRUMENT LIGHT - UP"),  TEXT("TURN THE KNOB") },
		{ TEXT("RCSQuad1"),            TEXT("RCS QUAD 1 - OPEN"),      TEXT("ATTITUDE THRUSTERS") },
		{ TEXT("RCSQuad2"),            TEXT("RCS QUAD 2 - OPEN"),      TEXT("ATTITUDE THRUSTERS") },
		{ TEXT("RCSQuad3"),            TEXT("RCS QUAD 3 - OPEN"),      TEXT("ATTITUDE THRUSTERS") },
		{ TEXT("RCSQuad4"),            TEXT("RCS QUAD 4 - OPEN"),      TEXT("ATTITUDE THRUSTERS") },
		{ TEXT("DescentEngineArm"),    TEXT("DESCENT ENGINE - ARM"),   TEXT("LIFT THE RED GUARD FIRST") },
		{ TEXT("DSKY_PRO"),            TEXT("COMPUTER - PRESS PRO"),   TEXT("GO FOR POWERED FLIGHT") } };
	return S;
}

ABaseCockpitSwitch* UA9MissionProgram::FindSwitch(const ASpacecraftActor* C, FName Id)
{
	if (!C) { return nullptr; }
	if (ABaseCockpitSwitch* Sw = C->FindSwitchById(Id)) { return Sw; }
	for (TActorIterator<ABaseCockpitSwitch> It(C->GetWorld()); It; ++It) { if (It->GetSwitchId() == Id && !It->IsHidden()) { return *It; } }
	return nullptr;
}

void UA9MissionProgram::OnOrbitStart(ASpacecraftActor* InCraft)
{
	Craft = InCraft;
	PowerStep = -1;
	const FA9MissionSpec* S = GetActive();
	if (S && S->bPowerUp && InCraft) { BeginPowerUp(InCraft); }
}

void UA9MissionProgram::BeginPowerUp(ASpacecraftActor* InCraft)
{
	Craft = InCraft;
	if (!InCraft) { return; }
	// Şalterler fiziksel olarak kapatılır; sistemler onları dinler.
	for (int32 i = 0; i < PowerSteps().Num() - 1; ++i)
	{
		if (ABaseCockpitSwitch* Sw = FindSwitch(InCraft, PowerSteps()[i].SwitchId)) { Sw->SetPosition(0, false, false); }
	}
	InCraft->GetSystemsComponent()->SetBacklight(0.f);
	PowerStep = 0;
	PowerTime = 0.f;
	UE_LOG(LogA9Mission, Display, TEXT("[A9] Karanlık kokpit: %d adım, Bara A %d, Bara B %d"), PowerSteps().Num(), InCraft->GetSystemsComponent()->IsBusAPowered() ? 1 : 0, InCraft->GetSystemsComponent()->IsBusBPowered() ? 1 : 0);
}

bool UA9MissionProgram::IsPowerStepDone(int32 Step) const
{
	ASpacecraftActor* C = Craft.Get();
	if (!C || !PowerSteps().IsValidIndex(Step)) { return true; }
	const UShipSystemsComponent* Sys = C->GetSystemsComponent();
	if (Step == 0) { return Sys->IsBusAPowered(); }
	if (Step == 1) { return Sys->IsBusBPowered(); }
	if (Step == 2) { return Sys->GetState().BacklightLevel > 0.3f; }
	const ABaseCockpitSwitch* Sw = FindSwitch(C, PowerSteps()[Step].SwitchId);
	if (Step == PowerSteps().Num() - 1) { return false; }   // PRO: ConfirmPowerUp
	return !Sw || Sw->IsHidden() || Sw->GetPosition() > 0;  // bu kokpitte olmayan şalter atlanır
}

void UA9MissionProgram::TickPowerUp(float Dt)
{
	if (PowerStep < 0) { return; }
	PowerTime += Dt;
	if (PowerStep == 0 && PowerTime > 5.f) { if (UA9TalkSubsystem* Talk = GetWorld()->GetSubsystem<UA9TalkSubsystem>()) { Talk->Greet(); } }
	if (PowerTime > 0.5f && PowerStep < PowerSteps().Num() - 1 && IsPowerStepDone(PowerStep))
	{
		UE_LOG(LogA9Mission, Display, TEXT("[A9] Açılış adımı tamam: %s"), PowerSteps()[PowerStep].Title);
		++PowerStep;
		PowerTime = 0.f;
	}
}

bool UA9MissionProgram::ConfirmPowerUp()
{
	if (PowerStep != PowerSteps().Num() - 1) { return false; }
	PowerStep = -1;
	Award(TEXT("PowerUp"));
	UE_LOG(LogA9Mission, Display, TEXT("[A9] Kokpit hazır: uçuşa izin"));
	return true;
}

void UA9MissionProgram::PlacePad(ASpacecraftActor* InCraft)
{
	UWorld* World = GetWorld();
	const FRotator Yaw(0.f, InCraft->GetActorRotation().Yaw, 0.f);
	const FA9MissionSpec* S = GetActive();
	FVector Flat = InCraft->GetActorLocation() + Yaw.RotateVector(FVector(S->PadForwardM * 100.0, S->PadRightM * 100.0, 0.0));
	FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Pad), true, InCraft);
	TArray<AActor*> Attached;
	InCraft->GetAttachedActors(Attached, true, true);
	Q.AddIgnoredActors(Attached);
	auto Ground = [&](const FVector& P, FVector& Out)
	{
		FHitResult H;
		const bool bHit = World->LineTraceSingleByChannel(H, FVector(P.X, P.Y, P.Z), FVector(P.X, P.Y, P.Z - 5.0e5), ECC_Visibility, Q);
		Out = bHit ? FVector(H.ImpactPoint) : P;
		return bHit;
	};
	// Düz yer seç: 80 m içinde, iniş ayağı açıklığında en az yükseklik farkı olan nokta.
	{
		FVector Found;
		float Slope = 0.f;
		const FVector Nominal = Flat;
		if (UA9NavigationSubsystem::FindFlatSite(World, Q, Nominal, Yaw.Yaw, 8, Found, Slope)) { Flat.X = Found.X; Flat.Y = Found.Y; }
		UE_LOG(LogA9Mission, Display, TEXT("[A9] Hedef düzlüğü: eğim %.1f derece, %.0f m kaydırıldı"), Slope, FVector::Dist2D(Nominal, Flat) * 0.01);
	}
	if (!Ground(Flat, PadLocation)) { UE_LOG(LogA9Mission, Warning, TEXT("[A9] Hedef zemini bulunamadı; işaretler konmadı")); return; }
	bPad = true;

	UStaticMesh* Mast = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/VisualEvolution/Meshes/SM_VE_Isaret.SM_VE_Isaret"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Mast) { UE_LOG(LogA9Mission, Warning, TEXT("[A9] SM_VE_Isaret yok")); return; }
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	for (int32 i = 0; i < 4; ++i)
	{
		FVector P;
		// Dört direk, 9 m yarıçaplı kare: araç ortasına sığar.
		if (!Ground(PadLocation + FRotator(0.f, Yaw.Yaw + 45.f + 90.f * i, 0.f).Vector() * 900.0 + FVector(0, 0, 3000.0), P)) { continue; }
		if (AStaticMeshActor* A = World->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform(FRotator(0.f, 90.f * i, 0.f), P), SP))
		{
			A->SetMobility(EComponentMobility::Movable);
			A->GetStaticMeshComponent()->SetStaticMesh(Mast);
			A->GetStaticMeshComponent()->SetBoundsScale(12.f);   // lamba uzaklıkla büyür
			A->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			PadActors.Add(A);
		}
	}
	UE_LOG(LogA9Mission, Display, TEXT("[A9] İniş işaretleri: %d direk, hedef %s"), PadActors.Num(), *PadLocation.ToCompactString());
}

void UA9MissionProgram::ClearPad()
{
	for (const TWeakObjectPtr<AStaticMeshActor>& A : PadActors) { if (A.IsValid()) { A->Destroy(); } }
	PadActors.Reset();
	bPad = false;
}

bool UA9MissionProgram::GetPadOffset(float& OutForwardM, float& OutRightM, float& OutDistanceM) const
{
	const ASpacecraftActor* C = Craft.Get();
	if (!bPad || !C) { return false; }
	const FVector D = FRotator(0.f, C->GetActorRotation().Yaw, 0.f).UnrotateVector(PadLocation - C->GetActorLocation()) * 0.01;
	OutForwardM = static_cast<float>(D.X);
	OutRightM = static_cast<float>(D.Y);
	OutDistanceM = static_cast<float>(FVector2D(D.X, D.Y).Size());
	return true;
}

void UA9MissionProgram::OnLunarResult(const FA9FlightLogEntry& Entry)
{
	float F, R;
	PadDistance = -1.f;
	GetPadOffset(F, R, PadDistance);
	Lunar = ScoreLanding(Entry, PadDistance);
	LastFuel = Entry.FuelFraction;
	bLunarPending = true;   // devrilme olabilir: 3 sn sonra kesinleşir
	PendingTime = 0.f;
	UE_LOG(LogA9Mission, Display, TEXT("[A9] Görev puanı (iniş): %d, %s, hedefe %.1f m"), Lunar.Points, GradeName(GradeOf(Lunar)), PadDistance);
}

void UA9MissionProgram::CommitLunar()
{
	bLunarPending = false;
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	const FA9MissionSpec* S = GetActive();
	if (!Story || !S) { return; }
	if (S->bFree) { Debrief.Reset(); return; }
	if (Story->GetVerdict() == EA9LandingVerdict::Failed) { Lunar.bPassed = false; Lunar.Points = 0; }
	A9FlightLog::AddStat(TEXT("LandingTries"));
	A9Career::CountResult(Lunar.bPassed);
	const TArray<float> R = Story->GetTouchdownReport();
	if (Lunar.bPassed)
	{
		Award(TEXT("FirstLanding"));
		A9FlightLog::AddStat(TEXT("Landings"));
		A9FlightLog::SetRecord(TEXT("SoftestMs"), FMath::Abs(R[0]), true);
		A9FlightLog::SetRecord(TEXT("MostFuel"), LastFuel, false);
		if (PadDistance >= 0.f) { A9FlightLog::SetRecord(TEXT("ClosestM"), PadDistance, true); }
		if (LastFuel >= 0.25f && Story->GetVerdict() == EA9LandingVerdict::Soft && S->FuelScale >= 1.f) { Award(TEXT("FullTanks")); }
		if (FMath::Abs(R[0]) <= 1.f) { Award(TEXT("SoftLanding")); }
		if (!Lunar.bAssisted && Story->GetVerdict() == EA9LandingVerdict::Soft) { Award(TEXT("HandsOn")); }
		if (PadDistance >= 0.f && PadDistance <= 15.f) { Award(TEXT("Pinpoint")); }
		if (FCString::Strcmp(S->Id, TEXT("ShortTanks")) == 0) { Award(TEXT("ShortTanks")); }
		if (FCString::Strcmp(S->Id, TEXT("RadarOut")) == 0) { Award(TEXT("RadarOut")); }
	}
	if (!S->bReturnHome && !S->bHorizon) { A9FlightLog::SetBest(S->Id, GradeOf(Lunar)); }
	if (S->bCareer) { CheckCareer(); }
	const TArray<FString> Earned = A9Career::Refresh();

	Debrief.Reset();
	Debrief.Emplace(TEXT("Mission"), S->Title);
	Debrief.Emplace(TEXT("Landing"), Lunar.bPassed ? FString::Printf(TEXT("%s, %d points"), GradeName(GradeOf(Lunar)), Lunar.Points) : FString(TEXT("Failed")));
	Debrief.Emplace(TEXT("Touchdown"), FString::Printf(TEXT("Down %.1f m/s      Drift %.1f m/s      Tilt %.0f degrees"), FMath::Abs(R[0]), R[1], R[2]));
	if (Lunar.bPassed)
	{
		// İsteğe bağlı hedefler: dereceyi değiştirmez, tekrar uçmak için neden verir.
		auto Mark = [](bool b) { return b ? TEXT("done") : TEXT("open"); };
		Debrief.Emplace(TEXT("Optional goals"), FString::Printf(TEXT("1 m/s or less: %s      Drift below 0.3 m/s: %s      25%% fuel left: %s"), Mark(FMath::Abs(R[0]) <= 1.f), Mark(R[1] <= 0.3f), Mark(LastFuel >= 0.25f)));
	}
	if (PadDistance >= 0.f) { Debrief.Emplace(TEXT("Distance to beacons"), FString::Printf(TEXT("%.0f m"), PadDistance)); }
	// Eve dönüşlü görevde kayıt dönüşte açılır; iniş başarısızsa görev burada bitmiştir.
	if (!S->bReturnHome || !Lunar.bPassed) { CrewRow(S->Title, Lunar.Points, Lunar.bPassed, 6.f, { { EA9CrewDeed::Landing, !Lunar.bPassed ? 0 : (Lunar.Points >= 80 ? 2 : 1) } }); }
	for (const FString& E : Earned) { Debrief.Emplace(TEXT("Personnel file"), E); }
	for (const FString& A : NewAwards) { Debrief.Emplace(TEXT("New qualification"), A); }
}

void UA9MissionProgram::CrewRow(const TCHAR* Title, int32 Points, bool bPassed, float Hours, const TArray<FA9CrewTask>& Tasks)
{
	const FString R = A9Crew::Report(Title, Points, bPassed, Hours, Tasks);
	if (!R.IsEmpty()) { Debrief.Emplace(TEXT("Crew"), R); }
}

void UA9MissionProgram::Tick(float DeltaTime)
{
	TickPowerUp(DeltaTime);
	// Uçuş ve yüzey saatleri: menü kapalıyken geçen gerçek oyun süresi.
	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && GetActive())
	{
		const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
		const bool bSurface = Cast<AA9SurfaceAstronaut>(PC->GetPawn()) != nullptr;
		if ((!Menu || !Menu->IsMenuOpen()) && (bSurface || (Menu && Menu->IsSessionActive()))) { A9Career::AddTime(bSurface, FMath::Min(DeltaTime, 0.25f)); }
	}
	if (bLunarPending)
	{
		PendingTime += DeltaTime;
		if (PendingTime > 3.f) { CommitLunar(); }
	}
	ASpacecraftActor* C = Craft.Get();
	if (C && IsFreeFlight() && FreeFuelKg > 0.f)
	{
		FreeClock += DeltaTime;
		if (FreeClock > 1.f) { FreeClock = 0.f; if (C->GetSystemsComponent()->GetState().MainFuelFraction < 0.6f) { C->GetSystemsComponent()->SetResourceLevels(FreeFuelKg, 1.0e6f, -1.f, -1.f); } }
	}
	if (bFaultPending && C && GetActive())
	{
		const float Alt = C->GetTelemetryComponent()->GetTelemetry().TrueAltitude;
		if (Alt > 20.f && Alt < 700.f)
		{
			bFaultPending = false;
			C->GetFailureDirector()->TriggerFailure(FaultByName(GetActive()->Fault), -1.f, 600.f, TEXT("görev"));
			UE_LOG(LogA9Mission, Display, TEXT("[A9] Görev arızası: %s, %.0f m"), GetActive()->Fault, Alt);
		}
	}
}

// ---------------------------------------------------------------------------
// Dünya'ya dönüş
// ---------------------------------------------------------------------------

bool UA9MissionProgram::WillContinueHome() const
{
	const FA9MissionSpec* S = GetActive();
	const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
	return S && (S->bReturnHome || S->bHorizon) && Story && Story->GetVerdict() != EA9LandingVerdict::None && Story->GetVerdict() != EA9LandingVerdict::Failed;
}

bool UA9MissionProgram::TryContinueHome()
{
	if (!WillContinueHome()) { return false; }
	UA9FilmSubsystem* Films = GetWorld()->GetSubsystem<UA9FilmSubsystem>();
	if (Films && Films->IsPlaying()) { return true; }
	if (bLunarPending) { CommitLunar(); }
	if (IsExpedition() || GetActive()->bHorizon)
	{
		// Tam sefer: film yerine yüzey görevi gelir.
		const UA9StoryLoopSubsystem* Story = GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>();
		const TArray<float> R = Story->GetTouchdownReport();
		ExpeditionRecord.bLanded = true;
		if (Craft.IsValid()) { ExpeditionRecord.LandingLocation = Craft->GetActorLocation(); ExpeditionRecord.LandingRotation = Craft->GetActorRotation(); }
		ExpeditionRecord.LandingVS = R[0]; ExpeditionRecord.LandingHS = R[1]; ExpeditionRecord.LandingTilt = R[2]; ExpeditionRecord.LandingFuel = R[3];
		ExpeditionRecord.MissionTime += 2.6 * 3600.0;   // ayrılma, yörünge alçaltma ve iniş
		if (UA9LivingMoonSubsystem* Moon = GetActive()->bHorizon ? nullptr : GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>()) { Moon->SiteAt(ExpeditionRecord.LandingLocation, ExpeditionRecord.LandingRotation, TEXT("Expedition"), R[0]); }
		UE_LOG(LogA9Mission, Display, TEXT("[A9] Sefer: iniş tamam (%.2f m/s), yüzey görevi başlıyor"), R[0]);
		return AA9ExpeditionController::Launch(GetWorld(), EA9ExPhase::Surface) != nullptr;
	}
	if (UA9LivingMoonSubsystem* Moon = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>(); Moon && Craft.IsValid())
	{
		// Mürettebat eve döner, alt kademe kalır.
		Moon->SiteAt(Craft->GetActorLocation(), Craft->GetActorRotation(), TEXT("Moon and Home"), GetWorld()->GetSubsystem<UA9StoryLoopSubsystem>()->GetTouchdownReport()[0]);
		Moon->StageLeftBehind(Craft->GetActorLocation());
	}
	if (Films && UA9FilmSubsystem::TransitionsEnabled() && UA9CinematicDirector::IsEnabled())
	{
		// Kalkış ve dönüş yolu oynanamaz: aradaki boşluğu "Earthrise" filmi doldurur (atlanabilir).
		TWeakObjectPtr<UWorld> W = GetWorld();
		if (Films->PlayFilm(8, [W]() { if (W.IsValid()) { AA9EarthReturnController::Launch(W.Get()); } }))
		{
			UE_LOG(LogA9Mission, Display, TEXT("[A9] Zincir: iniş tamam, geçiş filmi, ardından Dünya'ya dönüş"));
			return true;
		}
	}
	UE_LOG(LogA9Mission, Display, TEXT("[A9] Zincir: iniş tamam, Dünya'ya dönüş başlıyor"));
	return AA9EarthReturnController::Launch(GetWorld()) != nullptr;
}

float UA9MissionProgram::GetEntryAngle(float Nominal) const
{
	const FA9MissionSpec* S = GetActive();
	if (S && S->EntryAngleDeg < 0.f) { return S->EntryAngleDeg; }
	if (IsExpedition() && ExpeditionRecord.EntryAngle < 0.f) { return ExpeditionRecord.EntryAngle; }   // oyuncunun kendi rotası
	if (Aether9CVars::GetRealism() < 2) { return Nominal; }
	// Advanced: seyir hatası. Uçuş sayısına bağlıdır; aynı kayıtla hep aynı sonuç (tekrarlanabilir).
	FRandomStream Rng(7919 * (A9FlightLog::Load().Num() + 1));
	return Nominal + Rng.FRandRange(-0.5f, 0.5f);
}

void UA9MissionProgram::OnReturnResult(const FA9FlightLogEntry& Entry, bool bRecovered, bool bFilm)
{
	const FA9MissionSpec* S = GetActive();
	if (!S) { return; }
	Home = ScoreReturn(Entry, bRecovered);
	if (IsExpedition() && !Lunar.bPassed && ExpeditionRecord.bLanded)
	{
		// Kayıttan devam edilmiş olabilir: iniş puanı kayıttaki temas değerlerinden yeniden kurulur.
		FA9FlightLogEntry L;
		L.Verdict = FMath::Abs(ExpeditionRecord.LandingVS) <= 3.f && ExpeditionRecord.LandingHS <= 1.5f && ExpeditionRecord.LandingTilt <= 12.f ? 1 : 2;
		L.VerticalSpeed = ExpeditionRecord.LandingVS; L.HorizontalSpeed = ExpeditionRecord.LandingHS; L.TiltDeg = ExpeditionRecord.LandingTilt; L.bAssisted = ExpeditionRecord.bAssisted;
		Lunar = ScoreLanding(L, -1.f);
	}
	const bool bChain = S->bReturnHome && Lunar.bPassed;
	if (!bChain) { NewAwards.Reset(); }
	if (Home.bPassed)
	{
		A9FlightLog::AddStat(TEXT("Splashdowns"));
		A9FlightLog::SetRecord(TEXT("LowestPeakG"), Entry.HorizontalSpeed, true);
		if (IsExpedition()) { A9FlightLog::AddStat(TEXT("Launches")); A9FlightLog::AddStat(TEXT("Dockings")); A9FlightLog::AddStat(TEXT("Samples"), ExpeditionRecord.SampleCount()); A9FlightLog::AddStat(TEXT("Walked"), ExpeditionRecord.EvaDistance); }
		Award(TEXT("Splashdown"));
		if (bFilm) { UA9FilmSubsystem::PlayOnce(GetWorld(), 15); }       // "Home": sonuç sayfasından önce
		if (!Home.bAssisted) { Award(TEXT("ManualEntry")); }
		if (bChain && !IsExpedition()) { Award(TEXT("MoonHome")); }
		if (bChain && IsExpedition())
		{
			Award(TEXT("Expedition"));
			if (ExpeditionRecord.SampleCount() == 5 && (ExpeditionRecord.Experiments & 3) == 3) { Award(TEXT("Geologist")); }
		}
	}
	FA9Score Total = Home;
	if (bChain) { Total.Points = IsExpedition() ? (Home.Points + Lunar.Points + ExpeditionRecord.Science()) / 3 : (Home.Points + Lunar.Points) / 2; }
	if (S->Start == EA9MissionStart::EarthReturn || bChain) { A9FlightLog::SetBest(S->Id, GradeOf(Total)); CheckCareer(); }
	if (A9FlightLog::GetBest(TEXT("Steep")) > 0 && A9FlightLog::GetBest(TEXT("Shallow")) > 0) { Award(TEXT("EdgeOfAir")); }

	A9Career::CountResult(Home.bPassed);
	const TArray<FString> Earned = A9Career::Refresh();
	const TArray<TPair<FString, FString>> LunarRows = Debrief;
	Debrief.Reset();
	Debrief.Emplace(TEXT("Mission"), S->Title);
	Debrief.Emplace(TEXT("Evaluation"), Total.bPassed ? FString::Printf(TEXT("%s, %d points"), GradeName(GradeOf(Total)), Total.Points) : FString(TEXT("Crew lost")));
	if (bChain)
	{
		for (const TPair<FString, FString>& Row : LunarRows) { if (Row.Key == TEXT("Landing") || Row.Key == TEXT("Touchdown")) { Debrief.Add(Row); } }
	}
	if (IsExpedition())
	{
		const FA9ExpeditionRecord& X = ExpeditionRecord;
		Debrief.Emplace(TEXT("Mission time"), X.TimeText());
		if (!bChain || LunarRows.Num() == 0) { Debrief.Emplace(TEXT("Touchdown"), FString::Printf(TEXT("Down %.1f m/s      Drift %.1f m/s      Tilt %.0f degrees"), FMath::Abs(X.LandingVS), X.LandingHS, X.LandingTilt)); }
		Debrief.Emplace(TEXT("Science"), FString::Printf(TEXT("%d of 100      %d of 5 samples      %.0f m walked"), X.Science(), X.SampleCount(), X.EvaDistance));
		Debrief.Emplace(TEXT("Navigation"), FString::Printf(TEXT("Corrections %.1f m/s      Entry angle %.2f degrees"), X.CorrectionDv, X.EntryAngle));
		Debrief.Emplace(TEXT("Docking"), FString::Printf(TEXT("Contact at %.2f m/s"), X.DockingSpeed));
		Debrief.Emplace(TEXT("Fuel left"), FString::Printf(TEXT("Lander %.0f%%      Command ship %.0f kg"), X.LandingFuel * 100.f, X.CruiseProp));
		Debrief.Emplace(TEXT("Faults handled"), FString::Printf(TEXT("%d      Retries %d"), X.FaultsHandled, X.Retries));
		if (Home.bPassed) { A9ExpeditionSave::Clear(); }   // sefer bitti: devam edilecek bir şey yok
	}
	Debrief.Emplace(TEXT("Re-entry"), FString::Printf(TEXT("Peak %.1f g      Splashdown %.1f m/s"), Entry.HorizontalSpeed, FMath::Abs(Entry.VerticalSpeed)));
	Debrief.Emplace(TEXT("Flight model"), Entry.bAssisted ? TEXT("Guided") : (Aether9CVars::GetRealism() < 2 ? TEXT("Standard") : TEXT("Advanced")));
	{
		const FA9ExpeditionRecord& X = ExpeditionRecord;
		auto Mark = [](const FA9Score& Q) { return !Q.bPassed ? 0 : (Q.Points >= 80 ? 2 : 1); };
		TArray<FA9CrewTask> Work = { { EA9CrewDeed::Return, Mark(Home) } };
		if (bChain) { Work.Add({ EA9CrewDeed::Landing, Mark(Lunar) }); }
		if (IsExpedition())
		{
			Work.Append({ { EA9CrewDeed::Launch, 1 }, { EA9CrewDeed::Docking, X.DockingSpeed <= 0.2f ? 2 : 1 }, { EA9CrewDeed::HealthWatch, Home.bPassed ? 1 : 0 }, { EA9CrewDeed::AirWatch, Home.bPassed ? 1 : 0 } });
			if (X.SampleCount() > 0) { Work.Add({ EA9CrewDeed::Samples, X.SampleCount() >= 5 ? 2 : 1 }); }
			for (int32 k = 0; k < FMath::Min(X.FaultsHandled, 3); ++k) { Work.Add({ EA9CrewDeed::Fault, 1 }); }
		}
		CrewRow(S->Title, Total.Points, Total.bPassed, IsExpedition() ? static_cast<float>(X.MissionTime / 3600.0) : 72.f, Work);
	}
	for (const FString& A : NewAwards) { Debrief.Emplace(TEXT("New qualification"), A); }
	for (const FString& E : Earned) { Debrief.Emplace(TEXT("Personnel file"), E); }
	Debrief.Emplace(TEXT("Rank"), RankName(A9FlightLog::GetQualifications().Num()));
	UE_LOG(LogA9Mission, Display, TEXT("[A9] Görev puanı (dönüş): %d, toplam %d, %s"), Home.Points, Total.Points, GradeName(GradeOf(Total)));
}

void UA9MissionProgram::OnSegmentResult(int32 Points, const TArray<TPair<FString, FString>>& Rows)
{
	const FA9MissionSpec* S = GetActive();
	if (!S || S->Start != EA9MissionStart::Segment) { return; }
	if (S->bVisit)
	{
		Debrief.Reset();
		Debrief.Emplace(TEXT("Mission"), S->Title);
		Debrief.Append(Rows);
		return;
	}
	const FA9ExpeditionRecord& X = ExpeditionRecord;
	FA9Score Score;
	Score.bPassed = true;
	Score.bAssisted = Aether9CVars::IsEasyMode();
	Score.Points = FMath::Clamp(Points - 5 * X.Retries, 10, Score.bAssisted ? 79 : 100);
	NewAwards.Reset();
	if (S->SegTo == EA9ExPhase::Ascent) { Award(TEXT("Orbit")); A9FlightLog::AddStat(TEXT("Launches")); }
	if (S->SegTo == EA9ExPhase::Docking) { A9FlightLog::AddStat(TEXT("Dockings")); A9FlightLog::SetRecord(TEXT("SoftestDock"), X.DockingSpeed, true); if (X.DockingSpeed <= 0.2f) { Award(TEXT("Docking")); } }
	if (X.FaultsHandled > 0) { A9FlightLog::AddStat(TEXT("Faults"), X.FaultsHandled); }
	A9FlightLog::SetBest(S->Id, GradeOf(Score));
	CheckCareer();
	const TArray<FString> Earned = A9Career::Refresh();
	Debrief.Reset();
	Debrief.Emplace(TEXT("Mission"), S->Title);
	Debrief.Emplace(TEXT("Evaluation"), FString::Printf(TEXT("%s, %d points"), GradeName(GradeOf(Score)), Score.Points));
	Debrief.Append(Rows);
	{
		TArray<FA9CrewTask> Work;
		if (S->SegTo == EA9ExPhase::Ascent) { Work.Add({ EA9CrewDeed::Launch, 1 }); }
		if (S->SegTo == EA9ExPhase::Docking) { Work.Add({ EA9CrewDeed::Docking, X.DockingSpeed <= 0.2f ? 2 : 1 }); }
		for (int32 k = 0; k < FMath::Min(X.FaultsHandled, 3); ++k) { Work.Add({ EA9CrewDeed::Fault, 1 }); }
		if (Work.Num()) { CrewRow(S->Title, Score.Points, true, 12.f, Work); }
	}
	if (X.Retries > 0) { Debrief.Emplace(TEXT("Retries"), FString::Printf(TEXT("%d, 5 points each"), X.Retries)); }
	for (const FString& A : NewAwards) { Debrief.Emplace(TEXT("New qualification"), A); }
	for (const FString& E : Earned) { Debrief.Emplace(TEXT("Personnel file"), E); }
	const int32 Done = CareerProgress();
	Debrief.Emplace(TEXT("Career"), FString::Printf(TEXT("%d of %d"), Done, Career().Num()));
	UE_LOG(LogA9Mission, Display, TEXT("[A9] Bölüm puanı: %s %d, %s, kariyer %d/%d"), S->Id, Score.Points, GradeName(GradeOf(Score)), Done, Career().Num());
}

// ---------------------------------------------------------------------------
// Puan
// ---------------------------------------------------------------------------

FA9Score UA9MissionProgram::ScoreLanding(const FA9FlightLogEntry& E, float PadDistanceM)
{
	FA9Score S;
	S.bAssisted = E.bAssisted;
	S.bPassed = E.Verdict == 1 || E.Verdict == 2;
	if (PadDistanceM > 50.f) { S.bPassed = false; }
	if (!S.bPassed) { return S; }
	float P = 100.f;
	P -= FMath::Max(FMath::Abs(E.VerticalSpeed) - 1.f, 0.f) * 20.f;
	P -= FMath::Max(FMath::Abs(E.HorizontalSpeed) - 0.3f, 0.f) * 25.f;
	P -= FMath::Max(FMath::Abs(E.TiltDeg) - 4.f, 0.f) * 2.5f;
	if (PadDistanceM >= 0.f) { P -= FMath::Max(PadDistanceM - 5.f, 0.f) * 1.2f; }
	if (E.Verdict == 2) { P = FMath::Min(P, 59.f); }
	if (E.bAssisted) { P = FMath::Min(P, 79.f); }   // yardımlı uçuş en fazla "Skilled"
	S.Points = FMath::Clamp(FMath::RoundToInt(P), 10, 100);
	return S;
}

FA9Score UA9MissionProgram::ScoreReturn(const FA9FlightLogEntry& E, bool bRecovered)
{
	FA9Score S;
	S.bAssisted = E.bAssisted;
	S.bPassed = bRecovered;
	if (!bRecovered) { return S; }
	float P = 100.f;
	P -= FMath::Max(E.HorizontalSpeed - 7.f, 0.f) * 9.f;                 // tepe g
	P -= FMath::Max(FMath::Abs(E.VerticalSpeed) - 10.5f, 0.f) * 10.f;    // suya çarpma
	if (E.bAssisted) { P = FMath::Min(P, 79.f); }
	S.Points = FMath::Clamp(FMath::RoundToInt(P), 10, 100);
	return S;
}

int32 UA9MissionProgram::GradeOf(const FA9Score& S)
{
	return !S.bPassed ? 0 : (S.Points >= 85 ? 3 : (S.Points >= 60 ? 2 : 1));
}

const TCHAR* UA9MissionProgram::GradeName(int32 Grade)
{
	static const TCHAR* Names[] = { TEXT("Not completed"), TEXT("Qualified"), TEXT("Skilled"), TEXT("Exceptional") };
	return Names[FMath::Clamp(Grade, 0, 3)];
}

const TCHAR* UA9MissionProgram::RankName(int32 N)
{
	return N <= 0 ? TEXT("Astronaut Candidate") : (N < 4 ? TEXT("Pilot") : (N < 7 ? TEXT("Senior Pilot") : (N < 11 ? TEXT("Commander") : TEXT("Chief Astronaut"))));
}

void UA9MissionProgram::Award(const TCHAR* Id)
{
	if (!A9FlightLog::AddQualification(Id)) { return; }
	for (const FQualification& Q : Qualifications())
	{
		if (FCString::Strcmp(Q.Id, Id) == 0) { NewAwards.Add(Q.Name); UE_LOG(LogA9Mission, Display, TEXT("[A9] Yeni nitelik: %s"), Q.Name); }
	}
}

FString UA9MissionProgram::GetResultText() const
{
	const int32 G = GradeOf(Lunar);
	return G > 0 ? FString(GradeName(G)).ToUpper() : FString();
}

FString UA9MissionProgram::DebugState() const
{
	const FA9MissionSpec* S = GetActive();
	float F = 0.f, R = 0.f, D = -1.f;
	GetPadOffset(F, R, D);
	FString Best;
	for (const FA9MissionSpec& M : All()) { Best += FString::Printf(TEXT(" %s=%d"), M.Id, A9FlightLog::GetBest(M.Id)); }
	return FString::Printf(TEXT("gorev=%s kariyer=%d inis=%d donus=%d hedef=%.0f nitelik=%d rutbe=%s en_iyi:%s"), S ? S->Id : TEXT("-"), CareerProgress(), Lunar.Points, Home.Points, D,
		A9FlightLog::GetQualifications().Num(), RankName(A9FlightLog::GetQualifications().Num()), *Best);
}
