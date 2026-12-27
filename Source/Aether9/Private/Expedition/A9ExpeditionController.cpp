// A9ExpeditionController.cpp : aşamalar ve kurallar. Sahne, kamera ve ses: A9ExpeditionScene.cpp

#include "Expedition/A9ExpeditionController.h"

#include "Gamepad/A9PadGuide.h"
#include "Expedition/A9ChaseHud.h"

#include "Mission/A9Coach.h"
#include "Gamepad/A9Gamepad.h"
#include "Crew/A9CrewGrowth.h"
#include "Camera/CameraComponent.h"
#include "Camera/HullCameraDirectorComponent.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/World.h"
#include "UI/A9MapTable.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "Horizon/A9HorizonSite.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Living/A9MeteorSubsystem.h"
#include "Mission/A9FlightLog.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/LightComponent.h"
#include "Environment/A9CabinSubsystem.h"
#include "Player/A9RideShake.h"
#include "Player/AstronautPawn.h"
#include "Station/A9OrbitalStation.h"
#include "Station/A9StationSim.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/A9LandingGear.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "UI/A9MenuSubsystem.h"
#include "Semiotic/A9Semiotic.h"
#include "Moonbase/A9BaseSim.h"
#include "Transit/A9TransitBook.h"

DEFINE_LOG_CATEGORY(LogA9Expedition);

using FSim = FA9TrajectorySimulation;

namespace
{
	/** Motor kesildikten sonra kalan hız hatası, m/s. Tasarım tahmini: küçük bir itki kuyruğu ve ölçü hatası. */
	constexpr double BurnResidual = 0.25;
	const FColor ExGreen = A9Semiotic::Color(EA9State::Normal), ExAmber = A9Semiotic::Color(EA9State::Caution), ExRed = A9Semiotic::Color(EA9State::Critical);

	FAutoConsoleCommandWithWorldAndArgs GExpeditionCmd(TEXT("a9.Sefer"),
		TEXT("Tam sefer: basla | devam | <aşama 0-13> | durum | gec | hizli 0|1 | kokpit | sinema | ileri | ariza bus|sapma"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const FString A = Args.Num() ? Args[0] : TEXT("durum");
			UA9MenuSubsystem* Menu = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr;
			if (!Menu) { return; }
			AA9ExpeditionController* C = AA9ExpeditionController::Find(World);
			if (A == TEXT("basla")) { Menu->ActionMission(UA9MissionProgram::Find(TEXT("Expedition"))); }
			else if (A == TEXT("devam")) { Menu->ActionContinueExpedition(); }
			else if (A.IsNumeric()) { Menu->StartExpeditionAt(static_cast<EA9ExPhase>(FMath::Clamp(FCString::Atoi(*A), 0, 13))); }
			else if (!C) { UE_LOG(LogA9Expedition, Display, TEXT("[A9] Sefer etkin değil")); }
			else if (A == TEXT("kokpit")) { C->SetCinematicView(false); }
			else if (A == TEXT("sinema")) { C->SetCinematicView(true); }
			else if (A == TEXT("ileri")) { C->Proceed(); }
			else if (A == TEXT("hizli")) { C->SetHurry(!Args.IsValidIndex(1) || Args[1] != TEXT("0")); }
			else if (A == TEXT("yuru") || A == TEXT("sirket") || A == TEXT("acilis") || A == TEXT("metal") || A == TEXT("boya") || A == TEXT("yakit") || A == TEXT("git") || A == TEXT("harita") || A == TEXT("sandik") || A == TEXT("catal") || A == TEXT("saha") || A == TEXT("yaz") || A == TEXT("zincir") || A == TEXT("kaynak") || A == TEXT("tren") || A == TEXT("binis") || A == TEXT("hat") || A == TEXT("merkez") || A == TEXT("uyan") || A == TEXT("ic") || A == TEXT("radyo") || A == TEXT("pompa") || A == TEXT("salter") || A == TEXT("silo") || A == TEXT("moto") || A == TEXT("huey") || A == TEXT("alet") || A == TEXT("asansor") || A == TEXT("ev") || A == TEXT("kasaba") || A == TEXT("gok") || A == TEXT("polis") || A == TEXT("olta") || A == TEXT("orman") || A == TEXT("kadro") || A == TEXT("yan") || A == TEXT("tunel") || A == TEXT("dolap") || A == TEXT("yer") || A == TEXT("bak") || A == TEXT("comel") || A == TEXT("alarm") || A == TEXT("bin") || A == TEXT("in") || A == TEXT("van") || A == TEXT("sur") || A == TEXT("arac") || A == TEXT("vinc") || A == TEXT("bisiklet") || A == TEXT("gol")) { auto F = [&](int32 i) { return Args.IsValidIndex(i) ? FCString::Atof(*Args[i]) : 0.f; }; UE_LOG(LogA9Expedition, Display, TEXT("[A9] %s"), *C->WalkDebug(A, F(1), F(2), F(3))); }
			else if (A == TEXT("oda")) { UE_LOG(LogA9Expedition, Display, TEXT("[A9] ODA: %s"), *C->RoomText()); }
			else if (A == TEXT("ariza")) { C->InjectFault(Args.IsValidIndex(1) ? Args[1] : FString()); }
			else { UE_LOG(LogA9Expedition, Display, TEXT("[A9] %s"), *C->DebugText()); }
		}));

	FString Km(double M) { return M >= 1.0e6 ? FString::Printf(TEXT("%.0f KM"), M / 1000.0) : (M >= 10000.0 ? FString::Printf(TEXT("%.1f KM"), M / 1000.0) : FString::Printf(TEXT("%.0f M"), M)); }
	FString Kms(double V) { return V >= 1000.0 ? FString::Printf(TEXT("%.2f KM/S"), V / 1000.0) : FString::Printf(TEXT("%.0f M/S"), V); }
	FString Clocked(double S) { const int32 T = FMath::Max(0, FMath::CeilToInt(S)); return T >= 3600 ? FString::Printf(TEXT("%d:%02d:%02d"), T / 3600, (T / 60) % 60, T % 60) : FString::Printf(TEXT("%d:%02d"), T / 60, T % 60); }
}

// ---------------------------------------------------------------------------
// Bulma, başlatma
// ---------------------------------------------------------------------------

AA9ExpeditionController* AA9ExpeditionController::Find(const UWorld* World)
{
	if (!World) { return nullptr; }
	for (TActorIterator<AA9ExpeditionController> It(World); It; ++It) { if (IsValid(*It)) { return *It; } }
	return nullptr;
}

bool AA9ExpeditionController::IsExternalMission(const UWorld* World) { return AA9EarthReturnController::Find(World) || Find(World); }
bool AA9ExpeditionController::IsSpaceStage(const UWorld* World)
{
	const AA9ExpeditionController* C = Find(World);
	return AA9EarthReturnController::Find(World) || (C && C->bSpace);
}

AA9ExpeditionController* AA9ExpeditionController::Launch(UWorld* World, EA9ExPhase InPhase)
{
	if (!World) { return nullptr; }
	if (AA9ExpeditionController* Old = Find(World)) { Old->Destroy(); }
	AA9ExpeditionController* C = World->SpawnActorDeferred<AA9ExpeditionController>(StaticClass(), FTransform::Identity, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!C) { return nullptr; }
	C->Phase = InPhase;
	C->FinishSpawning(FTransform::Identity);
	return C;
}

bool AA9ExpeditionController::bTookOver = false;
FA9ExpeditionRecord AA9ExpeditionController::KeptRecord;

/** ELDEN ELE: az önce suya inen uçuşun kurtarması. Oyuncunun seferi el değmeden saklanır; bu bölüm kayda hiçbir şey yazmaz. */
void AA9ExpeditionController::TakeOver(UWorld* World)
{
	UA9MissionProgram* P = World ? World->GetSubsystem<UA9MissionProgram>() : nullptr;
	if (!P) { return; }
	KeptRecord = P->Expedition();
	bTookOver = true;
	if (AA9ExpeditionController* C = Launch(World, EA9ExPhase::Preflight)) { C->bRelief = true; }
	else { bTookOver = false; }
}

bool AA9ExpeditionController::IsTestPilot() { static const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot")); return V && V->GetInt() != 0; }

FA9ExpeditionRecord& AA9ExpeditionController::Rec() const
{
	static FA9ExpeditionRecord Empty;
	UA9MissionProgram* P = GetWorld() ? GetWorld()->GetSubsystem<UA9MissionProgram>() : nullptr;
	return P ? P->Expedition() : Empty;
}

bool AA9ExpeditionController::TestPilot() const
{
	static const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.TestPilot"));
	return V && V->GetInt() != 0;
}

bool AA9ExpeditionController::Auto() const { return Aether9CVars::IsEasyMode() || TestPilot(); }
FVector2D AA9ExpeditionController::Stick() const { return Pilot.IsValid() ? Pilot->GetAttitudeInput() : FVector2D::ZeroVector; }

void AA9ExpeditionController::Say(const TCHAR* Line, bool bUrgent) const
{
	if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ExternalSay(Line, bUrgent); }
}

// ---------------------------------------------------------------------------
// Yaşam
// ---------------------------------------------------------------------------

void AA9ExpeditionController::BeginPlay()
{
	Super::BeginPlay();
	UWorld* World = GetWorld();
	for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; }
	APlayerController* PC = World->GetFirstPlayerController();
	Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	if (Pilot.IsValid()) { Pilot->ResetHead(); }   // her bölüm pencereye bakarak başlar
	if (const UA9MissionProgram* P = World->GetSubsystem<UA9MissionProgram>()) { bHorizon = P->GetActive() && P->GetActive()->bHorizon; }
	// Yüzeyde başlayan ya da kayıttan süren sefer: araç inmiş değildir, önce ayaklarının üstüne oturtulur (yoksa alt kademe toprağın içinde kalıyordu).
	if (Craft.IsValid() && (Phase == EA9ExPhase::Surface || Phase == EA9ExPhase::LunarAscent)) { A9LandingGear::Settle(Craft.Get()); }
	CraftHome = Craft.IsValid() ? Craft->GetActorTransform() : FTransform::Identity;
	Stage = CraftHome.GetLocation() + FVector(0, 0, 5.0e6);
	SetActorLocation(Stage);
	Rec().bAssisted = Aether9CVars::IsEasyMode();
	Sim.MoonAngle0 = Rec().MoonAngle;
	Sim.Time = Rec().MissionTime;
	if (Craft.IsValid())
	{
		Craft->SetThrottleLever(0.f);
		if (UHullCameraDirectorComponent* D = Craft->FindComponentByClass<UHullCameraDirectorComponent>()) { D->ReturnToCockpit(); D->SetPlayerControlLocked(true); }
	}
	if (AAstronautPawn* P = Pilot.Get())
	{
		P->OnCycleExternalCameraRequested.AddUniqueDynamic(this, &AA9ExpeditionController::HandleCinematicRequest);
		P->OnCockpitViewRequested.AddUniqueDynamic(this, &AA9ExpeditionController::HandleCockpitRequest);
	}
	BuildStage();
	const EA9ExPhase First = Phase;
	if (First != EA9ExPhase::Surface && First != EA9ExPhase::LunarAscent) { EnterSpace(); }
	else if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetHeld(true); }
	Phase = EA9ExPhase::Complete;   // SetPhase geçişi kaydetsin
	SetPhase(First);
	SetCinematicView(false);
	if (bTookOver) { BeginWalk(true); Fade(1.f, 1.f, 0.1f); }
	else { BeginWalk(); Fade(1.f, 0.f, 2.f); }
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Sefer başladı: %s, görev süresi %s, %s"), FA9ExpeditionRecord::PhaseTitle(First), *Rec().TimeText(), Auto() ? TEXT("Guided") : TEXT("elle"));
}

void AA9ExpeditionController::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Reason == EEndPlayReason::Destroyed)
	{
		UWorld* World = GetWorld();
		if (bRelief) { bTookOver = false; if (UA9MissionProgram* P = World->GetSubsystem<UA9MissionProgram>()) { P->Expedition() = KeptRecord; } }
		if (SunLight.IsValid() && DawnSet >= 0.f) { SunLight->SetIntensity(SunFull); SunLight->SetLightColor(SunTint); }
		if (UDirectionalLightComponent* Sun = Cast<UDirectionalLightComponent>(SunLight.Get()))
		{
			if (Sun->GetOwner()) { Sun->GetOwner()->SetActorRotation((-SunHome).Rotation()); }
			Sun->SetDynamicShadowDistanceMovableLight(SunShadowFar);
			Sun->ContactShadowLength = SunContact;
			Sun->MarkRenderStateDirty();
		}
		if (UA9CabinSubsystem* Cabin = World->GetSubsystem<UA9CabinSubsystem>()) { Cabin->SetSunScale(1.f); }
		SetParam(TEXT("Safak"), 0.f); SetParam(TEXT("AlevGuc"), 0.f); SetParam(TEXT("Yagis"), 0.f); SetParam(TEXT("DunyaHava"), 0.f); SetParam(TEXT("Kutup"), 0.f);
		if (Astronaut) { Astronaut->Destroy(); Astronaut = nullptr; }
		if (AA9HorizonSite* FarSite = AA9HorizonSite::Find(World)) { FarSite->Destroy(); }
		EndStation();
		if (Hud) { Hud->RemoveFromParent(); Hud = nullptr; }
		if (MapTable) { MapTable->Close(); MapTable->RemoveFromParent(); MapTable = nullptr; }
		HideWorld(false);
		for (const TWeakObjectPtr<AActor>& W : HiddenHull) { if (W.IsValid()) { W->SetActorHiddenInGame(false); } }
		APlayerController* PC = World->GetFirstPlayerController();
		if (AAstronautPawn* P = Pilot.Get())
		{
			P->OnCycleExternalCameraRequested.RemoveDynamic(this, &AA9ExpeditionController::HandleCinematicRequest);
			P->OnCockpitViewRequested.RemoveDynamic(this, &AA9ExpeditionController::HandleCockpitRequest);
			P->SetGForceVignette(0.f); P->SetStressLevel(0.f); P->SetEngineVibration(0.f);
			if (PC) { P->EnableInput(PC); PC->SetViewTargetWithBlend(P, 0.f); }
		}
		if (ASpacecraftActor* C = Craft.Get())
		{
			C->SetActorTransform(CraftHome, false, nullptr, ETeleportType::TeleportPhysics);
			if (USpacecraftFlightComponent* Fl = C->GetFlightComponent()) { Fl->SetHold(USpacecraftFlightComponent::EHold::None); }
			C->GetTelemetryComponent()->SetOrbitOverride(false);
			if (UHullCameraDirectorComponent* D = C->FindComponentByClass<UHullCameraDirectorComponent>()) { D->SetPlayerControlLocked(false); }
		}
		if (UA9StoryLoopSubsystem* Story = World->GetSubsystem<UA9StoryLoopSubsystem>()) { Story->SetHeld(false); }
		if (UA9LandingGuideSubsystem* G = World->GetSubsystem<UA9LandingGuideSubsystem>()) { G->ClearExternal(); }
		Fade(0.f, 0.f, 0.01f);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Sefer denetleyicisi kapandı (%s)"), FA9ExpeditionRecord::PhaseTitle(Phase));
	}
	Super::EndPlay(Reason);
}

void AA9ExpeditionController::Checkpoint(EA9ExPhase At)
{
	if (bTookOver) { return; }                    // elden ele kurtarma oyuncunun seferini ezmez
	FA9ExpeditionRecord& R = Rec();
	R.Phase = At;
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	R.MissionTime = Sim.Time;
	R.MoonAngle = Sim.MoonAngle0;
	if (Sim.Stage >= 3) { R.CruiseProp = static_cast<float>(Sim.Prop); }
	if (!Program || !Program->IsSegment()) { A9ExpeditionSave::Write(R); }   // kariyer bölümü oyuncunun seferini ezmez
}

void AA9ExpeditionController::SetPhase(EA9ExPhase New)
{
	const EA9ExPhase Old = Phase;
	if (const UA9MissionProgram* Career = GetWorld()->GetSubsystem<UA9MissionProgram>(); Career && Career->IsSegment() && Old == Career->GetActive()->SegTo && New != EA9ExPhase::Failed && New != Old) { FinishSegment(); return; }
	Phase = New;
	if (New >= EA9ExPhase::TransLunarBurn && New <= EA9ExPhase::Inbound && Old < EA9ExPhase::TransLunarBurn) { A9MoonMaps::Hold(true); }      // yolculuk başlarken Ay'ın dokuları arka planda gelir
	// Ulaşım ağı: oyuncunun kendi uçtuğu parça kalıcı izin kazanır (yalnız sırayla geçilen aşamalar, testle atlananlar değil).
	{
		int32 From = -1, To = -1;
		if (New == EA9ExPhase::Station && Old == EA9ExPhase::EarthOrbit) { From = A9Transit::EarthBase; To = A9Transit::Meridian; }
		else if (New == EA9ExPhase::LunarOrbit && Old == EA9ExPhase::OrbitInsertion) { From = A9Transit::Meridian; To = A9Transit::LunarOrbit; }
		else if (New == EA9ExPhase::Surface && Old == EA9ExPhase::Landing) { From = A9Transit::LunarOrbit; To = A9Transit::MoonBase; }
		else if (New == EA9ExPhase::HomeBurn && Old == EA9ExPhase::Docking) { From = A9Transit::MoonBase; To = A9Transit::LunarOrbit; }
		else if (New == EA9ExPhase::EarthReturn && Old == EA9ExPhase::Inbound) { From = A9Transit::LunarOrbit; To = A9Transit::EarthBase; }
		if (From >= 0) { A9TransitBook::Flew(A9LunarMemory::Get().Base, From, To); A9LunarMemory::Save(); }
	}
	PhaseTime = StepTime = SwitchTimer = 0.f;
	Step = 0;
	Warp = 1.0;
	bBurning = bIgnitionSaid = false;
	Shot = -1;
	if (Old == EA9ExPhase::Station && New != EA9ExPhase::Station) { EndStation(); }
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Sefer: %s -> %s | görev %s, oyun %.0f s | Dünya'dan %.0f km, Ay'dan %.0f km, hız %.0f m/s, yakıt %.0f kg, pil %.0f%%"),
		FA9ExpeditionRecord::PhaseTitle(Old), FA9ExpeditionRecord::PhaseTitle(New), *Rec().TimeText(), Clock, Sim.EarthAltitude() / 1000.0, Sim.MoonAltitude() / 1000.0, Sim.V.Len(), Sim.Prop, Rec().Battery * 100.f);

	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	switch (New)
	{
	case EA9ExPhase::Preflight:
		Rec() = FA9ExpeditionRecord();
		Rec().bAssisted = Aether9CVars::IsEasyMode();
		Sim.ResetOnPad();
		bOnPad = true;
		BuildSite();
		BuildRocket();
		if (Program && Craft.IsValid()) { Program->BeginPowerUp(Craft.Get()); }
		Say(TEXT("EX_Welcome"));
		Say(TEXT("EX_PreCrew"));
		Checkpoint(New);
		break;
	case EA9ExPhase::Countdown:
		Say(TEXT("EX_Checks"));
		break;
	case EA9ExPhase::Ascent:
		ManualPitch = UE_HALF_PI;
		StageCoast = -1.f;
		Sim.Throttle = 1.0;
		break;
	case EA9ExPhase::EarthOrbit:
	{
		if (Sim.Stage != 2 || Old == EA9ExPhase::Complete) { Sim.ShipProp = Rec().ShipTank > 0.f ? Rec().ShipTank : FSim::CruisePropKg; Sim.PlaceInParkingOrbit(Rec().bStation ? A9Station::OrbitM : FSim::ParkingM); BuildRocket(); for (int32 i = 0; i < 2; ++i) { RocketParts[i]->SetVisibility(false); } RocketParts[5]->SetVisibility(false); }
		Sim.Throttle = 0.0;
		IgnitionIn = 1500.0;
		// Fırlatma penceresi: Ay, ateşleme anındaki anma yanması 110 km'den geçecek konumdadır (gerçekte kalkış saatiyle seçilir).
		FSim Copy = Sim;
		Copy.Advance(IgnitionIn);
		if (Copy.AimMoon(FSim::LunarOrbitM)) { Sim.MoonAngle0 = Copy.MoonAngle0; }
		else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] Sefer: Ay penceresi bulunamadı")); }
		AttError = Auto() ? FVector2D::ZeroVector : FVector2D(14.0, -9.0);
		if (Old == EA9ExPhase::Ascent) { Say(TEXT("EX_Orbit")); Say(TEXT("EX_OrbitCrew")); }
		// İstasyondan gelindiyse sahnedeki yığın aynıdır; yalnız ateşleme penceresi yeniden kurulur.
		Checkpoint(New);
		break;
	}
	case EA9ExPhase::Station:
		BeginStation(Old == EA9ExPhase::Complete);
		break;
	case EA9ExPhase::TransLunarBurn:
		Sim.bPitchFromVelocity = true;
		Sim.Pitch = FMath::DegreesToRadians(AttitudeError() * 0.15);   // yön hatasının bir bölümü rotaya geçer
		Sim.Throttle = 1.0;
		bBurning = true;
		Say(TEXT("EX_TliBurn"));
		AutoShot(9.f);
		break;
	case EA9ExPhase::Outbound:
		if (Sim.Stage < 3)
		{
			if (Old == EA9ExPhase::Complete)
			{
				// Kayıttan: anma yanması yeniden hesaplanır.
				Sim.ShipProp = Rec().ShipTank > 0.f ? Rec().ShipTank : FSim::CruisePropKg;
				Sim.PlaceInParkingOrbit(Rec().bStation ? A9Station::OrbitM : FSim::ParkingM);
				Sim.AimMoon(FSim::LunarOrbitM);
				Sim.bPitchFromVelocity = true; Sim.Pitch = 0.0; Sim.Throttle = 1.0;
				while (Sim.Throttle > 0.0 && Sim.EarthOrbit().bClosed && Sim.EarthOrbit().ApoapsisM < 5.6e8) { Sim.Advance(0.25); }
			}
			Sim.Throttle = 0.0;
			Sim.DropStage();
		}
		bBusFault = bBusDone = bCorrected = bCorrecting = bCommFault = bCommDone = false;
		Trip = A9Wear::Trip(static_cast<uint32>(FMath::RoundToInt(A9FlightLog::GetStat(TEXT("Launches")))));      // yeniden denenen uçuş aynı araçtır
		FanSign = FanWait = 0.f; bFanOff = false;
		if (Old != EA9ExPhase::Complete && RocketParts.Num() > 3) { DropPart(RocketParts[2], FVector(0, 0, -260.0), FRotator(2, 0, 1)); DropPart(RocketParts[3], FVector(0, 0, -180.0), FRotator(-3, 0, 4)); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kademe"), 0.8f); }
		else { BuildCruise(true); }
		SecoTime = Sim.Time;
		Checkpoint(New);
		break;
	case EA9ExPhase::OrbitInsertion:
		if (Sim.Stage < 3 || Sim.MoonAltitude() > 3.0e7)
		{
			// Kontrol noktasından: yakın geçişten önceki anma durumu.
			Sim.SetCruise(Rec().CruiseProp > 1000.f ? Rec().CruiseProp : FSim::CruisePropKg, true);
			Sim.PlaceInLunarOrbit(FSim::LunarOrbitM, 1.2);
			const FA9Vec2 U = (Sim.P - Sim.MoonPos(Sim.Time)).Unit();
			Sim.V = Sim.MoonVel(Sim.Time) - U.Perp() * 2560.0;
			FSim Back = Sim;   // geriye yürüt: hızı ters çevirip ilerlet, sonra yeniden ters çevir
			Back.V = Back.MoonVel(Back.Time) * 2.0 - Back.V;
			Back.Advance(Lead + 70.0);
			const FA9Vec2 RelP = Back.P - Back.MoonPos(Back.Time), RelV = Back.V - Back.MoonVel(Back.Time);
			Sim.P = Sim.MoonPos(Sim.Time) + RelP;
			Sim.V = Sim.MoonVel(Sim.Time) - RelV;
		}
		BuildCruise(true);
		AttError = Auto() ? FVector2D::ZeroVector : FVector2D(-16.0, 7.0);
		Say(TEXT("EX_LoiGo"));
		Checkpoint(New);
		break;
	case EA9ExPhase::LunarOrbit:
		if (Sim.Stage < 3 || !Sim.MoonOrbit().bClosed) { Sim.SetCruise(Rec().CruiseProp > 500.f ? Rec().CruiseProp : 6100.0, true); Sim.PlaceInLunarOrbit(FSim::LunarOrbitM, 0.4); }
		Sim.bMoonRetro = false; Sim.Throttle = 0.0;
		bSaidRange = false;
		StepTime = 0.f;
		if (bHorizon) { BeginHorizonOrbit(); }
		BuildCruise(!bGoingHome);
		Checkpoint(New);
		break;
	case EA9ExPhase::Surface:
	{
		Checkpoint(New);
		if (Pilot.IsValid()) { if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { Pilot->DisableInput(PC); } }
		Astronaut = GetWorld()->SpawnActorDeferred<AA9SurfaceAstronaut>(AA9SurfaceAstronaut::StaticClass(), FTransform::Identity, this, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
		if (Astronaut) { Astronaut->Setup(Craft.Get(), this); Astronaut->FinishSpawning(Astronaut->StartTransform()); Astronaut->Activate(); }
		if (bHorizon && TestPilot()) { Rec().FarSide.bRelay = true; }   // sınama yüzeyden başlayabilir
		if (!bHorizon) { UA9FilmSubsystem::PlayOnce(GetWorld(), 16); }   // "One Step"
		if (!bHorizon) { Say(TEXT("EX_Eva")); }                          // uzak yüzde ilk adımlar sessizdir
		Say(TEXT("EX_EvaCrew"));
		break;
	}
	case EA9ExPhase::LunarAscent:
		Lunar.Reset();
		ManualPitch = UE_HALF_PI;
		if (Craft.IsValid()) { if (ABaseCockpitSwitch* Sw = UA9MissionProgram::FindSwitch(Craft.Get(), TEXT("DescentEngineArm"))) { Sw->SetPosition(0, false, false); } }
		Say(TEXT("EX_AscentGo"));
		Checkpoint(New);
		break;
	case EA9ExPhase::Docking:
		Dock = FA9DockingSimulation();
		bAssist = false;
		ResetSteer();
		Dock.X = -230.0;
		Dock.VX = 1.2;
		SaidFastAt = -100.0; bSaidRange = false;
		BuildCruise(false);
		Checkpoint(New);
		break;
	case EA9ExPhase::HomeBurn:
	{
		Sim.SetCruise(Rec().CruiseProp > 5000.f ? Rec().CruiseProp : 5600.0, false);
		Sim.bMoonRetro = false;
		Sim.PlaceInLunarOrbit(FSim::LunarOrbitM, 0.0);
		double Wait = 0.0, Dv = 0.0;
		if (Sim.PlanReturn(-6.5, Wait, Dv)) { if (Wait > 1500.0) { Sim.Advance(Wait - 1500.0); Wait = 1500.0; } IgnitionIn = Wait; BurnTarget = Dv; }
		else { UE_LOG(LogA9Expedition, Error, TEXT("[A9] Sefer: dönüş penceresi bulunamadı")); IgnitionIn = 60.0; BurnTarget = 960.0; }
		BurnDv = 0.0;
		AttError = Auto() ? FVector2D::ZeroVector : FVector2D(11.0, 12.0);
		BuildCruise(false);
		Say(TEXT("EX_TeiGo"));
		Checkpoint(New);
		break;
	}
	case EA9ExPhase::Inbound:
		if (Old == EA9ExPhase::Complete)
		{
			Sim.SetCruise(5600.0, false);
			Sim.PlaceInLunarOrbit(FSim::LunarOrbitM, 0.0);
			double Wait = 0.0, Dv = 0.0;
			if (Sim.PlanReturn(-6.5, Wait, Dv))
			{
				Sim.Advance(Wait); Sim.bPitchFromVelocity = true; Sim.Pitch = 0.0; Sim.Throttle = 1.0;
				for (double Got = 0.0; Got < Dv && Sim.Throttle > 0.0;) { Got += Sim.Accel() * 0.1; Sim.Advance(0.1); }
				Sim.Throttle = 0.0;
			}
			BuildCruise(false);
		}
		SecoTime = Sim.Time;
		bVented = bCorrected = bCorrecting = false;
		Checkpoint(New);
		break;
	case EA9ExPhase::Failed:
		++Rec().Retries;
		Sim.Throttle = 0.0; Lunar.Throttle = 0.0;
		if (Pilot.IsValid()) { Pilot->PlayImpactShake(1.6f); }
		Say(TEXT("EX_Lost"), true);
		break;
	default: break;
	}
}

void AA9ExpeditionController::Fail(const TCHAR* Reason, const TCHAR* Advice)
{
	if (Phase == EA9ExPhase::Failed) { return; }
	FailedPhase = Phase;
	FailReason = Reason;
	FailAdvice = Advice;
	UE_LOG(LogA9Expedition, Warning, TEXT("[A9] Sefer BASARISIZ: %s | %s | aşama %s"), Reason, Advice, FA9ExpeditionRecord::PhaseTitle(Phase));
	UA9PadGuide::Trouble(TEXT("Flight"));
	SetPhase(EA9ExPhase::Failed);
}

void AA9ExpeditionController::HandOffToLanding()
{
	FA9ExpeditionRecord& R = Rec();
	R.OrbitErrorKm = static_cast<float>(FMath::Abs(Sim.MoonAltitude() - FSim::LunarOrbitM) / 1000.0);
	Checkpoint(EA9ExPhase::Landing);
	UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	TWeakObjectPtr<UWorld> W = GetWorld();
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Sefer: iniş aracı ayrıldı, 15 km yörüngeye geçiliyor"));
	Destroy();
	if (M) { M->StartSession(true); }
}

void AA9ExpeditionController::HandOffToEarthReturn()
{
	FA9ExpeditionRecord& R = Rec();
	R.EntryAngle = static_cast<float>(Predict.EntryAngleDeg);
	Checkpoint(EA9ExPhase::EarthReturn);
	UWorld* W = GetWorld();
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Sefer: Dünya'ya dönüşe geçiliyor, gerçek giriş açısı %.2f derece"), R.EntryAngle);
	Destroy();
	AA9EarthReturnController::Launch(W);
}

// ---------------------------------------------------------------------------
// Döngü
// ---------------------------------------------------------------------------

void AA9ExpeditionController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	TickCurtain(DeltaSeconds);
	if (const UA9FilmSubsystem* Films = GetWorld()->GetSubsystem<UA9FilmSubsystem>(); Films && Films->IsPlaying()) { return; }
	Clock += Dt;
	PhaseTime += Dt;
	TickTom(Dt);
	if ((VistaIn[0] >= 0 || VistaIn[1] >= 0) && Sim.EarthAltitude() > 8.0e6) { DropVista(); }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const bool bAway = AAstronautPawn::IsAway(GetWorld());      // başka sahnenin A tuşu seferi ilerletmesin
	if (bAway) { bProceed = false; }
	if (Phase != EA9ExPhase::Surface && PC && !bAway && (PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom))) { bProceed = true; }
	if (bShotAuto && Clock > ShotUntil) { bShotAuto = false; SetCinematicView(bChase && CanChase()); }
	if (PC && !IsMenuUp() && !bWalk && !bAway && Phase != EA9ExPhase::Surface && !(Meridian && Meridian->IsInside()) && (PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Up) || PC->WasInputKeyJustPressed(EKeys::V)))
	{
		bChase = !bCinematic;
		bShotAuto = false;
		Orbit = FVector2D::ZeroVector;
		SetCinematicView(bChase);
		if (Pilot.IsValid()) { Pilot->ResetHead(); }      // dışarıda sağ çubuk kamerayı çevirir; kabine dönünce baş önüne bakar
	}
	HoldCraft();

	FLines L;
	switch (Phase)
	{
	case EA9ExPhase::Preflight: TickPreflight(Dt, L); break;
	case EA9ExPhase::Countdown: TickCountdown(Dt, L); break;
	case EA9ExPhase::Ascent: TickAscent(Dt, L); break;
	case EA9ExPhase::EarthOrbit: TickEarthOrbit(Dt, L); break;
	case EA9ExPhase::TransLunarBurn: TickBurn(Dt, L); break;
	case EA9ExPhase::Outbound: case EA9ExPhase::Inbound: TickCoast(Dt, L); break;
	case EA9ExPhase::OrbitInsertion: TickInsertion(Dt, L); break;
	case EA9ExPhase::LunarOrbit: if (bHorizon) { TickHorizonOrbit(Dt, L); } else { TickLunarOrbit(Dt, L); } break;
	case EA9ExPhase::Surface: TickSurface(Dt, L); break;
	case EA9ExPhase::LunarAscent: TickLunarAscent(Dt, L); break;
	case EA9ExPhase::Docking: TickDocking(Dt, L); break;
	case EA9ExPhase::Station: TickStation(Dt, L); break;
	case EA9ExPhase::HomeBurn: TickHomeBurn(Dt, L); break;
	case EA9ExPhase::Failed: TickFailed(Dt, L); break;
	case EA9ExPhase::Complete: TickSegmentDone(L); break;
	default: break;
	}
	if (IsActorBeingDestroyed()) { return; }
	bProceed = false;
	if (UA9PadGuide::Wants(this)) { GuideTips(L.L3); }
	if (Phase != EA9ExPhase::Docking && Phase != EA9ExPhase::Station) { bHurryNow = Warp > 3000.0; }
	if (Phase < EA9ExPhase::Surface || Phase > EA9ExPhase::LunarAscent) { Rec().MissionTime = Sim.Time; }
	TickBody();
	if (const float Push = FMath::Max3(static_cast<float>(Sim.Throttle), static_cast<float>(Lunar.Throttle), ThrustShake > 0.2f ? ThrustShake : 0.f); Push > 0.05f && Phase != EA9ExPhase::Failed && !(Meridian && Meridian->IsInside())) { A9Gamepad::SetHum(this, Push); }
	if (Warp > 1.05 && Phase != EA9ExPhase::Failed) { L.L1 += FString::Printf(TEXT("   TIME X%.0f"), FMath::Max(Warp, 2.0)); }
	if (UA9LandingGuideSubsystem* G = GetWorld()->GetSubsystem<UA9LandingGuideSubsystem>()) 
	{
		// Dış kamerada aynı satırları uçuş göstergesi verir; alttaki yönlendirme ikinci kez yazmaz.
		const bool bOut = bCinematic && bChase && !bShotAuto && CanChase();
		HudTitle = L.L1; HudNote = L.L2; HudAsk = L.L3;
		if (bOut) { G->SetExternal(FString(), FString(), FString(), L.Color, FString()); } else { G->SetExternal(L.L1, L.L2, L.L3, L.Color, L.Arrow); }
	}
	TickScene(Dt);
	// Bu aktör PostUpdateWork'te çalışır: kamera görünümü bu kareden önce hesaplanmıştır. Araç hızlıyken bir kare geride kalan göz kabinin dışına düşer; yeniden hesapla.
	if (APlayerController* View = GetWorld()->GetFirstPlayerController()) { View->UpdateCameraManager(0.f); }
}

bool AA9ExpeditionController::ProceedPressed() { const bool b = bProceed; bProceed = false; return b || UA9CoachSubsystem::Use(this); }
void AA9ExpeditionController::Proceed() { bProceed = true; if (Astronaut) { Astronaut->PressUse(); } }

/** Uçuşta geçen gerçek süre bedene ve dozimetreye işlenir. Apollo gemisinde ağır egzersiz aleti yoktur. */
void AA9ExpeditionController::TickBody()
{
	const double Now = Rec().MissionTime, Passed = Now - BodyAt;
	const double High = Sim.EarthAltitude();
	if (BodyAt < 0.0 || Passed < 0.0 || Passed > 86400.0) { BodyAt = Now; BodyHigh = High; return; }
	if (Passed < 60.0) { return; }
	BodyAt = Now;
	FA9HealthRecord& H = A9LunarMemory::Get().Health;
	A9Health::Init(H);
	const bool bMoon = Phase >= EA9ExPhase::Surface && Phase < EA9ExPhase::LunarAscent;
	const EA9Place Where = bMoon ? EA9Place::MoonLander : (High < 2.0e6 ? EA9Place::LowOrbit : EA9Place::DeepSpace);
	A9Health::Live(H.Crew[0], Where, static_cast<float>(Passed / 3600.0), 0.25f, 7.f);
	constexpr double Belt = 2.0e7;
	if ((BodyHigh < Belt) != (High < Belt))
	{
		A9Health::Belts(H.Crew[0]);
		A9LunarMemory::Save();
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Radyasyon kuşağı geçildi: %.2f mGy, %.2f mSv, plazma -%.1f%%"), H.Crew[0].AbsorbedMGy, H.Crew[0].EquivalentMSv, H.Crew[0].Plasma);
	}
	BodyHigh = High;
}

void AA9ExpeditionController::InjectFault(const FString& Name)
{
	if (Name == TEXT("bus") && (Phase == EA9ExPhase::Outbound || Phase == EA9ExPhase::Inbound)) { bBusDone = false; bBusFault = false; FanSign = 1.f; FanWait = 0.5f; SecoTime = Sim.Time - 12.5 * 3600.0; }
	else if (Name == TEXT("fan") && Phase == EA9ExPhase::Outbound) { bBusDone = bBusFault = bFanOff = false; FanSign = FanWait = 0.f; SecoTime = Sim.Time - (Trip.FanHours - 0.9) * 3600.0; }
	else if (Name == TEXT("telsiz") && Phase == EA9ExPhase::Outbound) { bBusDone = true; bCommDone = false; SecoTime = Sim.Time - 18.5 * 3600.0; }
	else if (Name == TEXT("sapma")) { Sim.Impulse(Sim.V, 4.0); }
}

void AA9ExpeditionController::ConsumeResources(double S)
{
	FA9ExpeditionRecord& R = Rec();
	// Yakıt pili ve oksijen: 8 günlük görev payı. Bara B kapalıyken yük bataryaya biner (TickCoast).
	R.Battery = FMath::Max(0.f, R.Battery - static_cast<float>(S / (11.0 * 86400.0)));
	R.Oxygen = FMath::Max(0.f, R.Oxygen - static_cast<float>(S / (12.0 * 86400.0)));
}

void AA9ExpeditionController::Advance(double S)
{
	Sim.Advance(S);
	ConsumeResources(S);
	Rec().PeakG = FMath::Max(Rec().PeakG, static_cast<float>(Phase == EA9ExPhase::Ascent ? Sim.GLoad : 0.0));
}

void AA9ExpeditionController::TickAttitude(float Dt, bool bActive)
{
	if (!bActive) { return; }
	if (Auto()) { AttError = FMath::Vector2DInterpTo(AttError, FVector2D::ZeroVector, Dt, 0.8f); return; }
	const FVector2D In = Stick();
	AttError += FVector2D(In.X, In.Y) * 5.5 * Dt;
	// Motor çalışırken yavaş sürüklenme: pilot yönü tutmalı.
	if (bBurning) { AttError += FVector2D(FMath::PerlinNoise1D(Clock * 0.23f), FMath::PerlinNoise1D(Clock * 0.19f + 30.f)) * 1.5 * Dt; }
	AttError = AttError.GetClampedToMaxSize(40.0);
}

FString AA9ExpeditionController::AttitudeArrow() const
{
	if (AttitudeError() < 2.5) { return FString(); }
	if (FMath::Abs(AttError.X) >= FMath::Abs(AttError.Y)) { return AttError.X < 0.0 ? TEXT("> > >") : TEXT("< < <"); }
	return AttError.Y < 0.0 ? TEXT("^") : TEXT("v");
}

FString AA9ExpeditionController::PointAt(const ABaseCockpitSwitch* Sw) const
{
	FVector O, E;
	float Y = 0.f, P = 0.f;
	if (!Sw || !Pilot.IsValid()) { return FString(); }
	Sw->GetActorBounds(false, O, E);
	if (!Pilot->GetHeadAnglesTo(O, Y, P)) { return FString(); }
	const FVector2D H = Pilot->GetHeadAngles();
	const double DY = Y - H.X, DP = P - H.Y;
	if (FMath::Abs(DY) > 14.0) { return DY > 0.0 ? TEXT("> > >") : TEXT("< < <"); }
	return FMath::Abs(DP) > 12.0 ? (DP > 0.0 ? TEXT("^") : TEXT("v")) : TEXT("");
}

bool AA9ExpeditionController::NeedSwitch(const TCHAR* Id, const TCHAR* Title, FLines& Out, float& Timer, int32 OnPosition)
{
	ABaseCockpitSwitch* Sw = UA9MissionProgram::FindSwitch(Craft.Get(), Id);
	if (!Sw || Sw->GetPosition() >= OnPosition) { return true; }
	Timer += FMath::Min(GetWorld()->GetDeltaSeconds(), 0.1f);
	const bool bPanel = Pilot.IsValid() && Pilot->GetControlMode() == EAstronautControlMode::Panel;
	Out.L2 = Title;
	Out.L3 = bPanel ? TEXT("LOOK AT IT AND CLICK") : TEXT("PRESS TAB FOR PANEL MODE");
	Out.Arrow = PointAt(Sw);
	Out.Color = ExAmber;
	if (Aether9CVars::IsSimpleMode()) { Out.L3 = TEXT("E: SWITCH IT ON"); }
	if ((TestPilot() && Timer > 1.6f) || UA9CoachSubsystem::Use(this)) { Timer = 0.f; Sw->SetPosition(OnPosition); }   // oyuncunun yaptığı gibi basar
	return false;
}

// ---------------------------------------------------------------------------
// 1. Dünya'dan ayrılış
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickPreflight(float Dt, FLines& Out)
{
	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	Sim.Advance(Dt);
	if (bWalk)
	{
		TickWalk(Dt);
		TickRoute(Dt);
		// Serbest dolaşmada oyuncuya emir verilmez: "minibüse bin", "rampaya yürü" yalnız görevi kendi seçince (sahibin isteği, 27 Aralık 02:02).
		const bool bDuty = bOnDuty || LiftSide >= -1;
		Out.L1 = bDuty ? TEXT("LAUNCH PAD") : TEXT("");
		Out.L2 = LiftSide < -1 ? (InTunnel() > 0.02f && !bBike && !Silo.Num() ? (bDuty ? TEXT("WALK OUT TO THE PAD") : TEXT("")) : bDriving ? (RideNow != 1 ? (bDuty ? TEXT("DRIVE TO THE PAD") : TEXT("")) : TEXT("FUEL TRUCK: STAY ON THE BASE")) : bBike ? TEXT("SHIFT: PEDAL HARD     H: BELL     E: GET OFF") : bSeated ? (IsLakeReading() ? TEXT("UP / DOWN: OTHER BOOK") : TEXT("R: RADIO     LEFT / RIGHT: STATION     B: READ     E: STAND UP")) : NearBike() ? TEXT("E: RIDE THE BICYCLE") : NearSiloSwitch() ? TEXT("E: MAIN LIGHTS") : NearPoll() ? TEXT("E: CALL THE POLL") : NearFood() ? TEXT("E: ASK FOR BREAKFAST") : HoistHint() ? HoistHint() : !SiloToolsHint().IsEmpty() ? *SiloToolsHint() : NearSeat() ? TEXT("E: SIT DOWN") : AtVan() ? TEXT("E: DRIVE THE VAN") : AtTruck() ? TEXT("E: DRIVE THE FUEL TRUCK") : AtBus() ? TEXT("E: DRIVE THE BUS") : AtPickup() ? TEXT("E: DRIVE THE PICKUP") : bCrane ? (CraneHeld >= 0 ? TEXT("E: UNHOOK ON THE GROUND     F: CLIMB DOWN") : TEXT("E: HOOK ON     F: CLIMB DOWN")) : NearCrane() ? TEXT("E: CLIMB INTO THE CRANE") : (bDuty ? TEXT("GET INTO THE VAN") : TEXT(""))) : LiftSide < 0 ? TEXT("WALK TO THE LIFT") : (LiftSide == 0 ? TEXT("GOING UP") : TEXT("WALK TO THE HATCH"));
		Out.L3 = TEXT("");
		return;
	}
	const TArray<UA9MissionProgram::FPowerStep>& Steps = UA9MissionProgram::PowerSteps();
	const int32 I = Program ? Program->GetPowerStep() : -1;
	if (I < 0) { SetPhase(EA9ExPhase::Countdown); return; }
	Out.L1 = FString::Printf(TEXT("LAUNCH CHECKLIST   %d / %d   %s"), I + 1, Steps.Num(), Steps[I].Where);
	const bool bLast = I == Steps.Num() - 1;
	StepTime = I == Step ? StepTime + Dt : 0.f;
	Step = I;
	if (bLast)
	{
		Out.L2 = TEXT("ALL SYSTEMS READY");
		Out.L3 = TEXT("ENTER: GO FOR LAUNCH");
		if ((ProceedPressed() || (TestPilot() && StepTime > 1.5f)) && Program->ConfirmPowerUp()) { SetPhase(EA9ExPhase::Countdown); }
		return;
	}
	const ABaseCockpitSwitch* Sw = UA9MissionProgram::FindSwitch(Craft.Get(), Steps[I].SwitchId);
	NeedSwitch(Steps[I].SwitchId, Steps[I].Title, Out, SwitchTimer, I == 2 ? 6 : 1);
	Out.L2 = Steps[I].Title;
	(void)Sw;
}

void AA9ExpeditionController::TickCountdown(float Dt, FLines& Out)
{
	constexpr float Length = 20.f;
	const float T = PhaseTime - Length;
	Sim.Advance(Dt);
	auto At = [&](float When) { return T >= When && T - Dt < When; };
	if (At(-15.f)) { AutoShot(26.f); }
	ArmAngle = FMath::SmoothStep(0.f, 1.f, FMath::Clamp((T + 13.f) / 6.f, 0.f, 1.f)) * 105.f;
	UmbilicalAngle = FMath::SmoothStep(0.f, 1.f, FMath::Clamp((T + 1.9f) / 1.8f, 0.f, 1.f)) * 78.f;   // yakıt ve elektrik kolları tutucular bırakmadan çekilir
	if (At(-4.6f)) { Say(TEXT("EX_Count"), true); }
	// Dışarıdan ışık önce, ses sonra gelir (343 m/s); kabine gövdeden iletilir.
	if (At(-3.0f)) { BoomWait = bCinematic ? static_cast<float>(FVector::Dist(Camera->GetComponentLocation(), Stack->GetComponentLocation()) / 34300.0) : 0.05f; }
	if (BoomWait >= 0.f && (BoomWait -= Dt) < 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Atesleme"), bCinematic ? 1.f : 0.7f); }
	if (T > -3.0f) { Sim.Throttle = FMath::Clamp((T + 3.0) / 2.6, 0.0, 0.80); }   // tutucular bırakana kadar ağırlığın altında
	Out.L1 = TEXT("COUNTDOWN");
	Out.L2 = FString::Printf(TEXT("T MINUS %d"), FMath::Max(0, FMath::CeilToInt(-T)));
	Out.L3 = T < -7.f ? TEXT("ACCESS ARM CLEAR") : (T < -3.f ? TEXT("WATER IS ON") : TEXT("IGNITION"));
	if (T >= 0.f) { Sim.Time = 0.0; bOnPad = false; SetPhase(EA9ExPhase::Ascent); }
}

namespace { TAutoConsoleVariable<int32> CVarBolt(TEXT("a9.Yildirim"), 1, TEXT("Yağmurlu kalkışta yıldırım: 0 kapalı, 1 yüklü bulutta, 2 her zaman.")); }

/** Sebep: yağmur bulutu ve kilometrelerce uzayan iyonlaşmış egzoz. Belirti: çakma, MASTER ALARM, B barası düşer. Çözüm: barayı yeniden aç. Roketi kendi bilgisayarı uçurur, uçuş sürer. */
bool AA9ExpeditionController::TickLightning(float Dt, FLines& Out)
{
	const int32 Mode = CVarBolt.GetValueOnGameThread();
	if (!bStruck)
	{
		if (Mode == 0 || (Mode == 1 && !bCharged) || Sim.EarthAltitude() < 1850.0 || Sim.EarthAltitude() > 2600.0) { return false; }
		bStruck = true;
		StruckTime = 0.f;
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.72f, 0.f, 0.34f, FLinearColor(0.86f, 0.92f, 1.f)); }
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Yildirim"), 1.f);
		if (UA9RideShake* Ride = UA9RideShake::Get(GetWorld()->GetFirstPlayerController()); Ride && !bCinematic) { Ride->Kick(0.6f); }
		if (bShotAuto) { bShotAuto = false; SetCinematicView(false); }
		if (ABaseCockpitSwitch* B = UA9MissionProgram::FindSwitch(Craft.Get(), TEXT("MainBusB"))) { B->SetPosition(0); }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] YILDIRIM: %.0f m, B barası düştü"), Sim.EarthAltitude());
		return false;
	}
	if (bStruckOk) { return false; }
	const float Was = StruckTime;
	StruckTime += Dt;
	if (Was < 2.2f && StruckTime >= 2.2f) { Say(TEXT("EX_BusTrip"), true); }
	Out.L1 = TEXT("LIGHTNING   MAIN BUS B OFF");
	Out.L2 = TEXT("THE ROCKET FLIES ITSELF");
	bool bBack = StruckTime > 1.5f && NeedSwitch(TEXT("MainBusB"), TEXT("MAIN BUS B - RESET ON"), Out, SwitchTimer);
	if (!bBack && (Aether9CVars::IsEasyMode() ? StruckTime > 25.f : StruckTime > 60.f))
	{
		if (ABaseCockpitSwitch* B = UA9MissionProgram::FindSwitch(Craft.Get(), TEXT("MainBusB"))) { B->SetPosition(1); }   // yardımcı pilot açar; bu arada pil harcanmıştır
		bBack = true;
	}
	Rec().Battery = FMath::Max(0.f, Rec().Battery - Dt * 0.0002f);
	if (bBack) { bStruckOk = true; ++Rec().FaultsHandled; Say(TEXT("EX_BusOk")); UE_LOG(LogA9Expedition, Display, TEXT("[A9] YILDIRIM: bara %.1f s sonra geri geldi"), StruckTime); }
	return true;
}

void AA9ExpeditionController::TickAscent(float Dt, FLines& Out)
{
	const double Alt = Sim.EarthAltitude();
	const FA9Orbit O = Sim.EarthOrbit();
	const double Guide = Sim.LaunchGuidance();
	const bool bManual = !Auto() && Alt > 250.0;
	if (Stick().SizeSquared() > 0.01 && bManual) { ManualPitch = FMath::Clamp(ManualPitch + Stick().Y * FMath::DegreesToRadians(6.0) * Dt * FMath::Max(1.0, Warp * 0.6), -0.4, UE_HALF_PI); }
	else if (!bManual) { ManualPitch = Guide; }
	const double Off = FMath::RadiansToDegrees(Guide - ManualPitch);
	Sim.Pitch = bManual ? ManualPitch : Guide;

	if (StageCoast >= 0.f)
	{
		StageCoast += Dt;
		if (StageCoast > 1.6f && Sim.Throttle <= 0.0) { Sim.Throttle = 1.0; if (Sim.Stage == 1) { Say(TEXT("EX_StageCrew")); } }
		if (StageCoast > 6.f) { StageCoast = -1.f; }
	}
	const double T = Sim.Time;
	Warp = StageCoast >= 0.f || T < 22.0 ? 1.0 : (bManual ? 3.0 : 5.0);
	if (Sim.Stage == 0 && Sim.DynamicQ > 21000.0) { Warp = FMath::Min(Warp, 1.6); }   // en sert bölüm hızlı geçilmez
	if (bStruck && !bStruckOk) { Warp = 1.0; }
	if (bHurry) { Warp *= 4.0; }
	const double Left = Sim.Stage == 0 ? Sim.Prop / (Sim.ThrustNow() / (283.0 * FSim::G0)) : 1000.0;
	if (Left < 8.0) { Warp = 1.0; }
	Advance(Dt * Warp);

	// Kayan yıldız: bulutların üstünde, şafağın karanlık göğünde tek bir iz. İlk kalkışta kesin, sonrakilerin üçte birinde.
	if (MeteorAt == 0.0)
	{
		static int32 Flown = 0;
		MeteorAt = Morning != 1 && (Flown++ == 0 || FMath::FRand() < 0.34f) ? FMath::FRandRange(5000.0, 13000.0) : -1.0;
	}
	if (MeteorAt > 0.0 && Alt > MeteorAt)
	{
		UA9MeteorSubsystem* Sky = GetWorld()->GetSubsystem<UA9MeteorSubsystem>();
		if (Alt > 45000.0) { MeteorAt = -1.0; }
		else if (Sky && Sky->StreakAbove()) { MeteorAt = -1.0; A9LunarMemory::Get().bLaunchStar = true; A9LunarMemory::Save(); }
	}

	if (PhaseTime > 9.f && !bIgnitionSaid) { bIgnitionSaid = true; Say(TEXT("EX_Tower")); }
	if (Step == 0 && Alt > 6500.0) { Step = 1; Say(TEXT("EX_MaxQ")); }
	if (Step == 1 && Sim.Stage == 0 && Left < 9.0) { Step = 2; Say(TEXT("EX_Stage1")); AutoShot(11.f); }
	if (Step == 3 && Alt > 92000.0) { Step = 4; if (RocketParts.IsValidIndex(5)) { DropPart(RocketParts[5], FVector(900.0, 500.0, 5200.0), FRotator(18, 0, 7)); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kademe"), 0.4f, 1.3f); } }
	if (Sim.Prop <= 0.0 && Sim.Stage < 2 && StageCoast < 0.f)
	{
		const int32 Old = Sim.Stage;
		Sim.DropStage();
		StageCoast = 0.f;
		if (Step < 3) { Step = 3; }
		if (RocketParts.IsValidIndex(Old)) { DropPart(RocketParts[Old], FVector(0, 0, -650.0), FRotator(1.6f, 0.f, 0.7f)); }
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kademe"), 1.f);
		if (Pilot.IsValid()) { Pilot->PlayImpactShake(1.2f); }
		if (UA9RideShake* Ride = UA9RideShake::Get(GetWorld()->GetFirstPlayerController()); Ride && !bCinematic) { Ride->Kick(1.f); }
		if (Old == 1) { Say(TEXT("EX_Stage2")); AutoShot(7.f); }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Kademe %d ayrıldı: t %.0f s, %.0f km, %.0f m/s"), Old + 1, T, Alt / 1000.0, Sim.V.Len());
	}

	if (TickLightning(Dt, Out)) { return; }
	static const TCHAR* Names[] = { TEXT("FIRST STAGE"), TEXT("SECOND STAGE"), TEXT("THIRD STAGE") };
	Out.L1 = FString::Printf(TEXT("LAUNCH   %s"), Names[FMath::Min(Sim.Stage, 2)]);
	Out.L2 = Km(Alt) + TEXT("   ") + Kms(O.HorizontalSpeed);
	Out.L3 = bManual ? FString(FMath::Abs(Off) > 2.5 ? TEXT("W / S: FOLLOW THE ARROW") : TEXT("ON THE LINE")) : FString::Printf(TEXT("%.1f G   GUIDANCE FLYING"), Sim.GLoad);
	if (bManual && FMath::Abs(Off) > 2.5) { Out.Arrow = Off > 0.0 ? TEXT("^") : TEXT("v"); }
	if (bManual && FMath::Abs(Off) > 7.0) { Out.Color = ExAmber; Say(TEXT("EX_Pitch")); }

	// Adil başarısızlıklar: uyarı (sarı, telsiz) her zaman önce gelir.
	if (Sim.DynamicQ > 15000.0 && FMath::Abs(Off) > 13.0) { if (UA9RideShake* Ride = UA9RideShake::Get(GetWorld()->GetFirstPlayerController())) { Ride->Tumble(); } Fail(TEXT("BROKE UP IN THICK AIR"), TEXT("KEEP THE ARROW SMALL BELOW 30 KM")); return; }
	if (Sim.bImpact || (T > 190.0 && Alt < 70000.0 && O.VerticalSpeed < -60.0)) { Fail(TEXT("FELL BACK TO EARTH"), TEXT("RAISE THE NOSE WHEN THE ARROW POINTS UP")); return; }
	if (Sim.Stage == 2 && Sim.Prop <= 0.0) { Fail(TEXT("FUEL GONE BEFORE ORBIT"), TEXT("STAY CLOSER TO THE LINE")); return; }
	if (Sim.Stage == 2 && O.HorizontalSpeed >= FMath::Sqrt(FSim::EarthMu / Sim.P.Len()))
	{
		Sim.Throttle = 0.0;
		if (O.PeriapsisM < 120000.0) { Fail(TEXT("ORBIT TOO LOW"), TEXT("CLIMB HIGHER BEFORE SHUTDOWN")); return; }
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Yörünge: %.0f x %.0f km, t %.0f s, kalan %.0f kg, tepe %.1f g, en yüksek q %.0f Pa"), O.PeriapsisM / 1000.0, O.ApoapsisM / 1000.0, T, Sim.Prop, Rec().PeakG, Sim.MaxQ);
		SetPhase(EA9ExPhase::EarthOrbit);
	}
}

// ---------------------------------------------------------------------------
// 2-3. Dünya yörüngesi, ayrılış yanması, yolculuk
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickEarthOrbit(float Dt, FLines& Out)
{
	const FA9Orbit O = Sim.EarthOrbit();
	TickAttitude(Dt, IgnitionIn < 500.0);
	Warp = IgnitionIn > 60.0 ? FMath::Clamp(IgnitionIn / 14.0, 6.0, bHurry ? 200.0 : 45.0) : (IgnitionIn > 12.0 ? 5.0 : 1.0);
	const double S = Dt * Warp;
	Advance(S);
	IgnitionIn -= S;
	if (Step == 0 && IgnitionIn < 420.0) { Step = 1; Say(TEXT("EX_TliGo")); }
	Out.L1 = FString::Printf(TEXT("EARTH ORBIT   %.0f X %.0f KM"), O.PeriapsisM / 1000.0, O.ApoapsisM / 1000.0);
	Out.L2 = FString::Printf(TEXT("%s   FUEL %.0f%%   BATT %.0f%%"), *Kms(O.Speed), Sim.Prop / FSim::Launch[2].PropKg * 100.0, Rec().Battery * 100.f);
	const bool bAligned = AttitudeError() < 3.0;
	if (IgnitionIn > 500.0)
	{
		const APlayerController* PC = GetWorld()->GetFirstPlayerController();
		Out.L3 = Rec().bStation || TestPilot() ? TEXT("DEPARTURE BURN IN ") + Clocked(IgnitionIn) : FString(TEXT("M: VISIT THE STATION FIRST"));
		if (!Rec().bStation && PC && !AAstronautPawn::IsAway(GetWorld()) && (PC->WasInputKeyJustPressed(EKeys::M) || PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Down))) { SetPhase(EA9ExPhase::Station); }
		return;
	}
	if (!bAligned) { Out.L3 = TEXT("TURN TO THE BURN ATTITUDE"); Out.Arrow = AttitudeArrow(); Out.Color = ExAmber; }
	else { Out.L3 = IgnitionIn > 12.0 ? TEXT("ALIGNED   BURN IN ") + Clocked(IgnitionIn) : (IgnitionIn > 0.0 ? FString::Printf(TEXT("ENTER AT ZERO   %.0f"), FMath::CeilToDouble(IgnitionIn)) : FString(TEXT("ENTER: IGNITE NOW"))); }
	if (IgnitionIn <= 0.0 && (Auto() || ProceedPressed())) { SetPhase(EA9ExPhase::TransLunarBurn); return; }
	if (IgnitionIn > 0.0 && IgnitionIn < 4.0 && ProceedPressed()) { SetPhase(EA9ExPhase::TransLunarBurn); return; }
	if (IgnitionIn < -45.0) { Fail(TEXT("MISSED THE DEPARTURE WINDOW"), TEXT("PRESS ENTER WHEN THE COUNT REACHES ZERO")); }
}

void AA9ExpeditionController::TickBurn(float Dt, FLines& Out)
{
	TickAttitude(Dt, true);
	Sim.Pitch = FMath::DegreesToRadians(AttError.Y * 0.15);
	Warp = PhaseTime < 9.f ? 1.0 : (bHurry ? 24.0 : 7.0);
	const FA9Orbit Before = Sim.EarthOrbit();
	// Kesim hassas olsun: hedefe yaklaşınca zaman gerçek akar.
	if (Before.bClosed && Before.ApoapsisM > 1.6e8) { Warp = FMath::Min(Warp, 2.0); }
	// Son saniyelerde 0.05 s: 0.25 s'lik adım kesimi birkaç m/s kaydırıyordu.
	const double Slice = Before.bClosed && Before.ApoapsisM < 3.6e8 ? 0.25 : 0.05;
	for (double Left = Dt * Warp; Left > 0.0 && Sim.Throttle > 0.0; Left -= Slice)
	{
		Advance(FMath::Min(Left, Slice));
		const FA9Orbit O = Sim.EarthOrbit();
		if (!O.bClosed || O.ApoapsisM >= 5.6e8) { Sim.Throttle = 0.0; }
	}
	const FA9Orbit O = Sim.EarthOrbit();
	Out.L1 = TEXT("DEPARTURE BURN");
	Out.L2 = FString::Printf(TEXT("%s   HIGH POINT %s"), *Kms(O.Speed), O.bClosed ? *Km(O.ApoapsisM) : TEXT("ESCAPE"));
	Out.L3 = AttitudeError() > 2.5 ? FString(TEXT("HOLD THE ATTITUDE")) : FString::Printf(TEXT("THRUST GOOD   FUEL %.0f%%"), Sim.Prop / FSim::Launch[2].PropKg * 100.0);
	Out.Arrow = AttitudeArrow();
	if (Sim.Prop <= 0.0 && O.bClosed && O.ApoapsisM < 3.0e8) { Fail(TEXT("NOT ENOUGH SPEED FOR THE MOON"), TEXT("HOLD THE BURN ATTITUDE")); return; }
	if (Sim.Throttle <= 0.0)
	{
		Predict = Sim.PredictMoon();
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Ayrılış yanması bitti: %.0f m/s, tahmini Ay geçişi %.0f km, %.1f saat"), O.Speed, Predict.PeriluneM / 1000.0, Predict.PeriluneTime / 3600.0);
		Say(TEXT("EX_TliCut"));
		SetPhase(EA9ExPhase::Outbound);
	}
}

void AA9ExpeditionController::TickCoast(float Dt, FLines& Out)
{
	const bool bOut = Phase == EA9ExPhase::Outbound;
	const double Since = Sim.Time - SecoTime;
	FA9ExpeditionRecord& R = Rec();
	if (bOut && PhaseTime > 5.f && RocketParts.Num() > 0 && CruiseParts.Num() == 0) { BuildCruise(true); }
	PredictTime -= Dt;
	if (PredictTime <= 0.f) { PredictTime = bCorrecting ? 0.08f : 0.5f; Predict = bOut ? Sim.PredictMoon() : Sim.PredictEarth(); }
	Out.L1 = bOut ? TEXT("OUTBOUND TO THE MOON") : TEXT("HOMEWARD BOUND");
	Out.L2 = FString::Printf(TEXT("EARTH %s   MOON %s"), *Km(Sim.EarthAltitude()), *Km(Sim.MoonAltitude()));
	Out.L3 = FString::Printf(TEXT("%s   BATT %.0f%%   O2 %.0f%%"), *Kms(Sim.V.Len()), R.Battery * 100.f, R.Oxygen * 100.f);

	// ---- Fanın yatağı aşınır: önce akım artar. Yedek fana geçen oyuncu sigortayı hiç attırmaz.
	const double FanAt = Trip.FanHours * 3600.0;
	if (bOut && !bBusDone && !bBusFault && Since > FanAt - 1.0 * 3600.0 && FanSign < FanWait + 0.01f)
	{
		ABaseCockpitSwitch* Air = UA9MissionProgram::FindSwitch(Craft.Get(), TEXT("CabinO2Recirc"));
		if (FanWait <= 0.f)
		{
			FanWait = A9Crew::NoticeSeconds();
			FanName = A9Crew::OnDuty(EA9CrewPost::Engineer);
			SetCinematicView(false);
			PlayOne(TEXT("/Game/_Project/Audio/A9/SW_A9_UyariTonu"), 0.4f, 0.7f);
			UE_LOG(LogA9Expedition, Display, TEXT("[A9] Belirti: fan 1'in akımı artıyor (%.1f saat), bildiren %s, süre %.0f s"), Since / 3600.0, FanName.IsEmpty() ? TEXT("gösterge") : *FanName, FanWait);
		}
		FanSign += Dt;
		Warp = 1.0;
		Advance(Dt);
		if (Air && !Air->GetPosition()) { bFanOff = true; }
		if (Air && FanSign > 0.5f && UA9CoachSubsystem::Use(this)) { bFanOff = true; Air->SetPosition(1); }      // Easy Drive: tek düğme kapatıp açar
		if (Air && bFanOff && Air->GetPosition())
		{
			bBusDone = true; ++R.FaultsHandled;
			Say(TEXT("EX_BusOk"));
			UE_LOG(LogA9Expedition, Display, TEXT("[A9] Yedek fana geçildi, sigorta atmadı (%.0f s)"), FanSign);
			return;
		}
		if (FanSign >= FanWait && bFanOff) { FanWait += Dt; }      // şalter kapalıyken fan durur: süre işlemez
		Out.L1 = FanName.IsEmpty() ? FString(TEXT("FAN 1 DRAWS TOO MUCH CURRENT")) : FanName.ToUpper() + TEXT(": FAN 1 DRAWS TOO MUCH CURRENT");
		Out.L2 = Aether9CVars::GetRealism() >= 2 ? FString() : FString(Aether9CVars::IsSimpleMode() ? TEXT("E: CHANGE TO FAN 2") : bFanOff ? TEXT("CABIN O2 RECIRC ON: FAN 2") : TEXT("CABIN O2 RECIRC OFF, THEN ON: FAN 2"));
		Out.L3 = TEXT("OR WAIT: THE BREAKER WILL OPEN");
		if (Air && Aether9CVars::GetRealism() < 2) { Out.Arrow = PointAt(Air); }
		Out.Color = ExAmber;
		return;
	}

	// ---- Arıza: bara B aşırı akımdan düşer. Gerçek şalter kapanır; oyuncu yeniden açar.
	ABaseCockpitSwitch* BusB = UA9MissionProgram::FindSwitch(Craft.Get(), TEXT("MainBusB"));
	if (bOut && !bBusDone && !bBusFault && Since > FanAt && BusB)
	{
		bBusFault = true;
		BusTime = 0.f;
		BusB->SetPosition(0);
		PlayOne(TEXT("/Game/_Project/Audio/A9/SW_A9_UyariTonu"), 0.9f);
		SetCinematicView(false);
		Say(TEXT("EX_BusTrip"), true);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Arıza: ana bara B düştü (%.1f saat)"), Since / 3600.0);
	}
	if (bBusFault)
	{
		Warp = 1.0;
		BusTime += Dt;
		Advance(Dt);
		// Kabin fanı bara B'dedir: 6,2 m3 kabinde üç kişiyle karbondioksit saatte yaklaşık 8 mmHg artar.
		const float Co2 = 2.f + 8.4f * BusTime / 3600.f;
		Out.L1 = FString::Printf(TEXT("MAIN BUS B OFF   CABIN FAN STOPPED   CO2 %.1f MMHG"), Co2);
		if (NeedSwitch(TEXT("MainBusB"), TEXT("MAIN BUS B - RESET ON"), Out, SwitchTimer))
		{
			bBusFault = false; bBusDone = true; ++R.FaultsHandled;
			Say(TEXT("EX_BusOk"));
			UE_LOG(LogA9Expedition, Display, TEXT("[A9] Bara B geri geldi, %.0f s"), BusTime);
		}
		else if (Aether9CVars::IsEasyMode() && BusTime > A9Crew::BreakerSeconds()) { BusB->SetPosition(1); bBusFault = false; bBusDone = true; Say(TEXT("EX_BusOk")); }   // kolayda yardımcı pilot kapatır; sigorta Dünya'dan kapatılamaz
		else if (Co2 > 15.f) { Fail(TEXT("CARBON DIOXIDE IN THE CABIN"), TEXT("SWITCH MAIN BUS B BACK ON")); }
		return;
	}

	if (bOut && TickAntenna(Dt, Out)) { return; }

	// ---- Rota düzeltmesi
	const double FixAt = (bOut ? 20.0 : 24.0) * 3600.0;
	if (!bOut && !bVented)
	{
		// Dönüş yanması tam istenen hızda kesilmez. Küçük artık hata yol boyunca büyür; giriş açısı bu yüzden düzeltilir.
		bVented = true;
		Sim.Impulse(Sim.V, -BurnResidual);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Dönüş yanmasının artık hatası %.2f m/s: giriş açısı %.2f"), BurnResidual, Sim.PredictEarth().EntryAngleDeg);
	}
	if (!bCorrected && Since >= FixAt)
	{
		if (!bCorrecting) { bCorrecting = true; StepTime = 0.f; Predict = bOut ? Sim.PredictMoon() : Sim.PredictEarth(); Say(TEXT("EX_Mcc")); }
		Warp = 1.0;
		StepTime += Dt;
		const double Miss = bOut ? (Predict.PeriluneM < 0.0 && Predict.PeriluneTime <= 0.0 ? 9.9e6 : Predict.PeriluneM - FSim::LunarOrbitM) / 1000.0 : Predict.EntryAngleDeg + 6.5;
		const double Tol = bOut ? 12.0 : 0.12;
		double In = Stick().Y;
		// Ay'a gidişte hız azalınca geçiş alçalır; dönüşte hız artınca açı sığlaşır.
		const double Need = bOut ? -Miss : (Predict.EntryAngleDeg == 0.0 ? -1.0 : -Miss);
		if (Auto() && StepTime > 3.5f) { In = FMath::Abs(Miss) < Tol * 0.4 ? 0.0 : FMath::Clamp(Need / (bOut ? 60.0 : 0.35), -1.0, 1.0); }
		if (FMath::Abs(In) > 0.08)
		{
			const double Dv = In * 0.75 * Dt;
			Sim.Impulse(Sim.V, Dv);
			R.CorrectionDv += static_cast<float>(FMath::Abs(Dv));
			ThrustShake = 0.35f;
			PredictTime = 0.f;
		}
		Advance(Dt);
		const bool bGood = FMath::Abs(Miss) < Tol;
		Out.L1 = bOut ? TEXT("COURSE CORRECTION") : TEXT("ENTRY ANGLE TRIM");
		Out.L2 = bOut ? (Predict.PeriluneM > -1.0e6 ? FString::Printf(TEXT("MOON PASS %.0f KM   WANT 110"), Predict.PeriluneM / 1000.0) : FString(TEXT("NO MOON PASS   WANT 110 KM")))
			: FString::Printf(TEXT("ENTRY %.2f DEG   WANT -6.50"), Predict.EntryAngleDeg);
		Out.L3 = bGood ? TEXT("GOOD   ENTER: CONTINUE") : (Need > 0.0 ? TEXT("HOLD W: SPEED UP") : TEXT("HOLD S: SLOW DOWN"));
		Out.Arrow = bGood ? TEXT("") : (Need > 0.0 ? TEXT("^") : TEXT("v"));
		Out.Color = bGood ? ExGreen : ExAmber;
		if ((bGood && (Auto() && StepTime > 5.f)) || (!Auto() && ProceedPressed()))
		{
			bCorrected = true; bCorrecting = false;
			if (bOut) { R.PeriluneError = static_cast<float>(Miss); }
			Say(bGood ? (bOut ? TEXT("EX_MccOk") : TEXT("EX_VentOk")) : TEXT("EX_Mcc"));
			UE_LOG(LogA9Expedition, Display, TEXT("[A9] Düzeltme bitti: %s %.2f, toplam %.1f m/s"), bOut ? TEXT("Ay geçişi hatası km") : TEXT("giriş açısı hatası"), Miss, R.CorrectionDv);
			Checkpoint(Phase);
		}
		return;
	}

	// ---- Seyir
	const double Fast = bHurry ? 14000.0 : 3600.0;
	double Next = 1.0e9;
	if (bOut && !bBusDone && BusB) { Next = (FanWait > 0.f ? FanAt : FanAt - 1.0 * 3600.0) - Since; }
	else if (bOut && !bCommDone) { Next = Trip.DriftHours * 3600.0 - Since; }
	else if (!bCorrected) { Next = FixAt - Since; }
	else if (bOut) { Next = Predict.PeriluneTime - Lead - 95.0; }
	Warp = PhaseTime < 9.f && !bCorrected ? 20.0 : FMath::Clamp(FMath::Max(Next, 0.0) / 1.1, 15.0, Fast);
	if (!bOut && bCorrected) { Warp = FMath::Clamp((Sim.EarthAltitude() - 2.0e7) / 6000.0, 60.0, Fast); }
	if (Aether9CVars::IsSimpleMode() && !TestPilot())
	{
		// Dört yolculuk hızı; olay yaklaşınca saat kendiliğinden yavaşlar.
		static const double Speeds[4] = { 0.12, 0.4, 1.0, 2.5 };
		if (const APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && !AAstronautPawn::IsAway(GetWorld()))
		{
			if (PC->WasInputKeyJustPressed(EKeys::Gamepad_RightTrigger) || PC->WasInputKeyJustPressed(EKeys::Up)) { Cruise = FMath::Min(Cruise + 1, 3); }
			if (PC->WasInputKeyJustPressed(EKeys::Gamepad_LeftTrigger) || PC->WasInputKeyJustPressed(EKeys::Down)) { Cruise = FMath::Max(Cruise - 1, 0); }
		}
		Warp = FMath::Clamp(FMath::Max(Next, 0.0) / 1.1, 15.0, 3600.0 * Speeds[Cruise] * 2.0);
		if (!bOut && bCorrected) { Warp = FMath::Min(Warp, FMath::Clamp((Sim.EarthAltitude() - 2.0e7) / 6000.0, 60.0, 14000.0)); }
		if (Out.L3.IsEmpty() || Out.L3.Contains(TEXT("BATT"))) { Out.L3 = FString::Printf(TEXT("TRAVEL SPEED %d OF 4   RT / LT"), Cruise + 1); }
	}
	Advance(Dt * Warp);
	if (Sim.bImpact) { Fail(Sim.ImpactBody == 2 ? TEXT("HIT THE MOON") : TEXT("HIT THE ATMOSPHERE"), TEXT("CORRECT THE COURSE WITH W AND S")); return; }
	if (bOut)
	{
		if (Since > 5.0 * 86400.0 || (bCorrected && Predict.PeriluneTime <= 0.0 && Sim.MoonRange() > 3.0e7)) { Fail(TEXT("FLEW PAST THE MOON"), TEXT("SET THE MOON PASS TO 110 KM")); return; }
		if (bCorrected && Predict.PeriluneTime > 0.0 && Predict.PeriluneTime < Lead + 100.0) { SetPhase(EA9ExPhase::OrbitInsertion); }
		return;
	}
	if (bCorrected && Sim.EarthAltitude() <= 2.0e7)
	{
		Predict = Sim.PredictEarth();
		if (Predict.EntryAngleDeg > -4.6) { Fail(TEXT("MISSED THE ENTRY CORRIDOR"), TEXT("TRIM THE ENTRY ANGLE TO -6.5")); return; }
		HandOffToEarthReturn();
	}
	else if (Since > 6.0 * 86400.0) { Fail(TEXT("MISSED EARTH"), TEXT("TRIM THE ENTRY ANGLE TO -6.5")); }
}

// ---------------------------------------------------------------------------
// 4. Ay yörüngesi
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickInsertion(float Dt, FLines& Out)
{
	TickAttitude(Dt, true);
	const FA9Orbit O = Sim.MoonOrbit();
	if (!bBurning)
	{
		Predict = Sim.PredictMoon(20000.0);
		const double Go = Predict.PeriluneTime - Lead;
		Warp = Go > 40.0 ? (bHurry ? 24.0 : 8.0) : 1.0;
		Advance(Dt * Warp);
		Out.L1 = TEXT("LUNAR ORBIT INSERTION");
		Out.L2 = FString::Printf(TEXT("MOON %s   %s"), *Km(O.AltitudeM), *Kms(O.Speed));
		const bool bAligned = AttitudeError() < 3.0;
		Out.L3 = !bAligned ? FString(TEXT("TURN ENGINE FORWARD")) : (Go > 3.0 ? TEXT("ENTER AT ZERO   ") + Clocked(Go) : FString(TEXT("ENTER: IGNITE NOW")));
		if (!bAligned) { Out.Arrow = AttitudeArrow(); Out.Color = ExAmber; }
		if ((Go <= 0.0 && Auto()) || (Go < 5.0 && ProceedPressed()))
		{
			bBurning = true;
			StepTime = 0.f;
			Sim.bMoonRetro = true;
			Sim.Throttle = 1.0;
			Say(TEXT("EX_LoiCrew"));
			AutoShot(9.f);
		}
		else if (O.VerticalSpeed > 0.0 && Go < -260.0) { Fail(TEXT("NO CAPTURE. SWUNG AROUND THE MOON"), TEXT("IGNITE WHEN THE COUNT REACHES ZERO")); }
		else if (Sim.bImpact) { Fail(TEXT("HIT THE MOON"), TEXT("SET THE MOON PASS TO 110 KM")); }
		return;
	}
	StepTime += Dt;
	Warp = StepTime < 9.f ? 1.0 : (bHurry ? 24.0 : 8.0);
	for (double Left = Dt * Warp; Left > 0.0 && Sim.Throttle > 0.0; Left -= 0.25)
	{
		Sim.Pitch = Sim.InsertionGuidance() + FMath::DegreesToRadians(AttError.Y * 0.4);
		Advance(FMath::Min(Left, 0.25));
		const FA9Orbit Q = Sim.MoonOrbit();
		if (Q.HorizontalSpeed <= FMath::Sqrt(FSim::MoonMu / (FSim::MoonR + Q.AltitudeM))) { Sim.Throttle = 0.0; break; }
	}
	Out.L1 = FString::Printf(TEXT("INSERTION BURN   FUEL %.0f%%"), Sim.Prop / FSim::CruisePropKg * 100.0);
	Out.L2 = FString::Printf(TEXT("%s   %s"), *Km(O.AltitudeM), *Kms(O.Speed));
	Out.L3 = AttitudeError() > 2.5 ? FString(TEXT("HOLD THE ATTITUDE")) : (O.bClosed ? TEXT("CAPTURED   HIGH POINT ") + Km(O.ApoapsisM) : FString(TEXT("BRAKING   NO SIGNAL FROM EARTH")));
	Out.Arrow = AttitudeArrow();
	if (Sim.bImpact) { Fail(TEXT("HIT THE MOON"), TEXT("HOLD THE BURN ATTITUDE")); return; }
	if (Sim.Throttle > 0.0) { return; }
	Sim.bMoonRetro = false;
	const FA9Orbit End = Sim.MoonOrbit();
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Ay yörüngesi: %.0f x %.0f km, kalan yakıt %.0f kg, yanma %.0f s oyun"), End.PeriapsisM / 1000.0, End.ApoapsisM / 1000.0, Sim.Prop, StepTime);
	if (!End.bClosed || End.PeriapsisM < 15000.0) { Fail(End.bClosed ? TEXT("ORBIT TOO LOW") : TEXT("FUEL GONE BEFORE CAPTURE"), TEXT("HOLD THE BURN ATTITUDE")); return; }
	Say(TEXT("EX_LoiOk"));
	SetPhase(EA9ExPhase::LunarOrbit);
}

void AA9ExpeditionController::TickLunarOrbit(float Dt, FLines& Out)
{
	Warp = 12.0;
	Advance(Dt * Warp);
	const FA9Orbit O = Sim.MoonOrbit();
	if (Step == 0 && PhaseTime > 8.f) { Step = 1; Say(TEXT("EX_Undock")); }
	Out.L1 = FString::Printf(TEXT("LUNAR ORBIT   %.0f X %.0f KM"), O.PeriapsisM / 1000.0, O.ApoapsisM / 1000.0);
	Out.L2 = FString::Printf(TEXT("%s   FUEL %.0f%%   MISSION %s"), *Kms(O.Speed), Sim.Prop / FSim::CruisePropKg * 100.0, *Rec().TimeText().ToUpper());
	Out.L3 = Step == 0 ? TEXT("PREPARING THE LANDER") : TEXT("ENTER: UNDOCK AND DESCEND");
	if (Step == 1 && (ProceedPressed() || (TestPilot() && PhaseTime > 13.f)))
	{
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.8f);
		HandOffToLanding();
	}
}

// ---------------------------------------------------------------------------
// 6. Yüzey, 7. Ay'dan kalkış ve kenetlenme
// ---------------------------------------------------------------------------

void AA9ExpeditionController::TickSurface(float Dt, FLines& Out)
{
	Out.L1 = TEXT("SURFACE OPERATIONS");
	Out.L2 = TEXT("CREW OUTSIDE");
	if (!Astronaut) { SetPhase(EA9ExPhase::LunarAscent); return; }
	if (Astronaut->IsOutOfOxygen()) { Astronaut->Destroy(); Astronaut = nullptr; Fail(TEXT("SUIT OXYGEN GONE"), TEXT("TURN BACK WHEN THE WARNING SOUNDS")); return; }
	if (!Astronaut->IsAboard()) { return; }
	Sim.Time = Rec().MissionTime;
	Astronaut->Destroy();
	Astronaut = nullptr;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && Pilot.IsValid()) { Pilot->EnableInput(PC); }
	Say(TEXT("EX_EvaDone"));
	Fade(1.f, 0.f, 1.6f);
	SetPhase(EA9ExPhase::LunarAscent);
	SetCinematicView(false);
}

void AA9ExpeditionController::TickLunarAscent(float Dt, FLines& Out)
{
	Out.L1 = TEXT("LUNAR ASCENT");
	if (!bBurning)
	{
		if (PhaseTime < 3.f) { Out.L2 = TEXT("HATCH CLOSED   CABIN SEALED"); return; }
		if (!NeedSwitch(TEXT("DescentEngineArm"), TEXT("ASCENT ENGINE - ARM"), Out, SwitchTimer)) { StepTime = 0.f; return; }
		StepTime += Dt;
		Out.L2 = TEXT("ENGINE ARMED");
		Out.L3 = TEXT("ENTER: LIFT OFF");
		if (ProceedPressed() || (TestPilot() && StepTime > 2.f))
		{
			bBurning = true;
			if (UA9LivingMoonSubsystem* Living = GetWorld()->GetSubsystem<UA9LivingMoonSubsystem>(); Living && !bHorizon) { Living->StageLeftBehind(CraftHome.GetLocation()); }
			Lunar.Reset();
			Lunar.Throttle = 1.0;
			Say(TEXT("EX_AscentCrew"));
			PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kademe"), 1.f);
			if (Pilot.IsValid()) { Pilot->PlayImpactShake(1.2f); }
			AutoShot(9.f);
		}
		return;
	}
	const double Guide = Lunar.Guidance();
	const bool bManual = !Auto() && Lunar.Time > 11.0;
	if (bManual) { ManualPitch = FMath::Clamp(ManualPitch + Stick().Y * FMath::DegreesToRadians(7.0) * Dt * FMath::Max(1.0, Warp * 0.6), -0.4, UE_HALF_PI); }
	else { ManualPitch = Guide; }
	const double Off = FMath::RadiansToDegrees(Guide - ManualPitch);
	Warp = bSpace && PhaseTime > 6.f ? (bHurry ? 20.0 : (bManual ? 4.0 : 7.0)) : 1.0;
	for (double Left = Dt * Warp; Left > 0.0 && Lunar.Throttle > 0.0; Left -= 0.1)
	{
		Lunar.Pitch = bManual ? ManualPitch : Lunar.Guidance();
		Lunar.Advance(FMath::Min(Left, 0.1));
		if (Lunar.HorizontalSpeed >= FA9AscentSimulation::TargetSpeed || Lunar.Prop <= 0.0) { Lunar.Throttle = 0.0; }
	}
	Rec().MissionTime += Dt * Warp;
	if (!bSpace && Lunar.AltitudeM > 2300.0) { Fade(0.6f, 0.f, 0.8f); EnterSpace(); SetCinematicView(bCinematic); }
	Out.L2 = Km(Lunar.AltitudeM) + TEXT("   ") + Kms(Lunar.HorizontalSpeed);
	Out.L3 = bManual ? FString(FMath::Abs(Off) > 2.5 ? TEXT("W / S: FOLLOW THE ARROW") : TEXT("ON THE LINE")) : FString::Printf(TEXT("FUEL %.0f%%   GUIDANCE FLYING"), Lunar.Prop / FA9AscentSimulation::FullPropKg * 100.0);
	if (bManual && FMath::Abs(Off) > 2.5) { Out.Arrow = Off > 0.0 ? TEXT("^") : TEXT("v"); Out.Color = FMath::Abs(Off) > 7.0 ? ExAmber : ExGreen; }
	if (Lunar.bCrashed || (Lunar.AltitudeM < 2.0 && Lunar.Time > 12.0)) { Fail(TEXT("CRASHED AFTER LIFT OFF"), TEXT("KEEP THE NOSE UP UNTIL 2 KM")); return; }
	if (Lunar.Throttle > 0.0) { return; }
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Ay'dan kalkış: %.1f x %.1f km, kalan %.0f kg, %.0f s"), Lunar.PeriluneM() / 1000.0, Lunar.ApoluneM() / 1000.0, Lunar.Prop, Lunar.Time);
	if (!Lunar.IsInOrbit()) { Fail(TEXT("DID NOT REACH ORBIT"), TEXT("FOLLOW THE ARROW DURING THE CLIMB")); return; }
	Say(TEXT("EX_AscentOk"));
	Sim.Time = Rec().MissionTime + 3.4 * 3600.0;   // buluşma manevraları (benzetilmez, süre olarak sayılır)
	SetPhase(EA9ExPhase::Docking);
}

void AA9ExpeditionController::TurnTarget(const FVector& Port, const FVector& X, const FVector& Z, FVector& At, FQuat& Turn) const
{
	if (NoseSeen.SizeSquared() < 1e-6) { return; }
	const FQuat B = FRotationMatrix::MakeFromXZ(X, Z).ToQuat(), N = FRotator(NoseSeen.Y, NoseSeen.X, 0.0).Quaternion(), R = B * N.Inverse() * B.Inverse();
	At = Port + R.RotateVector(At - Port);
	Turn = R * Turn;
}

bool AA9ExpeditionController::CanChase() const
{
	switch (Phase)
	{
	case EA9ExPhase::EarthOrbit: case EA9ExPhase::TransLunarBurn: case EA9ExPhase::Outbound: case EA9ExPhase::Inbound: case EA9ExPhase::OrbitInsertion: case EA9ExPhase::LunarOrbit: case EA9ExPhase::Docking: case EA9ExPhase::HomeBurn: return true;
	case EA9ExPhase::Station: return Step <= 1;
	case EA9ExPhase::LunarAscent: return bSpace;
	default: return false;
	}
}

bool AA9ExpeditionController::IsMenuUp() const
{
	const UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	return M && M->IsMenuOpen();
}

bool AA9ExpeditionController::SteerDock(float Dt, FLines& Out, const TCHAR* Name)
{
	if (!Aether9CVars::IsSimpleMode() || TestPilot()) { return false; }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (bShotAuto) { bShotAuto = false; SetCinematicView(bChase); }
	const double Range = Dock.Range();
	const FVector2D In = Stick();
	// Hedefin yönü: sağ ve yukarı, derece.
	const FVector2D To(FMath::RadiansToDegrees(FMath::Atan2(-Dock.Y, FMath::Max(Range, 1.0))), FMath::RadiansToDegrees(FMath::Atan2(-Dock.Z, FMath::Max(Range, 1.0))));
	if (!bAssist && UA9CoachSubsystem::Use(this)) { bAssist = true; }
	if (Range < 28.0) { bAssist = true; }
	if (Pilot.IsValid()) { SetSpeed = FMath::Clamp(SetSpeed + (Pilot->GetThrottleIncreaseInput() - Pilot->GetThrottleDecreaseInput()) * 0.7f * Dt, 0.f, 1.f); }
	const bool bBoost = bHurryNow = PC && (PC->IsInputKeyDown(EKeys::Gamepad_LeftThumbstick) || PC->IsInputKeyDown(EKeys::SpaceBar));
	HandsOff = In.Size() > 0.08 ? 0.f : HandsOff + Dt;
	if (bAssist) { NoseDeg = FMath::Vector2DInterpTo(NoseDeg, FVector2D::ZeroVector, Dt, 1.6f); }
	else if (HandsOff > 0.8f) { NoseDeg = FMath::Vector2DInterpConstantTo(NoseDeg, To, Dt, 9.f); }      // bırakınca burun hedefe döner
	else { NoseDeg += In * 26.0 * Dt; NoseDeg.X = FMath::Clamp(NoseDeg.X, -40.0, 40.0); NoseDeg.Y = FMath::Clamp(NoseDeg.Y, -28.0, 28.0); }
	NoseSeen = FMath::Vector2DInterpTo(NoseSeen, NoseDeg, Dt, 7.f);
	AttError = -NoseSeen;
	// Uzakta saat hızlı akar (gemi değil): elli saniyelik bekleyiş on saniyeye iner. Çubuğa basınca daha da hızlı.
	Warp = bBoost ? 12.0 : (Range > 60.0 ? 5.0 : (Range > 6.0 ? 4.0 : 2.5));
	for (double Left = Dt * Warp; Left > 0.0; Left -= 0.05)
	{
		double F = 0.0, R = 0.0, U = 0.0;
		if (bAssist) { Dock.AutoInput(F, R, U); }
		else
		{
			// Duracak yolu hep olan hız: a = 0,085 m/s².
			const double Cap = FMath::Min(7.0, FMath::Sqrt(2.0 * 0.085 * 0.55 * FMath::Max(Dock.Range() - 10.0, 0.0)) + 0.3), V = Cap * SetSpeed;
			const FVector Want = FRotator(NoseDeg.Y, NoseDeg.X, 0.0).Vector() * V;
			auto Burn = [](double E) { return FMath::Clamp(E * 5.0, -1.0, 1.0); };
			F = Burn(Want.X - Dock.VX); R = Burn(Want.Y - Dock.VY); U = Burn(Want.Z - Dock.VZ);
		}
		JetWant = FVector(F, R, U);
		Dock.PropKg = FMath::Max(Dock.PropKg, 40.0);      // kolayda itici yakıtı bitip görevi bitirmez
		Dock.Advance(FMath::Min(Left, 0.05), F, R, U);
	}
	const FVector2D Gap = To - NoseDeg;
	Out.L1 = Name;
	Out.L2 = bAssist ? FString::Printf(TEXT("%.0f M   THE SHIP DOCKS BY ITSELF"), Dock.Range()) : FString::Printf(TEXT("%.0f M   LEFT STICK: STEER   RT / LT: SPEED"), Dock.Range());
	Out.L3 = bAssist ? FString() : FString(TEXT("E: DOCK"));
	if (!bAssist && Gap.Size() > 6.0) { Out.Arrow = FMath::Abs(Gap.X) > FMath::Abs(Gap.Y) ? (Gap.X > 0.0 ? TEXT("> > >") : TEXT("< < <")) : (Gap.Y > 0.0 ? TEXT("^") : TEXT("v")); }
	return true;
}

void AA9ExpeditionController::TickDocking(float Dt, FLines& Out)
{
	Warp = 1.0;
	if (!SteerDock(Dt, Out, TEXT("THE COMMAND SHIP")))
	{
	double F = 0.0, R = 0.0, U = 0.0;
	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && (PC->WasInputKeyJustPressed(EKeys::P) || PC->WasInputKeyJustPressed(EKeys::Gamepad_DPad_Right))) { bAssist = !bAssist; }
	const bool bAuto = Auto() || bAssist;
	if (bAuto) { Dock.AutoInput(F, R, U); if (bHurry) { Warp = 5.0; } }
	else if (Pilot.IsValid()) { const double K = A9Gamepad::TranslationScale(); F = (Pilot->GetThrottleIncreaseInput() - Pilot->GetThrottleDecreaseInput()) * K; R = Stick().X * K; U = Stick().Y * K; }
	if (FMath::Abs(F) + FMath::Abs(R) + FMath::Abs(U) > 0.25) { ThrustShake = FMath::Max(ThrustShake, 0.16f); }
	for (double Left = Dt * Warp; Left > 0.0; Left -= 0.05) { if (bAuto) { Dock.AutoInput(F, R, U); } Dock.Advance(FMath::Min(Left, 0.05), F, R, U); }
	const double Range = Dock.Range(), V = Dock.VX;
	Out.L1 = bAssist ? TEXT("DOCKING   AUTOPILOT") : TEXT("DOCKING");
	Out.L2 = FString::Printf(TEXT("RANGE %.0f M   CLOSING %.2f M/S"), Range, V);
	if (Range < 10.0) { Out.L2 = FString::Printf(TEXT("RANGE %.1f M   CLOSING %.2f M/S"), Range, V); }
	const double Limit = Range > 60.0 ? 7.0 : FMath::Max(0.40, Range / 16.0);
	const bool bFast = V > Limit;
	if (bFast) { Out.Color = ExAmber; Out.L3 = TEXT("TOO FAST   CTRL: SLOW DOWN"); if (Clock - SaidFastAt > 9.0) { SaidFastAt = Clock; Say(TEXT("EX_Fast")); } }
	else if (FMath::Abs(Dock.Y) > 0.4 || FMath::Abs(Dock.Z) > 0.4) { Out.L3 = FString::Printf(TEXT("OFF CENTER %.1f M"), FMath::Sqrt(Dock.Y * Dock.Y + Dock.Z * Dock.Z)); }
	else { Out.L3 = V < 0.1 ? TEXT("SHIFT: MOVE CLOSER") : TEXT("CENTERED   HOLD THIS SPEED"); }
	if (FMath::Abs(Dock.Y) > FMath::Max(0.4, Range * 0.01) || FMath::Abs(Dock.Z) > FMath::Max(0.4, Range * 0.01))
	{
		// Ok, gemiyi ortaya getirmek için gidilecek yönü gösterir.
		Out.Arrow = FMath::Abs(Dock.Y) > FMath::Abs(Dock.Z) ? (Dock.Y > 0.0 ? TEXT("< < <") : TEXT("> > >")) : (Dock.Z > 0.0 ? TEXT("v") : TEXT("^"));
	}
	}
	Sim.Time += Dt * Warp;
	const double Range = Dock.Range(), V = Dock.VX;
	if (!bSaidRange && Range < 90.0 && !Aether9CVars::IsSimpleMode()) { bSaidRange = true; Say(TEXT("EX_Range")); AutoShot(8.f); }
	if (Dock.bCollision) { Fail(TEXT("HIT THE COMMAND SHIP"), TEXT("STAY UNDER 0.45 M/S AT CONTACT")); return; }
	if (Dock.PropKg <= 0.0 && !Dock.bDocked && Range > 5.0 && V < 0.1) { Fail(TEXT("THRUSTER FUEL GONE"), TEXT("USE SHORT BURSTS")); return; }
	if (!Dock.bDocked) { return; }
	Rec().DockingSpeed = static_cast<float>(Dock.ContactSpeed);
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Kenetlendi: %.2f m/s, sapma %.2f m, kalan %.0f kg"), Dock.ContactSpeed, Dock.ContactOffset, Dock.PropKg);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 1.f);
	A9Gamepad::Kick(this, FMath::Clamp(0.35f + static_cast<float>(Dock.ContactSpeed), 0.f, 1.f), 0.3f);
	if (Pilot.IsValid()) { Pilot->PlayImpactShake(0.8f); }
	Say(TEXT("EX_Docked"));
	if (bHorizon) { bGoingHome = true; SetPhase(EA9ExPhase::LunarOrbit); return; }
	SetPhase(EA9ExPhase::HomeBurn);
}

void AA9ExpeditionController::TickHomeBurn(float Dt, FLines& Out)
{
	TickAttitude(Dt, true);
	const FA9Orbit O = Sim.MoonOrbit();
	if (!bBurning)
	{
		Warp = IgnitionIn > 60.0 ? FMath::Clamp(IgnitionIn / 12.0, 6.0, bHurry ? 200.0 : 60.0) : (IgnitionIn > 10.0 ? 5.0 : 1.0);
		const double S = FMath::Min(Dt * Warp, FMath::Max(IgnitionIn, static_cast<double>(Dt)));
		Advance(S);
		IgnitionIn -= S;
		Out.L1 = FString::Printf(TEXT("LUNAR ORBIT   %.0f KM"), O.AltitudeM / 1000.0);
		Out.L2 = FString::Printf(TEXT("FUEL %.0f KG   BATT %.0f%%   O2 %.0f%%"), Sim.Prop, Rec().Battery * 100.f, Rec().Oxygen * 100.f);
		const bool bAligned = AttitudeError() < 3.0;
		Out.L3 = !bAligned ? FString(TEXT("TURN TO THE BURN ATTITUDE")) : (IgnitionIn > 0.5 ? TEXT("HOMEWARD BURN IN ") + Clocked(IgnitionIn) : FString(TEXT("ENTER: IGNITE NOW")));
		if (!bAligned) { Out.Arrow = AttitudeArrow(); Out.Color = ExAmber; }
		if ((IgnitionIn <= 0.0 && Auto()) || (IgnitionIn < 4.0 && ProceedPressed()))
		{
			bBurning = true; StepTime = 0.f; BurnDv = 0.0;
			Sim.bPitchFromVelocity = true; Sim.Pitch = 0.0; Sim.Throttle = 1.0;
			AutoShot(8.f);
		}
		else if (IgnitionIn < -60.0) { Fail(TEXT("MISSED THE WINDOW HOME"), TEXT("PRESS ENTER WHEN THE COUNT REACHES ZERO")); }
		return;
	}
	StepTime += Dt;
	Warp = StepTime < 8.f ? 1.0 : (bHurry ? 16.0 : 5.0);
	Sim.Pitch = FMath::DegreesToRadians(AttError.Y * 0.1);
	for (double Left = Dt * Warp; Left > 1e-6 && Sim.Throttle > 0.0;)
	{
		const double A = FMath::Max(Sim.Accel(), 0.1);
		const double H = FMath::Min3(Left, 0.25, FMath::Max((BurnTarget - BurnDv) / A, 0.002));
		BurnDv += A * H;
		Advance(H);
		Left -= H;
		if (BurnDv >= BurnTarget - 0.02) { Sim.Throttle = 0.0; }
	}
	Out.L1 = TEXT("HOMEWARD BURN");
	Out.L2 = FString::Printf(TEXT("%.0f OF %.0f M/S   FUEL %.0f KG"), BurnDv, BurnTarget, Sim.Prop);
	Out.L3 = AttitudeError() > 2.5 ? TEXT("HOLD THE ATTITUDE") : TEXT("THRUST GOOD");
	Out.Arrow = AttitudeArrow();
	if (Sim.Throttle > 0.0) { return; }
	if (BurnDv < BurnTarget - 25.0) { Fail(TEXT("NOT ENOUGH FUEL TO GO HOME"), TEXT("KEEP CORRECTIONS SMALL")); return; }
	Predict = Sim.PredictEarth();
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Eve dönüş yanması: %.0f m/s, kalan %.0f kg, tahmini giriş açısı %.2f, %.1f saat"), BurnDv, Sim.Prop, Predict.EntryAngleDeg, Predict.EntryTime / 3600.0);
	Say(TEXT("EX_TeiOk"));
	SetPhase(EA9ExPhase::Inbound);
	// Dünya'nın doğuşu filmi: yanma bitti, yol açıldı. Atlanabilir; benzetim bu sırada bekler.
	if (UA9FilmSubsystem* Films = GetWorld()->GetSubsystem<UA9FilmSubsystem>(); Films && UA9FilmSubsystem::TransitionsEnabled()) { Films->PlayFilm(8, []() {}); }
}

void AA9ExpeditionController::TickFailed(float Dt, FLines& Out)
{
	Out.L1 = FailReason;
	Out.L2 = FailAdvice;
	Out.L3 = PhaseTime > 4.f ? TEXT("ENTER: TRY AGAIN FROM HERE") : TEXT("");
	Out.Color = ExRed;
	if (PhaseTime - Dt < 1.5f && PhaseTime >= 1.5f) { Fade(0.f, 1.f, 1.2f); }
	if (PhaseTime - Dt < 3.5f && PhaseTime >= 3.5f) { SetCinematicView(false); Fade(1.f, 0.f, 1.2f); }
	if (PhaseTime > 4.f && (ProceedPressed() || (TestPilot() && PhaseTime > 9.f)))
	{
		EA9ExPhase Again = Rec().Phase;
		if (FailedPhase == EA9ExPhase::Ascent || FailedPhase == EA9ExPhase::Countdown) { Again = EA9ExPhase::Preflight; }
		else if (FailedPhase == EA9ExPhase::TransLunarBurn) { Again = EA9ExPhase::EarthOrbit; }
		const int32 Tries = Rec().Retries;
		FA9ExpeditionRecord Saved;
		const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
		if (Program && Program->IsSegment()) { Again = bHorizon ? Rec().Phase : Program->GetActive()->SegFrom; }   // uzun sefer kaldığı bölümden sürer
		else if (A9ExpeditionSave::Read(Saved)) { Rec() = Saved; }
		Rec().Retries = Tries;
		if (UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>()) { M->StartExpeditionAt(Again); }
	}
}

/** Anten sapması. Dönüş: true ise kesinti sürüyor (seyir gerçek zamanda ilerler). */
bool AA9ExpeditionController::TickAntenna(float Dt, FLines& Out)
{
	if (bCommDone) { return false; }
	if (!bCommFault)
	{
		if (Sim.Time - SecoTime < Trip.DriftHours * 3600.0) { return false; }
		bCommFault = true;
		CommTime = CommHold = 0.f;
		AttError = FVector2D(Trip.DriftX, Trip.DriftY);      // cayrolar saatlerce yavaşça sapar; anten huzmesi Dünya'dan çıkar
		SetCinematicView(false);
		PlayOne(TEXT("/Game/_Project/Audio/A9/SW_A9_UyariTonu"), 0.6f, 0.8f);
		Say(TEXT("EX_CommCrew"), true);
		UE_LOG(LogA9Expedition, Display, TEXT("[A9] Arıza: telsiz kesildi, anten Dünya'dan saptı"));
	}
	Warp = 1.0;
	Advance(Dt);
	CommTime += Dt;
	// Yardımlı uçuşta da önce oyuncu dener; yer istasyonu 40 sn sonra taramayla yardım eder.
	if ((TestPilot() && CommTime > 4.f) || (Aether9CVars::IsEasyMode() && CommTime > 40.f)) { AttError = FMath::Vector2DInterpTo(AttError, FVector2D::ZeroVector, Dt, 0.8f); }
	else
	{
		const FVector2D In = Stick();
		AttError += FVector2D(In.X, In.Y) * 5.5 * Dt;
		AttError += FVector2D(FMath::PerlinNoise1D(Clock * 0.21f), FMath::PerlinNoise1D(Clock * 0.17f + 50.f)) * 0.9 * Dt;
		AttError = AttError.GetClampedToMaxSize(40.0);
	}
	const double Err = AttitudeError();
	const int32 Signal = FMath::RoundToInt(FMath::Clamp(100.0 - Err * 5.0, 0.0, 100.0));
	CommHold = Err < 3.0 ? CommHold + Dt : 0.f;
	Out.L1 = TEXT("NO RADIO CONTACT");
	Out.L2 = FString::Printf(TEXT("SIGNAL FROM EARTH %d%%"), Signal);
	Out.L3 = Err < 3.0 ? TEXT("HOLD IT THERE") : TEXT("TURN THE ANTENNA TO EARTH");
	Out.Arrow = AttitudeArrow();
	Out.Color = Err < 3.0 ? ExGreen : ExAmber;
	if (CommHold < 2.f) { return true; }
	bCommFault = false; bCommDone = true;
	AttError = FVector2D::ZeroVector;
	++Rec().FaultsHandled;
	Say(TEXT("EX_CommOk"));
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Telsiz geri geldi, %.0f s"), CommTime);
	return false;
}

void AA9ExpeditionController::FinishSegment()
{
	UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	const EA9ExPhase Done = Phase;
	const FA9ExpeditionRecord& R = Rec();
	TArray<TPair<FString, FString>> Rows;
	double P = 100.0;
	if (bHorizon) { P = HorizonRows(Rows); }
	else switch (Done)
	{
	case EA9ExPhase::Ascent:
	{
		const FA9Orbit O = Sim.EarthOrbit();
		P -= (FMath::Abs(O.PeriapsisM - FSim::ParkingM) + FMath::Abs(O.ApoapsisM - FSim::ParkingM)) / 1000.0 * 0.5;
		Rows.Emplace(TEXT("Orbit"), FString::Printf(TEXT("%.0f x %.0f km      Planned 185 x 185"), O.PeriapsisM / 1000.0, O.ApoapsisM / 1000.0));
		Rows.Emplace(TEXT("Peak load"), FString::Printf(TEXT("%.1f g"), R.PeakG));
		break;
	}
	case EA9ExPhase::Surface:
		Rows.Emplace(TEXT("Old signals"), FString::Printf(TEXT("%d of %d found"), A9LunarMemory::FoundCount(), A9LunarMemory::Finds().Num()));
		Rows.Emplace(TEXT("Places"), FString::Printf(TEXT("%d landing sites on record"), A9LunarMemory::Get().Sites.Num()));
		break;
	case EA9ExPhase::Docking:
		P -= FMath::Max(0.0, Dock.ContactSpeed - 0.15) * 130.0 + FMath::Abs(Dock.ContactOffset) * 60.0;
		Rows.Emplace(TEXT("Contact"), FString::Printf(TEXT("%.2f m/s, %.2f m off center"), Dock.ContactSpeed, Dock.ContactOffset));
		break;
	case EA9ExPhase::Outbound:
		P -= FMath::Abs(R.PeriluneError) * 1.5 + FMath::Min(BusTime, 60.f) * 0.3 + FMath::Min(CommTime, 90.f) * 0.2;
		Rows.Emplace(TEXT("Moon pass"), FString::Printf(TEXT("%.0f km from plan"), FMath::Abs(R.PeriluneError)));
		Rows.Emplace(TEXT("Power restored"), FString::Printf(TEXT("After %.0f s"), BusTime));
		Rows.Emplace(TEXT("Radio restored"), FString::Printf(TEXT("After %.0f s"), CommTime));
		Rows.Emplace(TEXT("Course correction"), FString::Printf(TEXT("%.1f m/s"), R.CorrectionDv));
		break;
	case EA9ExPhase::Station:
	{
		const FA9StationRecord& M = A9LunarMemory::Get().Station;
		P -= FMath::Max(0.0, Dock.ContactSpeed - 0.15) * 90.0 + (ShipTank < FSim::CruisePropKg - 200.0 ? 25.0 : 0.0) + (M.Arrived.Num() ? 15.0 : 0.0);
		Rows.Emplace(TEXT("Contact"), FString::Printf(TEXT("%.2f m/s, %.2f m off center"), Dock.ContactSpeed, Dock.ContactOffset));
		Rows.Emplace(TEXT("Ship tank"), FString::Printf(TEXT("%.0f of %.0f kg"), ShipTank, FSim::CruisePropKg));
		Rows.Emplace(TEXT("Supplies"), M.Arrived.Num() ? TEXT("Not all stowed") : TEXT("Three crates stowed"));
		Rows.Emplace(TEXT("Station"), FString::Printf(TEXT("%d complete deliveries"), M.Deliveries));
		break;
	}
	case EA9ExPhase::OrbitInsertion:
	{
		const FA9Orbit O = Sim.MoonOrbit();
		P -= (FMath::Abs(O.PeriapsisM - FSim::LunarOrbitM) + FMath::Abs(O.ApoapsisM - FSim::LunarOrbitM)) / 1000.0 * 0.6;
		Rows.Emplace(TEXT("Lunar orbit"), FString::Printf(TEXT("%.0f x %.0f km      Planned 110 x 110"), O.PeriapsisM / 1000.0, O.ApoapsisM / 1000.0));
		Rows.Emplace(TEXT("Fuel left"), FString::Printf(TEXT("%.0f kg"), Sim.Prop));
		break;
	}
	case EA9ExPhase::LunarAscent:
		P -= FMath::Abs(Lunar.PeriluneM() - FA9AscentSimulation::TargetAltM) / 1000.0 * 4.0;
		Rows.Emplace(TEXT("Orbit"), FString::Printf(TEXT("%.0f x %.0f km"), Lunar.PeriluneM() / 1000.0, Lunar.ApoluneM() / 1000.0));
		Rows.Emplace(TEXT("Fuel left"), FString::Printf(TEXT("%.0f kg"), Lunar.Prop));
		break;
	default: break;
	}
	Phase = EA9ExPhase::Complete;
	PhaseTime = 0.f;
	Warp = 1.0;
	Sim.Throttle = 0.0;
	bBurning = false;
	if (Program) { Program->OnSegmentResult(FMath::RoundToInt(P), Rows); }
	UE_LOG(LogA9Expedition, Display, TEXT("[A9] Bölüm tamamlandı: %s"), FA9ExpeditionRecord::PhaseTitle(Done));
}

void AA9ExpeditionController::TickSegmentDone(FLines& Out)
{
	const UA9MissionProgram* Program = GetWorld()->GetSubsystem<UA9MissionProgram>();
	Out.L1 = TEXT("FLIGHT COMPLETE");
	if (Program && Program->GetDebrief().Num() > 1) { Out.L2 = Program->GetDebrief()[1].Value.ToUpper(); }
	Out.L3 = PhaseTime > 2.f ? TEXT("ENTER: EVALUATION") : TEXT("");
	if (PhaseTime < 2.f || !(ProceedPressed() || (TestPilot() && PhaseTime > 8.f))) { return; }
	UA9MenuSubsystem* M = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	Destroy();
	if (M) { M->ReturnFromEarthReturn(); }
}

FString AA9ExpeditionController::DebugText() const
{
	return FString::Printf(TEXT("Sefer: %s, %.0f s | Dünya %.0f km, Ay %.0f km, hız %.0f | kademe %d yakıt %.0f | zaman x%.0f | geçiş %.0f km açı %.2f | sinema %d uzay %d | bilim %d"),
		FA9ExpeditionRecord::PhaseTitle(Phase), PhaseTime, Sim.EarthAltitude() / 1000.0, Sim.MoonAltitude() / 1000.0, Sim.V.Len(), Sim.Stage, Sim.Prop, Warp, Predict.PeriluneM / 1000.0, Predict.EntryAngleDeg,
		bCinematic ? 1 : 0, bSpace ? 1 : 0, Rec().Science());
}

/** Ulaşım ağından gelen yolculuk şekli (A9TransitBook::EWay). Fizik aynıdır; yalnız kimin uçtuğu, saatin hızı ve bakış değişir. */
void AA9ExpeditionController::ApplyWay(int32 Way)
{
	Rec().bAssisted = Way != A9TransitBook::Manual;
	SetHurry(Way == A9TransitBook::Faster);
	if (Way == A9TransitBook::Cinematic) { SetCinematicView(true); }
}
