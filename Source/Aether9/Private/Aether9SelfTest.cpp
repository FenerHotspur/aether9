// Aether9SelfTest.cpp
// a9.OzTest [quit]: çalışan oyunun içinde otomatik öz-test (editör -game ya da paketli EXE).
// Göstergelerin gösterdiği değerleri bağımsız hesaplanan fizikle karşılaştırır; güç, yakıt, DSKY, alarm ve şalterleri dener.
// Sonuç: Saved/A9_OzTest.txt (satır başına GECTI / KALDI). Bu bir YAZILIM testidir; gerçek kumanda testi değildir.

#include "Moonbase/A9BaseSite.h"
#include "Historic/A9HistoricFlights.h"
#include "Historic/A9SoyuzChute.h"
#include "Historic/A9ApolloFire.h"
#include "Audio/A9WorldMusic.h"
#include "Events/AetherEventDirector.h"
#include "Player/A9Fall.h"
#include "Health/A9Garment.h"
#include "Audio/A9AcousticsSubsystem.h"
#include "CoreMinimal.h"
#include "Itv/A9ItvOrbit.h"
#include "Autonomy/A9Auto.h"
#include "Mars/A9MarsLandingSim.h"
#include "Defense/A9Cascade.h"
#include "Defense/A9CascadeWatch.h"
#include "Defense/A9CometRun.h"
#include "Defense/A9HeliosDesk.h"
#include "Defense/A9Defense.h"
#include "Defense/A9Helios.h"
#include "Defense/A9Rock.h"
#include "Defense/A9Shadowline.h"
#include "Drone/A9DroneSim.h"
#include "Moonbase/A9Lab.h"
#include "Mission/A9Coach.h"
#include "Codex/A9Codex.h"
#include "Health/A9Health.h"
#include "Player/A9HandSubsystem.h"
#include "Expedition/A9BikeSim.h"
#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Calendar.h"
#include "Gamepad/A9Gamepad.h"
#include "Gamepad/A9PadGuide.h"
#include "Expedition/A9ExpeditionController.h"
#include "Operations/A9Operations.h"
#include "Horizon/A9FarSide.h"
#include "Horizon/A9HorizonSim.h"
#include "Environment/A9CabinToys.h"
#include "Environment/A9Slosh.h"
#include "Environment/A9Touch.h"
#include "Mars/A9MarsAscent.h"
#include "Presentation/A9Moment.h"
#include "Production/A9Production.h"
#include "Living/A9Cave.h"
#include "Semiotic/A9Semiotic.h"
#include "UI/A9Subtitle.h"
#include "Archive/A9HistoricalArchive.h"
#include "Career/A9Career.h"
#include "Crew/A9CrewCenter.h"
#include "Crew/A9CrewGrowth.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Cockpit/CockpitGauge.h"
#include "Components/PrimitiveComponent.h"
#include "Containers/Ticker.h"
#include "Core/Aether9CVars.h"
#include "Environment/A9CabinSubsystem.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Rendering/A9Upscale.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProperties.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Living/A9LunarMemory.h"
#include "Radio/A9RadioCatalog.h"
#include "Letters/A9Letters.h"
#include "Transit/A9TransitBook.h"
#include "Research/A9Tech.h"
#include "Save/A9SaveStore.h"
#include "Sound/SoundBase.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9FlightLog.h"
#include "Expedition/A9ExpeditionSave.h"
#include "Expedition/A9TrajectorySimulation.h"
#include "Mission/A9MissionProgram.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "Navigation/A9NavigationSubsystem.h"
#include "Player/A9HelmetSubsystem.h"
#include "Engine/StaticMesh.h"
#include "Industry/A9Geology.h"
#include "Industry/A9Works.h"
#include "Language/A9Language.h"
#include "Library/A9Books.h"
#include "Talk/A9TalkMind.h"
#include "Talk/A9CrewVoice.h"
#include "Talk/A9StaffTalk.h"
#include "Talk/A9TomVoice.h"
#include "Talk/A9ShipTalk.h"
#include "Health/A9GymRoom.h"
#include "Audio/A9SoundscapeSubsystem.h"
#include "HAL/FileManager.h"
#include "Cinematics/A9FilmSubsystem.h"
#include "Cinematics/A9PrologueDirector.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"
#include "UI/A9Tablet.h"
#include "UI/A9Type.h"
#include "UI/A9CaptionWidget.h"
#include "UI/A9MenuSubsystem.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/FailureDirectorComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "EarthReturn/A9EarthReturnController.h"
#include "EarthReturn/A9ReentrySimulation.h"
#include "Spacecraft/A9LandingGear.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Station/A9StationSim.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Core/A9Watch.h"
#include "Media/A9MediaSet.h"
#include "Media/A9TapeDeck.h"
#include "Media/A9Papers.h"
#include "Spacecraft/SpacecraftWarnings.h"
#include "Materials/Material.h"

namespace
{
	struct FA9SelfTest
	{
		TWeakObjectPtr<UWorld> World;
		TWeakObjectPtr<ASpacecraftActor> Craft;
		TArray<FString> Report;
		int32 Passed = 0, Failed = 0, Stage = 0;
		float T = 0.f;
		bool bQuit = false;
		// örnekleme
		double Z0 = 0.0;
		FVector P0 = FVector::ZeroVector, LastP = FVector::ZeroVector;
		float Alt0 = 0.f, Fuel0 = 0.f, Bat0 = 0.f, O20 = 0.f, Elapsed = 0.f, ThrottleSum = 0.f;
		double VsErr = 0.0, HsErr = 0.0; int32 N = 0;

		void Check(const FString& Name, bool bOk, const FString& Detail)
		{
			(bOk ? Passed : Failed)++;
			Report.Add(FString::Printf(TEXT("%s | %s | %s"), bOk ? TEXT("GECTI") : TEXT("KALDI"), *Name, *Detail));
		}
		void Near(const FString& Name, double Got, double Want, double Tol)
		{
			Check(Name, FMath::Abs(Got - Want) <= Tol, FString::Printf(TEXT("okunan %.3f, beklenen %.3f, tolerans %.3f"), Got, Want, Tol));
		}
	};
	TSharedPtr<FA9SelfTest> GTest;

	void Keys(UGuidanceComputerComponent* GC, const TCHAR* Seq)
	{
		for (const TCHAR* P = Seq; *P; ++P)
		{
			switch (*P)
			{
			case TEXT('V'): GC->PressKey(EDSKYKey::Verb); break;
			case TEXT('N'): GC->PressKey(EDSKYKey::Noun); break;
			case TEXT('E'): GC->PressKey(EDSKYKey::Enter); break;
			case TEXT('R'): GC->PressKey(EDSKYKey::Reset); break;
			case TEXT('K'): GC->PressKey(EDSKYKey::KeyRelease); break;
			default: if (FChar::IsDigit(*P)) { GC->PressKey(EDSKYKey::Digit, *P - TEXT('0')); } break;
			}
		}
	}

	/** Dünya'ya dönüş uçuşunu baştan sona hesaplar (sahne gerekmez). */
	FA9ReentrySimulation FlyEntry(double EntryAngle, bool bAuto, double Bank, bool bChutes, int32 Mains = 3)
	{
		FA9ReentrySimulation S;
		S.EntryAngleDeg = EntryAngle; S.bAutoBank = bAuto; S.GoodMains = Mains;
		S.Reset(20.0e6);
		S.BankCommandDeg = Bank;
		while (S.Fate == EA9ReentryFate::Flying && S.SimTime < 4000.0)
		{
			S.Advance(0.1);
			if (bChutes && S.DrogueTime < 0.0 && S.AltitudeM < FA9ReentrySimulation::DrogueAltitudeM) { S.DeployDrogue(); }
			if (bChutes && S.MainTime < 0.0 && S.AltitudeM < FA9ReentrySimulation::MainAltitudeM) { S.DeployMains(); }
		}
		return S;
	}

	void EarthReturnChecks(FA9SelfTest& X)
	{
		const FA9ReentrySimulation Ok = FlyEntry(-6.5, true, 0.0, true);
		X.Check(TEXT("donus: otomatik ucus suya iner"), Ok.Fate == EA9ReentryFate::Splashed && Ok.SplashSpeed > 8.0 && Ok.SplashSpeed < 11.0, FString::Printf(TEXT("%.1f m/s"), Ok.SplashSpeed));
		X.Check(TEXT("donus: tepe g Apollo araliginda (6-8.5)"), Ok.PeakG > 6.0 && Ok.PeakG < 8.5, FString::Printf(TEXT("%.1f g"), Ok.PeakG));
		X.Check(TEXT("donus: tepe isi akisi 120-260 W/cm2"), Ok.PeakHeat > 120.0 && Ok.PeakHeat < 260.0, FString::Printf(TEXT("%.0f"), Ok.PeakHeat));
		const FA9ReentrySimulation Down = FlyEntry(-6.5, false, 180.0, true);
		X.Check(TEXT("donus: kaldirma asagi -> g siniri"), Down.Fate == EA9ReentryFate::Overload, FString::Printf(TEXT("%.1f g"), Down.PeakG));
		const FA9ReentrySimulation Up = FlyEntry(-6.5, false, 0.0, true);
		X.Check(TEXT("donus: kaldirma hep yukari -> sekme"), Up.Fate == EA9ReentryFate::SkippedOut, FString::Printf(TEXT("%.0f km"), Up.AltitudeM / 1000.0));
		X.Check(TEXT("donus: dik giris -> g siniri"), FlyEntry(-9.5, true, 0.0, true).Fate == EA9ReentryFate::Overload, TEXT("-9.5"));
		X.Check(TEXT("donus: sig giris -> sekme"), FlyEntry(-4.5, true, 0.0, true).Fate == EA9ReentryFate::SkippedOut, TEXT("-4.5"));
		const FA9ReentrySimulation Bare = FlyEntry(-6.5, true, 0.0, false);
		X.Check(TEXT("donus: parasutsuz carpma basari sayilmaz (>15 m/s)"), Bare.Fate == EA9ReentryFate::Splashed && Bare.SplashSpeed > 50.0, FString::Printf(TEXT("%.0f m/s"), Bare.SplashSpeed));
		const FA9ReentrySimulation Two = FlyEntry(-6.5, true, 0.0, true, 2);
		X.Check(TEXT("donus: iki ana parasut -> sert ama kurtulur"), Two.SplashSpeed > 11.0 && Two.SplashSpeed < 15.0, FString::Printf(TEXT("%.1f m/s"), Two.SplashSpeed));
		int32 N = 0, Total = 0; FString Missing;
		for (const TCHAR* A : { TEXT("Blueprints/BP_EarthReturnController"), TEXT("Blueprints/BP_HeatShieldController"), TEXT("Blueprints/BP_ParachuteController"), TEXT("Blueprints/BP_SplashdownController"), TEXT("Blueprints/BP_RecoveryController") })
		{
			++Total;
			const FString Name = FPaths::GetBaseFilename(A);
			if (LoadObject<UClass>(nullptr, *FString::Printf(TEXT("/Game/Aether9/EarthReturn/%s.%s_C"), A, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++N; } else { Missing += Name + TEXT(" "); }
		}
		for (const TCHAR* A : { TEXT("Data/DA_EarthReturn"), TEXT("Data/MPC_EarthReturn"), TEXT("Niagara/NS_ReEntryPlasma"), TEXT("Niagara/NS_RCSPlume"), TEXT("Niagara/NS_Splashdown"), TEXT("Niagara/NS_SplashdownRing"), TEXT("Niagara/NS_AtmosphericParticles"), TEXT("Niagara/NS_RotorWash"),
			TEXT("Materials/HeatShield/M_HeatShield_Ablative"), TEXT("Materials/HeatShield/MI_HeatShield_PreEntry"), TEXT("Materials/HeatShield/MI_HeatShield_DuringEntry"), TEXT("Materials/HeatShield/MI_HeatShield_PostEntry"), TEXT("Materials/Ocean/M_Ocean_Base"), TEXT("Materials/Fabric/M_Parachute_Fabric"),
			TEXT("Environments/Meshes/SM_ER_Kapsul"), TEXT("Environments/Meshes/SM_ER_ServisModulu"), TEXT("Environments/Meshes/SM_ER_Parasut"), TEXT("Environments/Meshes/SM_ER_Helikopter"), TEXT("Audio/SW_ER_Plazma"), TEXT("Audio/SW_ER_Suya_Inis") })
		{
			++Total;
			if (AA9EarthReturnController::LoadPack(A)) { ++N; } else { Missing += FString(A) + TEXT(" "); }
		}
		X.Check(TEXT("donus: varliklar yukleniyor"), N == Total, FString::Printf(TEXT("%d / %d %s"), N, Total, *Missing));
	}

	void StaticChecks(FA9SelfTest& X)
	{
		EarthReturnChecks(X);
		struct FCase { const TCHAR* Name; float V, H, A; EA9LandingVerdict Want; EA9LandingReason Why; };
		const FCase Cases[] = {
			{ TEXT("yumusak"), -1.2f, 0.3f, 2.f, EA9LandingVerdict::Soft, EA9LandingReason::None },
			{ TEXT("sinir 3.0"), -3.0f, 1.5f, 12.f, EA9LandingVerdict::Soft, EA9LandingReason::None },
			{ TEXT("sert hiz"), -4.2f, 0.f, 0.f, EA9LandingVerdict::Hard, EA9LandingReason::SinkRate },
			{ TEXT("sert kayma"), -1.f, 2.5f, 0.f, EA9LandingVerdict::Hard, EA9LandingReason::Drift },
			{ TEXT("sert egim"), -1.f, 0.f, 18.f, EA9LandingVerdict::Hard, EA9LandingReason::Tilt },
			{ TEXT("kaza hiz"), -9.f, 0.f, 0.f, EA9LandingVerdict::Failed, EA9LandingReason::SinkRate },
			{ TEXT("kaza kayma"), -1.f, 6.f, 0.f, EA9LandingVerdict::Failed, EA9LandingReason::Drift },
			{ TEXT("kaza egim"), -1.f, 0.f, 40.f, EA9LandingVerdict::Failed, EA9LandingReason::Tilt },
		};
		for (const FCase& C : Cases)
		{
			EA9LandingReason Why = EA9LandingReason::None;
			const EA9LandingVerdict V = UA9StoryLoopSubsystem::JudgeLanding(C.V, C.H, C.A, Why);
			X.Check(FString::Printf(TEXT("inis karari: %s"), C.Name), V == C.Want && Why == C.Why, FString::Printf(TEXT("karar %d sebep %d"), static_cast<int32>(V), static_cast<int32>(Why)));
		}
		bool bMono = true;
		for (float A = 0.f; A < 3000.f; A += 25.f) { bMono &= UA9LandingGuideSubsystem::GetProfileSinkRate(A) >= UA9LandingGuideSubsystem::GetProfileSinkRate(A + 25.f); }
		X.Check(TEXT("rehber profili irtifayla artiyor"), bMono, TEXT("0-3000 m"));
	}

	bool TestTick(float)
	{
		if (!GTest.IsValid()) { return false; }
		FA9SelfTest& X = *GTest;
		ASpacecraftActor* C = X.Craft.Get();
		UWorld* W = X.World.Get();
		if (!C || !W) { GTest.Reset(); return false; }
		const float Dt = static_cast<float>(FApp::GetDeltaTime());
		X.T += Dt;
		UShipSystemsComponent* Sys = C->GetSystemsComponent();
		UGuidanceComputerComponent* GC = C->GetGuidanceComputer();
		USpacecraftFlightComponent* F = C->GetFlightComponent();
		UCautionWarningComponent* CW = C->GetCautionWarningComponent();
		const FSpacecraftTelemetry& Tel = C->GetTelemetryComponent()->GetTelemetry();
		auto Next = [&X]() { ++X.Stage; X.T = 0.f; };
		auto Exec = [W](const TCHAR* Cmd) { GEngine->Exec(W, Cmd); };

		switch (X.Stage)
		{
		case 0:
			StaticChecks(X);
			Exec(TEXT("a9.Hikaye 0"));
			C->GetFailureDirector()->SetDifficulty(EA9Difficulty::Training);
			Exec(TEXT("a9.Inis 900 -10"));
			Sys->SetResourceLevels(1000.f, 150.f, 14.f, 9000.f);
			C->SetThrottleLever(0.25f);
			Next();
			break;

		case 1:   // yerlesme
			if (X.T > 2.5f)
			{
				X.P0 = X.LastP = C->GetActorLocation();
				X.Alt0 = Tel.RadarAltitude;
				X.Fuel0 = Sys->GetState().MainFuelKg; X.Bat0 = Sys->GetState().BatteryFraction; X.O20 = Sys->GetState().O2TankFraction;
				Next();
			}
			break;

		case 2:   // 6 sn ucus: konumdan turetilen hizlarla telemetri karsilastirmasi
		{
			C->SetThrottleLever(0.25f);
			const FVector P = C->GetActorLocation();
			if (Dt > 0.001f && X.N > 0)
			{
				const FVector V = (P - X.LastP) / (Dt * 100.f);
				X.VsErr += Tel.VerticalSpeed - V.Z;
				X.HsErr += Tel.HorizontalSpeed - FVector2D(V.X, V.Y).Size();
			}
			X.LastP = P; ++X.N;
			X.ThrottleSum += F->GetActualThrottle() * Dt; X.Elapsed += Dt;
			if (X.T > 6.f)
			{
				X.Near(TEXT("dusey hiz = d(konum)/dt (ort. hata m/s)"), X.VsErr / FMath::Max(X.N - 1, 1), 0.0, 0.3);
				X.Near(TEXT("yatay hiz = d(konum)/dt (ort. hata m/s)"), X.HsErr / FMath::Max(X.N - 1, 1), 0.0, 0.3);
				X.Check(TEXT("dusey hiz isareti: alcalirken eksi"), (P.Z < X.P0.Z) && (Tel.VerticalSpeed < 0.5f), FString::Printf(TEXT("%.2f m/s"), Tel.VerticalSpeed));
				X.Near(TEXT("radar irtifasi degisimi = konum degisimi (m)"), Tel.RadarAltitude - X.Alt0, (P.Z - X.P0.Z) * 0.01, 6.0);
				X.Check(TEXT("radar kilidi"), Tel.bRadarLock, FString::Printf(TEXT("%.1f m"), Tel.RadarAltitude));
				const FRotator R = C->GetActorRotation();
				X.Near(TEXT("pitch (derece)"), Tel.PitchDeg, R.Pitch, 0.3);
				X.Near(TEXT("roll (derece)"), FMath::Abs(Tel.RollDeg), FMath::Abs(R.Roll), 0.5);
				const float Burn = X.ThrottleSum * F->GetMaxMainThrustN() / (311.f * 9.80665f);
				X.Near(TEXT("yakit tuketimi = itki/(Isp g0) (kg)"), X.Fuel0 - Sys->GetState().MainFuelKg, Burn, FMath::Max(Burn * 0.08, 0.5));
				X.Check(TEXT("batarya azaliyor"), Sys->GetState().BatteryFraction < X.Bat0 && Sys->GetState().PowerDrawWatts > 0.f, FString::Printf(TEXT("%.0f W"), Sys->GetState().PowerDrawWatts));
				X.Check(TEXT("oksijen azaliyor (pompa acik)"), !Sys->GetState().bO2PumpRunning || Sys->GetState().O2TankFraction < X.O20, FString::Printf(TEXT("%%%.2f"), Sys->GetState().O2TankFraction * 100.f));
				{
					// Kabin havası: fan bir saat durunca karbondioksit yaklaşık 5 mmHg artar, üç saatte acil sınıra gelir; fan 40 dakikada temizler.
					const bool bPump = Sys->GetState().bO2PumpRunning;
					Sys->SetO2Recirc(false);
					for (int32 i = 0; i < 360; ++i) { Sys->AdvanceCabinAir(10.f); }
					const float C1 = Sys->GetState().CabinCO2, L1 = Sys->GetState().CabinO2Level;
					for (int32 i = 0; i < 720; ++i) { Sys->AdvanceCabinAir(10.f); }
					const float C3 = Sys->GetState().CabinCO2, L3 = Sys->GetState().CabinO2Level;
					Sys->SetO2Recirc(true);
					const bool bRuns = Sys->GetState().bO2PumpRunning;
					for (int32 i = 0; i < 240; ++i) { Sys->AdvanceCabinAir(10.f); }
					const float C4 = Sys->GetState().CabinCO2;
					Sys->SetO2Recirc(bPump);
					X.Check(TEXT("kabin havasi: CO2 once tehlikeli olur, fan temizler"), C1 > 5.f && C1 < 8.f && C3 > 14.f && C3 < 18.f && L1 > 0.95f && L3 < 0.65f && L3 > 0.4f && (!bRuns || C4 < 2.f),
						FString::Printf(TEXT("1 sa %.1f, 3 sa %.1f mmHg (kalite %.2f), fandan sonra %.1f, fan %d"), C1, C3, L3, C4, bRuns ? 1 : 0));
				}
				{
					// Aşırı yük: sağlam pompayla sigorta atmaz; bozuk yatakla atar; yük azaltılmadan açılırsa yine atar; pompa kapalıyken tutar.
					auto Run = [Sys](float Sec) { for (float t = 0.f; t < Sec && !Sys->IsBusTripped(1); t += 0.25f) { Sys->AdvancePower(0.25f); Sys->SetRadarEnabled(true); } };
					Sys->SetMainBusB(true); Sys->SetO2Recirc(true); Sys->SetEngineArmed(true);
					Run(120.f); const bool bHolds = !Sys->IsBusTripped(1); const float Full = Sys->GetState().BusBWatts;
					Sys->WearPump(3.f); Run(120.f); const bool bTrips = Sys->IsBusTripped(1) && Sys->WasOverload(); const float Over = Sys->GetState().BusBWatts;
					Sys->SetMainBusB(false); Sys->AdvancePower(2.f); Sys->SetMainBusB(true); Run(60.f); const bool bAgain = Sys->IsBusTripped(1);
					Sys->SetO2Recirc(false); Sys->SetMainBusB(false); Sys->AdvancePower(2.f); Sys->SetMainBusB(true); Run(120.f); const bool bShed = !Sys->IsBusTripped(1) && Sys->IsBusBPowered();
					Sys->SetO2Recirc(true); Sys->SetEngineArmed(false); Run(120.f); const bool bEither = !Sys->IsBusTripped(1) && Sys->GetState().PumpWatts > 500.f;
					Sys->SetEngineArmed(true); Sys->ResetBusTrips(); Sys->AdvancePower(0.1f);
					X.Check(TEXT("asiri yuk: sigorta yukten atar, yuk azalinca tutar"), bHolds && bTrips && bAgain && bShed && bEither, FString::Printf(TEXT("tam yuk %.0f W, bozuk %.0f W | %d %d %d %d %d"), Full, Over, bHolds, bTrips, bAgain, bShed, bEither));
				}
				X.Check(TEXT("govde isisi makul"), Sys->GetState().HullTempC > -150.f && Sys->GetState().HullTempC < 200.f, FString::Printf(TEXT("%.1f C"), Sys->GetState().HullTempC));
				Keys(GC, TEXT("RV16N60E"));
				Next();
			}
			break;
		}

		case 3:   // DSKY N60 + tum kadranlar
			if (X.T > 1.6f)
			{
				const FDSKYDisplay& D = GC->GetDisplay();
				X.Near(TEXT("DSKY N60 R2 dusey hiz (0.1 m/s)"), FCString::Atoi(*D.R2), Tel.VerticalSpeed * 10.f, 14.0);
				X.Near(TEXT("DSKY N60 R1 yatay hiz (0.1 m/s)"), FCString::Atoi(*D.R1), Tel.HorizontalSpeed * 10.f, 8.0);
				X.Near(TEXT("DSKY N60 R3 irtifa (m)"), FCString::Atoi(*D.R3), Tel.RadarAltitude, 30.0);
				int32 G = 0;
				for (TActorIterator<ACockpitGauge> It(W); It; ++It)
				{
					if (It->IsHidden()) { continue; }
					++G;
					const float Want = It->GetSourceValueClamped();
					const float Tol = FMath::Max(It->GetInputSpan() * 0.03f, 0.02f);
					X.Check(FString::Printf(TEXT("kadran %s"), *StaticEnum<ECockpitGaugeSource>()->GetNameStringByValue(static_cast<int64>(It->GetSource()))),
						FMath::Abs(It->GetDisplayedValue() - Want) <= Tol, FString::Printf(TEXT("ibre %.2f, kaynak %.2f, tolerans %.2f"), It->GetDisplayedValue(), Want, Tol));
				}
				X.Check(TEXT("gorunur kadran sayisi"), G > 0, FString::FromInt(G));
				Keys(GC, TEXT("V16N61E"));
				Next();
			}
			break;

		case 4:
			if (X.T > 1.4f)
			{
				X.Near(TEXT("DSKY N61 R1 yakit yuzdesi"), FCString::Atoi(*GC->GetDisplay().R1), Sys->GetState().MainFuelFraction * 100.f, 1.1);
				Keys(GC, TEXT("V37E64E"));
				X.Check(TEXT("DSKY V37E64E program degistirir"), GC->GetProgram() == 64, FString::FromInt(GC->GetProgram()));
				Keys(GC, TEXT("V99E"));
				X.Check(TEXT("DSKY gecersiz VERB -> OPR ERR"), GC->GetDisplay().bOperatorError, TEXT("V99E"));
				Keys(GC, TEXT("R"));
				X.Check(TEXT("DSKY RSET hatayi siler"), !GC->GetDisplay().bOperatorError, TEXT(""));
				GC->TriggerProgramAlarm(1202);
				X.Check(TEXT("1202 alarmi + MASTER ALARM"), GC->IsProgramAlarmActive() && CW->IsMasterAlarmActive(), TEXT(""));
				Keys(GC, TEXT("R"));
				CW->AcknowledgeMasterAlarm();
				X.Check(TEXT("RSET 1202'yi siler, MASTER ALARM susar"), !GC->IsProgramAlarmActive() && !CW->IsMasterAlarmActive(), TEXT(""));
				Sys->SetMainBusA(false);
				Next();
			}
			break;

		case 5:   // Bara A yok
			if (X.T > 1.5f)
			{
				X.Check(TEXT("Bara A kesik: DSKY kapali"), !GC->GetDisplay().bPowered, TEXT(""));
				X.Check(TEXT("Bara A kesik: radar kilidi yok"), !Tel.bRadarLock, TEXT(""));
				X.Check(TEXT("Bara A kesik: arka aydinlatma sifir"), Sys->GetState().BacklightLevel <= 0.f, FString::SanitizeFloat(Sys->GetState().BacklightLevel));
				Sys->SetMainBusA(true);
				Sys->SetBacklight(1.f);
				X.Near(TEXT("INSTRUMENT BACKLIGHT 1.0"), Sys->GetState().BacklightLevel, 1.0, 0.01);
				Sys->SetBacklight(0.6f);
				Sys->SetMainBusB(false);
				C->SetThrottleLever(0.6f);
				Next();
			}
			break;

		case 6:   // Bara B yok
			C->SetThrottleLever(0.6f);
			if (X.T > 1.5f)
			{
				X.Near(TEXT("Bara B kesik: motor durur"), F->GetActualThrottle(), 0.0, 0.02);
				X.Near(TEXT("Bara B kesik: RCS yetkisi yok"), Sys->GetState().RCSAuthority, 0.0, 0.01);
				Sys->SetMainBusB(true);
				Next();
			}
			break;

		case 7:
			C->SetThrottleLever(0.6f);
			if (X.T > 1.5f)
			{
				X.Check(TEXT("Bara B gelince motor calisir"), F->GetActualThrottle() > 0.3f, FString::SanitizeFloat(F->GetActualThrottle()));
				Exec(TEXT("a9.Inis 600 -5"));
				Sys->SetResourceLevels(30.f, 5.f, -1.f, 100.f);   // ayni anda uc uyari
				CW->AcknowledgeMasterAlarm();
				Next();
			}
			break;

		case 8:
			C->SetThrottleLever(1.f);
			if (X.T > 1.f && X.T - Dt <= 1.f)
			{
				const bool bFuel = CW->IsWarningActive(Aether9Warnings::LowFuel), bRcs = CW->IsWarningActive(Aether9Warnings::RCSPressLow), bBat = CW->IsWarningActive(Aether9Warnings::BatteryLow);
				X.Check(TEXT("es zamanli uyarilar: yakit + RCS + batarya"), bFuel && bRcs && bBat, FString::Printf(TEXT("%d %d %d"), bFuel, bRcs, bBat));
				CW->AcknowledgeMasterAlarm();
				X.Check(TEXT("MASTER ALARM susar, lambalar yanik kalir"), !CW->IsMasterAlarmActive() && CW->IsWarningActive(Aether9Warnings::LowFuel), TEXT(""));
			}
			if (X.T > 8.f)
			{
				X.Near(TEXT("yakit bitince tank sifir (kg)"), Sys->GetState().MainFuelKg, 0.0, 0.01);
				X.Near(TEXT("yakit bitince motor durur"), F->GetActualThrottle(), 0.0, 0.02);
				X.Check(TEXT("yakit sifirda degerler gecerli (NaN yok)"), FMath::IsFinite(Sys->GetState().FuelSecondsRemaining) && FMath::IsFinite(Tel.VerticalSpeed), TEXT(""));
				C->SetThrottleLever(0.f);
				Next();
			}
			break;

		case 9:   // salterler
		{
			Exec(TEXT("a9.Inis 900 -5"));
			Sys->SetResourceLevels(1200.f, 150.f, 14.f, 9000.f);
			int32 Ok = 0, All = 0; FString Bad;
			for (TActorIterator<ABaseCockpitSwitch> It(W); It; ++It)
			{
				if (It->IsHidden() || It->GetSwitchId().IsNone()) { continue; }
				++All;
				const int32 Before = It->GetPosition();
				It->SetPosition(Before > 0 ? 0 : 1, false, false);
				const bool bMoved = It->GetPosition() != Before;
				It->SetPosition(Before, false, false);
				if (bMoved && It->GetPosition() == Before) { ++Ok; } else { Bad += It->GetSwitchId().ToString() + TEXT(" "); }
			}
			X.Check(TEXT("salter ve tuslar konum degistirip geri doner"), All > 0 && Ok == All, FString::Printf(TEXT("%d / %d %s"), Ok, All, *Bad));
			X.Check(TEXT("INSTRUMENT BACKLIGHT kadrani kurulu"), [W]() { for (TActorIterator<ABaseCockpitSwitch> It(W); It; ++It) { if (It->GetSwitchId() == FName(TEXT("InstrumentBacklight")) && !It->IsHidden()) { return true; } } return false; }(), TEXT("Panel 5"));
			X.Check(TEXT("kolay mod varsayilan acik"), Aether9CVars::IsEasyMode(), TEXT("a9.Kolay"));
			{
				// Uzay saati: NASA Mars24 örneği, Ay günü, ışık süresi, uzun süre kayma.
				const double D0 = A9Orbit::DaysFromDate(2000, 1, 6);
				const A9Time::FMars M0 = A9Time::Mars(D0, 0.0, 0.0);
				X.Check(TEXT("saat: Mars24 ornegi (Ls, Mars saati)"), FMath::IsNearlyEqual(M0.Ls, 277.18758, 3.0e-4) && FMath::IsNearlyEqual(M0.Mtc, 23.99425, 3.0e-5) && FMath::IsNearlyEqual(M0.True, 23.6484, 3.0e-5), FString::Printf(TEXT("Ls %.5f saat %.5f"), M0.Ls, M0.Mtc));
				const double S0 = A9Orbit::DaysFromDate(2029, 3, 1), Up = A9Time::NextMoonSun(S0, A9Calendar::BaseLon, A9Calendar::BaseLat, true), Dn = A9Time::NextMoonSun(Up, A9Calendar::BaseLon, A9Calendar::BaseLat, false), Up2 = A9Time::NextMoonSun(Up + 1.0, A9Calendar::BaseLon, A9Calendar::BaseLat, true);
				X.Check(TEXT("saat: Ay gunu 29,3-29,8 gun, gunduz yarisi"), Up2 - Up > 29.2 && Up2 - Up < 29.9 && Dn - Up > 14.4 && Dn - Up < 15.1, FString::Printf(TEXT("%.2f gun, gunduz %.2f"), Up2 - Up, Dn - Up));
				const A9Time::FLink L = A9Time::EarthMars(A9Orbit::DaysFromDate(2021, 10, 8));
				X.Check(TEXT("saat: 2021 kavusumunda Mars baglantisi kesik, 21,9 dakika"), L.bBlocked && FMath::IsNearlyEqual(L.OneWay / 60.0, 21.86, 0.1), FString::Printf(TEXT("%.1f dk %.2f derece"), L.OneWay / 60.0, L.SunAngle));
				FA9BaseRecord Long;
				Long.Hours = 70000.0;   // sekiz yıl sonra bile kare kare adım kaybolmaz
				for (int32 i = 0; i < 36000; ++i) { Long.Hours += 1.0 / 3600.0; }
				X.Check(TEXT("saat: 8 yil sonra saniyelik adimlar kaybolmaz"), FMath::IsNearlyEqual(Long.Hours, 70010.0, 1.0e-3), FString::Printf(TEXT("%.5f"), Long.Hours));
				FA9BaseRecord Cal;
				A9Base::Init(Cal);
				const TArray<A9Calendar::FEvent> Ev = A9Calendar::Collect(Cal, true);
				bool bSorted = Ev.Num() >= 6;
				for (int32 i = 1; i < Ev.Num(); ++i) { bSorted = bSorted && Ev[i].Day >= Ev[i - 1].Day; }
				X.Check(TEXT("takvim: olaylar hesaplanir ve siralidir"), bSorted, FString::Printf(TEXT("%d olay"), Ev.Num()));
			}
			{
				// Kumanda: ölü bölge, eğri, tetik, Sony raporu, düğme adları.
				FA9StickTune T; T.Inner = 0.12f; T.Outer = 0.05f; T.Power = 1.5f;
				bool bRise = true; float Last = -1.f;
				for (int32 i = 0; i <= 100; ++i) { const float V = A9Gamepad::Shape(FVector2f(i * 0.01f, 0.f), T).X; bRise = bRise && V >= Last - 1.0e-6f && V < 1.00001f; Last = V; }
				const FVector2f Diag = A9Gamepad::Shape(FVector2f(0.4f, 0.4f), T);
				X.Check(TEXT("kumanda: olu bolge icinde sifir, disinda sicramasiz artar, uste tam"), A9Gamepad::Shape(FVector2f(0.08f, 0.08f), T).IsZero() && A9Gamepad::Shape(FVector2f(0.125f, 0.f), T).X < 0.01f && bRise && FMath::IsNearlyEqual(Last, 1.f), FString::Printf(TEXT("%.3f"), Last));
				X.Check(TEXT("kumanda: capraz yon korunur"), FMath::IsNearlyEqual(Diag.X, Diag.Y, 1.0e-4f) && Diag.X > 0.05f, FString::Printf(TEXT("%.3f %.3f"), Diag.X, Diag.Y));
				T.Center = FVector2f(0.18f, -0.05f); T.bInvertY = true;
				X.Check(TEXT("kumanda: kayan cubuk ortalaninca durur, ters bakis calisir"), A9Gamepad::Shape(FVector2f(0.18f, -0.05f), T).IsZero() && A9Gamepad::Shape(FVector2f(0.18f, 0.7f), T).Y < -0.3f, TEXT(""));
				{
					// Bakış: dört ayar da yalnız kendi eksenini çevirir; büyüklük ve ölü bölge değişmez.
					bool bAll = true; FString Seen;
					const FVector2f In(0.6f, 0.45f);
					FA9StickTune N; const FVector2f Base = A9Gamepad::Shape(In, N);
					for (int32 i = 0; i < 4; ++i)
					{
						FA9StickTune Q; Q.bInvertX = (i & 1) != 0; Q.bInvertY = (i & 2) != 0;
						const FVector2f V = A9Gamepad::Shape(In, Q);
						bAll &= FMath::IsNearlyEqual(V.X, Base.X * (i & 1 ? -1.f : 1.f), 1.0e-5f) && FMath::IsNearlyEqual(V.Y, Base.Y * (i & 2 ? -1.f : 1.f), 1.0e-5f) && A9Gamepad::Shape(FVector2f(0.08f, 0.f), Q).IsZero();
						Seen += FString::Printf(TEXT("%.2f %.2f  "), V.X, V.Y);
					}
					X.Check(TEXT("kumanda: ters X ve ters Y birbirinden bagimsiz"), bAll && Base.X > 0.1f && Base.Y > 0.1f, Seen);
				}
				{
					// Yana itişte küçük dikey kaçak görüşü kaydırmaz; çapraz ve düz itiş değişmez; geçiş sıçramasızdır.
					FA9StickTune K; K.Cross = 0.24f; FA9StickTune Plain;
					const FVector2f Side = A9Gamepad::Shape(FVector2f(0.8f, 0.17f), K), Up = A9Gamepad::Shape(FVector2f(-0.12f, 0.8f), K), Dia = A9Gamepad::Shape(FVector2f(0.6f, 0.6f), K), Dia0 = A9Gamepad::Shape(FVector2f(0.6f, 0.6f), Plain);
					float Jump = 0.f, Was = 0.f;
					for (int32 i = 0; i <= 200; ++i) { const float Y = A9Gamepad::Shape(FVector2f(0.8f, i * 0.004f), K).Y; Jump = FMath::Max(Jump, FMath::Abs(Y - Was)); Was = Y; }
					X.Check(TEXT("kumanda: yana bakarken gorus dikey kaymaz"), Side.Y == 0.f && Side.X > 0.5f && Up.X == 0.f && Up.Y > 0.5f && (Dia - Dia0).Size() < 1.0e-3f && Jump < 0.02f, FString::Printf(TEXT("yan %.2f %.3f, yukari %.3f %.2f, sicrama %.3f"), Side.X, Side.Y, Up.X, Up.Y, Jump));
				}
				X.Check(TEXT("kumanda: tetik basi ve sonu"), A9Gamepad::ShapeTrigger(0.03f, 0.04f, 0.95f) == 0.f && A9Gamepad::ShapeTrigger(0.96f, 0.04f, 0.95f) == 1.f, TEXT(""));
				uint8 R[78] = {}; FA9SonyState S;
				R[0] = 1; R[1] = 255; R[2] = 0; R[3] = 128; R[4] = 128; R[5] = 0; R[6] = 255; R[8] = 0x20 | 2; R[9] = 0x20;   // DualSense USB: sağ ileri, R2, çarpı, sağ yön, Options
				const bool bUsb = A9Gamepad::ParseSony(R, 64, 0x0CE6, S) && S.Axis[0] > 0.99f && S.Axis[1] > 0.99f && S.Axis[5] == 1.f && S.Axis[4] == 0.f
					&& S.Buttons == ((1u << A9Gamepad::FaceDown) | (1u << A9Gamepad::DRight) | (1u << A9Gamepad::Options) | (1u << A9Gamepad::R2));
				FMemory::Memzero(R); R[0] = 1; R[1] = R[2] = R[3] = R[4] = 128; R[5] = 0x80 | 8; R[6] = 0x01; R[8] = 255;   // DualShock 4: üçgen, L1, L2
				const bool bFour = A9Gamepad::ParseSony(R, 64, 0x09CC, S) && S.Axis[4] == 1.f && S.Buttons == ((1u << A9Gamepad::FaceUp) | (1u << A9Gamepad::L1) | (1u << A9Gamepad::L2));
				X.Check(TEXT("kumanda: DualSense ve DualShock 4 raporu cozulur (yapay veri)"), bUsb && bFour && !A9Gamepad::ParseSony(R, 4, 0x09CC, S), FString::Printf(TEXT("%d %d"), bUsb, bFour));
				const FString Foot = TEXT("Up / Down: choose      E or Enter: open      Q or Backspace: back      B: close");
				const FString Xb = A9Gamepad::PromptAs(Foot, true, false), Ps = A9Gamepad::PromptAs(Foot, true, true);
				X.Check(TEXT("kumanda: ekrandaki tus adlari kumandaya cevrilir"), Xb == TEXT("D-pad: choose      A: open      B: back      D-pad left: close") && Ps == TEXT("D-pad: choose      Cross: open      Circle: back      D-pad left: close") && A9Gamepad::PromptAs(Foot, false, true) == Foot, Xb + TEXT(" | ") + Ps);
				X.Check(TEXT("kumanda: cumledeki A harfi dugme sayilmaz"), A9Gamepad::PromptAs(TEXT("E: next place. A place can be used"), true, true) == TEXT("Cross: next place. A place can be used"), A9Gamepad::PromptAs(TEXT("E: next place. A place can be used"), true, true));
			}
			{
				// Gerileme testi: tek golge kademesi / kapali golge = gunes govdeden sizar, kokpit bembeyaz olur (v7-v10 hatasi).
				const IConsoleVariable* Kademe = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.CSM.MaxCascades"));
				const IConsoleVariable* Golge = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ShadowQuality"));
				const int32 K = Kademe ? Kademe->GetInt() : 0;
				const int32 G = Golge ? Golge->GetInt() : 0;
				X.Check(TEXT("gunes golgesi kokpiti ortecek duzeyde (kademe >= 3, golge acik)"), K >= 3 && G > 0, FString::Printf(TEXT("kademe %d, r.ShadowQuality %d"), K, G));
			}
			if (UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>())
			{
				// Grafik düzeyleri: hiçbiri gölgeyi kapatmamalı, üç adımda başa dönmeli.
				const FString First = Menu->GetQualityLabel(); FString Seen; bool bShadow = true;
				const IConsoleVariable* Kademe = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.CSM.MaxCascades"));
				const IConsoleVariable* Golge = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ShadowQuality"));
				for (int32 i = 0; i < 4; ++i)
				{
					Menu->CycleQuality(+1); Seen += Menu->GetQualityLabel() + TEXT(" ");
					bShadow = bShadow && Kademe && Golge && Kademe->GetInt() >= 3 && Golge->GetInt() > 0;
				}
				X.Check(TEXT("grafik duzeyleri: Low/Medium/High/Ultra doner, golge hep acik"), bShadow && Seen.Contains(TEXT("Ultra")) && Menu->GetQualityLabel() == First && Seen.Contains(TEXT("Low")) && Seen.Contains(TEXT("Medium")) && Seen.Contains(TEXT("High")), Seen);
			}
			{
				const A9Upscale::EMode Before = A9Upscale::Wanted();
				const IConsoleVariable* Fi = IConsoleManager::Get().FindConsoleVariable(TEXT("r.FidelityFX.FI.Enabled"), false);
				const IConsoleVariable* Pct = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"));
				const IConsoleVariable* Met = IConsoleManager::Get().FindConsoleVariable(TEXT("r.AntiAliasingMethod"));
				bool bOk = Pct && Met; FString Said;
				for (A9Upscale::EMode M : { A9Upscale::EMode::FSR, A9Upscale::EMode::TSR, A9Upscale::EMode::TAA })
				{
					A9Upscale::SetWanted(M); A9Upscale::Apply(1);
					const A9Upscale::EMode Run = A9Upscale::Active();
					bOk &= Run == M || (M == A9Upscale::EMode::FSR && Run == A9Upscale::EMode::TAA && !A9Upscale::IsFsrAvailable());
					bOk &= FMath::IsNearlyEqual(Pct->GetFloat(), A9Upscale::PercentFor(Run, 1), 0.6f) && Met->GetInt() == (Run == A9Upscale::EMode::TSR ? 4 : 2);
					bOk &= !Fi || Fi->GetInt() == 0;
					Said += FString::Printf(TEXT("%s -> %s %%%.0f; "), A9Upscale::Name(M), A9Upscale::Name(Run), Pct->GetFloat());
				}
				A9Upscale::SetWanted(Before); A9Upscale::Apply(1);
				X.Check(TEXT("goruntu buyutme: FSR, TSR, TAA; geri donus; kare uretimi kapali"), bOk, Said);
			}
			{
				int32 Var = 0, Toplam = 0; FString Eksik;
				for (const TCHAR* L : { TEXT("OrbitGo"), TEXT("OrbitHalf"), TEXT("P63"), TEXT("Fast"), TEXT("Slow"), TEXT("Alarm"), TEXT("P64"), TEXT("P66"), TEXT("Drift"), TEXT("Alt100"), TEXT("Alt50"), TEXT("Alt20"), TEXT("Fuel60"), TEXT("Fuel30"), TEXT("FuelOut"), TEXT("Contact"), TEXT("Soft"), TEXT("Hard"), TEXT("Crash"),
					TEXT("DH_Los"), TEXT("DH_Relay"), TEXT("DH_Link"), TEXT("DH_Beat"), TEXT("DH_Second"), TEXT("DH_Fix"), TEXT("DH_Source"), TEXT("DH_Core"), TEXT("DH_Pack"), TEXT("DH_Leave"), TEXT("DH_Earthrise"), TEXT("IS_Go"), TEXT("IS_Range"), TEXT("IS_Docked"), TEXT("IS_Welcome"), TEXT("IS_Pump"), TEXT("IS_Full"), TEXT("IS_Stowed"), TEXT("IS_Grown"), TEXT("IS_EarthCrew"), TEXT("IS_Undock"), TEXT("MB_Order"), TEXT("MB_Cargo"), TEXT("MB_Down"), TEXT("MB_Lost"), TEXT("MB_Robots"), TEXT("MB_Staked"), TEXT("MB_Shell"), TEXT("MB_Works"), TEXT("MB_Leak"), TEXT("MB_Phase1"), TEXT("MB_Phase2"), TEXT("MB_Phase3"), TEXT("EX_QuietGround"), TEXT("EX_QuietCrew"), TEXT("EX_RoverOut"), TEXT("EX_OldSite"), TEXT("EX_FindScout"), TEXT("EX_FindZarya"), TEXT("EX_FindMirror"), TEXT("EX_FindQuake"), TEXT("EX_FindWreck"), TEXT("EX_FindRover"), TEXT("EX_FindPlaque"), TEXT("EX_Welcome"), TEXT("EX_PreCrew"), TEXT("EX_Checks"), TEXT("EX_Count"), TEXT("EX_Tower"), TEXT("EX_MaxQ"), TEXT("EX_Stage1"), TEXT("EX_StageCrew"), TEXT("EX_Stage2"), TEXT("EX_Pitch"), TEXT("EX_Orbit"), TEXT("EX_OrbitCrew"), TEXT("EX_TliGo"), TEXT("EX_TliBurn"), TEXT("EX_TliCut"), TEXT("EX_BusTrip"), TEXT("EX_BusOk"), TEXT("EX_BusGround"), TEXT("EX_Mcc"), TEXT("EX_MccOk"), TEXT("EX_LoiGo"), TEXT("EX_LoiCrew"), TEXT("EX_LoiOk"), TEXT("EX_Undock"), TEXT("EX_Eva"), TEXT("EX_EvaCrew"), TEXT("EX_Sample"), TEXT("EX_Station"), TEXT("EX_Seismo"), TEXT("EX_Flag"), TEXT("EX_Inspect"), TEXT("EX_Oxygen"), TEXT("EX_OxygenLow"), TEXT("EX_EvaDone"), TEXT("EX_AscentGo"), TEXT("EX_AscentCrew"), TEXT("EX_AscentOk"), TEXT("EX_Range"), TEXT("EX_Fast"), TEXT("EX_Docked"), TEXT("EX_TeiGo"), TEXT("EX_TeiOk"), TEXT("EX_Vent"), TEXT("EX_VentOk"), TEXT("EX_CommCrew"), TEXT("EX_CommOk"), TEXT("EX_Lost"),
					TEXT("ER_Coast"), TEXT("ER_Sep"), TEXT("ER_SepCrew"), TEXT("ER_Align"), TEXT("ER_Interface"), TEXT("ER_Blackout"), TEXT("ER_Reacquire"), TEXT("ER_ReadCrew"), TEXT("ER_HighG"), TEXT("ER_Skip"), TEXT("ER_Drogue"), TEXT("ER_DrogueCall"), TEXT("ER_Mains"), TEXT("ER_MainsCrew"), TEXT("ER_Ocean"), TEXT("ER_Splash"), TEXT("ER_Collar"), TEXT("ER_Heli"), TEXT("ER_Home"), TEXT("ER_Lost") })
				{
					++Toplam;
					const FString Yol = FString::Printf(TEXT("/Game/_Project/Audio/A9/Telsiz/SW_A9_T_%s.SW_A9_T_%s"), L, L);
					if (!UA9CaptionWidget::TextFor(L).IsEmpty() && LoadObject<UObject>(nullptr, *Yol, nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Var; } else { Eksik += FString(L) + TEXT(" "); }
				}
				{
					// Koddan adıyla yüklenen klasörler: pakete girmeyen varlık sessizce kaybolur (v26 ve v27'de mürettebatın bedenleri ve kokpit ışığı böyle eksikti).
					FString Lost; int32 Have = 0;
					static const TCHAR* const Must[] = { TEXT("/Game/Aether9/Crew/Meshes/SK_A9_01"), TEXT("/Game/Aether9/Crew/Meshes/SK_A9_02"), TEXT("/Game/Aether9/Crew/Meshes/SK_A9_03"), TEXT("/Game/Aether9/Crew/Materials/M_MH_Kumas"), TEXT("/Game/_Project/Cockpit/Isik/M_A9_KokpitIsik"),
						TEXT("/Game/Aether9/Expedition/Meshes/SM_EX_Arac_Kirik"), TEXT("/Game/Aether9/Moonbase/Materials/M_AL_Ekran"), TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Duman"), TEXT("/Game/Aether9/Itv/Audio/SW_A9_TB_1"), TEXT("/Game/Aether9/Crew/Textures/T_MH_Duz_N"), TEXT("/Engine/EngineResources/WhiteSquareTexture") };
					for (const TCHAR* N : Must) { if (FPackageName::DoesPackageExist(N)) { ++Have; } else { Lost += FString(N) + TEXT(" "); } }
					X.Check(TEXT("adiyla yuklenen varliklar oyunda var"), Lost.IsEmpty() && FPaths::FileExists(FPaths::ProjectContentDir() / TEXT("Data/A9_KokpitIsik.bin")), FString::Printf(TEXT("%d / %d %s"), Have, static_cast<int32>(UE_ARRAY_COUNT(Must)), *Lost));
				}
				X.Check(TEXT("her telsiz satirinin sesi ve altyazisi var"), Var == Toplam, FString::Printf(TEXT("%d / %d %s"), Var, Toplam, *Eksik));
				int32 M = 0;
				for (const TCHAR* A : { TEXT("T_A9_Menu_Ay"), TEXT("T_A9_Menu_Modul"), TEXT("T_A9_Menu_Yildiz"), TEXT("T_A9_Menu_Cubuk"), TEXT("M_A9_Menu_Crt") })
				{
					M += LoadObject<UObject>(nullptr, *FString::Printf(TEXT("/Game/_Project/UI/Menu/%s.%s"), A, A), nullptr, LOAD_NoWarn | LOAD_Quiet) ? 1 : 0;
				}
				const bool bFont = IFileManager::Get().FileExists(*(FPaths::ProjectContentDir() / TEXT("Slate/Fonts/Archivo-Regular.ttf")));
				X.Check(TEXT("menu varliklari ve fontu pakette"), M == 5 && bFont, FString::Printf(TEXT("varlik %d / 5, font %d"), M, bFont ? 1 : 0));
				int32 Tb = 0;
				for (const TCHAR* A : { TEXT("T_A9_Tablet"), TEXT("T_A9_Tablet_Cam") }) { Tb += LoadObject<UObject>(nullptr, *FString::Printf(TEXT("/Game/_Project/UI/Menu/%s.%s"), A, A), nullptr, LOAD_NoWarn | LOAD_Quiet) ? 1 : 0; }
				{
					using A9Type::KeyPictures;
					// Xbox işareti PlayStation'da, PlayStation işareti Xbox'ta bulunmamalı.
					const bool bApart = KeyPictures(TEXT("Cross"), true, false) == 0 && KeyPictures(TEXT("LB"), true, true) == 0 && KeyPictures(TEXT("Triangle"), false, false) == 0;
					const bool bFound = KeyPictures(TEXT("A"), true, false) == 1 && KeyPictures(TEXT("Cross"), true, true) == 1 && KeyPictures(TEXT("E"), false, false) == 1 && KeyPictures(TEXT("W A S D"), false, false) == 4 && KeyPictures(TEXT("LT / RT"), true, false) == 2 && KeyPictures(TEXT("N"), false, false) == 0;
					X.Check(TEXT("tus isaretleri: uc aygit, karismiyor"), A9Type::KeyAtlas() && bApart && bFound, FString::Printf(TEXT("atlas %d, ayri %d, bulundu %d"), A9Type::KeyAtlas() ? 1 : 0, bApart ? 1 : 0, bFound ? 1 : 0));
				}
				X.Check(TEXT("gorev tableti ve levha yazisi pakette"), Tb == 2 && A9Type::Ready() && FA9Pen::KeyOnly(TEXT("E: Go in      Q: Leave")) == TEXT("E:") && FA9Pen::KeyOnly(TEXT("No key here")).IsEmpty(), FString::Printf(TEXT("doku %d / 2, yazi %d"), Tb, A9Type::Ready() ? 1 : 0));
			}
			{
				// Görev programı: puan kuralları ve liste tutarlılığı
				FA9FlightLogEntry E; E.Verdict = 1; E.VerticalSpeed = -0.8f; E.HorizontalSpeed = 0.1f; E.TiltDeg = 1.f; E.bAssisted = false;
				X.Check(TEXT("puan: yardimsiz yumusak inis = Exceptional"), UA9MissionProgram::GradeOf(UA9MissionProgram::ScoreLanding(E, -1.f)) == 3, TEXT(""));
				E.bAssisted = true;
				X.Check(TEXT("puan: yardimli inis en fazla Skilled"), UA9MissionProgram::GradeOf(UA9MissionProgram::ScoreLanding(E, -1.f)) == 2, TEXT(""));
				X.Check(TEXT("puan: isaretten 60 m uzak = basarisiz"), UA9MissionProgram::GradeOf(UA9MissionProgram::ScoreLanding(E, 60.f)) == 0, TEXT(""));
				E.Verdict = 3;
				X.Check(TEXT("puan: kaza = 0"), UA9MissionProgram::GradeOf(UA9MissionProgram::ScoreLanding(E, -1.f)) == 0, TEXT(""));
				{
					// Tam sefer: yörünge benzetimi uçtan uca, kayıt ve varlıklar
					using FSim = FA9TrajectorySimulation;
					FSim T; T.ResetOnPad(); T.Throttle = 1.0; double PeakG = 0.0;
					while (T.Time < 900.0 && !T.bImpact)
					{
						if (T.Prop <= 0.0) { if (T.Stage >= 2) { break; } T.DropStage(); T.Throttle = 1.0; }
						if (T.Stage == 2 && T.EarthOrbit().HorizontalSpeed >= FMath::Sqrt(FSim::EarthMu / T.P.Len())) { break; }
						T.Pitch = T.LaunchGuidance(); T.Advance(0.1); PeakG = FMath::Max(PeakG, T.GLoad);
					}
					T.Throttle = 0.0;
					const FA9Orbit O = T.EarthOrbit();
					X.Check(TEXT("sefer: kalkis 170-210 km yorungeye varir, 6 g altinda"), O.PeriapsisM > 170000.0 && O.ApoapsisM < 210000.0 && PeakG < 6.0, FString::Printf(TEXT("%.0f x %.0f km, %.1f g, %.0f s"), O.PeriapsisM / 1000.0, O.ApoapsisM / 1000.0, PeakG, T.Time));
					T.Advance(1500.0);
					const bool bAim = T.AimMoon(FSim::LunarOrbitM);
					T.bPitchFromVelocity = true; T.Pitch = 0.0; T.Throttle = 1.0;
					while (T.Throttle > 0.0 && T.EarthOrbit().bClosed && T.EarthOrbit().ApoapsisM < 5.6e8) { T.Advance(0.25); }
					T.Throttle = 0.0; T.DropStage(); T.Advance(20.0 * 3600.0);
					double Lo = -20.0, Hi = 20.0;
					for (int32 i = 0; i < 34; ++i) { const double M = 0.5 * (Lo + Hi); FSim Q = T; Q.Impulse(Q.V, M); (Q.PredictMoon().PeriluneM > FSim::LunarOrbitM ? Hi : Lo) = M; }
					T.Impulse(T.V, Lo);
					const FA9Prediction Pm = T.PredictMoon();
					T.Advance(Pm.PeriluneTime - 190.0);
					T.bMoonRetro = true; T.Throttle = 1.0;
					while (T.Throttle > 0.0 && !T.bImpact) { const FA9Orbit M = T.MoonOrbit(); if (M.HorizontalSpeed <= FMath::Sqrt(FSim::MoonMu / (FSim::MoonR + M.AltitudeM))) { break; } T.Pitch = T.InsertionGuidance(); T.Advance(0.25); }
					T.Throttle = 0.0; T.bMoonRetro = false;
					const FA9Orbit Mo = T.MoonOrbit();
					X.Check(TEXT("sefer: Ay'a varir ve yorungeye girer"), bAim && Mo.bClosed && Mo.PeriapsisM > 90000.0 && Mo.ApoapsisM < 130000.0 && FMath::Abs(Lo) < 15.0, FString::Printf(TEXT("duzeltme %.1f m/s, %.0f x %.0f km, yakit %.0f kg"), Lo, Mo.PeriapsisM / 1000.0, Mo.ApoapsisM / 1000.0, T.Prop));
					FA9AscentSimulation A; A.Throttle = 1.0; while (!A.bCrashed && A.Prop > 0.0 && A.HorizontalSpeed < A.TargetSpeed) { A.Pitch = A.Guidance(); A.Advance(0.1); }
					FA9DockingSimulation D; double Dt_ = 0.0; while (!D.bDocked && !D.bCollision && Dt_ < 900.0) { double Fw, Rt, Up_; D.AutoInput(Fw, Rt, Up_); D.Advance(0.05, Fw, Rt, Up_); Dt_ += 0.05; }
					X.Check(TEXT("sefer: Ay'dan kalkis yorungeye varir, kenetlenme yumusak"), A.IsInOrbit() && D.bDocked && D.ContactSpeed < 0.45, FString::Printf(TEXT("%.1f km, %.2f m/s"), A.PeriluneM() / 1000.0, D.ContactSpeed));
					T.SetCruise(T.Prop, false); T.PlaceInLunarOrbit(FSim::LunarOrbitM, 0.0);
					double WaitS = 0.0, Dv = 0.0; const bool bPlan = T.PlanReturn(-6.5, WaitS, Dv);
					T.Advance(WaitS); T.bPitchFromVelocity = true; T.Pitch = 0.0; T.Throttle = 1.0;
					for (double Got = 0.0; Got < Dv && T.Throttle > 0.0;) { Got += T.Accel() * 0.1; T.Advance(0.1); }
					T.Throttle = 0.0;
					const FA9Prediction Pe = T.PredictEarth();
					X.Check(TEXT("sefer: eve donus yanmasi atmosfere ulasir, yakit yeter"), bPlan && T.Prop > 200.0 && Pe.EntryAngleDeg < -4.0 && Pe.EntryAngleDeg > -11.0, FString::Printf(TEXT("aci %.2f, kalan %.0f kg, %.0f saat"), Pe.EntryAngleDeg, T.Prop, Pe.EntryTime / 3600.0));
					{
						// v19: seyir odası eşyaları, mürettebat, göktaşı, kaplamalar pakete girdi mi?
						int32 V19Got = 0, V19All = 0; FString V19Missing;
						const TCHAR* const Assets[] = { TEXT("Aether9/Moonbase/Meshes/SM_MB_LOUNGE_Ic"), TEXT("Aether9/Moonbase/Meshes/SM_MB_LOUNGE_Esya"), TEXT("Aether9/Moonbase/Meshes/SM_LN_Fincan"), TEXT("Aether9/Moonbase/Meshes/SM_LN_Tas_king_white"), TEXT("Aether9/Moonbase/Meshes/SM_LN_Tas_pawn_black"),
							TEXT("Aether9/Moonbase/Audio/SW_LN_Seramik_1"), TEXT("Aether9/Moonbase/Audio/SW_LN_Tas_1"), TEXT("Aether9/Moonbase/Audio/SW_LN_Kavra"), TEXT("Aether9/Moonbase/Crew/Meshes/SM_MR_Govde"), TEXT("Aether9/Moonbase/Crew/Meshes/SM_MR_Kask"), TEXT("Aether9/Moonbase/Crew/Meshes/SM_MR_Bot"),
							TEXT("Aether9/Moonbase/Crew/Meshes/SM_MR_El"), TEXT("Aether9/Moonbase/Materials/MI_KP_Panel_Us"), TEXT("Aether9/Moonbase/Materials/MI_KP_Folyo_Us"), TEXT("Aether9/Expedition/Materials/M_EX_Goktasi"), TEXT("Aether9/Expedition/Audio/SW_EX_YerTitresimi"),
							TEXT("Aether9/Station/Meshes/SM_IS_Ibre"), TEXT("Aether9/Station/Meshes/SM_IS_Kol"), TEXT("Aether9/Station/Meshes/SM_IS_Lamba1") };
						for (const TCHAR* One : Assets) { ++V19All; const FString OnePath = FString::Printf(TEXT("/Game/%s.%s"), One, *FPaths::GetBaseFilename(One)); if (LoadObject<UObject>(nullptr, *OnePath, nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++V19Got; } else { V19Missing += FPaths::GetBaseFilename(One) + TEXT(" "); } }
						X.Check(TEXT("v19 varliklari pakette"), V19Got == V19All, FString::Printf(TEXT("%d / %d %s"), V19Got, V19All, *V19Missing));
						bool bLetters = A9Letters::All().Num() == 12;
						int32 Longest = 0;
						for (const FA9Letter& Post : A9Letters::All()) { const int32 Len = FString(Post.Body).Len(); Longest = FMath::Max(Longest, Len); bLetters = bLetters && Len > 200 && Len < 900 && Post.Arrived != nullptr; }
						X.Check(TEXT("mektuplar: on iki tane, tek sayfaya sigar"), bLetters, FString::Printf(TEXT("%d mektup, en uzun %d harf"), A9Letters::All().Num(), Longest));
					}
					FString SignText; const bool bSign = A9Semiotic::SelfTest(SignText);
					X.Check(TEXT("isaret dili: renk, sekil ve ses tek anlamli"), bSign, SignText);
					FString ToyText; const bool bToy = UA9CabinToys::SelfTest(ToyText);
					X.Check(TEXT("kokpit oyuncagi: ay saliniminin suresi, agirliksiz durus"), bToy, ToyText);
					FString MomentText; const bool bMoment = A9Moments::SelfTest(MomentText);
					X.Check(TEXT("onemli anlar: tek sira, tekrar yok, imzalar ust uste binmez, muzik cogunlukla susar"), bMoment, MomentText);
					FString ThemeText; const bool bTheme = A9World::SelfTest(ThemeText);
					X.Check(TEXT("dunya muzigi: yolda buyur, durunca susar, konusmada kisilir, kesif bir kez calar"), bTheme, ThemeText);
					FString MadeText; const bool bMade = A9Prod::SelfTest(MadeText);
					X.Check(TEXT("uretim makineleri: malzeme, elektrik, asinma, ariza, tamir"), bMade, MadeText);
					FString CrewText2; const bool bBots = A9Floor::RobotsTest(CrewText2);
					X.Check(TEXT("atolye robotlari: tasir, uyarir, bozulur, onarilir, elektriksiz durur"), bBots, CrewText2);
					FString FuseText; const bool bFuse = A9Floor::FuseTest(FuseText);
					X.Check(TEXT("sigorta: asiri yukte erir, yer degisir, tel makineyi yer"), bFuse, FuseText);
					FString CaveText; const bool bCave = A9CaveRules::SelfTest(CaveText);
					X.Check(TEXT("magara: ayna yasasi, leke, goze gucu"), bCave, CaveText);
					X.Check(TEXT("tablet geri sayimi: 430 = 4 dk 30 sn, 45 = 45 sn, bos = 0"), UA9TabletSubsystem::Parse(TEXT("430")) == 270 && UA9TabletSubsystem::Parse(TEXT("45")) == 45 && UA9TabletSubsystem::Parse(TEXT("")) == 0 && UA9TabletSubsystem::Parse(TEXT("9999")) == 5999, FString());
					FString EarText; const bool bEar = A9Ear::SelfTest(EarText);
					X.Check(TEXT("metalden dinleme: vurus asinmayla buyur, uzaklikla azalir"), bEar, EarText);
					FString AirText; const bool bAir = A9Floor::AirTest(AirText);
					X.Check(TEXT("hava kacagi: akis, kagit, yama, geri dolum"), bAir, AirText);
					FString RiseText; const bool bRise = A9Ascent::SelfTest(RiseText);
					X.Check(TEXT("Mars kalkis araci: ucus ITV-01'e yeter, eksik oksijenle yetmez, hazir olmadan inilmez"), bRise, RiseText);
					FString TouchText; const bool bTouch = UA9Touch::SelfTest(TouchText);
					X.Check(TEXT("dokunulan esya: her esyanin kutlesi ve sesi var, el hafifi hizli agiri yavas izler"), bTouch, TouchText);
					FString FluidText; const bool bFluid = FA9Slosh::SelfTest(FluidText);
					X.Check(TEXT("bardaktaki sivi: calkanti suresi Dunya ve Ay icin formule uyar, yan yatinca dokulur"), bFluid, FluidText);
					X.Check(TEXT("kart tanima: 4 GB Medium, tumlesik ve kucuk bellek Low, buyuk bellek Ultra"), A9Upscale::StepForMemory(4.0, false) == 1 && A9Upscale::StepForMemory(2.0, false) == 0 && A9Upscale::StepForMemory(16.0, true) == 0 && A9Upscale::StepForMemory(8.0, false) == 2 && A9Upscale::StepForMemory(16.0, false) == 3, A9Upscale::Describe());
					{
						IConsoleVariable* Ad = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.Uyarlanir"));
						const IConsoleVariable* Op = IConsoleManager::Get().FindConsoleVariable(TEXT("r.DynamicRes.OperationMode"));
						const int32 WasAd = Ad ? Ad->GetInt() : 0;
						if (Ad) { Ad->Set(1, ECVF_SetByConsole); A9Upscale::Refresh(); }
						const int32 On = Op ? Op->GetInt() : -1;
						if (Ad) { Ad->Set(0, ECVF_SetByConsole); A9Upscale::Refresh(); }
						const int32 Off = Op ? Op->GetInt() : -1;
						if (Ad) { Ad->Set(WasAd, ECVF_SetByConsole); A9Upscale::Refresh(); }
						X.Check(TEXT("uyarlanir cozunurluk acilir ve kapanir"), Off == 0 && (On == 2 || A9Upscale::Active() == A9Upscale::EMode::FSR), FString::Printf(TEXT("acik %d kapali %d"), On, Off));
					}
					FString SaveText; const bool bSave = A9Save::SelfTest(SaveText);
					X.Check(TEXT("kayit katmani: donen kopya, yarim yazma, bozuk dosya, silme, yeni surum"), bSave, SaveText);
					int32 Have = 0, Want = 0; FString Miss;
					for (const TCHAR* N : { TEXT("Expedition/Meshes/SM_EX_LM_Cikis"), TEXT("Expedition/Meshes/SM_EX_LM_Alt"), TEXT("Expedition/Meshes/SM_EX_Istasyon"), TEXT("Expedition/Meshes/SM_EX_Sismometre"), TEXT("Expedition/Meshes/SM_EX_Paket"), TEXT("Expedition/Meshes/SM_EX_Flama"),
						TEXT("Expedition/Meshes/SM_EX_Tas_1"), TEXT("Expedition/Meshes/SM_EX_Tas_5"), TEXT("Expedition/Meshes/SM_EX_AlevRoket"), TEXT("Expedition/Meshes/SM_EX_AlevVakum"), TEXT("Expedition/Materials/M_EX_Duman"), TEXT("Expedition/Materials/M_EX_Ayakizi"), TEXT("Expedition/Audio/SW_EX_Roket"), TEXT("Expedition/Audio/SW_EX_Atesleme"),
						TEXT("EarthSide/Meshes/SM_ED_Kademe1"), TEXT("EarthSide/Meshes/SM_ED_Kademe2"), TEXT("EarthSide/Meshes/SM_ED_Kademe3"), TEXT("EarthSide/Meshes/SM_ED_Gemi"), TEXT("EarthSide/Meshes/SM_ED_Kule"), TEXT("EarthSide/Meshes/SM_ED_Montaj"), TEXT("EarthSide/Meshes/SM_ED_Zemin"), TEXT("EarthSide/Meshes/SM_ED_Paletli"), TEXT("EarthSide/Meshes/SM_ED_Tanker") })
					{
						++Want; const FString Pth = FString(TEXT("/Game/Aether9/")) + N;
						if (LoadObject<UObject>(nullptr, *(Pth + TEXT(".") + FPaths::GetBaseFilename(Pth)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Have; } else { Miss += FString(N) + TEXT(" "); }
					}
					{
						FString DriveText; const bool bDriveOk = A9Drive::SelfTest(DriveText);
						X.Check(TEXT("Easy Drive: el degmeden iner, duz yeri bulur, birakinca durur"), bDriveOk, DriveText);
						FString MemoryText; const bool bMemory = A9LunarMemory::SelfTest(MemoryText);
						X.Check(TEXT("ay hafizasi: yaz, oku, bozuk yuvadan kurtul, iz paketleme"), bMemory, MemoryText);
						int32 Rd = 0, RdAll = 1, World = 0, WithTrack = 0;
						for (const FA9RadioStation& St : A9Radio::Stations())
						{
							if (St.Kind == EA9RadioKind::Live || St.Kind == EA9RadioKind::Files) { continue; }      // oyuncunun kendi listesi
							if (St.Kind == EA9RadioKind::World) { ++World; WithTrack += St.Tracks.Num(); }
							for (const FA9RadioTrack& Tr : St.Tracks) { ++RdAll; if (LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Radio/%s.%s"), Tr.Asset, Tr.Asset), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Rd; } }
						}
						if (LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Radio/SW_RD_Parazit.SW_RD_Parazit"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Rd; }
						X.Check(TEXT("dunya radyosu: yerel sesler pakette, izinsiz istasyon calinamaz"), Rd == RdAll && World == 10 && WithTrack == 0, FString::Printf(TEXT("ses %d / %d, kart %d"), Rd, RdAll, World));
						{ FString Rn, Ra, Rb; const bool bLine = A9Radio::ReadLine(TEXT(" My Radio | https://example.org/a.mp3 | news "), Rn, Ra, Rb) && Rn == TEXT("My Radio") && Ra == TEXT("https://example.org/a.mp3") && Rb == TEXT("news"); X.Check(TEXT("radyo listesi: satir okunur, aciklama ve bozuk adres alinmaz"), bLine && !A9Radio::ReadLine(TEXT("# a | http://b"), Rn, Ra, Rb) && !A9Radio::ReadLine(TEXT("a | file://c"), Rn, Ra, Rb) && !A9Radio::ReadLine(TEXT("a"), Rn, Ra, Rb), Rn); }
						FString HorizonText; const bool bHorizon = A9Horizon::SelfTest(HorizonText);
						X.Check(TEXT("Dark Horizon: on sart gercek kayittan okunur, eksikken kapali"), bHorizon, HorizonText);
						FString FarText; const bool bFarOk = A9FarSide::SelfTest(FarText);
						X.Check(TEXT("uzak yuz: Dunya batar, role baglar, uc sismometre kaynagi bulur, yuk siniri"), bFarOk, FarText);
						int32 Dh = 0, DhAll = 0; FString DhMiss;
						for (const TCHAR* N : { TEXT("Meshes/SM_DH_Role.SM_DH_Role"), TEXT("Meshes/SM_DH_Anten.SM_DH_Anten"), TEXT("Meshes/SM_DH_Canak.SM_DH_Canak"), TEXT("Meshes/SM_DH_Dipol.SM_DH_Dipol"), TEXT("Meshes/SM_DH_Sismo.SM_DH_Sismo"), TEXT("Meshes/SM_DH_Matkap.SM_DH_Matkap"),
							TEXT("Meshes/SM_DH_Siginak.SM_DH_Siginak"), TEXT("Meshes/SM_DH_Gunes.SM_DH_Gunes"), TEXT("Meshes/SM_DH_Sandik.SM_DH_Sandik"), TEXT("Meshes/SM_DH_Kaya_1.SM_DH_Kaya_1"), TEXT("Meshes/SM_DH_Kaya_2.SM_DH_Kaya_2"), TEXT("Meshes/SM_DH_Kaya_3.SM_DH_Kaya_3"),
							TEXT("Arazi/SM_A9_Ay_M_00/SM_A9_Ay_M_00/StaticMeshes/SM_A9_Ay_M_00.SM_A9_Ay_M_00"), TEXT("Arazi/SM_A9_Ay_H3_3/SM_A9_Ay_H3_3/StaticMeshes/SM_A9_Ay_H3_3.SM_A9_Ay_H3_3") })
						{
							++DhAll;
							if (LoadObject<UObject>(nullptr, *(FString(TEXT("/Game/Aether9/DarkHorizon/")) + N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Dh; } else { DhMiss += FString(N) + TEXT(" "); }
						}
						X.Check(TEXT("uzak yuz varliklari ve arazisi yuklu"), Dh == DhAll, FString::Printf(TEXT("%d / %d %s"), Dh, DhAll, *DhMiss));
						FString StationText; const bool bStation = A9Station::SelfTest(StationText);
						X.Check(TEXT("istasyon: yakit kutlesi korunur, dort ugrama, teslimat ve buyume"), bStation, StationText);
						int32 Is = 0, IsAll = 0; FString IsMiss;
						for (const TCHAR* N : { TEXT("Dis"), TEXT("KubbeDis"), TEXT("Tunel"), TEXT("Panel"), TEXT("Depo"), TEXT("KapakIc"), TEXT("KapakDis"), TEXT("Ic_Dugum"), TEXT("Ic_Kilit"), TEXT("Ic_Komuta"), TEXT("Ic_Yasam"), TEXT("Ic_Yakit"), TEXT("Ic_Kargo"), TEXT("Ic_Atolye"), TEXT("Ic_Kubbe"), TEXT("Esya_Komuta"), TEXT("Esya_Yasam"), TEXT("Esya_Yakit"), TEXT("Esya_Kargo"), TEXT("Esya_Atolye"), TEXT("Esya_Kubbe"), TEXT("Kasa1"), TEXT("Kasa2"), TEXT("Kasa3"), TEXT("Kasa4"), TEXT("Kasa5") })
						{
							++IsAll;
							if (LoadObject<UObject>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Station/Meshes/SM_IS_%s.SM_IS_%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Is; } else { IsMiss += FString(N) + TEXT(" "); }
						}
						for (const TCHAR* N : { TEXT("SW_IS_Hava"), TEXT("SW_IS_Pompa") }) { ++IsAll; if (LoadObject<UObject>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Station/Audio/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Is; } else { IsMiss += FString(N) + TEXT(" "); } }
						X.Check(TEXT("istasyon varliklari pakette"), Is == IsAll, FString::Printf(TEXT("%d / %d %s"), Is, IsAll, *IsMiss));
						FString OpsText; const bool bOpsOk = A9Ops::SelfTest(OpsText);
						X.Check(TEXT("gorev merkezi: sekiz gorev kazanilir, odul bir kez, kargo rotasi isler"), bOpsOk, OpsText);
						int32 OcGot = 0, OcAll = 0; FString OcMissing;
						for (const TCHAR* One : { TEXT("Meshes/SM_OC_Dis"), TEXT("Meshes/SM_OC_Ic"), TEXT("Meshes/SM_OC_Esya"), TEXT("Meshes/SM_OC_Asama2"), TEXT("Textures/T_OC_Isik"), TEXT("Textures/T_OC_Pano"), TEXT("Textures/T_OC_Etiket"), TEXT("Materials/M_OE_Ekran"), TEXT("Materials/M_OC_Pano"), TEXT("Audio/SW_OC_Ugultu"), TEXT("Audio/SW_OC_Yazici"), TEXT("Audio/SW_OC_Tus_1") })
						{
							++OcAll;
							const FString OnePath = FString(TEXT("/Game/Aether9/Operations/")) + One;
							if (LoadObject<UObject>(nullptr, *(OnePath + TEXT(".") + FPaths::GetBaseFilename(OnePath)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++OcGot; } else { OcMissing += FPaths::GetBaseFilename(OnePath) + TEXT(" "); }
						}
						X.Check(TEXT("gorev merkezi varliklari pakette"), OcGot == OcAll, FString::Printf(TEXT("%d / %d %s"), OcGot, OcAll, *OcMissing));
						int32 OcLive = 0;   // canlı yüzeyler: bilgisayar ekranı ve pano
						for (const TCHAR* LiveMesh : { TEXT("SM_OC_Ic"), TEXT("SM_OC_Esya") })
						{
							if (const UStaticMesh* LiveAsset = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Operations/Meshes/%s.%s"), LiveMesh, LiveMesh), nullptr, LOAD_NoWarn | LOAD_Quiet))
							{
								for (const FStaticMaterial& LiveSlot : LiveAsset->GetStaticMaterials()) { const FString LiveName = GetNameSafe(LiveSlot.MaterialInterface.Get()); OcLive += LiveName.Contains(TEXT("OE_Ekran")) || LiveName.Contains(TEXT("OC_Pano")) ? 1 : 0; }
							}
						}
						X.Check(TEXT("gorev merkezi: ekran ve pano malzemesi adiyla bulunur"), OcLive == 2, FString::Printf(TEXT("%d / 2"), OcLive));
						FString GeoText; const bool bGeoOk = A9Geo::SelfTest(GeoText);
						X.Check(TEXT("jeoloji: tarama, olcum, karot, laboratuvar ve dort gorev"), bGeoOk, GeoText);
						FString CareerText; const bool bCareerOk = A9Career::SelfTest(CareerText);
						X.Check(TEXT("kariyer: belgeler, madalyalar, armalar, sinavlar"), bCareerOk, CareerText);
						FString CrewText; const bool bCrewOk = A9Crew::SelfTest(CrewText);
						X.Check(TEXT("ekip merkezi: 24 aday, alti gorev, asil ve yedek, imza"), bCrewOk, CrewText);
						{
							// Nedene bağlı arızalar: sağlam radar kesmez, zayıfı önce gürültü yapar sonra keser ve soğuyunca döner; 1202 yalnız çalınan zaman + ek ekranla gelir.
							auto Heat = [](uint8 Weak, float& Noisy, float& Cut, float& Back) { A9Wear::FLander L; L.Weak = Weak; float Hull = 35.f; Noisy = Cut = Back = -1.f; for (float t = 0.f; t < 400.f; t += 0.1f) { Hull += (158.f - Hull) * (1.f - FMath::Exp(-0.1f / 240.f)); const A9Wear::ERadar R = A9Wear::StepRadar(L, 0.1f, true, Hull); if (Noisy < 0.f && R == A9Wear::ERadar::Noisy) { Noisy = t; } if (Cut < 0.f && R == A9Wear::ERadar::Cut) { Cut = t; } if (Cut > 0.f && Back < 0.f && R != A9Wear::ERadar::Cut) { Back = t; } } };
							float N0, C0, B0, N1, C1, B1;
							Heat(0, N0, C0, B0); Heat(A9Wear::RadarSet, N1, C1, B1);
							auto Alarm = [](uint8 Weak, bool bShow) { A9Wear::FLander L; L.Weak = Weak; int32 n = 0; for (float t = 0.f; t < 60.f; t += 0.1f) { n += A9Wear::StepComputer(L, 0.1f, A9Wear::ComputerLoad(L, 64, true, bShow)) ? 1 : 0; } return n; };
							const bool bLoad = Alarm(0, true) == 0 && Alarm(A9Wear::RadarLink, false) == 0 && Alarm(A9Wear::RadarLink, true) > 1;
							bool bTrip = true; float FanLo = 99.f, FanHi = 0.f;
							for (uint32 i = 0; i < 40; ++i) { const A9Wear::FTrip Leg = A9Wear::Trip(i); FanLo = FMath::Min(FanLo, Leg.FanHours); FanHi = FMath::Max(FanHi, Leg.FanHours); bTrip &= Leg.FanHours >= 5.f && Leg.FanHours + 1.f < Leg.DriftHours && Leg.DriftHours < 19.f && A9Wear::Trip(i).FanHours == Leg.FanHours; }
							X.Check(TEXT("arizalar nedene bagli: radar isisi, bilgisayar yuku, yolculuk asinmasi"), N0 < 0.f && C0 < 0.f && N1 > 20.f && C1 > N1 + 10.f && B1 > C1 && bLoad && bTrip && FanHi - FanLo > 3.f, FString::Printf(TEXT("radar gurultu %.0f s, kesme %.0f, donus %.0f | 1202 %d | fan %.1f-%.1f sa"), N1, C1, B1, bLoad ? 1 : 0, FanLo, FanHi));
						}
						FString GrowText; const bool bGrowOk = A9Crew::GrowthTest(GrowText);
						X.Check(TEXT("ekip gelisimi: kurs, usta, deneyim, tazelik, sertifika, yedek"), bGrowOk, GrowText);
						{
							const float Front = A9Sound::HeadShadow(FVector(1, 0, 0), FVector(3, 0.2, 0)), Side = A9Sound::HeadShadow(FVector(1, 0, 0), FVector(0, 1, 0)), Rear = A9Sound::HeadShadow(FVector(1, 0, 0), FVector(-1, 0, 0));
							int32 Waves = 0;
							for (const TCHAR* N : { TEXT("Vantilator"), TEXT("O2Pompa"), TEXT("Sogutma"), TEXT("Evirici"), TEXT("Jiro"), TEXT("Bilgisayar"), TEXT("Besleme"), TEXT("Role_1"), TEXT("Role_2"), TEXT("Role_3"), TEXT("Kesici"), TEXT("GucGitti") }) { Waves += LoadObject<UObject>(nullptr, *FString::Printf(TEXT("/Game/_Project/Audio/A9/Makine/SW_SS_%s.SW_SS_%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet) ? 1 : 0; }
							X.Check(TEXT("kokpit sesleri: on iki ses, arkadaki boguk"), Waves == 12 && Front > Side && Side > Rear && Rear > 3000.f, FString::Printf(TEXT("%d ses, on %.0f yan %.0f arka %.0f Hz"), Waves, Front, Side, Rear));
						}
						FString GymText; const bool bGymOk = A9Gym::SelfTest(GymText);
						X.Check(TEXT("spor odasi: direnc, bant, bisiklet, nabiz"), bGymOk, GymText);
						{ FString DarkText; const bool bDark = A9Shadow::SelfTest(DarkText); X.Check(TEXT("SHADOWLINE-14: isi, egim, durus ve role"), bDark, DarkText); }
						{ FString CasText; const bool bCas = A9Cascade::SelfTest(CasText); X.Check(TEXT("CASCADE-09: kacis, carpma ve surtunme"), bCas, CasText); }
						{ FString WatchText; const bool bWatch = A9Cascade::WatchTest(WatchText); X.Check(TEXT("CASCADE-09: kararlar ve sonuc"), bWatch, WatchText); }
						{ FString DeskText; const bool bDesk = A9Helios::DeskTest(DeskText); X.Check(TEXT("HELIOS-9: emirler ve sonuc"), bDesk, DeskText); }
						{ FString NivText; const bool bNiv = A9Comet::SelfTest(NivText); X.Check(TEXT("Kuyruklu yildiza konus"), bNiv, NivText); }
						{
							// Kokpit penceresinin iç camı ucuz malzemeye bağlı kalmalı: pahalısı RX 560X'te kare başına 2,9 ms (ProfileGPU, 25 Aralık 2026).
							const UMaterialInterface* Pane = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Cam.MI_A9_Ic_Cam"), nullptr, LOAD_NoWarn | LOAD_Quiet);
							const UMaterial* PaneBase = Pane ? Pane->GetMaterial() : nullptr;
							X.Check(TEXT("kokpit cami: ucuz malzeme bagli"), PaneBase && PaneBase->GetFName() == FName(TEXT("M_A9_Cam_Hafif")), PaneBase ? PaneBase->GetName() : FString(TEXT("cam yok")));
						}
						{ FString RockText; const bool bRockOk = A9Rock::SelfTest(RockText); X.Check(TEXT("A9-NEO-442: bak, tart, vur"), bRockOk, RockText); }
						{ FString SunText; const bool bSun = A9Helios::SelfTest(SunText); X.Check(TEXT("HELIOS-9: isinim, kalkan acisi ve tekerlekler"), bSun, SunText); }
						{ FString DefText; const bool bDef = A9Defense::SelfTest(DefText); X.Check(TEXT("gezegen savunmasi: DART ve Celyabinsk ile olculur"), bDef, DefText); }
						FString ShipText; const bool bShipOk = A9ShipTalk::SelfTest(ShipText);
						{ FString WatchText; const bool bWatch = UA9Watch::SelfTest(WatchText); X.Check(TEXT("nobetci: ayni hata bir kez, oyun olayi hata degil"), bWatch, WatchText); }
						{ FString VoiceText; const bool bVoice = A9CrewVoice::SelfTest(VoiceText); X.Check(TEXT("murettebat sesi: kayitli cumleler acilir"), bVoice, VoiceText); }
						{ const FString Gap = A9Base::WalkGaps(); X.Check(TEXT("yuruyus: butun alanlar birbirine bagli"), Gap.IsEmpty(), Gap.Left(900)); }
						X.Check(TEXT("geçen araba: Doppler yaklaşırken tiz, uzaklaşırken pes"), FMath::IsNearlyEqual(A9Base::Doppler(6.7), 1.01992, 0.0001) && FMath::IsNearlyEqual(A9Base::Doppler(-6.7), 0.98084, 0.0001) && A9Base::Doppler(0.0) == 1.0, FString::Printf(TEXT("%.5f / %.5f"), A9Base::Doppler(6.7), A9Base::Doppler(-6.7)));
						{ const FString Gap = A9Base::StuckRides(); X.Check(TEXT("arac: hepsi park yerinden kalkabilir"), Gap.IsEmpty(), Gap); }
						{ const FString Gap = A9Base::RouteGap(); X.Check(TEXT("yuruyus: yon oku minibuse goturur"), Gap.IsEmpty(), Gap); }
						{ const FString Gap = A9Base::ArmPathGap(); X.Check(TEXT("rampa: asansorden kapsulun kapagina yol acik"), Gap.IsEmpty(), Gap); }
						{ FString Hist; const bool bHist = A9Historic::SelfTest(Hist); X.Check(TEXT("tarihi ucuslar: 21 kisi, hepsi her yolda kurtulur; kaza hesabi belgeyle ayni"), bHist, Hist); }
						{ FString Cht; const bool bCht = A9Historic::SelfTestChute(Cht); X.Check(TEXT("Soyuz 1: parasut zinciri; gercek duzen belgedeki hizla iner, ucan her plan Komarov'u indirir"), bCht, Cht); }
						{ FString Fr; const bool bFr = A9Historic::SelfTestFire(Fr); X.Check(TEXT("Apollo 1: yangin egrisi belgedeki dort ana uyar; ucan her planda uc kisi cikar"), bFr, Fr); }
						{ FString GuideText; const bool bGuide = UA9PadGuide::SelfTest(GuideText); X.Check(TEXT("tus rehberi: her tusun Xbox ve PlayStation adi ve resmi var"), bGuide, GuideText); }
						{ FString TomText; const bool bTom = A9Tom::SelfTest(TomText); X.Check(TEXT("Thomas: her sozun sesi ve uc dilde altyazisi var"), bTom, TomText); }
						{ FString PairText; const bool bPairOk = A9StaffTalk::SelfTest(PairText); X.Check(TEXT("Kadro sohbeti: her sozun sesi ve uc dilde altyazisi var"), bPairOk, PairText); }
						X.Check(TEXT("gemi sohbeti: uc dil, kadro, hafiza, barisma, yineleme yok"), bShipOk, ShipText);
						FString DroneText; const bool bDroneOk = A9Drone::Test(DroneText);
						X.Check(TEXT("drone: Ay iticisi, Mars pervanesi, donus, telsiz, rota"), bDroneOk, DroneText);
						FString MarsText; const bool bMarsOk = A9MarsLanding::SelfTest(MarsText);
						X.Check(TEXT("Mars inisi: kilavuz, sapma, yakitsiz dusus, elle alcalma"), bMarsOk, MarsText);
						FString RoboText; const bool bRoboOk = A9MarsSite::SelfTest(RoboText);
						X.Check(TEXT("Mars robot sahasi: kazi, tasima, su, firtina, onarim"), bRoboOk, RoboText);
						FString SceneText;
						const bool bSceneOk = A9Auto::Scenarios(SceneText);
						X.Check(TEXT("otonomi senaryolari A-G"), bSceneOk, SceneText);
						FString BookText;
						const bool bBookOk = A9Books::SelfTest(BookText);
						X.Check(TEXT("kitaplik: sayfa dizme, metinler"), bBookOk, BookText);
						FString AutoText; const bool bAutoOk = A9Auto::SelfTest(AutoText);
						X.Check(TEXT("otonom us: komutsuz kurulus, 200 gun yasam, durdurma, sinir, iptal"), bAutoOk, AutoText);
						FString WayText; const bool bWayOk = A9TransitBook::SelfTest(WayText);
						X.Check(TEXT("ulasim agi: izin, ucret, saat, borcsuz kurtarma, Mars kapali"), bWayOk, WayText);
						{
							// Üs bisikleti: hız, viraj yatması, çukur (Tools/a9_bisiklet_test.cpp'nin kısası)
							auto Flat = [](double PX, double PY, int& K) { K = A9Bike::Asphalt; const double R = (PX - 60.0) * (PX - 60.0) + PY * PY; return A9Bike::Texture(K, PX, PY) - (R < 0.3 ? 0.05 : 0.0); };
							A9Bike::FState Bs; A9Bike::FInput Bi; Bi.Pedal = 1.0; double Worst = 0.0;
							for (int32 n = 0; n < 240 * 30; ++n) { Bs.Hit = 0.0; A9Bike::Step(Bs, Bi, 1.0 / 240.0, Flat); Worst = FMath::Max(Worst, Bs.Hit); }
							const double Fast = Bs.V, Upright = FMath::Abs(Bs.Lean); Bi.Turn = 0.6;
							for (int32 n = 0; n < 240 * 3; ++n) { A9Bike::Step(Bs, Bi, 1.0 / 240.0, Flat); }
							X.Check(TEXT("bisiklet: hiz, denge, viraj, darbe"), Fast > 5.0 && Fast < 7.0 && Upright < 0.12 && Bs.Lean > 0.10 && Bs.Lean < 0.45, FString::Printf(TEXT("%.1f km/s, virajda %.0f derece, en sert darbe %.0f m/s2"), Fast * 3.6, FMath::RadiansToDegrees(Bs.Lean), Worst));
						}
						FString TechText; const bool bTechOk = A9Tech::SelfTest(TechText);
						X.Check(TEXT("arastirma: agac, 1960 kapali, eski kayit acik, onay, deneme kusuru, ucus"), bTechOk, TechText);
						FString LabText; const bool bLabOk = A9Lab::SelfTest(LabText);
						X.Check(TEXT("laboratuvar: birimler, sureler, oksijen, dusme"), bLabOk, LabText);
						FString SubText; const bool bSubOk = A9Subs::SelfTest(SubText); X.Check(TEXT("altyazi: butun sozler, uc dil, dort boy"), bSubOk, SubText);
						FString HullText; const bool bHullOk = FA9SuitHull::SelfTest(HullText); X.Check(TEXT("elbise: cam kademeleri, kacak, yama, donus payi"), bHullOk, HullText);
						FString IceText; const bool bIceOk = FA9Garment::SelfTest(IceText); X.Check(TEXT("sogutma giysisi: akis, isi, dinlenme"), bIceOk, IceText);
						// 25 Aralık paketleri: tünel ve çarklı kapı; ölçüsü santimetredir, köşe rengi (ışık payı) taşınmıştır.
						for (const TPair<const TCHAR*, FVector>& Piece : { TPair<const TCHAR*, FVector>(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Tunel.SM_TN_Tunel"), FVector(9500, 5100, 732)), TPair<const TCHAR*, FVector>(TEXT("/Game/Aether9/Moonbase/Meshes/SM_HP_Kapi.SM_HP_Kapi"), FVector::ZeroVector), TPair<const TCHAR*, FVector>(TEXT("/Game/Aether9/EarthSide/Meshes/SM_KR_Koridor.SM_KR_Koridor"), FVector(1800, 320, 288)), TPair<const TCHAR*, FVector>(TEXT("/Game/Aether9/EarthSide/Meshes/SM_BR_Oda.SM_BR_Oda"), FVector::ZeroVector), TPair<const TCHAR*, FVector>(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Saha.SM_TN_Saha"), FVector(14120, 8864, 2033)) })
						{
							const UStaticMesh* PieceMesh = LoadObject<UStaticMesh>(nullptr, Piece.Key, nullptr, LOAD_NoWarn | LOAD_Quiet);
							const FVector PieceSize = PieceMesh ? PieceMesh->GetBoundingBox().GetSize() : FVector::ZeroVector;
							X.Check(TEXT("tesis parcasi: var ve olcusu dogru"), PieceMesh && (Piece.Value.IsZero() ? PieceSize.Z > 150.0 && PieceSize.Z < 320.0 : PieceSize.Equals(Piece.Value, 260.0)), PieceSize.ToCompactString());
						}
						FString FallText; const bool bFallOk = UA9Fall::SelfTest(FallText); X.Check(TEXT("dusme: sebep, kurtulma, kalkma"), bFallOk, FallText);
						FString EventText; const bool bEventOk = UAetherEventDirectorSubsystem::SelfTest(EventText); X.Check(TEXT("olaylar: tur, tempo, tohum"), bEventOk, EventText);
						FString TossWords; const bool bTossOk = AA9ItvOrbit::TossTest(TossWords); X.Check(TEXT("atilan esya: karar ve sozler"), bTossOk, TossWords);
						FString LifeText; const bool bLifeOk = AA9ItvOrbit::LifeTest(LifeText);
						X.Check(TEXT("gemi ekibi: nobet, ogun, uyku, meslek isleri"), bLifeOk, LifeText);
						FString HomeText; const bool bHomeOk = AA9BaseSite::HomeCheck(HomeText);
						X.Check(TEXT("us ekibi evde: vardiya, ogun, uyku, isler"), bHomeOk, HomeText);
						FString TalkText; const bool bTalkOk = A9Talk::SelfTest(TalkText);
						X.Check(TEXT("Houston: uc dilde sorular, gercek veri, hafiza"), bTalkOk, TalkText);
						FString LangText; const bool bLangOk = A9Language::SelfTest(LangText);
						X.Check(TEXT("dil: kurallar ve iki sozluk"), bLangOk, LangText);
						FString CodexText; const bool bCodexOk = A9Codex::SelfTest(CodexText);
						X.Check(TEXT("Codex: sayfalar, kosullar, baglar, cizimler"), bCodexOk, CodexText);
						FString HandText; const bool bHandOk = UA9HandSubsystem::SelfTest(HandText);
						X.Check(TEXT("eller: iskelet, ayna, tutuslar"), bHandOk, HandText);
						FString HealthText; const bool bHealthOk = A9Health::SelfTest(HealthText);
						X.Check(TEXT("saglik: kemik, kas, kondisyon, uyku, doz, firtina ve siginak"), bHealthOk, HealthText);
						FString YardText; const bool bYardOk = A9Yard::SelfTest(YardText);
						X.Check(TEXT("ITV-01: sekiz parca, yakit, denemeler, elle birlestirme"), bYardOk, YardText);
						FString WorksText; const bool bWorksOk = A9Works::SelfTest(WorksText);
						X.Check(TEXT("tesis: dort surec, kutle ve enerji dengesi, atolye"), bWorksOk, WorksText);
						FString BaseText; const bool bBase = A9Base::SelfTest(BaseText);
						X.Check(TEXT("us: uc evre bastan sona kurulur, kutle ve butce tutar"), bBase, BaseText);
						int32 Mb = 0, MbAll = 0; FString MbMiss;
						for (const TCHAR* N : { TEXT("HAB_Kabuk"), TEXT("HAB_Modul"), TEXT("SCI_Kabuk"), TEXT("SCI_Modul"), TEXT("POWER_Kabuk"), TEXT("POWER_Modul"), TEXT("ISRU_Kabuk"), TEXT("ISRU_Modul"), TEXT("GARAGE_Kabuk"), TEXT("GARAGE_Modul"), TEXT("COMMS_Kabuk"), TEXT("COMMS_Modul"), TEXT("MED_Kabuk"), TEXT("MED_Modul"), TEXT("GREEN_Kabuk"), TEXT("GREEN_Modul"), TEXT("STORAGE_Kabuk"), TEXT("STORAGE_Modul"), TEXT("LANDING_Kabuk"), TEXT("LANDING_Modul"),
							TEXT("Kapak"), TEXT("Yazici"), TEXT("Kol"), TEXT("Uc"), TEXT("Kazici"), TEXT("Tambur"), TEXT("Tasiyici"), TEXT("Kasa_S"), TEXT("Kasa_M"), TEXT("Kasa_L"), TEXT("Kargo_K"), TEXT("Kargo_O"), TEXT("Kargo_B"), TEXT("Gunes"), TEXT("Canak"), TEXT("Kazik"), TEXT("Yigin") })
						{
							++MbAll;
							if (LoadObject<UObject>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_MB_%s.SM_MB_%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Mb; } else { MbMiss += FString(N) + TEXT(" "); }
						}
						X.Check(TEXT("us varliklari pakette"), Mb == MbAll, FString::Printf(TEXT("%d / %d %s"), Mb, MbAll, *MbMiss));
						int32 Lm = 0; FString LmMiss;
						for (const TCHAR* N : { TEXT("Meshes/SM_EX_Arac_Govde"), TEXT("Meshes/SM_EX_Arac_Teker"), TEXT("Meshes/SM_EX_Sonda"), TEXT("Meshes/SM_EX_Verici"), TEXT("Meshes/SM_EX_Yansitici"), TEXT("Meshes/SM_EX_Kayitci"), TEXT("Meshes/SM_EX_Enkaz"), TEXT("Meshes/SM_EX_Plaket"),
							TEXT("Materials/M_EX_Tekerizi"), TEXT("Materials/M_EX_Supurme"), TEXT("Materials/M_EX_AracTozu"), TEXT("Audio/SW_EX_AracMotor"), TEXT("Audio/SW_EX_Bip"), TEXT("Audio/SW_EX_Kayit") })
						{
							const FString Pth = FString(TEXT("/Game/Aether9/Expedition/")) + N;
							if (LoadObject<UObject>(nullptr, *(Pth + TEXT(".") + FPaths::GetBaseFilename(Pth)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Lm; } else { LmMiss += FString(N) + TEXT(" "); }
						}
						X.Check(TEXT("yasayan ay varliklari pakette"), Lm == 14, FString::Printf(TEXT("%d / 14 %s"), Lm, *LmMiss));
					}
					X.Check(TEXT("sefer ve firlatma alani varliklari pakette"), Have == Want, FString::Printf(TEXT("%d / %d %s"), Have, Want, *Miss));
				}
				bool bIds = UA9MissionProgram::All().Num() == 27;
				for (int32 i = 0; i < UA9MissionProgram::All().Num(); ++i) { bIds = bIds && UA9MissionProgram::Find(UA9MissionProgram::All()[i].Id) == i; }
				X.Check(TEXT("gorev listesi: 26 gorev, kimlikler tekil"), bIds, TEXT(""));
				X.Check(TEXT("Dark Horizon hazir olmadan baslatilamaz, diger gorevler acik"), UA9MissionProgram::LockReason(UA9MissionProgram::Find(TEXT("DarkHorizon"))).IsEmpty() == (A9LunarMemory::Get().Horizon.bAuthorized && A9Horizon::IsPlayable()) && UA9MissionProgram::LockReason(UA9MissionProgram::Find(TEXT("Descent"))).IsEmpty(), UA9MissionProgram::LockReason(UA9MissionProgram::Find(TEXT("DarkHorizon"))));
				// Koridor meydan okumaları otomatik uçuşla kurtarılabilir olmalı; sınırın dışı olmamalı.
				auto Fate = [](double Angle) { FA9ReentrySimulation S; S.EntryAngleDeg = Angle; S.Reset(499000.0); for (int32 i = 0; i < 200000 && S.Fate == EA9ReentryFate::Flying; ++i) { S.Advance(0.05); if (S.AltitudeM < 7300.0) { S.DeployDrogue(); } if (S.AltitudeM < 3260.0) { S.DeployMains(); } } return S.Fate; };
				X.Check(TEXT("koridor: -7.3 ve -5.6 derece kurtarilabilir"), Fate(-7.3) == EA9ReentryFate::Splashed && Fate(-5.6) == EA9ReentryFate::Splashed, TEXT(""));
				X.Check(TEXT("koridor: -5.2 seker, -8.0 g siniri"), Fate(-5.2) == EA9ReentryFate::SkippedOut && Fate(-8.0) == EA9ReentryFate::Overload, TEXT(""));
				int32 V = 0;
				for (const TCHAR* A : { TEXT("SM_VE_KaskIci"), TEXT("SM_VE_Vizor"), TEXT("SM_VE_Isaret") }) { V += LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/VisualEvolution/Meshes/%s.%s"), A, A), nullptr, LOAD_NoWarn | LOAD_Quiet) ? 1 : 0; }
				X.Check(TEXT("kask ve isaret modelleri pakette"), V == 3, FString::Printf(TEXT("%d / 3"), V));
				V = 0;
				for (const TCHAR* A : { TEXT("SM_IM_KaskIci"), TEXT("SM_IM_Vizor"), TEXT("SM_IM_Kask_Kabuk"), TEXT("SM_IM_Kask_Vizor"), TEXT("SM_IM_Raf"), TEXT("SM_IM_KokpitEk") }) { V += LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Immersion/Meshes/%s.%s"), A, A), nullptr, LOAD_NoWarn | LOAD_Quiet) ? 1 : 0; }
				{
					const IConsoleVariable* Lag = IConsoleManager::Get().FindConsoleVariable(TEXT("p.AsyncInterpolationMultiplier"));
					X.Check(TEXT("fizik: ekran ara degeri 4 adim gerisinden (alcalmada takilma olmaz)"), Lag && Lag->GetFloat() >= 3.9f, FString::Printf(TEXT("%.1f"), Lag ? Lag->GetFloat() : -1.f));
					FVector GearPads[4];
					X.Check(TEXT("inis takimi: dort ayak tabani bulunur, taban payi 429 cm"), A9LandingGear::Pads(C, GearPads) == 4 && FMath::IsNearlyEqual(C->GetTelemetryComponent()->GetFootpadOffsetCm(), 429.0, 1.0), FString::Printf(TEXT("%.0f cm"), C->GetTelemetryComponent()->GetFootpadOffsetCm()));
				}
				X.Check(TEXT("yeni kask ve kokpit ek modelleri pakette"), V == 6, FString::Printf(TEXT("%d / 6"), V));
				X.Check(TEXT("gunes isini: pencereden girer, duvardan girmez"), UA9CabinSubsystem::RayThroughWindow(FVector(60, -40, 505), FVector(1, 0, 0)) && !UA9CabinSubsystem::RayThroughWindow(FVector(60, -40, 505), FVector(0, 1, 0)) && !UA9CabinSubsystem::RayThroughWindow(FVector(60, 0, 505), FVector(1, 0, 0)), TEXT(""));
				const bool bHelmet = UA9HelmetSubsystem::IsHelmetOn();
				UA9HelmetSubsystem::SetHelmetOn(!bHelmet); const bool bFlip = UA9HelmetSubsystem::IsHelmetOn() != bHelmet; UA9HelmetSubsystem::SetHelmetOn(bHelmet);
				X.Check(TEXT("kask acilip kapanir"), bFlip && UA9HelmetSubsystem::IsHelmetOn() == bHelmet, TEXT(""));

				// Seyrüsefer işareti: 1920x1080, 90 derece yatay görüş, kamera orijinde +X'e bakar.
				const TArray<FVector2D> Box = { FVector2D(96, 54), FVector2D(1824, 54), FVector2D(1824, 1026), FVector2D(96, 1026) };
				auto Mark = [&Box](const FVector& W, const FRotator& R) { return UA9NavigationSubsystem::Solve(W, FVector::ZeroVector, R.Quaternion(), 90.f, FVector2D(1920, 1080), Box); };
				const FRotator Fwd = FRotator::ZeroRotator;
				FA9MarkerSolution M = Mark(FVector(1000, 0, 0), Fwd);
				X.Check(TEXT("isaret: tam onde -> ekran ortasi"), M.bInside && M.Position.Equals(FVector2D(960, 540), 0.5), M.Position.ToString());
				M = Mark(FVector(1000, 500, 0), Fwd);
				X.Check(TEXT("isaret: sag onde -> x 1440"), M.bInside && M.Position.Equals(FVector2D(1440, 540), 0.5), M.Position.ToString());
				M = Mark(FVector(100, 1000, 0), Fwd);
				X.Check(TEXT("isaret: sagda kadraj disi -> sag kenar"), !M.bInside && FMath::IsNearlyEqual(M.Position.X, 1824.0, 1.0) && M.Direction.X > 0.99, M.Position.ToString());
				M = Mark(FVector(100, -1000, 0), Fwd);
				X.Check(TEXT("isaret: solda kadraj disi -> sol kenar"), !M.bInside && FMath::IsNearlyEqual(M.Position.X, 96.0, 1.0), M.Position.ToString());
				M = Mark(FVector(100, 0, 1000), Fwd);
				X.Check(TEXT("isaret: yukarida -> ust kenar"), !M.bInside && FMath::IsNearlyEqual(M.Position.Y, 54.0, 1.0), M.Position.ToString());
				M = Mark(FVector(100, 0, -1000), Fwd);
				X.Check(TEXT("isaret: asagida -> alt kenar"), !M.bInside && FMath::IsNearlyEqual(M.Position.Y, 1026.0, 1.0), M.Position.ToString());
				M = Mark(FVector(-1000, 300, 0), Fwd);
				X.Check(TEXT("isaret: arkada saga yakin -> sag kenar, ters donmez"), !M.bInFront && !M.bInside && M.Direction.X > 0.99, M.Position.ToString());
				M = Mark(FVector(0, 1000, 0), FRotator(0, 90, 0));
				X.Check(TEXT("isaret: kamera hedefe donunce ortada"), M.bInside && M.Position.Equals(FVector2D(960, 540), 0.5), M.Position.ToString());
				// 89 ve 91 derecede (kamera duzlemi) sicrama yok.
				const FA9MarkerSolution Ma = Mark(FRotator(0, 89, 0).RotateVector(FVector(1000, 0, 0)), Fwd), Mb = Mark(FRotator(0, 91, 0).RotateVector(FVector(1000, 0, 0)), Fwd);
				X.Check(TEXT("isaret: 90 derece gecisinde sicrama yok"), (Ma.Position - Mb.Position).Size() < 2.0, FString::Printf(TEXT("%.2f px"), (Ma.Position - Mb.Position).Size()));
				X.Check(TEXT("yon: -10 -> 350, 725 -> 5"), FMath::IsNearlyEqual(UA9NavigationSubsystem::NormalizeHeading(-10.f), 350.f, 0.01f) && FMath::IsNearlyEqual(UA9NavigationSubsystem::NormalizeHeading(725.f), 5.f, 0.01f), TEXT(""));
				const FVector2D Da = UA9NavigationSubsystem::ComputeDirector(FVector(0, 100, 0), FVector::ZeroVector, FQuat::Identity, 200.f, 8.f);
				X.Check(TEXT("direktor: hedef sagda -> saga yat"), Da.X > 2.0 && FMath::Abs(Da.Y) < 0.1, Da.ToString());
				const FVector2D Db = UA9NavigationSubsystem::ComputeDirector(FVector(0, 100, 0), FVector::ZeroVector, FRotator(0, 90, 0).Quaternion(), 200.f, 8.f);
				X.Check(TEXT("direktor: arac hedefe donukse -> ileri yat"), Db.Y > 2.0 && FMath::Abs(Db.X) < 0.1, Db.ToString());
				const FVector2D Dc = UA9NavigationSubsystem::ComputeDirector(FVector::ZeroVector, FVector(3, 0, 0), FQuat::Identity, 5.f, 1.f);
				X.Check(TEXT("direktor: ileri suruklenme -> geri yat"), Dc.Y < -2.0, Dc.ToString());
				{
					// İniş koridoru: director'a uyan araç işarete varır, yavaş iner, hiç yükselmez ve aracın yapamayacağı ivme istemez.
					const FVector From[] = { FVector(70, 0, -900), FVector(70, 30, -300), FVector(120, -60, -250), FVector(0, 0, -60) }, Going[] = { FVector(0, 0, -5), FVector(6, -3, -9), FVector(0, 0, -4), FVector(3, 0, -3) };
					double Miss = 0.0, Fast = 0.0, Push = 0.0; bool bDown = true;
					for (int32 i = 0; i < 4; ++i)
					{
						TArray<FVector> Way;
						const FVector End = UA9NavigationSubsystem::PredictPath(From[i], Going[i], Way);
						Miss = FMath::Max(Miss, FVector::Dist2D(Way.Last(), From[i])); Fast = FMath::Max(Fast, FMath::Max(-End.Z, FVector2D(End.X, End.Y).Size()));
						for (int32 j = 2; j < Way.Num(); ++j) { bDown &= Way[j].Z < Way[j - 1].Z; const FVector D = (Way[j] - Way[j - 1] * 2.0 + Way[j - 2]) * 4.0; Push = FMath::Max(Push, FVector2D(D.X, D.Y).Size()); }
					}
					X.Check(TEXT("koridor: isarete varir, yavas iner, 12 dereceden cok yatma istemez"), bDown && Miss < 6.0 && Fast < 2.6 && Push < 0.36, FString::Printf(TEXT("sapma %.1f m, hız %.2f m/s, ivme %.2f m/s2"), Miss, Fast, Push));
				}
				// ---- Açılış filmi ve filmler
				{
					const TArray<FA9PrologueLine>& Script = UA9PrologueDirector::Lines();
					bool bOrder = Script.Num() == 13;
					for (int32 i = 0; i < Script.Num(); ++i) { bOrder &= Script[i].End > Script[i].Start && (i == 0 || Script[i].Start > Script[i - 1].End) && Script[i].End < UA9PrologueDirector::TitleTime; }
					X.Check(TEXT("prolog: 13 anlatici satiri ust uste binmez"), bOrder, FString::FromInt(Script.Num()));
					bool bVoices = LoadObject<USoundBase>(nullptr, TEXT("/Game/_Project/Audio/A9/Prolog/SW_A9_PR_Muzik.SW_A9_PR_Muzik")) != nullptr;
					FString Late;
					for (int32 i = 0; i < Script.Num(); ++i)
					{
						const FString Id = FString::Printf(TEXT("SW_A9_PR_N%02d"), i + 1);
						const USoundBase* Take = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/_Project/Audio/A9/Prolog/%s.%s"), *Id, *Id));
						bVoices &= Take != nullptr;
						// Dosyada konuşmadan sonra 0.9 sn yankı kuyruğu vardır; altyazı süresi konuşmayla aynı olmalı
						if (Take && FMath::Abs(const_cast<USoundBase*>(Take)->GetDuration() - 0.9f - (Script[i].End - Script[i].Start)) > 0.08f) { Late += Id + TEXT(" "); }
					}
					X.Check(TEXT("prolog: muzik ve 13 ses paketli"), bVoices, TEXT(""));
					X.Check(TEXT("prolog: altyazi suresi sesle esit"), Late.IsEmpty(), Late);
					{ const TArray<FString> Air = A9Media::Check(); X.Check(TEXT("yayin: istasyonlar kadranda, o gun dolu, sesleri yerinde"), !Air.Num(), FString::Join(Air, TEXT(", "))); }
					{ const TArray<FString> Reel = A9Media::CheckTapes(); X.Check(TEXT("teyp: bes bant, zarfi sesiyle esit"), !Reel.Num(), FString::Join(Reel, TEXT(", "))); }
					{ const TArray<FString> News = A9Papers::Check(); X.Check(TEXT("gazete: bes sayi, uc dil, resim, model, tarih"), !News.Num(), FString::Join(News, TEXT(", "))); }
					{ const FString Echo = A9Acoustics::SelfTest(); X.Check(TEXT("ses: oda yankisi Sabine ile, boslukta yok"), Echo.IsEmpty(), Echo); }
					bool bClips = true, bFilms = true, bInRange = true;
					for (const FA9PrologueClip& Shot : UA9PrologueDirector::Clips()) { bInRange &= Shot.Offset + Shot.End - Shot.Start <= 10.6f && Shot.No >= 1 && Shot.No <= 9; }
					for (const FA9Film& Reel : UA9FilmSubsystem::All())
					{
						const FString Dir = FPaths::ProjectContentDir() / TEXT("Movies");
						bFilms &= IFileManager::Get().FileSize(*(Dir / UA9FilmSubsystem::FilmFile(Reel.No))) > 1000000;
						bClips &= IFileManager::Get().FileSize(*(Dir / UA9FilmSubsystem::ClipFile(Reel.No))) > 500000;
					}
					X.Check(TEXT("film: tum anlatimli filmler diskte"), bFilms, TEXT(""));
					X.Check(TEXT("film: tum sessiz klipler diskte"), bClips, TEXT(""));
					X.Check(TEXT("prolog: klip araliklari dosya icinde"), bInRange, TEXT(""));
					bool bBrief = true;
					for (const FA9MissionSpec& Spec : UA9MissionProgram::All()) { const int32 No = UA9FilmSubsystem::ForMission(Spec.Id); bBrief &= No >= 1 && No <= 9; }
					X.Check(TEXT("film: her gorevin brifing klibi var"), bBrief, TEXT(""));
				}
			}
			{
				// Tarih arşivi: veri tam, her kayıt COMING SOON, hiçbiri başlatılamaz, arama ve süzgeç doğru
				const FA9HistoricalArchive& Ar = FA9HistoricalArchive::Get();
				bool bSoon = true, bFields = true, bArt = true, bOrder = true, bLinked = true;
				TSet<FString> Ids, Used;
				for (int32 i = 0; i < Ar.Missions.Num(); ++i)
				{
					const FA9HistoricalMission& H = Ar.Missions[i];
					bSoon &= H.Status == EA9ArchiveStatus::ComingSoon && !H.CanLaunch();
					bFields &= !H.Name.IsEmpty() && !H.Country.IsEmpty() && !H.Agency.IsEmpty() && !H.Vehicle.IsEmpty() && !H.Craft.IsEmpty() && !H.Headline.IsEmpty() && !H.Objective.IsEmpty()
						&& !H.Significance.IsEmpty() && !H.Outcome.IsEmpty() && !H.Result.IsEmpty() && !H.ProgramTitle.IsEmpty() && H.Year >= 1957 && H.Year <= 2026 && H.Date.StartsWith(FString::FromInt(H.Year));
					bArt &= FPaths::FileExists(FA9HistoricalArchive::ImagePath(H.Art)) && (H.Photo.IsEmpty() || FPaths::FileExists(FA9HistoricalArchive::ImagePath(H.Photo)));
					bOrder &= i == 0 || Ar.Missions[i - 1].Date <= H.Date;
					bLinked &= H.Simulation.IsEmpty();
					Ids.Add(H.Id);
					Used.Add(H.Program);
				}
				X.Check(TEXT("arsiv: gorev sayisi ve programlar"), Ar.Missions.Num() >= 200 && Ids.Num() == Ar.Missions.Num() && Used.Num() == Ar.Programs.Num(), FString::Printf(TEXT("%d gorev, %d program"), Ar.Missions.Num(), Used.Num()));
				X.Check(TEXT("arsiv: her gorev COMING SOON, hicbiri baslatilamaz"), bSoon && bLinked && Ar.Missions.Num() > 0, TEXT(""));
				X.Check(TEXT("arsiv: zorunlu alanlar dolu, tarih sirasi dogru"), bFields && bOrder, TEXT(""));
				{
					// Kariyer: her basamak var olan bir göreve bağlı, yıllar artıyor, sefer bölümleri geçerli
					bool bCareer = UA9MissionProgram::Career().Num() == 10;
					int32 Year = 1957;
					for (const FA9CareerStep& Q : UA9MissionProgram::Career())
					{
						const int32 At = UA9MissionProgram::Find(Q.MissionId);
						bCareer &= At >= 0 && Q.Year >= Year && Q.Year <= 1969;
						Year = Q.Year;
						if (At >= 0 && UA9MissionProgram::All()[At].Start == EA9MissionStart::Segment) { bCareer &= UA9MissionProgram::All()[At].SegTo >= UA9MissionProgram::All()[At].SegFrom && UA9MissionProgram::All()[At].SegTo < EA9ExPhase::EarthReturn; }
					}
					X.Check(TEXT("kariyer: on basamak, 1957-1969, hepsi oynanabilir goreve bagli"), bCareer, FString::Printf(TEXT("ilerleme %d"), UA9MissionProgram::CareerProgress()));
				}
				X.Check(TEXT("arsiv: her resim diskte"), bArt, TEXT(""));
				FA9ArchiveFilter Flt;
				Flt.Search = TEXT("apollo 11");
				const TArray<int32> One = Ar.Query(Flt);
				Flt = FA9ArchiveFilter(); Flt.Search = TEXT("armstrong");
				const int32 Crew = Ar.Query(Flt).Num();
				Flt.Search = TEXT("qzx");
				const int32 None = Ar.Query(Flt).Num();
				Flt = FA9ArchiveFilter(); Flt.Program = TEXT("APOLLO");
				const int32 Apollo = Ar.Query(Flt).Num();
				Flt.Year = 1969;
				const int32 Apollo69 = Ar.Query(Flt).Num();
				Flt = FA9ArchiveFilter(); Flt.Country = TEXT("India");
				const int32 India = Ar.Query(Flt).Num();
				Flt = FA9ArchiveFilter(); Flt.Agency = TEXT("ESA");
				const int32 Esa = Ar.Query(Flt).Num();
				X.Check(TEXT("arsiv: arama"), One.Num() >= 1 && Ar.Missions[One[0]].Id == TEXT("apollo-11") && Crew == 2 && None == 0, FString::Printf(TEXT("apollo 11 %d, armstrong %d"), One.Num(), Crew));
				X.Check(TEXT("arsiv: suzgecler"), Apollo == 15 && Apollo69 == 4 && India == 5 && Esa >= 7, FString::Printf(TEXT("Apollo %d, 1969 %d, Hindistan %d, ESA %d"), Apollo, Apollo69, India, Esa));
			}
			Keys(GC, TEXT("R")); CW->AcknowledgeMasterAlarm();
			Next();
			break;
		}

		default:
		{
			FString Out = FString::Printf(TEXT("A9 OZ-TEST | %s | GECTI %d | KALDI %d\n(yazilim testi; gercek kumanda / donanim testi degildir)\n"),
				GIsEditor ? TEXT("editor") : (FApp::IsUnattended() ? TEXT("unattended") : (FPlatformProperties::RequiresCookedData() ? TEXT("paketli EXE") : TEXT("editor -game"))), X.Passed, X.Failed);
			Out += FString::Join(X.Report, TEXT("\n")) + TEXT("\n");
			FFileHelper::SaveStringToFile(Out, *FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("A9_OzTest.txt")), FFileHelper::EEncodingOptions::ForceUTF8);
			UE_LOG(LogTemp, Display, TEXT("[A9] %s"), *Out);
			const bool bQuit = X.bQuit;
			GTest.Reset();
			if (bQuit) { FPlatformMisc::RequestExit(false); }
			return false;
		}
		}
		return true;
	}

	FAutoConsoleCommandWithWorldAndArgs CmdSelfTest(
		TEXT("a9.OzTest"),
		TEXT("Otomatik öz-test: a9.OzTest [quit] -> Saved/A9_OzTest.txt"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (GTest.IsValid() || !World) { return; }
			for (TActorIterator<ASpacecraftActor> It(World); It; ++It)
			{
				GTest = MakeShared<FA9SelfTest>();
				GTest->World = World;
				GTest->Craft = *It;
				GTest->bQuit = Args.Num() > 0 && Args[0] == TEXT("quit");
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&TestTick));
				return;
			}
		}));

	/** a9.Yakit <kg>: ana tankı ayarlar (yakıt bitmesi senaryosu). */
	FAutoConsoleCommandWithWorldAndArgs CmdFuel(
		TEXT("a9.Yakit"), TEXT("Ana yakıtı ayarlar: a9.Yakit <kg>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World || Args.Num() < 1) { return; }
			for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { It->GetSystemsComponent()->SetResourceLevels(FMath::Max(FCString::Atof(*Args[0]), 0.f), -1.f, -1.f, -1.f); }
		}));
}
