// Aether9SelfTest.cpp
// a9.OzTest [quit]: çalışan oyunun içinde otomatik öz-test (editör -game ya da paketli EXE).
// Göstergelerin gösterdiği değerleri bağımsız hesaplanan fizikle karşılaştırır; güç, yakıt, DSKY, alarm ve şalterleri dener.
// Sonuç: Saved/A9_OzTest.txt (satır başına GECTI / KALDI). Bu bir YAZILIM testidir; gerçek kumanda testi değildir.

#include "CoreMinimal.h"
#include "Cockpit/BaseCockpitSwitch.h"
#include "Cockpit/CockpitGauge.h"
#include "Components/PrimitiveComponent.h"
#include "Containers/Ticker.h"
#include "Core/Aether9CVars.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProperties.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Mission/A9LandingGuideSubsystem.h"
#include "Mission/A9StoryLoopSubsystem.h"
#include "HAL/FileManager.h"
#include "UI/A9CaptionWidget.h"
#include "UI/A9MenuSubsystem.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/FailureDirectorComponent.h"
#include "Spacecraft/GuidanceComputerComponent.h"
#include "Spacecraft/ShipSystemsComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "Spacecraft/SpacecraftTelemetryComponent.h"
#include "Spacecraft/SpacecraftWarnings.h"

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

	void StaticChecks(FA9SelfTest& X)
	{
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
			if (X.T > 6.f)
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
				for (int32 i = 0; i < 3; ++i)
				{
					Menu->CycleQuality(+1); Seen += Menu->GetQualityLabel() + TEXT(" ");
					bShadow = bShadow && Kademe && Golge && Kademe->GetInt() >= 3 && Golge->GetInt() > 0;
				}
				X.Check(TEXT("grafik duzeyleri: Low/Medium/High doner, golge hep acik"), bShadow && Menu->GetQualityLabel() == First && Seen.Contains(TEXT("Low")) && Seen.Contains(TEXT("Medium")) && Seen.Contains(TEXT("High")), Seen);
			}
			{
				int32 Var = 0, Toplam = 0; FString Eksik;
				for (const TCHAR* L : { TEXT("OrbitGo"), TEXT("OrbitHalf"), TEXT("P63"), TEXT("Fast"), TEXT("Slow"), TEXT("Alarm"), TEXT("P64"), TEXT("P66"), TEXT("Drift"), TEXT("Alt100"), TEXT("Alt50"), TEXT("Alt20"), TEXT("Fuel60"), TEXT("Fuel30"), TEXT("FuelOut"), TEXT("Contact"), TEXT("Soft"), TEXT("Hard"), TEXT("Crash") })
				{
					++Toplam;
					const FString Yol = FString::Printf(TEXT("/Game/_Project/Audio/A9/Telsiz/SW_A9_T_%s.SW_A9_T_%s"), L, L);
					if (!UA9CaptionWidget::TextFor(L).IsEmpty() && LoadObject<UObject>(nullptr, *Yol, nullptr, LOAD_NoWarn | LOAD_Quiet)) { ++Var; } else { Eksik += FString(L) + TEXT(" "); }
				}
				X.Check(TEXT("her telsiz satirinin sesi ve altyazisi var"), Var == Toplam, FString::Printf(TEXT("%d / %d %s"), Var, Toplam, *Eksik));
				int32 M = 0;
				for (const TCHAR* A : { TEXT("T_A9_Menu_Ay"), TEXT("T_A9_Menu_Modul"), TEXT("T_A9_Menu_Yildiz"), TEXT("T_A9_Menu_Cubuk"), TEXT("M_A9_Menu_Crt") })
				{
					M += LoadObject<UObject>(nullptr, *FString::Printf(TEXT("/Game/_Project/UI/Menu/%s.%s"), A, A), nullptr, LOAD_NoWarn | LOAD_Quiet) ? 1 : 0;
				}
				const bool bFont = IFileManager::Get().FileExists(*(FPaths::ProjectContentDir() / TEXT("Slate/Fonts/Archivo-Regular.ttf")));
				X.Check(TEXT("menu varliklari ve fontu pakette"), M == 5 && bFont, FString::Printf(TEXT("varlik %d / 5, font %d"), M, bFont ? 1 : 0));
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
